// Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
/**
 * Sessions sidebar for the Cognitive Lead web shell.
 *
 * Injected beside web-shell-osc52.js and web-shell-mobile.js inside <head>.
 * Renders a mouse-clickable tmux session list (collapsible 260px desktop rail /
 * <=859px mobile slide-over drawer), a validated new-session form, and a paste
 * button, using DESIGN.md Graphite Desk tokens only.
 *
 * Session data arrives as a serialized OSC 2 (or OSC 0) window title produced
 * by `web-shell.sh --tmux-sessions-title`:
 *   __CLWS_SESSIONS_V1__:<base64 JSON>
 *
 * Security invariants:
 * - Rendering uses textContent and createElement only; innerHTML is banned so a
 *   hostile session name or command can never become markup.
 * - The title payload is size-capped (32 KiB) and every session name is
 *   re-validated before it reaches the DOM or a URL.
 * - WebSocket proxy preserves exact constructor arity and static readyState
 *   constants (CONNECTING, OPEN, CLOSING, CLOSED) so ttyd and mobile.js stay intact.
 * - Never include a literal closing script tag in this file because it is
 *   embedded verbatim inside an inline script block.
 */
(function (root) {
  "use strict";

  /** Sentinel prefix that marks a title as a sessions payload. */
  var SENTINEL_PREFIX = "__CLWS_SESSIONS_V1__:";
  /** Hard cap on a title we are willing to parse (32 KiB). */
  var MAX_TITLE_BYTES = 32 * 1024;
  /** Session names: same contract as the launcher (max 48 chars). */
  var SESSION_NAME_RE = /^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$/;
  /** Maximum number of sessions rendered from one payload. */
  var MAX_SESSIONS = 32;
  /** Terminal command sanitizer: shell-safe characters only, max 24. */
  var CMD_RE = /[^A-Za-z0-9._+-]/g;
  /** localStorage key persisting desktop collapse preference. */
  var STORAGE_KEY = "web-shell-sidebar-collapsed";

  /**
   * Decode Base64 into a UTF-8 string.
   *
   * @param {string} encoded Canonical Base64.
   * @returns {string} Decoded text.
   */
  function _base64DecodeUtf8(encoded) {
    var bytes;
    if (typeof Buffer !== "undefined" && typeof Buffer.from === "function") {
      bytes = new Uint8Array(Buffer.from(encoded, "base64"));
    } else {
      var bin = atob(encoded);
      bytes = new Uint8Array(bin.length);
      for (var i = 0; i < bin.length; i++) {
        bytes[i] = bin.charCodeAt(i);
      }
    }
    if (typeof TextDecoder === "function") {
      return new TextDecoder("utf-8", { fatal: false }).decode(bytes);
    }
    var out = "";
    for (var j = 0; j < bytes.length; j++) {
      out += String.fromCharCode(bytes[j]);
    }
    return out;
  }

  /**
   * Parse a serialized sessions title into a validated model.
   *
   * @param {string} title Raw OSC 0/2 title.
   * @returns {{active: string, sessions: Array<{n: string, w: number, t: number, c: string}>} | null}
   *   Validated model, or null for a non-sentinel, malformed, oversize, or unsafe payload.
   */
  function parseSessionTitle(title) {
    if (typeof title !== "string" || !title.length || title.length > MAX_TITLE_BYTES) {
      return null;
    }
    // Only sentinel-prefixed titles are ours; normal shell titles stay untouched.
    if (title.indexOf(SENTINEL_PREFIX) !== 0) {
      return null;
    }
    var encoded = title.slice(SENTINEL_PREFIX.length);
    // Strict Base64 shape before touching a decoder.
    if (encoded.length % 4 !== 0 || !/^[A-Za-z0-9+/]+={0,2}$/.test(encoded)) {
      return null;
    }
    var data;
    try {
      data = JSON.parse(_base64DecodeUtf8(encoded));
    } catch (_err) {
      return null;
    }
    if (!data || typeof data !== "object") {
      return null;
    }
    if (typeof data.a !== "string" || !SESSION_NAME_RE.test(data.a)) {
      return null;
    }
    if (!Array.isArray(data.s)) {
      return null;
    }
    var sessions = [];
    for (var i = 0; i < data.s.length && sessions.length < MAX_SESSIONS; i++) {
      var item = data.s[i];
      if (!item || typeof item !== "object") {
        continue;
      }
      // Re-validate every name: the payload crossed a terminal and is untrusted.
      if (typeof item.n !== "string" || !SESSION_NAME_RE.test(item.n)) {
        continue;
      }
      var windows =
        typeof item.w === "number" && item.w >= 0 && item.w < 10000 ? Math.floor(item.w) : 0;
      var cmd =
        typeof item.c === "string" ? item.c.replace(CMD_RE, "").slice(0, 24) : "";
      sessions.push({ n: item.n, w: windows, t: item.t ? 1 : 0, c: cmd });
    }
    if (!sessions.length) {
      return null;
    }
    return { active: data.a, sessions: sessions };
  }

  /**
   * Stateful OSC 0/2 title parser over raw terminal output bytes.
   *
   * Recognizes `ESC ] (0|2) ; <title> (BEL | ESC \\)` across arbitrary chunk
   * boundaries and invokes `onSessions` only for valid sessions payloads.
   *
   * @param {(model: object) => void} onSessions Callback for a parsed payload.
   * @returns {{ feed: (chunk: Uint8Array) => void, reset: () => void }}
   */
  function createOsc2SessionParser(onSessions) {
    var callback = typeof onSessions === "function" ? onSessions : function () {};
    var STATE_IDLE = 0;
    var STATE_ESC = 1;
    var STATE_OSC = 2;
    var STATE_OSC_CODE = 3;
    var STATE_TITLE = 4;
    var STATE_TITLE_ESC = 5;
    var state = STATE_IDLE;
    var chars = [];
    var total = 0;

    function reset() {
      state = STATE_IDLE;
      chars = [];
      total = 0;
    }

    function finish() {
      var title = chars.join("");
      reset();
      var parsed = parseSessionTitle(title);
      if (parsed) {
        callback(parsed);
      }
    }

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
            state = STATE_OSC;
          } else if (b !== 0x1b) {
            state = STATE_IDLE;
          }
          continue;
        }
        if (state === STATE_OSC) {
          // Accept both OSC 0 (0x30) and OSC 2 (0x32) window title codes.
          if (b === 0x30 || b === 0x32) {
            state = STATE_OSC_CODE;
          } else if (b === 0x1b) {
            state = STATE_ESC;
          } else {
            state = STATE_IDLE;
          }
          continue;
        }
        if (state === STATE_OSC_CODE) {
          if (b === 0x3b) {
            state = STATE_TITLE;
            chars = [];
            total = 0;
          } else if (b === 0x1b) {
            state = STATE_ESC;
          } else {
            state = STATE_IDLE;
          }
          continue;
        }
        if (state === STATE_TITLE) {
          if (b === 0x07) {
            finish();
          } else if (b === 0x1b) {
            state = STATE_TITLE_ESC;
          } else if (total >= MAX_TITLE_BYTES) {
            // Memory bound: drop an oversize title immediately.
            reset();
          } else {
            chars.push(String.fromCharCode(b));
            total += 1;
          }
          continue;
        }
        if (state === STATE_TITLE_ESC) {
          if (b === 0x5c) {
            finish();
          } else if (b === 0x1b) {
            reset();
            state = STATE_ESC;
          } else {
            reset();
          }
        }
      }
    }

    return { feed: feed, reset: reset };
  }

  /**
   * Validate a user-typed session name.
   *
   * @param {string} name Candidate name.
   * @returns {boolean} True when it matches the launcher contract.
   */
  function validateNewSessionName(name) {
    return typeof name === "string" && SESSION_NAME_RE.test(name);
  }

  /**
   * Build the URL that opens a session through ttyd's url-arg switch.
   *
   * @param {string} name Validated session name.
   * @returns {string} Relative URL such as `/?arg=work`.
   */
  function buildSessionUrl(name) {
    return "/?arg=" + encodeURIComponent(String(name));
  }

  /** Graphite Desk tokens mirrored verbatim from DESIGN.md. */
  var TOKENS = {
    bg: "#0B0E14",
    surface: "#141A23",
    raised: "#1B2430",
    border: "#263141",
    text: "#E6EBF2",
    muted: "#8C99AB",
    accent: "#5EEAD4",
    accentInk: "#04211D",
    success: "#34D399",
    warning: "#FBBF24",
    danger: "#F87171",
  };

  /** Static stylesheet: layout, desktop collapse, top-right open trigger, mobile drawer, reduced motion. */
  var SIDEBAR_CSS = [
    "#web-shell-sidebar{position:fixed;top:0;left:0;bottom:0;width:260px;box-sizing:border-box;",
    "display:flex;flex-direction:column;gap:10px;padding:12px;",
    "padding-bottom:calc(12px + env(safe-area-inset-bottom,0px));overflow-y:auto;",
    "background:" + TOKENS.surface + ";color:" + TOKENS.text + ";",
    "border-right:1px solid " + TOKENS.border + ";font:13px/1.4 system-ui,-apple-system,sans-serif;",
    "z-index:2147483647;transition:transform 160ms ease,visibility 160ms ease}",
    "body.clws-collapsed #web-shell-sidebar{transform:translateX(-100%);visibility:hidden;pointer-events:none}",
    "#web-shell-sidebar-open{position:fixed;top:8px;right:12px;z-index:2147483645;",
    "display:none;align-items:center;justify-content:center;min-width:32px;min-height:32px;",
    "padding:6px 10px;border-radius:6px;background:" + TOKENS.raised + ";color:" + TOKENS.text + ";",
    "border:1px solid " + TOKENS.border + ";font:600 12px/1 system-ui,-apple-system,sans-serif;cursor:pointer}",
    "#web-shell-sidebar-open:hover{border-color:" + TOKENS.accent + "}",
    "#web-shell-sidebar-open:focus-visible{outline:2px solid " + TOKENS.accent + ";outline-offset:2px}",
    "body.clws-collapsed #web-shell-sidebar-open,body.clws-drawer #web-shell-sidebar-open{display:inline-flex}",
    "body.clws-drawer #web-shell-sidebar-open{min-width:44px;min-height:44px}",
    "#web-shell-sidebar .clws-head{display:flex;align-items:center;justify-content:space-between;gap:8px}",
    "#web-shell-sidebar .clws-title{font-weight:600;font-size:14px;color:" + TOKENS.text + "}",
    "#web-shell-sidebar button{background:" + TOKENS.raised + ";color:" + TOKENS.text + ";",
    "border:1px solid " + TOKENS.border + ";border-radius:6px;padding:8px 10px;min-height:32px;",
    "font:inherit;cursor:pointer}",
    "#web-shell-sidebar button:hover{border-color:" + TOKENS.accent + "}",
    "#web-shell-sidebar button:focus-visible,#web-shell-sidebar a:focus-visible{",
    "outline:2px solid " + TOKENS.accent + ";outline-offset:2px}",
    "#web-shell-new-session-submit{background:" + TOKENS.accent + ";color:" + TOKENS.accentInk + ";",
    "border-color:" + TOKENS.accent + ";font-weight:600}",
    "#web-shell-sidebar-status{min-height:18px;color:" + TOKENS.muted + ";font-size:12px}",
    "#web-shell-sidebar-status.clws-error{color:" + TOKENS.danger + ";",
    "background:rgba(248,113,113,0.1);border:1px solid " + TOKENS.danger + ";border-radius:6px;padding:6px 8px}",
    "#web-shell-sidebar-list{display:flex;flex-direction:column;gap:6px}",
    "#web-shell-sidebar-list a{display:flex;flex-direction:column;justify-content:center;gap:2px;",
    "box-sizing:border-box;min-height:40px;padding:6px 8px;border-radius:6px;text-decoration:none;",
    "color:" + TOKENS.text + ";background:" + TOKENS.bg + ";",
    "border-left:2px solid transparent}",
    "#web-shell-sidebar-list a:hover{background:" + TOKENS.raised + "}",
    "#web-shell-sidebar-list a[aria-current=page]{background:" + TOKENS.raised + ";border-left:2px solid " + TOKENS.accent + "}",
    "#web-shell-sidebar-list .clws-meta{color:" + TOKENS.muted + ";font-size:11px}",
    "#web-shell-sidebar form{display:flex;gap:6px}",
    "#web-shell-sidebar input{flex:1;min-width:0;background:" + TOKENS.bg + ";color:" + TOKENS.text + ";",
    "border:1px solid " + TOKENS.border + ";border-radius:6px;padding:8px;font:inherit}",
    "#web-shell-sidebar input[aria-invalid=true]{border-color:" + TOKENS.danger + "}",
    "#web-shell-sidebar-backdrop{position:fixed;inset:0;background:rgba(4,7,12,0.72);",
    "z-index:2147483646;display:none}",
    "body.clws-drawer #web-shell-sidebar{width:min(85vw,300px);transform:translateX(-100%);visibility:hidden;pointer-events:none}",
    "body.clws-drawer #web-shell-sidebar.clws-open{transform:translateX(0);visibility:visible;pointer-events:auto}",
    "body.clws-drawer #web-shell-sidebar-backdrop.clws-open{display:block}",
    "body.clws-drawer #web-shell-sidebar-list a,body.clws-drawer #web-shell-sidebar button{min-height:44px}",
    "@media (max-width:520px){#web-shell-sidebar input{font-size:16px}}",
    "@media (prefers-reduced-motion:reduce){#web-shell-sidebar{transition:none}}",
  ].join("");

  /**
   * Safe localStorage read wrapper (handles disabled/private storage without throwing).
   *
   * @param {Storage | null} storage
   * @param {string} key
   * @returns {string | null}
   */
  function safeGetStorage(storage, key) {
    if (!storage || typeof storage.getItem !== "function") {
      return null;
    }
    try {
      return storage.getItem(key);
    } catch (_err) {
      return null;
    }
  }

  /**
   * Safe localStorage write wrapper.
   *
   * @param {Storage | null} storage
   * @param {string} key
   * @param {string} value
   */
  function safeSetStorage(storage, key, value) {
    if (!storage || typeof storage.setItem !== "function") {
      return;
    }
    try {
      storage.setItem(key, value);
    } catch (_err) {
      // Storage quota or private mode failures must never break the terminal.
    }
  }

  /**
   * Install the sidebar layer into a browser-like environment.
   *
   * Safe to invoke from <head> while document.readyState === "loading" and
   * document.body === null: wraps WebSocket immediately so frame #1 is never
   * missed, and defers DOM mounting + layout sizing until document.body exists.
   *
   * @param {object} [env] Optional dependency injection for tests (document, window, navigator, localStorage).
   * @returns {object | null} Controller with render/ingest/toggle helpers, or null when no document exists.
   */
  function installSidebarLayer(env) {
    var scope = env || {};
    var doc = scope.document || (typeof document !== "undefined" ? document : null);
    var win = scope.window || (typeof window !== "undefined" ? window : null);
    if (!doc || !doc.createElement) {
      return null;
    }
    // Idempotency guard in browser runs (skip when explicit test env injects a fresh sandbox).
    if (!env && win && win.__webShellSidebarInstalled) {
      return win.__webShellSidebarController || null;
    }
    if (!env && win) {
      win.__webShellSidebarInstalled = true;
    }

    var nav = scope.navigator || (typeof navigator !== "undefined" ? navigator : null);
    var storage =
      scope.localStorage ||
      (typeof localStorage !== "undefined" ? localStorage : null);

    var lastModel = null;
    var connected = false;
    var failed = false;
    var mounted = false;
    var isDrawer = false;
    var desktopCollapsed = safeGetStorage(storage, STORAGE_KEY) === "1";

    var rootEl = null;
    var listEl = null;
    var statusEl = null;
    var inputEl = null;
    var backdropEl = null;

    function detectDrawerMode() {
      if (win && typeof win.matchMedia === "function") {
        try {
          var mq = win.matchMedia("(max-width: 859px)");
          return !!(mq && mq.matches);
        } catch (_err) {
          return false;
        }
      }
      return false;
    }

    /**
     * Synchronize body classes, aria-hidden, and #terminal-container width/margin
     * with the current drawer/collapsed state, then refit xterm if mounted.
     *
     * @param {boolean} [refocus] Focus window.term after layout update.
     */
    function applyLayout(refocus) {
      if (!mounted || !doc.body) {
        return;
      }
      isDrawer = detectDrawerMode();
      if (doc.body.classList) {
        if (isDrawer) {
          doc.body.classList.add("clws-drawer");
          doc.body.classList.remove("clws-collapsed");
        } else {
          doc.body.classList.remove("clws-drawer");
          if (desktopCollapsed) {
            doc.body.classList.add("clws-collapsed");
          } else {
            doc.body.classList.remove("clws-collapsed");
          }
        }
      }
      if (rootEl) {
        var hidden = isDrawer
          ? !(rootEl.classList && rootEl.classList.contains("clws-open"))
          : desktopCollapsed;
        rootEl.setAttribute("aria-hidden", hidden ? "true" : "false");
      }
      var container = doc.getElementById("terminal-container");
      if (container && container.style) {
        var shiftDesktop = !isDrawer && !desktopCollapsed;
        container.style.marginLeft = shiftDesktop ? "260px" : "0px";
        container.style.width = shiftDesktop ? "calc(100% - 260px)" : "100%";
      }
      if (win && win.term && typeof win.term.fit === "function") {
        win.term.fit();
      }
      if (refocus && win && win.term && typeof win.term.focus === "function") {
        win.term.focus();
      }
    }

    /**
     * Reflect the current connection/session state in the UI.
     *
     * States: Loading, Error/Disconnected, Empty/Single hint, Success rows.
     */
    function render() {
      if (!mounted || !listEl || !statusEl) {
        return;
      }
      while (listEl.firstChild) {
        listEl.removeChild(listEl.firstChild);
      }
      if (statusEl.classList) {
        if (failed) {
          statusEl.classList.add("clws-error");
        } else {
          statusEl.classList.remove("clws-error");
        }
      }
      if (failed) {
        statusEl.textContent = "Disconnected";
        var reconnect = doc.createElement("button");
        reconnect.id = "web-shell-sidebar-reconnect";
        reconnect.type = "button";
        reconnect.textContent = "Reconnect";
        reconnect.addEventListener("click", function () {
          if (win && win.location && typeof win.location.reload === "function") {
            win.location.reload();
          }
        });
        listEl.appendChild(reconnect);
        return;
      }
      if (!connected || !lastModel) {
        statusEl.textContent = "Connecting to tmux...";
        return;
      }
      var sessions = lastModel.sessions;
      if (sessions.length <= 1) {
        statusEl.textContent = sessions.length ? "Only one session" : "No sessions yet";
      } else {
        statusEl.textContent = sessions.length + " sessions";
      }
      for (var i = 0; i < sessions.length; i++) {
        var item = sessions[i];
        var row = doc.createElement("a");
        row.href = buildSessionUrl(item.n);
        row.setAttribute("data-session", item.n);
        if (item.n === lastModel.active) {
          row.setAttribute("aria-current", "page");
        }
        var name = doc.createElement("span");
        name.className = "clws-name";
        // textContent only: a hostile name can never become markup.
        name.textContent = item.n;
        var meta = doc.createElement("span");
        meta.className = "clws-meta";
        meta.textContent =
          item.w + (item.w === 1 ? " window" : " windows") + (item.c ? " | " + item.c : "");
        row.appendChild(name);
        row.appendChild(meta);
        listEl.appendChild(row);
      }
    }

    /**
     * Apply a validated sessions payload and keep the document title clean.
     *
     * @param {{active: string, sessions: Array<object>}} model Parsed payload.
     */
    function applySessions(model) {
      lastModel = model;
      connected = true;
      failed = false;
      doc.title = model.active + " \u2014 Web Shell";
      render();
    }

    /**
     * Feed raw terminal bytes through the OSC 0/2 parser.
     *
     * @param {Uint8Array} chunk Raw output bytes.
     */
    function ingest(chunk) {
      oscParser.feed(chunk);
    }

    var oscParser = createOsc2SessionParser(applySessions);

    /**
     * Open the mobile drawer.
     */
    function openDrawer() {
      if (!mounted || !rootEl || !backdropEl) {
        return;
      }
      rootEl.classList.add("clws-open");
      backdropEl.classList.add("clws-open");
      rootEl.setAttribute("aria-hidden", "false");
    }

    /**
     * Close the mobile drawer.
     */
    function closeDrawer() {
      if (!mounted || !rootEl || !backdropEl) {
        return;
      }
      rootEl.classList.remove("clws-open");
      backdropEl.classList.remove("clws-open");
      if (isDrawer) {
        rootEl.setAttribute("aria-hidden", "true");
      }
    }

    /**
     * Collapse or expand the desktop rail and refit the terminal.
     *
     * @param {boolean} [force] Desired state; toggles when omitted.
     */
    function toggleCollapse(force) {
      desktopCollapsed = typeof force === "boolean" ? force : !desktopCollapsed;
      safeSetStorage(storage, STORAGE_KEY, desktopCollapsed ? "1" : "0");
      applyLayout(true);
    }

    // Wrap window.WebSocket IMMEDIATELY (even during <head>) so frame #1 is captured,
    // preserving exact constructor arity and static readyState constants for ttyd + mobile.js.
    if (win && typeof win.WebSocket === "function") {
      var NativeSidebarWS = win.WebSocket;
      var SidebarWSProxy = function () {
        var args = Array.prototype.slice.call(arguments);
        var ws =
          args.length === 0
            ? new NativeSidebarWS()
            : args.length === 1
              ? new NativeSidebarWS(args[0])
              : new NativeSidebarWS(args[0], args[1]);
        var blobChain = Promise.resolve();
        ws.addEventListener("open", function () {
          failed = false;
          render();
        });
        ws.addEventListener("close", function () {
          connected = false;
          failed = true;
          render();
        });
        ws.addEventListener("error", function () {
          failed = true;
          render();
        });
        ws.addEventListener("message", function (event) {
          var data = event && event.data;
          if (data instanceof Uint8Array) {
            if (data.length > 1 && data[0] === 0x30) {
              ingest(data.subarray(1));
            }
          } else if (data instanceof ArrayBuffer) {
            var view = new Uint8Array(data);
            if (view.length > 1 && view[0] === 0x30) {
              ingest(view.subarray(1));
            }
          } else if (typeof Blob !== "undefined" && data instanceof Blob && typeof data.arrayBuffer === "function") {
            blobChain = blobChain
              .then(function () {
                return data.arrayBuffer();
              })
              .then(function (ab) {
                var v = new Uint8Array(ab);
                if (v.length > 1 && v[0] === 0x30) {
                  ingest(v.subarray(1));
                }
              })
              .catch(function () {});
          }
        });
        return ws;
      };
      SidebarWSProxy.prototype = NativeSidebarWS.prototype;
      SidebarWSProxy.CONNECTING = NativeSidebarWS.CONNECTING;
      SidebarWSProxy.OPEN = NativeSidebarWS.OPEN;
      SidebarWSProxy.CLOSING = NativeSidebarWS.CLOSING;
      SidebarWSProxy.CLOSED = NativeSidebarWS.CLOSED;
      win.WebSocket = SidebarWSProxy;
    }

    /**
     * Build and mount the sidebar DOM strictly inside document.body once available.
     */
    function mountDom() {
      if (mounted || !doc.body) {
        return;
      }
      mounted = true;

      if (!doc.getElementById("web-shell-sidebar-style")) {
        var style = doc.createElement("style");
        style.id = "web-shell-sidebar-style";
        style.textContent = SIDEBAR_CSS;
        (doc.head || doc.body).appendChild(style);
      }

      rootEl = doc.createElement("aside");
      rootEl.id = "web-shell-sidebar";
      rootEl.setAttribute("aria-label", "tmux sessions");

      var head = doc.createElement("div");
      head.className = "clws-head";
      var title = doc.createElement("span");
      title.className = "clws-title";
      title.textContent = "Sessions";
      var collapseBtn = doc.createElement("button");
      collapseBtn.id = "web-shell-sidebar-collapse";
      collapseBtn.type = "button";
      collapseBtn.textContent = "Collapse";
      head.appendChild(title);
      head.appendChild(collapseBtn);

      var openBtn = doc.createElement("button");
      openBtn.id = "web-shell-sidebar-open";
      openBtn.type = "button";
      openBtn.textContent = "Sessions";
      openBtn.setAttribute("aria-controls", "web-shell-sidebar");

      statusEl = doc.createElement("div");
      statusEl.id = "web-shell-sidebar-status";
      statusEl.setAttribute("role", "status");
      statusEl.setAttribute("aria-live", "polite");

      listEl = doc.createElement("nav");
      listEl.id = "web-shell-sidebar-list";
      listEl.setAttribute("aria-label", "session list");

      var form = doc.createElement("form");
      form.id = "web-shell-new-session-form";
      inputEl = doc.createElement("input");
      inputEl.id = "web-shell-new-session";
      inputEl.setAttribute("placeholder", "new session");
      inputEl.setAttribute("aria-label", "new session name");
      var submit = doc.createElement("button");
      submit.id = "web-shell-new-session-submit";
      submit.type = "submit";
      submit.textContent = "+ New session";
      form.appendChild(inputEl);
      form.appendChild(submit);

      var pasteBtn = doc.createElement("button");
      pasteBtn.id = "web-shell-sidebar-paste";
      pasteBtn.type = "button";
      pasteBtn.textContent = "Paste";

      backdropEl = doc.createElement("div");
      backdropEl.id = "web-shell-sidebar-backdrop";

      rootEl.appendChild(head);
      rootEl.appendChild(statusEl);
      rootEl.appendChild(listEl);
      rootEl.appendChild(form);
      rootEl.appendChild(pasteBtn);
      doc.body.appendChild(openBtn);
      doc.body.appendChild(rootEl);
      doc.body.appendChild(backdropEl);

      collapseBtn.addEventListener("click", function () {
        if (isDrawer) {
          closeDrawer();
        } else {
          toggleCollapse();
        }
      });
      openBtn.addEventListener("click", function () {
        if (isDrawer) {
          openDrawer();
        } else {
          toggleCollapse(false);
        }
      });
      backdropEl.addEventListener("click", closeDrawer);
      doc.addEventListener("keydown", function (ev) {
        if (ev && ev.key === "Escape") {
          closeDrawer();
        }
      });
      if (win && typeof win.addEventListener === "function") {
        win.addEventListener("resize", function () {
          applyLayout(false);
        });
      }

      form.addEventListener("submit", function (ev) {
        if (ev && ev.preventDefault) {
          ev.preventDefault();
        }
        var name = inputEl.value;
        if (!validateNewSessionName(name)) {
          inputEl.setAttribute("aria-invalid", "true");
          statusEl.textContent = "Invalid session name (letters, digits, _ or -, max 48)";
          return;
        }
        inputEl.setAttribute("aria-invalid", "false");
        if (win && win.location && typeof win.location.assign === "function") {
          win.location.assign(buildSessionUrl(name));
        }
      });

      pasteBtn.addEventListener("click", function () {
        if (nav && nav.clipboard && typeof nav.clipboard.readText === "function") {
          nav.clipboard.readText().then(
            function (text) {
              if (text && win && win.term && typeof win.term.paste === "function") {
                win.term.paste(text);
                if (typeof win.term.focus === "function") {
                  win.term.focus();
                }
              }
            },
            function () {
              statusEl.textContent = "Clipboard access denied";
            }
          );
        }
      });

      applyLayout(false);
      render();
    }

    // Mount immediately when body already exists (DOM ready / tests), else on DOMContentLoaded.
    if (doc.body && doc.readyState !== "loading") {
      mountDom();
    } else if (typeof doc.addEventListener === "function") {
      doc.addEventListener("DOMContentLoaded", mountDom);
    }

    // Poll briefly for window.term so we attach OSC 0/2 handlers and re-apply
    // #terminal-container offset + term.fit() as soon as ttyd mounts xterm.
    var oscAttached = false;
    var layoutAppliedForTerm = false;
    var oscPolls = 0;
    function attachOscHandler() {
      if (win && win.term) {
        if (!layoutAppliedForTerm) {
          layoutAppliedForTerm = true;
          mountDom();
          applyLayout(false);
        }
        if (
          !oscAttached &&
          win.term.parser &&
          typeof win.term.parser.registerOscHandler === "function"
        ) {
          oscAttached = true;
          var oscHandler = function (title) {
            var parsed = parseSessionTitle(title);
            if (!parsed) {
              return false;
            }
            applySessions(parsed);
            return true;
          };
          win.term.parser.registerOscHandler(2, oscHandler);
          win.term.parser.registerOscHandler(0, oscHandler);
        }
        if (oscAttached) {
          return;
        }
      }
      if (oscPolls++ < 50 && typeof setTimeout === "function") {
        setTimeout(attachOscHandler, 100);
      }
    }
    attachOscHandler();

    var controller = {
      get root() {
        return rootEl;
      },
      get list() {
        return listEl;
      },
      get status() {
        return statusEl;
      },
      get input() {
        return inputEl;
      },
      get isDrawer() {
        return isDrawer;
      },
      applySessions: applySessions,
      ingest: ingest,
      render: render,
      applyLayout: applyLayout,
      toggleCollapse: toggleCollapse,
      openDrawer: openDrawer,
      closeDrawer: closeDrawer,
      setConnected: function (value) {
        connected = !!value;
        render();
      },
      setFailed: function (value) {
        failed = !!value;
        render();
      },
      attachOscHandler: attachOscHandler,
    };
    if (!env && win) {
      win.__webShellSidebarController = controller;
    }
    return controller;
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      SENTINEL_PREFIX: SENTINEL_PREFIX,
      MAX_TITLE_BYTES: MAX_TITLE_BYTES,
      SESSION_NAME_RE: SESSION_NAME_RE,
      parseSessionTitle: parseSessionTitle,
      createOsc2SessionParser: createOsc2SessionParser,
      validateNewSessionName: validateNewSessionName,
      buildSessionUrl: buildSessionUrl,
      installSidebarLayer: installSidebarLayer,
    };
  } else {
    installSidebarLayer();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
