// Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
/**
 * Mobile layer for the ttyd web shell: coarse-pointer auto font, touch key
 * toolbar, and a screen wake lock. Injected beside web-shell-osc52.js by
 * scripts/web-shell.sh through the same cached-index mechanism.
 *
 * Safety contract:
 * - Coarse pointers only. On a desktop (fine pointer) nothing is wrapped,
 *   rendered, or resized, so the existing experience stays byte-identical.
 * - Input sequences come from a fixed table below. Nothing is read from the
 *   page, the network, or storage, and no code is evaluated.
 * - Every browser touchpoint is defensive. A failure here must never break
 *   the terminal, so wiring errors are swallowed by design.
 * - Never include the literal closing script tag in this file, because the
 *   launcher inlines it into index.html verbatim.
 */
(function (root) {
  "use strict";

  // ttyd client-to-server INPUT command byte, as a one-character string.
  // The bundled client sends data as a binary frame with this first byte,
  // and the server also accepts the same byte as a text frame prefix.
  var TTYD_CMD_INPUT = "0";

  // Viewport short side (CSS px) at or below which a coarse pointer is a
  // phone. Tablets and desktop windows keep the launcher font size.
  var PHONE_MAX_SHORT_SIDE = 520;

  // Auto font sizes for phones. Desktop remains WEB_SHELL_FONT_SIZE (16).
  var PORTRAIT_FONT_SIZE = 14;
  var LANDSCAPE_FONT_SIZE = 15;
  var FONT_SIZE_STORAGE_KEY = "clws_font_size_v1";
  var USER_FONT_MIN = 10;
  var USER_FONT_MAX = 28;

  /**
   * Read a persisted user terminal font-size override from localStorage.
   * Returns an integer in [10, 28], or null when unset or invalid.
   */
  function readUserFontOverride(storage) {
    try {
      var store =
        storage ||
        (typeof window !== "undefined" ? window.localStorage : null);
      if (!store || typeof store.getItem !== "function") {
        return null;
      }
      var raw = store.getItem(FONT_SIZE_STORAGE_KEY);
      if (raw === null || raw === undefined || raw === "") {
        return null;
      }
      var parsed = Number(raw);
      if (!isFinite(parsed)) {
        return null;
      }
      var rounded = Math.round(parsed);
      if (rounded < USER_FONT_MIN || rounded > USER_FONT_MAX) {
        return null;
      }
      return rounded;
    } catch (_err) {
      return null;
    }
  }

  // Toolbar height budget in px: 6px padding + 44px button + 6px padding.
  var TOOLBAR_HEIGHT_PX = 56;

  /**
   * Fixed touch-key table. `sequence` is the exact byte string sent to the
   * pty for that key. Tmux combos prefix the key with the tmux prefix byte
   * (Ctrl-B, 0x02) so Detach and Copy mode work in one tap.
   *
   * The final ^R entry sends Ctrl-R (0x12): inside tmux copy-mode (emacs
   * keytable) it starts a backward search, and at a shell prompt it opens
   * reverse-i-search. Indices 0..11 are pinned by tests and must keep their
   * order; new keys append at the end.
   *
   * @type {Array<{id: string, label: string, sequence: string}>}
   */
  var KEY_SEQUENCES = [
    { id: "esc", label: "Esc", sequence: "\x1b" },
    { id: "tab", label: "Tab", sequence: "\t" },
    { id: "ctrlc", label: "^C", sequence: "\x03" },
    { id: "ctrld", label: "^D", sequence: "\x04" },
    { id: "up", label: "\u2191", sequence: "\x1b[A" },
    { id: "down", label: "\u2193", sequence: "\x1b[B" },
    { id: "right", label: "\u2192", sequence: "\x1b[C" },
    { id: "left", label: "\u2190", sequence: "\x1b[D" },
    { id: "pgup", label: "PgUp", sequence: "\x1b[5~" },
    { id: "pgdn", label: "PgDn", sequence: "\x1b[6~" },
    { id: "tmux-detach", label: "Detach", sequence: "\x02d" },
    { id: "tmux-copy", label: "Copy mode", sequence: "\x02[" },
    { id: "ctrlr", label: "^R", sequence: "\x12" },
  ];

  /**
   * Detect screen orientation from Screen Orientation API or legacy
   * window.orientation so a mobile virtual keyboard shrinking innerHeight
   * below innerWidth never flips a portrait phone into landscape sizing.
   *
   * @returns {"portrait" | "landscape" | null}
   */
  function detectScreenOrientation() {
    try {
      if (root && root.screen && root.screen.orientation) {
        var orientationType = root.screen.orientation.type;
        if (typeof orientationType === "string") {
          if (orientationType.indexOf("portrait") === 0) {
            return "portrait";
          }
          if (orientationType.indexOf("landscape") === 0) {
            return "landscape";
          }
        }
      }
      if (root && typeof root.orientation === "number") {
        // Legacy iOS Safari: 0 or 180 is portrait, 90 or -90 is landscape.
        return Math.abs(root.orientation) === 90 ? "landscape" : "portrait";
      }
    } catch (_err) {
      return null;
    }
    return null;
  }

  /**
   * Pick an auto font size for a viewport, or null to leave xterm alone.
   *
   * Rules, in order:
   * - Invalid dimensions or a fine pointer return null (desktop untouched).
   * - Short side above the phone ceiling returns null (tablet untouched).
   * - Explicit screen orientation ("portrait" or "landscape") overrides
   *   width < height so a soft keyboard shrinking innerHeight in portrait
   *   never switches to landscape font sizing.
   * - Portrait phones get 12px, landscape phones get 14px.
   *
   * @param {{width: number, height: number, coarse: boolean, orientation?: string | null}} viewport
   * @returns {number | null} Font size in px, or null for no change.
   */
  function fontSizeForViewport(viewport) {
    if (!viewport || viewport.coarse !== true) {
      return null;
    }
    var width = viewport.width;
    var height = viewport.height;
    if (
      typeof width !== "number" ||
      typeof height !== "number" ||
      !isFinite(width) ||
      !isFinite(height) ||
      width <= 0 ||
      height <= 0
    ) {
      return null;
    }
    if (Math.min(width, height) > PHONE_MAX_SHORT_SIDE) {
      return null;
    }
    if (viewport.orientation === "portrait") {
      return PORTRAIT_FONT_SIZE;
    }
    if (viewport.orientation === "landscape") {
      return LANDSCAPE_FONT_SIZE;
    }
    return width < height ? PORTRAIT_FONT_SIZE : LANDSCAPE_FONT_SIZE;
  }

  /**
   * Build one ttyd INPUT frame for a key sequence.
   *
   * @param {string} sequence Raw key bytes from KEY_SEQUENCES.
   * @returns {string | null} The framed string, or null for empty input.
   */
  function buildInputFrame(sequence) {
    if (typeof sequence !== "string" || sequence.length === 0) {
      return null;
    }
    return TTYD_CMD_INPUT + sequence;
  }

  /**
   * Report whether the primary pointer is coarse (touch). Any failure to
   * ask matchMedia counts as a fine pointer, so desktops stay untouched.
   *
   * @returns {boolean} True only on a positively detected coarse pointer.
   */
  function isCoarsePointer() {
    try {
      return (
        root &&
        typeof root.matchMedia === "function" &&
        root.matchMedia("(pointer: coarse)").matches === true
      );
    } catch (_err) {
      return false;
    }
  }

  /**
   * Ensure the viewport meta covers the notch area (viewport-fit=cover).
   * Runs in <head>, before the ttyd client measures the window.
   */
  function ensureViewportMeta() {
    try {
      if (typeof document === "undefined" || !document.head) {
        return;
      }
      var meta = document.querySelector('meta[name="viewport"]');
      if (!meta) {
        meta = document.createElement("meta");
        meta.setAttribute("name", "viewport");
        meta.setAttribute(
          "content",
          "width=device-width, initial-scale=1, viewport-fit=cover",
        );
        document.head.appendChild(meta);
        return;
      }
      var content = meta.getAttribute("content") || "";
      if (content.indexOf("viewport-fit") === -1) {
        meta.setAttribute(
          "content",
          content + (content ? ", " : "") + "viewport-fit=cover",
        );
      }
    } catch (_err) {
      // A missing meta tweak must never block terminal startup.
    }
  }

  /**
   * Install the mobile layer once, coarse pointers only.
   *
   * Wraps window.WebSocket after the OSC 52 proxy to capture the live ttyd
   * socket for toolbar sends, polls briefly for window.term (the ttyd
   * client exposes it with a fit() helper attached), auto-sizes the font,
   * builds the touch toolbar, shrinks the terminal host by the toolbar
   * height, and holds a screen wake lock while the page is visible.
   */
  function installMobileLayer() {
    if (typeof window === "undefined" || typeof window.WebSocket !== "function") {
      return;
    }
    if (window.__webShellMobileInstalled) {
      return;
    }
    if (!isCoarsePointer()) {
      // Desktop path: wrap nothing, render nothing, resize nothing.
      return;
    }
    window.__webShellMobileInstalled = true;
    ensureViewportMeta();

    var latestSocket = null;

    /**
     * Send one table sequence as a ttyd INPUT frame over the captured
     * socket. Returns false when no open socket exists yet.
     *
     * @param {string} sequence Raw key bytes from KEY_SEQUENCES.
     * @returns {boolean} True if the frame was handed to the socket.
     */
    function sendSequence(sequence) {
      var frame = buildInputFrame(sequence);
      if (!frame || !latestSocket || latestSocket.readyState !== 1) {
        return false;
      }
      try {
        latestSocket.send(frame);
        return true;
      } catch (_err) {
        return false;
      }
    }

    var NativeWebSocket = window.WebSocket;
    function MobileWebSocketProxy() {
      var args = Array.prototype.slice.call(arguments);
      // Preserve exact argument arity for the same reason as the OSC 52
      // proxy: browsers coerce an explicit undefined protocols argument.
      var ws =
        args.length === 0
          ? new NativeWebSocket()
          : args.length === 1
            ? new NativeWebSocket(args[0])
            : new NativeWebSocket(args[0], args[1]);
      latestSocket = ws;
      return ws;
    }
    MobileWebSocketProxy.prototype = NativeWebSocket.prototype;
    MobileWebSocketProxy.CONNECTING = NativeWebSocket.CONNECTING;
    MobileWebSocketProxy.OPEN = NativeWebSocket.OPEN;
    MobileWebSocketProxy.CLOSING = NativeWebSocket.CLOSING;
    MobileWebSocketProxy.CLOSED = NativeWebSocket.CLOSED;
    window.WebSocket = MobileWebSocketProxy;

    /**
     * Apply the auto font size to window.term and refit through its fit()
     * helper, which re-sends the terminal size to tmux via ttyd resize.
     */
    function applyFontSize() {
      try {
        var userOverride = readUserFontOverride();
        var size =
          userOverride !== null
            ? userOverride
            : fontSizeForViewport({
                width: window.innerWidth,
                height: window.innerHeight,
                coarse: isCoarsePointer(),
                orientation: detectScreenOrientation(),
              });
        var term = window.term;
        if (size === null || !term) {
          return;
        }
        if (term.options && term.options.fontSize !== size) {
          term.options.fontSize = size;
        }
        if (typeof term.fit === "function") {
          term.fit();
        }
      } catch (_err) {
        // Layout races during rotation must never break the terminal.
      }
    }

    /**
     * Shrink the terminal host by the toolbar height so the prompt row is
     * not hidden behind the bar, then refit. Guarded: if the ttyd DOM
     * shape differs from the expectation, the bar simply overlays.
     */
    function constrainTerminalHost() {
      try {
        // Only reserve toolbar height when the toolbar is mounted in the DOM.
        if (
          typeof document === "undefined" ||
          !document.getElementById("web-shell-mobile-bar")
        ) {
          return;
        }
        var term = window.term;
        var element = term && term.element;
        var host = element && element.parentElement;
        if (host) {
          var focusMode = !!(
            document.body &&
            document.body.classList &&
            document.body.classList.contains("clws-focus-mode")
          );
          if (focusMode) {
            host.style.height = "100dvh";
          } else {
            host.style.height =
              "calc(100dvh - " +
              TOOLBAR_HEIGHT_PX +
              "px - env(safe-area-inset-bottom, 0px))";
          }
        }
        if (term && typeof term.fit === "function") {
          term.fit();
        }
      } catch (_err) {
        // Overlay-only fallback is acceptable on unknown DOM shapes.
      }
    }

    /**
     * Build the fixed bottom touch toolbar once the body exists. Buttons
     * are real <button> elements with 44px minimum targets (DESIGN.md
     * coarse-pointer rule), horizontally scrollable on narrow screens.
     */
    function buildToolbar() {
      try {
        if (typeof document === "undefined" || !document.body) {
          return;
        }
        if (document.getElementById("web-shell-mobile-bar")) {
          return;
        }
        var bar = document.createElement("div");
        bar.id = "web-shell-mobile-bar";
        bar.setAttribute("role", "toolbar");
        bar.setAttribute("aria-label", "Terminal keys");
        bar.style.cssText =
          "position:fixed;left:0;right:0;bottom:0;z-index:2147483646;" +
          "display:flex;gap:6px;overflow-x:auto;-webkit-overflow-scrolling:touch;" +
          "padding:6px;padding-bottom:calc(6px + env(safe-area-inset-bottom, 0px));" +
          "background:var(--gd-surface,#141a23);border-top:1px solid var(--gd-border,#263141)";

        KEY_SEQUENCES.forEach(function (keyDef) {
          var btn = document.createElement("button");
          btn.type = "button";
          btn.textContent = keyDef.label;
          btn.setAttribute("aria-label", keyDef.label + " key");
          btn.style.cssText =
            "flex:0 0 auto;min-width:44px;min-height:44px;padding:0 10px;" +
            "border-radius:8px;border:1px solid var(--gd-border,#263141);background:var(--gd-raised,#1b2430);" +
            "color:var(--gd-text,#e6ebf2);font-family:var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif);" +
            "font-size:14px;cursor:pointer;touch-action:manipulation";
          // Preserve terminal focus on tap so xterm does not dismiss the virtual keyboard.
          btn.addEventListener("mousedown", function (event) {
            event.preventDefault();
          });
          btn.addEventListener("click", function (event) {
            event.preventDefault();
            sendSequence(keyDef.sequence);
            // Blur if focused via keyboard navigation so Enter/Space cannot re-trigger.
            btn.blur();
          });
          bar.appendChild(btn);
        });

        document.body.appendChild(bar);
        constrainTerminalHost();
      } catch (_err) {
        // No toolbar is better than a broken terminal.
      }
    }

    var wakeLock = null;
    var wakeLockPending = false;

    /**
     * Safely release a wake lock sentinel and swallow async rejections
     * (such as when the browser already auto-released the lock on tab hide).
     *
     * @param {{release?: function(): Promise<void>}} sentinel
     */
    function releaseWakeLockSentinel(sentinel) {
      if (!sentinel || typeof sentinel.release !== "function") {
        return;
      }
      try {
        var releasePromise = sentinel.release();
        if (releasePromise && typeof releasePromise.catch === "function") {
          releasePromise.catch(function () {});
        }
      } catch (_err) {
        // Swallow synchronous release failures from stubbed or older browsers.
      }
    }

    /**
     * Hold a screen wake lock while visible so a phone does not sleep and
     * drop the WebSocket mid-agent-run. Race-safe: blocks duplicate in-flight
     * requests and releases any sentinel that resolves after the tab hides.
     */
    function updateWakeLock() {
      try {
        if (
          typeof navigator === "undefined" ||
          !navigator.wakeLock ||
          typeof navigator.wakeLock.request !== "function"
        ) {
          return;
        }
        if (document.visibilityState === "visible") {
          if (wakeLock || wakeLockPending) {
            return;
          }
          wakeLockPending = true;
          var req = navigator.wakeLock.request("screen");
          if (!req || typeof req.then !== "function") {
            wakeLockPending = false;
            return;
          }
          req
            .then(function (sentinel) {
              wakeLockPending = false;
              // Tab may have hidden while request() was pending; release immediately.
              if (document.visibilityState !== "visible") {
                releaseWakeLockSentinel(sentinel);
                return;
              }
              wakeLock = sentinel;
              if (sentinel && typeof sentinel.addEventListener === "function") {
                sentinel.addEventListener("release", function () {
                  if (wakeLock === sentinel) {
                    wakeLock = null;
                  }
                });
              }
            })
            .catch(function () {
              wakeLockPending = false;
            });
        } else if (wakeLock) {
          var activeLock = wakeLock;
          wakeLock = null;
          releaseWakeLockSentinel(activeLock);
        }
      } catch (_err) {
        wakeLockPending = false;
        // Wake lock is a nicety, never a startup dependency.
      }
    }

    // Poll briefly for window.term, which the ttyd client publishes after
    // constructing xterm. Five seconds is ample on a phone-class network
    // because the bundle is already parsed before this head script loads.
    var pollAttempts = 0;
    var pollTimer = setInterval(function () {
      pollAttempts += 1;
      if (window.term) {
        clearInterval(pollTimer);
        applyFontSize();
        constrainTerminalHost();
        // One delayed re-apply covers first-layout races where the fit
        // ran before the container got its final phone viewport size.
        setTimeout(function () {
          applyFontSize();
          constrainTerminalHost();
        }, 300);
      } else if (pollAttempts >= 100) {
        clearInterval(pollTimer);
      }
    }, 50);

    // Re-apply on rotation and virtual-keyboard viewport changes.
    var resizeTimer = null;
    function scheduleReapply() {
      if (resizeTimer !== null) {
        clearTimeout(resizeTimer);
      }
      resizeTimer = setTimeout(function () {
        resizeTimer = null;
        applyFontSize();
        constrainTerminalHost();
      }, 150);
    }
    window.addEventListener("resize", scheduleReapply);
    window.addEventListener("orientationchange", scheduleReapply);
    if (window.visualViewport && window.visualViewport.addEventListener) {
      window.visualViewport.addEventListener("resize", scheduleReapply);
    }

    document.addEventListener("visibilitychange", updateWakeLock);
    updateWakeLock();

    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", buildToolbar);
    } else {
      buildToolbar();
    }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      TTYD_CMD_INPUT: TTYD_CMD_INPUT,
      PHONE_MAX_SHORT_SIDE: PHONE_MAX_SHORT_SIDE,
      PORTRAIT_FONT_SIZE: PORTRAIT_FONT_SIZE,
      LANDSCAPE_FONT_SIZE: LANDSCAPE_FONT_SIZE,
      FONT_SIZE_STORAGE_KEY: FONT_SIZE_STORAGE_KEY,
      USER_FONT_MIN: USER_FONT_MIN,
      USER_FONT_MAX: USER_FONT_MAX,
      TOOLBAR_HEIGHT_PX: TOOLBAR_HEIGHT_PX,
      KEY_SEQUENCES: KEY_SEQUENCES,
      fontSizeForViewport: fontSizeForViewport,
      readUserFontOverride: readUserFontOverride,
      buildInputFrame: buildInputFrame,
    };
  } else {
    installMobileLayer();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
