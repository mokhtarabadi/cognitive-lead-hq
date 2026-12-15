/* Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
   Deterministic > MANAGER REVIEW serializer. Keep the Python twin in lockstep. */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  root.WorkbenchReviewQueue = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const LABELS = {
    text_quote: "Text Quote",
    openui_block: "OpenUI Block",
    mermaid_block: "Mermaid Diagram",
    xml_block: "Hands XML",
  };

  function normalizeExcerpt(text, maxLen) {
    const limit = maxLen == null ? 240 : maxLen;
    const one = String(text || "").replace(/\s+/g, " ").trim();
    if (one.length <= limit) return one;
    return one.slice(0, limit - 3) + "...";
  }

  function formatReviewBatch(comments, introNote) {
    const lines = ["> MANAGER REVIEW", ">"];
    const intro = String(introNote || "").trim();
    if (intro) {
      intro.split(/\r?\n/).forEach(function (line) {
        lines.push("> " + line);
      });
      lines.push(">");
    }
    (comments || []).forEach(function (comment) {
      const target = comment.target_type || "text_quote";
      const label = LABELS[target] || target;
      const title = target === "text_quote" ? label : label + " #" + comment.block_index;
      const excerpt = normalizeExcerpt(comment.quote_text || "");
      lines.push('> - **' + title + ':** "' + excerpt + '"');
      const body = String(comment.comment_text || "").replace(/\r\n/g, "\n");
      body.split("\n").forEach(function (line) {
        lines.push(">   " + line);
      });
    });
    return lines.join("\n") + "\n";
  }

  return { normalizeExcerpt: normalizeExcerpt, formatReviewBatch: formatReviewBatch };
});
