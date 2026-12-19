"""Regression tests for the ttyd + tmux web shell launcher, OSC 52 bridge, and systemd unit."""

from __future__ import annotations

import base64
import json
import os
import pathlib
import pty
import re
import shutil
import socket
import stat
import struct
import subprocess
import threading
import time

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
LAUNCHER = REPO_ROOT / "scripts" / "web-shell.sh"
OSC52_JS = REPO_ROOT / "scripts" / "web-shell-osc52.js"
MOBILE_JS = REPO_ROOT / "scripts" / "web-shell-mobile.js"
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


def test_mobile_js_has_no_literal_closing_script_tag() -> None:
    """Inlining scripts/web-shell-mobile.js must never prematurely close <script>."""
    src = MOBILE_JS.read_text(encoding="utf-8")
    assert not re.search(r"</script", src, re.IGNORECASE)


def test_mobile_helpers_node_matrix() -> None:
    """Verify phone-only auto font rules, INPUT framing, and the fixed key table."""
    node_script = r"""
const assert = require("assert");
const path = require("path");
const {
  TTYD_CMD_INPUT,
  KEY_SEQUENCES,
  fontSizeForViewport,
  buildInputFrame,
} = require(path.resolve(process.argv[1]));

assert.strictEqual(TTYD_CMD_INPUT, "0");

// 1. Desktop (fine pointer) is always untouched, whatever the size.
assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: false }), null);
assert.strictEqual(fontSizeForViewport({ width: 1920, height: 1080, coarse: false }), null);

// 2. Phone portrait gets 12px, phone landscape gets 14px.
assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: true }), 12);
assert.strictEqual(fontSizeForViewport({ width: 844, height: 390, coarse: true }), 14);

// 3. Tablet-class coarse viewports (short side over 520) stay untouched.
assert.strictEqual(fontSizeForViewport({ width: 820, height: 1180, coarse: true }), null);

// 4. Invalid viewports never produce a font size.
assert.strictEqual(fontSizeForViewport(null), null);
assert.strictEqual(fontSizeForViewport({ width: 0, height: 844, coarse: true }), null);
assert.strictEqual(fontSizeForViewport({ width: 390, coarse: true }), null);

// 4b. Boundary, fuzz, and explicit screen-orientation override cases.
assert.strictEqual(fontSizeForViewport({ width: 520, height: 800, coarse: true }), 12);
assert.strictEqual(fontSizeForViewport({ width: 800, height: 520, coarse: true }), 14);
assert.strictEqual(fontSizeForViewport({ width: 521, height: 800, coarse: true }), null);
assert.strictEqual(fontSizeForViewport({ width: 400, height: 400, coarse: true }), 14);
assert.strictEqual(fontSizeForViewport({ width: -390, height: 844, coarse: true }), null);
assert.strictEqual(fontSizeForViewport({ width: NaN, height: 844, coarse: true }), null);
assert.strictEqual(fontSizeForViewport({ width: Infinity, height: 844, coarse: true }), null);
assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: 1 }), null);
assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: "true" }), null);
// Portrait phone with virtual keyboard open (innerHeight < innerWidth) stays 12px.
assert.strictEqual(
  fontSizeForViewport({ width: 390, height: 340, coarse: true, orientation: "portrait" }),
  12,
);
assert.strictEqual(
  fontSizeForViewport({ width: 340, height: 390, coarse: true, orientation: "landscape" }),
  14,
);

// 5. INPUT framing prepends the ttyd command byte and rejects empties.
assert.strictEqual(buildInputFrame("\x1b"), "0\x1b");
assert.strictEqual(buildInputFrame("\x03"), "0\x03");
assert.strictEqual(buildInputFrame("\x02d"), "0\x02d");
assert.strictEqual(buildInputFrame(""), null);
assert.strictEqual(buildInputFrame(null), null);
assert.strictEqual(buildInputFrame(42), null);

// 6. Fixed key table covers navigation, control keys, and tmux combos.
const byId = {};
for (const keyDef of KEY_SEQUENCES) {
  assert.strictEqual(typeof keyDef.id, "string");
  assert.strictEqual(typeof keyDef.sequence, "string");
  assert.ok(keyDef.sequence.length > 0);
  byId[keyDef.id] = keyDef.sequence;
}
assert.strictEqual(byId.esc, "\x1b");
assert.strictEqual(byId.tab, "\t");
assert.strictEqual(byId.ctrlc, "\x03");
assert.strictEqual(byId.ctrld, "\x04");
assert.strictEqual(byId.up, "\x1b[A");
assert.strictEqual(byId.down, "\x1b[B");
assert.strictEqual(byId.right, "\x1b[C");
assert.strictEqual(byId.left, "\x1b[D");
assert.strictEqual(byId.pgup, "\x1b[5~");
assert.strictEqual(byId.pgdn, "\x1b[6~");
assert.strictEqual(byId["tmux-detach"], "\x02d");
assert.strictEqual(byId["tmux-copy"], "\x02[");
// ^R (0x12) opens tmux copy-mode backward search (emacs keytable) and shell reverse-i-search.
assert.strictEqual(byId.ctrlr, "\x12");
assert.strictEqual(KEY_SEQUENCES.length, 13);

console.log("MOBILE_NODE_MATRIX_OK");
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(MOBILE_JS)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res.returncode == 0, f"node matrix failed: {res.stdout}\n{res.stderr}"
    assert "MOBILE_NODE_MATRIX_OK" in res.stdout


def test_launcher_injects_mobile_layer_with_combined_cache_key() -> None:
    """Launcher must inject both scripts (mobile after OSC 52) and hash both into the cache key."""
    text = LAUNCHER.read_text(encoding="utf-8")
    assert 'MOBILE_JS="${SCRIPT_DIR}/web-shell-mobile.js"' in text
    assert '"$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR"' in text
    assert "{mobile_src}" in text
    assert 'id="web-shell-osc52"' in text
    assert 'id="web-shell-mobile"' in text
    assert text.index('id="web-shell-osc52"') < text.index('id="web-shell-mobile"')


def test_mobile_browser_runtime_isolation_and_behaviors() -> None:
    """Verify desktop isolation, coarse-pointer proxy/toolbar, orientation lock, and wake-lock races."""
    node_script = r"""
const assert = require("assert");
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const src = fs.readFileSync(path.resolve(process.argv[1]), "utf8");

function makeSandbox(opts) {
  const headChildren = [];
  const bodyChildren = [];
  const docListeners = {};
  const winListeners = {};
  const intervals = [];
  const timeouts = [];
  const createdSockets = [];
  const wakeRequests = [];
  let fitCalls = 0;

  class FakeWebSocket {
    constructor(...args) {
      this.ctorArgs = args;
      this.readyState = 0;
      this.sent = [];
      createdSockets.push(this);
    }
    send(data) {
      this.sent.push(data);
    }
  }
  FakeWebSocket.CONNECTING = 0;
  FakeWebSocket.OPEN = 1;
  FakeWebSocket.CLOSING = 2;
  FakeWebSocket.CLOSED = 3;

  function makeElement(tag) {
    const attrs = {};
    const listeners = {};
    const children = [];
    return {
      tagName: tag.toUpperCase(),
      id: "",
      type: "",
      textContent: "",
      style: { cssText: "", height: "" },
      blurred: false,
      children,
      setAttribute(k, v) { attrs[k] = String(v); },
      getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
      addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
      dispatch(ev, eventObj) {
        for (const fn of listeners[ev] || []) fn(eventObj);
      },
      appendChild(child) { children.push(child); return child; },
      blur() { this.blurred = true; },
    };
  }

  const hostEl = { style: { height: "" } };
  const term = {
    options: { fontSize: 16 },
    element: { parentElement: hostEl },
    fit() { fitCalls += 1; },
  };

  let existingMeta = opts.existingViewportMeta
    ? makeElement("meta")
    : null;
  if (existingMeta) {
    existingMeta.setAttribute("name", "viewport");
    existingMeta.setAttribute("content", opts.existingViewportMeta);
    headChildren.push(existingMeta);
  }

  const document = {
    readyState: "complete",
    visibilityState: opts.visibilityState || "visible",
    head: { appendChild(el) { headChildren.push(el); return el; } },
    body: { appendChild(el) { bodyChildren.push(el); return el; } },
    querySelector(sel) {
      if (sel === 'meta[name="viewport"]') return existingMeta;
      return null;
    },
    getElementById(id) {
      return bodyChildren.find((el) => el.id === id) || null;
    },
    createElement(tag) { return makeElement(tag); },
    addEventListener(ev, fn) { (docListeners[ev] = docListeners[ev] || []).push(fn); },
  };

  const navigatorObj = opts.withWakeLock
    ? {
        wakeLock: {
          request(kind) {
            return new Promise((resolve, reject) => {
              wakeRequests.push({ kind, resolve, reject });
            });
          },
        },
      }
    : { wakeLock: null };

  const sandbox = {
    innerWidth: opts.width || 1280,
    innerHeight: opts.height || 800,
    screen: opts.orientationType ? { orientation: { type: opts.orientationType } } : {},
    matchMedia: opts.throwMatchMedia
      ? () => { throw new Error("matchMedia unavailable"); }
      : () => ({ matches: Boolean(opts.coarse) }),
    WebSocket: FakeWebSocket,
    term: opts.attachTermEarly ? term : undefined,
    document,
    navigator: navigatorObj,
    addEventListener(ev, fn) { (winListeners[ev] = winListeners[ev] || []).push(fn); },
    setInterval(fn) { intervals.push(fn); return intervals.length; },
    clearInterval() {},
    setTimeout(fn) { timeouts.push(fn); return timeouts.length; },
    clearTimeout() {},
  };
  sandbox.window = sandbox;
  sandbox.globalThis = sandbox;

  return {
    sandbox,
    OriginalWS: FakeWebSocket,
    headChildren,
    bodyChildren,
    docListeners,
    intervals,
    timeouts,
    createdSockets,
    wakeRequests,
    term,
    hostEl,
    getFitCalls: () => fitCalls,
  };
}

