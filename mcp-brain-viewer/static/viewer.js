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
  var DEFAULT_PROJECT = "default";
  var LAST_PROJECT_STORAGE_KEY = "brain_viewer_active_project";
  var LAST_SEEN_STORAGE_KEY = "brain_viewer_last_seen_seq";
  var activeProject = DEFAULT_PROJECT;
  var activeGeneration = 0;
  var activeFetchController = null;
  var knownProjects = [];
  var projectNavEl = document.getElementById("project-nav");
  var projectStatusEl = document.getElementById("project-status");
  var feedErrorEl = document.getElementById("feed-error");
  var feedErrorTextEl = document.getElementById("feed-error-text");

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
    activeGeneration += 1;
    if (activeFetchController) {
      activeFetchController.abort();
      activeFetchController = null;
    }
    clearAllTimers();
    knownProjects = [];
    cardsById.clear();
    sourcesSeen.clear();
    feedEl.replaceChildren();
    lastSeq = 0;
    clearedBeforeSeq = 0;
    if (projectNavEl) {
      projectNavEl.replaceChildren();
      projectNavEl.hidden = true;
    }
    if (feedErrorEl) feedErrorEl.hidden = true;
    jumpBtnEl.hidden = true;
    updateSourceFilters();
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
    if (feedErrorEl) feedErrorEl.hidden = true;
    updateWaiting();
    if (wasAtBottom) {
      scrollToBottom();
    } else {
      jumpBtnEl.hidden = false;
    }
  }

  function safeStorageGet(key) {
    try {
      return window.localStorage.getItem(key);
    } catch (err) {
      return null;
    }
  }

  function safeStorageSet(key, value) {
    try {
      window.localStorage.setItem(key, value);
    } catch (err) {
      // Ignore storage quota or private-mode restrictions.
    }
  }

  function parseProjectSlug(raw) {
    if (!raw || typeof raw !== "string") return null;
    if (/[\x00-\x1f\x7f]/.test(raw)) return null;
    var cleaned = raw.replace(/^ +| +$/g, "").toLowerCase();
    return /^[a-z0-9][a-z0-9._-]{0,63}$/.test(cleaned) ? cleaned : null;
  }

  function normalizeProjectSlug(raw) {
    return parseProjectSlug(raw) || DEFAULT_PROJECT;
  }

  function getInitialProject(projectsList) {
    var params = new URLSearchParams(window.location.search);
    var urlProject = params.get("project");
    if (urlProject) return normalizeProjectSlug(urlProject);
    var saved = safeStorageGet(LAST_PROJECT_STORAGE_KEY);
    if (saved) return normalizeProjectSlug(saved);
    if (projectsList && projectsList.length > 0) {
      return normalizeProjectSlug(projectsList[0].project);
    }
    return DEFAULT_PROJECT;
  }

  function syncProjectUrl(project, replace) {
    var url = new URL(window.location.href);
    url.searchParams.set("project", project);
    var method = replace ? "replaceState" : "pushState";
    window.history[method]({ project: project }, "", url.toString());
    safeStorageSet(LAST_PROJECT_STORAGE_KEY, project);
  }

  function loadLastSeenMap() {
    try {
      return JSON.parse(safeStorageGet(LAST_SEEN_STORAGE_KEY) || "{}");
    } catch (err) {
      return {};
    }
  }

  function markProjectSeen(project, seq) {
    var seen = loadLastSeenMap();
    var prev = Number(seen[project] || 0);
    if (Number(seq) > prev) {
      seen[project] = Number(seq);
      safeStorageSet(LAST_SEEN_STORAGE_KEY, JSON.stringify(seen));
    }
  }

  function announceStatus(text) {
    if (projectStatusEl) projectStatusEl.textContent = text;
  }

  function renderFeedLoadingState(project) {
    if (feedErrorEl) feedErrorEl.hidden = true;
    waitingEl.hidden = false;
    waitingEl.textContent = "Loading project " + project;
  }

  function renderFeedEmptyState(project) {
    if (feedErrorEl) feedErrorEl.hidden = true;
    waitingEl.hidden = false;
    waitingEl.textContent = "No output for project " + project;
  }

  function renderFeedErrorState(project) {
    waitingEl.hidden = true;
    if (!feedErrorEl) return;
    feedErrorEl.hidden = false;
    if (feedErrorTextEl) {
      feedErrorTextEl.textContent = "Could not load project " + project;
    }
  }

  function renderFeedAuthErrorState() {
    showLogin();
  }

  function upsertProjectSummary(summary) {
    if (!summary || !summary.project) return;
    var slug = parseProjectSlug(summary.project);
    if (!slug) return;
    var next = knownProjects.filter(function (item) {
      return parseProjectSlug(item.project) !== slug;
    });
    next.push(summary);
    next.sort(function (a, b) {
      return Number(b.latest_event_seq || 0) - Number(a.latest_event_seq || 0);
    });
    knownProjects = next;
  }

  function renderProjectSwitcher() {
    if (!projectNavEl) return;
    projectNavEl.replaceChildren();
    if (!authenticated || !knownProjects.length) {
      projectNavEl.hidden = true;
      return;
    }
    projectNavEl.hidden = false;
    var seen = loadLastSeenMap();
    knownProjects.forEach(function (item) {
      var slug = parseProjectSlug(item.project);
      if (!slug) return;
      var button = document.createElement("button");
      button.type = "button";
      button.className = "project-btn";
      button.dataset.project = slug;
      var unread = Number(item.latest_event_seq || 0) > Number(seen[slug] || 0);
      var label = slug;
      if (slug !== activeProject && unread) label += " new";
      button.textContent = label;
      if (slug === activeProject) button.setAttribute("aria-current", "true");
      button.addEventListener("click", function () {
        switchProject(slug, true);
      });
      projectNavEl.appendChild(button);
    });
  }

  function loadProjects() {
    var gen = activeGeneration;
    return fetch("/api/projects", { credentials: "same-origin" })
      .then(function (resp) {
        if (!authenticated || gen !== activeGeneration) return [];
        if (resp.status === 401 || resp.status === 403) {
          renderFeedAuthErrorState();
          return [];
        }
        if (!resp.ok) return [];
        return resp.json();
      })
      .then(function (data) {
        if (!authenticated || gen !== activeGeneration) return [];
        if (data && data.projects) knownProjects = data.projects;
        renderProjectSwitcher();
        return knownProjects;
      })
      .catch(function () {
        return [];
      });
  }

  function switchProject(nextProject, pushHistory) {
    if (!authenticated) return Promise.resolve();
    var target = normalizeProjectSlug(nextProject);
    var gen = ++activeGeneration;
    if (activeFetchController) {
      activeFetchController.abort();
      activeFetchController = null;
    }
    clearAllTimers();
    activeProject = target;
    syncProjectUrl(target, pushHistory === false);
    cardsById.clear();
    feedEl.replaceChildren();
    sourcesSeen.clear();
    updateSourceFilters();
    lastSeq = 0;
    clearedBeforeSeq = 0;
    renderFeedLoadingState(target);
    renderProjectSwitcher();
    announceStatus("Loading project " + target);
    return catchUp().then(function () {
      if (!authenticated || gen !== activeGeneration) return;
      connectSse();
    });
  }

  function catchUp() {
    var gen = activeGeneration;
    var project = activeProject;
    if (activeFetchController) activeFetchController.abort();
    var controller = new AbortController();
    activeFetchController = controller;
    return fetch(
      "/api/messages?project=" + encodeURIComponent(project) + "&since_seq=" + lastSeq,
      { credentials: "same-origin", signal: controller.signal }
    )
      .then(function (resp) {
        if (gen !== activeGeneration) return null;
        if (resp.status === 401 || resp.status === 403) {
          renderFeedAuthErrorState();
          return null;
        }
        if (!resp.ok) throw new Error("HTTP " + resp.status);
        return resp.json();
      })
      .then(function (data) {
        if (!data || gen !== activeGeneration || project !== activeProject) return;
        if (feedErrorEl) feedErrorEl.hidden = true;
        var messages = (data.messages || []).filter(function (msg) {
          if (!msg || !msg.project) return true;
          return parseProjectSlug(msg.project) === project;
        });
        messages.forEach(upsertMessage);
        var seq = data.latest_event_seq;
        if (typeof seq !== "number") seq = data.latest_seq;
        if (typeof seq === "number") lastSeq = Math.max(lastSeq, seq);
        markProjectSeen(project, lastSeq);
        if (cardsById.size === 0) renderFeedEmptyState(project);
        else updateWaiting();
        renderProjectSwitcher();
        announceStatus("Showing project " + project);
      })
      .catch(function (err) {
        if (err && err.name === "AbortError") return;
        if (gen !== activeGeneration) return;
        renderFeedErrorState(project);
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
    var gen = activeGeneration;
    watchdogTimer = setTimeout(function () {
      if (!authenticated || gen !== activeGeneration) return;
      // Zombie socket: no heartbeat or message for ZOMBIE_TIMEOUT_MS.
      closeSse();
      setBadge("Reconnecting...", "warn");
      catchUp().then(function () {
        if (!authenticated || gen !== activeGeneration) return;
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
    var streamProject = activeProject;
    var streamGen = activeGeneration;
    var es = new EventSource(
      "/api/events?project=" +
        encodeURIComponent(streamProject) +
        "&since_seq=" +
        lastSeq
    );
    eventSource = es;

    function markLive() {
      gotData = true;
      errorStreak = 0;
      backoffMs = BACKOFF_START_MS;
      stopPolling();
      resetWatchdog();
      setBadge("Live", "live");
    }

    es.onopen = function () {
      if (streamGen !== activeGeneration || eventSource !== es) return;
      markLive();
    };
    es.addEventListener("ping", function () {
      if (streamGen !== activeGeneration || eventSource !== es) return;
      markLive();
    });
    es.addEventListener("projects", function (evt) {
      if (streamGen !== activeGeneration || eventSource !== es) return;
      try {
        var summary = JSON.parse(evt.data);
        upsertProjectSummary(summary);
        if (parseProjectSlug(summary.project) === activeProject) {
          markProjectSeen(activeProject, Number(summary.latest_event_seq || 0));
        }
        renderProjectSwitcher();
      } catch (err) {
        // A bad summary must not replace the open feed.
      }
    });
    es.onmessage = function (evt) {
      if (streamGen !== activeGeneration || eventSource !== es) return;
      markLive();
      try {
        var msg = JSON.parse(evt.data);
        if (
          msg.project &&
          parseProjectSlug(msg.project) !== activeProject
        ) {
          return;
        }
        if (typeof msg.event_seq === "number") {
          lastSeq = Math.max(lastSeq, msg.event_seq);
          markProjectSeen(activeProject, lastSeq);
        }
        upsertMessage(msg);
      } catch (err) {
        // Ignore malformed frames; the next catch-up reconciles.
      }
    };
    es.onerror = function () {
      if (streamGen !== activeGeneration || eventSource !== es) return;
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
    var gen = activeGeneration;
    backoffMs = BACKOFF_START_MS;
    errorStreak = 0;
    catchUp().then(function () {
      if (!authenticated || gen !== activeGeneration) return;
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

  window.addEventListener("popstate", function () {
    if (!authenticated) return;
    switchProject(getInitialProject(knownProjects), false);
  });
  var retryEl = document.getElementById("feed-error-retry");
  if (retryEl) {
    retryEl.addEventListener("click", function () {
      switchProject(activeProject, false);
    });
  }
  window.addEventListener("online", reconnectNow);
  document.addEventListener("visibilitychange", function () {
    if (!document.hidden) reconnectNow();
  });

  function startViewerSession() {
    var gen = ++activeGeneration;
    showViewer();
    return loadProjects()
      .then(function (projects) {
        if (!authenticated || gen !== activeGeneration) return;
        activeProject = getInitialProject(projects);
        syncProjectUrl(activeProject, true);
        renderProjectSwitcher();
        return catchUp();
      })
      .then(function () {
        if (!authenticated || gen !== activeGeneration) return;
        connectSse();
      });
  }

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
        return startViewerSession();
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
      return startViewerSession();
    })
    .catch(function () {
      showLogin();
    });
})();
