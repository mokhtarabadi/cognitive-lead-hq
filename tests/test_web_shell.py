"""Regression tests for the ttyd + tmux web shell launcher, OSC 52 bridge, and systemd unit."""

from __future__ import annotations

import os
import pathlib
import re
import socket
import subprocess

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
LAUNCHER = REPO_ROOT / "scripts" / "web-shell.sh"
OSC52_JS = REPO_ROOT / "scripts" / "web-shell-osc52.js"
UNIT_FILE = REPO_ROOT / "services" / "web-shell.service"


def _run_launcher(
    env_overrides: dict[str, str | None],
) -> subprocess.CompletedProcess[str]:
    """Run scripts/web-shell.sh with deterministic env overrides."""
    env = os.environ.copy()
    for key, val in env_overrides.items():
        if val is None:
            env.pop(key, None)
        else:
            env[key] = val
    return subprocess.run(
        ["bash", str(LAUNCHER)],
        env=env,
        capture_output=True,
        text=True,
        timeout=5,
        check=False,
    )


@pytest.mark.parametrize(
    "overrides",
    [
        # Credential guards (8 cases)
        {"WEB_SHELL_CREDENTIAL": None},
        {"WEB_SHELL_CREDENTIAL": ""},
        {"WEB_SHELL_CREDENTIAL": "abcdefghij"},
        {"WEB_SHELL_CREDENTIAL": "administrator:"},
        {"WEB_SHELL_CREDENTIAL": ":12345678"},
        {"WEB_SHELL_CREDENTIAL": "my user:12345678"},
        {"WEB_SHELL_CREDENTIAL": "longuser:1234567"},
        {"WEB_SHELL_CREDENTIAL": "user:        "},
        # Port guards (6 cases)
        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_PORT": "0"},
        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_PORT": "07681"},
        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_PORT": "65536"},
        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_PORT": "999999"},
        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_PORT": "abc"},
        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_PORT": "7681.*"},
        # Session guards (4 cases)
        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_SESSION": "-bad"},
        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_SESSION": "a:b"},
        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_SESSION": "a.b"},
        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_SESSION": "bad name"},
    ],
)
def test_launcher_rejects_invalid_inputs_with_exit_2(
    overrides: dict[str, str | None],
) -> None:
    """Every malformed credential, port, or session name must fail fast with exit code 2."""
    res = _run_launcher(overrides)
    assert res.returncode == 2, f"expected exit 2, got {res.returncode}: {res.stderr}"


@pytest.mark.parametrize("bind_host", ["127.0.0.1", "0.0.0.0"])
def test_launcher_detects_busy_port_on_localhost_and_wildcard(bind_host: str) -> None:
    """Port collision check must exit 1 for both loopback and wildcard listeners."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((bind_host, 0))
    sock.listen(1)
    busy_port = sock.getsockname()[1]
    try:
        res = _run_launcher(
            {
                "WEB_SHELL_CREDENTIAL": "user:strongpass1",
                "WEB_SHELL_PORT": str(busy_port),
                "WEB_SHELL_SESSION": "pytestportcheck",
            }
        )
        assert res.returncode == 1, (
            f"expected exit 1 for {bind_host}:{busy_port}, got {res.returncode}: {res.stderr}"
        )
    finally:
        sock.close()


def test_launcher_does_not_false_positive_on_prefix_port() -> None:
    """A listener on port N*10+1 must not falsely block probing port N."""
    probe_port = None
    bound_sock = None
    for candidate in range(2100, 5000):
        long_port = candidate * 10 + 1
        s_probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s_long = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s_probe.bind(("127.0.0.1", candidate))
            s_probe.close()
            s_long.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s_long.bind(("127.0.0.1", long_port))
            s_long.listen(1)
            probe_port = candidate
            bound_sock = s_long
            break
        except OSError:
            s_probe.close()
            s_long.close()

    assert probe_port is not None and bound_sock is not None
    try:
        env = os.environ.copy()
        env["WEB_SHELL_CREDENTIAL"] = "user:strongpass1"
        env["WEB_SHELL_PORT"] = str(probe_port)
        env["WEB_SHELL_SESSION"] = "pytestprefixok"
        proc = subprocess.Popen(
            ["bash", str(LAUNCHER)],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            out, err = proc.communicate(timeout=1.5)
            pytest.fail(f"launcher exited early with {proc.returncode}: {out} {err}")
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=5)
    finally:
        bound_sock.close()


def test_osc52_js_has_no_literal_closing_script_tag() -> None:
    """Inlining scripts/web-shell-osc52.js into index.html must never prematurely close <script>."""
    src = OSC52_JS.read_text(encoding="utf-8")
    assert not re.search(r"</script", src, re.IGNORECASE)


def test_osc52_parser_node_matrix() -> None:
    """Verify streaming OSC 52 parsing, UTF-8/Persian decoding, read-query blocking, and caps."""
    node_script = r"""
