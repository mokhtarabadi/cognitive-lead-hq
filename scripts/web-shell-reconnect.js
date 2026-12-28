// Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
/**
 * Automatic two-tier WebSocket reconnect engine for the ttyd web shell.
 *
 * Works identically under BOTH WEB_SHELL_SIDEBAR=1 and WEB_SHELL_SIDEBAR=0 by
 * mounting its own floating status banner (#web-shell-reconnect-banner) and
 * exposing win.__clwsReconnect for optional sidebar integration.
 *
 * Security & hygiene invariants:
 * - Zero raw HTML assignment: all DOM nodes are created via createElement + textContent.
 * - Zero closing script literal anywhere in this file.
 * - Only wraps WebSocket URLs whose pathname ends with /ws.
 * - Strict activeSocket identity prevents stale sockets from triggering storms.
 */
(function (root) {
  "use strict";

  var GRACE_MS = 400;
  var BACKOFF_SCHEDULE_MS = [1000, 2000, 4000, 8000, 15000];
  var PROBE_TIMEOUT_MS = 4000;
  var TIER1_OPEN_WAIT_MS = 2500;
  var RELOAD_WINDOW_MS = 60000;
  var MAX_RELOADS_PER_WINDOW = 3;
  var STABLE_RESET_MS = 5000;
  var RECONNECTED_HIDE_MS = 2000;
  var OFFLINE_FALLBACK_MS = 15000;
  var RELOAD_GUARD_KEY = "clws_reload_guard_v1";

  /**
   * Return true when a WebSocket URL targets the ttyd /ws endpoint.
   */
  function isTerminalWsUrl(rawUrl) {
    if (typeof rawUrl !== "string" || !rawUrl) {
      return false;
    }
    return /\/ws(\?|$)/.test(rawUrl);
  }

  /**
   * Compute retry delay with optional bounded jitter (+/- 15%) around the schedule.
   */
  function computeBackoffMs(attempt, jitterEnabled, randomFn) {
    var idx = Math.max(0, Math.min(attempt - 1, BACKOFF_SCHEDULE_MS.length - 1));
    var base = BACKOFF_SCHEDULE_MS[idx];
    if (jitterEnabled === false) {
      return base;
    }
    var rand = typeof randomFn === "function" ? randomFn() : Math.random();
    var factor = 0.85 + Math.max(0, Math.min(1, rand)) * 0.3;
    return Math.round(base * factor);
  }

  /**
   * Read and prune recent reload timestamps inside RELOAD_WINDOW_MS from sessionStorage.
   */
  function readReloadHistory(storage, nowMs) {
    try {
      if (!storage || typeof storage.getItem !== "function") {
        return [];
      }
      var raw = storage.getItem(RELOAD_GUARD_KEY);
      if (!raw) {
        return [];
      }
      var parsed = JSON.parse(raw);
      if (!Array.isArray(parsed)) {
        return [];
      }
      var cutoff = nowMs - RELOAD_WINDOW_MS;
      return parsed.filter(function (ts) {
        return typeof ts === "number" && isFinite(ts) && ts >= cutoff && ts <= nowMs + 1000;
      });
    } catch (_err) {
      return [];
    }
  }

  /**
   * Persist recent reload timestamps into sessionStorage inside try/catch.
   */
  function writeReloadHistory(storage, list) {
    try {
      if (storage && typeof storage.setItem === "function") {
        storage.setItem(RELOAD_GUARD_KEY, JSON.stringify(list));
      }
    } catch (_err) {
      // Ignore storage quota or privacy-mode errors.
    }
  }

  /**
   * Clear reload guard history once the connection stays healthy past STABLE_RESET_MS.
   */
  function clearReloadHistory(storage) {
    try {
      if (storage && typeof storage.removeItem === "function") {
        storage.removeItem(RELOAD_GUARD_KEY);
      }
    } catch (_err) {
      // Ignore storage errors.
    }
  }

  /**
   * Dispatch synthetic Enter key events on xterm's hidden textarea so ttyd 1.7.7
   * triggers its built-in "Press Enter to Reconnect" handler without reloading.
   */
  function dispatchSyntheticEnter(win) {
    try {
      var term = win && win.term;
      var target = term && term.textarea;
      if (!target || typeof target.dispatchEvent !== "function") {
        return false;
      }
      var EventCtor = (win && win.KeyboardEvent) || (typeof KeyboardEvent === "function" ? KeyboardEvent : null);
      var types = ["keydown", "keypress", "keyup"];
      for (var i = 0; i < types.length; i++) {
        var init = {
          key: "Enter",
          code: "Enter",
          keyCode: 13,
          which: 13,
          bubbles: true,
          cancelable: true,
        };
        var ev = EventCtor ? new EventCtor(types[i], init) : { type: types[i], key: "Enter", code: "Enter", keyCode: 13, which: 13, bubbles: true, cancelable: true };
        target.dispatchEvent(ev);
      }
      return true;
    } catch (_err) {
      return false;
    }
  }

  /**
   * Create a testable two-tier WebSocket reconnect controller.
   */
  function createReconnectController(opts) {
    var options = opts || {};
    var win = options.window || (typeof window !== "undefined" ? window : null);
    var doc = options.document || (win && win.document) || (typeof document !== "undefined" ? document : null);
    var nav = options.navigator || (win && win.navigator) || (typeof navigator !== "undefined" ? navigator : null);
    var fetchFn = options.fetch || (win && typeof win.fetch === "function" ? win.fetch.bind(win) : (typeof fetch === "function" ? fetch : null));
    var setTimer = options.setTimeout || setTimeout;
    var clearTimer = options.clearTimeout || clearTimeout;
    var nowFn = options.now || function () { return Date.now(); };
    var storage = options.sessionStorage !== undefined ? options.sessionStorage : (win ? win.sessionStorage : null);
    var reloadFn = options.reload || function () {
      if (win && win.location && typeof win.location.reload === "function") {
        win.location.reload();
      }
    };
    var jitterEnabled = options.jitter !== undefined ? options.jitter : true;
    var tokenUrl = options.tokenUrl || "/token";
    var AbortCtor = options.AbortController || (win && win.AbortController) || (typeof AbortController === "function" ? AbortController : null);

    var state = "connected";
    var attempt = 0;
    var lastError = "";
    var activeSocket = null;
    var hadDisconnect = false;
    var pageUnloading = false;
    var destroyed = false;
    var graceTimer = null;
    var probeTimer = null;
    var tier1Timer = null;
    var stableTimer = null;
    var hideBannerTimer = null;
    var activeProbeAbort = null;
    var listeners = [];
    var bannerApi = null;

    function snapshot() {
      return {
        state: state,
        attempt: attempt,
        lastError: lastError,
        reconnectedNotice: state === "connected" && hideBannerTimer !== null,
      };
    }

    function notify() {
      var snap = snapshot();
      if (bannerApi && typeof bannerApi.update === "function") {
        bannerApi.update(snap);
      }
      for (var i = 0; i < listeners.length; i++) {
        try {
          listeners[i](snap);
        } catch (_err) {
          // Listener failures must never break reconnect state transitions.
        }
      }
    }

    function clearTier1Timer() {
      if (tier1Timer !== null) {
        clearTimer(tier1Timer);
        tier1Timer = null;
      }
    }

    function clearAllTimers() {
      if (graceTimer !== null) { clearTimer(graceTimer); graceTimer = null; }
      if (probeTimer !== null) { clearTimer(probeTimer); probeTimer = null; }
      clearTier1Timer();
      if (stableTimer !== null) { clearTimer(stableTimer); stableTimer = null; }
      if (hideBannerTimer !== null) { clearTimer(hideBannerTimer); hideBannerTimer = null; }
    }

    function abortInFlightProbe() {
      if (activeProbeAbort) {
        var controller = activeProbeAbort;
        activeProbeAbort = null;
        try {
          controller.abort();
        } catch (_err) {
          // Ignore abort errors.
        }
      }
    }

    function isSocketOpen(ws) {
      return Boolean(ws && ws.readyState === 1);
    }

    function isSocketConnecting(ws) {
      return Boolean(ws && ws.readyState === 0);
    }

    function isBrowserOffline() {
      return Boolean(nav && nav.onLine === false);
    }

    function scheduleProbe(delayMs) {
      if (pageUnloading || destroyed) return;
      if (probeTimer !== null) {
        clearTimer(probeTimer);
        probeTimer = null;
      }
      probeTimer = setTimer(function () {
        probeTimer = null;
        runProbe();
      }, Math.max(0, delayMs));
    }

    function executeTier2Reload() {
      if (pageUnloading || destroyed) return;
      var nowMs = nowFn();
      var history = readReloadHistory(storage, nowMs);
      if (history.length < MAX_RELOADS_PER_WINDOW) {
        history.push(nowMs);
        writeReloadHistory(storage, history);
        reloadFn();
        return;
      }
      state = "failed";
      lastError = "Auto-reconnect paused after repeated failures.";
      notify();
    }

    function startTier1Reconnect() {
      if (pageUnloading || destroyed) return;
      var sent = dispatchSyntheticEnter(win);
      if (!sent) {
        executeTier2Reload();
        return;
      }
      clearTier1Timer();
      tier1Timer = setTimer(function () {
        tier1Timer = null;
        if (
          state === "offline" ||
          state === "auth_required" ||
          activeProbeAbort !== null ||
          isSocketOpen(activeSocket)
        ) {
          return;
        }
        executeTier2Reload();
      }, TIER1_OPEN_WAIT_MS);
    }

    function runProbe() {
      if (pageUnloading || destroyed) return;
      clearTier1Timer();
      if (isSocketOpen(activeSocket)) {
        return;
      }
      if (!fetchFn) {
        executeTier2Reload();
        return;
      }
      abortInFlightProbe();
      var abortCtrl = AbortCtor ? new AbortCtor() : null;
      activeProbeAbort = abortCtrl;
      var timeoutId = setTimer(function () {
        if (abortCtrl) {
          try { abortCtrl.abort(); } catch (_err) {}
        }
      }, PROBE_TIMEOUT_MS);

      var fetchOpts = {
        method: "GET",
        credentials: "same-origin",
        cache: "no-store",
      };
      if (abortCtrl && abortCtrl.signal) {
        fetchOpts.signal = abortCtrl.signal;
      }

      Promise.resolve()
        .then(function () {
          return fetchFn(tokenUrl, fetchOpts);
        })
        .then(function (resp) {
          clearTimer(timeoutId);
          // Ignore superseded probe completions.
          if (activeProbeAbort !== abortCtrl || pageUnloading || destroyed) {
            return;
          }
          activeProbeAbort = null;
          if (!resp) {
            throw new Error("Empty probe response");
          }
          if (resp.status === 401 || resp.status === 403) {
            clearAllTimers();
            state = "auth_required";
            lastError = "Session authentication required — reload to sign in.";
            notify();
            return;
          }
          if (!resp.ok) {
            attempt += 1;
            lastError = "Server returned HTTP " + resp.status;
            state = isBrowserOffline() ? "offline" : "reconnecting";
            notify();
            scheduleProbe(
              isBrowserOffline()
                ? OFFLINE_FALLBACK_MS
                : computeBackoffMs(attempt, jitterEnabled, options.random)
            );
            return;
          }
          lastError = "";
          startTier1Reconnect();
        })
        .catch(function (err) {
          clearTimer(timeoutId);
          if (activeProbeAbort !== abortCtrl || pageUnloading || destroyed) {
            return;
          }
          activeProbeAbort = null;
          attempt += 1;
          lastError = (err && err.message) ? String(err.message) : "Network error";
          state = isBrowserOffline() ? "offline" : "reconnecting";
          notify();
          scheduleProbe(
            isBrowserOffline()
              ? OFFLINE_FALLBACK_MS
              : computeBackoffMs(attempt, jitterEnabled, options.random)
          );
        });
    }

    function beginReconnectAfterGrace() {
      if (pageUnloading || destroyed) return;
      if (isSocketOpen(activeSocket) || isSocketConnecting(activeSocket)) {
        return;
      }
      if (state === "auth_required") {
        return;
      }
      hadDisconnect = true;
      state = isBrowserOffline() ? "offline" : "reconnecting";
      notify();
      if (isBrowserOffline()) {
        scheduleProbe(OFFLINE_FALLBACK_MS);
      } else {
        runProbe();
      }
    }

    function scheduleGraceCheck() {
      if (pageUnloading || destroyed) return;
      if (graceTimer !== null) {
        clearTimer(graceTimer);
      }
      graceTimer = setTimer(function () {
        graceTimer = null;
        beginReconnectAfterGrace();
      }, GRACE_MS);
    }

    function handleSocketCreate(ws) {
      activeSocket = ws;
    }

    function handleSocketOpen(ws) {
      if (ws !== activeSocket || destroyed) {
        return;
      }
      if (graceTimer !== null) { clearTimer(graceTimer); graceTimer = null; }
      if (probeTimer !== null) { clearTimer(probeTimer); probeTimer = null; }
      if (tier1Timer !== null) { clearTimer(tier1Timer); tier1Timer = null; }
      abortInFlightProbe();
      attempt = 0;
      lastError = "";
      state = "connected";

      if (hadDisconnect) {
        hadDisconnect = false;
        if (hideBannerTimer !== null) { clearTimer(hideBannerTimer); }
        hideBannerTimer = setTimer(function () {
          hideBannerTimer = null;
          notify();
        }, RECONNECTED_HIDE_MS);
        if (win && win.term && typeof win.term.fit === "function") {
          try { win.term.fit(); } catch (_err) {}
        }
      }

      if (stableTimer !== null) { clearTimer(stableTimer); }
      stableTimer = setTimer(function () {
        stableTimer = null;
        if (state === "connected") {
          clearReloadHistory(storage);
        }
      }, STABLE_RESET_MS);
      notify();
    }

    function handleSocketClose(ws) {
      // Ignore close events emitted by superseded sockets.
      if (ws !== activeSocket || pageUnloading || destroyed) {
        return;
      }
      clearTier1Timer();
      scheduleGraceCheck();
    }

    function handleSocketError(ws) {
      if (ws !== activeSocket || pageUnloading || destroyed) {
        return;
      }
      if (!isSocketOpen(ws)) {
        scheduleGraceCheck();
      }
    }

    function triggerNow() {
      if (pageUnloading || destroyed || state === "auth_required") {
        return;
      }
      if (isSocketOpen(activeSocket)) {
        return;
      }
      if (graceTimer !== null) { clearTimer(graceTimer); graceTimer = null; }
      if (probeTimer !== null) { clearTimer(probeTimer); probeTimer = null; }
      if (tier1Timer !== null) { clearTimer(tier1Timer); tier1Timer = null; }
      state = isBrowserOffline() ? "offline" : "reconnecting";
      notify();
      runProbe();
    }

    function reloadNow() {
      if (pageUnloading || destroyed) return;
      reloadFn();
    }

    function handleOffline() {
      if (pageUnloading || destroyed || isSocketOpen(activeSocket)) return;
      if (state === "connected" || state === "auth_required") return;
      clearTier1Timer();
      state = "offline";
      notify();
      scheduleProbe(OFFLINE_FALLBACK_MS);
    }

    function handleOnline() {
      if (pageUnloading || destroyed || isSocketOpen(activeSocket)) return;
      if (state === "reconnecting" || state === "offline") {
        attempt = 0;
        triggerNow();
      }
    }

    function handleVisibilityOrFocus() {
      if (pageUnloading || destroyed || isSocketOpen(activeSocket)) return;
      if (doc && doc.hidden) return;
      if (state === "reconnecting" || state === "offline") {
        triggerNow();
      }
    }

    function handlePageUnload() {
      pageUnloading = true;
      abortInFlightProbe();
      clearAllTimers();
    }

    function onStateChange(fn) {
      if (typeof fn !== "function") {
        return function () {};
      }
      listeners.push(fn);
      return function () {
        listeners = listeners.filter(function (item) { return item !== fn; });
      };
    }

    function attachBanner(api) {
      bannerApi = api;
      if (bannerApi && typeof bannerApi.update === "function") {
        bannerApi.update(snapshot());
      }
    }

    function destroy() {
      destroyed = true;
      abortInFlightProbe();
      clearAllTimers();
      listeners = [];
    }

    return {
      getState: snapshot,
      handleSocketCreate: handleSocketCreate,
      handleSocketOpen: handleSocketOpen,
      handleSocketClose: handleSocketClose,
      handleSocketError: handleSocketError,
      triggerNow: triggerNow,
      reloadNow: reloadNow,
      handleOffline: handleOffline,
      handleOnline: handleOnline,
      handleVisibilityOrFocus: handleVisibilityOrFocus,
      handlePageUnload: handlePageUnload,
      onStateChange: onStateChange,
      attachBanner: attachBanner,
      destroy: destroy,
    };
  }

  /**
   * Wrap win.WebSocket strictly for /ws terminal sockets, preserving static constants.
   */
  function installWebSocketProxy(win, controller) {
    if (!win || typeof win.WebSocket !== "function") {
      return;
    }
    var NativeWebSocket = win.WebSocket;
    function ReconnectWebSocketProxy(url, protocols) {
      var ws = protocols !== undefined
        ? new NativeWebSocket(url, protocols)
        : new NativeWebSocket(url);
      if (isTerminalWsUrl(String(url || ""))) {
        controller.handleSocketCreate(ws);
        ws.addEventListener("open", function () {
          controller.handleSocketOpen(ws);
        });
        ws.addEventListener("close", function () {
          controller.handleSocketClose(ws);
        });
        ws.addEventListener("error", function () {
          controller.handleSocketError(ws);
        });
      }
      return ws;
    }
    ReconnectWebSocketProxy.prototype = NativeWebSocket.prototype;
    ReconnectWebSocketProxy.CONNECTING = NativeWebSocket.CONNECTING;
    ReconnectWebSocketProxy.OPEN = NativeWebSocket.OPEN;
    ReconnectWebSocketProxy.CLOSING = NativeWebSocket.CLOSING;
    ReconnectWebSocketProxy.CLOSED = NativeWebSocket.CLOSED;
    win.WebSocket = ReconnectWebSocketProxy;
  }

  /**
   * Build the standalone floating reconnect banner (#web-shell-reconnect-banner).
   * Uses DOM APIs + textContent only (zero raw HTML assignment) and DESIGN.md --gd-* tokens.
   */
  function mountBanner(doc, controller) {
    if (!doc || typeof doc.createElement !== "function" || !doc.body) {
      return null;
    }
    if (!doc.getElementById("clws-reconnect-style")) {
      var style = doc.createElement("style");
      style.id = "clws-reconnect-style";
      style.textContent =
        "#web-shell-reconnect-banner{position:fixed;top:12px;left:50%;transform:translateX(-50%);z-index:2147483647;" +
        "display:flex;align-items:center;gap:10px;padding:8px 14px;border-radius:999px;" +
        "background:var(--gd-raised,#1b2430);color:var(--gd-text,#e6ebf2);" +
        "border:1px solid var(--gd-warning,#fbbf24);box-shadow:0 8px 24px rgba(0,0,0,0.4);" +
        "font:500 14px/1.35 var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif);max-width:calc(100vw - 24px)}" +
        "#web-shell-reconnect-banner[hidden]{display:none}" +
        "#web-shell-reconnect-banner[data-state=auth_required],#web-shell-reconnect-banner[data-state=failed]{border-color:var(--gd-danger,#f87171)}" +
        "#web-shell-reconnect-banner[data-state=connected]{border-color:var(--gd-success,#34d399)}" +
        "#web-shell-reconnect-banner button{min-height:36px;padding:4px 10px;border-radius:6px;" +
        "background:var(--gd-surface,#141a23);color:var(--gd-text,#e6ebf2);border:1px solid var(--gd-border,#263141);" +
        "font:inherit;font-size:13px;cursor:pointer}" +
        "#web-shell-reconnect-banner button:hover{border-color:var(--gd-accent,#5eead4);color:var(--gd-accent,#5eead4)}" +
        "#web-shell-reconnect-banner button:focus-visible{outline:2px solid var(--gd-accent,#5eead4);outline-offset:2px}" +
        ".clws-sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}" +
        "@media (pointer:coarse){#web-shell-reconnect-banner button{min-height:44px}}";
      if (doc.head && typeof doc.head.appendChild === "function") {
        doc.head.appendChild(style);
      } else {
        doc.body.appendChild(style);
      }
    }

    var banner = doc.getElementById("web-shell-reconnect-banner");
    if (!banner) {
      banner = doc.createElement("div");
      banner.id = "web-shell-reconnect-banner";
      banner.setAttribute("role", "status");
      banner.setAttribute("aria-live", "polite");
      banner.hidden = true;

      var textEl = doc.createElement("span");
      textEl.id = "web-shell-reconnect-text";
      textEl.setAttribute("dir", "auto");
      var retryBtn = doc.createElement("button");
      retryBtn.id = "web-shell-reconnect-retry";
      retryBtn.type = "button";
      retryBtn.setAttribute("aria-label", "Retry now");
      retryBtn.setAttribute("title", "Retry now");
      var retryIcon = doc.createElement("i");
      retryIcon.className = "bi bi-arrow-repeat";
      retryIcon.setAttribute("aria-hidden", "true");
      var retrySr = doc.createElement("span");
      retrySr.className = "clws-sr-only";
      retrySr.textContent = "Retry now";
      retryBtn.appendChild(retryIcon);
      retryBtn.appendChild(retrySr);
      retryBtn.addEventListener("click", function () {
        controller.triggerNow();
      });
      var reloadBtn = doc.createElement("button");
      reloadBtn.id = "web-shell-reconnect-reload";
      reloadBtn.type = "button";
      reloadBtn.setAttribute("aria-label", "Reload page");
      reloadBtn.setAttribute("title", "Reload page");
      var reloadIcon = doc.createElement("i");
      reloadIcon.className = "bi bi-arrow-clockwise";
      reloadIcon.setAttribute("aria-hidden", "true");
      var reloadSr = doc.createElement("span");
      reloadSr.className = "clws-sr-only";
      reloadSr.textContent = "Reload";
      reloadBtn.appendChild(reloadIcon);
      reloadBtn.appendChild(reloadSr);
      reloadBtn.addEventListener("click", function () {
        controller.reloadNow();
      });

      banner.appendChild(textEl);
      banner.appendChild(retryBtn);
      banner.appendChild(reloadBtn);
      doc.body.appendChild(banner);
    }

    return {
      update: function (snap) {
        var st = snap.state;
        var textNode = doc.getElementById("web-shell-reconnect-text");
        var retryBtnEl = doc.getElementById("web-shell-reconnect-retry");
        var reloadBtnEl = doc.getElementById("web-shell-reconnect-reload");
        banner.setAttribute("data-state", st);
        if (st === "connected") {
          if (snap.reconnectedNotice) {
            banner.hidden = false;
            if (textNode) textNode.textContent = "Reconnected";
            if (retryBtnEl) retryBtnEl.hidden = true;
            if (reloadBtnEl) reloadBtnEl.hidden = true;
          } else {
            banner.hidden = true;
          }
          return;
        }
        banner.hidden = false;
        if (reloadBtnEl) reloadBtnEl.hidden = false;
        if (st === "offline") {
          if (textNode) textNode.textContent = "Offline — waiting for network...";
          if (retryBtnEl) retryBtnEl.hidden = false;
        } else if (st === "auth_required") {
          if (textNode) textNode.textContent = "Session authentication required — reload to sign in";
          if (retryBtnEl) retryBtnEl.hidden = true;
        } else if (st === "failed") {
          if (textNode) textNode.textContent = "Auto-reconnect paused after repeated failures";
          if (retryBtnEl) retryBtnEl.hidden = false;
        } else {
          if (textNode) {
            textNode.textContent = snap.attempt > 0
              ? "Reconnecting (attempt " + snap.attempt + ")..."
              : "Connection lost — reconnecting...";
          }
          if (retryBtnEl) retryBtnEl.hidden = false;
        }
      },
    };
  }

  function installReconnectLayer() {
    if (typeof window === "undefined" || typeof document === "undefined") {
      return;
    }
    var controller = createReconnectController({
      window: window,
      document: document,
      navigator: typeof navigator !== "undefined" ? navigator : null,
    });
    installWebSocketProxy(window, controller);
    window.__clwsReconnect = {
      getState: controller.getState,
      triggerNow: controller.triggerNow,
      reloadNow: controller.reloadNow,
      onStateChange: controller.onStateChange,
      destroy: controller.destroy,
    };

    window.addEventListener("beforeunload", controller.handlePageUnload);
    window.addEventListener("pagehide", controller.handlePageUnload);
    window.addEventListener("offline", controller.handleOffline);
    window.addEventListener("online", controller.handleOnline);
    window.addEventListener("focus", controller.handleVisibilityOrFocus);
    document.addEventListener("visibilitychange", controller.handleVisibilityOrFocus);

    function initBanner() {
      var api = mountBanner(document, controller);
      if (api) controller.attachBanner(api);
    }
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", initBanner);
    } else {
      initBanner();
    }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      GRACE_MS: GRACE_MS,
      BACKOFF_SCHEDULE_MS: BACKOFF_SCHEDULE_MS,
      PROBE_TIMEOUT_MS: PROBE_TIMEOUT_MS,
      TIER1_OPEN_WAIT_MS: TIER1_OPEN_WAIT_MS,
      RELOAD_WINDOW_MS: RELOAD_WINDOW_MS,
      MAX_RELOADS_PER_WINDOW: MAX_RELOADS_PER_WINDOW,
      STABLE_RESET_MS: STABLE_RESET_MS,
      RELOAD_GUARD_KEY: RELOAD_GUARD_KEY,
      isTerminalWsUrl: isTerminalWsUrl,
      computeBackoffMs: computeBackoffMs,
      dispatchSyntheticEnter: dispatchSyntheticEnter,
      createReconnectController: createReconnectController,
      installWebSocketProxy: installWebSocketProxy,
      mountBanner: mountBanner,
    };
  } else {
    installReconnectLayer();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
