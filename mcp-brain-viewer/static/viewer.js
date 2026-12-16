/* Sibling Docs: mcp-brain-viewer/README.md | Decisions: mcp-brain-viewer/DECISIONS.md
   Live viewer engine: SSE-first with Last-Event-ID catch-up, poll fallback,
   zombie watchdog, and segmented safe rendering. Class/hidden updates only. */
(function () {
  "use strict";

  var ZOMBIE_TIMEOUT_MS = 35000;
  var POLL_INTERVAL_MS = 3000;
  var BACKOFF_START_MS = 1000;
  var BACKOFF_MAX_MS = 10000;
  var SSE_RETRY_MS = 30000;

  var feedEl = document.getElementById("feed");
  var badgeEl = document.getElementById("conn-badge");
  var waitingEl = document.getElementById("waiting-state");
  var loginViewEl = document.getElementById("login-view");
  var viewerViewEl = document.getElementById("viewer-view");
  var loginErrorEl = document.getElementById("login-error");
  var jumpBtnEl = document.getElementById("jump-latest");
  var sourceFiltersEl = document.getElementById("source-filters");

  var cardsById = new Map();
  var sourcesSeen = new Set();
  var clearedBeforeSeq = 0;
  var lastSeq = 0;
  var csrfToken = "";
  var eventSource = null;
  var watchdogTimer = null;
  var reconnectTimer = null;
  var pollTimer = null;
  var sseRetryTimer = null;
  var backoffMs = BACKOFF_START_MS;
  var errorStreak = 0;
  var gotData = false;
  var authenticated = false;

  function setBadge(text, tone) {
    badgeEl.textContent = text;
    badgeEl.className = "badge badge-" + tone;
  }

  function clearAllTimers() {
    closeSse();
    stopPolling();
    if (watchdogTimer !== null) {
      clearTimeout(watchdogTimer);
      watchdogTimer = null;
    }
    if (reconnectTimer !== null) {
      clearTimeout(reconnectTimer);
      reconnectTimer = null;
    }
  }

  function showLogin() {
    authenticated = false;
    clearAllTimers();
    loginViewEl.hidden = false;
    viewerViewEl.hidden = true;
    setBadge("Offline", "idle");
  }

  function showViewer() {
    authenticated = true;
    loginViewEl.hidden = true;
    viewerViewEl.hidden = false;
  }

  function updateWaiting() {
    waitingEl.hidden = cardsById.size > 0;
  }

  function updateSourceFilters() {
    if (sourcesSeen.size > 1) {
      sourceFiltersEl.hidden = false;
      sourceFiltersEl.textContent = "Sources: " + Array.from(sourcesSeen).join(", ");
    } else {
      sourceFiltersEl.hidden = true;
    }
  }

  function nearBottom() {
    var doc = document.documentElement;
    return doc.scrollHeight - doc.scrollTop - window.innerHeight < 160;
  }

  function scrollToBottom() {
    window.scrollTo(0, document.documentElement.scrollHeight);
    jumpBtnEl.hidden = true;
  }

  function makeCopyButton(rawText) {
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "copy-btn";
    btn.textContent = "Copy";
    btn.addEventListener("click", function () {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(rawText)
          .then(function () {
            btn.textContent = "Copied";
            setTimeout(function () {
              btn.textContent = "Copy";
            }, 1600);
          })
          .catch(function () {});
      }
    });
    return btn;
  }

  function renderSegments(content, bodyEl) {
    var segments = window.BrainViewerSegmenter.segmentBrainOutput(content);
    segments.forEach(function (seg) {
      if (seg.type === "markdown") {
        var div = document.createElement("div");
        div.className = "md-body";
        div.innerHTML = window.BrainViewerMarkdown.renderSafeMarkdown(seg.raw);
        bodyEl.appendChild(div);
      } else if (seg.type === "openui") {
        var openuiFn =
          window.OpenUIPreview &&
          typeof window.OpenUIPreview.renderOpenUIHtml === "function"
            ? window.OpenUIPreview.renderOpenUIHtml
            : typeof window.renderOpenUIHtml === "function"
              ? window.renderOpenUIHtml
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
          bodyEl.appendChild(box);
        } else {
          var pre = document.createElement("pre");
          var code = document.createElement("code");
          code.textContent = seg.raw;
          pre.appendChild(code);
          bodyEl.appendChild(pre);
        }
      } else {
        // mermaid and hands_xml render as escaped code with one-click copy.
        bodyEl.appendChild(makeCopyButton(seg.raw));
        var block = document.createElement("pre");
        var blockCode = document.createElement("code");
        blockCode.textContent = seg.raw;
        block.appendChild(blockCode);
        bodyEl.appendChild(block);
      }
    });
  }

  function insertCard(card) {
    var created = Number(card.dataset.createdSeq || "0");
    var children = Array.from(feedEl.children);
    for (var i = 0; i < children.length; i++) {
      if (Number(children[i].dataset.createdSeq || "0") > created) {
        feedEl.insertBefore(card, children[i]);
        return;
      }
    }
    feedEl.appendChild(card);
  }

  function upsertMessage(msg) {
    if (!msg || typeof msg.message_id !== "string") return;
    if (msg.created_seq <= clearedBeforeSeq && !cardsById.has(msg.message_id)) return;
    var wasAtBottom = nearBottom();
    var card = cardsById.get(msg.message_id);
    if (!card) {
      card = document.createElement("article");
      card.className = "msg-card";
      card.dataset.messageId = msg.message_id;
      card.dataset.createdSeq = String(msg.created_seq);
      var head = document.createElement("div");
      head.className = "msg-head";
      var title = document.createElement("p");
      title.className = "msg-title";
      title.dataset.role = "title";
      var source = document.createElement("span");
      source.className = "msg-source";
      source.dataset.role = "source";
      var status = document.createElement("span");
      status.className = "msg-status";
      status.dataset.role = "status";
      head.appendChild(title);
      head.appendChild(source);
      head.appendChild(status);
      var body = document.createElement("div");
      body.className = "msg-body";
      card.appendChild(head);
      card.appendChild(body);
      cardsById.set(msg.message_id, card);
      insertCard(card);
    }
    var titleEl = card.querySelector('[data-role="title"]');
    var sourceEl = card.querySelector('[data-role="source"]');
    var statusEl = card.querySelector('[data-role="status"]');
    var bodyEl = card.querySelector(".msg-body");
    titleEl.textContent = msg.title || "Brain output";
    if (msg.source) {
      sourceEl.textContent = msg.source;
      sourcesSeen.add(msg.source);
      updateSourceFilters();
    }
    statusEl.textContent = msg.status;
    statusEl.className =
      "msg-status badge-" + (msg.status === "streaming" ? "streaming" : "live");
    bodyEl.replaceChildren();
    renderSegments(msg.content || "", bodyEl);
    updateWaiting();
    if (wasAtBottom) {
      scrollToBottom();
    } else {
      jumpBtnEl.hidden = false;
    }
  }

  function catchUp() {
    return fetch("/api/messages?since_seq=" + lastSeq, { credentials: "same-origin" })
      .then(function (resp) {
        if (resp.status === 401) {
          showLogin();
          return null;
        }
        return resp.json();
      })
      .then(function (data) {
        if (!data) return;
        (data.messages || []).forEach(upsertMessage);
        if (typeof data.latest_seq === "number") {
          lastSeq = Math.max(lastSeq, data.latest_seq);
        }
        updateWaiting();
      })
      .catch(function () {
        // Poll/SSE retry paths recover transient network failures.
      });
  }

  function stopPolling() {
    if (pollTimer !== null) {
      clearInterval(pollTimer);
      pollTimer = null;
    }
    if (sseRetryTimer !== null) {
      clearInterval(sseRetryTimer);
      sseRetryTimer = null;
    }
  }

  function startPolling() {
    if (pollTimer !== null) return;
    setBadge("Polling (3s)", "warn");
    pollTimer = setInterval(function () {
      catchUp();
    }, POLL_INTERVAL_MS);
    // Keep retrying SSE until the stream stabilizes.
    sseRetryTimer = setInterval(function () {
      connectSse();
    }, SSE_RETRY_MS);
  }

  function scheduleReconnect() {
    if (reconnectTimer !== null) return;
    var delay = backoffMs;
    backoffMs = Math.min(backoffMs * 2, BACKOFF_MAX_MS);
    reconnectTimer = setTimeout(function () {
      reconnectTimer = null;
      connectSse();
    }, delay);
  }

  function resetWatchdog() {
    if (watchdogTimer !== null) clearTimeout(watchdogTimer);
    watchdogTimer = setTimeout(function () {
      // Zombie socket: no heartbeat or message for ZOMBIE_TIMEOUT_MS.
      closeSse();
      setBadge("Reconnecting...", "warn");
      catchUp().then(function () {
        backoffMs = BACKOFF_START_MS;
        scheduleReconnect();
      });
    }, ZOMBIE_TIMEOUT_MS);
  }

  function closeSse() {
    if (eventSource) {
      eventSource.close();
      eventSource = null;
    }
  }

  function connectSse() {
    if (!authenticated) return;
    closeSse();
    gotData = false;
    setBadge("Connecting...", "warn");
    // The browser replays with its Last-Event-ID header automatically on
    // reconnect; the explicit query keeps first-connect catch-up exact.
    var es = new EventSource("/api/events?since_seq=" + lastSeq);
    eventSource = es;

    function markLive() {
      gotData = true;
      errorStreak = 0;
      backoffMs = BACKOFF_START_MS;
      stopPolling();
      resetWatchdog();
      setBadge("Live", "live");
    }

    es.onopen = markLive;
    es.addEventListener("ping", markLive);
    es.onmessage = function (evt) {
      markLive();
      try {
        var msg = JSON.parse(evt.data);
        if (typeof msg.event_seq === "number") {
          lastSeq = Math.max(lastSeq, msg.event_seq);
        }
        upsertMessage(msg);
      } catch (err) {
        // Ignore malformed frames; the next catch-up reconciles.
      }
    };
    es.onerror = function () {
      closeSse();
      if (!authenticated) return;
      if (!gotData) {
        errorStreak += 1;
        if (errorStreak >= 2) {
          catchUp();
          startPolling();
        } else {
          setBadge("Reconnecting...", "warn");
          scheduleReconnect();
        }
      } else {
        setBadge("Reconnecting...", "warn");
        scheduleReconnect();
      }
    };
  }

  function reconnectNow() {
    if (!authenticated) return;
    backoffMs = BACKOFF_START_MS;
    errorStreak = 0;
    catchUp().then(function () {
      connectSse();
    });
  }

  document.getElementById("btn-reconnect").addEventListener("click", reconnectNow);
  document.getElementById("btn-clear").addEventListener("click", function () {
    clearedBeforeSeq = lastSeq;
    cardsById.clear();
    feedEl.replaceChildren();
    updateWaiting();
  });
  document.getElementById("btn-logout").addEventListener("click", function () {
    fetch("/api/auth/logout", {
      method: "POST",
      credentials: "same-origin",
      headers: { "X-CSRF-Token": csrfToken },
    }).then(function () {
      showLogin();
    });
  });
  jumpBtnEl.addEventListener("click", scrollToBottom);

  window.addEventListener("online", reconnectNow);
  document.addEventListener("visibilitychange", function () {
    if (!document.hidden) reconnectNow();
  });

  document.getElementById("login-form").addEventListener("submit", function (evt) {
    evt.preventDefault();
    var username = document.getElementById("login-username").value;
    var password = document.getElementById("login-password").value;
    fetch("/api/auth/login", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: username, password: password }),
    })
      .then(function (resp) {
        if (resp.status !== 200) throw new Error("login failed");
        return resp.json();
      })
      .then(function (data) {
        csrfToken = data.csrf_token || "";
        loginErrorEl.hidden = true;
        showViewer();
        return catchUp();
      })
      .then(function () {
        connectSse();
      })
      .catch(function () {
        loginErrorEl.textContent = "Invalid username or password.";
        loginErrorEl.hidden = false;
      });
  });

  fetch("/api/auth/me", { credentials: "same-origin" })
    .then(function (resp) {
      if (resp.status !== 200) throw new Error("unauthenticated");
      return resp.json();
    })
    .then(function (data) {
      csrfToken = data.csrf_token || "";
      showViewer();
      return catchUp();
    })
    .then(function () {
      connectSse();
    })
    .catch(function () {
      showLogin();
    });
})();
