# Task 439: custom-context-tool-contract-hardening

**File:** `tasks/completed/439-custom-context-tool-contract-hardening.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-11-29T08:53:43Z
**Submitted:** 2026-11-29T06:51:01Z
**Started:** 2026-11-29T05:59:00Z
**Supersedes:** [435, 436, 437, 438]
**Meta:** true
**Created:** 2026-11-29 05:58 UTC
**Bundled:** 4 tasks

## Supersedes

This META supersedes 4 source task(s). Each one is archived to `tasks/archive/` with a `**Superseded-By:** 439-custom-context-tool-contract-hardening` marker and stays reachable via `git log --oneline --follow -- tasks/archive/<id>-*.md`:

- `435` — query_graph misses registration callbacks
- `436` — explain_node rejects id alias
- `437` — extract_signatures rejects path alias
- `438` — stage_and_inject_diff injects trailing whitespace

Execution is all-or-nothing: every line of `## Bundled Checklist (All-or-Nothing)` must pass, otherwise the whole META is `QA_REJECTED` and returns to `in-progress`. A partial close is forbidden.

## Goal

Unified execution of 4 related small tasks as a single META task to eliminate sequential overhead. This META bundles tasks [435, 436, 437, 438] — "custom-context-tool-contract-hardening" — into one branch, one diff, and one QA gate (all-or-nothing). Every requirement below is preserved **verbatim** from its source task; no summarization or omission is allowed.

> ⚠️ **Guardrail Warning:** Combined source size is 576 LOC (> 400). Unified META diff may be large and hard to review. Consider splitting into two METAs.

**Source IDs:** [435, 436, 437, 438]
**Next ID:** 439 (discovered via `find tasks -name "*.md" | sort -n | tail -1 +1`)
**Archive Policy:** Source files will be moved to `tasks/archive/` with `superseded-by: 439-custom-context-tool-contract-hardening` and remain reachable via `git log --follow` (never purged until META is completed).

## Manager's Notes

**Bundle Decision (2026-08-21):** Manager requested fully automatic bundling with archive (not purge). This META was generated deterministically by the `bundle_tasks` MCP tool to execute 4 small related tasks together and speed up turnaround.

**Mode Lock (2026-11-29):** Manager ordered "full autopilot mode". Autopilot is LOCKED for this task. The plan-approval gate, Relay questions, QA/review chain, and closure approval remain mandatory. No autonomous commit; ZAC holds.

**Traceability:**
- Supersedes [435, 436, 437, 438] — see per-source verbatim blocks below
- Archive: each source moved via `git mv` to `tasks/archive/` with `**Superseded-By:** 439-custom-context-tool-contract-hardening` header + superseded footer
- Rollback: `git mv tasks/archive/<id>-*.md tasks/backlog/` + delete META file

**Guardrails Applied:**
- Cap 6 per bundle — this bundle has 4 (✅ within cap)
- Verbatim preservation — every source Goal/AC/TODO/Risk copied verbatim below (SHA comparison available in bundler dry-run)
- Diff-size check — combined 576 LOC (⚠️ exceeds 400 — consider split)

## Source Bundles (Verbatim Preservation)

The following blocks are **verbatim copies** of each source task's critical sections. They are the source of truth; the checklist that follows is derived from them. Do not edit them manually — they were extracted by the bundler to guarantee zero omission.

### Source Task 435: query_graph misses registration callbacks

**Original File:** `/home/mohammad/cognitive-lead-hq/tasks/backlog/435-query-graph-misses-registration-callback-symbols.md` → `tasks/archive/435-query-graph-misses-registration-callback-symbols.md` (after bundling)

**Title:** query_graph misses registration callbacks

#### Goal (verbatim)

Make named callbacks registered through registration APIs (`Parse.Cloud.define`, `Parse.Cloud.job`, etc.) first-class, round-trippable symbol nodes so `query_graph` exact match and `explain_node` resolve them.

#### Manager's Notes (verbatim)

- Derived from GitHub issue `mokhtarabadi/cognitive-lead-hq#31` (OPEN, author mokhtarabadi, created 2026-11-28, no labels, no comments).
- Full issue text is preserved verbatim below.
- Correction to the issue's own test note: the issue proposes `npm test` in `mcp-context-server`, but this server is Python with pytest (`mcp-context-server/pyproject.toml`). `[INFERRED]` Use the repo's pytest suite; no npm project exists in that directory.
- Scope is the HQ's own MCP tooling (`mcp-context-server/`), which is permitted harness code per `AGENTS.md`.
- Living folder docs rule applies: `mcp-context-server/README.md` and `DECISIONS.md` must be inspected and updated with a dated ADR when the symbol contract changes.

#### Acceptance Criteria (verbatim)

- [ ] `Parse.Cloud.define('foo', async () => {})` produces `sym:<file>#foo` with the registration call as source location.
- [ ] `Parse.Cloud.job('bar', async () => {})` produces `sym:<file>#bar`.
- [ ] `query_graph("foo")` ranks the exact symbol first, ahead of token-overlap seeds.
- [ ] `explain_node` resolves both the bare label `foo` and the printed ID `sym:<file>#foo`.
- [ ] Dynamic registration `Parse.Cloud.define(name, ...)` produces no false symbol.
- [ ] Existing declaration-based symbol extraction is unchanged (no regressions).
- [ ] `mcp-context-server/README.md` and `DECISIONS.md` reflect the new node kind and ADR.

#### Local TODOs (verbatim)

- [ ] Add a registration-call extractor for `Parse.Cloud.*` APIs using the first string-literal argument as the symbol name; never emit a symbol for a dynamic (non-literal) first argument.
- [ ] Attach `registration` metadata and source location at the call site; link to an existing callback symbol only when one can be resolved.
- [ ] Add tests for `Parse.Cloud.define`, `Parse.Cloud.job`, exact-match precedence in `query_graph`, `explain_node` by printed ID, and the dynamic-name negative case.
- [ ] Update `mcp-context-server/README.md` and append a dated ADR to `mcp-context-server/DECISIONS.md`.
- [ ] Verify with `rtk test pytest ...` and record evidence.

#### Risk & Rollback (verbatim)

- **Risk:** Broad `Parse.Cloud.*` matching could create false symbols from strings or comments; per-file 200-symbol cap and `seen` dedup in `graph.py:219-225` must remain intact. A new node kind could shift `god_nodes` degree ranking.
- **Rollback plan:** Revert the registration extractor and its tests, restore `README.md`/`DECISIONS.md`, keep existing declaration extraction unchanged. Graph JSON rebuilds from source; no data migration.

#### Source Issue (verbatim) (verbatim)

````markdown
# `query_graph` cannot find named callbacks registered with `Parse.Cloud.define`

#### Summary (verbatim)

`query_graph` reports `No node matching 'getAiPersonaStats'` for a function that exists and is registered as `Parse.Cloud.define('getAiPersonaStats', async (request) => { ... })`, even though the graph reports complete coverage.

#### Reproduction (verbatim)

1. Build graph on a repo containing `cloud/functions/analytics.js`.
2. In `cloud/functions/analytics.js`, define `Parse.Cloud.define('getAiPersonaStats', async (request) => { ... });`.
3. Call `tools.custom_context.build_graph(...)` with `cloud/**`.
4. Call `tools.custom_context.query_graph({ question: "getAiPersonaStats", top_n: 10 })`.
5. Call `tools.custom_context.explain_node({ label: "getAiPersonaStats" })`.

#### Actual (verbatim)

