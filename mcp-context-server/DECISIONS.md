# Architectural Decisions: mcp-context-server

## [2026-12-28] ADR-026: Archive fallback, moved-citation resolution, and windowed changelog scan in retrospective digest

- **Context:** `build_retrospective_digest` scanned only `tasks/completed/`. After Archive-on-Release the requested window collapsed to the few remaining completed files, stored `evidence_ref` values still cited pre-archive `tasks/completed/` paths, and `CHANGELOG.md` keyword hits included tasks outside the active session window.
- **Decision:** Keep the digest read-only. Fill a short completed window from the newest `tasks/archive/` IDs, preferring live completed files on duplicate IDs and refusing symlinks. Resolve missing `tasks/completed/` citations to a unique live archive file in memory before dedup, and leave unmatched refs unchanged. Bound changelog bullets to the scanned task-id window while keeping unnumbered `Unreleased` and headerless hits.
- **Consequences:** Retrospective windows stay full after archive moves, findings cite live archive paths, and out-of-window changelog bullets drop out. The 19-tool registry, `server.py` wrappers, and append-only JSONL log stay unchanged. Installed-copy sync and service restart remain outside workspace scope.
- **Rollback:** Revert `mcp-context-server/friction_sensor.py` and the new tests in `tests/test_friction_sensor.py`.

<!-- provenance: tasks/in-progress/524-fix-retrospective-digest-archive-fallback-and-windowing.md -->

## [2026-12-27] ADR-025: Pre-move validation and task-path remapping in `qa_transition`

- **Context:** `qa_transition` moved `tasks/in-progress/<name>.md` to `tasks/qa/<name>.md` and rewrote headers before validating or staging `modified_files`. When callers included the pre-move `task_file_path` in `modified_files` (as observed in Task 520) or passed a nonexistent path, `git add` failed after the file had already vanished from `tasks/in-progress/`, leaving a partial transition requiring manual recovery via `stage_and_inject_diff`.
- **Decision:** Add undecorated helper `_prepare_qa_modified_files(modified_files, workspace_root, src_resolved, dest_resolved)` above `@_project_tool` on `qa_transition` and invoke it alongside a pre-move `**File:**` / `BEGIN_GIT_DIFF` marker check BEFORE creating `tasks/qa/` or calling `git mv`. Reject empty, flag-like (`-...`), workspace-escaping, missing untracked paths, and untracked `.gitignore` entries via pre-move `git check-ignore` before any move; preserve legitimate tracked-file deletions via `git ls-files`; split already-staged deletions into a 4-tuple so paths found only by `git diff --cached --no-renames --name-only` are reported without being passed to `git add`; and strip/remap ONLY resolved matches of the active task file (`src_resolved` or `dest_resolved`) because `dest` is staged atomically after the move.
- **Consequences:** Passing `tasks/in-progress/<name>.md` inside `modified_files` succeeds atomically without error, unrelated missing task paths are never remapped, invalid paths abort cleanly with the active task untouched in `tasks/in-progress/`, and the 19-tool FastMCP registry pin remains intact. Syncing the installed copy under `~/.config/opencode/mcp-context-server/` and restarting `mcp-context.service` occurs outside workspace scope after closure.
- **Rollback:** Revert `_prepare_qa_modified_files`, the pre-move validation block in `mcp-context-server/server.py`, and the 9 total new tests in `tests/test_friction_sensor.py`.

## [2026-12-27] ADR-024: Passive friction sensor, retrospective digest, and Manager-gated HQ exporter

- **Context:** Retrospective review previously depended on manual scanning of closed tasks and changelog lines. Downstream projects also needed a gated path to export systemic findings without hardcoding an HQ repository slug or writing issue bodies through inline `--body`.
- **Decision:** Add stdlib-only `friction_sensor.py` and three `CustomContext` tools: `record_friction_event`, `build_retrospective_digest`, and `export_hq_sensor_issue`. Store JSONL under `tasks/.sessions/` with `0600` files, `O_NOFOLLOW`, and symlink refusal. Redact secrets, fingerprint findings, cap digests at 7, and require Manager approval, duplicate confirmation, workspace `--body-file`, a 2-issue retrospective cap, and a rolling 7-day UTC batch cap. Wire fail-soft hooks in `qa_transition` and `commit_and_clean_task`. The module never hardcodes an HQ repository slug.
- **Consequences:** Agents can record and digest friction without interrupting QA or closure. Export stays dry-run by default and fails closed without approval, evidence citation, or a valid target repository.
- **Rollback:** Remove `friction_sensor.py`, the three tools, and the two fail-soft hooks, then restore the previous 16-tool registry pin.

