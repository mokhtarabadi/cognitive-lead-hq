# Slice: mcp-context-server

## Duties

Custom-context MCP daemon: directory trees, source reads, signature extraction, lite knowledge-graph (build/query/explain/path/god-nodes/stats with versioned graph.json), diff staging/injection (`stage_and_inject_diff`), task commit/clean, and meta-task bundling (`bundle_tasks`).

## Files

- `server.py` — Entrypoint: FastMCP app, fallback framework, the 14 tool defs, `__main__`; re-exports every helper (test/shim surface).
- `fsutil.py` — Gitignore filtering, trees, source reads, report writes.
- `signatures.py` — Tree-sitter signature extraction with regex fallback.
- `graph.py` — Knowledge-graph constants, parsers, build and query primitives.
- `gitops.py` — Repo roots, commit gates, task discovery, archive patching.
- `bundle.py` — Meta-task content builder.
- `pyproject.toml` / `uv.lock` — Runtime deps (`pathspec`, `mcp[cli]`) and lockfile.

## Key Risks & Invariants

- ZAC enforcement point: staging goes through `stage_and_inject_diff`; never `git commit` directly.
- Path confinement: all scans stay inside project root; vendor dirs excluded.
- Bundle lifecycle (META + supersede/archive) is the only writer of `tasks/archive/` moves.
- Graph lite: deterministic build with a stdlib regex path and an opt-in tree-sitter AST path (files + symbols, contains/imports EXTRACTED, references INFERRED); caps files 600 / docs 600 / nodes 12000, all overridable per build; reports under `context-reports/` (gitignored).
- Graph unified (schema 3): same engine plus Markdown docs (file + heading-section nodes, md-link/[[wiki]] references edges, doc-to-symbol INFERRED links), SQL tables/views with REFERENCES edges, natural-word tokenizer (snake_case/camelCase split).
- Graph extractor contract: `CONTEXT_GRAPH_EXTRACTOR` selects `auto` (default), `tree-sitter` or `regex`. The AST path loads grammars lazily through `signatures.py` and falls back to regex per language when a grammar or parse is unavailable; no LLM call occurs on any path. Grammar declarations already live in `pyproject.toml` and the PEP 723 block and are not duplicated. Schema 3 records extractor and grammar runtime in graph `meta`; older graphs stay readable.
- Graph bare imports: module names without dots or slashes now enter candidate resolution, preferring the importing file's directory. A link is emitted only when a candidate exists in the indexed set, so `import os` mints no edge. `imports` links remain EXTRACTED. Package-qualified Java/Kotlin imports (`com.acme.app.Foo`) resolve by unique path suffix against indexed rel paths, so source roots (`app/src/main/java/`) do not have to match the package prefix; ambiguous suffixes and external packages emit nothing.
- Graph comment and SQL hygiene: `comment` nodes stay for display with INFERRED containment and are excluded from the symbol index, so prose cannot seed reference edges. Task/ADR rationale links from comments remain deliberate. SQL table and REFERENCES regexes run only on `.sql` files, and dangling references are pruned.
- Graph coverage honesty: every build stores scanned/indexed counts, caps, truncation reasons and source paths in the graph envelope; `graph_stats` and `query_graph` print one coverage line, and a source modified after the build is reported as `STALE`. `STALE` covers modifications to indexed sources only — a newly added file is picked up by a rebuild, not by this check, and the coverage line always reports the counts of the last build. Task docs are ordered lane-first and newest-id-first, so a cap cannot hide recent work.
- Graph IDs round-trip: `explain_node` and `shortest_path` accept `sym:path#name`, `sec:path#slug` and `file:path` exactly as the graph prints them; bare labels remain supported but ambiguous names (`main`) need the ID. `explain_node` accepts exactly one of `label`, `id` or `node_id`; distinct conflicting values return an explicit error, ambiguity returns `AMBIGUOUS`, and a miss returns a stable `No node matching` message.
- Graph ranking and hubs: symbols outweigh files outweigh sections on equal overlap; an exact label or ID always outranks token-overlap seeds even when another node touches more tokens; `god_nodes` uses confidence-weighted degree with qualified labels (`name — path`) and generic-name noise removed.
- Graph registration symbols: `Parse.Cloud.define('name', ...)` and `Parse.Cloud.job('name', ...)` mint `sym:<file>#<name>` nodes at the registration line; dynamic first arguments produce no symbol. The same extractor recognizes the top named serverless/BaaS styles — Firebase Functions v1 (`exports.name = functions.https.onRequest(...)`) and v2 (`export const name = onRequest/onCall/onSchedule/onDocument*/onMessagePublished/onObject*`), AWS Lambda CommonJS handlers (`exports.handler = async (...) =>`), and Convex server functions (`export const name = query/mutation/action/...`). This is export-required: a local `const name = query(...)` is not a deployment symbol. Anonymous default-export handlers (Supabase Edge Functions `export default { fetch }`, `Deno.serve`, Appwrite, Cloudflare Workers) stay file-level nodes because they expose no stable symbol name; document that gap rather than inventing one.
- Signature extraction contract: `extract_signatures` keeps `file_path` canonical and accepts `path` as an alias; two distinct values are a conflict error. `max_chars` clamps to 2000..60000 (default 12000) and the success line reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap` truthfully; `Returned-Chars` counts the capped body only and never exceeds `Cap`. Directory recursion stays capped at 200 files and the report is always written under `context-reports/`.
- Diff injection hygiene: `stage_and_inject_diff` and `qa_transition` strip trailing spaces and tabs from the rendered `Factual Git Diff` only; source blobs, the index, and `skip_add` semantics are untouched.
- Graph clients (310): Kotlin fun/class/object, Swift func/types, Java methods/ctors, Dart members, Vue/Svelte script symbols, HTML/XML element ids incl. android:id; JVM/Swift imports; R.id/getElementById and doc id-mention links.
- Graph stacks (311): arrow components in all JS/TS suffixes, Prisma models/enums, ObjC methods, properties keys, CSS selectors; correct interface/type/enum kinds.
- Hybrid RAG (397): comment/docstring nodes (`comment` kind, 80/50 caps, markdown-gated), archive-aware ordering, plus optional fastembed+Chroma vector sidecar (`BAAI/bge-small-en-v1.5` 384-d, 512/50) fused via RRF k=60 between `scored.sort` and `seeds`; deterministic graph remains primary, vector is fallback.
- Graph precision (312): full-file scans, vocab hints, DFS mode, Task/ADR rationale links, god-node noise filter, truncation note.
- Staging index-safety: `stage_and_inject_diff` stages whole-file blobs; `skip_add=True` skips `git add` and only extracts + injects for self-managed hunk-level index surgery; default path warns naming files with pre-existing staged hunks.
- Parallel isolation: `unstage_files` removes listed files from the index without touching the worktree — the agent-managed unstage path for shared-file parallel sessions (no commit, no checkout, no push; ZAC holds).
- Task timing: `sync_task_times` stamps a missing `Started` (in `in-progress`) or `Submitted` (in `qa`) for tasks already sitting in a lane, which is what a hand-moved task needs. It refuses the `completed` lane on purpose — stamping `Finished` at call time on an old closed task would fabricate a duration. The start comes from git history then the file mtime, never from an invented "now"; when neither can answer the file is reported as skipped.
- Tool-output contract: `read_source_files` and `create_tree_report` address the calling agent, never a human Manager. Their return text points at the generated report and carries no copy/paste-for-the-AI instruction; both properties are pinned by `tests/test_agent_facing_tool_outputs.py`.
- Line-range reads: a source path may end in `#L<start>-<end>`, `#L<start>-`, or `#L<line>`; rendering keeps original 1-based line numbers. Malformed `#L` suffixes produce an explicit skipped block instead of a batch failure.
- Skip accounting: `process_source_file_with_status` returns an explicit skip flag, so a body containing the literal `> Skipped:` is processed, not counted as skipped. `process_source_file` still delegates to it for full-file callers.
