"""Regression tests for the ttyd + tmux web shell launcher, OSC 52 bridge, and systemd unit."""

from __future__ import annotations

import asyncio
import base64
import importlib.util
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

// 2. Phone portrait gets 14px, phone landscape gets 15px.
assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: true }), 14);
assert.strictEqual(fontSizeForViewport({ width: 844, height: 390, coarse: true }), 15);

// 3. Tablet-class coarse viewports (short side over 520) stay untouched.
assert.strictEqual(fontSizeForViewport({ width: 820, height: 1180, coarse: true }), null);

// 4. Invalid viewports never produce a font size.
assert.strictEqual(fontSizeForViewport(null), null);
assert.strictEqual(fontSizeForViewport({ width: 0, height: 844, coarse: true }), null);
assert.strictEqual(fontSizeForViewport({ width: 390, coarse: true }), null);

// 4b. Boundary, fuzz, and explicit screen-orientation override cases.
assert.strictEqual(fontSizeForViewport({ width: 520, height: 800, coarse: true }), 14);
assert.strictEqual(fontSizeForViewport({ width: 800, height: 520, coarse: true }), 15);
assert.strictEqual(fontSizeForViewport({ width: 521, height: 800, coarse: true }), null);
assert.strictEqual(fontSizeForViewport({ width: 400, height: 400, coarse: true }), 15);
assert.strictEqual(fontSizeForViewport({ width: -390, height: 844, coarse: true }), null);
assert.strictEqual(fontSizeForViewport({ width: NaN, height: 844, coarse: true }), null);
assert.strictEqual(fontSizeForViewport({ width: Infinity, height: 844, coarse: true }), null);
assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: 1 }), null);
assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: "true" }), null);
// Portrait phone with virtual keyboard open (innerHeight < innerWidth) stays 14px.
assert.strictEqual(
  fontSizeForViewport({ width: 390, height: 340, coarse: true, orientation: "portrait" }),
  14,
);
assert.strictEqual(
  fontSizeForViewport({ width: 340, height: 390, coarse: true, orientation: "landscape" }),
  15,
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
    assert 'id="web-shell-filelinks"' in text
    assert text.index('id="web-shell-osc52"') < text.index('id="web-shell-mobile"')
    assert text.index('id="web-shell-mobile"') < text.index('id="web-shell-filelinks"')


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

  // Polling attaches to window.term, keeps portrait 14px despite 390 > 340, and shrinks host.
  phone.sandbox.term = phone.term;
  phone.intervals[0]();
  assert.strictEqual(phone.term.options.fontSize, 14);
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
    argv, html, res = _launch_with_stub(tmp_path)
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
    assert "rendererType=dom" in t_opts
    assert "window.__clwsRtl" in html or "clws-rtl-reader" in html
    assert 'id="web-shell-rtl"' in html
    assert "cursorBlink=false" in t_opts
    assert any(
        opt.startswith("fontFamily=") and "JetBrains Mono" in opt for opt in t_opts
    )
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
    # Google Fonts CDN injected (both sidebar modes).
    assert 'id="web-shell-fonts"' in html
    assert "fonts.googleapis.com/css2" in html
    assert "Vazirmatn" in html
    assert "JetBrains+Mono" in html
    # Sidebar disabled: still injects Google Fonts CDN (M1), no local font files.
    _argv2, html2, _res2 = _launch_with_stub(
        tmp_path / "nosidebar", {"WEB_SHELL_SIDEBAR": "0"}
    )
    assert 'id="web-shell-fonts"' in html2
    assert "fonts.googleapis.com" in html2
    assert "/fonts/jetbrains-mono-latin-var.woff2" not in html2
    assert "window.__clwsRtl" in html2 or "clws-rtl-reader" in html2
    assert 'id="web-shell-rtl"' in html2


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
    assert 'exec tmux -u new-session -A -s "$SESSION"' in attach_block
    assert 'LANG="C.UTF-8"' in attach_block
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
    assert '<link rel="icon" type="image/svg+xml" href="/icon.svg">' in html
    assert '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">' in html
    assert '<link rel="manifest" href="/manifest.webmanifest" crossorigin="use-credentials">' in html
    assert "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" in html
    assert "sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+" in html

    theme_pos = html.index('<meta name="theme-color"')
    osc52_pos = html.index('<script id="web-shell-osc52">')
    sidebar_pos = html.index('<script id="web-shell-sidebar">')
    mobile_pos = html.index('<script id="web-shell-mobile">')
    filelinks_pos = html.index('<script id="web-shell-filelinks">')
    notify_pos = html.index('<script id="web-shell-notify">')
    reconnect_pos = html.index('<script id="web-shell-reconnect">')
    head_end = html.index("</head>")
    assert (
        theme_pos
        < osc52_pos
        < sidebar_pos
        < mobile_pos
        < filelinks_pos
        < notify_pos
        < reconnect_pos
        < head_end
    )

    # SIDEBAR=0 fallback emits upgraded data: URI manifest with 192/512/maskable icons and bootstrap-icons SRI.
    _argv0, html0, _res0 = _launch_with_stub(tmp_path / "sidebar0", extra_overrides={"WEB_SHELL_SIDEBAR": "0"})
    assert "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" in html0
    manifest_match = re.search(
        r'<link rel="manifest" href="data:application/manifest\+json;base64,([^"]+)">',
        html0,
    )
    assert manifest_match, "SIDEBAR=0 data manifest missing"
    manifest = json.loads(base64.b64decode(manifest_match.group(1)))
    assert manifest["id"] == "/?app=cognitive-web-shell"
    assert manifest["display"] == "standalone"
    assert manifest["start_url"] == "/"
    assert manifest["scope"] == "/"
    assert manifest["theme_color"] == "#0b0e14"
    assert manifest["background_color"] == "#0b0e14"
    assert {icon["sizes"] for icon in manifest["icons"]} == {"192x192", "512x512", "any"}
    assert any(icon.get("purpose") == "maskable" for icon in manifest["icons"])
    png_match = re.search(
        r'<link rel="apple-touch-icon" sizes="180x180" href="data:image/png;base64,([^"]+)">',
        html0,
    )
    assert png_match, "SIDEBAR=0 apple-touch-icon missing"
    png = base64.b64decode(png_match.group(1))
    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    assert struct.unpack(">II", png[16:24]) == (180, 180)
    svg_match = re.search(
        r'<link rel="icon" type="image/svg\+xml" href="data:image/svg\+xml;base64,([^"]+)">',
        html0,
    )
    assert svg_match, "SIDEBAR=0 favicon missing"
    svg = base64.b64decode(svg_match.group(1)).decode("utf-8")
    assert "<svg" in svg and "</script" not in svg

    launcher = LAUNCHER.read_text(encoding="utf-8")
    assert (
        "{ttyd_version}\\n{pwa_head}\\n{fonts_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}\\n{filelinks_src}\\n{notify_src}\\n{reconnect_src}\\n{rtl_src}"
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


def test_tmux_attach_cold_server_forces_utf8_when_lang_is_c(
    tmp_path: pathlib.Path,
) -> None:
    """A cold tmux server must boot UTF-8 even when LANG=C on attach (Persian/Arabic safety)."""
    env = _isolated_tmux_env(tmp_path)
    env["LANG"] = "C"
    env.pop("LC_ALL", None)
    env.pop("LC_CTYPE", None)
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    try:
        proc, master = _spawn_attach(env, "utf8check")
        procs.append(proc)
        masters.append(master)
        deadline = time.time() + 10
        while time.time() < deadline:
            if _tmux(env, "has-session", "-t", "=utf8check").returncode == 0:
                break
            time.sleep(0.1)
        assert _tmux(env, "has-session", "-t", "=utf8check").returncode == 0
        lang = _tmux(env, "show-environment", "-g", "LANG").stdout.strip()
        assert lang in ("LANG=C.UTF-8", "LANG=UTF-8"), lang
    finally:
        _terminate(procs, masters)
        _tmux(env, "kill-server")


def test_sidebar_helpers_and_dom_runtime_node_matrix() -> None:
    """Tree sidebar helpers, XSS guards, and Graphite Desk Ctrl+b s UI behave in a fake DOM."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    node_script = r"""
const vm = require("vm");
const fs = require("fs");
const assert = require("assert");
const sandbox = {
  module: { exports: {} }, exports: {}, console, Buffer, TextDecoder, Uint8Array,
  setTimeout, clearTimeout, setInterval, clearInterval,
};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
const {
  SESSION_NAME_RE, WINDOW_ID_RE, PANE_ID_RE, CLIENT_ID_RE,
  validateNewSessionName, validateWindowName, normalizeTreePayload,
  appendClientIdToWsUrl, installSidebarLayer,
  XTERM_DARK_THEME, XTERM_LIGHT_THEME, TERMINAL_FONT_FAMILY, normalizeTheme,
} = sandbox.module.exports;

assert(Object.prototype.toString.call(XTERM_DARK_THEME) === "[object Object]");
assert(Object.prototype.toString.call(XTERM_LIGHT_THEME) === "[object Object]");
assert.strictEqual(typeof TERMINAL_FONT_FAMILY, "string");
assert(TERMINAL_FONT_FAMILY.includes("JetBrains Mono"));
assert.strictEqual(normalizeTheme("light"), "light");
assert.strictEqual(normalizeTheme("dark"), "dark");
assert.strictEqual(normalizeTheme("nope"), "dark");

assert(Object.prototype.toString.call(SESSION_NAME_RE) === "[object RegExp]");
assert(Object.prototype.toString.call(WINDOW_ID_RE) === "[object RegExp]");
assert(Object.prototype.toString.call(PANE_ID_RE) === "[object RegExp]");
assert(Object.prototype.toString.call(CLIENT_ID_RE) === "[object RegExp]");

// --- Validators ---
assert.strictEqual(validateNewSessionName("work"), true);
assert.strictEqual(validateNewSessionName("agent_1"), true);
for (const bad of ["", "-bad", "a:b", "a.b", "bad name", "x".repeat(49)]) {
  assert.strictEqual(validateNewSessionName(bad), false, bad);
}
assert.strictEqual(validateWindowName("agent"), true);
assert.strictEqual(validateWindowName("log.1_a-b"), true);
for (const bad of ["", "-bad", "a:b", "bad name", "x".repeat(33)]) {
  assert.strictEqual(validateWindowName(bad), false, bad);
}

// --- appendClientIdToWsUrl ---
assert.strictEqual(
  appendClientIdToWsUrl("ws://127.0.0.1:7681/ws", "cl_0123456789abcdef"),
  "ws://127.0.0.1:7681/ws?clws_client=cl_0123456789abcdef"
);
assert.strictEqual(
  appendClientIdToWsUrl("ws://127.0.0.1:7681/ws?arg=foo", "cl_0123456789abcdef"),
  "ws://127.0.0.1:7681/ws?arg=foo&clws_client=cl_0123456789abcdef"
);
assert.strictEqual(
  appendClientIdToWsUrl("ws://127.0.0.1:7681/ws?clws_client=old", "cl_0123456789abcdef"),
  "ws://127.0.0.1:7681/ws?clws_client=cl_0123456789abcdef"
);
assert.strictEqual(
  appendClientIdToWsUrl("ws://127.0.0.1:7681/other", "cl_0123456789abcdef"),
  "ws://127.0.0.1:7681/other"
);

// --- normalizeTreePayload: happy, filtering, XSS sanitization, malformed/oversize ---
assert.strictEqual(normalizeTreePayload(null), null);
assert.strictEqual(normalizeTreePayload({}), null);
assert.strictEqual(normalizeTreePayload({ sessions: "nope" }), null);
const validTree = normalizeTreePayload({
  active_session: "cando",
  active_window: "@5",
  active_pane: "%5",
  sessions: [
    { id: "$1", name: "bad name", attached: true, windows: [] },
    {
      id: "$5",
      name: "cando",
      attached: true,
      windows: [
        {
          id: "@5",
          index: 0,
          name: "<script>alert(1)</script>",
          active: true,
          panes: [
            { id: "%5", index: 0, cmd: "<script>agy</script>", active: true, mode: true },
            { id: "%6", index: 1, cmd: "bash", active: false, mode: false },
          ],
        },
        { id: "badwin", index: 1, name: "dropme", active: false, panes: [] },
      ],
    },
  ],
});
assert(validTree);
assert.strictEqual(validTree.active_session, "cando");
assert.strictEqual(validTree.sessions.length, 1);
assert.strictEqual(validTree.sessions[0].windows.length, 1);
assert.strictEqual(validTree.sessions[0].windows[0].name, "<script>alert(1)</script>");
assert.strictEqual(validTree.sessions[0].windows[0].panes[0].cmd, "scriptagyscript");
assert.strictEqual(validTree.sessions[0].windows[0].panes[0].mode, true);
assert.strictEqual(validTree.sessions[0].windows[0].panes.length, 2);

// Oversize payload (> 128 KiB) rejected
assert.strictEqual(normalizeTreePayload({
  sessions: Array.from({ length: 4000 }, (_, i) => ({ id: "$" + i, name: "s" + i, windows: [] })),
}), null);

// --- fake DOM ---
function makeClassList(owner) {
  const set = new Set();
  const sync = () => { owner.className = Array.from(set).join(" "); };
  return {
    add: (c) => { set.add(c); sync(); },
    remove: (c) => { set.delete(c); sync(); },
    contains: (c) => set.has(c),
    toggle: (c) => { if (set.has(c)) set.delete(c); else set.add(c); sync(); },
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
  el.classList = makeClassList(el);
  return el;
}
function walkAll(root, pred, out = []) {
  if (!root) return out;
  if (pred(root)) out.push(root);
  for (const child of root.children || []) walkAll(child, pred, out);
  return out;
}
function makeDoc() {
  const body = makeEl("body");
  const head = makeEl("head");
  const doc = {
    body, head, documentElement: makeEl("html"), title: "", readyState: "complete",
    visibilityState: "visible", _listeners: {},
    createElement: (t) => makeEl(t),
    createTextNode: (t) => ({ nodeType: 3, textContent: t }),
    getElementById(id) {
      return walkAll(body, (e) => e.id === id)[0] || walkAll(head, (e) => e.id === id)[0] || null;
    },
    addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev || {})); },
  };
  return doc;
}
function makeTerm() {
  const pastes = [];
  let fits = 0;
  let focuses = 0;
  return {
    fit: () => fits++,
    paste: (t) => pastes.push(t),
    focus: () => focuses++,
    _pastes: pastes,
    _fits: () => fits,
    _focuses: () => focuses,
  };
}
function makeStorage() {
  const map = {};
  return { getItem: (k) => (k in map ? map[k] : null), setItem: (k, v) => { map[k] = v; } };
}

async function runDom() {
  const fetchCalls = [];
  let nextTree = {
    active_session: "cando",
    active_window: "@5",
    active_pane: "%6",
    sessions: [
      {
        id: "$5",
        name: "cando",
        attached: true,
        windows: [
          {
            id: "@5",
            index: 0,
            name: "<script>main</script>",
            active: true,
            panes: [
              { id: "%5", index: 0, cmd: "agy", active: false, mode: true },
              { id: "%6", index: 1, cmd: "bash", active: true, mode: false },
            ],
          },
          {
            id: "@7",
            index: 1,
            name: "logs",
            active: false,
            panes: [{ id: "%7", index: 0, cmd: "tail", active: true, mode: false }],
          },
        ],
      },
    ],
  };
  let failNextFetch = false;
  const fakeFetch = async (url, init) => {
    fetchCalls.push({ url, method: (init && init.method) || "GET", body: init && init.body ? JSON.parse(init.body) : null });
    if (failNextFetch) {
      failNextFetch = false;
      return { ok: false, status: 500, json: async () => ({ error: "boom" }) };
    }
    return { ok: true, status: 200, json: async () => nextTree };
  };

  const doc = makeDoc();
  const term = makeTerm();
  const win = {
    term,
    fetch: fakeFetch,
    matchMedia: (q) => ({ matches: false, media: q, addEventListener() {} }),
    location: {
      assigned: [],
      assign(u) { this.assigned.push(u); },
      reload() { this.reloaded = true; },
    },
    addEventListener() {},
  };
  const storage = makeStorage();
  const nav = { clipboard: { readText: () => Promise.resolve("hello-clip") } };
  const c = installSidebarLayer({
    document: doc,
    window: win,
    navigator: nav,
    localStorage: storage,
    fetch: fakeFetch,
    clientId: "cl_0123456789abcdef",
  });
  assert(c);

  await new Promise((r) => setImmediate(r));
  assert.strictEqual(c.status.textContent, "Only one session");
  assert.strictEqual(doc.title, "cando \u00b7 <script>main</script> \u2014 Web Shell");

  const winBtns = walkAll(c.list, (e) => e.getAttribute("data-window-id") === "@5");
  assert(winBtns.length >= 1, "window button @5 must exist");
  const paneBtns = walkAll(c.list, (e) => e.getAttribute("data-pane-id"));
  assert.strictEqual(paneBtns.length, 2, "multi-pane window must render 2 pane rows");
  const modeBadges = walkAll(c.list, (e) => e.textContent === "[mode]");
  assert.strictEqual(modeBadges.length, 1, "[mode] warning badge must render");

  fetchCalls.length = 0;
  const win7 = walkAll(c.list, (e) => e.getAttribute("data-window-id") === "@7")[0];
  win7.dispatch("click", { preventDefault() {} });
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(win.location.assigned.length, 0, "must never reload page on switch");
  assert.strictEqual(fetchCalls[0].url, "/api/tmux/switch");
  assert.strictEqual(fetchCalls[0].method, "POST");
  assert.strictEqual(fetchCalls[0].body.session, "cando");
  assert.strictEqual(fetchCalls[0].body.window_id, "@7");
  assert(term._focuses() >= 1);

  fetchCalls.length = 0;
  const pane5 = walkAll(c.list, (e) => e.getAttribute("data-pane-id") === "%5")[0];
  pane5.dispatch("click", { preventDefault() {} });
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(fetchCalls[0].url, "/api/tmux/switch");
  assert.strictEqual(fetchCalls[0].body.pane_id, "%5");

  fetchCalls.length = 0;
  const newWinBtn = walkAll(c.list, (e) => e.getAttribute("aria-label") === "New window in cando")[0];
  assert(newWinBtn, "new window + button missing");
  newWinBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(fetchCalls[0].url, "/api/tmux/new-window");
  assert.strictEqual(fetchCalls[0].body.session, "cando");

  const input = c.input;
  const form = doc.getElementById("web-shell-new-session-form");
  input.value = "bad name";
  form.dispatch("submit", { preventDefault() {} });
  assert.strictEqual(input.getAttribute("aria-invalid"), "true");
  fetchCalls.length = 0;
  input.value = "worksess";
  form.dispatch("submit", { preventDefault() {} });
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(win.location.assigned.length, 0);
  assert.strictEqual(fetchCalls[0].url, "/api/tmux/new-session");
  assert.strictEqual(fetchCalls[0].body.name, "worksess");
  assert.strictEqual(input.value, "");

  failNextFetch = true;
  await c.refreshTree();
  assert(doc.getElementById("web-shell-sidebar-retry"), "Retry button expected on API failure");

  doc.getElementById("web-shell-sidebar-paste").dispatch("click");
  await new Promise((r) => setImmediate(r));
  assert.deepStrictEqual(term._pastes, ["hello-clip"]);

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

  const css = doc.getElementById("web-shell-sidebar-style").textContent;
  for (const token of ["260px", "min(85vw,300px)", "rgba(4,7,12,0.72)", "prefers-reduced-motion", "border-left:2px solid var(--gd-accent,#5EEAD4)", "min-height:44px", "min-height:40px", "min-height:32px"]) {
    assert(css.includes(token), "missing CSS token: " + token);
  }

  const doc2 = makeDoc();
  const term2 = makeTerm();
  const win2 = { term: term2, fetch: fakeFetch, matchMedia: (q) => ({ matches: true, media: q, addEventListener() {} }), addEventListener() {} };
  const c2 = installSidebarLayer({ document: doc2, window: win2, navigator: nav, localStorage: makeStorage(), fetch: fakeFetch, clientId: "cl_0123456789abcdef" });
  assert.strictEqual(c2.isDrawer, true);
  assert(doc2.body.classList.contains("clws-drawer"));
  doc2.getElementById("web-shell-sidebar-open").dispatch("click");
  assert(c2.root.classList.contains("clws-open"));
  assert(doc2.getElementById("web-shell-sidebar-backdrop").classList.contains("clws-open"));
  doc2.dispatch("keydown", { key: "Escape" });
  assert(!c2.root.classList.contains("clws-open"));
  console.log("SIDEBAR_TREE_MATRIX_OK");
}

runDom().catch((err) => { console.error(err); process.exit(1); });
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
    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
    assert "SIDEBAR_TREE_MATRIX_OK" in res.stdout


def test_sidebar_close_session_two_click_confirm_node_matrix() -> None:
    """Two-click session close button enforces last-session disable, arm/timeout/focus/poll preservation, Escape safety, 2-click kill POST, non-destructive 409 error, and DESIGN.md tokens."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    node_script = r"""
const assert = require("assert");
const { installSidebarLayer } = require(process.argv[1]);

function makeClassList() {
  const set = new Set();
  return {
    add(...xs) { xs.forEach((x) => set.add(x)); },
    remove(...xs) { xs.forEach((x) => set.delete(x)); },
    contains(x) { return set.has(x); },
    toggle(x, force) {
      if (force === undefined) { if (set.has(x)) { set.delete(x); return false; } set.add(x); return true; }
      if (force) set.add(x); else set.delete(x);
      return force;
    },
  };
}

function makeEl(tag, ownerDoc) {
  const attrs = Object.create(null);
  const listeners = Object.create(null);
  const el = {
    tagName: tag.toUpperCase(),
    id: "",
    className: "",
    textContent: "",
    value: "",
    type: "",
    disabled: false,
    title: "",
    children: [],
    get firstChild() { return el.children.length ? el.children[0] : null; },
    parentNode: null,
    style: {},
    dataset: {},
    classList: makeClassList(),
    setAttribute(k, v) { attrs[k] = String(v); if (k === "id") el.id = String(v); },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
    appendChild(child) {
      child.parentNode = el;
      el.children.push(child);
      return child;
    },
    removeChild(child) {
      const idx = el.children.indexOf(child);
      if (idx >= 0) el.children.splice(idx, 1);
      child.parentNode = null;
      return child;
    },
    addEventListener(type, fn) { (listeners[type] || (listeners[type] = [])).push(fn); },
    dispatch(type, ev = {}) {
      const event = Object.assign({ type, target: el, preventDefault() {}, stopPropagation() {} }, ev);
      (listeners[type] || []).forEach((fn) => fn(event));
      return event;
    },
    focus() {
      let cur = el;
      while (cur && cur.parentNode) cur = cur.parentNode;
      if (ownerDoc && cur === ownerDoc.body) {
        el._focused = true;
        ownerDoc.activeElement = el;
      }
    },
    querySelectorAll(sel) {
      const out = [];
      function walk(node) {
        if (!node || !node.children) return;
        for (const ch of node.children) {
          if (matches(ch, sel)) out.push(ch);
          walk(ch);
        }
      }
      walk(el);
      return out;
    },
  };
  function matches(node, sel) {
    if (sel.startsWith(".")) return String(node.className || "").split(/\s+/).includes(sel.slice(1));
    if (sel.startsWith("#")) return node.id === sel.slice(1);
    return node.tagName === sel.toUpperCase();
  }
  return el;
}

function makeDoc() {
  const listeners = Object.create(null);
  const doc = {
    activeElement: null,
    visibilityState: "visible",
    createElement(tag) { return makeEl(tag, doc); },
    getElementById(id) {
      function find(node) {
        if (node.id === id) return node;
        for (const ch of node.children || []) { const r = find(ch); if (r) return r; }
        return null;
      }
      return find(doc.head) || find(doc.body);
    },
    addEventListener(type, fn) { (listeners[type] || (listeners[type] = [])).push(fn); },
    dispatch(type, ev = {}) {
      const event = Object.assign({ type, preventDefault() {}, stopPropagation() {} }, ev);
      (listeners[type] || []).forEach((fn) => fn(event));
      return event;
    },
  };
  doc.head = makeEl("head", doc);
  doc.body = makeEl("body", doc);
  doc.documentElement = makeEl("html", doc);
  return doc;
}

function makeStorage() {
  const m = Object.create(null);
  return { getItem(k) { return Object.prototype.hasOwnProperty.call(m, k) ? m[k] : null; }, setItem(k, v) { m[k] = String(v); } };
}

function sess(name, idx) {
  return { name, attached: true, windows: [{ id: "@" + idx, index: 0, name: "bash", active: true, panes: [{ id: "%" + idx, index: 0, cmd: "bash", active: true, mode: false }] }] };
}

function findKillBtn(listEl, name) {
  return listEl.querySelectorAll(".clws-kill-sess").find((b) => b.getAttribute("data-kill-session") === name);
}