<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->

## [2026-12-19] ADR-023: Non-comment seed priority in query_graph and .mts/.cts AST parity

- **Context:** Live `query_graph` dogfooding on `mcp-context-server/` surfaced verbose Python comments indexed as `sym:` nodes (`contains[INFERRED]`) ahead of real code symbols (`build_graph`, `query_graph`, `explain_node`, `god_nodes`) because `_rank_graph_nodes` weighted every `sym:` node identically (`3`) and `_render_query_graph_result` fed comment nodes directly into the `fastembed` + `rrf_fuse` top-30 pool. Additionally, `_AST_LANG_IDS` in `graph.py` omitted TypeScript `.mts` and `.cts` extensions.
- **Decision:** Add `_comment_node_ids(data)` in `server.py` (preferring explicit `kind == "comment"` and falling back to legacy schema-3 `sym:` nodes with exclusively `INFERRED` `contains` edges), widen `_rank_graph_nodes` with trailing-optional `comment_ids` and a 6/4/2/1 weight hierarchy (real `sym:` / `file:` / `sec:` / `comment`, exact non-comment matches pinned first), and partition `primary_scored` from `comment_scored` in `_render_query_graph_result` so comments never displace real code seeds while comment-only queries still fall back cleanly (ADR-014 preserved). Add `".mts": "typescript"` and `".cts": "typescript"` to `_AST_LANG_IDS` in `graph.py`. Keep `GRAPH_SCHEMA_VERSION = 3` and keep older ADRs (including the historical duplicate `ADR-014`) untouched.
- **Consequences:** `query_graph` seeds real code symbols on both new and legacy schema-3 graphs without breaking comment-only fallback; `.mts`/`.cts` TypeScript files use the AST extractor cleanly. `README.md` is updated to reflect all 16 tools and the actual `fastembed` + `vector.rrf_fuse` runtime path.
- **Rollback:** Revert `_comment_node_ids`, `_rank_graph_nodes`, and the partition block in `server.py`, plus the `.mts`/`.cts` entries in `graph.py`. No graph file migration is required.

## [2026-11-23] ADR-015: Agent-addressed return text for the report tools

- **Context:** `read_source_files` and `create_tree_report` ended their success text with "Manager: You can now open ... or copy/paste it directly for the AI". Both consumers are autonomous agents that read the generated report with their own file tools; there is no human in the loop and no clipboard step. The wording misdescribed the real contract and instructed the consumer to do something it cannot do.
- **Decision:** Replace only the trailing paragraph with an agent-addressed pointer: `Context report written to <report>. Read it with your file tools to review the compiled codebase context.` and `Tree report written to <report>. Read it with your file tools to review the project tree.` Emoji prefixes, the metrics line, the report paths, the `\n\n` separator, and the tool signatures are unchanged. No shared helper is extracted: two call sites with different nouns do not satisfy the three-implementation rule, and a helper would exist only for the test's convenience.
- **Consequences:** Tool output now matches its real consumer, and the two retired sentinels are pinned repo-wide by `tests/test_agent_facing_tool_outputs.py` alongside a per-function pointer assertion. The deployed singleton keeps the old wording until a separate redeploy, which is out of scope here.
- **Rollback:** Restore the two trailing f-string lines in `server.py` and delete `tests/test_agent_facing_tool_outputs.py`; no data or schema change.

## [2026-11-02] ADR-014: Shared Regex Signature Fallback for Tree-sitter-less Envs

- **Context:** The oversize `read_source_files` path called `_extract_via_tree_sitter` only, so minimal installs carrying just the pinned runtime deps (no tree-sitter grammar packages) produced "No signatures extracted" instead of structural evidence. The module docstring already promised "regex fallback", and an equivalent fallback lived inline in `server._signature_block` where the oversize path could not reach it (server imports fsutil, not vice versa).
- **Decision:** New `_extract_via_regex` in `signatures.py` (stdlib `re`, keyword plus arrow patterns moved verbatim from `server.py`, 200-match cap mirroring the graph per-file symbol cap). `fsutil.process_source_file` chains tree-sitter then regex; `server._signature_block` delegates to the same helper with identical output. No new deps, no surface change.
- **Consequences:** Oversize reports attach signatures with or without tree-sitter; the pinned-env regression test passes; both callers share one pattern source.
- **Rollback:** Revert `signatures.py`, `fsutil.py`, `server.py` touchpoints; oversize path returns to tree-sitter-only.

