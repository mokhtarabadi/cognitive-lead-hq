# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""Safe 1-line tmux pointer delivery adapter on HandsDeliveryPort.

Always writes the 0600 XML artifact via ``InboxFileDelivery`` first, then
(only when ``hands_target.driver == "tmux"``) verifies the target tmux pane's
command allowlist and canonical working directory before pasting a strictly
validated 1-line inbox pointer via bracketed paste. Never sends raw XML to
tmux, never invokes ``shell=True``, and degrades cleanly to ``inbox_fallback``
on any tmux refusal or error.
"""

from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
import time
from typing import Any, Callable

from relay import HandsDeliveryPort, InboxFileDelivery, validate_project_root

# Strict single-line trigger pointer contract: zero newlines or shell metachars.
TRIGGER_POINTER_RE = re.compile(
    r"^Execute relay handoff tasks/\.relay/inbox/[A-Za-z0-9_.-]+\.xml$"
)
# Safe tmux session/window names: disallow leading '-' to prevent option injection.
TMUX_SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9._-]{0,63}$")

# Verified Hands CLI process names allowed to receive bracketed-paste pointers.
SAFE_HANDS_COMMANDS: frozenset[str] = frozenset(
    {"agent", "opencode", "cursor-agent", "grok", "gemini", "agy"}
)
# Node-wrapped CLIs (e.g. grok/gemini) are allowed only inside the dedicated window.
NODE_COMMAND = "node"

# Fixed static argv allowlist for lazy auto_spawn (never shell-interpolated).
HANDS_CLI_ARGV: dict[str, tuple[str, ...]] = {
    "oc-hands": ("opencode",),
    "agy-hands": ("agy",),
    "cursor-hands": ("cursor-agent",),
    "grok-hands": ("grok",),
    "gemini-hands": ("gemini",),
}

TmuxRunner = Callable[[list[str]], tuple[int, str, str]]


def _default_tmux_runner(args: list[str]) -> tuple[int, str, str]:
    """Run one tmux command with list argv and bounded timeout (never shell=True)."""
    try:
        proc = subprocess.run(
            ["tmux", *args],
            capture_output=True,
            text=True,
            timeout=10.0,
            check=False,
        )
        return int(proc.returncode), proc.stdout or "", proc.stderr or ""
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, "", str(exc)


def _default_which(binary: str) -> str | None:
    """Resolve an allowed CLI binary across PATH and standard user bin dirs."""
    hit = shutil.which(binary)
    if hit:
        return hit
    home = Path.home()
    for base in (home / ".opencode" / "bin", home / ".local" / "bin"):
        candidate = base / binary
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def _derive_tmux_session(project_slug: str, project_root: Path) -> str:
    """Derive a safe tmux session name from project_slug or directory basename."""
    raw = (project_slug or "").split("@", 1)[0].strip() or project_root.name
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", raw).strip(".-")
    if not cleaned:
        cleaned = "hands"
    if cleaned[0] == "-":
        cleaned = "p" + cleaned
    return cleaned[:64]


def _pane_cwd_inside_root(pane_cwd: str, resolved_root: Path) -> bool:
    """Return True iff canonical pane_cwd equals or is a child of resolved_root."""
    if not pane_cwd or not pane_cwd.strip():
        return False
    try:
        resolved_cwd = Path(pane_cwd.strip()).resolve(strict=True)
    except OSError:
        return False
    return resolved_cwd == resolved_root or resolved_root in resolved_cwd.parents


def _verify_pane(
    pane: dict[str, str], *, resolved_root: Path, expected_window: str
) -> tuple[bool, str]:
    """Verify pane command allowlist and working directory before pasting."""
    cmd = (pane.get("command") or "").strip().lower()
    win = (pane.get("window") or "").strip()
    cwd = (pane.get("cwd") or "").strip()
    # node is accepted only inside the dedicated Hands window name.
    cmd_ok = cmd in SAFE_HANDS_COMMANDS or (cmd == NODE_COMMAND and win == expected_window)
    if not cmd_ok:
        return (
            False,
            f"Refused tmux paste: pane command '{cmd or '<empty>'}' is not an allowed Hands CLI",
        )
    if not _pane_cwd_inside_root(cwd, resolved_root):
        return (
            False,
            "Refused tmux paste: pane working directory is outside bound project_root",
        )
    return True, ""


class SafeTmuxPointerDelivery:
    """Compose InboxFileDelivery with verified 1-line tmux bracketed-paste delivery."""

    def __init__(
        self,
        *,
        inbox_delivery: HandsDeliveryPort | None = None,
        tmux_runner: TmuxRunner | None = None,
        which_fn: Callable[[str], str | None] | None = None,
        monotonic_fn: Callable[[], float] = time.monotonic,
        sleep_fn: Callable[[float], None] = time.sleep,
        spawn_ready_timeout_s: float = 3.0,
        spawn_poll_interval_s: float = 0.25,
    ) -> None:
        """Wire inbox delivery, tmux runner, binary lookup, and spawn poll clocks."""
        self._inbox = inbox_delivery or InboxFileDelivery()
        self._runner = tmux_runner or _default_tmux_runner
        self._which = which_fn or _default_which
        self._monotonic = monotonic_fn
        self._sleep = sleep_fn
        self._spawn_ready_timeout_s = max(float(spawn_ready_timeout_s), 0.0)
        self._spawn_poll_interval_s = max(float(spawn_poll_interval_s), 0.01)

    def _list_panes(self) -> tuple[list[dict[str, str]], str]:
        """Return all live tmux panes, treating 'no server running' as empty list."""
        rc, out, err = self._runner(
            [
                "list-panes",
                "-a",
                "-F",
                "#{session_name}\t#{window_name}\t#{pane_id}\t#{pane_current_command}\t#{pane_current_path}",
            ]
        )
        if rc != 0:
            lower = err.lower()
            # A missing tmux server is an empty pane list, not a hard crash.
            if "no server running" in lower or "failed to connect" in lower or "can't find" in lower:
                return [], err.strip()
            return [], err.strip() or "tmux list-panes failed"
        panes: list[dict[str, str]] = []
        for raw_line in out.splitlines():
            parts = raw_line.split("\t")
            if len(parts) < 5:
                continue
            panes.append(
                {
                    "session": parts[0].strip(),
                    "window": parts[1].strip(),
                    "pane_id": parts[2].strip(),
                    "command": parts[3].strip(),
                    "cwd": parts[4].strip(),
                }
            )
        return panes, ""

    def _auto_spawn_pane(
        self,
        *,
        tmux_session: str,
        tmux_window: str,
        resolved_root: Path,
        hands_cli: str,
    ) -> tuple[dict[str, str] | None, bool, str]:
        """Lazily spawn a detached session/window running an allowlisted Hands CLI."""
        argv = HANDS_CLI_ARGV.get((hands_cli or "").strip())
        if not argv:
            return None, False, "Select a Hands CLI to enable auto_spawn"
        bin_path = self._which(argv[0])
        if not bin_path:
            return None, False, f"Hands CLI binary '{argv[0]}' not found on host"

        rc_has, _, _ = self._runner(["has-session", "-t", f"={tmux_session}"])
        # Missing session creates a detached session; an existing session gets a new window.
        if rc_has != 0:
            spawn_cmd = [
                "new-session",
                "-d",
                "-s",
                tmux_session,
                "-n",
                tmux_window,
                "-c",
                str(resolved_root),
                "--",
                bin_path,
                *argv[1:],
            ]
        else:
            spawn_cmd = [
                "new-window",
                "-d",
                "-t",
                f"={tmux_session}",
                "-n",
                tmux_window,
                "-c",
                str(resolved_root),
                "--",
                bin_path,
                *argv[1:],
            ]
        rc_sp, _, err_sp = self._runner(spawn_cmd)
        if rc_sp != 0:
            return None, False, f"tmux auto_spawn failed: {(err_sp or '').strip()[:160]}"

        deadline = self._monotonic() + self._spawn_ready_timeout_s
        while True:
            panes, _ = self._list_panes()
            for pane in panes:
                if pane["session"] == tmux_session and pane["window"] == tmux_window:
                    ok, _ = _verify_pane(
                        pane, resolved_root=resolved_root, expected_window=tmux_window
                    )
                    if ok:
                        return pane, True, ""
            remaining = deadline - self._monotonic()
            if remaining <= 0.0:
                break
            self._sleep(min(self._spawn_poll_interval_s, remaining))
        return (
            None,
            True,
            f"Spawned {tmux_session}:{tmux_window}, but Hands CLI was not ready for paste",
        )

    def _fallback(
        self, base: dict[str, Any], warning: str, *, spawned: bool = False
    ) -> dict[str, Any]:
        """Return an inbox_fallback result preserving the written 0600 file."""
        return {
            **base,
            "delivery_mode": "inbox_fallback",
            "tmux_delivered": False,
            "tmux_target": "",
            "tmux_warning": warning,
            "spawned": spawned,
        }

    def deliver(
        self,
        *,
        project_root: Path,
        handoff_id: str,
        xml_text: str,
        metadata: dict[str, Any],
    ) -> dict[str, Any]:
        """Write 0600 inbox XML first, then optionally paste a verified 1-line pointer."""
        # Inbox write always happens first so a tmux refusal still leaves the artifact.
        base = self._inbox.deliver(
            project_root=project_root,
            handoff_id=handoff_id,
            xml_text=xml_text,
            metadata=metadata,
        )
        meta = metadata if isinstance(metadata, dict) else {}
        hands_target = meta.get("hands_target")
        if not isinstance(hands_target, dict) or hands_target.get("driver") != "tmux":
            return {
                **base,
                "delivery_mode": "inbox",
                "tmux_delivered": False,
                "tmux_target": "",
                "tmux_warning": "",
                "spawned": False,
            }

        trigger_text = str(base.get("trigger_text") or "")
        if not TRIGGER_POINTER_RE.fullmatch(trigger_text):
            return self._fallback(base, "Refused unsafe relay trigger text")

        resolved_root, root_err = validate_project_root(str(project_root))
        if resolved_root is None:
            return self._fallback(base, root_err or "invalid project_root")

        raw_session = str(hands_target.get("tmux_session") or "").strip()
        tmux_session = raw_session or _derive_tmux_session(
            str(meta.get("project_slug") or ""), resolved_root
        )
        tmux_window = str(hands_target.get("tmux_window") or "hands").strip()
        if not TMUX_SAFE_NAME_RE.fullmatch(tmux_session) or not TMUX_SAFE_NAME_RE.fullmatch(
            tmux_window
        ):
            return self._fallback(base, "Invalid tmux session or window name")

        panes, list_err = self._list_panes()
        matching = [
            p for p in panes if p["session"] == tmux_session and p["window"] == tmux_window
        ]

        target_pane: dict[str, str] | None = None
        refusal_reason = ""
        spawned = False

        if matching:
            # Never auto_spawn over an existing window; verify existing panes strictly.
            for pane in matching:
                ok, reason = _verify_pane(
                    pane, resolved_root=resolved_root, expected_window=tmux_window
                )
                if ok:
                    target_pane = pane
                    break
                if not refusal_reason:
                    refusal_reason = reason
            if target_pane is None:
                return self._fallback(base, refusal_reason or "No verified Hands pane found")
        elif hands_target.get("auto_spawn") is True:
            target_pane, spawned, spawn_err = self._auto_spawn_pane(
                tmux_session=tmux_session,
                tmux_window=tmux_window,
                resolved_root=resolved_root,
                hands_cli=str(hands_target.get("hands_cli") or ""),
            )
            if target_pane is None:
                return self._fallback(base, spawn_err, spawned=spawned)
        else:
            detail = (
                f"tmux target {tmux_session}:{tmux_window} not found"
                + (f" ({list_err})" if list_err else "")
            )
            return self._fallback(base, detail)

        # Paste strictly the validated 1-line inbox pointer via bracketed paste.
        buf_name = f"bv_relay_{re.sub(r'[^A-Za-z0-9_]', '_', handoff_id)[:48]}"
        rc_set, _, err_set = self._runner(["set-buffer", "-b", buf_name, "--", trigger_text])
        if rc_set != 0:
            return self._fallback(
                base,
                f"tmux set-buffer failed: {(err_set or '').strip()[:160]}",
                spawned=spawned,
            )
        rc_paste, _, err_paste = self._runner(
            ["paste-buffer", "-p", "-d", "-b", buf_name, "-t", target_pane["pane_id"]]
        )
        if rc_paste != 0:
            # paste-buffer -d deletes on success only; clean the named buffer on failure.
            self._runner(["delete-buffer", "-b", buf_name])
            return self._fallback(
                base,
                f"tmux paste-buffer failed: {(err_paste or '').strip()[:160]}",
                spawned=spawned,
            )
        rc_enter, _, err_enter = self._runner(
            ["send-keys", "-t", target_pane["pane_id"], "Enter"]
        )
        if rc_enter != 0:
            return self._fallback(
                base,
                f"tmux send-keys Enter failed: {(err_enter or '').strip()[:160]}",
                spawned=spawned,
            )
        return {
            **base,
            "delivery_mode": "tmux",
            "tmux_delivered": True,
            "tmux_target": f"{tmux_session}:{tmux_window} ({target_pane['pane_id']})",
            "tmux_warning": "",
            "spawned": spawned,
        }
