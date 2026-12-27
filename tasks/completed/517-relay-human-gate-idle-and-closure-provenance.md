# Task 517: Relay human-gate idle contract and closure provenance

**File:** `tasks/completed/517-relay-human-gate-idle-and-closure-provenance.md`
**Source:** orchestrator
**Type:** bug
**Status:** closed
**Submitted:** 2026-12-27T15:53:43Z
**Estimate:** 1.5h
**Deadline:** 2026-12-27
**Started:** 2026-12-27T15:49:15Z
**Finished:** 2026-12-27T16:02:09Z

## Goal

Stop Relay Mode Hands from invoking the shell question tool on human gates, make `relay_v2.py` return an idle `hands_action`, and let a later Manager closure approval succeed after a blocked unexported closure XML without weakening replay protection.

## Blueprint Reference

Approved implementation handoff `hoff_b4e18dabca49`, grounded by discovery `hoff_9c3c9a206d0b` and `context-reports/task-517-discovery.md`.

## Manager's Notes

Brainstorm: required — selected Option O1 (T1–T3); O2 lost due to unnecessary store.py/server.py DB coupling (YAGNI); O3 lost because deleting LiteLLM before discovery and live B1/B2 verification violated Context-Before-Plan and safe cutover.

Stack-skill skip: root /home/mohammad/cognitive-lead-hq; markers scanned: agents/cognitive-executor.md, mcp-brain-bridge/relay_v2.py, brain-viewer/relay.py, tests/; matched stack skills: none; reason: Task 517 edits Markdown agent protocols, pure-Python stdlib/httpx relay modules, generated harness bundles, and pytest suites without web, mobile, or backend framework code.

Hard scope exclusions:
- Do NOT edit `brain-viewer/store.py`, `brain-viewer/server.py`, `brain-viewer/static/`, `prompts/`, `system-prompt.md`, `system-prompt.manual.md`, `scripts/prompt-build/`, `mcp-context-server/`, `mcp-lint-server/`, `.opencode/cognitive-mode.json`, `.opencode/memory/`, or any host file outside `/home/mohammad/cognitive-lead-hq`.
- Do NOT bump `<system_version>` (must remain `9.106.0`).
- Do NOT run `git commit`, `git add`, `git checkout`, `git push`, `systemctl --user restart`, or live Playwright.

Relay note: this task arrived through a validated inbox pointer while host `mcp-brain.service` runs `COGNITIVE_MODE=relay`. Git-tracked `.opencode/cognitive-mode.json` stays `manual`. Follow-up `brain_turn` calls prepend `Handoff-ID:`.

## Local TODOs

- [x] Step 1: Verify Kanban ID and create this task
- [x] Step 2: Claim, schedule, and correct File and Status headers
- [x] Step 3: Inspect exact target ranges and sibling living docs
- [x] Step 4: Write failing 4-category offline TDD tests first
- [x] Step 5: Run the targeted RED suite and record failing test names
- [x] Step 6: Implement the Relay Mode human-gate idle contract in the executor
- [x] Step 7: Implement `hands_action` and idle footer in `relay_v2.py`
- [x] Step 8: Implement the closure provenance state machine in `brain-viewer/relay.py`
- [x] Step 9: Rebuild all 8 harnesses
- [x] Step 10: Update living docs and CHANGELOG
- [x] Step 11: Run the full verification suite
- [x] Step 12: Check acceptance boxes, lint, and confirm scope

## Acceptance Criteria

- [x] D1: `agents/cognitive-executor.md` scopes the review-approval relay to direct automatic mode, forbids the shell question tool on Relay human gates, and adds the Human-Gate Idle Rule. All 8 harness copies are rebuilt.
- [x] D2: `mcp-brain-bridge/relay_v2.py` sets `relay["hands_action"]` to `execute_handoff`, `idle_wait_for_brain_chat`, or `idle`, and appends the idle footer on paused, refused, and human-gate turns without the forbidden withheld wording.
- [x] D3: `brain-viewer/relay.py` `verify_export_provenance` lets a Manager closure approval succeed after a blocked unexported `HANDS_CLOSURE`, while an authorized closure, a later implementation or hotfix, and a self-approving assistant message still fail closed.
- [x] D4: The four new offline tests cover happy, boundary, negative, and concurrency cases, and the required suites plus docs-sync, prompt-check, and harness-check commands exit 0.
- [x] Scope stays inside the hard exclusions, and `<system_version>` remains `9.106.0`.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py tests/test_friction_sensor.py tests/test_prompt_sync.py
- **Expected result:** All selected suites pass with exit code 0 after the RED run.
- **Actual result:** `192 passed, 1 warning in 33.26s`
- **Exit code:** 0

