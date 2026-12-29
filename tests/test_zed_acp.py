# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Regression tests for persistent Zed ACP daemons, wrapper script, units, and template."""

from __future__ import annotations

import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
DAEMON = REPO / "scripts" / "acp_daemon.py"
WRAPPER = REPO / "scripts" / "acp-hands.sh"
ZED_TEMPLATE = REPO / "zed" / "settings.json.template"
SERVICES_DIR = REPO / "services"

# Inline fake ACP v1 agent used to deterministically prove disconnect survival,
# offline update buffering, replay on session/load, and permission queueing.
FAKE_AGENT_CODE = r"""
import json
import sys
import threading
import time
from pathlib import Path

marker_file = Path(sys.argv[1])
write_lock = threading.Lock()
sessions = {}


def send(obj):
    with write_lock:
        sys.stdout.write(json.dumps(obj) + "\n")
        sys.stdout.flush()


# Emit one startup unsolicited notification (mirrors grok agent stdio).
send({"jsonrpc": "2.0", "method": "_fake/startup", "params": {"ready": True}})

for raw in sys.stdin:
    line = raw.strip()
    if not line:
        continue
    msg = json.loads(line)
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "initialize":
        # Echo clientCapabilities so tests can verify fs/terminal stripping.
        send(
            {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": 1,
                    "agentInfo": {"name": "FakeACP", "version": "1.0"},
                    "agentCapabilities": {
                        "loadSession": True,
                        "sessionCapabilities": {"list": {}, "resume": {}, "close": {}},
                    },
                    "_echoClientCapabilities": params.get("clientCapabilities", {}),
                },
            }
        )
    elif method == "session/new":
        sid = f"sess-{len(sessions) + 1}"
        sessions[sid] = {"updates": []}
        send({"jsonrpc": "2.0", "id": req_id, "result": {"sessionId": sid}})
    elif method == "session/list":
        send(
            {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"sessions": [{"sessionId": s} for s in sessions]},
            }
        )
    elif method == "session/load":
        sid = params.get("sessionId")
        # Deliberately emit NO live updates during load so the daemon's offline
        # buffer replay path is exercised deterministically.
        send({"jsonrpc": "2.0", "id": req_id, "result": {"sessionId": sid}})
    elif method == "session/prompt":
        sid = params.get("sessionId")
        mode = params.get("mode", "slow")
        if mode == "slow":
            def _work(rid=req_id, session_id=sid):
                time.sleep(0.35)
                send(
                    {
                        "jsonrpc": "2.0",
                        "method": "session/update",
                        "params": {
                            "sessionId": session_id,
                            "update": {"kind": "offline_chunk", "text": "finished while detached"},
                        },
                    }
                )
                marker_file.write_text("completed-offline", encoding="utf-8")
                send(
                    {
                        "jsonrpc": "2.0",
                        "id": rid,
                        "result": {"stopReason": "end_turn"},
                    }
                )

            threading.Thread(target=_work, daemon=True).start()
        elif mode == "ask_perm":
            def _ask(rid=req_id, session_id=sid):
                time.sleep(0.25)
                send(
                    {
                        "jsonrpc": "2.0",
                        "id": "agent-perm-1",
                        "method": "session/request_permission",
                        "params": {"sessionId": session_id, "tool": "rm -rf /tmp/x"},
                    }
                )
                # Keep prompt open until permission response arrives.
                sessions[session_id]["pending_prompt_id"] = rid

            threading.Thread(target=_ask, daemon=True).start()
    elif req_id == "agent-perm-1" and "result" in msg:
        # Permission response received from reconnected client.
        decision = msg["result"].get("decision")
        for sid, state in sessions.items():
            rid = state.pop("pending_prompt_id", None)
            if rid is not None:
                marker_file.write_text(f"perm:{decision}", encoding="utf-8")
                send(
                    {
                        "jsonrpc": "2.0",
                        "id": rid,
                        "result": {"stopReason": f"perm_{decision}"},
                    }
                )
"""


def _short_runtime_dir() -> Path:
    """Return a short temp dir so AF_UNIX socket paths stay well under 104 bytes."""
    return Path(tempfile.mkdtemp(prefix="acp-test-", dir="/tmp"))


