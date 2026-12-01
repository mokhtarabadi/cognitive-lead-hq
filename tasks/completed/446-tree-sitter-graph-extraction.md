# Task 446: Tree-sitter AST graph extraction with import and comment-noise fixes

**File:** `tasks/qa/446-tree-sitter-graph-extraction.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-01T11:56:10Z
**Started:** 2026-12-01T10:59:51Z
**Estimate:** 6h
**Milestone:** graph-precision

## Goal

Add tree-sitter AST extraction to the custom-context graph while fixing bare-module import resolution and comment-derived edge noise, preserving the existing stdlib fallback and all current tool contracts.

## Manager's Notes

- Manager selected "Add tree-sitter AST extraction" with a backlog task file on 2026-12-01.
- Manager note, verbatim: "fix imports and comment noises too, lock autopilot mode on".
- Mode: **AUTOPILOCKED** from this task forward. Supervised plan approval still applies before implementation code.
- Scope boundary: Graphify parity is limited to AST extraction plus the two named fixes. Leiden communities, `graph.html`, media ingestion, and semantic passes are explicitly OUT OF SCOPE.
- Skills loaded: `prompt-refactor`, `kanban-lifecycle`, `testing-verification`, `sop-maintenance`, `python-fastapi` (discipline fallback only).
- Binding fallback for stack skill: repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `pyproject.toml`, `package.json`, `build.gradle.kts`, `vite.config.*`, `nest-cli.json`; matched skills list `[python-fastapi]`; reason phrase "no matching Python MCP server stack skill; FastAPI/Pydantic gate does not apply, discipline only".
- Measured baseline from read-only research: 286 AST definitions in eight key Python files, all found by the current regex with exact lines; 20 imports parsed and 0 resolved per file; 0 `imports` links in all 21 persisted graphs; 1,221 comment nodes in the largest graph.
- Known regex gaps to close where tree-sitter applies: Java records, package-private Java methods, Rust `pub fn`, anonymous default exports, multiline declarations, overloaded method dedup, SQL references inside string literals.

## Local TODOs

- [x] Step 1: lane check and micro-list
- [x] Step 2: write RED tests in `tests/test_graph_tree_sitter.py`
- [x] Step 3: run RED tests and record failures
- [x] Step 4: bare-import fix and schema bump in `graph.py`
- [x] Step 5: SQL guard in `graph.py`
- [x] Step 6: comment-noise filter in `graph.py`
- [x] Step 7: AST dispatcher in `graph.py`
- [x] Step 8: preserve `server.py` tool contracts
- [x] Step 9: full GREEN test run
- [x] Step 10: docs and `CHANGELOG.md`
- [x] Step 11: strict tooling gate and evidence
- [x] Step 12: task hygiene, lint, QA transition

## Acceptance Criteria

- [x] AC1: tree-sitter extracts symbols from supported languages with no LLM calls, and the regex path remains selectable as a fallback
- [x] AC2: Python AST-equivalent symbols in the eight measured files remain complete with correct source locations
- [x] AC3: Java records, package-private Java methods and Rust `pub fn` produce AST symbols; anonymous default exports stay file-level by the recorded decision
- [x] AC4: bare Python module imports resolve to indexed files where a candidate exists, and persisted graphs contain `imports` links
- [x] AC5: comment-derived nodes and edges are not emitted as `EXTRACTED`, and SQL text inside string literals does not mint reference edges
- [x] AC6: existing `build_graph`, `query_graph`, `explain_node`, `shortest_path`, `god_nodes`, and `graph_stats` contracts remain unchanged
- [x] AC7: no new dependency was added; the existing tree-sitter declarations stay inside `mcp-context-server` and do not enter the Brain bridge or other stdlib-only servers
- [x] AC8: sibling `README.md` and a dated `DECISIONS.md` ADR record the new extraction contract and rollback
- [x] AC9: new and existing tests pass with a recorded `rtk test` command and exit code 0

## Verification Evidence

- **RED command:** `rtk test uv run --project mcp-context-server --with pytest --with pyyaml python -m pytest tests/test_graph_tree_sitter.py -q` | Expected: 7 documented failures | Actual: 7 failed, 5 passed | Exit 1.
- **Test command:** `rtk test uv run --project mcp-context-server --with pytest --with pyyaml --with mcp --with starlette python -m pytest tests/test_graph_tree_sitter.py tests/test_mcp_servers.py -q`
- **Expected result:** all graph and MCP server tests pass, exit code 0
- **Actual result:** 108 passed, 174 warnings in 20.65s
- **Exit code:** 0
- **Format gate:** `uvx ruff@0.16.8 format --check mcp-context-server/graph.py mcp-context-server/server.py tests/test_graph_tree_sitter.py tests/test_mcp_servers.py` → `4 files already formatted`, exit 0.
- **Lint gate:** `uvx ruff@0.16.8 check mcp-context-server/graph.py` → `Found 8 errors`, exit 1, identical to the HEAD baseline of 8 (six pre-existing BLE001 plus one I001 and one PIE810); no new violation introduced. `mcp-context-server/server.py` remains at its baseline 122. `tests/test_graph_tree_sitter.py` → `All checks passed!`, exit 0.
- **Typecheck/static/security/build gates:** skipped. Reason: this repository is documentation and harness code; no `mypy`, `basedpyright`, `semgrep` or build configuration exists for this slice, and the discipline fallback skill is explicitly non-applicable for FastAPI gates.
- **Stack-skill fallback record:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `pyproject.toml`, `package.json`, `build.gradle.kts`, `vite.config.*`, `nest-cli.json`; matched skills list `[python-fastapi]`; reason phrase "no matching Python MCP server stack skill; FastAPI Pydantic gate does not apply, discipline only".
- **Parity check:** `CONTEXT_GRAPH_EXTRACTOR=auto uv run --project mcp-context-server python /tmp/opencode/regex_vs_ast_fresh.py` → 291 AST definitions across eight key files, 576 regex symbols, 0 AST names missed, exit 0.
- **Baseline note:** before edits, `tests/test_mcp_servers.py` had one unrelated failing vocab-hint test. The zero-hit vector fix in `server.py` resolved it; no test was deleted or weakened. Two schema assertions were updated from 2 to 3 because the approved plan mandates the bump.
- **Hotfix tests:** `rtk test uv run --project mcp-context-server --with pytest --with pyyaml python -m pytest tests/test_graph_tree_sitter.py -k hotfix -q` → 5 passed, 12 deselected, exit 0.
- **Hotfix full suite:** `rtk test uv run --project mcp-context-server --with pytest --with pyyaml --with mcp --with starlette python -m pytest tests/test_graph_tree_sitter.py tests/test_mcp_servers.py -q` → 113 passed, 174 warnings, exit 0.
- **Hotfix format and lint:** `uvx ruff@0.16.8 format --check mcp-context-server/graph.py tests/test_graph_tree_sitter.py` → 2 files already formatted, exit 0. `uvx ruff@0.16.8 check mcp-context-server/graph.py` → Found 8 errors, identical to HEAD baseline.
- **Hotfix fallback record:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `pyproject.toml`, `package.json`, `build.gradle.kts`; matched skills list `[]`; reason phrase "hotfix for masking plus tests with no stack marker".
- **Review-fix full suite:** `rtk test uv run --project mcp-context-server --with pytest --with pyyaml --with mcp --with starlette python -m pytest tests/test_graph_tree_sitter.py tests/test_mcp_servers.py -q` → 115 passed, 174 warnings, exit 0.
- **Review-fix format/lint:** `uvx ruff@0.16.8 format --check mcp-context-server/graph.py tests/test_graph_tree_sitter.py` → 2 files already formatted, exit 0. `uvx ruff@0.16.8 check mcp-context-server/graph.py` → Found 8 errors, identical to HEAD baseline. `grep -c ddl mcp-context-server/README.md` → 0, exit 1 as expected.
- **Review-fix fallback record:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `pyproject.toml`, `package.json`, `build.gradle.kts`; matched skills list `[]`; reason phrase "review fix for masking plus docs with no stack marker".
- **Verdicts:** first QA rejected with hotfix XML; re-QA returned `VERDICT: QA_PASSED`; first Code Reviewer returned `APPROVED_WITH_CHANGES` and the review fixes above were applied; final QA returned `VERDICT: QA_PASSED`; final Code Reviewer returned `VERDICT: APPROVED` with `PO_REVIEW_PENDING` and two rare low-impact residuals recorded as future hardening, not closure blockers.
- **Reopened full suite:** `rtk test uv run --project mcp-context-server --with pytest --with pyyaml --with mcp --with starlette python -m pytest tests/test_graph_tree_sitter.py tests/test_mcp_servers.py -q` → 119 passed, 174 warnings, exit 0.
- **Reopened format/lint:** `uvx ruff@0.16.8 format --check mcp-context-server/graph.py tests/test_graph_tree_sitter.py` → 2 files already formatted, exit 0. `uvx ruff@0.16.8 check mcp-context-server/graph.py` → Found 8 errors, identical to HEAD baseline.
- **Real-project proof:** after global re-sync and `mcp-context` restart, `build_graph` on `/home/mohammad/dumble` with caps 800/500/20000 reported 9,723 nodes, 20,825 links, schema 3, extractor auto, 557/557 files and 324/324 docs complete; the graph JSON has 386 `imports` links (previously zero). `build_graph` on this repo with caps 1500/1200/40000 reported 11,206 nodes and 20,015 links with complete coverage.
- **Skill sync:** `skill-templates/code-search/SKILL.md` copied to `~/.config/opencode/skills/code-search/SKILL.md` and verified identical; global skills root has 25 directories and zero stray `.md`.
- **Reopened verdicts:** QA returned `VERDICT: QA_PASSED` for the package-suffix fix and scaled search; Code Reviewer returned `VERDICT: APPROVED` with `PO_REVIEW_PENDING`. Both noted two rare low-impact residuals (slash-init suffix miss and distant bare-name over-match) as future hardening, not closure blockers.

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0 — enforced gate is the RTK test suite (exit 0) plus `lint_task_file`; advisory ruff check is unchanged from the HEAD baseline
- [ ] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Sibling `README.md` and `DECISIONS.md` synchronized
- [x] Task file moved to `tasks/qa/` via `custom_context_qa_transition`
- [x] QA and Code Reviewer chained under the same task and session via `brain_turn`

## Risk & Rollback

- **Risk:** tree-sitter adds a native dependency and grammar-version drift; AST symbol IDs may change and invalidate stored graphs.
- **Rollback plan:** keep the regex extractor behind a flag, bump the graph schema version, and restore the prior extractor selection without deleting any stored graph file. No autonomous commit, push, or destructive Git operation.

---

## Execution Log & Reasoning

_(The Hands: Manually log technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)_

- 2026-12-01: Task created from Manager request. Assumptions: A1, tree-sitter is an opt-in path with regex fallback, because the Manager asked to add AST extraction rather than replace the stdlib path; A2, "same thing" means the graph extraction capability studied in Graphify, not full product parity, because the Manager selected the AST scope explicitly; A3, where the implementation XML left `old`/`new` code samples empty, the approved Markdown plan supplies the exact logic; A4, the RED test body described in the XML but not emitted was authored from the plan's T1-T9 specifications; A5, Task/ADR rationale links from code comments are preserved because an existing test and the prior precision round define them as deliberate, so masking applies to call and id scans only; A6, QA hotfix code samples were present but the RED-first test body was authored from the cited findings; A7, the review XML omitted its Step 3 and Step 5 code samples, so the approved findings text supplied the inline-block implementation.
- 2026-12-01: Plan turn returned REPORT with a full Markdown plan, no XML. Brainstorm: not required — Manager fixed scope explicitly and change is reversible via git. Seats: Software Architect plus Senior Programmer. Repo check corrected D1 and D6 to reuse `mcp-context-server/signatures.py#L89-166` and the existing grammar declarations.
- 2026-12-01: Manager approved the plan through the question tool with the exact answer "Approved". Selected path: route approval back through `brain_turn` for the implementation XML before writing code.
- 2026-12-01: Brain returned one `hands_implementation_task` XML with empty `old`/`new` code samples and no inline test body. Applied the approved Markdown plan directly for those missing samples rather than blocking; assumptions A3 and A4 record this.
- 2026-12-01: RED run `rtk test uv run --project mcp-context-server --with pytest --with pyyaml --with mcp --with starlette python -m pytest tests/test_graph_tree_sitter.py -q` → 7 failed, 5 passed, exit 1. Failures: T1, T2, T5, T6, T7, AST gaps, schema version. Baseline full-suite check before edits: 1 pre-existing unrelated failure in `test_graph_precision_full_scan_vocab_dfs_rationale_noise` (vocab hint), 95 passed. That failure is expected to resolve when comment nodes leave the symbol index.
- 2026-12-01: GREEN implementation. `graph.py`: schema 3; bare-module candidates in `_resolve_import_to_rel`; SQL suffix guard in `_extract_sql_symbols`; `_mask_comment_spans` plus comment nodes as INFERRED containment excluded from `sym_index`; lazy AST dispatcher reusing `signatures._get_ts_language` with regex fallback; grammar runtime in graph `meta`. `server.py`: zero lexical hits no longer sample vector candidates, so vocabulary hints survive; `build_graph` success line reports extractor. `tests/test_graph_tree_sitter.py` added with T1-T9 plus AST gap and parity cases; two schema assertions in the existing suite updated to 3. A5 recorded: Task/ADR rationale links from comments stay deliberate.
- 2026-12-01: Sibling docs synchronized (`mcp-context-server/README.md`, dated ADR-017 in `DECISIONS.md`) and `CHANGELOG.md` updated under `[Unreleased] / ### Added` via Parse-Then-Append. Strict gate: format exit 0, ruff violation count unchanged from HEAD, full RTK suite 108 passed exit 0.
- 2026-12-01: QA rejected with five findings. F1 and F2 were real: `_mask_comment_spans` missed trailing JS `//` and blanked ` #` inside strings. Hotfix added `_find_hash_outside` and `_find_slash_outside` for string-aware scanning, an empty-module guard in `_resolve_import_to_rel`, and a `.sql`-only guard aligned with the build loop. Five hotfix regression tests were added. F3 is covered by the new package-private Java and anonymous-default tests; F4 by the invalid-extractor fallback test; F5 by the suffix alignment. Re-run: 5 hotfix tests passed, full suite 113 passed exit 0, format exit 0, ruff count unchanged at 8. Sibling docs were not changed because this is a bugfix inside ADR-017.
- 2026-12-01: QA re-review passed with VERDICT: QA_PASSED and one low residual risk R1 for inline block comments. Code Reviewer returned APPROVED_WITH_CHANGES for F6 (inline block after code unmasked), F7 (README claimed .ddl/.psql while code allows .sql) and F8 (merge dedup by name dropped same-name display nodes). Applied `_find_block_outside`, inline `/* */` and `<!-- -->` span masking that preserves trailing code, `(name, kind)` dedup, README suffix alignment, and two inline-block regression tests. Assumption A7: the review XML omitted the Step 3 and Step 5 code samples, so the approved findings text supplied the implementation. Re-run: 115 passed, 174 warnings, exit 0; format exit 0; ruff count unchanged at 8.
- 2026-12-01: Reopened from `tasks/qa/` to `tasks/in-progress/` by explicit Manager order, no new task. Manager's words are the plan: explain the Java package-import limitation, fix it if feasible, generate a scaled graph of this project, scale up code search, and improve the graph system where needed. Synced the two drifted server files to the global install and restarted `mcp-context`; the restarted MCP reported schema 3, extractor auto, tree-sitter 0.26.0. Real tests: dumble built 7,708 nodes / 14,750 links with zero `imports` links; hesab-ketab built 890 nodes / 1,408 links with 128 `imports` links. Root cause: Java imports are package-qualified (`com.dumble.x...Class`) while indexed rel paths start with repo directories (`app/src/main/java/com/dumble/...Class.java`), and `_resolve_import_to_rel` only tries exact candidate strings. Assumption A8: this additive scope rides the existing approved task; no separate plan approval round is needed because the Manager ordered the work explicitly.
- 2026-12-01: Fix applied: `_build_import_suffix_index` maps every indexed path suffix to its rel (None when ambiguous) and `_resolve_import_to_rel` takes an optional suffix index, passed once per build. Non-relative package imports resolve by unique suffix and extension; ambiguous suffixes and external packages emit nothing. Four regression tests added. Scaled real builds after global re-sync and restart: dumble 9,723 nodes / 20,825 links, 557/557 files and 324/324 docs complete, 386 `imports` links; HQ 11,206 nodes / 20,015 links with 67 files and 636 docs complete. `code-search` skill updated in both copies for schema 3, extractor flag, imports semantics, comment/SQL contracts and cap escalation. Sibling README, dated ADR-018 and CHANGELOG updated. Assumption A9: the suffix index is built per graph build, not cached globally, so a rebuild always reflects the current indexed set.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 98e8599..128bc46 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -6,6 +6,10 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ## [Unreleased]

