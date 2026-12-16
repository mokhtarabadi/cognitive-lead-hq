# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""Read saved CLI transcripts without spawning a live resume.

Agy stores protobuf steps in SQLite. Grok stores chat_history.jsonl.
OpenCode session export is JSON. None of these readers start the CLI TUI.
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

_SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{7,127}$")
_UUIDISH = re.compile(r"^[0-9a-f-]{16,}$", re.I)
_MODELISH = re.compile(
    r"(?:gemini|claude|grok|gpt|opus|sonnet)[a-z0-9.+_-]{0,40}", re.I
)
_MAX_TURNS = 60
_MAX_CHARS = 8000
_EFFORTS = ("none", "low", "medium", "high", "xhigh", "max")


def safe_cli_id(value: str) -> bool:
    """Reject ids that could escape a directory lookup."""
    return bool(_SAFE_ID.match(value or ""))


def _clip(text: str) -> str:
    text = text.strip()
    if len(text) <= _MAX_CHARS:
        return text
    return text[: _MAX_CHARS - 3].rstrip() + "..."


def _proto_strings(buf: bytes, depth: int = 0) -> list[tuple[int, str]]:
    """Pull printable length-delimited fields out of a protobuf blob."""
    found: list[tuple[int, str]] = []
    index = 0
    length = len(buf)

    def varint() -> int:
        nonlocal index
        number = 0
        shift = 0
        while index < length:
            byte = buf[index]
            index += 1
            number |= (byte & 0x7F) << shift
            if not byte & 0x80:
                return number
            shift += 7
            if shift > 35:
                raise ValueError("varint")
        raise ValueError("eof")

    try:
        while index < length:
            key = varint()
            field = key >> 3
            wire = key & 7
            if field == 0 or wire not in (0, 1, 2, 5):
                break
            if wire == 0:
                varint()
            elif wire == 1:
                index += 8
            elif wire == 5:
                index += 4
            else:
                size = varint()
                chunk = buf[index : index + size]
                index += size
                if len(chunk) != size:
                    break
                try:
                    text = chunk.decode("utf-8")
                except UnicodeDecodeError:
                    text = ""
                if text and all(char.isprintable() or char in "\n\t" for char in text):
                    found.append((field, text))
                elif depth < 3 and size > 4:
                    found.extend(_proto_strings(chunk, depth + 1))
    except ValueError:
        return found
    return found


def _usable_text(text: str) -> bool:
    cleaned = text.strip()
    if len(cleaned) < 2 or cleaned.startswith(("{", "call_", "file:")):
        return False
    if _UUIDISH.match(cleaned):
        return False
    if "/" in cleaned and " " not in cleaned:
        return False
    return True


def _best(pairs: list[tuple[int, str]], fields: tuple[int, ...]) -> str:
    ranked = [text.strip() for field, text in pairs if field in fields and _usable_text(text)]
    if not ranked:
        ranked = [text.strip() for _, text in pairs if _usable_text(text)]
    if not ranked:
        return ""
    return max(ranked, key=len)


def parse_agy_steps(steps: list[tuple[int, bytes]]) -> dict:
    """Turn agy step rows into user and assistant bubbles and a model id."""
    turns: list[dict] = []
    model = ""
    for step_type, payload in steps:
        pairs = _proto_strings(payload or b"")
        if step_type in {14, 101}:
            text = _best(pairs, (2, 1))
            role = "user"
        elif step_type == 15:
            text = _best(pairs, (3, 1, 8))
            role = "assistant"
        else:
            continue
        if not text:
            continue
        if turns and turns[-1]["role"] == role and turns[-1]["text"] == text:
            continue
        turns.append({"role": role, "text": _clip(text)})
    return {"turns": turns[-_MAX_TURNS:], "model": model, "variant": "", "usage": {}, "context_window": None, "note": ""}