async function main() {
  let unhandled = null;
  process.on("unhandledRejection", (err) => { unhandled = err; });

  // 1. Desktop (fine pointer): wraps nothing, renders nothing, resizes nothing.
  const desktop = makeSandbox({ coarse: false, width: 1280, height: 800, attachTermEarly: true, withWakeLock: true });
  vm.runInNewContext(src, desktop.sandbox);
  assert.strictEqual(desktop.sandbox.WebSocket, desktop.OriginalWS);
  assert.strictEqual(desktop.sandbox.__webShellMobileInstalled, undefined);
  assert.strictEqual(desktop.bodyChildren.length, 0);
  assert.strictEqual(desktop.headChildren.length, 0);
  assert.strictEqual(desktop.term.options.fontSize, 16);
  assert.strictEqual(desktop.getFitCalls(), 0);
  assert.strictEqual(desktop.wakeRequests.length, 0);

  // 2. matchMedia throwing counts as fine pointer (desktop untouched).
  const throwing = makeSandbox({ throwMatchMedia: true, attachTermEarly: true, withWakeLock: true });
  vm.runInNewContext(src, throwing.sandbox);
  assert.strictEqual(throwing.sandbox.WebSocket, throwing.OriginalWS);
  assert.strictEqual(throwing.bodyChildren.length, 0);

  // 3. Coarse-pointer portrait phone with open virtual keyboard (innerWidth > innerHeight).
  const phone = makeSandbox({
    coarse: true,
    width: 390,
    height: 340,
    orientationType: "portrait-primary",
    existingViewportMeta: "width=device-width, initial-scale=1",
    withWakeLock: true,
  });
  vm.runInNewContext(src, phone.sandbox);
  assert.notStrictEqual(phone.sandbox.WebSocket, phone.OriginalWS);
  assert.strictEqual(phone.sandbox.WebSocket.OPEN, 1);
  assert.strictEqual(phone.sandbox.__webShellMobileInstalled, true);
  assert.strictEqual(
    phone.headChildren[0].getAttribute("content"),
    "width=device-width, initial-scale=1, viewport-fit=cover",
  );
  // Idempotent on second execution.
  const wrappedWs = phone.sandbox.WebSocket;
  vm.runInNewContext(src, phone.sandbox);
  assert.strictEqual(phone.sandbox.WebSocket, wrappedWs);
  assert.strictEqual(phone.bodyChildren.length, 1);

  // Verify WebSocket arity preservation and readyState gating on toolbar sends.
  const ws = new phone.sandbox.WebSocket("ws://127.0.0.1:7681/ws", ["tty"]);
  assert.deepStrictEqual(ws.ctorArgs, ["ws://127.0.0.1:7681/ws", ["tty"]]);
  const bar = phone.bodyChildren[0];
  const escBtn = bar.children[0];
  const detachBtn = bar.children[10];
  assert.ok(escBtn.style.cssText.includes("touch-action:manipulation"));

  let mousedownPrevented = false;
  escBtn.dispatch("mousedown", { preventDefault() { mousedownPrevented = true; } });
  assert.strictEqual(mousedownPrevented, true);

  // readyState !== 1 must NOT send.
  escBtn.dispatch("click", { preventDefault() {} });
  assert.deepStrictEqual(ws.sent, []);

  // readyState === 1 sends framed sequences.
  ws.readyState = 1;
  escBtn.dispatch("click", { preventDefault() {} });
  detachBtn.dispatch("click", { preventDefault() {} });
  assert.deepStrictEqual(ws.sent, ["0\x1b", "0\x02d"]);

  // The ^R search key is the 13th button and sends Ctrl-R through the same INPUT frame.
  const ctrlrBtn = bar.children[12];
  assert.strictEqual(ctrlrBtn.textContent, "^R");
  ctrlrBtn.dispatch("click", { preventDefault() {} });
  assert.deepStrictEqual(ws.sent, ["0\x1b", "0\x02d", "0\x12"]);

  // Polling attaches to window.term, keeps portrait 12px despite 390 > 340, and shrinks host.
  phone.sandbox.term = phone.term;
  phone.intervals[0]();
  assert.strictEqual(phone.term.options.fontSize, 12);
  assert.ok(phone.hostEl.style.height.includes("calc(100dvh - 56px"));
  assert.ok(phone.getFitCalls() >= 1);

  // 4. Wake-lock race: duplicate visible suppressed, hidden-before-resolve releases immediately,
  // and rejected release() never causes an unhandledRejection.
  assert.strictEqual(phone.wakeRequests.length, 1);
  for (const fn of phone.docListeners.visibilitychange || []) fn();
  assert.strictEqual(phone.wakeRequests.length, 1);

  phone.sandbox.document.visibilityState = "hidden";
  for (const fn of phone.docListeners.visibilitychange || []) fn();
  let firstReleased = 0;
  phone.wakeRequests[0].resolve({
    addEventListener() {},
    release() {
      firstReleased += 1;
      return Promise.reject(new Error("already released"));
    },
  });
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(firstReleased, 1);

  // Acquire cleanly when visible again, then release when hidden with rejected release().
  phone.sandbox.document.visibilityState = "visible";
  for (const fn of phone.docListeners.visibilitychange || []) fn();
  assert.strictEqual(phone.wakeRequests.length, 2);
  let secondReleased = 0;
  phone.wakeRequests[1].resolve({
    addEventListener() {},
    release() {
      secondReleased += 1;
      return Promise.reject(new Error("auto-released"));
    },
  });
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(secondReleased, 0);

  phone.sandbox.document.visibilityState = "hidden";
  for (const fn of phone.docListeners.visibilitychange || []) fn();
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(secondReleased, 1);
  assert.strictEqual(unhandled, null);

  console.log("MOBILE_RUNTIME_MATRIX_OK");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(MOBILE_JS)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res.returncode == 0, (
        f"mobile runtime matrix failed: {res.stdout}\n{res.stderr}"
    )
    assert "MOBILE_RUNTIME_MATRIX_OK" in res.stdout


def test_launcher_rejects_missing_mobile_script(tmp_path: pathlib.Path) -> None:
    """Launcher must fail closed with exit code 2 when web-shell-mobile.js is missing."""
    launcher_copy = tmp_path / "web-shell.sh"
    launcher_copy.write_text(LAUNCHER.read_text(encoding="utf-8"), encoding="utf-8")
    osc52_copy = tmp_path / "web-shell-osc52.js"
    osc52_copy.write_text(OSC52_JS.read_text(encoding="utf-8"), encoding="utf-8")
    env = dict(os.environ)
    env["WEB_SHELL_CREDENTIAL"] = "testuser:strongpass123"
    res = subprocess.run(
        ["bash", str(launcher_copy)],
        env=env,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert res.returncode == 2
    assert "mobile layer script not readable" in res.stderr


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


# ---------------------------------------------------------------------------
# Hardened launcher, PWA metadata, tmux attach race, persistence, and log sink
# ---------------------------------------------------------------------------

BASH = shutil.which("bash") or "/bin/bash"

# Stand-in for the real ttyd binary. It answers --version, serves a minimal
# index.html once for the launcher's extraction probe (basic auth enforced),
# and otherwise records its argv so tests can assert the exact flag set.
_FAKE_TTYD = r'''#!/usr/bin/env python3
"""Minimal ttyd stand-in for launcher tests (version, one-shot index, argv dump)."""
import base64
import http.server
import json
import os
import sys

argv = sys.argv[1:]
if "--version" in argv:
    print("ttyd version 1.7.7-pytest")
    raise SystemExit(0)


def _opt(name):
    return argv[argv.index(name) + 1]


if "/bin/true" in argv:
    port = int(_opt("-p"))
    expected = "Basic " + base64.b64encode(_opt("-c").encode("utf-8")).decode("ascii")

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get("Authorization") != expected:
                self.send_response(401)
                self.send_header("WWW-Authenticate", 'Basic realm="ttyd"')
                self.end_headers()
                return
            body = b"<html><head><title>fake</title></head><body>fake ttyd</body></html>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", port), Handler)
    server.handle_request()
    server.server_close()
    raise SystemExit(0)

dump = os.environ.get("FAKE_TTYD_ARGV_FILE")
if dump:
    with open(dump, "w", encoding="utf-8") as fh:
        json.dump(argv, fh)
raise SystemExit(0)
'''

# Commands the launcher resolves through PATH before it execs ttyd.
_STUB_PATH_TOOLS = ("dirname", "basename", "grep", "ss", "tmux", "python3")


def _free_loopback_port() -> int:
    """Reserve and release a loopback port for the stub ttyd bind check."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _run_launcher_isolated(
    overrides: dict[str, str],
    timeout: float = 20,
) -> subprocess.CompletedProcess[str]:
    """Run the launcher with a fully controlled environment (no inherited WEB_SHELL_*)."""
    env = os.environ.copy()
    for key in [key for key in env if key.startswith("WEB_SHELL_")]:
        env.pop(key)
    env.update(overrides)
    return subprocess.run(
        [BASH, str(LAUNCHER)],
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def _launch_with_stub(
    tmp_path: pathlib.Path,
    extra_overrides: dict[str, str] | None = None,
    extra_binaries: tuple[str, ...] = (),
) -> tuple[list[str], str, subprocess.CompletedProcess[str]]:
    """Launch against an isolated HOME/cache/PATH with a fake ttyd and return argv + index HTML."""
    home = tmp_path / "home"
    cache = tmp_path / "cache"
    bin_dir = tmp_path / "bin"
    for directory in (home, cache, bin_dir):
        directory.mkdir(parents=True, exist_ok=True)
    fake_ttyd = bin_dir / "ttyd"
    fake_ttyd.write_text(_FAKE_TTYD, encoding="utf-8")
    fake_ttyd.chmod(0o755)
    for name in _STUB_PATH_TOOLS:
        target = shutil.which(name)
        if target:
            (bin_dir / name).symlink_to(target)
    for name in extra_binaries:
        stub = bin_dir / name
        stub.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        stub.chmod(0o755)
    argv_file = tmp_path / "ttyd-argv.json"
    overrides = {
        "HOME": str(home),
        "XDG_CACHE_HOME": str(cache),
        "PATH": str(bin_dir),
        "WEB_SHELL_CREDENTIAL": "user:strongpass1",
        "WEB_SHELL_PORT": str(_free_loopback_port()),
        "WEB_SHELL_SESSION": "pyteststub",
        "FAKE_TTYD_ARGV_FILE": str(argv_file),
    }
    overrides.update(extra_overrides or {})
    res = _run_launcher_isolated(overrides)
    assert res.returncode == 0, f"launcher failed: {res.stdout}\n{res.stderr}"
    argv = json.loads(argv_file.read_text(encoding="utf-8"))
    index_files = sorted((cache / "web-shell").glob("index-*.html"))
    assert len(index_files) == 1, index_files
    return argv, index_files[0].read_text(encoding="utf-8"), res


def _client_options(argv: list[str]) -> list[str]:
    """Collect every -t value in order."""
    return [argv[idx + 1] for idx, item in enumerate(argv) if item == "-t"]


def _option_value(argv: list[str], flag: str) -> str:
    """Return the single value that follows a non-repeated flag."""
    return argv[argv.index(flag) + 1]


def test_launcher_argv_defaults_and_binary_gating_when_tools_absent(
    tmp_path: pathlib.Path,
) -> None:
    """Absent transfer/image tools keep their ttyd options off and print skip lines."""
    argv, _html, res = _launch_with_stub(tmp_path)
    t_opts = _client_options(argv)
    assert _option_value(argv, "-i") == "127.0.0.1"
    assert _option_value(argv, "-m") == "4"
    assert "-O" in argv
    assert "-W" in argv
    assert "-a" in argv
    assert "fontSize=16" in t_opts
    assert "scrollback=10000" in t_opts
    assert "disableLeaveAlert=true" in t_opts
    assert "rightClickSelectsWord=false" in t_opts
    assert "rendererType=webgl" in t_opts
    assert "cursorBlink=false" in t_opts
    theme_opt = next(opt for opt in t_opts if opt.startswith("theme="))
    theme = json.loads(theme_opt[len("theme=") :])
    assert theme["background"] == "#0b0e14"
    assert theme["foreground"] == "#e6ebf2"
    assert theme["cursor"] == "#5eead4"
    assert not any("enableZmodem" in opt for opt in t_opts)
    assert not any("enableTrzsz" in opt for opt in t_opts)
    assert not any("enableSixel" in opt for opt in t_opts)
    assert "skip: Zmodem" in res.stderr
    assert "skip: trzsz" in res.stderr
    assert "skip: Sixel" in res.stderr


def test_launcher_argv_honors_overrides_and_present_tools(
    tmp_path: pathlib.Path,
) -> None:
    """Present tools enable their handlers; env overrides replace defaults and -O can be turned off."""
    argv, _html, res = _launch_with_stub(
        tmp_path,
        extra_overrides={
            "WEB_SHELL_CHECK_ORIGIN": "0",
            "WEB_SHELL_MAX_CLIENTS": "8",
            "WEB_SHELL_SCROLLBACK": "25000",
            "WEB_SHELL_RENDERER": "canvas",
        },
        extra_binaries=("sz", "rz", "trzsz", "img2sixel"),
    )
    t_opts = _client_options(argv)
    assert _option_value(argv, "-m") == "8"
    assert "-O" not in argv
    assert "enableZmodem=true" in t_opts
    assert "enableTrzsz=true" in t_opts
    assert "enableSixel=true" in t_opts
    assert "scrollback=25000" in t_opts
    assert "rendererType=canvas" in t_opts
    assert "skip:" not in res.stderr


def test_launcher_zmodem_requires_both_sz_and_rz(tmp_path: pathlib.Path) -> None:
    """A half-installed Zmodem pair must not advertise the handler."""
    argv, _html, res = _launch_with_stub(tmp_path, extra_binaries=("sz",))
    assert not any("enableZmodem" in opt for opt in _client_options(argv))
    assert "skip: Zmodem" in res.stderr


def test_launcher_uses_atomic_new_session_attach() -> None:
    """The attach child must create-or-keep the session without a list-then-create race."""
    text = LAUNCHER.read_text(encoding="utf-8")
    attach_block = text[text.index('if [[ "${1:-}" == "--tmux-attach" ]]') :]
    assert 'has-session -t "=${SESSION}"' in attach_block
    assert 'exec tmux new-session -A -s "$SESSION"' in attach_block
    assert "attach-session" not in attach_block
    assert "list-sessions" not in attach_block


def test_cached_index_injects_pwa_metadata_and_icons(tmp_path: pathlib.Path) -> None:
    """The cached index carries PWA meta, a decodable manifest, and real PNG/SVG data-URI icons."""
    _argv, html, _res = _launch_with_stub(tmp_path)
    assert '<meta name="theme-color" content="#0b0e14">' in html
    assert '<meta name="mobile-web-app-capable" content="yes">' in html
    assert '<meta name="apple-mobile-web-app-capable" content="yes">' in html
    assert (
        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">'
        in html
    )
    assert '<meta name="apple-mobile-web-app-title" content="Web Shell">' in html

    manifest_match = re.search(
        r'<link rel="manifest" href="data:application/manifest\+json;base64,([^"]+)">',
        html,
    )
    assert manifest_match, "manifest link missing"
    manifest = json.loads(base64.b64decode(manifest_match.group(1)))
    assert manifest["display"] == "standalone"
    assert manifest["start_url"] == "/"
    assert manifest["scope"] == "/"
    assert manifest["theme_color"] == "#0b0e14"
    assert manifest["background_color"] == "#0b0e14"
    assert {icon["type"] for icon in manifest["icons"]} == {
        "image/png",
        "image/svg+xml",
    }

    png_match = re.search(
        r'<link rel="apple-touch-icon" sizes="180x180" href="data:image/png;base64,([^"]+)">',
        html,
    )
    assert png_match, "apple-touch-icon missing"
    png = base64.b64decode(png_match.group(1))
    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    width, height = struct.unpack(">II", png[16:24])
    assert (width, height) == (180, 180)

    svg_match = re.search(
        r'<link rel="icon" type="image/svg\+xml" href="data:image/svg\+xml;base64,([^"]+)">',
        html,
    )
    assert svg_match, "favicon missing"
    svg = base64.b64decode(svg_match.group(1)).decode("utf-8")
    assert "<svg" in svg
    assert "</script" not in svg

    theme_pos = html.index('<meta name="theme-color"')
    osc52_pos = html.index('<script id="web-shell-osc52">')
    sidebar_pos = html.index('<script id="web-shell-sidebar">')
    mobile_pos = html.index('<script id="web-shell-mobile">')
    head_end = html.index("</head>")
    assert theme_pos < osc52_pos < sidebar_pos < mobile_pos < head_end

    launcher = LAUNCHER.read_text(encoding="utf-8")
    assert (
        "{ttyd_version}\\n{pwa_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}"
        in launcher
    )
    assert 're.search(r"</?script", pwa_head' in launcher


@pytest.mark.parametrize(
    "overrides",
    [
        # WEB_SHELL_MAX_CLIENTS bounds 1..64, canonical integers only.
        {"WEB_SHELL_MAX_CLIENTS": "0"},
        {"WEB_SHELL_MAX_CLIENTS": "-1"},
        {"WEB_SHELL_MAX_CLIENTS": "04"},
        {"WEB_SHELL_MAX_CLIENTS": "65"},
        {"WEB_SHELL_MAX_CLIENTS": "99999999999999"},
        {"WEB_SHELL_MAX_CLIENTS": "abc"},
        # WEB_SHELL_CHECK_ORIGIN is a strict 0|1 switch.
        {"WEB_SHELL_CHECK_ORIGIN": "2"},
        {"WEB_SHELL_CHECK_ORIGIN": "true"},
        {"WEB_SHELL_CHECK_ORIGIN": "yes"},
        {"WEB_SHELL_CHECK_ORIGIN": "-1"},
        # WEB_SHELL_SCROLLBACK bounds 100..100000, canonical integers only.
        {"WEB_SHELL_SCROLLBACK": "0"},
        {"WEB_SHELL_SCROLLBACK": "99"},
        {"WEB_SHELL_SCROLLBACK": "01000"},
        {"WEB_SHELL_SCROLLBACK": "100001"},
        {"WEB_SHELL_SCROLLBACK": "abc"},
        # WEB_SHELL_RENDERER is a strict allowlist.
        {"WEB_SHELL_RENDERER": "svg"},
        {"WEB_SHELL_RENDERER": "WEBGL"},
        {"WEB_SHELL_RENDERER": "dom;id"},
        {"WEB_SHELL_RENDERER": "invalid"},
        # WEB_SHELL_FONT_SIZE bounds 8..48, canonical integers only.
        {"WEB_SHELL_FONT_SIZE": "0"},
        {"WEB_SHELL_FONT_SIZE": "7"},
        {"WEB_SHELL_FONT_SIZE": "016"},
        {"WEB_SHELL_FONT_SIZE": "49"},
        {"WEB_SHELL_FONT_SIZE": "abc"},
        # WEB_SHELL_LOG_DIR must be absolute, safe, non-root, outside the credential dir.
        {"WEB_SHELL_LOG_DIR": "relative/path"},
        {"WEB_SHELL_LOG_DIR": "/"},
        {"WEB_SHELL_LOG_DIR": "/tmp/bad;id"},
        {"WEB_SHELL_LOG_DIR": "/tmp/bad dir"},
        {"WEB_SHELL_LOG_DIR": "/tmp/../etc"},
        {"WEB_SHELL_LOG_DIR": "/tmp/$(id)"},
        {"WEB_SHELL_LOG_DIR": str(pathlib.Path.home() / ".config" / "web-shell")},
        {
            "WEB_SHELL_LOG_DIR": str(
                pathlib.Path.home() / ".config" / "web-shell" / "sub"
            )
        },
        {"WEB_SHELL_LOG_DIR": str(pathlib.Path.home() / ".config")},
        # WEB_SHELL_LOG_MAX_BYTES bounds 1024..1073741824.
        {"WEB_SHELL_LOG_MAX_BYTES": "0"},
        {"WEB_SHELL_LOG_MAX_BYTES": "1023"},
        {"WEB_SHELL_LOG_MAX_BYTES": "01024"},
        {"WEB_SHELL_LOG_MAX_BYTES": "1073741825"},
        {"WEB_SHELL_LOG_MAX_BYTES": "abc"},
        # WEB_SHELL_LOG_KEEP bounds 1..100.
        {"WEB_SHELL_LOG_KEEP": "0"},
        {"WEB_SHELL_LOG_KEEP": "101"},
        {"WEB_SHELL_LOG_KEEP": "05"},
        {"WEB_SHELL_LOG_KEEP": "abc"},
        # WEB_SHELL_SIDEBAR is a strict 0|1 switch.
        {"WEB_SHELL_SIDEBAR": "2"},
        {"WEB_SHELL_SIDEBAR": "yes"},
    ],
)
def test_launcher_rejects_invalid_hardened_options_with_exit_2(
    overrides: dict[str, str],
) -> None:
    """Every malformed hardened option fails fast with exit code 2 before binding a port."""
    res = _run_launcher({"WEB_SHELL_CREDENTIAL": "user:strongpass1", **overrides})
    assert res.returncode == 2, f"expected exit 2, got {res.returncode}: {res.stderr}"


def test_tmux_persistence_template_contract() -> None:
    """scripts/web-shell.tmux.conf must carry docs headers, persistence settings, and guarded sourcing."""
    conf = REPO_ROOT / "scripts" / "web-shell.tmux.conf"
    assert conf.is_file()
    text = conf.read_text(encoding="utf-8")
    assert "# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md" in text
    for option in (
        "@resurrect-dir",
        "@resurrect-capture-pane-contents",
        "@continuum-restore",
        "@continuum-save-interval",
    ):
        assert option in text
    assert (
        "if-shell '[ -x ~/.config/tmux/plugins/tmux-resurrect/resurrect.tmux ]'" in text
    )
    assert (
        "if-shell '[ -x ~/.config/tmux/plugins/tmux-continuum/continuum.tmux ]'" in text
    )
    assert 'set -g @resurrect-dir "$HOME/.local/share/tmux/resurrect"' in text
    assert "set -g @continuum-restore 'off'" in text
    assert "set -g @continuum-save-interval '15'" in text
    assert (
        'run-shell -b "bash $HOME/cognitive-lead-hq/scripts/web-shell-tmux-restore.sh"'
        in text
    )


def _spawn_attach(
    env: dict[str, str], session: str, extra_args: tuple[str, ...] = ()
) -> tuple[subprocess.Popen[bytes], int]:
    """Attach to a tmux session through a fresh pty so tmux treats it as a real client."""
    master, slave = pty.openpty()
    proc = subprocess.Popen(
        [BASH, str(LAUNCHER), "--tmux-attach", session, *extra_args],
        stdin=slave,
        stdout=slave,
        stderr=slave,
        env=env,
        close_fds=True,
    )
    os.close(slave)
    return proc, master


def _tmux(env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    """Run one tmux command against the isolated socket selected by TMUX_TMPDIR."""
    return subprocess.run(
        ["tmux", *args],
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )


def _isolated_tmux_env(tmp_path: pathlib.Path) -> dict[str, str]:
    """Environment pointing tmux at a throwaway socket dir, never the live server."""
    sock_dir = tmp_path / "tmux-sock"
    sock_dir.mkdir(exist_ok=True)
    env = os.environ.copy()
    env["TMUX_TMPDIR"] = str(sock_dir)
    env["TERM"] = "xterm-256color"
    # Isolate from the host tmux config too: ~/.config/tmux/tmux.conf may
    # auto-restore sessions through continuum and race the session under test.
    home_dir = tmp_path / "tmux-home"
    home_dir.mkdir(exist_ok=True)
    env["HOME"] = str(home_dir)
    env.pop("XDG_CONFIG_HOME", None)
    env.pop("TMUX", None)
    env.pop("TMUX_PANE", None)
    return env


def _terminate(procs: list[subprocess.Popen[bytes]], masters: list[int]) -> None:
    """Terminate attached ptys and close masters without ever touching a live server."""
    for proc in procs:
        if proc.poll() is None:
            proc.terminate()
    for proc in procs:
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
    for master in masters:
        try:
            os.close(master)
        except OSError:
            pass


def test_concurrent_tmux_attach_is_race_free_and_sets_session_options(
    tmp_path: pathlib.Path,
) -> None:
    """Two simultaneous attaches must both survive (new-session -A) and configure the session once."""
    env = _isolated_tmux_env(tmp_path)
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    barrier = threading.Barrier(2)

    def attach_concurrently() -> None:
        master, slave = pty.openpty()
        barrier.wait(timeout=10)
        proc = subprocess.Popen(
            [BASH, str(LAUNCHER), "--tmux-attach", "raceweb"],
            stdin=slave,
            stdout=slave,
            stderr=slave,
            env=env,
            close_fds=True,
        )
        os.close(slave)
        procs.append(proc)
        masters.append(master)

    try:
        threads = [threading.Thread(target=attach_concurrently) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=15)
        time.sleep(1.5)
        assert len(procs) == 2
        for proc in procs:
            assert proc.poll() is None, (
                "simultaneous attach exited (duplicate session race)"
            )
        assert (
            _tmux(env, "show-options", "-t", "=raceweb:", "-v", "mouse").stdout.strip()
            == "on"
        )
        assert (
            _tmux(
                env, "show-options", "-t", "=raceweb:", "-v", "allow-passthrough"
            ).stdout.strip()
            == "on"
        )
        assert (
            _tmux(env, "show-options", "-g", "-v", "set-clipboard").stdout.strip()
            == "on"
        )
        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
        assert features.count("xterm*:clipboard") == 1

        third, third_master = _spawn_attach(env, "raceweb")
        procs.append(third)
        masters.append(third_master)
        time.sleep(1.5)
        assert third.poll() is None
        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
        assert features.count("xterm*:clipboard") == 1, (
            "terminal-features entry duplicated"
        )
    finally:
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def test_log_sink_rotates_retains_and_restricts_modes(tmp_path: pathlib.Path) -> None:
    """The log sink keeps 0700/0600 modes, size-capped rotation, and the newest N files."""
    log_dir = tmp_path / "logs"
    payload = bytes(i % 251 for i in range(3500))
    res = subprocess.run(
        [BASH, str(LAUNCHER), "--log-sink", str(log_dir), "logsess", "1024", "3"],
        input=payload,
        capture_output=True,
        timeout=10,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    assert stat.S_IMODE(log_dir.stat().st_mode) == 0o700
    files = sorted(path for path in log_dir.iterdir() if path.is_file())
    assert len(files) == 3, "retention cap must prune the oldest rotated chunk"
    name_re = re.compile(r"^logsess-\d{8}T\d{6}Z-\d{4}\.log$")
    for path in files:
        assert name_re.match(path.name), path.name
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert path.stat().st_size <= 1024
    combined = b"".join(path.read_bytes() for path in files)
    assert combined == payload[-len(combined) :]
    assert combined


def test_pipe_pane_logging_is_opt_in_and_single_sink(tmp_path: pathlib.Path) -> None:
    """Logging stays off by default, writes one 0600 sink when enabled, and never duplicates it."""
    env = _isolated_tmux_env(tmp_path)
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    try:
        off, off_master = _spawn_attach(env, "logsessoff")
        procs.append(off)
        masters.append(off_master)
        time.sleep(1.2)
        assert (
            _tmux(
                env, "list-panes", "-t", "=logsessoff:", "-F", "#{pane_pipe}"
            ).stdout.strip()
            == "0"
        )

        log_dir = tmp_path / "session-logs"
        log_env = dict(env)
        log_env["WEB_SHELL_LOG_DIR"] = str(log_dir)
        first, first_master = _spawn_attach(log_env, "logsess")
        procs.append(first)
        masters.append(first_master)
        time.sleep(1.2)
        assert (
            _tmux(
                env, "list-panes", "-t", "=logsess:", "-F", "#{pane_pipe}"
            ).stdout.strip()
            == "1"
        )
        _tmux(log_env, "send-keys", "-t", "=logsess:", "printf 'hello-log\\n'", "Enter")
        time.sleep(1.0)
        files = sorted(log_dir.iterdir())
        assert len(files) == 1
        assert stat.S_IMODE(files[0].stat().st_mode) == 0o600
        assert b"hello-log" in files[0].read_bytes()

        second, second_master = _spawn_attach(log_env, "logsess")
        procs.append(second)
        masters.append(second_master)
        time.sleep(1.2)
        assert len(list(log_dir.iterdir())) == 1, (
            "second client duplicated the log sink"
        )
        assert (
            _tmux(
                env, "list-panes", "-t", "=logsess:", "-F", "#{pane_pipe}"
            ).stdout.strip()
            == "1"
        )
    finally:
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def test_launcher_rejects_log_dir_regular_file_and_secret_symlink(
    tmp_path: pathlib.Path,
) -> None:
    """A regular file or a symlink into the credential dir must be rejected as a log target."""
    reg = tmp_path / "not-a-dir"
    reg.write_text("x", encoding="utf-8")
    res = _run_launcher(
        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_LOG_DIR": str(reg)}
    )
    assert res.returncode == 2, res.stderr

    home = tmp_path / "home"
    (home / ".config" / "web-shell").mkdir(parents=True)
    link = tmp_path / "escape-link"
    link.symlink_to(home / ".config" / "web-shell")
    res = _run_launcher(
        {
            "HOME": str(home),
            "WEB_SHELL_CREDENTIAL": "user:strongpass1",
            "WEB_SHELL_LOG_DIR": str(link),
        }
    )
    assert res.returncode == 2, res.stderr
    assert "overlap credential directory" in res.stderr


def test_launcher_trzsz_requires_both_trz_and_tsz(tmp_path: pathlib.Path) -> None:
    """trz alone must not enable trzsz; the handler needs trz plus tsz (or the trzsz binary)."""
    argv, _html, res = _launch_with_stub(tmp_path, extra_binaries=("trz",))
    assert not any("enableTrzsz" in opt for opt in _client_options(argv))
    assert "skip: trzsz" in res.stderr


def test_osc52_terminal_keyboard_copy_paste_node_matrix() -> None:
    """handleTerminalKeyEvent implements smart copy/paste and CSI-u Shift+Enter without regressions."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    node_script = r"""
const vm = require("vm");
const fs = require("fs");
const assert = require("assert");
const sandbox = { module: { exports: {} }, exports: {}, console };
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
const { handleTerminalKeyEvent } = sandbox.module.exports;
assert.strictEqual(typeof handleTerminalKeyEvent, "function");

function ev(over) {
  const e = {
    type: "keydown", key: "a", ctrlKey: false, shiftKey: false,
    altKey: false, metaKey: false, prevented: false,
    preventDefault() { this.prevented = true; },
  };
  Object.assign(e, over);
  return e;
}
function state(over) {
  return Object.assign({ isMac: false, hasSelection: false, selection: "" }, over);
}
function actions() {
  const calls = [];
  return {
    calls,
    copyText: (t) => calls.push(["copy", t]),
    clearSelection: () => calls.push(["clear"]),
    pasteFromClipboard: () => calls.push(["paste"]),
    sendInput: (s) => calls.push(["send", s]),
  };
}

// Ctrl+Shift+C (non-Mac) with selection: copy and clear.
let e = ev({ ctrlKey: true, shiftKey: true, key: "c" });
let a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state({ hasSelection: true, selection: "abc" }), a), false);
assert.strictEqual(e.prevented, true);
assert.deepStrictEqual(a.calls, [["copy", "abc"], ["clear"]]);

