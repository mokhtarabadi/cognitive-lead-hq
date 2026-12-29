# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""Loopback ACP stdio client bridge for zero-tool cognitive-brain harnesses."""

from __future__ import annotations

import asyncio
import os
import re
import shutil
from contextlib import AsyncExitStack
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Awaitable, Callable

import acp
import acp.schema as s

MAX_RESOURCE_CHUNK_BYTES = 64 * 1024
MAX_SINGLE_TURN_PASTE_BYTES = 128 * 1024

ACP_CHAT_OPENUI_PREFERENCE = (
    "[Explicit Manager Request — Brain ACP Chat UI only; satisfies HQ Chat Boundary for this web chat only; "
    "never overrides ZAC, approval gates, or plain-text-only requests]\n"
    "I explicitly request OpenUI output in this Brain ACP Chat panel. For every substantive reply "
    "(plans, blueprints, audits, comparisons, QA/code reviews, status updates, or structured explanations), "
    "combine:\n"
    "1. Concise technical Markdown prose,\n"
    "2. At least one valid fenced ```openui-lang block starting with `root = Stack([...])` "
    "(using OpenUI Lang 1.0 positional syntax: CardHeader, KeyValue, Table/Col, BarChart/LineChart, "
    "Callout, Steps, Tag) for structured summaries, KPIs, tables, and checklists,\n"
    "3. Optional fenced ```mermaid diagrams (`flowchart`, `sequenceDiagram`, `erDiagram`) for flows and architecture,\n"
    "4. Verbatim fenced ```xml blocks whenever emitting Hands tasks.\n"
    "For trivial acknowledgements or explicit plain-text-only requests, follow the request directly."
)

ACP_CHAT_OPENUI_REMINDER = (
    "[Brain ACP Chat: Manager explicitly requests OpenUI Lang (```openui-lang with `root = Stack([...])`) "
    "+ Markdown/Mermaid/XML for substantive replies.]"
)

# Option O1: inject relay courier prose at runtime for assisted/auto sessions.
# Editing system-prompt.md would change every manual courier session and
# is outside this viewer's prompt-file boundary. Session-scoped injection keeps
# human approval gates intact while stopping copy-paste ferry instructions.
ACP_CHAT_RELAY_AUTO_DIRECTIVE = (
    "[Brain ACP Chat Relay Active: Automated inbox/tmux delivery is enabled for this session. "
    "Do NOT ask the Manager to manually copy-paste XML blocks, discovery reports, or QA/review prompts. "
    "Keep all human approval gates intact: stop for explicit Manager 'Approved' before emitting implementation XML, "
    "and stop for explicit Manager 'Approved for closure' before emitting closure XML.]"
)


def apply_relay_mode_directive(text: str, relay_mode: str | None = None) -> str:
    """Prepend the relay directive for assisted/auto non-slash prompts.

    Manual sessions, omitted mode, slash commands, and text that already
    contains the directive are returned unchanged so ACP slash parsing and
    duplicate injection stay safe.
    """
    payload = text if isinstance(text, str) else ""
    mode = str(relay_mode or "manual")
    if mode not in ("assisted", "auto"):
        return payload
    if payload.lstrip().startswith("/"):
        return payload
    if ACP_CHAT_RELAY_AUTO_DIRECTIVE in payload:
        return payload
    if not payload:
        return ACP_CHAT_RELAY_AUTO_DIRECTIVE
    return ACP_CHAT_RELAY_AUTO_DIRECTIVE + "\n" + payload


def _dump_obj(obj: Any) -> dict[str, Any]:
    """Safely convert a Pydantic model or dict into a plain JSON-serializable dict."""
    if obj is None:
        return {}
    if isinstance(obj, dict):
        return dict(obj)
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json", by_alias=True, exclude_none=True)
    return {}


def _chunk_utf8_text(text: str, max_bytes: int = MAX_RESOURCE_CHUNK_BYTES) -> list[str]:
    """Split text into UTF-8-safe chunks each <= max_bytes, preferring line boundaries.

    Preserves exact content: ''.join(_chunk_utf8_text(text, max_bytes)) == text.
    """
    if not text:
        return []
    if max_bytes < 4:
        raise ValueError("max_bytes must be at least 4 to hold any UTF-8 scalar value")
    if len(text.encode("utf-8")) <= max_bytes:
        return [text]

    chunks: list[str] = []
    buf: list[str] = []
    buf_bytes = 0

    def _flush() -> None:
        nonlocal buf_bytes
        if buf:
            chunks.append("".join(buf))
            buf.clear()
            buf_bytes = 0

    for line in text.splitlines(keepends=True):
        line_bytes = len(line.encode("utf-8"))
        if line_bytes <= max_bytes:
            if buf_bytes + line_bytes > max_bytes:
                _flush()
            buf.append(line)
            buf_bytes += line_bytes
            continue

        # Single line exceeds max_bytes: split on UTF-8 character boundaries.
        _flush()
        char_buf: list[str] = []
        char_bytes = 0
        for ch in line:
            ch_len = len(ch.encode("utf-8"))
            if char_bytes + ch_len > max_bytes:
                chunks.append("".join(char_buf))
                char_buf.clear()
                char_bytes = 0
            char_buf.append(ch)
            char_bytes += ch_len
        if char_buf:
            chunks.append("".join(char_buf))

    _flush()
    return chunks


