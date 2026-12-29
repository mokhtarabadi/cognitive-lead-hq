# Task 539: Drop Automatic `brain_turn`, Relay, and `tmux` Delivery

**File:** `tasks/backlog/539-drop-automatic-brain-turn-relay-and-tmux.md`
**Source:** manager
**Type:** refactor
**Status:** backlog
**Estimate:** 4h
**Deadline:** 2026-12-30
**Depends on:** [538]

## Goal

Remove automatic `brain_turn`, `mcp-brain-bridge/` (`127.0.0.1:8105`), `relay_v2`, `.opencode/cognitive-mode.json`, `tmux` delivery, and dual Manual/Relay prompt prose completely so the platform runs a single clean manual workflow (`O1`).

## Manager's Notes

- Confirmed in D1: `"full drop, add acp-to-acp as backlog for future"`.
- Keep existing `brain-viewer` SQLite databases (`acp-chat.sqlite`) backward-compatible on open.
- Update HQ MCP count `8 -> 7` across all 8 harnesses, docs, and smoke checks.
- Run dedicated discovery before implementation to map every reference across `prompts/`, `agents/`, `skill-templates/`, `mcp-brain-bridge/`, `brain-viewer/`, `harnesses/`, `docs/`, `scripts/`, and `tests/`.

### Brainstorming Reference

- Phase 1.5 `brainstorming_session` (2026-12-29) selected `O1` (full drop to single clean manual workflow) over `O2` (Direct ACP-to-ACP orchestration, captured in Task 542) and rejected `O3` (`web-shell` API).
- Recorded tradeoffs: `T1`–`T4` (lower maintenance surface and zero dual-mode drift vs deferring automated Hands-Brain chaining until Direct ACP-to-ACP is designed).

## Local TODOs

- [ ] Run wide discovery across repo for `brain_turn`, `mcp-brain-bridge`, `relay_v2`, `cognitive-mode.json`, `8105`, and `tmux` delivery references
- [ ] Draft and approve removal blueprint covering SQLite compatibility and `8 -> 7` MCP count
- [ ] Remove retired bridge/relay/tmux modules, prompt prose, and harness configs
- [ ] Regenerate all 8 harnesses and update docs, smoke checks, and regression tests

## Acceptance Criteria

- [ ] Automatic `brain_turn`, `mcp-brain-bridge/` (`127.0.0.1:8105`), `relay_v2`, `.opencode/cognitive-mode.json`, `tmux` delivery, and dual Manual/Relay prompt prose are completely removed.
- [ ] Existing `brain-viewer` SQLite databases (`acp-chat.sqlite`) still open cleanly with backward compatibility.
- [ ] HQ MCP count reads `7` across all 8 harnesses, docs, and smoke checks.
- [ ] Canonical full pytest suite, `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, and `smoke_test_setup.py --offline` exit 0.

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`
- **Expected result:** All offline tests pass with exit code 0 after removal and regeneration.
- **Actual result:** _(To be filled during execution)_
- **Exit code:** _(To be filled during execution)_

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Removing `relay_v2`/SQLite columns or `mcp-brain-bridge` could break `brain-viewer` startup, existing `acp-chat.sqlite` files, or harness MCP parity checks.
- **Rollback plan:** Revert the removal commit/diff, restore `mcp-brain-bridge/` and `8`-MCP harness templates, and regenerate prompts and harness bundles.

---

## Execution Log & Reasoning

_(Seeded into backlog during Task 538. Dedicated discovery required before implementation.)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->
