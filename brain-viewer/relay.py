# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""Project-root validation, provenance gates, and inbox-file Hands delivery."""

from __future__ import annotations

import os
import re
import uuid
from pathlib import Path
from typing import Any, Protocol

try:
    from .gate_classifier import is_closure_approval_literal, is_plan_approval_literal
except ImportError:
    from gate_classifier import is_closure_approval_literal, is_plan_approval_literal

VALID_RELAY_MODES = ("manual", "assisted", "auto")
VALID_HANDS_CLIS = (
    "",
    "cursor-hands",
    "agy-hands",
    "oc-hands",
    "grok-hands",
    "gemini-hands",
)
MAX_HANDOFF_XML_BYTES = 1024 * 1024

_SLUG_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._/@-]{0,63}$")
_TMUX_NAME_RE = re.compile(r"^[A-Za-z0-9._-]{0,64}$")
_HANDS_TARGET_KEYS = frozenset(
    {"driver", "tmux_session", "tmux_window", "hands_cli", "auto_spawn", "telegram_ping"}
)
_FORBIDDEN_EXACT = ("/",)
_FORBIDDEN_TREES = (
    "/etc",
    "/proc",
    "/sys",
    "/dev",
    "/root",
    "/usr",
    "/bin",
    "/sbin",
    "/boot",
    "/lib",
    "/lib64",
    "/run",
    "/var/run",
)


def _forbidden_roots() -> tuple[Path, ...]:
    """Return exact roots that must never be bound as a project."""
    roots = [Path("/").resolve(), Path.home().resolve(), Path("/tmp").resolve()]
    return tuple(roots)


def validate_project_root(raw_path: object) -> tuple[Path | None, str | None]:
    """Canonicalize an absolute project root that contains a non-escaping tasks/ dir."""
    if not isinstance(raw_path, str) or not raw_path.strip():
        return None, "project_root must be a non-empty string"
    if "\x00" in raw_path:
        return None, "project_root contains NUL bytes"
    expanded = Path(raw_path).expanduser()
    if not expanded.is_absolute():
        return None, "project_root must be an absolute path"
    try:
        resolved = expanded.resolve(strict=True)
    except OSError:
        return None, "project_root does not exist"
    if not resolved.is_dir():
        return None, "project_root is not a directory"
    for exact in _forbidden_roots():
        if resolved == exact:
            return None, "project_root is a forbidden root"
    for tree in _FORBIDDEN_TREES:
        forbidden = Path(tree).resolve()
        if resolved == forbidden or forbidden in resolved.parents:
            return None, "project_root is inside a forbidden system path"
    tasks_dir = resolved / "tasks"
    if not tasks_dir.is_dir():
        return None, "project_root is missing tasks/"
    try:
        tasks_resolved = tasks_dir.resolve()
        tasks_resolved.relative_to(resolved)
    except (OSError, ValueError):
        return None, "tasks/ escapes project_root"
    return resolved, None


def _sanitize_slug(raw: str) -> str:
    """Keep slug characters and force a leading alphanumeric."""
    cleaned = re.sub(r"[^a-zA-Z0-9._/@-]+", "-", raw or "").strip("-._/@")
    if not cleaned:
        cleaned = "project"
    if not cleaned[0].isalnum():
        cleaned = f"p{cleaned}"
    return cleaned[:64]


def _read_git_branch(project_root: Path) -> str:
    """Read refs/heads/<branch> from .git/HEAD or a worktree gitdir, without subprocesses."""
    git_path = project_root / ".git"
    head_path: Path | None = None
    try:
        if git_path.is_file():
            text = git_path.read_text(encoding="utf-8", errors="replace")
            for line in text.splitlines():
                if line.startswith("gitdir:"):
                    gitdir = Path(line.split(":", 1)[1].strip())
                    if not gitdir.is_absolute():
                        gitdir = (project_root / gitdir).resolve()
                    head_path = gitdir / "HEAD"
                    break
        elif git_path.is_dir():
            head_path = git_path / "HEAD"
        if head_path is None or not head_path.is_file():
            return ""
        head = head_path.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return ""
    prefix = "ref: refs/heads/"
    if head.startswith(prefix):
        return head[len(prefix) :].strip()
    return ""


def validate_project_slug(raw_slug: str) -> str:
    """Return a validated project slug or raise ValueError."""
    if not _SLUG_RE.fullmatch(raw_slug):
        raise ValueError("invalid project_slug")
    return raw_slug