- `query_graph` returns unrelated seeds (`trackAIPersonaFirstMessage`, `getMessage_cost_rate`, `getUser_message`) and does not include `getAiPersonaStats`.
- `explain_node` returns `No node matching 'getAiPersonaStats'`.
- Native `grep -n "getAiPersonaStats" cloud/functions/analytics.js` finds `cloud/functions/analytics.js:217`: `Parse.Cloud.define('getAiPersonaStats', async (request) => {`.

#### Expected (verbatim)

- `getAiPersonaStats` is a first-class symbol node.
- Node ID is round-trippable, e.g. `sym:cloud/functions/analytics.js#getAiPersonaStats`.
- `query_graph` exact match wins.
- `explain_node` can resolve by printed ID or label.

#### Evidence (verbatim)

- `cloud/functions/analytics.js:217` registers `getAiPersonaStats`.
- `cloud/functions/analytics.js:218` returns `trace('getAiPersonaStats', ...)`.
- `cloud/__tests__/analytics.test.js:556` tests `getAiPersonaStats`.
- Graph built with `cloud/**`, complete coverage `200/200 files, 322/322 docs`, still no `getAiPersonaStats` node.

#### Root cause hypothesis (verbatim)

Signature extraction only indexes function declarations / methods / classes. `Parse.Cloud.define('name', async ...)` registers behavior under a string literal; the callback is anonymous; `Parse.Cloud.define('name', trace('name', ...))` etc. are not normalized into named symbols. Registration-only string literals are not linked.

#### Proposed fix (verbatim)

- Extract registration APIs as symbol nodes: `Parse.Cloud.define`, `Parse.Cloud.job`, `Parse.Cloud.beforeSave`, `Parse.Cloud.afterSave`, `Parse.Cloud.beforeFind`, `Parse.Cloud.afterFind`, `Parse.Cloud.beforeDelete`, `Parse.Cloud.afterDelete`, `Parse.Cloud.defineFile`, etc.
- Symbol name = first string-literal argument.
- Keep source location at registration call.
- Add `registration` metadata and edge to callback symbol if one exists.
- Exact-name match in `query_graph` must win before token overlap.
- Support both `label` and printed `sym:path#name` in `explain_node`.
- Do not require renaming anonymous callbacks.

#### Tests (verbatim)

- `Parse.Cloud.define('foo', async () => {})` creates `sym:file#foo`.
- `Parse.Cloud.job('bar', async () => {})` creates `sym:file#bar`.
- `query_graph("foo")` exact match wins.
- `explain_node(label="sym:file#foo")` resolves.
- No false symbol for dynamic registration `Parse.Cloud.define(name, ...)`.
- Run `npm test` in `mcp-context-server` and graph snapshot tests.

#### Rollback (verbatim)

Revert registration extraction; keep existing symbol extraction unchanged. No data migration.
````

#### Relevant Code Context (verbatim)

Verified against a scoped graph build (`mcp-context-server`, 260 nodes / 331 links, coverage 7/7 files + 2/2 docs, complete) and targeted reads:

- `mcp-context-server/graph.py:81` — `_GRAPH_SYMBOL_RE` requires a `class|interface|type|enum|struct|trait|def|fun|func` keyword. A line like `Parse.Cloud.define('foo', ...)` cannot match.
- `mcp-context-server/graph.py:138` — `_GRAPH_ARROW_RE` only matches `const|let <name> = async (...) =>|function`. Registration calls do not match.
- `mcp-context-server/graph.py:219` `_push_graph_symbol`, `:228` `_scan_js_like_symbols`, `:247` `_extract_graph_symbols` — the extraction pipeline indexes declarations only; there is no registration-call branch.
- `mcp-context-server/server.py:324` `query_graph`; `:344-356` already applies a `+50` exact-match bonus for label or id and kind weights (symbol 3, file 2, section 1). The exact-match ranking works; the missing node is the defect.
- `mcp-context-server/server.py:487` `explain_node`; `mcp-context-server/graph.py:1165-1174` `_find_graph_nodes` already tries exact printed ID first, then exact label, then a bounded substring fallback. Printed-ID resolution therefore works once the node exists.
- `mcp-context-server/README.md:25-26` — invariant: graph IDs round-trip and exact labels win.
- `mcp-context-server/DECISIONS.md:24-50` (ADR-002 through ADR-005) documents the extractor's declaration-only lineage. A new dated ADR is required for this contract change.
- Test surface: `tests/test_mcp_servers.py:2858` `test_graph_query_explain_path_god_stats`, `:2910` `test_graph_resolves_printed_ids_and_qualifies_god_nodes`, `:2928` `test_query_graph_prefers_symbols_over_sections`, `:3152` `test_client_graph_covers_mobile_frontend_and_markup`; `tests/test_hybrid_graph.py` for vector fallback.

#### Verification Evidence (verbatim)

- **Test command:** rtk test pytest tests/test_hybrid_graph.py tests/test_mcp_servers.py -q
- **Expected result:** all targeted graph and MCP server tests pass, exit code 0.
- **Actual result:** _(The Hands fill this during execution)_
- **Exit code:** _(The Hands fill this during execution)_

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

---

### Source Task 436: explain_node rejects id alias

**Original File:** `/home/mohammad/cognitive-lead-hq/tasks/backlog/436-explain-node-rejects-id-alias.md` → `tasks/archive/436-explain-node-rejects-id-alias.md` (after bundling)

**Title:** explain_node rejects id alias

#### Goal (verbatim)

Align `custom_context.explain_node` with the documented ID contract: accept `id` (and `node_id`) as aliases of `label`, resolve printed IDs and bare labels deterministically, and report ambiguity structurally instead of choosing at random.

#### Manager's Notes (verbatim)

- Derived from GitHub issue `mokhtarabadi/cognitive-lead-hq#32` (OPEN, author mokhtarabadi, created 2026-11-28, no labels, no comments).
- Full issue text is preserved verbatim below.
- Important discovered nuance: `_find_graph_nodes` already resolves printed IDs first (`graph.py:1165-1169`). The reported failure is schema validation rejecting `id`, not missing ID resolution. Keep `label` backward compatible and do not rewrite the resolver unnecessarily.
- `code-search` skill has two copies that must stay in sync (memory `quirks/code_search_skill_sync_pattern`): `skill-templates/code-search/SKILL.md` is the source of truth and `~/.config/opencode/skills/code-search/SKILL.md` is the deployed global copy. Update both when the documented contract changes.
- Living folder docs rule applies: `mcp-context-server/README.md` and `DECISIONS.md` must be updated with the widened tool contract.

#### Acceptance Criteria (verbatim)

- [ ] `explain_node({ id: "..." })` resolves a node and succeeds.
- [ ] `explain_node({ node_id: "..." })` resolves a node and succeeds.
- [ ] `explain_node({ label: "..." })` still works unchanged.
- [ ] `sym:path#name`, `file:path`, and `sec:path#slug` all resolve through every accepted alias.
- [ ] An ambiguous bare label returns an explicit `AMBIGUOUS` result rather than an arbitrary node.
- [ ] A missing node returns a stable error message.
- [ ] Supplying conflicting aliases either picks `id` deterministically or returns a clear conflict error, as documented.
- [ ] Both skill copies and the slice README/DECISIONS describe the actual schema.

#### Local TODOs (verbatim)