// Smart Ctrl+C with selection copies instead of SIGINT.
e = ev({ ctrlKey: true, key: "c" }); a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state({ hasSelection: true, selection: "xyz" }), a), false);
assert.strictEqual(e.prevented, true);
assert.deepStrictEqual(a.calls, [["copy", "xyz"], ["clear"]]);

// Smart Ctrl+C without selection passes SIGINT through untouched.
e = ev({ ctrlKey: true, key: "c" }); a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state(), a), true);
assert.strictEqual(e.prevented, false);
assert.deepStrictEqual(a.calls, []);

// Cmd+C (Mac) with selection copies; without selection it is still swallowed (never types c).
e = ev({ metaKey: true, key: "c" }); a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state({ isMac: true, hasSelection: true, selection: "m" }), a), false);
assert.deepStrictEqual(a.calls, [["copy", "m"], ["clear"]]);
e = ev({ metaKey: true, key: "c" }); a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state({ isMac: true }), a), false);
assert.deepStrictEqual(a.calls, []);

// Ctrl+Shift+V (non-Mac) pastes from the clipboard.
e = ev({ ctrlKey: true, shiftKey: true, key: "v" }); a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state(), a), false);
assert.strictEqual(e.prevented, true);
assert.deepStrictEqual(a.calls, [["paste"]]);