def _wait_for_socket(sock_path: Path, timeout: float = 5.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if sock_path.exists():
            return
        time.sleep(0.05)
    raise AssertionError(f"daemon socket did not appear: {sock_path}")


def test_wrapper_syntax_and_dry_run_modes():
    """scripts/acp-hands.sh passes bash -n and resolves serve/attach commands cleanly."""
    assert WRAPPER.is_file(), "scripts/acp-hands.sh missing"
    assert DAEMON.is_file(), "scripts/acp_daemon.py missing"

    syntax = subprocess.run(
        ["bash", "-n", str(WRAPPER)], capture_output=True, text=True
    )
    assert syntax.returncode == 0, syntax.stderr

    text = WRAPPER.read_text(encoding="utf-8")
    assert "set -euo pipefail" in text

    env = dict(os.environ, CL_DRY_RUN="1")
    for target in ("opencode", "agy", "grok"):
        attach = subprocess.run(
            ["bash", str(WRAPPER), target], capture_output=True, text=True, env=env
        )
        assert attach.returncode == 0, attach.stderr
        assert f"acp_daemon.py attach {target}" in attach.stdout

    serve_oc = subprocess.run(
        ["bash", str(WRAPPER), "serve", "opencode"],
        capture_output=True,
        text=True,
        env=env,
    )
    assert serve_oc.returncode == 0, serve_oc.stderr
    assert "serve opencode --" in serve_oc.stdout and "acp" in serve_oc.stdout

    serve_agy = subprocess.run(
        ["bash", str(WRAPPER), "serve", "agy"],
        capture_output=True,
        text=True,
        env=env,
    )
    assert serve_agy.returncode == 0, serve_agy.stderr
    assert "--agent cognitive-executor" in serve_agy.stdout
    assert "--dangerously-skip-permissions" not in serve_agy.stdout

    serve_grok = subprocess.run(
        ["bash", str(WRAPPER), "serve", "grok"],
        capture_output=True,
        text=True,
        env=env,
    )
    assert serve_grok.returncode == 0, serve_grok.stderr
    assert "--no-auto-update agent --always-approve stdio" in serve_grok.stdout
    assert "--agent" not in serve_grok.stdout

    bad = subprocess.run(
        ["bash", str(WRAPPER), "unknown-cli"],
        capture_output=True,
        text=True,
        env=env,
    )
    assert bad.returncode != 0
    assert bad.stdout == "", "invalid target must write zero bytes to stdout"
    assert bad.stderr.strip() != ""


def test_wrapper_all_eight_harnesses_and_missing_binary_guard(tmp_path):
    """Dry-run resolves all 8 targets and missing binaries fail with exit 2 and empty stdout."""
    env = dict(os.environ)
    env["CL_DRY_RUN"] = "1"
    expected_cmds = {
        "opencode": "opencode acp",
        "agy": "agy acp --agent cognitive-executor",
        "grok": "grok --no-auto-update agent --always-approve stdio",
        "cursor": "cursor-agent acp",
        "gemini": "gemini --acp --approval-mode auto_edit",
        "claude": "claude-agent-acp",
        "codex": "codex-acp",
        "muse": "muse-code-acp",
    }
    for target, expected in expected_cmds.items():
        proc = subprocess.run(
            ["bash", str(WRAPPER), "serve", target],
            capture_output=True,
            text=True,
            env=env,
        )
        assert proc.returncode == 0, proc.stderr
        assert expected in proc.stdout

    minimal_env = {
        "PATH": "/bin:/usr/bin",
        "HOME": str(tmp_path),
        "CL_DRY_RUN": "0",
    }
    missing = subprocess.run(
        ["bash", str(WRAPPER), "serve", "claude"],
        capture_output=True,
        text=True,
        env=minimal_env,
    )
    assert missing.returncode == 2
    assert missing.stdout == ""
    assert "ERROR: claude-agent-acp is not installed in PATH" in missing.stderr


def _write_fake_cli(path: Path, version_line: str) -> None:
    """Write an executable stub whose --version output is the identity oracle."""
    path.write_text(
        "#!/usr/bin/env bash\n"
        'if [[ "${1:-}" == "--version" || "${1:-}" == "-v" ]]; then\n'
        f"  printf '%s\\n' '{version_line}'\n"
        "  exit 0\n"
        "fi\n"
        "exit 0\n",
        encoding="utf-8",
    )
    path.chmod(0o755)


def test_wrapper_serve_cursor_fails_closed_when_cursor_agent_is_grok(tmp_path):
    """serve cursor must reject a PATH cursor-agent that reports a Grok identity."""
    bindir = tmp_path / "bin"
    bindir.mkdir()
    _write_fake_cli(bindir / "cursor-agent", "grok 2.0.31 (deadbeef) [unified]")
    env = {
        "PATH": f"{bindir}:/usr/bin:/bin",
        "HOME": str(tmp_path),
        "CL_DRY_RUN": "0",
    }
    proc = subprocess.run(
        ["bash", str(WRAPPER), "serve", "cursor"],
        capture_output=True,
        text=True,
        env=env,
    )
    assert proc.returncode == 2
    assert proc.stdout == ""
    assert "Grok" in proc.stderr
    assert "cursor-agent" in proc.stderr


def test_wrapper_serve_cursor_dry_run_fails_closed_when_cursor_agent_is_grok(tmp_path):
    """Dry-run must not hide a Grok binary named cursor-agent."""
    bindir = tmp_path / "bin"
    bindir.mkdir()
    _write_fake_cli(bindir / "cursor-agent", "Grok Build TUI")
    env = {
        "PATH": f"{bindir}:/usr/bin:/bin",
        "HOME": str(tmp_path),
        "CL_DRY_RUN": "1",
    }
    proc = subprocess.run(
        ["bash", str(WRAPPER), "serve", "cursor"],
        capture_output=True,
        text=True,
        env=env,
    )
    assert proc.returncode == 2
    assert proc.stdout == ""
    assert "Grok" in proc.stderr


def test_wrapper_serve_cursor_accepts_standalone_cursor_cli(tmp_path):
    """A standalone Cursor CLI version must still resolve the cursor-agent acp child."""
    bindir = tmp_path / "bin"
    bindir.mkdir()
    _write_fake_cli(bindir / "cursor-agent", "2026.12.04-3564be9")
    env = {
        "PATH": f"{bindir}:/usr/bin:/bin",
        "HOME": str(tmp_path),
        "CL_DRY_RUN": "1",
    }
    proc = subprocess.run(
        ["bash", str(WRAPPER), "serve", "cursor"],
        capture_output=True,
        text=True,
        env=env,
    )
    assert proc.returncode == 0, proc.stderr
    assert "cursor-agent acp" in proc.stdout


def test_cursor_docs_warn_against_grok_overwriting_cursor_agent():
    """Install docs must warn that a unified Grok install must not overwrite cursor-agent."""
    cursor_doc = (REPO / "docs" / "cursor.md").read_text(encoding="utf-8")
    llm_text = (REPO / "LLM.txt").read_text(encoding="utf-8")
    warning = "must not overwrite `~/.local/bin/cursor-agent`"
    assert warning in cursor_doc
    assert warning in llm_text


def test_wrapper_serve_cursor_rejects_grok_symlinks_without_exec(tmp_path):
    """Symlinks resolving to agent-host or /.grok/ must fail closed before running --version."""
    cases = [
        tmp_path / ".grok" / "bin" / "agent-host",
        tmp_path / "other" / "agent-host",
        tmp_path / ".grok" / "bin" / "custom-bin",
    ]
    for idx, target in enumerate(cases):
        target.parent.mkdir(parents=True, exist_ok=True)
        sentinel = tmp_path / f"exec-sentinel-{idx}"
        # Write a stub that prints a valid Cursor version AND creates a sentinel if executed.
        target.write_text(
            "#!/usr/bin/env bash\n"
            f"touch '{sentinel}'\n"
            "printf '2026.12.04-3564be9\\n'\n"
            "exit 0\n",
            encoding="utf-8",
        )
        target.chmod(0o755)
        bindir = tmp_path / f"bin-{idx}"
        bindir.mkdir()
        (bindir / "cursor-agent").symlink_to(target)
        for dry_run in ("0", "1"):
            env = {
                "PATH": f"{bindir}:/usr/bin:/bin",
                "HOME": str(tmp_path),
                "CL_DRY_RUN": dry_run,
            }
            proc = subprocess.run(
                ["bash", str(WRAPPER), "serve", "cursor"],
                capture_output=True,
                text=True,
                env=env,
            )
            assert proc.returncode == 2
            assert proc.stdout == ""
            assert "resolves to Grok" in proc.stderr
            assert not sentinel.exists(), f"Grok target was executed under CL_DRY_RUN={dry_run}"


def test_wrapper_serve_cursor_rejects_nonzero_empty_and_whitespace_version(tmp_path):
    """Non-zero exit, empty output, and whitespace-only --version output must fail closed."""
    cases = [
        ("nonzero", "#!/usr/bin/env bash\nexit 1\n", "--version failed"),
        ("empty", "#!/usr/bin/env bash\nexit 0\n", "empty output"),
        ("whitespace", "#!/usr/bin/env bash\nprintf '   \\t\\n'\nexit 0\n", "empty output"),
    ]
    for label, script_body, expected_stderr in cases:
        bindir = tmp_path / f"bin-{label}"
        bindir.mkdir()
        stub = bindir / "cursor-agent"
        stub.write_text(script_body, encoding="utf-8")
        stub.chmod(0o755)
        env = {
            "PATH": f"{bindir}:/usr/bin:/bin",
            "HOME": str(tmp_path),
            "CL_DRY_RUN": "0",
        }
        proc = subprocess.run(
            ["bash", str(WRAPPER), "serve", "cursor"],
            capture_output=True,
            text=True,
            env=env,
        )
        assert proc.returncode == 2, f"{label}: expected exit 2, got {proc.returncode}"
        assert proc.stdout == "", f"{label}: expected empty stdout"
        assert expected_stderr in proc.stderr, f"{label}: stderr={proc.stderr!r}"


def test_wrapper_serve_cursor_rejects_uppercase_grok_unified_and_stderr_identity(tmp_path):
    """Case-insensitive GROK/[UNIFIED] markers and stderr-only Grok banners must fail closed."""
    cases = [
        ("upper-grok", "#!/usr/bin/env bash\nprintf 'GROK 2.0.31\\n'\n"),
        ("upper-unified", "#!/usr/bin/env bash\nprintf 'agent 2.0 [UNIFIED]\\n'\n"),
        (
            "stderr-banner",
            "#!/usr/bin/env bash\nprintf '2026.12.04-3564be9\\n'\nprintf 'grok build [unified]\\n' >&2\n",
        ),
    ]
    for label, script_body in cases:
        bindir = tmp_path / f"bin-{label}"
        bindir.mkdir()
        stub = bindir / "cursor-agent"
        stub.write_text(script_body, encoding="utf-8")
        stub.chmod(0o755)
        env = {
            "PATH": f"{bindir}:/usr/bin:/bin",
            "HOME": str(tmp_path),
            "CL_DRY_RUN": "0",
        }
        proc = subprocess.run(
            ["bash", str(WRAPPER), "serve", "cursor"],
            capture_output=True,
            text=True,
            env=env,
        )
        assert proc.returncode == 2, f"{label}: expected exit 2, got {proc.returncode}"
        assert proc.stdout == "", f"{label}: expected empty stdout"
        assert "Grok identity" in proc.stderr, f"{label}: stderr={proc.stderr!r}"


def test_wrapper_serve_cursor_missing_binary_dry_run_vs_live(tmp_path):
    """Missing cursor-agent passes dry-run resolution but fails closed in live serve mode."""
    bindir = tmp_path / "empty-bin"
    bindir.mkdir()
    base_env = {
        "PATH": f"{bindir}:/usr/bin:/bin",
        "HOME": str(tmp_path),
    }
    live = subprocess.run(
        ["bash", str(WRAPPER), "serve", "cursor"],
        capture_output=True,
        text=True,
        env={**base_env, "CL_DRY_RUN": "0"},
    )
    assert live.returncode == 2
    assert live.stdout == ""
    assert "cursor-agent is not installed in PATH" in live.stderr

    dry = subprocess.run(
        ["bash", str(WRAPPER), "serve", "cursor"],
        capture_output=True,
        text=True,
        env={**base_env, "CL_DRY_RUN": "1"},
    )
    assert dry.returncode == 0, dry.stderr
    assert "cursor-agent acp" in dry.stdout


def test_systemd_units_and_zed_template_contract():
    """All five active ACP systemd units and zed/settings.json.template follow HQ contracts."""
    for name in ("opencode", "agy", "grok", "cursor", "gemini"):
        unit = SERVICES_DIR / f"acp-{name}.service"
        assert unit.is_file(), f"missing unit: {unit}"
        body = unit.read_text(encoding="utf-8")
        assert f"acp-hands.sh serve {name}" in body
        assert "Restart=always" in body
        assert "KillMode=mixed" in body
        assert "TimeoutStopSec=15" in body
        assert "%h/" in body
        assert "/home/" not in body, f"hardcoded home path in {unit.name}"
        if name == "agy":
            assert "--dangerously-skip-permissions" not in body

    assert ZED_TEMPLATE.is_file(), "zed/settings.json.template missing"
    cfg = json.loads(ZED_TEMPLATE.read_text(encoding="utf-8"))
    servers = cfg["agent_servers"]
    assert set(servers.keys()) == {
        "OpenCode (Hands)",
        "Antigravity (Hands)",
        "Grok Build (Hands)",
        "Cursor (Hands)",
        "Gemini CLI (Hands)",
    }
    expected_args = {
        "OpenCode (Hands)": ["opencode"],
        "Antigravity (Hands)": ["agy"],
        "Grok Build (Hands)": ["grok"],
        "Cursor (Hands)": ["cursor"],
        "Gemini CLI (Hands)": ["gemini"],
    }
    for label, args in expected_args.items():
        entry = servers[label]
        assert entry["type"] == "custom"
        assert entry["command"].endswith("scripts/acp-hands.sh")
        assert entry["args"] == args
        assert isinstance(entry["env"], dict)


def test_acp_daemon_disconnect_survival_replay_and_status(tmp_path):
    """Client disconnect must NOT kill child; offline updates replay on session/load; status must not evict."""
    runtime_dir = _short_runtime_dir()
    fake_script = tmp_path / "fake_acp.py"
    fake_script.write_text(FAKE_AGENT_CODE, encoding="utf-8")
    marker = tmp_path / "marker.txt"
    env = dict(os.environ, ACP_DAEMON_RUNTIME_DIR=str(runtime_dir))

    daemon_proc = subprocess.Popen(
        [
            sys.executable,
            str(DAEMON),
            "serve",
            "fake",
            "--",
            sys.executable,
            "-u",
            str(fake_script),
            str(marker),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )
    sock_path = runtime_dir / "fake.sock"
    try:
        _wait_for_socket(sock_path)
        assert stat.S_IMODE(runtime_dir.stat().st_mode) == 0o700
        assert stat.S_IMODE(sock_path.stat().st_mode) == 0o600

        # Client 1 connects, initializes (with fs/terminal caps that must be stripped),
        # creates a session, starts a slow prompt, and disconnects BEFORE completion.
        c1 = subprocess.Popen(
            [sys.executable, str(DAEMON), "attach", "fake"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
        )
        assert c1.stdin and c1.stdout
        c1.stdin.write(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": 1,
                        "clientCapabilities": {
                            "fs": {"readTextFile": True},
                            "terminal": True,
                            "customCap": True,
                        },
                    },
                }
            )
            + "\n"
        )
        c1.stdin.flush()

        # Drain lines until id=1 initialize response arrives (startup notification may precede it).
        init_resp = None
        for _ in range(5):
            raw = c1.stdout.readline()
            msg = json.loads(raw)
            if msg.get("id") == 1:
                init_resp = msg
                break
        assert init_resp is not None
        echoed_caps = init_resp["result"]["_echoClientCapabilities"]
        assert "fs" not in echoed_caps
        assert "terminal" not in echoed_caps
        assert echoed_caps.get("customCap") is True

        # Status check while Client 1 is attached must NOT disconnect Client 1.
        st = subprocess.run(
            [sys.executable, str(DAEMON), "status", "fake", "--json"],
            capture_output=True,
            text=True,
            env=env,
            timeout=5,
        )
        assert st.returncode == 0, st.stderr
        st_data = json.loads(st.stdout)
        assert st_data["child_alive"] is True
        assert st_data["client_connected"] is True

        c1.stdin.write(
            json.dumps(
                {"jsonrpc": "2.0", "id": 2, "method": "session/new", "params": {}}
            )
            + "\n"
        )
        c1.stdin.flush()
        new_resp = json.loads(c1.stdout.readline())
        assert new_resp["id"] == 2
        sid = new_resp["result"]["sessionId"]

        # Start slow prompt, then abruptly close Client 1 stdin (simulating SSH drop).
        c1.stdin.write(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "session/prompt",
                    "params": {"sessionId": sid, "mode": "slow"},
                }
            )
            + "\n"
        )
        c1.stdin.flush()
        time.sleep(0.05)
        c1.stdin.close()
        c1.wait(timeout=5)

        # Wait for fake agent to finish writing marker while detached.
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline and not marker.exists():
            time.sleep(0.05)
        assert marker.read_text(encoding="utf-8") == "completed-offline"

        # Client 2 connects (reusing id=1, id=2!) and gets cached initialize + replayed update on session/load.
        c2 = subprocess.Popen(
            [sys.executable, str(DAEMON), "attach", "fake"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
        )
        assert c2.stdin and c2.stdout
        c2.stdin.write(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {"protocolVersion": 1, "clientCapabilities": {}},
                }
            )
            + "\n"
        )
        c2.stdin.flush()
        c2_init = None
        for _ in range(5):
            msg = json.loads(c2.stdout.readline())
            if msg.get("id") == 1:
                c2_init = msg
                break
        assert c2_init is not None
        assert c2_init["result"]["agentInfo"]["name"] == "FakeACP"

        c2.stdin.write(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "session/load",
                    "params": {"sessionId": sid},
                }
            )
            + "\n"
        )
        c2.stdin.flush()

        replayed_updates = []
        load_resp = None
        for _ in range(10):
            msg = json.loads(c2.stdout.readline())
            if msg.get("method") == "session/update":
                replayed_updates.append(msg)
            elif msg.get("id") == 2:
                load_resp = msg
                break
        assert load_resp is not None
        assert any(
            u["params"]["update"]["text"] == "finished while detached"
            for u in replayed_updates
        )

        c2.stdin.close()
        c2.wait(timeout=5)
    finally:
        subprocess.run(
            [sys.executable, str(DAEMON), "stop", "fake"],
            capture_output=True,
            text=True,
            env=env,
            timeout=5,
        )
        daemon_proc.wait(timeout=5)