const assert = require("assert");
const path = require("path");
const {
  TTYD_CMD_OUTPUT,
  createOsc52Parser,
  handleTtydFrame,
} = require(path.resolve(process.argv[1]));

function makeOutputFrame(str) {
    const payload = Buffer.from(str, "utf8");
    const frame = Buffer.alloc(payload.length + 1);
    frame[0] = TTYD_CMD_OUTPUT;
    payload.copy(frame, 1);
    return frame;
}

const copied = [];
const parser = createOsc52Parser({ onCopy: (t) => copied.push(t), maxBytes: 64 });

// 1. BEL-terminated ASCII
assert.strictEqual(handleTtydFrame(makeOutputFrame("noise\x1b]52;c;aGVsbG8=\x07tail"), parser), true);
assert.deepStrictEqual(copied.splice(0), ["hello"]);

// 2. ST-terminated ASCII + empty target selector
handleTtydFrame(makeOutputFrame("\x1b]52;;d29ybGQ=\x1b\\"), parser);
assert.deepStrictEqual(copied.splice(0), ["world"]);

// 3. Split across 4 WebSocket OUTPUT frames + Persian UTF-8 ("سلام جهان")
const persianB64 = Buffer.from("سلام جهان", "utf8").toString("base64");
handleTtydFrame(makeOutputFrame("\x1b]5"), parser);
handleTtydFrame(makeOutputFrame("2;c;"), parser);
handleTtydFrame(makeOutputFrame(persianB64.slice(0, 6)), parser);
handleTtydFrame(makeOutputFrame(persianB64.slice(6) + "\x1b\\"), parser);
assert.deepStrictEqual(copied.splice(0), ["سلام جهان"]);

// 4. Security: OSC 52 read query ("?") must be strictly blocked
handleTtydFrame(makeOutputFrame("\x1b]52;c;?\x07"), parser);
handleTtydFrame(makeOutputFrame("\x1b]52;p;?\x1b\\"), parser);
assert.deepStrictEqual(copied.splice(0), []);

// 5. Empty clear payload ignored
handleTtydFrame(makeOutputFrame("\x1b]52;c;\x07"), parser);
assert.deepStrictEqual(copied.splice(0), []);

// 6. Malformed Base64 ignored without throwing
handleTtydFrame(makeOutputFrame("\x1b]52;c;!!!bad-base64!!!\x07"), parser);
assert.deepStrictEqual(copied.splice(0), []);

// 7. Oversize payload (> maxBytes=64) dropped and parser recovers for next copy
const bigB64 = Buffer.alloc(128, 0x41).toString("base64");
handleTtydFrame(makeOutputFrame(`\x1b]52;c;${bigB64}\x07\x1b]52;c;b2s=\x07`), parser);
assert.deepStrictEqual(copied.splice(0), ["ok"]);

// 8. Non-OUTPUT ttyd frames (e.g. 0x31 SET_WINDOW_TITLE) ignored
const titleFrame = Buffer.concat([Buffer.from([0x31]), Buffer.from("\x1b]52;c;bm9wZQ==\x07", "utf8")]);
assert.strictEqual(handleTtydFrame(titleFrame, parser), false);
assert.deepStrictEqual(copied.splice(0), []);

// 9. Back-to-back OSC 52 sequences in one frame both fire in order
handleTtydFrame(makeOutputFrame("\x1b]52;c;b25l\x07\x1b]52;c;dHdv\x1b\\"), parser);
assert.deepStrictEqual(copied.splice(0), ["one", "two"]);

console.log("OSC52_NODE_MATRIX_OK");
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(OSC52_JS)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res.returncode == 0, f"node matrix failed: {res.stdout}\n{res.stderr}"
    assert "OSC52_NODE_MATRIX_OK" in res.stdout


def test_systemd_unit_follows_repo_invariants() -> None:
    """services/web-shell.service must match services/*.service conventions with zero secrets."""
    text = UNIT_FILE.read_text(encoding="utf-8")
    assert "Type=simple" in text
    assert "Restart=always" in text
    assert "KillMode=process" in text
    assert "WantedBy=default.target" in text
    assert "EnvironmentFile=%h/.config/web-shell/env" in text
    assert "scripts/web-shell.sh" in text
    assert "WEB_SHELL_CREDENTIAL=" not in text
