// Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
/**
 * Web Shell RTL font sync and BiDi reading drawer.
 *
 * ttyd 1.7.7 truncates a comma-separated -t fontFamily value, so this script
 * restores the full JetBrains Mono + Vazirmatn stack after the terminal mounts.
 * The DOM renderer joins Persian and Arabic letterforms. The terminal grid stays
 * LTR so TUI cursor geometry is unchanged. Alt+Shift+R opens a reading drawer
 * that applies dir per paragraph and isolates code, URL, path, and flag tokens.
 *
 * Security invariants:
 * - No closing script tag literal, because this file is inlined into the ttyd index.
 * - No markup assignment. The drawer is built with createElement and textContent.
 * - Never mutate .xterm direction, rows, or cursor geometry.
 * - Selection extraction is capped at 64 KiB. Missing buffers fail soft.
 */
(function (root) {
  "use strict";

  /** Full terminal stack. ttyd may truncate the launcher value at the first comma. */
  var TERMINAL_FONT_FAMILY =
    '"JetBrains Mono", "Vazirmatn", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
  /** First strong RTL scalars: Hebrew, Arabic, and Arabic presentation forms. */
  var RTL_STRONG_RE = /[\u0590-\u05FF\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]/;
  /** First strong LTR scalars: Latin and Greek/Cyrillic letters. */
  var LTR_STRONG_RE = /[A-Za-z\u00C0-\u024F\u0370-\u052F]/;
  /**
   * One linear pass over inline technical tokens.
   * Alternatives are disjoint and use bounded character classes, so the scan stays linear.
   */
  var CODE_TOKEN_RE =
    /`[^`\n]+`|https?:\/\/[^\s<>"']+|(?:~\/|\/)?(?:[A-Za-z0-9._+-]+\/)+[A-Za-z0-9._+-]+(?::\d+(?:-\d+)?)?|--[A-Za-z][A-Za-z0-9-]*(?:=[^\s<>"']+)?|\b[A-Za-z0-9][A-Za-z0-9._-]*\.[A-Za-z][A-Za-z0-9]{0,14}\b/g;
  /** Hard cap for copied or selected terminal text. */
  var SELECTION_CAP = 64 * 1024;
  /** Bound font and stylesheet waits so a missing CDN cannot hang the page. */
  var FONT_WAIT_MS = 3000;

  var drawerOpen = false;
  var toggleListeners = [];
  var installedWin = null;
  var installedDoc = null;
  /** Last text rendered into the reader. Copy uses this snapshot, not a later selection. */
  var lastRenderedText = "";

  /**
   * Strip CSI, OSC, and single-byte ESC sequences from terminal text.
   * @param {string} text Raw terminal text.
   * @returns {string} Text without ANSI escapes.
   */
  function stripAnsi(text) {
    return String(text == null ? "" : text)
      .replace(/\x1b\[[0-9;?]*[ -/]*[@-~]/g, "")
      .replace(/\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)/g, "")
      .replace(/\x1b[@-Z\\-_]/g, "");
  }

  /**
   * Return true when the string contains at least one strong RTL scalar.
   * @param {string} text Candidate text.
   * @returns {boolean}
   */
  function hasRtlText(text) {
    return RTL_STRONG_RE.test(String(text == null ? "" : text));
  }

  /**
   * Choose paragraph direction from the first strong character.
   * Digits, punctuation, and whitespace are skipped. No strong character means LTR.
   * @param {string} text Paragraph text.
   * @returns {"rtl"|"ltr"}
   */
  function detectDir(text) {
    var value = String(text == null ? "" : text);
    for (var i = 0; i < value.length; i++) {
      var ch = value.charAt(i);
      if (RTL_STRONG_RE.test(ch)) {
        return "rtl";
      }
      if (LTR_STRONG_RE.test(ch)) {
        return "ltr";
      }
    }
    return "ltr";
  }

  /**
   * Split one line into prose and isolated technical tokens.
   * @param {string} text Source line.
   * @returns {Array<{type: string, text: string}>}
   */
  function tokenizeBidiInline(text) {
    var value = String(text == null ? "" : text);
    var tokens = [];
    var last = 0;
    CODE_TOKEN_RE.lastIndex = 0;
    var match;
    while ((match = CODE_TOKEN_RE.exec(value))) {
      if (match.index > last) {
        tokens.push({ type: "text", text: value.slice(last, match.index) });
      }
      var raw = match[0];
      // Backtick spans keep their inner text and drop the delimiters.
      if (raw.charAt(0) === "`" && raw.charAt(raw.length - 1) === "`" && raw.length >= 2) {
        raw = raw.slice(1, -1);
      }
      tokens.push({ type: "code", text: raw });
      last = match.index + match[0].length;
      if (match[0].length === 0) {
        CODE_TOKEN_RE.lastIndex += 1;
      }
    }
    if (last < value.length) {
      tokens.push({ type: "text", text: value.slice(last) });
    }
    if (!tokens.length) {
      tokens.push({ type: "text", text: value });
    }
    return tokens;
  }

  /**
   * Read the selection or visible viewport and report a buffer error separately.
   * Whitespace-only selection falls back to the viewport. Trailing blank rows are dropped.
   * @param {object} term xterm handle.
   * @returns {{text: string, error: string|null}}
   */
  function readTerminalSnapshot(term) {
    if (!term) {
      return { text: "", error: "Terminal buffer unavailable" };
    }
    try {
      if (typeof term.getSelection === "function") {
        var selected = term.getSelection();
        // Whitespace-only selection is not useful reader text.
        if (selected && String(selected).replace(/\s+/g, "")) {
          selected = String(selected);
          if (selected.length > SELECTION_CAP) {
            selected = selected.slice(0, SELECTION_CAP);
          }
          return { text: stripAnsi(selected), error: null };
        }
      }
    } catch (_selErr) {
      // A hostile or partial term handle must not break the drawer.
    }
    try {
      var buf = term.buffer && term.buffer.active;
      if (!buf || typeof buf.getLine !== "function") {
        return { text: "", error: "Terminal buffer unavailable" };
      }
      var rowCount = Math.min(Math.max(Number(term.rows) || 0, 0), 200);
      var base = Number(buf.baseY) || 0;
      var lines = [];
      var current = "";
      var sawRow = false;
      for (var y = 0; y < rowCount; y++) {
        var line = buf.getLine(base + y);
        if (!line) {
          continue;
        }
        sawRow = true;
        var piece = "";
        if (typeof line.translateToString === "function") {
          piece = line.translateToString(true);
        }
        piece = stripAnsi(piece);
        // Wrapped continuation rows belong to the previous logical line.
        if (line.isWrapped) {
          current += piece;
        } else {
          if (sawRow && (current || lines.length)) {
            lines.push(current);
          }
          current = piece;
        }
      }
      if (current) {
        lines.push(current);
      }
      // Drop trailing blank viewport rows so the drawer does not render empty paragraphs.
      while (lines.length && !lines[lines.length - 1]) {
        lines.pop();
      }
      var joined = lines.join("\n");
      if (joined.length > SELECTION_CAP) {
        joined = joined.slice(0, SELECTION_CAP);
      }
      return { text: joined, error: null };
    } catch (_bufErr) {
      return { text: "", error: "Terminal buffer unavailable" };
    }
  }

  /**
   * Prefer a non-empty terminal selection, otherwise stitch the visible viewport.
   * Wrapped rows (`isWrapped`) join without a newline. Failures return an empty string.
   * @param {object} term xterm handle.
   * @returns {string}
   */
  function extractTerminalLines(term) {
    return readTerminalSnapshot(term).text;
  }

  /**
   * Apply the full terminal font stack immediately.
   * @param {object} term xterm handle.
   */
  function applyTerminalFontStack(term) {
    if (!term || !term.options) {
      return;
    }
    try {
      term.options.fontFamily = TERMINAL_FONT_FAMILY;
    } catch (_fontErr) {
      // Some xterm builds expose a read-only options object during teardown.
    }
  }

  /**
   * Resolve after a promise, a timeout, or a rejection. Never rejects.
   * @param {Promise} promise Candidate promise.
   * @param {number} ms Timeout.
   * @returns {Promise<void>}
   */
  function settleWithTimeout(promise, ms) {
    return new Promise(function (resolve) {
      var done = false;
      var timer = setTimeout(function () {
        if (!done) {
          done = true;
          resolve();
        }
      }, ms);
      Promise.resolve(promise).then(
        function () {
          if (!done) {
            done = true;
            clearTimeout(timer);
            resolve();
          }
        },
        function () {
          if (!done) {
            done = true;
            clearTimeout(timer);
            resolve();
          }
        }
      );
    });
  }

  /**
   * Wait for the Google Fonts stylesheet when it is still loading.
   * @param {Document} doc Page document.
   * @returns {Promise<void>}
   */
  function waitForFontsStylesheet(doc) {
    return new Promise(function (resolve) {
      if (!doc || typeof doc.getElementById !== "function") {
        resolve();
        return;
      }
      var link = doc.getElementById("web-shell-fonts");
      if (!link) {
        resolve();
        return;
      }
      var sheetReady = false;
      try {
        sheetReady = !!(link.sheet || link.relList);
      } catch (_sheetErr) {
        sheetReady = false;
      }
      if (sheetReady && link.sheet) {
        resolve();
        return;
      }
      var finished = false;
      var timer = setTimeout(function () {
        if (!finished) {
          finished = true;
          resolve();
        }
      }, FONT_WAIT_MS);
      function finish() {
        if (finished) {
          return;
        }
        finished = true;
        clearTimeout(timer);
        resolve();
      }
      if (typeof link.addEventListener === "function") {
        link.addEventListener("load", finish);
        link.addEventListener("error", finish);
      } else {
        finish();
      }
    });
  }

  /**
   * Re-apply the font stack, explicitly load JetBrains Mono and Vazirmatn, then
   * clear the glyph atlas and refit. CDN failures restore the stack and still refresh.
   * @param {Window} win Window handle.
   * @param {Document} doc Document handle.
   * @param {object} term xterm handle.
   * @returns {Promise<void>}
   */
  function refreshTerminalFonts(win, doc, term) {
    applyTerminalFontStack(term);
    // Load faces only after the Google Fonts stylesheet exists, or after its timeout.
    return waitForFontsStylesheet(doc).then(function () {
      var fonts = doc && doc.fonts;
      var fontWaits = [];
      function queueFontLoad(spec, sample) {
        if (!fonts || typeof fonts.load !== "function") {
          return;
        }
        try {
          fontWaits.push(settleWithTimeout(fonts.load(spec, sample), FONT_WAIT_MS));
        } catch (_loadErr) {
          // A synchronous fonts.load throw must not reject the refresh.
          fontWaits.push(Promise.resolve());
        }
      }
      queueFontLoad('400 16px "JetBrains Mono"', "0123");
      queueFontLoad('400 16px "Vazirmatn"', "سلام مرحبا");
      if (fonts && fonts.ready) {
        fontWaits.push(settleWithTimeout(fonts.ready, FONT_WAIT_MS));
      }
      return Promise.all(fontWaits);
    }).then(
      function () {
        applyTerminalFontStack(term);
        try {
          if (term && typeof term.clearTextureAtlas === "function") {
            term.clearTextureAtlas();
          }
        } catch (_atlasErr) {}
        try {
          if (term && typeof term.refresh === "function") {
            var last = Math.max(0, (Number(term.rows) || 1) - 1);
            term.refresh(0, last);
          }
        } catch (_refreshErr) {}
        try {
          if (term && typeof term.fit === "function") {
            term.fit();
          }
        } catch (_fitErr) {}
      },
      function () {
        applyTerminalFontStack(term);
        try {
          if (term && typeof term.refresh === "function") {
            term.refresh(0, Math.max(0, (Number(term.rows) || 1) - 1));
          }
        } catch (_refreshErr2) {}
        try {
          if (term && typeof term.fit === "function") {
            term.fit();
          }
        } catch (_fitErr2) {}
      }
    );
  }

  /**
   * Build one icon button for the reader chrome.
   * @param {Document} doc Document.
   * @param {string} id Element id.
   * @param {string} icon Bootstrap icon class.
   * @param {string} label Accessible name.
   * @returns {HTMLButtonElement}
   */
  function makeIconButton(doc, id, icon, label) {
    var btn = doc.createElement("button");
    btn.id = id;
    btn.type = "button";
    btn.className = "clws-icon-btn";
    btn.setAttribute("aria-label", label);
    btn.setAttribute("title", label);
    var glyph = doc.createElement("i");
    glyph.className = "bi " + icon;
    glyph.setAttribute("aria-hidden", "true");
    var sr = doc.createElement("span");
    sr.className = "clws-sr-only";
    sr.textContent = label;
    btn.appendChild(glyph);
    btn.appendChild(sr);
    return btn;
  }

  /**
   * Remove every child node without markup assignment.
   * @param {Node} node Parent node.
   */
  function clearNode(node) {
    if (!node) {
      return;
    }
    while (node.children && node.children.length) {
      node.removeChild(node.children[0]);
    }
    node.textContent = "";
  }

  /**
   * Write a polite status line. Error text uses the danger token via a class.
   * @param {Document} doc Document.
   * @param {string} message Status text.
   * @param {boolean} isError Whether this is a failure.
   */
  function setReaderStatus(doc, message, isError) {
    var status = doc && doc.getElementById ? doc.getElementById("clws-rtl-reader-status") : null;
    if (!status) {
      return;
    }
    status.textContent = message || "";
    status.className = isError ? "clws-rtl-reader-error" : "";
  }

  /**
   * Ensure the reader stylesheet exists once.
   * @param {Document} doc Document.
   */
  function ensureReaderStyle(doc) {
    if (!doc || doc.getElementById("clws-rtl-reader-style")) {
      return;
    }
    var style = doc.createElement("style");
    style.id = "clws-rtl-reader-style";
    style.textContent =
      "#clws-rtl-reader{position:fixed;inset-block:0;inset-inline-end:0;z-index:2147483646;width:min(420px,100vw);box-sizing:border-box;display:flex;flex-direction:column;gap:8px;padding-block:12px;padding-inline:12px;background:var(--gd-surface,#141A23);color:var(--gd-text,#E6EBF2);border-inline-start:1px solid var(--gd-border,#263141);font:14px/1.55 var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif)}" +
      "#clws-rtl-reader[hidden]{display:none}" +
      "#clws-rtl-reader .clws-rtl-reader-head{display:flex;align-items:center;justify-content:space-between;gap:8px}" +
      "#clws-rtl-reader .clws-icon-btn{display:inline-flex;align-items:center;justify-content:center;min-width:32px;min-height:32px;padding:4px 6px;border-radius:6px;border:1px solid var(--gd-border,#263141);background:var(--gd-raised,#1B2430);color:var(--gd-text,#E6EBF2);cursor:pointer}" +
      "#clws-rtl-reader .clws-icon-btn:focus-visible{outline:2px solid var(--gd-accent,#5EEAD4);outline-offset:2px}" +
      "#clws-rtl-reader-body{overflow:auto;flex:1;min-height:0}" +
      "#clws-rtl-reader-body p{margin-block:6px;margin-inline:0}" +
      "#clws-rtl-reader .clws-rtl-empty{font-style:italic;color:var(--gd-muted,#8C99AB)}" +
      "#clws-rtl-reader-status{min-height:18px;color:var(--gd-muted,#8C99AB);font-size:13px}" +
      "#clws-rtl-reader-status.clws-rtl-reader-error{color:var(--gd-danger,#F87171)}" +
      ".clws-rtl-code{font-family:var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,monospace);unicode-bidi:isolate;direction:ltr}" +
      ".clws-sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}" +
      "@media (pointer:coarse){#clws-rtl-reader .clws-icon-btn{min-width:44px;min-height:44px}}";
    if (doc.head && typeof doc.head.appendChild === "function") {
      doc.head.appendChild(style);
    } else if (doc.body) {
      doc.body.appendChild(style);
    }
  }

  /**
   * Create the hidden reader drawer.
   * @param {Document} doc Document.
   * @returns {HTMLElement|null}
   */
  function ensureReader(doc) {
    if (!doc || typeof doc.createElement !== "function" || !doc.body) {
      return null;
    }
    ensureReaderStyle(doc);
    var drawer = doc.getElementById("clws-rtl-reader");
    if (drawer) {
      return drawer;
    }
    drawer = doc.createElement("div");
    drawer.id = "clws-rtl-reader";
    drawer.hidden = true;
    drawer.setAttribute("role", "dialog");
    drawer.setAttribute("aria-modal", "false");
    drawer.setAttribute("aria-label", "RTL / BiDi Terminal Reader");
    var head = doc.createElement("div");
    head.className = "clws-rtl-reader-head";
    var title = doc.createElement("div");
    title.textContent = "RTL Reader";
    var actions = doc.createElement("div");
    var refreshBtn = makeIconButton(doc, "clws-rtl-reader-refresh", "bi-arrow-clockwise", "Refresh");
    var copyBtn = makeIconButton(doc, "clws-rtl-reader-copy", "bi-clipboard", "Copy");
    var closeBtn = makeIconButton(doc, "clws-rtl-reader-close", "bi-x-lg", "Close");
    actions.appendChild(refreshBtn);
    actions.appendChild(copyBtn);
    actions.appendChild(closeBtn);
    head.appendChild(title);
    head.appendChild(actions);
    var status = doc.createElement("div");
    status.id = "clws-rtl-reader-status";
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    var body = doc.createElement("div");
    body.id = "clws-rtl-reader-body";
    drawer.appendChild(head);
    drawer.appendChild(status);
    drawer.appendChild(body);
    doc.body.appendChild(drawer);
    refreshBtn.addEventListener("click", function () {
      renderReader(doc, currentTerm());
    });
    copyBtn.addEventListener("click", function () {
      copyReaderText(doc);
    });
    closeBtn.addEventListener("click", function () {
      closeReader(doc);
    });
    return drawer;
  }

  /**
   * Resolve the live terminal handle.
   * @returns {object|null}
   */
  function currentTerm() {
    if (installedWin && installedWin.term) {
      return installedWin.term;
    }
    return null;
  }

  /**
   * Notify sidebar and other chrome that the drawer open state changed.
   * @param {boolean} open Whether the drawer is open.
   */
  function emitToggle(open) {
    for (var i = 0; i < toggleListeners.length; i++) {
      try {
        toggleListeners[i](open);
      } catch (_cbErr) {}
    }
  }

  /**
   * Render extracted terminal lines into the drawer body.
   * @param {Document} doc Document.
   * @param {object} term xterm handle.
   */
  function renderReader(doc, term) {
    var drawer = ensureReader(doc);
    if (!drawer) {
      return;
    }
    var body = doc.getElementById("clws-rtl-reader-body");
    if (!body) {
      return;
    }
    clearNode(body);
    var snap = readTerminalSnapshot(term);
    lastRenderedText = snap.text;
    var text = snap.text;
    if (snap.error) {
      var failed = doc.createElement("p");
      failed.className = "clws-rtl-empty";
      failed.textContent = "No terminal text in the current view.";
      body.appendChild(failed);
      setReaderStatus(doc, snap.error, true);
      return;
    }
    if (!String(text || "").replace(/\s+/g, "")) {
      var empty = doc.createElement("p");
      empty.className = "clws-rtl-empty";
      empty.textContent = "No terminal text in the current view.";
      body.appendChild(empty);
      setReaderStatus(doc, "", false);
      return;
    }
    var lines = String(text).split(/\n/);
    for (var i = 0; i < lines.length; i++) {
      var line = lines[i];
      var para = doc.createElement("p");
      para.setAttribute("dir", detectDir(line));
      var tokens = tokenizeBidiInline(line);
      for (var t = 0; t < tokens.length; t++) {
        var tok = tokens[t];
        if (tok.type === "code") {
          var code = doc.createElement("code");
          code.className = "clws-rtl-code";
          code.setAttribute("dir", "ltr");
          code.textContent = tok.text;
          para.appendChild(code);
        } else if (tok.text) {
          var span = doc.createElement("span");
          span.textContent = tok.text;
          para.appendChild(span);
        }
      }
      body.appendChild(para);
    }
    setReaderStatus(doc, "", false);
  }

  /**
   * Copy the current reader text. Clipboard failure stays inline and keeps the drawer open.
   * @param {Document} doc Document.
   */
  function copyReaderText(doc) {
    // Copy the text that was rendered, even if the live selection changed afterward.
    var text = lastRenderedText;
    var nav = installedWin && installedWin.navigator;
    if (!nav || !nav.clipboard || typeof nav.clipboard.writeText !== "function") {
      setReaderStatus(doc, "Clipboard copy failed", true);
      return;
    }
    Promise.resolve()
      .then(function () {
        return nav.clipboard.writeText(text);
      })
      .then(
        function () {
          setReaderStatus(doc, "Copied", false);
        },
        function () {
          setReaderStatus(doc, "Clipboard copy failed", true);
        }
      );
  }

  /**
   * Open the reader and render the current terminal text.
   * @param {Document} doc Document.
   */
  function openReader(doc) {
    var drawer = ensureReader(doc);
    if (!drawer) {
      return;
    }
    renderReader(doc, currentTerm());
    drawer.hidden = false;
    drawerOpen = true;
    emitToggle(true);
  }

  /**
   * Close the reader and return focus to the terminal.
   * @param {Document} doc Document.
   */
  function closeReader(doc) {
    var drawer = doc && doc.getElementById ? doc.getElementById("clws-rtl-reader") : null;
    if (drawer) {
      drawer.hidden = true;
    }
    drawerOpen = false;
    emitToggle(false);
    var term = currentTerm();
    if (term && typeof term.focus === "function") {
      try {
        term.focus();
      } catch (_focusErr) {}
    }
  }

  /**
   * Toggle the reader drawer.
   * @returns {boolean} True when the drawer is open after the toggle.
   */
  function toggleReader() {
    if (!installedDoc) {
      return false;
    }
    if (drawerOpen) {
      closeReader(installedDoc);
    } else {
      openReader(installedDoc);
    }
    return drawerOpen;
  }

  /**
   * Register a drawer-state listener. Used by the sidebar button.
   * @param {Function} cb Callback receiving the open boolean.
   */
  function onToggle(cb) {
    if (typeof cb === "function") {
      toggleListeners.push(cb);
    }
  }

  /**
   * True when the event target is a form field that is not the xterm helper.
   * @param {EventTarget} target Event target.
   * @returns {boolean}
   */
  function isUnrelatedField(target) {
    if (!target || !target.tagName) {
      return false;
    }
    var tag = String(target.tagName).toUpperCase();
    if (tag !== "INPUT" && tag !== "TEXTAREA" && tag !== "SELECT") {
      return false;
    }
    var cls = String(target.className || "");
    return cls.indexOf("xterm-helper-textarea") < 0;
  }

  /**
   * Install font sync, the reader drawer, and keyboard handlers.
   * @param {Window} win Window.
   * @param {Document} doc Document.
   * @param {object} [termHandle] Optional terminal handle for tests.
   * @returns {object} Public API.
   */
  function installRtlSupport(win, doc, termHandle) {
    if (!win || !doc) {
      return api;
    }
    installedWin = win;
    installedDoc = doc;
    if (termHandle) {
      win.term = termHandle;
    }
    win.__clwsRtl = api;
    if (win.__webShellRtlInstalled) {
      applyTerminalFontStack(win.term);
      return api;
    }
    win.__webShellRtlInstalled = true;
    ensureReader(doc);

    function bindTerm(term) {
      if (!term) {
        return;
      }
      win.term = term;
      applyTerminalFontStack(term);
      refreshTerminalFonts(win, doc, term);
    }

    if (win.term) {
      bindTerm(win.term);
    } else if (typeof win.setTimeout === "function" || typeof setTimeout === "function") {
      var polls = 0;
      var timerFn = typeof win.setTimeout === "function" ? win.setTimeout.bind(win) : setTimeout;
      (function poll() {
        if (win.term) {
          bindTerm(win.term);
          return;
        }
        polls += 1;
        if (polls < 50) {
          timerFn(poll, 100);
        }
      })();
    }

    if (typeof doc.addEventListener === "function") {
      doc.addEventListener(
        "keydown",
        function (ev) {
          if (!ev) {
            return;
          }
          var key = String(ev.key || "");
          // Escape closes the drawer only while it is open, and never steals a closed TUI Escape.
          if (key === "Escape") {
            if (!drawerOpen) {
              return;
            }
            if (typeof ev.preventDefault === "function") {
              ev.preventDefault();
            }
            if (typeof ev.stopPropagation === "function") {
              ev.stopPropagation();
            }
            closeReader(doc);
            return;
          }
          var isToggle =
            ev.altKey &&
            ev.shiftKey &&
            !ev.ctrlKey &&
            !ev.metaKey &&
            (key === "R" || key === "r");
          if (!isToggle) {
            return;
          }
          if (isUnrelatedField(ev.target)) {
            return;
          }
          if (typeof ev.preventDefault === "function") {
            ev.preventDefault();
          }
          toggleReader();
        },
        true
      );
    }
    return api;
  }

  var api = {
    TERMINAL_FONT_FAMILY: TERMINAL_FONT_FAMILY,
    stripAnsi: stripAnsi,
    hasRtlText: hasRtlText,
    detectDir: detectDir,
    tokenizeBidiInline: tokenizeBidiInline,
    extractTerminalLines: extractTerminalLines,
    applyTerminalFontStack: applyTerminalFontStack,
    refreshTerminalFonts: refreshTerminalFonts,
    installRtlSupport: installRtlSupport,
    toggleReader: toggleReader,
    onToggle: onToggle,
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (typeof window !== "undefined" && typeof document !== "undefined") {
    installRtlSupport(window, document);
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