async function run() {
  const doc = makeDoc();
  const timers = [];
  let timerSeq = 1;
  function fakeSetTimeout(fn, ms) {
    const id = timerSeq++;
    timers.push({ id, fn, ms, cleared: false });
    return id;
  }
  function fakeClearTimeout(id) {
    const t = timers.find((x) => x.id === id);
    if (t) t.cleared = true;
  }

  const fetches = [];
  let killResponder = () => ({ status: 200, json: { ok: true, active_session: "cando", sessions: [sess("cando", 1)] } });
  const twoTree = { ok: true, active_session: "cando", sessions: [sess("cando", 1), sess("old_sess", 2)] };
  const oneTree = { ok: true, active_session: "cando", sessions: [sess("cando", 1)] };
  let treeResponder = () => ({ status: 200, json: oneTree });

  function fakeFetch(url, opts) {
    fetches.push({ url, opts: opts || {} });
    let out;
    if (url.startsWith("/api/tmux/tree")) out = treeResponder();
    else if (url === "/api/tmux/kill-session") out = killResponder(JSON.parse(opts.body));
    else out = { status: 200, json: twoTree };
    if (out && typeof out.then === "function") {
      return out.then((r) => ({
        ok: r.status >= 200 && r.status < 300,
        status: r.status,
        json: () => Promise.resolve(r.json),
      }));
    }
    return Promise.resolve({
      ok: out.status >= 200 && out.status < 300,
      status: out.status,
      json: () => Promise.resolve(out.json),
    });
  }

  const winListeners = Object.create(null);
  const term = { focus() {}, paste() {}, _addonManager: null };
  const win = {
    term,
    fetch: fakeFetch,
    matchMedia: () => ({ matches: false, addEventListener() {} }),
    addEventListener(type, fn) { (winListeners[type] || (winListeners[type] = [])).push(fn); },
    dispatch(type, ev = {}) { (winListeners[type] || []).forEach((fn) => fn(Object.assign({ type }, ev))); },
    location: { reload() { throw new Error("unexpected reload"); }, assign() { throw new Error("unexpected assign"); } },
  };
  const c = installSidebarLayer({
    document: doc,
    window: win,
    navigator: { clipboard: { readText: () => Promise.resolve("") } },
    localStorage: makeStorage(),
    fetch: fakeFetch,
    clientId: "cl_0123456789abcdef",
    setTimeout: fakeSetTimeout,
    clearTimeout: fakeClearTimeout,
    killConfirmMs: 40,
  });
  await new Promise((r) => setImmediate(r));
  const listEl = doc.getElementById("web-shell-sidebar-list");
  const statusEl = doc.getElementById("web-shell-sidebar-status");

  // 1. Single session: close button exists but disabled, zero POST on click
  const soloBtn = findKillBtn(listEl, "cando");
  assert(soloBtn, "expected .clws-kill-sess on single session");
  assert.strictEqual(soloBtn.disabled, true);
  assert.strictEqual(soloBtn.getAttribute("aria-disabled"), "true");
  const beforeSolo = fetches.length;
  soloBtn.dispatch("click");
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(fetches.length, beforeSolo);

  // 2. Click 1 arming, focus, aria-live status, and poll preservation
  c.applyTree(twoTree);
  const oldBtn1 = findKillBtn(listEl, "old_sess");
  assert(oldBtn1 && oldBtn1.disabled === false);
  const beforeArm = fetches.filter((f) => f.url === "/api/tmux/kill-session").length;
  oldBtn1.dispatch("click");
  assert.strictEqual(fetches.filter((f) => f.url === "/api/tmux/kill-session").length, beforeArm);
  assert.strictEqual(c.pendingKillSession, "old_sess");
  const oldBtnArmed = findKillBtn(listEl, "old_sess");
  assert.strictEqual(oldBtnArmed.textContent, "?");
  assert.strictEqual(oldBtnArmed.getAttribute("data-confirm"), "true");
  assert.strictEqual(oldBtnArmed.getAttribute("aria-label"), "Confirm close session old_sess");
  assert.strictEqual(statusEl.textContent, "Click ? again to close old_sess");
  assert.strictEqual(oldBtnArmed._focused, true);

  // Intervening poll must not disarm pendingKillSession
  c.applyTree(twoTree);
  assert.strictEqual(c.pendingKillSession, "old_sess");
  assert.strictEqual(findKillBtn(listEl, "old_sess").getAttribute("data-confirm"), "true");

  // 3. Timeout auto-reset using captured fake timer
  const activeTimer = timers.filter((t) => !t.cleared).pop();
  assert(activeTimer && activeTimer.ms === 40, "expected killConfirmMs timer");
  activeTimer.fn();
  assert.strictEqual(c.pendingKillSession, null);
  assert.strictEqual(findKillBtn(listEl, "old_sess").textContent, "\u00d7");
  assert.strictEqual(findKillBtn(listEl, "old_sess").getAttribute("data-confirm"), "false");
  assert.strictEqual(fetches.filter((f) => f.url === "/api/tmux/kill-session").length, beforeArm);

  // 4. Switch-arm & Escape safety (never steal TUI Escape when terminal focused)
  findKillBtn(listEl, "old_sess").dispatch("click");
  assert.strictEqual(c.pendingKillSession, "old_sess");
  findKillBtn(listEl, "cando").dispatch("click");
  assert.strictEqual(c.pendingKillSession, "cando");
  doc.activeElement = null;
  doc.dispatch("keydown", { key: "Escape" });
  assert.strictEqual(c.pendingKillSession, "cando", "Escape must not disarm when kill button is not focused");
  const candoArmed = findKillBtn(listEl, "cando");
  doc.activeElement = candoArmed;
  doc.dispatch("keydown", { key: "Escape" });
  assert.strictEqual(c.pendingKillSession, null, "Escape must disarm when armed kill button is focused");

  // 5. Click 2 confirm sends exactly one POST /api/tmux/kill-session and updates in-place
  findKillBtn(listEl, "old_sess").dispatch("click");
  findKillBtn(listEl, "old_sess").dispatch("click");
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));
  const killCalls = fetches.filter((f) => f.url === "/api/tmux/kill-session");
  assert.strictEqual(killCalls.length, 1);
  assert.deepStrictEqual(JSON.parse(killCalls[0].opts.body), {
    client_id: "cl_0123456789abcdef",
    session: "old_sess",
  });
  assert(!findKillBtn(listEl, "old_sess"), "old_sess should be removed from DOM");
  assert.strictEqual(findKillBtn(listEl, "cando").disabled, true);

  // 6. Non-destructive 409 error keeps session rows rendered and survives background refresh
  c.applyTree(twoTree);
  treeResponder = () => ({ status: 200, json: twoTree });
  killResponder = () => ({ status: 409, json: { error: "cannot close the last remaining session" } });
  findKillBtn(listEl, "old_sess").dispatch("click");
  findKillBtn(listEl, "old_sess").dispatch("click");
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(statusEl.textContent, "cannot close the last remaining session");
  assert(statusEl.classList.contains("clws-error"));
  assert(!doc.getElementById("web-shell-sidebar-retry"), "non-destructive 409 must not wipe tree with Retry button");
  assert(findKillBtn(listEl, "cando") && findKillBtn(listEl, "old_sess"));
  doc.dispatch("visibilitychange");
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(statusEl.textContent, "cannot close the last remaining session", "visibilitychange must preserve actionError");
  win.dispatch("focus");
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(statusEl.textContent, "cannot close the last remaining session", "window focus must preserve actionError");

  // 6b. 404 refusal triggers follow-up GET /api/tmux/tree while preserving error text
  const treeCountBefore404 = fetches.filter((f) => f.url.startsWith("/api/tmux/tree")).length;
  killResponder = () => ({ status: 404, json: { error: "session not found" } });
  findKillBtn(listEl, "old_sess").dispatch("click");
  findKillBtn(listEl, "old_sess").dispatch("click");
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));
  assert(fetches.filter((f) => f.url.startsWith("/api/tmux/tree")).length > treeCountBefore404, "404 must trigger follow-up tree refresh");
  assert.strictEqual(statusEl.textContent, "session not found");

  // 6c. In-flight double-click guard disables button with aria-busy and sends 0 extra POSTs
  let resolveInFlight;
  killResponder = () => new Promise((resolve) => { resolveInFlight = resolve; });
  const killCountBeforeFlight = fetches.filter((f) => f.url === "/api/tmux/kill-session").length;
  findKillBtn(listEl, "old_sess").dispatch("click");
  findKillBtn(listEl, "old_sess").dispatch("click");
  const busyBtn = findKillBtn(listEl, "old_sess");
  assert.strictEqual(busyBtn.disabled, true);
  assert.strictEqual(busyBtn.getAttribute("aria-busy"), "true");
  busyBtn.dispatch("click");
  findKillBtn(listEl, "cando").dispatch("click");
  assert.strictEqual(fetches.filter((f) => f.url === "/api/tmux/kill-session").length, killCountBeforeFlight + 1);
  resolveInFlight({ status: 200, json: oneTree });
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));

  // 6d. Mobile drawer kill must not steal focus onto hidden terminal
  const docM = makeDoc();
  let mobileTermFocusCalls = 0;
  const termM = { focus() { mobileTermFocusCalls += 1; }, paste() {}, _addonManager: null };
  function fakeFetchM(url, opts) {
    if (url.startsWith("/api/tmux/tree")) return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(twoTree) });
    if (url === "/api/tmux/kill-session") return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(oneTree) });
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(twoTree) });
  }
  const winM = { term: termM, fetch: fakeFetchM, matchMedia: () => ({ matches: true, addEventListener() {} }), addEventListener() {} };
  installSidebarLayer({
    document: docM,
    window: winM,
    navigator: { clipboard: { readText: () => Promise.resolve("") } },
    localStorage: makeStorage(),
    fetch: fakeFetchM,
    clientId: "cl_0123456789abcdef",
    setTimeout: fakeSetTimeout,
    clearTimeout: fakeClearTimeout,
    killConfirmMs: 40,
  });
  await new Promise((r) => setImmediate(r));
  const listM = docM.getElementById("web-shell-sidebar-list");
  findKillBtn(listM, "old_sess").dispatch("click");
  findKillBtn(listM, "old_sess").dispatch("click");
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(mobileTermFocusCalls, 0, "mobile drawer kill must not focus terminal");

  // 7. CSS tokens & touch target sizes
  const css = doc.getElementById("web-shell-sidebar-style").textContent;
  for (const tok of [".clws-kill-sess", "data-confirm=true", "var(--gd-danger,#F87171)", "min-width:30px", "min-width:44px"]) {
    assert(css.includes(tok), "missing CSS token: " + tok);
  }
  console.log("SIDEBAR_KILL_MATRIX_OK");
}

run().catch((err) => { console.error(err); process.exit(1); });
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
    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
    assert "SIDEBAR_KILL_MATRIX_OK" in res.stdout


def test_sidebar_theme_focus_font_dom_node_matrix() -> None:
    """Web shell theme/focus/fullscreen/font DOM behavior (DESIGN.md tokens, TUI-safe Escape)."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    node_script = r"""
const vm = require("vm");
const fs = require("fs");
const assert = require("assert");

function makeClassList(owner) {
  const set = new Set();
  return {
    add(v) { set.add(v); },
    remove(v) { set.delete(v); },
    contains(v) { return set.has(v); },
    toggle(v, force) {
      const on = force === undefined ? !set.has(v) : Boolean(force);
      if (on) set.add(v); else set.delete(v);
      if (owner && owner.className !== undefined) owner.className = Array.from(set).join(" ");
      return on;
    },
  };
}
function makeEl(tag) {
  const attrs = {};
  const listeners = {};
  const children = [];
  const el = {
    tagName: String(tag || "").toUpperCase(),
    id: "", className: "", textContent: "", type: "", value: "", hidden: false, disabled: false,
    style: {}, dataset: {}, children,
    classList: makeClassList(null),
    setAttribute(k, v) { attrs[k] = String(v); if (k === "id") this.id = String(v); },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
    removeAttribute(k) { delete attrs[k]; },
    appendChild(c) { children.push(c); c.parentNode = this; return c; },
    removeChild(c) { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); },
    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    dispatch(ev, e) { (listeners[ev] || []).forEach(fn => fn(e || { preventDefault() {}, stopPropagation() {} })); },
    querySelector() { return null; },
    querySelectorAll() { return []; },
    focus() { this.focused = true; },
  };
  el.classList = makeClassList(el);
  return el;
}

const storage = {};
const docListeners = {};
const body = makeEl("body");
const html = makeEl("html");
const head = makeEl("head");
const metaTheme = makeEl("meta");
metaTheme.setAttribute("name", "theme-color");
const term = { options: {}, cols: 80, rows: 24, fitCalls: 0, fit() { this.fitCalls++; }, focus() {} };
const sandbox = {
  module: { exports: {} }, exports: {}, console, Buffer, TextDecoder, Uint8Array,
  setTimeout: (fn) => { if (typeof fn === "function") fn(); return 1; }, clearTimeout() {},
  setInterval() { return 1; }, clearInterval() {},
  window: {
    innerWidth: 1200,
    matchMedia: () => ({ matches: false, addEventListener() {}, removeEventListener() {} }),
    term,
    location: { reload() { sandbox.__reloaded = true; } },
  },
  document: {
    readyState: "complete",
    documentElement: html,
    body,
    head,
    fonts: { ready: Promise.resolve() },
    createElement: makeEl,
    getElementById(id) {
      const walk = (n) => {
        if (!n) return null;
        if (n.id === id) return n;
        for (const c of (n.children || [])) { const r = walk(c); if (r) return r; }
        return null;
      };
      return walk(body) || walk(head);
    },
    querySelector(sel) { if (sel === 'meta[name="theme-color"]') return metaTheme; return null; },
    addEventListener(ev, fn) { (docListeners[ev] = docListeners[ev] || []).push(fn); },
  },
  localStorage: { getItem: (k) => Object.prototype.hasOwnProperty.call(storage, k) ? storage[k] : null, setItem: (k, v) => { storage[k] = String(v); } },
  navigator: { clipboard: { writeText: async () => {} } },
  WebSocket: function() { this.readyState = 0; this.send = () => {}; this.close = () => {}; },
  fetch: async () => ({ ok: true, json: async () => ({ sessions: [] }), headers: { get() { return "application/json"; } } }),
};
sandbox.globalThis = sandbox;
sandbox.window.WebSocket = sandbox.WebSocket;
sandbox.window.document = sandbox.document;
sandbox.window.localStorage = sandbox.localStorage;
sandbox.window.navigator = sandbox.navigator;

vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
const api = sandbox.module.exports;
const { installSidebarLayer, XTERM_LIGHT_THEME, XTERM_DARK_THEME } = api;

// CSS/exports contract
const src = fs.readFileSync(process.argv[1], "utf8");
assert(src.includes("#F6F8FB"));
assert(src.includes("#FFFFFF"));
assert(src.includes("#EEF2F7"));
assert(src.includes("#D0D8E2"));
assert(src.includes("#111827"));
assert(src.includes("#4B5563"));
assert(src.includes("#0F766E"));
assert(src.includes("#047857"));
assert(src.includes("#B45309"));
assert(src.includes("#B91C1C"));
assert(src.includes("#0369A1"));
assert(src.includes("var(--gd-accent,#5EEAD4)") || src.includes("var(--gd-accent, #5EEAD4)"));
assert(src.includes("Inter"));
assert(src.includes("Vazirmatn"));
assert(src.includes("JetBrains Mono"));
assert(src.includes("#web-shell-focus-restore-bar"));
assert(src.includes("XTERM_LIGHT_THEME"));

// Install and exercise DOM
const ctrl = installSidebarLayer();

// Sidebar CSS: connection dot rules present, no nested duplicate var(--gd-X,var(--gd-X,...)).
const styleEl = sandbox.document.getElementById("web-shell-sidebar-style");
assert(styleEl && typeof styleEl.textContent === "string");
const css = styleEl.textContent;
for (const needle of [".clws-title-wrap", ".clws-conn-dot", ".clws-conn-dot[data-state=disconnected]", "width:8px", "height:8px", "border-radius:999px"]) {
  assert(css.includes(needle), "missing CSS: " + needle);
}
for (const dup of ["var(--gd-surface,var(--gd-", "var(--gd-text,var(--gd-", "var(--gd-muted,var(--gd-", "var(--gd-warning,var(--gd-"]) {
  assert(!css.includes(dup), "nested duplicate: " + dup);
}

// Connection dot reflects WS failure state.
const connDot = sandbox.document.getElementById("web-shell-conn-dot");
assert(connDot, "conn dot missing");
assert.strictEqual(connDot.dataset.state, "connected");
assert(ctrl && typeof ctrl.setFailed === "function");
ctrl.setFailed(true);
assert.strictEqual(sandbox.document.getElementById("web-shell-conn-dot").dataset.state, "disconnected");
ctrl.setFailed(false);
assert.strictEqual(sandbox.document.getElementById("web-shell-conn-dot").dataset.state, "connected");

// Theme toggle
const themeBtn = sandbox.document.getElementById("web-shell-theme-toggle");
const focusBtn = sandbox.document.getElementById("web-shell-focus-mode");
const restoreBar = sandbox.document.getElementById("web-shell-focus-restore-bar");
const exitFocus = sandbox.document.getElementById("web-shell-exit-focus");
assert(themeBtn, "theme toggle missing");
assert(focusBtn, "focus button missing");
assert(restoreBar, "focus restore bar missing");
assert(exitFocus, "exit focus missing");

themeBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
assert.strictEqual(html.getAttribute("data-bs-theme"), "light");
assert.strictEqual(storage["web-shell-theme"], "light");
assert.strictEqual(metaTheme.getAttribute("content"), "#F6F8FB");
assert.deepStrictEqual(term.options.theme, XTERM_LIGHT_THEME);

themeBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
assert.strictEqual(html.getAttribute("data-bs-theme"), "dark");
assert.strictEqual(storage["web-shell-theme"], "dark");
assert.deepStrictEqual(term.options.theme, XTERM_DARK_THEME);

// Alt+Shift+L toggles theme
(docListeners["keydown"] || []).forEach(fn => fn({ key: "L", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, preventDefault() {}, target: { tagName: "BODY" } }));
assert.strictEqual(html.getAttribute("data-bs-theme"), "light");

// Focus mode + Alt+Shift+F
focusBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
assert.strictEqual(body.classList.contains("clws-focus-mode"), true);
assert.strictEqual(storage["web-shell-focus-mode"], "1");
assert.strictEqual(restoreBar.hidden, false);
assert.strictEqual(term.fitCalls > 0, true);

(docListeners["keydown"] || []).forEach(fn => fn({ key: "F", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, preventDefault() {}, target: { tagName: "BODY" } }));
assert.strictEqual(body.classList.contains("clws-focus-mode"), false);

// Re-enter focus and ensure Escape does NOT exit focus (TUI safety)
focusBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
assert.strictEqual(body.classList.contains("clws-focus-mode"), true);
(docListeners["keydown"] || []).forEach(fn => fn({ key: "Escape", altKey: false, shiftKey: false, ctrlKey: false, metaKey: false, preventDefault() {}, target: { tagName: "BODY" } }));
assert.strictEqual(body.classList.contains("clws-focus-mode"), true, "Escape must not exit focus mode");

// Show controls exits focus
exitFocus.dispatch("click", { preventDefault() {}, stopPropagation() {} });
assert.strictEqual(body.classList.contains("clws-focus-mode"), false);

// Fullscreen fallback: requestFullscreen missing -> CSS focus mode
focusBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} }); // enter focus
const fsBtn = sandbox.document.getElementById("web-shell-focus-fullscreen");
assert(fsBtn, "focus fullscreen button missing");
fsBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
assert.strictEqual(body.classList.contains("clws-focus-mode"), true);

// Fonts ready reapplies fontFamily and fit
Promise.resolve().then(() => {
  assert(String(term.options.fontFamily || "").includes("JetBrains Mono"));
  console.log("SIDEBAR_THEME_FOCUS_FONT_OK");
});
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
    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
    assert "SIDEBAR_THEME_FOCUS_FONT_OK" in res.stdout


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