## [2026-10-06] ADR-001: Initial Slice Baseline

- **Context:** Baseline documentation initialized via init-folder-docs.
- **Decision:** Adopting Living Folder Docs standard for this component.
- **Consequences:** All future structural or contract changes must be recorded here.
- **Rollback:** N/A (baseline adoption).

## [2026-10-09] ADR-002: Lite Knowledge-Graph (Graphify-inspired, stdlib-only)

- **Context:** Context reports were file dumps (trees/signatures/reads) with no cross-file links. Graphify shows queryable graphs beat grep; full port (Leiden, graspologic, networkx, HTML viz) is too heavy for the singleton MCP server.
- **Decision:** Add lite graph to `server.py`: `build_graph` (files + regex symbols, contains/imports EXTRACTED, references INFERRED), `query_graph` (token seeds + 2-hop), `explain_node`, `shortest_path` (BFS directed default), `god_nodes` (symbol degree rank), `graph_stats`; versioned `graph.json` (schema 1) + `graph_report_*.md` under `context-reports/`; fix `get_directory_tree` workspace-scoping bug (removed `Path(target_path)` overwrite).
- **Consequences:** Discovery/consumers prefer graph queries before raw reads; no new deps; caps keep single-threaded server safe.
- **Rollback:** Revert `server.py` graph block + docs; existing tree/read/signature tools unchanged.

## [2026-10-09] ADR-003: Unified Graph over Code, SQL, Markdown, Docs

- **Context:** Code-only graph could not answer feature questions end-to-end (backend, clients, docs, skills, prompts). Markdown corpus is 459 files; repo has zero SQL files but SQL support is required for target projects.
- **Decision:** Schema 2 in the same stdlib engine: Markdown file + heading-section nodes, `[text](./other.md)`/`[[wikilinks]]` as EXTRACTED references, doc-to-symbol INFERRED links (capped 40/doc), SQL CREATE TABLE/VIEW nodes with REFERENCES edges (dangling refs pruned), tokenizer splits snake_case/camelCase so natural words match symbols, undirected path renders `<--` on reverse hops.
- **Consequences:** One `build_graph` covers the stack; query/explain/path work across code and docs; caps hold (docs 300, 500 lines each, 60 sections each).
- **Rollback:** Revert graph block to schema 1 code-only; drop schema-2 tests.

## [2026-10-09] ADR-004: Client and UI Coverage in the Unified Graph

- **Context:** Feature queries (e.g. signup/registration) must resolve across backend, docs, and every client: Android Kotlin plus XML layouts, iOS Swift, Vue/React script symbols, HTML ids, Dart. Regex method patterns risk over-matching in Java/Dart.
- **Decision:** Extend the extractor by suffix family: Kotlin fun/class/object, Swift func plus class/struct/enum/protocol, Java methods/ctors with modifier guard, Dart members with keyword guard, Vue/Svelte/Astro/HTML script-block scan plus arrow components, HTML/XML element ids incl. android:id as view_id/element_id nodes; JVM dotted imports and Swift imports feed existing resolver (extended with .kt/.swift/.dart/.vue); R.id/getElementById uses and doc id-mentions link INFERRED; markup stays file_type code.
- **Consequences:** One query spans backend, mobile, frontend, markup, and docs; Java record types and section-level doc links remain gaps.
- **Rollback:** Revert extractor patterns; client files fall back to file-only nodes.

## [2026-10-09] ADR-005: Full Stack Coverage (Arrows, Prisma, ObjC, Config)

- **Context:** Probe of every skill-template stack family proved four gaps: React arrow components missed in JS/TS files, ObjC methods missed, `.prisma`/`.properties`/`.css` never collected, interface nodes mislabeled func.
- **Decision:** Arrow pattern runs in the generic JS/TS path with keyword-derived kinds (interface/enum/type/class/func); `.prisma` models/enums, ObjC `@implementation`/method patterns, `.properties` keys (config), `.css/.scss/.less` selectors (style); five new collected suffixes.
- **Consequences:** All thirteen stack skills resolve symbols; CSS stay edge-less style nodes and Java records stay unmatched (logged gaps).
- **Rollback:** Revert new patterns and suffixes; prior behavior returns.

## [2026-10-09] ADR-006: Precision Round (Full Scan, Vocab Hints, DFS, Rationale)

