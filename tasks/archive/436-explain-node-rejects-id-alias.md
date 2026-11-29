# Task 436: explain_node rejects id alias

**File:** `tasks/archive/436-explain-node-rejects-id-alias.md`
**Source:** manager
**Type:** bug
**Status:** superseded
**Superseded-By:** `439-custom-context-tool-contract-hardening`
**Superseded-At:** `2026-11-29 06:58 UTC`

## Goal

Align `custom_context.explain_node` with the documented ID contract: accept `id` (and `node_id`) as aliases of `label`, resolve printed IDs and bare labels deterministically, and report ambiguity structurally instead of choosing at random.

## Manager's Notes

- Derived from GitHub issue `mokhtarabadi/cognitive-lead-hq#32` (OPEN, author mokhtarabadi, created 2026-11-28, no labels, no comments).
- Full issue text is preserved verbatim below.
- Important discovered nuance: `_find_graph_nodes` already resolves printed IDs first (`graph.py:1165-1169`). The reported failure is schema validation rejecting `id`, not missing ID resolution. Keep `label` backward compatible and do not rewrite the resolver unnecessarily.
- `code-search` skill has two copies that must stay in sync (memory `quirks/code_search_skill_sync_pattern`): `skill-templates/code-search/SKILL.md` is the source of truth and `~/.config/opencode/skills/code-search/SKILL.md` is the deployed global copy. Update both when the documented contract changes.
- Living folder docs rule applies: `mcp-context-server/README.md` and `DECISIONS.md` must be updated with the widened tool contract.

## Source Issue (verbatim)

````markdown
# `explain_node` rejects `id` although docs require printed round-trippable node IDs

## Summary
`custom_context.explain_node` accepts only `label`, but the code-search skill says printed IDs are round-trippable and should be preferred. Passing `id` fails schema validation; passing `label="sym:..."` depends on separate matching behavior and has no documented fallback.

## Reproduction
```js
await tools.custom_context.explain_node({ id: "getAiPersonaStats", project_root: "/repo" });
```
Actual error:
```text
Invalid arguments for tool "custom_context_explain_node":
- label: Missing key
```
Observed call included `{ id, project_root }`, no `label`.

## Expected
- `id` accepted as an alias for `label`.
- `label` accepts bare label or printed ID `sym:path#name`, `file:path`, `sec:path#slug`.
- If both are provided, `id` wins or returns a clear conflict.
- Docs match the actual schema.

## Evidence
- Tool signature from `search`: `explain_node({ label: string, graph_path?, project_root? })`.
- Code-search skill says: `IDs are round-trippable. sym:path#name, sec:path#slug, file:path all work in explain_node and shortest_path. Bare labels still work...`.
- Calling `id` returned `label: Missing key`.
- `explain_node(label="getAiPersonaStats")` returned no match for `cloud/functions/analytics.js:217` (see separate `query_graph` issue).

## Root cause hypothesis
Schema uses `label` only. Skill docs and system prompts describe a broader `id`/label contract. Node-ID resolution is not aligned with schema validation.

## Proposed fix
1. Change schema to `{ id?: string, label?: string, node_id?: string, graph_path?, project_root? }`, require one.
2. Resolve exact printed ID first, then stable aliases, then bare label; never guess when ambiguous.
3. Return structured `matches` when ambiguous.
4. Update `code-search` skill and tool description.
5. Keep `label` backward compatible.

## Tests
- `id` works.
- `label` works.
- `node_id` works.
- `sym:...`, `file:...`, `sec:...` work.
- Ambiguous bare label returns `AMBIGUOUS` not random choice.
- No match returns stable error.
- Existing `label` callers still pass.

## Rollback
Keep `label`-only schema; correct docs. No data change.
````

## Relevant Code Context