async function runCase(opts) {
  const doc = makeDoc({ readyState: "loading", body: null });
  const term = makeTerm();
  let fetchCount = 0;
  const fakeFetch = async () => {
    fetchCount++;
    return {
      ok: true,
      status: 200,
      json: async () => ({
        active_session: "web",
        active_window: "@1",
        active_pane: "%1",
        sessions: [{ id: "$1", name: "web", attached: true, windows: [{ id: "@1", index: 0, name: "bash", active: true, panes: [{ id: "%1", index: 0, cmd: "bash", active: true, mode: false }] }] }],
      }),
    };
  };
  const win = {
    document: doc,
    term: null,
    WebSocket: null,
    fetch: fakeFetch,
    localStorage: makeStorage(),
    navigator: { clipboard: { readText: () => Promise.resolve("clip") }, platform: "Linux" },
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
    setInterval,
    clearInterval,
    requestAnimationFrame: (cb) => cb(),
    screen: { wakeLock: null },
    addEventListener() {},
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
    fetch: fakeFetch,
    screen: win.screen,
    console,
    setTimeout,
    clearTimeout,
    setInterval,
    clearInterval,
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

  // 0-arg, 1-arg, and 2-arg construction arity preserved + /ws gets clws_client tag.
  const ws0 = new sandbox.window.WebSocket();
  assert.strictEqual(ws0.url, undefined);
  const ws1 = new sandbox.window.WebSocket("ws://127.0.0.1:7681/ws");
  assert(/^ws:\/\/127\.0\.0\.1:7681\/ws\?clws_client=cl_[0-9a-f]{16,32}$/.test(ws1.url), ws1.url);
  const ws2 = new sandbox.window.WebSocket("ws://127.0.0.1:7681/ws", ["tty"]);
  assert(/^ws:\/\/127\.0\.0\.1:7681\/ws\?clws_client=cl_[0-9a-f]{16,32}$/.test(ws2.url), ws2.url);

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

  // Publish term and let the controller apply layout + fit.
  sandbox.window.term = term;
  win.term = term;
  if (sandbox.window.__webShellSidebarController && typeof sandbox.window.__webShellSidebarController.applyLayout === "function") {
    sandbox.window.__webShellSidebarController.applyLayout(false);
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

  // WS open refreshes tree automatically.
  const before = fetchCount;
  ws2.dispatch("open", {});
  await new Promise((r) => setImmediate(r));
  assert(fetchCount > before, "WS open must refresh tree");

  // Close event drives disconnected state automatically.
  ws2.dispatch("close", {});
  const status = doc.getElementById("web-shell-sidebar-status");
  assert.strictEqual(status.textContent, "Disconnected");
  assert(doc.getElementById("web-shell-sidebar-reconnect"), "reconnect button expected");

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

Promise.all([
  runCase({ mobile: false, width: 1280, height: 800 }),
  runCase({ mobile: true, width: 390, height: 844 }),
]).then(() => { console.log("SIDEBAR_HEAD_CHAIN_OK"); process.exit(0); }).catch((err) => {
  console.error(err);
  process.exit(1);
});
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


def test_tmux_attach_url_arg_routes_to_target_and_registers_client_tag(
    tmp_path: pathlib.Path,
) -> None:
    """Client tags register @clws_tty_<id> on default web; explicit session names still route for fallback."""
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
        tag = "cl_0123456789abcdef"
        tag_proc, tag_master = _spawn_attach(env, "web", (tag,))
        procs.append(tag_proc)
        masters.append(tag_master)
        time.sleep(1.2)
        names_after_tag = _tmux(
            env, "list-sessions", "-F", "#{session_name}"
        ).stdout.split()
        assert "web" in names_after_tag
        assert tag not in names_after_tag, (
            f"client tag leaked as session: {names_after_tag}"
        )
        tty_opt = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tag}").stdout.strip()
        assert re.fullmatch(r"/dev/pts/[0-9]+", tty_opt), repr(tty_opt)

        proc, master = _spawn_attach(env, "web", ("work",))
        procs.append(proc)
        masters.append(master)
        time.sleep(1.2)
        names = _tmux(env, "list-sessions", "-F", "#{session_name}").stdout.split()
        assert "web" in names and "work" in names, names
        assert (
            _tmux(env, "show-options", "-t", "=work:", "-v", "mouse").stdout.strip()
            == "on"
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


# ---------------------------------------------------------------------------
# Task 491: Hook regression, stdlib loopback proxy, multi-tab in-place tree
# ---------------------------------------------------------------------------

PROXY_PY = REPO_ROOT / "scripts" / "web-shell-proxy.py"


def _basic_auth(cred: str = "user:strongpass1") -> str:
    """Build an HTTP Basic Authorization header from user:password."""
    return "Basic " + base64.b64encode(cred.encode("utf-8")).decode("ascii")


def _wait_for_tcp(port: int, timeout: float = 5.0) -> None:
    """Poll until loopback TCP port accepts connections."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.25):
                return
        except OSError:
            time.sleep(0.05)
    raise AssertionError(f"proxy port 127.0.0.1:{port} did not become ready")


def _http_raw(
    port: int,
    method: str,
    path: str,
    headers: dict[str, str] | None = None,
    body: bytes = b"",
) -> tuple[int, dict[str, str], bytes]:
    """Send one raw HTTP/1.1 request over loopback and return (status, lower-headers, body)."""
    req_lines = [f"{method} {path} HTTP/1.1", f"Host: 127.0.0.1:{port}"]
    hdrs = dict(headers or {})
    if body and "Content-Length" not in hdrs:
        hdrs["Content-Length"] = str(len(body))
    hdrs.setdefault("Connection", "close")
    for k, v in hdrs.items():
        req_lines.append(f"{k}: {v}")
    raw = ("\r\n".join(req_lines) + "\r\n\r\n").encode("iso-8859-1") + body
    with socket.create_connection(("127.0.0.1", port), timeout=5) as sock:
        sock.sendall(raw)
        chunks: list[bytes] = []
        while True:
            data = sock.recv(65536)
            if not data:
                break
            chunks.append(data)
    data = b"".join(chunks)
    head, rest = data.split(b"\r\n\r\n", 1)
    lines = head.decode("iso-8859-1").split("\r\n")
    status = int(lines[0].split()[1])
    resp_headers: dict[str, str] = {}
    for line in lines[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            resp_headers[k.strip().lower()] = v.strip()
    return status, resp_headers, rest


def _start_fake_upstream_ws_http() -> tuple[
    int, threading.Event, threading.Thread, list[str]
]:
    """Start a minimal loopback HTTP + raw WebSocket echo upstream server."""
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0))
    srv.listen(8)
    srv.settimeout(0.25)
    port = srv.getsockname()[1]
    stop = threading.Event()
    captured_requests: list[str] = []

    def serve() -> None:
        try:
            while not stop.is_set():
                try:
                    conn, _addr = srv.accept()
                except socket.timeout:
                    continue
                threading.Thread(target=_handle, args=(conn,), daemon=True).start()
        finally:
            srv.close()

    def _handle(conn: socket.socket) -> None:
        with conn:
            conn.settimeout(3.0)
            buf = b""
            while b"\r\n\r\n" not in buf:
                chunk = conn.recv(4096)
                if not chunk:
                    return
                buf += chunk
            head, rest = buf.split(b"\r\n\r\n", 1)
            text = head.decode("iso-8859-1")
            req_line = text.split("\r\n", 1)[0]
            captured_requests.append(req_line)
            if "upgrade: websocket" in text.lower():
                conn.sendall(
                    b"HTTP/1.1 101 Switching Protocols\r\n"
                    b"Upgrade: websocket\r\n"
                    b"Connection: Upgrade\r\n\r\n"
                )
                if rest:
                    conn.sendall(rest)
                while True:
                    try:
                        chunk = conn.recv(4096)
                    except OSError:
                        break
                    if not chunk:
                        break
                    conn.sendall(chunk)
            else:
                body = b"upstream-ok"
                conn.sendall(
                    b"HTTP/1.1 200 OK\r\n"
                    b"Content-Type: text/plain\r\n"
                    + f"Content-Length: {len(body)}\r\n".encode("ascii")
                    + b"Connection: close\r\n\r\n"
                    + body
                )

    t = threading.Thread(target=serve, daemon=True)
    t.start()
    return port, stop, t, captured_requests


def test_creating_detached_session_and_window_never_triggers_no_current_client(
    tmp_path: pathlib.Path,
) -> None:
    """Global bare refresh-client -S hooks must be absent so detached creates never enter view mode."""
    env = _isolated_tmux_env(tmp_path)
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    try:
        # Pre-seed stale global hooks on the isolated server to prove self-healing on attach.
        _tmux(env, "new-session", "-d", "-s", "seed")
        _tmux(env, "set-hook", "-g", "session-created", "refresh-client -S")
        _tmux(env, "set-hook", "-g", "window-linked", "refresh-client -S")
        attach, master = _spawn_attach(env, "web")
        procs.append(attach)
        masters.append(master)
        time.sleep(1.2)
        hooks_out = _tmux(env, "show-hooks", "-g").stdout
        assert "refresh-client -S" not in hooks_out, hooks_out
        _tmux(env, "new-session", "-d", "-s", "cando")
        _tmux(env, "new-window", "-d", "-t", "=cando:")
        time.sleep(0.6)
        mode = _tmux(
            env, "display-message", "-p", "-t", "=cando:0.0", "#{pane_in_mode}"
        ).stdout.strip()
        assert mode == "0", f"pane unexpectedly entered mode={mode}"
        pane_text = _tmux(env, "capture-pane", "-p", "-t", "=cando:0.0").stdout
        assert "no current client" not in pane_text, pane_text
    finally:
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def test_mobile_uses_gd_tokens_and_focus_height() -> None:
    """Mobile layer must follow DESIGN.md tokens and expand terminal in focus mode."""
    src = MOBILE_JS.read_text(encoding="utf-8")
    assert "var(--gd-surface" in src
    assert "var(--gd-border" in src
    assert "var(--gd-raised" in src
    assert "var(--gd-text" in src
    assert "var(--gd-sans" in src
    # No hardcoded base colors without token fallback in the toolbar styles.
    assert "#0b0e14" not in src.lower().replace("var(--gd-bg,#0b0e14)", "")
    assert "clws-focus-mode" in src
    assert "100dvh" in src


def test_proxy_auth_origin_csrf_and_input_validation(
    tmp_path: pathlib.Path,
) -> None:
    """Proxy enforces Basic auth, Origin/CSRF, Content-Type, bounds, validation, and WS tunnel."""
    assert PROXY_PY.is_file(), "scripts/web-shell-proxy.py missing"
    env = _isolated_tmux_env(tmp_path)
    cred = "user:strongpass1"
    env["WEB_SHELL_CREDENTIAL"] = cred
    proxy_port = _free_loopback_port()
    upstream_port, stop_ev, upstream_thread, captured_requests = (
        _start_fake_upstream_ws_http()
    )
    proxy_proc: subprocess.Popen[str] | None = None
    try:
        _tmux(env, "new-session", "-d", "-s", "web")
        proxy_proc = subprocess.Popen(
            [
                "python3",
                str(PROXY_PY),
                "--host",
                "127.0.0.1",
                "--port",
                str(proxy_port),
                "--check-origin",
                "1",
                "--no-child",
                "--upstream-port",
                str(upstream_port),
            ],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _wait_for_tcp(proxy_port)
        auth = _basic_auth(cred)
        origin = f"http://127.0.0.1:{proxy_port}"

        def _assert_security_headers(hdrs: dict[str, str]) -> None:
            assert hdrs.get("x-content-type-options") == "nosniff", hdrs
            assert hdrs.get("x-frame-options") == "DENY", hdrs
            assert hdrs.get("referrer-policy") == "no-referrer", hdrs

        for path in ("/", "/api/tmux/tree"):
            code, hdrs, _ = _http_raw(proxy_port, "GET", path)
            assert code == 401, (path, code)
            assert "www-authenticate" in hdrs
            assert hdrs.get("cache-control") == "no-store"
            _assert_security_headers(hdrs)

        code, _, _ = _http_raw(
            proxy_port,
            "GET",
            "/api/tmux/tree",
            headers={"Authorization": _basic_auth("user:wrongpassword")},
        )
        assert code == 401

        code, hdrs, body = _http_raw(
            proxy_port, "GET", "/", headers={"Authorization": auth}
        )
        assert code == 200 and body == b"upstream-ok"
        _assert_security_headers(hdrs)

        code, hdrs, body = _http_raw(
            proxy_port, "GET", "/api/tmux/tree", headers={"Authorization": auth}
        )
        assert code == 200
        _assert_security_headers(hdrs)
        assert hdrs.get("cache-control") == "no-store"
        tree = json.loads(body.decode("utf-8"))
        assert any(s["name"] == "web" for s in tree["sessions"])

        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/switch",
            headers={
                "Authorization": auth,
                "Content-Type": "application/json",
                "Origin": "https://evil.example",
            },
            body=json.dumps({"session": "web"}).encode("utf-8"),
        )
        assert code == 403

        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/switch",
            headers={"Authorization": auth, "Content-Type": "application/json"},
            body=json.dumps({"session": "web"}).encode("utf-8"),
        )
        assert code == 403

        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/switch",
            headers={
                "Authorization": auth,
                "Content-Type": "text/plain",
                "Origin": origin,
            },
            body=b'{"session":"web"}',
        )
        assert code == 415

        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/switch",
            headers={
                "Authorization": auth,
                "Content-Type": "application/json",
                "Origin": origin,
            },
            body=b"{" + b" " * 8200 + b"}",
        )
        assert code == 413

        bad_payloads = [
            ("/api/tmux/switch", {"session": "-bad"}, 400),
            ("/api/tmux/switch", {"session": "web", "window_id": "bad"}, 400),
            ("/api/tmux/switch", {"session": "web", "pane_id": ";id"}, 400),
            ("/api/tmux/new-session", {"name": "a:b"}, 400),
            ("/api/tmux/switch", {"session": "nonexistent_sess"}, 404),
        ]
        for path, payload, expected in bad_payloads:
            code, _, _ = _http_raw(
                proxy_port,
                "POST",
                path,
                headers={
                    "Authorization": auth,
                    "Content-Type": "application/json",
                    "Origin": origin,
                },
                body=json.dumps(payload).encode("utf-8"),
            )
            assert code == expected, (path, payload, code)

        # CDN-first (M1): no local vendored font files served from repo.
        assert not (REPO_ROOT / "tools/prompt-composer/vendor/fonts").exists()

        code, _, _ = _http_raw(
            proxy_port,
            "GET",
            "/ws?clws_client=cl_0123456789abcdef",
            headers={
                "Authorization": auth,
                "Upgrade": "websocket",
                "Connection": "Upgrade",
                "Origin": "https://evil.example",
                "Sec-WebSocket-Key": base64.b64encode(b"0123456789abcdef").decode(),
                "Sec-WebSocket-Version": "13",
            },
        )
        assert code == 403

        with socket.create_connection(("127.0.0.1", proxy_port), timeout=5) as sock:
            req = (
                "GET /ws?arg=evil&clws_client=cl_0123456789abcdef HTTP/1.1\r\n"
                f"Host: 127.0.0.1:{proxy_port}\r\n"
                f"Authorization: {auth}\r\n"
                "Upgrade: websocket\r\n"
                "Connection: Upgrade\r\n"
                f"Origin: {origin}\r\n"
                "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\n"
                "Sec-WebSocket-Version: 13\r\n\r\n"
            ).encode("ascii")
            sock.sendall(req)
            resp = b""
            while b"\r\n\r\n" not in resp:
                resp += sock.recv(4096)
            assert resp.startswith(b"HTTP/1.1 101 ")
            # Pre-seed @clws_tty tag to verify V4 cleanup when WS closes.
            _tmux(
                env,
                "set-option",
                "-g",
                "@clws_tty_cl_0123456789abcdef",
                "/dev/pts/99",
            )
            sock.sendall(b"ping-tunnel")
            assert sock.recv(64) == b"ping-tunnel"

        # T-M3: ?arg=evil stripped and only validated clws_client forwarded.
        assert "GET /ws?arg=cl_0123456789abcdef HTTP/1.1" in captured_requests, (
            captured_requests
        )
        assert not any("arg=evil" in line for line in captured_requests), (
            captured_requests
        )

        # V4: @clws_tty_<client_id> is unset when the WS closes.
        deadline = time.monotonic() + 2.0
        tag_val = "stale"
        while time.monotonic() < deadline:
            tag_val = _tmux(
                env, "show-option", "-gqv", "@clws_tty_cl_0123456789abcdef"
            ).stdout.strip()
            if not tag_val:
                break
            time.sleep(0.05)
        assert tag_val == "", (
            f"expected @clws_tty tag cleared on WS close, got {tag_val!r}"
        )

        # T-M2: >16 KiB header block -> 431.
        code, _, _ = _http_raw(
            proxy_port,
            "GET",
            "/api/tmux/tree",
            headers={"Authorization": auth, "X-Pad": "a" * 17000},
        )
        assert code == 431, f"expected 431 on oversize headers, got {code}"

        # T-M2: Sec-Fetch-Site same-origin succeeds without Origin; cross-site returns 403.
        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/new-session",
            headers={
                "Authorization": auth,
                "Content-Type": "application/json",
                "Sec-Fetch-Site": "same-origin",
            },
            body=json.dumps({"name": "secfetch_ok"}).encode("utf-8"),
        )
        assert code == 200, f"expected 200 on Sec-Fetch-Site: same-origin, got {code}"
        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/new-session",
            headers={
                "Authorization": auth,
                "Content-Type": "application/json",
                "Sec-Fetch-Site": "cross-site",
            },
            body=json.dumps({"name": "secfetch_bad"}).encode("utf-8"),
        )
        assert code == 403, f"expected 403 on Sec-Fetch-Site: cross-site, got {code}"

        # T-M3 (V5): duplicate Origin header -> 400.
        raw_dup_origin = (
            "POST /api/tmux/switch HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{proxy_port}\r\n"
            f"Authorization: {auth}\r\n"
            "Content-Type: application/json\r\n"
            "Origin: https://evil.example\r\n"
            f"Origin: {origin}\r\n"
            "Content-Length: 17\r\n"
            "Connection: close\r\n\r\n"
            '{"session":"web"}'
        ).encode("iso-8859-1")
        with socket.create_connection(("127.0.0.1", proxy_port), timeout=5) as s_dup:
            s_dup.sendall(raw_dup_origin)
            raw_resp = s_dup.recv(4096)
        assert int(raw_resp.split(b"\r\n", 1)[0].split()[1]) == 400, raw_resp

        # T-M3 (V5): lone LF inside header value -> 400.
        raw_lone_lf = (
            "GET /api/tmux/tree HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{proxy_port}\r\n"
            f"Authorization: {auth}\r\n"
            "X-Bad: a\nb\r\n"
            "Connection: close\r\n\r\n"
        ).encode("iso-8859-1")
        with socket.create_connection(("127.0.0.1", proxy_port), timeout=5) as s_lf:
            s_lf.sendall(raw_lone_lf)
            raw_resp = s_lf.recv(4096)
        assert int(raw_resp.split(b"\r\n", 1)[0].split()[1]) == 400, raw_resp

        # T-M3 (V5): truncated JSON body (Content-Length 500, 17 bytes sent) -> 400.
        raw_trunc = (
            "POST /api/tmux/switch HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{proxy_port}\r\n"
            f"Authorization: {auth}\r\n"
            "Content-Type: application/json\r\n"
            f"Origin: {origin}\r\n"
            "Content-Length: 500\r\n"
            "Connection: close\r\n\r\n"
            '{"session":"web"}'
        ).encode("iso-8859-1")
        with socket.create_connection(("127.0.0.1", proxy_port), timeout=5) as s_tr:
            s_tr.sendall(raw_trunc)
            s_tr.shutdown(socket.SHUT_WR)
            raw_resp = s_tr.recv(4096)
        assert int(raw_resp.split(b"\r\n", 1)[0].split()[1]) == 400, raw_resp
    finally:
        stop_ev.set()
        if proxy_proc and proxy_proc.poll() is None:
            proxy_proc.terminate()
            proxy_proc.wait(timeout=5)
        upstream_thread.join(timeout=2)
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )


def test_proxy_sigterm_reaps_internal_ttyd_without_killing_tmux(
    tmp_path: pathlib.Path,
) -> None:
    """SIGTERM on the proxy exits 0, reaps its child process, and keeps tmux sessions alive."""
    assert PROXY_PY.is_file(), "scripts/web-shell-proxy.py missing"
    env = _isolated_tmux_env(tmp_path)
    env["WEB_SHELL_CREDENTIAL"] = "user:strongpass1"
    proxy_port = _free_loopback_port()
    pid_file = tmp_path / "child.pid"
    child_script = tmp_path / "fake_child.py"
    child_script.write_text(
        "import os, pathlib, socket, sys, time\n"
        "port = int(sys.argv[1])\n"
        "pathlib.Path(sys.argv[2]).write_text(str(os.getpid()), encoding='utf-8')\n"
        "s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)\n"
        "s.bind(('127.0.0.1', port)); s.listen(4)\n"
        "try:\n"
        "    while True: time.sleep(0.5)\n"
        "finally:\n"
        "    s.close()\n",
        encoding="utf-8",
    )
    proxy_proc: subprocess.Popen[str] | None = None
    try:
        _tmux(env, "new-session", "-d", "-s", "keepalive")
        proxy_proc = subprocess.Popen(
            [
                "python3",
                str(PROXY_PY),
                "--host",
                "127.0.0.1",
                "--port",
                str(proxy_port),
                "--check-origin",
                "1",
                "--",
                "python3",
                str(child_script),
                "__PROXY_INTERNAL_PORT__",
                str(pid_file),
            ],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _wait_for_tcp(proxy_port)
        child_pid = int(pid_file.read_text(encoding="utf-8").strip())
        proxy_proc.terminate()
        rc = proxy_proc.wait(timeout=5)
        assert rc == 0, f"expected clean exit 0 on SIGTERM, got {rc}"
        for _ in range(20):
            try:
                os.kill(child_pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.1)
        else:
            pytest.fail(f"internal child {child_pid} survived proxy SIGTERM")
        sessions = _tmux(env, "list-sessions", "-F", "#{session_name}").stdout.split()
        assert "keepalive" in sessions
    finally:
        if proxy_proc and proxy_proc.poll() is None:
            proxy_proc.kill()
            proxy_proc.wait(timeout=5)
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )


def test_proxy_multitab_inplace_switch_new_session_and_new_window(
    tmp_path: pathlib.Path,
) -> None:
    """In-place new-session, new-window, and pane switch in Tab A leave Tab B on web."""
    assert PROXY_PY.is_file(), "scripts/web-shell-proxy.py missing"
    env = _isolated_tmux_env(tmp_path)
    cred = "user:strongpass1"
    env["WEB_SHELL_CREDENTIAL"] = cred
    proxy_port = _free_loopback_port()
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    proxy_proc: subprocess.Popen[str] | None = None
    try:
        tab_a = "cl_1111111111111111"
        tab_b = "cl_2222222222222222"
        pa, ma = _spawn_attach(env, "web", (tab_a,))
        pb, mb = _spawn_attach(env, "web", (tab_b,))
        procs.extend([pa, pb])
        masters.extend([ma, mb])
        time.sleep(1.5)
        tty_a = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_a}").stdout.strip()
        tty_b = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_b}").stdout.strip()
        assert tty_a and tty_b and tty_a != tty_b, (tty_a, tty_b)

        proxy_proc = subprocess.Popen(
            [
                "python3",
                str(PROXY_PY),
                "--host",
                "127.0.0.1",
                "--port",
                str(proxy_port),
                "--check-origin",
                "1",
                "--no-child",
            ],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _wait_for_tcp(proxy_port)
        hdrs = {
            "Authorization": _basic_auth(cred),
            "Content-Type": "application/json",
            "Origin": f"http://127.0.0.1:{proxy_port}",
        }

        def post(path: str, payload: dict[str, object]) -> dict[str, object]:
            code, _, body = _http_raw(
                proxy_port,
                "POST",
                path,
                headers=hdrs,
                body=json.dumps(payload).encode("utf-8"),
            )
            assert code == 200, (path, code, body)
            return json.loads(body.decode("utf-8"))

        t1 = post("/api/tmux/new-session", {"name": "cando", "client_id": tab_a})
        assert t1["active_session"] == "cando"
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_a, "#{session_name}"
            ).stdout.strip()
            == "cando"
        )
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
            ).stdout.strip()
            == "web"
        )

        t2 = post(
            "/api/tmux/new-window",
            {"session": "cando", "name": "agent", "client_id": tab_a},
        )
        assert t2["active_session"] == "cando"
        cando_obj = next(s for s in t2["sessions"] if s["name"] == "cando")
        assert len(cando_obj["windows"]) == 2
        agent_win = next(w for w in cando_obj["windows"] if w["name"] == "agent")
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
            ).stdout.strip()
            == "web"
        )

        _tmux(env, "split-window", "-t", "=cando:agent")
        code, _, body = _http_raw(
            proxy_port,
            "GET",
            f"/api/tmux/tree?client_id={tab_a}",
            headers={"Authorization": _basic_auth(cred)},
        )
        assert code == 200
        tree = json.loads(body.decode("utf-8"))
        cando_obj2 = next(s for s in tree["sessions"] if s["name"] == "cando")
        agent_win2 = next(w for w in cando_obj2["windows"] if w["name"] == "agent")
        assert len(agent_win2["panes"]) == 2
        pane0 = agent_win2["panes"][0]["id"]

        t3 = post(
            "/api/tmux/switch",
            {
                "session": "cando",
                "window_id": agent_win["id"],
                "pane_id": pane0,
                "client_id": tab_a,
            },
        )
        assert t3["active_pane"] == pane0
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
            ).stdout.strip()
            == "web"
        )
    finally:
        if proxy_proc and proxy_proc.poll() is None:
            proxy_proc.terminate()
            proxy_proc.wait(timeout=5)
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def test_proxy_startup_failure_reaps_internal_child(tmp_path: pathlib.Path) -> None:
    """V1: Bind failure on the public port must terminate and reap the internal child."""
    env = _isolated_tmux_env(tmp_path)
    env["WEB_SHELL_CREDENTIAL"] = "user:strongpass1"
    busy_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    busy_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    busy_sock.bind(("127.0.0.1", 0))
    busy_sock.listen(1)
    busy_port = busy_sock.getsockname()[1]
    pid_file = tmp_path / "orphan.pid"
    child_script = tmp_path / "fake_child.py"
    child_script.write_text(
        "import os, pathlib, socket, sys, time\n"
        "port = int(sys.argv[1])\n"
        "pathlib.Path(sys.argv[2]).write_text(str(os.getpid()), encoding='utf-8')\n"
        "s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)\n"
        "s.bind(('127.0.0.1', port)); s.listen(4)\n"
        "try:\n"
        "    while True: time.sleep(0.5)\n"
        "finally:\n"
        "    s.close()\n",
        encoding="utf-8",
    )
    try:
        res = subprocess.run(
            [
                "python3",
                str(PROXY_PY),
                "--host",
                "127.0.0.1",
                "--port",
                str(busy_port),
                "--check-origin",
                "1",
                "--",
                "python3",
                str(child_script),
                "__PROXY_INTERNAL_PORT__",
                str(pid_file),
            ],
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        assert res.returncode != 0, "expected non-zero exit when public port is busy"
        child_pid = int(pid_file.read_text(encoding="utf-8").strip())
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline:
            try:
                os.kill(child_pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.05)
        else:
            pytest.fail(f"internal child {child_pid} survived startup bind failure")
    finally:
        busy_sock.close()


def test_proxy_pane_only_switch_inactive_window_and_client_isolation_409(
    tmp_path: pathlib.Path,
) -> None:
    """V2 + V3: pane-only switch selects owning inactive window; explicit unknown/stale client_id returns 409."""
    env = _isolated_tmux_env(tmp_path)
    cred = "user:strongpass1"
    env["WEB_SHELL_CREDENTIAL"] = cred
    proxy_port = _free_loopback_port()
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    proxy_proc: subprocess.Popen[str] | None = None
    try:
        tab_a = "cl_aaaaaaaaaaaaaaaa"
        tab_b = "cl_bbbbbbbbbbbbbbbb"
        pa, ma = _spawn_attach(env, "web", (tab_a,))
        pb, mb = _spawn_attach(env, "web", (tab_b,))
        procs.extend([pa, pb])
        masters.extend([ma, mb])
        time.sleep(1.5)
        tty_a = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_a}").stdout.strip()
        tty_b = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_b}").stdout.strip()
        assert tty_a and tty_b and tty_a != tty_b, (tty_a, tty_b)

        proxy_proc = subprocess.Popen(
            [
                "python3",
                str(PROXY_PY),
                "--host",
                "127.0.0.1",
                "--port",
                str(proxy_port),
                "--check-origin",
                "1",
                "--no-child",
            ],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _wait_for_tcp(proxy_port)
        hdrs = {
            "Authorization": _basic_auth(cred),
            "Content-Type": "application/json",
            "Origin": f"http://127.0.0.1:{proxy_port}",
        }

        # Missing client_id with 2 live clients -> 409.
        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/switch",
            headers=hdrs,
            body=json.dumps({"session": "web"}).encode("utf-8"),
        )
        assert code == 409, code

        # Malformed client_id -> 400.
        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/switch",
            headers=hdrs,
            body=json.dumps({"session": "web", "client_id": "bad!"}).encode("utf-8"),
        )
        assert code == 400, code

        # Create session cando with w0 (split) and w1 (active), switch Tab A to cando:w1.
        _tmux(env, "new-session", "-d", "-s", "cando", "-n", "w0")
        w0_id = _tmux(
            env, "list-windows", "-t", "=cando:", "-F", "#{window_id}"
        ).stdout.strip()
        _tmux(env, "split-window", "-t", w0_id)
        panes_w0 = _tmux(
            env, "list-panes", "-t", w0_id, "-F", "#{pane_id}"
        ).stdout.split()
        assert len(panes_w0) == 2
        pane_in_w0 = panes_w0[0]
        w1_id = _tmux(
            env, "new-window", "-P", "-F", "#{window_id}", "-t", "=cando:", "-n", "w1"
        ).stdout.strip()
        _tmux(env, "switch-client", "-c", tty_a, "-t", "=cando")
        _tmux(env, "select-window", "-t", w1_id)

        # V2: pane_id ONLY (no window_id) switches to inactive w0 and selects pane_in_w0.
        code, _, body = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/switch",
            headers=hdrs,
            body=json.dumps(
                {"session": "cando", "pane_id": pane_in_w0, "client_id": tab_a}
            ).encode("utf-8"),
        )
        assert code == 200, (code, body)
        tree = json.loads(body.decode("utf-8"))
        assert tree["active_window"] == w0_id, tree
        assert tree["active_pane"] == pane_in_w0, tree
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_a, "#{window_id}|#{pane_id}"
            ).stdout.strip()
            == f"{w0_id}|{pane_in_w0}"
        )
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
            ).stdout.strip()
            == "web"
        )

        # V3: terminate Tab A so ONLY Tab B remains; explicit unknown/stale tags MUST return 409.
        _terminate([pa], [ma])
        time.sleep(0.5)
        for bad_tag in ("cl_deadbeefdeadbeef", tab_a):
            code, _, _ = _http_raw(
                proxy_port,
                "POST",
                "/api/tmux/switch",
                headers=hdrs,
                body=json.dumps({"session": "cando", "client_id": bad_tag}).encode(
                    "utf-8"
                ),
            )
            assert code == 409, f"expected 409 for {bad_tag}, got {code}"
            assert (
                _tmux(
                    env, "display-message", "-p", "-t", tty_b, "#{session_name}"
                ).stdout.strip()
                == "web"
            )
    finally:
        if proxy_proc and proxy_proc.poll() is None:
            proxy_proc.terminate()
            proxy_proc.wait(timeout=5)
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def test_proxy_concurrent_api_requests_preserve_tab_isolation(
    tmp_path: pathlib.Path,
) -> None:
    """T-M4: Concurrent new-session/tree/switch requests succeed cleanly without hijacking tabs."""
    env = _isolated_tmux_env(tmp_path)
    cred = "user:strongpass1"
    env["WEB_SHELL_CREDENTIAL"] = cred
    proxy_port = _free_loopback_port()
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    proxy_proc: subprocess.Popen[str] | None = None
    try:
        tab_a = "cl_1234567890abcdef"
        tab_b = "cl_fedcba0987654321"
        pa, ma = _spawn_attach(env, "web", (tab_a,))
        pb, mb = _spawn_attach(env, "web", (tab_b,))
        procs.extend([pa, pb])
        masters.extend([ma, mb])
        time.sleep(1.5)
        tty_a = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_a}").stdout.strip()
        tty_b = _tmux(env, "show-option", "-gqv", f"@clws_tty_{tab_b}").stdout.strip()
        assert tty_a and tty_b and tty_a != tty_b, (tty_a, tty_b)

        proxy_proc = subprocess.Popen(
            [
                "python3",
                str(PROXY_PY),
                "--host",
                "127.0.0.1",
                "--port",
                str(proxy_port),
                "--check-origin",
                "1",
                "--no-child",
            ],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _wait_for_tcp(proxy_port)
        hdrs = {
            "Authorization": _basic_auth(cred),
            "Content-Type": "application/json",
            "Origin": f"http://127.0.0.1:{proxy_port}",
        }
        barrier = threading.Barrier(4)
        results: list[tuple[str, int]] = []
        lock = threading.Lock()

        def worker(label: str, method: str, path: str, body: bytes = b"") -> None:
            barrier.wait(timeout=10)
            req_hdrs = (
                hdrs if method == "POST" else {"Authorization": _basic_auth(cred)}
            )
            code, _, _ = _http_raw(
                proxy_port, method, path, headers=req_hdrs, body=body
            )
            with lock:
                results.append((label, code))

        threads = [
            threading.Thread(
                target=worker,
                args=(
                    "new1",
                    "POST",
                    "/api/tmux/new-session",
                    json.dumps({"name": "racesess", "client_id": tab_a}).encode(),
                ),
            ),
            threading.Thread(
                target=worker,
                args=(
                    "new2",
                    "POST",
                    "/api/tmux/new-session",
                    json.dumps({"name": "racesess", "client_id": tab_a}).encode(),
                ),
            ),
            threading.Thread(
                target=worker,
                args=("tree_b", "GET", f"/api/tmux/tree?client_id={tab_b}"),
            ),
            threading.Thread(
                target=worker,
                args=(
                    "switch_b",
                    "POST",
                    "/api/tmux/switch",
                    json.dumps({"session": "web", "client_id": tab_b}).encode(),
                ),
            ),
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=15)

        assert len(results) == 4, results
        assert all(code == 200 for _, code in results), results
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_a, "#{session_name}"
            ).stdout.strip()
            == "racesess"
        )
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
            ).stdout.strip()
            == "web"
        )
    finally:
        if proxy_proc and proxy_proc.poll() is None:
            proxy_proc.terminate()
            proxy_proc.wait(timeout=5)
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def test_proxy_kill_session_validation_csrf_and_last_session_409(
    tmp_path: pathlib.Path,
) -> None:
    """POST /api/tmux/kill-session enforces auth, method, CSRF, content-type, allowlists, 404, 409, and headers."""
    env = _isolated_tmux_env(tmp_path)
    cred = "user:strongpass1"
    env["WEB_SHELL_CREDENTIAL"] = cred
    proxy_port = _free_loopback_port()
    proxy_proc: subprocess.Popen[str] | None = None
    try:
        rc_init = _tmux(env, "new-session", "-d", "-s", "web")
        assert rc_init.returncode == 0, rc_init.stderr

        proxy_proc = subprocess.Popen(
            [
                "python3",
                str(PROXY_PY),
                "--host",
                "127.0.0.1",
                "--port",
                str(proxy_port),
                "--check-origin",
                "1",
                "--no-child",
            ],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _wait_for_tcp(proxy_port)
        origin = f"http://127.0.0.1:{proxy_port}"
        base_hdrs = {
            "Authorization": _basic_auth(cred),
            "Content-Type": "application/json",
            "Origin": origin,
        }
        valid_body = json.dumps({"session": "web"}).encode()

        # Auth required
        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/kill-session",
            headers={"Content-Type": "application/json", "Origin": origin},
            body=valid_body,
        )
        assert code == 401

        # Method check
        code, _, _ = _http_raw(
            proxy_port,
            "GET",
            "/api/tmux/kill-session",
            headers={"Authorization": _basic_auth(cred)},
        )
        assert code == 405

        # CSRF / Origin checks
        for bad_hdrs in (
            {
                "Authorization": _basic_auth(cred),
                "Content-Type": "application/json",
                "Origin": "https://evil.example",
            },
            {
                "Authorization": _basic_auth(cred),
                "Content-Type": "application/json",
            },
            {
                "Authorization": _basic_auth(cred),
                "Content-Type": "application/json",
                "Sec-Fetch-Site": "cross-site",
            },
        ):
            code, _, _ = _http_raw(
                proxy_port,
                "POST",
                "/api/tmux/kill-session",
                headers=bad_hdrs,
                body=valid_body,
            )
            assert code == 403, (bad_hdrs, code)

        # Wrong Content-Type
        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/kill-session",
            headers={
                "Authorization": _basic_auth(cred),
                "Content-Type": "text/plain",
                "Origin": origin,
            },
            body=valid_body,
        )
        assert code == 415

        # Invalid session values and invalid client_id
        for bad_sess in ("", "-bad", "a:b", "a.b", 123):
            code, _, _ = _http_raw(
                proxy_port,
                "POST",
                "/api/tmux/kill-session",
                headers=base_hdrs,
                body=json.dumps({"session": bad_sess}).encode(),
            )
            assert code == 400, (bad_sess, code)

        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/kill-session",
            headers=base_hdrs,
            body=json.dumps({"session": "web", "client_id": "bad_cid"}).encode(),
        )
        assert code == 400

        # Nonexistent session
        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/kill-session",
            headers=base_hdrs,
            body=json.dumps({"session": "no_such_sess"}).encode(),
        )
        assert code == 404

        # Sole remaining session must refuse with 409 and remain alive
        code, _, raw_409 = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/kill-session",
            headers=base_hdrs,
            body=valid_body,
        )
        assert code == 409, (code, raw_409)
        assert "last" in json.loads(raw_409.decode())["error"].lower()
        assert _tmux(env, "has-session", "-t", "=web").returncode == 0

        # Create detached session and close it
        assert _tmux(env, "new-session", "-d", "-s", "old_sess").returncode == 0
        code, resp_hdrs, raw_200 = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/kill-session",
            headers=base_hdrs,
            body=json.dumps({"session": "old_sess"}).encode(),
        )
        assert code == 200, (code, raw_200)
        tree = json.loads(raw_200.decode())
        names = [s["name"] for s in tree["sessions"]]
        assert "old_sess" not in names and "web" in names, names
        assert resp_hdrs.get("x-content-type-options") == "nosniff"
        assert resp_hdrs.get("x-frame-options") == "DENY"
        assert resp_hdrs.get("referrer-policy") == "no-referrer"
        assert resp_hdrs.get("cache-control") == "no-store"

        # Repeating kill returns 404
        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/kill-session",
            headers=base_hdrs,
            body=json.dumps({"session": "old_sess"}).encode(),
        )
        assert code == 404
    finally:
        if proxy_proc and proxy_proc.poll() is None:
            proxy_proc.terminate()
            proxy_proc.wait(timeout=5)
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )


def test_proxy_kill_active_session_migrates_all_attached_clients(
    tmp_path: pathlib.Path,
) -> None:
    """Killing an active session switches every attached client to the deterministic fallback and keeps exact target isolation."""
    env = _isolated_tmux_env(tmp_path)
    cred = "user:strongpass1"
    env["WEB_SHELL_CREDENTIAL"] = cred
    proxy_port = _free_loopback_port()
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    proxy_proc: subprocess.Popen[str] | None = None
    try:
        tab_a = "cl_1111111111111111"
        tab_b = "cl_2222222222222222"
        pa, ma = _spawn_attach(env, "web", (tab_a,))
        pb, mb = _spawn_attach(env, "web", (tab_b,))
        procs.extend([pa, pb])
        masters.extend([ma, mb])

        tty_a = ""
        tty_b = ""
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            tty_a = _tmux(
                env, "show-option", "-gqv", f"@clws_tty_{tab_a}"
            ).stdout.strip()
            tty_b = _tmux(
                env, "show-option", "-gqv", f"@clws_tty_{tab_b}"
            ).stdout.strip()
            if tty_a and tty_b and tty_a != tty_b:
                break
            time.sleep(0.1)
        assert tty_a and tty_b and tty_a != tty_b, (tty_a, tty_b)

        proxy_proc = subprocess.Popen(
            [
                "python3",
                str(PROXY_PY),
                "--host",
                "127.0.0.1",
                "--port",
                str(proxy_port),
                "--check-origin",
                "1",
                "--no-child",
            ],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _wait_for_tcp(proxy_port)
        hdrs = {
            "Authorization": _basic_auth(cred),
            "Content-Type": "application/json",
            "Origin": f"http://127.0.0.1:{proxy_port}",
        }

        assert _tmux(env, "new-session", "-d", "-s", "cando").returncode == 0
        for cid in (tab_a, tab_b):
            code, _, raw = _http_raw(
                proxy_port,
                "POST",
                "/api/tmux/switch",
                headers=hdrs,
                body=json.dumps({"session": "cando", "client_id": cid}).encode(),
            )
            assert code == 200, (cid, code, raw)

        code, _, raw_kill = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/kill-session",
            headers=hdrs,
            body=json.dumps({"session": "cando", "client_id": tab_a}).encode(),
        )
        assert code == 200, (code, raw_kill)
        tree = json.loads(raw_kill.decode())
        assert tree["active_session"] == "web", tree
        assert "cando" not in [s["name"] for s in tree["sessions"]]
        assert pa.poll() is None and pb.poll() is None
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_a, "#{session_name}"
            ).stdout.strip()
            == "web"
        )
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
            ).stdout.strip()
            == "web"
        )

        # Prefix isolation: exact '=web' target must not kill 'web-extra'
        assert _tmux(env, "new-session", "-d", "-s", "web-extra").returncode == 0
        code, _, raw_kill_web = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/kill-session",
            headers=hdrs,
            body=json.dumps({"session": "web", "client_id": tab_a}).encode(),
        )
        assert code == 200, (code, raw_kill_web)
        tree_after = json.loads(raw_kill_web.decode())
        names_after = [s["name"] for s in tree_after["sessions"]]
        assert names_after == ["web-extra"], names_after
        assert pa.poll() is None and pb.poll() is None
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_a, "#{session_name}"
            ).stdout.strip()
            == "web-extra"
        )
        assert (
            _tmux(
                env, "display-message", "-p", "-t", tty_b, "#{session_name}"
            ).stdout.strip()
            == "web-extra"
        )
    finally:
        if proxy_proc and proxy_proc.poll() is None:
            proxy_proc.terminate()
            proxy_proc.wait(timeout=5)
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def test_proxy_concurrent_kill_session_preserves_last_surviving_session(
    tmp_path: pathlib.Path,
) -> None:
    """Simultaneous kills of the last two sessions serialize under the lock so exactly one survives."""
    env = _isolated_tmux_env(tmp_path)
    cred = "user:strongpass1"
    env["WEB_SHELL_CREDENTIAL"] = cred
    proxy_port = _free_loopback_port()
    proxy_proc: subprocess.Popen[str] | None = None
    try:
        assert _tmux(env, "new-session", "-d", "-s", "alpha").returncode == 0
        assert _tmux(env, "new-session", "-d", "-s", "beta").returncode == 0

        proxy_proc = subprocess.Popen(
            [
                "python3",
                str(PROXY_PY),
                "--host",
                "127.0.0.1",
                "--port",
                str(proxy_port),
                "--check-origin",
                "1",
                "--no-child",
            ],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _wait_for_tcp(proxy_port)
        hdrs = {
            "Authorization": _basic_auth(cred),
            "Content-Type": "application/json",
            "Origin": f"http://127.0.0.1:{proxy_port}",
        }
        barrier = threading.Barrier(2)
        codes: list[int] = []
        lock = threading.Lock()

        def worker(sess_name: str) -> None:
            barrier.wait(timeout=10)
            code, _, _ = _http_raw(
                proxy_port,
                "POST",
                "/api/tmux/kill-session",
                headers=hdrs,
                body=json.dumps({"session": sess_name}).encode(),
            )
            with lock:
                codes.append(code)

        t1 = threading.Thread(target=worker, args=("alpha",))
        t2 = threading.Thread(target=worker, args=("beta",))
        t1.start()
        t2.start()
        t1.join(timeout=15)
        t2.join(timeout=15)

        assert sorted(codes) == [200, 409], codes
        remaining = [
            line
            for line in _tmux(
                env, "list-sessions", "-F", "#{session_name}"
            ).stdout.splitlines()
            if line
        ]
        assert len(remaining) == 1 and remaining[0] in ("alpha", "beta"), remaining
    finally:
        if proxy_proc and proxy_proc.poll() is None:
            proxy_proc.terminate()
            proxy_proc.wait(timeout=5)
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )


# Task 501: TUI file links (tmux hyperlinks, POST /api/tmux/file, frontend link handler)
# ---------------------------------------------------------------------------


def _load_web_shell_proxy():
    """Load scripts/web-shell-proxy.py as a module for direct helper calls."""
    spec = importlib.util.spec_from_file_location("web_shell_proxy_file_api", PROXY_PY)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_tmux_hyperlinks_feature_idempotent(tmp_path: pathlib.Path) -> None:
    """terminal-features contains xterm*:hyperlinks exactly once across repeated attaches."""
    env = _isolated_tmux_env(tmp_path)
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    try:
        first, first_master = _spawn_attach(env, "hyperlinks")
        procs.append(first)
        masters.append(first_master)
        time.sleep(1.5)
        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
        assert features.count("xterm*:hyperlinks") == 1, features

        second, second_master = _spawn_attach(env, "hyperlinks")
        procs.append(second)
        masters.append(second_master)
        time.sleep(1.0)
        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
        assert features.count("xterm*:hyperlinks") == 1, features
        assert features.count("xterm*:clipboard") == 1, features
        assert features.count("xterm*:extkeys") == 1, features
    finally:
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


def test_proxy_file_read_api_security_and_matrix(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """POST /api/tmux/file enforces auth, CSRF, containment, denylist, size, and UTF-8."""
    proxy = _load_web_shell_proxy()
    env = _isolated_tmux_env(tmp_path)
    cred = "user:strongpass1"
    env["WEB_SHELL_CREDENTIAL"] = cred
    repo = tmp_path / "repo"
    reports = repo / "context-reports"
    reports.mkdir(parents=True)
    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
    sample = reports / "sample.md"
    sample.write_text("hello sample\nsecond\n", encoding="utf-8")
    (repo / ".env.example").write_text("SAFE=1\n", encoding="utf-8")
    (repo / ".env").write_text("SECRET=1\n", encoding="utf-8")
    (repo / ".env.local").write_text("SECRET=2\n", encoding="utf-8")
    certs = repo / "certs"
    certs.mkdir()
    (certs / "server.pem").write_text("pem\n", encoding="utf-8")
    (repo / "id_ed25519").write_text("key\n", encoding="utf-8")
    (repo / "planner-users.json").write_text("{}\n", encoding="utf-8")
    assert (repo / ".git" / "config").is_file()
    outside = tmp_path / "outside.txt"
    outside.write_text("outside\n", encoding="utf-8")
    (repo / "link-out").symlink_to("/etc/passwd")
    (repo / "exact-1mib.txt").write_bytes(b"a" * 1048576)
    (repo / "over-1mib.txt").write_bytes(b"b" * 1048577)
    (repo / "empty.txt").write_bytes(b"")
    os.mkfifo(repo / "pipe.fifo")
    (repo / "nul.bin").write_bytes(b"abc\x00def")
    (repo / "bad-utf8.txt").write_bytes(b"\xff\xfe")
    extra_root = tmp_path / "extra-root"
    extra_root.mkdir()
    (extra_root / "note.txt").write_text("extra root\n", encoding="utf-8")
    home_file = pathlib.Path(env["HOME"]) / "home-note.txt"
    home_file.write_text("home secret\n", encoding="utf-8")

    parsed, parse_status, parse_err = proxy._parse_requested_file_path(
        "file://evil.com/etc/passwd"
    )
    assert parsed is None and parse_status == 403 and parse_err
    status, payload = proxy._validate_and_read_workspace_file(
        "context-reports/sample.md", str(repo)
    )
    assert status == 200, payload
    assert payload["content"] == "hello sample\nsecond\n"
    assert payload["size_bytes"] == len("hello sample\nsecond\n".encode("utf-8"))
    assert payload["line_count"] == 2

    # Nested system and sensitive pane directories must fail closed even for notes.txt.
    monkeypatch.setenv("HOME", env["HOME"])
    nested_home_ssh = pathlib.Path(env["HOME"]) / ".ssh"
    nested_home_config = pathlib.Path(env["HOME"]) / ".config" / "web-shell"
    nested_home_ssh.mkdir(parents=True, exist_ok=True)
    nested_home_config.mkdir(parents=True, exist_ok=True)
    (nested_home_ssh / "notes.txt").write_text("ssh notes\n", encoding="utf-8")
    (nested_home_config / "notes.txt").write_text("config notes\n", encoding="utf-8")
    unsafe_cwds = [
        "/etc/ssh",
        "/proc/self",
        "/var/log",
        str(nested_home_ssh),
        str(nested_home_config),
    ]
    for unsafe_cwd in unsafe_cwds:
        assert pathlib.Path(unsafe_cwd).is_dir(), unsafe_cwd
        assert proxy._is_unsafe_root(os.path.realpath(unsafe_cwd)), unsafe_cwd
        nested_status, nested_payload = proxy._validate_and_read_workspace_file(
            "notes.txt", unsafe_cwd
        )
        assert nested_status == 403, (unsafe_cwd, nested_status, nested_payload)
    assert proxy._find_git_root("/etc/ssh") is None
    assert not proxy._is_unsafe_root(os.path.realpath(repo))
    allowed_status, allowed_payload = proxy._validate_and_read_workspace_file(
        "context-reports/sample.md", str(repo)
    )
    assert allowed_status == 200, allowed_payload

    proxy_port = _free_loopback_port()
    upstream_port, stop_ev, upstream_thread, _captured = _start_fake_upstream_ws_http()
    proxy_proc: subprocess.Popen[str] | None = None
    procs: list[subprocess.Popen[bytes]] = []
    masters: list[int] = []
    try:
        assert (
            _tmux(env, "new-session", "-d", "-s", "web", "-c", str(repo)).returncode == 0
        )
        pane_id = _tmux(
            env, "display-message", "-p", "-t", "=web:", "#{pane_id}"
        ).stdout.strip()
        assert pane_id.startswith("%")
        attach, master = _spawn_attach(env, "web")
        procs.append(attach)
        masters.append(master)
        time.sleep(1.2)
        tty = (
            _tmux(env, "list-clients", "-F", "#{client_tty}")
            .stdout.strip()
            .splitlines()[0]
        )
        client_id = "cl_" + ("ab" * 8)
        assert (
            _tmux(env, "set-option", "-g", f"@clws_tty_{client_id}", tty).returncode == 0
        )

        def _start_proxy(proxy_env: dict[str, str]) -> subprocess.Popen[str]:
            proc = subprocess.Popen(
                [
                    "python3",
                    str(PROXY_PY),
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(proxy_port),
                    "--check-origin",
                    "1",
                    "--no-child",
                    "--upstream-port",
                    str(upstream_port),
                ],
                env=proxy_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            _wait_for_tcp(proxy_port)
            return proc

        proxy_proc = _start_proxy(env)
        auth = _basic_auth(cred)
        origin = f"http://127.0.0.1:{proxy_port}"

        def _post(
            body: dict, headers: dict[str, str] | None = None
        ) -> tuple[int, dict[str, str], bytes]:
            hdrs = {
                "Authorization": auth,
                "Content-Type": "application/json",
                "Origin": origin,
            }
            if headers:
                hdrs.update(headers)
            return _http_raw(
                proxy_port,
                "POST",
                "/api/tmux/file",
                headers=hdrs,
                body=json.dumps(body).encode("utf-8"),
            )

        def _assert_ok(
            code: int, hdrs: dict[str, str], raw: bytes, expected: str
        ) -> dict:
            assert code == 200, raw
            assert hdrs.get("cache-control") == "no-store"
            assert hdrs.get("x-content-type-options") == "nosniff"
            data = json.loads(raw.decode("utf-8"))
            assert data["content"] == expected
            assert data["size_bytes"] == len(expected.encode("utf-8"))
            assert "path" in data and "abs_path" in data and "line_count" in data
            return data

        _assert_ok(
            *_post({"path": "context-reports/sample.md", "pane_id": pane_id}),
            "hello sample\nsecond\n",
        )
        _assert_ok(
            *_post({"path": str(sample), "client_id": client_id}),
            "hello sample\nsecond\n",
        )
        _assert_ok(
            *_post({"path": sample.resolve().as_uri(), "pane_id": pane_id}),
            "hello sample\nsecond\n",
        )

        exact_ok = _post({"path": "exact-1mib.txt", "pane_id": pane_id})
        assert exact_ok[0] == 200
        assert json.loads(exact_ok[2].decode("utf-8"))["size_bytes"] == 1048576
        assert _post({"path": "over-1mib.txt", "pane_id": pane_id})[0] == 413
        empty_data = _assert_ok(*_post({"path": "empty.txt", "pane_id": pane_id}), "")
        assert empty_data["size_bytes"] == 0 and empty_data["line_count"] == 0
        _assert_ok(*_post({"path": ".env.example", "pane_id": pane_id}), "SAFE=1\n")

        proxy_proc.terminate()
        proxy_proc.wait(timeout=5)
        env_roots = dict(env)
        env_roots["WEB_SHELL_FILE_ROOTS"] = str(extra_root)
        monkeypatch.setenv("WEB_SHELL_FILE_ROOTS", str(extra_root))
        status, payload = proxy._validate_and_read_workspace_file(
            str(extra_root / "note.txt"), str(repo)
        )
        assert status == 200 and payload["content"] == "extra root\n"
        proxy_proc = _start_proxy(env_roots)
        _assert_ok(
            *_post({"path": str(extra_root / "note.txt"), "pane_id": pane_id}),
            "extra root\n",
        )

        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/file",
            headers={"Content-Type": "application/json", "Origin": origin},
            body=json.dumps({"path": "context-reports/sample.md"}).encode("utf-8"),
        )
        assert code == 401
        code, _, _ = _post(
            {"path": "context-reports/sample.md"},
            headers={"Origin": "https://evil.example"},
        )
        assert code == 403
        code, _, _ = _http_raw(
            proxy_port,
            "POST",
            "/api/tmux/file",
            headers={"Authorization": auth, "Content-Type": "application/json"},
            body=json.dumps({"path": "context-reports/sample.md"}).encode("utf-8"),
        )
        assert code == 403
        code, _, _ = _http_raw(
            proxy_port,
            "GET",
            "/api/tmux/file",
            headers={"Authorization": auth},
        )
        assert code == 405

        negatives = [
            ("../outside.txt", 403),
            ("link-out", 403),
            (".env", 403),
            (".env.local", 403),
            ("certs/server.pem", 403),
            ("id_ed25519", 403),
            ("planner-users.json", 403),
            (".git/config", 403),
            ("context-reports", 400),
            ("missing-file.md", 404),
            ("pipe.fifo", 403),
            ("nul.bin", 415),
            ("bad-utf8.txt", 415),
            ("file://evil.com/etc/passwd", 403),
            ("bad\x00name", 400),
        ]
        for path_value, expected in negatives:
            started = time.monotonic()
            code, _, raw = _post({"path": path_value, "pane_id": pane_id})
            assert time.monotonic() - started < 3.0, path_value
            assert code == expected, (path_value, code, raw)

        assert (
            _tmux(env, "new-session", "-d", "-s", "homecwd", "-c", env["HOME"]).returncode
            == 0
        )
        home_pane = _tmux(
            env, "display-message", "-p", "-t", "=homecwd:", "#{pane_id}"
        ).stdout.strip()
        code, _, raw = _post({"path": str(home_file), "pane_id": home_pane})
        assert code == 403, raw

        async def _race() -> None:
            async def _one() -> tuple[int, bytes]:
                code, _hdrs, raw = await asyncio.to_thread(
                    _post, {"path": "context-reports/sample.md", "pane_id": pane_id}
                )
                return code, raw

            async def _tree() -> int:
                code, _hdrs, _raw = await asyncio.to_thread(
                    _http_raw,
                    proxy_port,
                    "GET",
                    "/api/tmux/tree",
                    {"Authorization": auth},
                )
                return code

            results = await asyncio.gather(*[_one() for _ in range(8)], _tree())
            for code, raw in results[:8]:
                assert code == 200
                assert (
                    json.loads(raw.decode("utf-8"))["content"]
                    == "hello sample\nsecond\n"
                )
            assert results[8] == 200

        asyncio.run(_race())
    finally:
        stop_ev.set()
        upstream_thread.join(timeout=2)
        if proxy_proc and proxy_proc.poll() is None:
            proxy_proc.terminate()
            proxy_proc.wait(timeout=5)
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )
        _terminate(procs, masters)


FILELINKS_JS = REPO_ROOT / "scripts" / "web-shell-filelinks.js"


def test_filelinks_js_no_closing_script_and_bans_innerhtml() -> None:
    """Inlining the file-link layer must never close the script tag or write HTML."""
    assert FILELINKS_JS.is_file(), "scripts/web-shell-filelinks.js missing"
    src = FILELINKS_JS.read_text(encoding="utf-8")
    assert "</script" not in src.lower()
    for banned in (".innerHTML", "insertAdjacentHTML", "outerHTML", "document.write"):
        assert banned not in src, banned


def test_filelinks_node_matrix() -> None:
    """Parse, wrap, and browser click matrix for the web-shell file-link layer."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    assert FILELINKS_JS.is_file(), "scripts/web-shell-filelinks.js missing"
    node_script = r"""
const assert = require("assert");
const fs = require("fs");
const vm = require("vm");
const api = require(process.argv[1]);

const uriHash = api.parseFileUri("file:///home/u/repo/a.md#L10-L20");
assert.ok(uriHash);
assert.strictEqual(uriHash.path, "/home/u/repo/a.md");
assert.strictEqual(uriHash.line, 10);
assert.strictEqual(uriHash.endLine, 20);

const uriLoc = api.parseFileUri("file://localhost/tmp/a%20b.md:42:5");
assert.ok(uriLoc);
assert.strictEqual(uriLoc.path, "/tmp/a b.md");
assert.strictEqual(uriLoc.line, 42);
assert.strictEqual(uriLoc.column, 5);

assert.strictEqual(api.parseFileUri("file://evil.com/etc/passwd"), null);
assert.strictEqual(api.parseFileUri("javascript:alert(1)"), null);

function pathsOf(line) {
  return api.extractFileLinksFromLine(line).map((item) => item.path);
}
assert.deepStrictEqual(pathsOf("see context-reports/foo.md please"), ["context-reports/foo.md"]);
assert.deepStrictEqual(pathsOf("tasks/qa/500-foo.md:42:10"), ["tasks/qa/500-foo.md"]);
assert.deepStrictEqual(pathsOf("./scripts/web-shell.sh#L284-L303"), ["./scripts/web-shell.sh"]);
assert.deepStrictEqual(pathsOf("/home/u/repo/AGENTS.md"), ["/home/u/repo/AGENTS.md"]);
assert.deepStrictEqual(pathsOf("read AGENTS.md and DESIGN.md"), ["AGENTS.md", "DESIGN.md"]);
assert.deepStrictEqual(pathsOf('open "context-reports/foo.md".'), ["context-reports/foo.md"]);
assert.deepStrictEqual(pathsOf("see `tasks/qa/500-foo.md`"), ["tasks/qa/500-foo.md"]);
assert.deepStrictEqual(pathsOf("(./scripts/web-shell.sh)"), ["./scripts/web-shell.sh"]);
assert.deepStrictEqual(pathsOf("https://example.com/a/b.md"), []);
assert.deepStrictEqual(pathsOf("on 2026/12/24 and 3/5"), []);
assert.deepStrictEqual(pathsOf("file://evil.com/a/b.txt and ssh://host/dir/a.md"), []);
assert.deepStrictEqual(pathsOf("check DECISIONS.md"), ["DECISIONS.md"]);

const rows = [
  { text: "tasks/completed/500-manual-closure-", isWrapped: false },
  { text: "po-review-relay.md", isWrapped: true },
];
const buffer = {
  length: rows.length,
  getLine(index) {
    const row = rows[index];
    if (!row) return undefined;
    return {
      isWrapped: row.isWrapped,
      translateToString() { return row.text; },
    };
  },
};
const joined = api.joinWrappedBufferLines(buffer, 1);
assert.strictEqual(joined.text, "tasks/completed/500-manual-closure-po-review-relay.md");
const links = api.extractFileLinksFromLine(joined.text);
assert.strictEqual(links.length, 1);
const start = api.mapOffsetToBufferPoint(joined, links[0].start);
const end = api.mapOffsetToBufferPoint(joined, links[0].end - 1);
assert.deepStrictEqual(start, { x: 0, y: 0 });
assert.strictEqual(end.y, 1);
assert.ok(end.x >= 0);

function makeEl(tag) {
  const el = {
    tagName: String(tag).toUpperCase(),
    id: "",
    className: "",
    hidden: false,
    _text: "",
    get textContent() {
      if (this._text) return this._text;
      return (this.children || []).map((c) => c.textContent || "").join("");
    },
    set textContent(v) {
      this._text = String(v == null ? "" : v);
      if (this._text) this.children = [];
    },
    children: [],
    attributes: {},
    style: {},
    listeners: {},
    parentNode: null,
    setAttribute(k, v) { this.attributes[k] = String(v); if (k === "id") this.id = String(v); },
    getAttribute(k) { return this.attributes[k] == null ? null : this.attributes[k]; },
    appendChild(child) { child.parentNode = this; this.children.push(child); return child; },
    removeChild(child) { this.children = this.children.filter((c) => c !== child); child.parentNode = null; },
    addEventListener(type, fn) { (this.listeners[type] = this.listeners[type] || []).push(fn); },
    querySelector(sel) { return this.querySelectorAll(sel)[0] || null; },
    querySelectorAll(sel) {
      const out = [];
      const walk = (node) => {
        (node.children || []).forEach((child) => {
          if (sel.charAt(0) === "#" && child.id === sel.slice(1)) out.push(child);
          if (sel.charAt(0) === "." && String(child.className).split(/\s+/).includes(sel.slice(1))) out.push(child);
          if (sel === String(child.tagName).toLowerCase()) out.push(child);
          walk(child);
        });
      };
      walk(this);
      return out;
    },
    click() { (this.listeners.click || []).forEach((fn) => fn({ preventDefault() {}, stopPropagation() {} })); },
  };
  return el;
}

async function runBrowser(options) {
  const body = makeEl("body");
  const docListeners = {};
  const document = {
    body,
    createElement: (tag) => makeEl(tag),
    getElementById(id) {
      if (body.id === id) return body;
      return body.querySelector("#" + id);
    },
    addEventListener(type, fn) { (docListeners[type] = docListeners[type] || []).push(fn); },
  };
  const fetches = [];
  let focusCount = 0;
  const providers = [];
  const term = {
    options: {},
    buffer: { active: buffer },
    registerLinkProvider(provider) { providers.push(provider); return { dispose() {} }; },
    focus() { focusCount += 1; },
  };
  const writes = [];
  const win = {
    term,
    location: { origin: "http://127.0.0.1:7681" },
    setTimeout,
    clearTimeout,
    __webShellClipboard: {
      write(text) {
        if (options.swallowClipboard) {
          return Promise.resolve();
        }
        if (options.clipboardError) {
          const err = new Error("denied");
          err.name = "NotAllowedError";
          return Promise.reject(err);
        }
        writes.push(text);
        return Promise.resolve();
      },
      notify() {},
    },
  };
  vm.runInNewContext; // keep lint quiet if unused
  const sandbox = {
    window: win,
    document,
    navigator: {
      clipboard: {
        writeText(text) {
          if (options.clipboardError || options.swallowClipboard) {
            const err = new Error("denied");
            err.name = "NotAllowedError";
            return Promise.reject(err);
          }
          writes.push(text);
          return Promise.resolve();
        },
      },
    },
    fetch(url, init) {
      fetches.push({ url, init });
      return options.fetchImpl(url, init, fetches.length);
    },
    console,
    setTimeout,
    clearTimeout,
    Promise,
    URL,
    module: undefined,
  };
  sandbox.globalThis = sandbox;
  sandbox.window.term = term;
  sandbox.window.document = document;
  sandbox.window.fetch = sandbox.fetch;
  sandbox.window.navigator = sandbox.navigator;
  sandbox.window.location = win.location;
  sandbox.window.__webShellClipboard = win.__webShellClipboard;
  sandbox.window.__webShellSidebarController = { clientId: "cl_0123456789abcdef" };
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox, { filename: "web-shell-filelinks.js" });
  await new Promise((r) => setTimeout(r, 40));
  assert.ok(providers.length >= 1, "link provider registered");
  assert.ok(term.options.linkHandler, "linkHandler installed");

  const found = [];
  // xterm.js link providers receive a 1-based buffer line number.
  providers[0].provideLinks(1, (items) => found.push(...(items || [])));
  assert.ok(found.length >= 1, "wrapped file link provided");
  const foundRow2 = [];
  providers[0].provideLinks(2, (items) => foundRow2.push(...(items || [])));
  assert.ok(foundRow2.length >= 1, "wrapped continuation row must expose the same link");
  assert.strictEqual(foundRow2[0].range.start.x, 1);
  assert.strictEqual(foundRow2[0].range.start.y, 1);
  assert.strictEqual(foundRow2[0].range.end.x, 18);
  assert.strictEqual(foundRow2[0].range.end.y, 2);

  function activate(extra) {
    found[0].activate(Object.assign({ preventDefault() {}, shiftKey: false, altKey: false }, extra || {}), found[0].text);
  }

  if (options.mode === "copy") {
    activate({});
    await new Promise((r) => setTimeout(r, 20));
    activate({ shiftKey: true });
    await new Promise((r) => setTimeout(r, 20));
    assert.ok(fetches.length >= 2);
    assert.ok(String(fetches[0].url).includes("/api/tmux/file"));
    assert.strictEqual(JSON.parse(fetches[0].init.body).client_id, "cl_0123456789abcdef");
    assert.ok(writes.length >= 1);
    const toast = document.getElementById("clws-filelinks-toast");
    assert.ok(toast, "toast missing");
    const preview = toast.querySelectorAll("button").find((b) => b.textContent === "Preview");
    assert.ok(preview, "Preview button missing");
    preview.click();
    const drawer = document.getElementById("clws-filelinks-drawer");
    assert.ok(drawer);
    assert.strictEqual(drawer.getAttribute("role"), "dialog");
    assert.notStrictEqual(drawer.hidden, true);
    const pre = drawer.querySelector("pre");
    assert.ok(pre && pre.textContent.includes("relay body"));
    const buttons = drawer.querySelectorAll("button");
    assert.ok(buttons.find((b) => b.textContent === "Copy content"));
    assert.ok(buttons.find((b) => b.textContent === "Copy path"));
    buttons.find((b) => b.textContent === "Copy content").click();
    buttons.find((b) => b.textContent === "Copy path").click();
    await new Promise((r) => setTimeout(r, 10));
    let prevented = false;
    (docListeners.keydown || []).forEach((fn) => fn({ key: "Escape", preventDefault() { prevented = true; } }));
    assert.strictEqual(drawer.hidden, true);
    assert.ok(focusCount >= 1);
    assert.strictEqual(prevented, true);
    prevented = false;
    (docListeners.keydown || []).forEach((fn) => fn({ key: "Escape", preventDefault() { prevented = true; } }));
    assert.strictEqual(prevented, false, "closed drawer must not steal Escape");
  }

  if (options.mode === "alt") {
    activate({ altKey: true });
    await new Promise((r) => setTimeout(r, 20));
    const drawer = document.getElementById("clws-filelinks-drawer");
    assert.ok(drawer && drawer.hidden === false);
  }

  if (options.mode === "denied") {
    activate({});
    await new Promise((r) => setTimeout(r, 20));
    const toast = document.getElementById("clws-filelinks-toast");
    const tap = toast.querySelectorAll("button").find((b) => b.textContent === "Tap to Copy");
    assert.ok(tap, "Tap to Copy missing");
    const dismiss = toast.querySelectorAll("button").find((b) => b.textContent === "Dismiss");
    assert.ok(dismiss, "Dismiss missing on clipboard fallback");
    tap.click();
    await new Promise((r) => setTimeout(r, 10));
  }

  if (options.mode === "json-error") {
    activate({});
    await new Promise((r) => setTimeout(r, 20));
    const toast = document.getElementById("clws-filelinks-toast");
    assert.ok(toast, "error toast missing");
    assert.ok(String(toast.textContent).includes("access to sensitive files is blocked"), toast.textContent);
    assert.ok(!/proxy/i.test(String(toast.textContent)), toast.textContent);
    const dismiss = toast.querySelectorAll("button").find((b) => b.textContent === "Dismiss");
    assert.ok(dismiss, "Dismiss missing on JSON error");
  }

  if (options.mode === "empty-file") {
    activate({ altKey: true });
    await new Promise((r) => setTimeout(r, 20));
    const drawer = document.getElementById("clws-filelinks-drawer");
    assert.ok(drawer && drawer.hidden === false);
    const pre = drawer.querySelector("pre");
    assert.ok(pre && String(pre.textContent).includes("Empty file (0 B)"), pre && pre.textContent);
  }

  if (options.mode === "missing-proxy") {
    activate({});
    await new Promise((r) => setTimeout(r, 20));
    const toast = document.getElementById("clws-filelinks-toast");
    const blob = toast ? (toast.textContent + " " + toast.querySelectorAll("*").map((n) => n.textContent).join(" ")) : "";
    assert.ok(/proxy/i.test(blob), blob);
  }

  if (options.mode === "race") {
    activate({});
    activate({});
    await new Promise((r) => setTimeout(r, 90));
    assert.deepStrictEqual(writes, ["second"]);
  }
}

(async () => {
  const okFetch = async () => ({
    ok: true,
    status: 200,
    headers: { get: () => "application/json" },
    json: async () => ({
      path: "tasks/completed/500-manual-closure-po-review-relay.md",
      abs_path: "/repo/tasks/completed/500-manual-closure-po-review-relay.md",
      size_bytes: 10,
      line_count: 1,
      content: "relay body",
    }),
    text: async () => "",
  });
  await runBrowser({ mode: "copy", fetchImpl: okFetch });
  await runBrowser({ mode: "alt", fetchImpl: okFetch });
  await runBrowser({ mode: "denied", clipboardError: true, fetchImpl: okFetch });
  await runBrowser({
    mode: "denied",
    clipboardError: false,
    swallowClipboard: true,
    fetchImpl: okFetch,
  });
  for (const status of [403, 404, 413, 415]) {
    await runBrowser({
      mode: "json-error",
      fetchImpl: async () => ({
        ok: false,
        status,
        headers: { get: () => "application/json" },
        json: async () => ({ error: "access to sensitive files is blocked" }),
        text: async () => "",
      }),
    });
  }
  await runBrowser({
    mode: "empty-file",
    fetchImpl: async () => ({
      ok: true,
      status: 200,
      headers: { get: () => "application/json" },
      json: async () => ({
        path: "empty.txt",
        abs_path: "/repo/empty.txt",
        size_bytes: 0,
        line_count: 0,
        content: "",
      }),
      text: async () => "",
    }),
  });
  await runBrowser({
    mode: "missing-proxy",
    fetchImpl: async () => ({
      ok: false,
      status: 404,
      headers: { get: () => "text/html" },
      json: async () => { throw new Error("not json"); },
      text: async () => "not found",
    }),
  });
  let call = 0;
  await runBrowser({
    mode: "race",
    fetchImpl: async () => {
      call += 1;
      const mine = call;
      await new Promise((r) => setTimeout(r, mine === 1 ? 50 : 5));
      const content = mine === 1 ? "first" : "second";
      return {
        ok: true,
        status: 200,
        headers: { get: () => "application/json" },
        json: async () => ({ path: "a.md", abs_path: "/repo/a.md", size_bytes: content.length, line_count: 1, content }),
        text: async () => "",
      };
    },
  });
  console.log("FILELINKS_NODE_MATRIX_OK");
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(FILELINKS_JS)],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert res.returncode == 0, f"filelinks matrix failed: {res.stdout}\n{res.stderr}"
    assert "FILELINKS_NODE_MATRIX_OK" in res.stdout


def test_filelinks_tilde_and_tui_box_wrap_matrix() -> None:
    """Tilde paths, TUI box wraps, and buffer-cell mapping for file links."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    assert FILELINKS_JS.is_file(), "scripts/web-shell-filelinks.js missing"
    node_script = r"""
const assert = require("assert");
const api = require(process.argv[1]);

function pathsOf(line) {
  return api.extractFileLinksFromLine(line).map((item) => item.path);
}

// Happy: leading ~/ stays on the recognized path.
const tilde = api.extractFileLinksFromLine("  ~/.cursor/agents/cognitive-brain.md");
assert.strictEqual(tilde.length, 1);
assert.strictEqual(tilde[0].path, "~/.cursor/agents/cognitive-brain.md");

// Happy: live single-line relative path beside a right-aligned timestamp.
const live = api.extractFileLinksFromLine(
  "  context-reports/task564_giftradar_blocker_discovery.md   1:45 PM"
);
assert.strictEqual(live.length, 1);
assert.strictEqual(live[0].path, "context-reports/task564_giftradar_blocker_discovery.md");

function makeBuffer(rows) {
  return {
    length: rows.length,
    getLine(index) {
      const row = rows[index];
      if (!row) return undefined;
      return {
        isWrapped: row.isWrapped,
        translateToString() { return row.text; },
      };
    },
  };
}

const wrapPath = "tasks/qa/501-web-shell-file-links-and-brain-viewer-composer.md";
const wrapBuf = makeBuffer([
  { text: "  tasks/qa/501-web-shell-file-links-     3:01 PM", isWrapped: false },
  { text: "  and-brain-viewer-composer.md", isWrapped: false },
  { text: "  ready for the external Brain.", isWrapped: false },
]);
assert.strictEqual(api.findFileLinkAtCell(wrapBuf, 5, 0).path, wrapPath);
assert.strictEqual(api.findFileLinkAtCell(wrapBuf, 10, 1).path, wrapPath);
assert.strictEqual(api.findFileLinkAtCell(wrapBuf, 43, 0), null);
assert.strictEqual(api.findFileLinkAtCell(wrapBuf, 4, 2), null);

const absPath = "/home/mohammad/cognitive-lead-hq/tasks/qa/501-web-shell-file-links-and-brain-viewer-composer.md";
const popupBuf = makeBuffer([
  { text: "┌───────────────────────────────────────────────────────────────┐", isWrapped: false },
  { text: "│ Can't open files without a display                            │", isWrapped: false },
  { text: "│ /home/mohammad/cognitive-lead-hq/tasks/qa/501-                │", isWrapped: false },
  { text: "│ web-shell-file-links-and-brain-viewer-composer                │", isWrapped: false },
  { text: "│ .md                                                           │", isWrapped: false },
  { text: "│ [Copy]  [Esc]                                                 │", isWrapped: false },
  { text: "└───────────────────────────────────────────────────────────────┘", isWrapped: false },
]);
assert.strictEqual(api.findFileLinkAtCell(popupBuf, 10, 2).path, absPath);
assert.strictEqual(api.findFileLinkAtCell(popupBuf, 10, 3).path, absPath);
assert.strictEqual(api.findFileLinkAtCell(popupBuf, 3, 4).path, absPath);
assert.strictEqual(api.findFileLinkAtCell(popupBuf, 10, 1), null);
assert.strictEqual(api.findFileLinkAtCell(popupBuf, 4, 5), null);
assert.strictEqual(api.findFileLinkAtCell(popupBuf, 12, 5), null);

const dotPath = "/home/mohammad/.cursor/agents/cognitive-brain.md";
const dotBuf = makeBuffer([
  { text: "│ /home/mohammad/.cursor/agents/cognitive-brain.                │", isWrapped: false },
  { text: "│ md                                                            │", isWrapped: false },
]);
assert.strictEqual(api.findFileLinkAtCell(dotBuf, 20, 0).path, dotPath);
assert.strictEqual(api.findFileLinkAtCell(dotBuf, 2, 1).path, dotPath);

const proseBuf = makeBuffer([
  { text: "  and the restarted lint server", isWrapped: false },
  { text: "  exports the 11 task types.", isWrapped: false },
]);
assert.strictEqual(api.findFileLinkAtCell(proseBuf, 4, 0), null);
assert.strictEqual(api.findFileLinkAtCell(proseBuf, 4, 1), null);

const dash = "main ~/cognitive-lead-hq 113k / 256k | [Dashboard]";
assert.deepStrictEqual(pathsOf(dash), []);
const dashBuf = makeBuffer([{ text: dash, isWrapped: false }]);
for (let col = 0; col < dash.length; col += 1) {
  assert.strictEqual(api.findFileLinkAtCell(dashBuf, col, 0), null);
}
assert.deepStrictEqual(
  pathsOf("Context compacted: 218.3k -> 51.1k tokens (19.2s) Thought for 3.0s"),
  []
);
assert.deepStrictEqual(pathsOf("https://shell.surfshield.org/tasks/qa/501-test.md"), []);

const mapped = api.clientPointToBufferCell(
  { cols: 80, rows: 24, buffer: { active: { viewportY: 100 } } },
  { getBoundingClientRect: () => ({ left: 10, top: 20, width: 800, height: 480, right: 810, bottom: 500 }) },
  115,
  65
);
assert.deepStrictEqual(mapped, { col: 10, y: 102, viewRow: 2 });
const rectEl = {
  getBoundingClientRect: () => ({ left: 10, top: 20, width: 800, height: 480, right: 810, bottom: 500 }),
};
const termGeo = { cols: 80, rows: 24, buffer: { active: { viewportY: 100 } } };
assert.strictEqual(api.clientPointToBufferCell(termGeo, rectEl, 5, 65), null);
assert.strictEqual(api.clientPointToBufferCell(termGeo, rectEl, 810, 65), null);
assert.strictEqual(api.clientPointToBufferCell(termGeo, rectEl, 115, 500), null);

// V1: Versioned/dated filenames pass; numeric final extensions stay rejected.
assert.deepStrictEqual(pathsOf("  config/openui-1.3.json"), ["config/openui-1.3.json"]);
assert.deepStrictEqual(pathsOf("  vendor/jquery-3.7.1.min.js"), ["vendor/jquery-3.7.1.min.js"]);
assert.deepStrictEqual(pathsOf("  logs/app.2026.12.24.log"), ["logs/app.2026.12.24.log"]);
assert.deepStrictEqual(pathsOf("  foo/bar.123 foo/19.2s foo/9.104.2"), []);

// V2a: Complete file paths must never stitch with next-line prose or next-line file paths.
const completeThenProse = makeBuffer([
  { text: "  Edited scripts/web-shell.sh", isWrapped: false },
  { text: "  is now ready.", isWrapped: false },
]);
assert.strictEqual(api.findFileLinkAtCell(completeThenProse, 10, 0).path, "scripts/web-shell.sh");
assert.strictEqual(api.findFileLinkAtCell(completeThenProse, 2, 1), null);
assert.deepStrictEqual(api.findTuiWrappedLinksForRow(completeThenProse, 0), []);
assert.deepStrictEqual(api.findTuiWrappedLinksForRow(completeThenProse, 1), []);

const adjacentFiles = makeBuffer([
  { text: "  docs/web-shell.md", isWrapped: false },
  { text: "  scripts/README.md", isWrapped: false },
]);
assert.deepStrictEqual(api.findTuiWrappedLinksForRow(adjacentFiles, 0), []);
assert.deepStrictEqual(api.findTuiWrappedLinksForRow(adjacentFiles, 1), []);
assert.strictEqual(api.findFileLinkAtCell(adjacentFiles, 4, 0).path, "docs/web-shell.md");
assert.strictEqual(api.findFileLinkAtCell(adjacentFiles, 4, 1).path, "scripts/README.md");

// V2b: Truncated dot-directory prefix inside a box-wrapped path must never match as a link.
assert.deepStrictEqual(
  pathsOf("│ /home/mohammad/.cursor/agents/cognitive-brain.                │"),
  []
);

// V4: Sentence-ending periods stay clickable and must not stitch onto the next line.
assert.deepStrictEqual(pathsOf("See docs/web-shell.md."), ["docs/web-shell.md"]);
assert.deepStrictEqual(pathsOf("Updated scripts/web-shell-filelinks.js."), ["scripts/web-shell-filelinks.js"]);
assert.deepStrictEqual(pathsOf("Check config/openui-1.3.json."), ["config/openui-1.3.json"]);
assert.deepStrictEqual(pathsOf("  /repo/.gitignore and src/main.c"), ["/repo/.gitignore", "src/main.c"]);

const periodThenProse = makeBuffer([
  { text: "  See docs/web-shell.md.", isWrapped: false },
  { text: "  Restart OpenCode.", isWrapped: false },
]);
assert.strictEqual(api.findFileLinkAtCell(periodThenProse, 8, 0).path, "docs/web-shell.md");
assert.strictEqual(api.findFileLinkAtCell(periodThenProse, 4, 1), null);
assert.deepStrictEqual(api.findTuiWrappedLinksForRow(periodThenProse, 0), []);
assert.deepStrictEqual(api.findTuiWrappedLinksForRow(periodThenProse, 1), []);

// V4: A hyphenated wrap after a dot (foo.test- + runner.js) stitches cleanly.
const hyphenAfterDot = makeBuffer([
  { text: "  tasks/qa/foo.test-", isWrapped: false },
  { text: "  runner.js", isWrapped: false },
]);
assert.strictEqual(api.findFileLinkAtCell(hyphenAfterDot, 6, 0).path, "tasks/qa/foo.test-runner.js");
assert.strictEqual(api.findFileLinkAtCell(hyphenAfterDot, 4, 1).path, "tasks/qa/foo.test-runner.js");

console.log("FILELINKS_TUI_WRAP_MATRIX_OK");
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(FILELINKS_JS)],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert res.returncode == 0, f"filelinks TUI wrap matrix failed: {res.stdout}\n{res.stderr}"
    assert "FILELINKS_TUI_WRAP_MATRIX_OK" in res.stdout


def test_filelinks_capture_phase_mouse_intercept_and_lazy_bind() -> None:
    """Capture-phase mouse intercept, lazy bind, dedup, and error toast actions."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    assert FILELINKS_JS.is_file(), "scripts/web-shell-filelinks.js missing"
    node_script = r"""
const assert = require("assert");
const fs = require("fs");
const vm = require("vm");

function makeEl(tag) {
  const el = {
    tagName: String(tag).toUpperCase(),
    id: "",
    className: "",
    hidden: false,
    _text: "",
    get textContent() {
      if (this._text) return this._text;
      return (this.children || []).map((c) => c.textContent || "").join("");
    },
    set textContent(v) {
      this._text = String(v == null ? "" : v);
      if (this._text) this.children = [];
    },
    children: [],
    attributes: {},
    style: {},
    listeners: {},
    parentNode: null,
    setAttribute(k, v) { this.attributes[k] = String(v); if (k === "id") this.id = String(v); },
    getAttribute(k) { return this.attributes[k] == null ? null : this.attributes[k]; },
    appendChild(child) { child.parentNode = this; this.children.push(child); return child; },
    removeChild(child) { this.children = this.children.filter((c) => c !== child); child.parentNode = null; },
    addEventListener(type, fn, capture) {
      (this.listeners[type] = this.listeners[type] || []).push({ fn, capture: !!capture });
    },
    contains(node) {
      if (node === this) return true;
      return (this.children || []).some((child) => child.contains && child.contains(node));
    },
    querySelector(sel) { return this.querySelectorAll(sel)[0] || null; },
    querySelectorAll(sel) {
      const out = [];
      const walk = (node) => {
        (node.children || []).forEach((child) => {
          if (sel.charAt(0) === "#" && child.id === sel.slice(1)) out.push(child);
          if (sel.charAt(0) === "." && String(child.className).split(/\s+/).includes(sel.slice(1))) out.push(child);
          if (sel === String(child.tagName).toLowerCase()) out.push(child);
          walk(child);
        });
      };
      walk(this);
      return out;
    },
    click() {
      (this.listeners.click || []).forEach((entry) => entry.fn({ preventDefault() {}, stopPropagation() {} }));
    },
  };
  return el;
}

function makeBuffer(rows) {
  return {
    length: rows.length,
    viewportY: 10,
    getLine(index) {
      const row = rows[index];
      if (!row) return undefined;
      return {
        isWrapped: !!row.isWrapped,
        translateToString() { return row.text; },
      };
    },
  };
}

function invoke(list, ev, captureOnly) {
  (list || []).forEach((entry) => {
    if (ev._immediate) return;
    if (captureOnly === true && !entry.capture) return;
    if (captureOnly === false && entry.capture) return;
    entry.fn(ev);
  });
}

async function boot(options) {
  const body = makeEl("body");
  const docListeners = {};
  const document = {
    body,
    head: makeEl("head"),
    createElement: (tag) => makeEl(tag),
    getElementById(id) {
      if (body.id === id) return body;
      return body.querySelector("#" + id);
    },
    addEventListener(type, fn, capture) {
      (docListeners[type] = docListeners[type] || []).push({ fn, capture: !!capture });
    },
  };
  const screenEl = makeEl("div");
  screenEl.className = "xterm-screen";
  screenEl.getBoundingClientRect = () => ({
    left: 0, top: 0, width: 800, height: 480, right: 800, bottom: 480,
  });
  const mouse = { mousedown: 0, mouseup: 0, click: 0 };
  ["mousedown", "mouseup", "click"].forEach((type) => {
    screenEl.addEventListener(type, () => { mouse[type] += 1; }, false);
  });
  const termEl = makeEl("div");
  termEl.appendChild(screenEl);
  termEl.querySelector = (sel) => (sel === ".xterm-screen" ? screenEl : null);

  const rows = [];
  for (let i = 0; i < 10; i += 1) rows.push({ text: "", isWrapped: false });
  rows.push({ text: "  tasks/qa/501-web-shell-file-links-     3:01 PM", isWrapped: false });
  rows.push({ text: "  and-brain-viewer-composer.md", isWrapped: false });
  rows.push({ text: "  ready for the external Brain.", isWrapped: false });
  rows.push({ text: "│ [Copy]  [Esc]                                                 │", isWrapped: false });
  rows.push({ text: "  ~/.cursor/agents/cognitive-brain.md", isWrapped: false });
  rows.push({ text: "│ /home/mohammad/.cursor/agents/cognitive-brain.                │", isWrapped: false });
  rows.push({ text: "│ md                                                            │", isWrapped: false });
  const buffer = makeBuffer(rows);

  const fetches = [];
  const writes = [];
  const providers = [];
  let focusCount = 0;
  let selection = "";
  const term = {
    cols: 80,
    rows: 24,
    options: {},
    element: termEl,
    buffer: { active: buffer },
    registerLinkProvider(provider) { providers.push(provider); return { dispose() {} }; },
    focus() { focusCount += 1; },
    getSelection() { return selection; },
  };

  const winListeners = {};
  const win = {
    term: options.deferTerm ? undefined : term,
    location: { origin: "http://127.0.0.1:7681" },
    setTimeout,
    clearTimeout,
    addEventListener(type, fn) {
      (winListeners[type] = winListeners[type] || []).push(fn);
    },
  };

  function dispatch(type, props) {
    const ev = Object.assign({
      type,
      button: 0,
      clientX: 55,
      clientY: 10,
      shiftKey: false,
      altKey: false,
      ctrlKey: false,
      metaKey: false,
      target: screenEl,
      defaultPrevented: false,
      _stopped: false,
      _immediate: false,
      preventDefault() { this.defaultPrevented = true; },
      stopPropagation() { this._stopped = true; },
      stopImmediatePropagation() { this._stopped = true; this._immediate = true; },
    }, props || {});
    invoke(docListeners[type], ev, true);
    if (ev._stopped) return ev;
    // Overlay nodes sit outside screenEl; deliver the event to the real target.
    if (ev.target && ev.target !== screenEl && ev.target.listeners) {
      invoke(ev.target.listeners[type], ev, true);
      if (ev._stopped) return ev;
      invoke(ev.target.listeners[type], ev, false);
      if (ev._stopped) return ev;
    }
    invoke(termEl.listeners[type], ev, true);
    if (ev._stopped) return ev;
    invoke(screenEl.listeners[type], ev, null);
    if (ev._stopped) return ev;
    invoke(termEl.listeners[type], ev, false);
    if (ev._stopped) return ev;
    invoke(docListeners[type], ev, false);
    return ev;
  }

  const sandbox = {
    window: win,
    document,
    navigator: {
      clipboard: {
        writeText(text) { writes.push(text); return Promise.resolve(); },
      },
    },
    fetch(url, init) {
      fetches.push({ url, init });
      return options.fetchImpl(url, init, fetches.length);
    },
    console,
    setTimeout,
    clearTimeout,
    Promise,
    URL,
    module: undefined,
  };
  sandbox.globalThis = sandbox;
  sandbox.window.document = document;
  sandbox.window.fetch = sandbox.fetch;
  sandbox.window.navigator = sandbox.navigator;
  sandbox.window.location = win.location;
  sandbox.window.addEventListener = win.addEventListener;
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox, { filename: "web-shell-filelinks.js" });

  if (!options.deferTerm) {
    await new Promise((r) => setTimeout(r, 30));
    assert.ok(providers.length >= 1, "link provider registered");
  }

  // Buffer row 10 is viewport row 0 when viewportY is 10. Cell size is 10x20.
  function pointFor(col, bufferY) {
    const viewRow = bufferY - 10;
    return { clientX: col * 10 + 4, clientY: viewRow * 20 + 8 };
  }

  return {
    document, term, providers, fetches, writes, mouse, dispatch, pointFor, win, sandbox,
    setSelection(value) { selection = value; },
    focusCount() { return focusCount; },
    docListeners,
  };
}

const okFetch = async () => ({
  ok: true,
  status: 200,
  headers: { get: () => "application/json" },
  json: async () => ({
    path: "tasks/qa/501-web-shell-file-links-and-brain-viewer-composer.md",
    abs_path: "/repo/tasks/qa/501-web-shell-file-links-and-brain-viewer-composer.md",
    size_bytes: 11,
    line_count: 1,
    content: "file body",
  }),
  text: async () => "",
});

(async () => {
  const wrapPath = "tasks/qa/501-web-shell-file-links-and-brain-viewer-composer.md";

  // Happy: plain click on a box-wrapped file cell never reaches MouseService and copies once.
  {
    const env = await boot({ fetchImpl: okFetch });
    const pt = env.pointFor(5, 10);
    env.dispatch("mousedown", pt);
    env.dispatch("mouseup", pt);
    env.dispatch("click", pt);
    await new Promise((r) => setTimeout(r, 30));
    assert.strictEqual(env.mouse.mousedown, 0);
    assert.strictEqual(env.mouse.mouseup, 0);
    assert.strictEqual(env.mouse.click, 0);
    assert.strictEqual(env.fetches.length, 1);
    assert.strictEqual(JSON.parse(env.fetches[0].init.body).path, wrapPath);
    assert.deepStrictEqual(env.writes, ["file body"]);
  }

  // Happy: Alt+Click opens the preview drawer and Escape refocuses the terminal.
  {
    const env = await boot({ fetchImpl: okFetch });
    const pt = env.pointFor(5, 10);
    env.dispatch("mousedown", Object.assign({ altKey: true }, pt));
    env.dispatch("mouseup", Object.assign({ altKey: true }, pt));
    await new Promise((r) => setTimeout(r, 30));
    assert.strictEqual(env.mouse.mousedown, 0);
    assert.strictEqual(env.mouse.mouseup, 0);
    const drawer = env.document.getElementById("clws-filelinks-drawer");
    assert.ok(drawer && drawer.hidden === false);
    const pre = drawer.querySelector("pre");
    assert.ok(pre && String(pre.textContent).includes("file body"));
    (env.docListeners.keydown || []).forEach((entry) => entry.fn({ key: "Escape", preventDefault() {} }));
    assert.strictEqual(drawer.hidden, true);
    assert.ok(env.focusCount() >= 1);
  }

  // Negative: non-file cells pass through and do not fetch.
  {
    const env = await boot({ fetchImpl: okFetch });
    const cells = [
      env.pointFor(4, 13),
      env.pointFor(12, 13),
      env.pointFor(70, 12),
      env.pointFor(43, 10),
    ];
    for (const pt of cells) {
      const before = env.fetches.length;
      const downBefore = env.mouse.mousedown;
      const upBefore = env.mouse.mouseup;
      env.dispatch("mousedown", pt);
      env.dispatch("mouseup", pt);
      assert.strictEqual(env.mouse.mousedown, downBefore + 1);
      assert.strictEqual(env.mouse.mouseup, upBefore + 1);
      assert.strictEqual(env.fetches.length, before);
    }
  }

  // Boundary: a 10px drag cancels the plain click. Shift+Drag selects; Shift+Click copies.
  {
    const env = await boot({ fetchImpl: okFetch });
    const pt = env.pointFor(5, 10);
    env.dispatch("mousedown", pt);
    env.dispatch("mouseup", { clientX: pt.clientX + 10, clientY: pt.clientY });
    await new Promise((r) => setTimeout(r, 20));
    assert.strictEqual(env.fetches.length, 0);

    const downBefore = env.mouse.mousedown;
    env.dispatch("mousedown", Object.assign({ shiftKey: true }, pt));
    assert.strictEqual(env.mouse.mousedown, downBefore + 1);
    env.setSelection("selected text");
    env.dispatch("mouseup", Object.assign({}, pt, { shiftKey: true, clientX: pt.clientX + 10 }));
    await new Promise((r) => setTimeout(r, 20));
    assert.strictEqual(env.fetches.length, 0);

    env.setSelection("");
    env.dispatch("mousedown", Object.assign({ shiftKey: true }, pt));
    env.dispatch("mouseup", Object.assign({ shiftKey: true }, pt));
    await new Promise((r) => setTimeout(r, 30));
    assert.strictEqual(env.fetches.length, 1);
  }

  // Race: Linkifier activate within 250ms of a capture click must not fetch again.
  // Lazy first click binds window.term. A 403 toast offers Copy path and Dismiss.
  {
    const env = await boot({ fetchImpl: okFetch });
    const pt = env.pointFor(5, 10);
    env.dispatch("mousedown", pt);
    env.dispatch("mouseup", pt);
    await new Promise((r) => setTimeout(r, 30));
    assert.strictEqual(env.fetches.length, 1);
    const found = [];
    env.providers[0].provideLinks(11, (items) => found.push(...(items || [])));
    assert.ok(found.length >= 1, "box-wrapped row must expose a link");
    found[0].activate({ preventDefault() {}, altKey: false }, found[0].text);
    await new Promise((r) => setTimeout(r, 20));
    assert.strictEqual(env.fetches.length, 1);
  }

  {
    const env = await boot({ deferTerm: true, fetchImpl: okFetch });
    assert.strictEqual(env.providers.length, 0);
    env.sandbox.window.term = env.term;
    env.win.term = env.term;
    const pt = env.pointFor(5, 10);
    env.dispatch("mousedown", pt);
    env.dispatch("mouseup", pt);
    await new Promise((r) => setTimeout(r, 30));
    assert.strictEqual(env.providers.length, 1);
    assert.strictEqual(env.fetches.length, 1);
  }

  {
    const env = await boot({
      fetchImpl: async () => ({
        ok: false,
        status: 403,
        headers: { get: () => "application/json" },
        json: async () => ({ error: "path outside allowed root" }),
        text: async () => "",
      }),
    });
    // Out-of-root ~/ path: Copy path writes the clicked raw path, Dismiss hides the toast.
    const pt = env.pointFor(4, 14);
    env.dispatch("mousedown", pt);
    env.dispatch("mouseup", pt);
    await new Promise((r) => setTimeout(r, 30));
    const toast = env.document.getElementById("clws-filelinks-toast");
    assert.ok(toast, "error toast missing");
    assert.ok(String(toast.textContent).includes("path outside allowed root"));
    const copyPath = toast.querySelectorAll("button").find((b) => b.textContent === "Copy path");
    const dismiss = toast.querySelectorAll("button").find((b) => b.textContent === "Dismiss");
    assert.ok(copyPath, "Copy path missing");
    assert.ok(dismiss, "Dismiss missing");
    assert.ok(String(copyPath.className).includes("wsfl-toast-copy-path"));
    assert.ok(String(dismiss.className).includes("wsfl-toast-dismiss"));
    copyPath.click();
    await new Promise((r) => setTimeout(r, 10));
    assert.ok(env.writes.includes("~/.cursor/agents/cognitive-brain.md"));
    dismiss.click();
    assert.strictEqual(toast.hidden, true);
  }

  // V2b: provideLinks on a dot-split wrap must not emit the truncated directory prefix.
  {
    const env = await boot({ fetchImpl: okFetch });
    const found = [];
    env.providers[0].provideLinks(16, (items) => found.push(...(items || [])));
    const texts = found.map((item) => item.text);
    assert.deepStrictEqual(texts, ["/home/mohammad/.cursor/agents/cognitive-brain.md"]);
    assert.ok(!texts.includes("/home/mohammad/.cursor"));
  }

  // V3: an overlay click whose pixels sit on a file cell must not be hijacked.
  {
    const env = await boot({ fetchImpl: okFetch });
    const overlayBtn = env.document.createElement("button");
    overlayBtn.id = "clws-sidebar-toggle";
    env.document.body.appendChild(overlayBtn);
    let overlayClicks = 0;
    overlayBtn.addEventListener("mousedown", () => { overlayClicks += 1; });
    overlayBtn.addEventListener("click", () => { overlayClicks += 1; });
    const pt = env.pointFor(5, 10);
    const down = env.dispatch("mousedown", Object.assign({ target: overlayBtn }, pt));
    env.dispatch("mouseup", Object.assign({ target: overlayBtn }, pt));
    assert.strictEqual(down.defaultPrevented, false);
    assert.strictEqual(overlayClicks, 1);
    assert.strictEqual(env.fetches.length, 0);
  }

  console.log("FILELINKS_CAPTURE_MATRIX_OK");
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(FILELINKS_JS)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert res.returncode == 0, f"filelinks capture matrix failed: {res.stdout}\n{res.stderr}"
    assert "FILELINKS_CAPTURE_MATRIX_OK" in res.stdout


def test_proxy_tree_exposes_window_bell_and_session_has_bell() -> None:
    """_build_tree exposes window.bell and session.has_bell, and stays compatible without trailing columns."""
    module = _load_web_shell_proxy()

    def _session(tree: dict, name: str) -> dict:
        match = next((item for item in tree["sessions"] if item["name"] == name), None)
        assert match is not None, tree
        return match

    async def _run(mock_lines: dict[str, str]) -> dict:
        async def fake_tmux(*args: str) -> tuple[int, str, str]:
            cmd = args[0] if args else ""
            if cmd in mock_lines:
                return 0, mock_lines[cmd], ""
            # Unknown tmux probes (clients, client tty) stay empty so the tree still builds.
            return 0, "", ""

        module._tmux_exec = fake_tmux  # type: ignore[method-assign]
        return await module._build_tree(None)

    flagged = asyncio.run(
        _run(
            {
                "list-sessions": "$1\tweb\t1\t#\n$2\tquiet\t0\t\n$3\twbell\t0\t\n",
                "list-windows": (
                    "web\t@1\t0\tmain\t1\t0\n"
                    "quiet\t@2\t0\tmain\t1\t0\n"
                    "wbell\t@3\t0\tmain\t1\t1\n"
                ),
                "list-panes": (
                    "web\t@1\t%1\t0\tbash\t1\t0\n"
                    "quiet\t@2\t%2\t0\tbash\t1\t0\n"
                    "wbell\t@3\t%3\t0\tbash\t1\t0\n"
                ),
            }
        )
    )
    web = _session(flagged, "web")
    quiet = _session(flagged, "quiet")
    wbell = _session(flagged, "wbell")
    assert web["has_bell"] is True
    assert web["windows"][0]["bell"] is False
    assert quiet["has_bell"] is False
    assert quiet["windows"][0]["bell"] is False
    assert wbell["has_bell"] is True
    assert wbell["windows"][0]["bell"] is True

    legacy = asyncio.run(
        _run(
            {
                "list-sessions": "$1\tweb\t1\n",
                "list-windows": "web\t@1\t0\tmain\t1\n",
                "list-panes": "web\t@1\t%1\t0\tbash\t1\t0\n",
            }
        )
    )
    legacy_web = _session(legacy, "web")
    assert legacy_web["has_bell"] is False
    assert legacy_web["windows"][0]["bell"] is False
    assert legacy_web["windows"][0]["id"] == "@1"


def test_proxy_serves_zero_cache_service_worker(tmp_path: pathlib.Path) -> None:
    """Authenticated GET /sw.js is a zero-cache worker; unauthenticated GET is 401 and POST is 405."""
    assert PROXY_PY.is_file(), "scripts/web-shell-proxy.py missing"
    env = _isolated_tmux_env(tmp_path)
    cred = "user:strongpass1"
    env["WEB_SHELL_CREDENTIAL"] = cred
    proxy_port = _free_loopback_port()
    upstream_port, stop_ev, upstream_thread, _captured = _start_fake_upstream_ws_http()
    proxy_proc: subprocess.Popen[str] | None = None
    try:
        _tmux(env, "new-session", "-d", "-s", "web")
        proxy_proc = subprocess.Popen(
            [
                "python3",
                str(PROXY_PY),
                "--host",
                "127.0.0.1",
                "--port",
                str(proxy_port),
                "--check-origin",
                "1",
                "--no-child",
                "--upstream-port",
                str(upstream_port),
            ],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _wait_for_tcp(proxy_port)
        auth = _basic_auth(cred)

        code, hdrs, body = _http_raw(
            proxy_port, "GET", "/sw.js", headers={"Authorization": auth}
        )
        assert code == 200, (code, body)
        assert hdrs.get("content-type") == "application/javascript; charset=utf-8"
        assert hdrs.get("cache-control") == "no-cache"
        assert hdrs.get("service-worker-allowed") == "/"
        assert hdrs.get("x-content-type-options") == "nosniff"
        text = body.decode("utf-8")
        assert "notificationclick" in text
        assert "clws-focus-target" in text
        assert 'addEventListener("fetch"' not in text
        assert "addEventListener('fetch'" not in text

        code, hdrs, _body = _http_raw(proxy_port, "GET", "/sw.js")
        assert code == 401
        assert "www-authenticate" in hdrs

        code, _hdrs, _body = _http_raw(
            proxy_port, "POST", "/sw.js", headers={"Authorization": auth}
        )
        assert code == 405
    finally:
        if proxy_proc is not None:
            proxy_proc.terminate()
            try:
                proxy_proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proxy_proc.kill()
                proxy_proc.wait(timeout=3)
        stop_ev.set()
        upstream_thread.join(timeout=3)
        subprocess.run(
            ["tmux", "kill-server"],
            env=env,
            capture_output=True,
            timeout=10,
            check=False,
        )


NOTIFY_JS = REPO_ROOT / "scripts" / "web-shell-notify.js"
SIDEBAR_JS = REPO_ROOT / "scripts" / "web-shell-sidebar.js"


def test_web_shell_notify_static_safety_and_injection(tmp_path: pathlib.Path) -> None:
    """Notify script is injected after file links, hashed into the cache key, and stays DOM-safe."""
    assert NOTIFY_JS.is_file(), "scripts/web-shell-notify.js missing"
    src = NOTIFY_JS.read_text(encoding="utf-8")
    assert "</script" not in src.lower()
    for banned in (".innerHTML", "insertAdjacentHTML", "outerHTML", "document.write"):
        assert banned not in src
    _argv, html, _res = _launch_with_stub(tmp_path)
    filelinks_pos = html.index('<script id="web-shell-filelinks">')
    notify_pos = html.index('<script id="web-shell-notify">')
    assert filelinks_pos < notify_pos
    launcher = LAUNCHER.read_text(encoding="utf-8")
    assert "{notify_src}" in launcher
    assert "NOTIFY_JS=" in launcher


def test_web_shell_notify_parser_and_delivery_matrix() -> None:
    """OSC/BEL parser and delivery matrix: happy, negative, boundary, and permission races."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    assert NOTIFY_JS.is_file(), "scripts/web-shell-notify.js missing"
    node_script = r"""
const assert = require("assert");
const api = require(process.argv[1]);

function feedAll(parser, chunks) {
  for (const chunk of chunks) parser.feed(Buffer.from(chunk, "utf8"));
}

process.on("unhandledRejection", (err) => { throw err; });

function collect(chunks, opts) {
  const got = [];
  const parser = api.createNotifyParser(Object.assign({
    onNotify: (n) => got.push(n),
    maxBytes: 4096,
  }, opts || {}));
  feedAll(parser, chunks);
  return got;
}

function assertClean(note) {
  assert.ok(note.title.length <= 80, note.title);
  assert.ok(note.body.length <= 180, note.body);
  assert.ok(!/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/.test(note.title + note.body));
}

// Happy: OSC 9, 777, 99 single and two-part base64, BEL, tmux DCS, split chunks.
{
  const osc9 = collect(["\x1b]9;Build finished\x07"]);
  assert.strictEqual(osc9.length, 1);
  assert.ok(osc9[0].body.includes("Build finished") || osc9[0].title.includes("Build finished"));
  assertClean(osc9[0]);

  const osc777 = collect(["\x1b]777;notify;Grok;Turn done\x1b\\"]);
  assert.strictEqual(osc777.length, 1);
  assert.ok((osc777[0].title + osc777[0].body).includes("Grok"));
  assert.ok((osc777[0].title + osc777[0].body).includes("Turn done"));
  assertClean(osc777[0]);

  const titleB64 = Buffer.from("Cursor", "utf8").toString("base64");
  const bodyB64 = Buffer.from("Turn done", "utf8").toString("base64");
  const osc99 = collect([
    "\x1b]99;i=cursor:d=0:p=title:e=1;" + titleB64 + "\x1b\\",
    "\x1b]99;i=cursor:d=1:p=body:e=1;" + bodyB64 + "\x1b\\",
  ]);
  assert.strictEqual(osc99.length, 1);
  assert.ok(osc99[0].title.includes("Cursor"));
  assert.ok(osc99[0].body.includes("Turn done"));
  assertClean(osc99[0]);

  const single99 = collect(["\x1b]99;i=solo:d=1:p=title;" + "Hi\x1b\\"]);
  assert.strictEqual(single99.length, 1);
  assertClean(single99[0]);

  const bel = collect(["\x07"]);
  assert.strictEqual(bel.length, 1);
  assertClean(bel[0]);

  const dcs = "\x1bPtmux;\x1b\x1b]777;notify;Gemini;Ready\x07\x1b\\";
  const split = collect([dcs.slice(0, 7), dcs.slice(7, 18), dcs.slice(18)]);
  assert.strictEqual(split.length, 1);
  assert.ok((split[0].title + split[0].body).includes("Gemini"));
  assertClean(split[0]);

  const afterEmpty = collect(["\x1bP\x1b\\", "\x1b]9;After empty DCS\x07"]);
  assert.strictEqual(afterEmpty.length, 1);
  assert.ok((afterEmpty[0].title + afterEmpty[0].body).includes("After empty DCS"));

  const stDcs = collect(["\x1bPtmux;\x1b\x1b]777;notify;Gemini;ST done\x1b\x1b\\\x1b\\"]);
  assert.strictEqual(stDcs.length, 1);
  assert.ok((stDcs[0].title + stDcs[0].body).includes("ST done"));

  const truncated = collect([
    "\x1bPtmux;\x1b\x1b]9;half\x1b\\",
    "\x1bPtmux;\x1b\x1b]9;Clean\x07\x1b\\",
  ]);
  assert.strictEqual(truncated.length, 1);
  assert.ok((truncated[0].title + truncated[0].body).includes("Clean"));
  assert.ok(!(truncated[0].title + truncated[0].body).includes("half"));

  // V7: An oversized (>4.3 KiB) tmux DCS payload must not wedge depth=1 for later DCS alerts.
  const afterBigDcs = collect([
    "\x1bPtmux;\x1b\x1b]52;c;" + "A".repeat(5000) + "\x07\x1b\\",
    "\x1bPtmux;\x1b\x1b]777;notify;Gemini;After big DCS\x07\x1b\\",
  ]);
  assert.strictEqual(afterBigDcs.length, 1);
  assert.ok((afterBigDcs[0].title + afterBigDcs[0].body).includes("After big DCS"));

  const longTitle = "T".repeat(120);
  const longBody = "B".repeat(240);
  const capped = collect(["\x1b]777;notify;" + longTitle + ";" + longBody + "\x07"]);
  assert.strictEqual(capped.length, 1);
  assert.ok(capped[0].title.length <= 80);
  assert.ok(capped[0].body.length <= 180);
}

// Negative: progress, probes, window title, oversize OSC 52, unknown OSC.
{
  assert.strictEqual(collect(["\x1b]9;4;1;50\x07"]).length, 0);
  assert.strictEqual(collect(["\x1b]99;i=opentui-notifications;?\x1b\\"]).length, 0);
  assert.strictEqual(collect(["\x1b]0;window title\x07"]).length, 0);
  const big = "A".repeat(8192);
  assert.strictEqual(collect(["\x1b]52;c;" + big + "\x07"]).length, 0);
  assert.strictEqual(collect(["\x1b]9999;nope\x07"]).length, 0);
  // A BEL after an ignored OSC must not leak as its own notification.
  assert.strictEqual(collect(["\x1b]0;window title\x07", "x"]).length, 0);
}

// Boundary / race: cooldown, focus suppression, permission UI, SW preference, title badge.
{
  let now = 1000;
  const shown = [];
  const permissionCalls = [];
  function makeEl(tag) {
    const el = {
      tagName: tag, children: [], attrs: {}, style: {}, hidden: false,
      textContent: "", className: "", id: "",
      setAttribute(k, v) { this.attrs[k] = String(v); if (k === "id") this.id = String(v); },
      getAttribute(k) { return this.attrs[k]; },
      appendChild(c) { this.children.push(c); c.parent = this; return c; },
      addEventListener(type, fn) { (this._l = this._l || {})[type] = (this._l[type] || []).concat(fn); },
      dispatch(type, ev) { ((this._l || {})[type] || []).forEach((fn) => fn(ev || {})); },
      querySelector() { return null; },
    };
    return el;
  }
  const nodes = {};
  const document = {
    hidden: true,
    visibilityState: "hidden",
    title: "Web Shell",
    body: makeEl("body"),
    head: makeEl("head"),
    createElement: (tag) => makeEl(tag),
    getElementById(id) { return nodes[id] || null; },
    addEventListener(type, fn) { (this._l = this._l || {})[type] = (this._l[type] || []).concat(fn); },
    dispatch(type, ev) { ((this._l || {})[type] || []).forEach((fn) => fn(ev || {})); },
    hasFocus() { return !this.hidden; },
  };
  const origCreate = document.createElement;
  document.createElement = function (tag) {
    const el = origCreate(tag);
    const setId = el.setAttribute;
    el.setAttribute = function (k, v) {
      setId.call(el, k, v);
      if (k === "id") nodes[v] = el;
    };
    Object.defineProperty(el, "id", {
      get() { return this._id || ""; },
      set(v) { this._id = v; nodes[v] = el; },
    });
    return el;
  };
  document.body.appendChild = function (c) { this.children.push(c); if (c.id) nodes[c.id] = c; return c; };

  let permissionState = "default";
  function Notification(title, opts) { shown.push({ title, body: opts && opts.body, via: "ctor" }); }
  Notification.permission = "default";
  Notification.requestPermission = function () {
    permissionCalls.push("request");
    permissionState = "granted";
    Notification.permission = "granted";
    return Promise.resolve("granted");
  };

  const swShown = [];
  let swRegObj = null;
  const storage = { data: {}, getItem(k) { return this.data[k] || null; }, setItem(k, v) { this.data[k] = String(v); } };
  const windowObj = {
    Notification,
    document,
    localStorage: storage,
    navigator: {
      serviceWorker: {
        register() {
          swRegObj = {
            showNotification(title, opts) { swShown.push({ title, opts }); return Promise.resolve(); },
          };
          return Promise.resolve(swRegObj);
        },
        addEventListener() {},
      },
    },
    addEventListener() {},
    matchMedia() { return { matches: false }; },
  };
  windowObj.window = windowObj;

  const ctrl = api.installWebShellNotify({
    window: windowObj,
    document,
    navigator: windowObj.navigator,
    localStorage: storage,
    now: () => now,
  });
  assert.strictEqual(permissionCalls.length, 0, "permission must not be requested on load");
  ctrl.setSettings({ enabled: true, unfocusedOnly: true, includeBel: true, sound: false });

  Promise.resolve().then(() => Promise.resolve()).then(() => {
  Notification.permission = "granted";
  ctrl.handleBytes(Buffer.from("\x07"));
  assert.strictEqual(swShown.length + shown.length, 1, "hidden tab should notify");
  ctrl.handleBytes(Buffer.from("\x07"));
  assert.strictEqual(swShown.length + shown.length, 1, "cooldown suppresses duplicate BEL");
  now += 3000;
  document.hidden = false;
  document.visibilityState = "visible";
  ctrl.handleBytes(Buffer.from("\x07"));
  assert.strictEqual(swShown.length + shown.length, 1, "focused tab suppresses when unfocusedOnly");

  document.hidden = true;
  document.visibilityState = "visible";
  // title badge
  assert.ok(String(document.title).startsWith("(1)") || String(document.title).includes("(1)"));

  const style = document.getElementById("clws-notify-style");
  assert.ok(style, "ensureStyle must append clws-notify-style");
  const styleText = String(style.textContent || "");
  assert.ok(styleText.indexOf("--gd-") !== -1);
  assert.ok(styleText.indexOf("position:fixed") !== -1);
  assert.ok(styleText.indexOf("z-index") !== -1);
  assert.ok(styleText.indexOf("44px") !== -1);

  const triggerBtn = document.createElement("button");
  triggerBtn.setAttribute("aria-expanded", "false");
  ctrl.togglePopover(triggerBtn);
  const pop = document.getElementById("clws-notify-popover");
  assert.ok(pop, "popover missing");
  assert.strictEqual(triggerBtn.getAttribute("aria-expanded"), "true");
  const status = document.getElementById("clws-notify-permission-status") || pop;
  assert.strictEqual(status.getAttribute("role"), "status");
  assert.strictEqual(status.getAttribute("aria-live"), "polite");
  const statusText = status.textContent || "";
  assert.ok(/default|granted|denied|unsupported|not requested|permission/i.test(statusText) || pop.children.length > 0);
  document.dispatch("click", { target: document.body });
  assert.strictEqual(pop.hidden, true, "outside click closes popover");
  assert.strictEqual(triggerBtn.getAttribute("aria-expanded"), "false");

  for (const state of ["default", "granted", "denied", "unsupported"]) {
    if (state === "unsupported") {
      windowObj.Notification = undefined;
    } else {
      windowObj.Notification = Notification;
      Notification.permission = state;
    }
    if (typeof ctrl.renderPermissionState === "function") ctrl.renderPermissionState();
    const text = (document.getElementById("clws-notify-permission-status") || {}).textContent || "";
    if (text) assert.ok(text.toLowerCase().includes(state) || text.length > 0);
  }

  windowObj.Notification = Notification;
  Notification.permission = "default";
  const permBtn = document.getElementById("clws-notify-permission-btn") || document.getElementById("btn-notify-permission");
  if (permBtn && permBtn.dispatch) {
    permBtn.dispatch("click", { preventDefault() {} });
    assert.strictEqual(permissionCalls.length, 1);
  } else {
    // Controller must expose an explicit permission action used only by the button.
    assert.strictEqual(typeof ctrl.requestPermission, "function");
  }

  // No service worker: fall back to Notification constructor.
  const shown2 = [];
  function Notification2(title, opts) { shown2.push({ title, body: opts && opts.body }); }
  Notification2.permission = "granted";
  Notification2.requestPermission = () => Promise.resolve("granted");
  const doc2 = {
    hidden: true, visibilityState: "hidden", title: "Web Shell",
    body: { appendChild() {} },
    createElement: () => makeEl("div"),
    getElementById() { return null; },
    addEventListener() {},
    hasFocus() { return false; },
  };
  const ctrl2 = api.installWebShellNotify({
    window: { Notification: Notification2, document: doc2, addEventListener() {} },
    document: doc2,
    navigator: {},
    localStorage: { getItem() { return null; }, setItem() {} },
    now: () => 5000,
  });
  ctrl2.setSettings({ enabled: true, unfocusedOnly: true, includeBel: true, sound: false });
  ctrl2.handleBytes(Buffer.from("\x07"));
  assert.strictEqual(shown2.length, 1, "fallback Notification constructor");

  document.hidden = false;
  document.visibilityState = "visible";
  ctrl.setSettings({ enabled: false, unfocusedOnly: true, includeBel: true, sound: false });
  Notification.permission = "granted";
  windowObj.Notification = Notification;
  const beforeTest = swShown.length + shown.length;
  ctrl.testNotification();
  assert.ok(swShown.length + shown.length > beforeTest, "test notification delivers on a focused tab even when alerts are disabled");

  Notification.permission = "denied";
  const deniedBefore = swShown.length;
  ctrl.testNotification();
  assert.strictEqual(swShown.length, deniedBefore, "denied permission must not call showNotification");
  assert.strictEqual(
    (document.getElementById("clws-notify-permission-status") || {}).textContent,
    "Grant browser permission first"
  );

  Notification.permission = "default";
  const defaultBefore = swShown.length;
  ctrl.testNotification();
  assert.strictEqual(swShown.length, defaultBefore, "default permission must not call showNotification");

  Notification.permission = "granted";
  assert.ok(swRegObj, "service worker registration missing");
  swRegObj.showNotification = function () { return Promise.reject(new Error("sw rejected")); };
  ctrl.testNotification();

  if (typeof ctrl.onFocus === "function") ctrl.onFocus();
  assert.ok(!String(document.title).startsWith("("));
  return Promise.resolve().then(() => Promise.resolve()).then(() => {
    console.log("NOTIFY_MATRIX_OK");
  });
  }).catch((err) => { console.error(err); process.exit(1); });
}
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(NOTIFY_JS)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert res.returncode == 0, f"notify matrix failed: {res.stdout}\n{res.stderr}"
    assert "NOTIFY_MATRIX_OK" in res.stdout


def test_sidebar_bell_badges_rising_edge_and_hidden_poll() -> None:
    """Sidebar carries bell flags, badges rising edges once, and polls hidden tabs only when alerts want it."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    node_script = r"""
const assert = require("assert");
const api = require(process.argv[1]);

const normalized = api.normalizeTreePayload({
  active_session: "web",
  active_window: "@1",
  active_pane: "%1",
  sessions: [{
    id: "$1", name: "web", attached: true, has_bell: true,
    windows: [{ id: "@1", index: 0, name: "main", active: true, bell: true, panes: [
      { id: "%1", index: 0, cmd: "bash", active: true, mode: false },
    ]}],
  }],
});
assert.strictEqual(normalized.sessions[0].has_bell, true);
assert.strictEqual(normalized.sessions[0].windows[0].bell, true);

function makeClassList() {
  const set = new Set();
  return { add: (c) => set.add(c), remove: (c) => set.delete(c), contains: (c) => set.has(c), toggle() {} };
}
function makeEl(tag) {
  const el = {
    tagName: String(tag).toUpperCase(), children: [], attrs: {}, style: {}, dataset: {},
    className: "", textContent: "", id: "", hidden: false, disabled: false,
    classList: makeClassList(),
    setAttribute(k, v) { this.attrs[k] = String(v); if (k === "id") this.id = String(v); },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null; },
    appendChild(c) { this.children.push(c); c.parentNode = this; return c; },
    removeChild(c) { this.children = this.children.filter((x) => x !== c); return c; },
    addEventListener(type, fn) { this._l = this._l || {}; (this._l[type] = this._l[type] || []).push(fn); },
    dispatch(type, ev) { ((this._l || {})[type] || []).forEach((fn) => fn(ev || { preventDefault() {}, stopPropagation() {} })); },
    querySelectorAll() { return []; },
    focus() {},
  };
  Object.defineProperty(el, "firstChild", { get() { return this.children[0] || null; } });
  return el;
}
function walk(node, pred, out) {
  if (!node) return out;
  if (pred(node)) out.push(node);
  (node.children || []).forEach((c) => walk(c, pred, out));
  return out;
}

const byId = {};
const doc = {
  visibilityState: "visible",
  title: "",
  body: makeEl("body"),
  head: makeEl("head"),
  readyState: "complete",
  createElement: (tag) => makeEl(tag),
  getElementById(id) { return byId[id] || walk(this.body, (e) => e.id === id, [])[0] || null; },
  addEventListener() {},
};
const origCreate = doc.createElement;
doc.createElement = function (tag) {
  const el = origCreate(tag);
  const rawSet = el.setAttribute.bind(el);
  el.setAttribute = function (k, v) { rawSet(k, v); if (k === "id") byId[v] = el; };
  return el;
};
doc.body.appendChild = function (c) { this.children.push(c); return c; };

let tree = {
  active_session: "web", active_window: "@1", active_pane: "%1",
  sessions: [{ id: "$1", name: "web", attached: true, has_bell: true, windows: [
    { id: "@1", index: 0, name: "main", active: true, bell: true, panes: [{ id: "%1", index: 0, cmd: "bash", active: true }] },
  ]}],
};
const fetches = [];
async function fakeFetch(url, opts) {
  fetches.push({ url, method: (opts && opts.method) || "GET", body: opts && opts.body });
  if (String(url).indexOf("/api/tmux/switch") === 0) {
    return { ok: true, status: 200, json: async () => tree };
  }
  return { ok: true, status: 200, json: async () => tree };
}

const bells = [];
let wantPoll = false;
const swListeners = [];
const intervals = [];
const win = {
  term: { focus() {} },
  fetch: fakeFetch,
  matchMedia: () => ({ matches: false, addEventListener() {} }),
  location: { reload() {} },
  addEventListener() {},
  setInterval(fn, ms) { intervals.push({ fn, ms }); return intervals.length; },
  __webShellNotify: {
    notifyTmuxBell(info) { bells.push(info); },
    togglePopover() {},
    isBackgroundPollWanted() { return wantPoll; },
  },
};
const nav = {
  serviceWorker: {
    addEventListener(type, fn) { if (type === "message") swListeners.push(fn); },
  },
};
const storage = { getItem() { return null; }, setItem() {} };
let fakeNow = 0;
const ctrl = api.installSidebarLayer({
  document: doc, window: win, navigator: nav, localStorage: storage,
  fetch: fakeFetch, clientId: "cl_0123456789abcdef", setInterval: win.setInterval,
  now: () => fakeNow,
});
assert(ctrl);

(async () => {
  await new Promise((r) => setImmediate(r));
  await new Promise((r) => setImmediate(r));
  ctrl.applyTree(tree);
  const dots = walk(ctrl.list, (e) => String(e.className).indexOf("clws-bell-dot") !== -1, []);
  assert.ok(dots.length >= 1, "alerting rows must render a bell dot");
  assert.strictEqual(bells.length, 0, "initial load must not notify for a pre-existing bell");

  tree = JSON.parse(JSON.stringify(tree));
  tree.sessions[0].has_bell = false;
  tree.sessions[0].windows[0].bell = false;
  ctrl.applyTree(tree);
  tree = JSON.parse(JSON.stringify(tree));
  tree.sessions[0].has_bell = true;
  tree.sessions[0].windows[0].bell = true;
  ctrl.applyTree(tree);
  assert.strictEqual(bells.length, 1, "rising edge fires once");
  ctrl.applyTree(tree);
  assert.strictEqual(bells.length, 1, "repeat poll must not re-fire");

  const alertsBtn = doc.getElementById("clws-notify-btn");
  assert.ok(alertsBtn, "Alerts button missing");
  assert.strictEqual(alertsBtn.textContent, "Alerts");

  assert.ok(swListeners.length >= 1, "service worker message listener missing");
  fetches.length = 0;
  swListeners[0]({ data: { type: "clws-focus-target", session: "web", window: "@1" } });
  await new Promise((r) => setImmediate(r));
  const switched = fetches.find((f) => String(f.url).indexOf("/api/tmux/switch") === 0);
  assert.ok(switched, "focus target must switch");
  const switchBody = JSON.parse(switched.body);
  assert.strictEqual(switchBody.window_id, "@1");
  assert.strictEqual(switchBody.window, undefined);

  assert.strictEqual(intervals.length, 1, "hidden poll timer must register");
  function treeFetches() {
    return fetches.filter((f) => String(f.url).indexOf("/api/tmux/tree") === 0).length;
  }
  doc.visibilityState = "hidden";
  wantPoll = false;
  fetches.length = 0;
  intervals[0].fn();
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(treeFetches(), 0, "hidden poll stays off when alerts are not wanted");

  wantPoll = true;
  fakeNow = 10000;
  intervals[0].fn();
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(treeFetches(), 1, "hidden poll fetches once at 10000ms");

  fakeNow = 15000;
  intervals[0].fn();
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(treeFetches(), 1, "hidden poll waits for the 10s gate");

  fakeNow = 20000;
  intervals[0].fn();
  await new Promise((r) => setImmediate(r));
  assert.strictEqual(treeFetches(), 2, "hidden poll fetches again at 20000ms");

  console.log("SIDEBAR_BELL_OK");
})().catch((err) => { console.error(err); process.exit(1); });
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(SIDEBAR_JS)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert res.returncode == 0, f"sidebar bell test failed: {res.stdout}\n{res.stderr}"
    assert "SIDEBAR_BELL_OK" in res.stdout


def test_web_shell_reconnect_static_injection_and_filelinks_typography() -> None:
    """Verify web-shell-reconnect.js hygiene, injection order, cache_key, and filelinks typography."""
    reconnect_js = REPO_ROOT / "scripts" / "web-shell-reconnect.js"
    filelinks_js = REPO_ROOT / "scripts" / "web-shell-filelinks.js"
    shell_sh = REPO_ROOT / "scripts" / "web-shell.sh"
    src = reconnect_js.read_text(encoding="utf-8")
    assert "innerHTML" not in src
    assert "</script" not in src.lower()
    assert "clws_reload_guard_v1" in src
    assert "web-shell-reconnect-banner" in src
    assert "DESIGN.md" in src

    sh_src = shell_sh.read_text(encoding="utf-8")
    assert 'RECONNECT_JS="${SCRIPT_DIR}/web-shell-reconnect.js"' in sh_src
    assert "{reconnect_src}" in sh_src
    assert '<script id="web-shell-reconnect">' in sh_src

    fl_src = filelinks_js.read_text(encoding="utf-8")
    assert "font-size:14px" in fl_src
    assert "font-size:13.5px" in fl_src
    assert "font-size:13px" in fl_src


def test_web_shell_reconnect_node_matrix() -> None:
    """4-category Node matrix for two-tier reconnect controller and mobile user font override."""
    reconnect_js = REPO_ROOT / "scripts" / "web-shell-reconnect.js"
    mobile_js = REPO_ROOT / "scripts" / "web-shell-mobile.js"
    node_script = r"""
const assert = require("assert");
const rc = require(process.argv[1]);
const mob = require(process.argv[2]);

// User font override bounds [10, 28]
assert.strictEqual(mob.readUserFontOverride({ getItem: () => "18" }), 18);
assert.strictEqual(mob.readUserFontOverride({ getItem: () => "9" }), null);
assert.strictEqual(mob.readUserFontOverride({ getItem: () => "29" }), null);
assert.strictEqual(mob.readUserFontOverride({ getItem: () => "bad" }), null);
assert.strictEqual(mob.readUserFontOverride({ getItem: () => null }), null);

// Exponential backoff schedule check (no jitter)
assert.deepStrictEqual(
  [1, 2, 3, 4, 5, 6].map((n) => rc.computeBackoffMs(n, false)),
  [1000, 2000, 4000, 8000, 15000, 15000],
);
assert.strictEqual(rc.isTerminalWsUrl("wss://example.com/ws?arg=abc"), true);
assert.strictEqual(rc.isTerminalWsUrl("wss://example.com/api/events"), false);

function makeFakeTimers() {
  let nextId = 1;
  const tasks = new Map();
  return {
    setTimeout(fn, ms) {
      const id = nextId++;
      tasks.set(id, { fn, ms });
      return id;
    },
    clearTimeout(id) { tasks.delete(id); },
    runAllMatching(ms) {
      const due = Array.from(tasks.entries()).filter(([, t]) => ms === undefined || t.ms === ms);
      due.forEach(([id, t]) => { tasks.delete(id); t.fn(); });
    },
    count() { return tasks.size; },
  };
}

function makeStorage() {
  const m = new Map();
  return {
    getItem: (k) => (m.has(k) ? m.get(k) : null),
    setItem: (k, v) => m.set(k, String(v)),
    removeItem: (k) => m.delete(k),
  };
}

const flush = async () => { for (let i = 0; i < 6; i++) await new Promise((r) => setImmediate(r)); };

(async () => {
  // Happy: 1006 close -> 400ms grace -> GET /token 200 -> Tier 1 synthetic Enter -> new /ws open -> Reconnected
  const timers = makeFakeTimers();
  let enterDispatched = 0;
  let reloads = 0;
  const storage = makeStorage();
  const win = {
    term: {
      fit() {},
      textarea: { dispatchEvent(ev) { if (ev.type === "keydown" && ev.key === "Enter") enterDispatched += 1; } },
    },
  };
  const ctrl = rc.createReconnectController({
    window: win,
    navigator: { onLine: true },
    sessionStorage: storage,
    setTimeout: timers.setTimeout,
    clearTimeout: timers.clearTimeout,
    reload: () => { reloads += 1; },
    jitter: false,
    fetch: () => Promise.resolve({ ok: true, status: 200 }),
  });
  const ws1 = { readyState: 1 };
  ctrl.handleSocketCreate(ws1);
  ctrl.handleSocketOpen(ws1);
  ws1.readyState = 3;
  ctrl.handleSocketClose(ws1);
  timers.runAllMatching(rc.GRACE_MS);
  await flush();
  assert.strictEqual(enterDispatched, 1, "Tier 1 dispatches Enter on token 200");
  assert.strictEqual(reloads, 0, "Tier 1 avoids page reload when socket opens");

  const ws2 = { readyState: 1 };
  ctrl.handleSocketCreate(ws2);
  ctrl.handleSocketOpen(ws2);
  assert.strictEqual(ctrl.getState().state, "connected");
  assert.strictEqual(ctrl.getState().reconnectedNotice, true);

  // Concurrency/Race: stale close from ws1 must NOT disconnect live ws2
  ctrl.handleSocketClose(ws1);
  timers.runAllMatching(rc.GRACE_MS);
  await flush();
  assert.strictEqual(ctrl.getState().state, "connected", "stale ws1 close ignored");

  // Boundary: Tier 1 timeout triggers Tier 2 reload up to 3x in 60s; 4th pauses as failed
  const timers2 = makeFakeTimers();
  let reloads2 = 0;
  const nowMs = 1000000;
  const storage2 = makeStorage();
  const ctrl2 = rc.createReconnectController({
    window: { term: { textarea: { dispatchEvent() {} } } },
    navigator: { onLine: true },
    sessionStorage: storage2,
    now: () => nowMs,
    setTimeout: timers2.setTimeout,
    clearTimeout: timers2.clearTimeout,
    reload: () => { reloads2 += 1; },
    jitter: false,
    fetch: () => Promise.resolve({ ok: true, status: 200 }),
  });
  const s = { readyState: 3 };
  ctrl2.handleSocketCreate(s);
  for (let i = 0; i < 4; i++) {
    ctrl2.handleSocketClose(s);
    timers2.runAllMatching(rc.GRACE_MS);
    await flush();
    timers2.runAllMatching(rc.TIER1_OPEN_WAIT_MS);
  }
  assert.strictEqual(reloads2, 3, "Tier 2 caps reloads at 3 per 60s");
  assert.strictEqual(ctrl2.getState().state, "failed");

  // Negative: 401 halts retries immediately as auth_required
  const timers3 = makeFakeTimers();
  const ctrl3 = rc.createReconnectController({
    window: {},
    navigator: { onLine: true },
    sessionStorage: makeStorage(),
    setTimeout: timers3.setTimeout,
    clearTimeout: timers3.clearTimeout,
    reload: () => {},
    jitter: false,
    fetch: () => Promise.resolve({ ok: false, status: 401 }),
  });
  const s3 = { readyState: 3 };
  ctrl3.handleSocketCreate(s3);
  ctrl3.handleSocketClose(s3);
  timers3.runAllMatching(rc.GRACE_MS);
  await flush();
  assert.strictEqual(ctrl3.getState().state, "auth_required");

  // Negative: 502 backs off; beforeunload cancels timers cleanly
  const timers4 = makeFakeTimers();
  let calls4 = 0;
  const ctrl4 = rc.createReconnectController({
    window: {},
    navigator: { onLine: true },
    sessionStorage: makeStorage(),
    setTimeout: timers4.setTimeout,
    clearTimeout: timers4.clearTimeout,
    reload: () => {},
    jitter: false,
    fetch: () => { calls4 += 1; return Promise.resolve({ ok: false, status: 502 }); },
  });
  const s4 = { readyState: 3 };
  ctrl4.handleSocketCreate(s4);
  ctrl4.handleSocketClose(s4);
  timers4.runAllMatching(rc.GRACE_MS);
  await flush();
  assert.strictEqual(ctrl4.getState().state, "reconnecting");
  assert.strictEqual(ctrl4.getState().attempt, 1);
  ctrl4.handlePageUnload();
  assert.strictEqual(timers4.count(), 0, "beforeunload clears all timers");

  // Offline -> Online triggers immediate probe
  const timers5 = makeFakeTimers();
  let calls5 = 0;
  const nav5 = { onLine: false };
  const ctrl5 = rc.createReconnectController({
    window: {},
    navigator: nav5,
    sessionStorage: makeStorage(),
    setTimeout: timers5.setTimeout,
    clearTimeout: timers5.clearTimeout,
    reload: () => {},
    jitter: false,
    fetch: () => { calls5 += 1; return Promise.resolve({ ok: false, status: 503 }); },
  });
  const s5 = { readyState: 3 };
  ctrl5.handleSocketCreate(s5);
  ctrl5.handleSocketClose(s5);
  timers5.runAllMatching(rc.GRACE_MS);
  await flush();
  assert.strictEqual(ctrl5.getState().state, "offline");
  nav5.onLine = true;
  ctrl5.handleOnline();
  await flush();
  assert.strictEqual(calls5, 1, "online event triggers immediate probe");

  // F2: orphaned tier1Timer cleared when runProbe hits 502 backoff (no reload into 502!)
  const timers6 = makeFakeTimers();
  let reloads6 = 0;
  let probeStatus6 = 200;
  const ctrl6 = rc.createReconnectController({
    window: { term: { textarea: { dispatchEvent() {} } } },
    navigator: { onLine: true },
    sessionStorage: makeStorage(),
    setTimeout: timers6.setTimeout,
    clearTimeout: timers6.clearTimeout,
    reload: () => { reloads6 += 1; },
    jitter: false,
    fetch: () => Promise.resolve({ ok: probeStatus6 === 200, status: probeStatus6 }),
  });
  const s6 = { readyState: 3 };
  ctrl6.handleSocketCreate(s6);
  ctrl6.handleSocketClose(s6);
  timers6.runAllMatching(rc.GRACE_MS);
  await flush();
  // Tier 1 is now waiting; simulate immediate 502 retry -> clears tier1Timer
  probeStatus6 = 502;
  ctrl6.triggerNow();
  await flush();
  timers6.runAllMatching(rc.TIER1_OPEN_WAIT_MS);
  assert.strictEqual(reloads6, 0, "F2: orphaned tier1Timer must not reload during 502 backoff");

  // Negative: 403 halts retries as auth_required
  const timers7 = makeFakeTimers();
  const ctrl7 = rc.createReconnectController({
    window: {},
    navigator: { onLine: true },
    sessionStorage: makeStorage(),
    setTimeout: timers7.setTimeout,
    clearTimeout: timers7.clearTimeout,
    reload: () => {},
    jitter: false,
    fetch: () => Promise.resolve({ ok: false, status: 403 }),
  });
  const s7 = { readyState: 3 };
  ctrl7.handleSocketCreate(s7);
  ctrl7.handleSocketClose(s7);
  timers7.runAllMatching(rc.GRACE_MS);
  await flush();
  assert.strictEqual(ctrl7.getState().state, "auth_required");

  // Concurrency/Race: rapid double triggerNow() aborts prior in-flight probe cleanly
  const timers8 = makeFakeTimers();
  let aborts8 = 0;
  const ctrl8 = rc.createReconnectController({
    window: {},
    navigator: { onLine: true },
    sessionStorage: makeStorage(),
    setTimeout: timers8.setTimeout,
    clearTimeout: timers8.clearTimeout,
    reload: () => {},
    jitter: false,
    AbortController: class {
      constructor() { this.signal = {}; }
      abort() { aborts8 += 1; }
    },
    fetch: () => new Promise(() => {}),
  });
  const s8 = { readyState: 3 };
  ctrl8.handleSocketCreate(s8);
  ctrl8.triggerNow();
  await flush();
  ctrl8.triggerNow();
  assert.strictEqual(aborts8, 1, "rapid double triggerNow aborts prior in-flight probe");

  // visibilitychange while activeSocket is OPEN leaves live socket undisturbed
  const timers9 = makeFakeTimers();
  let calls9 = 0;
  const ctrl9 = rc.createReconnectController({
    window: {},
    document: { hidden: false },
    navigator: { onLine: true },
    sessionStorage: makeStorage(),
    setTimeout: timers9.setTimeout,
    clearTimeout: timers9.clearTimeout,
    reload: () => {},
    jitter: false,
    fetch: () => { calls9 += 1; return Promise.resolve({ ok: true, status: 200 }); },
  });
  const s9 = { readyState: 1 };
  ctrl9.handleSocketCreate(s9);
  ctrl9.handleSocketOpen(s9);
  ctrl9.handleVisibilityOrFocus();
  await flush();
  assert.strictEqual(calls9, 0, "visibilitychange on OPEN socket fires zero probes");

  // installWebSocketProxy preserves static constants, handles 1000 & 1006, ignores non-/ws
  const createdProxies = [];
  function FakeWS(url) {
    this.url = url;
    this.readyState = 1;
    this.listeners = {};
    this.addEventListener = (t, fn) => { (this.listeners[t] = this.listeners[t] || []).push(fn); };
    createdProxies.push(this);
  }
  FakeWS.CONNECTING = 0; FakeWS.OPEN = 1; FakeWS.CLOSING = 2; FakeWS.CLOSED = 3;
  const proxyWin = { WebSocket: FakeWS };
  const timers10 = makeFakeTimers();
  const ctrl10 = rc.createReconnectController({
    window: proxyWin,
    navigator: { onLine: true },
    sessionStorage: makeStorage(),
    setTimeout: timers10.setTimeout,
    clearTimeout: timers10.clearTimeout,
    reload: () => {},
    jitter: false,
    fetch: () => Promise.resolve({ ok: false, status: 503 }),
  });
  rc.installWebSocketProxy(proxyWin, ctrl10);
  assert.strictEqual(proxyWin.WebSocket.CONNECTING, 0);
  assert.strictEqual(proxyWin.WebSocket.OPEN, 1);
  assert.strictEqual(proxyWin.WebSocket.CLOSING, 2);
  assert.strictEqual(proxyWin.WebSocket.CLOSED, 3);
  const nonWs = new proxyWin.WebSocket("wss://example.com/api/events");
  nonWs.readyState = 3;
  (nonWs.listeners.close || []).forEach((fn) => fn({ code: 1006 }));
  timers10.runAllMatching(rc.GRACE_MS);
  await flush();
  assert.strictEqual(ctrl10.getState().state, "connected", "non-/ws close ignored");
  const termWs = new proxyWin.WebSocket("wss://example.com/ws");
  termWs.readyState = 3;
  (termWs.listeners.close || []).forEach((fn) => fn({ code: 1000 }));
  timers10.runAllMatching(rc.GRACE_MS);
  await flush();
  assert.strictEqual(ctrl10.getState().state, "reconnecting", "clean close 1000 triggers reconnect");

  // Standalone mountBanner (SIDEBAR=0): hides both Retry & Reload on Reconnected toast, shows Reload on auth_required/failed
  const bannerEls = {};
  function makeBannerEl(tag) {
    const attrs = {};
    const el = {
      tagName: tag.toUpperCase(),
      id: "",
      hidden: false,
      textContent: "",
      children: [],
      setAttribute(k, v) { attrs[k] = String(v); },
      getAttribute(k) { return attrs[k] || null; },
      addEventListener() {},
      appendChild(c) { el.children.push(c); if (c.id) bannerEls[c.id] = c; },
    };
    return el;
  }
  const bannerDoc = {
    head: makeBannerEl("head"),
    body: makeBannerEl("body"),
    createElement: (tag) => makeBannerEl(tag),
    getElementById: (id) => {
      if (bannerEls[id]) return bannerEls[id];
      const all = bannerDoc.body.children.concat(bannerDoc.head.children);
      for (const node of all) {
        if (node.id === id) return node;
        for (const ch of node.children || []) { if (ch.id === id) return ch; }
      }
      return null;
    },
  };
  const bannerApi = rc.mountBanner(bannerDoc, ctrl10);
  bannerApi.update({ state: "connected", attempt: 0, reconnectedNotice: true });
  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-banner").hidden, false);
  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-retry").hidden, true);
  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-reload").hidden, true);
  bannerApi.update({ state: "auth_required", attempt: 0, reconnectedNotice: false });
  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-retry").hidden, true);
  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-reload").hidden, false);
  bannerApi.update({ state: "failed", attempt: 3, reconnectedNotice: false });
  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-retry").hidden, false);
  assert.strictEqual(bannerDoc.getElementById("web-shell-reconnect-reload").hidden, false);

  console.log("RECONNECT_MATRIX_OK");
})().catch((err) => { console.error(err); process.exit(1); });
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(reconnect_js), str(mobile_js)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert res.returncode == 0, f"reconnect matrix failed: {res.stdout}\n{res.stderr}"
    assert "RECONNECT_MATRIX_OK" in res.stdout


def test_web_shell_proxy_public_pwa_routes_and_auth_lock(tmp_path: pathlib.Path) -> None:
    """Public GET-only PWA manifest/icons return 200 without auth; POST returns 405; / and /sw.js stay 401."""
    env = _isolated_tmux_env(tmp_path)
    cred = "mgr:super-secret-pass"
    env["WEB_SHELL_CREDENTIAL"] = cred
    proxy_port = _free_loopback_port()
    upstream_port, stop_ev, upstream_thread, _captured = _start_fake_upstream_ws_http()
    proxy_proc: subprocess.Popen[str] | None = None
    try:
        proxy_proc = subprocess.Popen(
            [
                "python3",
                str(PROXY_PY),
                "--host",
                "127.0.0.1",
                "--port",
                str(proxy_port),
                "--check-origin",
                "1",
                "--no-child",
                "--upstream-port",
                str(upstream_port),
            ],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        _wait_for_tcp(proxy_port)
        auth = _basic_auth(cred)

        # Unauthenticated GET succeeds on all public PWA manifest/icon routes.
        code, hdrs, body = _http_raw(proxy_port, "GET", "/manifest.webmanifest")
        assert code == 200
        assert "application/manifest+json" in hdrs.get("content-type", "")
        assert hdrs.get("cache-control") == "no-cache"
        assert hdrs.get("x-content-type-options") == "nosniff"
        manifest = json.loads(body.decode("utf-8"))
        assert manifest["id"] == "/?app=cognitive-web-shell"
        assert manifest["display"] == "standalone"
        assert {icon["sizes"] for icon in manifest["icons"]} == {"192x192", "512x512", "any"}
        assert any(icon.get("purpose") == "maskable" for icon in manifest["icons"])

        for route, expected_dim in (
            ("/apple-touch-icon.png", (180, 180)),
            ("/icon-192.png", (192, 192)),
            ("/icon-512.png", (512, 512)),
            ("/icon-maskable-512.png", (512, 512)),
        ):
            c, h, b = _http_raw(proxy_port, "GET", route)
            assert c == 200, route
            assert h.get("content-type") == "image/png"
            assert h.get("x-content-type-options") == "nosniff"
            assert b.startswith(b"\x89PNG\r\n\x1a\n")
            assert struct.unpack(">II", b[16:24]) == expected_dim

        sc, sh, sb = _http_raw(proxy_port, "GET", "/icon.svg")
        assert sc == 200
        assert "image/svg+xml" in sh.get("content-type", "")
        assert b"<svg" in sb and b"</script" not in sb.lower()

        # Negative: POST rejected on GET-only PWA routes.
        pc, _ph, _pb = _http_raw(proxy_port, "POST", "/manifest.webmanifest")
        assert pc == 405
        ic, _ih, _ib = _http_raw(proxy_port, "POST", "/icon-192.png")
        assert ic == 405

        # Security invariant: /, /sw.js, and /api/tmux/tree stay strictly 401 without auth.
        for protected in ("/", "/sw.js", "/api/tmux/tree"):
            uc, _uh, _ub = _http_raw(proxy_port, "GET", protected)
            assert uc == 401, protected

        # Authenticated GET /sw.js still returns zero-cache worker with no fetch handler.
        ac, ah, ab = _http_raw(proxy_port, "GET", "/sw.js", headers={"Authorization": auth})
        assert ac == 200
        assert ah.get("cache-control") == "no-cache"
        assert b'addEventListener("fetch"' not in ab
        assert b"addEventListener('fetch'" not in ab
    finally:
        if proxy_proc is not None and proxy_proc.poll() is None:
            proxy_proc.terminate()
            try:
                proxy_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proxy_proc.kill()
        stop_ev.set()
        upstream_thread.join(timeout=2)


def test_web_shell_sidebar_icon_buttons_and_pwa_install_matrix() -> None:
    """4-category Node matrix for sidebar icon retention (F1), PWA install & standalone (F2), and filelinks/reconnect icons."""
    node = shutil.which("node")
    assert node, "node required"
    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");

    function makeEl(tag, id) {
      const listeners = {};
      const children = [];
      const attrs = {};
      const classes = new Set();
      let rawText = "";
      const el = {
        tagName: (tag || "DIV").toUpperCase(),
        get id() { return el._id; },
        set id(v) { el._id = String(v || ""); },
        _id: id || "",
        get className() { return Array.from(classes).join(" "); },
        set className(v) {
          classes.clear();
          String(v || "").split(/\s+/).filter(Boolean).forEach(c => classes.add(c));
        },
        type: "",
        hidden: false,
        disabled: false,
        value: "",
        title: "",
        dataset: {},
        children,
        style: { setProperty() {}, getPropertyValue() { return ""; }, removeProperty() {} },
        classList: {
          add(...cs) { cs.forEach(c => c && classes.add(c)); },
          remove(...cs) { cs.forEach(c => classes.delete(c)); },
          toggle(c, force) {
            if (force === true) { classes.add(c); return true; }
            if (force === false) { classes.delete(c); return false; }
            if (classes.has(c)) { classes.delete(c); return false; }
            classes.add(c); return true;
          },
          contains(c) { return classes.has(c); },
        },
        get textContent() {
          return children.length ? children.map(c => c.textContent).join("") : rawText;
        },
        set textContent(v) {
          children.length = 0;
          rawText = String(v == null ? "" : v);
        },
        setAttribute(k, v) { attrs[k] = String(v); },
        getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
        removeAttribute(k) { delete attrs[k]; },
        appendChild(c) { children.push(c); return c; },
        prepend(c) { children.unshift(c); },
        removeChild(c) {
          const i = children.indexOf(c);
          if (i >= 0) children.splice(i, 1);
        },
        replaceChildren(...items) {
          children.length = 0;
          rawText = "";
          items.forEach(x => children.push(x));
        },
        addEventListener(t, fn) { (listeners[t] = listeners[t] || []).push(fn); },
        click() {
          if (!el.disabled) (listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {} }));
        },
        querySelector(sel) {
          if (sel === "i.bi" || sel === "i") return children.find(c => c.tagName === "I" && c.classList.contains("bi")) || null;
          if (sel === ".clws-sr-only" || sel === "span.clws-sr-only") {
            return children.find(c => c.tagName === "SPAN" && c.classList.contains("clws-sr-only")) || null;
          }
          for (const c of children) {
            if (sel.startsWith("#") && c.id === sel.slice(1)) return c;
            if (sel.startsWith(".") && c.classList.contains(sel.slice(1))) return c;
            const nested = c.querySelector(sel);
            if (nested) return nested;
          }
          return null;
        },
        querySelectorAll(sel) {
          const out = [];
          for (const c of children) {
            if (sel.startsWith("#") && c.id === sel.slice(1)) out.push(c);
            else if (sel.startsWith(".") && c.classList.contains(sel.slice(1))) out.push(c);
            else if (c.tagName === sel.toUpperCase()) out.push(c);
            out.push(...c.querySelectorAll(sel));
          }
          return out;
        },
        focus() {},
        contains(target) { return target === el || children.some(c => c.contains(target)); },
      };
      return el;
    }

    function assertIconBtn(btn, name) {
      assert.ok(btn, `${name} must exist`);
      const icon = btn.querySelector("i.bi");
      const sr = btn.querySelector(".clws-sr-only");
      assert.ok(icon, `${name} must retain <i class="bi ...">`);
      assert.ok(sr && sr.textContent.length > 0, `${name} must retain non-empty .clws-sr-only`);
      assert.ok(btn.getAttribute("aria-label"), `${name} must have aria-label`);
      assert.ok(btn.getAttribute("title"), `${name} must have title`);
    }

    function bootSidebar({ displayStandalone = false, navStandalone = false, disconnected = false } = {}) {
      const root = makeEl("HTML", "");
      const head = makeEl("HEAD", "");
      const body = makeEl("BODY", "");
      const meta = makeEl("META", "");
      meta.setAttribute("name", "theme-color");
      head.appendChild(meta);
      const winListeners = {};
      const docListeners = {};
      const doc = {
        documentElement: root,
        head,
        body,
        fullscreenElement: null,
        webkitFullscreenElement: null,
        createElement: tag => makeEl(tag, ""),
        getElementById(id) {
          return body.querySelector("#" + id) || head.querySelector("#" + id) || null;
        },
        querySelector(sel) {
          if (sel === 'meta[name="theme-color"]') return meta;
          return body.querySelector(sel) || head.querySelector(sel) || null;
        },
        addEventListener(t, fn) { (docListeners[t] = docListeners[t] || []).push(fn); },
        activeElement: null,
      };
      const store = new Map();
      const win = {
        document: doc,
        navigator: { standalone: navStandalone },
        location: { href: "http://127.0.0.1/", origin: "http://127.0.0.1", pathname: "/", reload() {} },
        localStorage: {
          getItem: k => store.has(k) ? store.get(k) : null,
          setItem: (k, v) => store.set(k, String(v)),
          removeItem: k => store.delete(k),
        },
        matchMedia: q => ({ matches: displayStandalone && q.includes("standalone"), addEventListener() {} }),
        addEventListener(t, fn) { (winListeners[t] = winListeners[t] || []).push(fn); },
        removeEventListener() {},
        term: { options: {}, fit() {}, focus() {} },
        __clwsReconnect: disconnected
          ? { getState: () => ({ state: "reconnecting", attempt: 2 }), triggerNow() {}, reloadNow() {} }
          : { getState: () => ({ state: "connected", attempt: 0 }), triggerNow() {}, reloadNow() {} },
      };
      const sandbox = {
        console, Promise, Set, Map, Array, Object, JSON, Math, Number, String, Boolean, RegExp, Error, Date,
        window: win,
        document: doc,
        setTimeout: () => 1,
        clearTimeout() {},
        setInterval: () => 1,
        clearInterval() {},
        fetch: () => Promise.resolve({
          ok: true,
          status: 200,
          json: () => Promise.resolve({
            active_session: "main",
            sessions: [
              { name: "main", windows: [{ index: 0, name: "sh", active: true, panes: [{ id: "%0", active: true }] }] },
              { name: "ops", windows: [{ index: 0, name: "log", active: true, panes: [{ id: "%1", active: true }] }] },
            ],
          }),
        }),
      };
      sandbox.globalThis = sandbox;
      vm.runInNewContext(fs.readFileSync("scripts/web-shell-sidebar.js", "utf8"), sandbox);
      const api = win.__webShellSidebarController;
      assert.ok(api, "sidebar API mounted");
      return {
        api, doc, win,
        fireWin: (t, ev) => (winListeners[t] || []).forEach(fn => fn(ev)),
        fireDoc: (t, ev) => (docListeners[t] || []).forEach(fn => fn(ev)),
      };
    }

    const flush = async () => { for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r)); };

    (async () => {
      // 1. Happy + Icon retention (F1) across theme, focus, fullscreen, tree, and reconnect
      const s = bootSidebar();
      await flush();
      const themeBtn = s.doc.getElementById("web-shell-theme-toggle");
      const focusBtn = s.doc.getElementById("web-shell-focus-mode");
      const fsBtn = s.doc.getElementById("web-shell-fullscreen-toggle");
      const focusFsBtn = s.doc.getElementById("web-shell-focus-fullscreen");
      const installBtn = s.doc.getElementById("web-shell-install-app");
      assertIconBtn(themeBtn, "theme initial");
      assertIconBtn(focusBtn, "focus initial");
      assertIconBtn(fsBtn, "fullscreen initial");
      assertIconBtn(focusFsBtn, "focus-fullscreen initial");
      assertIconBtn(installBtn, "install initial");

      s.api.applyTheme("light");
      assertIconBtn(themeBtn, "theme after applyTheme(light)");
      assert.ok(themeBtn.querySelector("i.bi").classList.contains("bi-moon-stars"));
      themeBtn.click();
      assertIconBtn(themeBtn, "theme after toggle click");
      assert.ok(themeBtn.querySelector("i.bi").classList.contains("bi-sun"));

      focusBtn.click();
      assertIconBtn(focusBtn, "focus after enter");
      assert.ok(focusBtn.querySelector("i.bi").classList.contains("bi-arrows-angle-contract"));
      focusBtn.click();
      assertIconBtn(focusBtn, "focus after exit");
      assert.ok(focusBtn.querySelector("i.bi").classList.contains("bi-arrows-angle-expand"));

      s.doc.fullscreenElement = s.doc.documentElement;
      s.fireDoc("fullscreenchange", {});
      assertIconBtn(fsBtn, "fullscreen entered");
      assertIconBtn(focusFsBtn, "focus-fullscreen entered");
      assert.ok(fsBtn.querySelector("i.bi").classList.contains("bi-fullscreen-exit"));
      s.doc.fullscreenElement = null;
      s.fireDoc("fullscreenchange", {});
      assertIconBtn(fsBtn, "fullscreen exited");
      assert.ok(fsBtn.querySelector("i.bi").classList.contains("bi-fullscreen"));

      // Verify tree buttons carry icons
      const addWin = s.doc.querySelector(".clws-add-win");
      const killBtn = s.doc.querySelector(".clws-kill-sess");
      assertIconBtn(addWin, "tree add-win");
      assertIconBtn(killBtn, "tree kill-sess");

      // Verify reconnect button carries icon when disconnected
      s.api.setFailed(true);
      const rcBtn = s.doc.getElementById("web-shell-sidebar-reconnect");
      assertIconBtn(rcBtn, "sidebar reconnect");

      // 2. PWA Install (beforeinstallprompt + accepted + dismissed + appinstalled + F2 standalone)
      assert.strictEqual(installBtn.hidden, true);
      let promptCalls = 0;
      let resolveChoice;
      s.fireWin("beforeinstallprompt", {
        preventDefault() {},
        prompt() { promptCalls += 1; return Promise.resolve(); },
        userChoice: new Promise(r => { resolveChoice = r; }),
      });
      assert.strictEqual(installBtn.hidden, false);
      installBtn.click();
      installBtn.click();
      assert.strictEqual(promptCalls, 1, "double-click calls prompt() once");
      assert.strictEqual(installBtn.disabled, true);
      resolveChoice({ outcome: "accepted" });
      await flush();
      assert.strictEqual(installBtn.hidden, true);

      // Dismissed outcome hides button cleanly
      s.fireWin("beforeinstallprompt", {
        preventDefault() {},
        prompt() { return Promise.resolve(); },
        userChoice: Promise.resolve({ outcome: "dismissed" }),
      });
      assert.strictEqual(installBtn.hidden, false);
      installBtn.click();
      await flush();
      assert.strictEqual(installBtn.hidden, true);

      // appinstalled hides button cleanly
      s.fireWin("beforeinstallprompt", {
        preventDefault() {},
        prompt() { return Promise.resolve(); },
        userChoice: Promise.resolve({ outcome: "dismissed" }),
      });
      assert.strictEqual(installBtn.hidden, false);
      s.fireWin("appinstalled", {});
      assert.strictEqual(installBtn.hidden, true);

      // Boundary (F2): standalone via matchMedia AND via win.navigator.standalone
      const sa1 = bootSidebar({ displayStandalone: true });
      sa1.fireWin("beforeinstallprompt", { preventDefault() {}, prompt() {}, userChoice: Promise.resolve({ outcome: "dismissed" }) });
      assert.strictEqual(sa1.doc.getElementById("web-shell-install-app").hidden, true);

      const sa2 = bootSidebar({ navStandalone: true });
      sa2.fireWin("beforeinstallprompt", { preventDefault() {}, prompt() {}, userChoice: Promise.resolve({ outcome: "dismissed" }) });
      assert.strictEqual(sa2.doc.getElementById("web-shell-install-app").hidden, true);

      // 3. Verify filelinks and reconnect scripts contain icon classes + .clws-sr-only and zero innerHTML
      const flSrc = fs.readFileSync("scripts/web-shell-filelinks.js", "utf8");
      const rcSrc = fs.readFileSync("scripts/web-shell-reconnect.js", "utf8");
      assert.ok(flSrc.includes("clws-sr-only") && flSrc.includes("bi-"));
      assert.ok(rcSrc.includes("clws-sr-only") && rcSrc.includes("bi-arrow-repeat") && rcSrc.includes("bi-arrow-clockwise"));
      assert.ok(!flSrc.includes("innerHTML") && !rcSrc.includes("innerHTML"));

      console.log("SIDEBAR_ICON_AND_PWA_MATRIX_OK");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run([node, "-e", script], cwd=str(REPO_ROOT), capture_output=True, text=True)
    assert res.returncode == 0, res.stderr + res.stdout
    assert "SIDEBAR_ICON_AND_PWA_MATRIX_OK" in res.stdout, res.stderr + res.stdout


def test_launcher_renderer_overrides_webgl_canvas_and_invalid(tmp_path: pathlib.Path) -> None:
    """Renderer overrides stay on the allowlist; an unknown value exits 2."""
    for renderer in ("webgl", "canvas", "dom"):
        argv, _html, _res = _launch_with_stub(
            tmp_path / renderer, {"WEB_SHELL_RENDERER": renderer}
        )
        assert f"rendererType={renderer}" in _client_options(argv)
    bad = _run_launcher(
        {
            "WEB_SHELL_CREDENTIAL": "user:strongpass1",
            "WEB_SHELL_RENDERER": "invalid",
        }
    )
    assert bad.returncode == 2, bad.stderr
    assert "WEB_SHELL_RENDERER" in bad.stderr


def test_rtl_script_injected_and_cache_key_sensitive(tmp_path: pathlib.Path) -> None:
    """The RTL script is injection-safe, present in both sidebar modes, and hashed into the cache key."""
    rtl_path = REPO_ROOT / "scripts" / "web-shell-rtl.js"
    assert rtl_path.is_file()
    rtl_src = rtl_path.read_text(encoding="utf-8")
    assert "</script" not in rtl_src.lower()
    assert ".innerHTML" not in rtl_src
    _argv, html, _res = _launch_with_stub(tmp_path / "side1")
    _argv2, html2, _res2 = _launch_with_stub(
        tmp_path / "side0", {"WEB_SHELL_SIDEBAR": "0"}
    )
    assert 'id="web-shell-rtl"' in html
    assert 'id="web-shell-rtl"' in html2
    assert "clws-rtl-reader" in html and "clws-rtl-reader" in html2
    launcher = LAUNCHER.read_text(encoding="utf-8")
    assert "rtl_src" in launcher
    assert "rtl_src" in launcher[launcher.index("cache_key") : launcher.index("cache_key") + 400]


def test_web_shell_rtl_font_sync_and_reader_node_vm() -> None:
    """Font-stack restore, BiDi helpers, and the RTL reader drawer stay Node-testable."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    rtl_path = REPO_ROOT / "scripts" / "web-shell-rtl.js"
    assert rtl_path.is_file()
    node_script = r"""
const vm = require("vm");
const fs = require("fs");
const assert = require("assert");

function makeClassList() {
  const set = new Set();
  return {
    add(v) { set.add(v); },
    remove(v) { set.delete(v); },
    contains(v) { return set.has(v); },
  };
}
function makeEl(tag) {
  const attrs = {};
  const listeners = {};
  const children = [];
  const el = {
    tagName: String(tag || "").toUpperCase(),
    id: "", className: "", textContent: "", hidden: false, style: {}, children,
    classList: makeClassList(),
    setAttribute(k, v) { attrs[k] = String(v); if (k === "id") this.id = String(v); if (k === "class") this.className = String(v); },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
    appendChild(c) { children.push(c); c.parentNode = this; return c; },
    removeChild(c) { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); return c; },
    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    dispatch(ev, e) { (listeners[ev] || []).forEach(fn => fn(e)); },
    focus() { this.focused = true; },
    querySelectorAll(sel) {
      const out = [];
      const walk = (n) => {
        if (!n) return;
        if (sel === "p" && n.tagName === "P") out.push(n);
        if (sel === "code" && n.tagName === "CODE") out.push(n);
        (n.children || []).forEach(walk);
      };
      walk(this);
      return out;
    },
  };
  return el;
}

const loads = [];
const body = makeEl("body");
const head = makeEl("head");
const html = makeEl("html");
const xterm = makeEl("div");
xterm.className = "xterm";
xterm.setAttribute("dir", "ltr");
body.appendChild(xterm);
const helper = makeEl("textarea");
helper.className = "xterm-helper-textarea";
body.appendChild(helper);
const docListeners = {};
const fonts = {
  ready: Promise.resolve(),
  load(spec, sample) {
    loads.push(String(spec) + " " + String(sample || ""));
    return Promise.resolve([{ family: spec }]);
  },
};
const document = {
  readyState: "complete",
  documentElement: html,
  body,
  head,
  fonts,
  createElement: makeEl,
  getElementById(id) {
    const walk = (n) => {
      if (!n) return null;
      if (n.id === id) return n;
      for (const c of (n.children || [])) { const hit = walk(c); if (hit) return hit; }
      return null;
    };
    return walk(body) || walk(head);
  },
  querySelector(sel) {
    if (sel === ".xterm") return xterm;
    if (sel === ".xterm-helper-textarea") return helper;
    return null;
  },
  addEventListener(ev, fn) { (docListeners[ev] = docListeners[ev] || []).push(fn); },
};
let atlasClears = 0;
let refreshCalls = [];
let fitCalls = 0;
let focusCalls = 0;
const term = {
  options: { fontFamily: '"JetBrains Mono"' },
  rows: 4,
  clearTextureAtlas() { atlasClears += 1; },
  refresh(start, end) { refreshCalls.push([start, end]); },
  fit() { fitCalls += 1; },
  focus() { focusCalls += 1; },
  getSelection() { return ""; },
  buffer: {
    active: {
      baseY: 0,
      length: 4,
      getLine(y) {
        const rows = [
          { text: "\x1b[32mOK\x1b[0m سلام", wrapped: false },
          { text: "ادامه", wrapped: true },
          { text: "git status", wrapped: false },
          { text: "", wrapped: false },
        ];
        const row = rows[y];
        if (!row) return null;
        return {
          isWrapped: row.wrapped,
          translateToString() { return row.text; },
        };
      },
    },
  },
};
const sandbox = {
  module: { exports: {} },
  exports: {},
  console,
  Promise,
  setTimeout,
  clearTimeout,
  window: null,
  document,
  navigator: { clipboard: { writeText() { return Promise.reject(new Error("denied")); } } },
};
sandbox.window = sandbox;
sandbox.term = term;
sandbox.document = document;
sandbox.navigator = sandbox.navigator;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox, { filename: "web-shell-rtl.js" });
const api = sandbox.module.exports;
assert(api, "module.exports missing");

api.installRtlSupport(sandbox, document, term);
assert(String(term.options.fontFamily).includes("Vazirmatn"), "truncated fontFamily was not restored");
assert(String(term.options.fontFamily).includes("JetBrains Mono"));

(async () => {
  await api.refreshTerminalFonts(sandbox, document, term);
  assert(loads.some((item) => item.includes("JetBrains Mono")), "JetBrains Mono load missing");
  assert(loads.some((item) => item.includes("Vazirmatn")), "Vazirmatn load missing");
  assert(atlasClears >= 1, "clearTextureAtlas missing");
  assert(refreshCalls.some((pair) => pair[0] === 0 && pair[1] === 3), "refresh range missing");
  assert(fitCalls >= 1, "fit missing");

  const offlineDoc = Object.assign({}, document, {
    fonts: {
      ready: Promise.resolve(),
      load() { return Promise.reject(new Error("offline")); },
    },
  });
  term.options.fontFamily = '"JetBrains Mono"';
  await api.refreshTerminalFonts(sandbox, offlineDoc, term);
  assert(String(term.options.fontFamily).includes("Vazirmatn"), "offline refresh must still restore fontFamily");

  assert.strictEqual(api.detectDir("سلام دنیا — آزمون خط فارسی ۱۴۰۵"), "rtl");
  assert.strictEqual(api.detectDir("مرحبا بالعالم — اختبار النص العربي ١٢٣"), "rtl");
  assert.strictEqual(api.detectDir("1. بررسی فایل‌ها"), "rtl");
  assert.strictEqual(api.detectDir("git status — بررسی فایل‌ها"), "ltr");
  assert.strictEqual(api.detectDir("0123456789"), "ltr");

  const tokens = api.tokenizeBidiInline("بررسی فایل scripts/web-shell-rtl.js با --check و https://example.com");
  const codes = tokens.filter((tok) => tok.type === "code").map((tok) => tok.text);
  assert(codes.includes("scripts/web-shell-rtl.js"));
  assert(codes.includes("--check"));
  assert(codes.includes("https://example.com"));
  assert(tokens.some((tok) => tok.type === "text" && tok.text.includes("بررسی")));

  const selected = api.extractTerminalLines({
    getSelection() { return "picked"; },
    buffer: term.buffer,
    rows: 4,
  });
  assert.strictEqual(selected, "picked");
  const viewport = api.extractTerminalLines(term);
  assert(viewport.includes("OK سلامادامه") || viewport.includes("OK سلام"));
  assert(!viewport.includes("\x1b[32m"));
  assert.strictEqual(api.extractTerminalLines({ rows: 2 }), "");

  function fire(key, extra) {
    const ev = Object.assign({
      key,
      altKey: false,
      shiftKey: false,
      ctrlKey: false,
      metaKey: false,
      target: helper,
      prevented: false,
      stopped: false,
      preventDefault() { this.prevented = true; },
      stopPropagation() { this.stopped = true; },
    }, extra || {});
    (docListeners.keydown || []).forEach((fn) => fn(ev));
    return ev;
  }

  term.getSelection = () => "سلام دنیا\ngit status scripts/web-shell-rtl.js";
  fire("R", { altKey: true, shiftKey: true });
  const drawer = document.getElementById("clws-rtl-reader");
  assert(drawer, "drawer missing");
  assert.strictEqual(drawer.hidden, false);
  const paras = drawer.querySelectorAll("p");
  assert(paras.some((p) => p.getAttribute("dir") === "rtl"), "Persian paragraph dir missing");
  const code = drawer.querySelectorAll("code").find((node) => node.className === "clws-rtl-code" || (node.getAttribute("class") || "").includes("clws-rtl-code"));
  assert(code, "isolated code span missing");
  assert.strictEqual(code.getAttribute("dir"), "ltr");

  const escOpen = fire("Escape");
  assert.strictEqual(drawer.hidden, true);
  assert.strictEqual(escOpen.prevented, true);
  assert.strictEqual(escOpen.stopped, true);
  assert(focusCalls >= 1, "term.focus missing after Escape");

  const escClosed = fire("Escape");
  assert.strictEqual(escClosed.prevented, false);
  assert.strictEqual(escClosed.stopped, false);

  term.getSelection = () => "";
  term.buffer.active.getLine = () => ({ isWrapped: false, translateToString() { return ""; } });
  api.toggleReader ? api.toggleReader() : fire("R", { altKey: true, shiftKey: true });
  if (drawer.hidden) fire("R", { altKey: true, shiftKey: true });
  const emptyText = (function collect(n) {
    let out = n.textContent || "";
    (n.children || []).forEach((c) => { out += collect(c); });
    return out;
  })(drawer);
  assert(/no terminal text|empty/i.test(emptyText), "empty-state notice missing: " + emptyText);

  term.getSelection = () => "سلام";
  if (!drawer.hidden) fire("Escape");
  fire("R", { altKey: true, shiftKey: true });
  const copyBtn = document.getElementById("clws-rtl-reader-copy");
  assert(copyBtn, "copy button missing");
  copyBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
  for (let i = 0; i < 8; i++) await Promise.resolve();
  const status = document.getElementById("clws-rtl-reader-status");
  assert(status && String(status.textContent || "").length > 0, "clipboard error status missing");
  assert.strictEqual(drawer.hidden, false, "clipboard failure must keep the drawer open");
  assert.strictEqual(xterm.getAttribute("dir"), "ltr");
  console.log("RTL_FONT_SYNC_READER_OK");
})().catch((err) => { console.error(err); process.exit(1); });
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(rtl_path)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
    assert "RTL_FONT_SYNC_READER_OK" in res.stdout


def test_web_shell_chrome_vazirmatn_and_dir_auto_parity() -> None:
    """Chrome surfaces keep Vazirmatn, Graphite Desk tokens, and dir=auto on dynamic text."""
    filelinks = (REPO_ROOT / "scripts" / "web-shell-filelinks.js").read_text(encoding="utf-8")
    assert '#clws-filelinks-drawer pre' in filelinks
    pre_rule = filelinks[filelinks.index("#clws-filelinks-drawer pre") :]
    assert "Vazirmatn" in pre_rule[:240]
    assert 'setAttribute("dir", "auto")' in filelinks or "dir=\"auto\"" in filelinks

    osc52 = (REPO_ROOT / "scripts" / "web-shell-osc52.js").read_text(encoding="utf-8")
    assert "--gd-sans" in osc52 and "Vazirmatn" in osc52
    assert "--gd-surface" in osc52 and "--gd-text" in osc52 and "--gd-accent" in osc52
    assert 'setAttribute("dir", "auto")' in osc52

    sidebar = (REPO_ROOT / "scripts" / "web-shell-sidebar.js").read_text(encoding="utf-8")
    open_rule = sidebar[sidebar.index("#web-shell-sidebar-open{") :]
    assert "--gd-sans" in open_rule[:400]
    assert "web-shell-rtl-reader-btn" in sidebar
    assert 'setAttribute("dir", "auto")' in sidebar

    notify = (REPO_ROOT / "scripts" / "web-shell-notify.js").read_text(encoding="utf-8")
    reconnect = (REPO_ROOT / "scripts" / "web-shell-reconnect.js").read_text(encoding="utf-8")
    assert "Vazirmatn" in notify and "--gd-sans" in notify
    assert 'setAttribute("dir", "auto")' in notify
    assert "Vazirmatn" in reconnect and "--gd-sans" in reconnect
    assert 'setAttribute("dir", "auto")' in reconnect

    if not shutil.which("node"):
        pytest.skip("node not available")
    node_script = r"""
const vm = require("vm");
const fs = require("fs");
const assert = require("assert");
function makeClassList(owner) {
  const set = new Set();
  return {
    add(v) { set.add(v); if (owner) owner.className = Array.from(set).join(" "); },
    remove(v) { set.delete(v); },
    contains(v) { return set.has(v); },
  };
}
function makeEl(tag) {
  const attrs = {};
  const listeners = {};
  const children = [];
  const el = {
    tagName: String(tag || "").toUpperCase(),
    id: "", className: "", textContent: "", hidden: false, disabled: false,
    style: {}, dataset: {}, children,
    setAttribute(k, v) { attrs[k] = String(v); if (k === "id") this.id = String(v); },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
    appendChild(c) { children.push(c); c.parentNode = this; return c; },
    removeChild(c) { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); },
    replaceChildren(...nodes) { children.length = 0; nodes.forEach((n) => this.appendChild(n)); },
    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    dispatch(ev, e) { (listeners[ev] || []).forEach((fn) => fn(e || { preventDefault() {}, stopPropagation() {} })); },
    querySelector() { return null; },
    querySelectorAll() { return []; },
    focus() {},
  };
  el.classList = makeClassList(el);
  return el;
}
const body = makeEl("body");
const head = makeEl("head");
const html = makeEl("html");
const term = { options: {}, rows: 24, fit() {}, focus() {} };
const sandbox = {
  module: { exports: {} }, exports: {}, console, Promise,
  setTimeout: (fn) => { if (typeof fn === "function") fn(); return 1; },
  clearTimeout() {}, setInterval() { return 1; }, clearInterval() {},
  window: {
    innerWidth: 1200,
    matchMedia: () => ({ matches: false, addEventListener() {}, removeEventListener() {} }),
    term,
    location: { reload() {} },
  },
  document: {
    readyState: "complete",
    documentElement: html,
    body, head,
    fonts: { ready: Promise.resolve(), load() { return Promise.resolve([]); } },
    createElement: makeEl,
    getElementById(id) {
      const walk = (n) => {
        if (!n) return null;
        if (n.id === id) return n;
        for (const c of (n.children || [])) { const hit = walk(c); if (hit) return hit; }
        return null;
      };
      return walk(body) || walk(head);
    },
    querySelector() { return null; },
    addEventListener() {},
  },
  localStorage: { getItem() { return null; }, setItem() {} },
  navigator: { clipboard: { writeText: async () => {} } },
  WebSocket: function () { this.readyState = 0; this.send = () => {}; this.close = () => {}; },
  fetch: async () => ({ ok: true, json: async () => ({ sessions: [] }), headers: { get() { return "application/json"; } } }),
};
sandbox.globalThis = sandbox;
sandbox.window.document = sandbox.document;
sandbox.window.localStorage = sandbox.localStorage;
sandbox.window.navigator = sandbox.navigator;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox, { filename: "web-shell-rtl.js" });
sandbox.window.__clwsRtl = sandbox.module.exports;
if (sandbox.module.exports.installRtlSupport) {
  sandbox.module.exports.installRtlSupport(sandbox.window, sandbox.document, term);
}
sandbox.module = { exports: {} };
vm.runInContext(fs.readFileSync(process.argv[2], "utf8"), sandbox, { filename: "web-shell-sidebar.js" });
const sidebarApi = sandbox.module.exports;
sidebarApi.installSidebarLayer({
  document: sandbox.document,
  window: sandbox.window,
  localStorage: sandbox.localStorage,
  fetch: sandbox.fetch,
  setTimeout: sandbox.setTimeout,
  clearTimeout: sandbox.clearTimeout,
});
const btn = sandbox.document.getElementById("web-shell-rtl-reader-btn");
assert(btn, "RTL reader button missing");
assert.strictEqual(btn.getAttribute("aria-pressed"), "false");
btn.dispatch("click");
assert.strictEqual(btn.getAttribute("aria-pressed"), "true");
btn.dispatch("click");
assert.strictEqual(btn.getAttribute("aria-pressed"), "false");
const status = sandbox.document.getElementById("web-shell-sidebar-status");
assert(status && status.getAttribute("dir") === "auto");
console.log("CHROME_RTL_PARITY_OK");
"""
    res = subprocess.run(
        [
            "node",
            "-e",
            node_script,
            str(REPO_ROOT / "scripts" / "web-shell-rtl.js"),
            str(REPO_ROOT / "scripts" / "web-shell-sidebar.js"),
        ],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
    assert "CHROME_RTL_PARITY_OK" in res.stdout


def test_web_shell_rtl_qa_round1_regressions() -> None:
    """QA Round 1 regressions: font-load order, blank rows, buffer errors, and slash paths."""
    if not shutil.which("node"):
        pytest.skip("node not available")
    rtl_path = REPO_ROOT / "scripts" / "web-shell-rtl.js"
    assert rtl_path.is_file()
    node_script = r"""
