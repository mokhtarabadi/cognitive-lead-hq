/* Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
   Strict-CSP controller. Every listener is bound from this file. */
(function () {
  "use strict";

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
  };

  const $ = function (id) { return document.getElementById(id); };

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
      $("login-error").textContent = response.status === 429 ? "Too many attempts. Wait and retry." : "Login failed.";
      return;
    }
    const data = await response.json();
    state.csrf = data.csrf_token;
    state.username = data.username;
    show($("login-view"), false);
    show($("workspace-view"), true);
    show($("logout-button"), true);
    await loadProjects();
  }

  async function loadProjects() {
    const response = await api("/api/projects");
    if (!response.ok) return;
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
    if (!state.projectId && data.projects && data.projects[0]) {
      state.projectId = data.projects[0].project_id;
      loadSessions();
    }
  }

  async function loadSessions() {
    if (!state.projectId) return;
    const response = await api("/api/sessions?project_id=" + encodeURIComponent(state.projectId));
    if (!response.ok) return;
    const data = await response.json();
    const list = $("session-list");
    list.replaceChildren();
    const sessions = data.sessions || [];
    show($("empty-state"), sessions.length === 0);
    sessions.forEach(function (session) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = session.title || "Session";
      button.addEventListener("click", function () { openSession(session.id); });
      list.appendChild(button);
    });
  }

  async function createSession() {
    const response = await api("/api/sessions", {
      method: "POST",
      csrf: true,
      body: { project_id: state.projectId, runner: $("runner-select").value, title: "New session" },
    });
    if (!response.ok) return;
    const data = await response.json();
    await openSession(data.session.id);
    loadSessions();
  }

  function renderTurns(turns) {
    const root = $("turns-container");
    root.replaceChildren();
    show($("empty-state"), !turns.length);
    turns.forEach(function (turn) {
      const card = document.createElement("article");
      card.className = "wb-card";
      if (turn.role === "user") {
        const pre = document.createElement("pre");
        pre.textContent = turn.raw_text || "";
        card.appendChild(pre);
      } else {
        const segments = (turn.segments && turn.segments.length)
          ? turn.segments
          : WorkbenchSegmenter.segmentBrainOutput(turn.raw_text || "");
        segments.forEach(function (segment) { card.appendChild(renderSegment(turn, segment)); });
      }
      root.appendChild(card);
    });
  }

  function renderSegment(turn, segment) {
    if (segment.type === "markdown") {
      const body = document.createElement("div");
      body.className = "wb-markdown-body";
      body.dataset.turnId = turn.id;
      body.dataset.blockIndex = String(segment.index);
      body.innerHTML = WorkbenchMarkdown.renderSafeMarkdown(segment.raw || "");
      return body;
    }
    const wrap = document.createElement("section");
    const header = document.createElement("header");
    const quote = document.createElement("button");
    quote.type = "button";
    quote.textContent = "Quote Block";
    quote.addEventListener("click", function () {
      queueComment(turn.id, targetFor(segment.type), segment.index, segment.raw || "");
    });
    if (segment.type === "openui") {
      wrap.className = "wb-block-openui";
      header.textContent = "OpenUI";
      const view = document.createElement("div");
      try {
        const html = window.OpenUIPreview.renderOpenUIHtml(segment.raw || "");
        view.innerHTML = WorkbenchMarkdown.sanitizeHtmlAllowlist(html);
      } catch (err) {
        view.textContent = "OpenUI parse error";
      }
      const source = document.createElement("pre");
      source.className = "wb-hidden";
      source.textContent = segment.raw || "";
      const toggle = document.createElement("button");
      toggle.type = "button";
      toggle.textContent = "View Source";
      toggle.addEventListener("click", function () { source.classList.toggle("wb-hidden"); });
      wrap.append(header, view, toggle, quote, source);
      return wrap;
    }
    if (segment.type === "mermaid") {
      wrap.className = "wb-block-mermaid";
      header.textContent = "Mermaid";
      const pre = document.createElement("pre");
      pre.textContent = segment.raw || "";
      const copy = document.createElement("button");
      copy.type = "button";
      copy.textContent = "Copy Diagram";
      copy.addEventListener("click", function () { copyText(segment.raw || "", "Copied diagram"); });
      wrap.append(header, pre, quote, copy);
      return wrap;
    }
    wrap.className = "wb-block-xml";
    header.textContent = "Hands XML";
    const pre = document.createElement("pre");
    const code = document.createElement("code");
    code.textContent = segment.raw || "";
    pre.appendChild(code);
    const copy = document.createElement("button");
    copy.type = "button";
    copy.textContent = "Copy XML";
    copy.addEventListener("click", function () { copyText(segment.raw || "", "Copied XML"); });
    wrap.append(header, pre, quote, copy);
    return wrap;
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
    renderTurns(data.turns || []);
    renderComments();
    const saved = sessionStorage.getItem(state.draftKey);
    if (saved) $("composer-input").value = saved;
  }

  function renderComments() {
    const pending = state.comments.filter(function (item) { return item.status === "pending"; });
    $("pending-count").textContent = String(pending.length);
    const list = $("comment-list");
    list.replaceChildren();
    pending.forEach(function (comment) {
      const row = document.createElement("article");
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
    if (!state.sessionId || state.abort) return;
    show($("error-banner"), false);
    show($("stop-button"), true);
    setStatus("Streaming");
    state.abort = new AbortController();
    let hadError = false;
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
      if (!response.ok || !response.body) {
        hadError = true;
        state.lastFailedIds = commentIds || [];
        show($("error-banner"), true);
        $("error-banner").textContent = "Turn failed (" + response.status + ")";
        show($("error-actions"), true);
        return;
      }
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      const live = document.createElement("pre");
      $("turns-container").appendChild(live);
      while (true) {
        const chunk = await reader.read();
        if (chunk.done) break;
        buffer += decoder.decode(chunk.value, { stream: true });
        const parts = buffer.split("\n\n");
        buffer = parts.pop();
        parts.forEach(function (part) {
          let event = "message";
          const data = [];
          part.split("\n").forEach(function (line) {
            if (line.startsWith("event:")) event = line.slice(6).trim();
            if (line.startsWith("data:")) data.push(line.slice(5).trim());
          });
          if (event === "chunk") {
            try { live.textContent += JSON.parse(data.join("\n")).text || ""; } catch (err) { live.textContent += data.join("\n"); }
          }
          if (event === "error") {
            hadError = true;
            state.lastFailedIds = commentIds || [];
            show($("error-banner"), true);
            $("error-banner").textContent = data.join("\n");
            show($("error-actions"), true);
          }
        });
      }
    } catch (err) {
      if (err && err.name === "AbortError") {
        setStatus("Stopped");
      } else {
        hadError = true;
        state.lastFailedIds = commentIds || [];
        show($("error-banner"), true);
        $("error-banner").textContent = "Turn failed";
        show($("error-actions"), true);
      }
    } finally {
      show($("stop-button"), false);
      state.abort = null;
    }
    if (hadError) return;
    setStatus("Idle");
    $("composer-input").value = "";
    sessionStorage.removeItem(state.draftKey);
    await openSession(state.sessionId);
  }

  function bind() {
    $("login-form").addEventListener("submit", login);
    $("logout-button").addEventListener("click", async function () {
      await api("/api/auth/logout", { method: "POST", csrf: true });
      show($("workspace-view"), false);
      show($("login-view"), true);
    });
    $("new-session").addEventListener("click", createSession);
    $("composer-form").addEventListener("submit", function (event) {
      event.preventDefault();
      sendPrompt($("composer-input").value, []);
    });
    $("stop-button").addEventListener("click", function () {
      if (state.abort) state.abort.abort();
      setStatus("Stopped");
    });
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
      select.value = select.value === "oc-brain" ? "grok-brain" : "oc-brain";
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

  document.addEventListener("DOMContentLoaded", async function () {
    bind();
    const me = await api("/api/auth/me");
    if (me.ok) {
      const data = await me.json();
      state.csrf = data.csrf_token;
      show($("login-view"), false);
      show($("workspace-view"), true);
      show($("logout-button"), true);
      await loadProjects();
    }
  });
})();
