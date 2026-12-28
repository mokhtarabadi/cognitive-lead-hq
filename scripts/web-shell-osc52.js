/**
 * Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
 *
 * Write-only OSC 52 clipboard bridge for ttyd 1.7.7 (whose bundled xterm.js
 * drops OSC 52 sequences). Injected into the runtime-cached ttyd index.html
 * served via `ttyd -I`.
 *
 * Security invariants:
 * - Write-only: OSC 52 read queries (`ESC ] 52 ; <sel> ; ? BEL`) are strictly
 *   ignored so remote shell processes cannot exfiltrate browser clipboard data.
 * - Memory bounded: payloads larger than `maxBytes` (default 1 MiB decoded)
 *   reset the state machine immediately to prevent memory DoS.
 * - Non-invasive: intercepts `window.WebSocket` via `addEventListener('message')`
 *   only on ttyd OUTPUT frames (`byte[0] === 0x30`), leaving ttyd's own framing
 *   and xterm.js handlers untouched.
 *
 * Portability:
 * - Exports pure parser helpers when `module.exports` exists (Node unit tests).
 * - Automatically installs the browser WebSocket shim when `window.WebSocket`
 *   exists (guarded by `window.__webShellOsc52Installed`).
 *
 * Note: Never include a literal closing script tag sequence inside this file
 * because it is embedded directly into an inline script block in index.html.
 */