+### Added
+
+- **Task 446 — tree-sitter AST graph extraction with import and noise fixes:** `mcp-context-server/graph.py` now dispatches symbol extraction through `CONTEXT_GRAPH_EXTRACTOR` (`auto`, `tree-sitter`, `regex`), loading grammars lazily through `signatures.py` and falling back to regex per language with no LLM call. Bare module imports enter indexed-only resolution, so `imports` links are persisted for local candidates while stdlib names stay unresolved. Comment nodes become display-only INFERRED containment and are excluded from the symbol index; call and id scans use a masked view while Task/ADR rationale links remain deliberate. SQL table and REFERENCES regexes run only on real SQL files. `GRAPH_SCHEMA_VERSION` is 3 with extractor and grammar runtime in graph `meta`, and `build_graph` reports the extractor. Added `tests/test_graph_tree_sitter.py` and updated schema assertions in `tests/test_mcp_servers.py`; fixed a pre-existing zero-hit query defect by skipping vector sampling when lexical scoring is empty. Slice README and a dated ADR-017 record the contract and rollback. Verified `rtk test uv run --project mcp-context-server --with pytest --with pyyaml --with mcp --with starlette python -m pytest tests/test_graph_tree_sitter.py tests/test_mcp_servers.py -q` → 108 passed, exit 0.
+
 ### Changed

 - **Task 444 — global prompt/agent sync:** rebuilt system-prompt.md plus all 8 stage artifacts and synced them with both global agents (drift from task 443); skills verified in sync (only DECISIONS.md/README.md excluded by rule).