// Cmd+V and Shift+Insert are left to the native paste event (no preventDefault, no double paste).
e = ev({ metaKey: true, key: "v" }); a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state({ isMac: true }), a), false);
assert.strictEqual(e.prevented, false);
e = ev({ shiftKey: true, key: "Insert" }); a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state(), a), false);
assert.strictEqual(e.prevented, false);

// Ctrl+V stays untouched so TUI bindings keep working.
e = ev({ ctrlKey: true, key: "v" }); a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state(), a), true);

// Shift+Enter emits CSI u; plain Enter and keyup pass through.
e = ev({ shiftKey: true, key: "Enter" }); a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state(), a), false);
assert.strictEqual(e.prevented, true);
assert.deepStrictEqual(a.calls, [["send", "\x1b[13;2u"]]);
e = ev({ key: "Enter" }); a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state(), a), true);
e = ev({ type: "keyup", shiftKey: true, key: "Enter" }); a = actions();
assert.strictEqual(handleTerminalKeyEvent(e, state(), a), true);
console.log("OSC52_KEY_MATRIX_OK");
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(REPO_ROOT / "scripts" / "web-shell-osc52.js")],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    assert "OSC52_KEY_MATRIX_OK" in res.stdout


def test_log_sink_pruning_isolates_prefix_named_sessions(
    tmp_path: pathlib.Path,
) -> None:
    """Retention for session `web` must never prune `web-mobile` logs (strict session scope)."""
    log_dir = tmp_path / "shared-logs"
    log_dir.mkdir()
    foreign = []
    for seq in range(3):
        path = log_dir / f"web-mobile-20261219T080000Z-{seq:04d}.log"
        path.write_text(f"foreign-{seq}", encoding="utf-8")
        foreign.append(path)
    payload = b"web-session-payload\n"
    res = subprocess.run(
        [BASH, str(LAUNCHER), "--log-sink", str(log_dir), "web", "1024", "3"],
        input=payload,
        capture_output=True,
        timeout=10,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    for path in foreign:
        assert path.exists(), f"foreign session log was pruned: {path.name}"
    own = sorted(
        path
        for path in log_dir.iterdir()
        if re.match(r"^web-\d{8}T\d{6}Z-\d{4}\.log$", path.name)
    )
    assert len(own) == 1
    assert own[0].read_bytes() == payload


def test_prefix_session_web_does_not_collide_with_web_mobile(
    tmp_path: pathlib.Path,
) -> None:
    """Exact-match session handling: `web` must not be masked by an existing `web-mobile`."""
    env = _isolated_tmux_env(tmp_path)
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    try:
        subprocess.run(
            ["tmux", "new-session", "-d", "-s", "web-mobile"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        subprocess.run(
            ["tmux", "set-option", "-t", "=web-mobile:", "mouse", "off"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        attach, master = _spawn_attach(env, "web")
        procs.append(attach)
        masters.append(master)
        time.sleep(1.5)
        assert attach.poll() is None
        names = _tmux(env, "list-sessions", "-F", "#{session_name}").stdout.split()
        assert "web" in names
        assert "web-mobile" in names
        assert (
            _tmux(env, "show-options", "-t", "=web:", "-v", "mouse").stdout.strip()
            == "on"
        )
        assert (
            _tmux(
                env, "show-options", "-t", "=web-mobile:", "-v", "mouse"
            ).stdout.strip()
            == "off"
        )
    finally:
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def test_concurrent_pipe_pane_attach_creates_single_log_sink(
    tmp_path: pathlib.Path,
) -> None:
    """Two simultaneous attaches with logging enabled must open exactly one sink."""
    env = _isolated_tmux_env(tmp_path)
    race_logs = tmp_path / "race-logs"
    env["WEB_SHELL_LOG_DIR"] = str(race_logs)
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    barrier = threading.Barrier(2)

    def attach_concurrently() -> None:
        master, slave = pty.openpty()
        barrier.wait(timeout=10)
        proc = subprocess.Popen(
            [BASH, str(LAUNCHER), "--tmux-attach", "lograce"],
            stdin=slave,
            stdout=slave,
            stderr=slave,
            env=env,
            close_fds=True,
        )
        os.close(slave)
        procs.append(proc)
        masters.append(master)

    try:
        threads = [threading.Thread(target=attach_concurrently) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=15)
        time.sleep(1.5)
        assert len(procs) == 2
        for proc in procs:
            assert proc.poll() is None
        _tmux(
            env,
            "send-keys",
            "-t",
            "=lograce:",
            "printf 'concurrent-log-check\\n'",
            "Enter",
        )
        time.sleep(0.8)
        assert (
            _tmux(
                env, "list-panes", "-t", "=lograce:", "-F", "#{pane_pipe}"
            ).stdout.strip()
            == "1"
        )
        logs = sorted(race_logs.iterdir())
        assert len(logs) == 1, f"expected one sink file, got {[p.name for p in logs]}"
        assert stat.S_IMODE(logs[0].stat().st_mode) == 0o600
        assert b"concurrent-log-check" in logs[0].read_bytes()
    finally:
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def _copy_restore_fixture(home: pathlib.Path) -> pathlib.Path:
    """Mirror the host layout under an isolated HOME: wrapper tree, tmux config, plugin symlink."""
    wrapper_dir = home / "cognitive-lead-hq" / "scripts"
    wrapper_dir.mkdir(parents=True)
    wrapper = wrapper_dir / "web-shell-tmux-restore.sh"
    wrapper.write_text(
        (REPO_ROOT / "scripts" / "web-shell-tmux-restore.sh").read_text(
            encoding="utf-8"
        ),
        encoding="utf-8",
    )
    conf_dir = home / ".config" / "tmux"
    conf_dir.mkdir(parents=True)
    (conf_dir / "tmux.conf").write_text(
        (REPO_ROOT / "scripts" / "web-shell.tmux.conf").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    host_plugin = (
        pathlib.Path.home() / ".config" / "tmux" / "plugins" / "tmux-resurrect"
    )
    plugins = conf_dir / "plugins"
    plugins.mkdir()
    if host_plugin.is_dir():
        (plugins / "tmux-resurrect").symlink_to(host_plugin)
    return wrapper


def test_tmux_restore_wrapper_completes_under_attached_pty_without_hanging(
    tmp_path: pathlib.Path,
) -> None:
    """Boot restore under an attached pty restores both windows and leaves no spinner/restore processes."""
    host_restore = (
        pathlib.Path.home()
        / ".config"
        / "tmux"
        / "plugins"
        / "tmux-resurrect"
        / "scripts"
        / "restore.sh"
    )
    if not host_restore.is_file():
        pytest.skip("host tmux-resurrect plugin not installed")
    env = _isolated_tmux_env(tmp_path)
    home = pathlib.Path(env["HOME"])
    _copy_restore_fixture(home)
    resurrect_dir = home / ".local" / "share" / "tmux" / "resurrect"
    resurrect_dir.mkdir(parents=True)

    # Seed a real 2-window layout while bypassing the persistence config (-f /dev/null).
    subprocess.run(
        ["tmux", "-f", "/dev/null", "new-session", "-d", "-s", "web", "-n", "main"],
        env=env,
        capture_output=True,
        timeout=10,
        check=False,
    )
    subprocess.run(
        ["tmux", "new-window", "-t", "=web:", "-n", "logs"],
        env=env,
        capture_output=True,
        timeout=10,
        check=False,
    )
    subprocess.run(
        ["tmux", "set-option", "-g", "@resurrect-dir", str(resurrect_dir)],
        env=env,
        capture_output=True,
        timeout=10,
        check=False,
    )
    save = (
        pathlib.Path.home()
        / ".config"
        / "tmux"
        / "plugins"
        / "tmux-resurrect"
        / "scripts"
        / "save.sh"
    )
    subprocess.run(
        ["bash", str(save)],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert (resurrect_dir / "last").exists()
    subprocess.run(
        ["tmux", "kill-server"], env=env, capture_output=True, timeout=10, check=False
    )

    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    proc, master = _spawn_attach(env, "web")
    procs.append(proc)
    masters.append(master)
    try:
        deadline = time.monotonic() + 5
        guard = ""
        windows: set[str] = set()
        while time.monotonic() < deadline:
            guard = _tmux(
                env, "show-options", "-gqv", "@web_shell_restored"
            ).stdout.strip()
            windows = set(
                _tmux(
                    env, "list-windows", "-t", "=web:", "-F", "#{window_name}"
                ).stdout.split()
            )
            if guard == "1" and {"main", "logs"} <= windows:
                break
            time.sleep(0.1)
        assert guard == "1", "restore wrapper did not mark the server as restored"
        assert {"main", "logs"} <= windows, windows
        time.sleep(0.3)
        lingering: list[str] = []
        for _ in range(30):
            ps_out = subprocess.check_output(["ps", "-eo", "args="], text=True)
            lingering = [
                line
                for line in ps_out.splitlines()
                if str(home) in line
                and (
                    "tmux_spinner.sh" in line
                    or re.search(r"\bbash\b.*scripts/restore\.sh", line)
                )
            ]
            if not lingering:
                break
            time.sleep(0.1)
        assert not lingering, lingering
    finally:
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def test_tmux_restore_wrapper_timeout_kills_orphan_spinner_and_clears_status(
    tmp_path: pathlib.Path,
) -> None:
    """The wrapper's timeout must kill the whole restore process group, not just its parent."""
    env = _isolated_tmux_env(tmp_path)
    home = pathlib.Path(env["HOME"])
    wrapper = _copy_restore_fixture(home)
    resurrect_dir = tmp_path / "resurrect"
    resurrect_dir.mkdir()
    (resurrect_dir / "last").write_text("", encoding="utf-8")
    subprocess.run(
        ["tmux", "-f", "/dev/null", "new-session", "-d", "-s", "boot"],
        env=env,
        capture_output=True,
        timeout=10,
        check=False,
    )
    subprocess.run(
        ["tmux", "set-option", "-g", "@resurrect-dir", str(resurrect_dir)],
        env=env,
        capture_output=True,
        timeout=10,
        check=False,
    )
    child_pid_file = tmp_path / "child.pid"
    fake = tmp_path / "fake-restore.sh"
    fake.write_text(
        '#!/usr/bin/env bash\nsleep 30 &\necho $! > "$CHILD_PID_FILE"\nwait\n',
        encoding="utf-8",
    )
    run_env = dict(env)
    run_env["WEB_SHELL_RESURRECT_RESTORE_SCRIPT"] = str(fake)
    run_env["WEB_SHELL_RESTORE_TIMEOUT"] = "2"
    run_env["CHILD_PID_FILE"] = str(child_pid_file)
    start = time.monotonic()
    res = subprocess.run(
        ["bash", str(wrapper)],
        env=run_env,
        capture_output=True,
        text=True,
        timeout=6,
        check=False,
    )
    elapsed = time.monotonic() - start
    assert res.returncode == 0, res.stderr
    assert elapsed < 6, f"wrapper took {elapsed:.1f}s"
    child_pid = int(child_pid_file.read_text(encoding="utf-8").strip())
    for _ in range(20):
        try:
            os.kill(child_pid, 0)
        except ProcessLookupError:
            break
        time.sleep(0.1)
    else:
        pytest.fail(f"orphan restore child {child_pid} survived the wrapper timeout")
    subprocess.run(
        ["tmux", "kill-server"], env=env, capture_output=True, timeout=10, check=False
    )


def test_sidebar_js_has_no_literal_closing_script_tag() -> None:
    """The sidebar is injected inline, so it must never contain a literal closing script tag."""
    text = (REPO_ROOT / "scripts" / "web-shell-sidebar.js").read_text(encoding="utf-8")
    assert "</script" not in text.lower()


def test_sidebar_js_bans_innerhtml() -> None:
    """Rendering must go through textContent/createElement, never innerHTML (XSS law)."""
    text = (REPO_ROOT / "scripts" / "web-shell-sidebar.js").read_text(encoding="utf-8")
    assert ".innerHTML" not in text


def test_sidebar_helpers_and_dom_runtime_node_matrix() -> None:
    """Sidebar helpers, OSC 2 parsing, and the Graphite Desk 4-state UI behave in a fake DOM."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    node_script = r"""
const vm = require("vm");
const fs = require("fs");
const assert = require("assert");
const sandbox = {
  module: { exports: {} }, exports: {}, console, Buffer, TextDecoder, Uint8Array,
  setTimeout, atob: (s) => Buffer.from(s, "base64").toString("binary"),
};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
const {
  SENTINEL_PREFIX, MAX_TITLE_BYTES, parseSessionTitle, createOsc2SessionParser,
  validateNewSessionName, buildSessionUrl, installSidebarLayer,
} = sandbox.module.exports;

const b64 = (obj) => Buffer.from(JSON.stringify(obj), "utf8").toString("base64");
const titleOf = (obj) => SENTINEL_PREFIX + b64(obj);

// --- parseSessionTitle: happy, malformed, non-sentinel, oversize, filtering, XSS ---
const valid = { a: "web", s: [{ n: "web", w: 2, t: 1, c: "bash" }, { n: "work", w: 1, t: 0, c: "nvim" }] };
let parsed = parseSessionTitle(titleOf(valid));
assert(parsed && parsed.active === "web" && parsed.sessions.length === 2);
assert.strictEqual(parsed.sessions[1].n, "work");
assert.strictEqual(parseSessionTitle(SENTINEL_PREFIX + Buffer.from("{not-json").toString("base64")), null);
assert.strictEqual(parseSessionTitle("bash"), null);
assert.strictEqual(parseSessionTitle(""), null);
assert.strictEqual(parseSessionTitle(SENTINEL_PREFIX + "A".repeat(MAX_TITLE_BYTES)), null);
const filtered = parseSessionTitle(titleOf({ a: "web", s: [{ n: "bad name", w: 1 }, { n: "ok", w: 1 }] }));
assert.deepStrictEqual(Array.from(filtered.sessions, (s) => s.n), ["ok"]);
const xss = parseSessionTitle(titleOf({ a: "web", s: [{ n: "web", w: 1, c: "<script>alert(1)</script>" }] }));
assert.strictEqual(xss.sessions[0].c, "scriptalert1script");

// --- OSC 2 parser across byte boundaries ---
let got = null;
const p = createOsc2SessionParser((m) => { got = m; });
for (const byte of Buffer.from("\x1b]2;" + titleOf(valid) + "\x07", "utf8")) {
  p.feed(new Uint8Array([byte]));
}
assert(got && got.active === "web");

// --- validateNewSessionName / buildSessionUrl ---
assert.strictEqual(validateNewSessionName("work"), true);
assert.strictEqual(validateNewSessionName("agent_1"), true);
for (const bad of ["", "-bad", "a:b", "x".repeat(49)]) {
  assert.strictEqual(validateNewSessionName(bad), false, bad);
}
assert.strictEqual(buildSessionUrl("work"), "/?arg=work");
assert.strictEqual(buildSessionUrl("a b"), "/?arg=a%20b");

// --- fake DOM ---
function makeClassList() {
  const set = new Set();
  return {
    add: (c) => set.add(c), remove: (c) => set.delete(c),
    contains: (c) => set.has(c), toggle: (c) => (set.has(c) ? set.delete(c) : set.add(c)),
  };
}
function makeEl(tag) {
  const el = {
    tagName: String(tag).toUpperCase(), id: "", className: "", textContent: "",
    href: "", type: "", value: "", style: {}, attributes: {}, children: [],
    parentNode: null, _listeners: {},
    appendChild(child) { this.children.push(child); child.parentNode = this; return child; },
    removeChild(child) {
      const i = this.children.indexOf(child);
      if (i >= 0) this.children.splice(i, 1);
      child.parentNode = null;
      return child;
    },
    get firstChild() { return this.children[0] || null; },
    setAttribute(k, v) { this.attributes[k] = String(v); },
    getAttribute(k) { return k in this.attributes ? this.attributes[k] : null; },
    addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev || {})); },
  };
  el.classList = makeClassList();
  return el;
}
function makeDoc() {
  const body = makeEl("body");
  const head = makeEl("head");
  const doc = {
    body, head, documentElement: makeEl("html"), title: "", _listeners: {},
    createElement: (t) => makeEl(t),
    createTextNode: (t) => ({ nodeType: 3, textContent: t }),
    getElementById(id) {
      const walk = (el) => {
        if (el.id === id) return el;
        for (const child of el.children) {
          const hit = walk(child);
          if (hit) return hit;
        }
        return null;
      };
      return walk(body) || walk(head);
    },
    addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev)); },
  };
  return doc;
}
function makeTerm() {
  let osc2 = null;
  const pastes = [];
  let fits = 0;
  let focuses = 0;
  return {
    parser: { registerOscHandler: (code, fn) => { if (code === 2) osc2 = fn; } },
    fit: () => fits++, paste: (t) => pastes.push(t), focus: () => focuses++,
    _osc2: () => osc2, _pastes: pastes, _fits: () => fits,
  };
}
function makeWin(term, mobile) {
  return {
    term,
    matchMedia: (q) => ({ matches: !!mobile, media: q, addEventListener() {} }),
    location: {
      assigned: [],
      assign(u) { this.assigned.push(u); },
      reload() { this.reloaded = true; },
    },
  };
}
function makeStorage() {
  const map = {};
  return { getItem: (k) => (k in map ? map[k] : null), setItem: (k, v) => { map[k] = v; } };
}

// --- desktop: 4-state UI, collapse, paste, form, OSC 2 handler, CSS contract ---
const doc = makeDoc();
const term = makeTerm();
const win = makeWin(term, false);
const storage = makeStorage();
const nav = { clipboard: { readText: () => ({ then: (ok) => ok("hello") }) } };
const c = installSidebarLayer({ document: doc, window: win, navigator: nav, localStorage: storage });
assert(c);
// Loading
assert.strictEqual(c.status.textContent, "Connecting to tmux...");
// Error / Disconnected
c.setFailed(true);
assert.strictEqual(c.status.textContent, "Disconnected");
assert(doc.getElementById("web-shell-sidebar-reconnect"), "reconnect button missing");
c.setFailed(false);
// Empty / single hint
c.applySessions({ active: "web", sessions: [{ n: "web", w: 1, t: 1, c: "bash" }] });
assert.strictEqual(c.status.textContent, "Only one session");
// Success
c.applySessions({ active: "web", sessions: [{ n: "web", w: 2, t: 1, c: "bash" }, { n: "work", w: 1, t: 0, c: "nvim" }] });
const rows = c.list.children;
assert.strictEqual(rows.length, 2);
assert.strictEqual(rows[0].getAttribute("aria-current"), "page");
assert.strictEqual(rows[1].getAttribute("aria-current"), null);
assert.strictEqual(rows[1].href, "/?arg=work");
// XSS stays text
c.applySessions({ active: "web", sessions: [{ n: "web", w: 1, c: "scriptalert1script" }] });
const meta = c.list.children[0].children[1];
assert.strictEqual(meta.children.length, 0);
assert.strictEqual(meta.textContent, "1 window | scriptalert1script");
// Collapse / expand with fit + persisted state
const container = makeEl("div");
container.id = "terminal-container";
doc.body.appendChild(container);
c.toggleCollapse();
assert.strictEqual(storage.getItem("web-shell-sidebar-collapsed"), "1");
assert.strictEqual(container.style.marginLeft, "0px");
assert(term._fits() > 0);
c.toggleCollapse();
assert.strictEqual(storage.getItem("web-shell-sidebar-collapsed"), "0");
assert.strictEqual(container.style.marginLeft, "260px");
assert.strictEqual(container.style.width, "calc(100% - 260px)");
// Paste button
doc.getElementById("web-shell-sidebar-paste").dispatch("click");
assert.deepStrictEqual(term._pastes, ["hello"]);
// New session form validation
const input = c.input;
const form = doc.getElementById("web-shell-new-session-form");
let prevented = 0;
input.value = "bad name";
form.dispatch("submit", { preventDefault: () => prevented++ });
assert.strictEqual(prevented, 1);
assert.strictEqual(input.getAttribute("aria-invalid"), "true");
input.value = "worksess";
form.dispatch("submit", { preventDefault: () => prevented++ });
assert.deepStrictEqual(win.location.assigned, ["/?arg=worksess"]);
// OSC 2 handler: ours consumed, normal titles untouched
const osc2 = term._osc2();
assert.strictEqual(typeof osc2, "function");
assert.strictEqual(osc2("normal title"), false);
assert.strictEqual(osc2(titleOf({ a: "work", s: [{ n: "work", w: 1 }] })), true);
assert.strictEqual(doc.title, "work \u2014 Web Shell");
// CSS contract: DESIGN.md tokens plus responsive/reduced-motion rules
const css = doc.getElementById("web-shell-sidebar-style").textContent;
for (const token of ["#0B0E14", "#141A23", "#1B2430", "#263141", "#E6EBF2", "#8C99AB", "#5EEAD4", "260px", "min(85vw,300px)", "rgba(4,7,12,0.72)", "prefers-reduced-motion", "border-left:2px solid #5EEAD4", "min-height:44px", "min-height:40px"]) {
  assert(css.includes(token), "missing CSS token: " + token);
}

// --- mobile drawer: open, backdrop, Escape close ---
const doc2 = makeDoc();
const term2 = makeTerm();
const win2 = makeWin(term2, true);
const c2 = installSidebarLayer({ document: doc2, window: win2, navigator: nav, localStorage: makeStorage() });
assert.strictEqual(c2.isDrawer, true);
assert(doc2.body.classList.contains("clws-drawer"));
doc2.getElementById("web-shell-sidebar-open").dispatch("click");
assert(c2.root.classList.contains("clws-open"));
assert(doc2.getElementById("web-shell-sidebar-backdrop").classList.contains("clws-open"));
doc2.dispatch("keydown", { key: "Escape" });
assert(!c2.root.classList.contains("clws-open"));
console.log("SIDEBAR_MATRIX_OK");
"""
    res = subprocess.run(
        [
            "node",
            "-e",
            node_script,
            str(REPO_ROOT / "scripts" / "web-shell-sidebar.js"),
        ],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    assert "SIDEBAR_MATRIX_OK" in res.stdout


def test_sidebar_toggle_changes_cache_key_and_omits_script(
    tmp_path: pathlib.Path,
) -> None:
    """WEB_SHELL_SIDEBAR=0 removes the sidebar script and yields a distinct cached index."""
    on_dir = tmp_path / "on"
    off_dir = tmp_path / "off"
    on_dir.mkdir()
    off_dir.mkdir()
    _argv_on, html_on, _res_on = _launch_with_stub(on_dir)
    _argv_off, html_off, _res_off = _launch_with_stub(
        off_dir, extra_overrides={"WEB_SHELL_SIDEBAR": "0"}
    )
    assert '<script id="web-shell-sidebar">' in html_on
    assert '<script id="web-shell-sidebar">' not in html_off
    on_index = next((on_dir / "cache" / "web-shell").glob("index-*.html")).name
    off_index = next((off_dir / "cache" / "web-shell").glob("index-*.html")).name
    assert on_index != off_index, "sidebar toggle must change the cache key"


def test_sidebar_head_load_and_three_script_websocket_chain() -> None:
    """Head-load DOMContentLoaded mount and the 3-script WebSocket/OSC chain survive desktop and mobile."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    node_script = r"""
const vm = require("vm");
const fs = require("fs");
const assert = require("assert");

function makeClassList(owner) {
  const set = new Set();
  return {
    add: (c) => { set.add(c); sync(); },
    remove: (c) => { set.delete(c); sync(); },
    contains: (c) => set.has(c),
    toggle: (c) => { if (set.has(c)) { set.delete(c); } else { set.add(c); } sync(); },
  };
  function sync() {
    owner.className = Array.from(set).join(" ");
  }
}
function makeEl(tag) {
  const el = {
    tagName: String(tag).toUpperCase(), id: "", className: "", textContent: "",
    href: "", type: "", value: "", style: {}, attributes: {}, children: [],
    parentNode: null, _listeners: {},
    appendChild(child) { this.children.push(child); child.parentNode = this; return child; },
    removeChild(child) {
      const i = this.children.indexOf(child);
      if (i >= 0) this.children.splice(i, 1);
      child.parentNode = null;
      return child;
    },
    get firstChild() { return this.children[0] || null; },
    setAttribute(k, v) { this.attributes[k] = String(v); },
    getAttribute(k) { return k in this.attributes ? this.attributes[k] : null; },
    addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev || {})); },
  };
  el.classList = makeClassList(el);
  return el;
}
function walk(el, id) {
  if (!el) return null;
  if (el.id === id) return el;
  for (const child of (el.children || [])) {
    const hit = walk(child, id);
    if (hit) return hit;
  }
  return null;
}
function makeDoc(opts) {
  const doc = {
    head: makeEl("head"),
    body: opts.body === null ? null : (opts.body || makeEl("body")),
    readyState: opts.readyState || "loading",
    title: "",
    _listeners: {},
    defaultView: null,
    createElement: (t) => makeEl(t),
    createTextNode: (t) => ({ nodeType: 3, textContent: t }),
    getElementById(id) {
      return walk(this.body, id) || walk(this.head, id);
    },
    addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev || {})); },
  };
  return doc;
}
function makeStorage() {
  const map = {};
  return { getItem: (k) => (k in map ? map[k] : null), setItem: (k, v) => { map[k] = v; } };
}
function makeTerm() {
  const handlers = {};
  let fits = 0;
  let focusCount = 0;
  const pastes = [];
  return {
    parser: {
      registerOscHandler: (code, fn) => { handlers[code] = fn; },
    },
    fit: () => { fits++; },
    focus: () => { focusCount++; },
    paste: (t) => { pastes.push(t); },
    _handlers: handlers,
    _fits: () => fits,
    _focusCount: () => focusCount,
    _pastes: pastes,
  };
}
function makeSocket() {
  return {
    readyState: 1,
    binaryType: "",
    sent: [],
    _listeners: {},
    addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev || {})); },
    send(data) { this.sent.push(data); },
    close() {},
  };
}

