# Task 515: Full-auto relay chaining, Brain ACP Chat UI feedback, and test venv parity

**File:** `tasks/completed/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-27T14:05:04Z
**Submitted:** 2026-12-27T13:58:53Z
**Started:** 2026-12-27T13:52:15Z
**Estimate:** 3h
**Deadline:** 2026-12-27

## Goal

Fix all six grounded defects from the 7-pillar E2E audit handoff `hoff_adf3ca84d780`: inbox-pointer Relay Mode auto-chaining in `agents/cognitive-executor.md` plus 8 harnesses (`D1`); `relay_gate.reason` plus delivery error label in `viewer.js` (`D2`); visible `#relay-delivery-badge` showing target pane and handoff ID (`D3`); `.is-auto` token styling plus active hotfix loop counter (`D4`); `pathspec` venv discovery in `tests/test_friction_sensor.py` (`D5`); login `#viewer-view` `aria-hidden` plus `inert` and static icon `aria-hidden="true"` (`D8`).

## Manager's Notes

Brainstorm: not required — all six Task 515 fixes (D1–D5, D8) are grounded, reversible bug and UX fixes with clear single-option designs.

Selected Option `O1`: teach inbox-pointer Relay Mode authorization and zero-copy-paste QA/review chaining, surface relay gate reason and delivery feedback in Brain ACP Chat, and make the friction suite discover `pathspec` from the context-server venv.

root /home/mohammad/cognitive-lead-hq; markers scanned: agents/cognitive-executor.md, brain-viewer/static/, tests/; matched stack skills: none; reason: Task 515 updates Markdown agent specs, vanilla HTML/CSS/JS static assets, generated harness bundles, and pytest tests without React, Vue, Next.js, or FastAPI frameworks.

Hard scope exclusions: do not edit `prompts/fragments/`, `system-prompt.md`, `system-prompt.manual.md`, `brain-viewer/server.py`, `brain-viewer/relay.py`, `brain-viewer/gate_classifier.py`, `mcp-brain-bridge/`, `mcp-context-server/`, `.opencode/cognitive-mode.json`, `.opencode/memory/`, or any host file outside `/home/mohammad/cognitive-lead-hq`. Do not commit, push, or restart any systemd service under ZAC.

Relay note: this task arrived through a validated inbox pointer while host `mcp-brain.service` runs `COGNITIVE_MODE=relay`. Git-tracked `.opencode/cognitive-mode.json` stays `manual`. Follow-up `brain_turn` calls for QA and Code Review prepend `Handoff-ID:`.

Assumption: AGENTS.md asks for global harness reinstall after editing `agents/*.md`. This handoff forbids host files outside the repo and does not list reinstall commands, so in-repo harness rebuild is in scope and global reinstall stays deferred until after closure.

## Local TODOs

- [x] Step 1: Create, schedule, and claim this task file
- [x] Step 2: Add the relay-chaining and viewer regression tests and record the RED run
- [x] Step 3: Update executor relay chaining and rebuild all 8 harnesses
- [x] Step 4: Fix viewer relay feedback, login a11y, and bump the cache buster to `?v=20`
- [x] Step 5: Fix friction test `pathspec` venv discovery
- [x] Step 6: Update living folder docs and `CHANGELOG.md`
- [x] Step 7: Run green verification, lint, QA transition, and relay QA chain

## Acceptance Criteria

- [x] A validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer activates Relay Mode even when `.opencode/cognitive-mode.json` defaults to `manual` and shell `COGNITIVE_MODE` is unset, and Hands chains QA and Code Review via `brain_turn` with `Handoff-ID:` without asking the Manager to copy-paste
- [x] Hands falls back to Manual Mode only when `brain_turn` returns `MODE_LOCKED_MANUAL`
- [x] SSE `relay_gate` shows `data.reason` and lets a non-empty `data.gate_label` override the classification label, using text only
- [x] `#relay-delivery-badge` shows `Delivered · <target> (<handoff_id>)` or `Exported · <handoff_id>`, and switching sessions clears it
- [x] An auto session with `auto_hotfix_rounds > 0` adds `.is-auto` and `· loop N/3`, and a paused session removes `.is-auto`
- [x] `#viewer-view` starts `hidden`, `aria-hidden="true"`, and `inert`, `showLogin` / `showChat` toggle those attributes, and every static `<i class="bi ...">` has `aria-hidden="true"`
- [x] `_load_context_server()` appends `mcp-context-server/.venv` site-packages when `pathspec` is missing, and the friction suite passes under the brain-bridge venv
- [x] Static assets use `?v=20`, living docs and `CHANGELOG.md` record the contract, and rebuilt harness executor copies contain the inbox-pointer chaining rule

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py tests/test_friction_sensor.py tests/test_prompt_sync.py
- **Expected result:** RED before production edits, then the five suites pass with exit code 0 after the executor, viewer, and friction loader changes.
- **Actual result:** GREEN. `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py tests/test_friction_sensor.py tests/test_prompt_sync.py` reported `182 passed, 1 warning in 24.87s`.
- **Exit code:** 0

