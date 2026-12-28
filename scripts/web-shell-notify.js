// Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
/**
 * Browser notification engine for the Cognitive Lead web shell.
 *
 * Parses active-pane OSC 9 / OSC 777 / OSC 99 / BEL from ttyd OUTPUT frames,
 * unwraps one level of tmux DCS passthrough, and delivers opt-in notifications
 * through a zero-cache service worker or the Notification constructor.
 *
 * Security invariants:
 * - Never include a literal closing script tag in this file.
 * - UI is built with createElement, textContent, and setAttribute only.
 * - Notification permission is requested only from an explicit button click.
 * - OSC payloads above 4 KiB are dropped without treating the terminator as BEL.
 */
(function (root) {
  "use strict";

  /** ttyd OUTPUT frame command byte. */
  var TTYD_CMD_OUTPUT = 0x30;
  /** Maximum OSC payload bytes kept before the sequence is dropped. */
  var DEFAULT_MAX_BYTES = 4096;
  /** Per-source notification cooldown. */
  var COOLDOWN_MS = 3000;
  /** localStorage key for alert settings. */
  var SETTINGS_KEY = "clws_notify_settings";
  /** Maximum buffered OSC 99 identities. */
  var MAX_OSC99_IDS = 16;

  var STATE_IDLE = 0;
  var STATE_ESC = 1;
  var STATE_CSI = 2;
  var STATE_DCS_HEAD = 3;
  var STATE_DCS_TMUX = 4;
  var STATE_DCS_TMUX_ESC = 5;
  var STATE_DCS_SKIP = 6;
  var STATE_DCS_SKIP_ESC = 7;
  var STATE_OSC = 8;
  var STATE_OSC_ESC = 9;
  var STATE_OSC_DROP = 10;
  var STATE_OSC_DROP_ESC = 11;

  /**
   * Strip C0/C1 control characters and cap length.
   *
   * @param {string} text Raw notification text.
   * @param {number} maxLen Maximum returned length.
   * @returns {string}
   */
  function sanitizeNotifyText(text, maxLen) {
    var raw = typeof text === "string" ? text : "";
    var out = "";
    for (var i = 0; i < raw.length; i++) {
      var code = raw.charCodeAt(i);
      if (code < 32 || code === 127) {
        continue;
      }
      out += raw.charAt(i);
      if (out.length >= maxLen) {
        break;
      }
    }
    return out;
  }

  /**
   * Decode standard base64 into a UTF-8 string. Invalid input returns "".
   *
   * @param {string} b64 Base64 text.
   * @returns {string}
   */
  function decodeBase64Utf8(b64) {
    try {
      if (typeof Buffer !== "undefined") {
        return Buffer.from(String(b64), "base64").toString("utf8");
      }
      var binary = atob(String(b64));
      var bytes = new Uint8Array(binary.length);
      for (var i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i);
      }
      if (typeof TextDecoder !== "undefined") {
        return new TextDecoder("utf-8").decode(bytes);
      }
      return binary;
    } catch (_err) {
      return "";
    }
  }

  /**
   * Parse one completed OSC payload (without the leading ESC ] or terminator).
   *
   * @param {string} payload OSC body such as "9;Build finished".
   * @param {object} osc99State Mutable OSC 99 assembly map.
   * @returns {{title: string, body: string, source: string} | null}
   */
  function parseOscPayload(payload, osc99State) {
    var text = typeof payload === "string" ? payload : "";
    var state = osc99State || { ids: {}, order: [] };

    // OSC 9 desktop notification. OSC 9;4 is a progress report, not an alert.
    if (text === "9" || text.indexOf("9;") === 0) {
      var osc9 = text.slice(2);
      if (osc9 === "4" || osc9.indexOf("4;") === 0) {
        return null;
      }
      var body9 = sanitizeNotifyText(osc9, 180);
      if (!body9) {
        return null;
      }
      return { title: "Terminal", body: body9, source: "osc9" };
    }

    // OSC 777 notify;title;body
    if (text.indexOf("777;notify;") === 0) {
      var rest777 = text.slice("777;notify;".length);
      var splitAt = rest777.indexOf(";");
      var title777 = splitAt === -1 ? rest777 : rest777.slice(0, splitAt);
      var body777 = splitAt === -1 ? "" : rest777.slice(splitAt + 1);
      title777 = sanitizeNotifyText(title777, 80) || "Terminal";
      body777 = sanitizeNotifyText(body777, 180);
      return { title: title777, body: body777, source: "osc777" };
    }

    // OSC 99 kitty notification protocol. A lone "?" payload is a capability probe.
    if (text.indexOf("99;") === 0 || text === "99") {
      var rest99 = text.slice(3);
      var semi = rest99.indexOf(";");
      var meta = semi === -1 ? rest99 : rest99.slice(0, semi);
      var part = semi === -1 ? "" : rest99.slice(semi + 1);
      if (part === "?" || meta === "?" || rest99 === "?") {
        return null;
      }
      var fields = {};
      meta.split(":").forEach(function (pair) {
        var eq = pair.indexOf("=");
        if (eq === -1) {
          return;
        }
        fields[pair.slice(0, eq)] = pair.slice(eq + 1);
      });
      var ident = fields.i || "default";
      if (!state.ids[ident]) {
        if (state.order.length >= MAX_OSC99_IDS) {
          var dropped = state.order.shift();
          delete state.ids[dropped];
        }
        state.ids[ident] = { title: "", body: "" };
        state.order.push(ident);
      }
      var decoded = fields.e === "1" ? decodeBase64Utf8(part) : part;
      if (fields.e === "1" && !decoded && part) {
        return null;
      }
      if (fields.p === "body") {
        state.ids[ident].body = decoded;
      } else {
        state.ids[ident].title = decoded;
      }
      // d=0 means more parts are coming. Any other completion emits once.
      if (fields.d === "0") {
        return null;
      }
      var assembled = state.ids[ident];
      delete state.ids[ident];
      state.order = state.order.filter(function (item) {
        return item !== ident;
      });
      var title99 = sanitizeNotifyText(assembled.title, 80) || "Terminal";
      var body99 = sanitizeNotifyText(assembled.body, 180);
      if (!assembled.title && !assembled.body) {
        return null;
      }
      return { title: title99, body: body99 || title99, source: "osc99:" + ident };
    }

    return null;
  }

  /**
   * Create a streaming OSC/BEL parser.
   *
   * @param {{onNotify?: Function, maxBytes?: number}} [options]
   * @returns {{feed: Function, reset: Function}}
   */
  function createNotifyParser(options) {
    var opts = options || {};
    var maxBytes = typeof opts.maxBytes === "number" ? opts.maxBytes : DEFAULT_MAX_BYTES;
    var onNotify = typeof opts.onNotify === "function" ? opts.onNotify : function () {};
    var state = STATE_IDLE;
    var oscBytes = [];
    var dcsHead = "";
    var dcsBytes = 0;
    var osc99State = { ids: {}, order: [] };
    var depth = 0;
    var innerState = STATE_IDLE;

    /** Clear inner OSC state so a truncated DCS cannot leak into the next envelope. */
    function resetDcsInner() {
      innerState = STATE_IDLE;
      oscBytes = [];
      dcsBytes = 0;
      depth = 0;
    }

    function emit(note) {
      if (note) {
        onNotify(note);
      }
    }

    function finishOsc() {
      var payload = "";
      for (var i = 0; i < oscBytes.length; i++) {
        payload += String.fromCharCode(oscBytes[i]);
      }
      // OSC bodies are UTF-8. Re-decode when the bytes are not plain Latin-1.
      try {
        if (typeof TextDecoder !== "undefined") {
          payload = new TextDecoder("utf-8").decode(Uint8Array.from(oscBytes));
        }
      } catch (_err) {}
      oscBytes = [];
      state = STATE_IDLE;
      emit(parseOscPayload(payload, osc99State));
    }

    function feedByte(b) {
      if (state === STATE_IDLE) {
        if (b === 0x1b) {
          state = STATE_ESC;
          return;
        }
        if (b === 0x07) {
          emit({ title: "Terminal", body: "Bell", source: "bel" });
        }
        return;
      }

      if (state === STATE_ESC) {
        if (b === 0x5d) {
          // ESC ]
          oscBytes = [];
          state = STATE_OSC;
          return;
        }
        if (b === 0x5b) {
          // ESC [
          state = STATE_CSI;
          return;
        }
        if (b === 0x50) {
          // ESC P starts DCS. Only depth 0 unwraps tmux passthrough.
          dcsHead = "";
          state = depth === 0 ? STATE_DCS_HEAD : STATE_DCS_SKIP;
          return;
        }
        if (b === 0x1b) {
          state = STATE_ESC;
          return;
        }
        state = STATE_IDLE;
        if (b === 0x07) {
          emit({ title: "Terminal", body: "Bell", source: "bel" });
        }
        return;
      }

      if (state === STATE_CSI) {
        // CSI ends on a final byte in 0x40..0x7E.
        if (b >= 0x40 && b <= 0x7e) {
          state = STATE_IDLE;
        } else if (b === 0x1b) {
          state = STATE_ESC;
        }
        return;
      }

      if (state === STATE_DCS_HEAD) {
        // Empty DCS (`ESC P ESC \\`) must terminate instead of stalling in skip.
        if (b === 0x1b) {
          state = STATE_DCS_SKIP_ESC;
          return;
        }
        dcsHead += String.fromCharCode(b);
        if ("tmux;".indexOf(dcsHead) === 0) {
          if (dcsHead === "tmux;") {
            resetDcsInner();
            state = STATE_DCS_TMUX;
            depth = 1;
          }
          return;
        }
        state = STATE_DCS_SKIP;
        return;
      }

      if (state === STATE_DCS_TMUX) {
        if (b === 0x1b) {
          state = STATE_DCS_TMUX_ESC;
          return;
        }
        dcsBytes += 1;
        if (dcsBytes > maxBytes + 256) {
          // Reset inner state and depth=0 so future tmux DCS envelopes still unwrap.
          resetDcsInner();
          state = STATE_DCS_SKIP;
          return;
        }
        // Unescaped payload bytes, including BEL, re-enter the protocol FSM.
        feedProtocol(b);
        state = STATE_DCS_TMUX;
        return;
      }

      if (state === STATE_DCS_TMUX_ESC) {
        if (b === 0x1b) {
          // Doubled ESC inside tmux passthrough becomes one ESC for the inner stream.
          feedProtocol(0x1b);
          state = STATE_DCS_TMUX;
          return;
        }
        if (b === 0x5c) {
          // ST ends the DCS wrapper. Drop any unfinished inner OSC.
          resetDcsInner();
          state = STATE_IDLE;
          return;
        }
        feedProtocol(0x1b);
        state = STATE_DCS_TMUX;
        feedByte(b);
        return;
      }

      if (state === STATE_DCS_SKIP) {
        if (b === 0x1b) {
          state = STATE_DCS_SKIP_ESC;
        } else if (b === 0x07) {
          state = STATE_IDLE;
        }
        return;
      }

      if (state === STATE_DCS_SKIP_ESC) {
        state = b === 0x5c ? STATE_IDLE : STATE_DCS_SKIP;
        return;
      }

      if (state === STATE_OSC) {
        if (b === 0x07) {
          finishOsc();
          return;
        }
        if (b === 0x1b) {
          state = STATE_OSC_ESC;
          return;
        }
        if (oscBytes.length >= maxBytes) {
          // Overflow: consume through the terminator and never leak BEL.
          oscBytes = [];
          state = STATE_OSC_DROP;
          return;
        }
        oscBytes.push(b);
        return;
      }

      if (state === STATE_OSC_ESC) {
        if (b === 0x5c) {
          finishOsc();
          return;
        }
        if (b === 0x07) {
          finishOsc();
          return;
        }
        // Not ST: keep the ESC as payload if it still fits, else drop.
        if (oscBytes.length + 1 >= maxBytes) {
          oscBytes = [];
          state = STATE_OSC_DROP;
          return;
        }
        oscBytes.push(0x1b);
        state = STATE_OSC;
        feedByte(b);
        return;
      }

      if (state === STATE_OSC_DROP) {
        if (b === 0x07) {
          state = STATE_IDLE;
          return;
        }
        if (b === 0x1b) {
          state = STATE_OSC_DROP_ESC;
        }
        return;
      }

      if (state === STATE_OSC_DROP_ESC) {
        if (b === 0x5c || b === 0x07) {
          state = STATE_IDLE;
          return;
        }
        state = STATE_OSC_DROP;
      }
    }

    /**
     * Feed one protocol byte while a tmux DCS unwrap is active.
     * The outer DCS states stay in control; this only runs the inner OSC/BEL FSM.
     */
    function feedProtocol(b) {
      var savedDepth = depth;
      depth = 1;
      // Inner stream uses the same state machine, but DCS unwrap is disabled via depth.
      var previous = state;
      // Protocol states that belong to the inner stream are IDLE/ESC/CSI/OSC*.
      if (
        previous === STATE_DCS_TMUX ||
        previous === STATE_DCS_TMUX_ESC ||
        previous === STATE_DCS_HEAD
      ) {
        state = innerState;
      }
      feedByte(b);
      innerState = state;
      state = previous === STATE_DCS_TMUX_ESC ? STATE_DCS_TMUX_ESC : STATE_DCS_TMUX;
      depth = savedDepth;
    }

    return {
      /**
       * Feed a byte chunk. Strings are treated as Latin-1 terminal bytes.
       *
       * @param {Uint8Array|Buffer|string|number[]} chunk
       */
      feed: function (chunk) {
        if (chunk == null) {
          return;
        }
        var bytes;
        if (typeof chunk === "string") {
          bytes = [];
          for (var i = 0; i < chunk.length; i++) {
            bytes.push(chunk.charCodeAt(i) & 0xff);
          }
        } else {
          bytes = chunk;
        }
        for (var j = 0; j < bytes.length; j++) {
          feedByte(bytes[j] & 0xff);
        }
      },
      /** Reset parser state without emitting. */
      reset: function () {
        state = STATE_IDLE;
        resetDcsInner();
        dcsHead = "";
        osc99State = { ids: {}, order: [] };
      },
    };
  }

  /**
   * Feed one ttyd WebSocket frame into a notify parser when it is an OUTPUT frame.
   *
   * @param {ArrayBuffer|Uint8Array} frame
   * @param {{feed: Function}} parser
   * @returns {boolean}
   */
  function handleTtydNotifyFrame(frame, parser) {
    if (!frame || !parser) {
      return false;
    }
    var view = frame instanceof Uint8Array ? frame : new Uint8Array(frame);
    if (view.length <= 1 || view[0] !== TTYD_CMD_OUTPUT) {
      return false;
    }
    parser.feed(view.subarray(1));
    return true;
  }

  /**
   * Read persisted alert settings, filling defaults for missing keys.
   *
   * @param {Storage|null} storage
   * @returns {{enabled: boolean, unfocusedOnly: boolean, includeBel: boolean, sound: boolean}}
   */
  function readSettings(storage) {
    var defaults = { enabled: false, unfocusedOnly: true, includeBel: true, sound: false };
    if (!storage || typeof storage.getItem !== "function") {
      return defaults;
    }
    try {
      var raw = storage.getItem(SETTINGS_KEY);
      if (!raw) {
        return defaults;
      }
      var parsed = JSON.parse(raw);
      return {
        enabled: !!parsed.enabled,
        unfocusedOnly: parsed.unfocusedOnly !== false,
        includeBel: parsed.includeBel !== false,
        sound: !!parsed.sound,
      };
    } catch (_err) {
      return defaults;
    }
  }

  /**
   * Install the notification controller into a browser-like environment.
   *
   * @param {object} [env] Optional test doubles.
   * @returns {object|null}
   */
  function installWebShellNotify(env) {
    var scope = env || {};
    var win = scope.window || (typeof window !== "undefined" ? window : null);
    var doc = scope.document || (win && win.document) || (typeof document !== "undefined" ? document : null);
    if (!win && !doc) {
      return null;
    }
    if (!env && win && win.__webShellNotifyInstalled) {
      return win.__webShellNotify || null;
    }

    var nav = scope.navigator || (win && win.navigator) || (typeof navigator !== "undefined" ? navigator : null);
    var storage = scope.localStorage || (win && win.localStorage) || null;
    var nowFn = typeof scope.now === "function" ? scope.now : function () { return Date.now(); };
    var settings = readSettings(storage);
    var swReg = null;
    var unread = 0;
    var baseTitle = doc && typeof doc.title === "string" ? doc.title : "Web Shell";
    var lastBySource = {};
    var popover = null;
    var triggerEl = null;

    function persist() {
      if (!storage || typeof storage.setItem !== "function") {
        return;
      }
      try {
        storage.setItem(SETTINGS_KEY, JSON.stringify(settings));
      } catch (_err) {}
    }

    function notificationApi() {
      if (scope.window && Object.prototype.hasOwnProperty.call(scope, "window")) {
        return win ? win.Notification : undefined;
      }
      return (win && win.Notification) || (typeof Notification !== "undefined" ? Notification : undefined);
    }

    function permissionState() {
      var N = notificationApi();
      if (!N || typeof N.requestPermission !== "function") {
        return "unsupported";
      }
      var value = N.permission || "default";
      if (value === "granted" || value === "denied" || value === "default") {
        return value;
      }
      return "default";
    }

    function tabHidden() {
      if (!doc) {
        return false;
      }
      if (doc.hidden === true || doc.visibilityState === "hidden") {
        return true;
      }
      if (typeof doc.hasFocus === "function") {
        try {
          return !doc.hasFocus();
        } catch (_err) {
          return false;
        }
      }
      return false;
    }

    function setTitleBadge() {
      if (!doc) {
        return;
      }
      if (unread > 0 && tabHidden()) {
        doc.title = "(" + unread + ") " + baseTitle.replace(/^\(\d+\)\s*/, "");
      }
    }

    function clearTitleBadge() {
      if (!doc) {
        return;
      }
      unread = 0;
      doc.title = baseTitle.replace(/^\(\d+\)\s*/, "");
    }

    function playChime() {
      if (!settings.sound) {
        return;
      }
      try {
        var Ctx = (win && (win.AudioContext || win.webkitAudioContext)) || null;
        if (!Ctx) {
          return;
        }
        var ctx = new Ctx();
        var osc = ctx.createOscillator();
        var gain = ctx.createGain();
        osc.frequency.value = 440;
        gain.gain.value = 0.03;
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start();
        osc.frequency.setValueAtTime(880, ctx.currentTime + 0.08);
        osc.stop(ctx.currentTime + 0.16);
      } catch (_err) {}
    }

    function deliver(note) {
      var force = !!(note && note.force);
      if (!note || (!force && !settings.enabled)) {
        return;
      }
      if (note.source === "bel" && !settings.includeBel) {
        return;
      }
      if (!force && settings.unfocusedOnly && !tabHidden()) {
        return;
      }
      var stamp = nowFn();
      var source = note.source || "unknown";
      if (!force && lastBySource[source] && stamp - lastBySource[source] < COOLDOWN_MS) {
        return;
      }
      lastBySource[source] = stamp;

      var title = sanitizeNotifyText(note.title, 80) || "Terminal";
      var body = sanitizeNotifyText(note.body, 180);
      var payload = { body: body, tag: "clws-" + source, data: note.data || {} };

      var delivered = false;
      // Never call the worker or constructor unless the browser already granted permission.
      if (permissionState() === "granted" && swReg && typeof swReg.showNotification === "function") {
        try {
          Promise.resolve(swReg.showNotification(title, payload)).catch(function () {});
          delivered = true;
        } catch (_err) {}
      }
      if (!delivered) {
        var N = notificationApi();
        if (N && permissionState() === "granted") {
          try {
            new N(title, { body: body, tag: payload.tag });
            delivered = true;
          } catch (_err2) {}
        }
      }
      if (delivered || tabHidden()) {
        unread += 1;
        setTitleBadge();
      }
      playChime();
    }

    var parser = createNotifyParser({
      onNotify: function (note) {
        deliver(note);
      },
    });

    function handleBytes(chunk) {
      parser.feed(chunk);
    }

    /** Inject the alerts popover stylesheet once. Uses textContent only. */
    function ensureStyle() {
      if (!doc || typeof doc.createElement !== "function") {
        return;
      }
      if (doc.getElementById && doc.getElementById("clws-notify-style")) {
        return;
      }
      var style = doc.createElement("style");
      style.id = "clws-notify-style";
      if (typeof style.setAttribute === "function") {
        style.setAttribute("id", "clws-notify-style");
      }
      style.textContent =
        "#clws-notify-popover{position:fixed;top:52px;right:12px;z-index:2147483000;min-width:240px;max-width:min(320px,calc(100vw - 24px));display:flex;flex-direction:column;gap:8px;padding:12px;border-radius:8px;background:var(--gd-surface,#141a23);border:1px solid var(--gd-border,#263141);color:var(--gd-text,#e6ebf2);box-shadow:0 12px 30px rgba(0,0,0,0.35);font:14px/1.45 var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif)}" +
        "#clws-notify-popover[hidden]{display:none}" +
        "#clws-notify-popover label{display:flex;align-items:center;gap:8px;min-height:32px;cursor:pointer;font-size:13.5px}" +
        "#clws-notify-popover button{min-height:32px;padding:4px 10px;border-radius:6px;background:var(--gd-raised,#1b2430);border:1px solid var(--gd-border,#263141);color:var(--gd-text,#e6ebf2);cursor:pointer;font-size:13px}" +
        "#clws-notify-popover button:hover{border-color:var(--gd-accent,#5eead4);color:var(--gd-accent,#5eead4)}" +
        "#clws-notify-popover button:focus-visible,#clws-notify-popover input:focus-visible{outline:2px solid var(--gd-accent,#5eead4);outline-offset:2px}" +
        "#clws-notify-permission-status{font-size:13px;color:var(--gd-muted,#8c99ab)}" +
        "@media (pointer:coarse){#clws-notify-popover button,#clws-notify-popover label{min-height:44px}}";
      if (doc.head && typeof doc.head.appendChild === "function") {
        doc.head.appendChild(style);
      }
    }

    function ensurePopover() {
      ensureStyle();
      if (!doc || typeof doc.createElement !== "function") {
        return null;
      }
      if (popover) {
        return popover;
      }
      popover = doc.createElement("div");
      popover.id = "clws-notify-popover";
      if (typeof popover.setAttribute === "function") {
        popover.setAttribute("id", "clws-notify-popover");
        popover.setAttribute("role", "dialog");
        popover.setAttribute("aria-label", "Alert settings");
      }
      popover.hidden = true;

      var status = doc.createElement("div");
      status.id = "clws-notify-permission-status";
      if (typeof status.setAttribute === "function") {
        status.setAttribute("id", "clws-notify-permission-status");
        status.setAttribute("role", "status");
        status.setAttribute("aria-live", "polite");
        status.setAttribute("dir", "auto");
      }

      var permBtn = doc.createElement("button");
      permBtn.id = "clws-notify-permission-btn";
      permBtn.type = "button";
      permBtn.textContent = "Enable permission";
      if (typeof permBtn.setAttribute === "function") {
        permBtn.setAttribute("id", "clws-notify-permission-btn");
      }
      if (typeof permBtn.addEventListener === "function") {
        permBtn.addEventListener("click", function () {
          requestPermission();
        });
      }

      function addToggle(id, label, key) {
        var row = doc.createElement("label");
        var box = doc.createElement("input");
        box.type = "checkbox";
        box.id = id;
        box.checked = !!settings[key];
        if (typeof box.setAttribute === "function") {
          box.setAttribute("id", id);
        }
        var text = doc.createElement("span");
        text.textContent = label;
        if (typeof box.addEventListener === "function") {
          box.addEventListener("change", function () {
            settings[key] = !!box.checked;
            persist();
          });
        }
        row.appendChild(box);
        row.appendChild(text);
        popover.appendChild(row);
      }

      var testBtn = doc.createElement("button");
      testBtn.type = "button";
      testBtn.id = "clws-notify-test";
      testBtn.textContent = "Send test notification";
      if (typeof testBtn.addEventListener === "function") {
        testBtn.addEventListener("click", function () {
          testNotification();
        });
      }

      popover.appendChild(status);
      popover.appendChild(permBtn);
      addToggle("clws-notify-enabled", "Enable notifications", "enabled");
      addToggle("clws-notify-unfocused", "Only when tab is unfocused", "unfocusedOnly");
      addToggle("clws-notify-bel", "Include terminal BEL", "includeBel");
      addToggle("clws-notify-sound", "Play subtle chime", "sound");
      popover.appendChild(testBtn);

      if (doc.body && typeof doc.body.appendChild === "function") {
        doc.body.appendChild(popover);
      }
      renderPermissionState();
      return popover;
    }

    function renderPermissionState() {
      ensurePopover();
      var status = doc && doc.getElementById ? doc.getElementById("clws-notify-permission-status") : null;
      if (status) {
        status.textContent = "Permission: " + permissionState();
      }
    }

    function requestPermission() {
      var N = notificationApi();
      if (!N || typeof N.requestPermission !== "function") {
        renderPermissionState();
        return Promise.resolve("unsupported");
      }
      try {
        return Promise.resolve(N.requestPermission()).then(function (value) {
          renderPermissionState();
          return value;
        }).catch(function () {
          renderPermissionState();
          return "denied";
        });
      } catch (_err) {
        renderPermissionState();
        return Promise.resolve("denied");
      }
    }

    function setTriggerExpanded(open) {
      if (triggerEl && typeof triggerEl.setAttribute === "function") {
        triggerEl.setAttribute("aria-expanded", open ? "true" : "false");
      }
    }

    function togglePopover(btn) {
      if (btn) {
        triggerEl = btn;
      }
      var node = ensurePopover();
      if (!node) {
        return;
      }
      node.hidden = !node.hidden;
      setTriggerExpanded(!node.hidden);
      renderPermissionState();
    }

    function closePopover() {
      if (popover) {
        popover.hidden = true;
      }
      setTriggerExpanded(false);
    }

    function testNotification() {
      if (permissionState() !== "granted") {
        ensurePopover();
        var status = doc && doc.getElementById ? doc.getElementById("clws-notify-permission-status") : null;
        if (status) {
          status.textContent = "Grant browser permission first";
        }
        playChime();
        return;
      }
      deliver({ title: "Web Shell", body: "Test notification", source: "test", force: true });
    }

    function isBackgroundPollWanted() {
      return !!settings.enabled;
    }

    function notifyTmuxBell(info) {
      var session = info && info.session ? String(info.session) : "";
      var windowId = info && info.window ? String(info.window) : "";
      deliver({
        title: "tmux bell",
        body: session ? "Bell in " + session : "Background bell",
        source: "tmux:" + session + ":" + windowId,
        data: { session: session, window: windowId },
      });
    }

    function registerWorker() {
      // Sidebar-off pages skip the worker; registration failures stay silent.
      if (!nav || !nav.serviceWorker || typeof nav.serviceWorker.register !== "function") {
        return;
      }
      if (doc && typeof doc.getElementById === "function" && !doc.getElementById("web-shell-sidebar")) {
        // In the live page the sidebar script tag is absent when WEB_SHELL_SIDEBAR=0.
        // Tests inject their own navigator and do not require that tag.
        if (!env) {
          return;
        }
      }
      try {
        Promise.resolve(nav.serviceWorker.register("/sw.js")).then(function (reg) {
          swReg = reg;
        }).catch(function () {});
      } catch (_err) {}
    }

    function wrapWebSocket() {
      if (!win || typeof win.WebSocket !== "function" || win.__webShellNotifyWsWrapped) {
        return;
      }
      win.__webShellNotifyWsWrapped = true;
      var NativeWebSocket = win.WebSocket;
      function WebSocketProxy() {
        var args = Array.prototype.slice.call(arguments);
        var ws =
          args.length === 0
            ? new NativeWebSocket()
            : args.length === 1
              ? new NativeWebSocket(args[0])
              : new NativeWebSocket(args[0], args[1]);
        var blobChain = Promise.resolve();
        if (typeof ws.addEventListener === "function") {
          ws.addEventListener("message", function (event) {
            var data = event && event.data;
            if (data instanceof ArrayBuffer) {
              handleTtydNotifyFrame(data, parser);
            } else if (typeof Blob !== "undefined" && data instanceof Blob) {
              blobChain = blobChain.then(function () {
                return data.arrayBuffer();
              }).then(function (ab) {
                handleTtydNotifyFrame(ab, parser);
              }).catch(function () {});
            }
          });
        }
        return ws;
      }
      WebSocketProxy.prototype = NativeWebSocket.prototype;
      WebSocketProxy.CONNECTING = NativeWebSocket.CONNECTING;
      WebSocketProxy.OPEN = NativeWebSocket.OPEN;
      WebSocketProxy.CLOSING = NativeWebSocket.CLOSING;
      WebSocketProxy.CLOSED = NativeWebSocket.CLOSED;
      win.WebSocket = WebSocketProxy;
    }

    if (doc && typeof doc.addEventListener === "function") {
      doc.addEventListener("keydown", function (ev) {
        if (ev && ev.key === "Escape") {
          closePopover();
        }
      });
      doc.addEventListener("click", function (ev) {
        if (!popover || popover.hidden) {
          return;
        }
        var target = ev && ev.target;
        if (target === popover || (popover.contains && target && popover.contains(target))) {
          return;
        }
        if (triggerEl && (target === triggerEl || (triggerEl.contains && target && triggerEl.contains(target)))) {
          return;
        }
        closePopover();
      });
      doc.addEventListener("visibilitychange", function () {
        if (!tabHidden()) {
          clearTitleBadge();
        }
      });
    }
    if (win && typeof win.addEventListener === "function") {
      win.addEventListener("focus", function () {
        clearTitleBadge();
      });
    }

    ensureStyle();
    registerWorker();
    wrapWebSocket();

    var controller = {
      handleBytes: handleBytes,
      notifyTmuxBell: notifyTmuxBell,
      togglePopover: togglePopover,
      closePopover: closePopover,
      isBackgroundPollWanted: isBackgroundPollWanted,
      getSettings: function () {
        return {
          enabled: settings.enabled,
          unfocusedOnly: settings.unfocusedOnly,
          includeBel: settings.includeBel,
          sound: settings.sound,
        };
      },
      setSettings: function (next) {
        next = next || {};
        if (Object.prototype.hasOwnProperty.call(next, "enabled")) settings.enabled = !!next.enabled;
        if (Object.prototype.hasOwnProperty.call(next, "unfocusedOnly")) settings.unfocusedOnly = !!next.unfocusedOnly;
        if (Object.prototype.hasOwnProperty.call(next, "includeBel")) settings.includeBel = !!next.includeBel;
        if (Object.prototype.hasOwnProperty.call(next, "sound")) settings.sound = !!next.sound;
        persist();
      },
      testNotification: testNotification,
      requestPermission: requestPermission,
      renderPermissionState: renderPermissionState,
      onFocus: clearTitleBadge,
      permissionState: permissionState,
    };

    if (win) {
      win.__webShellNotify = controller;
      if (!env) {
        win.__webShellNotifyInstalled = true;
      }
    }
    return controller;
  }

  var exported = {
    TTYD_CMD_OUTPUT: TTYD_CMD_OUTPUT,
    createNotifyParser: createNotifyParser,
    handleTtydNotifyFrame: handleTtydNotifyFrame,
    parseOscPayload: parseOscPayload,
    sanitizeNotifyText: sanitizeNotifyText,
    installWebShellNotify: installWebShellNotify,
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = exported;
  } else if (typeof window !== "undefined") {
    installWebShellNotify();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