def _build_paste_batches(pastes: list[dict[str, str]] | None) -> list[list[Any]]:
    """Group paste resource blocks into turn batches each <= MAX_SINGLE_TURN_PASTE_BYTES."""
    items: list[tuple[int, Any]] = []
    for item in pastes or []:
        pid = str(item.get("id") or "paste")
        body = str(item.get("text") or "")
        if not body:
            continue
        chunks = _chunk_utf8_text(body, MAX_RESOURCE_CHUNK_BYTES)
        total = len(chunks)
        for idx, chunk in enumerate(chunks, 1):
            uri = f"paste://{pid}" if total == 1 else f"paste://{pid}#part{idx}of{total}"
            block = acp.resource_block(
                acp.embedded_text_resource(
                    uri=uri,
                    text=chunk,
                    mime_type="text/plain",
                )
            )
            items.append((len(chunk.encode("utf-8")), block))

    if not items:
        return []

    batches: list[list[Any]] = []
    current_batch: list[Any] = []
    current_bytes = 0
    for chunk_bytes, block in items:
        if current_batch and current_bytes + chunk_bytes > MAX_SINGLE_TURN_PASTE_BYTES:
            batches.append(current_batch)
            current_batch = []
            current_bytes = 0
        current_batch.append(block)
        current_bytes += chunk_bytes
    if current_batch:
        batches.append(current_batch)
    return batches


def _extract_text(block: Any) -> str:
    """Return text from an ACP content block or dict."""
    if block is None:
        return ""
    if isinstance(block, dict):
        return str(block.get("text") or "")
    return str(getattr(block, "text", "") or "")


def _serialize_config_options(raw_options: Any) -> list[dict[str, Any]]:
    """Convert ACP SessionConfigOption objects into plain JSON-serializable dicts."""
    if not raw_options:
        return []
    out: list[dict[str, Any]] = []
    for opt in raw_options:
        if isinstance(opt, dict):
            out.append(dict(opt))
            continue
        if hasattr(opt, "model_dump"):
            out.append(opt.model_dump(mode="json", by_alias=True, exclude_none=True))
            continue
        out.append({"id": str(getattr(opt, "id", "")), "name": str(getattr(opt, "name", ""))})
    return out


def _serialize_commands(raw_commands: Any) -> list[dict[str, str]]:
    """Convert ACP AvailableCommand items into JSON-serializable dicts."""
    if not raw_commands:
        return []
    out: list[dict[str, str]] = []
    for cmd in raw_commands:
        if isinstance(cmd, dict):
            name = str(cmd.get("name") or "").strip().lstrip("/")
            desc = str(cmd.get("description") or "").strip()
            inp = cmd.get("input")
            hint = (
                str(inp.get("hint") or "").strip()
                if isinstance(inp, dict)
                else str(cmd.get("input_hint") or "").strip()
            )
        else:
            name = str(getattr(cmd, "name", "") or "").strip().lstrip("/")
            desc = str(getattr(cmd, "description", "") or "").strip()
            inp = getattr(cmd, "input", None)
            hint = str(getattr(inp, "hint", "") or "").strip() if inp is not None else ""
        if not name:
            continue
        out.append({"name": name, "description": desc, "input_hint": hint})
    return out


def _extract_selected_config(config_options: list[dict[str, Any]]) -> dict[str, str]:
    """Extract current {config_id: value} map from serialized ACP config options."""
    out: dict[str, str] = {}
    for opt in config_options or []:
        cid = str(opt.get("id") or "")
        val = opt.get("currentValue") if "currentValue" in opt else opt.get("current_value")
        if cid and val is not None and str(val):
            out[cid] = str(val)
    return out


def _resolve_command(command: str) -> str | None:
    """Resolve an ACP CLI binary from PATH or standard user install directories."""
    found = shutil.which(command)
    if found:
        return found
    home = Path.home()
    candidates = [
        home / ".local" / "bin" / command,
        home / ".opencode" / "bin" / command,
    ]
    nvm_dir = home / ".nvm" / "versions" / "node"
    if nvm_dir.is_dir():
        for ver_dir in sorted(nvm_dir.iterdir(), reverse=True):
            candidates.append(ver_dir / "bin" / command)
    for path in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    return None


@dataclass(frozen=True)
class HarnessSpec:
    """Zero-tool ACP Brain launch specification for one installed CLI."""

    id: str
    label: str
    command: str
    args: tuple[str, ...]
    env_builder: Callable[[Path], dict[str, str]] | None = None
    args_builder: Callable[[Path], tuple[str, ...]] | None = None
    session_cwd_builder: Callable[[Path], Path] | None = None


def _opencode_brain_env(repo_root: Path) -> dict[str, str]:
    """Point OpenCode at the isolated zero-tool brain profile, failing closed if absent."""
    candidates = (
        Path.home() / ".config" / "opencode-brain",
        repo_root / "harnesses" / "cognitive-lead-opencode" / "brain-profile" / ".opencode",
    )
    chosen = next((p for p in candidates if (p / "opencode.json").is_file()), None)
    if chosen is None:
        raise RuntimeError("Zero-tool OpenCode brain profile not found; refusing to launch default OpenCode")
    env = dict(os.environ)
    env["OPENCODE_CONFIG_DIR"] = str(chosen)
    env["OPENCODE_DISABLE_PROJECT_CONFIG"] = "1"
    return env