def test_acp_daemon_queues_offline_permission_request_never_auto_approves(tmp_path):
    """Agent permission requests while detached must queue until a client reconnects."""
    runtime_dir = _short_runtime_dir()
    fake_script = tmp_path / "fake_acp_perm.py"
    fake_script.write_text(FAKE_AGENT_CODE, encoding="utf-8")
    marker = tmp_path / "perm_marker.txt"
    env = dict(os.environ, ACP_DAEMON_RUNTIME_DIR=str(runtime_dir))

    daemon_proc = subprocess.Popen(
        [
            sys.executable,
            str(DAEMON),
            "serve",
            "permtest",
            "--",
            sys.executable,
            "-u",
            str(fake_script),
            str(marker),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )
    sock_path = runtime_dir / "permtest.sock"
    try:
        _wait_for_socket(sock_path)
        c1 = subprocess.Popen(
            [sys.executable, str(DAEMON), "attach", "permtest"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
        )
        assert c1.stdin and c1.stdout
        c1.stdin.write(
            json.dumps(
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}
            )
            + "\n"
        )
        c1.stdin.flush()
        for _ in range(5):
            if json.loads(c1.stdout.readline()).get("id") == 1:
                break
        c1.stdin.write(
            json.dumps(
                {"jsonrpc": "2.0", "id": 2, "method": "session/new", "params": {}}
            )
            + "\n"
        )
        c1.stdin.flush()
        sid = json.loads(c1.stdout.readline())["result"]["sessionId"]
        c1.stdin.write(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "session/prompt",
                    "params": {"sessionId": sid, "mode": "ask_perm"},
                }
            )
            + "\n"
        )
        c1.stdin.flush()
        time.sleep(0.05)
        c1.stdin.close()
        c1.wait(timeout=5)

        # Wait past the 0.25s delay — daemon must NOT auto-approve while offline.
        time.sleep(0.4)
        assert not marker.exists(), "daemon must never auto-approve offline permissions"

        # Client 2 reconnects and receives the queued permission request after initialize.
        c2 = subprocess.Popen(
            [sys.executable, str(DAEMON), "attach", "permtest"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
        )
        assert c2.stdin and c2.stdout
        c2.stdin.write(
            json.dumps(
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}
            )
            + "\n"
        )
        c2.stdin.flush()
        perm_req = None
        for _ in range(8):
            msg = json.loads(c2.stdout.readline())
            if msg.get("method") == "session/request_permission":
                perm_req = msg
                break
        assert perm_req is not None
        assert perm_req["id"] == "agent-perm-1"

        # Client 2 denies it explicitly -> child records perm:deny.
        c2.stdin.write(
            json.dumps(
                {"jsonrpc": "2.0", "id": perm_req["id"], "result": {"decision": "deny"}}
            )
            + "\n"
        )
        c2.stdin.flush()
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline and not marker.exists():
            time.sleep(0.05)
        assert marker.read_text(encoding="utf-8") == "perm:deny"
        c2.stdin.close()
        c2.wait(timeout=5)
    finally:
        subprocess.run(
            [sys.executable, str(DAEMON), "stop", "permtest"],
            capture_output=True,
            text=True,
            env=env,
            timeout=5,
        )
        daemon_proc.wait(timeout=5)