function runCase(opts) {
  const doc = makeDoc({ readyState: "loading", body: null });
  const term = makeTerm();
  let wins = 0;
  const win = {
    document: doc,
    term: null,
    WebSocket: null,
    localStorage: makeStorage(),
    navigator: { clipboard: { readText: () => ({ then: (ok) => ok("clip") }) }, platform: "Linux" },
    matchMedia: (q) => {
      if (q === "(max-width: 859px)") return { matches: !!opts.mobile, media: q, addEventListener() {} };
      if (q === "(max-width: 520px)") return { matches: !!opts.mobile, media: q, addEventListener() {} };
      return { matches: false, media: q, addEventListener() {} };
    },
    innerWidth: opts.width,
    innerHeight: opts.height,
    visualViewport: null,
    setTimeout,
    clearTimeout,
    requestAnimationFrame: (cb) => cb(),
    screen: { wakeLock: null },
    console,
    atob: (s) => Buffer.from(s, "base64").toString("binary"),
  };
  // Native WebSocket must expose exact static readyState constants.
  function NativeWS(url, proto) {
    const s = makeSocket();
    s.url = url;
    s.protocol = proto;
    NativeWS._last = s;
    return s;
  }
  NativeWS.CONNECTING = 0;
  NativeWS.OPEN = 1;
  NativeWS.CLOSING = 2;
  NativeWS.CLOSED = 3;
  win.WebSocket = NativeWS;

  const sandbox = {
    window: win,
    document: doc,
    navigator: win.navigator,
    localStorage: win.localStorage,
    WebSocket: win.WebSocket,
    screen: win.screen,
    console,
    setTimeout,
    clearTimeout,
    requestAnimationFrame: win.requestAnimationFrame,
    atob: win.atob,
    Buffer,
    TextDecoder,
    Uint8Array,
    ArrayBuffer,
    Blob: typeof Blob !== "undefined" ? Blob : class FakeBlob {
      constructor(parts) { this.parts = parts || []; }
      arrayBuffer() { return Promise.resolve(Buffer.concat(this.parts.map((p) => Buffer.from(p)))); }
    },
    btoa: (s) => Buffer.from(s, "binary").toString("base64"),
    globalThis: null,
  };
  sandbox.globalThis = sandbox;
  sandbox.self = sandbox;
  doc.defaultView = sandbox;

  // Load in exact production order while in <head>.
  vm.createContext(sandbox);
  const osc52Src = fs.readFileSync(process.argv[1], "utf8");
  const sidebarSrc = fs.readFileSync(process.argv[2], "utf8");
  const mobileSrc = fs.readFileSync(process.argv[3], "utf8");
  vm.runInContext(osc52Src, sandbox, { filename: "web-shell-osc52.js" });
  vm.runInContext(sidebarSrc, sandbox, { filename: "web-shell-sidebar.js" });
  vm.runInContext(mobileSrc, sandbox, { filename: "web-shell-mobile.js" });

  // Static constants must survive proxy wrapping.
  assert.strictEqual(sandbox.window.WebSocket.CONNECTING, 0);
  assert.strictEqual(sandbox.window.WebSocket.OPEN, 1);
  assert.strictEqual(sandbox.window.WebSocket.CLOSING, 2);
  assert.strictEqual(sandbox.window.WebSocket.CLOSED, 3);

  // 0-arg, 1-arg, and 2-arg construction arity preserved.
  const ws0 = new sandbox.window.WebSocket();
  assert.strictEqual(ws0.url, undefined);
  const ws1 = new sandbox.window.WebSocket("ws://127.0.0.1:7681/ws");
  assert.strictEqual(ws1.url, "ws://127.0.0.1:7681/ws");
  const ws2 = new sandbox.window.WebSocket("ws://127.0.0.1:7681/ws", ["tty"]);
  assert.strictEqual(ws2.url, "ws://127.0.0.1:7681/ws");

  // Mount DOM after head-load.
  doc.body = makeEl("body");
  const termContainer = makeEl("div");
  termContainer.id = "terminal-container";
  termContainer.style = { marginLeft: "", width: "" };
  doc.body.appendChild(termContainer);
  doc.readyState = "interactive";
  doc.dispatch("DOMContentLoaded");

  const sidebar = doc.getElementById("web-shell-sidebar");
  const openBtn = doc.getElementById("web-shell-sidebar-open");
  assert(sidebar, "sidebar must mount");
  assert(openBtn, "open button must mount");
  assert(sidebar.parentNode === doc.body, "sidebar must be in body");

  if (!opts.mobile) {
    // Initial desktop layout.
    assert.strictEqual(termContainer.style.marginLeft, "260px");
    assert.strictEqual(termContainer.style.width, "calc(100% - 260px)");
    assert.strictEqual(doc.body.classList.contains("clws-collapsed"), false);
    assert.strictEqual(sidebar.getAttribute("aria-hidden"), "false");

    // Publishing term after mount should trigger refit.
    sandbox.window.term = term;
    win.term = term;
    let tries = 0;
    while (term._fits() === 0 && tries++ < 100) {
      // allow polling timers if any ran synchronously in this VM
    }
    // Give the poll a moment by re-calling the controller path through DOM mutation already done.
    // In this VM setTimeout is real; poll may fire later, so force a small sync window.
  } else {
    assert.strictEqual(doc.body.classList.contains("clws-drawer"), true);
    assert.strictEqual(termContainer.style.marginLeft, "0px");
  }

  // Publish term and let poll attach.
  sandbox.window.term = term;
  win.term = term;
  // Manually tick the OSC poll by re-running the attach on the exposed controller when present.
  if (sandbox.window.__webShellSidebarController && typeof sandbox.window.__webShellSidebarController.attachOscHandler === "function") {
    sandbox.window.__webShellSidebarController.attachOscHandler();
  }

  if (!opts.mobile) {
    assert(term._fits() >= 1, "desktop fit must have been called");
    const collapse = doc.getElementById("web-shell-sidebar-collapse");
    collapse.dispatch("click", { preventDefault() {} });
    assert.strictEqual(doc.body.classList.contains("clws-collapsed"), true);
    assert.strictEqual(sidebar.getAttribute("aria-hidden"), "true");
    assert.strictEqual(termContainer.style.marginLeft, "0px");
    assert.strictEqual(termContainer.style.width, "100%");
    assert.strictEqual(win.localStorage.getItem("web-shell-sidebar-collapsed"), "1");

    openBtn.dispatch("click", { preventDefault() {} });
    assert.strictEqual(doc.body.classList.contains("clws-collapsed"), false);
    assert.strictEqual(sidebar.getAttribute("aria-hidden"), "false");
    assert.strictEqual(termContainer.style.marginLeft, "260px");

    // CSS contract
    const style = doc.getElementById("web-shell-sidebar-style");
    assert(style && style.textContent.includes("body.clws-collapsed #web-shell-sidebar"));
    assert(style.textContent.includes("#web-shell-sidebar-open"));
    assert(style.textContent.includes("top:8px"));
    assert(style.textContent.includes("right:12px"));
  }

  // Close event drives disconnected state automatically.
  ws2.dispatch("close", {});
  const status = doc.getElementById("web-shell-sidebar-status");
  assert.strictEqual(status.textContent, "Disconnected");
  assert(doc.getElementById("web-shell-sidebar-reconnect"), "reconnect button expected");

  // Valid OSC 0 binary frame recovers the sidebar.
  const payload = Buffer.from(JSON.stringify({ a: "web", s: [{ n: "web", w: 2, t: 1, c: "bash" }] }), "utf8").toString("base64");
  const frame = Buffer.concat([Buffer.from([0x30]), Buffer.from("\x1b]0;__CLWS_SESSIONS_V1__:" + payload + "\x07", "utf8")]);
  ws2.dispatch("message", { data: frame });
  // If Blob path exists, also ensure ArrayBuffer works.
  const ab = frame.buffer.slice(frame.byteOffset, frame.byteOffset + frame.byteLength);
  ws2.dispatch("message", { data: ab });
  assert.notStrictEqual(status.textContent, "Disconnected");

  // Re-executing sidebar script is a no-op.
  vm.runInContext(sidebarSrc, sandbox, { filename: "web-shell-sidebar.js" });
  assert.strictEqual(sandbox.window.__webShellSidebarInstalled, true);
  let sidebarCount = 0;
  for (const child of doc.body.children) {
    if (child.id === "web-shell-sidebar") sidebarCount++;
  }
  assert.strictEqual(sidebarCount, 1);

  return { ok: true };
}