def _gemini_brain_env(repo_root: Path) -> dict[str, str]:
    """Point Gemini CLI at the zero-tool Brain prompt and settings, failing closed if absent."""
    prompt_candidates = (
        Path.home() / ".gemini" / "extensions" / "cognitive-lead-gemini" / "prompts" / "brain.md",
        repo_root / "harnesses" / "cognitive-lead-gemini" / "prompts" / "brain.md",
        repo_root / "system-prompt.md",
    )
    prompt_file = next((p for p in prompt_candidates if p.is_file()), None)
    if prompt_file is None:
        raise RuntimeError("Zero-tool Gemini brain prompt not found; refusing to launch default Gemini")

    settings_candidates = (
        Path.home() / ".gemini" / "extensions" / "cognitive-lead-gemini" / "settings.brain.json",
        repo_root / "harnesses" / "cognitive-lead-gemini" / "settings.brain.json",
    )
    settings_file = next((p for p in settings_candidates if p.is_file()), None)
    if settings_file is None:
        raise RuntimeError("Zero-tool Gemini settings.brain.json not found; refusing to launch default Gemini")

    env = dict(os.environ)
    env["GEMINI_SYSTEM_MD"] = str(prompt_file)
    env["GEMINI_CLI_SYSTEM_SETTINGS_PATH"] = str(settings_file)
    env["GEMINI_FORCE_FILE_STORAGE"] = "true"
    return env


def _grok_brain_profile(repo_root: Path) -> Path:
    """Return the Grok brain profile directory that disables Hands MCP servers.

    Fails closed when either the cwd config override or the built-in tool deny
    list is missing or empty so a Brain session never falls back to the user
    catalog silently.
    """
    profile = repo_root / "harnesses" / "cognitive-lead-grok" / "brain-profile"
    config = profile / ".grok" / "config.toml"
    tools = profile / "disallowed-tools.txt"
    # Refuse missing or empty files so Grok cannot launch with user MCP servers.
    if not config.is_file() or not tools.is_file():
        raise RuntimeError(
            "Grok brain profile is missing "
            f"{config} or {tools}. Refusing to launch cognitive-brain with user MCP servers."
        )
    if not config.read_text(encoding="utf-8").strip():
        raise RuntimeError(
            f"Grok brain profile config at {config} is empty. "
            "Refusing to launch cognitive-brain with user MCP servers."
        )
    return profile


def _grok_disallowed_tools(repo_root: Path) -> str:
    """Return the comma-separated built-in tool deny list for the Grok brain.

    Strips whitespace and fails closed if the resulting list or any
    comma-delimited entry is empty so `--disallowed-tools` cannot bypass denial.
    """
    tools_file = _grok_brain_profile(repo_root) / "disallowed-tools.txt"
    compact = "".join(tools_file.read_text(encoding="utf-8").split())
    parts = compact.split(",")
    entries = [entry for entry in parts if entry]
    # Reject empty, whitespace-only, leading/trailing comma, or double-comma lists.
    if not entries or len(entries) != len(parts):
        raise RuntimeError(
            f"Grok disallowed tool list at {tools_file} is empty or malformed. "
            "Refusing to launch cognitive-brain."
        )
    return ",".join(entries)


def _grok_brain_args(repo_root: Path) -> tuple[str, ...]:
    """Fail closed for Grok ACP Brain until grok agent stdio supports agent selection.

    Validates the profile and disallowed-tools files first so profile errors surface
    explicitly, then refuses launch because `grok 2.0.31 [unified]` rejects `--agent`
    on its background ACP service and ignores project `[agent]` overrides (silently
    booting `cognitive-executor`, verified live 2026-12-29).
    """
    _grok_brain_profile(repo_root)
    _grok_disallowed_tools(repo_root)
    raise RuntimeError(
        "Grok 2.0.31 background ACP service (`grok agent stdio`) does not support "
        "`--agent` and ignores project `[agent]` overrides (silently booting "
        "`cognitive-executor`). Refusing to launch Grok Brain ACP; use interactive "
        "`grok-brain` or another zero-tool Brain harness (`agy`, `opencode`, `gemini`)."
    )


def _grok_brain_env(repo_root: Path) -> dict[str, str]:
    """Verify a clean zero-tool Grok cognitive-brain agent and profile exist; fail closed otherwise."""
    candidates = (
        Path.home() / ".grok" / "agents" / "cognitive-brain.md",
        repo_root / ".grok" / "agents" / "cognitive-brain.md",
    )
    chosen = next((p for p in candidates if p.is_file()), None)
    if chosen is None:
        raise RuntimeError(
            "Zero-tool Grok cognitive-brain agent not found in ~/.grok/agents/cognitive-brain.md; "
            "copy harnesses/cognitive-lead-grok/agents/cognitive-brain.md there before launching Grok ACP."
        )
    text = chosen.read_text(encoding="utf-8")
    if "tools: []" not in text or "brain-viewer" in text:
        raise RuntimeError(
            f"Grok agent at {chosen} is stale or not zero-tool; sync harnesses/cognitive-lead-grok/agents/cognitive-brain.md."
        )
    # Validate both profile files and non-empty disallowed tools before spawning.
    _grok_disallowed_tools(repo_root)
    env = dict(os.environ)
    # Live Grok Hands sessions export GROK_AGENT=1; that must never leak into a Brain child.
    env.pop("GROK_AGENT", None)
    # Disable Cursor compat scanners (plural MCPS per Grok docs) so Brain does
    # not inherit ~/.cursor/mcp.json, rules, skills, or agents.
    env["GROK_CURSOR_MCPS_ENABLED"] = "0"
    env["GROK_CURSOR_RULES_ENABLED"] = "0"
    env["GROK_CURSOR_SKILLS_ENABLED"] = "0"
    env["GROK_CURSOR_AGENTS_ENABLED"] = "0"
    return env