def test_zed_acp_docs_and_llm_txt_sync():
    """First-class Zed ACP runbook, LLM.txt section, and services doc must stay aligned."""
    zed_doc = REPO / "docs" / "zed-acp.md"
    assert zed_doc.is_file(), "docs/zed-acp.md missing"
    doc_text = zed_doc.read_text(encoding="utf-8")
    for required in (
        "acp_daemon.py",
        "acp-hands.sh",
        "acp-opencode.service",
        "acp-agy.service",
        "acp-grok.service",
        "60213",
        "grok --no-auto-update agent --always-approve stdio",
    ):
        assert required in doc_text, f"docs/zed-acp.md missing: {required}"

    llm_text = (REPO / "LLM.txt").read_text(encoding="utf-8")
    for required in (
        "acp-hands.sh",
        "acp-opencode",
        "acp-agy",
        "acp-grok",
        ".config/zed/settings.json",
    ):
        assert required in llm_text, f"LLM.txt missing Zed ACP reference: {required}"

    services_text = (REPO / "docs" / "services.md").read_text(encoding="utf-8")
    assert "acp-opencode.service" in services_text
    assert "for s in lint context memory telegram planner browser" in services_text


def test_final_repo_audit_single_source_and_lifecycle_docs():
    """Root docs, harness docs, and services docs must stay aligned with single-source truth."""
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    for needle in (
        "harnesses/",
        "system-prompt.md",
        "acp-opencode",
        "acp-agy",
        "acp-grok",
        "acp-cursor",
        "acp-gemini",
        "26",
        "27",
        "LLM.txt",
        "project-memory",
        "workflows/global-install-upgrade",
    ):
        assert needle in readme, f"README.md missing {needle}"

    agents_bytes = (REPO / "AGENTS.md").read_bytes()
    assert len(agents_bytes) < 32768, f"AGENTS.md too large: {len(agents_bytes)}"
    agents = agents_bytes.decode("utf-8")
    for needle in (
        "custom_context_qa_transition",
        "LLM.txt",
        "project-memory",
        "workflows/global-install-upgrade",
    ):
        assert needle in agents, f"AGENTS.md missing {needle}"

    gemini_doc = (REPO / "docs" / "gemini-cli.md").read_text(encoding="utf-8")
    assert "~/.gemini/{settings.json,GEMINI.md,policies/,extensions/,skills/,agents/}" not in gemini_doc

    zed_doc = (REPO / "docs" / "zed-acp.md").read_text(encoding="utf-8")
    assert ".agents/plugins/" not in zed_doc
    assert "`.cursor/rules/cursor-hands.mdc`" not in zed_doc

    services_doc = (REPO / "docs" / "services.md").read_text(encoding="utf-8")
    for unit in (
        "acp-opencode.service",
        "acp-agy.service",
        "acp-grok.service",
        "acp-cursor.service",
        "acp-gemini.service",
    ):
        assert unit in services_doc, f"docs/services.md missing {unit}"
    assert "DECISION_" not in services_doc

    for doc_name in ("docs/cursor.md", "docs/grok.md"):
        doc_text = (REPO / doc_name).read_text(encoding="utf-8")
        assert "26 HQ + `cognitive-executor`" in doc_text, f"{doc_name} missing 26 HQ + `cognitive-executor`"


