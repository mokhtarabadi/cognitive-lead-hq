/* Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
   Multi-tab ACP Brain chat client: two-pane inbox, slow-network resilience, Light/Dark theme, telemetry, Markdown, OpenUI, Mermaid 12.4.1, and copyable XML. */
(function () {
  "use strict";

  var PASTE_THRESHOLD_BYTES = 4096;
  var FETCH_TIMEOUT_MS = 25000;
  var MAX_DRAFT_BYTES = 262144;
  var MESSAGE_PAGE_SIZE = 20;
  var STREAM_THOUGHT_TAIL_CHARS = 8192;
  var MAX_VOICE_SECONDS = 180;
  var MAX_MEDIA_BYTES = 10 * 1024 * 1024;
  var MAX_VOICE_MEDIA_TOTAL = 4;
  var VOICE_IDB_NAME = "bv_voice_drafts_v1";
  var VOICE_IDB_STORE = "clips";
  var VOICE_IDB_MAX_TOTAL_BYTES = 40 * 1024 * 1024;
  var FONT_SCALE_KEY = "bv_font_scale_v1";
  var FONT_SCALE_MIN = 0.85;
  var FONT_SCALE_MAX = 1.35;
  var FONT_SCALE_STEP = 0.05;
  var FONT_SCALE_DEFAULT = 1.0;
  var VOICE_MIME_CANDIDATES = ["audio/webm;codecs=opus", "audio/ogg;codecs=opus", "audio/webm", "audio/mp4"];
  var THOUGHT_STORAGE_KEY = "bv_show_thoughts";
  var ACTIVE_SESSION_KEY = "bv_active_session";
  var THEME_STORAGE_KEY = "bv_theme";
  var FOCUS_STORAGE_KEY = "bv_focus_mode";
  var SIDEBAR_COLLAPSED_KEY = "bv_sidebar_collapsed";
  var DRAFT_PREFIX = "bv_draft:";
  var REVIEW_COMMENTS_PREFIX = "bv_review_comments:";
  var NOTIFY_ENABLED_KEY = "bv_notify_enabled";
  var NOTIFY_UNFOCUSED_KEY = "bv_notify_unfocused_only";
  var NOTIFY_SOUND_KEY = "bv_notify_sound";
  var NOTIFY_PREVIEW_KEY = "bv_notify_preview";
  var NOTIFY_TITLE_BASE = "Brain ACP Chat";
  var NOTIFY_PREVIEW_CHARS = 120;
  var SESSION_PIN_CEILING_MS = 800;
  var MAX_REVIEW_COMMENTS_BYTES = 64 * 1024;
  var MAX_COMMENT_QUOTE_CHARS = 1200;
  var MAX_COMMENT_PREVIEW_CHARS = 160;
  var MAX_QUEUED_COMMENTS = 25;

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
  var btnFocusModeEl = document.getElementById("btn-focus-mode");
  var btnFullscreenToggleEl = document.getElementById("btn-fullscreen-toggle");
  var focusRestoreBarEl = document.getElementById("focus-restore-bar");
  var btnExitFocusEl = document.getElementById("btn-exit-focus");
  var btnFocusFullscreenEl = document.getElementById("btn-focus-fullscreen");
  var selectionPopoverEl = document.getElementById("selection-comment-popover");
  var btnSelectionCommentEl = document.getElementById("btn-selection-comment");
  var selectionEditorEl = document.getElementById("selection-comment-editor");
  var selectionLocationEl = document.getElementById("selection-comment-location");
  var selectionQuoteEl = document.getElementById("selection-comment-quote");
  var selectionInputEl = document.getElementById("selection-comment-input");
  var selectionErrorEl = document.getElementById("selection-comment-error");
  var btnSelectionSaveEl = document.getElementById("btn-selection-comment-save");
  var btnSelectionCancelEl = document.getElementById("btn-selection-comment-cancel");
  var reviewCommentsTrayEl = document.getElementById("review-comments-tray");
  var reviewCommentsCountEl = document.getElementById("review-comments-count");
  var btnClearReviewCommentsEl = document.getElementById("btn-clear-review-comments");
  var reviewCommentsListEl = document.getElementById("review-comments-list");
  var btnThemeToggleEl = document.getElementById("btn-theme-toggle");
  var btnNotifySettingsEl = document.getElementById("btn-notify-settings");
  var notifyPopoverEl = document.getElementById("notify-popover");
  var btnRelaySettingsEl = document.getElementById("btn-relay-settings");
  var relayPopoverEl = document.getElementById("relay-popover");
  var relayStatusBarEl = document.getElementById("relay-status-bar");
  var relayProjectBadgeEl = document.getElementById("relay-project-badge");
  var relayGateBadgeEl = document.getElementById("relay-gate-badge");
  var relayDeliveryBadgeEl = document.getElementById("relay-delivery-badge");
  var relayWorkingBadgeEl = document.getElementById("relay-working-badge");
  var relayWorkingTextEl = document.getElementById("relay-working-text");
  var relayWorkingTimer = null;
  var relayWorkingCreatedAt = 0;
  var relayPausedBadgeEl = document.getElementById("relay-paused-badge");
  var btnRelayPauseEl = document.getElementById("btn-relay-pause");
  var relayProjectRootEl = document.getElementById("relay-project-root");
  var relayModeSelectEl = document.getElementById("relay-mode-select");
  var relayDriverSelectEl = document.getElementById("relay-driver-select");
  var relayTmuxSessionEl = document.getElementById("relay-tmux-session");
  var relayTmuxWindowEl = document.getElementById("relay-tmux-window");
  var relayHandsCliEl = document.getElementById("relay-hands-cli");
  var relayAutoSpawnEl = document.getElementById("relay-auto-spawn");
  var relayTelegramPingEl = document.getElementById("relay-telegram-ping");
  var relayErrorEl = document.getElementById("relay-error");
  var btnRelaySaveEl = document.getElementById("btn-relay-save");
  var btnRelayUnbindEl = document.getElementById("btn-relay-unbind");
  var btnRelayCreateTokenEl = document.getElementById("btn-relay-create-token");
  var relayTokenOutputEl = document.getElementById("relay-token-output");
  var notifyPermissionStatusEl = document.getElementById("notify-permission-status");
  var btnNotifyPermissionEl = document.getElementById("btn-notify-permission");
  var toggleNotifyEnabledEl = document.getElementById("toggle-notify-enabled");
  var toggleNotifyUnfocusedEl = document.getElementById("toggle-notify-unfocused");
  var toggleNotifySoundEl = document.getElementById("toggle-notify-sound");
  var toggleNotifyPreviewEl = document.getElementById("toggle-notify-preview");
  var btnNotifyTestEl = document.getElementById("btn-notify-test");
  var btnLogoutEl = document.getElementById("btn-logout");
  var btnInstallAppEl = document.getElementById("btn-install-app");
  var btnFontDecEl = document.getElementById("btn-font-dec");
  var btnFontResetEl = document.getElementById("btn-font-reset");
  var btnFontIncEl = document.getElementById("btn-font-inc");
  var a11yStatusEl = document.getElementById("bv-a11y-status");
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
  var voiceTrayEl = document.getElementById("voice-tray");
  var voiceRecDotEl = document.getElementById("voice-rec-dot");
  var voiceStatusEl = document.getElementById("voice-status");
  var voiceTimerEl = document.getElementById("voice-timer");
  var voicePreviewAudioEl = document.getElementById("voice-preview-audio");
  var voiceMetaEl = document.getElementById("voice-meta");
  var voiceClipsListEl = document.getElementById("voice-clips-list");
  var btnVoiceAddEl = document.getElementById("btn-voice-add");
  var btnVoiceDownloadEl = document.getElementById("btn-voice-download");
  var voiceCountBadgeEl = document.getElementById("voice-count-badge");
  var btnVoiceStopEl = document.getElementById("btn-voice-stop");
  var btnVoiceCancelEl = document.getElementById("btn-voice-cancel");
  var btnVoiceDeleteEl = document.getElementById("btn-voice-delete");
  var btnVoiceSendEl = document.getElementById("btn-voice-send");
  var pasteChipsEl = document.getElementById("paste-chips");
  var mediaInputEl = document.getElementById("media-file-input");
  var btnAttachMediaEl = document.getElementById("btn-attach-media");
  var btnRecordVoiceEl = document.getElementById("btn-record-voice");
  var slashMenuEl = document.getElementById("slash-menu");
  var phrasesMenuEl = document.getElementById("phrases-menu");
  var btnPasteClipboardEl = document.getElementById("btn-paste-clipboard");
  var btnQuickPhrasesEl = document.getElementById("btn-quick-phrases");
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
  var focusMode = false;
  var focusEnteredByFullscreen = false;
  var openActionSessionId = null;
  var swipeGesture = null;
  var suppressNextTabClick = false;
  var suppressClickTimer = null;
  var pendingComments = [];
  var commentCounter = 0;
  var activeSelectionDraft = null;
  var editingCommentId = null;
  var selectionPopoverOpen = false;
  var suppressPopoverOutsideClick = false;
  var selectionDebounceTimer = null;
  var commentJumpTimer = null;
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
  var phrasesSelectedIndex = 0;
  var GOLDEN_PHRASES = Object.freeze([
    { category: "Gate", label: "Approve plan", text: "Approved" },
    { category: "Gate", label: "Approve closure", text: "Approved for closure" },
    { category: "Gate", label: "Close task", text: "Close task" },
    { category: "Handoff", label: "QA adversarial test", text: "[QA Engineer], please perform adversarial testing." },
    { category: "Handoff", label: "Final code review", text: "[Code Reviewer], please perform the final review." },
    { category: "Persona", label: "Software Architect", text: "[Software Architect], " },
    { category: "Persona", label: "Senior Programmer", text: "[Senior Programmer], " },
    { category: "Persona", label: "Sprint Strategist", text: "[Sprint Strategist], " },
    { category: "Workflow", label: "Start today's work", text: "Start today's work" },
    { category: "Workflow", label: "Run retrospective", text: "run retrospective" }
  ]);
  var confirmDeleteId = null;
  var confirmDeleteTimer = null;
  var oldestLoadedSeq = null;
  var latestLoadedSeq = null;
  var hasMoreOlder = false;
  var totalMessages = 0;
  var loadingOlder = false;
  var olderLoadError = "";
  var lastScrollTop = 0;
  var sessionPinActive = false;
  var sessionPinSeq = 0;
  var sessionPinObserver = null;
  var sessionPinRaf = 0;
  var sessionPinStable = 0;
  var sessionPinLastHeight = 0;
  var sessionPinStartedAt = 0;
  var sessionPinFrames = 0;
  var sessionPinTimer = null;
  var notifySwReg = null;
  var notifyUnread = 0;
  var notifyEnabled = false;
  var notifyUnfocusedOnly = true;
  var notifySound = false;
  var notifyPreview = false;
  var voiceState = "idle";
  var voiceCaptureToken = 0;
  var activeVoiceStream = null;
  var activeMediaRecorder = null;
  var voiceChunks = [];
  var voiceMimeType = "";
  var voiceStartedAt = 0;
  var voiceElapsedSec = 0;
  var voiceTimerInterval = null;
  var voiceAutoStopped = false;
  var pendingVoiceClip = null;
  var sessionDraftVoiceClips = new Map();
  var sessionDraftAttachments = new Map();
  var hydratedVoiceSessions = new Set();
  var sessionSwitchGen = 0;
  var voiceClipSeq = 0;
  var currentFontScale = FONT_SCALE_DEFAULT;
  var voiceIdbPromise = null;
  var deferredInstallPrompt = null;
  var installPromptBusy = false;

  /**
   * Render a Bootstrap Icon + screen-reader label inside a button using pure DOM APIs.
   * Never uses innerHTML; falls back to textContent for minimal test stubs.
   */
  function setButtonIcon(btn, iconClass, label, opts) {
    if (!btn) return;
    var text = String(label || "");
    var titleText = opts && opts.title ? String(opts.title) : text;
    // Allow row-level icon controls to carry unique context-qualified aria-labels while keeping concise tooltip titles.
    var ariaText = opts && opts.ariaLabel ? String(opts.ariaLabel) : titleText;
    if (typeof btn.setAttribute === "function") {
      btn.setAttribute("aria-label", ariaText);
      btn.setAttribute("title", titleText);
    }
    if (btn.classList && typeof btn.classList.add === "function") {
      btn.classList.add("btn-icon-only");
    }
    if (typeof document.createElement === "function" && typeof btn.replaceChildren === "function") {
      var icon = document.createElement("i");
      icon.className = "bi " + iconClass;
      if (typeof icon.setAttribute === "function") icon.setAttribute("aria-hidden", "true");
      var sr = document.createElement("span");
      sr.className = "sr-only";
      sr.textContent = text;
      btn.replaceChildren(icon, sr);
    } else {
      btn.textContent = text;
    }
  }

  /** Toggle the mic icon inside #btn-record-voice without removing #voice-count-badge. */
  function syncRecordVoiceIcon(isActive) {
    if (!btnRecordVoiceEl) return;
    var cls = "bi " + (isActive ? "bi-mic-fill" : "bi-mic");
    if (typeof btnRecordVoiceEl.querySelector === "function") {
      var existing = btnRecordVoiceEl.querySelector("i");
      if (existing) {
        existing.className = cls;
        return;
      }
    }
    if (Array.isArray(btnRecordVoiceEl.children)) {
      for (var i = 0; i < btnRecordVoiceEl.children.length; i++) {
        var child = btnRecordVoiceEl.children[i];
        if (child && String(child.tagName || "").toUpperCase() === "I") {
          child.className = cls;
          return;
        }
      }
    }
  }

  /** Return true when running inside an installed standalone PWA window. */
  function isStandalonePwa() {
    try {
      if (typeof window !== "undefined" && window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) {
        return true;
      }
      if (typeof navigator !== "undefined" && navigator.standalone === true) {
        return true;
      }
    } catch (err) {
      // Ignore matchMedia errors in older browsers or stubs.
    }
    return false;
  }

  /** Wire Chrome/Edge beforeinstallprompt and appinstalled events to #btn-install-app. */
  function installBrainPwaPrompt() {
    if (!btnInstallAppEl || typeof window === "undefined" || typeof window.addEventListener !== "function") {
      return;
    }
    if (isStandalonePwa()) {
      btnInstallAppEl.hidden = true;
      return;
    }
    window.addEventListener("beforeinstallprompt", function (ev) {
      if (isStandalonePwa()) {
        btnInstallAppEl.hidden = true;
        return;
      }
      if (ev && typeof ev.preventDefault === "function") ev.preventDefault();
      deferredInstallPrompt = ev;
      btnInstallAppEl.disabled = false;
      btnInstallAppEl.hidden = false;
    });
    window.addEventListener("appinstalled", function () {
      deferredInstallPrompt = null;
      installPromptBusy = false;
      btnInstallAppEl.disabled = false;
      btnInstallAppEl.hidden = true;
      announceA11y("Brain ACP Chat installed");
    });
    btnInstallAppEl.addEventListener("click", function () {
      if (installPromptBusy || !deferredInstallPrompt) return;
      installPromptBusy = true;
      btnInstallAppEl.disabled = true;
      var promptEvent = deferredInstallPrompt;
      deferredInstallPrompt = null;
      var p;
      try {
        p = promptEvent.prompt();
      } catch (err) {
        installPromptBusy = false;
        btnInstallAppEl.disabled = false;
        btnInstallAppEl.hidden = true;
        return;
      }
      Promise.resolve(p)
        .then(function () { return promptEvent.userChoice; })
        .then(function (choice) {
          if (choice && choice.outcome === "accepted") {
            announceA11y("Brain ACP Chat installed");
          }
        })
        .catch(function () {
          // Dismissed or unavailable prompt must never throw.
        })
        .then(function () {
          installPromptBusy = false;
          btnInstallAppEl.disabled = false;
          btnInstallAppEl.hidden = true;
        });
    });
  }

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
    var voiceBlocking = voiceState === "requesting" || voiceState === "recording" || voiceState === "sending";
    btnSendEl.disabled = Boolean(busy) || voiceBlocking;
    btnCancelEl.hidden = !busy;
    if (btnVoiceSendEl) {
      btnVoiceSendEl.disabled = Boolean(busy) || voiceState !== "preview";
    }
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
      // On desktop keep aria-expanded reflecting collapsed state; on mobile drawer is closed.
      if (btnSidebarToggleEl) {
        var collapsed = viewerViewEl && viewerViewEl.classList.contains("sidebar-collapsed");
        btnSidebarToggleEl.setAttribute("aria-expanded", isMobileViewport() ? "false" : (collapsed ? "false" : "true"));
      }
    }
  }

  function applyPersistedSidebarCollapsed() {
    // Desktop collapse persists across reloads; mobile drawer state is never persisted.
    if (!viewerViewEl) return;
    var storedCollapsed = safeGet(SIDEBAR_COLLAPSED_KEY);
    var collapsed = storedCollapsed === "1" || storedCollapsed === "true";
    viewerViewEl.classList.toggle("sidebar-collapsed", collapsed);
    if (btnSidebarToggleEl) {
      if (isMobileViewport()) {
        btnSidebarToggleEl.setAttribute("aria-expanded", viewerViewEl.classList.contains("sidebar-open") ? "true" : "false");
      } else {
        btnSidebarToggleEl.setAttribute("aria-expanded", collapsed ? "false" : "true");
      }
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

  /**
   * Stop the session-switch bottom pin without changing the user's scroll intent flag
   * unless the caller is leaving the chat surface.
   */
  function cancelSessionPin() {
    sessionPinActive = false;
    sessionPinStable = 0;
    if (sessionPinTimer && typeof clearTimeout === "function") {
      clearTimeout(sessionPinTimer);
    }
    sessionPinTimer = null;
    if (sessionPinObserver) {
      try {
        sessionPinObserver.disconnect();
      } catch (_err) {
        /* Observer teardown must never throw into the chat UI. */
      }
      sessionPinObserver = null;
    }
    if (sessionPinRaf && typeof cancelAnimationFrame === "function") {
      cancelAnimationFrame(sessionPinRaf);
    }
    sessionPinRaf = 0;
  }

  /**
   * Snap the feed viewport to the current scrollHeight and keep the jump control hidden.
   */
  function pinFeedToBottom() {
    if (!feedViewportEl) return;
    feedViewportEl.scrollTop = feedViewportEl.scrollHeight;
    userPinnedToBottom = true;
    if (jumpLatestEl) jumpLatestEl.hidden = true;
    lastScrollTop = feedViewportEl.scrollTop || 0;
  }

  /**
   * Release the settle hold after the layout clock stops, leaving the user pinned.
   */
  function releaseSessionPinHold() {
    sessionPinActive = false;
    sessionPinStable = 0;
    if (sessionPinTimer && typeof clearTimeout === "function") {
      clearTimeout(sessionPinTimer);
    }
    sessionPinTimer = null;
    if (sessionPinObserver) {
      try {
        sessionPinObserver.disconnect();
      } catch (_err) {
        /* Ignore disconnect failures from partial DOM mocks. */
      }
      sessionPinObserver = null;
    }
    sessionPinRaf = 0;
  }

  /**
   * One settle frame: re-pin while content-visibility grows the feed.
   * Two stable frames or 30 frames stop rAF, but the observer stays until the 800ms ceiling.
   */
  function onSessionPinFrame() {
    if (!sessionPinActive || sessionPinSeq !== selectSeq || !userPinnedToBottom) {
      releaseSessionPinHold();
      return;
    }
    var height = feedViewportEl ? feedViewportEl.scrollHeight : 0;
    pinFeedToBottom();
    sessionPinFrames += 1;
    if (height === sessionPinLastHeight) {
      sessionPinStable += 1;
    } else {
      sessionPinStable = 0;
      sessionPinLastHeight = height;
    }
    // Stop the animation clock once layout is stable, but keep the late-growth observer.
    if (sessionPinStable >= 2 || sessionPinFrames >= 30) {
      sessionPinRaf = 0;
      return;
    }
    scheduleSessionPinFrame();
  }

  /**
   * Queue the next settle frame. A synchronous animation clock is allowed to
   * finish the bounded loop, but a re-entry guard prevents runaway recursion.
   */
  function scheduleSessionPinFrame() {
    if (typeof requestAnimationFrame !== "function") {
      releaseSessionPinHold();
      return;
    }
    var busy = false;
    sessionPinRaf = requestAnimationFrame(function () {
      if (busy) return;
      busy = true;
      try {
        onSessionPinFrame();
      } finally {
        busy = false;
      }
    });
  }

  /**
   * Pin a newly rendered session to the true bottom while estimated card heights settle.
   * @param {number} reqSeq selectSeq captured when the session load started.
   */
  function pinToBottomOnSessionLoad(reqSeq) {
    cancelSessionPin();
    if (reqSeq !== selectSeq || !feedViewportEl) return;
    userPinnedToBottom = true;
    sessionPinActive = true;
    sessionPinSeq = reqSeq;
    sessionPinStable = 0;
    sessionPinFrames = 0;
    sessionPinStartedAt = Date.now();
    pinFeedToBottom();
    sessionPinLastHeight = feedViewportEl.scrollHeight;
    if (feedEl && typeof ResizeObserver === "function") {
      var pinObserver = new ResizeObserver(function () {
        // A disconnected observer from a previous session must not move the new feed.
        if (sessionPinObserver !== pinObserver) return;
        if (!sessionPinActive || sessionPinSeq !== reqSeq || selectSeq !== reqSeq || !userPinnedToBottom) return;
        pinFeedToBottom();
      });
      sessionPinObserver = pinObserver;
      try {
        sessionPinObserver.observe(feedEl);
      } catch (_err) {
        sessionPinObserver = null;
      }
    }
    scheduleSessionPinFrame();
    if (typeof setTimeout === "function") {
      sessionPinTimer = setTimeout(function () {
        if (sessionPinSeq === reqSeq) releaseSessionPinHold();
      }, SESSION_PIN_CEILING_MS);
    }
    if (typeof document !== "undefined" && document.fonts && document.fonts.ready && typeof document.fonts.ready.then === "function") {
      document.fonts.ready.then(function () {
        // Late font metrics can grow scrollHeight after the settle loop ends.
        if (reqSeq === selectSeq && userPinnedToBottom) pinFeedToBottom();
      }).catch(function () {});
    }
  }

  /**
   * User scroll intent cancels the settle hold so later height growth cannot yank the feed.
   */
  function onSessionPinUserIntent() {
    if (sessionPinActive) cancelSessionPin();
  }

  /** Read a persisted notify flag, falling back when storage is empty. */
  function readNotifyFlag(key, fallback) {
    var raw = safeGet(key);
    if (raw === null || raw === undefined || raw === "") return fallback;
    return raw === "1" || raw === "true";
  }

  /** Persist one notify flag as 1/0. */
  function writeNotifyFlag(key, value) {
    safeSet(key, value ? "1" : "0");
  }

  /** True when the chat tab is hidden or unfocused. */
  function isNotifyTabUnfocused() {
    if (typeof document !== "undefined" && document.hidden) return true;
    if (typeof document !== "undefined" && document.visibilityState === "hidden") return true;
    if (typeof document !== "undefined" && typeof document.hasFocus === "function" && !document.hasFocus()) return true;
    return false;
  }

  /** Render the four Notification permission states with text only. */
  function renderNotifyPermissionState() {
    if (!notifyPermissionStatusEl) return;
    var state = "unsupported";
    if (typeof Notification !== "undefined" && Notification && typeof Notification.permission === "string") {
      state = Notification.permission;
    }
    if (state === "granted") notifyPermissionStatusEl.textContent = "Notifications allowed";
    else if (state === "denied") notifyPermissionStatusEl.textContent = "Notifications blocked";
    else if (state === "default") notifyPermissionStatusEl.textContent = "Permission not requested";
    else notifyPermissionStatusEl.textContent = "Notifications unsupported";
  }

  /** Close the alerts popover and sync the header button. */
  function closeNotifyPopover() {
    if (notifyPopoverEl) notifyPopoverEl.hidden = true;
    if (btnNotifySettingsEl) btnNotifySettingsEl.setAttribute("aria-expanded", "false");
  }

  var activeRelaySession = null;
  var activeRelayGate = null;
  var relayExportBusy = false;
  var relayPauseBusy = false;

  /** Close the Project & Relay popover and wipe a one-time minted token. */
  function closeRelayPopover() {
    if (relayPopoverEl) relayPopoverEl.hidden = true;
    if (btnRelaySettingsEl) btnRelaySettingsEl.setAttribute("aria-expanded", "false");
    if (relayTokenOutputEl) {
      relayTokenOutputEl.value = "";
      relayTokenOutputEl.hidden = true;
    }
  }

  /** Toggle the Project & Relay popover from the header bind trigger. */
  function toggleRelayPopover() {
    if (!relayPopoverEl) return;
    var opening = relayPopoverEl.hidden !== false;
    if (!opening) {
      closeRelayPopover();
      return;
    }
    closeNotifyPopover();
    relayPopoverEl.hidden = false;
    if (btnRelaySettingsEl) btnRelaySettingsEl.setAttribute("aria-expanded", "true");
    fillRelayForm(activeRelaySession);
  }

  /** Copy the active session binding into the popover fields using text-safe values. */
  function fillRelayForm(session) {
    var sess = session || {};
    var target = sess.hands_target || {};
    if (relayProjectRootEl) relayProjectRootEl.value = sess.project_root || "";
    if (relayModeSelectEl) relayModeSelectEl.value = sess.relay_mode || "manual";
    // Driver and window stay operator-controlled; missing values fall back to inbox/hands.
    if (relayDriverSelectEl) relayDriverSelectEl.value = target.driver === "tmux" ? "tmux" : "inbox";
    if (relayTmuxSessionEl) relayTmuxSessionEl.value = target.tmux_session || "";
    if (relayTmuxWindowEl) relayTmuxWindowEl.value = target.tmux_window || "hands";
    if (relayHandsCliEl) relayHandsCliEl.value = target.hands_cli || "";
    if (relayAutoSpawnEl) relayAutoSpawnEl.checked = Boolean(target.auto_spawn);
    if (relayTelegramPingEl) relayTelegramPingEl.checked = Boolean(target.telegram_ping);
    if (relayErrorEl) {
      relayErrorEl.hidden = true;
      relayErrorEl.textContent = "";
    }
  }

  /**
   * Show or clear the last Hands delivery badge.
   * Uses textContent and title only so handoff ids cannot inject HTML.
   */
  function setRelayDeliveryBadge(text, title) {
    if (!relayDeliveryBadgeEl) return;
    var value = String(text || "");
    relayDeliveryBadgeEl.textContent = value;
    relayDeliveryBadgeEl.title = String(title || "");
    relayDeliveryBadgeEl.hidden = !value;
  }

  /** Parse epoch-millisecond numbers, numeric strings, or ISO-8601 UTC timestamps. */
  function parseTimestampMs(val) {
    if (typeof val === "number" && isFinite(val) && val > 0) return val;
    if (typeof val === "string") {
      var trimmed = val.trim();
      if (!trimmed) return 0;
      var numeric = Number(trimmed);
      if (isFinite(numeric) && numeric > 0) return numeric;
      var parsed = Date.parse(trimmed);
      if (isFinite(parsed) && parsed > 0) return parsed;
    }
    return 0;
  }

  /** Format elapsed lamp time as mm:ss from epoch milliseconds or ISO-8601 UTC strings. */
  function formatElapsedMmSs(createdAtMs, nowMs) {
    var now = parseTimestampMs(nowMs);
    if (!now) now = Date.now();
    var start = parseTimestampMs(createdAtMs);
    if (!start) start = now;
    var elapsed = Math.max(0, Math.floor((now - start) / 1000));
    var minutes = Math.floor(elapsed / 60);
    var seconds = elapsed % 60;
    return (minutes < 10 ? "0" : "") + minutes + ":" + (seconds < 10 ? "0" : "") + seconds;
  }

  /** Stop the Hands Working elapsed timer without changing the badge text. */
  function stopRelayWorkingTimer() {
    if (relayWorkingTimer !== null) {
      clearInterval(relayWorkingTimer);
      relayWorkingTimer = null;
    }
  }

  /** Hide the Hands Working lamp and clear its timer and text. */
  function clearRelayWorkingBadge() {
    stopRelayWorkingTimer();
    relayWorkingCreatedAt = 0;
    if (relayWorkingBadgeEl) {
      relayWorkingBadgeEl.hidden = true;
      if (relayWorkingBadgeEl.classList) {
        relayWorkingBadgeEl.classList.remove("is-working", "is-acked", "is-failed");
      }
    }
    if (relayWorkingTextEl) relayWorkingTextEl.textContent = "";
    if (relayWorkingBadgeEl) relayWorkingBadgeEl.title = "";
  }

  /**
   * Render the harness-agnostic Hands Working lamp.
   * Text uses textContent only so a handoff id or error cannot inject HTML.
   */
  function renderRelayWorkingBadge(handoff, state, extraText) {
    if (!relayWorkingBadgeEl || !relayWorkingTextEl) return;
    var row = handoff || {};
    var handoffId = String(row.handoff_id || "");
    relayWorkingBadgeEl.hidden = false;
    if (relayWorkingBadgeEl.classList) {
      relayWorkingBadgeEl.classList.remove("is-working", "is-acked", "is-failed");
    }
    if (state === "working") {
      if (relayWorkingBadgeEl.classList) relayWorkingBadgeEl.classList.add("is-working");
      relayWorkingCreatedAt = parseTimestampMs(row.created_at) || Date.now();
      var paint = function () {
        relayWorkingTextEl.textContent =
          "Hands working · " + formatElapsedMmSs(relayWorkingCreatedAt, Date.now());
        relayWorkingBadgeEl.title = relayWorkingTextEl.textContent;
      };
      stopRelayWorkingTimer();
      paint();
      relayWorkingTimer = setInterval(paint, 1000);
      return;
    }
    stopRelayWorkingTimer();
    if (state === "acked") {
      if (relayWorkingBadgeEl.classList) relayWorkingBadgeEl.classList.add("is-acked");
      relayWorkingTextEl.textContent = "Hands replied · " + handoffId;
      relayWorkingBadgeEl.title = relayWorkingTextEl.textContent;
      return;
    }
    if (relayWorkingBadgeEl.classList) relayWorkingBadgeEl.classList.add("is-failed");
    var reason = String(extraText || row.error || "delivery failed");
    relayWorkingTextEl.textContent = "Hands failed · " + reason;
    relayWorkingBadgeEl.title = relayWorkingTextEl.textContent;
  }

  /** Hydrate the lamp from a session or relay payload, or clear it when idle. */
  function hydrateRelayWorkingBadge(activeHandoff) {
    if (activeHandoff && activeHandoff.handoff_id) {
      renderRelayWorkingBadge(activeHandoff, "working");
      return;
    }
    clearRelayWorkingBadge();
  }

  /** Show an inline relay error without destroying XML copy actions. */
  function setRelayError(message) {
    if (!relayErrorEl) return;
    var text = String(message || "");
    relayErrorEl.textContent = text;
    relayErrorEl.hidden = !text;
    if (relayProjectBadgeEl && text) {
      relayProjectBadgeEl.classList.add("is-error");
      relayProjectBadgeEl.classList.remove("is-active");
    }
  }

  /**
   * Render the Project & Relay strip from session and gate state.
   * Uses textContent only so Brain labels cannot inject HTML.
   */
  function renderRelayStrip(session, classification, inFlight) {
    if (session) activeRelaySession = session;
    var sess = activeRelaySession || {};
    var bound = Boolean(sess.project_root);
    var mode = sess.relay_mode || "manual";
    var slug = sess.project_slug || "";
    if (classification !== undefined) activeRelayGate = classification || null;
    var gate = activeRelayGate;
    var paused = Boolean(sess.relay_paused);
    var autoRounds = Number(sess.auto_hotfix_rounds || 0);
    if (relayProjectBadgeEl) {
      var label = bound ? ((slug || "project") + " · " + mode) : "Manual · Unbound";
      // Auto loops stay visible on the project badge until the session pauses.
      if (bound && mode === "auto" && autoRounds > 0) {
        label += " · loop " + autoRounds + "/3";
      }
      relayProjectBadgeEl.textContent = label;
      relayProjectBadgeEl.classList.remove("is-active", "is-error", "is-auto");
      if (inFlight || relayExportBusy) relayProjectBadgeEl.classList.add("is-active");
      if (bound && mode === "auto" && !paused) relayProjectBadgeEl.classList.add("is-auto");
    }
    if (relayGateBadgeEl) {
      var gateLabel = gate && gate.gate_required ? String(gate.gate_label || "Action required") : "";
      relayGateBadgeEl.textContent = gateLabel;
      relayGateBadgeEl.hidden = !gateLabel;
    }
    // Pause badge and toggle use textContent / aria only so Brain labels cannot inject HTML.
    if (relayPausedBadgeEl) {
      var pauseReason = String(sess.relay_pause_reason || "");
      relayPausedBadgeEl.textContent = pauseReason ? "Paused · " + pauseReason : "Paused";
      relayPausedBadgeEl.hidden = !paused;
    }
    if (btnRelayPauseEl) {
      btnRelayPauseEl.hidden = !bound;
      btnRelayPauseEl.setAttribute("aria-pressed", paused ? "true" : "false");
      setButtonIcon(
        btnRelayPauseEl,
        paused ? "bi-play-circle" : "bi-pause-circle",
        paused ? "Resume relay" : "Pause relay",
        {
          title: paused ? "Resume relay" : "Pause relay",
          ariaLabel: paused ? "Resume relay" : "Pause relay",
        }
      );
    }
    if (relayStatusBarEl) relayStatusBarEl.hidden = false;
  }

  /**
   * Toggle the operator pause kill switch for the active bound session.
   * Resume sends reset_loop so a halted auto-loop can continue after review.
   */
  function toggleRelayPause() {
    if (!activeSessionId || relayPauseBusy) return;
    var paused = Boolean(activeRelaySession && activeRelaySession.relay_paused);
    var path = paused ? "/relay/resume" : "/relay/pause";
    var payload = paused ? { reset_loop: true } : {};
    // Bind the response to the session that started the request.
    var targetSessionId = activeSessionId;
    relayPauseBusy = true;
    if (btnRelayPauseEl) {
      btnRelayPauseEl.disabled = true;
      btnRelayPauseEl.setAttribute("aria-busy", "true");
    }
    function clearRelayPauseBusy() {
      relayPauseBusy = false;
      if (btnRelayPauseEl) {
        btnRelayPauseEl.disabled = false;
        btnRelayPauseEl.setAttribute("aria-busy", "false");
      }
    }
    fetchWithTimeout("/api/sessions/" + encodeURIComponent(targetSessionId) + path, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-Requested-With": "brain-viewer" },
      body: JSON.stringify(payload),
    })
      .then(parseJsonResponse)
      .then(function (res) {
        clearRelayPauseBusy();
        if (!res) return;
        if (!res.ok || !res.data.session) {
          if (activeSessionId === targetSessionId) {
            var reason = (res.data && res.data.error) || "Failed to update relay pause";
            setRelayError(reason);
            announceA11y(reason);
          }
          return;
        }
        // Keep the in-memory session list current even if the operator switched chats.
        sessions = sessions.map(function (s) {
          return s.session_id === res.data.session.session_id ? res.data.session : s;
        });
        if (activeSessionId !== targetSessionId) return;
        activeRelaySession = res.data.session;
        setRelayError("");
        renderRelayStrip(res.data.session, activeRelayGate, false);
        announceA11y(res.data.session.relay_paused ? "Relay paused" : "Relay resumed");
      })
      .catch(function () {
        clearRelayPauseBusy();
        if (activeSessionId !== targetSessionId) return;
        setRelayError("Failed to update relay pause");
        announceA11y("Failed to update relay pause");
      });
  }

  /**
   * Export one assistant Hands XML card into the bound project inbox.
   * Success copies the one-line trigger pointer. Failures stay inline.
   */
  function exportRelayXml(msg, exportBtn) {
    if (!msg || !activeSessionId) return;
    if (relayExportBusy) return;
    var messageId = msg.message_id || "";
    if (!messageId) return;
    // Capture the session that started the export so a later switch cannot paint a stale error.
    var targetSessionId = activeSessionId;
    relayExportBusy = true;
    renderRelayStrip(activeRelaySession, activeRelayGate, true);
    if (exportBtn) {
      exportBtn.disabled = true;
      if (typeof exportBtn.setAttribute === "function") {
        exportBtn.setAttribute("aria-busy", "true");
      }
    }
    fetchWithTimeout("/api/sessions/" + encodeURIComponent(targetSessionId) + "/relay/export", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-Requested-With": "brain-viewer" },
      body: JSON.stringify({ message_id: messageId }),
    })
      .then(parseJsonResponse)
      .then(function (res) {
        relayExportBusy = false;
        // Ignore UI mutations when the operator already switched away from the exporting session.
        if (activeSessionId !== targetSessionId) return;
        renderRelayStrip(activeRelaySession, activeRelayGate, false);
        if (!res) return;
        if (!res.ok) {
          var reason = (res.data && res.data.error) || ("HTTP " + res.status);
          setRelayError(reason);
          announceA11y(reason);
          if (exportBtn) {
            exportBtn.disabled = false;
            exportBtn.setAttribute("aria-busy", "false");
            if (exportBtn.classList) exportBtn.classList.add("is-error");
          }
          return;
        }
        var trigger = String((res.data && res.data.trigger_text) || "");
        var warning = String((res.data && res.data.tmux_warning) || "");
        if (exportBtn) {
          setButtonIcon(exportBtn, "bi-check2", "Exported", {
            title: "Exported",
            ariaLabel: "Exported",
          });
          exportBtn.disabled = false;
          exportBtn.setAttribute("aria-busy", "false");
          if (exportBtn.classList) exportBtn.classList.remove("is-error");
        }
        if (trigger) {
          copyTextToClipboard(trigger).catch(function () {});
        }
        announceA11y(warning ? "Exported with tmux fallback" : "Exported");
        // Inbox fallback still copies the trigger, then surfaces the tmux warning inline.
        setRelayError(warning);
      })
      .catch(function () {
        relayExportBusy = false;
        if (activeSessionId !== targetSessionId) return;
        renderRelayStrip(activeRelaySession, activeRelayGate, false);
        setRelayError("Export failed");
        announceA11y("Export failed");
        if (exportBtn) {
          exportBtn.disabled = false;
          exportBtn.setAttribute("aria-busy", "false");
          if (exportBtn.classList) exportBtn.classList.add("is-error");
        }
      });
  }

  /** PATCH the active session binding and refresh the relay strip. */
  function saveRelayBinding(payload) {
    if (!activeSessionId) {
      setRelayError("Select a chat before binding a project");
      return;
    }
    fetchWithTimeout("/api/sessions/" + encodeURIComponent(activeSessionId), {
      method: "PATCH",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-Requested-With": "brain-viewer" },
      body: JSON.stringify(payload),
    })
      .then(parseJsonResponse)
      .then(function (res) {
        if (!res) return;
        if (!res.ok || !res.data.session) {
          var reason = (res.data && res.data.error) || "Failed to save binding";
          if (res.status === 409 && res.data && res.data.existing_session_id) {
            reason = reason + " (" + res.data.existing_session_id + ")";
          }
          setRelayError(reason);
          announceA11y(reason);
          return;
        }
        sessions = sessions.map(function (s) {
          return s.session_id === res.data.session.session_id ? res.data.session : s;
        });
        setRelayError("");
        renderRelayStrip(res.data.session, activeRelayGate, false);
        fillRelayForm(res.data.session);
        announceA11y(res.data.session.project_root ? "Project bound" : "Project unbound");
        if (activeSessionId) selectSession(activeSessionId);
      })
      .catch(function () {
        setRelayError("Failed to save binding");
      });
  }

  /** Bind the Project & Relay popover controls. Missing DOM ids are ignored. */
  function installBrainRelayUi() {
    closeRelayPopover();
    if (btnRelayPauseEl) {
      btnRelayPauseEl.addEventListener("click", function (evt) {
        if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
        toggleRelayPause();
      });
    }
    if (btnRelaySettingsEl) {
      btnRelaySettingsEl.addEventListener("click", function (evt) {
        if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
        toggleRelayPopover();
      });
    }
    if (btnRelaySaveEl) {
      btnRelaySaveEl.addEventListener("click", function () {
        var root = relayProjectRootEl ? String(relayProjectRootEl.value || "").trim() : "";
        var mode = relayModeSelectEl ? String(relayModeSelectEl.value || "manual") : "manual";
        var driver = relayDriverSelectEl && relayDriverSelectEl.value === "tmux" ? "tmux" : "inbox";
        var windowName = relayTmuxWindowEl ? String(relayTmuxWindowEl.value || "").trim() : "";
        var target = {
          driver: driver,
          tmux_session: relayTmuxSessionEl ? String(relayTmuxSessionEl.value || "").trim() : "",
          tmux_window: windowName || "hands",
          hands_cli: relayHandsCliEl ? String(relayHandsCliEl.value || "") : "",
          auto_spawn: Boolean(relayAutoSpawnEl && relayAutoSpawnEl.checked),
          telegram_ping: Boolean(relayTelegramPingEl && relayTelegramPingEl.checked),
        };
        saveRelayBinding({
          project_root: root,
          relay_mode: mode,
          hands_target: target,
        });
      });
    }
    if (btnRelayUnbindEl) {
      btnRelayUnbindEl.addEventListener("click", function () {
        saveRelayBinding({ project_root: "" });
      });
    }
    if (btnRelayCreateTokenEl) {
      btnRelayCreateTokenEl.addEventListener("click", function () {
        fetchWithTimeout("/api/tokens", {
          method: "POST",
          credentials: "same-origin",
          headers: { "Content-Type": "application/json", "X-Requested-With": "brain-viewer" },
          body: JSON.stringify({ label: "browser", scopes: ["read", "chat", "relay"] }),
        })
          .then(parseJsonResponse)
          .then(function (res) {
            if (!res) return;
            if (!res.ok || !res.data.token) {
              var reason = (res.data && res.data.error) || "Token create failed";
              setRelayError(reason);
              announceA11y(reason);
              return;
            }
            if (relayTokenOutputEl) {
              relayTokenOutputEl.hidden = false;
              relayTokenOutputEl.value = String(res.data.token);
            }
            announceA11y("API token created");
          })
          .catch(function () {
            setRelayError("Token create failed");
          });
      });
    }
    renderRelayStrip(activeRelaySession, activeRelayGate, false);
  }

  /** Toggle the alerts popover from the header button. */
  function toggleNotifyPopover() {
    if (!notifyPopoverEl) return;
    var opening = notifyPopoverEl.hidden !== false;
    notifyPopoverEl.hidden = !opening;
    if (btnNotifySettingsEl) btnNotifySettingsEl.setAttribute("aria-expanded", opening ? "true" : "false");
    if (opening) renderNotifyPermissionState();
  }

  /** Restore the base document title and clear the unread badge. */
  function clearNotifyTitle() {
    notifyUnread = 0;
    if (typeof document !== "undefined") document.title = NOTIFY_TITLE_BASE;
  }

  /** Prefix the document title with the unread notification count. */
  function bumpNotifyTitle() {
    notifyUnread += 1;
    if (typeof document !== "undefined") {
      document.title = "(" + notifyUnread + ") " + NOTIFY_TITLE_BASE;
    }
  }

  /** Strip control characters and cap a preview snippet. */
  function sanitizeNotifyPreview(text) {
    var cleaned = String(text || "").replace(/[\u0000-\u001f\u007f]/g, " ").replace(/\s+/g, " ").trim();
    if (cleaned.length > NOTIFY_PREVIEW_CHARS) cleaned = cleaned.slice(0, NOTIFY_PREVIEW_CHARS);
    return cleaned;
  }

  /** Optional short chime. Missing or blocked AudioContext is ignored. */
  function playNotifyChime() {
    if (!notifySound) return;
    try {
      var Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      var ctx = new Ctx();
      var osc = ctx.createOscillator();
      var gain = ctx.createGain();
      osc.frequency.value = 660;
      gain.gain.value = 0.03;
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.08);
    } catch (_err) {
      /* Audio is optional and must not break notification delivery. */
    }
  }

  /**
   * Show one notification through the service worker, then the Notification constructor.
   * Denied or missing APIs return without throwing.
   */
  function showBrainNotification(title, body, sessionId) {
    var payload = { body: body, tag: "bv-turn", data: { session_id: sessionId || "" } };
    var granted = typeof Notification !== "undefined" && Notification && Notification.permission === "granted";
    if (!granted) return;
    try {
      if (notifySwReg && typeof notifySwReg.showNotification === "function") {
        Promise.resolve(notifySwReg.showNotification(title, payload)).catch(function () {});
        playNotifyChime();
        return;
      }
    } catch (_swErr) {
      /* Fall through to the page Notification constructor. */
    }
    try {
      if (typeof Notification === "function") {
        new Notification(title, { body: body, tag: "bv-turn" });
        playNotifyChime();
      }
    } catch (_noteErr) {
      /* Unsupported constructors degrade to the title badge only. */
    }
  }

  /**
   * Deliver a turn notification when settings allow it.
   * Cancelled turns are ignored. Preview stays off unless the operator enabled it.
   */
  function deliverTurnNotification(kind, data) {
    if (!notifyEnabled) return;
    if (kind === "done" && data && data.stop_reason === "cancelled") return;
    if (notifyUnfocusedOnly && !isNotifyTabUnfocused()) return;
    var body = "Reply ready";
    var title = NOTIFY_TITLE_BASE;
    if (kind === "turn_error") {
      title = "Brain ACP Chat error";
      body = "Turn failed";
    } else if (kind === "relay_gate") {
      title = (data && data.project_slug ? "[" + data.project_slug + "] " : "Brain ACP Chat — ") + ((data && data.gate_label) || "Action required");
      body = (data && data.gate_label) || "Action required";
    } else if (notifyPreview && data && data.message && data.message.content) {
      body = sanitizeNotifyPreview(data.message.content) || "Reply ready";
    }
    showBrainNotification(title, body, data && data.session_id);
    bumpNotifyTitle();
  }

  /** Register the zero-cache worker. Missing serviceWorker support is ignored. */
  function registerBrainNotifyWorker() {
    if (!navigator.serviceWorker || typeof navigator.serviceWorker.register !== "function") return;
    try {
      navigator.serviceWorker.register("/sw.js").then(function (reg) {
        notifySwReg = reg || null;
      }).catch(function () {
        notifySwReg = null;
      });
    } catch (_err) {
      notifySwReg = null;
    }
  }

  /** Apply checkbox state from storage defaults. */
  function syncNotifyControlsFromState() {
    if (toggleNotifyEnabledEl) toggleNotifyEnabledEl.checked = notifyEnabled;
    if (toggleNotifyUnfocusedEl) toggleNotifyUnfocusedEl.checked = notifyUnfocusedOnly;
    if (toggleNotifySoundEl) toggleNotifySoundEl.checked = notifySound;
    if (toggleNotifyPreviewEl) toggleNotifyPreviewEl.checked = notifyPreview;
  }

  /** Bind alerts UI, permission click, and service-worker focus messages. */
  function installBrainNotifications() {
    notifyEnabled = readNotifyFlag(NOTIFY_ENABLED_KEY, false);
    notifyUnfocusedOnly = readNotifyFlag(NOTIFY_UNFOCUSED_KEY, true);
    notifySound = readNotifyFlag(NOTIFY_SOUND_KEY, false);
    notifyPreview = readNotifyFlag(NOTIFY_PREVIEW_KEY, false);
    syncNotifyControlsFromState();
    renderNotifyPermissionState();
    closeNotifyPopover();
    registerBrainNotifyWorker();

    if (btnNotifySettingsEl) {
      btnNotifySettingsEl.addEventListener("click", function (evt) {
        if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
        toggleNotifyPopover();
      });
    }
    if (btnNotifyPermissionEl) {
      btnNotifyPermissionEl.addEventListener("click", function () {
        // Permission is requested only from this explicit click, never on page load.
        if (typeof Notification === "undefined" || typeof Notification.requestPermission !== "function") {
          renderNotifyPermissionState();
          return;
        }
        try {
          Promise.resolve(Notification.requestPermission()).then(function () {
            renderNotifyPermissionState();
          }).catch(function () {
            renderNotifyPermissionState();
          });
        } catch (_err) {
          renderNotifyPermissionState();
        }
      });
    }
    function bindToggle(el, key, setter) {
      if (!el) return;
      el.addEventListener("change", function () {
        setter(Boolean(el.checked));
        writeNotifyFlag(key, Boolean(el.checked));
      });
    }
    bindToggle(toggleNotifyEnabledEl, NOTIFY_ENABLED_KEY, function (v) { notifyEnabled = v; });
    bindToggle(toggleNotifyUnfocusedEl, NOTIFY_UNFOCUSED_KEY, function (v) { notifyUnfocusedOnly = v; });
    bindToggle(toggleNotifySoundEl, NOTIFY_SOUND_KEY, function (v) { notifySound = v; });
    bindToggle(toggleNotifyPreviewEl, NOTIFY_PREVIEW_KEY, function (v) { notifyPreview = v; });
    if (btnNotifyTestEl) {
      btnNotifyTestEl.addEventListener("click", function () {
        if (typeof Notification === "undefined" || !Notification || Notification.permission !== "granted") {
          if (notifyPermissionStatusEl) notifyPermissionStatusEl.textContent = "Grant browser permission first";
          playNotifyChime();
          return;
        }
        showBrainNotification(NOTIFY_TITLE_BASE, "Test notification", activeSessionId || "");
      });
    }
    if (typeof document !== "undefined" && typeof document.addEventListener === "function") {
      document.addEventListener("click", function (evt) {
        if (!notifyPopoverEl || notifyPopoverEl.hidden !== false) return;
        var target = evt && evt.target;
        if (notifyPopoverEl.contains && target && notifyPopoverEl.contains(target)) return;
        if (btnNotifySettingsEl && target === btnNotifySettingsEl) return;
        if (btnNotifySettingsEl && btnNotifySettingsEl.contains && target && btnNotifySettingsEl.contains(target)) return;
        closeNotifyPopover();
      });
    }
    if (navigator.serviceWorker && typeof navigator.serviceWorker.addEventListener === "function") {
      navigator.serviceWorker.addEventListener("message", function (evt) {
        var data = evt && evt.data;
        if (!data || data.type !== "bv-focus-session" || !data.session_id) return;
        if (authenticated) selectSession(String(data.session_id));
      });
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
        setButtonIcon(btnLoadOlderEl, "bi-arrow-clockwise", "Retry loading older messages");
      } else if (loadingOlder) {
        setButtonIcon(btnLoadOlderEl, "bi-hourglass-split", "Loading older messages...");
      } else {
        setButtonIcon(btnLoadOlderEl, "bi-clock-history", "Load older messages");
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
      setButtonIcon(
        btnThemeToggleEl,
        currentTheme === "light" ? "bi-moon-stars" : "bi-sun",
        currentTheme === "light" ? "Dark" : "Light",
        { title: currentTheme === "light" ? "Switch to dark theme" : "Switch to light theme" }
      );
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

  function toggleTheme() {
    var next = currentTheme === "light" ? "dark" : "light";
    safeSet(THEME_STORAGE_KEY, next);
    applyTheme(next);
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
    if (btnRecordVoiceEl) {
      btnRecordVoiceEl.hidden = !promptCapabilities.audio;
    }
    if (!promptCapabilities.audio && voiceState !== "idle") {
      clearVoiceState();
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
    clearAllVoiceDrafts();
    focusEnteredByFullscreen = false;
    applyFocusMode(false, { ephemeral: true });
    exitBrowserFullscreen();
    setOpenActionSession(null);
    closeSelectionPopover();
    if (selectionDebounceTimer) {
      clearTimeout(selectionDebounceTimer);
      selectionDebounceTimer = null;
    }
    if (commentJumpTimer) {
      clearTimeout(commentJumpTimer);
      commentJumpTimer = null;
    }
    pendingComments = [];
    cancelSessionPin();
    closeNotifyPopover();
    closeRelayPopover();
    activeRelaySession = null;
    activeRelayGate = null;
    clearRelayWorkingBadge();
    setRelayDeliveryBadge("", "");
    renderRelayStrip(null, null, false);
    clearNotifyTitle();
    renderReviewCommentsTray();
    swipeGesture = null;
    suppressNextTabClick = false;
    if (suppressClickTimer) {
      clearTimeout(suppressClickTimer);
      suppressClickTimer = null;
    }
    setBusy(false);
    resetStreamingState();
    resetHistoryWindow();
    lastRenderedConfigJson = "";
    inFlightSessions = Object.create(null);
    pendingPastes = [];
    pendingAttachments = [];
    hidePhrasesMenu();
    if (chatInputEl) chatInputEl.value = "";
    renderPasteChips();
    autoResizeInput();
    setAvailableCommands([]);
    updateMediaCapabilities(null);
    loginViewEl.hidden = false;
    loginViewEl.inert = false;
    if (typeof loginViewEl.removeAttribute === "function") loginViewEl.removeAttribute("aria-hidden");
    viewerViewEl.hidden = true;
    viewerViewEl.inert = true;
    if (typeof viewerViewEl.setAttribute === "function") viewerViewEl.setAttribute("aria-hidden", "true");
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
    loginViewEl.inert = true;
    if (typeof loginViewEl.setAttribute === "function") loginViewEl.setAttribute("aria-hidden", "true");
    viewerViewEl.hidden = false;
    viewerViewEl.inert = false;
    if (typeof viewerViewEl.removeAttribute === "function") viewerViewEl.removeAttribute("aria-hidden");
    sessionControlsEl.hidden = false;
    btnLogoutEl.hidden = false;
    if (btnSidebarToggleEl) btnSidebarToggleEl.hidden = false;
    applyPersistedSidebarCollapsed();
    if (safeGet(FOCUS_STORAGE_KEY) === "1") {
      applyFocusMode(true, { ephemeral: true });
    } else {
      syncFullscreenButtons();
    }
  }

  /** Return true when the browser Fullscreen API currently has an active fullscreen element. */
  function isBrowserFullscreen() {
    return Boolean(document && (document.fullscreenElement || document.webkitFullscreenElement));
  }

  /** Sync Fullscreen toggle labels and aria-pressed state across header and floating restore pill. */
  function syncFullscreenButtons() {
    var isFs = isBrowserFullscreen();
    if (btnFullscreenToggleEl) {
      setButtonIcon(
        btnFullscreenToggleEl,
        isFs ? "bi-fullscreen-exit" : "bi-fullscreen",
        isFs ? "Exit FS" : "Fullscreen",
        { title: isFs ? "Exit fullscreen" : "Toggle fullscreen focus mode" }
      );
      btnFullscreenToggleEl.setAttribute("aria-pressed", isFs ? "true" : "false");
      if (btnFullscreenToggleEl.classList) btnFullscreenToggleEl.classList.toggle("is-active", isFs);
    }
    if (btnFocusFullscreenEl) {
      setButtonIcon(
        btnFocusFullscreenEl,
        isFs ? "bi-fullscreen-exit" : "bi-fullscreen",
        isFs ? "Exit FS" : "Fullscreen",
        { title: isFs ? "Exit fullscreen" : "Toggle browser fullscreen" }
      );
      btnFocusFullscreenEl.setAttribute("aria-pressed", isFs ? "true" : "false");
      if (btnFocusFullscreenEl.classList) btnFocusFullscreenEl.classList.toggle("is-active", isFs);
    }
  }

  /** Safely exit browser fullscreen without throwing when unsupported or not active. */
  function exitBrowserFullscreen() {
    if (!isBrowserFullscreen()) return;
    var exitFn = document && (document.exitFullscreen || document.webkitExitFullscreen);
    if (typeof exitFn !== "function") return;
    try {
      Promise.resolve(exitFn.call(document)).catch(function () {});
    } catch (err) {
      // Ignore fullscreen teardown errors in restricted browser contexts.
    }
  }

  /** Enable or disable Focus Mode (collapsing sidebar, header, and meta bar with a floating restore pill). */
  function applyFocusMode(enabled, opts) {
    var next = Boolean(enabled) && authenticated;
    focusMode = next;
    if (viewerViewEl && viewerViewEl.classList) {
      viewerViewEl.classList.toggle("focus-mode", next);
    }
    if (next) {
      // Close any open drawers or popovers so no backdrop or menu stays stranded in focus mode.
      setMobileDrawer(false);
      setOpenActionSession(null);
      closeSelectionPopover();
      hideSlashMenu();
    }
    if (focusRestoreBarEl) {
      focusRestoreBarEl.hidden = !next;
    }
    if (btnFocusModeEl) {
      btnFocusModeEl.setAttribute("aria-pressed", next ? "true" : "false");
      if (btnFocusModeEl.classList) btnFocusModeEl.classList.toggle("is-active", next);
      setButtonIcon(
        btnFocusModeEl,
        next ? "bi-arrows-angle-contract" : "bi-arrows-angle-expand",
        next ? "Exit focus" : "Focus",
        { title: "Collapse surrounding controls (Alt+Shift+F)" }
      );
    }
    if (!opts || !opts.ephemeral) {
      safeSet(FOCUS_STORAGE_KEY, next ? "1" : "0");
    }
    syncFullscreenButtons();
  }

  /** Exit Focus Mode and any active browser Fullscreen session cleanly. */
  function exitFocusAndFullscreen() {
    focusEnteredByFullscreen = false;
    applyFocusMode(false);
    exitBrowserFullscreen();
  }

  /** Toggle Browser Fullscreen paired with Focus Mode, falling back cleanly to CSS Focus Mode if blocked. */
  function toggleFullscreenMode() {
    if (!authenticated) return;
    if (isBrowserFullscreen()) {
      var restoreFocus = focusEnteredByFullscreen;
      focusEnteredByFullscreen = false;
      exitBrowserFullscreen();
      if (restoreFocus) {
        applyFocusMode(false, { ephemeral: true });
      }
      syncFullscreenButtons();
      return;
    }

    var wasFocus = focusMode;
    focusEnteredByFullscreen = !wasFocus;
    applyFocusMode(true, { ephemeral: true });

    var rootEl = document && document.documentElement;
    var reqFn = rootEl && (rootEl.requestFullscreen || rootEl.webkitRequestFullscreen);
    if (typeof reqFn !== "function") {
      // Graceful CSS fallback when browser Fullscreen API is absent (e.g. iOS Safari or headless).
      focusEnteredByFullscreen = false;
      syncFullscreenButtons();
      return;
    }
    try {
      Promise.resolve(reqFn.call(rootEl))
        .then(function () {
          // Guard against logout/401 occurring while requestFullscreen() was in flight.
          if (!authenticated) {
            focusEnteredByFullscreen = false;
            exitBrowserFullscreen();
            return;
          }
          syncFullscreenButtons();
        })
        .catch(function () {
          // Graceful CSS fallback when requestFullscreen() is denied or sandboxed.
          focusEnteredByFullscreen = false;
          syncFullscreenButtons();
        });
    } catch (err) {
      focusEnteredByFullscreen = false;
      syncFullscreenButtons();
    }
  }

  /** Keep Focus Mode and button labels synchronized when browser fullscreen exits via OS Esc or UI. */
  function handleFullscreenChange() {
    var isFs = isBrowserFullscreen();
    if (isFs && !authenticated) {
      focusEnteredByFullscreen = false;
      exitBrowserFullscreen();
      return;
    }
    if (!isFs && focusEnteredByFullscreen) {
      focusEnteredByFullscreen = false;
      applyFocusMode(false, { ephemeral: true });
    } else {
      syncFullscreenButtons();
    }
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
    btn.className = "copy-btn btn-icon-only";
    var baseLabel = label || "Copy";
    var baseIcon = baseLabel.toLowerCase().indexOf("fence") >= 0 ? "bi-code-square" : "bi-clipboard";
    setButtonIcon(btn, baseIcon, baseLabel);
    btn.setAttribute("aria-live", "polite");
    btn.addEventListener("click", function (evt) {
      evt.stopPropagation();
      copyTextToClipboard(rawText)
        .then(function () {
          setButtonIcon(btn, "bi-check2", "Copied");
          setTimeout(function () {
            setButtonIcon(btn, baseIcon, baseLabel);
          }, 1600);
        })
        .catch(function () {
          // Non-blocking feedback: clipboard can fail in insecure contexts or denied permission.
          setButtonIcon(btn, "bi-exclamation-triangle", "Copy failed");
          setTimeout(function () {
            setButtonIcon(btn, baseIcon, baseLabel);
          }, 1600);
        });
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
        fontFamily: '"Inter", "Vazirmatn", sans-serif',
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
    // Auto-RTL: stamp prose direction and keep technical blocks isolated LTR.
    applyAutoRtl(bodyEl);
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
          // Auto-RTL while streaming: direction follows the buffered text before completion.
          streamingPreEl.dir = detectDir(streamingReply);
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

  function detectDir(text) {
    // Auto-detect prose direction for Persian/Arabic/RTL messages.
    if (window.BrainViewerMarkdown && typeof window.BrainViewerMarkdown.detectTextDirection === "function") {
      return window.BrainViewerMarkdown.detectTextDirection(text || "");
    }
    return "ltr";
  }

  function applyAutoRtl(container) {
    if (!container || typeof container.querySelectorAll !== "function") return;
    var proseSelectors = [".openui-text", ".openui-title", ".openui-subtitle", ".openui-callout-body"];
    proseSelectors.forEach(function (sel) {
      container.querySelectorAll(sel).forEach(function (el) {
        var t = (el.textContent || "").trim();
        if (t) el.setAttribute("dir", detectDir(t));
      });
    });
    container.querySelectorAll(".fence-block, .fence-body, .mermaid-body, pre, code").forEach(function (el) {
      el.setAttribute("dir", "ltr");
    });
  }

  function formatMessageTime(isoValue) {
    // Format ISO timestamp as 24-hour HH:MM for compact chat metadata; return "" when missing/invalid.
    if (!isoValue) return "";
    var d = new Date(isoValue);
    if (isNaN(d.getTime())) return "";
    var hh = String(d.getHours()).padStart(2, "0");
    var mm = String(d.getMinutes()).padStart(2, "0");
    return hh + ":" + mm;
  }

  function populateMessageActions(card, msg) {
    // Add minimal, token-styled message actions. Streaming placeholders (empty assistant content) get no actions.
    var meta = card.querySelector(".msg-meta");
    var body = card.querySelector(".msg-body");
    // Robust fallback for test DOMs that only support specific selectors.
    if (!meta && card && card.children) {
      for (var i = 0; i < card.children.length; i++) {
        var ch = card.children[i];
        if (ch && String(ch.className || "").indexOf("msg-meta") !== -1) { meta = ch; break; }
      }
    }
    if (!body && card && card.children) {
      for (var j = 0; j < card.children.length; j++) {
        var ch2 = card.children[j];
        if (ch2 && String(ch2.className || "").indexOf("msg-body") !== -1) { body = ch2; break; }
      }
    }
    if (!meta || !body) return;
    var content = String((msg && msg.content) || "");
    var isStreamingPlaceholder = msg && msg.role === "assistant" && !content;
    if (isStreamingPlaceholder) return;

    // Rebuild meta as: left(role + time) + right(actions)
    meta.replaceChildren();
    var left = document.createElement("div");
    left.className = "msg-meta-left";
    var roleSpan = document.createElement("strong");
    roleSpan.textContent = msg && msg.role === "user" ? "You" : "Brain";
    left.appendChild(roleSpan);
    var ts = formatMessageTime(msg && msg.created_at);
    if (ts) {
      var timeEl = document.createElement("span");
      timeEl.className = "msg-time";
      timeEl.textContent = ts;
      left.appendChild(timeEl);
    }
    meta.appendChild(left);

    var actions = document.createElement("div");
    actions.className = "msg-actions";

    if (msg && msg.role === "assistant" && content) {
      var copyResp = makeCopyButton(content, "Copy");
      copyResp.classList.add("msg-action-btn");
      copyResp.classList.add("copy-response-btn");
      copyResp.setAttribute("aria-label", "Copy full response");
      actions.appendChild(copyResp);

      var fenceTexts = [];
      if (window.BrainViewerSegmenter && typeof window.BrainViewerSegmenter.segmentBrainOutput === "function") {
        var segs = window.BrainViewerSegmenter.segmentBrainOutput(content);
        segs.forEach(function (seg) {
          if (!seg) return;
          if (seg.type === "hands_xml") {
            fenceTexts.push(seg.raw);
          } else if (seg.type === "code" || seg.type === "mermaid" || seg.type === "openui") {
            var fenceLang = seg.type === "openui" ? "openui-lang" : (seg.type === "mermaid" ? "mermaid" : (seg.lang || ""));
            fenceTexts.push(formatFencedBlock(fenceLang, seg.raw));
          }
        });
      }
      if (fenceTexts.length >= 1) {
        var copyFences = makeCopyButton(fenceTexts.join("\n\n"), "Copy fences");
        copyFences.classList.add("msg-action-btn");
        copyFences.classList.add("copy-all-btn");
        copyFences.setAttribute("aria-label", "Copy all fenced blocks");
        actions.appendChild(copyFences);
      }

      var details = card.querySelectorAll("details.fence-block");
      if (details.length >= 2) {
        var toggleBtn = document.createElement("button");
        toggleBtn.type = "button";
        toggleBtn.className = "msg-action-btn toggle-fences-btn btn-icon-only";
        setButtonIcon(toggleBtn, "bi-arrows-expand", "Expand all", { title: "Expand or collapse all fenced blocks" });
        toggleBtn.addEventListener("click", function (evt) {
          evt.stopPropagation();
          var allOpen = true;
          details.forEach(function (d) { if (!d.open) allOpen = false; });
          details.forEach(function (d) { d.open = !allOpen; });
          setButtonIcon(
            toggleBtn,
            allOpen ? "bi-arrows-expand" : "bi-arrows-collapse",
            allOpen ? "Expand all" : "Collapse all",
            { title: allOpen ? "Expand all fenced blocks" : "Collapse all fenced blocks" }
          );
        });
        actions.appendChild(toggleBtn);
      }

      var boundRoot = activeRelaySession && activeRelaySession.project_root;
      if (Number(msg.xml_count || 0) > 0 && boundRoot) {
        var exportBtn = document.createElement("button");
        exportBtn.type = "button";
        exportBtn.className = "msg-action-btn btn-relay-export btn-icon-only";
        setButtonIcon(exportBtn, "bi-send-arrow-up", "Send to Hands", {
          title: "Export XML to Hands inbox",
          ariaLabel: "Export XML to Hands inbox",
        });
        exportBtn.addEventListener("click", function (evt) {
          evt.stopPropagation();
          exportRelayXml(msg, exportBtn);
        });
        actions.appendChild(exportBtn);
      }
    } else if (msg && msg.role === "user" && content) {
      var copyPrompt = makeCopyButton(content, "Copy");
      copyPrompt.classList.add("msg-action-btn");
      copyPrompt.classList.add("copy-prompt-btn");
      copyPrompt.setAttribute("aria-label", "Copy prompt");
      actions.appendChild(copyPrompt);

      var reuseBtn = document.createElement("button");
      reuseBtn.type = "button";
      reuseBtn.className = "msg-action-btn reuse-prompt-btn btn-icon-only";
      setButtonIcon(reuseBtn, "bi-arrow-return-left", "Reuse", { title: "Edit prompt in composer" });
      reuseBtn.addEventListener("click", function (evt) {
        evt.stopPropagation();
        if (!chatInputEl) return;
        chatInputEl.value = content;
        autoResizeInput();
        chatInputEl.focus();
      });
      actions.appendChild(reuseBtn);
    }

    if (actions.children.length) meta.appendChild(actions);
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
      thoughtEl.setAttribute("dir", detectDir(rawThoughts));
      thoughtEl.hidden = false;
    } else {
      thoughtEl.textContent = "";
      thoughtEl.hidden = true;
    }
    card.appendChild(thoughtEl);

    var body = document.createElement("div");
    body.className = "msg-body";
    renderSegments(msg.content || "", body);
    card.appendChild(body);
    // Populate timestamp + minimal action buttons (hidden for streaming placeholders).
    populateMessageActions(card, msg);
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
    // Seed direction from any pre-existing pending text (updated again during streaming).
    streamingPreEl.dir = detectDir(streamingReply);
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
    if (viewerViewEl && viewerViewEl.classList) {
      viewerViewEl.classList.toggle("has-active-title", Boolean(cur && cur.title));
    }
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

  /**
   * Insert text at the composer caret.
   * When separate is true and the composer already has text, a single space is
   * added so a workflow phrase does not overwrite the existing draft.
   *
   * @param {string} text Text to insert.
   * @param {boolean} separate Whether to keep existing composer text.
   */
  function insertTextAtComposerCursor(text, separate) {
    if (!chatInputEl) return;
    var insertion = String(text || "");
    var value = chatInputEl.value || "";
    var start = typeof chatInputEl.selectionStart === "number" ? chatInputEl.selectionStart : value.length;
    var end = typeof chatInputEl.selectionEnd === "number" ? chatInputEl.selectionEnd : value.length;
    if (separate && value && start === value.length && end === value.length && !/\s$/.test(value)) {
      insertion = " " + insertion;
    }
    chatInputEl.value = value.slice(0, start) + insertion + value.slice(end);
    var caret = start + insertion.length;
    chatInputEl.selectionStart = caret;
    chatInputEl.selectionEnd = caret;
    autoResizeInput();
    chatInputEl.setAttribute("dir", chatInputEl.value.trim() ? detectDir(chatInputEl.value) : "auto");
    saveDraft(activeSessionId);
    if (typeof chatInputEl.focus === "function") chatInputEl.focus();
  }

  /**
   * Ingest clipboard text using the same 4 KB chip threshold as native paste.
   * Empty text flashes Empty on the paste button and does not create a chip.
   *
   * @param {string} text Clipboard text.
   */
  function ingestComposerTextPaste(text) {
    var clip = String(text || "");
    if (!clip) {
      flashPasteButtonLabel("Empty", 1500);
      return;
    }
    var size = utf8Bytes(clip);
    // Large pastes become chips and must not dump into the textarea.
    if (size >= PASTE_THRESHOLD_BYTES) {
      var pid = nextPasteId();
      pendingPastes.push({ id: pid, name: "Pasted file", bytes: size, text: clip });
      renderPasteChips();
      saveDraft(activeSessionId);
      flashPasteButtonLabel("Attached", 1200);
      if (chatInputEl && typeof chatInputEl.focus === "function") chatInputEl.focus();
      return;
    }
    insertTextAtComposerCursor(clip, false);
    flashPasteButtonLabel("Pasted", 1200);
  }

  var pasteFeedbackTimer = null;

  /**
   * Flash a short label on the paste button, replacing any earlier feedback timer.
   *
   * @param {string} label Temporary button label.
   * @param {number} ms Milliseconds before restoring "Paste".
   */
  function flashPasteButtonLabel(label, ms) {
    if (!btnPasteClipboardEl) return;
    if (pasteFeedbackTimer) clearTimeout(pasteFeedbackTimer);
    var iconCls = label === "Pasted" || label === "Attached" ? "bi-clipboard-check" : "bi-clipboard-plus";
    setButtonIcon(btnPasteClipboardEl, iconCls, label, { title: label });
    pasteFeedbackTimer = setTimeout(function () {
      if (btnPasteClipboardEl) setButtonIcon(btnPasteClipboardEl, "bi-clipboard-plus", "Paste", { title: "Paste from clipboard" });
      pasteFeedbackTimer = null;
    }, ms);
  }

  /** Close the Golden Phrases menu and reset its expanded state. */
  function hidePhrasesMenu() {
    phrasesSelectedIndex = 0;
    if (phrasesMenuEl) {
      phrasesMenuEl.hidden = true;
      phrasesMenuEl.replaceChildren();
    }
    if (btnQuickPhrasesEl) btnQuickPhrasesEl.setAttribute("aria-expanded", "false");
  }

  /**
   * Render curated workflow phrases with textContent only.
   * Opening this menu closes the slash-command menu.
   */
  function renderPhrasesMenu() {
    if (!phrasesMenuEl) return;
    hideSlashMenu();
    phrasesMenuEl.replaceChildren();
    if (phrasesSelectedIndex < 0 || phrasesSelectedIndex >= GOLDEN_PHRASES.length) phrasesSelectedIndex = 0;
    GOLDEN_PHRASES.forEach(function (phrase, idx) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "phrase-item" + (idx === phrasesSelectedIndex ? " active" : "");
      btn.setAttribute("role", "menuitem");
      btn.dataset.text = phrase.text;
      var head = document.createElement("span");
      head.className = "phrase-item-head";
      var badge = document.createElement("span");
      badge.className = "phrase-badge";
      badge.textContent = phrase.category;
      var label = document.createElement("span");
      label.className = "phrase-label";
      label.textContent = phrase.label;
      head.appendChild(badge);
      head.appendChild(label);
      var preview = document.createElement("span");
      preview.className = "phrase-preview";
      preview.setAttribute("dir", "ltr");
      preview.textContent = phrase.text;
      btn.appendChild(head);
      btn.appendChild(preview);
      btn.addEventListener("click", function () {
        selectPhraseItem(phrase);
      });
      phrasesMenuEl.appendChild(btn);
    });
    phrasesMenuEl.hidden = false;
    if (btnQuickPhrasesEl) btnQuickPhrasesEl.setAttribute("aria-expanded", "true");
  }

  /**
   * Insert a workflow phrase into the composer. Never sends the prompt.
   *
   * @param {{text: string}} phrase Selected phrase.
   */
  function selectPhraseItem(phrase) {
    if (!phrase || !phrase.text) return;
    insertTextAtComposerCursor(phrase.text, true);
    hidePhrasesMenu();
  }

  /** Show an actionable clipboard error and return focus to the composer. */
  function showClipboardPasteError() {
    if (feedErrorEl && feedErrorTextEl) {
      feedErrorEl.hidden = false;
      feedErrorTextEl.textContent = "Clipboard paste was blocked. Use Ctrl+V to paste.";
    }
    if (chatInputEl && typeof chatInputEl.focus === "function") chatInputEl.focus();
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
    hidePhrasesMenu();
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

  /** Walk up parentNode chain to locate the enclosing sidebar row carrying data-session-id. */
  function findSessionRowEl(target) {
    var cur = target;
    while (cur && cur !== sessionTabsEl) {
      if (cur.dataset && cur.dataset.sessionId) return cur;
      cur = cur.parentNode;
    }
    return null;
  }

  /** Apply single-open slide-out action tray state across rendered sidebar rows without rebuilding DOM. */
  function setOpenActionSession(sessionId) {
    openActionSessionId = sessionId || null;
    // Cancel any armed 2-click delete confirmation when closing or switching away from that row.
    if (confirmDeleteId && confirmDeleteId !== openActionSessionId) {
      if (confirmDeleteTimer) {
        clearTimeout(confirmDeleteTimer);
        confirmDeleteTimer = null;
      }
      confirmDeleteId = null;
    }
    if (!sessionTabsEl || !sessionTabsEl.children) return;
    Array.from(sessionTabsEl.children).forEach(function (row) {
      var sid = row && row.dataset ? row.dataset.sessionId : "";
      var isOpen = Boolean(openActionSessionId && sid === openActionSessionId);
      if (row.classList) row.classList.toggle("actions-open", isOpen);
      var wrap = row.children && row.children[0];
      var moreBtn = wrap && wrap.children && wrap.children[1];
      if (moreBtn && typeof moreBtn.setAttribute === "function") {
        moreBtn.setAttribute("aria-expanded", isOpen ? "true" : "false");
      }
      var actions = row.children && row.children[1];
      if (actions) {
        if (typeof actions.setAttribute === "function") {
          actions.setAttribute("aria-hidden", isOpen ? "false" : "true");
        }
        Array.from(actions.children || []).forEach(function (actBtn) {
          actBtn.tabIndex = isOpen ? 0 : -1;
        });
        // Restore any disarmed delete button back to its default state without rebuilding DOM.
        var delBtn = actions.children && actions.children[3];
        if (delBtn && sid !== confirmDeleteId && delBtn.textContent === "?") {
          delBtn.textContent = "×";
          delBtn.title = "Delete chat";
          if (delBtn.classList) {
            delBtn.classList.remove("confirm-delete");
            delBtn.classList.remove("confirming");
          }
          if (typeof delBtn.setAttribute === "function") {
            var sessObj = sessions.find(function (s) { return s.session_id === sid; });
            delBtn.setAttribute("aria-label", "Delete " + (sessObj ? sessObj.title : "chat"));
          }
        }
      }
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
      var isActionsOpen = openActionSessionId === sess.session_id;
      var row = document.createElement("div");
      row.dataset.sessionId = sess.session_id;
      row.className =
        "session-tab-row" +
        (sess.session_id === activeSessionId ? " active" : "") +
        (isActionsOpen ? " actions-open" : "");

      var wrap = document.createElement("div");
      wrap.className = "session-tab" + (sess.session_id === activeSessionId ? " active" : "");
      wrap.setAttribute("role", "tab");
      wrap.setAttribute("aria-selected", sess.session_id === activeSessionId ? "true" : "false");

      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "session-tab-btn";

      var titleEl = document.createElement("span");
      titleEl.className = "session-tab-title";
      titleEl.setAttribute("dir", "auto");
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
        if (suppressNextTabClick) {
          suppressNextTabClick = false;
          return;
        }
        setOpenActionSession(null);
        if (isMobileViewport()) setMobileDrawer(false);
        selectSession(sess.session_id);
      });

      var moreBtn = document.createElement("button");
      moreBtn.type = "button";
      moreBtn.className = "session-more-btn";
      setButtonIcon(moreBtn, "bi-three-dots", "⋯", {
        title: "Chat actions",
        ariaLabel: "Actions for " + (sess.title || "chat"),
      });
      moreBtn.setAttribute("aria-expanded", isActionsOpen ? "true" : "false");
      moreBtn.addEventListener("click", function (evt) {
        evt.stopPropagation();
        setOpenActionSession(openActionSessionId === sess.session_id ? null : sess.session_id);
      });

      var actions = document.createElement("div");
      actions.className = "session-tab-actions";
      actions.setAttribute("aria-hidden", isActionsOpen ? "false" : "true");

      var pinBtn = document.createElement("button");
      pinBtn.type = "button";
      pinBtn.className = "session-act-btn";
      var pinLabel = sess.pinned ? "Unpin chat" : "Pin chat";
      setButtonIcon(pinBtn, sess.pinned ? "bi-pin-angle-fill" : "bi-pin-angle", sess.pinned ? "★" : "☆", {
        title: pinLabel,
        ariaLabel: pinLabel,
      });
      pinBtn.tabIndex = isActionsOpen ? 0 : -1;
      pinBtn.addEventListener("click", function (evt) {
        evt.stopPropagation();
        openActionSessionId = null;
        patchSession(sess.session_id, { pinned: !sess.pinned });
      });

      var renameBtn = document.createElement("button");
      renameBtn.type = "button";
      renameBtn.className = "session-act-btn";
      setButtonIcon(renameBtn, "bi-pencil", "✎", {
        title: "Rename chat",
        ariaLabel: "Rename " + sess.title,
      });
      renameBtn.tabIndex = isActionsOpen ? 0 : -1;
      renameBtn.addEventListener("click", function (evt) {
        evt.stopPropagation();
        // Close swipe tray in place so inline rename gets full row width and resets tabIndex without rebuilding DOM.
        setOpenActionSession(null);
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
      var archLabel = sess.archived ? "Unarchive chat" : "Archive chat";
      setButtonIcon(archBtn, sess.archived ? "bi-arrow-counterclockwise" : "bi-archive", sess.archived ? "↩" : "▤", {
        title: archLabel,
        ariaLabel: archLabel,
      });
      archBtn.tabIndex = isActionsOpen ? 0 : -1;
      archBtn.addEventListener("click", function (evt) {
        evt.stopPropagation();
        openActionSessionId = null;
        patchSession(sess.session_id, { archived: !sess.archived });
      });

      var closeBtn = document.createElement("button");
      closeBtn.type = "button";
      var confirming = confirmDeleteId === sess.session_id;
      closeBtn.className = "session-act-btn" + (confirming ? " confirm-delete" : "");
      setButtonIcon(closeBtn, confirming ? "bi-check-lg" : "bi-trash", confirming ? "?" : "×", {
        title: confirming ? "Click again to confirm delete" : "Delete chat",
        ariaLabel: confirming ? "Confirm delete " + sess.title : "Delete " + sess.title,
      });
      closeBtn.tabIndex = isActionsOpen ? 0 : -1;
      closeBtn.addEventListener("click", function (evt) {
        evt.stopPropagation();
        if (confirmDeleteId === sess.session_id) {
          if (confirmDeleteTimer) {
            clearTimeout(confirmDeleteTimer);
            confirmDeleteTimer = null;
          }
          confirmDeleteId = null;
          if (openActionSessionId === sess.session_id) openActionSessionId = null;
          deleteSession(sess.session_id);
        } else {
          if (confirmDeleteTimer) clearTimeout(confirmDeleteTimer);
          confirmDeleteId = sess.session_id;
          openActionSessionId = sess.session_id;
          renderTabs();
          confirmDeleteTimer = setTimeout(function () {
            confirmDeleteId = null;
            confirmDeleteTimer = null;
            if (openActionSessionId === sess.session_id) openActionSessionId = null;
            renderTabs();
          }, 3000);
        }
      });

      actions.appendChild(pinBtn);
      actions.appendChild(renameBtn);
      actions.appendChild(archBtn);
      actions.appendChild(closeBtn);
      wrap.appendChild(btn);
      wrap.appendChild(moreBtn);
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
    if (typeof renderVoiceTray === "function") {
      renderVoiceTray();
    }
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
    setRelayDeliveryBadge("", "");
    hydrateRelayWorkingBadge(data.active_handoff || null);
    renderRelayStrip(data.session, data.active_gate || null, Boolean(data.in_flight));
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
    pinToBottomOnSessionLoad(selectSeq);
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
      if (data.session) renderRelayStrip(data.session, data.classification || null, false);
      else if (data.classification) renderRelayStrip(activeRelaySession, data.classification, false);
      // Gate turns get a dedicated relay_gate notification instead of the generic Reply ready ping.
      if (!(data.classification && data.classification.gate_required === true)) {
        deliverTurnNotification("done", data);
      }
    });
    es.addEventListener("relay_gate", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      // A non-empty gate_label overrides the classification label, including delivery errors.
      var baseGate = data.classification
        ? {
            kind: data.classification.kind,
            gate_required: data.classification.gate_required,
            gate_label: data.classification.gate_label,
          }
        : { gate_required: true, gate_label: data.gate_label || "" };
      if (data.gate_label) {
        baseGate.gate_required = true;
        baseGate.gate_label = String(data.gate_label);
      }
      renderRelayStrip(activeRelaySession, baseGate, false);
      if (data.reason) setRelayError(String(data.reason));
      var gateText = baseGate.gate_label ? String(baseGate.gate_label) : "";
      var reasonText = data.reason ? String(data.reason) : "";
      var announcement = gateText;
      if (reasonText && announcement.indexOf(reasonText) < 0) {
        announcement = announcement ? announcement + " " + reasonText : reasonText;
      }
      if (announcement) announceA11y(announcement);
      deliverTurnNotification("relay_gate", data);
    });
    es.addEventListener("relay_state", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      var next = data.session || data;
      if (next && next.session_id) {
        activeRelaySession = next;
        sessions = sessions.map(function (s) {
          return s.session_id === next.session_id ? Object.assign({}, s, next) : s;
        });
      }
      renderRelayStrip(activeRelaySession, activeRelayGate, false);
      announceA11y(next && next.relay_paused ? "Relay paused" : "Relay state updated");
    });
    es.addEventListener("relay_handoff", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      var handoffRow = data.handoff || {};
      var handoffStatus = String(handoffRow.status || (data.tmux_delivered ? "delivered" : "exported"));
      // Delivery starts the elapsed lamp. An inbox fallback settles it without a spinner.
      if (handoffStatus === "inbox_fallback") {
        renderRelayWorkingBadge(handoffRow, "failed", data.tmux_warning || handoffRow.error || "");
      } else if (handoffStatus === "delivered" || handoffStatus === "exported") {
        if (!handoffRow.created_at) {
          handoffRow = Object.assign({}, handoffRow, { created_at: Date.now() });
        }
        renderRelayWorkingBadge(handoffRow, "working");
      }
      var handoffId = data.handoff && data.handoff.handoff_id ? String(data.handoff.handoff_id) : "";
      var target = data.tmux_target ? String(data.tmux_target) : "";
      if (data.tmux_delivered) {
        setRelayError("");
        renderRelayStrip(activeRelaySession, null, false);
        var delivered = "Delivered to tmux";
        if (target && handoffId) delivered = "Delivered · " + target + " (" + handoffId + ")";
        else if (handoffId) delivered = "Delivered · " + handoffId;
        setRelayDeliveryBadge(delivered, delivered);
        announceA11y(delivered);
        return;
      }
      // Fallback warnings stay inline and never hide the manual XML export controls.
      if (handoffId) {
        var exported = "Exported · " + handoffId;
        setRelayDeliveryBadge(exported, data.inbox_relpath ? String(data.inbox_relpath) : exported);
      }
      if (data.tmux_warning) {
        setRelayError(String(data.tmux_warning));
        announceA11y(String(data.tmux_warning));
      }
    });
    es.addEventListener("relay_handoff_acked", function (evt) {
      var data = safeJsonParse(evt.data);
      if (!data || data.session_id !== activeSessionId) return;
      var handoffObj = data.handoff || { handoff_id: data.handoff_id, error: data.error || "" };
      renderRelayWorkingBadge(
        handoffObj,
        data.status === "acked" ? "acked" : "failed",
        data.error || ""
      );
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
      deliverTurnNotification("turn_error", data);
      if (userPinnedToBottom) maybeScrollToBottom(true);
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
      if (activeSessionId) {
        sessionDraftAttachments.set(activeSessionId, pendingAttachments.slice());
      }
      clearVoiceState({ keepPreview: true });
      pauseVoicePreviewAudio();
      pendingAttachments = (sessionDraftAttachments.get(sessionId) || []).slice();
      renderPasteChips();
    }
    var reqSeq = ++selectSeq;
    var hydrationGen = ++sessionSwitchGen;
    cancelSessionPin();
    userPinnedToBottom = true;
    activeSessionId = sessionId;
    safeSet(ACTIVE_SESSION_KEY, sessionId);
    syncLegacyPendingVoiceClip(sessionId);
    renderVoiceTray();
    hydrateSessionVoiceDrafts(sessionId, hydrationGen);
    hideSlashMenu();
    hidePhrasesMenu();
    closeNotifyPopover();
    activeRelayGate = null;
    clearRelayWorkingBadge();
    setRelayDeliveryBadge("", "");
    closeRelayPopover();
    clearStreamTimer();
    stopReconnectPoll();
    resetStreamingState();
    resetHistoryWindow();
    lastRenderedConfigJson = "";
    setBusy(false);
    renderTabs();
    loadDraft(sessionId);
    closeSelectionPopover();
    loadReviewComments(sessionId);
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
        deleteSessionVoiceDrafts(sessionId);
        sessionDraftAttachments.delete(sessionId);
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
    if (
      btnSendEl.disabled ||
      creatingSession ||
      voiceState === "requesting" ||
      voiceState === "recording" ||
      voiceState === "sending"
    ) {
      return;
    }
    // A new prompt dismisses a settled Hands reply before the next turn starts.
    if (
      relayWorkingBadgeEl &&
      relayWorkingBadgeEl.classList &&
      relayWorkingBadgeEl.classList.contains("is-acked")
    ) {
      clearRelayWorkingBadge();
    }
    hidePhrasesMenu();
    var originalDraft = chatInputEl.value;
    var originalPastes = pendingPastes.slice();
    var originalAttachments = pendingAttachments.slice();
    var originalVoiceClips = getSessionVoiceClips(activeSessionId).slice();
    var originalVoiceClip = originalVoiceClips.length ? originalVoiceClips[0] : pendingVoiceClip;
    var originalComments = pendingComments.slice();
    var text = originalDraft;
    if (!text.trim() && !originalPastes.length && !originalAttachments.length && !originalVoiceClips.length && !originalComments.length) return;
    if (originalComments.length) {
      text = formatReviewCommentsMarkdown(originalComments, text);
    }
    if (originalAttachments.length + originalVoiceClips.length > MAX_VOICE_MEDIA_TOTAL) {
      showMediaError("Maximum of 4 media attachments per prompt.");
      return;
    }
    if (!activeSessionId) {
      createSession().then(function () {
        if (activeSessionId) sendMessage();
      });
      return;
    }
    var targetSessionId = activeSessionId;
    var pastes = originalPastes.slice();
    var baseAttachments = originalAttachments.slice();
    if (utf8Bytes(text) >= PASTE_THRESHOLD_BYTES) {
      var pid = nextPasteId();
      pastes.push({ id: pid, name: "Pasted file", bytes: utf8Bytes(text), text: text });
      text = "See attached pasted file (" + pid + ").";
    }

    function dispatchPrompt(attachments) {
      chatInputEl.value = "";
      hideSlashMenu();
      closeSelectionPopover();
      pendingPastes = [];
      pendingAttachments = [];
      pendingComments = [];
      autoResizeInput();
      renderPasteChips();
      renderReviewCommentsTray();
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
        if (
          activeSessionId === targetSessionId &&
          !chatInputEl.value &&
          !pendingPastes.length &&
          !pendingAttachments.length &&
          !pendingComments.length
        ) {
          chatInputEl.value = originalDraft;
          pendingPastes = originalPastes.slice();
          pendingAttachments = originalAttachments.slice();
          pendingComments = originalComments.slice();
          autoResizeInput();
          saveDraft(targetSessionId);
          saveReviewComments(targetSessionId);
          renderPasteChips();
          renderReviewCommentsTray();
        }
        if (originalVoiceClips.length && activeSessionId === targetSessionId) {
          syncLegacyPendingVoiceClip(targetSessionId);
          if (voiceState !== "recording" && voiceState !== "requesting") {
            voiceState = "preview";
          }
          renderVoiceTray(
            "Send failed — your " +
              originalVoiceClips.length +
              " voice clip(s) are still saved. Retry or Download."
          );
          announceA11y("Send failed. Queued voice clips preserved.");
        }
        feedErrorEl.hidden = false;
        feedErrorTextEl.textContent = errMsg;
      }

      var sentClipIds = originalVoiceClips.map(function (c) { return c.id; });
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
          // Only clear saved draft and revoke sent voice clip URLs after 202 Accepted.
          clearDraft(targetSessionId);
          clearReviewCommentsStorage(targetSessionId);
          sessionDraftAttachments.delete(targetSessionId);
          if (sentClipIds.length) {
            removeSentVoiceClips(targetSessionId, sentClipIds);
            if (activeSessionId === targetSessionId) {
              var remainingClips = getSessionVoiceClips(targetSessionId);
              syncLegacyPendingVoiceClip(targetSessionId);
              if (!remainingClips.length && voicePreviewAudioEl) {
                voicePreviewAudioEl.src = "";
                if (typeof voicePreviewAudioEl.removeAttribute === "function") {
                  voicePreviewAudioEl.removeAttribute("src");
                }
              }
              // Only drop back to idle if we are not actively recording another clip.
              if (voiceState !== "recording" && voiceState !== "requesting") {
                voiceState = remainingClips.length ? "preview" : "idle";
              }
              renderVoiceTray();
            }
          }
          if (res.data.user_message) {
            if (activeSessionId === targetSessionId) {
              recordMessageSeq(res.data.user_message);
              totalMessages = Math.max(totalMessages + 1, feedEl.children.length);
              if (Array.isArray(res.data.user_message.pastes) && res.data.user_message.pastes.length && userCard.parentNode === feedEl) {
                var refreshedCard = buildMessageCard(res.data.user_message);
                feedEl.replaceChild(refreshedCard, userCard);
                userCard = refreshedCard;
              }
              if (res.data.user_message.message_id) {
                userCard.dataset.messageId = res.data.user_message.message_id;
              }
              if (typeof res.data.user_message.created_seq === "number") {
                userCard.dataset.createdSeq = String(res.data.user_message.created_seq);
              }
              renderLoadOlderBar();
            }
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

    if (originalVoiceClips.length) {
      voiceState = "sending";
      renderVoiceTray(
        originalVoiceClips.length > 1
          ? "Converting & sending " + originalVoiceClips.length + " voice clips..."
          : "Converting & sending voice..."
      );
      Promise.all(
        originalVoiceClips.map(function (clip) {
          return readBlobAsBase64(clip.blob).then(function (b64) {
            return {
              id: clip.id,
              kind: "audio",
              name: clip.name || clip.filename,
              mime_type: clip.mime_type || clip.mimeType,
              data_b64: b64,
              bytes: clip.bytes,
              transcode: true,
            };
          });
        })
      )
        .then(function (encodedClips) {
          if (!authenticated) return;
          encodedClips.forEach(function (att) {
            baseAttachments.push(att);
          });
          dispatchPrompt(baseAttachments);
        })
        .catch(function () {
          if (!authenticated || activeSessionId !== targetSessionId) return;
          voiceState = "preview";
          renderVoiceTray();
          showMediaError("Could not read recorded audio.");
        });
      return;
    }

    dispatchPrompt(baseAttachments);
  }

  chatInputEl.addEventListener("input", function () {
    autoResizeInput();
    saveDraft(activeSessionId);
    var val = chatInputEl.value || "";
    // Auto-RTL: detect direction from actual text; keep auto when empty.
    chatInputEl.setAttribute("dir", val.trim() ? detectDir(val) : "auto");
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
    if (getTotalQueuedMedia(activeSessionId) >= MAX_VOICE_MEDIA_TOTAL) {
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

  /** Format elapsed seconds as MM:SS for the voice recorder timer and preview chip. */
  function formatVoiceDuration(totalSeconds) {
    var sec = Math.max(0, Math.floor(Number(totalSeconds) || 0));
    var mins = Math.floor(sec / 60);
    var rem = sec % 60;
    return (mins < 10 ? "0" : "") + mins + ":" + (rem < 10 ? "0" : "") + rem;
  }

  /** Normalize browser MediaRecorder MIME strings by removing whitespace after semicolons. */
  function normalizeClientAudioMime(rawMime) {
    var cleaned = String(rawMime || "").trim().toLowerCase().replace(/;\s+/g, ";");
    return cleaned.indexOf("audio/") === 0 ? cleaned : "audio/webm";
  }

  /** Map a normalized audio MIME type to a clean source filename extension. */
  function extensionForAudioMime(mime) {
    var m = String(mime || "").toLowerCase();
    if (m.indexOf("audio/ogg") === 0) return ".ogg";
    if (m.indexOf("audio/mp4") === 0 || m.indexOf("audio/x-m4a") === 0) return ".m4a";
    if (m.indexOf("audio/wav") === 0) return ".wav";
    if (m.indexOf("audio/mpeg") === 0 || m.indexOf("audio/mp3") === 0) return ".mp3";
    return ".webm";
  }

  /** Stop the 1-second recording elapsed timer if active. */
  function stopVoiceTimer() {
    if (voiceTimerInterval !== null) {
      clearInterval(voiceTimerInterval);
      voiceTimerInterval = null;
    }
  }

  /** Stop every MediaStreamTrack on the given or active microphone stream so no hardware mic leaks. */
  function stopVoiceTracks(stream) {
    var target = stream || activeVoiceStream;
    if (target && typeof target.getTracks === "function") {
      try {
        target.getTracks().forEach(function (track) {
          if (track && typeof track.stop === "function") track.stop();
        });
      } catch (err) {
        // Ignore browser track teardown errors.
      }
    }
    if (!stream || stream === activeVoiceStream) {
      activeVoiceStream = null;
    }
  }

  /** Revoke an object URL attached to a preview clip to prevent memory leaks. */
  function revokeVoiceClipUrl(clip) {
    if (!clip || !clip.url) return;
    if (typeof URL !== "undefined" && typeof URL.revokeObjectURL === "function") {
      try {
        URL.revokeObjectURL(clip.url);
      } catch (err) {
        // Ignore revoke errors.
      }
    }
    clip.url = "";
  }

  /** Clamp and round a chat typography zoom multiplier into [0.85, 1.35]. */
  function normalizeFontScale(raw) {
    var num = Number(raw);
    if (!Number.isFinite(num) || num <= 0) {
      return FONT_SCALE_DEFAULT;
    }
    var clamped = Math.min(FONT_SCALE_MAX, Math.max(FONT_SCALE_MIN, num));
    return Math.round(clamped * 100) / 100;
  }

  /** Announce a transient accessibility status message via #bv-a11y-status. */
  function announceA11y(text) {
    if (!a11yStatusEl) return;
    a11yStatusEl.textContent = "";
    a11yStatusEl.textContent = String(text || "");
  }

  /** Apply and optionally persist the Brain Chat typography zoom factor. */
  function applyFontScale(scale, opts) {
    var normalized = normalizeFontScale(scale);
    currentFontScale = normalized;
    if (document && document.documentElement && document.documentElement.style && typeof document.documentElement.style.setProperty === "function") {
      document.documentElement.style.setProperty("--bv-font-scale", String(normalized));
    }
    var pct = Math.round(normalized * 100) + "%";
    if (btnFontResetEl) btnFontResetEl.textContent = pct;
    if (btnFontDecEl) btnFontDecEl.disabled = normalized <= FONT_SCALE_MIN;
    if (btnFontIncEl) btnFontIncEl.disabled = normalized >= FONT_SCALE_MAX;
    if (!(opts && opts.skipPersist)) {
      safeSet(FONT_SCALE_KEY, String(normalized));
      announceA11y("Chat text size " + pct);
    }
  }

  /** Return the normalized draft voice clip list for a session ID (always an Array). */
  function getSessionVoiceClips(sessionId) {
    if (!sessionId) return [];
    var list = sessionDraftVoiceClips.get(sessionId);
    return Array.isArray(list) ? list : [];
  }

  /** Return the combined queued media count (voice clips + file attachments) for a session. */
  function getTotalQueuedMedia(sessionId) {
    var attCount = sessionId === activeSessionId
      ? pendingAttachments.length
      : (sessionDraftAttachments.get(sessionId) || []).length;
    return getSessionVoiceClips(sessionId).length + attCount;
  }

  /** Keep the legacy single-clip pointer synced with the first queued clip of the active session. */
  function syncLegacyPendingVoiceClip(sessionId) {
    var clips = getSessionVoiceClips(sessionId);
    pendingVoiceClip = clips.length ? clips[0] : null;
  }

  /** Map a normalized audio MIME type to a clean download extension without a leading dot. */
  function voiceExtFromMime(mimeType) {
    var m = String(mimeType || "").toLowerCase();
    if (m.indexOf("audio/ogg") === 0) return "ogg";
    if (m.indexOf("audio/mp4") === 0 || m.indexOf("audio/x-m4a") === 0) return "m4a";
    if (m.indexOf("audio/mpeg") === 0 || m.indexOf("audio/mp3") === 0) return "mp3";
    if (m.indexOf("audio/wav") === 0) return "wav";
    return "webm";
  }

  /** Build a sanitized UTC download filename: brain-voice-YYYYMMDD-HHMMSS-<N>.<ext>. */
  function buildVoiceFilename(createdAtMs, indexNum, ext) {
    var ms = Number(createdAtMs);
    if (!Number.isFinite(ms)) {
      ms = Date && typeof Date.now === "function" ? Date.now() : 0;
    }
    function pad2(n) { return (n < 10 ? "0" : "") + n; }
    var datePart;
    var timePart;
    if (typeof Date === "function") {
      var d = new Date(ms);
      datePart = d.getUTCFullYear() + pad2(d.getUTCMonth() + 1) + pad2(d.getUTCDate());
      timePart = pad2(d.getUTCHours()) + pad2(d.getUTCMinutes()) + pad2(d.getUTCSeconds());
    } else {
      // Fallback for test sandboxes where Date is stubbed as { now() } instead of a constructor.
      var totalSec = Math.max(0, Math.floor(ms / 1000));
      var daySec = totalSec % 86400;
      var z = Math.floor(totalSec / 86400) + 719468;
      var era = Math.floor(z / 146097);
      var doe = z - era * 146097;
      var yoe = Math.floor((doe - Math.floor(doe / 1460) + Math.floor(doe / 36524) - Math.floor(doe / 146096)) / 365);
      var y = yoe + era * 400;
      var doy = doe - (365 * yoe + Math.floor(yoe / 4) - Math.floor(yoe / 100));
      var mp = Math.floor((5 * doy + 2) / 153);
      var day = doy - Math.floor((153 * mp + 2) / 5) + 1;
      var month = mp + (mp < 10 ? 3 : -9);
      y += month <= 2 ? 1 : 0;
      datePart = String(y) + pad2(month) + pad2(day);
      timePart = pad2(Math.floor(daySec / 3600)) + pad2(Math.floor((daySec % 3600) / 60)) + pad2(daySec % 60);
    }
    var idx = Math.max(1, Math.floor(Number(indexNum) || 1));
    var safeExt = String(ext || "webm").toLowerCase().replace(/[^a-z0-9]/g, "") || "webm";
    return "brain-voice-" + datePart + "-" + timePart + "-" + idx + "." + safeExt;
  }

  /** Trigger a browser-local file download for a queued voice clip blob URL. */
  function downloadVoiceClip(clip) {
    if (!clip || !clip.url) return;
    var anchor = document.createElement("a");
    anchor.href = clip.url;
    anchor.download = clip.filename || buildVoiceFilename(clip.createdAt || Date.now(), 1, clip.ext || "webm");
    anchor.rel = "noopener";
    if (anchor.style) anchor.style.display = "none";
    if (document.body && typeof document.body.appendChild === "function") {
      document.body.appendChild(anchor);
    }
    if (typeof anchor.click === "function") {
      anchor.click();
    }
    if (anchor.parentNode && typeof anchor.parentNode.removeChild === "function") {
      anchor.parentNode.removeChild(anchor);
    }
    announceA11y("Downloaded " + anchor.download);
  }

  /** Pause the legacy preview audio element and any rendered multi-clip audio players without revoking blob URLs. */
  function pauseVoicePreviewAudio() {
    if (voicePreviewAudioEl) {
      try {
        if (typeof voicePreviewAudioEl.pause === "function") voicePreviewAudioEl.pause();
      } catch (err) {
        // Ignore media pause errors.
      }
    }
    if (voiceClipsListEl) {
      var listAudios = [];
      if (typeof voiceClipsListEl.querySelectorAll === "function") {
        listAudios = Array.prototype.slice.call(voiceClipsListEl.querySelectorAll("audio"));
      }
      if (!listAudios.length && Array.isArray(voiceClipsListEl.children)) {
        voiceClipsListEl.children.forEach(function (row) {
          if (row && Array.isArray(row.children)) {
            row.children.forEach(function (child) {
              if (child && String(child.tagName || "").toUpperCase() === "AUDIO") {
                listAudios.push(child);
              }
            });
          }
        });
      }
      listAudios.forEach(function (audioEl) {
        try {
          if (audioEl && typeof audioEl.pause === "function") audioEl.pause();
        } catch (err) {
          // Ignore media pause errors.
        }
      });
    }
  }

  /** Feature-detect IndexedDB availability safely across browser and Node vm environments. */
  function hasVoiceIdb() {
    try {
      return typeof window !== "undefined" && Boolean(window.indexedDB && typeof window.indexedDB.open === "function");
    } catch (err) {
      return false;
    }
  }

  /** Open (or lazily create) the bv_voice_drafts_v1 IndexedDB database, failing soft to null. */
  function openVoiceDraftDb() {
    if (!hasVoiceIdb()) return Promise.resolve(null);
    if (voiceIdbPromise) return voiceIdbPromise;
    voiceIdbPromise = new Promise(function (resolve) {
      try {
        var req = window.indexedDB.open(VOICE_IDB_NAME, 1);
        req.onupgradeneeded = function () {
          var db = req.result;
          if (db && !db.objectStoreNames.contains(VOICE_IDB_STORE)) {
            var store = db.createObjectStore(VOICE_IDB_STORE, { keyPath: "id" });
            if (store && typeof store.createIndex === "function") {
              store.createIndex("sessionId", "sessionId", { unique: false });
            }
          }
        };
        req.onsuccess = function () { resolve(req.result || null); };
        req.onerror = function () { resolve(null); };
      } catch (err) {
        resolve(null);
      }
    });
    return voiceIdbPromise;
  }

  /** Persist one voice clip draft in IndexedDB when under the 40 MiB total budget. */
  function idbPutVoiceClip(clip) {
    if (!clip || !clip.id || !clip.sessionId || !clip.blob) return Promise.resolve(false);
    return openVoiceDraftDb().then(function (db) {
      if (!db) return false;
      return new Promise(function (resolve) {
        try {
          var tx = db.transaction([VOICE_IDB_STORE], "readwrite");
          var store = tx.objectStore(VOICE_IDB_STORE);
          var getAllReq = store.getAll ? store.getAll() : null;
          function writeRecord(existingBytes) {
            if (existingBytes + (clip.bytes || 0) > VOICE_IDB_MAX_TOTAL_BYTES) {
              announceA11y("Voice draft storage limit reached; keeping clip in memory for this tab.");
              resolve(false);
              return;
            }
            var rec = {
              id: clip.id,
              sessionId: clip.sessionId,
              blob: clip.blob,
              mimeType: clip.mimeType || clip.mime_type || "audio/webm",
              ext: clip.ext || "webm",
              bytes: clip.bytes || 0,
              durationSec: clip.durationSec || 1,
              createdAt: clip.createdAt || Date.now(),
              filename: clip.filename || clip.name,
            };
            var putReq = store.put(rec);
            putReq.onsuccess = function () { resolve(true); };
            putReq.onerror = function () { resolve(false); };
          }
          if (getAllReq) {
            getAllReq.onsuccess = function () {
              var all = Array.isArray(getAllReq.result) ? getAllReq.result : [];
              var total = all.reduce(function (acc, item) { return acc + (Number(item && item.bytes) || 0); }, 0);
              writeRecord(total);
            };
            getAllReq.onerror = function () { writeRecord(0); };
          } else {
            writeRecord(0);
          }
        } catch (err) {
          resolve(false);
        }
      });
    });
  }

  /** Delete one persisted voice clip draft by ID from IndexedDB. */
  function idbDeleteVoiceClip(clipId) {
    if (!clipId) return Promise.resolve();
    return openVoiceDraftDb().then(function (db) {
      if (!db) return;
      return new Promise(function (resolve) {
        try {
          var tx = db.transaction([VOICE_IDB_STORE], "readwrite");
          var req = tx.objectStore(VOICE_IDB_STORE).delete(clipId);
          req.onsuccess = function () { resolve(); };
          req.onerror = function () { resolve(); };
        } catch (err) {
          resolve();
        }
      });
    });
  }

  /** Delete all persisted voice clip drafts belonging to one session. */
  function idbDeleteSessionVoiceClips(sessionId) {
    if (!sessionId) return Promise.resolve();
    return openVoiceDraftDb().then(function (db) {
      if (!db) return;
      return new Promise(function (resolve) {
        try {
          var tx = db.transaction([VOICE_IDB_STORE], "readwrite");
          var store = tx.objectStore(VOICE_IDB_STORE);
          var req = store.getAll ? store.getAll() : null;
          if (!req) { resolve(); return; }
          req.onsuccess = function () {
            var rows = Array.isArray(req.result) ? req.result : [];
            rows.forEach(function (r) {
              if (r && r.sessionId === sessionId && r.id) {
                store.delete(r.id);
              }
            });
            resolve();
          };
          req.onerror = function () { resolve(); };
        } catch (err) {
          resolve();
        }
      });
    });
  }

  /** Clear every persisted voice clip draft across all sessions (used on logout). */
  function idbClearAllVoiceClips() {
    return openVoiceDraftDb().then(function (db) {
      if (!db) return;
      return new Promise(function (resolve) {
        try {
          var tx = db.transaction([VOICE_IDB_STORE], "readwrite");
          var req = tx.objectStore(VOICE_IDB_STORE).clear();
          req.onsuccess = function () { resolve(); };
          req.onerror = function () { resolve(); };
        } catch (err) {
          resolve();
        }
      });
    });
  }

  /** Load persisted voice clip drafts for a single session from IndexedDB. */
  function idbLoadSessionVoiceClips(sessionId) {
    if (!sessionId) return Promise.resolve([]);
    return openVoiceDraftDb().then(function (db) {
      if (!db) return [];
      return new Promise(function (resolve) {
        try {
          var tx = db.transaction([VOICE_IDB_STORE], "readonly");
          var store = tx.objectStore(VOICE_IDB_STORE);
          var req = store.getAll ? store.getAll() : null;
          if (!req) { resolve([]); return; }
          req.onsuccess = function () {
            var rows = Array.isArray(req.result) ? req.result : [];
            resolve(rows.filter(function (r) { return r && r.sessionId === sessionId && r.blob; }));
          };
          req.onerror = function () { resolve([]); };
        } catch (err) {
          resolve([]);
        }
      });
    });
  }

  /** Asynchronously hydrate one session's voice drafts from IndexedDB, guarded against session switch races. */
  function hydrateSessionVoiceDrafts(sessionId, gen) {
    if (!sessionId || hydratedVoiceSessions.has(sessionId) || !hasVoiceIdb()) return;
    idbLoadSessionVoiceClips(sessionId).then(function (rows) {
      if (gen !== sessionSwitchGen || activeSessionId !== sessionId) return;
      hydratedVoiceSessions.add(sessionId);
      if (!rows.length) return;
      var current = getSessionVoiceClips(sessionId).slice();
      var existingIds = new Set(current.map(function (c) { return c.id; }));
      var added = 0;
      rows.forEach(function (rec) {
        if (!rec || !rec.id || existingIds.has(rec.id)) return;
        var url =
          typeof URL !== "undefined" && typeof URL.createObjectURL === "function"
            ? URL.createObjectURL(rec.blob)
            : "";
        var mimeType = rec.mimeType || "audio/webm";
        var ext = rec.ext || voiceExtFromMime(mimeType);
        current.push({
          id: rec.id,
          sessionId: sessionId,
          blob: rec.blob,
          url: url,
          mimeType: mimeType,
          mime_type: mimeType,
          ext: ext,
          bytes: rec.bytes || rec.blob.size || 0,
          durationSec: rec.durationSec || 1,
          createdAt: rec.createdAt || Date.now(),
          filename: rec.filename || buildVoiceFilename(rec.createdAt || Date.now(), current.length + 1, ext),
          name: rec.filename || buildVoiceFilename(rec.createdAt || Date.now(), current.length + 1, ext),
        });
        added += 1;
      });
      if (added > 0) {
        sessionDraftVoiceClips.set(sessionId, current);
        syncLegacyPendingVoiceClip(sessionId);
        renderVoiceTray();
      }
    });
  }

  /** Remove one queued voice clip by ID, revoke its blob URL, and delete from IndexedDB. */
  function removeVoiceClipById(sessionId, clipId) {
    var list = getSessionVoiceClips(sessionId);
    var next = [];
    list.forEach(function (c) {
      if (c.id === clipId) {
        revokeVoiceClipUrl(c);
      } else {
        next.push(c);
      }
    });
    if (next.length) {
      sessionDraftVoiceClips.set(sessionId, next);
    } else {
      sessionDraftVoiceClips.delete(sessionId);
    }
    idbDeleteVoiceClip(clipId);
    if (sessionId === activeSessionId) {
      syncLegacyPendingVoiceClip(sessionId);
      if (!next.length) {
        if (voicePreviewAudioEl) {
          pauseVoicePreviewAudio();
          voicePreviewAudioEl.src = "";
          if (typeof voicePreviewAudioEl.removeAttribute === "function") {
            voicePreviewAudioEl.removeAttribute("src");
          }
        }
        if (voiceState !== "recording" && voiceState !== "requesting") voiceState = "idle";
      } else if (voiceState !== "recording" && voiceState !== "requesting") {
        voiceState = "preview";
      }
      renderVoiceTray();
    }
  }

  /** Remove only sent clip IDs after 202 Accepted without disturbing newer recordings. */
  function removeSentVoiceClips(sessionId, sentIds) {
    var idSet = new Set(sentIds || []);
    var list = getSessionVoiceClips(sessionId);
    var remaining = [];
    list.forEach(function (c) {
      if (idSet.has(c.id)) {
        revokeVoiceClipUrl(c);
        idbDeleteVoiceClip(c.id);
      } else {
        remaining.push(c);
      }
    });
    if (remaining.length) {
      sessionDraftVoiceClips.set(sessionId, remaining);
    } else {
      sessionDraftVoiceClips.delete(sessionId);
    }
  }

  /** Revoke all blob URLs and drop all draft clips for a single session. */
  function deleteSessionVoiceDrafts(sessionId) {
    getSessionVoiceClips(sessionId).forEach(revokeVoiceClipUrl);
    sessionDraftVoiceClips.delete(sessionId);
    hydratedVoiceSessions.delete(sessionId);
    idbDeleteSessionVoiceClips(sessionId);
    if (sessionId === activeSessionId) {
      syncLegacyPendingVoiceClip(sessionId);
    }
  }

  /** Revoke all blob URLs across every session and wipe IndexedDB (logout / auth expiry). */
  function clearAllVoiceDrafts() {
    clearVoiceState({ keepPreview: true });
    sessionDraftVoiceClips.forEach(function (clips) {
      (clips || []).forEach(revokeVoiceClipUrl);
    });
    sessionDraftVoiceClips.clear();
    sessionDraftAttachments.clear();
    hydratedVoiceSessions.clear();
    pendingVoiceClip = null;
    if (voicePreviewAudioEl) {
      pauseVoicePreviewAudio();
      voicePreviewAudioEl.src = "";
      if (typeof voicePreviewAudioEl.removeAttribute === "function") {
        voicePreviewAudioEl.removeAttribute("src");
      }
    }
    voiceState = "idle";
    renderVoiceTray();
    idbClearAllVoiceClips();
  }

  /** Synchronize the inline #voice-tray UI, legacy preview element, and multi-clip list with voiceState. */
  function renderVoiceTray(statusOverride) {
    var sessionBusy = Boolean(activeSessionId && inFlightSessions[activeSessionId]);
    var clips = getSessionVoiceClips(activeSessionId);
    var totalMedia = getTotalQueuedMedia(activeSessionId);
    var isRec = voiceState === "recording";
    var isReq = voiceState === "requesting";
    var isSend = voiceState === "sending";
    if (!isRec && !isReq && !isSend) {
      voiceState = clips.length ? "preview" : "idle";
    }
    var isPrev = voiceState === "preview";

    if (voiceCountBadgeEl) {
      voiceCountBadgeEl.hidden = clips.length === 0;
      voiceCountBadgeEl.textContent = String(clips.length);
    }
    if (btnRecordVoiceEl) {
      btnRecordVoiceEl.classList.toggle("is-active", isRec || isReq);
      btnRecordVoiceEl.disabled = isReq || isRec || isSend || totalMedia >= MAX_VOICE_MEDIA_TOTAL;
      syncRecordVoiceIcon(isRec || isReq);
    }
    setBusy(sessionBusy);
    if (!voiceTrayEl) return;

    if (voiceState === "idle") {
      voiceTrayEl.hidden = true;
      voiceTrayEl.classList.remove("is-recording");
      voiceTrayEl.classList.remove("is-preview");
      if (voiceRecDotEl) voiceRecDotEl.hidden = true;
      if (voiceStatusEl) voiceStatusEl.textContent = "";
      if (voiceTimerEl) voiceTimerEl.hidden = true;
      if (voicePreviewAudioEl) voicePreviewAudioEl.hidden = true;
      if (voiceMetaEl) voiceMetaEl.hidden = true;
      if (voiceClipsListEl) {
        voiceClipsListEl.hidden = true;
        if (typeof voiceClipsListEl.replaceChildren === "function") voiceClipsListEl.replaceChildren();
      }
      if (btnVoiceAddEl) btnVoiceAddEl.hidden = true;
      if (btnVoiceDownloadEl) btnVoiceDownloadEl.hidden = true;
      if (btnVoiceStopEl) btnVoiceStopEl.hidden = true;
      if (btnVoiceCancelEl) btnVoiceCancelEl.hidden = true;
      if (btnVoiceDeleteEl) btnVoiceDeleteEl.hidden = true;
      if (btnVoiceSendEl) btnVoiceSendEl.hidden = true;
      return;
    }

    voiceTrayEl.hidden = false;
    voiceTrayEl.classList.toggle("is-recording", isRec || isReq);
    voiceTrayEl.classList.toggle("is-preview", isPrev || isSend);

    var legacyClip =
      pendingVoiceClip && (!pendingVoiceClip.sessionId || pendingVoiceClip.sessionId === activeSessionId)
        ? pendingVoiceClip
        : null;
    var singleClip = clips.length === 1 ? clips[0] : (clips.length === 0 ? legacyClip : null);
    var multiMode = clips.length >= 2;

    if (voiceRecDotEl) voiceRecDotEl.hidden = !isRec;
    if (voiceStatusEl) {
      if (statusOverride) {
        voiceStatusEl.textContent = statusOverride;
      } else if (isReq) {
        voiceStatusEl.textContent = "Requesting microphone...";
      } else if (isRec) {
        voiceStatusEl.textContent = clips.length > 0
          ? "Recording clip " + (clips.length + 1) + " of " + MAX_VOICE_MEDIA_TOTAL + "..."
          : "Recording voice...";
      } else if (isSend) {
        voiceStatusEl.textContent = clips.length > 1
          ? "Converting & sending " + clips.length + " voice clips..."
          : "Converting & sending voice...";
      } else if (multiMode) {
        voiceStatusEl.textContent = clips.length + " voice clips ready";
      } else {
        voiceStatusEl.textContent = "Voice ready";
      }
    }
    if (voiceTimerEl) {
      voiceTimerEl.hidden = !isRec;
      if (isRec) {
        voiceTimerEl.textContent = formatVoiceDuration(voiceElapsedSec) + " / " + formatVoiceDuration(MAX_VOICE_SECONDS);
      }
    }
    if (voicePreviewAudioEl) {
      var showSinglePreview = (isPrev || isSend) && !multiMode && Boolean(singleClip);
      voicePreviewAudioEl.hidden = !showSinglePreview;
      if (showSinglePreview && singleClip.url && voicePreviewAudioEl.src !== singleClip.url) {
        voicePreviewAudioEl.src = singleClip.url;
      }
    }
    if (voiceMetaEl) {
      var showSingleMeta = (isPrev || isSend) && !multiMode && Boolean(singleClip);
      voiceMetaEl.hidden = !showSingleMeta;
      if (showSingleMeta) {
        voiceMetaEl.textContent = formatVoiceDuration(singleClip.durationSec) + " · " + formatBytes(singleClip.bytes);
      }
    }
    if (voiceClipsListEl) {
      var showMulti = (isPrev || isSend) && multiMode;
      voiceClipsListEl.hidden = !showMulti;
      if (typeof voiceClipsListEl.replaceChildren === "function") {
        voiceClipsListEl.replaceChildren();
        if (showMulti) {
          clips.forEach(function (clip, idx) {
            var row = document.createElement("div");
            row.className = "voice-clip-row";
            row.setAttribute("role", "listitem");

            var hdr = document.createElement("div");
            hdr.className = "voice-clip-header";
            var meta = document.createElement("span");
            meta.className = "voice-clip-meta";
            meta.textContent =
              "#" + (idx + 1) + " · " + (clip.filename || clip.name || "voice") +
              " · " + formatVoiceDuration(clip.durationSec) + " · " + formatBytes(clip.bytes);
            hdr.appendChild(meta);

            var acts = document.createElement("div");
            acts.className = "voice-clip-actions";
            var dlBtn = document.createElement("button");
            dlBtn.type = "button";
            dlBtn.className = "btn btn-sm header-btn btn-icon-only";
            setButtonIcon(dlBtn, "bi-download", "Download", { title: "Download " + (clip.filename || "voice clip") });
            dlBtn.addEventListener("click", function () {
              downloadVoiceClip(clip);
            });
            var rmBtn = document.createElement("button");
            rmBtn.type = "button";
            rmBtn.className = "btn btn-sm header-btn voice-delete-btn btn-icon-only";
            setButtonIcon(rmBtn, "bi-trash", "Remove", { title: "Remove " + (clip.filename || "voice clip") });
            rmBtn.disabled = isSend;
            rmBtn.addEventListener("click", function () {
              removeVoiceClipById(activeSessionId, clip.id);
            });
            acts.appendChild(dlBtn);
            acts.appendChild(rmBtn);
            hdr.appendChild(acts);
            row.appendChild(hdr);

            var audioEl = document.createElement("audio");
            audioEl.className = "voice-clip-audio";
            audioEl.controls = true;
            audioEl.preload = "metadata";
            if (clip.url) audioEl.src = clip.url;
            row.appendChild(audioEl);

            voiceClipsListEl.appendChild(row);
          });
        }
      }
    }
    if (btnVoiceAddEl) {
      btnVoiceAddEl.hidden = !isPrev || totalMedia >= MAX_VOICE_MEDIA_TOTAL;
      btnVoiceAddEl.disabled = totalMedia >= MAX_VOICE_MEDIA_TOTAL;
    }
    if (btnVoiceDownloadEl) {
      btnVoiceDownloadEl.hidden = !((isPrev || isSend) && !multiMode && Boolean(singleClip));
    }
    if (btnVoiceStopEl) {
      btnVoiceStopEl.hidden = !isRec;
      btnVoiceStopEl.disabled = !isRec;
    }
    if (btnVoiceCancelEl) {
      btnVoiceCancelEl.hidden = !(isRec || isReq);
      btnVoiceCancelEl.disabled = false;
    }
    if (btnVoiceDeleteEl) {
      btnVoiceDeleteEl.hidden = !(isPrev || isSend);
      btnVoiceDeleteEl.disabled = isSend;
      setButtonIcon(btnVoiceDeleteEl, "bi-trash", multiMode ? "Clear all (" + clips.length + ")" : "Delete");
    }
    if (btnVoiceSendEl) {
      btnVoiceSendEl.hidden = !(isPrev || isSend);
      btnVoiceSendEl.disabled = isSend || sessionBusy;
      setButtonIcon(btnVoiceSendEl, "bi-send-fill", multiMode ? "Send " + clips.length + " clips" : "Send voice");
    }
  }

  /** Stop any active capture, release all MediaStream tracks, and optionally discard preview audio. */
  function clearVoiceState(opts) {
    voiceCaptureToken += 1;
    stopVoiceTimer();
    voiceAutoStopped = false;

    if (activeMediaRecorder) {
      var rec = activeMediaRecorder;
      activeMediaRecorder = null;
      rec.ondataavailable = null;
      rec.onstop = null;
      rec.onerror = null;
      try {
        if (rec.state && rec.state !== "inactive" && typeof rec.stop === "function") {
          rec.stop();
        }
      } catch (err) {
        // Ignore recorder teardown errors.
      }
    }
    stopVoiceTracks();
    voiceChunks = [];

    if (!(opts && opts.keepPreview)) {
      if (voicePreviewAudioEl) {
        pauseVoicePreviewAudio();
        voicePreviewAudioEl.src = "";
        if (typeof voicePreviewAudioEl.removeAttribute === "function") {
          voicePreviewAudioEl.removeAttribute("src");
        }
      }
      if (activeSessionId) {
        getSessionVoiceClips(activeSessionId).forEach(function (c) {
          revokeVoiceClipUrl(c);
          idbDeleteVoiceClip(c.id);
        });
        sessionDraftVoiceClips.delete(activeSessionId);
      } else if (pendingVoiceClip) {
        revokeVoiceClipUrl(pendingVoiceClip);
      }
      pendingVoiceClip = null;
    }

    var remaining = getSessionVoiceClips(activeSessionId);
    voiceState = opts && opts.keepPreview && (remaining.length || pendingVoiceClip) ? "preview" : "idle";
    renderVoiceTray();
  }

  /** Select the best supported MediaRecorder audio MIME type for the current browser. */
  function pickVoiceMimeType() {
    if (typeof MediaRecorder === "undefined" || typeof MediaRecorder.isTypeSupported !== "function") {
      return "";
    }
    for (var i = 0; i < VOICE_MIME_CANDIDATES.length; i++) {
      if (MediaRecorder.isTypeSupported(VOICE_MIME_CANDIDATES[i])) {
        return VOICE_MIME_CANDIDATES[i];
      }
    }
    return "";
  }

  /** Stop an active voice recording and transition to the inline preview state via onstop. */
  function stopVoiceRecording(autoStopped) {
    if (voiceState !== "recording" || !activeMediaRecorder) return;
    voiceAutoStopped = Boolean(autoStopped);
    stopVoiceTimer();
    try {
      if (activeMediaRecorder.state !== "inactive") {
        activeMediaRecorder.stop();
      } else {
        clearVoiceState();
        showMediaError("Voice recording stopped unexpectedly.");
      }
    } catch (err) {
      clearVoiceState();
      showMediaError("Could not finish voice recording.");
    }
  }

  /** Request microphone permission and start recording a voice note in the composer. */
  function startVoiceRecording() {
    if (!promptCapabilities.audio) {
      showMediaError("Active ACP model does not support audio attachments.");
      return;
    }
    if (voiceState === "requesting" || voiceState === "recording" || voiceState === "sending") {
      return;
    }
    if (getTotalQueuedMedia(activeSessionId) >= MAX_VOICE_MEDIA_TOTAL) {
      var msg = "Maximum 4 attachments/voice clips per message reached.";
      showMediaError(msg);
      announceA11y(msg);
      return;
    }
    var hasGetUserMedia = Boolean(
      navigator &&
      navigator.mediaDevices &&
      typeof navigator.mediaDevices.getUserMedia === "function"
    );
    if (!hasGetUserMedia || typeof MediaRecorder === "undefined") {
      if (window.isSecureContext === false) {
        showMediaError("Voice recording requires HTTPS or localhost.");
      } else {
        showMediaError("Voice recording is not supported in this browser.");
      }
      return;
    }

    // Abort any active stream/recorder without wiping previously queued clips.
    clearVoiceState({ keepPreview: true });
    pauseVoicePreviewAudio();
    var recordingSessionId = activeSessionId;
    var token = ++voiceCaptureToken;
    voiceState = "requesting";
    if (feedErrorEl) feedErrorEl.hidden = true;
    renderVoiceTray();

    navigator.mediaDevices
      .getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        },
      })
      .then(function (stream) {
        // Guard against cancel, logout, or session switch while permission prompt was open.
        if (token !== voiceCaptureToken || !authenticated || !promptCapabilities.audio) {
          stopVoiceTracks(stream);
          return;
        }
        activeVoiceStream = stream;
        voiceMimeType = pickVoiceMimeType();
        var recorder;
        try {
          var recOpts = { audioBitsPerSecond: 128000 };
          if (voiceMimeType) recOpts.mimeType = voiceMimeType;
          recorder = new MediaRecorder(stream, recOpts);
        } catch (err) {
          try {
            recorder = new MediaRecorder(stream);
          } catch (fallbackErr) {
            clearVoiceState();
            showMediaError("Could not initialize browser audio recorder.");
            return;
          }
        }

        voiceChunks = [];
        voiceStartedAt = Date.now();
        voiceElapsedSec = 0;
        voiceAutoStopped = false;
        activeMediaRecorder = recorder;

        recorder.ondataavailable = function (evt) {
          if (token !== voiceCaptureToken) return;
          if (evt && evt.data && evt.data.size > 0) {
            voiceChunks.push(evt.data);
          }
        };

        recorder.onerror = function () {
          if (token !== voiceCaptureToken) return;
          clearVoiceState();
          showMediaError("Voice recording failed. Check your microphone and try again.");
        };

        recorder.onstop = function () {
          stopVoiceTimer();
          stopVoiceTracks(stream);
          activeMediaRecorder = null;
          if (token !== voiceCaptureToken) {
            voiceChunks = [];
            return;
          }
          var firstType = voiceChunks[0] && voiceChunks[0].type ? voiceChunks[0].type : "";
          var finalMime = normalizeClientAudioMime((recorder && recorder.mimeType) || voiceMimeType || firstType);
          var blob = new Blob(voiceChunks, { type: finalMime });
          voiceChunks = [];

          if (!blob.size) {
            voiceState = "idle";
            renderVoiceTray();
            showMediaError("Recorded audio was empty. Check your microphone and try again.");
            return;
          }
          if (blob.size > MAX_MEDIA_BYTES) {
            voiceState = "idle";
            renderVoiceTray();
            showMediaError("Recorded audio exceeds the 10 MB size limit. Record a shorter clip.");
            return;
          }

          var previewUrl =
            typeof URL !== "undefined" && typeof URL.createObjectURL === "function"
              ? URL.createObjectURL(blob)
              : "";
          var durationSec = Math.max(1, voiceElapsedSec || Math.round((Date.now() - voiceStartedAt) / 1000));
          var nowMs = Date.now();
          var ts = nowMs.toString(36);
          var ext = voiceExtFromMime(finalMime);
          var existingClips = getSessionVoiceClips(recordingSessionId).slice();
          var seq = ++voiceClipSeq;
          var filename = buildVoiceFilename(nowMs, existingClips.length + 1, ext);
          var newClip = {
            id: "audio-" + ts + "-" + (++pasteCounter) + "-" + seq,
            sessionId: recordingSessionId,
            blob: blob,
            url: previewUrl,
            mimeType: finalMime,
            mime_type: finalMime,
            ext: ext,
            bytes: blob.size,
            durationSec: durationSec,
            createdAt: nowMs,
            filename: filename,
            name: filename,
          };
          existingClips.push(newClip);
          if (recordingSessionId) {
            sessionDraftVoiceClips.set(recordingSessionId, existingClips);
            hydratedVoiceSessions.add(recordingSessionId);
            idbPutVoiceClip(newClip);
          }
          if (activeSessionId === recordingSessionId) {
            syncLegacyPendingVoiceClip(recordingSessionId);
            voiceState = "preview";
            renderVoiceTray(
              voiceAutoStopped
                ? "Max recording length reached (3:00). Listen, delete, or send."
                : "Voice recording ready. Listen, delete, or send."
            );
            announceA11y("Voice clip " + existingClips.length + " ready.");
          }
        };

        voiceState = "recording";
        renderVoiceTray();
        recorder.start(250);
        voiceTimerInterval = setInterval(function () {
          if (token !== voiceCaptureToken || voiceState !== "recording") {
            stopVoiceTimer();
            return;
          }
          voiceElapsedSec = Math.floor((Date.now() - voiceStartedAt) / 1000);
          if (voiceTimerEl) {
            voiceTimerEl.textContent = formatVoiceDuration(voiceElapsedSec) + " / " + formatVoiceDuration(MAX_VOICE_SECONDS);
          }
          if (voiceElapsedSec >= MAX_VOICE_SECONDS) {
            stopVoiceRecording(true);
          }
        }, 1000);
      })
      .catch(function (err) {
        if (token !== voiceCaptureToken) return;
        clearVoiceState();
        var errName = err && err.name ? String(err.name) : "";
        if (errName === "NotAllowedError" || errName === "PermissionDeniedError") {
          showMediaError("Microphone permission denied. Allow microphone access in browser settings and retry.");
        } else if (errName === "NotFoundError" || errName === "DevicesNotFoundError") {
          showMediaError("No microphone device was found.");
        } else if (errName === "NotReadableError") {
          showMediaError("Microphone is busy or unavailable in another application.");
        } else {
          showMediaError("Could not access microphone: " + ((err && err.message) || "unknown error"));
        }
      });
  }

  /** Encode a Blob to base64 using FileReader so it matches the HTTP attachment schema. */
  function readBlobAsBase64(blob) {
    return new Promise(function (resolve, reject) {
      if (typeof FileReader === "undefined") {
        reject(new Error("FileReader unavailable"));
        return;
      }
      var reader = new FileReader();
      reader.onload = function () {
        var res = String(reader.result || "");
        var idx = res.indexOf(",");
        if (idx === -1) {
          reject(new Error("Invalid audio data URL"));
          return;
        }
        resolve(res.slice(idx + 1));
      };
      reader.onerror = function () {
        reject(new Error("Could not read recorded audio"));
      };
      reader.readAsDataURL(blob);
    });
  }

  if (btnRecordVoiceEl) {
    btnRecordVoiceEl.addEventListener("click", function () {
      startVoiceRecording();
    });
  }
  if (btnVoiceStopEl) {
    btnVoiceStopEl.addEventListener("click", function () {
      stopVoiceRecording(false);
    });
  }
  if (btnVoiceAddEl) {
    btnVoiceAddEl.addEventListener("click", function () {
      startVoiceRecording();
    });
  }
  if (btnVoiceDownloadEl) {
    btnVoiceDownloadEl.addEventListener("click", function () {
      var clips = getSessionVoiceClips(activeSessionId);
      if (clips.length) downloadVoiceClip(clips[0]);
    });
  }
  if (btnVoiceCancelEl) {
    btnVoiceCancelEl.addEventListener("click", function () {
      clearVoiceState({ keepPreview: true });
    });
  }
  if (btnVoiceDeleteEl) {
    btnVoiceDeleteEl.addEventListener("click", function () {
      clearVoiceState();
    });
  }
  if (btnVoiceSendEl) {
    btnVoiceSendEl.addEventListener("click", function () {
      sendMessage();
    });
  }

  if (btnFontDecEl) {
    btnFontDecEl.addEventListener("click", function () {
      applyFontScale(currentFontScale - FONT_SCALE_STEP);
    });
  }
  if (btnFontResetEl) {
    btnFontResetEl.addEventListener("click", function () {
      applyFontScale(FONT_SCALE_DEFAULT);
    });
  }
  if (btnFontIncEl) {
    btnFontIncEl.addEventListener("click", function () {
      applyFontScale(currentFontScale + FONT_SCALE_STEP);
    });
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
    // Stop active mic stream and revoke ephemeral blob URLs while keeping IndexedDB drafts intact.
    clearVoiceState({ keepPreview: true });
    sessionDraftVoiceClips.forEach(function (clips) {
      (clips || []).forEach(revokeVoiceClipUrl);
    });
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
      ingestComposerTextPaste(clip);
    }
  });

  chatInputEl.addEventListener("keydown", function (evt) {
    if (phrasesMenuEl && !phrasesMenuEl.hidden) {
      var phraseItems = Array.from(phrasesMenuEl.querySelectorAll(".phrase-item"));
      if (evt.key === "ArrowDown" && phraseItems.length) {
        evt.preventDefault();
        phrasesSelectedIndex = (phrasesSelectedIndex + 1) % phraseItems.length;
        phraseItems.forEach(function (el, idx) { el.classList.toggle("active", idx === phrasesSelectedIndex); });
        return;
      }
      if (evt.key === "ArrowUp" && phraseItems.length) {
        evt.preventDefault();
        phrasesSelectedIndex = (phrasesSelectedIndex - 1 + phraseItems.length) % phraseItems.length;
        phraseItems.forEach(function (el, idx) { el.classList.toggle("active", idx === phrasesSelectedIndex); });
        return;
      }
      if ((evt.key === "Tab" || evt.key === "Enter") && phraseItems.length) {
        var chosenPhrase = GOLDEN_PHRASES[phrasesSelectedIndex >= 0 ? phrasesSelectedIndex : 0];
        if (chosenPhrase) {
          evt.preventDefault();
          selectPhraseItem(chosenPhrase);
          return;
        }
      }
      if (evt.key === "Escape") {
        evt.preventDefault();
        hidePhrasesMenu();
        return;
      }
    }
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

  if (btnPasteClipboardEl) {
    btnPasteClipboardEl.addEventListener("click", function () {
      // Ignore paste clicks before login or before a session is selected.
      if (!authenticated || !activeSessionId) return;
      var reader = navigator && navigator.clipboard && navigator.clipboard.readText;
      if (typeof reader !== "function") {
        showClipboardPasteError();
        return;
      }
      var targetSessionId = activeSessionId;
      Promise.resolve(reader.call(navigator.clipboard)).then(
        function (text) {
          // Drop a late clipboard result if the operator switched sessions or logged out.
          if (!authenticated || activeSessionId !== targetSessionId) return;
          ingestComposerTextPaste(text);
        },
        function () {
          if (!authenticated || activeSessionId !== targetSessionId) return;
          showClipboardPasteError();
        }
      );
    });
  }

  if (btnQuickPhrasesEl) {
    btnQuickPhrasesEl.addEventListener("click", function (evt) {
      if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
      if (phrasesMenuEl && !phrasesMenuEl.hidden) hidePhrasesMenu();
      else renderPhrasesMenu();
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
        safeSet(SIDEBAR_COLLAPSED_KEY, collapsed ? "true" : "false");
      }
    });
  }

  if (sidebarBackdropEl) {
    sidebarBackdropEl.addEventListener("click", function () {
      setMobileDrawer(false);
    });
  }

  if (sessionTabsEl) {
    sessionTabsEl.addEventListener(
      "touchstart",
      function (evt) {
        if (!evt || !evt.touches || evt.touches.length !== 1) {
          swipeGesture = null;
          return;
        }
        if (evt.target && String(evt.target.tagName || "").toUpperCase() === "INPUT") {
          swipeGesture = null;
          return;
        }
        var row = findSessionRowEl(evt.target);
        if (!row) return;
        swipeGesture = {
          sid: row.dataset.sessionId,
          startX: evt.touches[0].clientX,
          startY: evt.touches[0].clientY,
        };
      },
      { passive: true }
    );
    sessionTabsEl.addEventListener(
      "touchend",
      function (evt) {
        if (!swipeGesture || !evt || !evt.changedTouches || !evt.changedTouches.length) {
          swipeGesture = null;
          return;
        }
        var dx = evt.changedTouches[0].clientX - swipeGesture.startX;
        var dy = evt.changedTouches[0].clientY - swipeGesture.startY;
        var sid = swipeGesture.sid;
        swipeGesture = null;
        // Require horizontal dominance so vertical scrolling inside #session-tabs is never hijacked.
        if (Math.abs(dx) <= Math.abs(dy) * 1.2) return;
        var isRtl = Boolean(document && document.documentElement && document.documentElement.dir === "rtl");
        var openDelta = isRtl ? dx : -dx;
        if (openDelta >= 36) {
          suppressNextTabClick = true;
          setOpenActionSession(sid);
          if (suppressClickTimer) clearTimeout(suppressClickTimer);
          suppressClickTimer = setTimeout(function () { suppressNextTabClick = false; suppressClickTimer = null; }, 120);
        } else if (openDelta <= -28 && openActionSessionId === sid) {
          suppressNextTabClick = true;
          setOpenActionSession(null);
          if (suppressClickTimer) clearTimeout(suppressClickTimer);
          suppressClickTimer = setTimeout(function () { suppressNextTabClick = false; suppressClickTimer = null; }, 120);
        }
      },
      { passive: true }
    );
    sessionTabsEl.addEventListener("touchcancel", function () {
      swipeGesture = null;
    });
  }

  if (btnFocusModeEl) {
    btnFocusModeEl.addEventListener("click", function () {
      focusEnteredByFullscreen = false;
      applyFocusMode(!focusMode);
    });
  }
  if (btnFullscreenToggleEl) {
    btnFullscreenToggleEl.addEventListener("click", function () {
      toggleFullscreenMode();
    });
  }
  if (btnExitFocusEl) {
    btnExitFocusEl.addEventListener("click", function () {
      exitFocusAndFullscreen();
    });
  }
  if (btnFocusFullscreenEl) {
    btnFocusFullscreenEl.addEventListener("click", function () {
      toggleFullscreenMode();
    });
  }

  document.addEventListener("fullscreenchange", handleFullscreenChange);
  document.addEventListener("webkitfullscreenchange", handleFullscreenChange);

  /** Build the per-session localStorage key for queued inline review comments. */
  function reviewCommentsKey(sessionId) {
    return REVIEW_COMMENTS_PREFIX + (sessionId || "__none__");
  }

  /** Persist queued inline review comments for a session, bounded by MAX_REVIEW_COMMENTS_BYTES. */
  function saveReviewComments(sessionId) {
    if (!sessionId) return;
    var key = reviewCommentsKey(sessionId);
    try {
      if (!pendingComments.length) {
        window.localStorage.removeItem(key);
        return;
      }
      var serialized = JSON.stringify(pendingComments);
      if (utf8Bytes(serialized) <= MAX_REVIEW_COMMENTS_BYTES) {
        window.localStorage.setItem(key, serialized);
      }
    } catch (err) {
      // Ignore storage quota errors cleanly.
    }
  }

  /** Load queued inline review comments for a session from localStorage and render the tray. */
  function loadReviewComments(sessionId) {
    pendingComments = [];
    if (!sessionId) {
      renderReviewCommentsTray();
      return;
    }
    try {
      var raw = window.localStorage.getItem(reviewCommentsKey(sessionId));
      if (raw) {
        var parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) {
          pendingComments = parsed.slice(0, MAX_QUEUED_COMMENTS).filter(function (c) {
            return c && typeof c.quote === "string" && typeof c.comment === "string";
          });
        }
      }
    } catch (err) {
      pendingComments = [];
    }
    renderReviewCommentsTray();
  }

  /** Remove persisted inline review comments for a session from localStorage. */
  function clearReviewCommentsStorage(sessionId) {
    if (!sessionId) return;
    try {
      window.localStorage.removeItem(reviewCommentsKey(sessionId));
    } catch (err) {
      // Ignore storage cleanup errors cleanly.
    }
  }

  /** Normalize a DOM Text or Element node to its nearest Element node. */
  function asDomElement(node) {
    var cur = node;
    while (cur && cur.nodeType !== 1) {
      cur = cur.parentNode;
    }
    return cur || null;
  }

  /** Return true if element carries the specified CSS class. */
  function elHasClass(el, cls) {
    return Boolean(el && el.classList && el.classList.contains(cls));
  }

  /** Walk up parentNode chain until predicate(el) matches or stopAt is reached. */
  function findAncestorEl(node, predicate, stopAt) {
    var cur = asDomElement(node);
    while (cur && cur !== stopAt) {
      if (predicate(cur)) return cur;
      cur = cur.parentNode;
    }
    return null;
  }

  /** Detect whether a selection sits in OpenUI, Code, or Markdown and extract a concise section label. */
  function extractSelectionLocation(startEl, card, bodyEl) {
    var openuiEl = findAncestorEl(startEl, function (el) { return elHasClass(el, "openui-body"); }, card);
    if (openuiEl) {
      var surface = findAncestorEl(startEl, function (el) { return elHasClass(el, "openui-surface"); }, openuiEl) || openuiEl;
      var sectionEl = null;
      var stepEl = findAncestorEl(startEl, function (el) { return elHasClass(el, "openui-step"); }, openuiEl);
      if (stepEl && stepEl.querySelector) {
        sectionEl = stepEl.querySelector("strong");
      }
      if (!sectionEl) {
        var calloutEl = findAncestorEl(startEl, function (el) { return elHasClass(el, "openui-callout"); }, openuiEl);
        if (calloutEl && calloutEl.querySelector) {
          sectionEl = calloutEl.querySelector(".openui-callout-title");
        }
      }
      if (!sectionEl) {
        var kvEl = findAncestorEl(startEl, function (el) { return elHasClass(el, "openui-kv-card"); }, openuiEl);
        if (kvEl && kvEl.querySelector) {
          sectionEl = kvEl.querySelector(".label");
        }
      }
      if (!sectionEl && surface.querySelector) {
        sectionEl = surface.querySelector(".openui-title") || surface.querySelector("th");
      }
      var openuiSec = sectionEl && sectionEl.textContent ? String(sectionEl.textContent).trim().slice(0, 60) : "";
      return { blockKind: "OpenUI", section: openuiSec };
    }
    var fenceEl = findAncestorEl(startEl, function (el) {
      return elHasClass(el, "fence-block") || String(el.tagName || "").toUpperCase() === "PRE";
    }, bodyEl);
    if (fenceEl) {
      var langEl = fenceEl.querySelector ? (fenceEl.querySelector(".fence-lang") || fenceEl.querySelector("summary")) : null;
      var codeSec = langEl && langEl.textContent ? String(langEl.textContent).trim().slice(0, 40) : "";
      return { blockKind: "Code", section: codeSec };
    }
    var mdEl = findAncestorEl(startEl, function (el) { return elHasClass(el, "md-body"); }, bodyEl) || bodyEl;
    var headingText = "";
    if (mdEl && mdEl.children) {
      for (var i = 0; i < mdEl.children.length; i++) {
        var child = mdEl.children[i];
        var tag = String(child && child.tagName || "").toUpperCase();
        if (/^H[1-6]$/.test(tag) && child.textContent) {
          headingText = String(child.textContent).trim().slice(0, 60);
        }
        if (child === startEl || (typeof child.contains === "function" && child.contains(startEl))) {
          break;
        }
      }
    }
    return { blockKind: "Markdown", section: headingText };
  }

  /** Format a human-readable location header from message sequence, block kind, and section. */
  function formatCommentLocation(item) {
    var parts = [];
    if (item.msgSeq) parts.push("Msg #" + item.msgSeq);
    parts.push(item.blockKind || "Markdown");
    if (item.section) parts.push(item.section);
    return parts.join(" · ");
  }

  /** Validate and extract an assistant-message selection suitable for inline review commenting. */
  function extractAssistantSelection() {
    if (!authenticated || !activeSessionId || !feedEl) return null;
    var sel = window && typeof window.getSelection === "function" ? window.getSelection() : null;
    if (!sel || sel.isCollapsed || !sel.rangeCount) return null;
    var normalized = String(sel.toString() || "").replace(/\s+/g, " ").trim();
    if (normalized.length < 2) return null;

    var range = sel.getRangeAt(0);
    if (!range) return null;
    var startEl = asDomElement(range.startContainer);
    var endEl = asDomElement(range.endContainer);
    if (!startEl || !endEl) return null;

    var isExcluded = function (el) {
      var tag = String(el.tagName || "").toUpperCase();
      return (
        tag === "INPUT" ||
        tag === "TEXTAREA" ||
        tag === "BUTTON" ||
        tag === "SELECT" ||
        elHasClass(el, "streaming-plain") ||
        elHasClass(el, "msg-toolbar")
      );
    };
    if (findAncestorEl(startEl, isExcluded, feedEl) || findAncestorEl(endEl, isExcluded, feedEl)) {
      return null;
    }

    var startCard = findAncestorEl(startEl, function (el) { return elHasClass(el, "msg-card"); }, feedEl);
    var endCard = findAncestorEl(endEl, function (el) { return elHasClass(el, "msg-card"); }, feedEl);
    if (!startCard || startCard !== endCard || !elHasClass(startCard, "msg-assistant")) {
      return null;
    }

    var startBody = findAncestorEl(startEl, function (el) { return elHasClass(el, "msg-body"); }, startCard);
    var endBody = findAncestorEl(endEl, function (el) { return elHasClass(el, "msg-body"); }, startCard);
    if (!startBody || !endBody || startBody !== endBody) {
      return null;
    }

    var quote = normalized.length > MAX_COMMENT_QUOTE_CHARS
      ? normalized.slice(0, MAX_COMMENT_QUOTE_CHARS) + "..."
      : normalized;
    var loc = extractSelectionLocation(startEl, startCard, startBody);
    var rect = typeof range.getBoundingClientRect === "function" ? range.getBoundingClientRect() : null;
    return {
      messageId: startCard.dataset && startCard.dataset.messageId ? startCard.dataset.messageId : "",
      msgSeq: startCard.dataset && startCard.dataset.createdSeq ? startCard.dataset.createdSeq : "",
      blockKind: loc.blockKind,
      section: loc.section,
      quote: quote,
      rect: rect,
    };
  }

  /** Clamp and position the floating selection comment popover near the selection bounding rect. */
  function positionCommentPopover(rect, isEditor) {
    if (!selectionPopoverEl || !selectionPopoverEl.style) return;
    var vw = window && typeof window.innerWidth === "number" ? window.innerWidth : 1024;
    var vh = window && typeof window.innerHeight === "number" ? window.innerHeight : 768;
    var popW = isEditor ? Math.min(360, Math.max(240, vw - 16)) : 112;
    var popH = isEditor ? 280 : 56;
    var left = rect && typeof rect.left === "number" ? rect.left : 24;
    var top = rect && typeof rect.top === "number" ? rect.top - (isEditor ? 12 : 42) : 72;
    if (top < 8) {
      top = rect && typeof rect.bottom === "number" ? rect.bottom + 8 : 56;
    }
    var maxLeft = Math.max(8, vw - popW - 8);
    var maxTop = Math.max(8, vh - popH - 8);
    left = Math.max(8, Math.min(maxLeft, left));
    top = Math.max(8, Math.min(maxTop, top));
    selectionPopoverEl.style.left = Math.round(left) + "px";
    selectionPopoverEl.style.top = Math.round(top) + "px";
  }

  /** Close the floating selection comment popover and reset transient editor state. */
  function closeSelectionPopover() {
    selectionPopoverOpen = false;
    activeSelectionDraft = null;
    editingCommentId = null;
    suppressPopoverOutsideClick = false;
    if (selectionErrorEl) {
      selectionErrorEl.hidden = true;
      selectionErrorEl.textContent = "";
    }
    if (selectionEditorEl) selectionEditorEl.hidden = true;
    if (btnSelectionCommentEl) btnSelectionCommentEl.hidden = false;
    if (selectionPopoverEl) selectionPopoverEl.hidden = true;
  }

  /** Open the compact floating Comment trigger pill for a valid assistant selection. */
  function openSelectionTrigger(draft) {
    if (!selectionPopoverEl || !draft) return;
    activeSelectionDraft = draft;
    editingCommentId = null;
    selectionPopoverOpen = true;
    if (btnSelectionCommentEl) btnSelectionCommentEl.hidden = false;
    if (selectionEditorEl) selectionEditorEl.hidden = true;
    if (selectionErrorEl) {
      selectionErrorEl.hidden = true;
      selectionErrorEl.textContent = "";
    }
    selectionPopoverEl.hidden = false;
    positionCommentPopover(draft.rect, false);
    // Prevent the trailing click event after drag-select mouseup from closing the popover immediately.
    suppressPopoverOutsideClick = true;
    setTimeout(function () {
      suppressPopoverOutsideClick = false;
    }, 0);
  }

  /** Open the inline comment editor inside the floating popover for adding or editing a comment. */
  function openSelectionEditor(draft, existingComment) {
    if (!selectionPopoverEl || !selectionEditorEl || !draft) return;
    activeSelectionDraft = draft;
    editingCommentId = existingComment ? existingComment.id : null;
    selectionPopoverOpen = true;
    if (btnSelectionCommentEl) btnSelectionCommentEl.hidden = true;
    selectionEditorEl.hidden = false;
    if (selectionLocationEl) selectionLocationEl.textContent = formatCommentLocation(draft);
    if (selectionQuoteEl) selectionQuoteEl.textContent = draft.quote || "";
    if (selectionInputEl) selectionInputEl.value = existingComment ? existingComment.comment : "";
    if (selectionErrorEl) {
      selectionErrorEl.hidden = true;
      selectionErrorEl.textContent = "";
    }
    if (btnSelectionSaveEl) btnSelectionSaveEl.textContent = existingComment ? "Save" : "Add";
    selectionPopoverEl.hidden = false;
    positionCommentPopover(draft.rect, true);
    if (selectionInputEl && typeof selectionInputEl.focus === "function") {
      selectionInputEl.focus();
    }
  }

  /** Validate and commit the active comment from the popover editor into the session review tray. */
  function commitSelectionComment() {
    if (!activeSelectionDraft || !selectionInputEl) return;
    var text = String(selectionInputEl.value || "").trim();
    if (!text) {
      if (selectionErrorEl) {
        selectionErrorEl.textContent = "Enter a comment before adding.";
        selectionErrorEl.hidden = false;
      }
      return;
    }
    if (editingCommentId) {
      var target = pendingComments.find(function (c) { return c.id === editingCommentId; });
      if (target) {
        target.comment = text;
      }
    } else {
      if (pendingComments.length >= MAX_QUEUED_COMMENTS) {
        if (selectionErrorEl) {
          selectionErrorEl.textContent = "Maximum of " + MAX_QUEUED_COMMENTS + " queued comments reached.";
          selectionErrorEl.hidden = false;
        }
        return;
      }
      commentCounter += 1;
      pendingComments.push({
        id: "rc-" + commentCounter,
        messageId: activeSelectionDraft.messageId || "",
        msgSeq: activeSelectionDraft.msgSeq || "",
        blockKind: activeSelectionDraft.blockKind || "Markdown",
        section: activeSelectionDraft.section || "",
        quote: activeSelectionDraft.quote || "",
        comment: text,
      });
    }
    saveReviewComments(activeSessionId);
    renderReviewCommentsTray();
    try {
      var sel = window && typeof window.getSelection === "function" ? window.getSelection() : null;
      if (sel && typeof sel.removeAllRanges === "function") sel.removeAllRanges();
    } catch (err) {
      // Ignore selection clearing errors in headless/VM contexts.
    }
    closeSelectionPopover();
  }

  /** Scroll to and briefly highlight the assistant message card associated with a queued comment. */
  function jumpToCommentMessage(messageId, msgSeq) {
    if (!feedEl || !feedEl.children) return;
    var target = null;
    for (var i = 0; i < feedEl.children.length; i++) {
      var card = feedEl.children[i];
      if (!card || !card.dataset) continue;
      if (messageId && card.dataset.messageId === messageId) {
        target = card;
        break;
      }
      if (!messageId && msgSeq && String(card.dataset.createdSeq || "") === String(msgSeq)) {
        target = card;
        break;
      }
    }
    if (!target) return;
    if (typeof target.scrollIntoView === "function") {
      target.scrollIntoView({ behavior: "smooth", block: "center" });
    }
    if (target.classList) {
      target.classList.add("comment-jump-highlight");
      if (commentJumpTimer) clearTimeout(commentJumpTimer);
      commentJumpTimer = setTimeout(function () {
        target.classList.remove("comment-jump-highlight");
        commentJumpTimer = null;
      }, 1200);
    }
  }

  /** Render the composer review-comments tray exclusively via safe DOM nodes and textContent. */
  function renderReviewCommentsTray() {
    if (!reviewCommentsTrayEl || !reviewCommentsListEl || !reviewCommentsCountEl) return;
    reviewCommentsListEl.replaceChildren();
    if (!pendingComments.length) {
      reviewCommentsTrayEl.hidden = true;
      reviewCommentsCountEl.textContent = "Review comments (0)";
      return;
    }
    reviewCommentsTrayEl.hidden = false;
    reviewCommentsCountEl.textContent = "Review comments (" + pendingComments.length + ")";
    pendingComments.forEach(function (item) {
      var row = document.createElement("div");
      row.className = "review-comment-item";

      var top = document.createElement("div");
      top.className = "review-comment-item-top";

      var loc = document.createElement("span");
      loc.className = "review-comment-item-loc";
      loc.textContent = formatCommentLocation(item);

      var actions = document.createElement("div");
      actions.className = "review-comment-item-actions";

      var jumpBtn = document.createElement("button");
      jumpBtn.type = "button";
      jumpBtn.className = "review-comment-act-btn btn-icon-only";
      setButtonIcon(jumpBtn, "bi-box-arrow-in-up-right", "Jump", { title: "Jump to commented message" });
      jumpBtn.addEventListener("click", function () {
        jumpToCommentMessage(item.messageId, item.msgSeq);
      });

      var editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "review-comment-act-btn btn-icon-only";
      setButtonIcon(editBtn, "bi-pencil", "Edit", { title: "Edit review comment" });
      editBtn.addEventListener("click", function (evt) {
        if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
        var rect = reviewCommentsTrayEl && typeof reviewCommentsTrayEl.getBoundingClientRect === "function"
          ? reviewCommentsTrayEl.getBoundingClientRect()
          : null;
        openSelectionEditor(
          {
            messageId: item.messageId,
            msgSeq: item.msgSeq,
            blockKind: item.blockKind,
            section: item.section,
            quote: item.quote,
            rect: rect,
          },
          item
        );
      });

      var delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "review-comment-act-btn";
      delBtn.textContent = "×";
      delBtn.setAttribute("aria-label", "Remove review comment");
      delBtn.addEventListener("click", function () {
        if (editingCommentId === item.id) {
          closeSelectionPopover();
        }
        pendingComments = pendingComments.filter(function (c) { return c.id !== item.id; });
        saveReviewComments(activeSessionId);
        renderReviewCommentsTray();
      });

      actions.appendChild(jumpBtn);
      actions.appendChild(editBtn);
      actions.appendChild(delBtn);
      top.appendChild(loc);
      top.appendChild(actions);

      var quoteEl = document.createElement("div");
      quoteEl.className = "review-comment-item-quote";
      quoteEl.textContent = item.quote.length > MAX_COMMENT_PREVIEW_CHARS
        ? item.quote.slice(0, MAX_COMMENT_PREVIEW_CHARS) + "..."
        : item.quote;

      var bodyEl = document.createElement("div");
      bodyEl.className = "review-comment-item-body";
      bodyEl.textContent = item.comment;

      row.appendChild(top);
      row.appendChild(quoteEl);
      row.appendChild(bodyEl);
      reviewCommentsListEl.appendChild(row);
    });
  }

  /** Format queued inline review comments plus optional composer notes into structured Brain feedback. */
  function formatReviewCommentsMarkdown(comments, extraText) {
    var lines = ["### Manager Inline Review Comments", ""];
    comments.forEach(function (item, idx) {
      var loc = formatCommentLocation(item);
      var singleLineQuote = String(item.quote || "").replace(/\s+/g, " ").trim();
      lines.push((idx + 1) + ". **Location:** " + loc);
      lines.push('   > "' + singleLineQuote + '"');
      lines.push("   > **MANAGER REVIEW:** " + String(item.comment || "").replace(/\r?\n/g, "\n   > "));
      lines.push("");
    });
    var note = String(extraText || "").trim();
    if (note) {
      lines.push("### Additional Notes");
      lines.push("");
      lines.push(note);
    }
    return lines.join("\n").trim();
  }

  function handleSelectionEvaluation() {
    if (selectionPopoverOpen && selectionEditorEl && !selectionEditorEl.hidden) {
      return;
    }
    var draft = extractAssistantSelection();
    if (draft) {
      openSelectionTrigger(draft);
    } else if (selectionPopoverOpen) {
      closeSelectionPopover();
    }
  }

  if (feedEl) {
    feedEl.addEventListener("mouseup", handleSelectionEvaluation);
    feedEl.addEventListener("keyup", function (evt) {
      if (evt && (evt.shiftKey || (window && typeof window.getSelection === "function" && window.getSelection()))) {
        handleSelectionEvaluation();
      }
    });
  }

  document.addEventListener("selectionchange", function () {
    if (selectionPopoverOpen && selectionEditorEl && !selectionEditorEl.hidden) return;
    if (selectionDebounceTimer) clearTimeout(selectionDebounceTimer);
    selectionDebounceTimer = setTimeout(function () {
      selectionDebounceTimer = null;
      handleSelectionEvaluation();
    }, 120);
  });

  if (btnSelectionCommentEl) {
    btnSelectionCommentEl.addEventListener("click", function (evt) {
      if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
      if (activeSelectionDraft) {
        openSelectionEditor(activeSelectionDraft, null);
      }
    });
  }

  if (btnSelectionSaveEl) {
    btnSelectionSaveEl.addEventListener("click", function (evt) {
      if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
      commitSelectionComment();
    });
  }

  if (btnSelectionCancelEl) {
    btnSelectionCancelEl.addEventListener("click", function (evt) {
      if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
      closeSelectionPopover();
    });
  }

  if (selectionInputEl) {
    selectionInputEl.addEventListener("keydown", function (evt) {
      if (!evt) return;
      if (evt.key === "Escape") {
        evt.preventDefault();
        evt.stopPropagation();
        closeSelectionPopover();
      } else if (evt.key === "Enter" && !evt.shiftKey) {
        evt.preventDefault();
        commitSelectionComment();
      }
    });
  }

  if (btnClearReviewCommentsEl) {
    btnClearReviewCommentsEl.addEventListener("click", function () {
      if (editingCommentId) {
        closeSelectionPopover();
      }
      pendingComments = [];
      clearReviewCommentsStorage(activeSessionId);
      renderReviewCommentsTray();
    });
  }

  document.addEventListener("click", function (evt) {
    if (selectionPopoverOpen) {
      if (suppressPopoverOutsideClick) {
        suppressPopoverOutsideClick = false;
      } else if (
        selectionPopoverEl &&
        typeof selectionPopoverEl.contains === "function" &&
        !selectionPopoverEl.contains(evt && evt.target)
      ) {
        closeSelectionPopover();
      }
    }
    if (phrasesMenuEl && !phrasesMenuEl.hidden) {
      var phraseTarget = evt && evt.target;
      var insideMenu = phrasesMenuEl.contains && phrasesMenuEl.contains(phraseTarget);
      var onButton = btnQuickPhrasesEl && (phraseTarget === btnQuickPhrasesEl || (btnQuickPhrasesEl.contains && btnQuickPhrasesEl.contains(phraseTarget)));
      if (!insideMenu && !onButton) hidePhrasesMenu();
    }
    if (!openActionSessionId) return;
    var row = findSessionRowEl(evt && evt.target);
    if (!row || row.dataset.sessionId !== openActionSessionId) {
      setOpenActionSession(null);
    }
  });

  document.addEventListener("keydown", function (evt) {
    if (!evt) return;
    if (
      authenticated &&
      evt.altKey &&
      evt.shiftKey &&
      !evt.ctrlKey &&
      !evt.metaKey &&
      String(evt.key || "").toLowerCase() === "f"
    ) {
      evt.preventDefault();
      focusEnteredByFullscreen = false;
      applyFocusMode(!focusMode);
      return;
    }
    // Alt+Shift+L toggles Light/Dark theme (persisted) without stealing browser shortcuts.
    if (
      authenticated &&
      evt.altKey &&
      evt.shiftKey &&
      !evt.ctrlKey &&
      !evt.metaKey &&
      String(evt.key || "").toLowerCase() === "l"
    ) {
      evt.preventDefault();
      toggleTheme();
      return;
    }
    // Ctrl/Cmd+K focuses session search; expand/open sidebar so the target is visible.
    if (
      authenticated &&
      (evt.ctrlKey || evt.metaKey) &&
      !evt.shiftKey &&
      !evt.altKey &&
      String(evt.key || "").toLowerCase() === "k"
    ) {
      evt.preventDefault();
      if (isMobileViewport()) {
        setMobileDrawer(true);
      } else if (viewerViewEl && viewerViewEl.classList.contains("sidebar-collapsed")) {
        viewerViewEl.classList.remove("sidebar-collapsed");
        if (btnSidebarToggleEl) btnSidebarToggleEl.setAttribute("aria-expanded", "true");
        safeSet(SIDEBAR_COLLAPSED_KEY, "false");
      }
      if (sessionSearchEl && typeof sessionSearchEl.focus === "function") sessionSearchEl.focus();
      return;
    }
    // Phrase navigation must work even when focus is on the trigger button, not the textarea.
    // The composer keydown handler already owns these keys when the textarea is the target.
    if (phrasesMenuEl && !phrasesMenuEl.hidden && evt.target !== chatInputEl) {
      var phraseItems = Array.from(phrasesMenuEl.querySelectorAll(".phrase-item"));
      if ((evt.key === "ArrowDown" || evt.key === "ArrowUp" || evt.key === "Enter" || evt.key === "Tab") && phraseItems.length) {
        evt.preventDefault();
        if (typeof evt.stopPropagation === "function") evt.stopPropagation();
        if (evt.key === "ArrowDown") {
          phrasesSelectedIndex = (phrasesSelectedIndex + 1) % phraseItems.length;
          phraseItems.forEach(function (el, idx) { el.classList.toggle("active", idx === phrasesSelectedIndex); });
          return;
        }
        if (evt.key === "ArrowUp") {
          phrasesSelectedIndex = (phrasesSelectedIndex - 1 + phraseItems.length) % phraseItems.length;
          phraseItems.forEach(function (el, idx) { el.classList.toggle("active", idx === phrasesSelectedIndex); });
          return;
        }
        var chosenPhrase = GOLDEN_PHRASES[phrasesSelectedIndex >= 0 ? phrasesSelectedIndex : 0];
        if (chosenPhrase) selectPhraseItem(chosenPhrase);
        return;
      }
    }
    if (evt.key !== "Escape") return;
    // Strict Escape unwind order: inline rename (stops propagation) -> selection popover -> notify popover -> phrases menu -> slash menu -> row actions -> mobile drawer -> Focus Mode.
    if (selectionPopoverOpen) {
      closeSelectionPopover();
      return;
    }
    if (relayPopoverEl && relayPopoverEl.hidden === false) {
      closeRelayPopover();
      return;
    }
    if (notifyPopoverEl && notifyPopoverEl.hidden === false) {
      closeNotifyPopover();
      return;
    }
    if (phrasesMenuEl && !phrasesMenuEl.hidden) {
      hidePhrasesMenu();
      return;
    }
    if (slashMenuEl && !slashMenuEl.hidden) {
      hideSlashMenu();
      return;
    }
    if (openActionSessionId) {
      setOpenActionSession(null);
      return;
    }
    if (viewerViewEl && viewerViewEl.classList && viewerViewEl.classList.contains("sidebar-open")) {
      setMobileDrawer(false);
      return;
    }
    if (focusMode) {
      exitFocusAndFullscreen();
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
      if (sessionPinActive) {
        // Settle pins must not look like an upward scroll that loads older history.
        userPinnedToBottom = true;
        if (jumpLatestEl) jumpLatestEl.hidden = true;
        lastScrollTop = curTop;
        return;
      }
      userPinnedToBottom = isNearBottom();
      if (userPinnedToBottom && jumpLatestEl) {
        jumpLatestEl.hidden = true;
      }
      if (curTop < lastScrollTop && curTop <= 80 && hasMoreOlder && !loadingOlder && !olderLoadError) {
        loadOlderMessages();
      }
      lastScrollTop = curTop;
    }, { passive: true });
    feedViewportEl.addEventListener("wheel", onSessionPinUserIntent, { passive: true });
    feedViewportEl.addEventListener("touchstart", onSessionPinUserIntent, { passive: true });
    feedViewportEl.addEventListener("pointerdown", onSessionPinUserIntent, { passive: true });
    feedViewportEl.addEventListener("keydown", function (evt) {
      if (!evt) return;
      if (evt.key === "ArrowUp" || evt.key === "PageUp" || evt.key === "Home") {
        onSessionPinUserIntent();
      }
    });
  }

  if (jumpLatestEl) {
    jumpLatestEl.addEventListener("click", function () {
      userPinnedToBottom = true;
      maybeScrollToBottom(true);
    });
  }

  if (btnThemeToggleEl) {
    btnThemeToggleEl.addEventListener("click", function () {
      toggleTheme();
    });
  }

  window.addEventListener("online", function () {
    if (authenticated && activeSessionId) {
      reconcileActiveSession(activeSessionId);
      if (!sse || sse.readyState === EventSource.CLOSED) connectSse(activeSessionId);
    }
  });

  document.addEventListener("visibilitychange", function () {
    if (!document.hidden) clearNotifyTitle();
    if (!document.hidden && authenticated && activeSessionId) {
      reconcileActiveSession(activeSessionId);
      if (!sse || sse.readyState === EventSource.CLOSED) connectSse(activeSessionId);
    }
  });

  window.addEventListener("focus", function () {
    clearNotifyTitle();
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

  var storedFontScale = safeGet(FONT_SCALE_KEY);
  applyFontScale(storedFontScale !== null ? storedFontScale : FONT_SCALE_DEFAULT, { skipPersist: true });

  showThoughts = safeGet(THOUGHT_STORAGE_KEY) === "1";
  toggleThoughtsEl.checked = showThoughts;
  installBrainNotifications();
  installBrainRelayUi();
  installBrainPwaPrompt();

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
