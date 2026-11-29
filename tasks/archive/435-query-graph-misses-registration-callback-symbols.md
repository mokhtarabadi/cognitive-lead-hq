# Task 435: query_graph misses registration callbacks

**File:** `tasks/archive/435-query-graph-misses-registration-callback-symbols.md`
**Source:** manager
**Type:** bug
**Status:** superseded
**Superseded-By:** `439-custom-context-tool-contract-hardening`
**Superseded-At:** `2026-11-29 06:58 UTC`

## Goal

Make named callbacks registered through registration APIs (`Parse.Cloud.define`, `Parse.Cloud.job`, etc.) first-class, round-trippable symbol nodes so `query_graph` exact match and `explain_node` resolve them.

## Manager's Notes

- Derived from GitHub issue `mokhtarabadi/cognitive-lead-hq#31` (OPEN, author mokhtarabadi, created 2026-11-28, no labels, no comments).
- Full issue text is preserved verbatim below.
- Correction to the issue's own test note: the issue proposes `npm test` in `mcp-context-server`, but this server is Python with pytest (`mcp-context-server/pyproject.toml`). `[INFERRED]` Use the repo's pytest suite; no npm project exists in that directory.
- Scope is the HQ's own MCP tooling (`mcp-context-server/`), which is permitted harness code per `AGENTS.md`.
- Living folder docs rule applies: `mcp-context-server/README.md` and `DECISIONS.md` must be inspected and updated with a dated ADR when the symbol contract changes.

## Source Issue (verbatim)

````markdown
# `query_graph` cannot find named callbacks registered with `Parse.Cloud.define`

## Summary
`query_graph` reports `No node matching 'getAiPersonaStats'` for a function that exists and is registered as `Parse.Cloud.define('getAiPersonaStats', async (request) => { ... })`, even though the graph reports complete coverage.

## Reproduction
1. Build graph on a repo containing `cloud/functions/analytics.js`.
2. In `cloud/functions/analytics.js`, define `Parse.Cloud.define('getAiPersonaStats', async (request) => { ... });`.
3. Call `tools.custom_context.build_graph(...)` with `cloud/**`.
4. Call `tools.custom_context.query_graph({ question: "getAiPersonaStats", top_n: 10 })`.
5. Call `tools.custom_context.explain_node({ label: "getAiPersonaStats" })`.

## Actual
- `query_graph` returns unrelated seeds (`trackAIPersonaFirstMessage`, `getMessage_cost_rate`, `getUser_message`) and does not include `getAiPersonaStats`.
- `explain_node` returns `No node matching 'getAiPersonaStats'`.
- Native `grep -n "getAiPersonaStats" cloud/functions/analytics.js` finds `cloud/functions/analytics.js:217`: `Parse.Cloud.define('getAiPersonaStats', async (request) => {`.

## Expected
- `getAiPersonaStats` is a first-class symbol node.
- Node ID is round-trippable, e.g. `sym:cloud/functions/analytics.js#getAiPersonaStats`.
- `query_graph` exact match wins.
- `explain_node` can resolve by printed ID or label.

## Evidence
- `cloud/functions/analytics.js:217` registers `getAiPersonaStats`.
- `cloud/functions/analytics.js:218` returns `trace('getAiPersonaStats', ...)`.
- `cloud/__tests__/analytics.test.js:556` tests `getAiPersonaStats`.
- Graph built with `cloud/**`, complete coverage `200/200 files, 322/322 docs`, still no `getAiPersonaStats` node.

## Root cause hypothesis
Signature extraction only indexes function declarations / methods / classes. `Parse.Cloud.define('name', async ...)` registers behavior under a string literal; the callback is anonymous; `Parse.Cloud.define('name', trace('name', ...))` etc. are not normalized into named symbols. Registration-only string literals are not linked.

## Proposed fix
- Extract registration APIs as symbol nodes: `Parse.Cloud.define`, `Parse.Cloud.job`, `Parse.Cloud.beforeSave`, `Parse.Cloud.afterSave`, `Parse.Cloud.beforeFind`, `Parse.Cloud.afterFind`, `Parse.Cloud.beforeDelete`, `Parse.Cloud.afterDelete`, `Parse.Cloud.defineFile`, etc.
- Symbol name = first string-literal argument.
- Keep source location at registration call.
- Add `registration` metadata and edge to callback symbol if one exists.
- Exact-name match in `query_graph` must win before token overlap.
- Support both `label` and printed `sym:path#name` in `explain_node`.
- Do not require renaming anonymous callbacks.

## Tests
- `Parse.Cloud.define('foo', async () => {})` creates `sym:file#foo`.
- `Parse.Cloud.job('bar', async () => {})` creates `sym:file#bar`.
- `query_graph("foo")` exact match wins.
- `explain_node(label="sym:file#foo")` resolves.
- No false symbol for dynamic registration `Parse.Cloud.define(name, ...)`.
- Run `npm test` in `mcp-context-server` and graph snapshot tests.