def derive_project_slug(project_root: Path, explicit_slug: str = "") -> str:
    """Return an explicit validated slug or a sanitized name[@branch] slug."""
    if explicit_slug:
        return validate_project_slug(explicit_slug)
    base = _sanitize_slug(project_root.name)
    branch = _read_git_branch(project_root)
    if branch:
        candidate = _sanitize_slug(f"{base}@{branch}")
        if _SLUG_RE.fullmatch(candidate):
            return candidate
    if not _SLUG_RE.fullmatch(base):
        raise ValueError("invalid project_slug")
    return base


def validate_hands_target(raw: object) -> tuple[dict[str, Any] | None, str | None]:
    """Accept None as {} or a dict with only the allowed Hands target keys."""
    if raw is None:
        return {}, None
    if not isinstance(raw, dict):
        return None, "hands_target must be an object"
    unknown = set(raw) - _HANDS_TARGET_KEYS
    if unknown:
        return None, "hands_target has unknown keys"
    driver = raw.get("driver", "inbox")
    if driver not in ("inbox", "tmux"):
        return None, "hands_target.driver must be inbox or tmux"
    tmux_session = raw.get("tmux_session", "")
    if tmux_session is None:
        tmux_session = ""
    if not isinstance(tmux_session, str) or not _TMUX_NAME_RE.fullmatch(tmux_session):
        return None, "invalid hands_target.tmux_session"
    tmux_window = raw.get("tmux_window", "hands")
    if not isinstance(tmux_window, str) or not _TMUX_NAME_RE.fullmatch(tmux_window):
        return None, "invalid hands_target.tmux_window"
    hands_cli = raw.get("hands_cli", "")
    if hands_cli not in VALID_HANDS_CLIS:
        return None, "invalid hands_target.hands_cli"
    auto_spawn = raw.get("auto_spawn", False)
    telegram_ping = raw.get("telegram_ping", False)
    if not isinstance(auto_spawn, bool) or not isinstance(telegram_ping, bool):
        return None, "hands_target flags must be booleans"
    return {
        "driver": driver,
        "tmux_session": tmux_session,
        "tmux_window": tmux_window,
        "hands_cli": hands_cli,
        "auto_spawn": auto_spawn,
        "telegram_ping": telegram_ping,
    }, None


def _message_kind(msg: dict[str, Any]) -> str:
    """Prefer persisted gate_state, else classify assistant content."""
    gate = str(msg.get("gate_state") or "")
    if gate:
        return gate
    if msg.get("role") == "assistant":
        try:
            from gate_classifier import classify_assistant_message
        except ImportError:
            from .gate_classifier import classify_assistant_message
        return str(classify_assistant_message(str(msg.get("content") or "")).get("kind") or "")
    return ""


def verify_export_provenance(
    classification: dict[str, Any],
    messages: list[dict[str, Any]],
    target_message_id: str,
) -> tuple[bool, str | None, str | None]:
    """Fail closed unless the target assistant XML is allowed to export."""
    target_idx = None
    target_msg: dict[str, Any] | None = None
    for idx, msg in enumerate(messages):
        if str(msg.get("message_id") or "") == str(target_message_id):
            target_idx = idx
            target_msg = msg
            break
    if target_msg is None or target_msg.get("role") != "assistant":
        return False, "export target must be an assistant message", None
    if not classification.get("xml_blocks"):
        return False, "assistant message has no Hands XML", None

    kind = classification.get("kind")
    preceding = messages[: target_idx or 0]

    if kind in ("HANDS_DISCOVERY", "HANDS_HOTFIX"):
        return True, None, None

    if kind == "HANDS_IMPLEMENTATION":
        last_gate_idx = -1
        for idx, msg in enumerate(preceding):
            if msg.get("role") == "assistant" and _message_kind(msg) in (
                "HANDS_IMPLEMENTATION",
                "HANDS_CLOSURE",
            ):
                last_gate_idx = idx
        latest_user: dict[str, Any] | None = None
        for msg in preceding[last_gate_idx + 1 :]:
            if msg.get("role") == "user":
                latest_user = msg
        if (
            latest_user is None
            or latest_user.get("sender") != "manager"
            or not is_plan_approval_literal(str(latest_user.get("content") or ""))
        ):
            return False, "Implementation XML requires explicit Manager 'Approved' turn", None
        return True, None, str(latest_user.get("message_id") or "") or None

    if kind == "HANDS_CLOSURE":
        # Forward state machine separates two fail-closed provenance invariants:
        # 1. Task-closure boundary: HANDS_IMPLEMENTATION, HANDS_HOTFIX, or an
        #    authorized HANDS_CLOSURE (already preceded by PO_REVIEW_PENDING +
        #    Manager closure literal) resets seen_po_review so prior reviews
        #    cannot be replayed across tasks. An unauthorized/blocked HANDS_CLOSURE
        #    never had Manager approval, so it MUST NOT erase the active task's
        #    PO_REVIEW_PENDING.
        # 2. Single-use Manager approval: ANY preceding HANDS_CLOSURE clears any
        #    earlier Manager closure approval so a new closure XML always needs
        #    a Manager literal after both PO_REVIEW_PENDING and prior closure XML.
        seen_po_review = False
        has_manager_approval = False
        approved_by: str | None = None
        for msg in preceding:
            role = str(msg.get("role") or "")
            if role == "assistant":
                prev_kind = _message_kind(msg)
                if prev_kind in ("HANDS_IMPLEMENTATION", "HANDS_HOTFIX"):
                    seen_po_review = False
                    has_manager_approval = False
                    approved_by = None
                    continue
                if prev_kind == "HANDS_CLOSURE":
                    # Only an authorized prior closure consumes the review boundary.
                    if seen_po_review and has_manager_approval:
                        seen_po_review = False
                    has_manager_approval = False
                    approved_by = None
                    continue
                # Preserve the exact PO_REVIEW_PENDING detection already used in this module.
                content = str(msg.get("content") or "")
                if msg.get("gate_state") == "HUMAN_GATE_PO_REVIEW" or "PO_REVIEW_PENDING" in content:
                    seen_po_review = True
                    has_manager_approval = False
                    approved_by = None
            elif role == "user" and str(msg.get("sender") or "") == "manager":
                if seen_po_review and is_closure_approval_literal(str(msg.get("content") or "")):
                    has_manager_approval = True
                    approved_by = str(msg.get("message_id") or "") or None
        if seen_po_review and has_manager_approval:
            return True, None, approved_by
        return (
            False,
            "Closure XML requires PO_REVIEW_PENDING followed by explicit Manager 'Approved for closure' or 'Close task'",
            None,
        )

    return False, "export kind is not allowed", None


