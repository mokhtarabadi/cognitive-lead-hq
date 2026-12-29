# Task 544: Close Live Host Drift Smoke Blind Spots and Mid-Turn MCP SSE Restart Gap

**File:** `tasks/archive/544-host-drift-smoke-and-safe-mcp-restart.md`
**Source:** manager
**Type:** improvement
**Status:** superseded
**Superseded-By:** `546-retrospective-hardening-host-drift-smoke-and-governance-cleanup`
**Superseded-At:** `2026-12-29 17:39 UTC`
**Estimate:** 1.5h
**Deadline:** 2027-01-04

## Goal

Extend `scripts/smoke_test_setup.py` to detect live host drift on Brain launchers, shell strategy, and stale orphan `web-shell*` copies (`F2`), and resolve mid-turn MCP SSE session invalidation (`Session not found`) caused by restarting live MCP servers during Path B global sync (`F3`).

## Manager's Notes

- Seeded from the 2026-12-29 retrospective (`F2` + `F3`; evidence: `tasks/completed/541:43,44,86,88`, `scripts/smoke_test_setup.py:421-433,598-607`, `LLM.txt:1250-1258`).
- Evaluate stateless HTTP mode on loopback MCP servers vs deferring live MCP daemon restarts to post-closure host shell during discovery/design before choosing the cleanest fix.
- Boundary with Task 545 (O1 approved 2026-12-29): Task 545 retires skill-templates/brain-orchestration/ (248 -> 243 generated harness files) and removes retired BRAIN_* keys from .env.example and ~/.config/opencode/.env; keep smoke_test_setup.py drift checks dynamic (no hardcoded 248 or brain-orchestration requirement) and guard against retired BRAIN_* keys reappearing in .env.example.

## Local TODOs

- [ ] Add live host drift checks in `scripts/smoke_test_setup.py` for Brain launcher, shell strategy, `opencode-brain`, and orphan `web-shell*` copies
- [ ] Design and document safe MCP restart / stateless transport strategy in `LLM.txt` §U7 and `.opencode/memory/workflows/global-install-upgrade.md`
- [ ] Add RED-to-GREEN unit tests in `tests/test_setup_smoke.py` and `tests/test_zed_acp.py`
- [ ] Verify `smoke_test_setup.py --json` and `check_docs_sync.py` exit `0`

## Acceptance Criteria

- [ ] `scripts/smoke_test_setup.py` live host checks verify `~/.config/claude-brain/scripts/launch-brain.sh` (executable + `--disallowedTools "mcp__*"`), `~/.config/opencode/opencode-shell-strategy.md` parity, `~/.config/opencode-brain/` `cognitive-brain.md` parity, and absence of stale orphan `~/.config/opencode/scripts/web-shell*` copies.
- [ ] `LLM.txt` §U7, `.opencode/memory/workflows/global-install-upgrade.md`, and/or loopback MCP server HTTP transport prevent mid-turn `standalone SSE stream: Session not found` failures during T2 syncs.
- [ ] RED-to-GREEN unit tests pass in `tests/test_setup_smoke.py` and `tests/test_zed_acp.py`, and `smoke_test_setup.py --json` + `check_docs_sync.py` exit `0`.

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py tests/test_zed_acp.py -q`
- **Expected result:** All new and existing smoke/ACP tests pass with exit code `0`, and `smoke_test_setup.py --json` + `check_docs_sync.py` exit `0`.
- **Actual result:** _(To be filled during execution)_
- **Exit code:** _(To be filled during execution)_

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Changing loopback MCP transport mode could affect existing OpenCode/Antigravity/Cursor/Grok/Gemini MCP clients if incompatible with SSE expectations.
- **Rollback plan:** Revert the transport or smoke-check edits and re-sync the affected host workflow doc; keep `smoke_test_setup.py` read-only.

---

> **Superseded:** This task was bundled into META task `546-retrospective-hardening-host-drift-smoke-and-governance-cleanup` and archived on 2026-12-29 17:39 UTC. See `tasks/backlog/546-retrospective-hardening-host-drift-smoke-and-governance-cleanup.md` (or its Kanban successor) for the unified execution. History preserved via `git log --follow -- tasks/archive/544-host-drift-smoke-and-safe-mcp-restart.md`.

## Execution Log & Reasoning

_(Seeded into backlog on 2026-12-29 from retrospective findings `F2` and `F3`. Do not claim until next sprint window.)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->
