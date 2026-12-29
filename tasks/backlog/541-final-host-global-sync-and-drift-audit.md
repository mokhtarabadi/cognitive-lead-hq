# Task 541: Final Host Global Sync and Drift Audit

**File:** `tasks/backlog/541-final-host-global-sync-and-drift-audit.md`
**Source:** manager
**Type:** chore
**Status:** backlog
**Estimate:** 1h
**Deadline:** 2027-01-01
**Depends on:** [540]

## Goal

Execute final `LLM.txt` Path B host global sync and full drift audit after Tasks 538–540 complete, retiring `mcp-brain.service` cleanly, syncing all 7 MCPs/scripts/prompts/8 harnesses, and verifying zero repo-vs-host drift.

## Manager's Notes

- Explicit T2 host approval is required before mutating live host configs or systemd units.
- Back up live user configs at mode `0600` before editing; print zero secret values.
- Keep ZAC deny/ask rules and hooks intact across all harnesses.
- Never restart session-hosting `brain-viewer.service` mid-turn (Manager restarts manually post-closure).

## Local TODOs

- [ ] Confirm explicit Manager T2 approval before host sync
- [ ] Back up live user configs at `0600`
- [ ] Retire `mcp-brain.service` cleanly and sync all 7 MCPs, scripts, prompts, and 8 harnesses
- [ ] Run full drift audit (`smoke_test_setup.py --json`, `check_docs_sync.py`, `build_antigravity_plugin.py --check`)

## Acceptance Criteria

- [ ] `mcp-brain.service` is stopped, disabled, and removed cleanly from active host configuration.
- [ ] All 7 MCP servers, scripts, prompts, and 8 harness global installs match repository sources with zero drift.
- [ ] ZAC rules/hooks stay enforced across all harnesses and zero secrets are printed.
- [ ] `brain-viewer.service` is not restarted mid-turn; Manager receives manual restart note if needed.
- [ ] `smoke_test_setup.py --json`, `check_docs_sync.py`, and `build_antigravity_plugin.py --check` exit 0.

## Verification Evidence

- **Test command:** `rtk test python3 scripts/smoke_test_setup.py --json`
- **Expected result:** Zero failures and zero repo-vs-host drift across all 7 MCPs, harnesses, scripts, and prompts.
- **Actual result:** _(To be filled during execution)_
- **Exit code:** _(To be filled during execution)_

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Global sync overwrites live user settings, credentials, or breaks an active CLI/daemon session.
- **Rollback plan:** Restore modified host configs from the `0600` backups created before sync and re-enable any disabled unit if needed.

---

## Execution Log & Reasoning

_(Seeded into backlog during Task 538. Runs after Tasks 538, 539, and 540 complete.)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->