@@ -18,6 +22,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 446 follow-up — package-qualified imports and scaled code search:** `_resolve_import_to_rel` now uses a per-build suffix index so Java/Kotlin package imports (`com.acme.app.Foo`) resolve against repo-relative paths with source roots, emitting `imports` edges only for unique indexed matches. Scaled graph caps and schema 3 extractor metadata are documented in the `code-search` skill (repo and global copies synced), with ADR-018 in the context server slice. Verified on real projects after global sync and `mcp-context` restart: dumble full build 9,723 nodes / 20,825 links with 386 `imports` links and complete coverage; HQ full build 11,206 nodes / 20,015 links with complete coverage. Full suite `rtk test uv run --project mcp-context-server --with pytest --with pyyaml --with mcp --with starlette python -m pytest tests/test_graph_tree_sitter.py tests/test_mcp_servers.py -q` → 119 passed, exit 0.
+
 - **META 439 — custom-context tool contract hardening:** `Parse.Cloud.define`/`job` registrations are now first-class `sym:<file>#<name>` graph nodes with exact-match ranking ahead of token-overlap seeds; the same bounded extractor also covers the top named serverless/BaaS styles — Firebase Functions v1/v2, AWS Lambda CommonJS handlers, and Convex server functions — while anonymous default-export handlers (Supabase Edge Functions, Appwrite, Cloudflare Workers) remain file-level nodes with the gap documented. `explain_node` accepts exactly one of `label`, `id` or `node_id` with explicit conflict/ambiguity/miss results; `extract_signatures` keeps `file_path` canonical with a `path` alias and truthful truncation fields; injected `Factual Git Diff` lines are whitespace-clean in both `stage_and_inject_diff` and `qa_transition` with `skip_add` and ZAC unchanged. Slice README/DECISIONS gained ADR-016 and both `code-search` skill copies were synced. Verified with RTK-prefixed pytest suites plus `git diff --check` and `git diff --cached --check`.

 - **zen-bridge: answer `502 BadGatewayError` JSON on an upstream peer close (`RemoteDisconnected`) or a truncated response (`IncompleteRead`) instead of dropping the caller socket (Task 442, issue 36):** extended `ProxyHandler._proxy` with `(ConnectionResetError, http.client.HTTPException)` and an `OSError` backstop after the existing timeout handler, preserving 504 timeout and 502 URLError classifications. Added `tests/test_zen_bridge.py` covering peer disconnect, truncated read, timeout, and URLError classification guards. Recorded ADR-011 and updated the zen-bridge README failure contract. Live `~/.config/opencode/zen-bridge/proxy.py` sync and `zen-bridge` service restart remain a post-deploy Manager/Hands action after QA.
diff --git a/mcp-context-server/DECISIONS.md b/mcp-context-server/DECISIONS.md
index 7523b4d..1ea7e38 100644
--- a/mcp-context-server/DECISIONS.md
+++ b/mcp-context-server/DECISIONS.md
@@ -118,3 +118,17 @@
 - **Decision:** Extract `Parse.Cloud.define` and `Parse.Cloud.job` first string-literal arguments as `sym:<file>#<name>` nodes at the registration line, with dynamic names emitting nothing. The same bounded extractor covers the top named serverless/BaaS registration styles found in the 2026 comparison landscape: Firebase Functions v1 (`exports.<name> = functions...`) and v2 (`export const <name> = onRequest/onCall/onSchedule/onDocument*/onMessagePublished/onObject*`), AWS Lambda CommonJS (`exports.handler = async ...`) and Convex (`export const <name> = query/mutation/action/...`). Anonymous default-export handlers (Supabase Edge Functions, Appwrite, Cloudflare Workers) are deliberately out of scope: they expose no stable symbol name and would require guessing from the directory, so they remain file-level nodes and the gap is documented. Route `query_graph` lexical scoring through `_rank_graph_nodes` so an exact label or ID outranks token-overlap seeds. Accept `label`, `id` and `node_id` in `explain_node` with explicit conflict errors when the supplied values differ, an `AMBIGUOUS` result for multi-match labels, and a stable no-match message. Keep `file_path` canonical in `extract_signatures` with `path` as an alias, a 2000..60000 cap clamp, and `Truncated` / `Original-Chars` / `Returned-Chars` / `Cap` in the success line. Normalize trailing spaces and tabs only in the rendered diff block of both `stage_and_inject_diff` and `qa_transition`, never in source blobs or the index, and leave `skip_add` semantics unchanged. Both `code-search` skill copies are updated identically.
 - **Consequences:** Registration callbacks are first-class, round-trippable symbols; tool schemas now match the documented contracts; `Returned-Chars` counts the capped body and never exceeds `Cap`, and the truncation notice is reported separately; injected diffs pass `git diff --check` and `git diff --cached --check`. The named-factory form is export-required so a local `const` cannot masquerade as a deployed function, and CommonJS exports only match function-like right-hand sides. `qa_transition` still restages the task file after injection by design, which keeps its header and diff aligned. The ADR-014 duplication remains as historical debt; no older ADR or CHANGELOG header was rewritten.
 - **Rollback:** Revert the registration extractor, `_rank_graph_nodes`, the two widened tool signatures, and `_clean_diff_for_injection`; restore the skill copies and slice docs. Graph JSON rebuilds from source and no data migration is needed.
+
+## [2026-12-01] ADR-017: AST-capable extraction with indexed-only imports and comment hygiene
+
+- **Context:** Read-only probes found two structural deficits in the lite graph. Bare Python module imports were rejected before resolution by an early return in `_resolve_import_to_rel`, so all 21 persisted graphs contained zero `imports` links despite the link builder emitting them. Comment and docstring nodes dominated the largest graph at 1,221 nodes and could seed reference edges, while the regex extractor missed Java records, package-private Java methods, Rust `pub fn` and anonymous default exports. A comparative reading of Graphify v8 confirmed tree-sitter AST extraction with lazy per-language grammars as the upstream approach.
+- **Decision:** Add a dispatcher in `graph.py` selecting `auto`, `tree-sitter` or `regex` through `CONTEXT_GRAPH_EXTRACTOR`. The AST path reuses the lazy grammar loader in `signatures.py`, walks declarations for Python, Java, Rust, JavaScript/TypeScript, Go and Kotlin, and keeps regex-only display nodes such as comments and markup ids; a missing grammar or parse falls back to regex for that file. Bare module names now enter candidate resolution with same-directory preference and emit a link only when the target is indexed. Comment nodes remain for display with INFERRED containment and are excluded from the symbol index; call and id scans use a masked view, while Task/ADR rationale links from comments remain deliberate. SQL table and REFERENCES regexes run only on real SQL suffixes. Bump `GRAPH_SCHEMA_VERSION` to 3 and record extractor and grammar runtime in graph `meta`. Keep the six public graph tool signatures unchanged and do not duplicate existing grammar declarations.
+- **Consequences:** Symbol extraction now closes the measured AST gaps without an LLM call, and `imports` links exist when a local candidate is indexed. Old graphs remain readable, but a rebuild is required to gain schema 3 metadata and the new edges. Existing tests that asserted schema 2 were updated to schema 3, and a pre-existing zero-hit query defect was corrected by skipping vector sampling when lexical scoring is empty. All 108 tests in the two graph-related suites pass.
+- **Rollback:** Set `CONTEXT_GRAPH_EXTRACTOR=regex`, revert `GRAPH_SCHEMA_VERSION` to 2, restore the early return in `_resolve_import_to_rel` and drop the masked-scan view. No stored graph file is deleted; rebuilding from source restores the previous graph shape.
+
+## [2026-12-01] ADR-018: Package-suffix import resolution and scaled graph search
+
+- **Context:** After global sync and restart, a scaled build of a Parse Server/Android project indexed 557 files and 324 docs but produced zero `imports` links, while a Python project produced 128. Java imports are package-qualified (`com.dumble.xcodedevelopers.Parse.ParseApiClient`) whereas indexed rel paths are repo-relative with a source root prefix (`app/src/main/java/com/dumble/.../ParseApiClient.java`). `_resolve_import_to_rel` only tried exact candidate strings, so every package import missed.
+- **Decision:** Build a suffix index over indexed rel paths once per graph build and pass it to `_resolve_import_to_rel`. For non-relative imports, resolve a unique suffix match with the declared language extension. Ambiguous suffixes and external packages emit no edge rather than guessing. Keep same-directory preference and indexed-only emission unchanged. Raise the graph caps for large multi-stack projects and teach the `code-search` skill (both copies) the schema 3 extractor flag, imports semantics, comment and SQL contracts, and cap escalation.
+- **Consequences:** The same project now emits 386 `imports` links on a full build; the HQ project builds 11,206 nodes and 20,015 links with complete coverage at scaled caps. Old graphs stay readable; a rebuild is needed to gain the new edges. No new dependency and no change to the six public graph tool signatures.
+- **Rollback:** Remove the suffix index and the optional resolver argument; restore exact-candidate resolution only. The graph rebuilds from source and no stored file is deleted.
diff --git a/mcp-context-server/README.md b/mcp-context-server/README.md
index 071679a..d6598ea 100644
--- a/mcp-context-server/README.md
+++ b/mcp-context-server/README.md
@@ -19,8 +19,11 @@ Custom-context MCP daemon: directory trees, source reads, signature extraction,
 - ZAC enforcement point: staging goes through `stage_and_inject_diff`; never `git commit` directly.
 - Path confinement: all scans stay inside project root; vendor dirs excluded.
 - Bundle lifecycle (META + supersede/archive) is the only writer of `tasks/archive/` moves.