- **Context:** Live evaluation proved `def qa_transition` (server.py:2025) missing — the 2000-line head cuts big files. Graphify query.md adds vocab-constrained expansion, DFS mode, rationale nodes, noise filtering, budget notes.
- **Decision:** Full-file symbol scans (200/file cap bounds cost); zero-hit queries suggest closest vocabulary; query_graph gains mode bfs/dfs (depth 6); Task NNN/ADR-NNN code mentions become INFERRED rationale_for edges to task files/decision sections; god_nodes skips dunders plus run/json/post/data; truncation carries an explicit note.
- **Consequences:** No silent drops; dead ends guide vocabulary; rationale links bind code to prior decisions. Plain helpers must sit above `@_project_tool` — a decorator left above a helper silently registers it as a 15th tool (caught live via catalog change); registry test pins exactly 14 tools.
- **Rollback:** Restore the line head and drop new options.

## [2026-10-09] ADR-007: Context Server Modules plus Ruff Enforcement

- **Context:** server.py grew to 3189 lines single-file while the Brain side splits entrypoint plus stdlib-pure concern modules. No formatter was pinned (`formatter: true`); ruff/black absent from PATH.
- **Decision:** Mirror the brain layout: server.py owns the FastMCP app plus the 14 tool defs and re-exports everything (test/shim surface, monkeypatch-settable); fsutil, signatures, graph, gitops, bundle stay stdlib-pure with acyclic imports (graph→fsutil, bundle→gitops). Formatter is ruff 0.16.10 via pinned global install; opencode.json pins named map ruff-format on .py; ruff format applied repo-wide (13 files).
- **Consequences:** Same 14 tools, same behaviors, full suite green; global deploy copies all *.py.
- **Rollback:** Restore single server.py from git; remove new modules; revert opencode.json to `formatter: true`.

## [2026-10-10] ADR-009: Agent-Managed Unstage for Parallel Sessions (`unstage_files`)

- **Context:** `skip_add` covers the stage side, but an agent discovering foreign hunks in its staged diff had no MCP path to remove them — shell `git reset` works but bypasses tool governance, and `git add`/`commit`/`checkout` stay forbidden. Parallel tasks sharing files need a full agent-managed index round-trip.
- **Decision:** Add `unstage_files(files, project_root)` using `git restore --staged -- <files>`: index-only, worktree never touched, empty list rejected, reports remaining staged state. Canonical flow: `unstage_files` → hunk surgery (`git apply --cached`) → `stage_and_inject_diff(skip_add=True)`. Registry grows 14 → 15 tools; no new deps; systemd units unchanged (same entrypoint).
- **Consequences:** Agents isolate their own files without involving foreign ones; commit/checkout/push remain forbidden by construction and permission layer.
- **Rollback:** Remove the tool + tests; registry returns to 14.

## [2026-10-10] ADR-008: Index-Safe Staging Mode (`skip_add`)

- **Context:** `stage_and_inject_diff` ran bare `git add -- <files>` on every call, staging whole-file blobs and silently discarding hunk-level index surgery (`git apply --cached`) a parallel session performed on shared files (CHANGELOG.md, slice DECISIONS.md) — the staged diff, Brain-review block, and closure commit then carried foreign hunks (live reproduction in the linked issue).
- **Decision:** Add opt-in `skip_add: bool = False` to `stage_and_inject_diff`: when true, skip the `git add` step entirely and only extract + inject (caller owns the whole index, task file included). On the default path, snapshot `git diff --cached --name-only` for the listed files before adding and append a warning naming files with pre-existing staged state. Document the whole-file contract in the tool docstring. `qa_transition` shares the pattern but its `git mv` interplay is out of scope (follow-up).
- **Consequences:** Index-safe flows sequence hunk surgery before the call with `skip_add=True`; default callers get a loud warning instead of silent overwrite. Signature change is trailing-optional, fully backwards compatible.
- **Rollback:** Revert `server.py` + tests; redeploy singleton.

## [2026-10-19] ADR-010: Bundle Hardening (ID Retry, Rollback, Validation)

- **Context:** Audit of `bundle_tasks` found data-loss defects: stale META body after ID retry, lossy rollback (hardcoded backlog origin, guessed headers, swallowed errors), duplicate-vs-missing conflation, non-atomic create, dead collision check, silent input dedup, extractor dead branch, checksum length gate, single-word status regex.
- **Decision:** Rebuild META body after final ID allocation with atomic exclusive-create-plus-write; rollback restores byte-identical originals to recorded origins via `_git_mv_or_fallback` with surfaced errors; `_locate_task_file` returns distinct ok/duplicate/archived/missing states; `_next_id_collision` checks padded and bare spellings; requests enforce 2-6 tasks with explicit duplicate-input errors; extractor preserves blank-line paragraphs and strips nested boxes; checksum covers all non-empty criteria; status replacement spans the full line with Created-aligned datetime.
- **Consequences:** Same tool surface, stricter errors, 11 new tests (red-proof first) green alongside the 7 baseline tests.
- **Rollback:** Revert `server.py`, `gitops.py`, `bundle.py` touchpoints + tests; prior behavior returns.

