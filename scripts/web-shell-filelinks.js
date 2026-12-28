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
  var EXTENSIONLESS_NAMES = {
    Makefile: true,
    Dockerfile: true,
    LICENSE: true,
    README: true,
    CHANGELOG: true,
    AGENTS: true,
    CLAUDE: true,
    GEMINI: true,
  };
  // Slash-path matches must end on [A-Za-z0-9_+] so a sentence period or a
  // dangling wrap hyphen is never consumed as part of the file name.
  var PATH_RE =
    /(?:~\/|\.{1,2}\/|\/)?(?:[A-Za-z0-9._~+-]+\/)+[A-Za-z0-9._~+-]+\.[A-Za-z0-9](?:[A-Za-z0-9._+-]*[A-Za-z0-9_+])?|\/[A-Za-z0-9._+\/~-]+\.[A-Za-z0-9](?:[A-Za-z0-9._+-]*[A-Za-z0-9_+])?|(?:AGENTS|DESIGN|README|CHANGELOG|DECISIONS)\.md/g;
  var TUI_HORIZONTAL_BARRIER_RE = /[\u2500-\u2501\u250c-\u253f\u2550-\u2573]/;
  var TUI_VERTICAL_BORDER_RE = /^[\u2502\u2503\u2551|]$/;
  var TUI_RIGHT_TIMESTAMP_RE = /\s{2,}\d{1,2}:\d{2}(?:\s*(?:AM|PM))?$/i;
  var TUI_LEAD_WRAP_RE = /^['"(\[`<]+/;
  var TUI_TRAIL_WRAP_RE = /['")\]}>,;!?]+$/;
  var TUI_PREFIX_START_RE = /^(?:file:\/\/|\/|~\/|\.{1,2}\/|[A-Za-z0-9._-]+\/)[A-Za-z0-9._~:/@+%-]*$/;
  var TUI_CONT_TOKEN_RE = /^[A-Za-z0-9._~/@+%-]+(?::\d+(?::\d+)?)?$/;
  var TUI_MAX_WRAP_ROWS = 4;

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
   * Slash paths are accepted only when the final extension starts with a letter
   * and does not end with `-`, so versioned names such as openui-1.3.json stay
   * valid while bar.123 and a dangling wrap stem such as foo.test- stay rejected.
   *
   * @param {string} token Raw token from a terminal line.
   * @returns {{path: string, line: number|null, column: number|null, endLine: number|null}|null}
   */
  function parsePathToken(token) {
    var text = unwrapToken(token);
    if (!text || /^https?:\/\//i.test(text) || /^javascript:/i.test(text)) {
      return null;
    }
    // Foreign URI schemes stay unowned. file:// is handled below.
    if (/^[a-zA-Z][a-zA-Z0-9+.-]*:\/\//.test(text) && !/^file:/i.test(text)) {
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
    // Reject durations, sizes, versions, and IPv4-looking tokens that are not files.
    if (
      /^\d+(?:\.\d+)+$/.test(text) ||
      /^\d+\.\d+[A-Za-z]+$/.test(text) ||
      /^\d+(?:\.\d+)*[kKmMsS]$/.test(text)
    ) {
      return null;
    }
    var hasSlash = text.indexOf("/") !== -1;
    var base = text.split("/").pop();
    if (!base) {
      return null;
    }
    if (!hasSlash && !STANDALONE_NAMES[base] && !EXTENSIONLESS_NAMES[base]) {
      return null;
    }
    if (hasSlash && !STANDALONE_NAMES[base] && !EXTENSIONLESS_NAMES[base]) {
      var dotIdx = base.lastIndexOf(".");
      // Reject trailing dot (mid-wrap prefix like cognitive-brain.) or extensionless dirs (~/cognitive-lead-hq).
      if (dotIdx === -1 || dotIdx === base.length - 1) {
        return null;
      }
      if (dotIdx === 0) {
        // Allow dotfiles like /repo/.gitignore or ~/.bashrc when they start with a letter and have no trailing punctuation.
        if (!/^\.[A-Za-z][A-Za-z0-9._+-]*[A-Za-z0-9]$/.test(base) && !/^\.[A-Za-z]$/.test(base)) {
          return null;
        }
      } else {
        // Only the final extension after the last dot must start with a letter
        // and must not end with `-`. Versioned/dated stems such as
        // openui-1.3.json or jquery-3.7.1.min.js stay valid; foo.test- does not.
        var ext = base.slice(dotIdx + 1);
        if (!/^[A-Za-z](?:[A-Za-z0-9_-]{0,14}[A-Za-z0-9])?$/.test(ext)) {
          return null;
        }
      }
    }
    return { path: text, line: line, column: column, endLine: endLine };
  }

  /**
   * Find file-path links on one logical terminal line.
   * Any scheme:// URI is masked so foreign hosts and web links stay unowned here.
   * A match is skipped when the next character continues the token or the raw
   * text ends in `.` or `-`, so a truncated prefix such as /home/u/.cursor
   * never becomes a link inside /home/u/.cursor/agents/file. PATH_RE already
   * stops before a sentence-ending period, so See docs/web-shell.md. still
   * yields docs/web-shell.md.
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
      // Trailing token boundary: a slash, identifier char, or dangling `.`/`-`
      // means this match is a directory prefix or mid-wrap fragment, not a file.
      var nextCh = masked.charAt(end);
      if (nextCh === "/" || /[A-Za-z0-9_~+-]/.test(nextCh) || /[.-]$/.test(raw)) {
        continue;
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
   * Strip outer TUI box-drawing borders and trailing right-aligned timestamps
   * from a terminal row while preserving exact 0-based buffer column indices.
   *
   * @param {string} rawText Line text from `bufferLine.translateToString(true)`.
   * @returns {{ text: string, startCol: number, endCol: number, isBarrier: boolean }}
   */
  function sanitizeTuiRow(rawText) {
    var raw = typeof rawText === "string" ? rawText : "";
    // Horizontal or corner box-drawing lines always separate TUI widgets/panes.
    if (!raw || TUI_HORIZONTAL_BARRIER_RE.test(raw)) {
      return { text: "", startCol: 0, endCol: 0, isBarrier: true };
    }
    var left = 0;
    var right = raw.length;
    // Skip leading whitespace, optional single vertical box border, and inner padding.
    while (left < right && /\s/.test(raw.charAt(left))) {
      left += 1;
    }
    if (left < right && TUI_VERTICAL_BORDER_RE.test(raw.charAt(left))) {
      left += 1;
      while (left < right && /\s/.test(raw.charAt(left))) {
        left += 1;
      }
    }
    // Skip trailing whitespace, optional single vertical box border, and inner padding.
    while (right > left && /\s/.test(raw.charAt(right - 1))) {
      right -= 1;
    }
    if (right > left && TUI_VERTICAL_BORDER_RE.test(raw.charAt(right - 1))) {
      right -= 1;
      while (right > left && /\s/.test(raw.charAt(right - 1))) {
        right -= 1;
      }
    }
    var inner = raw.slice(left, right);
    // Strip right-aligned TUI message timestamps (e.g. "     3:01 PM") without shifting startCol.
    var tsMatch = TUI_RIGHT_TIMESTAMP_RE.exec(inner);
    if (tsMatch) {
      right = left + tsMatch.index;
      while (right > left && /\s/.test(raw.charAt(right - 1))) {
        right -= 1;
      }
      inner = raw.slice(left, right);
    }
    if (!inner) {
      return { text: "", startCol: left, endCol: left, isBarrier: true };
    }
    return { text: inner, startCol: left, endCol: right, isBarrier: false };
  }

  /**
   * Read and sanitize a 0-based terminal buffer row safely.
   *
   * @param {object} buffer Active xterm.js buffer (`term.buffer.active`).
   * @param {number} y 0-based row index.
   * @returns {{ text: string, startCol: number, endCol: number, isBarrier: boolean } | null}
   */
  function readSanitizedRow(buffer, y) {
    if (!buffer || typeof buffer.getLine !== "function" || y < 0) {
      return null;
    }
    if (typeof buffer.length === "number" && y >= buffer.length) {
      return null;
    }
    var line = buffer.getLine(y);
    if (!line || typeof line.translateToString !== "function") {
      return null;
    }
    return sanitizeTuiRow(line.translateToString(true));
  }

  /**
   * Normalize parsePathToken output to a path string.
   * The parser returns an object; a bare string is accepted for safety.
   *
   * @param {string|{path: string}|null} parsed Parser result.
   * @returns {string|null}
   */
  function pathFromParsed(parsed) {
    if (typeof parsed === "string") {
      return parsed;
    }
    return (parsed && parsed.path) || null;
  }

  /**
   * Attempt to stitch a hard-wrapped TUI file path starting at row `startY`
   * across up to `TUI_MAX_WRAP_ROWS` contiguous rows (`isWrapped === false`).
   *
   * Stops at the first row where the accumulated string validates via
   * `parsePathToken`, except when the immediately following row starts with a
   * split extension (`.ext`) or line suffix (`:123`) on a single-token row.
   * A start row that already ends in a complete valid path, including one
   * followed by a sentence-ending period, is not stitched onto next-line prose
   * or another path. A dangling hyphen after a dot, such as foo.test-, is not
   * a complete path and may still stitch with the next row.
   *
   * @param {object} buffer Active xterm.js buffer.
   * @param {number} startY 0-based candidate start row.
   * @returns {{ path: string, segments: Array<{ y: number, startCol: number, endCol: number }> } | null}
   */
  function stitchTuiWrappedFromRow(buffer, startY) {
    var row0 = readSanitizedRow(buffer, startY);
    if (!row0 || row0.isBarrier) {
      return null;
    }
    var tailMatch = /([^\s]+)$/.exec(row0.text);
    if (!tailMatch) {
      return null;
    }
    var rawTail = tailMatch[1];
    var leadMatch = TUI_LEAD_WRAP_RE.exec(rawTail);
    var leadLen = leadMatch ? leadMatch[0].length : 0;
    var prefix = rawTail.slice(leadLen);
    // Reject non-file URI schemes such as https:// before checking path prefix syntax.
    if (/^[a-zA-Z][a-zA-Z0-9+.-]*:\/\//.test(prefix) && !/^file:\/\//i.test(prefix)) {
      return null;
    }
    if (!TUI_PREFIX_START_RE.test(prefix)) {
      return null;
    }
    // If row startY already ends with a complete valid file path (including one
    // followed by a sentence-ending period such as docs/web-shell.md.), do not
    // stitch it with next-line prose unless row startY + 1 is a split extension
    // (.md) or line suffix (:42).
    var prefixTrimDot = prefix.replace(/\.+$/, "");
    if (
      pathFromParsed(parsePathToken(prefix)) ||
      (prefixTrimDot !== prefix && pathFromParsed(parsePathToken(prefixTrimDot)))
    ) {
      var nextRowCheck = readSanitizedRow(buffer, startY + 1);
      if (
        !nextRowCheck ||
        nextRowCheck.isBarrier ||
        !/^(?:\.[A-Za-z](?:[A-Za-z0-9_-]{0,14}[A-Za-z0-9])?|:\d+(?::\d+)?)(?:$|\s)/.test(nextRowCheck.text)
      ) {
        return null;
      }
    }
    var seg0Start = row0.startCol + tailMatch.index + leadLen;
    var seg0End = seg0Start + prefix.length;
    var segments = [{ y: startY, startCol: seg0Start, endCol: seg0End }];
    var combined = prefix;
    var bestMatch = null;

    for (var offset = 1; offset < TUI_MAX_WRAP_ROWS; offset += 1) {
      var curY = startY + offset;
      var curRow = readSanitizedRow(buffer, curY);
      if (!curRow || curRow.isBarrier) {
        break;
      }
      // Every intermediate row between startY and the final continuation must be
      // a single uninterrupted path token with no internal whitespace.
      if (offset > 1) {
        var prevRow = readSanitizedRow(buffer, curY - 1);
        if (!prevRow || /\s/.test(prevRow.text)) {
          break;
        }
      }
      var headMatch = /^([^\s]+)/.exec(curRow.text);
      if (!headMatch) {
        break;
      }
      var rawHead = headMatch[1];
      var cleanedHead = rawHead.replace(TUI_TRAIL_WRAP_RE, "");
      // Reject TUI buttons like [Copy], [Esc], or non-path punctuation tokens.
      if (!cleanedHead || !TUI_CONT_TOKEN_RE.test(cleanedHead)) {
        break;
      }
      var nextCombined = combined + cleanedHead;
      var nextSegments = segments.concat([
        { y: curY, startCol: curRow.startCol, endCol: curRow.startCol + cleanedHead.length },
      ]);
      var parsed = parsePathToken(nextCombined);
      var parsedPath = pathFromParsed(parsed);
      combined = nextCombined;
      segments = nextSegments;
      if (parsedPath) {
        bestMatch = { path: parsedPath, segments: segments.slice() };
        // Peek one row ahead only for split extension/line suffixes (e.g. `.md` or `:42`)
        // when the current row contained only the continuation token.
        var peekRow = !/\s/.test(curRow.text) ? readSanitizedRow(buffer, curY + 1) : null;
        if (
          peekRow &&
          !peekRow.isBarrier &&
          /^(?:\.[A-Za-z][A-Za-z0-9]{0,9}|:\d+(?::\d+)?)(?:$|\s)/.test(peekRow.text)
        ) {
          continue;
        }
        break;
      }
    }
    return bestMatch;
  }

  /**
   * Find all TUI box-wrapped file links that include 0-based row `y`.
   *
   * @param {object} buffer Active xterm.js buffer.
   * @param {number} y 0-based row index.
   * @returns {Array<{ path: string, segments: Array<{ y: number, startCol: number, endCol: number }> }>}
   */
  function findTuiWrappedLinksForRow(buffer, y) {
    var out = [];
    if (!buffer || y < 0) {
      return out;
    }
    var minStart = Math.max(0, y - (TUI_MAX_WRAP_ROWS - 1));
    for (var s = minStart; s <= y; s += 1) {
      var candidate = stitchTuiWrappedFromRow(buffer, s);
      if (!candidate) {
        continue;
      }
      for (var i = 0; i < candidate.segments.length; i += 1) {
        if (candidate.segments[i].y === y) {
          out.push(candidate);
          break;
        }
      }
    }
    return out;
  }

  /**
   * Resolve a box-wrapped TUI file link at an exact 0-based `(col, y)` buffer cell.
   *
   * @param {object} buffer Active xterm.js buffer.
   * @param {number} col 0-based column index.
   * @param {number} y 0-based row index.
   * @returns {{ path: string, segments: Array<{ y: number, startCol: number, endCol: number }> } | null}
   */
  function extractTuiWrappedLinkAtCell(buffer, col, y) {
    if (!buffer || col < 0 || y < 0) {
      return null;
    }
    var matches = findTuiWrappedLinksForRow(buffer, y);
    for (var i = 0; i < matches.length; i += 1) {
      var segs = matches[i].segments;
      for (var j = 0; j < segs.length; j += 1) {
        if (segs[j].y === y && col >= segs[j].startCol && col < segs[j].endCol) {
          return matches[i];
        }
      }
    }
    return null;
  }

  /**
   * Resolve any clickable file link at 0-based buffer cell `(col, y)`.
   * Checks single-line / native `isWrapped` matches first, then falls back to
   * bounded TUI box-wrap stitching.
   *
   * @param {object} buffer Active xterm.js buffer.
   * @param {number} col 0-based column index.
   * @param {number} y 0-based row index.
   * @returns {{ path: string, segments: Array<{ y: number, startCol: number, endCol: number }> } | null}
   */
  function findFileLinkAtCell(buffer, col, y) {
    if (!buffer || col < 0 || y < 0) {
      return null;
    }
    // 1. Check standard single-line and xterm isWrapped links first.
    var joined = joinWrappedBufferLines(buffer, y);
    if (joined && joined.text) {
      var links = extractFileLinksFromLine(joined.text);
      for (var i = 0; i < links.length; i += 1) {
        var link = links[i];
        var startPt = mapOffsetToBufferPoint(joined, link.start);
        var endPt = mapOffsetToBufferPoint(joined, link.end - 1);
        if (!startPt || !endPt) {
          continue;
        }
        // A directory prefix such as /home/u/.cursor must not hide a wrapped file path.
        var after = joined.text.charAt(link.end);
        if (after === "/" || /[.-]$/.test(link.text)) {
          continue;
        }
        var inRange =
          (y > startPt.y || (y === startPt.y && col >= startPt.x)) &&
          (y < endPt.y || (y === endPt.y && col <= endPt.x));
        if (inRange) {
          return {
            path: link.path,
            segments: [
              {
                y: y,
                startCol: y === startPt.y ? startPt.x : 0,
                endCol: y === endPt.y ? endPt.x + 1 : col + 1,
              },
            ],
          };
        }
      }
    }
    // 2. Fallback to bounded TUI hard-wrap stitching (`isWrapped === false`).
    return extractTuiWrappedLinkAtCell(buffer, col, y);
  }

  /**
   * Map a browser client point onto a 0-based buffer cell.
   * Uses public terminal geometry only. Out-of-bounds or invalid geometry returns null.
   *
   * @param {object} term xterm.js terminal.
   * @param {object} screenEl Element whose bounding rect covers the cell grid.
   * @param {number} clientX Pointer x in viewport pixels.
   * @param {number} clientY Pointer y in viewport pixels.
   * @returns {{ col: number, y: number, viewRow: number } | null}
   */
  function clientPointToBufferCell(term, screenEl, clientX, clientY) {
    if (!term || !screenEl || typeof screenEl.getBoundingClientRect !== "function") {
      return null;
    }
    var cols = term.cols;
    var rows = term.rows;
    if (!(cols > 0) || !(rows > 0) || typeof clientX !== "number" || typeof clientY !== "number") {
      return null;
    }
    var rect = screenEl.getBoundingClientRect();
    if (!rect || !(rect.width > 0) || !(rect.height > 0)) {
      return null;
    }
    var right = typeof rect.right === "number" ? rect.right : rect.left + rect.width;
    var bottom = typeof rect.bottom === "number" ? rect.bottom : rect.top + rect.height;
    // Edges are exclusive so a point on the far border is outside the grid.
    if (clientX < rect.left || clientX >= right || clientY < rect.top || clientY >= bottom) {
      return null;
    }
    var col = Math.floor((clientX - rect.left) / (rect.width / cols));
    var viewRow = Math.floor((clientY - rect.top) / (rect.height / rows));
    if (col < 0 || col >= cols || viewRow < 0 || viewRow >= rows) {
      return null;
    }
    var viewportY = 0;
    if (term.buffer && term.buffer.active && typeof term.buffer.active.viewportY === "number") {
      viewportY = term.buffer.active.viewportY || 0;
    }
    return { col: col, y: viewportY + viewRow, viewRow: viewRow };
  }

  /**
   * Locate the xterm screen element, falling back to the terminal root.
   *
   * @param {object} term xterm.js terminal.
   * @returns {object|null}
   */
  function getTermScreenEl(term) {
    return (
      (term && term.element && typeof term.element.querySelector === "function" && term.element.querySelector(".xterm-screen")) ||
      (term && term.element) ||
      null
    );
  }

  /**
   * Return true when the event belongs to the terminal screen and not the toast or drawer.
   * When the DOM exposes contains(), an overlay target outside screenEl never falls
   * through to bounding-rect geometry, so sidebar and mobile-bar clicks stay unowned.
   *
   * @param {object} ev Browser mouse event.
   * @param {object} screenEl Terminal screen element.
   * @returns {boolean}
   */
  function isEventInScreen(ev, screenEl) {
    if (!ev || !screenEl) {
      return false;
    }
    var node = ev.target;
    while (node) {
      if (node.id === "clws-filelinks-toast" || node.id === "clws-filelinks-drawer") {
        return false;
      }
      node = node.parentNode;
    }
    if (ev.target) {
      if (ev.target === screenEl) {
        return true;
      }
      // When the DOM supports contains(), an element outside screenEl (such as the
      // overlaid sidebar or mobile toolbar) must never fall through to rect geometry.
      if (typeof screenEl.contains === "function") {
        return screenEl.contains(ev.target);
      }
    }
    if (
      typeof screenEl.getBoundingClientRect === "function" &&
      typeof ev.clientX === "number" &&
      typeof ev.clientY === "number"
    ) {
      var rect = screenEl.getBoundingClientRect();
      var right = typeof rect.right === "number" ? rect.right : rect.left + rect.width;
      var bottom = typeof rect.bottom === "number" ? rect.bottom : rect.top + rect.height;
      if (ev.clientX >= rect.left && ev.clientX < right && ev.clientY >= rect.top && ev.clientY < bottom) {
        return true;
      }
    }
    return false;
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
    var boundTerm = null;
    var lastHandledClick = null;
    var pendingCaptureClick = null;
    var pendingShiftClick = null;
    var suppressNextClickUntil = 0;
    var captureBound = false;

    function ensureStyle() {
      if (doc.getElementById("clws-filelinks-style")) {
        return;
      }
      var style = doc.createElement("style");
      style.id = "clws-filelinks-style";
      style.textContent =
        "#clws-filelinks-toast,#clws-filelinks-drawer{font-family:var(--gd-sans, Inter, Vazirmatn, system-ui, sans-serif);font-size:14px;line-height:1.5;color:var(--gd-text, #e6ebf2);}" +
        "#clws-filelinks-toast{position:fixed;right:16px;bottom:16px;z-index:40;background:var(--gd-surface, #141a23);border:1px solid var(--gd-border, #263141);border-radius:8px;padding:8px 12px;}" +
        "#clws-filelinks-drawer{position:fixed;top:0;right:0;bottom:0;width:min(420px, 100vw);z-index:41;background:var(--gd-surface, #141a23);border-left:1px solid var(--gd-border, #263141);padding:12px;overflow:auto;}" +
        "#clws-filelinks-toast button,#clws-filelinks-drawer button{font-size:13px;min-height:32px;min-width:32px;margin-left:8px;display:inline-flex;align-items:center;justify-content:center;}" +
        ".clws-sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;}" +
        "@media (pointer: coarse){#clws-filelinks-toast button,#clws-filelinks-drawer button{min-height:44px;min-width:44px;}}" +
        "#clws-filelinks-toast button:focus,#clws-filelinks-drawer button:focus{outline:2px solid var(--gd-accent, #5eead4);}" +
        "#clws-filelinks-drawer pre{white-space:pre-wrap;font-family:var(--gd-mono, \"JetBrains Mono\", \"Vazirmatn\", ui-monospace, monospace);font-size:13.5px;line-height:1.55;color:var(--gd-text, #e6ebf2);}";
      if (doc.head && doc.head.appendChild) {
        doc.head.appendChild(style);
      } else if (doc.body) {
        doc.body.appendChild(style);
      }
    }

    function iconForLabel(label) {
      var low = String(label || "").toLowerCase();
      if (low.indexOf("preview") >= 0) return "bi-eye";
      if (low.indexOf("path") >= 0) return "bi-link-45deg";
      if (low.indexOf("copy") >= 0) return "bi-clipboard";
      if (low.indexOf("close") >= 0 || low.indexOf("dismiss") >= 0) return "bi-x-lg";
      return "bi-app";
    }

    function button(label, onClick, className) {
      var btn = doc.createElement("button");
      btn.type = "button";
      btn.setAttribute("aria-label", label);
      btn.setAttribute("title", label);
      if (typeof doc.createElement === "function" && typeof btn.appendChild === "function") {
        var icon = doc.createElement("i");
        icon.className = "bi " + iconForLabel(label);
        if (typeof icon.setAttribute === "function") icon.setAttribute("aria-hidden", "true");
        var sr = doc.createElement("span");
        sr.className = "clws-sr-only";
        sr.textContent = label;
        btn.appendChild(icon);
        btn.appendChild(sr);
      } else {
        btn.textContent = label;
      }
      if (className) {
        btn.className = className;
      }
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
      toast.setAttribute("dir", "auto");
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
        toast.appendChild(button(action.label, action.onClick, action.className));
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
      pre.setAttribute("dir", "auto");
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

    /**
     * Show a persistent file-read error with Copy path and Dismiss actions.
     * Buttons are created with createElement and textContent only.
     *
     * @param {string} message Server or transport error text.
     * @param {string} rawPath Path the operator clicked.
     */
    function showFileErrorToast(message, rawPath) {
      showToast(
        String(message || "File read failed"),
        [
          {
            label: "Copy path",
            className: "wsfl-toast-btn wsfl-toast-copy-path",
            onClick: function () {
              copyText(rawPath).then(function (copied) {
                if (copied) {
                  showToast("Copied path: " + String(rawPath || ""));
                }
              });
            },
          },
          {
            label: "Dismiss",
            className: "wsfl-toast-btn wsfl-toast-dismiss",
            onClick: hideToast,
          },
        ],
        { persist: true }
      );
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
            showFileErrorToast(String(payload.error), path);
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
          // Network failures still name the proxy and offer the clicked path.
          showFileErrorToast("File links require the web-shell proxy", path);
        });
    }

    /**
     * Copy or preview one file link, dropping a Linkifier activate that repeats
     * a capture-handled click on the same path within 250 ms.
     *
     * @param {object} ev Browser event, if any.
     * @param {string} filePath Clicked path.
     * @param {boolean} openPreview True for Alt preview.
     * @param {string} source `capture` or `activate`.
     */
    function triggerFileLink(ev, filePath, openPreview, source) {
      var now = Date.now();
      var origin = source || "capture";
      // Existing double-activate race tests must still issue two fetches.
      // Dedup only suppresses Linkifier after this script already handled the click.
      if (
        origin === "activate" &&
        lastHandledClick &&
        lastHandledClick.source === "capture" &&
        lastHandledClick.path === filePath &&
        now - lastHandledClick.ts < 250
      ) {
        return;
      }
      lastHandledClick = { path: filePath, ts: now, source: origin };
      if (ev && typeof ev.preventDefault === "function") {
        ev.preventDefault();
      }
      requestFile(filePath, !!openPreview);
    }

    function handleFileLinkClick(event, path) {
      if (event && typeof event.preventDefault === "function") {
        event.preventDefault();
      }
      var openPreview = !!(event && event.altKey);
      requestFile(path, openPreview);
    }

    function bindTerm(term) {
      // Never reassign term.options. xterm treats cols/rows as constructor-only,
      // and replacing the options object copies those keys and throws.
      if (!term.options) {
        return;
      }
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
                  triggerFileLink(event, link.path, Boolean(event && event.altKey), "activate");
                },
              };
            });
            // Desktop hover underlines also cover hard-wrapped TUI rows.
            var tuiLinks = findTuiWrappedLinksForRow(active, y);
            for (var t = 0; t < tuiLinks.length; t += 1) {
              var match = tuiLinks[t];
              for (var s = 0; s < match.segments.length; s += 1) {
                var seg = match.segments[s];
                if (seg.y !== y) {
                  continue;
                }
                // Drop a TUI segment already covered by a single-line link on this row.
                var overlapsSingle = false;
                for (var f = 0; f < found.length; f += 1) {
                  var existing = found[f];
                  if (!existing || !existing.range || !existing.range.start || !existing.range.end) {
                    continue;
                  }
                  if (existing.range.start.y !== seg.y + 1 || existing.range.end.y !== seg.y + 1) {
                    continue;
                  }
                  var segStart = seg.startCol + 1;
                  var segEnd = seg.endCol;
                  if (existing.range.start.x <= segEnd && segStart <= existing.range.end.x) {
                    overlapsSingle = true;
                    break;
                  }
                }
                if (overlapsSingle) {
                  continue;
                }
                found.push({
                  text: match.path,
                  range: {
                    start: { x: seg.startCol + 1, y: seg.y + 1 },
                    end: { x: seg.endCol, y: seg.y + 1 },
                  },
                  activate: (function (linkPath) {
                    return function (event) {
                      triggerFileLink(event, linkPath, Boolean(event && event.altKey), "activate");
                    };
                  })(match.path),
                });
              }
            }
            callback(found.length ? found : undefined);
          },
        });
      }
    }

    /**
     * Bind window.term once. Safe to call from the poller or the first click.
     *
     * @returns {boolean} True when a terminal is bound.
     */
    function ensureTermBound() {
      if (boundTerm) {
        return true;
      }
      if (win.term && win.term.options) {
        boundTerm = win.term;
        bindTerm(boundTerm);
        return true;
      }
      return false;
    }

    function clearPendingCapture() {
      pendingCaptureClick = null;
      pendingShiftClick = null;
      suppressNextClickUntil = 0;
    }

    function stopMouseEvent(ev) {
      if (!ev) {
        return;
      }
      if (typeof ev.preventDefault === "function") {
        ev.preventDefault();
      }
      if (typeof ev.stopPropagation === "function") {
        ev.stopPropagation();
      }
      if (typeof ev.stopImmediatePropagation === "function") {
        ev.stopImmediatePropagation();
      }
    }

    function onCaptureMouseDown(ev) {
      // Lazy bind covers the case where the 60s poll has not seen window.term yet.
      ensureTermBound();
      if (!boundTerm || !ev || ev.button !== 0 || ev.ctrlKey || ev.metaKey) {
        return;
      }
      var screenEl = getTermScreenEl(boundTerm);
      if (!isEventInScreen(ev, screenEl)) {
        return;
      }
      var cell = clientPointToBufferCell(boundTerm, screenEl, ev.clientX, ev.clientY);
      if (!cell) {
        return;
      }
      var hit = findFileLinkAtCell(boundTerm.buffer && boundTerm.buffer.active, cell.col, cell.y);
      if (!hit) {
        // Non-file cells, timestamps, and TUI buttons pass straight through.
        return;
      }
      if (ev.shiftKey) {
        // Leave Shift+Drag selection intact. Copy happens on mouseup only if nothing was selected.
        pendingShiftClick = {
          path: hit.path,
          startX: ev.clientX,
          startY: ev.clientY,
          altKey: Boolean(ev.altKey),
          ts: Date.now(),
        };
        return;
      }
      // Plain click and Alt+Click must not reach a mouse-reporting PTY.
      stopMouseEvent(ev);
      pendingCaptureClick = {
        path: hit.path,
        startX: ev.clientX,
        startY: ev.clientY,
        altKey: Boolean(ev.altKey),
        ts: Date.now(),
      };
    }

    function onCaptureMouseUp(ev) {
      if (pendingCaptureClick) {
        var pending = pendingCaptureClick;
        pendingCaptureClick = null;
        stopMouseEvent(ev);
        suppressNextClickUntil = Date.now() + 300;
        var fresh = Date.now() - pending.ts <= 5000;
        var dx = ev.clientX - pending.startX;
        var dy = ev.clientY - pending.startY;
        // Movement of 6px or more is a drag, not a click.
        if (fresh && dx * dx + dy * dy < 36) {
          triggerFileLink(ev, pending.path, pending.altKey, "capture");
        }
        return;
      }
      if (pendingShiftClick) {
        var shiftPending = pendingShiftClick;
        pendingShiftClick = null;
        var shiftFresh = Date.now() - shiftPending.ts <= 5000;
        var sdx = ev.clientX - shiftPending.startX;
        var sdy = ev.clientY - shiftPending.startY;
        var selected =
          boundTerm && typeof boundTerm.getSelection === "function" && boundTerm.getSelection();
        if (shiftFresh && sdx * sdx + sdy * sdy < 36 && !selected) {
          triggerFileLink(ev, shiftPending.path, shiftPending.altKey, "capture");
        }
      }
    }

    function onCaptureClick(ev) {
      if (!suppressNextClickUntil || Date.now() > suppressNextClickUntil) {
        return;
      }
      var screenEl = getTermScreenEl(boundTerm);
      if (!isEventInScreen(ev, screenEl)) {
        return;
      }
      suppressNextClickUntil = 0;
      stopMouseEvent(ev);
    }

    function pollTerm() {
      if (ensureTermBound()) {
        return;
      }
      // 300 tries at 200 ms covers a slow ttyd Terminal construction (60 s).
      if (pollCount++ < 300) {
        win.setTimeout(pollTerm, 200);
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

    if (!captureBound && doc && typeof doc.addEventListener === "function") {
      captureBound = true;
      doc.addEventListener("mousedown", onCaptureMouseDown, true);
      doc.addEventListener("mouseup", onCaptureMouseUp, true);
      doc.addEventListener("click", onCaptureClick, true);
    }
    if (typeof win.addEventListener === "function") {
      win.addEventListener("blur", clearPendingCapture);
    }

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
    sanitizeTuiRow: sanitizeTuiRow,
    extractTuiWrappedLinkAtCell: extractTuiWrappedLinkAtCell,
    findTuiWrappedLinksForRow: findTuiWrappedLinksForRow,
    findFileLinkAtCell: findFileLinkAtCell,
    clientPointToBufferCell: clientPointToBufferCell,
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  } else if (typeof window !== "undefined" && typeof document !== "undefined") {
    installFileLinks(window, document);
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