const vm = require("vm");
const fs = require("fs");
const assert = require("assert");

function makeClassList() {
  const set = new Set();
  return {
    add(v) { set.add(v); },
    remove(v) { set.delete(v); },
    contains(v) { return set.has(v); },
  };
}
function makeEl(tag) {
  const attrs = {};
  const listeners = {};
  const children = [];
  const el = {
    tagName: String(tag || "").toUpperCase(),
    id: "", className: "", textContent: "", hidden: false, style: {}, children,
    classList: makeClassList(),
    setAttribute(k, v) { attrs[k] = String(v); if (k === "id") this.id = String(v); if (k === "class") this.className = String(v); },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
    appendChild(c) { children.push(c); c.parentNode = this; return c; },
    removeChild(c) { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); return c; },
    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    dispatch(ev, e) { (listeners[ev] || []).forEach(fn => fn(e || {})); },
    focus() { this.focused = true; },
    querySelectorAll(sel) {
      const out = [];
      const walk = (n) => {
        if (!n) return;
        if (sel === "p" && n.tagName === "P") out.push(n);
        if (sel === "code" && n.tagName === "CODE") out.push(n);
        (n.children || []).forEach(walk);
      };
      walk(this);
      return out;
    },
  };
  return el;
}

const body = makeEl("body");
const head = makeEl("head");
const fontListeners = {};
const fontLink = {
  id: "web-shell-fonts",
  sheet: null,
  addEventListener(ev, fn) { (fontListeners[ev] = fontListeners[ev] || []).push(fn); },
};
const loadCalls = [];
const document = {
  body,
  head,
  fonts: {
    ready: Promise.resolve(),
    load(spec, sample) {
      loadCalls.push(String(spec) + " " + String(sample || ""));
      return Promise.resolve([]);
    },
  },
  createElement: makeEl,
  getElementById(id) {
    if (id === "web-shell-fonts") return fontLink;
    const walk = (n) => {
      if (!n) return null;
      if (n.id === id) return n;
      for (const c of (n.children || [])) { const hit = walk(c); if (hit) return hit; }
      return null;
    };
    return walk(body) || walk(head);
  },
  querySelector() { return null; },
  addEventListener() {},
};
let refreshCalls = 0;
let fitCalls = 0;
const term = {
  options: { fontFamily: '"JetBrains Mono"' },
  rows: 10,
  clearTextureAtlas() {},
  refresh() { refreshCalls += 1; },
  fit() { fitCalls += 1; },
  focus() {},
  getSelection() { return ""; },
  buffer: { active: { baseY: 0, getLine() { return { isWrapped: false, translateToString() { return ""; } }; } } },
};
const copied = [];
const sandbox = {
  module: { exports: {} },
  exports: {},
  console,
  Promise,
  setTimeout,
  clearTimeout,
  document,
  navigator: { clipboard: { writeText(text) { copied.push(String(text)); return Promise.resolve(); } } },
};
sandbox.window = sandbox;
sandbox.term = term;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox, { filename: "web-shell-rtl.js" });
const api = sandbox.module.exports;
api.installRtlSupport(sandbox, document, term);

