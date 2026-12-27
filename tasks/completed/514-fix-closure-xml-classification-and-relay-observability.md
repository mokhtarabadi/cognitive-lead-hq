# Task 514: Fix closure XML classification and relay auto-delivery observability

**File:** `tasks/completed/514-fix-closure-xml-classification-and-relay-observability.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-27T13:35:44Z
**Submitted:** 2026-12-27T13:30:20Z
**Started:** 2026-12-27T13:27:16Z
**Estimate:** 1.5h
**Deadline:** 2026-12-27

## Goal

Replace raw substring closure detection in `brain-viewer/gate_classifier.py` with clause-aware fail-closed classification (`_is_closure_task_xml`) so negated closure-tool mentions or `"fail closed"` + `tasks/completed/` do not misclassify approved implementation XML as `HANDS_CLOSURE`, and add structured warning logs plus SSE `reason` observability for provenance-blocked or failed auto-delivery in `brain-viewer/server.py`.

## Manager's Notes

Brainstorm: not required — single-domain bug fix in brain-viewer closure classification and auto-delivery observability.

Selected Option O1: clause-aware fail-closed classification plus structured warning logs and SSE `reason` fields. Rejected keeping raw substring matching, which mislabels negated tool mentions as closure XML.

Stack-skill skip: root /home/mohammad/cognitive-lead-hq; markers scanned: brain-viewer/gate_classifier.py, brain-viewer/server.py, tests/; matched stack skills: none; reason: brain-viewer uses pure Starlette and Python stdlib with no FastAPI, Flask, or frontend framework changes in Task 514.

Hard scope exclusions: do not modify `prompts/`, `system-prompt*.md`, `agents/`, `skill-templates/`, `mcp-brain-bridge/`, `mcp-context-server/`, `brain-viewer/relay.py`, `brain-viewer/tmux_delivery.py`, `brain-viewer/static/`, `.opencode/cognitive-mode.json`, or `.opencode/memory/`. Leave the 3 existing unstaged `.opencode/memory/` files untouched and strictly excluded from staging. Do not restart any systemd service and do not push or commit under ZAC.

Manual mode: do not call `brain_turn`. The QA handoff is the external Brain prompt.

## Local TODOs

- [x] Step 1: Create, schedule, and claim this task file
- [x] Step 2: Write the 4-category regression tests and record the RED run
- [x] Step 3: Implement fail-closed closure classification in `brain-viewer/gate_classifier.py`
- [x] Step 4: Add auto-delivery warning logs and SSE `reason` observability in `brain-viewer/server.py`
- [x] Step 5: Update living folder docs and `CHANGELOG.md`
- [x] Step 6: Run green verification, lint, and the QA transition

## Acceptance Criteria

- [x] Negated closure-tool reminders and `fail closed` plus `tasks/completed/` classify as `HANDS_IMPLEMENTATION`, while affirmative closure tool calls and completed-plus-closed directives stay `HANDS_CLOSURE`
- [x] Adversarial bypasses listed in the regression test remain `HANDS_CLOSURE`
- [x] An approved implementation XML that only negates the closure tool auto-delivers in assisted mode with `gate_state == "HANDS_IMPLEMENTATION"`
- [x] Provenance-blocked auto-delivery logs `relay auto-delivery blocked` and publishes a non-empty SSE `reason`
- [x] A delivery `OSError` logs `relay auto-delivery failed` and publishes `relay_gate` with the delivery error and `reason`
- [x] `brain-viewer/README.md`, `brain-viewer/DECISIONS.md`, `tests/README.md`, `tests/DECISIONS.md`, and `CHANGELOG.md` record the classification and observability contract

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py -k test_gate_classifier_closure_negation_and_adversarial_bypasses
- **Expected result:** RED before production edits, then the focused and regression suites pass with exit code 0 after the classifier and server changes.
- **Actual result:** GREEN. `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py` reported `67 passed, 1 warning in 21.44s`. `python3 -m py_compile brain-viewer/gate_classifier.py brain-viewer/server.py` exited 0. `python3 scripts/check_docs_sync.py` printed `docs-sync: OK` and exited 0. `git diff --cached --name-only` was empty. `git status --short` listed only the 9 task files plus untracked `tasks/in-progress/`.
- **Exit code:** 0

### GREEN run

- Command: `python3 -m py_compile brain-viewer/gate_classifier.py brain-viewer/server.py`
- Result: no output
- Exit code: 0
- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py`
- Result: `67 passed, 1 warning in 21.44s`
- Exit code: 0
- Command: `python3 scripts/check_docs_sync.py`
- Result: `docs-sync: OK`
- Exit code: 0

