// Sibling Docs: tools/prompt-composer/README.md | Decisions: tools/prompt-composer/DECISIONS.md
/**
 * Zero-CDN OpenUI Lang 1.0 parser and DESIGN.md-token visual renderer for Prompt Composer.
 * Works both in the browser (window.OpenUIPreview) and in Node.js (module.exports) for pytest.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.OpenUIPreview = factory();
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  function escapeHtml(val) {
    if (val === null || val === undefined) return "";
    return String(val)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function extractProgramText(raw) {
    const text = String(raw || "").trim();
    const fenceRe = /```(?:openui-lang|openui)\s*\n([\s\S]*?)```/i;
    const match = fenceRe.exec(text);
    if (match) return match[1].trim();
    return text;
  }

  function tokenizeArgs(str) {
    const tokens = [];
    let current = "";
    let depthParen = 0;
    let depthBracket = 0;
    let depthBrace = 0;
    let inString = false;
    let quoteChar = "";
    let escaped = false;

    for (let i = 0; i < str.length; i++) {
      const ch = str[i];
      if (escaped) {
        current += ch;
        escaped = false;
        continue;
      }
      if (inString) {
        if (ch === "\\") {
          current += ch;
          escaped = true;
        } else if (ch === quoteChar) {
          inString = false;
          current += ch;
        } else {
          current += ch;
        }
        continue;
      }
      if (ch === '"' || ch === "'") {
        inString = true;
        quoteChar = ch;
        current += ch;
        continue;
      }
      if (ch === "(") depthParen++;
      else if (ch === ")") depthParen = Math.max(0, depthParen - 1);
      else if (ch === "[") depthBracket++;
      else if (ch === "]") depthBracket = Math.max(0, depthBracket - 1);
      else if (ch === "{") depthBrace++;
      else if (ch === "}") depthBrace = Math.max(0, depthBrace - 1);

      if (ch === "," && depthParen === 0 && depthBracket === 0 && depthBrace === 0) {
        if (current.trim()) tokens.push(current.trim());
        current = "";
      } else {
        current += ch;
      }
    }
    if (current.trim()) tokens.push(current.trim());
    return tokens;
  }

  function splitStatements(program) {
    const lines = program.split(/\r?\n/);
    const statements = [];
    let buf = "";
    let depth = 0;
    let inString = false;
    let quote = "";
    let esc = false;

    for (let idx = 0; idx < lines.length; idx++) {
      const rawLine = lines[idx];
      const trimmed = rawLine.trim();
      if (!buf && (!trimmed || trimmed.startsWith("//") || trimmed.startsWith("#") || trimmed.startsWith("]]>openui:"))) {
        continue;
      }
      buf = buf ? buf + "\n" + rawLine : rawLine;
      for (let i = 0; i < rawLine.length; i++) {
        const c = rawLine[i];
        if (esc) {
          esc = false;
          continue;
        }
        if (inString) {
          if (c === "\\") esc = true;
          else if (c === quote) inString = false;
          continue;
        }
        if (c === '"' || c === "'") {
          inString = true;
          quote = c;
        } else if (c === "(" || c === "[" || c === "{") {
          depth++;
        } else if (c === ")" || c === "]" || c === "}") {
          depth = Math.max(0, depth - 1);
        }
      }
      if (depth === 0 && !inString) {
        statements.push(buf.trim());
        buf = "";
      }
    }
    if (buf.trim()) statements.push(buf.trim());
    return statements;
  }

  function parseExpr(exprStr) {
    const s = String(exprStr || "").trim();
    if (!s) return null;
    if (s === "null") return null;
    if (s === "true") return true;
    if (s === "false") return false;
    if (/^-?\d+(\.\d+)?$/.test(s)) return Number(s);
    if ((s.startsWith('"') && s.endsWith('"')) || (s.startsWith("'") && s.endsWith("'"))) {
      try {
        if (s.startsWith('"')) return JSON.parse(s);
      } catch (_e) {
        // Fallback for unescaped quotes
      }
      return s.slice(1, -1);
    }
    if (s.startsWith("[") && s.endsWith("]")) {
      const inner = s.slice(1, -1).trim();
      if (!inner) return [];
      return tokenizeArgs(inner).map(parseExpr);
    }
    if (s.startsWith("{") && s.endsWith("}")) {
      const inner = s.slice(1, -1).trim();
      const obj = {};
      if (!inner) return obj;
      const pairs = tokenizeArgs(inner);
      for (let i = 0; i < pairs.length; i++) {
        const pair = pairs[i];
        const colonIdx = pair.indexOf(":");
        if (colonIdx === -1) {
          obj[pair.trim()] = pair.trim();
        } else {
          const k = pair.slice(0, colonIdx).trim().replace(/^["']|["']$/g, "");
          const v = pair.slice(colonIdx + 1).trim();
          obj[k] = parseExpr(v);
        }
      }
      return obj;
    }
    const callMatch = /^(@?[A-Za-z_][A-Za-z0-9_]*)\s*\(([\s\S]*)\)$/.exec(s);
    if (callMatch) {
      const name = callMatch[1];
      const argsInner = callMatch[2].trim();
      const args = argsInner ? tokenizeArgs(argsInner).map(parseExpr) : [];
      return { __kind: name.startsWith("@") ? "call" : "element", typeName: name, args: args };
    }
    return { __kind: "ref", name: s };
  }

  function parseOpenUILang(rawInput) {
    const program = extractProgramText(rawInput);
    const stmts = splitStatements(program);
    const env = {};
    const state = {};
    const order = [];
    const errors = [];

    for (let i = 0; i < stmts.length; i++) {
      const line = stmts[i];
      const eqMatch = /^(\$?[A-Za-z_][A-Za-z0-9_]*)\s*=\s*([\s\S]+)$/.exec(line);
      if (!eqMatch) {
        errors.push({ code: "parse-failed", message: "Malformed statement: " + line.slice(0, 80) });
        continue;
      }
      const id = eqMatch[1];
      const rhs = eqMatch[2].trim();
      const parsed = parseExpr(rhs);
      if (id.startsWith("$")) {
        state[id] = parsed;
      } else {
        env[id] = parsed;
        if (order.indexOf(id) === -1) order.push(id);
      }
    }

    function resolve(node, visited) {
      if (node === null || node === undefined) return null;
      if (typeof node !== "object") return node;
      if (Array.isArray(node)) {
        return node.map(function (item) {
          return resolve(item, visited);
        });
      }
      if (node.__kind === "ref") {
        const refName = node.name;
        if (refName.startsWith("$") && Object.prototype.hasOwnProperty.call(state, refName)) {
          return resolve(state[refName], visited);
        }
        if (Object.prototype.hasOwnProperty.call(env, refName)) {
          if (visited.indexOf(refName) !== -1) return null;
          return resolve(env[refName], visited.concat([refName]));
        }
        return refName;
      }
      if (node.__kind === "element" || node.__kind === "call") {
        return {
          __kind: node.__kind,
          typeName: node.typeName,
          args: (node.args || []).map(function (a) {
            return resolve(a, visited);
          }),
        };
      }
      const out = {};
      const keys = Object.keys(node);
      for (let i = 0; i < keys.length; i++) {
        out[keys[i]] = resolve(node[keys[i]], visited);
      }
      return out;
    }

    let rootId = Object.prototype.hasOwnProperty.call(env, "root") ? "root" : order[0] || null;
    if (!rootId) {
      errors.push({ code: "no-root", message: "No statements found in OpenUI Lang input." });
      return { root: null, statementCount: 0, state: state, errors: errors };
    }
    const resolvedRoot = resolve(env[rootId], [rootId]);
    return {
      root: resolvedRoot,
      statementCount: order.length + Object.keys(state).length,
      state: state,
      errors: errors,
    };
  }

  function renderNode(node) {
    if (node === null || node === undefined) return "";
    if (typeof node === "string" || typeof node === "number" || typeof node === "boolean") {
      return '<span class="openui-scalar">' + escapeHtml(node) + "</span>";
    }
    if (Array.isArray(node)) {
      return node.map(renderNode).join("");
    }
    if (node.__kind === "call") {
      const label = node.typeName + "(" + (node.args || []).map(function (a) {
        return typeof a === "object" ? JSON.stringify(a) : String(a);
      }).join(", ") + ")";
      return '<span class="chip mono">' + escapeHtml(label) + "</span>";
    }
    if (node.__kind !== "element") {
      return '<pre class="mono openui-code">' + escapeHtml(JSON.stringify(node, null, 2)) + "</pre>";
    }

    const t = node.typeName;
    const args = node.args || [];

    if (t === "Stack") {
      const children = Array.isArray(args[0]) ? args[0] : [args[0]];
      const dir = args[1] === "row" ? "row" : "column";
      return (
        '<div class="openui-stack openui-stack-' +
        dir +
        '">' +
        children.map(renderNode).join("") +
        "</div>"
      );
    }

    if (t === "Card") {
      const children = Array.isArray(args[0]) ? args[0] : [args[0]];
      const sources = Array.isArray(args[1]) ? args[1] : null;
      let srcHtml = "";
      if (sources && sources.length) {
        srcHtml =
          '<div class="openui-sources">' +
          sources
            .map(function (s) {
              return (
                '<div class="chip mono">' +
                escapeHtml((s && (s.sourceName || s.title)) || "") +
                "</div>"
              );
            })
            .join("") +
          "</div>";
      }
      return '<div class="openui-card">' + children.map(renderNode).join("") + srcHtml + "</div>";
    }

    if (t === "CardHeader" || t === "Header") {
      const title = escapeHtml(args[0] || "");
      const sub = args[1] ? '<div class="openui-subtitle">' + escapeHtml(args[1]) + "</div>" : "";
      return '<div class="openui-card-header"><div class="openui-title">' + title + "</div>" + sub + "</div>";
    }

    if (t === "TextContent") {
      const text = escapeHtml(args[0] || "");
      const size = escapeHtml(args[1] || "medium");
      return '<p class="openui-text openui-text-' + size + '">' + text + "</p>";
    }

    if (t === "Table") {
      const first = args[0];
      // Support both openuiLibrary Table([Col(label, data)]) and legacy Table(columns, rows).
      if (Array.isArray(first) && first.length && first[0] && first[0].__kind === "element" && first[0].typeName === "Col") {
        const cols = first;
        const headers = cols.map(function (c) {
          return escapeHtml((c.args && c.args[0]) || "");
        });
        const colData = cols.map(function (c) {
          return Array.isArray(c.args && c.args[1]) ? c.args[1] : [];
        });
        const rowCount = colData.reduce(function (m, arr) {
          return Math.max(m, arr.length);
        }, 0);
        let rowsHtml = "";
        for (let r = 0; r < rowCount; r++) {
          rowsHtml +=
            "<tr>" +
            cols
              .map(function (c, cIdx) {
                const cell = colData[cIdx][r];
                const isNum = c.args && c.args[2] === "number";
                const cls = isNum ? ' class="mono text-end"' : "";
                const inner =
                  cell && typeof cell === "object" && cell.__kind
                    ? renderNode(cell)
                    : escapeHtml(cell !== undefined ? cell : "");
                return "<td" + cls + ">" + inner + "</td>";
              })
              .join("") +
            "</tr>";
        }
        return (
          '<div class="table-responsive"><table class="table table-sm openui-table"><thead><tr>' +
          headers
            .map(function (h) {
              return "<th>" + h + "</th>";
            })
            .join("") +
          "</tr></thead><tbody>" +
          rowsHtml +
          "</tbody></table></div>"
        );
      }
      const headers = Array.isArray(args[0]) ? args[0] : [];
      const rows = Array.isArray(args[1]) ? args[1] : [];
      return (
        '<div class="table-responsive"><table class="table table-sm openui-table"><thead><tr>' +
        headers
          .map(function (h) {
            return "<th>" + escapeHtml(h) + "</th>";
          })
          .join("") +
        "</tr></thead><tbody>" +
        rows
          .map(function (row) {
            const cells = Array.isArray(row) ? row : [row];
            return (
              "<tr>" +
              cells
                .map(function (cell) {
                  return "<td>" + escapeHtml(cell) + "</td>";
                })
                .join("") +
              "</tr>"
            );
          })
          .join("") +
        "</tbody></table></div>"
      );
    }

    if (t === "BarChart" || t === "LineChart" || t === "HorizontalBarChart" || t === "PieChart") {
      const labels = Array.isArray(args[0]) ? args[0] : [];
      const rawSeries = Array.isArray(args[1]) ? args[1] : [];
      const seriesList =
        rawSeries.length && typeof rawSeries[0] === "number"
          ? [{ name: t, values: rawSeries }]
          : rawSeries.map(function (s) {
              if (s && s.__kind === "element" && s.typeName === "Series") {
                return {
                  name: (s.args && s.args[0]) || "Series",
                  values: Array.isArray(s.args && s.args[1]) ? s.args[1] : [],
                };
              }
              return { name: "Series", values: [] };
            });
      let maxVal = 1;
      seriesList.forEach(function (s) {
        s.values.forEach(function (v) {
          if (typeof v === "number" && v > maxVal) maxVal = v;
        });
      });
      const barsHtml = labels
        .map(function (lbl, idx) {
          const rows = seriesList
            .map(function (s) {
              const rawVal = Number(s.values[idx]);
              const val = Number.isFinite(rawVal) ? rawVal : 0;
              const pct = Math.max(2, Math.min(100, Math.round((val / maxVal) * 100)));
              return (
                '<div class="openui-bar-row">' +
                '<span class="openui-bar-label mono">' +
                escapeHtml(lbl) +
                " · " +
                escapeHtml(s.name) +
                "</span>" +
                '<div class="openui-bar-track"><div class="openui-bar-fill" data-pct="' +
                pct +
                '" style="width:' +
                pct +
                '%"></div></div>' +
                '<span class="openui-bar-val mono">' +
                escapeHtml(val) +
                "</span></div>"
              );
            })
            .join("");
          return rows;
        })
        .join("");
      return '<div class="openui-chart"><div class="label mb-2">' + escapeHtml(t) + "</div>" + barsHtml + "</div>";
    }

    if (t === "Callout") {
      // Support both Callout(variant, title, description) and Callout(markdown, tone?, title?).
      const tones = { info: "info", success: "success", warning: "warning", error: "danger", danger: "danger" };
      let tone = "info";
      let title = "";
      let body = "";
      if (tones[String(args[0]).toLowerCase()]) {
        tone = tones[String(args[0]).toLowerCase()];
        title = args[1] || "";
        body = args[2] || "";
      } else {
        body = args[0] || "";
        tone = tones[String(args[1] || "info").toLowerCase()] || "info";
        title = args[2] || "";
      }
      return (
        '<div class="openui-callout openui-callout-' +
        tone +
        '">' +
        (title ? '<div class="openui-callout-title">' + escapeHtml(title) + "</div>" : "") +
        '<div class="openui-callout-body">' +
        escapeHtml(body) +
        "</div></div>"
      );
    }

    if (t === "KeyValue") {
      const items = Array.isArray(args[0]) ? args[0] : [];
      return (
        '<div class="openui-kv-grid">' +
        items
          .map(function (item) {
            return (
              '<div class="openui-kv-card"><div class="label">' +
              escapeHtml((item && item.label) || "") +
              '</div><div class="openui-kv-val mono">' +
              escapeHtml((item && item.value) !== undefined ? item.value : "") +
              "</div></div>"
            );
          })
          .join("") +
        "</div>"
      );
    }

    if (t === "Steps") {
      const items = Array.isArray(args[0]) ? args[0] : [];
      return (
        '<div class="openui-steps">' +
        items
          .map(function (st, idx) {
            const status = escapeHtml((st && st.status) || "todo");
            return (
              '<div class="openui-step openui-step-' +
              status +
              '">' +
              '<span class="chip mono">' +
              (idx + 1) +
              " · " +
              status.toUpperCase() +
              "</span>" +
              '<div class="openui-step-body"><strong>' +
              escapeHtml((st && st.title) || "") +
              "</strong>" +
              (st && st.markdown ? '<div class="text-muted small">' + escapeHtml(st.markdown) + "</div>" : "") +
              "</div></div>"
            );
          })
          .join("") +
        "</div>"
      );
    }

    if (t === "Form") {
      const name = escapeHtml(args[0] || "form");
      const buttons = renderNode(args[1]);
      const fields = Array.isArray(args[2]) ? args[2].map(renderNode).join("") : renderNode(args[2]);
      return '<div class="openui-form" data-form="' + name + '">' + fields + '<div class="mt-2">' + buttons + "</div></div>";
    }

    if (t === "FormControl") {
      const label = escapeHtml(args[0] || "");
      const inputHtml = renderNode(args[1]);
      return '<div class="mb-2"><label class="form-label">' + label + "</label>" + inputHtml + "</div>";
    }

    if (t === "Input") {
      const name = escapeHtml(args[0] || "");
      const placeholder = escapeHtml(args[1] || "");
      const val = escapeHtml(args[4] !== undefined && args[4] !== null ? args[4] : "");
      return '<input class="form-control form-control-sm mono" name="' + name + '" placeholder="' + placeholder + '" value="' + val + '" readonly />';
    }

    if (t === "Select") {
      const items = Array.isArray(args[1]) ? args[1] : [];
      const selectedVal = args[4];
      return (
        '<select class="form-select form-select-sm mono">' +
        items
          .map(function (it) {
            const v = it && it.args ? it.args[0] : "";
            const l = it && it.args ? it.args[1] : v;
            const sel = v === selectedVal ? " selected" : "";
            return '<option value="' + escapeHtml(v) + '"' + sel + ">" + escapeHtml(l) + "</option>";
          })
          .join("") +
        "</select>"
      );
    }

    if (t === "Buttons") {
      const btns = Array.isArray(args[0]) ? args[0] : [args[0]];
      return '<div class="d-flex flex-wrap gap-2">' + btns.map(renderNode).join("") + "</div>";
    }

    if (t === "Button") {
      const label = escapeHtml(args[0] || "Button");
      const variant = args[2] === "primary" ? "btn-primary" : args[2] === "danger" ? "btn-outline-danger" : "btn-outline-secondary";
      return '<button type="button" class="btn btn-sm ' + variant + '">' + label + "</button>";
    }

    if (t === "Tabs") {
      const items = Array.isArray(args[0]) ? args[0] : [];
      return (
        '<div class="openui-tabs">' +
        items
          .map(function (tab) {
            const trig = tab && tab.args ? tab.args[1] : "Tab";
            const content = tab && tab.args ? tab.args[2] : [];
            return (
              '<div class="openui-tab-section"><div class="label mb-1">' +
              escapeHtml(trig) +
              "</div>" +
              renderNode(content) +
              "</div>"
            );
          })
          .join("") +
        "</div>"
      );
    }

    if (t === "Tag" || t === "Badge") {
      return '<span class="chip mono">' + escapeHtml(args[0] || "") + "</span>";
    }

    if (t === "FollowUpBlock") {
      const items = Array.isArray(args[0]) ? args[0] : [];
      return (
        '<div class="d-flex flex-wrap gap-2 mt-2">' +
        items
          .map(function (p) {
            return '<span class="chip">' + escapeHtml(p) + "</span>";
          })
          .join("") +
        "</div>"
      );
    }

    return (
      '<div class="openui-generic"><span class="label">' +
      escapeHtml(t) +
      "</span>" +
      args.map(renderNode).join(" ") +
      "</div>"
    );
  }

  function renderOpenUIHtml(rawInput) {
    const parsed = parseOpenUILang(rawInput);
    if (!parsed.root) {
      const errMsg = parsed.errors.length ? parsed.errors[0].message : "Empty OpenUI Lang input.";
      return '<div class="openui-callout openui-callout-warning">' + escapeHtml(errMsg) + "</div>";
    }
    return '<div class="openui-surface">' + renderNode(parsed.root) + "</div>";
  }

  return {
    escapeHtml: escapeHtml,
    extractProgramText: extractProgramText,
    parseOpenUILang: parseOpenUILang,
    renderOpenUIHtml: renderOpenUIHtml,
  };
});