## [2026-10-25] ADR-011: META Lint Parity and Provenance Preservation

- **Context:** A bundle of two telegram-sourced tasks produced a META that failed `lint_task_file` on write and lost the sources' `## Original Message (Persian)`, `## English Translation`, `## Refactored Prompt` and `## Relevant Code Context`. Three separate mismatches between writer and validator: `_build_meta_content` emitted only the `**Supersedes:**` metadata line where `_check_bundle_meta_structure` requires a non-empty `## Supersedes` section; the per-source extraction copied only Goal/AC/TODOs/Risk/Manager's Notes/Blueprint, so provenance sections vanished from the working file (archive only); and the dry-run "required sections" gate omitted `## Supersedes` and `## Bundled Checklist`, so the preview certified files the linter rejects.
- **Decision:** `_build_meta_content` now writes a `## Supersedes` section naming every source id and title plus the all-or-nothing rule, and copies every unrecognised `## ` section of each source verbatim into that source's block via `_extract_preserved_sections`, guarded by an explicit `_STRUCTURAL_SECTIONS` deny-list (Goal, AC, TODOs, Risk, Manager's Notes, Blueprint Reference, Definition of Done, Execution Log, Git Diff, and the META's own sections). The dry-run required list gains both linter sections. `Verification Evidence` is deliberately preserved per source because test commands differ between bundled tasks.
- **Consequences:** A freshly bundled META passes the real linter with no hand edit; telegram provenance survives in the working file; source blocks grow by the preserved sections, which is the intended cost. One new parity test imports the live linter function, so a future divergence between the two servers fails the suite.
- **Rollback:** Revert `bundle.py` (section writer + extractor), the `server.py` required list, and the four new tests; METAs return to needing manual patching.

## [2026-10-25] ADR-012: The lane transitions stamp their own time

- **Context:** the planner can only measure a task if someone records when it entered each lane, and every candidate writer other than the transition itself (a hook, a shell `date`, a manual edit) is either unreliable or forgettable. `qa_transition` and `commit_and_clean_task` are the only code that moves a task into `tasks/qa/` and closes it.
- **Decision:** `gitops.stamp_task_header(path, field)` writes `**Submitted:**` / `**Finished:**` as ISO-8601 UTC, inserted after `**Status:**`, and only when the field is absent. Both tools call it at the moment of the move, so the stamp cannot drift from the transition.
- **Consequences:** durations are measured at the source, re-transitions cannot overwrite a real start, and a failed stamp is harmless (the header update is already best-effort; the move is what matters). The planner reads the same lines and never writes them, keeping one writer per stamp.
- **Rollback:** remove the two calls and the helper; the header lines become inert and the planner reports `null` durations.

## [2026-10-27] ADR-013: Graph coverage honesty and search ergonomics

- **Context:** A smoke test over this repo found the graph indexing 345 of 587 files without saying so, and the missing set included the three most recent task files because docs were ordered `(depth, path)` and cut at 300. The graph printed IDs (`sym:path#name`) that `explain_node` and `shortest_path` rejected, ranked prose sections above the symbol on natural queries, listed generic hubs from inline JS (`output`, `system-prompt`), and `extract_signatures` returned only a report path while the code-search skill forbade reading generated reports.
- **Decision:** Raise the defaults to 600 files / 600 docs / 12000 nodes and make every cap overridable (`include`/`exclude` globs, `max_files`/`max_docs`/`max_nodes`). Persist coverage metadata (scanned, indexed, caps, truncation flags, source list) in the graph envelope. Order task docs lane-first and newest-id-first so caps cannot hide recent work. Print a coverage line plus a `STALE` verdict on `graph_stats` and `query_graph`. Resolve printed IDs first in `_find_graph_nodes`. Weight seed scores by node kind (symbol 3, file 2, section 1) with an exact-match bonus. Use confidence-weighted degree in `god_nodes`, qualify labels with the file and extend the generic-name noise set. `extract_signatures` accepts a directory, returns its text inline, caps at `max_chars`, and reports unsupported formats explicitly. `get_directory_tree`/`create_tree_report` expose `max_depth`/`max_entries`.
- **Consequences:** Absence in a query is now qualified by a coverage line instead of being read as truth; a stale graph is visible; the newest work is always indexed; graph IDs are usable in follow-up calls. `STALE` covers modifications to indexed sources only: a newly added file is picked up by a rebuild, never by the staleness check, and the coverage line always describes the last build. Build time on this repo stayed about 3.3s for 7,582 nodes after the cap raise, and the larger graph is still deterministic.
- **Rollback:** Restore the previous constants, drop the metadata and coverage lines, and revert the tool signatures; graphs rebuild from source.