-- Graph lite: stdlib-only deterministic build (files + symbols, contains/imports EXTRACTED, references INFERRED); caps files 600 / docs 600 / nodes 12000, all overridable per build; reports under `context-reports/` (gitignored).
-- Graph unified (schema 2): same engine plus Markdown docs (file + heading-section nodes, md-link/[[wiki]] references edges, doc-to-symbol INFERRED links), SQL tables/views with REFERENCES edges, natural-word tokenizer (snake_case/camelCase split).
+- Graph lite: deterministic build with a stdlib regex path and an opt-in tree-sitter AST path (files + symbols, contains/imports EXTRACTED, references INFERRED); caps files 600 / docs 600 / nodes 12000, all overridable per build; reports under `context-reports/` (gitignored).
+- Graph unified (schema 3): same engine plus Markdown docs (file + heading-section nodes, md-link/[[wiki]] references edges, doc-to-symbol INFERRED links), SQL tables/views with REFERENCES edges, natural-word tokenizer (snake_case/camelCase split).
+- Graph extractor contract: `CONTEXT_GRAPH_EXTRACTOR` selects `auto` (default), `tree-sitter` or `regex`. The AST path loads grammars lazily through `signatures.py` and falls back to regex per language when a grammar or parse is unavailable; no LLM call occurs on any path. Grammar declarations already live in `pyproject.toml` and the PEP 723 block and are not duplicated. Schema 3 records extractor and grammar runtime in graph `meta`; older graphs stay readable.
+- Graph bare imports: module names without dots or slashes now enter candidate resolution, preferring the importing file's directory. A link is emitted only when a candidate exists in the indexed set, so `import os` mints no edge. `imports` links remain EXTRACTED. Package-qualified Java/Kotlin imports (`com.acme.app.Foo`) resolve by unique path suffix against indexed rel paths, so source roots (`app/src/main/java/`) do not have to match the package prefix; ambiguous suffixes and external packages emit nothing.
+- Graph comment and SQL hygiene: `comment` nodes stay for display with INFERRED containment and are excluded from the symbol index, so prose cannot seed reference edges. Task/ADR rationale links from comments remain deliberate. SQL table and REFERENCES regexes run only on `.sql` files, and dangling references are pruned.
 - Graph coverage honesty: every build stores scanned/indexed counts, caps, truncation reasons and source paths in the graph envelope; `graph_stats` and `query_graph` print one coverage line, and a source modified after the build is reported as `STALE`. `STALE` covers modifications to indexed sources only — a newly added file is picked up by a rebuild, not by this check, and the coverage line always reports the counts of the last build. Task docs are ordered lane-first and newest-id-first, so a cap cannot hide recent work.
 - Graph IDs round-trip: `explain_node` and `shortest_path` accept `sym:path#name`, `sec:path#slug` and `file:path` exactly as the graph prints them; bare labels remain supported but ambiguous names (`main`) need the ID. `explain_node` accepts exactly one of `label`, `id` or `node_id`; distinct conflicting values return an explicit error, ambiguity returns `AMBIGUOUS`, and a miss returns a stable `No node matching` message.
 - Graph ranking and hubs: symbols outweigh files outweigh sections on equal overlap; an exact label or ID always outranks token-overlap seeds even when another node touches more tokens; `god_nodes` uses confidence-weighted degree with qualified labels (`name — path`) and generic-name noise removed.
diff --git a/mcp-context-server/graph.py b/mcp-context-server/graph.py
index c694778..154cb32 100644
--- a/mcp-context-server/graph.py
+++ b/mcp-context-server/graph.py
@@ -4,7 +4,9 @@
 """Lite knowledge-graph: constants, parsers, build, query primitives. Stdlib-pure: no MCP imports, no registration, no import back to server."""

 import fnmatch
+import importlib
 import json
+import os
 import re
 import time
 import uuid
@@ -13,7 +15,9 @@ from pathlib import Path
 from fsutil import GitIgnoreFilter, collect_files


-GRAPH_SCHEMA_VERSION = 2
+# Schema 3: AST-capable symbols, fixed bare-module imports, cleaned comment and
+# SQL edges. Older graph files stay readable; only new builds carry this value.
+GRAPH_SCHEMA_VERSION = 3


 GRAPH_MAX_FILES = 600
@@ -240,6 +244,147 @@ def _read_text_capped(file_path: Path, cap: int = _GRAPH_MAX_SCAN_BYTES) -> str
         return None


+def _find_hash_outside(line: str) -> int:
+    """Return the index of a # outside quoted strings, or -1."""
+    in_single = False
+    in_double = False
+    escaped = False
+    for i, ch in enumerate(line):
+        if escaped:
+            escaped = False
+        elif ch == "\\" and (in_single or in_double):
+            escaped = True
+        elif ch == "'" and not in_double:
+            in_single = not in_single
+        elif ch == '"' and not in_single:
+            in_double = not in_double
+        elif ch == "#" and not in_single and not in_double:
+            return i
+    return -1
+
+
+def _find_slash_outside(line: str) -> int:
+    """Return the index of a // outside quoted strings, or -1."""
+    in_single = False
+    in_double = False
+    escaped = False
+    i = 0
+    while i < len(line) - 1:
+        ch = line[i]
+        if escaped:
+            escaped = False
+        elif ch == "\\" and (in_single or in_double):
+            escaped = True
+        elif ch == "'" and not in_double:
+            in_single = not in_single
+        elif ch == '"' and not in_single:
+            in_double = not in_double
+        elif ch == "/" and line[i + 1] == "/" and not in_single and not in_double:
+            return i
+        i += 1
+    return -1
+
+
+def _find_block_outside(line: str) -> int:
+    """Return the index of /* outside quoted strings, or -1."""
+    in_single = False
+    in_double = False
+    escaped = False
+    i = 0
+    while i < len(line) - 1:
+        ch = line[i]
+        if escaped:
+            escaped = False
+        elif ch == "\\" and (in_single or in_double):
+            escaped = True
+        elif ch == "'" and not in_double:
+            in_single = not in_single
+        elif ch == '"' and not in_single:
+            in_double = not in_double
+        elif ch == "/" and line[i + 1] == "*" and not in_single and not in_double:
+            return i
+        i += 1
+    return -1
+
+
+def _mask_comment_spans(content: str, suffix: str) -> str:
+    """Blank comment and docstring characters while preserving offsets and newlines.
+
+    Link scans use the masked view so prose mentions never become code references.
+    The original content is still used for display nodes and symbol extraction.
+    """
+    chars = list(content)
+    pos = 0
+    in_block = False
+    in_docstring = False
+    doc_marker = ""
+    for line in content.split("\n"):
+        start = pos
+        end = pos + len(line)
+        span: tuple[int, int] | None = None
+        stripped = line.strip()
+        if suffix == ".py":
+            if in_docstring:
+                span = (start, end)
+                if doc_marker in line:
+                    in_docstring = False
+            elif stripped.startswith(('"""', "'''")):
+                doc_marker = '"""' if stripped.startswith('"""') else "'''"
+                span = (start, end)
+                if stripped.count(doc_marker) < 2:
+                    in_docstring = True
+            else:
+                hash_idx = _find_hash_outside(line)
+                if hash_idx >= 0:
+                    span = (start + hash_idx, end)
+        else:
+            if in_block:
+                close_idx = line.find("*/")
+                html_close = line.find("-->")
+                if close_idx >= 0:
+                    span = (start, start + close_idx + 2)
+                    in_block = False
+                elif html_close >= 0:
+                    span = (start, start + html_close + 3)
+                    in_block = False
+                else:
+                    span = (start, end)
+            else:
+                block_idx = _find_block_outside(line)
+                slash_idx = _find_slash_outside(line)
+                html_open = line.find("<!--")
+                if html_open >= 0:
+                    html_close = line.find("-->", html_open + 4)
+                    span = (
+                        start + html_open,
+                        end if html_close < 0 else start + html_close + 3,
+                    )
+                    if html_close < 0:
+                        in_block = True
+                elif block_idx >= 0:
+                    close_idx = line.find("*/", block_idx + 2)
+                    if close_idx >= 0:
+                        span = (start + block_idx, start + close_idx + 2)
+                    else:
+                        span = (start + block_idx, end)
+                        in_block = True
+                elif stripped.startswith("<!--"):
+                    html_close = line.find("-->")
+                    span = (start, end if html_close < 0 else start + html_close + 3)
+                    if html_close < 0:
+                        in_block = True
+                elif stripped.startswith("*") and not stripped.startswith("**"):
+                    span = (start, end)
+                elif slash_idx >= 0:
+                    span = (start + slash_idx, end)
+        if span is not None:
+            for idx in range(span[0], min(span[1], len(chars))):
+                if chars[idx] != "\n":
+                    chars[idx] = " "
+        pos = end + 1
+    return "".join(chars)
+
+
 def _push_graph_symbol(
     out: list[tuple[str, str, int]], seen: set[str], name: str, kind: str, lineno: int
 ) -> None:
