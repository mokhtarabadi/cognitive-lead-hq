# Sibling Docs: mcp-brain-viewer/README.md | Decisions: mcp-brain-viewer/DECISIONS.md
"""Single-table SQLite WAL ring store for rendered Brain outputs and auth sessions."""

from __future__ import annotations

import re
import sqlite3
import threading
import uuid
from pathlib import Path

from .clock import Clock

MAX_MESSAGE_BYTES = 512 * 1024
DEFAULT_MAX_MESSAGES = 200
MAX_TITLE_CHARS = 140
MAX_SOURCE_CHARS = 40
MESSAGE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


class ViewerStore:
    """Thread-safe SQLite WAL store for pushed messages and viewer auth sessions."""

    def __init__(
        self,
        db_path: Path,
        clock: Clock,
        max_messages: int = DEFAULT_MAX_MESSAGES,
    ) -> None:
        """Open or initialize the SQLite database at db_path using an injected UTC clock."""
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.clock = clock
        self.max_messages = max(1, int(max_messages))
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(
            str(self.db_path),
            check_same_thread=False,
            isolation_level=None,
        )
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        """Create WAL settings, monotonic sequence counter, messages, and auth tables."""
        with self._lock:
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA synchronous=NORMAL")
            self._conn.execute("PRAGMA busy_timeout=5000")
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS seq_counter (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    last_seq INTEGER NOT NULL
                );
                INSERT OR IGNORE INTO seq_counter (id, last_seq) VALUES (1, 0);

                CREATE TABLE IF NOT EXISTS messages (
                    message_id TEXT PRIMARY KEY,
                    created_seq INTEGER NOT NULL,
                    event_seq INTEGER NOT NULL,
                    source TEXT NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at_ms INTEGER NOT NULL,
                    updated_at_ms INTEGER NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_messages_event_seq
                    ON messages (event_seq);
                CREATE INDEX IF NOT EXISTS idx_messages_created_seq
                    ON messages (created_seq);

                CREATE TABLE IF NOT EXISTS auth_sessions (
                    token_hash TEXT PRIMARY KEY,
                    username TEXT NOT NULL,
                    role TEXT NOT NULL,
                    csrf_token TEXT NOT NULL,
                    created_at_ms INTEGER NOT NULL,
                    expires_at_ms INTEGER NOT NULL
                );
                """
            )

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        with self._lock:
            self._conn.close()

    def _next_seq_locked(self) -> int:
        """Increment and return the next monotonic event sequence inside an open transaction."""
        self._conn.execute(
            "UPDATE seq_counter SET last_seq = last_seq + 1 WHERE id = 1"
        )
        row = self._conn.execute(
            "SELECT last_seq FROM seq_counter WHERE id = 1"
        ).fetchone()
        return int(row["last_seq"])

    def latest_seq(self) -> int:
        """Return the highest committed event sequence number."""
        with self._lock:
            row = self._conn.execute(
                "SELECT last_seq FROM seq_counter WHERE id = 1"
            ).fetchone()
            return int(row["last_seq"]) if row else 0

    def push_message(
        self,
        content: str,
        title: str = "",
        source: str = "",
        message_id: str = "",
        mode: str = "replace",
        final: bool = True,
    ) -> dict:
        """Persist a new message or update/append an existing message_id atomically.

        Raises ValueError for invalid inputs or payloads over MAX_MESSAGE_BYTES,
        and KeyError when mode='append' references an unknown message_id.
        """
        if not isinstance(content, str) or not content.strip():
            raise ValueError("content must be a non-empty string")
        if mode not in {"replace", "append"}:
            raise ValueError("mode must be 'replace' or 'append'")
        if len(content.encode("utf-8")) > MAX_MESSAGE_BYTES:
            raise ValueError(f"content exceeds {MAX_MESSAGE_BYTES} byte limit")

        clean_title = str(title or "").strip()[:MAX_TITLE_CHARS]
        clean_source = str(source or "").strip()[:MAX_SOURCE_CHARS]
        clean_id = str(message_id or "").strip()
        if mode == "append" and not clean_id:
            raise ValueError("message_id is required when mode='append'")
        if clean_id and not MESSAGE_ID_RE.match(clean_id):
            raise ValueError("message_id contains invalid characters")

        status = "done" if final else "streaming"
        now_ms = self.clock.now_epoch_ms()

        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                existing = None
                if clean_id:
                    existing = self._conn.execute(
                        "SELECT * FROM messages WHERE message_id = ?", (clean_id,)
                    ).fetchone()

                if existing is not None:
                    # Preserve original created_seq so the card stays in place while
                    # event_seq advances for ?since_seq= reconnect catch-up.
                    if mode == "append":
                        next_content = existing["content"] + content
                    else:
                        next_content = content
                    if len(next_content.encode("utf-8")) > MAX_MESSAGE_BYTES:
                        raise ValueError(
                            f"combined content exceeds {MAX_MESSAGE_BYTES} byte limit"
                        )
                    next_seq = self._next_seq_locked()
                    next_title = clean_title or existing["title"]
                    next_source = clean_source or existing["source"]
                    self._conn.execute(
                        """
                        UPDATE messages
                        SET event_seq = ?, source = ?, title = ?, content = ?,
                            status = ?, updated_at_ms = ?
                        WHERE message_id = ?
                        """,
                        (
                            next_seq,
                            next_source,
                            next_title,
                            next_content,
                            status,
                            now_ms,
                            clean_id,
                        ),
                    )
                    target_id = clean_id
                else:
                    if mode == "append":
                        raise KeyError(f"unknown message_id: {clean_id}")
                    target_id = clean_id or f"msg_{uuid.uuid4().hex[:12]}"
                    next_seq = self._next_seq_locked()
                    self._conn.execute(
                        """
                        INSERT INTO messages (
                            message_id, created_seq, event_seq, source, title,
                            content, status, created_at_ms, updated_at_ms
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            target_id,
                            next_seq,
                            next_seq,
                            clean_source,
                            clean_title,
                            content,
                            status,
                            now_ms,
                            now_ms,
                        ),
                    )
                    # Enforce bounded ring retention inside the same transaction.
                    self._conn.execute(
                        """
                        DELETE FROM messages
                        WHERE message_id NOT IN (
                            SELECT message_id FROM messages
                            ORDER BY created_seq DESC
                            LIMIT ?
                        )
                        """,
                        (self.max_messages,),
                    )

                row = self._conn.execute(
                    "SELECT * FROM messages WHERE message_id = ?", (target_id,)
                ).fetchone()
                self._conn.execute("COMMIT")
                return dict(row)
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

    def list_since(self, since_seq: int = 0) -> tuple[list[dict], int]:
        """Return (messages, latest_seq). since_seq=0 returns full feed in creation order;
        since_seq>0 returns messages created or updated after since_seq in event_seq order.
        """
        cursor = int(since_seq)
        with self._lock:
            latest_row = self._conn.execute(
                "SELECT last_seq FROM seq_counter WHERE id = 1"
            ).fetchone()
            latest = int(latest_row["last_seq"]) if latest_row else 0
            if cursor <= 0:
                rows = self._conn.execute(
                    "SELECT * FROM messages ORDER BY created_seq ASC"
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM messages WHERE event_seq > ? ORDER BY event_seq ASC",
                    (cursor,),
                ).fetchall()
            return [dict(row) for row in rows], latest

    def create_auth_session(
        self,
        token_hash: str,
        username: str,
        role: str,
        csrf_token: str,
        ttl_seconds: int = 12 * 3600,
    ) -> dict:
        """Persist a hashed browser session cookie with a UTC expiration timestamp."""
        now_ms = self.clock.now_epoch_ms()
        expires_ms = now_ms + int(ttl_seconds) * 1000
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute(
                    """
                    INSERT OR REPLACE INTO auth_sessions
                    (token_hash, username, role, csrf_token, created_at_ms, expires_at_ms)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (token_hash, username, role, csrf_token, now_ms, expires_ms),
                )
                self._conn.execute("COMMIT")
            except Exception:
                self._conn.execute("ROLLBACK")
                raise
        return {
            "token_hash": token_hash,
            "username": username,
            "role": role,
            "csrf_token": csrf_token,
            "created_at_ms": now_ms,
            "expires_at_ms": expires_ms,
        }

    def get_auth_session(self, token_hash: str) -> dict | None:
        """Return an active non-expired session row, or delete and return None if expired."""
        now_ms = self.clock.now_epoch_ms()
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM auth_sessions WHERE token_hash = ?", (token_hash,)
            ).fetchone()
            if row is None:
                return None
            if int(row["expires_at_ms"]) <= now_ms:
                self._conn.execute(
                    "DELETE FROM auth_sessions WHERE token_hash = ?", (token_hash,)
                )
                return None
            return dict(row)

    def delete_auth_session(self, token_hash: str) -> None:
        """Delete one browser session token hash."""
        with self._lock:
            self._conn.execute(
                "DELETE FROM auth_sessions WHERE token_hash = ?", (token_hash,)
            )