## [2026-11-12] ADR-014: Lean hybrid graph with comment nodes and fastembed sidecar

- **Context:** The deterministic graph missed docs/tasks/archive/comments when the <80 filter dropped them, and no vector fallback existed for semantic queries across five surface types.
- **Decision:** Keep the graph primary; add a dedicated comment/docstring extractor (`comment` kind, 80/50 caps, markdown-gated) and an optional fastembed+Chroma sidecar (`BAAI/bge-small-en-v1.5` 384-d, 512/50, Chroma in-memory) fused via RRF k=60 between `scored.sort` and `seeds`. Cached TextEmbedding model, top-30 cap, absolute-then-relative vector import, and stderr logging on failure prevent hot-loop instantiation.
- **Consequences:** Hybrid returns docs/tasks/archive/comments while personas stay intact (graph still primary, vector is fallback). Caps keep memory bounded (2000 chunks) and sibling docs pointer preserves context.
- **Rollback:** Remove `vector.py` and its pyproject deps, revert graph comment extractor, and drop the hybrid splice — rebuild stays deterministic. Vector emits `Sibling docs: mcp-context-server/README.md, DECISIONS.md` and chunk caps live alongside graph comment limits.

## [2026-11-29] ADR-016: Custom-context tool contract hardening

- **Context:** Four reported defects shared one MCP tool surface: registration-only callbacks such as `Parse.Cloud.define('getAiPersonaStats', ...)` were invisible to the graph because extractors only recognized declarations; `explain_node` rejected the printed IDs the code-search skill told agents to pass; `extract_signatures` rejected the documented `path` argument and reported truncation only as prose; and `stage_and_inject_diff` injected rendered diff lines with trailing whitespace, so `git diff --check` failed after staging. The `assistant` skill contract also required agents to guess between `file_path` and `path`. ADR-014 is already duplicated in this file (kept intact); `skip_add` remains pinned by ADR-008 and printed-ID resolution by ADR-013.
- **Decision:** Extract `Parse.Cloud.define` and `Parse.Cloud.job` first string-literal arguments as `sym:<file>#<name>` nodes at the registration line, with dynamic names emitting nothing. The same bounded extractor covers the top named serverless/BaaS registration styles found in the 2026 comparison landscape: Firebase Functions v1 (`exports.<name> = functions...`) and v2 (`export const <name> = onRequest/onCall/onSchedule/onDocument*/onMessagePublished/onObject*`), AWS Lambda CommonJS (`exports.handler = async ...`) and Convex (`export const <name> = query/mutation/action/...`). Anonymous default-export handlers (Supabase Edge Functions, Appwrite, Cloudflare Workers) are deliberately out of scope: they expose no stable symbol name and would require guessing from the directory, so they remain file-level nodes and the gap is documented. Route `query_graph` lexical scoring through `_rank_graph_nodes` so an exact label or ID outranks token-overlap seeds. Accept `label`, `id` and `node_id` in `explain_node` with explicit conflict errors when the supplied values differ, an `AMBIGUOUS` result for multi-match labels, and a stable no-match message. Keep `file_path` canonical in `extract_signatures` with `path` as an alias, a 2000..60000 cap clamp, and `Truncated` / `Original-Chars` / `Returned-Chars` / `Cap` in the success line. Normalize trailing spaces and tabs only in the rendered diff block of both `stage_and_inject_diff` and `qa_transition`, never in source blobs or the index, and leave `skip_add` semantics unchanged. Both `code-search` skill copies are updated identically.
- **Consequences:** Registration callbacks are first-class, round-trippable symbols; tool schemas now match the documented contracts; `Returned-Chars` counts the capped body and never exceeds `Cap`, and the truncation notice is reported separately; injected diffs pass `git diff --check` and `git diff --cached --check`. The named-factory form is export-required so a local `const` cannot masquerade as a deployed function, and CommonJS exports only match function-like right-hand sides. `qa_transition` still restages the task file after injection by design, which keeps its header and diff aligned. The ADR-014 duplication remains as historical debt; no older ADR or CHANGELOG header was rewritten.
- **Rollback:** Revert the registration extractor, `_rank_graph_nodes`, the two widened tool signatures, and `_clean_diff_for_injection`; restore the skill copies and slice docs. Graph JSON rebuilds from source and no data migration is needed.