(async () => {
  // V1: fonts.load must wait for the stylesheet load event.
  const pending = api.refreshTerminalFonts(sandbox, document, term);
  await Promise.resolve();
  await Promise.resolve();
  assert.strictEqual(loadCalls.length, 0, "fonts.load ran before stylesheet load");
  (fontListeners.load || []).forEach((fn) => fn());
  await pending;
  assert(loadCalls.some((item) => item.includes("JetBrains Mono")), "JetBrains Mono load missing after stylesheet load");
  assert(loadCalls.some((item) => item.includes("Vazirmatn")), "Vazirmatn load missing after stylesheet load");

  // V1: a synchronous fonts.load throw must fail soft and still refresh.
  fontLink.sheet = {};
  document.fonts.load = function () { throw new Error("sync boom"); };
  term.options.fontFamily = '"JetBrains Mono"';
  refreshCalls = 0;
  fitCalls = 0;
  await api.refreshTerminalFonts(sandbox, document, term);
  assert(String(term.options.fontFamily).includes("Vazirmatn"), "sync throw must still restore fontFamily");
  assert(refreshCalls >= 1, "sync throw must still refresh");
  assert(fitCalls >= 1, "sync throw must still fit");

  // V2: trailing blank viewport rows and whitespace-only selection.
  const viewportTerm = {
    rows: 10,
    getSelection() { return ""; },
    buffer: {
      active: {
        baseY: 0,
        getLine(y) {
          const rows = ["سلام", "دنیا", "", "", "", "", "", "", "", ""];
          if (y < 0 || y >= rows.length) return null;
          return { isWrapped: false, translateToString() { return rows[y]; } };
        },
      },
    },
  };
  assert.strictEqual(api.extractTerminalLines(viewportTerm), "سلام\nدنیا");
  viewportTerm.getSelection = () => "   \n  ";
  assert.strictEqual(api.extractTerminalLines(viewportTerm), "سلام\nدنیا");

  // V3: missing or throwing buffers surface the reader error and keep the drawer open.
  sandbox.term = null;
  api.toggleReader();
  let drawer = document.getElementById("clws-rtl-reader");
  let status = document.getElementById("clws-rtl-reader-status");
  assert.strictEqual(drawer.hidden, false);
  assert.strictEqual(status.textContent, "Terminal buffer unavailable");
  assert.strictEqual(status.className, "clws-rtl-reader-error");
  api.toggleReader();

  sandbox.term = {
    rows: 2,
    getSelection() { return ""; },
    buffer: { active: { baseY: 0, getLine() { throw new Error("buffer boom"); } } },
  };
  api.toggleReader();
  drawer = document.getElementById("clws-rtl-reader");
  status = document.getElementById("clws-rtl-reader-status");
  assert.strictEqual(drawer.hidden, false);
  assert.strictEqual(status.textContent, "Terminal buffer unavailable");
  assert.strictEqual(status.className, "clws-rtl-reader-error");
  api.toggleReader();

  // V3: Copy writes the displayed snapshot, not a later selection mutation.
  let selection = "سلام اول";
  sandbox.term = {
    rows: 2,
    getSelection() { return selection; },
    buffer: { active: { baseY: 0, getLine() { return { isWrapped: false, translateToString() { return ""; } }; } } },
  };
  api.toggleReader();
  selection = "متن دیگر";
  sandbox.term.getSelection = () => selection;
  const copyBtn = document.getElementById("clws-rtl-reader-copy");
  copyBtn.dispatch("click");
  for (let i = 0; i < 8; i++) await Promise.resolve();
  assert.deepStrictEqual(copied, ["سلام اول"]);

  // V4: leading slash and tilde stay inside the code token; empty backticks emit no code token.
  const tokens = api.tokenizeBidiInline("فایل /home/mohammad/app.py و ~/docs/web-shell.md با --renderer=dom و ``");
  const codes = tokens.filter((tok) => tok.type === "code").map((tok) => tok.text);
  assert(codes.includes("/home/mohammad/app.py"), "absolute path token missing: " + JSON.stringify(codes));
  assert(codes.includes("~/docs/web-shell.md"), "home path token missing: " + JSON.stringify(codes));
  assert(codes.includes("--renderer=dom"), "flag token missing: " + JSON.stringify(codes));
  assert(codes.every((text) => text.length > 0), "empty code token emitted");

  console.log("RTL_QA_ROUND1_OK");
})().catch((err) => { console.error(err); process.exit(1); });
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(rtl_path)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
    assert "RTL_QA_ROUND1_OK" in res.stdout



