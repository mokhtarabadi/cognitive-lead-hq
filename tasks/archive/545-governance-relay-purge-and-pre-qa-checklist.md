# Task 545: Governance Deprecated Cleanup, Repo/Host Leftovers, Brain-Orchestration Retirement, and Pre-QA Checklist

**File:** `tasks/archive/545-governance-relay-purge-and-pre-qa-checklist.md`
**Source:** manager
**Type:** improvement
**Status:** superseded
**Superseded-By:** `546-retrospective-hardening-host-drift-smoke-and-governance-cleanup`
**Superseded-At:** `2026-12-29 17:39 UTC`
**Estimate:** 2.5h
**Deadline:** 2027-01-05

## Goal

Execute the Manager-approved O1 cleanup and governance upgrade in one pass: (1) clean all 5 active repo leftover files including `.env.example`, (2) add a structured `Deprecated & Retired Artifacts Purge Rule` to `skill-templates/governance/templates/audit.md` and `SKILL.md` (`F6`) alongside the 3-point pre-QA edge-case checklist (`F7`), (3) retire `skill-templates/brain-orchestration/` and rebuild `system-prompt.md` plus all 8 harnesses (`248 -> 243` generated files), and (4) perform the Manager-approved T2 host cleanup of 7 retired `BRAIN_*` keys and 4 stale `.env.bak-*` files in `~/.config/opencode/` plus host `brain-orchestration` skill copies.

## Manager's Notes

- Seeded from the 2026-12-29 retrospective (`F6` + `F7`) and expanded on 2026-12-29 after the complete 95/95-file (`835/835` docs) leftover audit (`context-reports/leftover-audit-governance-env.md`).
- Manager explicitly approved **O1** defaults (`Approved - update all backlogs then close today sprint`):
  - Retire and delete `skill-templates/brain-orchestration/SKILL.md` (0 runtime imports, 1 contract test, 20 auto-rebuilt harness copies).
  - Leave `docs/planner-mcp-plan.md:29` untouched as a frozen historical v1 snapshot.
  - Execute T2 host cleanup of `~/.config/opencode/.env` (7 retired `BRAIN_*` keys only; zero secret values read or printed; `0600` pre-edit backup), archive the 4 stale `.env.bak-*` files into `/home/mohammad/.local/state/cognitive-lead-backups/task-545-<utc>/` (`0700`/`0600`), and prune host `skills/brain-orchestration` copies while keeping all session daemons untouched.
- Downstream `governance` audit rule MUST auto-purge retired prose from active docs while requiring explicit Manager confirmation (plus `0600` backup for `.env`) before deleting downstream files or `.env` keys.

## Local TODOs

