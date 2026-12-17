/* Sibling Docs: mcp-brain-viewer/README.md | Decisions: mcp-brain-viewer/DECISIONS.md
   Browser twin of parser.segment_brain_output. Inner XML bytes stay unchanged. */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  root.BrainViewerSegmenter = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const HANDS = /<(hands_discovery_task|hands_implementation_task|hands_combined_task)\b[^>]*>[\s\S]*?<\/\1>/;

  function stripNewlines(value) {
    return value.replace(/^\n+/, "").replace(/\n+$/, "");
  }

  function closingFence(text, bodyAt, ticks) {
    const re = new RegExp("\\n" + ticks + "[ \\t]*(?:\\n|$)", "g");
    re.lastIndex = bodyAt;
    const match = re.exec(text);
    if (!match || match.index < bodyAt) return null;
    return match;
  }

  function segmentBrainOutput(rawText) {
    const text = String(rawText || "").replace(/\r\n/g, "\n");
    const segments = [];
    let proseStart = 0;
    let index = 0;

    function flush(end) {
      const chunk = text.slice(proseStart, end);
      if (chunk.trim()) {
        segments.push({ index: index, type: "markdown", raw: stripNewlines(chunk) });
        index += 1;
      }
      proseStart = end;
    }

    let cursor = 0;
    while (cursor < text.length) {
      const atLine = cursor === 0 || text.charAt(cursor - 1) === "\n";
      if (atLine) {
        const fenceRe = /(`{3,4})([A-Za-z0-9_-]*)[^\n]*\n/y;
        fenceRe.lastIndex = cursor;
        const opened = fenceRe.exec(text);
        if (opened && opened.index === cursor) {
          const ticks = opened[1];
          const lang = (opened[2] || "").toLowerCase();
          const bodyAt = opened.index + opened[0].length;
          const closed = closingFence(text, bodyAt, ticks);
          if (closed) {
            const inner = text.slice(bodyAt, closed.index);
            const blockEnd = closed.index + closed[0].length;
            let kind = null;
            let raw = inner;
            let tagName = null;
            if (lang === "openui" || lang === "openui-lang") kind = "openui";
            else if (lang === "mermaid") kind = "mermaid";
            else if (lang === "xml" || lang === "") {
              const extracted = HANDS.exec(inner);
              if (extracted) {
                kind = "hands_xml";
                raw = extracted[0];
                tagName = extracted[1];
              } else {
                // Non-Hands XML or untagged fenced block becomes a generic copyable fence.
                kind = "code";
                raw = inner;
              }
            } else {
              // Any other fenced language (bash, json, python, diff, etc.) becomes a generic fence.
              kind = "code";
              raw = inner;
            }
            if (kind) {
              flush(cursor);
              const item = { index: index, type: kind, raw: raw };
              if (tagName) item.tagName = tagName;
              if (kind === "code") {
                item.lang = lang || "text";
                item.ticks = ticks;
              }
              segments.push(item);
              index += 1;
              proseStart = blockEnd;
              cursor = blockEnd;
              continue;
            }
          }
        }
        const bareRe = new RegExp(HANDS.source, "y");
        bareRe.lastIndex = cursor;
        const bare = bareRe.exec(text);
        if (bare && bare.index === cursor) {
          flush(cursor);
          segments.push({
            index: index,
            type: "hands_xml",
            raw: bare[0],
            tagName: bare[1],
          });
          index += 1;
          proseStart = bare.index + bare[0].length;
          cursor = proseStart;
          continue;
        }
      }
      cursor += 1;
    }
    flush(text.length);
    return segments;
  }

  return { segmentBrainOutput: segmentBrainOutput };
});