class HandsDeliveryPort(Protocol):
    """Outbound port for delivering one Hands XML handoff."""

    def deliver(
        self,
        *,
        project_root: Path,
        handoff_id: str,
        xml_text: str,
        metadata: dict[str, Any],
    ) -> dict[str, Any]:
        """Write or otherwise deliver the handoff and return inbox metadata."""
        ...


class InboxFileDelivery:
    """Write Hands XML into tasks/.relay/inbox with symlink and size guards."""

    def deliver(
        self,
        *,
        project_root: Path,
        handoff_id: str,
        xml_text: str,
        metadata: dict[str, Any],
    ) -> dict[str, Any]:
        """Atomically create inbox_dir/<handoff_id>.xml and return the trigger pointer."""
        _ = metadata  # Port contract: callers may attach session/kind metadata.
        resolved, err = validate_project_root(str(project_root))
        if resolved is None:
            raise ValueError(err or "invalid project_root")
        raw_bytes = (xml_text or "").encode("utf-8")
        if not raw_bytes or len(raw_bytes) > MAX_HANDOFF_XML_BYTES:
            raise ValueError("handoff XML is empty or exceeds MAX_HANDOFF_XML_BYTES")
        if not handoff_id or "/" in handoff_id or "\\" in handoff_id or handoff_id in {".", ".."}:
            raise ValueError("invalid handoff_id")

        tasks_dir = resolved / "tasks"
        relay_dir = tasks_dir / ".relay"
        inbox_dir = relay_dir / "inbox"
        for path in (tasks_dir, relay_dir, inbox_dir):
            if path.exists() and path.is_symlink():
                raise PermissionError("Symlink refused in relay inbox path")

        relay_dir.mkdir(mode=0o700, exist_ok=True)
        inbox_dir.mkdir(mode=0o700, exist_ok=True)
        if inbox_dir.is_symlink() or relay_dir.is_symlink() or tasks_dir.is_symlink():
            raise PermissionError("Symlink refused in relay inbox path")
        inbox_dir.resolve().relative_to(resolved)

        tmp_name = f".tmp-{handoff_id}-{uuid.uuid4().hex}.xml"
        tmp_path = inbox_dir / tmp_name
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        fd = os.open(str(tmp_path), flags, 0o600)
        try:
            os.write(fd, raw_bytes)
            os.fsync(fd)
        finally:
            os.close(fd)
        target = inbox_dir / f"{handoff_id}.xml"
        os.replace(str(tmp_path), str(target))
        os.chmod(target, 0o600)
        return {
            "inbox_path": str(target),
            "inbox_relpath": f"tasks/.relay/inbox/{handoff_id}.xml",
            "trigger_text": f"Execute relay handoff tasks/.relay/inbox/{handoff_id}.xml",
            "bytes": len(raw_bytes),
        }