## [2026-12-01] ADR-017: AST-capable extraction with indexed-only imports and comment hygiene

- **Context:** Read-only probes found two structural deficits in the lite graph. Bare Python module imports were rejected before resolution by an early return in `_resolve_import_to_rel`, so all 21 persisted graphs contained zero `imports` links despite the link builder emitting them. Comment and docstring nodes dominated the largest graph at 1,221 nodes and could seed reference edges, while the regex extractor missed Java records, package-private Java methods, Rust `pub fn` and anonymous default exports. A comparative reading of Graphify v8 confirmed tree-sitter AST extraction with lazy per-language grammars as the upstream approach.
- **Decision:** Add a dispatcher in `graph.py` selecting `auto`, `tree-sitter` or `regex` through `CONTEXT_GRAPH_EXTRACTOR`. The AST path reuses the lazy grammar loader in `signatures.py`, walks declarations for Python, Java, Rust, JavaScript/TypeScript, Go and Kotlin, and keeps regex-only display nodes such as comments and markup ids; a missing grammar or parse falls back to regex for that file. Bare module names now enter candidate resolution with same-directory preference and emit a link only when the target is indexed. Comment nodes remain for display with INFERRED containment and are excluded from the symbol index; call and id scans use a masked view, while Task/ADR rationale links from comments remain deliberate. SQL table and REFERENCES regexes run only on real SQL suffixes. Bump `GRAPH_SCHEMA_VERSION` to 3 and record extractor and grammar runtime in graph `meta`. Keep the six public graph tool signatures unchanged and do not duplicate existing grammar declarations.
- **Consequences:** Symbol extraction now closes the measured AST gaps without an LLM call, and `imports` links exist when a local candidate is indexed. Old graphs remain readable, but a rebuild is required to gain schema 3 metadata and the new edges. Existing tests that asserted schema 2 were updated to schema 3, and a pre-existing zero-hit query defect was corrected by skipping vector sampling when lexical scoring is empty. All 108 tests in the two graph-related suites pass.
- **Rollback:** Set `CONTEXT_GRAPH_EXTRACTOR=regex`, revert `GRAPH_SCHEMA_VERSION` to 2, restore the early return in `_resolve_import_to_rel` and drop the masked-scan view. No stored graph file is deleted; rebuilding from source restores the previous graph shape.

## [2026-12-01] ADR-018: Package-suffix import resolution and scaled graph search

- **Context:** After global sync and restart, a scaled build of a Parse Server/Android project indexed 557 files and 324 docs but produced zero `imports` links, while a Python project produced 128. Java imports are package-qualified (`com.dumble.xcodedevelopers.Parse.ParseApiClient`) whereas indexed rel paths are repo-relative with a source root prefix (`app/src/main/java/com/dumble/.../ParseApiClient.java`). `_resolve_import_to_rel` only tried exact candidate strings, so every package import missed.
- **Decision:** Build a suffix index over indexed rel paths once per graph build and pass it to `_resolve_import_to_rel`. For non-relative imports, resolve a unique suffix match with the declared language extension. Ambiguous suffixes and external packages emit no edge rather than guessing. Keep same-directory preference and indexed-only emission unchanged. Raise the graph caps for large multi-stack projects and teach the `code-search` skill (both copies) the schema 3 extractor flag, imports semantics, comment and SQL contracts, and cap escalation.
- **Consequences:** The same project now emits 386 `imports` links on a full build; the HQ project builds 11,206 nodes and 20,015 links with complete coverage at scaled caps. Old graphs stay readable; a rebuild is needed to gain the new edges. No new dependency and no change to the six public graph tool signatures.
- **Rollback:** Remove the suffix index and the optional resolver argument; restore exact-candidate resolution only. The graph rebuilds from source and no stored file is deleted.

<!-- provenance: tasks/in-progress/450-dual-mode-code-switch-hands-and-mcp-fixes.md -->

## [2026-12-07] ADR-019: Source line ranges and explicit skip flags