### GREEN run

- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py tests/test_friction_sensor.py tests/test_prompt_sync.py`
- Result: `182 passed, 1 warning in 24.87s`
- Exit code: 0
- Command: `node --check brain-viewer/static/viewer.js`
- Result: no output
- Exit code: 0
- Command: `node --check brain-viewer/static/sw.js`
- Result: no output
- Exit code: 0
- Command: `python3 scripts/check_docs_sync.py`
- Result: `docs-sync: OK`
- Exit code: 0
- Command: `python3 scripts/prompt-build/assemble_system_prompt.py --check`
- Result: `check: full prompt, manual prompt and 8 stage artifacts are current`
- Exit code: 0
- Command: `python3 scripts/build_antigravity_plugin.py --check`
- Result: `plugin (all): in sync (248 generated files, 8 harnesses)`
- Exit code: 0
- Stack-skill gate skip: root /home/mohammad/cognitive-lead-hq; markers scanned: agents/cognitive-executor.md, brain-viewer/static/, tests/; matched stack skills: none; reason: Task 515 updates Markdown agent specs, vanilla HTML/CSS/JS static assets, generated harness bundles, and pytest tests without React, Vue, Next.js, or FastAPI frameworks.
- Live browser QA skip: the approved handoff forbids restarting `brain-viewer`, so the running service still serves the previous asset query. Offline Node tests cover the new UI contract.
- First GREEN attempt failed `test_no_bare_context_paths_label` because the executor used a quoted `context_paths` list. The chaining rule was reworded, harnesses were rebuilt, and the five-suite rerun passed.

### RED run

- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_prompt_sync.py -k test_executor_inbox_pointer_authorizes_relay_qa_review_chaining`
- Result: `1 failed, 104 deselected in 1.09s`
- Exit code: 1
- Raw diagnostic: `AssertionError` because `unset` is missing from `agents/cognitive-executor.md`.

- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py -k test_node_viewer_js_relay_reason_delivery_badge_auto_and_login_a11y`
- Result: `1 failed, 46 deselected, 1 warning in 4.54s`
- Exit code: 1
- Raw diagnostic: `#viewer-view` tag is ` class="chat-workspace" hidden` and lacks `aria-hidden="true"`.

- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_friction_sensor.py`
- Result: `3 failed, 6 passed in 17.43s`
- Exit code: 1
- Raw diagnostic: `ModuleNotFoundError: No module named 'pathspec'` in `mcp-context-server/fsutil.py` for `test_qa_transition_records_rework_bounce_only_on_resubmission`, `test_commit_and_clean_task_scans_pre_diff_friction_and_fails_soft`, and `test_context_server_friction_mcp_tool_wrappers_end_to_end`.

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Zero `.opencode/memory/` files staged

## Risk & Rollback

- **Risk:** Over-broad Relay Mode wording could make Hands call `brain_turn` when the bridge is truly locked, or a delivery badge could leak session state across a session switch.
- **Rollback plan:** Revert `agents/cognitive-executor.md`, the rebuilt harness copies, `brain-viewer/static/`, the new tests, `tests/test_friction_sensor.py`, and the living-doc plus changelog notes.

---

## Execution Log & Reasoning

Assumption A1: `claim_next` moves the file and stamps `Started`, while leaving `**File:**` on the backlog path and `**Status:**` as `backlog`. Both headers were corrected by hand after the claim.

Assumption A2: global harness reinstall is deferred because this handoff forbids host files outside the repo. In-repo rebuild remains required.

Validation: inbox file is a regular `0600` file of 23850 bytes, not a symlink. `AGENTS.md`, `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, and `docs/conventions.md` were read. `.opencode/memory/index.md` was read. `search_memory` for relay and viewer constraints returned no matches. `read_memory` loaded `workflows/brain_turn_mode_line`, `workflows/global-install-upgrade`, and `workflows/rtk_first_verification`. QA budget was `0/1`. `NEXT_ID` was 515 with no collision. Living docs were read: `agents/README.md`, `agents/DECISIONS.md`, `brain-viewer/README.md`, `brain-viewer/DECISIONS.md` (`ADR-023` latest), `tests/README.md`, and `tests/DECISIONS.md` (`ADR-015` latest). `CHANGELOG.md` `[Unreleased]` already has `### Fixed`.