runCase({ mobile: false, width: 1280, height: 800 });
runCase({ mobile: true, width: 390, height: 844 });
console.log("SIDEBAR_HEAD_CHAIN_OK");
"""
    res = subprocess.run(
        [
            "node",
            "-e",
            node_script,
            str(REPO_ROOT / "scripts" / "web-shell-osc52.js"),
            str(REPO_ROOT / "scripts" / "web-shell-sidebar.js"),
            str(REPO_ROOT / "scripts" / "web-shell-mobile.js"),
        ],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
    assert "SIDEBAR_HEAD_CHAIN_OK" in res.stdout


def test_tmux_attach_url_arg_validation() -> None:
    """--tmux-attach accepts at most two names and rejects unsafe or overlong ones."""
    env = os.environ.copy()
    for key in [key for key in env if key.startswith("WEB_SHELL_")]:
        env.pop(key)
    env["WEB_SHELL_CREDENTIAL"] = "user:strongpass1"
    cases = (
        ["--tmux-attach", "web", "extra1", "extra2"],
        ["--tmux-attach", "web", "-evil"],
        ["--tmux-attach", "web", "a:b"],
        ["--tmux-attach", "web", "x" * 49],
    )
    for args in cases:
        res = subprocess.run(
            [BASH, str(LAUNCHER), *args],
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert res.returncode == 2, (args, res.returncode, res.stderr)


def test_tmux_attach_url_arg_routes_to_target_and_sessions_title(
    tmp_path: pathlib.Path,
) -> None:
    """A url-arg session attaches the target (not the default) and the title serializer lists both."""
    env = _isolated_tmux_env(tmp_path)
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    try:
        subprocess.run(
            ["tmux", "new-session", "-d", "-s", "web"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        subprocess.run(
            ["tmux", "set-option", "-g", "mouse", "off"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        proc, master = _spawn_attach(env, "web", ("work",))
        procs.append(proc)
        masters.append(master)
        time.sleep(1.5)
        names = _tmux(env, "list-sessions", "-F", "#{session_name}").stdout.split()
        assert "web" in names and "work" in names, names
        assert _tmux(env, "show-options", "-g", "-v", "mouse").stdout.strip() == "off"
        assert (
            _tmux(env, "show-options", "-t", "=web:", "-v", "mouse").stdout.strip()
            == ""
        )
        assert (
            _tmux(env, "show-options", "-t", "=work:", "-v", "mouse").stdout.strip()
            == "on"
        )

        title_res = subprocess.run(
            [BASH, str(LAUNCHER), "--tmux-sessions-title", "work"],
            env=env,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert title_res.returncode == 0, title_res.stderr
        assert title_res.stdout.startswith("__CLWS_SESSIONS_V1__:")
        payload = json.loads(
            base64.b64decode(title_res.stdout.strip().split(":", 1)[1])
        )
        assert payload["a"] == "work"
        by_name = {item["n"]: item for item in payload["s"]}
        assert {"web", "work"} <= set(by_name), by_name
        assert by_name["work"]["w"] >= 1
        for item in payload["s"]:
            assert re.fullmatch(r"[A-Za-z0-9._+-]{0,24}", item["c"]), item
    finally:
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def test_tmux_tui_ergonomics_extended_keys_history_and_bash_enter(
    tmp_path: pathlib.Path,
) -> None:
    """extended-keys csi-u, a 50000 history limit, idempotent features, and no bash garbage on Shift+Enter."""
    env = _isolated_tmux_env(tmp_path)
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    try:
        first, first_master = _spawn_attach(env, "tuiergo")
        procs.append(first)
        masters.append(first_master)
        time.sleep(1.5)
        assert (
            _tmux(env, "show-options", "-g", "-v", "history-limit").stdout.strip()
            == "50000"
        )
        assert (
            _tmux(env, "show-options", "-s", "-v", "extended-keys").stdout.strip()
            == "on"
        )
        assert (
            _tmux(
                env, "show-options", "-s", "-v", "extended-keys-format"
            ).stdout.strip()
            == "csi-u"
        )
        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
        assert features.count("xterm*:clipboard") == 1, features
        assert features.count("xterm*:extkeys") == 1, features

        second, second_master = _spawn_attach(env, "tuiergo")
        procs.append(second)
        masters.append(second_master)
        time.sleep(1.0)
        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
        assert features.count("xterm*:clipboard") == 1, features
        assert features.count("xterm*:extkeys") == 1, features

        # Feed the CSI u Shift+Enter exactly as the browser would, through the client pty.
        os.write(masters[0], b"\x1b[13;2u")
        time.sleep(0.5)
        pane = _tmux(env, "capture-pane", "-p", "-J", "-t", "=tuiergo:").stdout
        assert "13;2u" not in pane, "bash echoed the CSI u sequence as literal garbage"
    finally:
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)
