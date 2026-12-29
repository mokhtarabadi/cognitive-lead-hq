---
name: code-search
description: Mandatory workflow for exploring the codebase and gathering context for the Orchestrator.
---

# Code Search & Discovery Strategy

You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In relay mode (legacy `automatic` fails closed to `manual`) you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

**CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

## Runtime Surfaces (All Harnesses)

The same MCP tools are reachable across harnesses; use whichever surface the active runtime exposes:

- **Direct / Harness MCP tools** — `custom_context_get_directory_tree`, `custom_context_build_graph`, `custom_context_query_graph` (or via `call_mcp_tool` in Antigravity / `mcp_<server>_<tool>` in Gemini CLI).
- **Code Mode (`execute`, OpenCode)** — MCP servers are namespaced: `tools.custom_context.query_graph({ question, project_root })`. Inside the script call `search("graph")` (synchronous) to get exact tool paths and signatures before calling; never guess a path. `execute` has no filesystem, no imports, and no timers — every read goes through a tool.
- If a namespace is absent, the server is either `codemode: false` (use direct tools) or down (fall back to native `grep`/`glob`/`read` and say so in the report).

## Discovery Workflow (hybrid graph-vector, comment-aware, archive-aware)

0. **Memory before map.** Load the `project-memory` skill and check `.opencode/memory/index.md`, then `search_memory` for the domain. Standing constraints decide which files matter.

1. **Archive-aware graph build.** Build once per session with `custom_context_build_graph` (caps 600 files / 600 docs / 12000 nodes; task docs are lane-ordered so archive never hides active work). For large multi-stack repos, raise `max_files`/`max_docs`/`max_nodes` until the coverage line reads `complete` — 800/500/20000 is a proven setting for a Java/JS/TS Parse Server project. Rebuild when the coverage line says `truncated` or `STALE`; include `tasks/archive` explicitly when the question is about history. Archive is lane 4, not invisible. Schema 3 builds record `extractor` plus the tree-sitter runtime in graph `meta`, and the success line prints the extractor.

2. **Map the structure.** `custom_context_get_directory_tree` on the target (`.` for repo, depth 3 / 2000 entries; pass `max_depth`/`max_entries` for deeper). `custom_context_create_tree_report` only when Manager asks for a saved tree.

3. **Graph-vector hybrid.** Schema 3 builds are AST-first through `CONTEXT_GRAPH_EXTRACTOR=auto` (`tree-sitter` or `regex` forces a path) and emit `imports` edges tagged `EXTRACTED`: bare Python modules resolve to same-directory indexed files, and package-qualified Java/Kotlin imports resolve by unique path suffix. `.mts` and `.cts` TypeScript files map to the `typescript` AST grammar. Deterministic `custom_context_query_graph` (`bfs` 2-hop for "what connects to X", `dfs` 6-chain for "how X reaches Y"; `graph_path` to pin a build) reranks the top-30 lexical candidates with cached `fastembed` (`BAAI/bge-small-en-v1.5`, 384-d) fused via `vector.rrf_fuse(k=60)` in `mcp-context-server/server.py` (Chroma helpers remain optional in `mcp-context-server/vector.py`, not invoked at query time). Display-only comment nodes (`comment` kind, 80/50 caps, extension-gated) stay searchable as fallback when zero real code/file/section nodes match, and never displace real code symbol seeds (including legacy schema-3 nodes without `kind`, detected via `contains[INFERRED]`). Other graph tools: `explain_node` (ID or label), `shortest_path`, `god_nodes`, `graph_stats`.

4. **Verify every hit.** `explain_node` → `file:line`; quote it. Read at most the 2–3 files the graph pointed at.

5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

## Parallel Discovery

- Split independent scopes (e.g. one subagent per MCP server, one per feature slice) across up to four `subagent` calls only for a wide map. Reserve parallel subagents for genuinely wide multi-slice scopes—avoid subagent sprawl on focused lookups. Make every subagent prompt self-contained (exact paths, constraints, `#Lstart-end` output schema) — never rely on implicit chat history. Do not spawn four subagents just to `edit`-merge a small or medium scan; one batched `execute` script is the default fast path.
- Inside one `execute` script, run independent tool calls concurrently (`Promise.allSettled`) and return the composed result once.
- Serial scanning of unrelated directories is a performance bug, not thoroughness.

## Definition of Done (discovery)

- Every cited file path exists and the graph coverage line is not truncated, or the report states why it is.
- Each claim that matters carries `file:line` from `explain_node` or a read.
- At most 2–3 file bodies were read; the rest came from the graph or signatures.
- The hand-off artifact exists (or the relay-mode `context_paths` call returned).

## Choosing the Right Tool

| Question                                 | Tool                                                                  |
| ---------------------------------------- | --------------------------------------------------------------------- |
| Where is X defined / what does it touch? | `explain_node` (label or printed ID)                                  |
| What does this behaviour live in?        | `query_graph` with the domain words                                   |
| How do these two connect?                | `shortest_path`                                                       |
| What is the hub in this area?            | `god_nodes`                                                           |
| What is the shape of this module/folder? | `extract_signatures` (file or dir, inline)                            |
| What is the folder layout?               | `get_directory_tree` (depth-bounded)                                  |
| Exact literal / regex match              | native `grep`                                                         |
| Exact file body                          | `read` on the 2–3 narrowed files, or `read_source_files` for a report |

