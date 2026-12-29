# Task 542: Future Direct ACP-to-ACP Hands-Brain Contract

**File:** `tasks/backlog/542-future-direct-acp-to-acp-hands-brain-contract.md`
**Source:** manager
**Type:** feature
**Status:** backlog
**Estimate:** 8h
**Deadline:** 2027-01-15
**Depends on:** [541]

## Goal

Future backlog proposal (`O2`): evaluate and design a typed Direct ACP-to-ACP orchestration layer between `brain-viewer` and persistent `acp-*.sock` Hands daemons with zero `tmux` and zero `mcp-brain-bridge`.

## Manager's Notes

- Starts only in a future sprint after Tasks 539 and 541 land cleanly.
- Requires multi-client/non-evicting architecture review on `scripts/acp_daemon.py` before any implementation begins.
- No `tmux` delivery and no `mcp-brain-bridge` reintroduction.

### Brainstorming Reference

- Deferred Rank-2 option `O2` from the 2026-12-29 brainstorm (`T1`, `T2`, `T3`).
- `O1` (drop automatic relay/bridge/tmux to clean manual baseline) was selected first as Task 539 so this future design starts from a clean slate without carrying legacy bridge debt.

## Local TODOs

- [ ] Review `scripts/acp_daemon.py` single-client eviction and offline replay semantics
- [ ] Draft typed ACP-to-ACP contract between `brain-viewer` and `acp-*.sock` daemons
- [ ] Define approval gates, spin guards, and permission-queue ownership
- [ ] Present RFC/blueprint for Manager approval before scheduling implementation

## Acceptance Criteria

- [ ] Typed Direct ACP-to-ACP orchestration contract is documented without `tmux` or `mcp-brain-bridge`.
- [ ] Multi-client/non-evicting daemon design on `scripts/acp_daemon.py` is reviewed and approved.
- [ ] Approval gates, cancel/timeout semantics, and security boundaries are explicitly specified.
- [ ] Contract passes `lint_task_file` and architecture review before any implementation task starts.

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_zed_acp.py -q`
- **Expected result:** Design/RFC task passes existing ACP daemon contract tests and lint checks.
- **Actual result:** _(To be filled during execution)_
- **Exit code:** _(To be filled during execution)_

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Adding a second ACP client to `acp_daemon.py` could evict Zed sessions or leak permission requests across clients.
- **Rollback plan:** Design-only proposal; if rejected or deferred, archive without changing `scripts/acp_daemon.py` or `brain-viewer/`.

---

## Execution Log & Reasoning

_(Seeded into backlog during Task 538 as future Rank-2 option O2 from the 2026-12-29 brainstorm.)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->
