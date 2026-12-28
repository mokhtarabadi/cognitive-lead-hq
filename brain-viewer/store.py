# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""SQLite WAL store for ACP Brain chat sessions, messages, paste metadata, auth, and relay loop state."""

from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from pathlib import Path
from typing import Any

from clock import Clock, SystemClock

MAX_SQLITE_INT = (1 << 63) - 1
LAST_USED_THROTTLE_MS = 60_000
MAX_DIFF_HASH_HISTORY = 6


def _parse_hash_list(raw: object) -> list[str]:
    """Parse a JSON hash history into a list of non-empty strings."""
    try:
        parsed = json.loads(raw or "[]")
    except (TypeError, ValueError, json.JSONDecodeError):
        return []
    if not isinstance(parsed, list):
        return []
    out: list[str] = []
    for item in parsed:
        if isinstance(item, str) and item:
            out.append(item)
    return out


def _trailing_identical(items: list[str], count: int) -> bool:
    """Return True when the last ``count`` hashes are identical and non-empty."""
    if count <= 0 or len(items) < count:
        return False
    tail = items[-count:]
    return bool(tail[0]) and len(set(tail)) == 1


class ProjectBindingConflictError(ValueError):
    """Raised when an active session already owns the requested project_root."""

    def __init__(self, existing_session_id: str) -> None:
        super().__init__("project_root already bound")
        self.existing_session_id = existing_session_id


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
    project_root TEXT NOT NULL DEFAULT '',
    project_slug TEXT NOT NULL DEFAULT '',
    relay_mode TEXT NOT NULL DEFAULT 'manual',
    hands_target_json TEXT NOT NULL DEFAULT '{}',
    relay_paused INTEGER NOT NULL DEFAULT 0,
    relay_pause_reason TEXT NOT NULL DEFAULT '',
    auto_hotfix_rounds INTEGER NOT NULL DEFAULT 0,
    last_diff_hashes_json TEXT NOT NULL DEFAULT '[]',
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
    sender TEXT NOT NULL DEFAULT 'manager',
    gate_state TEXT NOT NULL DEFAULT '',
    xml_count INTEGER NOT NULL DEFAULT 0,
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

CREATE TABLE IF NOT EXISTS api_tokens (
    token_id TEXT PRIMARY KEY,
    token_hash TEXT UNIQUE NOT NULL,
    label TEXT NOT NULL,
    scopes_json TEXT NOT NULL,
    created_by TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    last_used_at INTEGER,
    revoked_at INTEGER
);

CREATE TABLE IF NOT EXISTS relay_turns (
    turn_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
    user_message_id TEXT NOT NULL,
    assistant_message_id TEXT NOT NULL DEFAULT '',
    sender TEXT NOT NULL,
    status TEXT NOT NULL,
    gate_state TEXT NOT NULL DEFAULT '',
    error TEXT NOT NULL DEFAULT '',
    created_at INTEGER NOT NULL,
    finished_at INTEGER
);

CREATE INDEX IF NOT EXISTS idx_relay_turns_session_created
    ON relay_turns (session_id, created_at);

CREATE TABLE IF NOT EXISTS relay_handoffs (
    handoff_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
    message_id TEXT NOT NULL,
    project_root TEXT NOT NULL,
    kind TEXT NOT NULL,
    status TEXT NOT NULL,
    inbox_path TEXT NOT NULL DEFAULT '',
    approved_by_message_id TEXT NOT NULL DEFAULT '',
    error TEXT NOT NULL DEFAULT '',
    created_at INTEGER NOT NULL,
    acked_at INTEGER
);

