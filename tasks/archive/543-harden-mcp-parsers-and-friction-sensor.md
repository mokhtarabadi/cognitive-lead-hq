# Task 543: Harden MCP Diff Linter, Planner Multi-Dep Split, and Friction Sensor Scope

**File:** `tasks/archive/543-harden-mcp-parsers-and-friction-sensor.md`
**Source:** manager
**Type:** bug
**Status:** superseded
**Superseded-By:** `546-retrospective-hardening-host-drift-smoke-and-governance-cleanup`
**Superseded-At:** `2026-12-29 17:39 UTC`
**Estimate:** 1.5h
**Deadline:** 2027-01-03

## Goal

Fix three concrete MCP server parsing/scanning defects surfaced in the 2026-12-29 retrospective (`F1`, `F4`, `F5`): premature `<!-- END_GIT_DIFF -->` diff-skip termination in `mcp-lint-server/server.py`, naive comma-splitting in `mcp-planner-server/server.py` `schedule_tasks`, and overly broad/incomplete passive friction scanning in `mcp-context-server/friction_sensor.py`.

## Manager's Notes

- Seeded from the 2026-12-29 retrospective (`F1` + `F4` + `F5`; evidence: `tasks/completed/538:100`, `tasks/completed/539:103,123,179`, `tasks/completed/530:32`, `tasks/completed/536:75`, `537:69`, `540:62`).
- Pure offline Python TDD across the 3 sibling MCP servers; zero host daemon restarts required during implementation.
- Confirmed 2026-12-29 (D1): Passive friction sensor and Manager-gated export_hq_sensor_issue remain active in manual mode; F5 hardening here ensures manual QA hotfixes are captured reliably.

## Local TODOs

- [ ] Fix column-0 `<!-- END_GIT_DIFF -->` diff-skip boundary in `mcp-lint-server/server.py`
- [ ] Replace naive comma-splitting in `mcp-planner-server/server.py` `schedule_tasks` with bracket-aware splitting
- [ ] Scope passive `rule_violation` and `qa_rejection` scanning in `mcp-context-server/friction_sensor.py` to Execution Log and Verification Evidence
- [ ] Add RED-to-GREEN 4-category unit tests across lint, planner, and friction sensor test modules

## Acceptance Criteria

- [ ] `mcp-lint-server/server.py:156-162` requires column-0 `<!-- END_GIT_DIFF -->` (after closing the injected diff fence) so unified-diff context lines (` <!-- END_GIT_DIFF -->`) never terminate the diff-skip region early or raise false `Unclosed code block detected.`.
- [ ] `mcp-planner-server/server.py:833` (`schedule_tasks`) splits assignments with a bracket-aware parser so multi-dependency specs like `id:2h:2027-01-05:[538,539,540]` work cleanly without breaking backward compatibility.
- [ ] `mcp-context-server/friction_sensor.py` restricts passive `rule_violation` and `qa_rejection` scans strictly to `## Execution Log & Reasoning` + `## Verification Evidence` (ignoring Goal/AC text) and recognizes `QA Rejection #` / `QA Round N Hotfix` markers alongside `VERDICT: QA_REJECTED`.
- [ ] RED-to-GREEN 4-category unit tests pass across `tests/test_mcp_lint_server.py` (or existing lint test module), `tests/test_planner_server.py` (or existing planner test module), and `tests/test_friction_sensor.py`.

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_friction_sensor.py tests/test_mcp_servers.py -q`
- **Expected result:** All new and existing lint, planner, and friction sensor tests pass with exit code `0`.
- **Actual result:** _(To be filled during execution)_
- **Exit code:** _(To be filled during execution)_

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Tightening diff-skip, bracket parsing, or friction-sensor regexes could miss a legitimate malformed task file or valid friction event.
- **Rollback plan:** Revert the scoped Python edits in `mcp-lint-server/server.py`, `mcp-planner-server/server.py`, and `mcp-context-server/friction_sensor.py` and re-run the test suite.

---

> **Superseded:** This task was bundled into META task `546-retrospective-hardening-host-drift-smoke-and-governance-cleanup` and archived on 2026-12-29 17:39 UTC. See `tasks/backlog/546-retrospective-hardening-host-drift-smoke-and-governance-cleanup.md` (or its Kanban successor) for the unified execution. History preserved via `git log --follow -- tasks/archive/543-harden-mcp-parsers-and-friction-sensor.md`.

## Execution Log & Reasoning

_(Seeded into backlog on 2026-12-29 from retrospective findings `F1`, `F4`, and `F5`. Do not claim until next sprint window.)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->