### RED run

- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py -k test_gate_classifier_closure_negation_and_adversarial_bypasses`
- Result: `1 failed, 45 deselected, 1 warning in 3.78s`
- Exit code: 1
- Raw diagnostic: `AssertionError: Do NOT call custom_context_qa_transition or custom_context_commit_and_clean_task.` expected `HANDS_IMPLEMENTATION`, got `HANDS_CLOSURE`.

- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py -k "test_approved_implementation_with_negated_closure_reminder_auto_delivers or test_autodelivery_provenance_block_and_delivery_error_log_warnings_and_emit_reason"`
- Result: `2 failed, 8 deselected, 1 warning in 5.24s`
- Exit code: 1
- Raw diagnostic: approved negated implementation waited for 1 delivery call and saw 0. Provenance-block assertion failed with `blocked_logs == []`.

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Zero `.opencode/memory/` files staged

## Risk & Rollback

- **Risk:** Over-narrow negation handling could hide a real closure instruction, or over-broad matching could again block approved implementation delivery.
- **Rollback plan:** Revert `brain-viewer/gate_classifier.py`, `brain-viewer/server.py`, the new tests, and the living-doc plus changelog notes.

---

## Execution Log & Reasoning

Assumption A1: `claim_next` would move the file and stamp `Started`, while leaving `**File:**` and `**Status:**` stale, so both headers were corrected by hand after the claim.

Callers of `classify_assistant_message` are `brain-viewer/server.py`, `brain-viewer/relay.py`, and the viewer tests. The classifier change is therefore visible to export provenance and auto-delivery without editing `relay.py`.

RED tests failed for the intended reasons: negated closure reminders classified as `HANDS_CLOSURE`, approved auto-delivery never called the delivery port, and provenance blocks emitted no `brain_viewer` warning.

`_is_closure_task_xml` now splits clauses, ignores negated mentions, and treats double negatives as affirmative. Closure still fails closed on any remaining affirmative `custom_context_commit_and_clean_task` mention, or on a non-negated `tasks/completed/` path plus an explicit closed-status directive.

`_run_turn` keeps the provenance reason, publishes it on `relay_gate`, logs blocked auto-delivery, and on `PermissionError`, `ValueError`, or `OSError` logs the delivery error and publishes a failure `relay_gate`. Logs carry session, message, kind, and reason only.

Living docs and `CHANGELOG.md` record the classification and observability contract. `.opencode/memory/` was not modified or staged.

GREEN suite: 67 passed. Docs sync OK. Syntax check OK.

### Pre-move closure audit

- `VERDICT: QA_PASSED` (QA Engineer Round 1)
- `PO_REVIEW_PENDING` (Code Reviewer technical approval; 1 non-blocking nit)
- Standalone Manager approval literal `"Approved for closure"` received at `2026-12-27T13:33:55Z`
- Closure test-gate check: `AGENTS.md` and `docs/conventions.md` name no mandatory full-suite closure command. No extra suite was invented. Recorded green runs stay current: `67 passed`, `py_compile` exit 0, and `docs-sync: OK`.
- Staged scope: the 9 intended implementation files plus the QA task file from the QA transition. Zero `.opencode/memory/` files staged. Worktree had no unstaged source edits after QA Round 1.
- Delivery: relay inbox pointer `tasks/.relay/inbox/hoff_d29163a4ce73.xml` (`0600`, not a symlink). Provenance gate already verified `PO_REVIEW_PENDING` and the Manager closure approval before the inbox write.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `5656fef88b4844503e87f1151258906f8dbff6aa`
<!-- END_GIT_DIFF -->
