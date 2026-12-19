#!/usr/bin/env bash
# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
# Bounded tmux-resurrect boot restore wrapper for the Cognitive Lead web shell.
# Runs restore.sh outside nested `tmux run-shell` in its own process group with a
# hard timeout and guaranteed EXIT process-group cleanup so `tmux_spinner.sh` and
# `tmux switch-client` can never deadlock and leave `/ Restoring...` stuck forever.
set -euo pipefail

# Validate restore timeout (1..120 seconds, default 20).
RESTORE_TIMEOUT="${WEB_SHELL_RESTORE_TIMEOUT:-20}"
if [[ ! "$RESTORE_TIMEOUT" =~ ^[1-9][0-9]*$ ]] || ((${#RESTORE_TIMEOUT} > 3)) || ((10#$RESTORE_TIMEOUT < 1 || 10#$RESTORE_TIMEOUT > 120)); then
	echo "error: WEB_SHELL_RESTORE_TIMEOUT must be an integer between 1 and 120 (got '${RESTORE_TIMEOUT}')" >&2
	exit 2
fi

command -v tmux >/dev/null || exit 0
command -v python3 >/dev/null || exit 0

# Idempotent once-per-server guard so sourcing tmux.conf again never re-triggers boot restore.
ALREADY_RESTORED="$(tmux show-option -gqv @web_shell_restored || true)"
if [[ "$ALREADY_RESTORED" == "1" ]]; then
	exit 0
fi
tmux set-option -g @web_shell_restored 1

RESTORE_SCRIPT="${WEB_SHELL_RESURRECT_RESTORE_SCRIPT:-${HOME}/.config/tmux/plugins/tmux-resurrect/scripts/restore.sh}"
if [[ ! -r "$RESTORE_SCRIPT" ]]; then
	exit 0
fi

# Skip silently when no snapshot has been saved yet.
RESURRECT_DIR="$(tmux show-option -gqv @resurrect-dir || true)"
if [[ -z "$RESURRECT_DIR" ]]; then
	RESURRECT_DIR="${HOME}/.local/share/tmux/resurrect"
elif [[ "$RESURRECT_DIR" == "~/"* ]]; then
	RESURRECT_DIR="${HOME}/${RESURRECT_DIR#~/}"
elif [[ "$RESURRECT_DIR" == "~" ]]; then
	RESURRECT_DIR="${HOME}"
fi
if [[ ! -e "${RESURRECT_DIR}/last" ]]; then
	exit 0
fi

# Detach from any interactive pane context while preserving $TMUX (target server socket).
unset TMUX_PANE

# Supervise restore.sh in a dedicated POSIX process group so every child (including
# tmux_spinner.sh and any hung switch-client) is terminated deterministically on exit or timeout.
python3 - "$RESTORE_SCRIPT" "$RESTORE_TIMEOUT" <<'PY'
import os
import signal
import subprocess
import sys
import time


def _kill_group(pgid: int) -> None:
    """Terminate and reap the entire restore process group so no orphan spinner survives."""
    try:
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        return
    deadline = time.monotonic() + 2.0
    while time.monotonic() < deadline:
        try:
            os.killpg(pgid, 0)
        except ProcessLookupError:
            return
        time.sleep(0.05)
    try:
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def main() -> int:
    restore_script = sys.argv[1]
    timeout_secs = float(sys.argv[2])
    timed_out = False

    proc = subprocess.Popen(
        ["bash", restore_script],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        proc.wait(timeout=timeout_secs)
    except subprocess.TimeoutExpired:
        timed_out = True
    finally:
        _kill_group(proc.pid)
        try:
            proc.wait(timeout=2.0)
        except subprocess.TimeoutExpired:
            pass
        # Always clear any lingering yellow spinner message from the tmux status line.
        msg = "Tmux restore timed out (spinner cleared)" if timed_out else "Tmux restore complete"
        subprocess.run(
            ["tmux", "display-message", "-d", "1500", msg],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=5,
            check=False,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
PY