- `mcp-context-server/server.py:486-489` — current signature `explain_node(label: str, graph_path: str | None = None, project_root: str | None = None)`. The `@_project_tool` decorator at `:486` exposes this exact signature, so an `id` argument is rejected before the function body runs.
- `mcp-context-server/server.py:495-507` — validates `label` is a non-empty string; on multiple matches returns a human-readable `Ambiguous '<label>' (N matches: ...)` string, not structured `matches`.
- `mcp-context-server/server.py:500-525` — resolution delegates to `_find_graph_nodes`, then renders ID, source, type, degree and up to 20 connections.
- `mcp-context-server/graph.py:1165-1174` — `_find_graph_nodes` already tries exact `id`, then exact lowercased label, then a substring fallback capped at 5. Printed IDs `sym:...`, `file:...`, `sec:...` therefore resolve when passed through `label`.
- `mcp-context-server/README.md:25` — states IDs round-trip in `explain_node` and `shortest_path`, bare labels remain supported.
- `skill-templates/code-search/SKILL.md:64` — "IDs are round-trippable. `sym:path#name`, `sec:path#slug`, `file:path` all work in `explain_node` and `shortest_path`. Bare labels still work but can be ambiguous ... prefer the printed ID." This claim conflicts with the actual schema.
- Deployed global copy of the skill must be updated in lockstep (memory `quirks/code_search_skill_sync_pattern`).
- Tool-surface tests: `tests/test_mcp_servers.py:2858` `test_graph_query_explain_path_god_stats`, `:2910` printed-ID resolution; `tests/test_tool_catalog_truth.py` pins live tool names; `tests/test_agent_facing_tool_outputs.py` pins agent-addressed return text.

## Local TODOs

- [ ] Widen `explain_node` signature to accept optional `id`, `node_id` and `label`, requiring at least one; define conflict behavior when several are supplied.
- [ ] Delegate all three to the existing `_find_graph_nodes` resolution path; add a structured ambiguity result without breaking the existing string response for current `label` callers.
- [ ] Update the tool docstring to document `sym:...`, `file:...`, `sec:...` and bare-label behavior.
- [ ] Update both copies of the `code-search` skill and `mcp-context-server/README.md`; append a dated ADR to `DECISIONS.md`.
- [ ] Add tests for `id`, `node_id`, `label`, printed IDs, ambiguous labels, no-match, and backward compatibility.
- [ ] Verify with `rtk test pytest ...` and record evidence.

## Acceptance Criteria

- [ ] `explain_node({ id: "..." })` resolves a node and succeeds.
- [ ] `explain_node({ node_id: "..." })` resolves a node and succeeds.
- [ ] `explain_node({ label: "..." })` still works unchanged.
- [ ] `sym:path#name`, `file:path`, and `sec:path#slug` all resolve through every accepted alias.
- [ ] An ambiguous bare label returns an explicit `AMBIGUOUS` result rather than an arbitrary node.
- [ ] A missing node returns a stable error message.
- [ ] Supplying conflicting aliases either picks `id` deterministically or returns a clear conflict error, as documented.
- [ ] Both skill copies and the slice README/DECISIONS describe the actual schema.

## Verification Evidence

- **Test command:** rtk test pytest tests/test_mcp_servers.py tests/test_tool_catalog_truth.py tests/test_agent_facing_tool_outputs.py -q
- **Expected result:** all targeted MCP tool, catalog-truth, and agent-facing-output tests pass, exit code 0.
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

- **Risk:** Widening the schema can break the pinned 15-tool catalog check or agent-facing output assertions if return text shape changes. Ambiguity handling must not silently pick a wrong node.
- **Rollback plan:** Restore the `label`-only signature and original response strings, correct the skill docs instead, remove the new tests. No data change; no graph migration.

---

> **Superseded:** This task was bundled into META task `439-custom-context-tool-contract-hardening` and archived on 2026-11-29 06:58 UTC. See `tasks/backlog/439-custom-context-tool-contract-hardening.md` (or its Kanban successor) for the unified execution. History preserved via `git log --follow -- tasks/archive/436-explain-node-rejects-id-alias.md`.

## Execution Log & Reasoning

_(The Hands: Manually log your technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->