- [ ] Widen `explain_node` signature to accept optional `id`, `node_id` and `label`, requiring at least one; define conflict behavior when several are supplied.
- [ ] Delegate all three to the existing `_find_graph_nodes` resolution path; add a structured ambiguity result without breaking the existing string response for current `label` callers.
- [ ] Update the tool docstring to document `sym:...`, `file:...`, `sec:...` and bare-label behavior.
- [ ] Update both copies of the `code-search` skill and `mcp-context-server/README.md`; append a dated ADR to `DECISIONS.md`.
- [ ] Add tests for `id`, `node_id`, `label`, printed IDs, ambiguous labels, no-match, and backward compatibility.
- [ ] Verify with `rtk test pytest ...` and record evidence.

#### Risk & Rollback (verbatim)

- **Risk:** Widening the schema can break the pinned 15-tool catalog check or agent-facing output assertions if return text shape changes. Ambiguity handling must not silently pick a wrong node.
- **Rollback plan:** Restore the `label`-only signature and original response strings, correct the skill docs instead, remove the new tests. No data change; no graph migration.

#### Source Issue (verbatim) (verbatim)

````markdown
# `explain_node` rejects `id` although docs require printed round-trippable node IDs

#### Summary (verbatim)

`custom_context.explain_node` accepts only `label`, but the code-search skill says printed IDs are round-trippable and should be preferred. Passing `id` fails schema validation; passing `label="sym:..."` depends on separate matching behavior and has no documented fallback.

#### Reproduction (verbatim)

```js
await tools.custom_context.explain_node({ id: "getAiPersonaStats", project_root: "/repo" });
```
Actual error:
```text
Invalid arguments for tool "custom_context_explain_node":
- label: Missing key
```
Observed call included `{ id, project_root }`, no `label`.

#### Expected (verbatim)

- `id` accepted as an alias for `label`.
- `label` accepts bare label or printed ID `sym:path#name`, `file:path`, `sec:path#slug`.
- If both are provided, `id` wins or returns a clear conflict.
- Docs match the actual schema.

#### Evidence (verbatim)

- Tool signature from `search`: `explain_node({ label: string, graph_path?, project_root? })`.
- Code-search skill says: `IDs are round-trippable. sym:path#name, sec:path#slug, file:path all work in explain_node and shortest_path. Bare labels still work...`.
- Calling `id` returned `label: Missing key`.
- `explain_node(label="getAiPersonaStats")` returned no match for `cloud/functions/analytics.js:217` (see separate `query_graph` issue).

#### Root cause hypothesis (verbatim)

Schema uses `label` only. Skill docs and system prompts describe a broader `id`/label contract. Node-ID resolution is not aligned with schema validation.

#### Proposed fix (verbatim)

1. Change schema to `{ id?: string, label?: string, node_id?: string, graph_path?, project_root? }`, require one.
2. Resolve exact printed ID first, then stable aliases, then bare label; never guess when ambiguous.
3. Return structured `matches` when ambiguous.
4. Update `code-search` skill and tool description.
5. Keep `label` backward compatible.

#### Tests (verbatim)

- `id` works.
- `label` works.
- `node_id` works.
- `sym:...`, `file:...`, `sec:...` work.
- Ambiguous bare label returns `AMBIGUOUS` not random choice.
- No match returns stable error.
- Existing `label` callers still pass.

#### Rollback (verbatim)

Keep `label`-only schema; correct docs. No data change.
````

#### Relevant Code Context (verbatim)

- `mcp-context-server/server.py:486-489` — current signature `explain_node(label: str, graph_path: str | None = None, project_root: str | None = None)`. The `@_project_tool` decorator at `:486` exposes this exact signature, so an `id` argument is rejected before the function body runs.
- `mcp-context-server/server.py:495-507` — validates `label` is a non-empty string; on multiple matches returns a human-readable `Ambiguous '<label>' (N matches: ...)` string, not structured `matches`.
- `mcp-context-server/server.py:500-525` — resolution delegates to `_find_graph_nodes`, then renders ID, source, type, degree and up to 20 connections.
- `mcp-context-server/graph.py:1165-1174` — `_find_graph_nodes` already tries exact `id`, then exact lowercased label, then a substring fallback capped at 5. Printed IDs `sym:...`, `file:...`, `sec:...` therefore resolve when passed through `label`.
- `mcp-context-server/README.md:25` — states IDs round-trip in `explain_node` and `shortest_path`, bare labels remain supported.
- `skill-templates/code-search/SKILL.md:64` — "IDs are round-trippable. `sym:path#name`, `sec:path#slug`, `file:path` all work in `explain_node` and `shortest_path`. Bare labels still work but can be ambiguous ... prefer the printed ID." This claim conflicts with the actual schema.
- Deployed global copy of the skill must be updated in lockstep (memory `quirks/code_search_skill_sync_pattern`).
- Tool-surface tests: `tests/test_mcp_servers.py:2858` `test_graph_query_explain_path_god_stats`, `:2910` printed-ID resolution; `tests/test_tool_catalog_truth.py` pins live tool names; `tests/test_agent_facing_tool_outputs.py` pins agent-addressed return text.

#### Verification Evidence (verbatim)

- **Test command:** rtk test pytest tests/test_mcp_servers.py tests/test_tool_catalog_truth.py tests/test_agent_facing_tool_outputs.py -q
- **Expected result:** all targeted MCP tool, catalog-truth, and agent-facing-output tests pass, exit code 0.
- **Actual result:** _(The Hands fill this during execution)_
- **Exit code:** _(The Hands fill this during execution)_

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

---

### Source Task 437: extract_signatures rejects path alias

**Original File:** `/home/mohammad/cognitive-lead-hq/tasks/backlog/437-extract-signatures-path-alias.md` → `tasks/archive/437-extract-signatures-path-alias.md` (after bundling)

**Title:** extract_signatures rejects path alias

#### Goal (verbatim)

Accept `path` as a backward-compatible alias for `extract_signatures`' `file_path`, reject conflicting aliases clearly, and make `max_chars` truncation explicit and truthful.

#### Manager's Notes (verbatim)

- Derived from GitHub issue `mokhtarabadi/cognitive-lead-hq#33` (OPEN, author mokhtarabadi, created 2026-11-28, no labels, no comments).
- Full issue text is preserved verbatim below.
- `code-search` skill has two copies that must stay in sync (memory `quirks/code_search_skill_sync_pattern`): `skill-templates/code-search/SKILL.md` (source of truth) and `~/.config/opencode/skills/code-search/SKILL.md` (deployed copy).
- Memory `quirks/extract_signatures_file_write_fix` records a prior fix: this tool must keep writing its report under `context-reports/` and returning the report path. Do not regress that contract while changing argument handling.
- Living folder docs rule applies: `mcp-context-server/README.md` and `DECISIONS.md` must be updated.

#### Acceptance Criteria (verbatim)

- [ ] `file_path` continues to work exactly as before, including directory input and report path return.
- [ ] `path` works as an alias with identical behavior.
- [ ] Supplying both `path` and `file_path` returns a clear conflict error.
- [ ] `max_chars` clamping semantics are documented and truncation reports are truthful (`truncated`, `original_chars`, `returned_chars`).
- [ ] Directory recursion remains capped at 200 files; Markdown/HTML/JSON still report no structural signatures.
- [ ] Both skill copies and the slice README/DECISIONS document the actual argument contract.

#### Local TODOs (verbatim)