def read_agy_transcript(db_path: Path) -> dict:
    """Read one agy conversation database in read-only mode."""
    if not db_path.is_file():
        return {"turns": [], "model": "", "variant": "", "usage": {}, "context_window": None, "note": "conversation file is missing"}
    uri = f"file:{db_path}?mode=ro"
    try:
        connection = sqlite3.connect(uri, uri=True, timeout=1.0)
    except sqlite3.Error as exc:
        return {"turns": [], "model": "", "variant": "", "usage": {}, "context_window": None, "note": f"conversation database is busy: {exc}"}
    try:
        rows = connection.execute(
            """SELECT step_type, step_payload FROM steps
               WHERE step_type IN (14, 15, 101) AND length(step_payload) < 200000
               ORDER BY idx ASC"""
        ).fetchall()
        blob_rows = connection.execute(
            "SELECT data FROM gen_metadata WHERE length(data) < 8000"
        ).fetchall()
    except sqlite3.Error as exc:
        return {"turns": [], "model": "", "variant": "", "usage": {}, "context_window": None, "note": f"conversation database is unreadable: {exc}"}
    finally:
        connection.close()
    parsed = parse_agy_steps([(int(step_type), payload or b"") for step_type, payload in rows])
    for (blob,) in blob_rows:
        for _, text in _proto_strings(blob or b""):
            match = _MODELISH.search(text)
            if match:
                parsed["model"] = match.group(0)
                break
        if parsed["model"]:
            break
    if not parsed["turns"] and not parsed["note"]:
        parsed["note"] = "No readable messages in this saved chat."
    return parsed


def parse_grok_chat(text: str) -> list[dict]:
    """Parse grok chat_history.jsonl into user and assistant turns."""
    turns: list[dict] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(obj, dict):
            continue
        role = str(obj.get("type") or "")
        if role not in {"user", "assistant"}:
            continue
        content = obj.get("content")
        parts: list[str] = []
        if isinstance(content, str):
            parts.append(content)
        elif isinstance(content, list):
            for item in content:
                if isinstance(item, str):
                    parts.append(item)
                elif isinstance(item, dict) and isinstance(item.get("text"), str):
                    parts.append(item["text"])
        body = _clip("\n".join(part for part in parts if part.strip()))
        if body:
            turns.append({"role": role, "text": body})
    return turns[-_MAX_TURNS:]