(function (root) {
  "use strict";

  /** ttyd WebSocket binary command byte for server -> client terminal output ('0'). */
  var TTYD_CMD_OUTPUT = 0x30;
  /** Default cap on decoded clipboard payload size (1 MiB). */
  var DEFAULT_MAX_BYTES = 1024 * 1024;
  /** Max length of OSC 52 target selector field (e.g. "c", "cp", "s0"). */
  var MAX_TARGET_BYTES = 16;

  // Parser finite-state machine states.
  var STATE_IDLE = 0;
  var STATE_ESC = 1;
  var STATE_OSC_PREFIX = 2;
  var STATE_TARGETS = 3;
  var STATE_PAYLOAD = 4;
  var STATE_PAYLOAD_ESC = 5;

  /**
   * Decode a validated Base64 string into a UTF-8 JavaScript string.
   *
   * Rejects empty strings, OSC 52 read queries ("?"), malformed Base64, or
   * payloads whose decoded byte length exceeds `maxBytes`.
   *
   * @param {string} rawPayload Raw ASCII bytes collected between the second ';' and terminator.
   * @param {number} maxBytes Maximum allowed decoded byte length.
   * @returns {string | null} Decoded UTF-8 text, or null if rejected/invalid.
   */
  function decodeBase64Utf8(rawPayload, maxBytes) {
    var cleaned = rawPayload.replace(/[\r\n\t ]+/g, "");
    // Security gate: strictly block OSC 52 clipboard read queries ("?") and ignore empty clears.
    if (!cleaned || cleaned === "?") {
      return null;
    }
    // Validate canonical Base64 alphabet and length before decoding.
    if (cleaned.length % 4 === 1 || !/^[A-Za-z0-9+/]*={0,2}$/.test(cleaned)) {
      return null;
    }
    var padLen = (4 - (cleaned.length % 4)) % 4;
    var padded = cleaned + "===".slice(0, padLen);

    var bytes;
    try {
      if (typeof Buffer !== "undefined" && typeof Buffer.from === "function") {
        bytes = new Uint8Array(Buffer.from(padded, "base64"));
      } else if (typeof atob === "function") {
        var bin = atob(padded);
        bytes = new Uint8Array(bin.length);
        for (var i = 0; i < bin.length; i++) {
          bytes[i] = bin.charCodeAt(i);
        }
      } else {
        return null;
      }
    } catch (_err) {
      return null;
    }

    if (bytes.length > maxBytes) {
      return null;
    }
    if (typeof TextDecoder === "function") {
      return new TextDecoder("utf-8", { fatal: false }).decode(bytes);
    }
    // Fallback UTF-8 decoding when TextDecoder is unavailable.
    var out = "";
    for (var j = 0; j < bytes.length; j++) {
      out += String.fromCharCode(bytes[j]);
    }
    return out;
  }

  /**
   * Create a stateful streaming OSC 52 parser safe across arbitrary chunk boundaries.
   *
   * Recognizes `ESC ] 52 ; <targets> ; <base64> (BEL | ESC \)`.
   *
   * @param {{ onCopy: (text: string) => void, maxBytes?: number }} options Parser callbacks and limits.
   * @returns {{ feed: (chunk: Uint8Array) => void, reset: () => void }} Stateful parser instance.
   */
  function createOsc52Parser(options) {
    var onCopy = options && typeof options.onCopy === "function" ? options.onCopy : function () {};
    var maxBytes =
      options && typeof options.maxBytes === "number" && options.maxBytes > 0
        ? options.maxBytes
        : DEFAULT_MAX_BYTES;
    // Account for Base64 expansion (4/3) plus small margin for line wraps/padding.
    var maxEncodedChars = Math.ceil((maxBytes * 4) / 3) + 64;

    var state = STATE_IDLE;
    var prefixIdx = 0;
    var targetLen = 0;
    var payloadChars = [];

    function reset() {
      state = STATE_IDLE;
      prefixIdx = 0;
      targetLen = 0;
      payloadChars = [];
    }

    function finalize() {
      var raw = payloadChars.join("");
      reset();
      var decoded = decodeBase64Utf8(raw, maxBytes);
      if (decoded !== null) {
        onCopy(decoded);
      }
    }

    /**
     * Feed a chunk of raw terminal output bytes into the OSC 52 state machine.
     *
     * @param {Uint8Array} chunk Raw bytes from the PTY output stream.
     */
    function feed(chunk) {
      if (!chunk || !chunk.length) {
        return;
      }
      for (var i = 0; i < chunk.length; i++) {
        var b = chunk[i];

        if (state === STATE_IDLE) {
          if (b === 0x1b) {
            state = STATE_ESC;
          }
          continue;
        }

        if (state === STATE_ESC) {
          if (b === 0x5d) {
            // Saw ESC ] — start matching "52;" prefix.
            state = STATE_OSC_PREFIX;
            prefixIdx = 0;
          } else if (b !== 0x1b) {
            state = STATE_IDLE;
          }
          continue;
        }

        if (state === STATE_OSC_PREFIX) {
          // Match exact bytes '5' (0x35), '2' (0x32), ';' (0x3b).
          if (prefixIdx === 0 && b === 0x35) {
            prefixIdx = 1;
          } else if (prefixIdx === 1 && b === 0x32) {
            prefixIdx = 2;
          } else if (prefixIdx === 2 && b === 0x3b) {
            state = STATE_TARGETS;
            targetLen = 0;
          } else if (b === 0x1b) {
            state = STATE_ESC;
          } else {
            state = STATE_IDLE;
          }
          continue;
        }

        if (state === STATE_TARGETS) {
          if (b === 0x3b) {
            // Reached second ';' — start collecting Base64 payload.
            state = STATE_PAYLOAD;
            payloadChars = [];
          } else if (b === 0x07 || targetLen >= MAX_TARGET_BYTES) {
            reset();
          } else if (b === 0x1b) {
            reset();
            state = STATE_ESC;
          } else {
            targetLen += 1;
          }
          continue;
        }

        if (state === STATE_PAYLOAD) {
          if (b === 0x07) {
            // BEL terminator completes the OSC 52 sequence.
            finalize();
          } else if (b === 0x1b) {
            // Possible ST terminator (ESC \).
            state = STATE_PAYLOAD_ESC;
          } else if (payloadChars.length >= maxEncodedChars) {
            // Exceeded safety cap — drop payload immediately to bound memory.
            reset();
          } else {
            payloadChars.push(String.fromCharCode(b));
          }
          continue;
        }

        if (state === STATE_PAYLOAD_ESC) {
          if (b === 0x5c) {
            // Completed ST terminator (ESC \).
            finalize();
          } else if (b === 0x1b) {
            reset();
            state = STATE_ESC;
          } else if (b === 0x5d) {
            // Interrupted by a new OSC sequence.
            reset();
            state = STATE_OSC_PREFIX;
          } else {
            reset();
          }
        }
      }
    }

    return { feed: feed, reset: reset };
  }

  /**
   * Inspect a raw ttyd WebSocket binary frame and feed OUTPUT payloads to `parser`.
   *
   * @param {ArrayBuffer | Uint8Array} frame Raw binary WebSocket message data.
   * @param {{ feed: (chunk: Uint8Array) => void }} parser OSC 52 parser instance.
   * @returns {boolean} True if frame was an OUTPUT frame and processed, false otherwise.
   */
  function handleTtydFrame(frame, parser) {
    if (!frame) {
      return false;
    }
    var view = frame instanceof Uint8Array ? frame : new Uint8Array(frame);
    // ttyd prefixes every binary frame with a 1-byte command id; 0x30 ('0') is OUTPUT.
    if (view.length <= 1 || view[0] !== TTYD_CMD_OUTPUT) {
      return false;
    }
    parser.feed(view.subarray(1));
    return true;
  }

  /**
   * Legacy synchronous clipboard copy via an off-screen textarea and execCommand.
   *
   * @param {string} text Text to write to the clipboard.
   * @returns {boolean} True if execCommand reported success.
   */
  function legacyCopy(text) {
    if (typeof document === "undefined" || !document.body) {
      return false;
    }
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.left = "-9999px";
    ta.style.top = "0";
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    var ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (_err) {
      ok = false;
    }
    document.body.removeChild(ta);
    return ok;
  }

  /**
   * Render an accessible 1-tap fallback button when browser security blocks async
   * WebSocket-triggered clipboard writes (e.g., iOS Safari or strict mobile browsers).
   *
   * @param {string} text Decoded OSC 52 text waiting to be copied on user gesture.
   */
  function showCopyToast(text) {
    if (typeof document === "undefined" || !document.body) {
      return;
    }
    var existing = document.getElementById("web-shell-osc52-toast");
    if (existing && existing.parentNode) {
      existing.parentNode.removeChild(existing);
    }

    var btn = document.createElement("button");
    btn.id = "web-shell-osc52-toast";
    btn.type = "button";
    btn.setAttribute("role", "status");
    btn.setAttribute("aria-live", "polite");
    btn.textContent = "Copy TUI selection (OSC 52)";
    // High-contrast accessible palette (>= 12:1 contrast), zero motion for reduced-motion compliance.
    btn.style.position = "fixed";
    btn.style.right = "16px";
    btn.style.bottom = "16px";
    btn.style.zIndex = "2147483647";
    btn.style.background = "var(--gd-surface, #141a23)";
    btn.style.color = "var(--gd-text, #e6ebf2)";
    btn.style.border = "2px solid var(--gd-accent, #5eead4)";
    btn.style.borderRadius = "6px";
    btn.style.padding = "10px 14px";
    btn.style.fontFamily = "var(--gd-sans, \"Inter\", \"Vazirmatn\", system-ui, -apple-system, sans-serif)";
    btn.style.fontSize = "14px";
    btn.setAttribute("dir", "auto");
    btn.style.cursor = "pointer";

    var dismissed = false;
    var timerId = null;

    function dismiss() {
      if (dismissed) {
        return;
      }
      dismissed = true;
      if (timerId !== null) {
        clearTimeout(timerId);
      }
      document.removeEventListener("keydown", onKeyDown);
      if (btn.parentNode) {
        btn.parentNode.removeChild(btn);
      }
    }

    function onKeyDown(ev) {
      if (ev.key === "Escape") {
        dismiss();
      }
    }

    btn.addEventListener("click", function () {
      if (typeof navigator !== "undefined" && navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(dismiss, function () {
          legacyCopy(text);
          dismiss();
        });
      } else {
        legacyCopy(text);
        dismiss();
      }
    });

    document.addEventListener("keydown", onKeyDown);
    document.body.appendChild(btn);
    timerId = setTimeout(dismiss, 8000);
  }

  /**
   * Attempt automatic clipboard write via Async Clipboard API, falling back to
   * legacy execCommand and finally a 1-tap user-gesture toast button.
   *
   * @param {string} text Decoded UTF-8 clipboard payload.
   */
  function writeClipboard(text) {
    if (typeof navigator !== "undefined" && navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).catch(function () {
        if (!legacyCopy(text)) {
          showCopyToast(text);
        }
      });
      return;
    }
    if (!legacyCopy(text)) {
      showCopyToast(text);
    }
  }

  /**
   * Decide what the terminal should do with a keydown event for modern TUI
   * copy/paste ergonomics.
   *
   * Returning false tells xterm.js to stop processing the key; returning true
   * lets xterm.js encode it normally. The function is pure: it reads `state`
   * and calls only the supplied `actions`, which keeps it unit-testable.
   *
   * @param {KeyboardEvent} ev Browser key event.
   * @param {{ isMac?: boolean, hasSelection?: boolean, selection?: string }} state Terminal state snapshot.
   * @param {{ copyText?: (t: string) => void, clearSelection?: () => void, pasteFromClipboard?: () => void, sendInput?: (s: string) => void }} actions Side-effect callbacks.
   * @returns {boolean} True to let xterm.js handle the key, false when consumed.
   */
  function handleTerminalKeyEvent(ev, state, actions) {
    // Only keydown is handled; keyup/keypress must flow through untouched.
    if (!ev || ev.type !== "keydown") {
      return true;
    }
    state = state || {};
    actions = actions || {};
    var isMac = !!state.isMac;
    var hasSelection = !!(state.hasSelection && state.selection);
    var key = ev.key || "";

    // Shift+Enter: emit CSI u so TUIs can tell it apart from plain Enter.
    if (key === "Enter" && ev.shiftKey && !ev.ctrlKey && !ev.altKey && !ev.metaKey) {
      if (ev.preventDefault) {
        ev.preventDefault();
      }
      if (typeof actions.sendInput === "function") {
        actions.sendInput("\x1b[13;2u");
      }
      return false;
    }

    // Shift+Insert: let the browser fire its native paste event (no double paste).
    if (key === "Insert" && ev.shiftKey && !ev.ctrlKey && !ev.altKey && !ev.metaKey) {
      return false;
    }

    // Explicit copy: Ctrl+Shift+C on non-Mac, Cmd+Shift+C on Mac.
    if (
      ((isMac && ev.metaKey) || (!isMac && ev.ctrlKey)) &&
      ev.shiftKey &&
      !ev.altKey &&
      (key === "c" || key === "C")
    ) {
      if (ev.preventDefault) {
        ev.preventDefault();
      }
      if (hasSelection) {
        if (typeof actions.copyText === "function") {
          actions.copyText(state.selection);
        }
        if (typeof actions.clearSelection === "function") {
          actions.clearSelection();
        }
      }
      return false;
    }

    // Smart Ctrl+C on non-Mac: copy a selection, otherwise pass SIGINT.
    if (!isMac && ev.ctrlKey && !ev.shiftKey && !ev.altKey && !ev.metaKey && (key === "c" || key === "C")) {
      if (hasSelection) {
        if (ev.preventDefault) {
          ev.preventDefault();
        }
        if (typeof actions.copyText === "function") {
          actions.copyText(state.selection);
        }
        if (typeof actions.clearSelection === "function") {
          actions.clearSelection();
        }
        return false;
      }
      return true;
    }

    // Cmd+C on Mac: copy when possible, but always swallow it so it never types "c".
    if (isMac && ev.metaKey && !ev.ctrlKey && !ev.altKey && !ev.shiftKey && (key === "c" || key === "C")) {
      if (hasSelection) {
        if (ev.preventDefault) {
          ev.preventDefault();
        }
        if (typeof actions.copyText === "function") {
          actions.copyText(state.selection);
        }
        if (typeof actions.clearSelection === "function") {
          actions.clearSelection();
        }
      }
      return false;
    }

    // Ctrl+Shift+V on non-Mac: paste from the async clipboard API.
    if (!isMac && ev.ctrlKey && ev.shiftKey && !ev.altKey && !ev.metaKey && (key === "v" || key === "V")) {
      if (ev.preventDefault) {
        ev.preventDefault();
      }
      if (typeof actions.pasteFromClipboard === "function") {
        actions.pasteFromClipboard();
      }
      return false;
    }

    // Cmd+V on Mac: leave preventDefault alone so the native paste event fires once.
    if (isMac && ev.metaKey && !ev.ctrlKey && !ev.altKey && !ev.shiftKey && (key === "v" || key === "V")) {
      return false;
    }

    // Everything else (including Ctrl+V and plain Enter) goes to xterm.js.
    return true;
  }

  /**
   * Install the non-invasive WebSocket proxy once in browser environments.
   */
  function installBrowserBridge() {
    if (typeof window === "undefined" || typeof window.WebSocket !== "function") {
      return;
    }
    if (window.__webShellOsc52Installed) {
      return;
    }
    window.__webShellOsc52Installed = true;

    var NativeWebSocket = window.WebSocket;
    // Most recent ttyd socket, used to send INPUT frames for key sequences.
    var latestSocket = null;
    function WebSocketProxy() {
      var args = Array.prototype.slice.call(arguments);
      // Preserve exact argument arity so browsers never coerce undefined protocols.
      var ws =
        args.length === 0
          ? new NativeWebSocket()
          : args.length === 1
            ? new NativeWebSocket(args[0])
            : new NativeWebSocket(args[0], args[1]);

      var parser = createOsc52Parser({ onCopy: writeClipboard });
      // Chain Blob decoding strictly FIFO so split WebSocket frames stay ordered.
      var blobChain = Promise.resolve();

      ws.addEventListener("message", function (event) {
        var data = event && event.data;
        if (data instanceof ArrayBuffer) {
          handleTtydFrame(data, parser);
        } else if (typeof Blob !== "undefined" && data instanceof Blob) {
          blobChain = blobChain
            .then(function () {
              return data.arrayBuffer();
            })
            .then(function (ab) {
              handleTtydFrame(ab, parser);
            })
            .catch(function () {});
        }
      });

      latestSocket = ws;
      return ws;
    }

    WebSocketProxy.prototype = NativeWebSocket.prototype;
    WebSocketProxy.CONNECTING = NativeWebSocket.CONNECTING;
    WebSocketProxy.OPEN = NativeWebSocket.OPEN;
    WebSocketProxy.CLOSING = NativeWebSocket.CLOSING;
    WebSocketProxy.CLOSED = NativeWebSocket.CLOSED;
    window.WebSocket = WebSocketProxy;

    /**
     * Send a raw byte sequence to the pty as a ttyd INPUT frame (command id '0').
     *
     * @param {string} sequence Terminal byte sequence (for example the CSI u Shift+Enter).
     */
    function sendInput(sequence) {
      var sock = latestSocket;
      if (!sock || sock.readyState !== 1) {
        return;
      }
      var payload = new Uint8Array(sequence.length + 1);
      payload[0] = 0x30;
      for (var i = 0; i < sequence.length; i++) {
        payload[i + 1] = sequence.charCodeAt(i) & 0xff;
      }
      sock.send(payload);
    }

    /**
     * Show a short-lived accessible status pill using DESIGN.md Graphite Desk tokens.
     *
     * @param {string} message Status text ("Copied", "Paste blocked by browser", ...).
     */
    function showCopiedNotice(message) {
      if (typeof document === "undefined" || !document.body) {
        return;
      }
      var existing = document.getElementById("web-shell-copy-notice");
      if (existing && existing.parentNode) {
        existing.parentNode.removeChild(existing);
      }
      var pill = document.createElement("div");
      pill.id = "web-shell-copy-notice";
      pill.setAttribute("role", "status");
      pill.setAttribute("aria-live", "polite");
      pill.textContent = message;
      // Panel surface, Signal Mint border, Chalk text, zero motion.
      pill.style.position = "fixed";
      pill.style.right = "16px";
      pill.style.bottom = "16px";
      pill.style.zIndex = "2147483647";
      pill.style.background = "var(--gd-surface, #141a23)";
      pill.style.color = "var(--gd-text, #e6ebf2)";
      pill.style.border = "1px solid var(--gd-accent, #5eead4)";
      pill.style.borderRadius = "6px";
      pill.style.padding = "8px 12px";
      pill.style.fontFamily = "var(--gd-sans, \"Inter\", \"Vazirmatn\", system-ui, -apple-system, sans-serif)";
      pill.style.fontSize = "13px";
      pill.setAttribute("dir", "auto");
      pill.style.pointerEvents = "none";
      document.body.appendChild(pill);
      setTimeout(function () {
        if (pill.parentNode) {
          pill.parentNode.removeChild(pill);
        }
      }, 1600);
    }

    /**
     * Detect the Mac modifier convention without a user-agent library.
     *
     * @returns {boolean} True on macOS/iOS-like platforms.
     */
    function isMacPlatform() {
      var source =
        (typeof navigator !== "undefined" && (navigator.platform || navigator.userAgent)) || "";
      return /Mac|iPhone|iPad/.test(source);
    }

    // Attach the custom key handler once ttyd publishes window.term (poll at most 5s).
    var keysAttached = false;
    var pollCount = 0;
    function attachKeysWhenReady() {
      if (keysAttached) {
        return;
      }
      if (window.__webShellKeysAttached) {
        keysAttached = true;
        return;
      }
      var term = window.term;
      if (term && typeof term.attachCustomKeyEventHandler === "function") {
        keysAttached = true;
        window.__webShellKeysAttached = true;
        term.attachCustomKeyEventHandler(function (ev) {
          var selection = typeof term.getSelection === "function" ? term.getSelection() : "";
          return handleTerminalKeyEvent(
            ev,
            { isMac: isMacPlatform(), hasSelection: !!selection, selection: selection },
            {
              copyText: function (text) {
                writeClipboard(text);
                showCopiedNotice("Copied");
              },
              clearSelection: function () {
                if (typeof term.clearSelection === "function") {
                  term.clearSelection();
                }
              },
              pasteFromClipboard: function () {
                if (
                  typeof navigator !== "undefined" &&
                  navigator.clipboard &&
                  navigator.clipboard.readText
                ) {
                  navigator.clipboard.readText().then(
                    function (text) {
                      if (text && typeof term.paste === "function") {
                        term.paste(text);
                      }
                    },
                    function () {
                      showCopiedNotice("Paste blocked by browser");
                    }
                  );
                }
              },
              sendInput: sendInput,
            }
          );
        });
        return;
      }
      if (pollCount++ < 50) {
        setTimeout(attachKeysWhenReady, 100);
      }
    }

    attachKeysWhenReady();

    // File-link layer reuses the same clipboard write and toast helpers.
    if (typeof window !== "undefined") {
      window.__webShellClipboard = Object.freeze({
        write: writeClipboard,
        notify: showCopiedNotice,
      });
    }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      TTYD_CMD_OUTPUT: TTYD_CMD_OUTPUT,
      DEFAULT_MAX_BYTES: DEFAULT_MAX_BYTES,
      decodeBase64Utf8: decodeBase64Utf8,
      createOsc52Parser: createOsc52Parser,
      handleTtydFrame: handleTtydFrame,
      handleTerminalKeyEvent: handleTerminalKeyEvent,
    };
  } else {
    installBrowserBridge();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