- [ ] Add optional `path: str | None = None` while keeping `file_path` canonical; return a clear error if both are supplied, and require at least one.
- [ ] Preserve path confinement, directory 200-file cap, report write, and return-path behavior unchanged.
- [ ] Make truncation explicit in the return text with `truncated`, `original_chars`, and `returned_chars`; decide and document `max_chars=0` / `1` clamping semantics.
- [ ] Update the tool docstring, both copies of the code-search skill, and `mcp-context-server/README.md`; append a dated ADR to `DECISIONS.md`.
- [ ] Add tests for `file_path`, `path`, conflict, small/zero/large `max_chars`, directory cap, unsupported formats, and truthful truncation.
- [ ] Verify with `rtk test pytest ...` and record evidence.

#### Risk & Rollback (verbatim)

- **Risk:** An added optional argument changes the exposed signature and may affect catalog-truth tests. Truncation metadata in the return string may break callers that parse the success line. The 2000-char clamp could still contradict a requested smaller cap.
- **Rollback plan:** Revert to `file_path`-only signature and original truncation text, restore skill docs, remove new tests. No data change; existing reports remain valid.

#### Source Issue (verbatim) (verbatim)

````markdown
# `extract_signatures` rejects `path` although code-search docs call it `path`

#### Summary (verbatim)

`custom_context.extract_signatures` accepts `file_path`, but the code-search skill says "One file or directory" and does not consistently show `file_path`. Passing `path` fails schema validation, causing agents to guess.

#### Reproduction (verbatim)

```js
await tools.custom_context.extract_signatures({ path: "cloud/jobs/aiEngagement.js", project_root: "/repo" });
```
Actual error:
```text
Invalid arguments for tool "custom_context_extract_signatures":
- file_path: Missing key
Arguments provided: { path, project_root, max_chars }
```

#### Expected (verbatim)

- `file_path` remains canonical.
- `path` accepted as a backward-compatible alias.
- `max_chars` documented.
- Clear error if both `path` and `file_path` conflict.
- `max_chars` must cap output and report truncation.

#### Evidence (verbatim)

- `search` returns signature: `extract_signatures({ file_path: string, project_root?, max_chars? })`.
- Calling `path` returned `file_path: Missing key`.
- Retrying with `file_path` worked.
- Code-search skill section says `custom_context_extract_signatures` on a file or directory and uses `path/to`, not exact arg name.

#### Root cause hypothesis (verbatim)

Tool schema uses `file_path`, docs/skill examples use `path`, no alias. `max_chars` output cap isn't described precisely in docs.

#### Proposed fix (verbatim)

1. Accept `path` alias.
2. Reject `path` + `file_path` both with clear message.
3. Document `max_chars` semantics and `truncated`.
4. Return `truncated: true`, `original_chars`, `returned_chars`.
5. Align `code-search` skill and tool description.

#### Tests (verbatim)

- `file_path` works.
- `path` works.
- Both conflict errors.
- `max_chars=1`, `max_chars=0`, `max_chars` huge.
- Directory recursion still capped 200 files.
- Markdown/HTML/JSON explicit no signatures.
- Output `truncated` truthful.

#### Rollback (verbatim)

Keep `file_path`; update docs. No data change.
````

#### Relevant Code Context (verbatim)

- `mcp-context-server/server.py:884-887` — `@_project_tool` decorator and signature `extract_signatures(file_path: str, project_root: str | None = None, max_chars: int = 12000)`. A `path` argument is rejected by schema validation before entry.
- `mcp-context-server/server.py:899-916` — path resolution against `workspace_root`, escape rejection, existence check; directory targets are collected and sliced to `[:200]` at `:914`.
- `mcp-context-server/server.py:942-966` — inline result assembly, report write, truncation clamp `cap = max(2000, min(int(max_chars), 60000))`, and a plain-text truncation marker `... (inline cap N chars; full text in the report)`. There is no `truncated`, `original_chars`, or `returned_chars` field in the return string. Note the clamp means `max_chars=0` or `1` silently becomes 2000, which conflicts with the issue's cap-truthfulness expectation.
- `mcp-context-server/signatures.py:180` — `_extract_via_regex(..., max_matches: int = 200)`, the shared 200-match cap from ADR-014 (`DECISIONS.md:10-15`).
- `mcp-context-server/README.md:11` — describes `signatures.py` as tree-sitter extraction with regex fallback.
- `skill-templates/code-search/SKILL.md:32` — describes `custom_context_extract_signatures` as accepting "one file or a directory" and uses `path/to` prose without naming `file_path`; global copy must be updated too.
- Memory `quirks/extract_signatures_file_write_fix` — report-writing behavior is a previously fixed contract and must be preserved.
- Test surface: `tests/test_mcp_servers.py:2985` `test_extract_signatures_inline_and_directory`, `:2635` `test_process_source_file_too_large_attaches_signatures`; `tests/test_tool_catalog_truth.py` pins tool names.

#### Verification Evidence (verbatim)

- **Test command:** rtk test pytest tests/test_mcp_servers.py tests/test_tool_catalog_truth.py -q
- **Expected result:** all targeted MCP server and tool-catalog tests pass, exit code 0.
- **Actual result:** _(The Hands fill this during execution)_
- **Exit code:** _(The Hands fill this during execution)_

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

---

### Source Task 438: stage_and_inject_diff injects trailing whitespace

**Original File:** `/home/mohammad/cognitive-lead-hq/tasks/backlog/438-stage-diff-trailing-whitespace.md` → `tasks/archive/438-stage-diff-trailing-whitespace.md` (after bundling)

**Title:** stage_and_inject_diff injects trailing whitespace

#### Goal (verbatim)

Guarantee that `stage_and_inject_diff` injects a whitespace-clean factual diff and leaves both staged and unstaged trees passing `git diff --check`, without any manual `git add` or breach of ZAC.

#### Manager's Notes (verbatim)

- Derived from GitHub issue `mokhtarabadi/cognitive-lead-hq#34` (OPEN, author mokhtarabadi, created 2026-11-28, no labels, no comments).
- Full issue text is preserved verbatim below.
- Adjacent surface: `qa_transition` uses the same injection pattern (`mcp-context-server/server.py:1401`, `:1408-1419`) and likely shares the defect. Assess it in scope; do not silently widen beyond diff injection hygiene.
- `skip_add` semantics must remain intact (ADR-008, `mcp-context-server/DECISIONS.md:73-78`).
- Living folder docs rule applies: update `mcp-context-server/README.md` and append a dated ADR to `DECISIONS.md`.
- Transcription note: the issue's reproduction block contains a line consisting of `+` followed by one literal trailing space. It is written below as `+␠` (␠ = symbol for space) because the task-file linter rejects trailing whitespace. This is the only change to the verbatim issue text.

#### Acceptance Criteria (verbatim)

- [ ] Injected `Factual Git Diff` contains no trailing whitespace, including no `+ ` blank lines.
- [ ] `git diff --check` and `git diff --cached --check` both exit 0 after a normal call.
- [ ] `lint_task_file` still passes on the injected task file and the diff block remains valid Markdown.
- [ ] No non-task files are staged; ZAC is preserved (no agent-run `git add`).
- [ ] `skip_add=True` still leaves the index untouched and never restages.
- [ ] Original code blobs are not altered by the whitespace trim.
- [ ] `qa_transition` injection is either fixed or explicitly documented as out of scope with evidence.

#### Local TODOs (verbatim)

