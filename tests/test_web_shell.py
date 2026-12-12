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