def read_grok_transcript(session_dir: Path) -> dict:
    """Read chat_history.jsonl plus summary.json and usage.json beside it."""
    history = session_dir / "chat_history.jsonl"
    if not history.is_file():
        return {"turns": [], "model": "", "variant": "", "usage": {}, "context_window": None, "note": "conversation file is missing"}
    turns = parse_grok_chat(history.read_text(encoding="utf-8", errors="replace"))
    model = ""
    variant = ""
    summary_path = session_dir / "summary.json"
    if summary_path.is_file():
        try:
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            summary = {}
        if isinstance(summary, dict):
            model = str(summary.get("current_model_id") or "")
            variant = str(summary.get("reasoning_effort") or "")
    usage: dict = {}
    usage_path = session_dir / "usage.json"
    if usage_path.is_file():
        try:
            raw = json.loads(usage_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            raw = {}
        session = raw.get("session") if isinstance(raw, dict) else None
        if isinstance(session, dict):
            usage = {
                "input": session.get("inputTokens"),
                "output": session.get("outputTokens"),
                "total": session.get("totalTokens"),
                "reasoning": session.get("reasoningTokens"),
            }
    note = "" if turns else "No readable messages in this saved chat."
    return {
        "turns": turns,
        "model": model,
        "variant": variant,
        "usage": usage,
        "context_window": None,
        "note": note,
    }


def find_grok_session_dir(root: Path, session_id: str) -> Path | None:
    """Find a grok session directory by id without following symlinks."""
    if not safe_cli_id(session_id) or not root.is_dir():
        return None
    for child in root.iterdir():
        if not child.is_dir() or child.is_symlink():
            continue
        candidate = child / session_id
        if candidate.is_dir() and not candidate.is_symlink():
            return candidate
    return None


def parse_opencode_export(data: dict) -> dict:
    """Pull user and assistant text, model, variant, and token totals from an export."""
    info = data.get("info") if isinstance(data.get("info"), dict) else {}
    model_info = info.get("model") if isinstance(info.get("model"), dict) else {}
    model_id = str(model_info.get("id") or "")
    provider = str(model_info.get("providerID") or "")
    model = f"{provider}/{model_id}" if provider and model_id else model_id
    variant = str(model_info.get("variant") or "")
    tokens = info.get("tokens") if isinstance(info.get("tokens"), dict) else {}
    usage = {
        "input": tokens.get("input"),
        "output": tokens.get("output"),
        "reasoning": tokens.get("reasoning"),
    }
    turns: list[dict] = []
    for message in data.get("messages") or []:
        if not isinstance(message, dict):
            continue
        role = str(message.get("type") or "")
        if role not in {"user", "assistant"}:
            continue
        text = message.get("text") if isinstance(message.get("text"), str) else ""
        if not text.strip():
            chunks: list[str] = []
            for part in message.get("content") or []:
                if isinstance(part, dict) and part.get("type") == "text" and isinstance(part.get("text"), str):
                    chunks.append(part["text"])
            text = "\n".join(chunks)
        body = _clip(text)
        if body:
            turns.append({"role": role, "text": body})
    note = "" if turns else "No readable messages in this saved chat."
    return {
        "turns": turns[-_MAX_TURNS:],
        "model": model,
        "variant": variant,
        "usage": usage,
        "context_window": None,
        "note": note,
    }


def parse_grok_session_table(text: str) -> list[dict]:
    """Parse `grok sessions list` rows into import records."""
    rows: list[dict] = []
    for line in text.splitlines():
        match = re.match(
            r"^([0-9a-f-]{8,})\s+(\d{4}-\d{2}-\d{2})\s+(\d{4}-\d{2}-\d{2})\s+(\S+)\s+(.*)$",
            line.strip(),
            re.I,
        )
        if not match:
            continue
        title = match.group(5).strip()
        if title in {"", "(no summary)", "(no label)"}:
            title = "Grok session"
        rows.append(
            {
                "conversation_id": match.group(1),
                "title": title,
                "modified": match.group(3),
                "active": False,
                "runner": "grok-brain",
            }
        )
    return rows


def parse_opencode_session_list(data: object) -> list[dict]:
    """Parse `opencode session list --format json`."""
    if not isinstance(data, list):
        return []
    rows: list[dict] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        session_id = str(item.get("id") or "")
        if not safe_cli_id(session_id):
            continue
        title = str(item.get("title") or "OpenCode session")
        rows.append(
            {
                "conversation_id": session_id,
                "title": title,
                "modified": str(item.get("updated") or ""),
                "active": False,
                "runner": "oc-brain",
            }
        )
    return rows


def parse_agy_usage(data: dict) -> list[dict]:
    """Flatten `agy usage --json` quota groups into rows with a remaining percent."""
    command = data.get("command") if isinstance(data.get("command"), dict) else {}
    payload = command.get("data") if isinstance(command.get("data"), dict) else {}
    groups = payload.get("groups") if isinstance(payload.get("groups"), list) else []
    rows: list[dict] = []
    for group in groups:
        if not isinstance(group, dict):
            continue
        for bucket in group.get("buckets") or []:
            if not isinstance(bucket, dict):
                continue
            fraction = bucket.get("remaining_fraction")
            percent = None
            if isinstance(fraction, (int, float)):
                percent = max(0, min(100, int(round(float(fraction) * 100))))
            rows.append(
                {
                    "group": str(group.get("name") or ""),
                    "name": str(bucket.get("name") or ""),
                    "window": str(bucket.get("window") or ""),
                    "remaining_percent": percent,
                    "reset_time": str(bucket.get("reset_time") or ""),
                }
            )
    return rows


def allowed_variant(runner: str, variant: str) -> bool:
    """Variants are effort names. OpenCode also accepts the word max."""
    if not variant:
        return True
    if runner == "oc-brain":
        return variant in _EFFORTS
    if runner == "agy-brain":
        return variant in _EFFORTS
    if runner == "grok-brain":
        return variant in {"low", "medium", "high"}
    return False