- [ ] Normalize trailing whitespace on every injected diff line (including bare `+ ` lines) without mutating original source blobs.
- [ ] Decide and implement index/worktree synchronization after injection, preserving `skip_add=True` semantics exactly.
- [ ] Add internal `git diff --check` and `git diff --cached --check` validation before returning a success message.
- [ ] Assess and patch the same injection pattern in `qa_transition` if it reproduces.
- [ ] Add regression tests for clean checks, valid Markdown block, no foreign files staged, and no `git add` bypass.
- [ ] Update `mcp-context-server/README.md` and append a dated ADR to `DECISIONS.md`.
- [ ] Verify with `rtk test pytest ...` and record evidence.

#### Risk & Rollback (verbatim)

- **Risk:** Restaging after injection can overwrite parallel-session hunk surgery; the `skip_add=True` path and pre-staged warning must remain authoritative. Trimming the diff text could hide meaningful whitespace changes in source code if applied to code blobs instead of the rendered diff.
- **Rollback plan:** Disable the auto-trim and internal checks, restore the original injection block, keep manual cleanup possible. No data change; restore `README.md`/`DECISIONS.md` text.

#### Source Issue (verbatim) (verbatim)

````markdown
# `stage_and_inject_diff` injects trailing whitespace and leaves staged diff unclean

#### Summary (verbatim)

`custom_context.stage_and_inject_diff` stages files, then injects a factual diff into the task file, but generated `Factual Git Diff` lines can contain trailing whitespace. This breaks `git diff --check` and `git diff --cached --check`, and a subsequent re-stage can reintroduce it.

#### Reproduction (verbatim)

1. Stage task + code with `custom_context_stage_and_inject_diff`.
2. Run `git diff --check` or `git diff --cached --check`.
Actual examples from a `tasks/*.md` file:
```text
tasks/qa/example.md:214: trailing whitespace.
+␠
...
Exit code: 2
```
3. Edit the task file to remove trailing whitespace.
4. Re-stage; injection can add whitespace again; cached check still fails.

#### Expected (verbatim)

- Injected diff contains no trailing whitespace.
- Staged and unstaged trees are `git diff --check` clean.
- No `git add` needed manually; ZAC stays intact.

#### Evidence (verbatim)

- `custom_context_stage_and_inject_diff` inserted `+ ` blank lines in `Factual Git Diff`.
- Worktree had no `grep -n ' $'` hits while `git diff --cached --check` still failed.
- `lint_task_file` passed despite `git diff --cached --check` failing.
- Project rule requires `git diff --check` exit 0.

#### Root cause hypothesis (verbatim)

Diff renderer emits added blank lines with a space; injection happens after staging; no final whitespace trim + restage.

#### Proposed fix (verbatim)

1. Strip trailing whitespace from every injected line, especially `+` blank lines.
2. Trim generated diff separately; don't mutate original code blobs.
3. Stage after injection or expose `restage_after_inject`.
4. Run internal `git diff --check` + `git diff --cached --check` before return.
5. If task-file mutation occurs, ensure index matches final worktree.
6. Keep `skip_add` semantics.

#### Tests (verbatim)

- No `+ ` trailing-space lines.
- No ` ` blank lines.
- `git diff --check` + `git diff --cached --check` clean.
- `lint_task_file` still passes.
- `Factual Git Diff` block remains valid Markdown.
- No non-task files staged.
- No `git add` bypass.

#### Rollback (verbatim)

Skip auto-trim; manual cleanup still possible. No data change.
````

#### Relevant Code Context (verbatim)

- `mcp-context-server/server.py:1010-1015` — `stage_and_inject_diff(task_file_path, modified_files=[], project_root=None, skip_add=False)`.
- `mcp-context-server/server.py:1037-1093` — `files_to_stage = modified_files + [task_file_path]`; `skip_add=True` leaves the index untouched; default path calls `git add -- <files>` at `:1078-1083` and warns about pre-existing staged hunks.
- `mcp-context-server/server.py:1095-1106` — staged diff extracted with `git diff --staged -- . :!tasks/`, then wrapped verbatim into `diff_block = "\n```diff\n{diff_text}\n```\n"`. No whitespace normalization occurs here.
- `mcp-context-server/server.py:1112-1129` — greedy regex replaces the whole `BEGIN_GIT_DIFF`/`END_GIT_DIFF` region **after** staging. The injected task-file change is therefore not staged, so index and worktree diverge.
- `mcp-context-server/server.py:1141-1142` — broad exception handler returns an error string; no `git diff --check` gate exists.
- `mcp-context-server/server.py:1401`, `:1408-1419` — `qa_transition` repeats the same staged-diff extraction and post-move injection pattern; same whitespace and index-sync exposure.
- `mcp-context-server/DECISIONS.md:73-78` (ADR-008) — `skip_add` contract: when true, the tool must never touch the index and only extract + inject. Any restage logic must respect this.
- `mcp-context-server/README.md:19`, `:31-32` — ZAC enforcement point and staging index-safety invariants.
- `docs/conventions.md:170-173` — native edit-tool discipline; MCP staging is the only allowed index writer.
- Test surface: `tests/test_mcp_servers.py:1117` `test_stage_and_inject_diff_with_ignored_context_reports`, `:3414` `test_stage_skip_add_preserves_index`, `:3444` `test_stage_warns_on_preexisting_staged`, `:3473` `test_stage_default_no_warning_clean`.

#### Verification Evidence (verbatim)

- **Test command:** rtk test pytest tests/test_mcp_servers.py -q
- **Expected result:** all targeted MCP server staging tests pass, exit code 0.
- **Actual result:** _(The Hands fill this during execution)_
- **Exit code:** _(The Hands fill this during execution)_

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

> Additional gate: `git diff --check` and `git diff --cached --check` must both exit 0 on the worktree after staging; record both commands and exit codes here during execution.

---


## Bundled Checklist (All-or-Nothing)

> **QA Gate (all-or-nothing):** Every line below maps to one source acceptance criterion. If ANY line fails QA, the entire META is `QA_REJECTED` and returns to `in-progress`. Do not partially close.

- [x] [435] `Parse.Cloud.define('foo', async () => {})` produces `sym:<file>#foo` with the registration call as source location.
- [x] [435] `Parse.Cloud.job('bar', async () => {})` produces `sym:<file>#bar`.
- [x] [435] `query_graph("foo")` ranks the exact symbol first, ahead of token-overlap seeds.
- [x] [435] `explain_node` resolves both the bare label `foo` and the printed ID `sym:<file>#foo`.
- [x] [435] Dynamic registration `Parse.Cloud.define(name, ...)` produces no false symbol.
- [x] [435] Existing declaration-based symbol extraction is unchanged (no regressions).
- [x] [435] `mcp-context-server/README.md` and `DECISIONS.md` reflect the new node kind and ADR.
- [x] [436] `explain_node({ id: "..." })` resolves a node and succeeds.
- [x] [436] `explain_node({ node_id: "..." })` resolves a node and succeeds.
- [x] [436] `explain_node({ label: "..." })` still works unchanged.
- [x] [436] `sym:path#name`, `file:path`, and `sec:path#slug` all resolve through every accepted alias.
- [x] [436] An ambiguous bare label returns an explicit `AMBIGUOUS` result rather than an arbitrary node.
- [x] [436] A missing node returns a stable error message.
- [x] [436] Supplying conflicting aliases either picks `id` deterministically or returns a clear conflict error, as documented.
- [x] [436] Both skill copies and the slice README/DECISIONS describe the actual schema.
- [x] [437] `file_path` continues to work exactly as before, including directory input and report path return.
- [x] [437] `path` works as an alias with identical behavior.
- [x] [437] Supplying both `path` and `file_path` returns a clear conflict error.
- [x] [437] `max_chars` clamping semantics are documented and truncation reports are truthful (`truncated`, `original_chars`, `returned_chars`).
- [x] [437] Directory recursion remains capped at 200 files; Markdown/HTML/JSON still report no structural signatures.
- [x] [437] Both skill copies and the slice README/DECISIONS document the actual argument contract.
- [x] [438] Injected `Factual Git Diff` contains no trailing whitespace, including no `+ ` blank lines.
- [x] [438] `git diff --check` and `git diff --cached --check` both exit 0 after a normal call.
- [x] [438] `lint_task_file` still passes on the injected task file and the diff block remains valid Markdown.
- [x] [438] No non-task files are staged; ZAC is preserved (no agent-run `git add`).
- [x] [438] `skip_add=True` still leaves the index untouched and never restages.
- [x] [438] Original code blobs are not altered by the whitespace trim.
- [x] [438] `qa_transition` injection is either fixed or explicitly documented as out of scope with evidence.
- [x] Traceability: All 4 source tasks are archived with superseded-by marker and reachable via `git log --follow`