## Rollback
Revert registration extraction; keep existing symbol extraction unchanged. No data migration.
````

## Relevant Code Context

Verified against a scoped graph build (`mcp-context-server`, 260 nodes / 331 links, coverage 7/7 files + 2/2 docs, complete) and targeted reads:

- `mcp-context-server/graph.py:81` — `_GRAPH_SYMBOL_RE` requires a `class|interface|type|enum|struct|trait|def|fun|func` keyword. A line like `Parse.Cloud.define('foo', ...)` cannot match.
- `mcp-context-server/graph.py:138` — `_GRAPH_ARROW_RE` only matches `const|let <name> = async (...) =>|function`. Registration calls do not match.
- `mcp-context-server/graph.py:219` `_push_graph_symbol`, `:228` `_scan_js_like_symbols`, `:247` `_extract_graph_symbols` — the extraction pipeline indexes declarations only; there is no registration-call branch.
- `mcp-context-server/server.py:324` `query_graph`; `:344-356` already applies a `+50` exact-match bonus for label or id and kind weights (symbol 3, file 2, section 1). The exact-match ranking works; the missing node is the defect.
- `mcp-context-server/server.py:487` `explain_node`; `mcp-context-server/graph.py:1165-1174` `_find_graph_nodes` already tries exact printed ID first, then exact label, then a bounded substring fallback. Printed-ID resolution therefore works once the node exists.
- `mcp-context-server/README.md:25-26` — invariant: graph IDs round-trip and exact labels win.
- `mcp-context-server/DECISIONS.md:24-50` (ADR-002 through ADR-005) documents the extractor's declaration-only lineage. A new dated ADR is required for this contract change.
- Test surface: `tests/test_mcp_servers.py:2858` `test_graph_query_explain_path_god_stats`, `:2910` `test_graph_resolves_printed_ids_and_qualifies_god_nodes`, `:2928` `test_query_graph_prefers_symbols_over_sections`, `:3152` `test_client_graph_covers_mobile_frontend_and_markup`; `tests/test_hybrid_graph.py` for vector fallback.

## Local TODOs

- [ ] Add a registration-call extractor for `Parse.Cloud.*` APIs using the first string-literal argument as the symbol name; never emit a symbol for a dynamic (non-literal) first argument.
- [ ] Attach `registration` metadata and source location at the call site; link to an existing callback symbol only when one can be resolved.
- [ ] Add tests for `Parse.Cloud.define`, `Parse.Cloud.job`, exact-match precedence in `query_graph`, `explain_node` by printed ID, and the dynamic-name negative case.
- [ ] Update `mcp-context-server/README.md` and append a dated ADR to `mcp-context-server/DECISIONS.md`.
- [ ] Verify with `rtk test pytest ...` and record evidence.

## Acceptance Criteria

- [ ] `Parse.Cloud.define('foo', async () => {})` produces `sym:<file>#foo` with the registration call as source location.
- [ ] `Parse.Cloud.job('bar', async () => {})` produces `sym:<file>#bar`.
- [ ] `query_graph("foo")` ranks the exact symbol first, ahead of token-overlap seeds.
- [ ] `explain_node` resolves both the bare label `foo` and the printed ID `sym:<file>#foo`.
- [ ] Dynamic registration `Parse.Cloud.define(name, ...)` produces no false symbol.
- [ ] Existing declaration-based symbol extraction is unchanged (no regressions).
- [ ] `mcp-context-server/README.md` and `DECISIONS.md` reflect the new node kind and ADR.

## Verification Evidence

- **Test command:** rtk test pytest tests/test_hybrid_graph.py tests/test_mcp_servers.py -q
- **Expected result:** all targeted graph and MCP server tests pass, exit code 0.
- **Actual result:** _(The Hands fill this during execution)_
- **Exit code:** _(The Hands fill this during execution)_

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Broad `Parse.Cloud.*` matching could create false symbols from strings or comments; per-file 200-symbol cap and `seen` dedup in `graph.py:219-225` must remain intact. A new node kind could shift `god_nodes` degree ranking.
- **Rollback plan:** Revert the registration extractor and its tests, restore `README.md`/`DECISIONS.md`, keep existing declaration extraction unchanged. Graph JSON rebuilds from source; no data migration.

---

> **Superseded:** This task was bundled into META task `439-custom-context-tool-contract-hardening` and archived on 2026-11-29 06:58 UTC. See `tasks/backlog/439-custom-context-tool-contract-hardening.md` (or its Kanban successor) for the unified execution. History preserved via `git log --follow -- tasks/archive/435-query-graph-misses-registration-callback-symbols.md`.

## Execution Log & Reasoning

_(The Hands: Manually log your technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->