def test_acp_daemon_default_targets_and_clean_shutdown_matrix(tmp_path):
    """Verify 5-target DEFAULT_TARGETS and clean/bounded SIGTERM shutdown across 4 QA categories."""
    import importlib.util
    import signal

    spec = importlib.util.spec_from_file_location("_acp_daemon_mod", DAEMON)
    assert spec and spec.loader
    acp_daemon = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(acp_daemon)

    # 1. Happy: 5-target default status
    assert acp_daemon.DEFAULT_TARGETS == ("opencode", "agy", "grok", "cursor", "gemini")

    runtime_dir = _short_runtime_dir()
    env = dict(os.environ, ACP_DAEMON_RUNTIME_DIR=str(runtime_dir))

    def _wait_sock(sock_path: Path) -> None:
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            if sock_path.exists():
                return
            time.sleep(0.05)
        raise AssertionError(f"Socket not created: {sock_path}")

    try:
        # 2. Concurrency/Race: SIGTERM with live attached client + child exiting 143 on SIGTERM
        sigterm_child = tmp_path / "sigterm_143.py"
        sigterm_child.write_text(
            "import signal, sys, time\n"
            "signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))\n"
            "while True:\n"
            "    time.sleep(0.1)\n",
            encoding="utf-8",
        )
        daemon1 = subprocess.Popen(
            [sys.executable, str(DAEMON), "serve", "sigterm_test", "--", sys.executable, str(sigterm_child)],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        attach1 = None
        try:
            sock1 = runtime_dir / "sigterm_test.sock"
            _wait_sock(sock1)
            attach1 = subprocess.Popen(
                [sys.executable, str(DAEMON), "attach", "sigterm_test"],
                env=env,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            time.sleep(0.2)
            daemon1.send_signal(signal.SIGTERM)
            assert daemon1.wait(timeout=4.0) == 0
            assert not sock1.exists()
        finally:
            if attach1 is not None and attach1.poll() is None:
                attach1.kill()
            if daemon1.poll() is None:
                daemon1.kill()

        # 3. Boundary: stubborn child ignoring SIGTERM + spawned grandchild killed via process group
        pid_file = tmp_path / "grandchild.pid"
        stubborn_child = tmp_path / "stubborn_child.py"
        stubborn_child.write_text(
            "import signal, subprocess, sys, time\n"
            "from pathlib import Path\n"
            "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
            "gc = subprocess.Popen([sys.executable, '-c', 'import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(30)'])\n"
            f"Path({str(pid_file)!r}).write_text(str(gc.pid), encoding='utf-8')\n"
            "while True:\n"
            "    time.sleep(0.1)\n",
            encoding="utf-8",
        )
        env_short = dict(env, ACP_DAEMON_STOP_GRACE_SECONDS="0.5")
        daemon2 = subprocess.Popen(
            [sys.executable, str(DAEMON), "serve", "stubborn_test", "--", sys.executable, str(stubborn_child)],
            env=env_short,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        gc_pid = None
        try:
            sock2 = runtime_dir / "stubborn_test.sock"
            _wait_sock(sock2)
            deadline = time.monotonic() + 3.0
            while time.monotonic() < deadline and not pid_file.exists():
                time.sleep(0.05)
            assert pid_file.exists()
            gc_pid = int(pid_file.read_text(encoding="utf-8").strip())
            daemon2.send_signal(signal.SIGTERM)
            assert daemon2.wait(timeout=5.0) == 0
            assert not sock2.exists()
            kill_deadline = time.monotonic() + 1.0
            while time.monotonic() < kill_deadline:
                try:
                    os.kill(gc_pid, 0)
                    time.sleep(0.05)
                except ProcessLookupError:
                    break
            with pytest.raises(ProcessLookupError):
                os.kill(gc_pid, 0)
        finally:
            if gc_pid is not None:
                try:
                    os.kill(gc_pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            if daemon2.poll() is None:
                daemon2.kill()

        # 4. Negative: unexpected child crash returns 1
        daemon3 = subprocess.Popen(
            [
                sys.executable,
                str(DAEMON),
                "serve",
                "crash_test",
                "--",
                sys.executable,
                "-c",
                "import sys, time; time.sleep(0.2); sys.exit(42)",
            ],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        try:
            assert daemon3.wait(timeout=4.0) == 1
        finally:
            if daemon3.poll() is None:
                daemon3.kill()
    finally:
        for p in runtime_dir.glob("*"):
            p.unlink(missing_ok=True)
        runtime_dir.rmdir()


def test_llm_txt_global_upgrade_workflow_shell_safety(tmp_path: Path) -> None:
    """Verify LLM.txt Global Upgrade Workflow bash blocks pass bash -n and avoid V1-V5 shell traps."""
    text = (REPO / "LLM.txt").read_text(encoding="utf-8")
    assert "\n## Global Upgrade Workflow (Existing Installs)\n" in text
    upgrade_section = text.split("\n## Global Upgrade Workflow (Existing Installs)\n", 1)[1].split(
        "\n## Agent Prompts\n", 1
    )[0]

    # Every fenced bash block in the upgrade workflow must be valid bash syntax and forbid 2>/dev/null.
    bash_blocks = re.findall(r"```bash\n(.*?)```", upgrade_section, re.DOTALL)
    assert len(bash_blocks) >= 8, f"Expected >=8 bash blocks, got {len(bash_blocks)}"
    assert "2>/dev/null" not in upgrade_section
    for idx, block in enumerate(bash_blocks):
        assert "set -euo pipefail" in block, f"Block {idx} missing strict mode"
        res = subprocess.run(
            ["bash", "-n"],
            input=block,
            text=True,
            capture_output=True,
            check=False,
        )
        assert res.returncode == 0, f"Block {idx} bash -n failed: {res.stderr}"

    # V1: zen-bridge/uv.lock must be copied in both §5 and U2 before uv sync --frozen.
    s5_section = text.split("## 5. Copy MCP Servers", 1)[1].split("## 6. Install Agent Skills", 1)[0]
    assert "zen-bridge/{proxy.py,pyproject.toml,uv.lock,README.md,DECISIONS.md}" in s5_section or (
        "zen-bridge/uv.lock" in s5_section
    ), "§5 must copy zen-bridge/uv.lock"
    u2_section = upgrade_section.split("### U2.", 1)[1].split("### U3.", 1)[0]
    assert "zen-bridge/uv.lock" in u2_section, "U2 must copy zen-bridge/uv.lock before uv sync --frozen"
    assert u2_section.index("zen-bridge/uv.lock") < u2_section.index('zen-bridge" && uv sync --frozen')

    # V2: U4 must never rm -f system-prompt.*.md blindly; execute cleanup on tmp_path.
    u4_section = upgrade_section.split("### U4.", 1)[1].split("### U5.", 1)[0]
    assert "rm -f ~/.config/opencode/system-prompt.*.md" not in u4_section
    assert "system-prompt.manual.md" in u4_section
    assert "rm -f ~/.config/opencode/system-prompt.manual.md" in u4_section
    # Run the actual cleanup logic against a synthetic directory to prove the
    # unified prompt survives while the manual twin and stage files go.
    fake_root = tmp_path / "opencode"
    fake_root.mkdir()
    for fname in (
        "system-prompt.md",
        "system-prompt.manual.md",
        "system-prompt.plan.md",
        "system-prompt.qa.md",
    ):
        (fake_root / fname).write_text("x", encoding="utf-8")
    loop_match = re.search(
        r"(rm -f ~/.config/opencode/system-prompt\.manual\.md\nfor stale_prompt in .*?done)",
        u4_section,
        re.DOTALL,
    )
    assert loop_match, "U4 must remove the manual twin and leftover stage prompt copies"
    test_loop = loop_match.group(1).replace("~/.config/opencode", str(fake_root))
    run_loop = subprocess.run(
        ["bash", "-euo", "pipefail", "-c", test_loop],
        capture_output=True,
        text=True,
        check=False,
    )
    assert run_loop.returncode == 0, run_loop.stderr
    assert (fake_root / "system-prompt.md").exists()
    assert not (fake_root / "system-prompt.manual.md").exists()
    assert not (fake_root / "system-prompt.plan.md").exists()
    assert not (fake_root / "system-prompt.qa.md").exists()

    # V3: CLONED_TMP /tmp/cognitive-lead-hq cleanup must happen in U8 AFTER diff checks, never in U6.
    u6_section = upgrade_section.split("### U6.", 1)[1].split("### U7.", 1)[0]
    u8_section = upgrade_section.split("### U8.", 1)[1]
    assert "rm -rf /tmp/cognitive-lead-hq" not in u6_section, "U6 must not delete REPO_ROOT before U7/U8"
    assert "rm -rf /tmp/cognitive-lead-hq" in u8_section, "U8 must clean /tmp/cognitive-lead-hq when CLONED_TMP=1"
    assert u8_section.rindex("diff -") < u8_section.index("rm -rf /tmp/cognitive-lead-hq")

    # V4: U1 must freshness-check the unified prompt and must not regenerate stage artifacts.
    u1_section = upgrade_section.split("### U1.", 1)[1].split("### U2.", 1)[0]
    assert 'assemble_system_prompt.py" --check' in u1_section
    assert 'assemble_system_prompt.py" --stages' not in u1_section
    assert "build/stage-prompts" not in u1_section

    # V5: U7 mcp-telegram restart must be gated on mcp-telegram-server/main.py;
    #     U8 :8110 health curl must be gated on brain-viewer.service active;
    #     all three skill_dir loops in U4/U5 must guard empty directories.
    u7_section = upgrade_section.split("### U7.", 1)[1].split("### U8.", 1)[0]
    assert "mcp-telegram-server/main.py" in u7_section
    assert "systemctl --user restart mcp-lint mcp-context mcp-memory mcp-brain mcp-telegram" not in u7_section
    assert "is-active --quiet brain-viewer.service" in u8_section
    u4_u5 = upgrade_section.split("### U4.", 1)[1].split("### U6.", 1)[0]
    assert u4_u5.count('[ -d "$skill_dir" ] || continue') >= 3

    # Unified-prompt upgrade: Claude twin prune, post-restart wait, LiteLLM absence.
    u5_section = upgrade_section.split("### U5.", 1)[1].split("### U6.", 1)[0]
    assert (
        'cp "$REPO_ROOT/harnesses/cognitive-lead-claude/prompts/system-prompt.md" ~/.config/claude-brain/prompts/'
        in u5_section
    )
    assert "rm -f ~/.config/claude-brain/prompts/system-prompt.manual.md" in u5_section
    assert u7_section.index("systemctl --user restart mcp-lint") < u7_section.index("sleep 2")
    assert "sleep 2" in u7_section

    # Path A must not tell users to configure retired Brain API credentials for the bridge.
    path_a = text.split("\n## Global Upgrade Workflow (Existing Installs)\n", 1)[0]
    cred_block = path_a.split("# --- credentials:", 1)[1].split(
        "if [ ! -f /tmp/cognitive-lead-hq/.env ]", 1
    )[0]
    for stale in (
        "BRAIN_API_BASE",
        "BRAIN_API_KEY",
        "BRAIN_MODEL",
        "COGNITIVE_MODE=relay",
        "BRAIN_VIEWER_URL",
        "BRAIN_VIEWER_TOKEN_FILE",
    ):
        assert stale not in cred_block, f"Path A credentials still name {stale}"
    assert "grep -c BRAIN_API_KEY" not in path_a


def test_llm_txt_synced_for_v10_0_2_single_mode() -> None:
    """LLM.txt must cite 10.0.2 and exclude retired relay_v2/bridge references."""
    text = (REPO / "LLM.txt").read_text(encoding="utf-8")
    assert "10.0.2" in text
    assert "10.0.1" not in text
    assert "10.0.0" not in text
    assert "9.106.0" not in text
    assert "9.105.0" not in text
    assert "9.104.2" not in text
    assert "relay_v2.py" not in text

    upgrade_section = text.split("\n## Global Upgrade Workflow (Existing Installs)\n", 1)[1]
    u3_section = upgrade_section.split("### U3.", 1)[1].split("### U4.", 1)[0]
    u5_section = upgrade_section.split("### U5.", 1)[1].split("### U6.", 1)[0]
    u8_section = upgrade_section.split("### U8.", 1)[1]
    assert "scripts/web-shell-reconnect.js" in u3_section
    assert 'harnesses/cognitive-lead-cursor/agents/cognitive-brain.md" ~/.cursor/agents/' in u5_section
    assert 'cp "$REPO_ROOT/harnesses/cognitive-lead-claude/prompts/brain.md" ~/.config/claude-brain/prompts/' in u5_section
    assert "friction_sensor.py" in u8_section


def test_deferred_mcp_restart_and_retired_skill_counts() -> None:
    """LLM.txt U7 and global-install-upgrade must defer mcp-* restarts and cite 243/26/27."""
    llm_text = (REPO / "LLM.txt").read_text(encoding="utf-8")
    wf_text = (REPO / ".opencode" / "memory" / "workflows" / "global-install-upgrade.md").read_text(
        encoding="utf-8"
    )
    assert "243 generated files" in llm_text
    assert "248 generated files" not in llm_text
    assert "stateless_http=True" in llm_text
    assert "post-closure" in llm_text.lower()
    assert "stateless_http=True" in wf_text
    assert "post-closure" in wf_text.lower()
    assert "26 skills" in wf_text
    assert "27 skills" in wf_text
    assert "28 skills" not in wf_text
    assert "wc -l)\" -eq 26" in llm_text
    assert "wc -l)\" -eq 27" in llm_text
    assert "wc -l)\" -eq 28" not in llm_text
