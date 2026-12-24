/* Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
   Clickable TUI file links for the web shell: parse local paths and file:// URIs,
   copy UTF-8 content through POST /api/tmux/file, and open an optional preview drawer. */
(function (root) {
  "use strict";

  var STANDALONE_NAMES = {
    "AGENTS.md": true,
    "DESIGN.md": true,
    "README.md": true,
    "CHANGELOG.md": true,
    "DECISIONS.md": true,
  };
  var PATH_RE =
    /(?:\.{1,2}\/|\/)?(?:[A-Za-z0-9._+-]+\/)+[A-Za-z0-9._+-]+\.[A-Za-z0-9._+-]+|\/[A-Za-z0-9._+\/-]+\.[A-Za-z0-9._+-]+|(?:AGENTS|DESIGN|README|CHANGELOG|DECISIONS)\.md/g;

  /**
   * Parse a local file:// URI into a filesystem path plus optional line range.
   * Rejects foreign hosts and non-file schemes.
   *
   * @param {string} uri Candidate URI.
   * @returns {{path: string, line: number|null, column: number|null, endLine: number|null}|null}
   */
  function parseFileUri(uri) {
    if (typeof uri !== "string" || !uri) {
      return null;
    }
    var raw = uri.trim();
    if (!/^file:/i.test(raw)) {
      return null;
    }
    var parsed;
    try {
      parsed = new URL(raw);
    } catch (err) {
      return null;
    }
    var host = (parsed.hostname || "").toLowerCase();
    if (host && host !== "localhost") {
      return null;
    }
    var path = decodeURIComponent(parsed.pathname || "");
    if (!path) {
      return null;
    }
    var line = null;
    var column = null;
    var endLine = null;
    var hash = parsed.hash || "";
    var hashMatch = /^#L(\d+)(?:-L?(\d+))?$/i.exec(hash);
    if (hashMatch) {
      line = parseInt(hashMatch[1], 10);
      endLine = hashMatch[2] ? parseInt(hashMatch[2], 10) : line;
    }
    // Location suffixes such as :42:5 stay on the path when they are not a hash.
    var loc = /^(.*\.[A-Za-z0-9._+-]+):(\d+)(?::(\d+))?$/.exec(path);
    if (loc) {
      path = loc[1];
      line = parseInt(loc[2], 10);
      column = loc[3] ? parseInt(loc[3], 10) : null;
    }
    return { path: path, line: line, column: column, endLine: endLine };
  }

  /**
   * Strip wrapping quotes, backticks, parentheses, and a trailing period from a token.
   *
   * @param {string} token Raw token.
   * @returns {string}
   */
  function unwrapToken(token) {
    var text = String(token || "").trim();
    text = text.replace(/^[`"'(<\[]+/, "").replace(/[`"')>\]]+$/, "");
    if (text.charAt(text.length - 1) === ".") {
      text = text.slice(0, -1);
    }
    return text;
  }

  /**
   * Parse one path token, including optional :line:col or #Lstart-Lend suffixes.
   *
   * @param {string} token Raw token from a terminal line.
   * @returns {{path: string, line: number|null, column: number|null, endLine: number|null}|null}
   */
  function parsePathToken(token) {
    var text = unwrapToken(token);
    if (!text || /^https?:\/\//i.test(text) || /^javascript:/i.test(text)) {
      return null;
    }
    if (/^\d{4}\/\d{1,2}\/\d{1,2}$/.test(text) || /^\d+\/\d+$/.test(text)) {
      return null;
    }
    if (/^file:/i.test(text)) {
      return parseFileUri(text);
    }
    var line = null;
    var column = null;
    var endLine = null;
    var hash = /#L(\d+)(?:-L?(\d+))?$/i.exec(text);
    if (hash) {
      line = parseInt(hash[1], 10);
      endLine = hash[2] ? parseInt(hash[2], 10) : line;
      text = text.slice(0, hash.index);
    }
    var loc = /:(\d+)(?::(\d+))?$/.exec(text);
    if (loc && text.indexOf("/") !== -1) {
      line = parseInt(loc[1], 10);
      column = loc[2] ? parseInt(loc[2], 10) : null;
      text = text.slice(0, loc.index);
    }
    if (!text) {
      return null;
    }
    var hasSlash = text.indexOf("/") !== -1;
    var base = text.split("/").pop();
    if (!hasSlash && !STANDALONE_NAMES[base]) {
      return null;
    }
    if (hasSlash && !/\.[A-Za-z0-9._+-]+$/.test(base) && !STANDALONE_NAMES[base]) {
      return null;
    }
    return { path: text, line: line, column: column, endLine: endLine };
  }

  /**
   * Find file-path links on one logical terminal line.
   * Any scheme:// URI is masked so foreign hosts and web links stay unowned here.
   *
   * @param {string} line Terminal line text.
   * @returns {Array<{path: string, text: string, start: number, end: number, line: number|null, column: number|null, endLine: number|null}>}
   */
  function extractFileLinksFromLine(line) {
    var source = String(line || "");
    var masked = source.replace(/[A-Za-z][A-Za-z0-9+.-]*:\/\/\S+/g, function (match) {
      return new Array(match.length + 1).join(" ");
    });
    var links = [];
    var match;
    PATH_RE.lastIndex = 0;
    while ((match = PATH_RE.exec(masked))) {
      var raw = match[0];
      var start = match.index;
      var end = start + raw.length;
      // Include a trailing location or hash suffix that the base regex left behind.
      var tail = masked.slice(end);
      var suffix = /^(?::\d+(?::\d+)?|#L\d+(?:-L?\d+)?)/i.exec(tail);
      if (suffix) {
        raw += suffix[0];
        end += suffix[0].length;
      }
      // Expand through wrapping punctuation already outside the match.
      var parsed = parsePathToken(raw);
      if (!parsed) {
        continue;
      }
      links.push({
        path: parsed.path,
        text: source.slice(start, end),
        start: start,
        end: end,
        line: parsed.line,
        column: parsed.column,
        endLine: parsed.endLine,
      });
    }
    return links;
  }

  /**
   * Join a wrapped terminal row with its continuation rows.
   *
   * @param {{length: number, getLine: function(number): ({isWrapped: boolean, translateToString: function(): string}|undefined)}} buffer Active buffer.
   * @param {number} y Zero-based buffer row.
   * @returns {{text: string, startY: number, rows: Array<{y: number, text: string}>}}
   */
  function joinWrappedBufferLines(buffer, y) {
    var startY = y;
    while (startY > 0) {
      var current = buffer.getLine(startY);
      if (!current || !current.isWrapped) {
        break;
      }
      startY -= 1;
    }
    var rows = [];
    var text = "";
    var cursor = startY;
    while (cursor < buffer.length) {
      var line = buffer.getLine(cursor);
      if (!line) {
        break;
      }
      if (cursor !== startY && !line.isWrapped) {
        break;
      }
      var piece = typeof line.translateToString === "function" ? line.translateToString(true) : "";
      rows.push({ y: cursor, text: piece });
      text += piece;
      cursor += 1;
    }
    return { text: text, startY: startY, rows: rows };
  }

  /**
   * Map a joined-line offset back to a buffer column and row.
   *
   * @param {{rows: Array<{y: number, text: string}>}} joined Joined wrap run.
   * @param {number} offset Zero-based offset into joined.text.
   * @returns {{x: number, y: number}}
   */
  function mapOffsetToBufferPoint(joined, offset) {
    var remaining = Math.max(0, offset | 0);
    var rows = (joined && joined.rows) || [];
    for (var i = 0; i < rows.length; i++) {
      var len = rows[i].text.length;
      if (remaining < len || i === rows.length - 1) {
        return { x: Math.min(remaining, Math.max(len - 1, 0)), y: rows[i].y };
      }
      remaining -= len;
    }
    return { x: 0, y: 0 };
  }

  /**
   * Format a byte count for the preview drawer header.
   *
   * @param {number} bytes Size in bytes.
   * @returns {string}
   */
  function formatByteSize(bytes) {
    var n = Number(bytes) || 0;
    if (n < 1024) {
      return n + " B";
    }
    if (n < 1024 * 1024) {
      return (n / 1024).toFixed(1) + " KiB";
    }
    return (n / (1024 * 1024)).toFixed(1) + " MiB";
  }

  /**
   * Install the browser link handler, toast, and preview drawer.
   *
   * @param {Window} win Browser window.
   * @param {Document} doc Browser document.
   */
  function installFileLinks(win, doc) {
    if (!win || !doc || win.__webShellFileLinksInstalled) {
      return;
    }
    win.__webShellFileLinksInstalled = true;

    var activeRequestSeq = 0;
    var drawerOpen = false;
    var lastPayload = null;
    var pollCount = 0;
    var toastTimer = null;
    var toastPaused = false;
    var toastPersistent = false;

    function ensureStyle() {
      if (doc.getElementById("clws-filelinks-style")) {
        return;
      }
      var style = doc.createElement("style");
      style.id = "clws-filelinks-style";
      style.textContent =
        "#clws-filelinks-toast,#clws-filelinks-drawer{font-family:var(--gd-sans, Inter, sans-serif);color:var(--gd-text, #e6ebf2);}" +
        "#clws-filelinks-toast{position:fixed;right:16px;bottom:16px;z-index:40;background:var(--gd-surface, #141a23);border:1px solid var(--gd-border, #263141);border-radius:8px;padding:8px 12px;}" +
        "#clws-filelinks-drawer{position:fixed;top:0;right:0;bottom:0;width:min(420px, 100vw);z-index:41;background:var(--gd-surface, #141a23);border-left:1px solid var(--gd-border, #263141);padding:12px;overflow:auto;}" +
        "#clws-filelinks-toast button,#clws-filelinks-drawer button{min-height:28px;min-width:28px;margin-left:8px;}" +
        "@media (pointer: coarse){#clws-filelinks-toast button,#clws-filelinks-drawer button{min-height:44px;min-width:44px;}}" +
        "#clws-filelinks-toast button:focus,#clws-filelinks-drawer button:focus{outline:2px solid var(--gd-accent, #5eead4);}" +
        "#clws-filelinks-drawer pre{white-space:pre-wrap;font-family:var(--gd-mono, monospace);color:var(--gd-text, #e6ebf2);}";
      if (doc.head && doc.head.appendChild) {
        doc.head.appendChild(style);
      } else if (doc.body) {
        doc.body.appendChild(style);
      }
    }

    function button(label, onClick) {
      var btn = doc.createElement("button");
      btn.type = "button";
      btn.textContent = label;
      btn.addEventListener("click", onClick);
      return btn;
    }

    function ensureToast() {
      var toast = doc.getElementById("clws-filelinks-toast");
      if (toast) {
        return toast;
      }
      toast = doc.createElement("div");
      toast.id = "clws-filelinks-toast";
      toast.setAttribute("role", "status");
      toast.setAttribute("aria-live", "polite");
      toast.hidden = true;
      doc.body.appendChild(toast);
      return toast;
    }

    function ensureDrawer() {
      var drawer = doc.getElementById("clws-filelinks-drawer");
      if (drawer) {
        return drawer;
      }
      drawer = doc.createElement("div");
      drawer.id = "clws-filelinks-drawer";
      drawer.setAttribute("role", "dialog");
      drawer.setAttribute("aria-modal", "true");
      drawer.setAttribute("aria-label", "File preview");
      drawer.hidden = true;
      doc.body.appendChild(drawer);
      return drawer;
    }

    function clearNode(node) {
      while (node.children && node.children.length) {
        node.removeChild(node.children[0]);
      }
      node.textContent = "";
    }

    function hideToast() {
      if (toastTimer) {
        win.clearTimeout(toastTimer);
        toastTimer = null;
      }
      toastPaused = false;
      var toast = doc.getElementById("clws-filelinks-toast");
      if (toast) {
        toast.hidden = true;
      }
    }

    function scheduleToastHide() {
      if (toastTimer) {
        win.clearTimeout(toastTimer);
      }
      // Success toasts dismiss after 5s unless the pointer or focus is on them.
      toastTimer = win.setTimeout(function () {
        toastTimer = null;
        if (!toastPaused && !toastPersistent) {
          hideToast();
        }
      }, 5000);
    }

    function showToast(message, actions, options) {
      ensureStyle();
      var toast = ensureToast();
      if (toastTimer) {
        win.clearTimeout(toastTimer);
        toastTimer = null;
      }
      clearNode(toast);
      // Keep the status text on the toast itself so assistive tech and tests can read it.
      toast.textContent = message;
      (actions || []).forEach(function (action) {
        toast.appendChild(button(action.label, action.onClick));
      });
      toast.hidden = false;
      toastPersistent = !!(options && options.persist);
      toastPaused = false;
      if (!toast._filelinksPauseBound) {
        toast.addEventListener("mouseenter", function () {
          toastPaused = true;
        });
        toast.addEventListener("focusin", function () {
          toastPaused = true;
        });
        toast.addEventListener("mouseleave", function () {
          toastPaused = false;
          if (!toastPersistent) {
            scheduleToastHide();
          }
        });
        toast._filelinksPauseBound = true;
      }
      if (!toastPersistent) {
        scheduleToastHide();
      }
    }

    function closeDrawer() {
      var drawer = doc.getElementById("clws-filelinks-drawer");
      if (drawer) {
        drawer.hidden = true;
      }
      drawerOpen = false;
      if (win.term && typeof win.term.focus === "function") {
        win.term.focus();
      }
    }

    function openDrawer(payload) {
      ensureStyle();
      var drawer = ensureDrawer();
      clearNode(drawer);
      var title = doc.createElement("div");
      title.textContent =
        (payload.path || "") +
        " · " +
        formatByteSize(payload.size_bytes) +
        " · " +
        String(payload.line_count || 0) +
        " lines";
      var pre = doc.createElement("pre");
      // Empty regular files still open; say so instead of showing a blank preview.
      if ((payload.size_bytes || 0) === 0 && !(payload.content || "")) {
        pre.textContent = "Empty file (0 B)";
      } else {
        pre.textContent = payload.content || "";
      }
      drawer.appendChild(title);
      drawer.appendChild(pre);
      drawer.appendChild(
        button("Copy content", function () {
          copyText(payload.content || "");
        })
      );
      drawer.appendChild(
        button("Copy path", function () {
          copyText(payload.abs_path || payload.path || "");
        })
      );
      drawer.appendChild(
        button("Close", function () {
          closeDrawer();
        })
      );
      drawer.hidden = false;
      drawerOpen = true;
    }

    function copyText(text) {
      var value = String(text || "");
      function execFallback() {
        var area = doc.createElement("textarea");
        area.value = value;
        if (typeof area.setAttribute === "function") {
          area.setAttribute("readonly", "readonly");
        }
        if (doc.body && typeof doc.body.appendChild === "function") {
          doc.body.appendChild(area);
        }
        var copied = false;
        try {
          if (typeof area.select === "function") {
            area.select();
          }
          copied = !!(doc.execCommand && doc.execCommand("copy"));
        } catch (err) {
          copied = false;
        }
        if (area.parentNode && typeof area.parentNode.removeChild === "function") {
          area.parentNode.removeChild(area);
        }
        return copied;
      }
      // Write through the browser clipboard directly. The OSC 52 hook swallows
      // rejections and would show a second toast.
      var clip = win.navigator && win.navigator.clipboard;
      var writer =
        clip && typeof clip.writeText === "function"
          ? clip.writeText(value)
          : Promise.reject(Object.assign(new Error("denied"), { name: "NotAllowedError" }));
      return Promise.resolve(writer).then(
        function () {
          return true;
        },
        function () {
          if (execFallback()) {
            return true;
          }
          showToast(
            "Clipboard blocked",
            [
              {
                label: "Tap to Copy",
                onClick: function () {
                  copyText(value);
                },
              },
              { label: "Dismiss", onClick: hideToast },
            ],
            { persist: true }
          );
          return false;
        }
      );
    }

    function requestFile(path, openPreview) {
      var seq = ++activeRequestSeq;
      var fetchFn = win.fetch || (typeof fetch === "function" ? fetch : null);
      if (!fetchFn) {
        showToast("File preview requires the web-shell proxy");
        return;
      }
      var ctrl = win.__webShellSidebarController;
      var bodyPayload = { path: path };
      // Forward the sidebar client tag so the proxy can resolve this tab's pane.
      if (ctrl && typeof ctrl.clientId === "string" && ctrl.clientId) {
        bodyPayload.client_id = ctrl.clientId;
      }
      fetchFn("/api/tmux/file", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(bodyPayload),
      })
        .then(function (res) {
          var ctype = res.headers && res.headers.get ? res.headers.get("content-type") || "" : "";
          // JSON error bodies stay visible even when the HTTP status is not 2xx.
          if (ctype.toLowerCase().indexOf("application/json") !== -1) {
            return res.json().then(
              function (data) {
                if (!res.ok) {
                  return { error: (data && data.error) || "HTTP " + res.status };
                }
                return data;
              },
              function () {
                return { proxyMissing: !res.ok };
              }
            );
          }
          return { proxyMissing: true };
        })
        .then(function (payload) {
          // Drop stale responses when a newer click already started.
          if (seq !== activeRequestSeq) {
            return;
          }
          if (!payload || payload.proxyMissing) {
            showToast("File links require the web-shell proxy");
            return;
          }
          if (payload.error) {
            showToast(String(payload.error), [{ label: "Dismiss", onClick: hideToast }], {
              persist: true,
            });
            return;
          }
          lastPayload = payload;
          if (openPreview) {
            openDrawer(payload);
            return;
          }
          copyText(payload.content || "").then(function (copied) {
            if (seq !== activeRequestSeq) {
              return;
            }
            if (copied) {
              showToast("Copied " + (payload.path || "file"), [
                {
                  label: "Preview",
                  onClick: function () {
                    openDrawer(payload);
                  },
                },
              ]);
            }
          });
        })
        .catch(function () {
          if (seq !== activeRequestSeq) {
            return;
          }
          showToast("File links require the web-shell proxy");
        });
    }

    function handleFileLinkClick(event, path) {
      if (event && typeof event.preventDefault === "function") {
        event.preventDefault();
      }
      var openPreview = !!(event && event.altKey);
      requestFile(path, openPreview);
    }

    function bindTerm(term) {
      term.options = term.options || {};
      term.options.linkHandler = {
        activate: function (event, uri) {
          var parsed = parseFileUri(uri);
          if (parsed) {
            handleFileLinkClick(event, parsed.path);
            return;
          }
          if (/^https?:\/\//i.test(uri)) {
            win.open(uri, "_blank", "noopener,noreferrer");
          }
        },
      };
      if (typeof term.registerLinkProvider === "function") {
        term.registerLinkProvider({
          provideLinks: function (bufferLineNumber, callback) {
            var active = term.buffer && term.buffer.active;
            if (!active || typeof active.getLine !== "function") {
              callback(undefined);
              return;
            }
            // xterm passes a 1-based line number.
            var y = bufferLineNumber - 1;
            var joined = joinWrappedBufferLines(active, y);
            // Every wrapped row returns the full multi-row range so a click on a continuation still hits the link.
            var found = extractFileLinksFromLine(joined.text).map(function (link) {
              var start = mapOffsetToBufferPoint(joined, link.start);
              var end = mapOffsetToBufferPoint(joined, Math.max(link.end - 1, link.start));
              return {
                text: link.path,
                range: {
                  start: { x: start.x + 1, y: start.y + 1 },
                  end: { x: end.x + 1, y: end.y + 1 },
                },
                activate: function (event) {
                  handleFileLinkClick(event, link.path);
                },
              };
            });
            callback(found.length ? found : undefined);
          },
        });
      }
    }

    function pollTerm() {
      if (win.term && win.term.options) {
        bindTerm(win.term);
        return;
      }
      if (pollCount++ < 50) {
        win.setTimeout(pollTerm, 100);
      }
    }

    doc.addEventListener("keydown", function (ev) {
      if (!drawerOpen) {
        return;
      }
      if (ev.key === "Escape") {
        if (typeof ev.preventDefault === "function") {
          ev.preventDefault();
        }
        closeDrawer();
      }
    });

    pollTerm();
  }

  var api = {
    parseFileUri: parseFileUri,
    parsePathToken: parsePathToken,
    extractFileLinksFromLine: extractFileLinksFromLine,
    joinWrappedBufferLines: joinWrappedBufferLines,
    mapOffsetToBufferPoint: mapOffsetToBufferPoint,
    formatByteSize: formatByteSize,
    installFileLinks: installFileLinks,
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  } else if (typeof window !== "undefined" && typeof document !== "undefined") {
    installFileLinks(window, document);
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