## Graph Contracts

- **IDs are round-trippable.** `sym:path#name`, `sec:path#slug`, `file:path` all work in `explain_node` and `shortest_path`. `explain_node({ label?, id?, node_id?, graph_path?, project_root? })` accepts exactly one of the three identifiers; distinct conflicting values return an error, ambiguous bare labels return `AMBIGUOUS`, and misses return a stable `No node matching`. Bare labels still work but can be ambiguous (`main` exists in several scripts); prefer the printed ID.
- **Build options:** `include`/`exclude` take glob lists on repo-relative paths; `max_files`, `max_docs`, `max_nodes` override the caps (600/600/12000 by default). Raise them when coverage reads `truncated`; a complete graph is the difference between a real miss and a cap artefact.
- **Schema 3:** AST-capable symbols with regex fallback, fixed bare and package-qualified `imports`, and cleaned comment/SQL edges. `graphify_version` in the envelope is legacy and stays `null`; read `meta.extractor` and `meta.tree_sitter` instead.
- **Imports edges:** `EXTRACTED` and only when the target is indexed. Bare Python names prefer the importer's directory; Java/Kotlin package names match a unique path suffix. Ambiguous suffixes emit no edge, so absence here is not proof that code is unused. External frameworks (`android.*`, `org.junit.*`) have no local target and correctly emit nothing.
- **Comment nodes:** display-only with INFERRED containment and no symbol-index entry, so prose cannot seed reference edges. Task/ADR mentions in comments still mint deliberate INFERRED `rationale_for` links to task files and decision sections. SQL table and `REFERENCES` regexes run only on `.sql` files.
- **Recency bias:** task documents are indexed lane-first (in-progress, qa, backlog, completed, archive) and newest id first, so a cap never hides the work you just did.
- **Ranking:** symbol nodes outweigh files, files outweigh prose sections on equal overlap; an exact label match always wins.
- **Freshness:** `graph_stats` names the first source modified after the build (`STALE: ...`), plus node/edge counts, schema version, and the `EXTRACTED/INFERRED/AMBIGUOUS` edge split. Rebuild rather than reusing a stale graph. A grant restore that rewrites task files also makes the graph `STALE` — rebuild before trusting a miss.
- **God nodes** are qualified as `name — path (weighted degree N)` and skip generic identifiers; two same-named functions in different files are distinguishable.

## Signature Contract

- One file or a directory (recursive, `.gitignore`-aware, up to 200 matching files).
- Returns the extracted text inline, capped by `max_chars` (clamped to 2000..60000, default 12000), plus the report path and truthful `Truncated` / `Original-Chars` / `Returned-Chars` / `Cap` fields.
- Tree-sitter AST for Python, JavaScript, TypeScript, Go, Java, Rust, Kotlin; regex fallback for others. The graph indexes SQL table declarations and foreign-key `REFERENCES` relationships; SQL files are graph-searchable even when signature extraction is limited.
- Markdown, HTML and JSON have no structural signatures: the tool says so explicitly instead of returning an empty success.
- Captures declarations and parameter lists; never bodies, comments, imports, or multi-line decorators.

## Failure Modes

| Symptom                          | Cause                                  | Move                                                               |
| -------------------------------- | -------------------------------------- | ------------------------------------------------------------------ |
| Tool absent from the catalog     | server is `codemode: false` or down    | call the direct tool, or fall back to native `grep`/`glob`/`read`  |
| Query returns nothing            | coverage truncated or graph stale      | read the coverage line, rebuild with higher caps or `include`      |
| No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
| `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
| Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
| Tool returned only a report path | `read_source_files` works that way     | relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

## Vertical Slicing Strategy

When the Orchestrator asks for one feature module (e.g. `packages/billing/`, `src/features/auth/`):

1. `get_directory_tree` on that directory only.
2. `build_graph` on that directory (scoped graph via `target_path`), or `query_graph` against the repo graph with the slice words, then `explain_node` for its entry points. Scoped graphs dedupe same-basename files across packages — prefer printed IDs over bare labels.
3. `extract_signatures` on the slice for the structural surface.
4. Trace local imports into shared packages and include their signatures.
5. Append `AGENTS.md`, `DESIGN.md`, and `docs/*.md` to the final report — mandatory core context.

## Workflow Triggers (Beyond Discovery)

| Workflow | Graph / AST Sequence |
| --- | --- |
| Debugging & execution chains | `build_graph` + `query_graph(mode="dfs")` + `shortest_path` + `explain_node` |
| Pre-edit caller & impact check | `explain_node` (printed ID) + `query_graph(mode="bfs")` |
| Test placement & regression scope | `get_directory_tree` + `explain_node` |
| Onboarding & architecture hubs | `get_directory_tree` + `build_graph` + `god_nodes` + `extract_signatures` |
| Frontend component/design extraction | `get_directory_tree` + `build_graph` + `query_graph` (React/Vue/Svelte, CSS selectors, HTML/XML IDs) |

## Why This Order Matters

Full-repo scans waste tokens and dilute signal. The graph answers "where" from an index that already carries file:line; signatures answer "what shape" without bodies; full reads answer "what exactly" for the few files that remain. Skipping straight to reads costs the most and grounds the Orchestrator least.