## Local TODOs

- [ ] Step 1: Validate META bundle — confirm all 4 source requirements are captured verbatim below
- [ ] Step 2: Implement unified changes covering all bundled tasks (single diff, single branch)
- [x] [435] Add a registration-call extractor for `Parse.Cloud.*` APIs using the first string-literal argument as the symbol name; never emit a symbol for a dynamic (non-literal) first argument.
- [x] [435] Attach `registration` metadata and source location at the call site; link to an existing callback symbol only when one can be resolved.
- [x] [435] Add tests for `Parse.Cloud.define`, `Parse.Cloud.job`, exact-match precedence in `query_graph`, `explain_node` by printed ID, and the dynamic-name negative case.
- [x] [435] Update `mcp-context-server/README.md` and append a dated ADR to `mcp-context-server/DECISIONS.md`.
- [x] [435] Verify with `rtk test pytest ...` and record evidence.
- [x] [436] Widen `explain_node` signature to accept optional `id`, `node_id` and `label`, requiring at least one; define conflict behavior when several are supplied.
- [x] [436] Delegate all three to the existing `_find_graph_nodes` resolution path; add a structured ambiguity result without breaking the existing string response for current `label` callers.
- [x] [436] Update the tool docstring to document `sym:...`, `file:...`, `sec:...` and bare-label behavior.
- [x] [436] Update both copies of the `code-search` skill and `mcp-context-server/README.md`; append a dated ADR to `DECISIONS.md`.
- [x] [436] Add tests for `id`, `node_id`, `label`, printed IDs, ambiguous labels, no-match, and backward compatibility.
- [x] [436] Verify with `rtk test pytest ...` and record evidence.
- [x] [437] Add optional `path: str | None = None` while keeping `file_path` canonical; return a clear error if both are supplied, and require at least one.
- [x] [437] Preserve path confinement, directory 200-file cap, report write, and return-path behavior unchanged.
- [x] [437] Make truncation explicit in the return text with `truncated`, `original_chars`, and `returned_chars`; decide and document `max_chars=0` / `1` clamping semantics.
- [x] [437] Update the tool docstring, both copies of the code-search skill, and `mcp-context-server/README.md`; append a dated ADR to `DECISIONS.md`.
- [x] [437] Add tests for `file_path`, `path`, conflict, small/zero/large `max_chars`, directory cap, unsupported formats, and truthful truncation.
- [x] [437] Verify with `rtk test pytest ...` and record evidence.
- [x] [438] Normalize trailing whitespace on every injected diff line (including bare `+ ` lines) without mutating original source blobs.
- [x] [438] Decide and implement index/worktree synchronization after injection, preserving `skip_add=True` semantics exactly.
- [x] [438] Add internal `git diff --check` and `git diff --cached --check` validation before returning a success message.
- [x] [438] Assess and patch the same injection pattern in `qa_transition` if it reproduces.
- [x] [438] Add regression tests for clean checks, valid Markdown block, no foreign files staged, and no `git add` bypass.
- [x] [438] Update `mcp-context-server/README.md` and append a dated ADR to `DECISIONS.md`.
- [x] [438] Verify with `rtk test pytest ...` and record evidence.
- [ ] Step 27: Verify all bundled checklist items and run lint_task_file + verification-before-completion
- [ ] Step 28: Update CHANGELOG.md and record Verification Evidence

## Acceptance Criteria

- [x] [435] `Parse.Cloud.define('foo', async () => {})` produces `sym:<file>#foo` with the registration call as source location.
- [x] [435] `Parse.Cloud.job('bar', async () => {})` produces `sym:<file>#bar`.
- [x] [435] `query_graph("foo")` ranks the exact symbol first, ahead of token-overlap seeds.
- [x] [435] `explain_node` resolves both the bare label `foo` and the printed ID `sym:<file>#foo`.
- [x] [435] Dynamic registration `Parse.Cloud.define(name, ...)` produces no false symbol.
- [x] [435] Existing declaration-based symbol extraction is unchanged (no regressions).
- [x] [435] `mcp-context-server/README.md` and `DECISIONS.md` reflect the new node kind and ADR.
- [x] [436] `explain_node({ id: "..." })` resolves a node and succeeds.
- [x] [436] `explain_node({ node_id: "..." })` resolves a node and succeeds.
- [x] [436] `explain_node({ label: "..." })` still works unchanged.
- [x] [436] `sym:path#name`, `file:path`, and `sec:path#slug` all resolve through every accepted alias.
- [x] [436] An ambiguous bare label returns an explicit `AMBIGUOUS` result rather than an arbitrary node.
- [x] [436] A missing node returns a stable error message.
- [x] [436] Supplying conflicting aliases either picks `id` deterministically or returns a clear conflict error, as documented.
- [x] [436] Both skill copies and the slice README/DECISIONS describe the actual schema.
- [x] [437] `file_path` continues to work exactly as before, including directory input and report path return.
- [x] [437] `path` works as an alias with identical behavior.
- [x] [437] Supplying both `path` and `file_path` returns a clear conflict error.
- [x] [437] `max_chars` clamping semantics are documented and truncation reports are truthful (`truncated`, `original_chars`, `returned_chars`).
- [x] [437] Directory recursion remains capped at 200 files; Markdown/HTML/JSON still report no structural signatures.
- [x] [437] Both skill copies and the slice README/DECISIONS document the actual argument contract.
- [x] [438] Injected `Factual Git Diff` contains no trailing whitespace, including no `+ ` blank lines.
- [x] [438] `git diff --check` and `git diff --cached --check` both exit 0 after a normal call.
- [x] [438] `lint_task_file` still passes on the injected task file and the diff block remains valid Markdown.
- [x] [438] No non-task files are staged; ZAC is preserved (no agent-run `git add`).
- [x] [438] `skip_add=True` still leaves the index untouched and never restages.
- [x] [438] Original code blobs are not altered by the whitespace trim.
- [x] [438] `qa_transition` injection is either fixed or explicitly documented as out of scope with evidence.
- [x] Traceability: All 4 source tasks are archived with superseded-by marker and reachable via `git log --follow`
- [x] [Manager addition] Firebase v1/v2, AWS Lambda CommonJS and Convex named registrations become symbols; anonymous default-export handlers are documented as file-level only.

## Verification Evidence