- **Context:** `read_source_files` could only read whole files, and its skip count came from a substring scan for `> Skipped:` across the rendered body. A file whose content contained that literal was falsely counted as skipped, and `#L` ranges were unsupported in this server even though the Brain bridge already used them.
- **Decision:** Add `_split_source_line_range` in `fsutil.py` for trailing `#L` suffixes and `process_source_file_with_status`, which returns `(rendered, was_skipped)` and slices inclusive 1-based ranges with original line numbers. `read_source_files` keys entries by `(resolved_path, line_range)`, converts malformed suffixes into explicit skipped blocks, and increments skips from the renderer's flag. `process_source_file` delegates for backward compatibility.
- **Consequences:** Distinct ranges of one file can appear in a single report; malformed ranges no longer fail the whole batch with "No files found"; bodies containing skip-marker text are counted as processed. The agent-addressed return string and the 16-tool registry are unchanged.
- **Rollback:** Restore `process_source_file` as the sole renderer and the substring-based skip count in `read_source_files`; remove the range parser and range-keyed entries. No stored artifacts are deleted.

<!-- provenance: tasks/in-progress/453-manual-mode-single-file-discovery-and-concise-handoff.md -->

## [2026-12-08] ADR-020: One-file discovery bundle for the external Brain

- **Context:** Manual Mode's external Brain has no filesystem access, so a `Context-Paths` manifest without file bodies is unusable. Discovery scattered notes, tree, graph, signatures, and source slices across several `context-reports/` files and made the Hands print a verbose manifest the Manager had to ferry.
- **Decision:** Extend `read_source_files` with `notes`, `tree_path`, `tree_depth`, `graph_questions`, `signature_paths`, and `output_name`, compiling all sections into ONE `.md` file. Extract `_render_query_graph_result` and `_render_god_nodes_result` as plain helpers so the bundled graph text is byte-identical to the standalone tools and no graph report is written. Build graph data in memory and normalize its `meta` into the `graph` envelope key so coverage stays honest. Validate `output_name` as a plain filename before any work. Keep every other tool signature, the agent-addressed return text, and the tool registry unchanged.
- **Consequences:** Manual discovery hands the external Brain one self-contained file and a one-line path reply. Automatic Mode keeps `Context-Paths` and `Context-Map` untouched. Regression tests pin single-file output, traversal rejection, notes/tree-only reports, and prompt-sync parity.
- **Rollback:** Revert the two helper extractions and the `read_source_files` body, restore the fragment and agent wording, regenerate the prompt, and drop the new tests. No stored graph or report is deleted.

## [2026-12-14] ADR-021: Regex fallback parity for Rust fn, Java record, and package-private Java methods

- **Context:** When `tree-sitter` is absent in minimal runtime or `uv run` test environments, `mcp-context-server/graph.py` falls back to regex symbol extraction, which previously missed Rust `fn`/`pub fn`, Java `record`, and package-private or single-line inline Java methods.
- **Decision:** Extend `_GRAPH_SYMBOL_RE` with `fn`/`pub(...)` prefixes, add `record` to `_GRAPH_TYPE_RE`, add `_GRAPH_JAVA_PKG_METHOD_RE`, and inspect inline `{ ... }` bodies on `.java` type lines in `_extract_graph_symbols_regex`.
- **Consequences:** Both AST and regex fallback paths extract Rust functions, Java records, and package-private Java methods consistently without requiring `tree-sitter` at test runtime.
- **Rollback:** Revert the regex updates in `mcp-context-server/graph.py` (`_GRAPH_SYMBOL_RE`, `_GRAPH_TYPE_RE`, `_GRAPH_JAVA_PKG_METHOD_RE`, and `_extract_graph_symbols_regex`).

## [2026-12-14] ADR-022: JS/TS serverless registration parity in AST graph extraction

- **Context:** `_extract_graph_symbols` filtered out `regex_symbols` whose kind was in `_AST_DECL_KINDS` whenever `tree-sitter` returned a non-`None` list, dropping serverless/BaaS registrations (`Parse.Cloud.define`/`job`, Firebase `onRequest`, AWS Lambda `exports.handler`, Convex `query`/`mutation`/`action`) in JS/TS files because tree-sitter does not treat `exports.<name>` or `call_expression` registrations as declarations.
- **Decision:** Extract `_extract_js_registration_symbol(line)` in `mcp-context-server/graph.py` and invoke it from both `_scan_js_like_symbols` (regex path) and `_extract_graph_symbols_ast` (AST path for `javascript`, `typescript`, `tsx`).
- **Consequences:** Both AST and regex graph extractors emit `sym:<file>#<name>` nodes for named JS/TS serverless registrations consistently, resolving the two failures in `tests/test_439_meta_contract.py`.
- **Rollback:** Remove the JS/TS registration loop from `_extract_graph_symbols_ast` in `mcp-context-server/graph.py`.
