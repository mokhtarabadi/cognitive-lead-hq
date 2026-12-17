/* Sibling Docs: mcp-brain-viewer/README.md | Decisions: mcp-brain-viewer/DECISIONS.md
   Multi-tab ACP Brain chat client: two-pane inbox, slow-network resilience, Light/Dark theme, telemetry, Markdown, OpenUI, Mermaid 12.4.1, and copyable XML. */
(function () {
  "use strict";

  var PASTE_THRESHOLD_BYTES = 4096;
  var FETCH_TIMEOUT_MS = 25000;
  var MAX_DRAFT_BYTES = 262144;
  var MESSAGE_PAGE_SIZE = 20;
  var STREAM_THOUGHT_TAIL_CHARS = 8192;
  var THOUGHT_STORAGE_KEY = "bv_show_thoughts";
  var ACTIVE_SESSION_KEY = "bv_active_session";
  var THEME_STORAGE_KEY = "bv_theme";
  var DRAFT_PREFIX = "bv_draft:";

  var loginViewEl = document.getElementById("login-view");
  var viewerViewEl = document.getElementById("viewer-view");
  var loginFormEl = document.getElementById("login-form");
  var loginUserEl = document.getElementById("login-username");
  var loginPassEl = document.getElementById("login-password");
  var loginErrEl = document.getElementById("login-error");

  var inboxSidebarEl = document.getElementById("inbox-sidebar");
  var sidebarBackdropEl = document.getElementById("sidebar-backdrop");
  var btnSidebarToggleEl = document.getElementById("btn-sidebar-toggle");
  var activeChatTitleEl = document.getElementById("active-chat-title");
  var sessionSearchEl = document.getElementById("session-search");
  var inboxFiltersEl = document.getElementById("inbox-filters");

  var sessionControlsEl = document.getElementById("session-controls");
  var harnessSelectEl = document.getElementById("harness-select");
  var btnNewChatEl = document.getElementById("btn-new-chat");
  var btnEmptyNewChatEl = document.getElementById("btn-empty-new-chat");
  var configControlsEl = document.getElementById("config-controls");
  var toggleThoughtsEl = document.getElementById("toggle-thoughts");
  var connBadgeEl = document.getElementById("conn-badge");
  var btnThemeToggleEl = document.getElementById("btn-theme-toggle");
  var btnLogoutEl = document.getElementById("btn-logout");
  var acpMetaBarEl = document.getElementById("acp-meta-bar");

  var sessionTabsEl = document.getElementById("session-tabs");
  var feedViewportEl = document.getElementById("feed-viewport");
  var feedLoadingEl = document.getElementById("feed-loading");
  var feedErrorEl = document.getElementById("feed-error");
  var feedErrorTextEl = document.getElementById("feed-error-text");
  var btnRetryLoadEl = document.getElementById("btn-retry-load");
  var waitingEl = document.getElementById("waiting-state");
  var loadOlderBarEl = document.getElementById("load-older-bar");
  var btnLoadOlderEl = document.getElementById("btn-load-older");
  var loadOlderStatusEl = document.getElementById("load-older-status");
  var feedEl = document.getElementById("feed");
  var jumpLatestEl = document.getElementById("jump-latest");

  var composerFormEl = document.getElementById("composer-form");
  var pasteChipsEl = document.getElementById("paste-chips");
  var mediaInputEl = document.getElementById("media-file-input");
  var btnAttachMediaEl = document.getElementById("btn-attach-media");
  var slashMenuEl = document.getElementById("slash-menu");
  var chatInputEl = document.getElementById("chat-input");
  var composerSizeEl = document.getElementById("composer-size");
  var btnSlashCmdsEl = document.getElementById("btn-slash-cmds");
  var btnSendEl = document.getElementById("btn-send");
  var btnCancelEl = document.getElementById("btn-cancel");

  var authenticated = false;
  var sessions = [];
  var activeSessionId = null;
  var pendingPastes = [];
  var pendingAttachments = [];
  var promptCapabilities = { image: false, audio: false };
  var pasteCounter = 0;
  var showThoughts = false;
  var currentTheme = "dark";
  var sse = null;
  var streamingCard = null;
  var streamingPreEl = null;
  var streamingTextNode = null;
  var streamingThoughtEl = null;
  var streamingStatusEl = null;
  var streamingStatusText = "";
  var streamingReply = "";
  var streamingPendingReply = [];
  var streamingReplyReset = false;
  var streamingThoughtChunks = [];
  var streamingThoughtLen = 0;
  var streamingThoughtTail = "";
  var userPinnedToBottom = true;
  var replyDirty = false;
  var thoughtDirty = false;
  var streamRenderTimer = null;
  var streamRenderRaf = null;
  var reconnectPollTimer = null;
  var inFlightSessions = Object.create(null);
  var lastRenderedConfigJson = "";
  var selectSeq = 0;
  var creatingSession = false;
  var mermaidTheme = "";
  var mermaidSeq = 0;
  var renderToken = 0;
  var inboxFilter = "all";
  var availableCommands = [];
  var slashSelectedIndex = -1;
  var confirmDeleteId = null;
  var confirmDeleteTimer = null;
  var oldestLoadedSeq = null;
  var latestLoadedSeq = null;
  var hasMoreOlder = false;
  var totalMessages = 0;
  var loadingOlder = false;
  var olderLoadError = "";
  var lastScrollTop = 0;

  function safeGet(key) {
    try {
      return window.localStorage.getItem(key);
    } catch (err) {
      return null;
    }
  }

  function safeSet(key, value) {
    try {
      window.localStorage.setItem(key, value);
    } catch (err) {
      // Ignore storage restrictions.
    }
  }

  function safeJsonParse(raw) {
    try {
      return JSON.parse(raw);
    } catch (err) {
      return null;
    }
  }

  function fetchWithTimeout(url, options, timeoutMs) {
    var ms = timeoutMs || FETCH_TIMEOUT_MS;
    if (typeof AbortController === "undefined") {
      return fetch(url, options);
    }
    var controller = new AbortController();
    var opts = Object.assign({}, options || {}, { signal: controller.signal });
    var timer = setTimeout(function () {
      controller.abort();
    }, ms);
    return fetch(url, opts).finally(function () {
      clearTimeout(timer);
    });
  }

  function parseJsonResponse(resp, opts) {
    if (resp.status === 401 && !(opts && opts.ignoreAuthRedirect)) {
      showLogin();
      return Promise.resolve(null);
    }
    return resp.text().then(function (text) {
      var data = safeJsonParse(text);
      if (!data || typeof data !== "object") {
        data = { error: resp.ok ? "Invalid server response" : "HTTP " + resp.status };
      }
      return { ok: resp.ok, status: resp.status, data: data };
    });
  }

  function utf8Bytes(str) {
    if (typeof TextEncoder !== "undefined") {
      return new TextEncoder().encode(String(str || "")).length;
    }
    return String(str || "").length;
  }

  function formatBytes(n) {
    if (n >= 1024) return (n / 1024).toFixed(1) + " KB";
    return n + " B";
  }

  function formatRelativeTime(tsMs) {
    var diff = Math.max(0, Math.floor((Date.now() - Number(tsMs || 0)) / 1000));
    if (diff < 60) return "now";
    if (diff < 3600) return Math.floor(diff / 60) + "m";
    if (diff < 86400) return Math.floor(diff / 3600) + "h";
    return Math.floor(diff / 86400) + "d";
  }

  function nextPasteId() {
    return "paste-" + Date.now().toString(36) + "-" + (++pasteCounter);
  }

  function setBadge(state, text) {
    var cls = state === "live" ? "badge-live" : state === "warn" ? "badge-warn" : "badge-idle";
    connBadgeEl.className = "badge " + cls;
    connBadgeEl.textContent = text;
  }

  function stopReconnectPoll() {
    if (reconnectPollTimer !== null) {
      clearInterval(reconnectPollTimer);
      reconnectPollTimer = null;
    }
  }

  function startReconnectPoll(sessionId) {
    if (reconnectPollTimer !== null) return;
    reconnectPollTimer = setInterval(function () {
      if (!authenticated || !activeSessionId || activeSessionId !== sessionId) {
        stopReconnectPoll();
        return;
      }
      if (inFlightSessions[activeSessionId]) {
        reconcileActiveSession(activeSessionId);
      }
    }, 3000);
  }

  function clearStreamTimer() {
    if (streamRenderTimer !== null) {
      clearTimeout(streamRenderTimer);
      streamRenderTimer = null;
    }
    if (streamRenderRaf !== null && typeof window.cancelAnimationFrame === "function") {
      window.cancelAnimationFrame(streamRenderRaf);
      streamRenderRaf = null;
    }
  }

  function closeSse() {
    clearStreamTimer();
    stopReconnectPoll();
    if (sse) {
      sse.close();
      sse = null;
    }
    setBadge("idle", "Offline");
  }

  function setBusy(busy) {
    btnSendEl.disabled = busy;
    btnCancelEl.hidden = !busy;
  }

  function isMobileViewport() {
    return typeof window.innerWidth === "number" && window.innerWidth <= 859;
  }

  function setMobileDrawer(open) {
    if (open) {
      viewerViewEl.classList.add("sidebar-open");
      if (sidebarBackdropEl) sidebarBackdropEl.hidden = false;
      if (btnSidebarToggleEl) btnSidebarToggleEl.setAttribute("aria-expanded", "true");
    } else {
      viewerViewEl.classList.remove("sidebar-open");
      if (sidebarBackdropEl) sidebarBackdropEl.hidden = true;
      if (btnSidebarToggleEl) btnSidebarToggleEl.setAttribute("aria-expanded", "false");
    }
  }

  function isNearBottom() {
    if (!feedViewportEl) return true;
    return feedViewportEl.scrollHeight - feedViewportEl.scrollTop - feedViewportEl.clientHeight <= 120;
  }

  function maybeScrollToBottom(force) {
    if (!feedViewportEl) return;
    if (force || isNearBottom()) {
      feedViewportEl.scrollTop = feedViewportEl.scrollHeight;
      if (jumpLatestEl) jumpLatestEl.hidden = true;
    } else if (jumpLatestEl) {
      jumpLatestEl.hidden = false;
    }
  }

  function autoResizeInput() {
    chatInputEl.style.height = "auto";
    var next = Math.min(220, Math.max(44, chatInputEl.scrollHeight));
    chatInputEl.style.height = next + "px";
    if (composerSizeEl) {
      var bytes = utf8Bytes(chatInputEl.value);
      if (bytes >= 1024) {
        composerSizeEl.textContent = formatBytes(bytes) + (bytes >= PASTE_THRESHOLD_BYTES ? " (will attach as file)" : "");
        composerSizeEl.classList.toggle("size-attach", bytes >= PASTE_THRESHOLD_BYTES);
      } else {
        composerSizeEl.textContent = "";
        composerSizeEl.classList.remove("size-attach");
      }
    }
  }

  function renderLoadOlderBar() {
    if (!loadOlderBarEl) return;
    if (!authenticated || !activeSessionId || (!hasMoreOlder && !olderLoadError)) {
      loadOlderBarEl.hidden = true;
      return;
    }
    loadOlderBarEl.hidden = false;
    if (btnLoadOlderEl) {
      btnLoadOlderEl.disabled = loadingOlder;
      btnLoadOlderEl.setAttribute("aria-busy", loadingOlder ? "true" : "false");
      if (olderLoadError) {
        btnLoadOlderEl.textContent = "Retry loading older messages";
      } else if (loadingOlder) {
        btnLoadOlderEl.textContent = "Loading older messages...";
      } else {
        btnLoadOlderEl.textContent = "Load older messages";
      }
    }
    if (loadOlderStatusEl) {
      if (olderLoadError) {
        loadOlderStatusEl.textContent = olderLoadError;
        loadOlderStatusEl.classList.add("is-error");
        loadOlderStatusEl.hidden = false;
      } else {
        loadOlderStatusEl.textContent = "";
        loadOlderStatusEl.classList.remove("is-error");
        loadOlderStatusEl.hidden = true;
      }
    }
  }

  function resetHistoryWindow() {
    oldestLoadedSeq = null;
    latestLoadedSeq = null;
    hasMoreOlder = false;
    totalMessages = 0;
    loadingOlder = false;
    olderLoadError = "";
    lastScrollTop = 0;
    renderLoadOlderBar();
  }

  function recordMessageSeq(msg) {
    if (!msg || typeof msg.created_seq !== "number") return;
    var seq = msg.created_seq;
    if (oldestLoadedSeq === null || seq < oldestLoadedSeq) oldestLoadedSeq = seq;
    if (latestLoadedSeq === null || seq > latestLoadedSeq) latestLoadedSeq = seq;
  }

  function applyTheme(theme) {
    currentTheme = theme === "light" ? "light" : "dark";
    if (document.documentElement && typeof document.documentElement.setAttribute === "function") {
      document.documentElement.setAttribute("data-bs-theme", currentTheme);
    }
    if (btnThemeToggleEl) {
      btnThemeToggleEl.textContent = currentTheme === "light" ? "Dark" : "Light";
    }
    if (feedEl && typeof feedEl.querySelectorAll === "function") {
      var diagrams = feedEl.querySelectorAll(".mermaid-body");
      diagrams.forEach(function (host) {
        var raw = host.dataset && host.dataset.rawMermaid;
        if (!raw) return;
        var details = typeof host.closest === "function" ? host.closest("details.fence-block") : null;
        if (!details || details.open) {
          renderMermaidIntoHost(host, raw);
        } else {
          // Mark closed diagrams stale so they re-render with the new theme on next expand.
          host.dataset.renderedTheme = "";
        }
      });
    }
  }

  function updateMediaCapabilities(meta) {
    var caps = meta && meta.prompt_capabilities;
    promptCapabilities = {
      image: Boolean(caps && caps.image),
      audio: Boolean(caps && caps.audio),
    };
    if (btnAttachMediaEl) {
      btnAttachMediaEl.hidden = !(promptCapabilities.image || promptCapabilities.audio);
    }
    if (mediaInputEl) {
      var accepts = [];
      if (promptCapabilities.image) accepts.push("image/*");
      if (promptCapabilities.audio) accepts.push("audio/*");
      mediaInputEl.accept = accepts.join(",");
    }
  }

  function renderSessionMeta(meta) {
    updateMediaCapabilities(meta);
    if (!acpMetaBarEl) return;
    acpMetaBarEl.replaceChildren();
    if (!meta || typeof meta !== "object") {
      acpMetaBarEl.hidden = true;
      return;
    }
    var count = 0;
    if (meta.agent && (meta.agent.title || meta.agent.name)) {
      var agentChip = document.createElement("span");
      agentChip.className = "acp-meta-chip";
      agentChip.textContent = (meta.agent.title || meta.agent.name) + (meta.agent.version ? " v" + meta.agent.version : "");
      acpMetaBarEl.appendChild(agentChip);
      count++;
    }
    if (meta.current_mode) {
      var modeChip = document.createElement("span");
      modeChip.className = "acp-meta-chip";
      modeChip.textContent = "Mode: " + meta.current_mode;
      acpMetaBarEl.appendChild(modeChip);
      count++;
    }
    if (meta.usage && Number(meta.usage.size) > 0) {
      var used = Number(meta.usage.used || 0);
      var size = Number(meta.usage.size);
      var pct = Math.min(100, Math.max(0, Math.round((used / size) * 100)));
      var uChip = document.createElement("span");
      uChip.className = "acp-meta-chip";
      uChip.textContent = "Context: " + used + " / " + size + " (" + pct + "%)";
      var bar = document.createElement("span");
      bar.className = "acp-usage-bar";
      var fill = document.createElement("span");
      fill.className = "acp-usage-fill";
      fill.style.width = pct + "%";
      bar.appendChild(fill);
      uChip.appendChild(bar);
      acpMetaBarEl.appendChild(uChip);
      count++;
    }
    if (meta.last_usage && typeof meta.last_usage === "object") {
      var lu = meta.last_usage;
      var inTok = lu.inputTokens != null ? lu.inputTokens : lu.input_tokens;
      var outTok = lu.outputTokens != null ? lu.outputTokens : lu.output_tokens;
      var thTok = lu.thoughtTokens != null ? lu.thoughtTokens : lu.thought_tokens;
      var parts = [];
      if (inTok != null) parts.push("in " + inTok);
      if (outTok != null) parts.push("out " + outTok);
      if (thTok != null) parts.push("think " + thTok);
      if (parts.length) {
        var tChip = document.createElement("span");
        tChip.className = "acp-meta-chip";
        tChip.textContent = "Last turn: " + parts.join(" · ");
        acpMetaBarEl.appendChild(tChip);
        count++;
      }
    }
    if (meta.quota != null) {
      var qChip = document.createElement("span");
      qChip.className = "acp-meta-chip";
      qChip.textContent = "Quota: " + (typeof meta.quota === "object" ? JSON.stringify(meta.quota) : String(meta.quota));
      acpMetaBarEl.appendChild(qChip);
      count++;
    }
    acpMetaBarEl.hidden = count === 0;
  }

  function resetStreamingState() {
    streamingCard = null;
    streamingPreEl = null;
    streamingTextNode = null;
    streamingThoughtEl = null;
    streamingStatusEl = null;
    streamingStatusText = "";
    streamingReply = "";
    streamingPendingReply = [];
    streamingReplyReset = false;
    streamingThoughtChunks = [];
    streamingThoughtLen = 0;
    streamingThoughtTail = "";
    replyDirty = false;
    thoughtDirty = false;
  }

  function formatThoughtTail(tail, totalLen) {
    if (!tail) return "";
    return totalLen > STREAM_THOUGHT_TAIL_CHARS ? "...\n" + tail : tail;
  }

  function appendThoughtText(tChunk) {
    if (!tChunk) return;
    streamingThoughtChunks.push(tChunk);
    streamingThoughtLen += tChunk.length;
    if (tChunk.length >= STREAM_THOUGHT_TAIL_CHARS) {
      streamingThoughtTail = tChunk.slice(-STREAM_THOUGHT_TAIL_CHARS);
    } else {
      streamingThoughtTail = (streamingThoughtTail + tChunk).slice(-STREAM_THOUGHT_TAIL_CHARS);
    }
  }

  function showLogin() {
    authenticated = false;
    closeSse();
    setBusy(false);
    resetStreamingState();
    resetHistoryWindow();
    lastRenderedConfigJson = "";
    inFlightSessions = Object.create(null);
    pendingPastes = [];
    pendingAttachments = [];
    if (chatInputEl) chatInputEl.value = "";
    renderPasteChips();
    autoResizeInput();
    setAvailableCommands([]);
    updateMediaCapabilities(null);
    loginViewEl.hidden = false;
    viewerViewEl.hidden = true;
    sessionControlsEl.hidden = true;
    btnLogoutEl.hidden = true;
    if (btnSidebarToggleEl) btnSidebarToggleEl.hidden = true;
    if (activeChatTitleEl) activeChatTitleEl.textContent = "";
    renderSessionMeta(null);
    sessions = [];
    activeSessionId = null;
    sessionTabsEl.replaceChildren();
    configControlsEl.replaceChildren();
    feedEl.replaceChildren();
  }

  function showChat() {
    authenticated = true;
    loginViewEl.hidden = true;
    viewerViewEl.hidden = false;
    sessionControlsEl.hidden = false;
    btnLogoutEl.hidden = false;
    if (btnSidebarToggleEl) btnSidebarToggleEl.hidden = false;
  }

  function copyTextToClipboard(rawText) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(rawText).catch(function () {
        return fallbackCopyText(rawText);
      });
    }
    return fallbackCopyText(rawText);
  }

  function fallbackCopyText(rawText) {
    try {
      var ta = document.createElement("textarea");
      ta.value = rawText;
      ta.setAttribute("readonly", "readonly");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      var ok = document.execCommand && document.execCommand("copy");
      document.body.removeChild(ta);
      return ok ? Promise.resolve() : Promise.reject(new Error("copy failed"));
    } catch (err) {
      return Promise.reject(err);
    }
  }

  function makeCopyButton(rawText, label) {
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "copy-btn";
    btn.textContent = label || "Copy";
    btn.addEventListener("click", function (evt) {
      evt.stopPropagation();
      copyTextToClipboard(rawText)
        .then(function () {
          btn.textContent = "Copied";
          setTimeout(function () {
            btn.textContent = label || "Copy";
          }, 1600);
        })
        .catch(function () {});
    });
    return btn;
  }

  function formatFencedBlock(lang, raw) {
    var body = String(raw || "");
    var fence = body.indexOf("```") !== -1 ? "````" : "```";
    return fence + (lang || "") + "\n" + body + "\n" + fence;
  }

  function buildFenceBlock(parent, raw, label, lang, customBodyEl) {
    // Collapse all generated fenced blocks by default per Manager preference & fast layout.
    var details = document.createElement("details");
    details.className = "fence-block";

    var summary = document.createElement("summary");
    summary.className = "fence-summary";
    var langBadge = document.createElement("span");
    langBadge.className = "fence-lang";
    langBadge.textContent = lang || "text";
    summary.appendChild(langBadge);
    summary.appendChild(makeCopyButton(raw, label || "Copy"));
    details.appendChild(summary);

    if (customBodyEl) {
      var visualWrap = document.createElement("div");
      visualWrap.className = "fence-visual-body";
      visualWrap.appendChild(customBodyEl);
      details.appendChild(visualWrap);
    } else {
      var pre = document.createElement("pre");
      pre.className = "fence-body";
      var code = document.createElement("code");
      code.textContent = raw;
      pre.appendChild(code);
      details.appendChild(pre);
    }
    parent.appendChild(details);
    return details;
  }

  function appendSourceBlock(parent, raw, label) {
    var inferred = label && label.toLowerCase().indexOf("mermaid") !== -1 ? "mermaid" : "openui-lang";
    buildFenceBlock(parent, raw, label, inferred);
  }

  function ensureMermaid() {
    if (!window.mermaid || typeof window.mermaid.initialize !== "function") return false;
    var targetTheme = currentTheme === "light" ? "default" : "dark";
    if (mermaidTheme !== targetTheme) {
      window.mermaid.initialize({
        startOnLoad: false,
        securityLevel: "strict",
        theme: targetTheme,
        fontFamily: "system-ui, sans-serif",
      });
      mermaidTheme = targetTheme;
    }
    return typeof window.mermaid.render === "function";
  }

  function renderMermaidIntoHost(host, raw) {
    host.replaceChildren();
    if (!host.dataset) host.dataset = {};
    host.dataset.rawMermaid = raw;
    host.dataset.renderedTheme = currentTheme;
    var token = String(++renderToken);
    host.dataset.token = token;
    if (!ensureMermaid()) {
      host.dataset.renderedTheme = "";
      appendSourceBlock(host, raw, "Copy Mermaid");
      return;
    }
    var id = "bv-mermaid-" + String(++mermaidSeq);
    var pending;
    try {
      pending = window.mermaid.render(id, raw);
    } catch (err) {
      host.dataset.renderedTheme = "";
      appendSourceBlock(host, raw, "Copy Mermaid");
      return;
    }
    Promise.resolve(pending)
      .then(function (result) {
        if (!host.isConnected || host.dataset.token !== token) return;
        var svg = result && result.svg ? String(result.svg) : "";
        if (!svg) {
          host.dataset.renderedTheme = "";
          appendSourceBlock(host, raw, "Copy Mermaid");
          return;
        }
        host.innerHTML = svg;
      })
      .catch(function () {
        if (!host.isConnected || host.dataset.token !== token) return;
        host.dataset.renderedTheme = "";
        appendSourceBlock(host, raw, "Copy Mermaid");
      });
  }

  function renderSegmentList(content, bodyEl, deferMermaid) {
    bodyEl.replaceChildren();
    var segments = window.BrainViewerSegmenter.segmentBrainOutput(content);
    segments.forEach(function (seg) {
      if (seg.type === "markdown") {
        var div = document.createElement("div");
        div.className = "md-body";
        div.innerHTML = window.BrainViewerMarkdown.renderSafeMarkdown(seg.raw);
        bodyEl.appendChild(div);
      } else if (seg.type === "openui") {
        var openuiFn =
          window.OpenUIPreview && typeof window.OpenUIPreview.renderOpenUIHtml === "function"
            ? window.OpenUIPreview.renderOpenUIHtml
            : null;
        var html = "";
        try {
          html = openuiFn ? openuiFn(seg.raw) : "";
        } catch (err) {
          html = "";
        }
        var safe = html ? window.BrainViewerMarkdown.sanitizeHtmlAllowlist(html) : "";
        if (safe.trim()) {
          var box = document.createElement("div");
          box.className = "openui-body";
          box.innerHTML = safe;
          // Hydrate BarChart fill widths from data-pct after sanitization strips inline style=.
          box.querySelectorAll(".openui-bar-fill[data-pct]").forEach(function (bar) {
            var pct = Number(bar.dataset.pct);
            if (isFinite(pct)) {
              bar.style.width = Math.max(0, Math.min(100, pct)) + "%";
            }
          });
          buildFenceBlock(bodyEl, seg.raw, "Copy OpenUI", "openui-lang", box);
        } else {
          appendSourceBlock(bodyEl, seg.raw, "Copy OpenUI");
        }
      } else if (seg.type === "mermaid") {
        if (deferMermaid) {
          appendSourceBlock(bodyEl, seg.raw, "Mermaid (rendering on complete...)");
        } else {
          var mbox = document.createElement("div");
          mbox.className = "mermaid-body";
          mbox.dataset.rawMermaid = seg.raw;
          mbox.dataset.renderedTheme = "";
          var mDetails = buildFenceBlock(bodyEl, seg.raw, "Copy Mermaid", "mermaid", mbox);
          // Defer Mermaid SVG rendering until the collapsed <details> block is opened.
          if (mDetails && typeof mDetails.addEventListener === "function") {
            mDetails.addEventListener("toggle", function () {
              if (mDetails.open && mbox.dataset.renderedTheme !== currentTheme) {
                renderMermaidIntoHost(mbox, seg.raw);
              }
            });
          }
        }
      } else if (seg.type === "code") {
        var langLabel = seg.lang || "text";
        buildFenceBlock(bodyEl, seg.raw, "Copy " + langLabel, langLabel);
      } else {
        buildFenceBlock(bodyEl, seg.raw, "Copy XML", "xml");
      }
    });
  }

  function renderSegments(content, bodyEl) {
    renderSegmentList(content, bodyEl, false);
  }

  function scheduleStreamRender() {
    if (streamRenderTimer !== null || streamRenderRaf !== null) return;
    var totalLen = streamingReply.length + streamingThoughtLen;
    var delay = Math.max(120, Math.min(350, 120 + Math.floor(totalLen / 160)));
    streamRenderTimer = setTimeout(function () {
      streamRenderTimer = null;
      var runFrame = function () {
        streamRenderRaf = null;
        if (!streamingCard || streamingCard.parentNode !== feedEl) return;
        var updated = false;
        if (replyDirty && streamingPreEl) {
          var delta = streamingPendingReply.join("");
          streamingPendingReply.length = 0;
          if (streamingReplyReset) {
            streamingReplyReset = false;
            var fullText = streamingReply || "Thinking...";
            streamingPreEl.dataset.placeholder = streamingReply ? "0" : "1";
            if (streamingTextNode && typeof streamingTextNode.appendData === "function") {
              streamingTextNode.data = fullText;
            } else {
              streamingPreEl.textContent = fullText;
            }
            updated = true;
          } else if (delta) {
            if (streamingTextNode && typeof streamingTextNode.appendData === "function") {
              if (streamingPreEl.dataset.placeholder === "1") {
                streamingTextNode.data = delta;
                streamingPreEl.dataset.placeholder = "0";
              } else {
                streamingTextNode.appendData(delta);
              }
            } else {
              streamingPreEl.dataset.placeholder = "0";
              streamingPreEl.textContent = streamingReply;
            }
            updated = true;
          }
          replyDirty = false;
        }
        if (showThoughts && thoughtDirty && streamingThoughtEl) {
          var tailText = formatThoughtTail(streamingThoughtTail, streamingThoughtLen);
          streamingThoughtEl.textContent = tailText;
          streamingThoughtEl.hidden = !tailText;
          thoughtDirty = false;
          updated = true;
        }
        if (updated) {
          if (userPinnedToBottom && feedViewportEl) {
            feedViewportEl.scrollTop = feedViewportEl.scrollHeight;
            if (jumpLatestEl) jumpLatestEl.hidden = true;
          } else if (jumpLatestEl) {
            jumpLatestEl.hidden = false;
          }
        }
      };
      if (typeof window.requestAnimationFrame === "function") {
        streamRenderRaf = window.requestAnimationFrame(runFrame);
      } else {
        runFrame();
      }
    }, delay);
  }

  function buildMessageCard(msg) {
    var card = document.createElement("article");
    card.className = "msg-card " + (msg.role === "user" ? "msg-user" : "msg-assistant");
    if (msg.message_id) card.dataset.messageId = msg.message_id;
    if (typeof msg.created_seq === "number") card.dataset.createdSeq = String(msg.created_seq);

    var meta = document.createElement("div");
    meta.className = "msg-meta";
    var roleSpan = document.createElement("strong");
    roleSpan.textContent = msg.role === "user" ? "You" : "Brain";
    meta.appendChild(roleSpan);
    card.appendChild(meta);

    if (msg.pastes && msg.pastes.length) {
      var chipRow = document.createElement("div");
      chipRow.className = "paste-chips";
      msg.pastes.forEach(function (p) {
        var chip = document.createElement("span");
        chip.className = "paste-chip";
        chip.textContent = (p.name || "Pasted file") + " · " + p.id + " (" + formatBytes(p.bytes || 0) + ")";
        chipRow.appendChild(chip);
      });
      card.appendChild(chipRow);
    }

    var statusEl = document.createElement("div");
    statusEl.className = "stream-status";
    statusEl.dataset.role = "status";
    statusEl.hidden = true;
    card.appendChild(statusEl);

    var thoughtEl = document.createElement("div");
    thoughtEl.className = "thought-block";
    thoughtEl.dataset.role = "thoughts";
    var rawThoughts = msg.thoughts || "";
    thoughtEl.dataset.rawThoughts = rawThoughts;
    if (showThoughts && rawThoughts) {
      thoughtEl.textContent = rawThoughts;
      thoughtEl.hidden = false;
    } else {
      thoughtEl.textContent = "";
      thoughtEl.hidden = true;
    }
    card.appendChild(thoughtEl);

    var body = document.createElement("div");
    body.className = "msg-body";
    if (msg.role === "assistant" && msg.content && window.BrainViewerSegmenter) {
      var allSegs = window.BrainViewerSegmenter.segmentBrainOutput(msg.content);
      var fenceTexts = [];
      allSegs.forEach(function (seg) {
        if (seg.type === "hands_xml") {
          fenceTexts.push(seg.raw);
        } else if (seg.type === "code" || seg.type === "mermaid" || seg.type === "openui") {
          var fenceLang = seg.type === "openui" ? "openui-lang" : (seg.type === "mermaid" ? "mermaid" : (seg.lang || ""));
          fenceTexts.push(formatFencedBlock(fenceLang, seg.raw));
        }
      });
      if (fenceTexts.length >= 1) {
        var toolbar = document.createElement("div");
        toolbar.className = "msg-toolbar";
        var copyAllBtn = makeCopyButton(fenceTexts.join("\n\n"), "Copy all fences");
        copyAllBtn.classList.add("copy-all-btn");
        toolbar.appendChild(copyAllBtn);
        card.appendChild(toolbar);
      }
    }
    renderSegments(msg.content || "", body);
    card.appendChild(body);
    return card;
  }

  function setStreamingStatus(text) {
    var next = text || "";
    if (next === streamingStatusText) return;
    streamingStatusText = next;
    var st = streamingStatusEl || (streamingCard && streamingCard.querySelector('.stream-status[data-role="status"]'));
    if (!st) return;
    st.textContent = next;
    st.hidden = !next;
  }

  function mountStreamingCard(initialReply, initialThoughts, initialStatus) {
    waitingEl.hidden = true;
    streamingReply = initialReply || "";
    streamingPendingReply = [];
    streamingReplyReset = false;
    streamingThoughtChunks = initialThoughts ? [initialThoughts] : [];
    streamingThoughtLen = initialThoughts ? initialThoughts.length : 0;
    streamingThoughtTail = initialThoughts ? initialThoughts.slice(-STREAM_THOUGHT_TAIL_CHARS) : "";
    streamingStatusText = "";
    replyDirty = false;
    thoughtDirty = false;

    streamingCard = buildMessageCard({
      role: "assistant",
      content: "",
      thoughts: "",
    });
    streamingStatusEl = streamingCard.querySelector('.stream-status[data-role="status"]');
    streamingThoughtEl = streamingCard.querySelector('.thought-block[data-role="thoughts"]');
    if (streamingThoughtEl) {
      streamingThoughtEl.dataset.rawThoughts = "";
      if (showThoughts && streamingThoughtTail) {
        streamingThoughtEl.textContent = formatThoughtTail(streamingThoughtTail, streamingThoughtLen);
        streamingThoughtEl.hidden = false;
      } else {
        streamingThoughtEl.textContent = "";
        streamingThoughtEl.hidden = true;
      }
    }

    var body = streamingCard.querySelector(".msg-body");
    streamingPreEl = document.createElement("pre");
    streamingPreEl.className = "streaming-plain";
    streamingPreEl.dataset.placeholder = streamingReply ? "0" : "1";
    var initialText = streamingReply || "Thinking...";
    if (typeof document.createTextNode === "function") {
      streamingTextNode = document.createTextNode(initialText);
      streamingPreEl.appendChild(streamingTextNode);
    } else {
      streamingTextNode = null;
      streamingPreEl.textContent = initialText;
    }
    if (body) {
      body.replaceChildren();
      body.appendChild(streamingPreEl);
    }

    if (initialStatus && !streamingReply) {
      setStreamingStatus(initialStatus);
    }
    userPinnedToBottom = isNearBottom();
    feedEl.appendChild(streamingCard);
    setBusy(true);
    maybeScrollToBottom(true);
    return streamingCard;
  }

  function applyThoughtVisibility() {
    var blocks = feedEl.querySelectorAll('.thought-block[data-role="thoughts"]');
    blocks.forEach(function (el) {
      if (streamingCard && streamingCard.contains(el)) {
        if (showThoughts) {
          var tailText = formatThoughtTail(streamingThoughtTail, streamingThoughtLen);
          el.textContent = tailText;
          el.hidden = !tailText;
          thoughtDirty = false;
        } else {
          el.hidden = true;
        }
        return;
      }
      var raw = el.dataset && el.dataset.rawThoughts != null ? el.dataset.rawThoughts : el.textContent;
      if (showThoughts && raw) {
        if (el.textContent !== raw) el.textContent = raw;
        el.hidden = false;
      } else {
        el.hidden = true;
      }
    });
  }

  function updateActiveTitle() {
    if (!activeChatTitleEl) return;
    var cur = sessions.find(function (s) { return s.session_id === activeSessionId; });
    activeChatTitleEl.textContent = cur ? cur.title : "";
  }

  function draftKey(sessionId) {
    return DRAFT_PREFIX + (sessionId || "__new__");
  }

  function saveDraft(sessionId) {
    if (!chatInputEl) return;
    var key = draftKey(sessionId);
    var text = chatInputEl.value || "";
    var pastes = pendingPastes.slice();
    try {
      if (!text && !pastes.length) {
        window.localStorage.removeItem(key);
        return;
      }
      var payload = JSON.stringify({ text: text, pastes: pastes });
      if (utf8Bytes(payload) > MAX_DRAFT_BYTES) {
        // Keep typed prose even when pastes exceed 256 KiB draft budget.
        payload = JSON.stringify({ text: text, pastes: [] });
      }
      window.localStorage.setItem(key, payload);
    } catch (err) {
      // Ignore storage errors.
    }
  }

  function loadDraft(sessionId) {
    if (!chatInputEl) return;
    var raw = safeGet(draftKey(sessionId));
    if (!raw) {
      chatInputEl.value = "";
      pendingPastes = [];
    } else {
      var parsed = safeJsonParse(raw);
      if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) {
        chatInputEl.value = typeof parsed.text === "string" ? parsed.text : "";
        pendingPastes = Array.isArray(parsed.pastes) ? parsed.pastes.slice() : [];
      } else {
        chatInputEl.value = raw;
        pendingPastes = [];
      }
    }
    renderPasteChips();
    autoResizeInput();
  }

  function clearDraft(sessionId) {
    try {
      window.localStorage.removeItem(draftKey(sessionId));
    } catch (err) {
      // Ignore storage errors.
    }
  }

  function setAvailableCommands(cmds) {
    availableCommands = Array.isArray(cmds) ? cmds.filter(function (c) { return c && c.name; }) : [];
    if (btnSlashCmdsEl) btnSlashCmdsEl.hidden = !availableCommands.length;
    if (!availableCommands.length) hideSlashMenu();
  }

  function hideSlashMenu() {
    slashSelectedIndex = -1;
    if (slashMenuEl) {
      slashMenuEl.hidden = true;
      slashMenuEl.replaceChildren();
    }
  }

  function insertSlashCommand(cmdName) {
    if (!chatInputEl) return;
    var val = chatInputEl.value || "";
    var cmdObj = availableCommands.find(function (c) { return c.name === cmdName; });
    var suffix = cmdObj && cmdObj.input_hint ? " " : "";
    var prefix = "/" + cmdName + suffix;
    if (/^\/[^\s]*$/.test(val.trim())) {
      chatInputEl.value = prefix;
    } else {
      chatInputEl.value = prefix + val.replace(/^\s+/, "");
    }
    autoResizeInput();
    saveDraft(activeSessionId);
    hideSlashMenu();
    chatInputEl.focus();
  }

  function renderSlashMenu(filterText) {
    if (!slashMenuEl) return;
    if (!availableCommands.length) {
      hideSlashMenu();
      return;
    }
    var q = String(filterText || "").replace(/^\//, "").toLowerCase();
    var matches = availableCommands.filter(function (c) {
      return !q || c.name.toLowerCase().indexOf(q) !== -1 || (c.description || "").toLowerCase().indexOf(q) !== -1;
    });
    if (!matches.length) {
      hideSlashMenu();
      return;
    }
    slashMenuEl.replaceChildren();
    if (slashSelectedIndex < 0 || slashSelectedIndex >= matches.length) slashSelectedIndex = 0;
    matches.forEach(function (cmd, idx) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "slash-item" + (idx === slashSelectedIndex ? " active" : "");
      btn.setAttribute("role", "option");
      btn.dataset.cmd = cmd.name;
      var cmdSpan = document.createElement("span");
      cmdSpan.className = "slash-cmd";
      cmdSpan.textContent = "/" + cmd.name + (cmd.input_hint ? " " + cmd.input_hint : "");
      btn.appendChild(cmdSpan);
      if (cmd.description) {
        var descSpan = document.createElement("span");
        descSpan.className = "slash-desc";
        descSpan.textContent = cmd.description;
        btn.appendChild(descSpan);
      }
      btn.addEventListener("click", function () {
        insertSlashCommand(cmd.name);
      });
      slashMenuEl.appendChild(btn);
    });
    slashMenuEl.hidden = false;
  }

  function patchSession(sessionId, payload) {
    return fetchWithTimeout("/api/sessions/" + encodeURIComponent(sessionId), {
      method: "PATCH",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    })
      .then(parseJsonResponse)
      .then(function (res) {
        if (!res) return null;
        if (!res.ok || !res.data.session) {
          feedErrorEl.hidden = false;
          feedErrorTextEl.textContent = (res.data && res.data.error) || "Failed to update session.";
          return null;
        }
        sessions = sessions.map(function (s) {
          return s.session_id === sessionId ? res.data.session : s;
        });
        if (payload && payload.archived === true && sessionId === activeSessionId && inboxFilter !== "archived") {
          var remaining = sessions.filter(function (s) { return !s.archived; });
          if (remaining.length) {
            renderTabs();
            selectSession(remaining[0].session_id);
            return res.data.session;
          }
          activeSessionId = null;
          closeSse();
          clearStreamTimer();
          resetStreamingState();
          resetHistoryWindow();
          lastRenderedConfigJson = "";
          setBusy(false);
          feedEl.replaceChildren();
          configControlsEl.replaceChildren();
          renderSessionMeta(null);
          waitingEl.hidden = false;
        }
        renderTabs();
        return res.data.session;
      })
      .catch(function () {
        feedErrorEl.hidden = false;
        feedErrorTextEl.textContent = "Failed to update session.";
        return null;
      });
  }

  function renderTabs() {
    sessionTabsEl.replaceChildren();
    var query = sessionSearchEl ? String(sessionSearchEl.value || "").trim().toLowerCase() : "";
    var visible = sessions.filter(function (sess) {
      var isPinned = Boolean(sess.pinned);
      var isArchived = Boolean(sess.archived);
      if (!query) {
        if (inboxFilter === "pinned" && (!isPinned || isArchived)) return false;
        if (inboxFilter === "archived" && !isArchived) return false;
        if (inboxFilter === "all" && isArchived) return false;
      } else {
        var hay = (String(sess.title || "") + " " + String(sess.harness || "")).toLowerCase();
        if (hay.indexOf(query) === -1) return false;
      }
      return true;
    });
    visible.sort(function (a, b) {
      return (
        (b.pinned ? 1 : 0) - (a.pinned ? 1 : 0) ||
        String(b.updated_at || "").localeCompare(String(a.updated_at || ""))
      );
    });
    visible.forEach(function (sess) {
      var row = document.createElement("div");
      row.className = "session-tab-row" + (sess.session_id === activeSessionId ? " active" : "");

      var wrap = document.createElement("div");
      wrap.className = "session-tab" + (sess.session_id === activeSessionId ? " active" : "");
      wrap.setAttribute("role", "tab");
      wrap.setAttribute("aria-selected", sess.session_id === activeSessionId ? "true" : "false");

      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "session-tab-btn";

      var titleEl = document.createElement("span");
      titleEl.className = "session-tab-title";
      if (sess.pinned) {
        var pinBadge = document.createElement("span");
        pinBadge.className = "session-badge-pin";
        pinBadge.textContent = "★";
        titleEl.appendChild(pinBadge);
        var titleSpan = document.createElement("span");
        titleSpan.textContent = sess.title || "";
        titleEl.appendChild(titleSpan);
      } else {
        titleEl.textContent = sess.title || "";
      }
      btn.appendChild(titleEl);

      var metaEl = document.createElement("span");
      metaEl.className = "session-tab-meta";
      var pill = document.createElement("span");
      pill.className = "session-harness-pill";
      pill.textContent = sess.harness;
      metaEl.appendChild(pill);
      var timeEl = document.createElement("span");
      timeEl.textContent = formatRelativeTime(sess.updated_at);
      metaEl.appendChild(timeEl);
      if (inFlightSessions[sess.session_id]) {
        var dot = document.createElement("span");
        dot.className = "session-live-dot";
        dot.title = "Generating...";
        metaEl.appendChild(dot);
      }
      btn.appendChild(metaEl);

      btn.addEventListener("click", function () {
        if (isMobileViewport()) setMobileDrawer(false);
        selectSession(sess.session_id);
      });

      var actions = document.createElement("div");
      actions.className = "session-tab-actions";

      var pinBtn = document.createElement("button");
      pinBtn.type = "button";
      pinBtn.className = "session-act-btn";
      pinBtn.title = sess.pinned ? "Unpin chat" : "Pin chat";
      pinBtn.setAttribute("aria-label", pinBtn.title);
      pinBtn.textContent = sess.pinned ? "★" : "☆";
      pinBtn.addEventListener("click", function (evt) {
        evt.stopPropagation();
        patchSession(sess.session_id, { pinned: !sess.pinned });
      });

      var renameBtn = document.createElement("button");
      renameBtn.type = "button";
      renameBtn.className = "session-act-btn";
      renameBtn.title = "Rename chat";
      renameBtn.setAttribute("aria-label", "Rename " + sess.title);
      renameBtn.textContent = "✎";
      renameBtn.addEventListener("click", function (evt) {
        evt.stopPropagation();
        if (titleEl.querySelector(".session-rename-input")) return;
        var input = document.createElement("input");
        input.type = "text";
        input.className = "session-rename-input";
        input.maxLength = 120;
        input.value = sess.title || "";
        input.setAttribute("aria-label", "Rename chat");
        var settled = false;
        function finishRename(commit) {
          if (settled) return;
          settled = true;
          var nextTitle = input.value.trim();
          if (commit && nextTitle && nextTitle !== sess.title) {
            patchSession(sess.session_id, { title: nextTitle });
          } else {
            renderTabs();
          }
        }
        input.addEventListener("click", function (e) { e.stopPropagation(); });
        input.addEventListener("keydown", function (e) {
          e.stopPropagation();
          if (e.key === "Enter") {
            e.preventDefault();
            finishRename(true);
          } else if (e.key === "Escape") {
            e.preventDefault();
            finishRename(false);
          }
        });
        input.addEventListener("blur", function () { finishRename(true); });
        titleEl.replaceChildren(input);
        if (typeof input.focus === "function") input.focus();
        if (typeof input.select === "function") input.select();
      });

      var archBtn = document.createElement("button");
      archBtn.type = "button";
      archBtn.className = "session-act-btn";
      archBtn.title = sess.archived ? "Unarchive chat" : "Archive chat";
      archBtn.setAttribute("aria-label", archBtn.title);
      archBtn.textContent = sess.archived ? "↩" : "▤";
      archBtn.addEventListener("click", function (evt) {
        evt.stopPropagation();
        patchSession(sess.session_id, { archived: !sess.archived });
      });

      var closeBtn = document.createElement("button");
      closeBtn.type = "button";
      var confirming = confirmDeleteId === sess.session_id;
      closeBtn.className = "session-act-btn" + (confirming ? " confirm-delete" : "");
      closeBtn.setAttribute("aria-label", confirming ? "Confirm delete " + sess.title : "Delete " + sess.title);
      closeBtn.title = confirming ? "Click again to confirm delete" : "Delete chat";
      closeBtn.textContent = confirming ? "?" : "×";
      closeBtn.addEventListener("click", function (evt) {
        evt.stopPropagation();
        if (confirmDeleteId === sess.session_id) {
          if (confirmDeleteTimer) {
            clearTimeout(confirmDeleteTimer);
            confirmDeleteTimer = null;
          }
          confirmDeleteId = null;
          deleteSession(sess.session_id);
        } else {
          if (confirmDeleteTimer) clearTimeout(confirmDeleteTimer);
          confirmDeleteId = sess.session_id;
          renderTabs();
          confirmDeleteTimer = setTimeout(function () {
            confirmDeleteId = null;
            confirmDeleteTimer = null;
            renderTabs();
          }, 3000);
        }
      });

      actions.appendChild(pinBtn);
      actions.appendChild(renameBtn);
      actions.appendChild(archBtn);
      actions.appendChild(closeBtn);
      wrap.appendChild(btn);
      row.appendChild(wrap);
      row.appendChild(actions);
      sessionTabsEl.appendChild(row);
    });
    updateActiveTitle();
  }

  function renderConfigOptions(options) {
    var nextJson = JSON.stringify(options || []);
    if (nextJson === lastRenderedConfigJson) return;
    lastRenderedConfigJson = nextJson;
    configControlsEl.replaceChildren();
    if (!Array.isArray(options)) return;
    options.forEach(function (opt) {
      if (!opt || !opt.id || !Array.isArray(opt.options) || !opt.options.length) return;
      var current = opt.currentValue !== undefined ? opt.currentValue : opt.current_value;
      var select = document.createElement("select");
      select.className = "form-select form-select-sm control-select";
      select.setAttribute("aria-label", opt.name || opt.id);
      opt.options.forEach(function (choice) {
        if (choice && Array.isArray(choice.options)) {
          var group = document.createElement("optgroup");
          group.label = choice.name || choice.group || "Group";
          choice.options.forEach(function (sub) {
            var o = document.createElement("option");
            o.value = sub.value;
            o.textContent = (opt.name || opt.id) + ": " + (sub.name || sub.value);
            if (sub.value === current) o.selected = true;
            group.appendChild(o);
          });
          select.appendChild(group);
        } else if (choice) {
          var o = document.createElement("option");
          o.value = choice.value;
          o.textContent = (opt.name || opt.id) + ": " + (choice.name || choice.value);
          if (choice.value === current) o.selected = true;
          select.appendChild(o);
        }
      });
      select.addEventListener("change", function () {
        if (!activeSessionId) return;
        fetchWithTimeout("/api/sessions/" + encodeURIComponent(activeSessionId) + "/config", {
          method: "POST",
          credentials: "same-origin",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ config_id: opt.id, value: select.value }),
        })
          .then(parseJsonResponse)
          .then(function (res) {
            if (!res) return;
            if (!res.ok || res.data.error) {
              feedErrorEl.hidden = false;
              feedErrorTextEl.textContent = res.data.error || "Failed to update option.";
            } else if (res.data.config_options) {
              lastRenderedConfigJson = JSON.stringify(res.data.config_options);
            }
          })
          .catch(function () {
            feedErrorEl.hidden = false;
            feedErrorTextEl.textContent = "Failed to update option.";
          });
      });
      configControlsEl.appendChild(select);
    });
  }

  function renderPasteChips() {
    pasteChipsEl.replaceChildren();
    if (!pendingPastes.length && !pendingAttachments.length) {
      pasteChipsEl.hidden = true;
      return;
    }
    pasteChipsEl.hidden = false;
    pendingPastes.forEach(function (item) {
      var chip = document.createElement("span");
      chip.className = "paste-chip";
      chip.textContent = item.name + " · " + item.id + " (" + formatBytes(item.bytes) + ")";
      var rm = document.createElement("button");
      rm.type = "button";
      rm.textContent = "×";
      rm.addEventListener("click", function () {
        pendingPastes = pendingPastes.filter(function (p) { return p.id !== item.id; });
        renderPasteChips();
        saveDraft(activeSessionId);
      });
      chip.appendChild(rm);
      pasteChipsEl.appendChild(chip);
    });
    pendingAttachments.forEach(function (att) {
      var chip = document.createElement("span");
      chip.className = "paste-chip";
      chip.textContent = "[" + att.kind + "] " + att.name + " (" + formatBytes(att.bytes) + ")";
      var rm = document.createElement("button");
      rm.type = "button";
      rm.textContent = "×";
      rm.addEventListener("click", function () {
        pendingAttachments = pendingAttachments.filter(function (a) { return a.id !== att.id; });
        renderPasteChips();
      });
      chip.appendChild(rm);
      pasteChipsEl.appendChild(chip);
    });
  }

  function renderSessionState(data) {
    var sid = data.session.session_id;
    inFlightSessions[sid] = Boolean(data.in_flight);
    renderTabs();
    renderConfigOptions(data.session.config_options || []);
    setAvailableCommands(
      data.commands ||
        (data.session && data.session.meta && data.session.meta.commands) ||
        (data.session && data.session.commands) ||
        []
    );
    renderSessionMeta(data.session.meta);
    feedEl.replaceChildren();
    clearStreamTimer();
    resetStreamingState();
    resetHistoryWindow();
    var msgs = data.messages || [];
    hasMoreOlder = Boolean(data.has_more);
    if (typeof data.oldest_seq === "number") oldestLoadedSeq = data.oldest_seq;
    totalMessages = typeof data.total_messages === "number" ? data.total_messages : msgs.length;
    waitingEl.hidden = msgs.length > 0 || Boolean(data.in_flight);
    msgs.forEach(function (m) {
      recordMessageSeq(m);
      feedEl.appendChild(buildMessageCard(m));
    });
    renderLoadOlderBar();
    if (data.in_flight) {
      var pending = data.pending || {};
      mountStreamingCard(pending.reply || "", pending.thoughts || "", pending.status || "");
    } else {
      setBusy(false);
    }
    maybeScrollToBottom(true);
    if (feedViewportEl) lastScrollTop = feedViewportEl.scrollTop || 0;
  }

  function loadOlderMessages() {
    if (!authenticated || !activeSessionId || !hasMoreOlder || loadingOlder || oldestLoadedSeq === null) {
      return Promise.resolve();
    }
    var targetSid = activeSessionId;
    var reqSeq = selectSeq;
    var cursor = oldestLoadedSeq;
    loadingOlder = true;
    olderLoadError = "";
    renderLoadOlderBar();
    var url =
      "/api/sessions/" +
      encodeURIComponent(targetSid) +
      "/messages?before_seq=" +
      encodeURIComponent(cursor) +
      "&limit=" +
      MESSAGE_PAGE_SIZE;
    return fetchWithTimeout(url, { credentials: "same-origin" })
      .then(parseJsonResponse)
      .then(function (res) {
        if (reqSeq !== selectSeq || activeSessionId !== targetSid) return;
        loadingOlder = false;
        if (!res || !res.ok || !res.data || !Array.isArray(res.data.messages)) {
          olderLoadError = (res && res.data && res.data.error) || "Could not load older messages.";
          renderLoadOlderBar();
          return;
        }
        var older = res.data.messages;
        var prevHeight = feedViewportEl ? feedViewportEl.scrollHeight : 0;
        var prevTop = feedViewportEl ? feedViewportEl.scrollTop : 0;
        var anchor = feedEl.firstChild || (feedEl.children && feedEl.children[0]) || null;
        older.forEach(function (m) {
          recordMessageSeq(m);
          var existing = m.message_id
            ? feedEl.querySelector('article.msg-card[data-message-id="' + m.message_id + '"]')
            : null;
          if (!existing) {
            feedEl.insertBefore(buildMessageCard(m), anchor);
          }
        });
        if (feedViewportEl) {
          var heightDelta = feedViewportEl.scrollHeight - prevHeight;
          if (heightDelta > 0) {
            feedViewportEl.scrollTop = prevTop + heightDelta;
            lastScrollTop = feedViewportEl.scrollTop;
          }
        }
        hasMoreOlder = Boolean(res.data.has_more);
        if (typeof res.data.oldest_seq === "number") {
          oldestLoadedSeq = res.data.oldest_seq;
        }
        if (typeof res.data.total_messages === "number") {
          totalMessages = res.data.total_messages;
        }
        olderLoadError = "";
        renderLoadOlderBar();
      })
      .catch(function () {
        if (reqSeq !== selectSeq || activeSessionId !== targetSid) return;
        loadingOlder = false;
        olderLoadError = "Network error loading older messages.";
        renderLoadOlderBar();
      });
  }

  function reconcileSessionState(data, isDelta) {
    var sid = data.session.session_id;
    var prevInFlight = Boolean(inFlightSessions[sid]);
    var nextInFlight = Boolean(data.in_flight);
    inFlightSessions[sid] = nextInFlight;

    var curSess = sessions.find(function (s) { return s.session_id === sid; });
    if (
      prevInFlight !== nextInFlight ||
      !curSess ||
      curSess.title !== data.session.title ||
      curSess.updated_at !== data.session.updated_at
    ) {
      sessions = sessions.map(function (s) { return s.session_id === sid ? data.session : s; });
      renderTabs();
    }

    renderConfigOptions(data.session.config_options || []);
    if (Array.isArray(data.commands)) {
      setAvailableCommands(data.commands);
    } else if (data.session && data.session.meta && Array.isArray(data.session.meta.commands)) {
      setAvailableCommands(data.session.meta.commands);
    }
    renderSessionMeta(data.session.meta);

    var msgs = data.messages || [];
    if (typeof data.total_messages === "number") {
      totalMessages = data.total_messages;
    }
    if (isDelta) {
      // Delta reconciliation (?after_seq=...) appends only new messages and never wipes loaded history.
      waitingEl.hidden = msgs.length > 0 || nextInFlight || feedEl.children.length > 0;
      if (msgs.length) {
        var wasNearDelta = isNearBottom();
        msgs.forEach(function (m, idx) {
          recordMessageSeq(m);
          var existing = m.message_id
            ? feedEl.querySelector('article.msg-card[data-message-id="' + m.message_id + '"]')
            : null;
          if (existing) return;
          var card = buildMessageCard(m);
          if (!nextInFlight && m.role === "assistant" && idx === msgs.length - 1 && streamingCard && streamingCard.parentNode === feedEl) {
            feedEl.replaceChild(card, streamingCard);
            streamingCard = null;
          } else if (streamingCard && streamingCard.parentNode === feedEl) {
            feedEl.insertBefore(card, streamingCard);
          } else {
            feedEl.appendChild(card);
          }
        });
        maybeScrollToBottom(wasNearDelta);
      }
      renderLoadOlderBar();
    } else {
      var mounted = Array.from(feedEl.querySelectorAll("article.msg-card[data-message-id]"));
      if (mounted.length > msgs.length) {
        renderSessionState(data);
        return;
      }
      for (var i = 0; i < mounted.length; i++) {
        if (mounted[i].dataset.messageId !== msgs[i].message_id) {
          renderSessionState(data);
          return;
        }
      }

      waitingEl.hidden = msgs.length > 0 || nextInFlight;
      if (msgs.length > mounted.length) {
        var wasNear = isNearBottom();
        for (var j = mounted.length; j < msgs.length; j++) {
          var m = msgs[j];
          recordMessageSeq(m);
          var card = buildMessageCard(m);
          if (!nextInFlight && m.role === "assistant" && j === msgs.length - 1 && streamingCard && streamingCard.parentNode === feedEl) {
            feedEl.replaceChild(card, streamingCard);
            streamingCard = null;
          } else if (streamingCard && streamingCard.parentNode === feedEl) {
            feedEl.insertBefore(card, streamingCard);
          } else {
            feedEl.appendChild(card);
          }
        }
        maybeScrollToBottom(wasNear);
      }
      renderLoadOlderBar();
    }

    if (nextInFlight) {
      var pending = data.pending || {};
      var pReply = pending.reply || "";
      var pThoughts = pending.thoughts || "";
      var pStatus = pending.status || "";
      if (!streamingCard || streamingCard.parentNode !== feedEl) {
        mountStreamingCard(pReply, pThoughts, pStatus);
      } else {
        if (pReply.length > streamingReply.length) {
          if (pReply.indexOf(streamingReply) === 0) {
            streamingPendingReply.push(pReply.slice(streamingReply.length));
          } else {
            streamingPendingReply = [];
            streamingReplyReset = true;
          }
          streamingReply = pReply;
          replyDirty = true;
        }
        if (pThoughts.length > streamingThoughtLen) {
          streamingThoughtChunks = [pThoughts];
          streamingThoughtLen = pThoughts.length;
          streamingThoughtTail = pThoughts.slice(-STREAM_THOUGHT_TAIL_CHARS);
          thoughtDirty = true;
        }
        if (pStatus && !streamingReply) {
          setStreamingStatus(pStatus);
        } else if (streamingReply && streamingStatusText) {
          setStreamingStatus("");
        }
        if (replyDirty || (showThoughts && thoughtDirty)) {
          scheduleStreamRender();
        }
      }
    } else {
      clearStreamTimer();
      if (streamingCard && streamingCard.parentNode === feedEl) {
        feedEl.removeChild(streamingCard);
      }
      resetStreamingState();
      setBusy(false);
    }
  }

  function reconcileActiveSession(sessionId) {
    var reqSeq = selectSeq;
    var isDelta = latestLoadedSeq !== null;
    var url =
      "/api/sessions/" +
      encodeURIComponent(sessionId) +
      (isDelta ? "?after_seq=" + encodeURIComponent(latestLoadedSeq) + "&limit=200" : "");
    return fetchWithTimeout(url, { credentials: "same-origin" })
      .then(parseJsonResponse)
      .then(function (res) {
        if (!res || reqSeq !== selectSeq || activeSessionId !== sessionId) return;
        if (!res.ok || !res.data.session) return;
        reconcileSessionState(res.data, isDelta);
      })
      .catch(function () {});
  }

  function connectSse(sessionId) {
    closeSse();
    if (!authenticated || !sessionId) return;
    var es = new EventSource("/api/events?session_id=" + encodeURIComponent(sessionId));
    var hadDisconnect = false;
    sse = es;
    es.onopen = function () {
      if (sse !== es) return;
      stopReconnectPoll();
      setBadge("live", "Connected");
      if (hadDisconnect) {
        hadDisconnect = false;
        reconcileActiveSession(sessionId);
      }
    };
    es.addEventListener("ping", function () {
      if (sse !== es) return;
      stopReconnectPoll();
      setBadge("live", "Connected");
      if (hadDisconnect) {
        hadDisconnect = false;
        reconcileActiveSession(sessionId);
      }
    });
    es.addEventListener("status", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      inFlightSessions[activeSessionId] = true;
      if (!streamingCard) mountStreamingCard("", "", data.message || "");
      else setStreamingStatus(data.message || "");
    });
    es.addEventListener("meta", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      if (data.meta) {
        sessions = sessions.map(function (s) {
          return s.session_id === activeSessionId ? Object.assign({}, s, { meta: data.meta }) : s;
        });
        renderSessionMeta(data.meta);
      }
    });
    es.addEventListener("chunk", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      inFlightSessions[activeSessionId] = true;
      if (!streamingCard) mountStreamingCard("", "", "");
      if (streamingStatusText) setStreamingStatus("");
      var piece = data.text || "";
      if (piece) {
        streamingReply += piece;
        streamingPendingReply.push(piece);
        replyDirty = true;
        scheduleStreamRender();
      }
    });
    es.addEventListener("thought", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      inFlightSessions[activeSessionId] = true;
      if (!streamingCard) mountStreamingCard("", "", "");
      var tChunk = data.text || "";
      appendThoughtText(tChunk);
      thoughtDirty = true;
      if (showThoughts) {
        scheduleStreamRender();
      }
    });
    es.addEventListener("commands", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      setAvailableCommands(data.commands || []);
    });
    es.addEventListener("config", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      renderConfigOptions(data.config_options);
    });
    es.addEventListener("done", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      var wasNear = isNearBottom();
      clearStreamTimer();
      setBusy(false);
      inFlightSessions[activeSessionId] = false;
      if (data.message) {
        recordMessageSeq(data.message);
        totalMessages = Math.max(totalMessages + 1, feedEl.children.length);
        var finalCard = buildMessageCard(data.message);
        if (streamingCard && streamingCard.parentNode === feedEl) {
          feedEl.replaceChild(finalCard, streamingCard);
        } else {
          var exists = data.message.message_id
            ? feedEl.querySelector('[data-message-id="' + data.message.message_id + '"]')
            : null;
          if (!exists) feedEl.appendChild(finalCard);
        }
        renderLoadOlderBar();
      }
      resetStreamingState();
      if (data.session) {
        sessions = sessions.map(function (s) {
          return s.session_id === data.session.session_id ? data.session : s;
        });
      }
      renderTabs();
      var nextOpts = data.config_options || (data.session && data.session.config_options) || [];
      if (nextOpts.length) renderConfigOptions(nextOpts);
      var nextMeta = data.meta || (data.session && data.session.meta);
      if (nextMeta) renderSessionMeta(nextMeta);
      maybeScrollToBottom(wasNear);
    });
    es.addEventListener("turn_error", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      clearStreamTimer();
      setBusy(false);
      inFlightSessions[activeSessionId] = false;
      renderTabs();
      var msg = "Error: " + (data.error || "ACP turn failed");
      if (streamingCard && streamingCard.parentNode === feedEl) {
        setStreamingStatus("");
        var body = streamingCard.querySelector(".msg-body");
        if (body) body.textContent = msg;
      } else {
        feedErrorEl.hidden = false;
        feedErrorTextEl.textContent = msg;
      }
      resetStreamingState();
    });
    es.onerror = function () {
      if (sse === es) {
        hadDisconnect = true;
        setBadge("warn", "Reconnecting...");
        startReconnectPoll(sessionId);
      }
    };
  }

  function selectSession(sessionId) {
    if (activeSessionId !== sessionId) {
      saveDraft(activeSessionId);
      pendingAttachments = [];
    }
    var reqSeq = ++selectSeq;
    activeSessionId = sessionId;
    safeSet(ACTIVE_SESSION_KEY, sessionId);
    hideSlashMenu();
    clearStreamTimer();
    stopReconnectPoll();
    resetStreamingState();
    resetHistoryWindow();
    lastRenderedConfigJson = "";
    setBusy(false);
    renderTabs();
    loadDraft(sessionId);
    feedEl.replaceChildren();
    feedErrorEl.hidden = true;
    if (feedLoadingEl) feedLoadingEl.hidden = false;
    return fetchWithTimeout("/api/sessions/" + encodeURIComponent(sessionId), { credentials: "same-origin" })
      .then(parseJsonResponse)
      .then(function (res) {
        if (feedLoadingEl) feedLoadingEl.hidden = true;
        if (!res || reqSeq !== selectSeq || activeSessionId !== sessionId) return;
        if (!res.ok || !res.data.session) {
          feedErrorEl.hidden = false;
          feedErrorTextEl.textContent = (res.data && res.data.error) || "Could not load session.";
          return;
        }
        renderSessionState(res.data);
        connectSse(sessionId);
      })
      .catch(function () {
        if (feedLoadingEl) feedLoadingEl.hidden = true;
        if (reqSeq !== selectSeq || activeSessionId !== sessionId) return;
        feedErrorEl.hidden = false;
        feedErrorTextEl.textContent = "Could not load session.";
      });
  }

  function loadHarnesses() {
    return fetchWithTimeout("/api/harnesses", { credentials: "same-origin" })
      .then(parseJsonResponse)
      .then(function (res) {
        if (!res || !res.ok) return;
        harnessSelectEl.replaceChildren();
        (res.data.harnesses || []).forEach(function (h) {
          var opt = document.createElement("option");
          opt.value = h.id;
          opt.textContent = h.label + (h.available ? "" : " (unavailable)");
          if (!h.available) opt.disabled = true;
          harnessSelectEl.appendChild(opt);
        });
      });
  }

  function loadSessions() {
    return fetchWithTimeout("/api/sessions", { credentials: "same-origin" })
      .then(parseJsonResponse)
      .then(function (res) {
        if (!res || !res.ok) return null;
        sessions = res.data.sessions || [];
        renderTabs();
        if (!sessions.length) {
          waitingEl.hidden = false;
          feedEl.replaceChildren();
          configControlsEl.replaceChildren();
          renderSessionMeta(null);
          return null;
        }
        var saved = safeGet(ACTIVE_SESSION_KEY);
        var match = sessions.find(function (s) {
          return s.session_id === saved && (inboxFilter === "archived" || !s.archived);
        });
        var firstVisible = sessions.find(function (s) {
          return inboxFilter === "archived" ? Boolean(s.archived) : !s.archived;
        });
        return selectSession((match || firstVisible || sessions[0]).session_id);
      });
  }

  function createSession() {
    if (creatingSession) return Promise.resolve();
    creatingSession = true;
    var harness = harnessSelectEl.value || "agy";
    return fetchWithTimeout("/api/sessions", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ harness: harness }),
    })
      .then(parseJsonResponse)
      .then(function (res) {
        creatingSession = false;
        if (!res) return;
        if (!res.ok || res.data.error) {
          feedErrorEl.hidden = false;
          feedErrorTextEl.textContent = res.data.error || "Failed to create session.";
          return;
        }
        if (res.data.session) {
          var newSid = res.data.session.session_id;
          var preDraft = safeGet(draftKey("__new__"));
          if (preDraft && !safeGet(draftKey(newSid))) {
            safeSet(draftKey(newSid), preDraft);
            clearDraft("__new__");
          }
          sessions.unshift(res.data.session);
          if (res.data.commands) setAvailableCommands(res.data.commands);
          if (isMobileViewport()) setMobileDrawer(false);
          return selectSession(newSid);
        }
      })
      .catch(function () {
        creatingSession = false;
        feedErrorEl.hidden = false;
        feedErrorTextEl.textContent = "Failed to create session.";
      });
  }

  function deleteSession(sessionId) {
    return fetchWithTimeout("/api/sessions/" + encodeURIComponent(sessionId), {
      method: "DELETE",
      credentials: "same-origin",
    })
      .then(parseJsonResponse)
      .then(function (res) {
        if (!res) return;
        if (!res.ok) {
          feedErrorEl.hidden = false;
          feedErrorTextEl.textContent = res.data.error || "Failed to delete session.";
          return;
        }
        delete inFlightSessions[sessionId];
        clearDraft(sessionId);
        sessions = sessions.filter(function (s) { return s.session_id !== sessionId; });
        if (activeSessionId === sessionId) {
          activeSessionId = sessions.length ? sessions[0].session_id : null;
        }
        renderTabs();
        if (activeSessionId) return selectSession(activeSessionId);
        closeSse();
        clearStreamTimer();
        resetStreamingState();
        resetHistoryWindow();
        lastRenderedConfigJson = "";
        setBusy(false);
        feedEl.replaceChildren();
        configControlsEl.replaceChildren();
        renderSessionMeta(null);
        waitingEl.hidden = false;
      })
      .catch(function () {
        feedErrorEl.hidden = false;
        feedErrorTextEl.textContent = "Failed to delete session.";
      });
  }

  function sendMessage() {
    if (btnSendEl.disabled || creatingSession) return;
    var originalDraft = chatInputEl.value;
    var originalPastes = pendingPastes.slice();
    var originalAttachments = pendingAttachments.slice();
    var text = originalDraft;
    if (!text.trim() && !originalPastes.length && !originalAttachments.length) return;
    if (!activeSessionId) {
      createSession().then(function () {
        if (activeSessionId) sendMessage();
      });
      return;
    }
    var targetSessionId = activeSessionId;
    var pastes = originalPastes.slice();
    var attachments = originalAttachments.slice();
    if (utf8Bytes(text) >= PASTE_THRESHOLD_BYTES) {
      var pid = nextPasteId();
      pastes.push({ id: pid, name: "Pasted file", bytes: utf8Bytes(text), text: text });
      text = "See attached pasted file (" + pid + ").";
    }
    chatInputEl.value = "";
    hideSlashMenu();
    pendingPastes = [];
    pendingAttachments = [];
    autoResizeInput();
    renderPasteChips();
    waitingEl.hidden = true;
    feedErrorEl.hidden = true;

    var userChips = pastes.concat(
      attachments.map(function (a) {
        return { id: a.id, name: "[" + a.kind + "] " + a.name, bytes: a.bytes };
      })
    );
    var userCard = buildMessageCard({ role: "user", content: text, pastes: userChips });
    feedEl.appendChild(userCard);
    inFlightSessions[targetSessionId] = true;
    mountStreamingCard("", "", "");

    function restoreUnsentDraft(errMsg) {
      if (activeSessionId !== targetSessionId) return;
      clearStreamTimer();
      setBusy(false);
      inFlightSessions[targetSessionId] = false;
      renderTabs();
      if (userCard.parentNode === feedEl) feedEl.removeChild(userCard);
      if (streamingCard && streamingCard.parentNode === feedEl) feedEl.removeChild(streamingCard);
      resetStreamingState();
      if (!chatInputEl.value && !pendingPastes.length && !pendingAttachments.length) {
        chatInputEl.value = originalDraft;
        pendingPastes = originalPastes.slice();
        pendingAttachments = originalAttachments.slice();
        autoResizeInput();
        saveDraft(targetSessionId);
        renderPasteChips();
      }
      feedErrorEl.hidden = false;
      feedErrorTextEl.textContent = errMsg;
    }

    fetchWithTimeout("/api/sessions/" + encodeURIComponent(targetSessionId) + "/prompt", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: text, pastes: pastes, attachments: attachments }),
    })
      .then(parseJsonResponse)
      .then(function (res) {
        if (!res) return;
        if (!res.ok || res.data.error) {
          restoreUnsentDraft(res.data.error || "Request failed");
          return;
        }
        // Only clear saved draft after the server accepts the prompt (202 Accepted).
        clearDraft(targetSessionId);
        if (res.data.user_message) {
          recordMessageSeq(res.data.user_message);
          totalMessages = Math.max(totalMessages + 1, feedEl.children.length);
          if (res.data.user_message.message_id) {
            userCard.dataset.messageId = res.data.user_message.message_id;
          }
          if (typeof res.data.user_message.created_seq === "number") {
            userCard.dataset.createdSeq = String(res.data.user_message.created_seq);
          }
          renderLoadOlderBar();
        }
        if (res.data.session) {
          sessions = sessions.map(function (s) {
            return s.session_id === res.data.session.session_id ? res.data.session : s;
          });
          renderTabs();
        }
      })
      .catch(function () {
        restoreUnsentDraft("Network error sending prompt. Your draft was restored.");
      });
  }

  chatInputEl.addEventListener("input", function () {
    autoResizeInput();
    saveDraft(activeSessionId);
    var val = chatInputEl.value || "";
    if (val.charAt(0) === "/" && val.indexOf("\n") === -1 && val.indexOf(" ") === -1) {
      renderSlashMenu(val);
    } else {
      hideSlashMenu();
    }
  });

  function showMediaError(msg) {
    if (!feedErrorEl || !feedErrorTextEl) return;
    feedErrorEl.hidden = false;
    feedErrorTextEl.textContent = msg;
  }

  function queueMediaFile(file) {
    if (!file || typeof FileReader === "undefined") return;
    var mime = String(file.type || "");
    var kind = mime.indexOf("image/") === 0 ? "image" : (mime.indexOf("audio/") === 0 ? "audio" : "");
    if (!kind) {
      showMediaError("Unsupported file type; select an image or audio file.");
      return;
    }
    if (kind === "image" && !promptCapabilities.image) {
      showMediaError("Active ACP model does not support image attachments.");
      return;
    }
    if (kind === "audio" && !promptCapabilities.audio) {
      showMediaError("Active ACP model does not support audio attachments.");
      return;
    }
    if (pendingAttachments.length >= 4) {
      showMediaError("Maximum of 4 media attachments per prompt.");
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      showMediaError("Media attachment exceeds the 10 MB size limit.");
      return;
    }
    var reader = new FileReader();
    reader.onload = function () {
      var res = String(reader.result || "");
      var idx = res.indexOf(",");
      if (idx === -1) return;
      pendingAttachments.push({
        id: kind + "-" + Date.now().toString(36) + "-" + (++pasteCounter),
        kind: kind,
        name: file.name || kind,
        mime_type: mime,
        data_b64: res.slice(idx + 1),
        bytes: file.size || 0,
      });
      renderPasteChips();
    };
    reader.readAsDataURL(file);
  }

  if (btnAttachMediaEl && mediaInputEl) {
    btnAttachMediaEl.addEventListener("click", function () {
      mediaInputEl.click();
    });
    mediaInputEl.addEventListener("change", function () {
      Array.from(mediaInputEl.files || []).forEach(queueMediaFile);
      mediaInputEl.value = "";
    });
  }

  window.addEventListener("beforeunload", function () {
    saveDraft(activeSessionId);
  });

  chatInputEl.addEventListener("paste", function (evt) {
    var files = evt.clipboardData && evt.clipboardData.files;
    if (files && files.length) {
      Array.from(files).forEach(queueMediaFile);
    }
    var clip = evt.clipboardData && evt.clipboardData.getData("text/plain");
    if (!clip) return;
    var size = utf8Bytes(clip);
    if (size >= PASTE_THRESHOLD_BYTES) {
      evt.preventDefault();
      var pid = nextPasteId();
      pendingPastes.push({ id: pid, name: "Pasted file", bytes: size, text: clip });
      renderPasteChips();
      saveDraft(activeSessionId);
    }
  });

  chatInputEl.addEventListener("keydown", function (evt) {
    if (slashMenuEl && !slashMenuEl.hidden) {
      var items = Array.from(slashMenuEl.querySelectorAll(".slash-item"));
      if (evt.key === "ArrowDown" && items.length) {
        evt.preventDefault();
        slashSelectedIndex = (slashSelectedIndex + 1) % items.length;
        items.forEach(function (el, idx) { el.classList.toggle("active", idx === slashSelectedIndex); });
        return;
      }
      if (evt.key === "ArrowUp" && items.length) {
        evt.preventDefault();
        slashSelectedIndex = (slashSelectedIndex - 1 + items.length) % items.length;
        items.forEach(function (el, idx) { el.classList.toggle("active", idx === slashSelectedIndex); });
        return;
      }
      if ((evt.key === "Tab" || evt.key === "Enter") && items.length) {
        var chosen = items[slashSelectedIndex >= 0 ? slashSelectedIndex : 0];
        if (chosen && chosen.dataset.cmd) {
          evt.preventDefault();
          insertSlashCommand(chosen.dataset.cmd);
          return;
        }
      }
      if (evt.key === "Escape") {
        evt.preventDefault();
        hideSlashMenu();
        return;
      }
    }
    if (evt.key === "Enter" && !evt.shiftKey) {
      evt.preventDefault();
      sendMessage();
    }
  });

  if (btnSlashCmdsEl) {
    btnSlashCmdsEl.addEventListener("click", function () {
      if (slashMenuEl && !slashMenuEl.hidden) hideSlashMenu();
      else renderSlashMenu("");
    });
  }

  if (inboxFiltersEl) {
    inboxFiltersEl.addEventListener("click", function (evt) {
      var btn = evt.target && evt.target.closest ? evt.target.closest(".inbox-filter-btn") : null;
      if (!btn || !btn.dataset.filter) return;
      inboxFilter = btn.dataset.filter;
      inboxFiltersEl.querySelectorAll(".inbox-filter-btn").forEach(function (b) {
        b.classList.toggle("active", b === btn);
      });
      renderTabs();
    });
  }

  composerFormEl.addEventListener("submit", function (evt) {
    evt.preventDefault();
    sendMessage();
  });

  btnCancelEl.addEventListener("click", function () {
    if (!activeSessionId) return;
    fetchWithTimeout("/api/sessions/" + encodeURIComponent(activeSessionId) + "/cancel", {
      method: "POST",
      credentials: "same-origin",
    }).catch(function () {});
  });

  btnNewChatEl.addEventListener("click", function () {
    createSession();
  });

  if (btnEmptyNewChatEl) {
    btnEmptyNewChatEl.addEventListener("click", function () {
      createSession();
    });
  }

  if (btnRetryLoadEl) {
    btnRetryLoadEl.addEventListener("click", function () {
      if (activeSessionId) selectSession(activeSessionId);
    });
  }

  if (sessionSearchEl) {
    sessionSearchEl.addEventListener("input", renderTabs);
  }

  if (btnSidebarToggleEl) {
    btnSidebarToggleEl.addEventListener("click", function () {
      if (isMobileViewport()) {
        setMobileDrawer(!viewerViewEl.classList.contains("sidebar-open"));
      } else {
        var collapsed = viewerViewEl.classList.toggle("sidebar-collapsed");
        btnSidebarToggleEl.setAttribute("aria-expanded", collapsed ? "false" : "true");
      }
    });
  }

  if (sidebarBackdropEl) {
    sidebarBackdropEl.addEventListener("click", function () {
      setMobileDrawer(false);
    });
  }

  document.addEventListener("keydown", function (evt) {
    if (evt.key === "Escape" && viewerViewEl.classList.contains("sidebar-open")) {
      setMobileDrawer(false);
    }
  });

  if (btnLoadOlderEl) {
    btnLoadOlderEl.addEventListener("click", function () {
      loadOlderMessages();
    });
  }

  if (feedViewportEl) {
    feedViewportEl.addEventListener("scroll", function () {
      var curTop = feedViewportEl.scrollTop || 0;
      userPinnedToBottom = isNearBottom();
      if (userPinnedToBottom && jumpLatestEl) {
        jumpLatestEl.hidden = true;
      }
      if (curTop < lastScrollTop && curTop <= 80 && hasMoreOlder && !loadingOlder && !olderLoadError) {
        loadOlderMessages();
      }
      lastScrollTop = curTop;
    }, { passive: true });
  }

  if (jumpLatestEl) {
    jumpLatestEl.addEventListener("click", function () {
      userPinnedToBottom = true;
      maybeScrollToBottom(true);
    });
  }

  if (btnThemeToggleEl) {
    btnThemeToggleEl.addEventListener("click", function () {
      var next = currentTheme === "light" ? "dark" : "light";
      safeSet(THEME_STORAGE_KEY, next);
      applyTheme(next);
    });
  }

  window.addEventListener("online", function () {
    if (authenticated && activeSessionId) {
      reconcileActiveSession(activeSessionId);
      if (!sse || sse.readyState === EventSource.CLOSED) connectSse(activeSessionId);
    }
  });

  document.addEventListener("visibilitychange", function () {
    if (!document.hidden && authenticated && activeSessionId) {
      reconcileActiveSession(activeSessionId);
      if (!sse || sse.readyState === EventSource.CLOSED) connectSse(activeSessionId);
    }
  });

  toggleThoughtsEl.addEventListener("change", function () {
    showThoughts = Boolean(toggleThoughtsEl.checked);
    safeSet(THOUGHT_STORAGE_KEY, showThoughts ? "1" : "0");
    applyThoughtVisibility();
  });

  btnLogoutEl.addEventListener("click", function () {
    fetchWithTimeout("/api/logout", { method: "POST", credentials: "same-origin" }).finally(showLogin);
  });

  loginFormEl.addEventListener("submit", function (evt) {
    evt.preventDefault();
    loginErrEl.hidden = true;
    fetchWithTimeout("/api/login", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: loginUserEl.value, password: loginPassEl.value }),
    })
      .then(function (resp) {
        return parseJsonResponse(resp, { ignoreAuthRedirect: true });
      })
      .then(function (res) {
        if (!res) return;
        if (!res.ok) {
          loginErrEl.hidden = false;
          loginErrEl.textContent = res.data.error || "Login failed";
          return;
        }
        showChat();
        loadHarnesses().then(loadSessions);
      })
      .catch(function () {
        loginErrEl.hidden = false;
        loginErrEl.textContent = "Login failed";
      });
  });

  var initialTheme = safeGet(THEME_STORAGE_KEY);
  if (!initialTheme && window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches) {
    initialTheme = "light";
  }
  applyTheme(initialTheme === "light" ? "light" : "dark");

  showThoughts = safeGet(THOUGHT_STORAGE_KEY) === "1";
  toggleThoughtsEl.checked = showThoughts;

  fetchWithTimeout("/api/session", { credentials: "same-origin" })
    .then(function (resp) {
      if (!resp.ok) {
        showLogin();
        return;
      }
      showChat();
      loadHarnesses().then(loadSessions);
    })
    .catch(showLogin);
})();