CREATE INDEX IF NOT EXISTS idx_relay_handoffs_session_created
    ON relay_handoffs (session_id, created_at);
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
            if "project_root" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN project_root TEXT NOT NULL DEFAULT ''"
                )
            if "project_slug" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN project_slug TEXT NOT NULL DEFAULT ''"
                )
            if "relay_mode" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN relay_mode TEXT NOT NULL DEFAULT 'manual'"
                )
            if "hands_target_json" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN hands_target_json TEXT NOT NULL DEFAULT '{}'"
                )
            # Schema v3 pause and loop columns are additive and default closed.
            if "relay_paused" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN relay_paused INTEGER NOT NULL DEFAULT 0"
                )
            if "relay_pause_reason" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN relay_pause_reason TEXT NOT NULL DEFAULT ''"
                )
            if "auto_hotfix_rounds" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN auto_hotfix_rounds INTEGER NOT NULL DEFAULT 0"
                )
            if "last_diff_hashes_json" not in cols:
                self._conn.execute(
                    "ALTER TABLE chat_sessions ADD COLUMN last_diff_hashes_json TEXT NOT NULL DEFAULT '[]'"
                )
            msg_cols = {
                row["name"]
                for row in self._conn.execute("PRAGMA table_info(chat_messages)").fetchall()
            }
            if "sender" not in msg_cols:
                self._conn.execute(
                    "ALTER TABLE chat_messages ADD COLUMN sender TEXT NOT NULL DEFAULT 'manager'"
                )
            if "gate_state" not in msg_cols:
                self._conn.execute(
                    "ALTER TABLE chat_messages ADD COLUMN gate_state TEXT NOT NULL DEFAULT ''"
                )
            if "xml_count" not in msg_cols:
                self._conn.execute(
                    "ALTER TABLE chat_messages ADD COLUMN xml_count INTEGER NOT NULL DEFAULT 0"
                )
            self._conn.execute(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS idx_chat_sessions_active_project_root
                    ON chat_sessions (project_root) WHERE project_root != '' AND archived = 0
                """
            )
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS api_tokens (
                    token_id TEXT PRIMARY KEY,
                    token_hash TEXT UNIQUE NOT NULL,
                    label TEXT NOT NULL,
                    scopes_json TEXT NOT NULL,
                    created_by TEXT NOT NULL,
                    created_at INTEGER NOT NULL,
                    last_used_at INTEGER,
                    revoked_at INTEGER
                );
                CREATE TABLE IF NOT EXISTS relay_turns (
                    turn_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
                    user_message_id TEXT NOT NULL,
                    assistant_message_id TEXT NOT NULL DEFAULT '',
                    sender TEXT NOT NULL,
                    status TEXT NOT NULL,
                    gate_state TEXT NOT NULL DEFAULT '',
                    error TEXT NOT NULL DEFAULT '',
                    created_at INTEGER NOT NULL,
                    finished_at INTEGER
                );
                CREATE INDEX IF NOT EXISTS idx_relay_turns_session_created
                    ON relay_turns (session_id, created_at);
                CREATE TABLE IF NOT EXISTS relay_handoffs (
                    handoff_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
                    message_id TEXT NOT NULL,
                    project_root TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    status TEXT NOT NULL,
                    inbox_path TEXT NOT NULL DEFAULT '',
                    approved_by_message_id TEXT NOT NULL DEFAULT '',
                    error TEXT NOT NULL DEFAULT '',
                    created_at INTEGER NOT NULL,
                    acked_at INTEGER
                );
                CREATE INDEX IF NOT EXISTS idx_relay_handoffs_session_created
                    ON relay_handoffs (session_id, created_at);
                """
            )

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
            "project_root": row["project_root"] if "project_root" in row.keys() else "",
            "project_slug": row["project_slug"] if "project_slug" in row.keys() else "",
            "relay_mode": row["relay_mode"] if "relay_mode" in row.keys() else "manual",
            "hands_target": json.loads(
                (row["hands_target_json"] if "hands_target_json" in row.keys() else "{}") or "{}"
            ),
            "relay_paused": bool(row["relay_paused"]) if "relay_paused" in row.keys() else False,
            "relay_pause_reason": (
                str(row["relay_pause_reason"] or "") if "relay_pause_reason" in row.keys() else ""
            ),
            "auto_hotfix_rounds": (
                int(row["auto_hotfix_rounds"] or 0) if "auto_hotfix_rounds" in row.keys() else 0
            ),
            "last_diff_hashes": _parse_hash_list(
                row["last_diff_hashes_json"] if "last_diff_hashes_json" in row.keys() else "[]"
            ),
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
            "sender": row["sender"] if "sender" in row.keys() else "manager",
            "gate_state": row["gate_state"] if "gate_state" in row.keys() else "",
            "xml_count": int(row["xml_count"]) if "xml_count" in row.keys() else 0,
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
        project_root: str = "",
        project_slug: str = "",
        relay_mode: str = "manual",
        hands_target: dict[str, Any] | None = None,
        force_rebind: bool = False,
    ) -> dict[str, Any]:
        now = self._clock.now_epoch_ms()
        sid = session_id or f"chat_{uuid.uuid4().hex[:12]}"
        clean_title = (title or "").strip() or f"{harness} chat"
        opts_json = json.dumps(config_options or [], ensure_ascii=False)
        sel_json = json.dumps(selected_config or {}, ensure_ascii=False)
        meta_json = json.dumps(meta or {}, ensure_ascii=False)
        root = project_root or ""
        slug = project_slug or ""
        mode = relay_mode or "manual"
        target_json = json.dumps(hands_target or {}, ensure_ascii=False)
        with self._lock, self._conn:
            if root:
                self._enforce_project_binding_locked(sid, root, force_rebind=force_rebind)
            self._conn.execute(
                """
                INSERT INTO chat_sessions
                    (session_id, harness, title, acp_session_id, config_options_json,
                     selected_config_json, meta_json, project_root, project_slug,
                     relay_mode, hands_target_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    sid,
                    harness,
                    clean_title,
                    acp_session_id,
                    opts_json,
                    sel_json,
                    meta_json,
                    root,
                    slug,
                    mode,
                    target_json,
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
        project_root: str | None = None,
        project_slug: str | None = None,
        relay_mode: str | None = None,
        hands_target: dict[str, Any] | None = None,
        force_rebind: bool = False,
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
            new_root = row["project_root"] if project_root is None else project_root
            new_slug = row["project_slug"] if project_slug is None else project_slug
            new_mode = row["relay_mode"] if relay_mode is None else relay_mode
            if hands_target is None:
                new_target = row["hands_target_json"]
            else:
                new_target = json.dumps(hands_target, ensure_ascii=False)
            # Empty project_root unbinds the session and resets relay defaults unless overridden.
            new_paused = int(row["relay_paused"]) if "relay_paused" in row.keys() else 0
            new_pause_reason = (
                str(row["relay_pause_reason"] or "") if "relay_pause_reason" in row.keys() else ""
            )
            new_rounds = (
                int(row["auto_hotfix_rounds"] or 0) if "auto_hotfix_rounds" in row.keys() else 0
            )
            new_hashes = (
                str(row["last_diff_hashes_json"] or "[]")
                if "last_diff_hashes_json" in row.keys()
                else "[]"
            )
            if project_root is not None and project_root == "":
                new_root = ""
                if project_slug is None:
                    new_slug = ""
                if relay_mode is None:
                    new_mode = "manual"
                # Unbind also clears the pause kill switch and auto-loop history.
                new_paused = 0
                new_pause_reason = ""
                new_rounds = 0
                new_hashes = "[]"
            elif new_root and new_archived == 0:
                self._enforce_project_binding_locked(
                    session_id, new_root, force_rebind=force_rebind
                )
            self._conn.execute(
                """
                UPDATE chat_sessions
                SET title = ?, acp_session_id = ?, config_options_json = ?,
                    selected_config_json = ?, meta_json = ?, pinned = ?, archived = ?,
                    project_root = ?, project_slug = ?, relay_mode = ?, hands_target_json = ?,
                    relay_paused = ?, relay_pause_reason = ?, auto_hotfix_rounds = ?,
                    last_diff_hashes_json = ?, updated_at = ?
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
                    new_root,
                    new_slug,
                    new_mode,
                    new_target,
                    new_paused,
                    new_pause_reason,
                    new_rounds,
                    new_hashes,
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
        sender: str = "manager",
        gate_state: str = "",
        xml_count: int = 0,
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
                     sender, gate_state, xml_count, created_seq, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    mid,
                    session_id,
                    role,
                    content,
                    thoughts,
                    json.dumps(pastes_meta, ensure_ascii=False),
                    sender or "manager",
                    gate_state or "",
                    int(xml_count or 0),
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

    def _enforce_project_binding_locked(
        self, session_id: str, project_root: str, *, force_rebind: bool
    ) -> None:
        """Keep one active session per project_root. Caller already holds the store lock."""
        existing = self._conn.execute(
            """
            SELECT session_id FROM chat_sessions
            WHERE project_root = ? AND archived = 0 AND session_id != ?
            """,
            (project_root, session_id),
        ).fetchone()
        if existing is None:
            return
        existing_id = str(existing["session_id"])
        if not force_rebind:
            raise ProjectBindingConflictError(existing_id)
        # Unbind the previous owner inside the same transaction.
        self._conn.execute(
            """
            UPDATE chat_sessions
            SET project_root = '', project_slug = '', relay_mode = 'manual'
            WHERE session_id = ?
            """,
            (existing_id,),
        )

    def get_message(self, message_id: str) -> dict[str, Any] | None:
        """Return one chat message by id."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM chat_messages WHERE message_id = ?", (message_id,)
            ).fetchone()
        return self._row_to_message(row) if row else None

    def list_bound_projects(self) -> list[dict[str, Any]]:
        """Return active sessions that currently own a project_root."""
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT * FROM chat_sessions
                WHERE project_root != '' AND archived = 0
                ORDER BY updated_at DESC
                """
            ).fetchall()
        return [self._row_to_session(r) for r in rows]

    def resolve_project_session(self, project_root: str) -> dict[str, Any] | None:
        """Return the active session bound to project_root, if any."""
        with self._lock:
            row = self._conn.execute(
                """
                SELECT * FROM chat_sessions
                WHERE project_root = ? AND archived = 0
                """,
                (project_root,),
            ).fetchone()
        return self._row_to_session(row) if row else None

    def create_api_token(
        self,
        *,
        token_hash: str,
        label: str,
        scopes: list[str],
        created_by: str,
        token_id: str | None = None,
    ) -> dict[str, Any]:
        """Persist a hashed API token. The raw secret is never stored."""
        now = self._clock.now_epoch_ms()
        tid = token_id or f"tok_{uuid.uuid4().hex[:12]}"
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT INTO api_tokens
                    (token_id, token_hash, label, scopes_json, created_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (tid, token_hash, label, json.dumps(list(scopes), ensure_ascii=False), created_by, now),
            )
        return {
            "token_id": tid,
            "label": label,
            "scopes": list(scopes),
            "created_by": created_by,
            "created_at": now,
            "last_used_at": None,
            "revoked_at": None,
        }

    def list_api_tokens(self) -> list[dict[str, Any]]:
        """List API tokens without exposing token_hash."""
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT token_id, label, scopes_json, created_by, created_at, last_used_at, revoked_at
                FROM api_tokens
                ORDER BY created_at DESC
                """
            ).fetchall()
        out: list[dict[str, Any]] = []
        for row in rows:
            out.append(
                {
                    "token_id": row["token_id"],
                    "label": row["label"],
                    "scopes": json.loads(row["scopes_json"] or "[]"),
                    "created_by": row["created_by"],
                    "created_at": row["created_at"],
                    "last_used_at": row["last_used_at"],
                    "revoked_at": row["revoked_at"],
                }
            )
        return out

    def verify_api_token(self, token_hash: str) -> dict[str, Any] | None:
        """Return an unrevoked token row and throttle last_used_at writes to 60s."""
        now = self._clock.now_epoch_ms()
        with self._lock, self._conn:
            row = self._conn.execute(
                "SELECT * FROM api_tokens WHERE token_hash = ?", (token_hash,)
            ).fetchone()
            if row is None or row["revoked_at"] is not None:
                return None
            last_used = row["last_used_at"]
            if last_used is None or now - int(last_used) >= LAST_USED_THROTTLE_MS:
                self._conn.execute(
                    "UPDATE api_tokens SET last_used_at = ? WHERE token_id = ?",
                    (now, row["token_id"]),
                )
                last_used = now
            return {
                "token_id": row["token_id"],
                "label": row["label"],
                "scopes": json.loads(row["scopes_json"] or "[]"),
                "created_by": row["created_by"],
                "created_at": row["created_at"],
                "last_used_at": last_used,
                "revoked_at": row["revoked_at"],
            }

    def revoke_api_token(self, token_id: str) -> bool:
        """Mark a token revoked. Returns False when the id is unknown."""
        now = self._clock.now_epoch_ms()
        with self._lock, self._conn:
            cur = self._conn.execute(
                """
                UPDATE api_tokens
                SET revoked_at = ?
                WHERE token_id = ? AND revoked_at IS NULL
                """,
                (now, token_id),
            )
        return cur.rowcount > 0

    def create_relay_turn(
        self,
        *,
        session_id: str,
        user_message_id: str,
        sender: str,
        status: str = "running",
        turn_id: str | None = None,
    ) -> dict[str, Any]:
        """Insert a relay turn row for one prompt."""
        now = self._clock.now_epoch_ms()
        tid = turn_id or f"turn_{uuid.uuid4().hex[:12]}"
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT INTO relay_turns
                    (turn_id, session_id, user_message_id, sender, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (tid, session_id, user_message_id, sender, status, now),
            )
        return self.get_relay_turn(tid) or {}

    def update_relay_turn(
        self,
        turn_id: str,
        *,
        assistant_message_id: str | None = None,
        status: str | None = None,
        gate_state: str | None = None,
        error: str | None = None,
        finished: bool = False,
    ) -> dict[str, Any] | None:
        """Update turn status after the assistant reply or an error."""
        now = self._clock.now_epoch_ms()
        with self._lock, self._conn:
            row = self._conn.execute(
                "SELECT * FROM relay_turns WHERE turn_id = ?", (turn_id,)
            ).fetchone()
            if row is None:
                return None
            self._conn.execute(
                """
                UPDATE relay_turns
                SET assistant_message_id = ?, status = ?, gate_state = ?, error = ?, finished_at = ?
                WHERE turn_id = ?
                """,
                (
                    assistant_message_id
                    if assistant_message_id is not None
                    else row["assistant_message_id"],
                    status if status is not None else row["status"],
                    gate_state if gate_state is not None else row["gate_state"],
                    error if error is not None else row["error"],
                    now if finished else row["finished_at"],
                    turn_id,
                ),
            )
        return self.get_relay_turn(turn_id)

    def get_relay_turn(self, turn_id: str) -> dict[str, Any] | None:
        """Return one relay turn."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM relay_turns WHERE turn_id = ?", (turn_id,)
            ).fetchone()
        return dict(row) if row else None

    def set_relay_paused(
        self,
        session_id: str,
        paused: bool,
        reason: str = "",
        *,
        reset_loop: bool = False,
    ) -> dict[str, Any] | None:
        """Atomically set or clear the relay pause kill switch."""
        now = self._clock.now_epoch_ms()
        with self._lock, self._conn:
            row = self._conn.execute(
                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
            if row is None:
                return None
            # Resume clears the stored reason; pause keeps the operator or guard text.
            next_reason = str(reason or "") if paused else ""
            rounds = int(row["auto_hotfix_rounds"] or 0) if "auto_hotfix_rounds" in row.keys() else 0
            hashes = (
                str(row["last_diff_hashes_json"] or "[]")
                if "last_diff_hashes_json" in row.keys()
                else "[]"
            )
            if reset_loop:
                rounds = 0
                hashes = "[]"
            self._conn.execute(
                """
                UPDATE chat_sessions
                SET relay_paused = ?, relay_pause_reason = ?, auto_hotfix_rounds = ?,
                    last_diff_hashes_json = ?, updated_at = ?
                WHERE session_id = ?
                """,
                (1 if paused else 0, next_reason, rounds, hashes, now, session_id),
            )
            updated = self._conn.execute(
                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
        return self._row_to_session(updated) if updated else None

    def reset_relay_loop(self, session_id: str) -> dict[str, Any] | None:
        """Clear hotfix rounds and diff-hash history without changing pause state."""
        now = self._clock.now_epoch_ms()
        with self._lock, self._conn:
            row = self._conn.execute(
                "SELECT session_id FROM chat_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
            if row is None:
                return None
            self._conn.execute(
                """
                UPDATE chat_sessions
                SET auto_hotfix_rounds = 0, last_diff_hashes_json = '[]', updated_at = ?
                WHERE session_id = ?
                """,
                (now, session_id),
            )
            updated = self._conn.execute(
                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
        return self._row_to_session(updated) if updated else None

    def record_hotfix_round(
        self,
        session_id: str,
        fingerprint: str,
        *,
        max_rounds: int = 3,
        spin_count: int = 3,
    ) -> dict[str, Any] | None:
        """Increment the auto-hotfix counter and pause when the round cap is exceeded.

        ``last_diff_hashes_json`` stays owned by ``record_diff_hash`` so interleaved
        hotfix exports cannot break consecutive ack diff-hash tracking. The allowed
        auto loop is rounds 1..max_rounds; the next attempt pauses. ``fingerprint``
        and ``spin_count`` are accepted for call-site symmetry with the diff-hash
        guard; identical hotfix XML within the allowed rounds must still export.
        """
        _ = spin_count
        _ = fingerprint
        now = self._clock.now_epoch_ms()
        with self._lock, self._conn:
            row = self._conn.execute(
                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
            if row is None:
                return None
            current = int(row["auto_hotfix_rounds"] or 0) if "auto_hotfix_rounds" in row.keys() else 0
            next_rounds = current + 1
            halted = next_rounds > max(int(max_rounds), 0)
            reason = ""
            paused = int(row["relay_paused"] or 0) if "relay_paused" in row.keys() else 0
            pause_reason = (
                str(row["relay_pause_reason"] or "") if "relay_pause_reason" in row.keys() else ""
            )
            if halted:
                reason = f"auto hotfix loop halted after {max_rounds} rounds"
                paused = 1
                pause_reason = reason
            self._conn.execute(
                """
                UPDATE chat_sessions
                SET auto_hotfix_rounds = ?, relay_paused = ?,
                    relay_pause_reason = ?, updated_at = ?
                WHERE session_id = ?
                """,
                (
                    next_rounds,
                    paused,
                    pause_reason,
                    now,
                    session_id,
                ),
            )
            updated = self._conn.execute(
                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
        session = self._row_to_session(updated) if updated else None
        if session is None:
            return None
        return {
            **session,
            "halted": halted,
            "reason": reason,
            "rounds": next_rounds,
        }

    def record_diff_hash(
        self,
        session_id: str,
        diff_hash: str,
        *,
        spin_count: int = 3,
    ) -> dict[str, Any] | None:
        """Append one diff hash and pause when the trailing hashes spin."""
        now = self._clock.now_epoch_ms()
        clean = str(diff_hash or "").strip()
        with self._lock, self._conn:
            row = self._conn.execute(
                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
            if row is None:
                return None
            hashes = _parse_hash_list(
                row["last_diff_hashes_json"] if "last_diff_hashes_json" in row.keys() else "[]"
            )
            if clean:
                hashes.append(clean)
                hashes = hashes[-MAX_DIFF_HASH_HISTORY:]
            spin = _trailing_identical(hashes, max(int(spin_count), 1))
            paused = int(row["relay_paused"] or 0) if "relay_paused" in row.keys() else 0
            pause_reason = (
                str(row["relay_pause_reason"] or "") if "relay_pause_reason" in row.keys() else ""
            )
            reason = ""
            if spin:
                reason = "diff hash spin detected"
                paused = 1
                pause_reason = reason
            self._conn.execute(
                """
                UPDATE chat_sessions
                SET last_diff_hashes_json = ?, relay_paused = ?, relay_pause_reason = ?,
                    updated_at = ?
                WHERE session_id = ?
                """,
                (json.dumps(hashes, ensure_ascii=False), paused, pause_reason, now, session_id),
            )
            updated = self._conn.execute(
                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
        session = self._row_to_session(updated) if updated else None
        if session is None:
            return None
        return {
            **session,
            "spin_detected": spin,
            "reason": reason,
        }

    def create_relay_handoff(
        self,
        *,
        session_id: str,
        message_id: str,
        project_root: str,
        kind: str,
        status: str = "exported",
        inbox_path: str = "",
        approved_by_message_id: str = "",
        error: str = "",
        handoff_id: str | None = None,
    ) -> dict[str, Any]:
        """Persist one exported or failed relay handoff."""
        now = self._clock.now_epoch_ms()
        hid = handoff_id or f"hoff_{uuid.uuid4().hex[:12]}"
        with self._lock, self._conn:
            self._conn.execute(
                """
                INSERT INTO relay_handoffs
                    (handoff_id, session_id, message_id, project_root, kind, status,
                     inbox_path, approved_by_message_id, error, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    hid,
                    session_id,
                    message_id,
                    project_root,
                    kind,
                    status,
                    inbox_path,
                    approved_by_message_id,
                    error,
                    now,
                ),
            )
        return self.get_relay_handoff(hid) or {}

    def list_relay_handoffs(self, session_id: str) -> list[dict[str, Any]]:
        """List handoffs for one session, newest first."""
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT * FROM relay_handoffs
                WHERE session_id = ?
                ORDER BY created_at DESC
                """,
                (session_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_active_relay_handoff(self, session_id: str) -> dict[str, Any] | None:
        """Return the newest unacknowledged delivered or exported relay handoff.

        ``GET /api/sessions/{id}`` and ``GET /api/sessions/{id}/relay`` use this
        row to hydrate the harness-agnostic Hands Working lamp after a reload or
        session switch. The query needs no schema migration and no harness poll.
        """
        # Latest open handoff whose delivery started and has not yet been acked.
        with self._lock:
            row = self._conn.execute(
                """
                SELECT * FROM relay_handoffs
                WHERE session_id = ?
                  AND status IN ('delivered', 'exported')
                  AND acked_at IS NULL
                ORDER BY created_at DESC, rowid DESC
                LIMIT 1
                """,
                (session_id,),
            ).fetchone()
        # Reuse the same dict(row) conversion as list_relay_handoffs.
        return dict(row) if row else None

    def get_relay_handoff(self, handoff_id: str) -> dict[str, Any] | None:
        """Return one relay handoff."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM relay_handoffs WHERE handoff_id = ?", (handoff_id,)
            ).fetchone()
        return dict(row) if row else None

    def find_relay_handoff_for_message(
        self, session_id: str, message_id: str
    ) -> dict[str, Any] | None:
        """Return the newest non-failed relay handoff for one session message.

        ``POST /api/sessions/{sid}/relay/export`` uses this lookup so a retry of
        the same ``(session_id, message_id)`` reuses the existing ``hoff_*.xml``
        instead of minting a second handoff or incrementing ``auto_hotfix_rounds``
        again. Rows with ``status = 'failed'`` are ignored so a failed write does
        not block a clean retry. Returns ``None`` when no matching row exists.
        """
        with self._lock:
            row = self._conn.execute(
                """
                SELECT * FROM relay_handoffs
                WHERE session_id = ? AND message_id = ? AND status != 'failed'
                ORDER BY created_at DESC, rowid DESC
                LIMIT 1
                """,
                (session_id, message_id),
            ).fetchone()
        # Same dict(row) conversion as get_relay_handoff; no separate row helper exists.
        return dict(row) if row is not None else None

    def ack_relay_handoff(
        self, handoff_id: str, *, status: str, error: str = ""
    ) -> dict[str, Any] | None:
        """Mark a handoff acked or failed."""
        now = self._clock.now_epoch_ms()
        with self._lock, self._conn:
            row = self._conn.execute(
                "SELECT * FROM relay_handoffs WHERE handoff_id = ?", (handoff_id,)
            ).fetchone()
            if row is None:
                return None
            self._conn.execute(
                """
                UPDATE relay_handoffs
                SET status = ?, error = ?, acked_at = ?
                WHERE handoff_id = ?
                """,
                (status, error, now, handoff_id),
            )
        return self.get_relay_handoff(handoff_id)