RED command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q -k "test_executor_relay_mode_forbids_shell_question_tool_on_human_gates or test_relay_v2_human_gate_and_export_refusal_instruct_idle_without_shell_question or test_closure_provenance_allows_approval_after_blocked_closure_and_blocks_replays or test_closure_autodelivers_after_prior_blocked_hands_closure" tests/test_prompt_sync.py tests/test_brain_relay_v2.py tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py`
RED result: `4 failed, 179 deselected, 1 warning in 8.17s`, exit code 1. Failing tests: `test_executor_relay_mode_forbids_shell_question_tool_on_human_gates`, `test_relay_v2_human_gate_and_export_refusal_instruct_idle_without_shell_question`, `test_closure_provenance_allows_approval_after_blocked_closure_and_blocks_replays`, `test_closure_autodelivers_after_prior_blocked_hands_closure`. Raw rerun confirmed the missing scope guard, missing `hands_action`, closure export `409` after a blocked closure, and zero auto-delivery calls.

GREEN gate:
- `python3 scripts/build_antigravity_plugin.py --write --all` → `plugin (all): wrote 248 generated files across 8 harnesses, removed 0 stale`, exit 0
- `python3 -m py_compile brain-viewer/relay.py mcp-brain-bridge/relay_v2.py` → exit 0
- `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py tests/test_friction_sensor.py tests/test_prompt_sync.py` → `192 passed, 1 warning in 33.26s`, exit 0
- `python3 scripts/check_docs_sync.py` → `docs-sync: OK`, exit 0
- `python3 scripts/prompt-build/assemble_system_prompt.py --check` → `check: full prompt, manual prompt and 8 stage artifacts are current`, exit 0
- `python3 scripts/build_antigravity_plugin.py --check` → `plugin (all): in sync (248 generated files, 8 harnesses)`, exit 0
- Stack-skill skip: root /home/mohammad/cognitive-lead-hq; markers scanned: agents/cognitive-executor.md, mcp-brain-bridge/relay_v2.py, brain-viewer/relay.py, tests/; matched stack skills: none; reason: Task 517 edits Markdown agent protocols, pure-Python stdlib/httpx relay modules, generated harness bundles, and pytest suites without web, mobile, or backend framework code.

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Living folder docs updated for `agents/`, `mcp-brain-bridge/`, `brain-viewer/`, and `tests/`

## Risk & Rollback

- **Risk:** A provenance change could reopen closure replay, or a relay footer could break existing human-gate assertions.
- **Rollback plan:** Revert the executor, relay client, provenance function, tests, harness copies, and living docs. No schema migration is involved.

---

## Execution Log & Reasoning

Assumption A1: `claim_next` rewrote `**Status:**` to `in-progress` because the new file used `**Status:** open`, but it left `**File:**` on the backlog path. Only the File header was corrected. Estimate and Deadline stayed as written by `schedule_tasks`.

Assumption A2: live `brain-viewer/relay.py` has no `_has_po_review_pending` or `_is_closure_literal`. The state machine kept the existing PO check (`gate_state == "HUMAN_GATE_PO_REVIEW"` or `"PO_REVIEW_PENDING"` in content) and `is_closure_approval_literal`, and it kept the existing approved-by return of `message_id` or `None`.

Assumption A3: the self-approving negative case puts `PO_REVIEW_PENDING` inside the unauthorized closure message and does not seed a separate prior review. The state machine skips PO detection on a `HANDS_CLOSURE` message, so that embedded text does not create a fresh approval window. A later Manager literal then fails closed.

B1: `agents/cognitive-executor.md` now limits the shell question-tool relay to direct automatic mode and adds the Human-Gate Idle Rule. `mcp-brain-bridge/relay_v2.py` sets `hands_action` and appends the idle footer. Harness copies were regenerated.

B2: `verify_export_provenance` now keeps `PO_REVIEW_PENDING` after a blocked `HANDS_CLOSURE`. An authorized closure, implementation, or hotfix still resets the review boundary, and any prior closure clears the earlier Manager literal.

Scope check: `git status --short` shows no edits under `brain-viewer/store.py`, `brain-viewer/server.py`, `brain-viewer/static/`, `prompts/`, system prompts, `.opencode/memory/`, or `.opencode/cognitive-mode.json`. `<system_version>` remains `9.106.0`. No commit, push, service restart, or live Playwright was run.

Relayed QA Round 1 verdict: VERDICT: QA_PASSED (0 blocking defects).
Relayed Code Review verdict: PO_REVIEW_PENDING (0 blockers, 0 should-fix, 1 non-blocking NIT).
Manager closure approval: exact literal "Approved for closure" recorded in Brain ACP Chat at 2026-12-27T16:00:28Z (2026-12-27T17:00:28+01:00).
Closure gate check: `AGENTS.md` and `docs/conventions.md` name no additional full-suite closure command. The recorded GREEN run `192 passed` stays current with zero source edits since QA Round 1.



## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `a0e2c4ed5fb3d8c46469127fafa40a7d5d1db49e`
<!-- END_GIT_DIFF -->
