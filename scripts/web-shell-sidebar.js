// Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
/**
 * In-place Ctrl+b s tmux tree sidebar for the Cognitive Lead web shell.
 *
 * Injected beside web-shell-osc52.js and web-shell-mobile.js inside <head>.
 * Renders an expandable sessions -> windows -> panes hierarchy backed by the
 * stdlib loopback proxy (`scripts/web-shell-proxy.py`, `/api/tmux/*`) so
 * switching sessions, windows, or panes and creating new sessions/windows all
 * happen in-place with zero page reloads and zero WebSocket disconnects.
 *
 * Security invariants:
 * - Rendering uses textContent and createElement only; markup string assignment
 *   is banned so hostile session, window, or command names stay plain text.
 * - Tree payloads are size-capped (128 KiB) and every identifier is strictly
 *   re-validated before entering the DOM or any request body.
 * - WebSocket proxy preserves exact 0/1/2-arg constructor arity and static
 *   readyState constants (CONNECTING, OPEN, CLOSING, CLOSED).
 * - Never include a literal closing script tag in this file because it is
 *   embedded verbatim inside an inline script block.
 */
(function (root) {
  "use strict";

  /** Session names: same contract as the launcher (max 48 chars). */
  var SESSION_NAME_RE = /^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$/;
  /** Tmux window IDs (`@<digits>`). */
  var WINDOW_ID_RE = /^@[0-9]{1,8}$/;
  /** Tmux pane IDs (`%<digits>`). */
  var PANE_ID_RE = /^%[0-9]{1,8}$/;
  /** Tmux window names (optional on create, max 32 chars). */
  var WINDOW_NAME_RE = /^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$/;
  /** Browser tab client identifier attached to `/ws` and `/api/tmux/*`. */
  var CLIENT_ID_RE = /^cl_[0-9a-f]{16,32}$/;
  /** Terminal command sanitizer: shell-safe characters only, max 24. */
  var CMD_RE = /[^A-Za-z0-9._+-]/g;
  /** Hard caps on normalized tree payloads. */
  var MAX_TREE_BYTES = 128 * 1024;
  var MAX_SESSIONS = 32;
  var MAX_WINDOWS = 64;
  var MAX_PANES = 32;
  /** localStorage key persisting desktop collapse preference. */
  var STORAGE_KEY = "web-shell-sidebar-collapsed";
  /** Visibility-aware tree refresh interval in milliseconds. */
  var POLL_INTERVAL_MS = 2500;

  /**
   * Generate a random per-tab client tag (`cl_<16 hex>`).
   *
   * @param {object | null} win Browser window (uses crypto.getRandomValues when available).
   * @returns {string} Validated client tag matching CLIENT_ID_RE.
   */
  function generateClientId(win) {
    var hex = "";
    var cryptoObj = win && win.crypto;
    if (cryptoObj && typeof cryptoObj.getRandomValues === "function") {
      var bytes = new Uint8Array(8);
      cryptoObj.getRandomValues(bytes);
      for (var i = 0; i < bytes.length; i++) {
        hex += ("0" + bytes[i].toString(16)).slice(-2);
      }
    } else {
      for (var j = 0; j < 16; j++) {
        hex += Math.floor(Math.random() * 16).toString(16);
      }
    }
    return "cl_" + hex;
  }

  /**
   * Validate a user-typed tmux session name.
   *
   * @param {string} name Candidate name.
   * @returns {boolean} True when it matches the launcher contract.
   */
  function validateNewSessionName(name) {
    return typeof name === "string" && SESSION_NAME_RE.test(name);
  }

  /**
   * Validate a tmux window name.
   *
   * @param {string} name Candidate window name.
   * @returns {boolean} True when it matches WINDOW_NAME_RE.
   */
  function validateWindowName(name) {
    return typeof name === "string" && WINDOW_NAME_RE.test(name);
  }

  /**
   * Attach `clws_client=<clientId>` to `/ws` URLs without clobbering other params.
   *
   * Non-`/ws` URLs and invalid client IDs are returned unchanged.
   *
   * @param {string} url Candidate WebSocket URL.
   * @param {string} clientId Validated client tag.
   * @returns {string} Rewritten URL or original input.
   */
  function appendClientIdToWsUrl(url, clientId) {
    if (typeof url !== "string" || typeof clientId !== "string" || !CLIENT_ID_RE.test(clientId)) {
      return url;
    }
    var hashIdx = url.indexOf("#");
    var hash = hashIdx >= 0 ? url.slice(hashIdx) : "";
    var base = hashIdx >= 0 ? url.slice(0, hashIdx) : url;
    var qIdx = base.indexOf("?");
    var pathPart = qIdx >= 0 ? base.slice(0, qIdx) : base;
    var queryPart = qIdx >= 0 ? base.slice(qIdx + 1) : "";

    // Match path ending cleanly with `/ws` (supports ws://host/ws and relative /ws).
    if (!/(^|\/)ws$/.test(pathPart)) {
      return url;
    }

    var params = [];
    if (queryPart) {
      var pairs = queryPart.split("&");
      for (var i = 0; i < pairs.length; i++) {
        var pair = pairs[i];
        if (!pair) {
          continue;
        }
        var eq = pair.indexOf("=");
        var key = eq >= 0 ? pair.slice(0, eq) : pair;
        if (key === "clws_client") {
          continue;
        }
        params.push(pair);
      }
    }
    params.push("clws_client=" + encodeURIComponent(clientId));
    return pathPart + "?" + params.join("&") + hash;
  }

  /**
   * Validate and normalize a `/api/tmux/tree` JSON response.
   *
   * Enforces size cap (128 KiB), identifier regexes, command sanitization, and
   * array bounds so untrusted or malformed payloads never break the sidebar.
   *
   * @param {object} raw Raw decoded JSON response.
   * @returns {{active_session: string, active_window: string, active_pane: string, sessions: Array<object>} | null}
   */
  function normalizeTreePayload(raw) {
    if (!raw || typeof raw !== "object" || !Array.isArray(raw.sessions)) {
      return null;
    }
    try {
      var serialized = JSON.stringify(raw);
      if (serialized.length > MAX_TREE_BYTES) {
        return null;
      }
    } catch (_err) {
      return null;
    }

    var activeSession =
      typeof raw.active_session === "string" && SESSION_NAME_RE.test(raw.active_session)
        ? raw.active_session
        : "";
    var activeWindow =
      typeof raw.active_window === "string" && WINDOW_ID_RE.test(raw.active_window)
        ? raw.active_window
        : "";
    var activePane =
      typeof raw.active_pane === "string" && PANE_ID_RE.test(raw.active_pane)
        ? raw.active_pane
        : "";

    var sessions = [];
    for (var i = 0; i < raw.sessions.length && sessions.length < MAX_SESSIONS; i++) {
      var s = raw.sessions[i];
      if (!s || typeof s !== "object" || typeof s.name !== "string" || !SESSION_NAME_RE.test(s.name)) {
        continue;
      }
      var windows = [];
      if (Array.isArray(s.windows)) {
        for (var j = 0; j < s.windows.length && windows.length < MAX_WINDOWS; j++) {
          var w = s.windows[j];
          if (!w || typeof w !== "object" || typeof w.id !== "string" || !WINDOW_ID_RE.test(w.id)) {
            continue;
          }
          var panes = [];
          if (Array.isArray(w.panes)) {
            for (var k = 0; k < w.panes.length && panes.length < MAX_PANES; k++) {
              var p = w.panes[k];
              if (!p || typeof p !== "object" || typeof p.id !== "string" || !PANE_ID_RE.test(p.id)) {
                continue;
              }
              var cleanCmd =
                typeof p.cmd === "string" ? p.cmd.replace(CMD_RE, "").slice(0, 24) : "";
              panes.push({
                id: p.id,
                index: typeof p.index === "number" && p.index >= 0 ? Math.floor(p.index) : k,
                cmd: cleanCmd,
                active: !!p.active,
                mode: !!p.mode,
              });
            }
          }
          windows.push({
            id: w.id,
            index: typeof w.index === "number" && w.index >= 0 ? Math.floor(w.index) : j,
            name: typeof w.name === "string" ? w.name.slice(0, 64) : "",
            active: !!w.active,
            panes: panes,
          });
        }
      }
      sessions.push({
        id: typeof s.id === "string" ? s.id.slice(0, 16) : "",
        name: s.name,
        attached: !!s.attached,
        windows: windows,
      });
    }

    return {
      active_session: activeSession,
      active_window: activeWindow,
      active_pane: activePane,
      sessions: sessions,
    };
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

  /** Static stylesheet: Graphite Desk rail, expandable tree rows, drawer, and reduced motion. */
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
    "border:1px solid " + TOKENS.border + ";border-radius:6px;padding:6px 8px;min-height:32px;",
    "font:inherit;cursor:pointer;text-align:left}",
    "#web-shell-sidebar button:hover{border-color:" + TOKENS.accent + "}",
    "#web-shell-sidebar button:focus-visible{outline:2px solid " + TOKENS.accent + ";outline-offset:2px}",
    "#web-shell-new-session-submit{background:" + TOKENS.accent + ";color:" + TOKENS.accentInk + ";",
    "border-color:" + TOKENS.accent + ";font-weight:600;text-align:center}",
    "#web-shell-sidebar-status{min-height:18px;color:" + TOKENS.muted + ";font-size:12px}",
    "#web-shell-sidebar-status.clws-error{color:" + TOKENS.danger + ";",
    "background:rgba(248,113,113,0.1);border:1px solid " + TOKENS.danger + ";border-radius:6px;padding:6px 8px}",
    "#web-shell-sidebar-list{display:flex;flex-direction:column;gap:6px}",
    "#web-shell-sidebar-list .clws-session-group{display:flex;flex-direction:column;gap:2px}",
    "#web-shell-sidebar-list .clws-session-header{display:flex;align-items:center;gap:4px;",
    "min-height:40px;padding:2px;border-radius:6px;background:" + TOKENS.bg + ";",
    "border-left:2px solid transparent}",
    "#web-shell-sidebar-list .clws-session-header[data-active=true]{background:" + TOKENS.raised + ";border-left:2px solid " + TOKENS.accent + "}",
    "#web-shell-sidebar-list .clws-chevron{min-width:28px;min-height:32px;padding:0;text-align:center;",
    "background:transparent;border-color:transparent;color:" + TOKENS.muted + "}",
    "#web-shell-sidebar-list .clws-session-btn{flex:1;min-width:0;display:flex;align-items:center;gap:6px;",
    "background:transparent;border-color:transparent;padding:4px 6px;min-height:36px}",
    "#web-shell-sidebar-list .clws-session-name{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}",
    "#web-shell-sidebar-list .clws-badge{color:" + TOKENS.muted + ";font:11px/1 ui-monospace,SFMono-Regular,Menlo,monospace;",
    "background:" + TOKENS.raised + ";border:1px solid " + TOKENS.border + ";border-radius:4px;padding:2px 4px}",
    "#web-shell-sidebar-list .clws-add-win{min-width:30px;min-height:32px;padding:0;text-align:center}",
    "#web-shell-sidebar-list .clws-windows{display:flex;flex-direction:column;gap:2px;padding-left:14px}",
    "#web-shell-sidebar-list .clws-window-btn,#web-shell-sidebar-list .clws-pane-btn{",
    "display:flex;align-items:center;justify-content:space-between;gap:6px;width:100%;box-sizing:border-box;",
    "min-height:32px;padding:4px 8px;border-radius:6px;background:" + TOKENS.bg + ";",
    "border:1px solid transparent;border-left:2px solid transparent;color:" + TOKENS.text + "}",
    "#web-shell-sidebar-list .clws-window-btn:hover,#web-shell-sidebar-list .clws-pane-btn:hover{background:" + TOKENS.raised + "}",
    "#web-shell-sidebar-list [aria-current=page]{background:" + TOKENS.raised + ";border-left:2px solid " + TOKENS.accent + "}",
    "#web-shell-sidebar-list .clws-pane-btn{padding-left:20px;font-size:12px;color:" + TOKENS.muted + "}",
    "#web-shell-sidebar-list .clws-pane-btn[aria-current=page]{color:" + TOKENS.text + "}",
    "#web-shell-sidebar-list .clws-meta{color:" + TOKENS.muted + ";font:11px/1 ui-monospace,SFMono-Regular,Menlo,monospace}",
    "#web-shell-sidebar-list .clws-mode{color:" + TOKENS.warning + ";background:rgba(251,191,36,0.1);",
    "border:1px solid " + TOKENS.warning + ";border-radius:4px;padding:1px 4px;font:11px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace}",
    "#web-shell-sidebar-list .clws-healthy{color:" + TOKENS.success + "}",
    "#web-shell-sidebar form{display:flex;gap:6px}",
    "#web-shell-sidebar input{flex:1;min-width:0;background:" + TOKENS.bg + ";color:" + TOKENS.text + ";",
    "border:1px solid " + TOKENS.border + ";border-radius:6px;padding:8px;font:inherit}",
    "#web-shell-sidebar input[aria-invalid=true]{border-color:" + TOKENS.danger + "}",
    "#web-shell-sidebar-backdrop{position:fixed;inset:0;background:rgba(4,7,12,0.72);",
    "z-index:2147483646;display:none}",
    "body.clws-drawer #web-shell-sidebar{width:min(85vw,300px);transform:translateX(-100%);visibility:hidden;pointer-events:none}",
    "body.clws-drawer #web-shell-sidebar.clws-open{transform:translateX(0);visibility:visible;pointer-events:auto}",
    "body.clws-drawer #web-shell-sidebar-backdrop.clws-open{display:block}",
    "body.clws-drawer #web-shell-sidebar-list .clws-session-header,body.clws-drawer #web-shell-sidebar-list button,body.clws-drawer #web-shell-sidebar button{min-height:44px}",
    "@media (max-width:520px){#web-shell-sidebar input{font-size:16px}}",
    "@media (prefers-reduced-motion:reduce){#web-shell-sidebar{transition:none}}",
  ].join("");

  /**
   * Safe localStorage read wrapper (handles disabled/private storage without throwing).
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
   * Install the in-place Ctrl+b s tree sidebar into a browser-like environment.
   *
   * Safe to invoke from <head> while document.readyState === "loading" and
   * document.body === null: wraps WebSocket immediately so `/ws` receives
   * `clws_client`, and defers DOM mounting until document.body exists.
   *
   * @param {object} [env] Optional dependency injection for Node VM tests.
   * @returns {object | null} Controller object or null when no document exists.
   */
  function installSidebarLayer(env) {
    var scope = env || {};
    var doc = scope.document || (typeof document !== "undefined" ? document : null);
    var win = scope.window || (typeof window !== "undefined" ? window : null);
    if (!doc || !doc.createElement) {
      return null;
    }
    // Idempotency guard in browser runs (skip when explicit test env injects a sandbox).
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
    var fetchFn =
      scope.fetch ||
      (win && typeof win.fetch === "function" ? win.fetch.bind(win) : null) ||
      (typeof fetch === "function" ? fetch : null);
    var clientId =
      typeof scope.clientId === "string" && CLIENT_ID_RE.test(scope.clientId)
        ? scope.clientId
        : generateClientId(win);

    var lastTree = null;
    var collapsedSessions = {};
    var wsDisconnected = false;
    var apiError = "";
    var mounted = false;
    var isDrawer = false;
    var desktopCollapsed = safeGetStorage(storage, STORAGE_KEY) === "1";
    var setTimeoutFn = scope.setTimeout || (win && win.setTimeout) || (typeof setTimeout === "function" ? setTimeout : null);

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
     * Synchronize body classes, aria-hidden, and #terminal-container offset, then refit xterm.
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

    function updateDocumentTitle(tree) {
      if (!tree || !tree.active_session) {
        return;
      }
      var activeWinName = "";
      for (var i = 0; i < tree.sessions.length; i++) {
        var s = tree.sessions[i];
        if (s.name !== tree.active_session) {
          continue;
        }
        for (var j = 0; j < s.windows.length; j++) {
          if (s.windows[j].id === tree.active_window || (!tree.active_window && s.windows[j].active)) {
            activeWinName = s.windows[j].name;
            break;
          }
        }
      }
      doc.title =
        tree.active_session +
        (activeWinName ? " \u00b7 " + activeWinName : "") +
        " \u2014 Web Shell";
    }

    function applyTree(raw) {
      var normalized = normalizeTreePayload(raw);
      if (!normalized) {
        return false;
      }
      lastTree = normalized;
      apiError = "";
      updateDocumentTitle(normalized);
      render();
      return true;
    }

    function apiRequest(method, url, body) {
      if (!fetchFn) {
        return Promise.reject(new Error("fetch unavailable"));
      }
      var opts = {
        method: method,
        headers: { "Content-Type": "application/json" },
      };
      if (body !== undefined) {
        opts.body = JSON.stringify(body);
      }
      return fetchFn(url, opts).then(function (resp) {
        if (!resp || !resp.ok) {
          throw new Error("HTTP " + (resp ? resp.status : "error"));
        }
        return resp.json();
      });
    }

    function refreshTree() {
      if (!fetchFn) {
        return Promise.resolve(false);
      }
      var url = "/api/tmux/tree?client_id=" + encodeURIComponent(clientId);
      return apiRequest("GET", url)
        .then(function (data) {
          if (!applyTree(data)) {
            apiError = "Invalid tmux tree response";
            render();
            return false;
          }
          return true;
        })
        .catch(function (err) {
          apiError = err && err.message ? err.message : "Failed to load tmux tree";
          render();
          return false;
        });
    }

    function switchTarget(payload) {
      var reqBody = {
        client_id: clientId,
        session: payload.session,
      };
      if (payload.window_id) {
        reqBody.window_id = payload.window_id;
      }
      if (payload.pane_id) {
        reqBody.pane_id = payload.pane_id;
      }
      return apiRequest("POST", "/api/tmux/switch", reqBody)
        .then(function (data) {
          applyTree(data);
          if (isDrawer) {
            closeDrawer();
          }
          if (win && win.term && typeof win.term.focus === "function") {
            win.term.focus();
          }
        })
        .catch(function (err) {
          apiError = err && err.message ? err.message : "Switch failed";
          render();
        });
    }

    function createWindowInSession(sessionName) {
      return apiRequest("POST", "/api/tmux/new-window", {
        client_id: clientId,
        session: sessionName,
      })
        .then(function (data) {
          collapsedSessions[sessionName] = false;
          applyTree(data);
          if (isDrawer) {
            closeDrawer();
          }
          if (win && win.term && typeof win.term.focus === "function") {
            win.term.focus();
          }
        })
        .catch(function (err) {
          apiError = err && err.message ? err.message : "New window failed";
          render();
        });
    }

    function createSession(name) {
      return apiRequest("POST", "/api/tmux/new-session", {
        client_id: clientId,
        name: name,
      })
        .then(function (data) {
          if (inputEl) {
            inputEl.value = "";
          }
          applyTree(data);
          if (isDrawer) {
            closeDrawer();
          }
          if (win && win.term && typeof win.term.focus === "function") {
            win.term.focus();
          }
        })
        .catch(function (err) {
          apiError = err && err.message ? err.message : "New session failed";
          render();
        });
    }

    /**
     * Render the 4-state Ctrl+b s tree using textContent + createElement only.
     */
    function render() {
      if (!mounted || !listEl || !statusEl) {
        return;
      }
      while (listEl.firstChild) {
        listEl.removeChild(listEl.firstChild);
      }
      var hasError = wsDisconnected || !!apiError;
      if (statusEl.classList) {
        if (hasError) {
          statusEl.classList.add("clws-error");
        } else {
          statusEl.classList.remove("clws-error");
        }
      }

      if (wsDisconnected) {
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

      if (apiError) {
        statusEl.textContent = apiError;
        var retry = doc.createElement("button");
        retry.id = "web-shell-sidebar-retry";
        retry.type = "button";
        retry.textContent = "Retry";
        retry.addEventListener("click", function () {
          refreshTree();
        });
        listEl.appendChild(retry);
        return;
      }

      if (!lastTree) {
        statusEl.textContent = "Connecting to tmux...";
        return;
      }

      var sessions = lastTree.sessions;
      if (sessions.length <= 1) {
        statusEl.textContent = sessions.length ? "Only one session" : "No sessions yet";
      } else {
        statusEl.textContent = sessions.length + " sessions";
      }

      for (var i = 0; i < sessions.length; i++) {
        (function (sess) {
          var isSessActive = sess.name === lastTree.active_session;
          var isCollapsed = !!collapsedSessions[sess.name];

          var group = doc.createElement("div");
          group.className = "clws-session-group";

          var header = doc.createElement("div");
          header.className = "clws-session-header";
          header.setAttribute("data-session", sess.name);
          header.setAttribute("data-active", isSessActive ? "true" : "false");

          var chevron = doc.createElement("button");
          chevron.type = "button";
          chevron.className = "clws-chevron";
          chevron.setAttribute("aria-label", (isCollapsed ? "Expand " : "Collapse ") + sess.name);
          chevron.textContent = isCollapsed ? "\u25b8" : "\u25be";
          chevron.addEventListener("click", function (ev) {
            if (ev && ev.stopPropagation) {
              ev.stopPropagation();
            }
            collapsedSessions[sess.name] = !collapsedSessions[sess.name];
            render();
          });

          var sessBtn = doc.createElement("button");
          sessBtn.type = "button";
          sessBtn.className = "clws-session-btn";
          sessBtn.setAttribute("data-session", sess.name);
          if (isSessActive) {
            sessBtn.setAttribute("aria-current", "page");
          }
          var sName = doc.createElement("span");
          sName.className = "clws-session-name";
          sName.textContent = sess.name;
          var sBadge = doc.createElement("span");
          sBadge.className = "clws-badge";
          sBadge.textContent = sess.windows.length + "w";
          sessBtn.appendChild(sName);
          sessBtn.appendChild(sBadge);
          sessBtn.addEventListener("click", function () {
            switchTarget({ session: sess.name });
          });

          var addWinBtn = doc.createElement("button");
          addWinBtn.type = "button";
          addWinBtn.className = "clws-add-win";
          addWinBtn.setAttribute("aria-label", "New window in " + sess.name);
          addWinBtn.textContent = "+";
          addWinBtn.addEventListener("click", function (ev) {
            if (ev && ev.stopPropagation) {
              ev.stopPropagation();
            }
            createWindowInSession(sess.name);
          });

          header.appendChild(chevron);
          header.appendChild(sessBtn);
          header.appendChild(addWinBtn);
          group.appendChild(header);

          if (!isCollapsed && sess.windows.length) {
            var winsBox = doc.createElement("div");
            winsBox.className = "clws-windows";
            for (var j = 0; j < sess.windows.length; j++) {
              (function (w) {
                var isWinActive = isSessActive && (w.id === lastTree.active_window || (!lastTree.active_window && w.active));
                var activePaneObj = null;
                for (var pIdx = 0; pIdx < w.panes.length; pIdx++) {
                  if (w.panes[pIdx].active) {
                    activePaneObj = w.panes[pIdx];
                    break;
                  }
                }
                if (!activePaneObj && w.panes.length) {
                  activePaneObj = w.panes[0];
                }

                var winBtn = doc.createElement("button");
                winBtn.type = "button";
                winBtn.className = "clws-window-btn";
                winBtn.setAttribute("data-session", sess.name);
                winBtn.setAttribute("data-window-id", w.id);
                if (isWinActive && w.panes.length <= 1) {
                  winBtn.setAttribute("aria-current", "page");
                }
                var winLabel = doc.createElement("span");
                winLabel.textContent = w.index + ": " + w.name;
                var winMeta = doc.createElement("span");
                winMeta.className = "clws-meta";
                winMeta.textContent = activePaneObj && activePaneObj.cmd ? activePaneObj.cmd : "";
                winBtn.appendChild(winLabel);
                if (w.panes.length <= 1 && activePaneObj && activePaneObj.mode) {
                  var wMode = doc.createElement("span");
                  wMode.className = "clws-mode";
                  wMode.textContent = "[mode]";
                  winBtn.appendChild(wMode);
                } else if (winMeta.textContent) {
                  winBtn.appendChild(winMeta);
                }
                winBtn.addEventListener("click", function () {
                  switchTarget({ session: sess.name, window_id: w.id });
                });
                winsBox.appendChild(winBtn);

                // Expand nested panes automatically when a window is split.
                if (w.panes.length > 1) {
                  for (var k = 0; k < w.panes.length; k++) {
                    (function (p) {
                      var isPaneActive = isWinActive && (p.id === lastTree.active_pane || (!lastTree.active_pane && p.active));
                      var paneBtn = doc.createElement("button");
                      paneBtn.type = "button";
                      paneBtn.className = "clws-pane-btn";
                      paneBtn.setAttribute("data-session", sess.name);
                      paneBtn.setAttribute("data-window-id", w.id);
                      paneBtn.setAttribute("data-pane-id", p.id);
                      if (isPaneActive) {
                        paneBtn.setAttribute("aria-current", "page");
                      }
                      var pLabel = doc.createElement("span");
                      pLabel.textContent = "pane " + p.index + (p.cmd ? " \u00b7 " + p.cmd : "");
                      paneBtn.appendChild(pLabel);
                      if (p.mode) {
                        var pMode = doc.createElement("span");
                        pMode.className = "clws-mode";
                        pMode.textContent = "[mode]";
                        paneBtn.appendChild(pMode);
                      }
                      paneBtn.addEventListener("click", function () {
                        switchTarget({ session: sess.name, window_id: w.id, pane_id: p.id });
                      });
                      winsBox.appendChild(paneBtn);
                    })(w.panes[k]);
                  }
                }
              })(sess.windows[j]);
            }
            group.appendChild(winsBox);
          }

          listEl.appendChild(group);
        })(sessions[i]);
      }
    }

    function openDrawer() {
      if (!mounted || !rootEl || !backdropEl) {
        return;
      }
      rootEl.classList.add("clws-open");
      backdropEl.classList.add("clws-open");
      rootEl.setAttribute("aria-hidden", "false");
    }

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

    function toggleCollapse(force) {
      desktopCollapsed = typeof force === "boolean" ? force : !desktopCollapsed;
      safeSetStorage(storage, STORAGE_KEY, desktopCollapsed ? "1" : "0");
      applyLayout(true);
    }

    // Wrap window.WebSocket IMMEDIATELY (even inside <head>) so `/ws` receives
    // `clws_client` and lifecycle listeners bind before ttyd opens the socket.
    if (win && typeof win.WebSocket === "function") {
      var NativeSidebarWS = win.WebSocket;
      var SidebarWSProxy = function () {
        var args = Array.prototype.slice.call(arguments);
        if (args.length >= 1 && typeof args[0] === "string") {
          args[0] = appendClientIdToWsUrl(args[0], clientId);
        }
        var ws =
          args.length === 0
            ? new NativeSidebarWS()
            : args.length === 1
              ? new NativeSidebarWS(args[0])
              : new NativeSidebarWS(args[0], args[1]);
        ws.addEventListener("open", function () {
          wsDisconnected = false;
          apiError = "";
          refreshTree();
          if (!env && typeof setTimeoutFn === "function") {
            setTimeoutFn(function () {
              if (!wsDisconnected) {
                refreshTree();
              }
            }, 400);
          }
        });
        ws.addEventListener("close", function () {
          wsDisconnected = true;
          render();
        });
        ws.addEventListener("error", function () {
          wsDisconnected = true;
          render();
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
      listEl.setAttribute("aria-label", "session tree");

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
      doc.addEventListener("visibilitychange", function () {
        if (doc.visibilityState === "visible") {
          refreshTree();
        }
      });
      if (win && typeof win.addEventListener === "function") {
        win.addEventListener("resize", function () {
          applyLayout(false);
        });
        win.addEventListener("focus", function () {
          refreshTree();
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
        createSession(name);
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
      refreshTree();
    }

    if (doc.body && doc.readyState !== "loading") {
      mountDom();
    } else if (typeof doc.addEventListener === "function") {
      doc.addEventListener("DOMContentLoaded", mountDom);
    }

    // Poll briefly for window.term so #terminal-container offset and term.fit()
    // apply as soon as ttyd mounts xterm after DOMContentLoaded.
    var layoutAppliedForTerm = false;
    var termPolls = 0;
    function waitForTerm() {
      if (win && win.term && !layoutAppliedForTerm) {
        layoutAppliedForTerm = true;
        mountDom();
        applyLayout(false);
        return;
      }
      if (termPolls++ < 50 && typeof setTimeoutFn === "function") {
        setTimeoutFn(waitForTerm, 100);
      }
    }
    waitForTerm();

    // Visibility-aware periodic refresh keeps multi-tab/CLI changes reflected.
    var setIntervalFn = scope.setInterval || (win && win.setInterval) || (typeof setInterval === "function" ? setInterval : null);
    if (!env && typeof setIntervalFn === "function") {
      setIntervalFn(function () {
        if (!wsDisconnected && doc.visibilityState !== "hidden") {
          refreshTree();
        }
      }, POLL_INTERVAL_MS);
    }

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
      get clientId() {
        return clientId;
      },
      applyTree: applyTree,
      refreshTree: refreshTree,
      render: render,
      applyLayout: applyLayout,
      toggleCollapse: toggleCollapse,
      openDrawer: openDrawer,
      closeDrawer: closeDrawer,
      setFailed: function (value) {
        wsDisconnected = !!value;
        render();
      },
    };
    if (!env && win) {
      win.__webShellSidebarController = controller;
    }
    return controller;
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      SESSION_NAME_RE: SESSION_NAME_RE,
      WINDOW_ID_RE: WINDOW_ID_RE,
      PANE_ID_RE: PANE_ID_RE,
      CLIENT_ID_RE: CLIENT_ID_RE,
      validateNewSessionName: validateNewSessionName,
      validateWindowName: validateWindowName,
      normalizeTreePayload: normalizeTreePayload,
      appendClientIdToWsUrl: appendClientIdToWsUrl,
      installSidebarLayer: installSidebarLayer,
    };
  } else {
    installSidebarLayer();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