- [ ] **Phase 1 (Repo `.env.example` & Active Leftovers):** Clean `.env.example:8-44,81-83` (drop retired `mcp-brain-bridge` block; update `#MCP_PORT=8105` -> `#MCP_PORT=8102`), `zen-bridge/README.md:65-69,78-79`, `mcp-planner-server/README.md:12`, `AGENTS.md:24`, and `tests/conftest.py:6`; preserve `docs/planner-mcp-plan.md:29` and all historical archives/ADRs/negative tests.
- [ ] **Phase 2 (Governance Deprecated Catalog + F7 Pre-QA Checklist):** Replace `skill-templates/governance/templates/audit.md:12` legacy ignore line and line `42` `brain-bridge` wording; add full `Deprecated & Retired Artifacts Purge Rule` (prose auto-purge + Manager-confirmed file and key-names-only `.env` cleanup) to `audit.md:40-43,436` and `skill-templates/governance/SKILL.md:12-23`; add the 3-point pre-QA edge-case checklist (`F7`) to `skill-templates/testing-verification/SKILL.md` and `prompts/fragments/personas/senior-programmer.md`.
- [ ] **Phase 3 (Retire `brain-orchestration` — O1):** Remove `skill-templates/brain-orchestration/SKILL.md`, `tests/test_brain_orchestration_skill.py`, and registry/doc entries in `prompts/fragments/07-agent_skills_registry.md`, `README.md:101`, and `skill-templates/README.md`; append a dated retirement ADR to `skill-templates/DECISIONS.md`; add a negative absence assertion to `tests/test_prompt_sync.py`; regenerate `system-prompt.md` and all 8 harnesses (`build_antigravity_plugin.py`), pruning any orphaned `harnesses/*/skills/brain-orchestration` dirs and updating any hardcoded `248` count refs to `243`.
- [ ] **Phase 4 (T2 Host `.env` & Skill Sync):** Create `/home/mohammad/.local/state/cognitive-lead-backups/task-545-<utc>/` (`0700`), copy `~/.config/opencode/.env` there at `0600` (zero values printed), strip ONLY the 7 retired keys (`BRAIN_DEBUG`, `BRAIN_HTTP_READ_TIMEOUT`, `BRAIN_MAX_TOKENS`, `BRAIN_OUTPUT_INLINE_MAX`, `BRAIN_REASONING_EFFORT`, `BRAIN_RISK_ROUTING_ENABLED`, `BRAIN_STAGE_TIERS`), verify via key-name diff that all 8 active keys (`NO_PROXY`, `no_proxy`, `TELEGRAM_*`, `ZEN_BRIDGE_*`) stay intact at mode `0600`, move the 4 `.env.bak-*` files into the backup dir, sync updated `governance`/prompt/agent files to host, and remove stale host `skills/brain-orchestration` dirs without touching session daemons.
- [ ] **Verification:** Run `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `check_docs_sync.py`, `smoke_test_setup.py --json`, and full pytest suite (`tests/`).

## Acceptance Criteria

- [ ] `.env.example`, `zen-bridge/README.md`, `mcp-planner-server/README.md`, `AGENTS.md:24`, and `tests/conftest.py:6` contain zero retired `mcp-brain-bridge`, `brain_turn`, `relay_v2`, or `:8105` active references, while `docs/planner-mcp-plan.md`, `CHANGELOG.md`, `DECISIONS.md`, `tasks/completed/`, `tasks/archive/`, and negative tests stay intact.
- [ ] `skill-templates/governance/templates/audit.md` and `SKILL.md` enforce the `Deprecated & Retired Artifacts Purge Rule` covering retired prose auto-purge, Manager-confirmed deletion of retired files (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, `brain-orchestration`), and key-names-only `.env` audit with `0600` backup before Manager-confirmed key removal.
- [ ] `skill-templates/testing-verification/SKILL.md` and `prompts/fragments/personas/senior-programmer.md` enforce the 3-point pre-QA check: (1) grep live migrations/schemas for exact production index/constraint names, (2) fuzz TOML/JSON parsers with `bool`/`inf`/`list`/malformed inputs, (3) test keyboard shortcuts in hidden/Focus modes and `(pointer: coarse)` at `>= 860px`.
- [ ] `skill-templates/brain-orchestration/` and `tests/test_brain_orchestration_skill.py` are removed, `skill-templates/DECISIONS.md` records the retirement ADR, `tests/test_prompt_sync.py` asserts absence of `brain-orchestration`, and `system-prompt.md` plus all 8 harnesses rebuild cleanly with zero stale copies.
- [ ] Host `~/.config/opencode/.env` has a `0600` backup under `~/.local/state/cognitive-lead-backups/task-545-*`, loses exactly the 7 retired `BRAIN_*` keys while preserving all 8 active keys and mode `0600`, prints zero secret values, archives the 4 stale `.env.bak-*` files, removes host `skills/brain-orchestration` copies, and leaves all session daemons untouched.
- [ ] `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `check_docs_sync.py`, `smoke_test_setup.py --json`, and the full pytest suite (`tests/`) all exit `0`.

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`
- **Expected result:** `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `check_docs_sync.py`, `smoke_test_setup.py --json`, key-name diff on `~/.config/opencode/.env` (`-7` retired `BRAIN_*` keys, `8/8` active keys preserved, mode `0600`), and full pytest suite all exit `0`.
- **Actual result:** _(To be filled during execution)_
- **Exit code:** _(To be filled during execution)_

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Mutating live `~/.config/opencode/.env` could leak or drop active Telegram/Zen Bridge credentials, or deleting `brain-orchestration` could leave orphaned harness copies or mismatched generated-file counts.
- **Rollback plan:** Restore `~/.config/opencode/.env` and `.env.bak-*` from `/home/mohammad/.local/state/cognitive-lead-backups/task-545-<utc>/` (mode `0600`), and revert repo commits then rerun `assemble_system_prompt.py` and `build_antigravity_plugin.py`.

---

> **Superseded:** This task was bundled into META task `546-retrospective-hardening-host-drift-smoke-and-governance-cleanup` and archived on 2026-12-29 17:39 UTC. See `tasks/backlog/546-retrospective-hardening-host-drift-smoke-and-governance-cleanup.md` (or its Kanban successor) for the unified execution. History preserved via `git log --follow -- tasks/archive/545-governance-relay-purge-and-pre-qa-checklist.md`.

## Execution Log & Reasoning

_(Seeded on 2026-12-29 from retrospective findings `F6` + `F7` and expanded with Manager-approved O1 audit scope after `context-reports/leftover-audit-governance-env.md`. Do not claim until next sprint window.)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->
