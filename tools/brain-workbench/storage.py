# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""SQLite store for auth sessions, Brain turns, and the review queue."""

from __future__ import annotations

import sqlite3
import threading
import uuid
from pathlib import Path

from .clock import Clock

_SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS auth_sessions (
    token_hash TEXT PRIMARY KEY,
    username TEXT NOT NULL,
    role TEXT NOT NULL,
    csrf_token TEXT NOT NULL,
    created_at_utc TEXT NOT NULL,
    created_epoch_ms INTEGER NOT NULL,
    expires_epoch_ms INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    username TEXT NOT NULL,
    project_id TEXT NOT NULL,
    runner TEXT NOT NULL,
    title TEXT NOT NULL,
    cli_session_id TEXT,
    created_at_utc TEXT NOT NULL,
    updated_at_utc TEXT NOT NULL,
    updated_epoch_ms INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS turns (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    role TEXT NOT NULL,
    raw_text TEXT NOT NULL,
    status TEXT NOT NULL,
    exit_code INTEGER,
    error_message TEXT,
    created_at_utc TEXT NOT NULL,
    created_epoch_ms INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS review_comments (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    turn_id TEXT NOT NULL REFERENCES turns(id) ON DELETE CASCADE,
    target_type TEXT NOT NULL,
    block_index INTEGER NOT NULL,
    quote_text TEXT NOT NULL,
    comment_text TEXT NOT NULL,
    status TEXT NOT NULL,
    sent_in_turn_id TEXT,
    created_at_utc TEXT NOT NULL,
    created_epoch_ms INTEGER NOT NULL
);
"""


class WorkbenchStore:
    """Owner-only SQLite database. Every timestamp comes from the injected Clock."""

    def __init__(self, db_path: Path, clock: Clock) -> None:
        """Create parent directories, open WAL SQLite, and restrict the file to 0o600."""
        self.clock = clock
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(_SCHEMA)
        self._conn.commit()
        try:
            self.db_path.chmod(0o600)
        except OSError:
            pass

    def close(self) -> None:
        """Close the SQLite connection."""
        with self._lock:
            self._conn.close()

    def _write(self, sql: str, params: tuple = ()) -> None:
        with self._lock:
            self._conn.execute(sql, params)
            self._conn.commit()

    def create_auth_session(
        self,
        token_hash: str,
        username: str,
        role: str,
        csrf_token: str,
        ttl_seconds: int = 12 * 3600,
    ) -> dict:
        """Insert a hashed browser session that expires ttl_seconds from the clock."""
        created = self.clock.now_epoch_ms()
        expires = created + int(ttl_seconds) * 1000
        iso = self.clock.now_iso()
        self._write(
            """INSERT INTO auth_sessions
               (token_hash, username, role, csrf_token, created_at_utc, created_epoch_ms, expires_epoch_ms)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (token_hash, username, role, csrf_token, iso, created, expires),
        )
        return self.get_auth_session(token_hash) or {}

    def get_auth_session(self, token_hash: str) -> dict | None:
        """Return the session when expires_epoch_ms is still in the future."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM auth_sessions WHERE token_hash = ?", (token_hash,)
            ).fetchone()
        if row is None:
            return None
        if int(row["expires_epoch_ms"]) <= self.clock.now_epoch_ms():
            return None
        return dict(row)

    def delete_auth_session(self, token_hash: str) -> None:
        """Drop one browser session."""
        self._write("DELETE FROM auth_sessions WHERE token_hash = ?", (token_hash,))

    def purge_expired_auth_sessions(self) -> int:
        """Delete sessions whose expiry is at or before the clock. Returns the count."""
        now = self.clock.now_epoch_ms()
        with self._lock:
            cur = self._conn.execute(
                "DELETE FROM auth_sessions WHERE expires_epoch_ms <= ?", (now,)
            )
            self._conn.commit()
            return int(cur.rowcount)

    def create_session(self, username: str, project_id: str, runner: str, title: str) -> dict:
        """Insert a Brain conversation owned by username."""
        session_id = uuid.uuid4().hex
        iso = self.clock.now_iso()
        epoch = self.clock.now_epoch_ms()
        self._write(
            """INSERT INTO sessions
               (id, username, project_id, runner, title, cli_session_id, created_at_utc, updated_at_utc, updated_epoch_ms)
               VALUES (?, ?, ?, ?, ?, NULL, ?, ?, ?)""",
            (session_id, username, project_id, runner, title, iso, iso, epoch),
        )
        found = self.get_session(session_id, username)
        assert found is not None
        return found

    def list_sessions(self, username: str, project_id: str) -> list[dict]:
        """List one user's sessions inside one project, newest update first."""
        with self._lock:
            rows = self._conn.execute(
                """SELECT * FROM sessions WHERE username = ? AND project_id = ?
                   ORDER BY updated_epoch_ms DESC""",
                (username, project_id),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_session(self, session_id: str, username: str) -> dict | None:
        """Return the session only when username owns it."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM sessions WHERE id = ? AND username = ?",
                (session_id, username),
            ).fetchone()
        return dict(row) if row else None

    def turn_belongs_to_session(self, session_id: str, turn_id: str) -> bool:
        """Return True only when the turn row is inside this session."""
        if not session_id or not turn_id:
            return False
        with self._lock:
            row = self._conn.execute(
                "SELECT 1 FROM turns WHERE id = ? AND session_id = ?",
                (turn_id, session_id),
            ).fetchone()
        return row is not None

    def update_session_runner(
        self, session_id: str, runner: str, cli_session_id: str | None
    ) -> None:
        """Switch the CLI adapter and clear the previous resume id."""
        iso = self.clock.now_iso()
        epoch = self.clock.now_epoch_ms()
        self._write(
            """UPDATE sessions
               SET runner = ?, cli_session_id = ?, updated_at_utc = ?, updated_epoch_ms = ?
               WHERE id = ?""",
            (runner, cli_session_id, iso, epoch, session_id),
        )

    def update_cli_session_id(self, session_id: str, cli_session_id: str) -> None:
        """Remember the CLI resume id and bump updated_at from the clock."""
        iso = self.clock.now_iso()
        epoch = self.clock.now_epoch_ms()
        self._write(
            """UPDATE sessions SET cli_session_id = ?, updated_at_utc = ?, updated_epoch_ms = ?
               WHERE id = ?""",
            (cli_session_id, iso, epoch, session_id),
        )

    def add_turn(self, session_id: str, role: str, raw_text: str, status: str) -> dict:
        """Append a user or assistant turn."""
        turn_id = uuid.uuid4().hex
        iso = self.clock.now_iso()
        epoch = self.clock.now_epoch_ms()
        self._write(
            """INSERT INTO turns
               (id, session_id, role, raw_text, status, exit_code, error_message, created_at_utc, created_epoch_ms)
               VALUES (?, ?, ?, ?, ?, NULL, NULL, ?, ?)""",
            (turn_id, session_id, role, raw_text, status, iso, epoch),
        )
        self._touch(session_id)
        return self._turn(turn_id)

    def update_turn_result(
        self,
        turn_id: str,
        raw_text: str,
        status: str,
        exit_code: int | None = None,
        error_message: str | None = None,
    ) -> None:
        """Finish a streaming assistant turn with its final text and status."""
        self._write(
            """UPDATE turns SET raw_text = ?, status = ?, exit_code = ?, error_message = ?
               WHERE id = ?""",
            (raw_text, status, exit_code, error_message, turn_id),
        )

    def list_turns(self, session_id: str) -> list[dict]:
        """Return turns in creation order."""
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM turns WHERE session_id = ? ORDER BY created_epoch_ms ASC, rowid ASC",
                (session_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def add_comment(
        self,
        session_id: str,
        turn_id: str,
        target_type: str,
        block_index: int,
        quote_text: str,
        comment_text: str,
    ) -> dict:
        """Queue a pending review comment against one turn block."""
        comment_id = uuid.uuid4().hex
        iso = self.clock.now_iso()
        epoch = self.clock.now_epoch_ms()
        self._write(
            """INSERT INTO review_comments
               (id, session_id, turn_id, target_type, block_index, quote_text, comment_text,
                status, sent_in_turn_id, created_at_utc, created_epoch_ms)
               VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', NULL, ?, ?)""",
            (comment_id, session_id, turn_id, target_type, int(block_index), quote_text, comment_text, iso, epoch),
        )
        return self._comment(comment_id)

    def list_comments(self, session_id: str, status: str | None = None) -> list[dict]:
        """List comments for a session, optionally filtered by status."""
        sql = "SELECT * FROM review_comments WHERE session_id = ?"
        params: tuple = (session_id,)
        if status is not None:
            sql += " AND status = ?"
            params = (session_id, status)
        sql += " ORDER BY created_epoch_ms ASC, rowid ASC"
        with self._lock:
            rows = self._conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]

    def update_comment_text(self, session_id: str, comment_id: str, comment_text: str) -> dict | None:
        """Edit a pending comment. Sent comments stay unchanged and return None."""
        with self._lock:
            cur = self._conn.execute(
                """UPDATE review_comments SET comment_text = ?
                   WHERE id = ? AND session_id = ? AND status = 'pending'""",
                (comment_text, comment_id, session_id),
            )
            if int(cur.rowcount) != 1:
                self._conn.rollback()
                return None
            self._conn.commit()
        return self._comment(comment_id)

    def delete_comment(self, session_id: str, comment_id: str) -> bool:
        """Delete a pending comment. Returns whether a row was removed."""
        with self._lock:
            cur = self._conn.execute(
                "DELETE FROM review_comments WHERE id = ? AND session_id = ? AND status = 'pending'",
                (comment_id, session_id),
            )
            self._conn.commit()
            return int(cur.rowcount) == 1

    def mark_comments_sent(self, session_id: str, comment_ids: list[str], sent_in_turn_id: str) -> None:
        """Mark the named pending comments sent inside one transaction."""
        with self._lock:
            for comment_id in comment_ids:
                self._conn.execute(
                    """UPDATE review_comments
                       SET status = 'sent', sent_in_turn_id = ?
                       WHERE id = ? AND session_id = ? AND status = 'pending'""",
                    (sent_in_turn_id, comment_id, session_id),
                )
            self._conn.commit()

    def restore_comments_pending(self, session_id: str, comment_ids: list[str]) -> None:
        """Return sent comments to the queue after a failed Brain turn."""
        with self._lock:
            for comment_id in comment_ids:
                self._conn.execute(
                    """UPDATE review_comments
                       SET status = 'pending', sent_in_turn_id = NULL
                       WHERE id = ? AND session_id = ?""",
                    (comment_id, session_id),
                )
            self._conn.commit()

    def _touch(self, session_id: str) -> None:
        self._write(
            "UPDATE sessions SET updated_at_utc = ?, updated_epoch_ms = ? WHERE id = ?",
            (self.clock.now_iso(), self.clock.now_epoch_ms(), session_id),
        )

    def _turn(self, turn_id: str) -> dict:
        with self._lock:
            row = self._conn.execute("SELECT * FROM turns WHERE id = ?", (turn_id,)).fetchone()
        return dict(row) if row else {}

    def _comment(self, comment_id: str) -> dict:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM review_comments WHERE id = ?", (comment_id,)
            ).fetchone()
        return dict(row) if row else {}
