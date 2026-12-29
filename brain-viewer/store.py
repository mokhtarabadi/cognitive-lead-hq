# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""SQLite WAL store for ACP Brain chat sessions, messages, paste metadata, and login sessions."""

from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from pathlib import Path
from typing import Any

from clock import Clock, SystemClock

MAX_SQLITE_INT = (1 << 63) - 1


_SCHEMA = """
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS chat_sessions (
    session_id TEXT PRIMARY KEY,
    harness TEXT NOT NULL,
    title TEXT NOT NULL,
    acp_session_id TEXT NOT NULL DEFAULT '',
    config_options_json TEXT NOT NULL DEFAULT '[]',
    selected_config_json TEXT NOT NULL DEFAULT '{}',
    meta_json TEXT NOT NULL DEFAULT '{}',
    pinned INTEGER NOT NULL DEFAULT 0,
    archived INTEGER NOT NULL DEFAULT 0,
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS chat_messages (
    message_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    thoughts TEXT NOT NULL DEFAULT '',
    pastes_json TEXT NOT NULL DEFAULT '[]',
    created_seq INTEGER NOT NULL,
    created_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_chat_messages_session_seq
    ON chat_messages (session_id, created_seq);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    username TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    expires_at INTEGER NOT NULL
);
"""


class ViewerStore:
    """Thread-safe SQLite WAL store for ACP Brain chat and login sessions."""

    def __init__(self, db_path: Path | str, clock: Clock | None = None) -> None:
        self._db_path = Path(db_path)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._clock = clock or SystemClock()
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(str(self._db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(_SCHEMA)
        self._migrate_schema()

    def _migrate_schema(self) -> None:
        """Idempotently add selected_config_json and meta_json to existing chat_sessions tables."""
        with self._lock, self._conn:
            cols = {row["name"] for row in self._conn.execute("PRAGMA table_info(chat_sessions)").fetchall()}
            if "selected_config_json" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN selected_config_json TEXT NOT NULL DEFAULT '{}'"
                )
            if "meta_json" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN meta_json TEXT NOT NULL DEFAULT '{}'"
                )
            if "pinned" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN pinned INTEGER NOT NULL DEFAULT 0"
                )
            if "archived" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN archived INTEGER NOT NULL DEFAULT 0"
                )
            # Drop the retired pre-539 partial unique index that forced one active session
            # per project_root (production index name: idx_chat_sessions_active_project_root).
            # Also drop the un-suffixed name as defense-in-depth for any intermediate local DBs.
            # Legacy tables and columns remain untouched for read/open backward compatibility.
            self._conn.execute("DROP INDEX IF EXISTS idx_chat_sessions_active_project_root")
            self._conn.execute("DROP INDEX IF EXISTS idx_chat_sessions_active_project")
            # Legacy relay columns/tables in existing DBs are intentionally left untouched
            # on disk (zero DROP TABLE / DROP COLUMN) for seamless backward compatibility.

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def _row_to_session(self, row: sqlite3.Row) -> dict[str, Any]:
        return {
            "session_id": row["session_id"],
            "harness": row["harness"],
            "title": row["title"],
            "acp_session_id": row["acp_session_id"],
            "config_options": json.loads(row["config_options_json"] or "[]"),
            "selected_config": json.loads(row["selected_config_json"] or "{}"),
            "meta": json.loads(row["meta_json"] or "{}"),
            "pinned": bool(row["pinned"]),
            "archived": bool(row["archived"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def _row_to_message(self, row: sqlite3.Row) -> dict[str, Any]:
        return {
            "message_id": row["message_id"],
            "session_id": row["session_id"],
            "role": row["role"],
            "content": row["content"],
            "thoughts": row["thoughts"],
            "pastes": json.loads(row["pastes_json"] or "[]"),
            "created_seq": row["created_seq"],
            "created_at": row["created_at"],
        }

    def create_chat_session(
        self,
        harness: str,
        title: str = "",
        acp_session_id: str = "",
        config_options: list[dict[str, Any]] | None = None,
        selected_config: dict[str, str] | None = None,
        meta: dict[str, Any] | None = None,
        session_id: str | None = None,
    ) -> dict[str, Any]:
        now = self._clock.now_epoch_ms()
        sid = session_id or f"chat_{uuid.uuid4().hex[:12]}"
        clean_title = (title or "").strip() or f"{harness} chat"
        opts_json = json.dumps(config_options or [], ensure_ascii=False)
        sel_json = json.dumps(selected_config or {}, ensure_ascii=False)
        meta_json = json.dumps(meta or {}, ensure_ascii=False)
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT INTO chat_sessions
                    (session_id, harness, title, acp_session_id, config_options_json,
                     selected_config_json, meta_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    sid,
                    harness,
                    clean_title,
                    acp_session_id,
                    opts_json,
                    sel_json,
                    meta_json,
                    now,
                    now,
                ),
            )
            row = self._conn.execute(
                "SELECT * FROM chat_sessions WHERE session_id = ?", (sid,)
            ).fetchone()
        return self._row_to_session(row)

    def list_chat_sessions(self) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM chat_sessions ORDER BY pinned DESC, updated_at DESC, created_at DESC"
            ).fetchall()
        return [self._row_to_session(r) for r in rows]

    def get_chat_session(self, session_id: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
        return self._row_to_session(row) if row else None

    def update_chat_session(
        self,
        session_id: str,
        *,
        title: str | None = None,
        acp_session_id: str | None = None,
        config_options: list[dict[str, Any]] | None = None,
        selected_config: dict[str, str] | None = None,
        meta: dict[str, Any] | None = None,
        pinned: bool | None = None,
        archived: bool | None = None,
        touch_updated: bool = True,
    ) -> dict[str, Any] | None:
        now = self._clock.now_epoch_ms()
        with self._lock, self._conn:
            row = self._conn.execute(
                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
            if row is None:
                return None
            new_title = title if title is not None else row["title"]
            new_acp = acp_session_id if acp_session_id is not None else row["acp_session_id"]
            new_opts = (
                json.dumps(config_options, ensure_ascii=False)
                if config_options is not None
                else row["config_options_json"]
            )
            if selected_config is not None:
                merged_sel = json.loads(row["selected_config_json"] or "{}")
                merged_sel.update(selected_config)
                new_sel = json.dumps(merged_sel, ensure_ascii=False)
            else:
                new_sel = row["selected_config_json"]
            if meta is not None:
                merged_meta = json.loads(row["meta_json"] or "{}")
                merged_meta.update(meta)
                new_meta = json.dumps(merged_meta, ensure_ascii=False)
            else:
                new_meta = row["meta_json"]
            new_pinned = (1 if pinned else 0) if pinned is not None else int(row["pinned"])
            new_archived = (1 if archived else 0) if archived is not None else int(row["archived"])
            new_updated = now if touch_updated else int(row["updated_at"])
            self._conn.execute(
                """
                UPDATE chat_sessions
                SET title = ?, acp_session_id = ?, config_options_json = ?,
                    selected_config_json = ?, meta_json = ?, pinned = ?, archived = ?,
                    updated_at = ?
                WHERE session_id = ?
                """,
                (
                    new_title,
                    new_acp,
                    new_opts,
                    new_sel,
                    new_meta,
                    new_pinned,
                    new_archived,
                    new_updated,
                    session_id,
                ),
            )
            updated = self._conn.execute(
                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
        return self._row_to_session(updated)

    def delete_chat_session(self, session_id: str) -> bool:
        with self._lock, self._conn:
            cur = self._conn.execute(
                "DELETE FROM chat_sessions WHERE session_id = ?", (session_id,)
            )
        return cur.rowcount > 0

    def append_message(
        self,
        session_id: str,
        role: str,
        content: str,
        thoughts: str = "",
        pastes: list[dict[str, Any]] | None = None,
        message_id: str | None = None,
    ) -> dict[str, Any]:
        now = self._clock.now_epoch_ms()
        mid = message_id or f"msg_{uuid.uuid4().hex[:12]}"
        pastes_meta = []
        for p in pastes or []:
            if not isinstance(p, dict):
                continue
            raw_body = p.get("text")
            if isinstance(raw_body, str):
                byte_len = len(raw_body.encode("utf-8"))
                preview = str(p.get("preview") or raw_body[:120])
            else:
                try:
                    byte_len = max(0, int(p.get("bytes") or 0))
                except (TypeError, ValueError):
                    byte_len = 0
                preview = str(p.get("preview") or "")
            pastes_meta.append(
                {
                    "id": str(p.get("id") or ""),
                    "name": str(p.get("name") or "Pasted file"),
                    "bytes": byte_len,
                    "preview": preview,
                }
            )
        with self._lock, self._conn:
            max_seq = self._conn.execute(
                "SELECT COALESCE(MAX(created_seq), 0) FROM chat_messages WHERE session_id = ?",
                (session_id,),
            ).fetchone()[0]
            next_seq = int(max_seq) + 1
            self._conn.execute(
                """
                INSERT INTO chat_messages
                    (message_id, session_id, role, content, thoughts, pastes_json,
                     created_seq, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    mid,
                    session_id,
                    role,
                    content,
                    thoughts,
                    json.dumps(pastes_meta, ensure_ascii=False),
                    next_seq,
                    now,
                ),
            )
            self._conn.execute(
                "UPDATE chat_sessions SET updated_at = ? WHERE session_id = ?",
                (now, session_id),
            )
            row = self._conn.execute(
                "SELECT * FROM chat_messages WHERE message_id = ?", (mid,)
            ).fetchone()
        return self._row_to_message(row)

    def list_messages(self, session_id: str) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM chat_messages WHERE session_id = ? ORDER BY created_seq ASC",
                (session_id,),
            ).fetchall()
        return [self._row_to_message(r) for r in rows]

    def list_messages_page(
        self,
        session_id: str,
        *,
        limit: int = 20,
        before_seq: int | None = None,
        after_seq: int | None = None,
    ) -> dict[str, Any]:
        """Return a bounded chronological message page and pagination metadata.

        Uses the composite index (session_id, created_seq) so initial loads, older-page
        fetches, and delta reconnect reconciles avoid scanning the full session history.

        Args:
            session_id: Target chat session identifier.
            limit: Page size in [1, 200].
            before_seq: Optional exclusive upper cursor (created_seq < before_seq).
            after_seq: Optional exclusive lower cursor (created_seq > after_seq).

        Returns:
            Dict containing chronological `messages`, `has_more`, `oldest_seq`, and `total_messages`.

        Raises:
            ValueError: Invalid bounds or both `before_seq` and `after_seq` supplied together.
        """
        if before_seq is not None and after_seq is not None:
            raise ValueError("before_seq and after_seq cannot be combined")
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1 or limit > 200:
            raise ValueError("limit must be between 1 and 200")
        if before_seq is not None and (
            isinstance(before_seq, bool) or not isinstance(before_seq, int) or before_seq < 1 or before_seq > MAX_SQLITE_INT
        ):
            raise ValueError("before_seq must be between 1 and 2^63-1")
        if after_seq is not None and (
            isinstance(after_seq, bool) or not isinstance(after_seq, int) or after_seq < 0 or after_seq > MAX_SQLITE_INT
        ):
            raise ValueError("after_seq must be between 0 and 2^63-1")

        with self._lock:
            total = int(
                self._conn.execute(
                    "SELECT COUNT(*) FROM chat_messages WHERE session_id = ?",
                    (session_id,),
                ).fetchone()[0]
            )
            if after_seq is not None:
                # Delta fetch for reconnect/visibility reconciliation in ascending order.
                rows = self._conn.execute(
                    """
                    SELECT * FROM chat_messages
                    WHERE session_id = ? AND created_seq > ?
                    ORDER BY created_seq ASC
                    LIMIT ?
                    """,
                    (session_id, after_seq, limit + 1),
                ).fetchall()
                has_more_after = len(rows) > limit
                messages = [self._row_to_message(r) for r in rows[:limit]]
                has_older = (
                    bool(
                        self._conn.execute(
                            "SELECT 1 FROM chat_messages WHERE session_id = ? AND created_seq <= ? LIMIT 1",
                            (session_id, after_seq),
                        ).fetchone()
                    )
                    if after_seq > 0
                    else False
                )
                return {
                    "messages": messages,
                    "has_more": has_older,
                    "has_more_after": has_more_after,
                    "oldest_seq": messages[0]["created_seq"] if messages else None,
                    "total_messages": total,
                }

            # Fetch limit + 1 newest rows to determine has_more without a second range scan.
            if before_seq is not None:
                rows = self._conn.execute(
                    """
                    SELECT * FROM chat_messages
                    WHERE session_id = ? AND created_seq < ?
                    ORDER BY created_seq DESC
                    LIMIT ?
                    """,
                    (session_id, before_seq, limit + 1),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    """
                    SELECT * FROM chat_messages
                    WHERE session_id = ?
                    ORDER BY created_seq DESC
                    LIMIT ?
                    """,
                    (session_id, limit + 1),
                ).fetchall()

            has_more = len(rows) > limit
            messages = [self._row_to_message(r) for r in reversed(rows[:limit])]
            return {
                "messages": messages,
                "has_more": has_more,
                "oldest_seq": messages[0]["created_seq"] if messages else None,
                "total_messages": total,
            }

    def create_session(self, token_hash: str, username: str, ttl_seconds: int) -> None:
        now = self._clock.now_epoch_ms()
        expires = now + int(ttl_seconds) * 1000
        with self._lock, self._conn:
            self._conn.execute(
                "DELETE FROM sessions WHERE expires_at <= ?", (now,)
            )
            self._conn.execute(
                "INSERT OR REPLACE INTO sessions (token_hash, username, created_at, expires_at) VALUES (?, ?, ?, ?)",
                (token_hash, username, now, expires),
            )

    def get_session(self, token_hash: str) -> dict[str, Any] | None:
        """Return active session row without opening a write transaction on cache hits."""
        now = self._clock.now_epoch_ms()
        with self._lock:
            row = self._conn.execute(
                "SELECT token_hash, username, created_at, expires_at FROM sessions WHERE token_hash = ?",
                (token_hash,),
            ).fetchone()
            if row is None:
                return None
            if int(row["expires_at"]) <= now:
                # Commit write transaction only when evicting an expired session row.
                with self._conn:
                    self._conn.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
                return None
            return dict(row)

    def delete_session(self, token_hash: str) -> None:
        with self._lock, self._conn:
            self._conn.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