def _extract_yaml_frontmatter(text: str) -> str:
    """Return the leading YAML frontmatter block, or empty string if absent.

    Restricting zero-tool verification to frontmatter prevents prompt-body text
    or YAML comments from spoofing ``tools: []`` or ``excludeDefaultComponents: true``.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ""
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            return "\n".join(lines[1:idx])
    return ""


def _agy_brain_env(repo_root: Path) -> dict[str, str]:
    """Verify a clean zero-tool Antigravity cognitive-brain agent exists; fail closed otherwise.

    Checks the installed Antigravity plugin agent first, then the repo's
    generated bundle, and requires both ``tools: []`` and
    ``excludeDefaultComponents: true`` before spawning ``agy acp``.
    """
    candidates = (
        Path.home()
        / ".gemini"
        / "config"
        / "plugins"
        / "cognitive-lead"
        / "agents"
        / "cognitive-brain.md",
        repo_root / "harnesses" / "cognitive-lead-agy" / "agents" / "cognitive-brain.md",
    )
    chosen = next((p for p in candidates if p.is_file()), None)
    if chosen is None:
        raise RuntimeError(
            "Zero-tool Antigravity cognitive-brain agent not found; "
            "install harnesses/cognitive-lead-agy via `agy plugin install` before launching agy ACP."
        )
    text = chosen.read_text(encoding="utf-8")
    frontmatter = _extract_yaml_frontmatter(text)
    has_zero_tools = bool(
        re.search(r"^\s*tools:\s*\[\s*\]\s*$", frontmatter, re.MULTILINE)
    )
    has_exclude_defaults = bool(
        re.search(
            r"^\s*excludeDefaultComponents:\s*true\s*$", frontmatter, re.MULTILINE
        )
    )
    if not (has_zero_tools and has_exclude_defaults):
        raise RuntimeError(
            f"Antigravity agent at {chosen} is stale or not zero-tool; "
            "regenerate and reinstall harnesses/cognitive-lead-agy."
        )
    return dict(os.environ)


# Security invariant: cursor-agent acp remains excluded from DEFAULT_HARNESSES
# because it lacks verified server-side tool and ~/.cursor/mcp.json disabling
# for prompt-only Brain sessions. Fail closed rather than exposing tools.
# Grok Build (grok 2.0.31 [unified]) is excluded alongside cursor until its
# background ACP service supports `--agent` or project `[agent]` overrides.
# Live probe confirmed `--agent` exits 1 and omitting `--agent` silently boots
# `cognitive-executor`. Interactive `grok-brain` remains supported.
DEFAULT_HARNESSES: tuple[HarnessSpec, ...] = (
    HarnessSpec(
        id="agy",
        label="Antigravity (cognitive-brain)",
        command="agy",
        args=("acp", "--agent", "cognitive-brain", "--stdio"),
        env_builder=_agy_brain_env,
    ),
    HarnessSpec(
        id="opencode",
        label="OpenCode (cognitive-brain)",
        command="opencode",
        args=("acp",),
        env_builder=_opencode_brain_env,
    ),
    HarnessSpec(
        id="gemini",
        label="Gemini CLI (cognitive-brain)",
        command="gemini",
        args=("-e", "none", "--acp"),
        env_builder=_gemini_brain_env,
    ),
)


class BrainAcpClient(acp.Client):
    """Strict zero-tool ACP client that denies all tool/file/terminal requests."""

    def __init__(self, on_event: Callable[[str, dict[str, Any]], None]) -> None:
        super().__init__()
        self._on_event = on_event

    async def request_permission(
        self,
        options: list[s.PermissionOption],
        session_id: str,
        tool_call: s.ToolCallUpdate,
        **kwargs: Any,
    ) -> s.RequestPermissionResponse:
        # Zero-tool Brain invariant: never grant filesystem, bash, or MCP permissions.
        return s.RequestPermissionResponse(outcome=s.DeniedOutcome(outcome="cancelled"))

    async def write_text_file(
        self, content: str, path: str, session_id: str, **kwargs: Any
    ) -> s.WriteTextFileResponse | None:
        raise acp.RequestError.method_not_found("fs/write_text_file")

    async def read_text_file(
        self, path: str, session_id: str, limit: int | None = None, line: int | None = None, **kwargs: Any
    ) -> s.ReadTextFileResponse:
        raise acp.RequestError.method_not_found("fs/read_text_file")

    async def create_terminal(self, command: str, session_id: str, **kwargs: Any) -> s.CreateTerminalResponse:
        raise acp.RequestError.method_not_found("terminal/create")

    async def session_update(
        self,
        session_id: str,
        update: Any,
        **kwargs: Any,
    ) -> None:
        kind = getattr(update, "session_update", "") or ""
        if isinstance(update, s.AgentMessageChunk) or kind == "agent_message_chunk":
            text = _extract_text(getattr(update, "content", None))
            if text:
                self._on_event("chunk", {"acp_session_id": session_id, "text": text})
        elif isinstance(update, s.AgentThoughtChunk) or kind == "agent_thought_chunk":
            text = _extract_text(getattr(update, "content", None))
            if text:
                self._on_event("thought", {"acp_session_id": session_id, "text": text})
        elif isinstance(update, s.ConfigOptionUpdate) or kind == "config_option_update":
            options = _serialize_config_options(getattr(update, "config_options", None))
            self._on_event("config", {"acp_session_id": session_id, "config_options": options})
        elif isinstance(update, s.CurrentModeUpdate) or kind == "current_mode_update":
            mode_id = str(getattr(update, "current_mode_id", "") or "")
            self._on_event("meta", {"acp_session_id": session_id, "meta_patch": {"current_mode": mode_id}})
        elif isinstance(update, s.UsageUpdate) or kind == "usage_update":
            dumped = _dump_obj(update)
            usage_patch: dict[str, Any] = {}
            for key in ("used", "size", "cost"):
                if key in dumped:
                    usage_patch[key] = dumped[key]
            meta_patch: dict[str, Any] = {"usage": usage_patch} if usage_patch else {}
            field_meta = dumped.get("_meta") or dumped.get("field_meta")
            if isinstance(field_meta, dict) and "quota" in field_meta:
                meta_patch["quota"] = field_meta["quota"]
            if meta_patch:
                self._on_event("meta", {"acp_session_id": session_id, "meta_patch": meta_patch})
        elif isinstance(update, s.AvailableCommandsUpdate) or kind == "available_commands_update":
            commands = _serialize_commands(getattr(update, "available_commands", None))
            self._on_event("commands", {"acp_session_id": session_id, "commands": commands})
        elif isinstance(update, s.SessionInfoUpdate) or kind == "session_info_update":
            dumped = _dump_obj(update)
            info_patch = {k: dumped[k] for k in ("title", "updatedAt", "updated_at") if k in dumped}
            if info_patch:
                self._on_event("meta", {"acp_session_id": session_id, "meta_patch": {"session_info": info_patch}})


@dataclass
class _LiveSession:
    """In-memory handle for one spawned ACP Brain subprocess and connection."""

    local_session_id: str
    harness_id: str
    acp_session_id: str
    conn: Any
    stack: AsyncExitStack
    proc: Any = None
    in_flight: bool = False
    suppress_turn: bool = False
    display_pref_sent: bool = False
    stage_label: str = ""
    config_options: list[dict[str, Any]] = field(default_factory=list)
    available_commands: list[dict[str, str]] = field(default_factory=list)
    session_meta: dict[str, Any] = field(default_factory=dict)
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    active_reply: list[str] = field(default_factory=list)
    active_thoughts: list[str] = field(default_factory=list)


class AcpBridgeManager:
    """Owns zero-tool ACP Brain subprocesses and translates HTTP turns into ACP JSON-RPC."""

    def __init__(
        self,
        workspace_root: Path,
        publish_fn: Callable[[str, dict[str, Any]], None],
        harnesses: tuple[HarnessSpec, ...] = DEFAULT_HARNESSES,
        connector: Callable[[HarnessSpec, BrainAcpClient, Path], Awaitable[tuple[Any, ...]]] | None = None,
        inject_openui_preference: bool = True,
    ) -> None:
        self._workspace_root = Path(workspace_root).resolve()
        self._publish = publish_fn
        self._harnesses = {h.id: h for h in harnesses}
        self._harness_order = tuple(h.id for h in harnesses)
        self._connector = connector or self._default_connect
        self._inject_openui_preference = bool(inject_openui_preference)
        self._live: dict[str, _LiveSession] = {}
        self._open_locks: dict[str, asyncio.Lock] = {}

    def _get_open_lock(self, local_session_id: str) -> asyncio.Lock:
        lock = self._open_locks.get(local_session_id)
        if lock is None:
            lock = asyncio.Lock()
            self._open_locks[local_session_id] = lock
        return lock

    @staticmethod
    def _is_alive(live: _LiveSession) -> bool:
        return live.proc is None or getattr(live.proc, "returncode", None) is None

    def list_harnesses(self) -> list[dict[str, Any]]:
        """Return installed zero-tool ACP harnesses and availability on PATH."""
        items: list[dict[str, Any]] = []
        for hid in self._harness_order:
            spec = self._harnesses[hid]
            items.append(
                {
                    "id": spec.id,
                    "label": spec.label,
                    "command": spec.command,
                    "available": _resolve_command(spec.command) is not None,
                }
            )
        return items

    async def _default_connect(
        self, spec: HarnessSpec, client: BrainAcpClient, cwd: Path
    ) -> tuple[Any, Any, AsyncExitStack]:
        stack = AsyncExitStack()
        env = spec.env_builder(cwd) if spec.env_builder else None
        args = spec.args_builder(cwd) if spec.args_builder else spec.args
        cmd = _resolve_command(spec.command) or spec.command
        conn, proc = await stack.enter_async_context(
            acp.spawn_agent_process(client, cmd, *args, env=env, cwd=str(cwd))
        )
        return conn, proc, stack

    def get_session_meta(self, local_session_id: str) -> dict[str, Any]:
        """Return captured ACP agent/usage/quota metadata for a live session."""
        live = self._live.get(local_session_id)
        return dict(live.session_meta) if live is not None else {}

    def get_available_commands(self, local_session_id: str) -> list[dict[str, str]]:
        """Return ACP slash commands advertised for a live session."""
        live = self._live.get(local_session_id)
        return list(live.available_commands) if live is not None else []

    async def open_session(
        self,
        local_session_id: str,
        harness_id: str,
        resume_acp_session_id: str | None = None,
        saved_config: dict[str, str] | None = None,
    ) -> tuple[str, list[dict[str, Any]]]:
        """Spawn an ACP Brain child, initialize/create (or load) session, and re-apply saved config."""
        spec = self._harnesses.get(harness_id)
        if spec is None:
            raise ValueError(f"Unsupported ACP harness: {harness_id}")

        async with self._get_open_lock(local_session_id):
            existing = self._live.get(local_session_id)
            if existing is not None:
                if self._is_alive(existing):
                    return existing.acp_session_id, list(existing.config_options)
                await self.close_session(local_session_id)

            loading = False
            early_config: list[dict[str, Any]] = []
            early_commands: list[dict[str, str]] = []
            early_meta: dict[str, Any] = {}

            def _on_event(evt: str, payload: dict[str, Any]) -> None:
                live = self._live.get(local_session_id)
                if evt == "config":
                    if live is not None:
                        live.config_options = payload["config_options"]
                    else:
                        early_config[:] = payload["config_options"]
                if evt == "commands":
                    cmds = list(payload.get("commands") or [])
                    if live is not None:
                        live.available_commands = cmds
                        live.session_meta["commands"] = cmds
                    else:
                        early_commands[:] = cmds
                        early_meta["commands"] = cmds
                    self._publish("commands", {"session_id": local_session_id, "commands": cmds})
                    return
                if evt == "meta":
                    patch = payload.get("meta_patch") or {}
                    if live is not None:
                        live.session_meta.update(patch)
                        out_meta = dict(live.session_meta)
                    else:
                        early_meta.update(patch)
                        out_meta = dict(early_meta)
                    self._publish("meta", {"session_id": local_session_id, "meta": out_meta})
                    return
                if (loading or (live is not None and live.suppress_turn)) and evt in ("chunk", "thought"):
                    # Suppress historical session/load replays and multi-turn paste ingestion ACKs from SSE.
                    return
                if live is not None:
                    if evt == "chunk":
                        live.active_reply.append(payload["text"])
                    elif evt == "thought":
                        live.active_thoughts.append(payload["text"])
                out = dict(payload)
                out["session_id"] = local_session_id
                self._publish(evt, out)

            client = BrainAcpClient(_on_event)
            conn_res = await self._connector(spec, client, self._workspace_root)
            if len(conn_res) == 3:
                conn, proc, stack = conn_res
            else:
                conn, stack = conn_res
                proc = None

            session_meta: dict[str, Any] = {}
            try:
                init_resp = await conn.initialize(
                    protocol_version=acp.PROTOCOL_VERSION,
                    client_capabilities=s.ClientCapabilities(),
                    client_info=s.Implementation(name="brain-acp-chat", version="1.0.0"),
                )
                init_dump = _dump_obj(init_resp)
                agent_info = init_dump.get("agentInfo") or init_dump.get("agent_info")
                if isinstance(agent_info, dict) and agent_info:
                    session_meta["agent"] = {
                        k: agent_info[k] for k in ("name", "title", "version") if k in agent_info
                    }
                if "protocolVersion" in init_dump or "protocol_version" in init_dump:
                    session_meta["protocol_version"] = init_dump.get(
                        "protocolVersion", init_dump.get("protocol_version")
                    )
                init_meta = init_dump.get("_meta") or init_dump.get("field_meta")
                if isinstance(init_meta, dict) and "quota" in init_meta:
                    session_meta["quota"] = init_meta["quota"]
                agent_caps = (
                    getattr(init_resp, "agent_capabilities", None)
                    or init_dump.get("agentCapabilities")
                    or init_dump.get("agent_capabilities")
                )
                if hasattr(agent_caps, "model_dump"):
                    agent_caps = _dump_obj(agent_caps)
                if isinstance(agent_caps, dict):
                    prompt_caps = agent_caps.get("promptCapabilities") or agent_caps.get("prompt_capabilities")
                else:
                    prompt_caps = getattr(agent_caps, "prompt_capabilities", None) if agent_caps is not None else None
                if hasattr(prompt_caps, "model_dump"):
                    prompt_caps = _dump_obj(prompt_caps)
                if isinstance(prompt_caps, dict):
                    img_cap = bool(prompt_caps.get("image"))
                    aud_cap = bool(prompt_caps.get("audio"))
                elif prompt_caps is not None:
                    img_cap = bool(getattr(prompt_caps, "image", False))
                    aud_cap = bool(getattr(prompt_caps, "audio", False))
                else:
                    img_cap = False
                    aud_cap = False
                session_meta["prompt_capabilities"] = {
                    "image": img_cap,
                    "audio": aud_cap,
                }

                acp_sid = resume_acp_session_id or ""
                config_options: list[dict[str, Any]] = []
                # Override session cwd only for harnesses that isolate config by directory.
                session_cwd = (
                    str(spec.session_cwd_builder(self._workspace_root))
                    if spec.session_cwd_builder
                    else str(self._workspace_root)
                )
                if acp_sid and hasattr(conn, "load_session"):
                    loading = True
                    try:
                        loaded = await conn.load_session(
                            cwd=session_cwd,
                            mcp_servers=[],
                            session_id=acp_sid,
                        )
                        config_options = _serialize_config_options(getattr(loaded, "config_options", None))
                    except Exception:
                        acp_sid = ""
                    finally:
                        loading = False
                if not acp_sid:
                    created = await conn.new_session(cwd=session_cwd, mcp_servers=[])
                    acp_sid = str(created.session_id)
                    config_options = _serialize_config_options(getattr(created, "config_options", None))
                if not config_options and early_config:
                    config_options = list(early_config)

                # Re-apply any saved per-session ACP config options (model, thought_level, etc.).
                if saved_config:
                    current_map = _extract_selected_config(config_options)
                    for cfg_id, desired_val in saved_config.items():
                        if not cfg_id or not desired_val:
                            continue
                        if current_map.get(cfg_id) == str(desired_val):
                            continue
                        try:
                            cfg_resp = await conn.set_config_option(
                                config_id=str(cfg_id),
                                session_id=acp_sid,
                                value=str(desired_val),
                            )
                            new_opts = _serialize_config_options(getattr(cfg_resp, "config_options", None))
                            if new_opts:
                                config_options = new_opts
                                current_map = _extract_selected_config(config_options)
                        except Exception:
                            # Stale or removed model/option must not block opening the session.
                            pass
            except Exception:
                await stack.aclose()
                raise

            merged_meta = {**session_meta, **early_meta}
            self._live[local_session_id] = _LiveSession(
                local_session_id=local_session_id,
                harness_id=harness_id,
                acp_session_id=acp_sid,
                conn=conn,
                stack=stack,
                proc=proc,
                config_options=config_options,
                available_commands=list(early_commands),
                session_meta=merged_meta,
            )
            return acp_sid, config_options

    def get_in_flight_snapshot(self, local_session_id: str) -> dict[str, str] | None:
        """Return buffered partial reply, thoughts, and current stage while a turn is running."""
        live = self._live.get(local_session_id)
        if live is None or not live.in_flight:
            return None
        return {
            "reply": "".join(live.active_reply),
            "thoughts": "".join(live.active_thoughts),
            "status": live.stage_label,
        }

    async def send_prompt(
        self,
        local_session_id: str,
        harness_id: str,
        acp_session_id: str | None,
        text: str,
        pastes: list[dict[str, str]] | None = None,
        saved_config: dict[str, str] | None = None,
        attachments: list[dict[str, Any]] | None = None,
        relay_mode: str = "manual",
    ) -> dict[str, Any]:
        """Send one user turn (splitting >128 KiB pastes across preparatory Strategy C turns, plus optional image/audio blocks)."""
        live = self._live.get(local_session_id)
        if live is None or not self._is_alive(live):
            new_acp_sid, _opts = await self.open_session(
                local_session_id,
                harness_id,
                resume_acp_session_id=acp_session_id,
                saved_config=saved_config,
            )
            live = self._live[local_session_id]
            acp_session_id = new_acp_sid

        batches = _build_paste_batches(pastes)
        prompt_caps = live.session_meta.get("prompt_capabilities") or {}
        media_blocks: list[Any] = []
        for att in attachments or []:
            kind = str(att.get("kind") or "").lower()
            mime_type = str(att.get("mime_type") or "")
            data_b64 = str(att.get("data_b64") or "")
            if kind == "image":
                if not prompt_caps.get("image"):
                    raise ValueError(f"Harness '{harness_id}' does not advertise ACP image prompt capability")
                media_blocks.append(acp.image_block(data=data_b64, mime_type=mime_type))
            elif kind == "audio":
                if not prompt_caps.get("audio"):
                    raise ValueError(f"Harness '{harness_id}' does not advertise ACP audio prompt capability")
                media_blocks.append(acp.audio_block(data=data_b64, mime_type=mime_type))

        if not text.strip() and not batches and not media_blocks:
            raise ValueError("Empty prompt")

        async with live.lock:
            live.active_reply.clear()
            live.active_thoughts.clear()
            live.in_flight = True
            live.stage_label = "Thinking..."
            try:
                if len(batches) > 1:
                    total_batches = len(batches)
                    for batch_idx, prep_blocks in enumerate(batches[:-1], 1):
                        label = f"Uploading large paste batch {batch_idx}/{total_batches}..."
                        live.stage_label = label
                        self._publish(
                            "status",
                            {
                                "session_id": local_session_id,
                                "phase": "ingesting",
                                "batch": batch_idx,
                                "total_batches": total_batches,
                                "message": label,
                            },
                        )
                        prep_prompt = [
                            acp.text_block(
                                f"Store the attached paste batch {batch_idx}/{total_batches} verbatim in memory. "
                                "Do not analyze or answer yet; reply ONLY with ACK."
                            ),
                            *prep_blocks,
                        ]
                        live.suppress_turn = True
                        try:
                            prep_resp = await live.conn.prompt(
                                prompt=prep_prompt, session_id=live.acp_session_id
                            )
                        finally:
                            live.suppress_turn = False
                        if str(getattr(prep_resp, "stop_reason", "") or "") == "cancelled":
                            return {
                                "acp_session_id": live.acp_session_id,
                                "reply": "",
                                "thoughts": "",
                                "stop_reason": "cancelled",
                                "config_options": live.config_options,
                                "meta": dict(live.session_meta),
                            }

                is_slash_cmd = text.lstrip().startswith("/")
                # Relay prose rides on the user text block, never ahead of a slash command.
                prompt_text = apply_relay_mode_directive(text, relay_mode)
                sent_full_pref = False
                final_blocks: list[Any] = []
                # Never prepend display instructions before an ACP slash command so the agent parses `/cmd`.
                if self._inject_openui_preference and not is_slash_cmd:
                    if not live.display_pref_sent:
                        final_blocks.append(acp.text_block(ACP_CHAT_OPENUI_PREFERENCE))
                        sent_full_pref = True
                    else:
                        final_blocks.append(acp.text_block(ACP_CHAT_OPENUI_REMINDER))
                if prompt_text.strip():
                    final_blocks.append(acp.text_block(prompt_text))
                if batches:
                    final_blocks.extend(batches[-1])
                if media_blocks:
                    final_blocks.extend(media_blocks)

                live.stage_label = "Thinking..."
                self._publish(
                    "status",
                    {
                        "session_id": local_session_id,
                        "phase": "thinking",
                        "message": "Thinking...",
                    },
                )
                live.active_reply.clear()
                live.active_thoughts.clear()
                resp = await live.conn.prompt(prompt=final_blocks, session_id=live.acp_session_id)
                stop_reason = str(getattr(resp, "stop_reason", "end_turn") or "end_turn")
                if sent_full_pref and stop_reason != "cancelled":
                    live.display_pref_sent = True
                resp_dump = _dump_obj(resp)
                if isinstance(resp_dump.get("usage"), dict) and resp_dump["usage"]:
                    live.session_meta["last_usage"] = resp_dump["usage"]
                resp_meta = resp_dump.get("_meta") or resp_dump.get("field_meta")
                if isinstance(resp_meta, dict) and "quota" in resp_meta:
                    live.session_meta["quota"] = resp_meta["quota"]
                if live.session_meta:
                    self._publish("meta", {"session_id": local_session_id, "meta": dict(live.session_meta)})
            except Exception:
                if not self._is_alive(live):
                    await self.close_session(local_session_id)
                raise
            finally:
                live.suppress_turn = False
                live.stage_label = ""
                live.in_flight = False
            reply = "".join(live.active_reply)
            thoughts = "".join(live.active_thoughts)
            return {
                "acp_session_id": live.acp_session_id,
                "reply": reply,
                "thoughts": thoughts,
                "stop_reason": stop_reason,
                "config_options": live.config_options,
                "commands": list(live.available_commands),
                "meta": dict(live.session_meta),
            }

    async def set_config_option(
        self,
        local_session_id: str,
        harness_id: str,
        acp_session_id: str | None,
        config_id: str,
        value: str,
        saved_config: dict[str, str] | None = None,
    ) -> list[dict[str, Any]]:
        """Update one session config option (model, variant, etc.) on the ACP agent."""
        live = self._live.get(local_session_id)
        if live is None or not self._is_alive(live):
            await self.open_session(
                local_session_id,
                harness_id,
                resume_acp_session_id=acp_session_id,
                saved_config=saved_config,
            )
            live = self._live[local_session_id]
        resp = await live.conn.set_config_option(
            config_id=config_id,
            session_id=live.acp_session_id,
            value=value,
        )
        options = _serialize_config_options(getattr(resp, "config_options", None))
        if options:
            live.config_options = options
        self._publish("config", {"session_id": local_session_id, "config_options": live.config_options})
        return live.config_options

    async def cancel_turn(self, local_session_id: str) -> bool:
        """Send an ACP session/cancel notification for an active turn."""
        live = self._live.get(local_session_id)
        if live is None:
            return False
        try:
            await live.conn.cancel(session_id=live.acp_session_id)
            return True
        except Exception:
            return False

    async def close_session(self, local_session_id: str) -> None:
        """Close the ACP session and terminate its subprocess."""
        live = self._live.pop(local_session_id, None)
        if live is not None:
            try:
                if hasattr(live.conn, "close_session"):
                    await live.conn.close_session(session_id=live.acp_session_id)
            except Exception:
                pass
            await live.stack.aclose()

    async def shutdown(self) -> None:
        """Terminate all live ACP subprocesses on server shutdown."""
        for sid in list(self._live.keys()):
            await self.close_session(sid)