- **Canonical test prefix:** `rtk test uv run --with pytest --with mcp==1.30.0 --with pyyaml --with pathspec --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin python -m pytest`
- **Interpreter note:** system `python3` has no pytest; `uv run --with ...` supplies pytest plus pinned MCP, YAML, pathspec and tree-sitter packages. Exact pins avoid the RTK `<` redirection trap.
- **Baseline:** `<prefix> tests -q` → 940 passed, 23 warnings in 87.21s, exit 0.
- **Scope 435 RED:** `<prefix> tests/test_439_meta_contract.py -k test_435 -q` → 1 failed, 1 passed, exit 1 (expected red).
- **Scope 435 GREEN:** same command → 3 passed, exit 0. Regression `tests/test_mcp_servers.py -k graph -q` → 16 passed, exit 0.
- **Ranking RED:** `-k test_435_query_exact_first` → 1 failed, exit 1 (missing helper); GREEN after `_rank_graph_nodes` → 3 passed, exit 0.
- **Scope 436 RED:** `-k test_436 -q` → 5 failed, 1 passed, exit 1; GREEN → 6 passed, exit 0. Regression `-k "explain or graph"` → 16 passed, exit 0.
- **Scope 437 RED:** `-k test_437 -q` → 3 failed, exit 1; GREEN → 3 passed, exit 0. Regression `-k "signature or context_reports"` → 5 passed, 20 warnings, exit 0.
- **Scope 438 RED:** `-k test_438 -q` → 1 failed, exit 1; GREEN → 1 passed, exit 0. Regression `-k "stage or unstage or qa_transition"` → 8 passed, exit 0.
- **Cloud registration scope (Manager addition):** `-k test_439_cloud` → RED 1 failed exit 1, GREEN 1 passed exit 0; meta-contract suite 14 passed; graph regression 16 passed.
- **QA fix round:** targeted `-k test_439` → 17 passed, exit 0; gate greps all satisfied (registration/export regex single match, Parse pattern 3 matches, type guard 1 match, AMBIGUOUS assertion 1 match).
- **Full suite after QA round 1:** `<prefix> tests -q` → 957 passed, 23 warnings in 84.83s, exit 0.
- **QA round 2 hotfix:** contract suite 22 passed exit 0; all QA grep checks satisfied (returned_min 1, returned_len 0, precedence_in_code 0, precedence_in_docs 0, tmp_path 46, test_43 count 22, comment 1, skill diff 0). A live `stage_and_inject_diff` call in an isolated temp repo emitted a whitespace-clean block with `git diff --cached --check` exit 0.
- **Full suite after QA round 2:** `<prefix> tests -q` → 962 passed, 23 warnings in 83.07s, exit 0.
- **Syntax gate:** `python3 -m py_compile mcp-context-server/graph.py mcp-context-server/server.py mcp-context-server/signatures.py` → exit 0.
- **Whitespace gates:** `git diff --check` → exit 0; `git diff --cached --check` → exit 0.
- **Skill parity:** `diff -u skill-templates/code-search/SKILL.md /home/mohammad/.config/opencode/skills/code-search/SKILL.md` → no output, exit 0.
- **Task lint:** `lint_task_file` on `tasks/in-progress/439-custom-context-tool-contract-hardening.md` → passed.
- **Traceability:** all four archived sources carry `**Superseded-By:** 439-custom-context-tool-contract-hardening`. `git log --follow` is empty because no commit exists yet under ZAC; reachability is verified by header markers and will appear in history after Manager commits.
- **Strict Tooling Gate skip record:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts`, `pyproject.toml` (present only under `mcp-context-server/`), `package.json`; matched skills list `python-fastapi discipline only`; reason phrase `no exact stack match for plain MCP stdlib server so use Python discipline only`. The enforced gate is the repo's RTK test suite plus `lint_task_file`, with py_compile and both `git diff --check` variants as extra gates.

> Verification runner rule: every test-suite run above used the `rtk test` prefix on its first execution. Raw reruns were used only after an initial RTK failure to inspect collection errors; final gates are all RTK-backed and exit 0.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `verification-before-completion` applied and evidence recorded

## Risk & Rollback

- **Risk:** Checklist omission — mitigated by verbatim copy + SHA-length comparison of source AC vs bundled checklist; script fails if mismatch >0.
- **Risk:** Mega-diff >400 LOC unreviewable — warning emitted; Manager should split if >400.
- **Risk:** Accidental purge — mitigation: only `git mv` to archive, never `git rm`; purge blocked until META reaches `tasks/completed/`.
- **Rollback plan:** `git mv tasks/archive/<id>-*.md tasks/backlog/<id>-*.md` for each superseded [435, 436, 437, 438], remove Superseded-By footer, delete or archive `tasks/backlog/439-custom-context-tool-contract-hardening.md` as abandoned. No HQ code beyond bundler is affected.

## Implementation Steps (Senior Programmer XML)

- [x] Step 1: baseline and locate — 940 passed, exit 0.
- [x] Step 2: RED tests for `Parse.Cloud` symbol extraction (exit 1).
- [x] Step 3: GREEN registration extraction in `graph.py` (3 passed; 16 graph regression tests passed).
- [x] Step 4: RED then GREEN exact-first ranking in `query_graph` (RED missing helper exit 1, GREEN 3 passed).
- [x] Step 5: RED tests for `explain_node` aliases (exit 1).
- [x] Step 6: GREEN alias resolution in `explain_node` (6 passed; 16 explain/graph regression tests passed).
- [x] Step 7: RED tests for `extract_signatures` path alias and truncation flags (exit 1).
- [x] Step 8: GREEN `extract_signatures` contract (3 passed; 5 signature/report regression tests passed).
- [x] Step 9: RED test for diff whitespace hygiene (exit 1).
- [x] Step 10: GREEN whitespace trim (1 passed; 8 staging regression tests passed; `git diff --check` and `git diff --cached --check` exit 0).
- [x] Step 11: docs sync, ADR-016, CHANGELOG, skill copies, traceability (skill `diff -u` exit 0; `lint_task_file` pass; archived Superseded-By markers present; `git log --follow` is empty pre-commit, reachability verified by header markers).
- [x] Step 13 (Manager addition): Firebase v1/v2, AWS Lambda CommonJS and Convex named registrations supported; anonymous default-export handlers documented as a gap (RED exit 1, GREEN 1 passed, meta-contract suite 14 passed, graph regression 16 passed).
- [ ] Step 12: full tooling gate, stage, QA transition, chained QA/review.

---

## Execution Log & Reasoning

_(The Hands: Manually log your technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)_

### 2026-11-29 — Discovery and planning gate

- Mode: AUTOMATIC (autopilot locked) by Manager order. Plan-approval gate, Relay, QA/review chain, and closure approval remain mandatory.
- Seat Check: domains = MCP tool contracts, graph extraction, staging hygiene. Triggers fired: `schema`, `contract`, `index` → Software Architect. Skipped: UI/UX Designer (no user-visible surface), Sprint Strategist (scope fixed by Manager), Project Planner (lane move via `claim_next`), QA Engineer / Code Reviewer (verdict stages).
- Brainstorm: not required — single-domain MCP tooling contract work, reversible via git.
- Planning turns: first turn returned `missing_context` (META bundle consumed the entire attachment budget); second turn returned a `<hands_discovery_task>`. Discovery was executed with four parallel `cognitive-discovery` subagents on disjoint file sets; their manifests were fed back with verbatim findings. Final planning turn returned a phased TDD plan as `REPORT` (block_count 0, no reject code) — verdict: PLAN RECEIVED, awaiting Manager approval.
- Discovery decisions: registration extraction belongs in `graph.py` (no `Parse.Cloud` pattern exists; IDs minted at `graph.py:779`); alias handling belongs in `server.py` (`_find_graph_nodes` already resolves printed IDs); `signatures.py` holds only tree-sitter/regex helpers — dispatch, caps, and truncation are in `server.py`; `lint_task_file` excludes the injected diff region and never runs `git diff --check`; new ADR must be ADR-016 because ADR-014 is already duplicated.
- Brain plan path: phased TDD (registration symbols → explain aliases → extract contract → diff hygiene), then rtk-first tooling gate, one all-or-nothing QA gate, docs sync with ADR-016 and Parse-Then-Append CHANGELOG.
- Next action: present full plan via the question tool, collect explicit approval, then request Senior Programmer XML under the same task id and session.

### 2026-11-29 — Implementation gate

- Plan approval: Manager answered the question-tool decision with `Approved`. Senior Programmer XML received under the same task id and session.
- Assumption A1: the XML names `mcp-context-server/tests/test_439_meta_contract.py`, but that directory does not exist and the testing-verification test-placement rule forbids inventing a parallel layout. Tests are created at repo-root `tests/test_439_meta_contract.py` instead; all assertions and commands are otherwise unchanged.
- Assumption A2: the XML baseline command uses system `python3 -m pytest`, which is unavailable. The RTK-prefixed `uv run --with ...` command above is the equivalent baseline and is recorded as fresh evidence.
- Scope addition (Manager order, 2026-11-29): beyond Parse, the graph must support the top serverless/BaaS registration styles. Research (web search, 2026 comparisons and vendor docs) identified Firebase Cloud Functions v1/v2, Supabase Edge Functions, AWS Lambda, Convex, Appwrite and Cloudflare Workers. Assumption A3: "Faker" in the Manager's voice note is "Firebase". Implemented bounded support for named registrations (Firebase v1/v2, AWS Lambda CommonJS, Convex); anonymous default-export handlers (Supabase `export default { fetch }`, `Deno.serve`, Appwrite, Cloudflare) stay file-level nodes because no stable symbol name exists. TDD test `test_439_cloud_registration_frameworks` added; RED exit 1 then GREEN 1 passed; full meta-contract suite 14 passed; graph regression 16 passed.
- Staging deviation (2026-11-29): the running `custom_context` singleton still executes the pre-edit `server.py`, so `qa_transition` injected the raw diff with 29 whitespace-only context lines. Index-only repair: unstaged the task file, cleaned those lines natively, re-verified `git diff --check` and `git diff --cached --check` exit 0, and re-linted. The four archived task files were also unstaged (index-only) so the QA diff covers only the 7 code/doc/test files; they remain in the worktree with Superseded-By markers and will be re-staged before closure. The singleton needs a deployment restart for this fix to apply in production.
- QA round 1 (2026-11-29): returned five fixes instead of a verdict. Fixed all five: `_GRAPH_REGISTRATION_RE` now requires `export`; `_GRAPH_EXPORT_ASSIGN_RE` only accepts function-like right-hand sides; `_PARSE_CLOUD_RE` added to the generic JS/TS branch (it had only been in the Vue/Svelte scanner); `explain_node` type-guards label/id/node_id; tests strengthened (strict AMBIGUOUS and conflict assertions, local-const false positive, Parse→explain round trip, `max_chars` clamp edges). Docs note the export-required scope. Fresh evidence: 17 contract tests passed, full suite 957 passed, py_compile 0, both diff checks 0, lint pass, skill copies identical. Re-staged the seven code/doc/test files; the stale singleton re-injected whitespace, so the task file was unstaged and cleaned again (index-only), leaving a 33,973-char staged diff.
- HARD BLOCKER (2026-11-29, cleared): QA round 2 `brain_turn` returned `PROVIDER_ERROR` 429 — OpenCode Go weekly usage limit reached. Manager fixed the provider and the goal was resumed; the turn was retried successfully.
- QA round 2 (2026-11-29): `QA_REJECTED` with four documented defects (unreachable precedence, Returned-Chars above Cap, no live injection call, shadowed `path`) and five missing tests. Fixed all: truncation measures the capped body; docs and code now say exactly one identifier with a conflict error; identifier tests moved onto a throwaway fixture graph; added file:/sec: resolution, type guard, end-to-end query ranking, cap arithmetic and live injection tests; documented the deliberate name reuse. Fresh evidence: 22 contract tests passed, full suite 962 passed, py_compile 0, both diff checks 0, skill copies identical. Code/doc/test files re-staged and the task file cleaned again (stale singleton).
- QA round 3 (2026-11-29): `QA_PASSED`. Non-blocking F1 noted stale wording in the CHANGELOG about identifier precedence; fixed it before review ("accepts exactly one of label/id/node_id"). Residual F2 (commented-out registration lines) and M1/M2 are bounded and recorded as accepted risk.
- Code Reviewer (2026-11-29): `PO_REVIEW_PENDING` — technically approved, no fix task emitted. Findings F1 (Returned-Chars documented semantic, no action), F2 (second skill copy `~/.config/opencode/skills/code-search/SKILL.md` is outside the staged diff; parity rests on `diff -u` exit 0), F3 (deployed singleton needs restart before the fix is live), F4 (closure must re-stage exactly the four archived task files and keep the injected block whitespace-clean), F5 (rendered-fence-only trim, no action). Manager closure gate pending; no commit performed.
- Manager closure approval (2026-11-29, question-tool answer, verbatim): "Approved for closure". The verbatim PO_REVIEW_PENDING verdict was relayed in the question body. Verified before accepting: task file is in `tasks/qa/` and the log records `PO_REVIEW_PENDING`.
- Closure preconditions: re-stage exactly the four archived sources, keep the injected diff block whitespace-clean, state both code-search skill paths in closure evidence, and schedule a service restart with the Manager so the deployed singleton picks up the fix.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `ebc936d14d2437a72cc930e095350fec4b880387`
<!-- END_GIT_DIFF -->

## Closure Steps

- [x] Step 1: index holds exactly the closure set (11 total, 4 archives, all seven named paths once).
- [x] Step 2: `git diff --cached --check` exit 0; `git diff --check` exit 0.
- [x] Step 3: flip header to completed path and `closed` status.
- [x] Step 4: move the file into `tasks/completed/`.
- [ ] Step 5: create commits via `custom_context_commit_and_clean_task`.
- [ ] Step 6: verify closed state from git.
- [ ] Step 7: close the work in the Planner.

### Closure Evidence

- Step 1: `git diff --cached --name-only | wc -l` → 11; `grep -c '^tasks/archive/'` → 4; all seven named paths present exactly once; no extra paths.
- Step 2: `git diff --cached --check` → exit 0; `git diff --check` → exit 0.
- Step 3: `**File:**` repointed to `tasks/completed/439-custom-context-tool-contract-hardening.md` (backtick style preserved; the XML's bare-path literal did not match the file format), `**Status:** closed`; both greps matched exactly once.
- Step 4: `git mv` failed with exit 128 because the task file was untracked (it had been unstaged to keep the injected block clean). Used the kanban-lifecycle untracked-source fallback: filesystem `mv` to the completed lane, exit 0; destination exists and source is gone. The MCP closure tool stages the file at its final path.
- Skill copies recorded for reviewer F2: `skill-templates/code-search/SKILL.md` and `~/.config/opencode/skills/code-search/SKILL.md` (byte-identical, `diff -u` exit 0).
