/* Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
   Escape-first Markdown renderer and an HTML allowlist for OpenUI output. */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  root.BrainViewerMarkdown = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const ALLOWED = new Set([
    "a", "article", "blockquote", "br", "caption", "code", "col", "div", "em", "h1", "h2",
    "h3", "h4", "h5", "h6", "header", "hr", "li", "ol", "p", "pre", "section", "small",
    "span", "strong", "del", "s", "table", "tbody", "td", "th", "thead", "tr", "ul",
  ]);
  const VOID = new Set(["br", "hr", "col"]);

  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function sanitizeUrl(rawUrl) {
    const cleaned = String(rawUrl || "").replace(/[\u0000-\u001F\u007F\s]+/g, "");
    if (!cleaned || cleaned.startsWith("//")) return null;
    if (cleaned.charAt(0) === "#") return cleaned;
    const match = /^([a-zA-Z][a-zA-Z0-9+.-]*):/.exec(cleaned);
    if (!match) {
      if (cleaned.charAt(0) === "/" || cleaned.startsWith("./") || cleaned.startsWith("../")) return cleaned;
      return null;
    }
    const scheme = match[1].toLowerCase();
    if (scheme === "http" || scheme === "https" || scheme === "mailto") return cleaned;
    return null;
  }

  /**
   * Detect prose reading direction ("rtl" or "ltr") while ignoring fenced code,
   * inline backtick spans, and URLs so Persian/Arabic messages opening with an
   * English file path or command still render cleanly RTL.
   *
   * @param {string} rawText Candidate text.
   * @returns {"rtl" | "ltr"} Detected block direction.
   */
  function detectTextDirection(rawText) {
    const cleaned = String(rawText || "")
      .replace(/```[\s\S]*?```/g, " ")
      .replace(/`[^`]*`/g, " ")
      .replace(/https?:\/\/\S+/gi, " ");
    const rtlRe = /[\u0590-\u05FF\u0600-\u06FF\u0700-\u077F\u0780-\u07BF\u08A0-\u08FF\uFB1D-\uFDFF\uFE70-\uFEFF]/;
    const ltrRe = /[A-Za-z\u00C0-\u024F\u0370-\u052F]/;
    let rtlCount = 0;
    let ltrCount = 0;
    let firstStrong = "";
    for (let idx = 0; idx < cleaned.length; idx += 1) {
      const ch = cleaned.charAt(idx);
      if (rtlRe.test(ch)) {
        rtlCount += 1;
        if (!firstStrong) firstStrong = "rtl";
      } else if (ltrRe.test(ch)) {
        ltrCount += 1;
        if (!firstStrong) firstStrong = "ltr";
      }
    }
    if (rtlCount === 0) return "ltr";
    if (ltrCount === 0) return "rtl";
    if (firstStrong === "rtl" || rtlCount >= ltrCount * 0.4) return "rtl";
    return "ltr";
  }

  function inline(escaped) {
    let text = escaped;
    text = text.replace(/`([^`]+)`/g, function (_, code) {
      return '<code dir="ltr">' + code + "</code>";
    });
    text = text.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    text = text.replace(/(^|[^\*])\*([^*]+)\*/g, "$1<em>$2</em>");
    text = text.replace(/~~([^~]+)~~/g, "<del>$1</del>");
    text = text.replace(/\[([^\]]+)\]\(([^)]+)\)/g, function (_, label, url) {
      const decoded = url.replace(/&amp;/g, "&");
      const safe = sanitizeUrl(decoded);
      if (!safe) return escapeHtml(label);
      return (
        '<a href="' + escapeHtml(safe) + '" rel="noopener noreferrer" target="_blank">' +
        label + "</a>"
      );
    });
    return text;
  }

  function renderSafeMarkdown(markdownText) {
    const source = String(markdownText || "").replace(/\r\n/g, "\n");
    const fences = [];
    const withoutFences = source.replace(/```[^\n]*\n([\s\S]*?)```/g, function (_, body) {
      const token = "@@FENCE" + fences.length + "@@";
      fences.push('<pre dir="ltr"><code dir="ltr">' + escapeHtml(body.replace(/\n$/, "")) + "</code></pre>");
      return token;
    });
    const lines = withoutFences.split("\n");
    const html = [];
    let i = 0;
    while (i < lines.length) {
      const line = lines[i];
      const fenceToken = /^@@FENCE(\d+)@@$/.exec(line.trim());
      if (fenceToken) {
        html.push(fences[Number(fenceToken[1])]);
        i += 1;
        continue;
      }
      if (/^(-{3,}|\*{3,})$/.test(line.trim())) {
        html.push("<hr>");
        i += 1;
        continue;
      }
      const heading = /^(#{1,6})\s+(.*)$/.exec(line);
      if (heading) {
        const level = heading[1].length;
        const hDir = detectTextDirection(heading[2]);
        html.push('<h' + level + ' dir="' + hDir + '">' + inline(escapeHtml(heading[2])) + "</h" + level + ">");
        i += 1;
        continue;
      }
      if (line.startsWith(">")) {
        const quote = [];
        while (i < lines.length && lines[i].startsWith(">")) {
          quote.push(lines[i].replace(/^>\s?/, ""));
          i += 1;
        }
        const quoteText = quote.join("\n");
        const qDir = detectTextDirection(quoteText);
        html.push('<blockquote dir="' + qDir + '"><p dir="' + qDir + '">' + inline(escapeHtml(quoteText)) + "</p></blockquote>");
        continue;
      }
      if (/^\s*[-*]\s+/.test(line)) {
        const items = [];
        while (i < lines.length && /^\s*[-*]\s+/.test(lines[i])) {
          const itemText = lines[i].replace(/^\s*[-*]\s+/, "");
          items.push('<li dir="' + detectTextDirection(itemText) + '">' + inline(escapeHtml(itemText)) + "</li>");
          i += 1;
        }
        html.push("<ul>" + items.join("") + "</ul>");
        continue;
      }
      if (/^\s*\d+\.\s+/.test(line)) {
        const items = [];
        while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) {
          const itemText = lines[i].replace(/^\s*\d+\.\s+/, "");
          items.push('<li dir="' + detectTextDirection(itemText) + '">' + inline(escapeHtml(itemText)) + "</li>");
          i += 1;
        }
        html.push("<ol>" + items.join("") + "</ol>");
        continue;
      }
      if (line.includes("|") && i + 1 < lines.length && /^\s*\|?\s*:?-{3,}/.test(lines[i + 1])) {
        const rows = [];
        rows.push(line);
        i += 2;
        while (i < lines.length && lines[i].includes("|") && lines[i].trim()) {
          rows.push(lines[i]);
          i += 1;
        }
        html.push(renderTable(rows[0], rows.slice(1)));
        continue;
      }
      if (!line.trim()) {
        i += 1;
        continue;
      }
      const para = [];
      while (
        i < lines.length &&
        lines[i].trim() &&
        !/^(#{1,6})\s+/.test(lines[i]) &&
        !lines[i].startsWith(">") &&
        !/^\s*[-*]\s+/.test(lines[i]) &&
        !/^\s*\d+\.\s+/.test(lines[i]) &&
        !/^@@FENCE/.test(lines[i].trim())
      ) {
        para.push(lines[i]);
        i += 1;
      }
      const paraText = para.join("\n");
      html.push('<p dir="' + detectTextDirection(paraText) + '">' + inline(escapeHtml(paraText)).replace(/\n/g, "<br>") + "</p>");
    }
    return html.join("\n");
  }

  function splitRow(row) {
    const trimmed = row.trim().replace(/^\|/, "").replace(/\|$/, "");
    return trimmed.split("|").map(function (cell) { return cell.trim(); });
  }

  function renderTable(header, bodyRows) {
    const heads = splitRow(header).map(function (cell) {
      return '<th dir="' + detectTextDirection(cell) + '">' + inline(escapeHtml(cell)) + "</th>";
    }).join("");
    const body = bodyRows.map(function (row) {
      const cells = splitRow(row).map(function (cell) {
        return '<td dir="' + detectTextDirection(cell) + '">' + inline(escapeHtml(cell)) + "</td>";
      }).join("");
      return "<tr>" + cells + "</tr>";
    }).join("");
    return "<table><thead><tr>" + heads + "</tr></thead><tbody>" + body + "</tbody></table>";
  }

  function sanitizeAttrs(raw) {
    const attrs = [];
    const re = /([:@A-Za-z_][\w:.-]*)\s*=\s*("([^"]*)"|'([^']*)')/g;
    let match;
    while ((match = re.exec(raw))) {
      const name = match[1].toLowerCase();
      const rawValue = match[3] != null ? match[3] : match[4];
      const value = String(rawValue)
        .replace(/&amp;/g, "&")
        .replace(/&lt;/g, "<")
        .replace(/&gt;/g, ">")
        .replace(/&quot;/g, '"')
        .replace(/&#39;/g, "'");
      if (name.startsWith("on") || name === "style") continue;
      const allowed =
        name === "class" || name === "role" || name === "type" || name === "colspan" ||
        name === "rowspan" || name === "href" || name === "src" || name === "rel" ||
        name === "target" || name === "title" || name === "alt" || name === "id" ||
        name === "dir" ||
        name.startsWith("data-") || name.startsWith("aria-");
      if (!allowed) continue;
      if (name === "dir") {
        const d = value.trim().toLowerCase();
        if (d === "ltr" || d === "rtl" || d === "auto") attrs.push(' dir="' + d + '"');
        continue;
      }
      if (name === "data-pct") {
        // Strictly allow integer percentages 0..100 for BarChart width hydration.
        const pct = value.trim();
        if (!/^(?:100|[1-9]?\d)$/.test(pct)) continue;
        attrs.push(' data-pct="' + pct + '"');
        continue;
      }
      if (name === "href" || name === "src") {
        const safe = sanitizeUrl(value);
        if (!safe) continue;
        attrs.push(" " + name + '="' + escapeHtml(safe) + '"');
        continue;
      }
      attrs.push(" " + name + '="' + escapeHtml(value) + '"');
    }
    return attrs.join("");
  }

  function stripOnePass(html) {
    let next = html.replace(/<(script|style|iframe|object|embed|form|svg)\b[^>]*>[\s\S]*?<\/\1>/gi, "");
    next = next.replace(/<(script|style|iframe|object|embed|form|svg)\b[^>]*\/?>/gi, "");
    next = next.replace(/<!--[\s\S]*?-->/g, "");
    next = next.replace(/<\/?([a-zA-Z0-9:-]+)([^>]*)>/g, function (full, tag, attrs) {
      const name = tag.toLowerCase();
      if (!ALLOWED.has(name)) return "";
      if (full.charAt(1) === "/") return "</" + name + ">";
      return "<" + name + sanitizeAttrs(attrs || "") + (VOID.has(name) ? ">" : ">");
    });
    return next;
  }

  function sanitizeHtmlAllowlist(htmlString) {
    let html = String(htmlString || "");
    for (let pass = 0; pass < 10; pass++) {
      const next = stripOnePass(html);
      if (next === html) break;
      html = next;
    }
    return html.replace(/<[^>]*>|</g, function (token) {
      if (token === "<") return "&lt;";
      const opened = /^<\/?([a-zA-Z0-9:-]+)/.exec(token);
      if (!opened || !ALLOWED.has(opened[1].toLowerCase())) return "&lt;" + token.slice(1);
      return token;
    });
  }

  return {
    escapeHtml: escapeHtml,
    sanitizeUrl: sanitizeUrl,
    renderSafeMarkdown: renderSafeMarkdown,
    sanitizeHtmlAllowlist: sanitizeHtmlAllowlist,
    detectTextDirection: detectTextDirection,
  };
});
