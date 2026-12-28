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
  /** Two-click session close confirmation timeout in milliseconds. */
  var KILL_CONFIRM_MS = 4000;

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
            bell: Boolean(w.bell),
            panes: panes,
          });
        }
      }
      sessions.push({
        id: typeof s.id === "string" ? s.id.slice(0, 16) : "",
        name: s.name,
        attached: !!s.attached,
        has_bell: Boolean(s.has_bell),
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

  /** Theme/focus persistence + terminal font (Google Fonts v2 CDN). */
  var THEME_STORAGE_KEY = "web-shell-theme";
  var FOCUS_STORAGE_KEY = "web-shell-focus-mode";
  var TERMINAL_FONT_FAMILY = '"JetBrains Mono", "Vazirmatn", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
  var XTERM_DARK_THEME = {
    background: "#0B0E14",
    foreground: "#E6EBF2",
    cursor: "#5EEAD4",
    cursorAccent: "#04211D",
    selectionBackground: "#263141",
    black: "#141A23",
    red: "#F87171",
    green: "#34D399",
    yellow: "#FBBF24",
    blue: "#7DD3FC",
    magenta: "#C084FC",
    cyan: "#5EEAD4",
    white: "#E6EBF2",
    brightBlack: "#8C99AB",
    brightRed: "#FCA5A5",
    brightGreen: "#86EFAC",
    brightYellow: "#FDE047",
    brightBlue: "#93C5FD",
    brightMagenta: "#D8B4FE",
    brightCyan: "#7DD3FC",
    brightWhite: "#FFFFFF",
  };
  // DESIGN.md Light xterm.js ANSI palette (WCAG AA).
  var XTERM_LIGHT_THEME = {
    background: "#F6F8FB",
    foreground: "#111827",
    cursor: "#0F766E",
    cursorAccent: "#FFFFFF",
    selectionBackground: "#CBD5E1",
    black: "#111827",
    red: "#B91C1C",
    green: "#047857",
    yellow: "#B45309",
    blue: "#0369A1",
    magenta: "#7E22CE",
    cyan: "#0F766E",
    white: "#4B5563",
    brightBlack: "#64748B",
    brightRed: "#DC2626",
    brightGreen: "#059669",
    brightYellow: "#92400E",
    brightBlue: "#0284C7",
    brightMagenta: "#9333EA",
    brightCyan: "#0D9488",
    brightWhite: "#1F2937",
  };

  /** Normalize theme value to "light" or "dark" (default dark). */
  function normalizeTheme(raw) {
    return raw === "light" ? "light" : "dark";
  }

  /** Static stylesheet: Graphite Desk rail, expandable tree rows, drawer, and reduced motion. */
  var SIDEBAR_CSS = [
    ":root,html[data-bs-theme=dark]{--gd-bg:#0B0E14;--gd-surface:#141A23;--gd-raised:#1B2430;--gd-border:#263141;--gd-text:#E6EBF2;--gd-muted:#8C99AB;--gd-accent:#5EEAD4;--gd-accent-hover:#86F2E2;--gd-accent-ink:#04211D;--gd-success:#34D399;--gd-warning:#FBBF24;--gd-danger:#F87171;--gd-info:#7DD3FC;--gd-sans:\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif;--gd-mono:\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}",
    "html[data-bs-theme=light]{--gd-bg:#F6F8FB;--gd-surface:#FFFFFF;--gd-raised:#EEF2F7;--gd-border:#D0D8E2;--gd-text:#111827;--gd-muted:#4B5563;--gd-accent:#0F766E;--gd-accent-hover:#115E59;--gd-accent-ink:#FFFFFF;--gd-success:#047857;--gd-warning:#B45309;--gd-danger:#B91C1C;--gd-info:#0369A1;--gd-sans:\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif;--gd-mono:\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}",
    "html,body,#terminal-container{background:var(--gd-bg,#0B0E14);color:var(--gd-text,#E6EBF2);}",
    "body.clws-focus-mode #web-shell-sidebar,body.clws-focus-mode #web-shell-sidebar-open,body.clws-focus-mode #web-shell-mobile-bar{display:none!important}",
    "#web-shell-focus-restore-bar{position:fixed;top:8px;right:12px;z-index:2147483647;display:none;gap:8px;align-items:center;padding:6px 10px;border-radius:999px;background:var(--gd-surface,#141A23);border:1px solid var(--gd-border,#263141);box-shadow:0 8px 24px rgba(4,7,12,0.35)}",
    "#web-shell-focus-restore-bar button{min-height:32px;padding:6px 10px;border-radius:999px;background:var(--gd-raised,#1B2430);color:var(--gd-text,#E6EBF2);border:1px solid var(--gd-border,#263141);font:600 12px/1 \"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif;cursor:pointer}",
    "#web-shell-focus-restore-bar button:hover{border-color:var(--gd-accent,#5EEAD4)}",
    "body.clws-focus-mode #web-shell-focus-restore-bar{display:inline-flex}",
    ".clws-controls{display:flex;gap:6px;flex-wrap:wrap}",
    ".clws-controls button{flex:1;min-width:0}",
    "#web-shell-sidebar{position:fixed;top:0;left:0;bottom:0;width:260px;box-sizing:border-box;",
    "display:flex;flex-direction:column;gap:10px;padding:12px;",
    "padding-bottom:calc(12px + env(safe-area-inset-bottom,0px));overflow-y:auto;",
    "background:var(--gd-surface,#141A23);color:var(--gd-text,#E6EBF2);",
    "border-right:1px solid var(--gd-border,#263141);font:13px/1.4 var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif);",
    "z-index:2147483647;transition:transform 160ms ease,visibility 160ms ease}",
    "body.clws-collapsed #web-shell-sidebar{transform:translateX(-100%);visibility:hidden;pointer-events:none}",
    "#web-shell-sidebar-open{position:fixed;top:8px;right:12px;z-index:2147483645;",
    "display:none;align-items:center;justify-content:center;min-width:32px;min-height:32px;",
    "padding:6px 10px;border-radius:6px;background:var(--gd-raised,#1B2430);color:var(--gd-text,#E6EBF2);",
    "border:1px solid var(--gd-border,#263141);font:600 12px/1 var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif);cursor:pointer}",
    "#web-shell-sidebar-open:hover{border-color:var(--gd-accent,#5EEAD4)}",
    "#web-shell-sidebar-open:focus-visible{outline:2px solid var(--gd-accent,#5EEAD4);outline-offset:2px}",
    "body.clws-collapsed #web-shell-sidebar-open,body.clws-drawer #web-shell-sidebar-open{display:inline-flex}",
    "body.clws-drawer #web-shell-sidebar-open{min-width:44px;min-height:44px}",
    "#web-shell-sidebar .clws-head{display:flex;align-items:center;justify-content:space-between;gap:8px}",
    "#web-shell-sidebar .clws-sr-only,.clws-sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}",
    "#web-shell-sidebar .clws-icon-btn,.clws-icon-btn{display:inline-flex;align-items:center;justify-content:center;min-width:32px;min-height:32px;padding:4px 6px;line-height:1;text-align:center}",
    "#web-shell-sidebar .clws-icon-btn .bi,.clws-icon-btn .bi{font-size:15px;line-height:1}",
    "#web-shell-sidebar .clws-title{font-weight:600;font-size:15px;line-height:1.3;color:var(--gd-text,#E6EBF2)}",
    "#web-shell-sidebar .clws-title-wrap{display:inline-flex;align-items:center;gap:6px;min-width:0}",
    "#web-shell-sidebar .clws-conn-dot{display:inline-block;width:8px;height:8px;border-radius:999px;flex:0 0 auto;background:var(--gd-success,#34D399)}",
    "#web-shell-sidebar .clws-conn-dot[data-state=disconnected]{background:var(--gd-danger,#F87171)}",
    "#web-shell-sidebar .clws-font-zoom{display:inline-flex;align-items:center;gap:2px;margin-top:2px}",
    "#web-shell-sidebar .clws-font-zoom button{min-width:30px;min-height:30px;padding:2px 6px;font-size:12px;text-align:center}",
    "#web-shell-sidebar button{background:var(--gd-raised,#1B2430);color:var(--gd-text,#E6EBF2);",
    "border:1px solid var(--gd-border,#263141);border-radius:6px;padding:6px 8px;min-height:34px;",
    "font:inherit;font-size:13px;line-height:1.35;cursor:pointer;text-align:left}",
    "#web-shell-sidebar button:hover{border-color:var(--gd-accent,#5EEAD4)}",
    "#web-shell-sidebar button:focus-visible{outline:2px solid var(--gd-accent,#5EEAD4);outline-offset:2px}",
    "#web-shell-new-session-submit{background:var(--gd-accent,#5EEAD4);color:var(--gd-accent-ink,#04211D);",
    "border-color:var(--gd-accent,#5EEAD4);font-weight:600;text-align:center}",
    "#web-shell-sidebar-status{min-height:18px;color:var(--gd-muted,#8C99AB);font-size:13px;line-height:1.4}",
    "#web-shell-sidebar-status.clws-error{color:var(--gd-danger,#F87171);",
    "background:rgba(248,113,113,0.1);border:1px solid var(--gd-danger,#F87171);border-radius:6px;padding:6px 8px}",
    "#web-shell-sidebar-list{display:flex;flex-direction:column;gap:6px}",
    "#web-shell-sidebar-list .clws-session-group{display:flex;flex-direction:column;gap:2px}",
    "#web-shell-sidebar-list .clws-session-header{display:flex;align-items:center;gap:4px;",
    "min-height:40px;padding:2px;border-radius:6px;background:var(--gd-bg,#0B0E14);",
    "border-left:2px solid transparent}",
    "#web-shell-sidebar-list .clws-session-header[data-active=true]{background:var(--gd-raised,#1B2430);border-left:2px solid var(--gd-accent,#5EEAD4)}",
    "#web-shell-sidebar-list .clws-chevron{min-width:28px;min-height:32px;padding:0;text-align:center;",
    "background:transparent;border-color:transparent;color:var(--gd-muted,#8C99AB)}",
    "#web-shell-sidebar-list .clws-session-btn{flex:1;min-width:0;display:flex;align-items:center;gap:6px;",
    "background:transparent;border-color:transparent;padding:4px 6px;min-height:36px}",
    "#web-shell-sidebar-list .clws-session-name{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}",
    "#web-shell-sidebar-list .clws-badge{color:var(--gd-muted,#8C99AB);font:12px/1 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace);",
    "background:var(--gd-raised,#1B2430);border:1px solid var(--gd-border,#263141);border-radius:4px;padding:2px 4px}",
    "#web-shell-sidebar-list .clws-add-win{min-width:30px;min-height:32px;padding:0;text-align:center}",
    "#web-shell-sidebar-list .clws-kill-sess{min-width:30px;min-height:32px;padding:0;text-align:center;background:transparent;border-color:transparent;color:var(--gd-muted,#8C99AB);transition:background 120ms ease-out,border-color 120ms ease-out,color 120ms ease-out}",
    "#web-shell-sidebar-list .clws-kill-sess:hover:not(:disabled){color:var(--gd-danger,#F87171);border-color:var(--gd-danger,#F87171);background:rgba(248,113,113,0.12)}",
    "#web-shell-sidebar-list .clws-kill-sess[data-confirm=true]{color:var(--gd-danger,#F87171);border-color:var(--gd-danger,#F87171);background:rgba(248,113,113,0.16);font-weight:700}",
    "#web-shell-sidebar-list .clws-kill-sess:disabled{opacity:0.4;cursor:not-allowed}",
    "#web-shell-sidebar-list .clws-windows{display:flex;flex-direction:column;gap:2px;padding-left:14px}",
    "#web-shell-sidebar-list .clws-window-btn,#web-shell-sidebar-list .clws-pane-btn{",
    "display:flex;align-items:center;justify-content:space-between;gap:6px;width:100%;box-sizing:border-box;",
    "min-height:32px;padding:4px 8px;border-radius:6px;background:var(--gd-bg,#0B0E14);",
    "border:1px solid transparent;border-left:2px solid transparent;color:var(--gd-text,#E6EBF2)}",
    "#web-shell-sidebar-list .clws-window-btn:hover,#web-shell-sidebar-list .clws-pane-btn:hover{background:var(--gd-raised,#1B2430)}",
    "#web-shell-sidebar-list [aria-current=page]{background:var(--gd-raised,#1B2430);border-left:2px solid var(--gd-accent,#5EEAD4)}",
    "#web-shell-sidebar-list .clws-pane-btn{padding-left:20px;font-size:13px;color:var(--gd-muted,#8C99AB)}",
    "#web-shell-sidebar-list .clws-pane-btn[aria-current=page]{color:var(--gd-text,#E6EBF2)}",
    "#web-shell-sidebar-list .clws-meta{color:var(--gd-muted,#8C99AB);font:12px/1 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace)}",
    ".clws-bell-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--gd-warning,#FBBF24);border:1px solid var(--gd-accent,#5EEAD4);flex:0 0 auto}",
    ".clws-hdr-btn{min-width:28px;min-height:28px}",
    "@media (pointer:coarse){.clws-hdr-btn{min-width:44px;min-height:44px}}",
    "#web-shell-sidebar-list .clws-mode{color:var(--gd-warning,#FBBF24);background:rgba(251,191,36,0.1);",
    "border:1px solid var(--gd-warning,#FBBF24);border-radius:4px;padding:1px 4px;font:12px/1.2 var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace)}",
    "#web-shell-sidebar-list .clws-healthy{color:var(--gd-success,#34D399)}",
    "#web-shell-sidebar form{display:flex;gap:6px}",
    "#web-shell-sidebar input{flex:1;min-width:0;background:var(--gd-bg,#0B0E14);color:var(--gd-text,#E6EBF2);",
    "border:1px solid var(--gd-border,#263141);border-radius:6px;padding:8px;font:inherit}",
    "#web-shell-sidebar input[aria-invalid=true]{border-color:var(--gd-danger,#F87171)}",
    "#web-shell-sidebar-backdrop{position:fixed;inset:0;background:rgba(4,7,12,0.72);",
    "z-index:2147483646;display:none}",
    "body.clws-drawer #web-shell-sidebar{width:min(85vw,300px);transform:translateX(-100%);visibility:hidden;pointer-events:none}",
    "body.clws-drawer #web-shell-sidebar.clws-open{transform:translateX(0);visibility:visible;pointer-events:auto}",
    "body.clws-drawer #web-shell-sidebar-backdrop.clws-open{display:block}",
    "body.clws-drawer #web-shell-sidebar-list .clws-session-header,body.clws-drawer #web-shell-sidebar-list button,body.clws-drawer #web-shell-sidebar button{min-height:44px}",
    "body.clws-drawer #web-shell-sidebar-list .clws-kill-sess,body.clws-drawer #web-shell-sidebar-list .clws-add-win{min-width:44px}",
    "@media (max-width:520px){#web-shell-sidebar input{font-size:16px}}",
    "@media (prefers-reduced-motion:reduce){#web-shell-sidebar,#web-shell-sidebar-list .clws-kill-sess{transition:none}}",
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
    /** Previous window/session bell latch. Null until the first successful tree apply. */
    var prevBellLatch = null;
    /** Last hidden-tab tree poll timestamp, used to enforce the 10s background interval. */
    var lastHiddenPollAt = 0;
    var collapsedSessions = {};
    var wsDisconnected = false;
    var apiError = "";
    var actionError = "";
    var pendingKillSession = null;
    var pendingKillTimer = null;
    var killingSession = null;
    var mounted = false;
    var isDrawer = false;
    var desktopCollapsed = safeGetStorage(storage, STORAGE_KEY) === "1";
    var setTimeoutFn = scope.setTimeout || (win && win.setTimeout) || (typeof setTimeout === "function" ? setTimeout : null);
    var clearTimeoutFn = scope.clearTimeout || (win && win.clearTimeout) || (typeof clearTimeout === "function" ? clearTimeout : null);
    var killConfirmMs = typeof scope.killConfirmMs === "number" && scope.killConfirmMs > 0 ? scope.killConfirmMs : KILL_CONFIRM_MS;
    var currentTheme = "dark";
    var focusMode = false;

    var rootEl = null;
    var listEl = null;
    var statusEl = null;
    var inputEl = null;
    var backdropEl = null;
    var themeToggleBtn = null;
    var focusToggleBtn = null;
    var fullscreenBtn = null;
    var focusRestoreBar = null;
    var exitFocusBtn = null;
    var focusFullscreenBtn = null;
    var termEl = null;

    function getTerm() {
      if (termEl) return termEl;
      var t = win && win.term;
      if (t) {
        if (!t.options) t.options = {};
        termEl = t;
        return t;
      }
      return null;
    }

    function fitTerm() {
      var t = getTerm();
      if (t && typeof t.fit === "function") {
        try { t.fit(); } catch (_err) {}
      }
    }

    /**
     * Render a button as an icon-only control using Bootstrap Icons plus a
     * visually hidden label span so screen readers and textContent lookups
     * stay intact without raw HTML assignment.
     */
    function setIconButton(btn, iconClass, label, title) {
      if (!btn) return;
      var text = String(label || "");
      var tip = title ? String(title) : text;
      if (typeof btn.setAttribute === "function") {
        btn.setAttribute("aria-label", tip);
        btn.setAttribute("title", tip);
      }
      if (btn.classList && typeof btn.classList.add === "function") {
        btn.classList.add("clws-icon-btn");
      }
      if (typeof doc.createElement === "function" && typeof btn.replaceChildren === "function") {
        var icon = doc.createElement("i");
        icon.className = "bi " + iconClass;
        if (typeof icon.setAttribute === "function") icon.setAttribute("aria-hidden", "true");
        var sr = doc.createElement("span");
        sr.className = "clws-sr-only";
        sr.textContent = text;
        btn.replaceChildren(icon, sr);
      } else {
        btn.textContent = text;
      }
    }

    function applyTheme(theme, opts) {
      currentTheme = normalizeTheme(theme);
      var htmlEl = doc && doc.documentElement;
      if (htmlEl && htmlEl.setAttribute) htmlEl.setAttribute("data-bs-theme", currentTheme);
      var meta = doc && typeof doc.querySelector === "function" ? doc.querySelector('meta[name="theme-color"]') : null;
      if (meta && meta.setAttribute) meta.setAttribute("content", currentTheme === "light" ? "#F6F8FB" : "#0B0E14");
      if (themeToggleBtn) {
        setIconButton(
          themeToggleBtn,
          currentTheme === "light" ? "bi-moon-stars" : "bi-sun",
          currentTheme === "light" ? "Dark" : "Light",
          currentTheme === "light"
            ? "Switch to dark theme (Alt+Shift+L)"
            : "Switch to light theme (Alt+Shift+L)"
        );
      }
      if (!opts || opts.persist !== false) safeSetStorage(storage, THEME_STORAGE_KEY, currentTheme);
      var t = getTerm();
      if (t && t.options) {
        try { t.options.theme = currentTheme === "light" ? XTERM_LIGHT_THEME : XTERM_DARK_THEME; } catch (_err) {}
      }
    }

    function applyFocusMode(enabled, opts) {
      focusMode = !!enabled;
      if (doc && doc.body && doc.body.classList) {
        if (focusMode) doc.body.classList.add("clws-focus-mode");
        else doc.body.classList.remove("clws-focus-mode");
      }
      if (focusRestoreBar) focusRestoreBar.hidden = !focusMode;
      if (focusToggleBtn) {
        setIconButton(
          focusToggleBtn,
          focusMode ? "bi-arrows-angle-contract" : "bi-arrows-angle-expand",
          focusMode ? "Exit focus" : "Focus",
          "Focus mode (Alt+Shift+F)"
        );
        focusToggleBtn.setAttribute("aria-pressed", focusMode ? "true" : "false");
      }
      if (!opts || opts.persist !== false) safeSetStorage(storage, FOCUS_STORAGE_KEY, focusMode ? "1" : "0");
      applyLayout(!(opts && opts.skipFocus));
    }

    function toggleFullscreenMode() {
      if (!doc) return;
      var d = doc;
      var el = d.documentElement || d.body;
      var isFs = !!(d.fullscreenElement || d.webkitFullscreenElement);
      if (isFs) {
        var exit = d.exitFullscreen || d.webkitExitFullscreen;
        if (exit) { try { exit.call(d); } catch (_err) {} }
        return;
      }
      var req = el && (el.requestFullscreen || el.webkitRequestFullscreen);
      if (req) {
        try {
          var p = req.call(el);
          if (p && typeof p.then === "function") {
            p.then(function () { applyFocusMode(true); }).catch(function () { applyFocusMode(true); });
          } else {
            applyFocusMode(true);
          }
          return;
        } catch (_err) {
          applyFocusMode(true);
          return;
        }
      }
      applyFocusMode(true);
    }

    function exitFocusAndFullscreen() {
      if (doc) {
        var d = doc;
        var isFs = !!(d.fullscreenElement || d.webkitFullscreenElement);
        if (isFs) {
          var exit = d.exitFullscreen || d.webkitExitFullscreen;
          if (exit) { try { exit.call(d); } catch (_err) {} }
        }
      }
      applyFocusMode(false);
    }

    function handleFullscreenChange() {
      if (doc) {
        var isFs = !!(doc.fullscreenElement || doc.webkitFullscreenElement);
        var fsIcon = isFs ? "bi-fullscreen-exit" : "bi-fullscreen";
        var fsLabel = isFs ? "Exit FS" : "Fullscreen";
        var fsTitle = isFs ? "Exit fullscreen" : "Toggle fullscreen";
        if (fullscreenBtn) setIconButton(fullscreenBtn, fsIcon, fsLabel, fsTitle);
        if (focusFullscreenBtn) setIconButton(focusFullscreenBtn, fsIcon, fsLabel, fsTitle);
      }
      fitTerm();
    }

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
        rootEl.setAttribute("aria-hidden", (hidden || focusMode) ? "true" : "false");
      }
      var container = doc.getElementById("terminal-container");
      if (container && container.style) {
        var shiftDesktop = !focusMode && !isDrawer && !desktopCollapsed;
        container.style.marginLeft = shiftDesktop ? "260px" : "0px";
        container.style.width = shiftDesktop ? "calc(100% - 260px)" : "100%";
        container.style.height = focusMode ? "100dvh" : "";
      }
      fitTerm();
      var t = getTerm();
      if (refocus && t && typeof t.focus === "function") {
        try { t.focus(); } catch (_err) {}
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

    function clearPendingKill(shouldRender) {
      if (pendingKillTimer !== null && typeof clearTimeoutFn === "function") {
        clearTimeoutFn(pendingKillTimer);
      }
      pendingKillTimer = null;
      var hadPending = pendingKillSession !== null;
      pendingKillSession = null;
      if (shouldRender && hadPending) {
        render();
      }
    }

    function armKillSession(sessionName) {
      if (!lastTree || lastTree.sessions.length <= 1 || killingSession) {
        return;
      }
      clearPendingKill(false);
      actionError = "";
      pendingKillSession = sessionName;
      if (typeof setTimeoutFn === "function") {
        pendingKillTimer = setTimeoutFn(function () {
          pendingKillTimer = null;
          if (pendingKillSession === sessionName) {
            pendingKillSession = null;
            render();
          }
        }, killConfirmMs);
      }
      render(sessionName);
    }

    /**
     * Fire one tmux-bell notification per rising edge after the first tree snapshot.
     * Pre-existing bells on initial load are latched and do not notify.
     *
     * @param {object} tree Normalized tree payload.
     */
    function noteBellRisingEdges(tree) {
      var next = {};
      var sessions = (tree && tree.sessions) || [];
      for (var i = 0; i < sessions.length; i++) {
        var sess = sessions[i];
        var windowBell = false;
        for (var j = 0; j < sess.windows.length; j++) {
          var winBell = !!sess.windows[j].bell;
          var key = "w:" + sess.name + ":" + sess.windows[j].id;
          next[key] = winBell;
          if (winBell) {
            windowBell = true;
          }
          if (prevBellLatch && !prevBellLatch[key] && winBell) {
            if (win && win.__webShellNotify && typeof win.__webShellNotify.notifyTmuxBell === "function") {
              win.__webShellNotify.notifyTmuxBell({ session: sess.name, window: sess.windows[j].id });
            }
          }
        }
        var sessionKey = "s:" + sess.name;
        // Session-level alerts without a window flag still rise once.
        next[sessionKey] = !!sess.has_bell && !windowBell;
        if (prevBellLatch && !prevBellLatch[sessionKey] && next[sessionKey]) {
          if (win && win.__webShellNotify && typeof win.__webShellNotify.notifyTmuxBell === "function") {
            win.__webShellNotify.notifyTmuxBell({ session: sess.name, window: "" });
          }
        }
      }
      prevBellLatch = next;
    }

    function applyTree(raw, opts) {
      var normalized = normalizeTreePayload(raw);
      if (!normalized) {
        return false;
      }
      lastTree = normalized;
      noteBellRisingEdges(normalized);
      apiError = "";
      if (!(opts && opts.preserveActionError)) {
        actionError = "";
      }
      // Keep an armed close button alive across background polls while the session still exists.
      if (pendingKillSession) {
        var stillExists = false;
        for (var i = 0; i < normalized.sessions.length; i++) {
          if (normalized.sessions[i].name === pendingKillSession) {
            stillExists = true;
            break;
          }
        }
        if (!stillExists || normalized.sessions.length <= 1) {
          clearPendingKill(false);
        }
      }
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
          var statusCode = resp ? resp.status : 0;
          var fallbackMsg = "HTTP " + (resp ? resp.status : "error");
          if (resp && typeof resp.json === "function") {
            return resp
              .json()
              .catch(function () {
                return null;
              })
              .then(function (errBody) {
                var serverMsg =
                  errBody && typeof errBody.error === "string" && errBody.error.trim()
                    ? errBody.error.trim().slice(0, 160)
                    : fallbackMsg;
                var err = new Error(serverMsg);
                err.status = statusCode;
                throw err;
              });
          }
          var plainErr = new Error(fallbackMsg);
          plainErr.status = statusCode;
          throw plainErr;
        }
        return resp.json();
      });
    }

    function refreshTree(opts) {
      if (!fetchFn) {
        return Promise.resolve(false);
      }
      var preserveActionError = !!(opts && opts.preserveActionError);
      var url = "/api/tmux/tree?client_id=" + encodeURIComponent(clientId);
      return apiRequest("GET", url)
        .then(function (data) {
          if (!applyTree(data, { preserveActionError: preserveActionError })) {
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
      actionError = "";
      clearPendingKill(false);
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
      actionError = "";
      clearPendingKill(false);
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
      actionError = "";
      clearPendingKill(false);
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

    function killSession(sessionName) {
      if (killingSession) {
        return Promise.resolve(false);
      }
      clearPendingKill(false);
      actionError = "";
      killingSession = sessionName;
      render();
      return apiRequest("POST", "/api/tmux/kill-session", {
        client_id: clientId,
        session: sessionName,
      })
        .then(function (data) {
          killingSession = null;
          delete collapsedSessions[sessionName];
          applyTree(data);
          if (!isDrawer && win && win.term && typeof win.term.focus === "function") {
            win.term.focus();
          }
          return true;
        })
        .catch(function (err) {
          killingSession = null;
          actionError = err && err.message ? err.message : "Failed to close session";
          render();
          if (err && err.status === 404) {
            refreshTree({ preserveActionError: true });
          }
          return false;
        });
    }

    /**
     * Render the 4-state Ctrl+b s tree using textContent + createElement only.
     */
    function render(focusKillSessionName) {
      if (!mounted || !listEl || !statusEl) {
        return;
      }
      while (listEl.firstChild) {
        listEl.removeChild(listEl.firstChild);
      }
      var hasError = wsDisconnected || !!apiError || !!actionError;
      var connDotEl = doc && doc.getElementById ? doc.getElementById("web-shell-conn-dot") : null;
      if (connDotEl) {
        if (!connDotEl.dataset) connDotEl.dataset = {};
        connDotEl.dataset.state = wsDisconnected ? "disconnected" : "connected";
        connDotEl.title = wsDisconnected ? "Disconnected" : "Connected";
      }
      if (statusEl.classList) {
        if (hasError) {
          statusEl.classList.add("clws-error");
        } else {
          statusEl.classList.remove("clws-error");
        }
      }

      if (wsDisconnected) {
        var rcApi = win && win.__clwsReconnect;
        var rcSnap = rcApi && typeof rcApi.getState === "function" ? rcApi.getState() : null;
        if (rcSnap && rcSnap.state === "offline") {
          statusEl.textContent = "Offline — waiting for network...";
        } else if (rcSnap && rcSnap.state === "auth_required") {
          statusEl.textContent = "Auth required — reload to sign in";
        } else if (rcSnap && rcSnap.state === "failed") {
          statusEl.textContent = "Auto-reconnect paused";
        } else if (rcSnap && rcSnap.state === "reconnecting" && rcSnap.attempt > 0) {
          statusEl.textContent = "Reconnecting (attempt " + rcSnap.attempt + ")...";
        } else {
          statusEl.textContent = "Disconnected";
        }
        var reconnect = doc.createElement("button");
        reconnect.id = "web-shell-sidebar-reconnect";
        reconnect.type = "button";
        setIconButton(reconnect, "bi-arrow-repeat", "Reconnect", "Reconnect");
        reconnect.addEventListener("click", function () {
          var liveRc = win && win.__clwsReconnect;
          if (liveRc && typeof liveRc.getState === "function") {
            var snap = liveRc.getState();
            if (snap && snap.state === "auth_required" && typeof liveRc.reloadNow === "function") {
              liveRc.reloadNow();
              return;
            }
            if (typeof liveRc.triggerNow === "function") {
              liveRc.triggerNow();
              return;
            }
          }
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
        setIconButton(retry, "bi-arrow-clockwise", "Retry", "Retry loading sessions");
        retry.addEventListener("click", function () {
          actionError = "";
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
      if (actionError) {
        statusEl.textContent = actionError;
      } else if (pendingKillSession) {
        statusEl.textContent = "Click ? again to close " + pendingKillSession;
      } else if (sessions.length <= 1) {
        statusEl.textContent = sessions.length ? "Only one session" : "No sessions yet";
      } else {
        statusEl.textContent = sessions.length + " sessions";
      }

      var btnToFocus = null;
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
          sName.setAttribute("dir", "auto");
          var sBadge = doc.createElement("span");
          sBadge.className = "clws-badge";
          sBadge.textContent = sess.windows.length + "w";
          sessBtn.appendChild(sName);
          if (sess.has_bell) {
            var sessBell = doc.createElement("span");
            sessBell.className = "clws-bell-dot";
            sessBell.setAttribute("aria-label", "Notification pending");
            sessBtn.appendChild(sessBell);
          }
          sessBtn.appendChild(sBadge);
          sessBtn.addEventListener("click", function () {
            switchTarget({ session: sess.name });
          });

          var addWinBtn = doc.createElement("button");
          addWinBtn.type = "button";
          addWinBtn.className = "clws-add-win";
          setIconButton(addWinBtn, "bi-plus-lg", "+", "New window in " + sess.name);
          addWinBtn.addEventListener("click", function (ev) {
            if (ev && ev.stopPropagation) {
              ev.stopPropagation();
            }
            createWindowInSession(sess.name);
          });

          var isLastSession = sessions.length <= 1;
          var isArmed = pendingKillSession === sess.name && !isLastSession;
          var isKilling = killingSession === sess.name;
          var killBtn = doc.createElement("button");
          killBtn.type = "button";
          killBtn.className = "clws-kill-sess";
          killBtn.setAttribute("data-kill-session", sess.name);
          killBtn.setAttribute("data-confirm", isArmed ? "true" : "false");
          if (isLastSession || (killingSession && !isKilling)) {
            killBtn.disabled = true;
            killBtn.setAttribute("aria-disabled", "true");
          }
          if (isKilling) {
            killBtn.disabled = true;
            killBtn.setAttribute("aria-busy", "true");
            setIconButton(killBtn, "bi-hourglass-split", "\u2026", "Closing session " + sess.name);
          } else if (isArmed) {
            setIconButton(killBtn, "bi-question-lg", "?", "Click again to close session " + sess.name);
            killBtn.setAttribute("aria-label", "Confirm close session " + sess.name);
          } else if (isLastSession) {
            setIconButton(killBtn, "bi-x-lg", "\u00d7", "Cannot close the last remaining session");
          } else {
            setIconButton(killBtn, "bi-x-lg", "\u00d7", "Close session " + sess.name);
          }
          killBtn.addEventListener("click", function (ev) {
            if (ev && ev.stopPropagation) {
              ev.stopPropagation();
            }
            if (killBtn.disabled || killingSession) {
              return;
            }
            if (pendingKillSession === sess.name) {
              killSession(sess.name);
            } else {
              armKillSession(sess.name);
            }
          });

          header.appendChild(chevron);
          header.appendChild(sessBtn);
          header.appendChild(addWinBtn);
          header.appendChild(killBtn);
          group.appendChild(header);

          if (focusKillSessionName === sess.name) {
            btnToFocus = killBtn;
          }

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
                winLabel.setAttribute("dir", "auto");
                var winMeta = doc.createElement("span");
                winMeta.className = "clws-meta";
                winMeta.textContent = activePaneObj && activePaneObj.cmd ? activePaneObj.cmd : "";
                winBtn.appendChild(winLabel);
                if (w.bell) {
                  var winBellDot = doc.createElement("span");
                  winBellDot.className = "clws-bell-dot";
                  winBellDot.setAttribute("aria-label", "Notification pending");
                  winBtn.appendChild(winBellDot);
                }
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
                      pLabel.setAttribute("dir", "auto");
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
      if (btnToFocus && typeof btnToFocus.focus === "function") {
        try {
          btnToFocus.focus();
        } catch (_err) {}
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
      clearPendingKill(false);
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
                refreshTree({ preserveActionError: true });
              }
            }, 400);
          }
        });
        ws.addEventListener("close", function () {
          wsDisconnected = true;
          killingSession = null;
          clearPendingKill(false);
          render();
        });
        ws.addEventListener("error", function () {
          wsDisconnected = true;
          killingSession = null;
          clearPendingKill(false);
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
      var titleWrap = doc.createElement("span");
      titleWrap.className = "clws-title-wrap";
      var title = doc.createElement("span");
      title.className = "clws-title";
      title.textContent = "Sessions";
      var connDot = doc.createElement("span");
      connDot.id = "web-shell-conn-dot";
      connDot.className = "clws-conn-dot";
      connDot.setAttribute("aria-hidden", "true");
      if (!connDot.dataset) connDot.dataset = {};
      connDot.dataset.state = "connected";
      titleWrap.appendChild(title);
      titleWrap.appendChild(connDot);
      var collapseBtn = doc.createElement("button");
      collapseBtn.id = "web-shell-sidebar-collapse";
      collapseBtn.type = "button";
      setIconButton(collapseBtn, "bi-layout-sidebar-inset", "Collapse", "Collapse sidebar");
      head.appendChild(titleWrap);
      head.appendChild(collapseBtn);

      // Compact controls: Focus / Fullscreen / Theme / Alerts / Install (DESIGN.md unified shell chrome).
      var controls = doc.createElement("div");
      controls.className = "clws-controls";
      focusToggleBtn = doc.createElement("button");
      focusToggleBtn.id = "web-shell-focus-mode";
      focusToggleBtn.type = "button";
      setIconButton(focusToggleBtn, "bi-arrows-angle-expand", "Focus", "Focus mode (Alt+Shift+F)");
      focusToggleBtn.setAttribute("aria-pressed", "false");
      fullscreenBtn = doc.createElement("button");
      fullscreenBtn.id = "web-shell-fullscreen-toggle";
      fullscreenBtn.type = "button";
      setIconButton(fullscreenBtn, "bi-fullscreen", "Fullscreen", "Toggle fullscreen");
      themeToggleBtn = doc.createElement("button");
      themeToggleBtn.id = "web-shell-theme-toggle";
      themeToggleBtn.type = "button";
      setIconButton(themeToggleBtn, "bi-sun", "Light", "Switch color theme (Alt+Shift+L)");
      controls.appendChild(focusToggleBtn);
      controls.appendChild(fullscreenBtn);
      controls.appendChild(themeToggleBtn);
      var alertsBtn = doc.createElement("button");
      alertsBtn.id = "clws-notify-btn";
      alertsBtn.type = "button";
      alertsBtn.className = "clws-hdr-btn";
      setIconButton(alertsBtn, "bi-bell", "Alerts", "Notification settings");
      alertsBtn.setAttribute("aria-haspopup", "dialog");
      alertsBtn.addEventListener("click", function (ev) {
        // Keep the opening click from reaching the document outside-click closer.
        if (ev && typeof ev.stopPropagation === "function") {
          ev.stopPropagation();
        }
        if (win && win.__webShellNotify && typeof win.__webShellNotify.togglePopover === "function") {
          win.__webShellNotify.togglePopover(alertsBtn);
        }
      });
      controls.appendChild(alertsBtn);

      // RTL reading drawer toggle. The reader script owns Alt+Shift+R and drawer state.
      var rtlReaderBtn = doc.createElement("button");
      rtlReaderBtn.id = "web-shell-rtl-reader-btn";
      rtlReaderBtn.type = "button";
      setIconButton(rtlReaderBtn, "bi-text-right", "RTL Reader", "RTL Reader (Alt+Shift+R)");
      rtlReaderBtn.setAttribute("aria-pressed", "false");
      rtlReaderBtn.addEventListener("click", function (ev) {
        if (ev && typeof ev.stopPropagation === "function") {
          ev.stopPropagation();
        }
        if (win && win.__clwsRtl && typeof win.__clwsRtl.toggleReader === "function") {
          win.__clwsRtl.toggleReader();
        }
      });
      if (win && win.__clwsRtl && typeof win.__clwsRtl.onToggle === "function") {
        win.__clwsRtl.onToggle(function (open) {
          rtlReaderBtn.setAttribute("aria-pressed", open ? "true" : "false");
        });
      }
      controls.appendChild(rtlReaderBtn);

      // Chrome/Edge standalone PWA install trigger (hidden until beforeinstallprompt fires).
      var installBtn = doc.createElement("button");
      installBtn.id = "web-shell-install-app";
      installBtn.type = "button";
      installBtn.className = "clws-hdr-btn";
      installBtn.hidden = true;
      setIconButton(installBtn, "bi-download", "Install app", "Install Web Shell app");
      var deferredShellInstall = null;
      var shellInstallBusy = false;
      function isShellStandalone() {
        try {
          if (win && win.matchMedia && win.matchMedia("(display-mode: standalone)").matches) return true;
          if (win && win.navigator && win.navigator.standalone === true) return true;
        } catch (_err) {}
        return false;
      }
      if (win && typeof win.addEventListener === "function" && !isShellStandalone()) {
        win.addEventListener("beforeinstallprompt", function (ev) {
          if (isShellStandalone()) { installBtn.hidden = true; return; }
          if (ev && typeof ev.preventDefault === "function") ev.preventDefault();
          deferredShellInstall = ev;
          installBtn.disabled = false;
          installBtn.hidden = false;
        });
        win.addEventListener("appinstalled", function () {
          deferredShellInstall = null;
          shellInstallBusy = false;
          installBtn.disabled = false;
          installBtn.hidden = true;
        });
      }
      installBtn.addEventListener("click", function () {
        if (shellInstallBusy || !deferredShellInstall) return;
        shellInstallBusy = true;
        installBtn.disabled = true;
        var promptEv = deferredShellInstall;
        deferredShellInstall = null;
        var res;
        try {
          res = promptEv.prompt();
        } catch (_err) {
          shellInstallBusy = false;
          installBtn.disabled = false;
          installBtn.hidden = true;
          return;
        }
        Promise.resolve(res)
          .then(function () { return promptEv.userChoice; })
          .catch(function () {})
          .then(function () {
            shellInstallBusy = false;
            installBtn.disabled = false;
            installBtn.hidden = true;
          });
      });
      controls.appendChild(installBtn);

      // Terminal font-size zoom controls persisted under clws_font_size_v1.
      var FONT_SIZE_KEY = "clws_font_size_v1";
      var FONT_SIZE_MIN = 10;
      var FONT_SIZE_MAX = 28;
      var fontZoomWrap = doc.createElement("div");
      fontZoomWrap.className = "clws-font-zoom";
      fontZoomWrap.setAttribute("role", "group");
      fontZoomWrap.setAttribute("aria-label", "Terminal font size");
      var fontDecBtn = doc.createElement("button");
      fontDecBtn.id = "web-shell-font-dec";
      fontDecBtn.type = "button";
      setIconButton(fontDecBtn, "bi-dash-lg", "A-", "Decrease terminal font size");
      var fontResetBtn = doc.createElement("button");
      fontResetBtn.id = "web-shell-font-reset";
      fontResetBtn.type = "button";
      fontResetBtn.textContent = "Auto";
      fontResetBtn.title = "Reset terminal font size to automatic";
      var fontIncBtn = doc.createElement("button");
      fontIncBtn.id = "web-shell-font-inc";
      fontIncBtn.type = "button";
      setIconButton(fontIncBtn, "bi-plus-lg", "A+", "Increase terminal font size");

      function readZoomOverride() {
        try {
          var s = win && win.localStorage ? win.localStorage.getItem(FONT_SIZE_KEY) : null;
          if (!s) return null;
          var n = Number(s);
          if (!isFinite(n)) return null;
          var r = Math.round(n);
          return r >= FONT_SIZE_MIN && r <= FONT_SIZE_MAX ? r : null;
        } catch (_err) {
          return null;
        }
      }
      function currentTermFontSize() {
        var t = getTerm();
        if (t && t.options && typeof t.options.fontSize === "number" && isFinite(t.options.fontSize)) {
          return Math.round(t.options.fontSize);
        }
        return readZoomOverride() || 16;
      }
      function setTermFontSize(px) {
        var clamped = Math.min(FONT_SIZE_MAX, Math.max(FONT_SIZE_MIN, Math.round(Number(px) || 16)));
        try {
          if (win && win.localStorage) win.localStorage.setItem(FONT_SIZE_KEY, String(clamped));
        } catch (_err) {}
        var t = getTerm();
        if (t && t.options) {
          t.options.fontSize = clamped;
          fitTerm();
        }
        fontResetBtn.textContent = clamped + "px";
        return clamped;
      }
      function resetTermFontSize() {
        try {
          if (win && win.localStorage) win.localStorage.removeItem(FONT_SIZE_KEY);
        } catch (_err) {}
        var fallbackSize = 16;
        if (win && win.innerWidth && win.innerHeight && Math.min(win.innerWidth, win.innerHeight) <= 520) {
          var isCoarse = false;
          try {
            isCoarse = !!(win.matchMedia && win.matchMedia("(pointer: coarse)").matches);
          } catch (_err) {}
          if (isCoarse) {
            fallbackSize = win.innerWidth < win.innerHeight ? 14 : 15;
          }
        }
        var t = getTerm();
        if (t && t.options) {
          t.options.fontSize = fallbackSize;
          fitTerm();
        }
        fontResetBtn.textContent = "Auto";
        return fallbackSize;
      }
      var initialZoom = readZoomOverride();
      if (initialZoom !== null) {
        fontResetBtn.textContent = initialZoom + "px";
      }
      fontDecBtn.addEventListener("click", function () {
        setTermFontSize(currentTermFontSize() - 1);
      });
      fontResetBtn.addEventListener("click", function () {
        resetTermFontSize();
      });
      fontIncBtn.addEventListener("click", function () {
        setTermFontSize(currentTermFontSize() + 1);
      });
      fontZoomWrap.appendChild(fontDecBtn);
      fontZoomWrap.appendChild(fontResetBtn);
      fontZoomWrap.appendChild(fontIncBtn);
      controls.appendChild(fontZoomWrap);
      if (win) {
        win.__clwsFontZoom = {
          getSize: currentTermFontSize,
          setSize: setTermFontSize,
          reset: resetTermFontSize,
        };
      }

      // Floating restore bar (always reachable in focus/fullscreen).
      focusRestoreBar = doc.createElement("div");
      focusRestoreBar.id = "web-shell-focus-restore-bar";
      focusRestoreBar.hidden = true;
      exitFocusBtn = doc.createElement("button");
      exitFocusBtn.id = "web-shell-exit-focus";
      exitFocusBtn.type = "button";
      setIconButton(exitFocusBtn, "bi-eye", "Show controls", "Show controls");
      focusFullscreenBtn = doc.createElement("button");
      focusFullscreenBtn.id = "web-shell-focus-fullscreen";
      focusFullscreenBtn.type = "button";
      setIconButton(focusFullscreenBtn, "bi-fullscreen", "Fullscreen", "Toggle fullscreen");
      focusRestoreBar.appendChild(exitFocusBtn);
      focusRestoreBar.appendChild(focusFullscreenBtn);

      var openBtn = doc.createElement("button");
      openBtn.id = "web-shell-sidebar-open";
      openBtn.type = "button";
      setIconButton(openBtn, "bi-layout-sidebar", "Sessions", "Open sessions sidebar");
      openBtn.setAttribute("aria-controls", "web-shell-sidebar");

      statusEl = doc.createElement("div");
      statusEl.id = "web-shell-sidebar-status";
      statusEl.setAttribute("role", "status");
      statusEl.setAttribute("aria-live", "polite");
      statusEl.setAttribute("dir", "auto");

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
      setIconButton(submit, "bi-plus-lg", "+ New session", "Create new session");
      form.appendChild(inputEl);
      form.appendChild(submit);

      var pasteBtn = doc.createElement("button");
      pasteBtn.id = "web-shell-sidebar-paste";
      pasteBtn.type = "button";
      setIconButton(pasteBtn, "bi-clipboard-plus", "Paste", "Paste into terminal");

      backdropEl = doc.createElement("div");
      backdropEl.id = "web-shell-sidebar-backdrop";

      rootEl.appendChild(head);
      rootEl.appendChild(controls);
      rootEl.appendChild(statusEl);
      rootEl.appendChild(listEl);
      rootEl.appendChild(form);
      rootEl.appendChild(pasteBtn);
      doc.body.appendChild(openBtn);
      doc.body.appendChild(rootEl);
      doc.body.appendChild(backdropEl);
      doc.body.appendChild(focusRestoreBar);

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
      themeToggleBtn.addEventListener("click", function () {
        applyTheme(currentTheme === "light" ? "dark" : "light");
      });
      focusToggleBtn.addEventListener("click", function () {
        applyFocusMode(!focusMode);
      });
      fullscreenBtn.addEventListener("click", function () {
        toggleFullscreenMode();
      });
      exitFocusBtn.addEventListener("click", function () {
        exitFocusAndFullscreen();
      });
      focusFullscreenBtn.addEventListener("click", function () {
        toggleFullscreenMode();
      });
      doc.addEventListener("keydown", function (ev) {
        if (!ev) return;
        var key = String(ev.key || "").toLowerCase();
        if (ev.altKey && ev.shiftKey && !ev.ctrlKey && !ev.metaKey && key === "f") {
          if (ev.preventDefault) ev.preventDefault();
          applyFocusMode(!focusMode);
          return;
        }
        if (ev.altKey && ev.shiftKey && !ev.ctrlKey && !ev.metaKey && key === "l") {
          if (ev.preventDefault) ev.preventDefault();
          applyTheme(currentTheme === "light" ? "dark" : "light");
          return;
        }
        // Escape disarms an armed kill button ONLY when it has focus, or closes the mobile drawer; never steal TUI Escape.
        if (ev.key === "Escape") {
          var activeEl = doc ? doc.activeElement : null;
          if (
            pendingKillSession &&
            activeEl &&
            typeof activeEl.getAttribute === "function" &&
            activeEl.getAttribute("data-kill-session") === pendingKillSession
          ) {
            if (ev.preventDefault) ev.preventDefault();
            clearPendingKill(true);
            return;
          }
          if (isDrawer && rootEl && rootEl.classList && rootEl.classList.contains("clws-open")) {
            closeDrawer();
          }
        }
      });
      if (doc && typeof doc.addEventListener === "function") {
        doc.addEventListener("fullscreenchange", handleFullscreenChange);
        doc.addEventListener("webkitfullscreenchange", handleFullscreenChange);
      }
      doc.addEventListener("visibilitychange", function () {
        if (doc.visibilityState === "visible") {
          refreshTree({ preserveActionError: true });
        }
      });
      if (win && typeof win.addEventListener === "function") {
        win.addEventListener("resize", function () {
          applyLayout(false);
        });
        win.addEventListener("focus", function () {
          refreshTree({ preserveActionError: true });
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

      // Apply persisted theme/focus before first layout.
      var preferredTheme = normalizeTheme(safeGetStorage(storage, THEME_STORAGE_KEY));
      // Default to system preference when no stored theme exists.
      if (!safeGetStorage(storage, THEME_STORAGE_KEY) && win && typeof win.matchMedia === "function") {
        try { preferredTheme = win.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"; } catch (_err) {}
      }
      applyTheme(preferredTheme, { persist: false });
      var savedFocus = safeGetStorage(storage, FOCUS_STORAGE_KEY) === "1";
      applyFocusMode(savedFocus, { persist: false, skipFocus: true });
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
      var t = getTerm();
      if (t && !layoutAppliedForTerm) {
        layoutAppliedForTerm = true;
        mountDom();
        // Apply theme/font once term is ready (live update without reload).
        applyTheme(currentTheme, { persist: false });
        try { t.options.fontFamily = TERMINAL_FONT_FAMILY; } catch (_err) {}
        try {
          var savedFont = win && win.localStorage ? Number(win.localStorage.getItem("clws_font_size_v1")) : NaN;
          if (isFinite(savedFont) && savedFont >= 10 && savedFont <= 28) {
            t.options.fontSize = Math.round(savedFont);
          }
        } catch (_errFont) {}
        if (win && win.__clwsReconnect && typeof win.__clwsReconnect.onStateChange === "function") {
          var prevRcState = "connected";
          win.__clwsReconnect.onStateChange(function (snapshot) {
            var nextState = snapshot && snapshot.state ? snapshot.state : "connected";
            wsDisconnected = nextState !== "connected";
            render();
            if (prevRcState !== "connected" && nextState === "connected") {
              refreshTree({ preserveActionError: true });
            }
            prevRcState = nextState;
          });
        }
        applyLayout(false);
        // Prefer the shared RTL font-sync helper so SIDEBAR=0 and SIDEBAR=1 share one refresh path.
        if (win && win.__clwsRtl && typeof win.__clwsRtl.refreshTerminalFonts === "function") {
          win.__clwsRtl.refreshTerminalFonts(win, doc, t);
        } else if (doc && doc.fonts && doc.fonts.ready && typeof doc.fonts.ready.then === "function") {
          // Standalone sidebar fallback: restore the stack, drop stale glyph atlases, then refit.
          doc.fonts.ready.then(function () {
            var t2 = getTerm();
            if (t2 && t2.options) {
              try { t2.options.fontFamily = TERMINAL_FONT_FAMILY; } catch (_err2) {}
            }
            try {
              if (t2 && typeof t2.clearTextureAtlas === "function") t2.clearTextureAtlas();
            } catch (_atlasErr) {}
            try {
              if (t2 && typeof t2.refresh === "function") t2.refresh(0, Math.max(0, (Number(t2.rows) || 1) - 1));
            } catch (_refreshErr) {}
            fitTerm();
          });
        }
        return;
      }
      if (termPolls++ < 50 && typeof setTimeoutFn === "function") {
        setTimeoutFn(waitForTerm, 100);
      }
    }
    waitForTerm();

    // Visibility-aware periodic refresh keeps multi-tab/CLI changes reflected.
    var setIntervalFn = scope.setInterval || (win && win.setInterval) || (typeof setInterval === "function" ? setInterval : null);
    var nowFn = typeof scope.now === "function" ? scope.now : function () { return Date.now(); };
    if ((!env || typeof scope.setInterval === "function") && typeof setIntervalFn === "function") {
      setIntervalFn(function () {
        if (wsDisconnected) {
          return;
        }
        if (doc.visibilityState !== "hidden") {
          refreshTree({ preserveActionError: true });
          return;
        }
        // Hidden tabs refresh every 10s only when alert polling is enabled.
        var notifyApi = win && win.__webShellNotify;
        if (!notifyApi || typeof notifyApi.isBackgroundPollWanted !== "function" || !notifyApi.isBackgroundPollWanted()) {
          return;
        }
        var nowMs = nowFn();
        if (nowMs - lastHiddenPollAt < 10000) {
          return;
        }
        lastHiddenPollAt = nowMs;
        refreshTree({ preserveActionError: true });
      }, POLL_INTERVAL_MS);
    }

    // Service-worker notification clicks ask the sidebar to focus a session/window.
    if (nav && nav.serviceWorker && typeof nav.serviceWorker.addEventListener === "function") {
      nav.serviceWorker.addEventListener("message", function (event) {
        var data = event && event.data;
        if (!data || data.type !== "clws-focus-target") {
          return;
        }
        if (typeof data.session !== "string" || !SESSION_NAME_RE.test(data.session)) {
          return;
        }
        var payload = { session: data.session };
        if (typeof data.window === "string" && data.window && WINDOW_ID_RE.test(data.window)) {
          payload.window_id = data.window;
        }
        switchTarget(payload);
      });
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
      get focusMode() {
        return focusMode;
      },
      get theme() {
        return currentTheme;
      },
      applyTree: applyTree,
      refreshTree: refreshTree,
      render: render,
      applyLayout: applyLayout,
      toggleCollapse: toggleCollapse,
      openDrawer: openDrawer,
      closeDrawer: closeDrawer,
      applyTheme: applyTheme,
      applyFocusMode: applyFocusMode,
      toggleFullscreenMode: toggleFullscreenMode,
      exitFocusAndFullscreen: exitFocusAndFullscreen,
      get pendingKillSession() {
        return pendingKillSession;
      },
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
      XTERM_DARK_THEME: XTERM_DARK_THEME,
      XTERM_LIGHT_THEME: XTERM_LIGHT_THEME,
      TERMINAL_FONT_FAMILY: TERMINAL_FONT_FAMILY,
      normalizeTheme: normalizeTheme,
    };
  } else {
    installSidebarLayer();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