Graph stats were not required before the task file write. Shared-function impact checks run before production edits.

The first graph read was stale and scoped to 22 files. A rebuild completed with 117/117 code files and truncated docs. Source slices were read directly before edits.

RED tests failed for the intended reasons: executor text lacked the unset-shell Relay Mode rule, `#viewer-view` lacked `aria-hidden`, and three friction tests raised `ModuleNotFoundError: pathspec`.

`agents/cognitive-executor.md` now treats a validated inbox pointer as Relay Mode even when git mode is `manual` and shell `COGNITIVE_MODE` is unset. Hands chains QA and Code Review with `Handoff-ID:` and falls back to Manual Mode only on `MODE_LOCKED_MANUAL`. The first wording used a quoted `context_paths` list, which `test_no_bare_context_paths_label` rejects, so the rule now says to pass the QA task file through `context_paths`. Harness rebuild wrote 248 files and `--check` passed.

`viewer.js` renders `relay_gate.reason`, lets a non-empty gate label override the classification label, shows the delivery badge, and toggles login workspace `aria-hidden` and `inert`. `showLogin` and `showChat` guard `removeAttribute` so older Node stubs stay compatible. Session switch and session render clear the delivery badge. Static assets moved to `?v=20`. All 37 static Bootstrap icons already had `aria-hidden="true"`.

`_load_context_server()` appends context-server venv site-packages when `pathspec` is missing. The friction suite passed 9 tests under the brain-bridge venv.

Living docs, `ADR-024`, `ADR-016`, the agents ADR, `DESIGN.md` cache buster, and `CHANGELOG.md` `[Unreleased]` `### Fixed` record the contract. Global harness reinstall remains deferred because this handoff forbids host writes.

GREEN suite: 182 passed. Docs sync OK. Prompt check OK. Plugin check OK. JS syntax OK.

QA transition moved this file to `tasks/qa/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md`, staged the 24 implementation files plus the task file, and injected the diff. `**Status:**` stayed `in-progress`, which matches prior `qa_transition` behavior.

Relay QA returned `VERDICT: QA_PASSED` with zero blocking findings. Code Review returned `PO_REVIEW_PENDING` and `HUMAN_GATE_REQUIRED` with gate label `PO closure approval required`. Two non-blocking nits: clear `#relay-delivery-badge` inside `showLogin()`, and check Step 7 during closure cleanup. Step 7 is checked now because the relay QA and review chain completed. The badge nit stays open for a later task.

### Pre-move closure audit

- `VERDICT: QA_PASSED` (QA Engineer Round 1)
- `PO_REVIEW_PENDING` (Code Reviewer technical approval; 2 non-blocking nits)
- Standalone Manager approval literal `"Approved for closure"` received at `2026-12-27T14:03:15Z`
- Closure test-gate check: `AGENTS.md` and `docs/conventions.md` name no mandatory full-suite closure command. No extra suite was invented. Recorded green runs stay current: `182 passed`, `node --check`, `docs-sync: OK`, `assemble --check`, and `plugin --check`.
- Staged scope: the 24 intended implementation files plus the QA task file. Zero `.opencode/memory/` files and zero excluded files staged. Worktree source files match the index. The task file has unstaged closure-log edits only.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `85e2ca815d91c1bf4dc119bf60463a42d78f742b`
<!-- END_GIT_DIFF -->
