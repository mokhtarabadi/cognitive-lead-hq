/* Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
   Strict-CSP controller. Every listener is bound from this file. */
(function () {
  "use strict";

  const TURN_PAGE_SIZE = 12;
  const MARKDOWN_COLLAPSE_CHARS = 4000;

  const state = {
    csrf: "",
    username: "",
    projectId: "",
    sessionId: "",
    comments: [],
    lastFailedIds: [],
    abort: null,
    draftKey: "wb-draft",
    pendingSelection: null,
    sessions: [],
    renameTargetId: "",
    runners: ["oc-brain", "grok-brain", "agy-brain"],
    agyRows: [],
    ws: null,
    wsBackoff: 1000,
    resumedFor: "",
    livePre: null,
    account: null,
    turns: [],
    visibleTurns: TURN_PAGE_SIZE,
  };

  const $ = function (id) { return document.getElementById(id); };
  const clientLines = [];

  function wbLog(level, message, detail) {
    const line = new Date().toISOString() + " " + level + " " + message + (detail ? " " + detail : "");
    if (level === "error") console.error("[workbench]", message, detail || "");
    else console.info("[workbench]", message, detail || "");
    clientLines.push(line);
    if (clientLines.length > 200) clientLines.shift();
    const pre = $("debug-log");
    if (pre) pre.textContent = clientLines.join("\n");
    if (!state.csrf) return;
    fetch("/api/debug/client", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": state.csrf },
      credentials: "same-origin",
      body: JSON.stringify({ lines: [{ level: level, message: message, detail: detail || "" }] }),
    }).catch(function (err) { console.error("[workbench] log post failed", err); });
  }

  function setStatus(text) {
    $("live-status").textContent = text;
  }

  function show(el, on) {
    el.classList.toggle("wb-hidden", !on);
  }

  async function api(path, options) {
    const opts = options || {};
    const headers = Object.assign({ "Accept": "application/json" }, opts.headers || {});
    if (opts.csrf) headers["X-CSRF-Token"] = state.csrf;
    const response = await fetch(path, {
      method: opts.method || "GET",
      headers: headers,
      body: opts.body ? JSON.stringify(opts.body) : undefined,
      credentials: "same-origin",
    });
    if (response.status === 401) {
      sessionStorage.setItem(state.draftKey, $("composer-input").value || "");
      show($("workspace-view"), false);
      show($("login-view"), true);
    }
    return response;
  }

  async function login(event) {
    event.preventDefault();
    $("login-error").textContent = "";
    const response = await api("/api/auth/login", {
      method: "POST",
      body: { username: $("username").value, password: $("password").value },
    });
    if (!response.ok) {
      wbLog("error", "login failed", "status=" + response.status);
      $("login-error").textContent = response.status === 429 ? "Too many attempts. Wait and retry." : "Login failed.";
      return;
    }
    const data = await response.json();
    state.csrf = data.csrf_token;
    state.username = data.username;
    wbLog("info", "login ok", data.username || "");
    show($("login-view"), false);
    show($("workspace-view"), true);
    show($("logout-button"), true);
    await loadMeRunners();
    await loadProjects();
  }

  function applyRunners(names) {
    const values = (names && names.length) ? names : state.runners;
    state.runners = values;
    const select = $("runner-select");
    const current = select.value;
    select.replaceChildren();
    values.forEach(function (name) {
      const option = document.createElement("option");
      option.value = name;
      option.textContent = name;
      select.appendChild(option);
    });
    if (values.indexOf(current) >= 0) select.value = current;
  }

  async function loadMeRunners() {
    const response = await api("/api/auth/me");
    if (!response.ok) return;
    const data = await response.json();
    if (data.csrf_token) state.csrf = data.csrf_token;
    applyRunners(data.runners || []);
  }

  async function loadProjects() {
    const response = await api("/api/projects");
    if (!response.ok) {
      wbLog("error", "projects failed", "status=" + response.status);
      return;
    }
    const data = await response.json();
    const nav = $("project-tabs");
    nav.replaceChildren();
    (data.projects || []).forEach(function (project) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = project.name;
      button.dataset.projectId = project.project_id;
      button.addEventListener("click", function () {
        state.projectId = project.project_id;
        loadSessions();
      });
      nav.appendChild(button);
    });
    wbLog("info", "projects", String((data.projects || []).length));
    if (!state.projectId && data.projects && data.projects[0]) {
      state.projectId = data.projects[0].project_id;
      loadSessions();
    }
  }

  async function loadSessions() {
    if (!state.projectId) {
      wbLog("error", "sessions skipped", "no project");
      return;
    }
    const response = await api("/api/sessions?project_id=" + encodeURIComponent(state.projectId));
    if (!response.ok) {
      wbLog("error", "sessions failed", "status=" + response.status);
      return;
    }
    const data = await response.json();
    const list = $("session-list");
    list.replaceChildren();
    const sessions = data.sessions || [];
    state.sessions = sessions;
    wbLog("info", "sessions", String(sessions.length));
    show($("sidebar-empty"), sessions.length === 0);
    const emptyCopy = $("empty-state").querySelector("p");
    if (!state.sessionId) {
      emptyCopy.textContent = "No sessions yet. Start a new chat or import an idle agy conversation.";
      show($("empty-state"), sessions.length === 0);
    }
    sessions.forEach(function (session) {
      const row = document.createElement("div");
      row.className = "wb-session-row";
      const button = document.createElement("button");
      button.type = "button";
      button.className = "wb-session-select";
      if (session.id === state.sessionId) {
        row.classList.add("wb-session-active");
        button.setAttribute("aria-current", "true");
      }
      const title = document.createElement("span");
      title.className = "wb-session-title";
      title.textContent = session.title || "Session";
      const badge = document.createElement("span");
      badge.className = "wb-session-meta";
      badge.textContent = session.runner || "";
      button.append(title, badge);
      button.addEventListener("click", function () { openSession(session.id); });
      const rename = document.createElement("button");
      rename.type = "button";
      rename.className = "wb-session-rename btn btn-sm btn-outline-secondary";
      rename.textContent = "Rename";
      rename.addEventListener("click", function () { openRename(session.id, session.title || ""); });
      row.append(button, rename);
      list.appendChild(row);
    });
  }

  async function createSession() {
    const response = await api("/api/sessions", {
      method: "POST",
      csrf: true,
      body: { project_id: state.projectId, runner: $("runner-select").value, title: "New session" },
    });
    if (!response.ok) {
      wbLog("error", "new session failed", "status=" + response.status);
      return;
    }
    const data = await response.json();
    wbLog("info", "session created", data.session && data.session.id);
    await openSession(data.session.id);
    loadSessions();
  }

  function renderTurns(stickToBottom) {
    const turns = state.turns || [];
    const root = $("turns-container");
    root.replaceChildren();
    const emptyCopy = $("empty-state").querySelector("p");
    if (!turns.length && state.sessionId) {
      emptyCopy.textContent = "Start the conversation below. Press Ctrl+Enter to send.";
    }
    show($("empty-state"), !turns.length);
    const hidden = Math.max(0, turns.length - state.visibleTurns);
    if (hidden > 0) {
      const earlier = document.createElement("button");
      earlier.type = "button";
      earlier.id = "load-earlier-turns";
      earlier.className = "btn btn-sm btn-outline-secondary wb-load-earlier";
      earlier.textContent = "Load 12 earlier turns (" + hidden + " hidden)";
      earlier.addEventListener("click", function () {
        state.visibleTurns = Math.min(turns.length, state.visibleTurns + TURN_PAGE_SIZE);
        renderTurns(false);
      });
      root.appendChild(earlier);
    }
    turns.slice(-state.visibleTurns).forEach(function (turn) {
      root.appendChild(renderTurn(turn));
    });
    if (stickToBottom) scrollTranscript();
  }

  function renderTurn(turn) {
    const card = document.createElement("article");
    if (turn.role === "user") {
      card.className = "wb-bubble-user";
      const header = document.createElement("p");
      header.className = "wb-bubble-header";
      header.textContent = "You";
      const pre = document.createElement("pre");
      pre.className = "wb-user-text";
      pre.textContent = turn.raw_text || "";
      card.append(header, pre);
      return card;
    }
    card.className = "wb-bubble-assistant";
    const meta = document.createElement("p");
    meta.className = "wb-bubble-header";
    const runner = document.createElement("span");
    runner.className = "wb-session-meta";
    runner.textContent = turn.runner || $("runner-select").value || "";
    meta.append(document.createTextNode("Brain "), runner);
    card.appendChild(meta);
    const activeRunner = $("active-session-runner");
    if (activeRunner) activeRunner.textContent = runner.textContent;
    const segments = (turn.segments && turn.segments.length)
      ? turn.segments
      : WorkbenchSegmenter.segmentBrainOutput(turn.raw_text || "");
    segments.forEach(function (segment) { card.appendChild(renderSegment(turn, segment)); });
    return card;
  }

  function scrollTranscript() {
    const scroller = $("transcript-scroll");
    if (scroller) scroller.scrollTop = scroller.scrollHeight;
  }

  function setActiveTitle(title) {
    $("active-session-title").textContent = title || "No session selected";
    show($("rename-active-session"), Boolean(state.sessionId));
    state.sessions.forEach(function (session) {
      if (session.id === state.sessionId) session.title = title;
    });
    const list = $("session-list");
    if (!list) return;
    const rows = list.querySelectorAll(".wb-session-select");
    rows.forEach(function (button) {
      if (button.getAttribute("aria-current") === "true") {
        const titleNode = button.querySelector(".wb-session-title");
        if (titleNode) titleNode.textContent = title || "Session";
      }
    });
  }

  function renderSegment(turn, segment) {
    if (segment.type === "markdown") {
      const raw = segment.raw || "";
      const body = document.createElement("div");
      body.className = "wb-markdown-body";
      body.dataset.turnId = turn.id;
      body.dataset.blockIndex = String(segment.index);
      if (raw.length > MARKDOWN_COLLAPSE_CHARS) {
        const preview = document.createElement("div");
        preview.className = "wb-collapsed-preview";
        preview.textContent = raw.slice(0, 600);
        const expand = document.createElement("button");
        expand.type = "button";
        expand.className = "btn btn-sm btn-outline-secondary wb-expand-markdown";
        expand.textContent = "Expand message (" + raw.length + " chars)";
        expand.addEventListener("click", function () {
          body.innerHTML = WorkbenchMarkdown.renderSafeMarkdown(raw);
          preview.remove();
          expand.remove();
        });
        const wrap = document.createElement("div");
        wrap.append(preview, expand, body);
        return wrap;
      }
      body.innerHTML = WorkbenchMarkdown.renderSafeMarkdown(raw);
      return body;
    }
    const wrap = document.createElement("section");
    const header = document.createElement("header");
    header.className = "wb-block-header";
    const actions = document.createElement("div");
    actions.className = "wb-block-actions";
    const quote = document.createElement("button");
    quote.type = "button";
    quote.textContent = "Quote Block";
    quote.addEventListener("click", function () {
      queueComment(turn.id, targetFor(segment.type), segment.index, segment.raw || "");
    });
    if (segment.type === "openui") {
      wrap.className = "wb-block-openui";
      const view = document.createElement("div");
      view.className = "wb-lazy-placeholder";
      view.textContent = "OpenUI stays hidden until you expand it.";
      const source = document.createElement("pre");
      source.className = "wb-hidden";
      source.textContent = segment.raw || "";
      const toggle = document.createElement("button");
      toggle.type = "button";
      toggle.className = "btn btn-sm btn-outline-secondary";
      toggle.textContent = "Expand OpenUI";
      toggle.addEventListener("click", function () {
        if (toggle.dataset.rendered === "true") {
          view.classList.toggle("wb-hidden");
          return;
        }
        try {
          const html = window.OpenUIPreview.renderOpenUIHtml(segment.raw || "");
          view.innerHTML = WorkbenchMarkdown.sanitizeHtmlAllowlist(html);
        } catch (err) {
          view.textContent = "OpenUI parse error";
        }
        view.classList.remove("wb-lazy-placeholder");
        toggle.dataset.rendered = "true";
        toggle.textContent = "Hide OpenUI";
      });
      const sourceToggle = document.createElement("button");
      sourceToggle.type = "button";
      sourceToggle.textContent = "View Source";
      sourceToggle.addEventListener("click", function () { source.classList.toggle("wb-hidden"); });
      actions.append(toggle, sourceToggle, quote);
      header.append(document.createTextNode("OpenUI"), actions);
      wrap.append(header, view, source);
      return wrap;
    }
    if (segment.type === "mermaid") {
      wrap.className = "wb-block-mermaid";
      const pre = document.createElement("pre");
      pre.className = "wb-hidden";
      const placeholder = document.createElement("p");
      placeholder.className = "wb-lazy-placeholder";
      placeholder.textContent = "Mermaid stays hidden until you expand it.";
      const expand = document.createElement("button");
      expand.type = "button";
      expand.className = "btn btn-sm btn-outline-secondary";
      expand.textContent = "Expand Mermaid";
      expand.addEventListener("click", function () {
        if (expand.dataset.rendered === "true") {
          pre.classList.toggle("wb-hidden");
          return;
        }
        pre.textContent = segment.raw || "";
        pre.classList.remove("wb-hidden");
        placeholder.remove();
        expand.dataset.rendered = "true";
        expand.textContent = "Hide Mermaid";
      });
      const copy = document.createElement("button");
      copy.type = "button";
      copy.textContent = "Copy Diagram";
      copy.addEventListener("click", function () { copyText(segment.raw || "", "Copied diagram"); });
      actions.append(expand, quote, copy);
      header.append(document.createTextNode("Mermaid"), actions);
      wrap.append(header, placeholder, pre);
      return wrap;
    }
    wrap.className = "wb-block-xml";
    const pre = document.createElement("pre");
    const code = document.createElement("code");
    code.textContent = segment.raw || "";
    pre.appendChild(code);
    const copy = document.createElement("button");
    copy.type = "button";
    copy.textContent = "Copy XML";
    copy.addEventListener("click", function () { copyText(segment.raw || "", "Copied XML"); });
    actions.append(quote, copy);
    header.append(document.createTextNode("Hands XML"), actions);
    wrap.append(header, pre);
    return wrap;
  }

  function commentLabel(comment) {
    const index = Number(comment.block_index || 0);
    if (comment.target_type === "text_quote") return "Text Quote";
    if (comment.target_type === "openui_block") return "OpenUI #" + index;
    if (comment.target_type === "mermaid_block") return "Mermaid #" + index;
    return "Hands XML #" + index;
  }

  function targetFor(type) {
    if (type === "openui") return "openui_block";
    if (type === "mermaid") return "mermaid_block";
    return "xml_block";
  }

  async function copyText(value, toast) {
    try {
      await navigator.clipboard.writeText(value);
      setStatus(toast);
    } catch (err) {
      $("copy-fallback-text").value = value;
      $("copy-fallback-dialog").showModal();
      setStatus("Clipboard blocked");
    }
  }

  async function openSession(sessionId) {
    state.sessionId = sessionId;
    const response = await api("/api/sessions/" + sessionId);
    if (!response.ok) return;
    const data = await response.json();
    state.comments = data.comments || [];
    const session = data.session || {};
    if (session.runner) $("runner-select").value = session.runner;
    setActiveTitle(session.title || "New session");
    const modelBits = [session.model, session.variant].filter(Boolean).join(" · ");
    $("active-session-model").textContent = modelBits;
    if (data.history_note && !(data.turns || []).length) {
      $("empty-state").querySelector("p").textContent = data.history_note;
    }
    const usage = data.cli_usage || {};
    if (usage.input || usage.output || usage.total) {
      setStatus(
        "Context used input " + (usage.input || 0) +
        ", output " + (usage.output || 0) +
        ". Window size was not reported."
      );
    }
    state.turns = data.turns || [];
    state.visibleTurns = TURN_PAGE_SIZE;
    renderTurns(true);
    fillModelSelects();
    renderComments();
    loadSessions();
    const saved = sessionStorage.getItem(state.draftKey);
    if (saved && !state.livePre) $("composer-input").value = saved;
    if (state.resumedFor && state.resumedFor !== sessionId) state.resumedFor = "";
    resumeSocket();
  }

  function renderComments() {
    const pending = state.comments.filter(function (item) { return item.status === "pending"; });
    $("pending-count").textContent = String(pending.length);
    show($("queue-empty"), pending.length === 0);
    const list = $("comment-list");
    list.replaceChildren();
    pending.forEach(function (comment) {
      const row = document.createElement("article");
      row.className = "wb-comment-card";
      const chip = document.createElement("p");
      chip.className = "wb-session-meta";
      chip.textContent = commentLabel(comment);
      const quote = document.createElement("p");
      quote.className = "wb-comment-quote";
      quote.textContent = comment.quote_text || "";
      row.append(chip, quote);
      const text = document.createElement("textarea");
      text.value = comment.comment_text;
      const save = document.createElement("button");
      save.type = "button";
      save.textContent = "Save";
      save.addEventListener("click", function () { patchComment(comment.id, text.value); });
      const remove = document.createElement("button");
      remove.type = "button";
      remove.textContent = "Delete";
      remove.addEventListener("click", function () { deleteComment(comment.id); });
      row.append(text, save, remove);
      list.appendChild(row);
    });
  }

  async function queueComment(turnId, target, blockIndex, excerpt) {
    const note = window.prompt("Review comment");
    if (!note) return;
    const response = await api("/api/sessions/" + state.sessionId + "/comments", {
      method: "POST",
      csrf: true,
      body: {
        turn_id: turnId,
        target_type: target,
        block_index: blockIndex,
        quote_text: excerpt,
        comment_text: note,
      },
    });
    if (!response.ok) return;
    const data = await response.json();
    state.comments.push(data.comment);
    renderComments();
  }

  async function patchComment(id, text) {
    await api("/api/sessions/" + state.sessionId + "/comments/" + id, {
      method: "PATCH",
      csrf: true,
      body: { comment_text: text },
    });
    await openSession(state.sessionId);
  }

  async function deleteComment(id) {
    await api("/api/sessions/" + state.sessionId + "/comments/" + id, {
      method: "DELETE",
      csrf: true,
    });
    await openSession(state.sessionId);
  }

  async function sendPrompt(prompt, commentIds) {
    if (!state.sessionId || state.abort) {
      wbLog("error", "send skipped", "session=" + (state.sessionId || "none"));
      $("error-banner").textContent = state.sessionId ? "A turn is already running." : "Start a session before sending.";
      show($("error-banner"), true);
      return;
    }
    wbLog("info", "send", "session=" + state.sessionId + " chars=" + String((prompt || "").length));
    show($("error-banner"), false);
    show($("stop-button"), true);
    setStatus("Streaming");
    state.abort = new AbortController();
    let hadError = false;
    let started = false;
    try {
      const response = await fetch("/api/sessions/" + state.sessionId + "/turns", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": state.csrf },
        body: JSON.stringify({ prompt: prompt, runner: $("runner-select").value, comment_ids: commentIds || [] }),
        signal: state.abort.signal,
      });
      if (response.status === 401) {
        sessionStorage.setItem(state.draftKey, $("composer-input").value || "");
        show($("workspace-view"), false);
        show($("login-view"), true);
        hadError = true;
        return;
      }
      if (!response.ok) {
        wbLog("error", "turn http", "status=" + response.status);
        hadError = true;
        state.lastFailedIds = commentIds || [];
        show($("error-banner"), true);
        $("error-banner").textContent = "Turn failed (" + response.status + ")";
        show($("error-actions"), true);
        return;
      }
      started = true;
      ensureLiveCard();
      show($("empty-state"), false);
      resumeSocket();
      if (response.body && response.body.cancel) response.body.cancel();
      setStatus("Streaming");
    } catch (err) {
      if (err && err.name === "AbortError") {
        setStatus("Stopped");
      } else if (started) {
        setStatus("Reconnecting");
        wbLog("error", "turn dropped", err && err.message ? err.message : "network");
      } else {
        hadError = true;
        state.lastFailedIds = commentIds || [];
        show($("error-banner"), true);
        $("error-banner").textContent = "Turn failed: " + (err && err.message ? err.message : "network");
        show($("error-actions"), true);
        wbLog("error", "turn exception", err && err.message ? err.message : "network");
      }
    } finally {
      state.abort = null;
      if (!started) show($("stop-button"), false);
    }
    if (hadError || started) return;
  }

  function bind() {
    $("copy-debug-log").addEventListener("click", async function () {
      const text = $("debug-log").textContent || "";
      try {
        await navigator.clipboard.writeText(text);
        wbLog("info", "logs copied", String(text.length));
      } catch (err) {
        $("copy-fallback-text").value = text;
        $("copy-fallback-dialog").showModal();
      }
    });
    $("refresh-debug-log").addEventListener("click", async function () {
      const response = await api("/api/debug/log");
      if (!response.ok) {
        wbLog("error", "server log failed", "status=" + response.status);
        return;
      }
      const data = await response.json();
      wbLog("info", "server log", (data.path || "stderr") + "\n" + (data.text || "(empty)"));
    });
    $("login-form").addEventListener("submit", login);
    $("logout-button").addEventListener("click", async function () {
      await api("/api/auth/logout", { method: "POST", csrf: true });
      show($("workspace-view"), false);
      show($("login-view"), true);
    });
    $("new-session").addEventListener("click", createSession);
    $("toggle-drawer").addEventListener("click", function () {
      $("workspace-view").classList.toggle("wb-drawer-collapsed");
    });
    $("rename-active-session").addEventListener("click", function () {
      openRename(state.sessionId, $("active-session-title").textContent || "");
    });
    $("rename-session-form").addEventListener("submit", function (event) {
      event.preventDefault();
      renameSession(state.renameTargetId, $("rename-session-input").value);
    });
    $("rename-session-cancel").addEventListener("click", function () {
      $("rename-session-dialog").close();
    });
    $("open-agy-import").addEventListener("click", function () { openAgyImport(); });
    $("agy-import-close").addEventListener("click", function () { $("agy-import-dialog").close(); });
    $("agy-import-refresh").addEventListener("click", function () { loadAgyConversations(); });
    $("agy-search").addEventListener("input", function () { renderAgyRows(); });
    $("composer-form").addEventListener("submit", function (event) {
      event.preventDefault();
      sendPrompt($("composer-input").value, []);
    });
    $("composer-input").addEventListener("keydown", function (event) {
      if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
        event.preventDefault();
        $("composer-form").requestSubmit();
      }
    });
    $("stop-button").addEventListener("click", function () {
      if (state.abort) state.abort.abort();
      if (state.sessionId) {
        api("/api/sessions/" + state.sessionId + "/cancel", { method: "POST", csrf: true });
        if (state.ws && state.ws.readyState === 1) {
          state.ws.send(JSON.stringify({
            type: "cancel",
            session_id: state.sessionId,
            csrf: state.csrf,
          }));
        }
      }
      setStatus("Stopped");
    });
    $("import-runner").addEventListener("change", function () { loadAgyConversations(); });
    $("runner-select").addEventListener("change", function () { fillModelSelects(); });
    $("apply-model").addEventListener("click", function () { applyModel(false); });
    $("apply-model-all").addEventListener("click", function () { applyModel(true); });
    $("send-review").addEventListener("click", function () {
      const pending = state.comments.filter(function (item) { return item.status === "pending"; });
      if (!pending.length) {
        setStatus("No pending comments");
        return;
      }
      const prompt = WorkbenchReviewQueue.formatReviewBatch(pending, $("intro-note").value);
      sendPrompt(prompt, pending.map(function (item) { return item.id; }));
    });
    $("retry-button").addEventListener("click", function () {
      sendPrompt($("composer-input").value, state.lastFailedIds);
    });
    $("switch-runner").addEventListener("click", function () {
      const select = $("runner-select");
      const names = state.runners.length ? state.runners : ["oc-brain", "grok-brain", "agy-brain"];
      const index = names.indexOf(select.value);
      select.value = names[(index + 1) % names.length];
      fillModelSelects();
      setStatus("Runner " + select.value);
    });
    $("restore-comments").addEventListener("click", async function () {
      await api("/api/sessions/" + state.sessionId + "/comments/restore", {
        method: "POST",
        csrf: true,
        body: { comment_ids: state.lastFailedIds },
      });
      await openSession(state.sessionId);
    });
    $("copy-fallback-close").addEventListener("click", function () {
      $("copy-fallback-dialog").close();
    });
    document.addEventListener("mouseup", showSelection);
    document.addEventListener("keyup", function (event) {
      if ((event.ctrlKey || event.metaKey) && event.shiftKey && event.key.toLowerCase() === "m") {
        quotePendingSelection();
      } else {
        showSelection();
      }
    });
    $("add-selection-comment").addEventListener("mousedown", function (event) {
      event.preventDefault();
    });
    $("add-selection-comment").addEventListener("click", function () {
      quotePendingSelection();
    });
  }

  function selectionTarget() {
    if (state.pendingSelection && String(state.pendingSelection.excerpt || "").trim()) {
      return state.pendingSelection;
    }
    const selection = window.getSelection();
    if (!selection || !selection.anchorNode || !selection.anchorNode.parentElement) return null;
    const body = selection.anchorNode.parentElement.closest(".wb-markdown-body");
    if (!body) return null;
    return {
      turnId: body.dataset.turnId,
      blockIndex: Number(body.dataset.blockIndex || 0),
      excerpt: selection.toString(),
    };
  }

  function quotePendingSelection() {
    const target = selectionTarget();
    if (!target || !String(target.excerpt || "").trim()) return;
    queueComment(target.turnId, "text_quote", target.blockIndex, target.excerpt);
    show($("selection-popover"), false);
  }

  function showSelection() {
    const pop = $("selection-popover");
    const selection = window.getSelection();
    if (!selection || selection.isCollapsed || !selection.anchorNode) {
      show(pop, false);
      return;
    }
    const parent = selection.anchorNode.parentElement;
    const body = parent && parent.closest(".wb-markdown-body");
    if (!body) {
      show(pop, false);
      return;
    }
    state.pendingSelection = {
      turnId: body.dataset.turnId,
      blockIndex: Number(body.dataset.blockIndex || 0),
      excerpt: selection.toString(),
    };
    show(pop, true);
  }

  function openRename(sessionId, title) {
    if (!sessionId) return;
    state.renameTargetId = sessionId;
    $("rename-session-input").value = title === "No session selected" ? "" : title;
    $("rename-session-dialog").showModal();
  }

  async function renameSession(sessionId, title) {
    const response = await api("/api/sessions/" + sessionId, {
      method: "PATCH",
      csrf: true,
      body: { title: title },
    });
    if (!response.ok) {
      setStatus("Rename failed");
      return;
    }
    const data = await response.json();
    $("rename-session-dialog").close();
    if (sessionId === state.sessionId) setActiveTitle(data.session.title);
    await loadSessions();
  }

  async function openAgyImport() {
    $("agy-import-error").textContent = "";
    $("agy-import-dialog").showModal();
    $("agy-search").focus();
    await loadAgyConversations();
  }

  async function loadAgyConversations() {
    $("agy-import-status").textContent = "Loading saved chats";
    const runner = $("import-runner").value || "agy-brain";
    const response = await api("/api/runners/conversations?runner=" + encodeURIComponent(runner));
    if (!response.ok) {
      $("agy-import-error").textContent = "Saved agy chats are unavailable.";
      $("agy-import-status").textContent = "";
      return;
    }
    const data = await response.json();
    state.agyRows = data.conversations || [];
    $("agy-import-status").textContent = state.agyRows.length + " saved chats";
    renderAgyRows();
  }

  function renderAgyRows() {
    const query = ($("agy-search").value || "").trim().toLowerCase();
    const list = $("agy-conversation-list");
    list.replaceChildren();
    const visible = state.agyRows.filter(function (row) {
      const title = String(row.title || "").toLowerCase();
      const id = String(row.conversation_id || "").toLowerCase();
      return !query || title.indexOf(query) >= 0 || id.indexOf(query) >= 0;
    });
    $("agy-count").textContent = "Showing " + visible.length + " of " + state.agyRows.length + " saved conversations";
    visible.forEach(function (row) {
      const item = document.createElement("article");
      item.className = "wb-agy-row";
      const name = document.createElement("p");
      name.textContent = row.title || row.conversation_id;
      const chip = document.createElement("span");
      chip.className = row.active ? "chip chip-warning" : "chip chip-success";
      chip.textContent = row.active ? "Active — in use" : "Idle";
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = "Continue";
      button.disabled = Boolean(row.active);
      button.addEventListener("click", function () { importAgy(row); });
      item.append(name, chip, button);
      list.appendChild(item);
    });
  }

  async function importAgy(row) {
    const runner = $("import-runner").value || "agy-brain";
    const response = await api("/api/sessions/import-cli", {
      method: "POST",
      csrf: true,
      body: {
        project_id: state.projectId,
        runner: runner,
        conversation_id: row.conversation_id,
        title: row.title || "",
      },
    });
    if (!response.ok) {
      const busy = response.status === 409 ? "That chat is active. Pick an idle one." : "";
      const down = response.status === 503 ? "Saved agy chats are unavailable." : "";
      $("agy-import-error").textContent = busy || down || ("Could not continue that chat (" + response.status + ").");
      return;
    }
    const data = await response.json();
    $("agy-import-dialog").close();
    $("runner-select").value = $("import-runner").value || "agy-brain";
    await openSession(data.session.id);
    await loadSessions();
  }

  document.addEventListener("DOMContentLoaded", async function () {
    bind();
    const me = await api("/api/auth/me");
    if (me.ok) {
      const data = await me.json();
      state.csrf = data.csrf_token;
      applyRunners(data.runners || []);
      show($("login-view"), false);
      show($("workspace-view"), true);
      show($("logout-button"), true);
      await loadProjects();
      connectSocket();
      loadAccount();
    }
  });

  function ensureLiveCard() {
    if (state.livePre && state.livePre.isConnected) return state.livePre;
    const liveCard = document.createElement("article");
    liveCard.className = "wb-bubble-assistant";
    const liveMeta = document.createElement("p");
    liveMeta.className = "wb-bubble-header";
    liveMeta.textContent = "Brain";
    const live = document.createElement("pre");
    live.className = "wb-user-text";
    liveCard.append(liveMeta, live);
    $("turns-container").appendChild(liveCard);
    state.livePre = live;
    return live;
  }

  function connectSocket() {
    if (state.ws && (state.ws.readyState === 0 || state.ws.readyState === 1)) return;
    const proto = location.protocol === "https:" ? "wss:" : "ws:";
    let socket;
    try {
      socket = new WebSocket(proto + "//" + location.host + "/api/ws");
    } catch (err) {
      wbLog("error", "socket failed", err && err.message ? err.message : "open");
      return;
    }
    state.ws = socket;
    state.resumedFor = "";
    socket.addEventListener("open", function () {
      state.wsBackoff = 1000;
      setStatus("Connected");
      resumeSocket();
    });
    socket.addEventListener("message", function (event) {
      let msg = null;
      try { msg = JSON.parse(event.data); } catch (err) { return; }
      handleSocket(msg);
    });
    socket.addEventListener("close", function () {
      state.ws = null;
      state.resumedFor = "";
      if (!state.csrf) return;
      setStatus("Reconnecting");
      window.setTimeout(connectSocket, state.wsBackoff);
      state.wsBackoff = Math.min(state.wsBackoff * 2, 15000);
    });
  }

  function resumeSocket() {
    if (!state.sessionId || !state.ws || state.ws.readyState !== 1) return;
    if (state.resumedFor === state.sessionId) return;
    state.resumedFor = state.sessionId;
    state.ws.send(JSON.stringify({ type: "resume", session_id: state.sessionId }));
  }

  function handleSocket(msg) {
    if (!msg || msg.type === "ping" || msg.type === "pong" || msg.type === "cancel_ack") return;
    if (msg.session_id && state.sessionId && msg.session_id !== state.sessionId) return;
    if (msg.type === "snapshot") {
      if (msg.status === "streaming") {
        ensureLiveCard().textContent = msg.text || "";
        show($("stop-button"), true);
        show($("empty-state"), false);
        setStatus("Reconnected");
      } else if (msg.status === "done" || msg.status === "error" || msg.status === "cancelled") {
        state.livePre = null;
        show($("stop-button"), false);
        setStatus(msg.status === "cancelled" ? "Stopped" : "Idle");
        openSession(state.sessionId);
      }
      return;
    }
    if (msg.type === "chunk") {
      ensureLiveCard().textContent += msg.text || "";
      show($("empty-state"), false);
      scrollTranscript();
      return;
    }
    if (msg.type === "meta" && msg.title) setActiveTitle(msg.title);
    if (msg.type === "done" || msg.type === "cancelled") {
      state.livePre = null;
      show($("stop-button"), false);
      setStatus(msg.type === "cancelled" ? "Stopped" : "Idle");
      if (msg.type === "done") {
        $("composer-input").value = "";
        sessionStorage.removeItem(state.draftKey);
      }
      openSession(state.sessionId);
      return;
    }
    if (msg.type === "error") {
      state.livePre = null;
      show($("error-banner"), true);
      $("error-banner").textContent = msg.message || "Turn failed";
      show($("error-actions"), true);
      show($("stop-button"), false);
      wbLog("error", "turn stream", msg.message || "socket");
      openSession(state.sessionId);
    }
  }

  async function loadAccount() {
    const response = await api("/api/account");
    if (!response.ok) {
      $("account-status").textContent = "Quota is unavailable.";
      return;
    }
    state.account = await response.json();
    $("context-note").textContent = state.account.context_note || "";
    const quota = $("quota-list");
    quota.replaceChildren();
    (state.account.quota || []).forEach(function (row) {
      const block = document.createElement("div");
      block.className = "wb-quota";
      const label = document.createElement("p");
      label.className = "wb-session-meta";
      label.textContent = row.group + " " + row.name + (row.reset_time ? " resets " + row.reset_time : "");
      const bar = document.createElement("progress");
      bar.max = 100;
      bar.value = row.remaining_percent || 0;
      block.append(label, bar);
      quota.appendChild(block);
    });
    if (state.account.quota_note) {
      $("account-status").textContent = state.account.quota_note;
    } else {
      $("account-status").textContent = "Remaining quota";
    }
    fillModelSelects();
  }

  function fillModelSelects() {
    if (!state.account) return;
    const runner = $("runner-select").value;
    const spec = (state.account.runners || {})[runner] || { models: [], variants: [] };
    fillSelect($("model-select"), spec.models || [], $("active-session-model").textContent.split(" · ")[0] || "");
    fillSelect($("variant-select"), spec.variants || [""], "");
  }

  function fillSelect(select, values, current) {
    const chosen = current || select.value;
    select.replaceChildren();
    const blank = document.createElement("option");
    blank.value = "";
    blank.textContent = "CLI default";
    select.appendChild(blank);
    values.forEach(function (value) {
      if (!value) return;
      const option = document.createElement("option");
      option.value = value;
      option.textContent = value;
      select.appendChild(option);
    });
    if (chosen && Array.prototype.some.call(select.options, function (option) { return option.value === chosen; })) {
      select.value = chosen;
    }
  }

  async function applyModel(applyAll) {
    const response = await api("/api/account/model", {
      method: "POST",
      csrf: true,
      body: {
        runner: $("runner-select").value,
        session_id: state.sessionId,
        model: $("model-select").value,
        variant: $("variant-select").value,
        apply_all: applyAll,
      },
    });
    if (!response.ok) {
      setStatus("Could not save the model");
      return;
    }
    setStatus(applyAll ? "Model saved for every chat on this runner" : "Model saved for this chat");
    if (state.sessionId) await openSession(state.sessionId);
  }
})();
