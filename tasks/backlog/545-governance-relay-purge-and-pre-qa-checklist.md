# Task 545: Add Downstream Retired-Relay Audit Purge Rule and Pre-QA Edge-Case Checklist

**File:** `tasks/backlog/545-governance-relay-purge-and-pre-qa-checklist.md`
**Source:** manager
**Type:** improvement
**Status:** backlog
**Estimate:** 1.5h
**Deadline:** 2027-01-05

## Goal

Add a `Retired Relay & Dual-Mode Purge Rule` to `skill-templates/governance/templates/audit.md` (`F6`) so downstream `governance` audits automatically clean retired relay artifacts/prose, add a concise 3-point pre-QA edge-case checklist to `skill-templates/testing-verification/SKILL.md` and `prompts/fragments/personas/senior-programmer.md` (`F7`), and regenerate `system-prompt.md` plus all 8 harnesses (`248` files) in one pass.

## Manager's Notes

- Seeded from the 2026-12-29 retrospective (`F6` + `F7`; evidence: `tasks/completed/539:163-165`, `skill-templates/governance/templates/audit.md:40-43`, `tasks/completed/536:75,112`, `537:69,146`, `539:93,175`, `540:64,112,114-116`).
- Skip `Q3` (`brain-orchestration` skill retirement) — already verified single-mode clean.

## Local TODOs

- [ ] Add `Retired Relay & Dual-Mode Purge Rule` to `skill-templates/governance/templates/audit.md`
- [ ] Add the 3-point pre-QA edge-case checklist to `skill-templates/testing-verification/SKILL.md` and `prompts/fragments/personas/senior-programmer.md`
- [ ] Regenerate `system-prompt.md` and all 8 harness bundles (`248` generated files)
- [ ] Verify prompt sync, plugin check, docs sync, and `tests/test_prompt_sync.py`

## Acceptance Criteria

- [ ] `skill-templates/governance/templates/audit.md` includes a `Retired Relay & Dual-Mode Purge Rule` (mirroring `Lite Mode Removal`) covering `.opencode/cognitive-mode.json`, `brain_turn`, `relay_v2`, `mcp-brain-bridge`, and dual Manual/Relay prose while preserving `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` provenance.
- [ ] `skill-templates/testing-verification/SKILL.md` and `prompts/fragments/personas/senior-programmer.md` enforce the 3-point pre-QA check: (1) grep live migrations/schemas for exact production index/constraint names, (2) fuzz TOML/JSON parsers with `bool`/`inf`/`list`/malformed inputs, (3) test keyboard shortcuts in hidden/Focus modes and `(pointer: coarse)` at `>= 860px`.
- [ ] `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check` (`248` files, `8` harnesses), `check_docs_sync.py`, and `tests/test_prompt_sync.py` all exit `0`.

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_prompt_sync.py -q`
- **Expected result:** `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check` (`248` files, `8` harnesses), `check_docs_sync.py`, and `tests/test_prompt_sync.py` all exit `0`.
- **Actual result:** _(To be filled during execution)_
- **Exit code:** _(To be filled during execution)_

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Editing `skill-templates/` or `prompts/fragments/` without regenerating `system-prompt.md` and `harnesses/` leaves generated artifacts out of sync.
- **Rollback plan:** Revert the template/fragment edits and rerun `assemble_system_prompt.py` and `build_antigravity_plugin.py`.

---

## Execution Log & Reasoning

_(Seeded into backlog on 2026-12-29 from retrospective findings `F6` and `F7`. Do not claim until next sprint window.)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->