@@ -281,7 +426,7 @@ def _scan_js_like_symbols(
             continue


-def _extract_graph_symbols(file_path: Path) -> list[tuple[str, str, int]]:
+def _extract_graph_symbols_regex(file_path: Path) -> list[tuple[str, str, int]]:
     """Return [(name, kind, line_no)] capped per file. Regex-based, deterministic.

     Covers backend (Python/JS/TS/Go/Java...), mobile (Kotlin fun/class/object,
@@ -517,10 +662,178 @@ def _extract_graph_symbols(file_path: Path) -> list[tuple[str, str, int]]:
     return out


+# --- Tree-sitter AST extraction: lazy, opt-in, deterministic, no LLM. ---------
+# Grammar loading reuses signatures.py so the server keeps one loader contract.
+
+_AST_LANG_IDS: dict[str, str] = {
+    ".py": "python",
+    ".java": "java",
+    ".rs": "rust",
+    ".js": "javascript",
+    ".jsx": "javascript",
+    ".mjs": "javascript",
+    ".cjs": "javascript",
+    ".ts": "typescript",
+    ".tsx": "typescript",
+    ".go": "go",
+    ".kt": "kotlin",
+    ".kts": "kotlin",
+}
+
+_AST_SYMBOL_TYPES = frozenset(
+    {
+        "function_definition",
+        "class_definition",
+        "record_declaration",
+        "class_declaration",
+        "interface_declaration",
+        "enum_declaration",
+        "method_declaration",
+        "constructor_declaration",
+        "function_item",
+        "function_declaration",
+        "method_definition",
+        "generator_function_declaration",
+        "type_declaration",
+        "object_declaration",
+    }
+)
+_AST_DECL_KINDS = {"func", "class", "method", "interface", "enum", "type"}
+_ts_language_cache: dict[str, object] = {}
+
+
+def _ast_language(lang_id: str):
+    """Load a grammar through the shared signatures.py cache; never raise."""
+    if lang_id in _ts_language_cache:
+        return _ts_language_cache[lang_id]
+    try:
+        sig = importlib.import_module("signatures")
+        lang = sig._get_ts_language(lang_id)  # type: ignore[attr-defined]
+    except Exception:  # noqa: BLE001 - lazy grammar must never break a build
+        lang = None
+    _ts_language_cache[lang_id] = lang
+    return lang
+
+
+def _ast_runtime_info() -> dict:
+    """Record extractor selection and grammar runtime for graph provenance."""
+    mode = os.environ.get("CONTEXT_GRAPH_EXTRACTOR", "auto").strip().lower()
+    info: dict = {
+        "extractor": mode if mode in ("auto", "tree-sitter", "regex") else "auto"
+    }
+    try:
+        import tree_sitter as _ts
+
+        info["tree_sitter"] = getattr(_ts, "__version__", "unknown")
+    except Exception:  # noqa: BLE001 - provenance must degrade, never fail a build
+        info["tree_sitter"] = "unavailable"
+    return info
+
+
+def _extract_graph_symbols_ast(file_path: Path) -> list[tuple[str, str, int]] | None:
+    """Return AST declarations, or None when the grammar or parse is unavailable."""
+    lang_id = _AST_LANG_IDS.get(file_path.suffix.lower())
+    if not lang_id:
+        return None
+    lang = _ast_language(lang_id)
+    if lang is None:
+        return None
+    text = _read_text_capped(file_path)
+    if text is None:
+        return None
+    try:
+        from tree_sitter import Parser
+
+        tree = Parser(lang).parse(text.encode("utf-8", errors="replace"))
+    except Exception:  # noqa: BLE001 - a bad parse falls back to the regex path
+        return None
+    out: list[tuple[str, str, int]] = []
+    seen: set[str] = set()
+    stack = [tree.root_node]
+    while stack and len(out) < 200:
+        node = stack.pop()
+        if node.type in ("lexical_declaration", "variable_declaration"):
+            for child in node.named_children:
+                if child.type != "variable_declarator":
+                    continue
+                name_node = child.child_by_field_name("name")
+                value_node = child.child_by_field_name("value")
+                if (
+                    name_node is not None
+                    and value_node is not None
+                    and value_node.type in ("arrow_function", "function_expression")
+                ):
+                    _push_graph_symbol(
+                        out,
+                        seen,
+                        name_node.text.decode("utf-8", errors="replace"),
+                        "func",
+                        child.start_point[0] + 1,
+                    )
+        if node.type in _AST_SYMBOL_TYPES:
+            name_node = node.child_by_field_name("name")
+            if name_node is None and node.type == "type_declaration":
+                for child in node.named_children:
+                    if child.type == "type_spec":
+                        name_node = child.child_by_field_name("name")
+                        break
+            if name_node is not None:
+                name = name_node.text.decode("utf-8", errors="replace")
+                kind = (
+                    "interface"
+                    if "interface" in node.type
+                    else "class"
+                    if any(
+                        token in node.type
+                        for token in (
+                            "class",
+                            "record",
+                            "enum",
+                            "type_declaration",
+                            "object",
+                        )
+                    )
+                    else "method"
+                    if node.type in ("method_declaration", "method_definition")
+                    else "func"
+                )
+                _push_graph_symbol(out, seen, name, kind, node.start_point[0] + 1)
+        stack.extend(reversed(node.children))
+    return out
+
+
+def _extract_graph_symbols(file_path: Path) -> list[tuple[str, str, int]]:
+    """Dispatch to AST declarations plus regex display nodes, with regex fallback."""
+    mode = os.environ.get("CONTEXT_GRAPH_EXTRACTOR", "auto").strip().lower()
+    if mode not in ("auto", "tree-sitter", "regex"):
+        mode = "auto"
+    if mode in ("auto", "tree-sitter"):
+        ast_symbols = _extract_graph_symbols_ast(file_path)
+        if ast_symbols is not None:
+            regex_symbols = _extract_graph_symbols_regex(file_path)
+            extra = [s for s in regex_symbols if s[1] not in _AST_DECL_KINDS]
+            merged = ast_symbols + extra
+            seen: set[tuple[str, str]] = set()
+            out: list[tuple[str, str, int]] = []
+            for name, kind, line in merged:
+                key = (name, kind)
+                if key in seen:
+                    continue
+                seen.add(key)
+                out.append((name, kind, line))
+            return out[:200]
+    return _extract_graph_symbols_regex(file_path)
+
+
 def _extract_sql_symbols(
     file_path: Path,
 ) -> tuple[list[tuple[str, str, int]], list[str]]:
     """Return ([(table, kind, line_no)], [referenced_table, ...]). Deterministic."""
+    # SQL regexes run only on real SQL sources. A string literal in code or a
+    # prose document must never mint a table node or an EXTRACTED reference.
+    _SQL_SUFFIXES = {".sql"}
+    if Path(file_path).suffix.lower() not in _SQL_SUFFIXES:
+        return [], []
     tables: list[tuple[str, str, int]] = []
     refs: list[str] = []
     text = _read_text_capped(file_path)
@@ -659,8 +972,35 @@ def _parse_graph_imports(rel_suffix: str, content: str) -> list[str]:
     return imps[:20]


-def _resolve_import_to_rel(mod: str, from_rel: str, rel_set: set[str]) -> str | None:
-    if not mod.startswith(".") and "." not in mod and "/" not in mod:
+def _build_import_suffix_index(rels: set[str]) -> dict[str, str | None]:
+    """Map every path suffix to its indexed rel, or None when ambiguous.
+
+    Package-qualified imports such as ``com.acme.app.Foo`` name the tail of a
+    repo path (``app/src/main/java/com/acme/app/Foo.java``), not its root. This
+    index lets the resolver match that tail without guessing a source root.
+    """
+    index: dict[str, str | None] = {}
+
+    def register(key: str, rel: str) -> None:
+        if key in index and index[key] != rel:
+            index[key] = None
+        else:
+            index.setdefault(key, rel)
+
+    for rel in rels:
+        parts = rel.split("/")
+        for i in range(len(parts)):
+            register("/".join(parts[i:]), rel)
+    return index
+
+
+def _resolve_import_to_rel(
+    mod: str,
+    from_rel: str,
+    rel_set: set[str],
+    suffix_index: dict[str, str | None] | None = None,
+) -> str | None:
+    if not mod or not mod.strip(" ."):
         return None
     cand_base = mod.replace(".", "/").strip("/")
     from_dir = from_rel.rsplit("/", 1)[0] if "/" in from_rel else ""
@@ -672,6 +1012,9 @@ def _resolve_import_to_rel(mod: str, from_rel: str, rel_set: set[str]) -> str |
         base = "/".join(parts[: max(0, len(parts) - level + 1)])
         tried.append(f"{base}/{rest}".strip("/"))
     else:
+        # Bare modules enter candidate search; stdlib names miss rel_set below.
+        if from_dir:
+            tried.append(f"{from_dir}/{cand_base}".strip("/"))
         tried.append(cand_base)
     exts = [
         ".py",
@@ -698,6 +1041,13 @@ def _resolve_import_to_rel(mod: str, from_rel: str, rel_set: set[str]) -> str |
                 return c
         if t in rel_set:
             return t
+    if suffix_index is not None and not mod.startswith("."):
+        for ext in exts:
+            if not ext.startswith("."):
+                continue
+            hit = suffix_index.get(cand_base + ext)
+            if hit:
+                return hit
     return None


@@ -784,6 +1134,7 @@ def _build_graph_data(
     doc_pairs = doc_pairs[:cap_docs]
     rels: list[str] = [rel for rel, _path in code_pairs]
     rel_set: set[str] = set(rels)
+    import_suffix_index = _build_import_suffix_index(rel_set)
     resolved: list[Path] = [path for _rel, path in code_pairs]
     doc_rels: list[str] = []
     doc_set: set[str] = set()
@@ -798,6 +1149,7 @@ def _build_graph_data(
     links: list[dict] = []
     sym_index: dict[str, list[str]] = {}
     file_contents: dict[str, str] = {}
+    masked_contents: dict[str, str] = {}
     for rel, abs_p in zip(rels, resolved):
         nodes.append(
             {"id": f"file:{rel}", "label": rel, "file_type": "code", "source_file": rel}
@@ -808,6 +1160,7 @@ def _build_graph_data(
         except Exception:
             content = ""
         file_contents[rel] = content
+        masked_contents[rel] = _mask_comment_spans(content, Path(rel).suffix.lower())
         if Path(rel).suffix.lower() == ".sql":
             symbols, sql_refs = _extract_sql_symbols(abs_p)
             for t in sql_refs:
@@ -841,11 +1194,13 @@ def _build_graph_data(
                     "source": f"file:{rel}",
                     "target": sid,
                     "relation": "contains",
-                    "confidence": "EXTRACTED",
+                    # Display-only comment nodes never claim extracted evidence.
+                    "confidence": "INFERRED" if kind == "comment" else "EXTRACTED",
                     "source_file": rel,
                 }
             )
-            sym_index.setdefault(name, []).append(sid)
+            if kind != "comment":
+                sym_index.setdefault(name, []).append(sid)
     doc_contents: dict[str, str] = {}
     seen_section_ids: set[str] = set()
     for rel, abs_p in zip(doc_rels, doc_resolved):
@@ -928,12 +1283,12 @@ def _build_graph_data(
                 if len(seen_doc_refs) >= 40 or len(links) >= cap_nodes * 2:
                     break
     for rel in rels:
-        content = file_contents.get(rel, "")
+        content = masked_contents.get(rel, file_contents.get(rel, ""))
         if not content:
             continue
         suffix = Path(rel).suffix.lower()
         for mod in _parse_graph_imports(suffix, content):
-            tgt = _resolve_import_to_rel(mod, rel, rel_set)
+            tgt = _resolve_import_to_rel(mod, rel, rel_set, import_suffix_index)
             if tgt and tgt != rel:
                 links.append(
                     {
@@ -999,6 +1354,9 @@ def _build_graph_data(
                 break
     rationale_refs: list[tuple[str, str, str]] = []
     for rel in rels:
+        # Rationale links are a deliberate feature: Task/ADR mentions in code
+        # comments bind code to decision records. Only call and id scans use the
+        # masked view, so prose never mints a code reference.
         content = file_contents.get(rel, "")
         if not content:
             continue
@@ -1085,6 +1443,7 @@ def _build_graph_data(
         "newest_source_mtime": int(newest),
         "sources": rels + doc_rels,
     }
+    meta.update(_ast_runtime_info())
     return {"nodes": nodes, "links": pruned, "meta": meta}


diff --git a/mcp-context-server/server.py b/mcp-context-server/server.py
index 53388ce..90ee9b4 100755
--- a/mcp-context-server/server.py
+++ b/mcp-context-server/server.py
@@ -324,7 +324,8 @@ def build_graph(
         f"✅ Success: Graph built for `{tgt}`.\n"
         f"📊 {len(data['nodes'])} nodes, {len(data['links'])} links in {dur:.2f}s "
         f"(schema {GRAPH_SCHEMA_VERSION}, caps files {caps.get('files')}/docs "
-        f"{caps.get('docs')}/nodes {caps.get('nodes')}).\n"
+        f"{caps.get('docs')}/nodes {caps.get('nodes')}, "
+        f"extractor {data['meta'].get('extractor', 'regex')}).\n"
         f"{coverage}\n"
         f"📁 Graph: `{json_path}`\n📁 Report: `{md_path}`"
     )
@@ -398,9 +399,9 @@ def query_graph(

         vec_scored: list[tuple[float, dict]] = []
         # Rank top 30 lexical candidates + sample when lexical empty (cap = 30, not 200)
-        cand_nodes = (
-            [n for _, n in scored[:30]] if scored else data.get("nodes", [])[:30]
-        )
+        # Zero lexical hits stay zero hits: a vector sample of arbitrary nodes
+        # would mask the vocabulary hint and surface comment noise as seeds.
+        cand_nodes = [n for _, n in scored[:30]]
         if cand_nodes:
             cand_texts = [
                 f"{n.get('label', '')} {n.get('source_file', '')}" for n in cand_nodes
diff --git a/skill-templates/code-search/SKILL.md b/skill-templates/code-search/SKILL.md
index 9b2d00a..5c58895 100644
--- a/skill-templates/code-search/SKILL.md
+++ b/skill-templates/code-search/SKILL.md
@@ -21,11 +21,11 @@ The same tools are reachable two ways; use whichever surface the session exposes

 0. **Memory before map.** Load the `project-memory` skill and check `.opencode/memory/index.md`, then `search_memory` for the domain. Standing constraints decide which files matter.

-1. **Archive-aware graph build.** Build once per session with `custom_context_build_graph` (caps 600 files / 600 docs / 12000 nodes; task docs are lane-ordered so archive never hides active work). Rebuild when the coverage line says `truncated` or `STALE`; include `tasks/archive` explicitly when the question is about history. Archive is lane 4, not invisible.
+1. **Archive-aware graph build.** Build once per session with `custom_context_build_graph` (caps 600 files / 600 docs / 12000 nodes; task docs are lane-ordered so archive never hides active work). For large multi-stack repos, raise `max_files`/`max_docs`/`max_nodes` until the coverage line reads `complete` — 800/500/20000 is a proven setting for a Java/JS/TS Parse Server project. Rebuild when the coverage line says `truncated` or `STALE`; include `tasks/archive` explicitly when the question is about history. Archive is lane 4, not invisible. Schema 3 builds record `extractor` plus the tree-sitter runtime in graph `meta`, and the success line prints the extractor.

 2. **Map the structure.** `custom_context_get_directory_tree` on the target (`.` for repo, depth 3 / 2000 entries; pass `max_depth`/`max_entries` for deeper). `custom_context_create_tree_report` only when Manager asks for a saved tree.

-3. **Graph-vector hybrid.** Deterministic `custom_context_query_graph` (`bfs` 2-hop for "what connects to X", `dfs` 6-chain for "how X reaches Y"; `graph_path` to pin a build) + tiny `mcp-context-server/vector.py` fastembed `BAAI/bge-small-en-v1.5` 384-d 512/50 Chroma `hq_docs_tasks_comments` (`_CHUNK_TOKENS` 512 plus `_CHUNK_OVERLAP` 50 plus `_MAX_CHUNKS_TOTAL` 2000) fused via RRF k=60 between `scored.sort` and `seeds` in `mcp-context-server/server.py` (`_VEC_MODEL` cached, 30 cap). Comment nodes in `mcp-context-server/graph.py` (`comment` kind, 80/50 caps, extension-gated) are graph nodes, not dropped text. Other graph tools: `explain_node` (ID or label), `shortest_path`, `god_nodes`, `graph_stats`.
+3. **Graph-vector hybrid.** Schema 3 builds are AST-first through `CONTEXT_GRAPH_EXTRACTOR=auto` (`tree-sitter` or `regex` forces a path) and emit `imports` edges tagged `EXTRACTED`: bare Python modules resolve to same-directory indexed files, and package-qualified Java/Kotlin imports resolve by unique path suffix. Deterministic `custom_context_query_graph` (`bfs` 2-hop for "what connects to X", `dfs` 6-chain for "how X reaches Y"; `graph_path` to pin a build) + tiny `mcp-context-server/vector.py` fastembed `BAAI/bge-small-en-v1.5` 384-d 512/50 Chroma `hq_docs_tasks_comments` (`_CHUNK_TOKENS` 512 plus `_CHUNK_OVERLAP` 50 plus `_MAX_CHUNKS_TOTAL` 2000) fused via RRF k=60 between `scored.sort` and `seeds` in `mcp-context-server/server.py` (`_VEC_MODEL` cached, 30 cap). Comment nodes in `mcp-context-server/graph.py` (`comment` kind, 80/50 caps, extension-gated) are graph nodes, not dropped text. Other graph tools: `explain_node` (ID or label), `shortest_path`, `god_nodes`, `graph_stats`.

 4. **Verify every hit.** `explain_node` → `file:line`; quote it. Read at most the 2–3 files the graph pointed at.

@@ -62,7 +62,10 @@ The same tools are reachable two ways; use whichever surface the session exposes
 ## Graph Contracts

 - **IDs are round-trippable.** `sym:path#name`, `sec:path#slug`, `file:path` all work in `explain_node` and `shortest_path`. `explain_node({ label?, id?, node_id?, graph_path?, project_root? })` accepts exactly one of the three identifiers; distinct conflicting values return an error, ambiguous bare labels return `AMBIGUOUS`, and misses return a stable `No node matching`. Bare labels still work but can be ambiguous (`main` exists in several scripts); prefer the printed ID.
-- **Build options:** `include`/`exclude` take glob lists on repo-relative paths; `max_files`, `max_docs`, `max_nodes` override the caps (600/600/12000 by default).
+- **Build options:** `include`/`exclude` take glob lists on repo-relative paths; `max_files`, `max_docs`, `max_nodes` override the caps (600/600/12000 by default). Raise them when coverage reads `truncated`; a complete graph is the difference between a real miss and a cap artefact.
+- **Schema 3:** AST-capable symbols with regex fallback, fixed bare and package-qualified `imports`, and cleaned comment/SQL edges. `graphify_version` in the envelope is legacy and stays `null`; read `meta.extractor` and `meta.tree_sitter` instead.
+- **Imports edges:** `EXTRACTED` and only when the target is indexed. Bare Python names prefer the importer's directory; Java/Kotlin package names match a unique path suffix. Ambiguous suffixes emit no edge, so absence here is not proof that code is unused. External frameworks (`android.*`, `org.junit.*`) have no local target and correctly emit nothing.
+- **Comment nodes:** display-only with INFERRED containment and no symbol-index entry, so prose cannot seed reference edges. Task/ADR mentions in comments still mint deliberate INFERRED `rationale_for` links to task files and decision sections. SQL table and `REFERENCES` regexes run only on `.sql` files.
 - **Recency bias:** task documents are indexed lane-first (in-progress, qa, backlog, completed, archive) and newest id first, so a cap never hides the work you just did.
 - **Ranking:** symbol nodes outweigh files, files outweigh prose sections on equal overlap; an exact label match always wins.
 - **Freshness:** `graph_stats` names the first source modified after the build (`STALE: ...`), plus node/edge counts, schema version, and the `EXTRACTED/INFERRED/AMBIGUOUS` edge split. Rebuild rather than reusing a stale graph. A grant restore that rewrites task files also makes the graph `STALE` — rebuild before trusting a miss.
@@ -78,13 +81,14 @@ The same tools are reachable two ways; use whichever surface the session exposes

 ## Failure Modes

-| Symptom                          | Cause                                  | Move                                                              |
-| -------------------------------- | -------------------------------------- | ----------------------------------------------------------------- |
-| Tool absent from the catalog     | server is `codemode: false` or down    | call the direct tool, or fall back to native `grep`/`glob`/`read` |
-| Query returns nothing            | coverage truncated or graph stale      | read the coverage line, rebuild with `include`                    |
-| `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                             |
-| Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                               |
-| Tool returned only a report path | `read_source_files` works that way     | `brain_turn(context_paths=[...])` in every autonomy level         |
+| Symptom                          | Cause                                  | Move                                                               |
+| -------------------------------- | -------------------------------------- | ------------------------------------------------------------------ |
+| Tool absent from the catalog     | server is `codemode: false` or down    | call the direct tool, or fall back to native `grep`/`glob`/`read`  |
+| Query returns nothing            | coverage truncated or graph stale      | read the coverage line, rebuild with higher caps or `include`      |
+| No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
+| `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
+| Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
+| Tool returned only a report path | `read_source_files` works that way     | `brain_turn(context_paths=[...])` in every autonomy level          |

 ## Vertical Slicing Strategy

diff --git a/tests/test_graph_tree_sitter.py b/tests/test_graph_tree_sitter.py
new file mode 100644
index 0000000..b99613d
--- /dev/null
+++ b/tests/test_graph_tree_sitter.py
@@ -0,0 +1,277 @@
+# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
+"""RED-first tests for AST graph extraction, bare imports, and noise filters."""
+
+import sys
+from pathlib import Path
+
+ROOT = Path(__file__).resolve().parents[1]
+sys.path.insert(0, str(ROOT / "mcp-context-server"))
+
+import graph as G
+
+
+def _build(repo: Path, **caps):
+    options = {"max_files": 20, "max_docs": 10, "max_nodes": 4000}
+    options.update(caps)
+    return G._build_graph_data(repo, repo, **options)
+
+
+def test_t1_bare_sibling_resolves():
+    rels = {"mcp-context-server/server.py", "mcp-context-server/fsutil.py"}
+    assert (
+        G._resolve_import_to_rel("fsutil", "mcp-context-server/server.py", rels)
+        == "mcp-context-server/fsutil.py"
+    )
+
+
+def test_t2_from_bundle_resolves():
+    rels = {"mcp-context-server/server.py", "mcp-context-server/bundle.py"}
+    assert (
+        G._resolve_import_to_rel("bundle", "mcp-context-server/server.py", rels)
+        == "mcp-context-server/bundle.py"
+    )
+
+
+def test_t3_stdlib_unresolved():
+    rels = {"mcp-context-server/server.py", "mcp-context-server/fsutil.py"}
+    assert G._resolve_import_to_rel("os", "mcp-context-server/server.py", rels) is None
+
+
+def test_t4_relative_still_resolves():
+    rels = {"mcp-context-server/server.py", "mcp-context-server/graph.py"}
+    assert (
+        G._resolve_import_to_rel(".graph", "mcp-context-server/server.py", rels)
+        == "mcp-context-server/graph.py"
+    )
+
+
+def test_t5_full_build_persists_imports_link():
+    data = G._build_graph_data(
+        ROOT,
+        ROOT / "mcp-context-server",
+        max_files=20,
+        max_docs=2,
+        max_nodes=4000,
+    )
+    assert any(edge["relation"] == "imports" for edge in data["links"]), (
+        "no imports link"
+    )
+
+
+def test_t6_comment_no_extracted_edge(tmp_path):
+    (tmp_path / "hub.py").write_text("def hub():\n    return 1\n", encoding="utf-8")
+    (tmp_path / "sample.py").write_text(
+        "# Task 999 and a commented hub() call\n"
+        '"""Task 999 docstring hub()"""\n'
+        "value = 1\n",
+        encoding="utf-8",
+    )
+    archive = tmp_path / "tasks" / "archive"
+    archive.mkdir(parents=True)
+    (archive / "999-demo.md").write_text("# Task 999\n", encoding="utf-8")
+    data = _build(tmp_path)
+    # Task/ADR rationale links are a deliberate feature, so they are allowed here.
+    # Comment text must not mint code reference edges or extracted evidence.
+    assert not any(
+        edge["relation"] == "references" and edge["source"] == "file:sample.py"
+        for edge in data["links"]
+    )
+    comment_ids = {n["id"] for n in data["nodes"] if n.get("kind") == "comment"}
+    assert not any(
+        edge["target"] in comment_ids
+        and edge["confidence"] == "EXTRACTED"
+        and edge["relation"] == "contains"
+        for edge in data["links"]
+    )
+
+
+def test_t7_sql_string_no_table(tmp_path):
+    note = tmp_path / "note.py"
+    note.write_text(
+        'note = "CREATE TABLE users; REFERENCES users(id)"\n', encoding="utf-8"
+    )
+    tables, refs = G._extract_sql_symbols(note)
+    assert tables == []
+    assert refs == []
+    data = _build(tmp_path)
+    assert not any(node.get("kind") in ("table", "view") for node in data["nodes"])
+    assert not any(edge["target"].startswith("sqlref:") for edge in data["links"])
+
+
+def test_t8_real_sql_still_extracts(tmp_path):
+    (tmp_path / "schema.sql").write_text(
+        "CREATE TABLE users (id INT);\n"
+        "CREATE TABLE orders (id INT, uid INT REFERENCES users(id));\n",
+        encoding="utf-8",
+    )
+    data = _build(tmp_path)
+    assert any(
+        node.get("kind") == "table" and node["label"] == "users"
+        for node in data["nodes"]
+    )
+    assert any(
+        edge["relation"] == "references" and edge["target"] != "sqlref:users"
+        for edge in data["links"]
+    )
+
+
+def test_t9_python_symbols_have_lines(tmp_path, monkeypatch):
+    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "auto")
+    (tmp_path / "big.py").write_text(
+        "".join(f"# filler line {i}\n" for i in range(2100))
+        + "def deep_symbol():\n    return 1\n",
+        encoding="utf-8",
+    )
+    data = _build(tmp_path)
+    node = next(n for n in data["nodes"] if n["label"] == "deep_symbol")
+    assert node["source_location"] == "L2101"
+
+
+def test_regex_mode_python_parity(tmp_path, monkeypatch):
+    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "regex")
+    (tmp_path / "big.py").write_text(
+        "".join(f"# filler line {i}\n" for i in range(2100))
+        + "def deep_symbol():\n    return 1\n",
+        encoding="utf-8",
+    )
+    data = _build(tmp_path)
+    node = next(n for n in data["nodes"] if n["label"] == "deep_symbol")
+    assert node["source_location"] == "L2101"
+
+
+def test_ast_java_record_and_rust_fn(tmp_path, monkeypatch):
+    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "auto")
+    (tmp_path / "User.java").write_text(
+        "public record User(String name) {}\n", encoding="utf-8"
+    )
+    (tmp_path / "lib.rs").write_text(
+        "pub fn compute<T>(x: T) -> T { x }\n", encoding="utf-8"
+    )
+    data = _build(tmp_path)
+    labels = {node["label"] for node in data["nodes"]}
+    assert "User" in labels, "Java record not extracted"
+    assert "compute" in labels, "Rust pub fn not extracted"
+
+
+def test_hotfix_js_trailing_comment_no_ref(tmp_path):
+    (tmp_path / "hub.js").write_text("function hub() { return 1; }\n", encoding="utf-8")
+    (tmp_path / "sample.js").write_text(
+        "const x = 1; // hub()\nconst y = 2;\n", encoding="utf-8"
+    )
+    data = _build(tmp_path)
+    assert not any(
+        edge["relation"] == "references" and edge["source"] == "file:sample.js"
+        for edge in data["links"]
+    )
+
+
+def test_hotfix_python_hash_in_string_preserves_call(tmp_path):
+    (tmp_path / "hub.py").write_text("def hub():\n    return 1\n", encoding="utf-8")
+    (tmp_path / "caller.py").write_text('s = "a # b"\nhub()\n', encoding="utf-8")
+    data = _build(tmp_path)
+    assert any(
+        edge["relation"] == "references" and edge["source"] == "file:caller.py"
+        for edge in data["links"]
+    )
+
+
+def test_hotfix_package_private_java_method(tmp_path, monkeypatch):
+    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "auto")
+    (tmp_path / "Pkg.java").write_text(
+        "class Pkg { void pkgMethod() {} }\n", encoding="utf-8"
+    )
+    data = _build(tmp_path)
+    assert "pkgMethod" in {node["label"] for node in data["nodes"]}
+
+
+def test_hotfix_anonymous_default_stays_file_level(tmp_path, monkeypatch):
+    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "auto")
+    (tmp_path / "anon.js").write_text("export default () => {}\n", encoding="utf-8")
+    data = _build(tmp_path)
+    assert "file:anon.js" in {node["id"] for node in data["nodes"]}
+    assert "default" not in {node["label"] for node in data["nodes"]}
+
+
+def test_hotfix_invalid_extractor_fallback(tmp_path, monkeypatch):
+    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "banana")
+    (tmp_path / "a.py").write_text("def foo():\n    return 1\n", encoding="utf-8")
+    data = _build(tmp_path)
+    assert "foo" in {node["label"] for node in data["nodes"]}
+
+
+def test_hotfix_inline_block_no_ref(tmp_path):
+    (tmp_path / "hub.js").write_text("function hub() { return 1; }\n", encoding="utf-8")
+    (tmp_path / "sample.js").write_text(
+        "const x = 1; /* hub() */ const y = 2;\n", encoding="utf-8"
+    )
+    data = _build(tmp_path)
+    assert not any(
+        edge["relation"] == "references" and edge["source"] == "file:sample.js"
+        for edge in data["links"]
+    )
+
+
+def test_hotfix_inline_html_comment_no_ref(tmp_path):
+    (tmp_path / "hub.js").write_text("function hub() { return 1; }\n", encoding="utf-8")
+    (tmp_path / "page.html").write_text(
+        "<p>x</p><!-- hub() --><p>y</p>\n", encoding="utf-8"
+    )
+    data = _build(tmp_path)
+    assert not any(
+        edge["relation"] == "references" and edge["source"] == "file:page.html"
+        for edge in data["links"]
+    )
+
+
+def test_java_package_import_resolves_via_suffix():
+    rels = {
+        "app/src/main/java/com/acme/app/Foo.java",
+        "app/src/main/java/com/acme/app/Bar.java",
+    }
+    index = G._build_import_suffix_index(rels)
+    resolved = G._resolve_import_to_rel(
+        "com.acme.app.Foo", "app/src/main/java/com/acme/app/Bar.java", rels, index
+    )
+    assert resolved == "app/src/main/java/com/acme/app/Foo.java"
+
+
+def test_java_ambiguous_suffix_is_not_linked():
+    rels = {"a/com/acme/Foo.java", "b/com/acme/Foo.java"}
+    index = G._build_import_suffix_index(rels)
+    resolved = G._resolve_import_to_rel("com.acme.Foo", "Main.java", rels, index)
+    assert resolved is None
+
+
+def test_java_external_import_is_not_linked():
+    rels = {"app/src/main/java/com/acme/app/Foo.java"}
+    index = G._build_import_suffix_index(rels)
+    resolved = G._resolve_import_to_rel(
+        "android.app.ProgressDialog",
+        "app/src/main/java/com/acme/app/Foo.java",
+        rels,
+        index,
+    )
+    assert resolved is None
+
+
+def test_java_package_imports_build_links(tmp_path):
+    (tmp_path / "app" / "src" / "main" / "java" / "com" / "acme").mkdir(parents=True)
+    base = tmp_path / "app" / "src" / "main" / "java" / "com" / "acme"
+    (base / "Foo.java").write_text(
+        "package com.acme;\npublic class Foo {}\n", encoding="utf-8"
+    )
+    (base / "Bar.java").write_text(
+        "package com.acme;\nimport com.acme.Foo;\npublic class Bar { Foo f; }\n",
+        encoding="utf-8",
+    )
+    data = _build(tmp_path)
+    java_links = [
+        edge
+        for edge in data["links"]
+        if edge["relation"] == "imports" and edge["source"].endswith("Bar.java")
+    ]
+    assert any(edge["target"].endswith("Foo.java") for edge in java_links)
+
+
+def test_schema_version_is_three():
+    assert G.GRAPH_SCHEMA_VERSION == 3
diff --git a/tests/test_mcp_servers.py b/tests/test_mcp_servers.py
index 318cf65..9873bb8 100644
--- a/tests/test_mcp_servers.py
+++ b/tests/test_mcp_servers.py
@@ -3050,11 +3050,11 @@ def _unified_fixture_repo(tmp: Path):


 def test_unified_graph_indexes_docs_and_sql():
-    """Schema 2: markdown sections, doc links, doc-symbol edges, SQL tables."""
+    """Schema 3: markdown sections, doc links, doc-symbol edges, SQL tables."""
     import json

     mod = _load_context_server_hardening()
-    assert mod.GRAPH_SCHEMA_VERSION == 2
+    assert mod.GRAPH_SCHEMA_VERSION == 3
     import tempfile

     with tempfile.TemporaryDirectory() as td:
@@ -3063,7 +3063,7 @@ def test_unified_graph_indexes_docs_and_sql():
         assert "✅ Success" in out, out
         graphs = sorted((repo / "context-reports").glob("graph_*.json"))
         data = json.loads(graphs[-1].read_text(encoding="utf-8"))
-        assert data["graph"]["schema_version"] == 2
+        assert data["graph"]["schema_version"] == 3
         ids = {n["id"] for n in data["nodes"]}
         assert "file:README.md" in ids
         assert "sec:README.md#signup-feature" in ids
@@ -3109,7 +3109,7 @@ def test_unified_graph_natural_query_and_undirected_arrows():
         )
         assert "hops" in p.lower(), p[:500]
         stats = mod.graph_stats(project_root=str(repo))
-        assert "Schema: 2" in stats, stats
+        assert "Schema: 3" in stats, stats


 def _client_fixture_repo(tmp: Path):
```
<!-- END_GIT_DIFF -->
