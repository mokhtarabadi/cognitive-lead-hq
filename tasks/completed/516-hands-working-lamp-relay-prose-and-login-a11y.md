# Task 516: Harness-agnostic Hands Working lamp, relay prose directive, and login a11y fix

**File:** `tasks/completed/516-hands-working-lamp-relay-prose-and-login-a11y.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-27T15:30:55Z
**Submitted:** 2026-12-27T14:41:24Z
**Started:** 2026-12-27T14:32:42Z
**Estimate:** 2.5h
**Deadline:** 2026-12-27

## Goal

Add a harness-agnostic live Hands Working lamp backed by `relay_handoffs` and `relay_handoff_acked` SSE, prepend a runtime relay prose directive in `brain-viewer/acp_bridge.py` for `assisted`/`auto` sessions (Option O1), fix the live Playwright `D8` hidden login icon-glyph leak via CSS `[hidden]` enforcement, bump static assets to `?v=21`, and cover all four test categories offline.

## Manager's Notes

Brainstorm: not required — no Manager brainstorm request, zero SQLite schema migration, and fully reversible scope inside brain-viewer grounded by context-reports/task-516-discovery.md.

Selected Option `O1`: hydrate the Hands Working lamp from persisted `relay_handoffs` plus `relay_handoff_acked` SSE, inject `ACP_CHAT_RELAY_AUTO_DIRECTIVE` at runtime for `assisted`/`auto` sessions, and enforce CSS `[hidden]` so author flex/grid rules cannot leak login glyphs. Rejected Option `O2`: editing `system-prompt.manual.md`, `prompts/`, `agents/`, or `harnesses/` to change Brain courier prose. O2 is out of scope because this handoff forbids those paths and the runtime directive keeps the manual prompt unchanged.

Stack-skill skip: root /home/mohammad/cognitive-lead-hq; markers scanned: brain-viewer/server.py, brain-viewer/store.py, brain-viewer/acp_bridge.py, brain-viewer/static/, tests/; matched stack skills: none; reason: brain-viewer uses Starlette, SQLite, and vanilla HTML/CSS/JS with no FastAPI, React, Vue, Next.js, or mobile framework.

Hard scope exclusions: do not modify `prompts/`, `system-prompt.md`, `system-prompt.manual.md`, `prompts/stages/`, `agents/`, `harnesses/`, `skill-templates/`, `mcp-brain-bridge/`, `mcp-context-server/`, `mcp-lint-server/`, `.opencode/cognitive-mode.json`, `.opencode/memory/`, or any host file outside `/home/mohammad/cognitive-lead-hq`. Do not run `git commit`, `git add`, `git checkout`, `git push`, `systemctl --user restart`, or live Playwright commands during implementation.

Relay note: this task arrived through a validated inbox pointer while host `mcp-brain.service` runs `COGNITIVE_MODE=relay`. Git-tracked `.opencode/cognitive-mode.json` stays `manual`. Follow-up `brain_turn` calls for QA prepend `Handoff-ID:`.

Assumption: `get_active_relay_handoff` must reuse the existing `dict(row)` conversion used by `list_relay_handoffs` and must not invent `_handoff_row_to_dict`.

## Local TODOs

- [x] Step 1: Verify Kanban ID, QA budget, create this task, schedule, and claim
- [x] Step 2: Read sibling living docs and inspect exact edit anchors
- [x] Step 3: Write failing 4-category offline TDD tests first (RED)
- [x] Step 4: Implement D1 backend hydration and ack SSE
- [x] Step 5: Implement D2 dynamic Relay-Mode prose directive
- [x] Step 6: Implement D3 login glyph fix and D1 frontend lamp, bump assets to `?v=21`
- [x] Step 7: Run full GREEN verification suite and syntax/sync gates
- [x] Step 8: Update living folder docs and `CHANGELOG.md`
- [x] Step 9: Verify clean scope and complete checkboxes before QA transition
- [x] Step 10: Execute atomic QA transition and chain QA Engineer review

## Acceptance Criteria

- [x] `GET /api/sessions/{id}` and `GET /api/sessions/{id}/relay` return the newest unacked `delivered` or `exported` handoff as `active_handoff`, and a successful ack clears it
- [x] `POST /api/sessions/{id}/relay/ack` publishes `relay_handoff_acked` with `session_id`, `handoff_id`, `status`, `error`, `spin_detected`, and `handoff`, and an unknown `handoff_id` does not publish that event
- [x] Active handoffs stay isolated across concurrent sessions
- [x] `ACP_CHAT_RELAY_AUTO_DIRECTIVE` is prepended for `assisted` and `auto` non-slash prompts, omitted for `manual` or omitted `relay_mode`, omitted for slash commands, and not duplicated when already present
- [x] `#relay-working-badge` starts hidden, shows working elapsed `mm:ss` on delivery and hydration, ignores foreign `session_id` events, settles to acked or failed on `relay_handoff_acked`, and clears with `#relay-delivery-badge` on session switch and `showLogin()`
- [x] `index.html` and `sw.js` use `?v=21` with zero stale `?v=20` asset tags, and `#relay-working-badge` has `role="status"` and `aria-live="polite"`
- [x] `viewer.css` forces `display: none !important` for `[hidden]`, `#viewer-view[hidden]`, and `.chat-workspace[hidden]`, and disables `.relay-working-dot` animation under `prefers-reduced-motion: reduce`
- [x] Living docs, `ADR-025`, the tests ADR, and `CHANGELOG.md` record the lamp, SSE, runtime directive, and `[hidden]` guard

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py
- **Expected result:** RED before production edits, then the GREEN five-suite command passes with exit code 0 after the backend, bridge, and static asset changes.
- **Actual result:** RED then GREEN. RED `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py` reported `6 failed, 57 passed, 1 warning in 18.51s`. GREEN `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py tests/test_friction_sensor.py tests/test_prompt_sync.py` reported `188 passed, 1 warning in 23.90s`. Fresh pre-QA rerun reported `188 passed, 1 warning in 26.99s`. Hotfix RED `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py -k "hands_working_lamp or hidden_login_a11y"` reported `2 failed, 47 deselected, 1 warning in 2.69s`. Hotfix GREEN five-suite rerun reported `188 passed, 1 warning in 26.82s`.
- **Exit code:** 0

### GREEN run

- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py tests/test_friction_sensor.py tests/test_prompt_sync.py`
- Result: `188 passed, 1 warning in 23.90s`
- Exit code: 0
- Fresh pre-QA command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py tests/test_friction_sensor.py tests/test_prompt_sync.py`
- Fresh pre-QA result: `188 passed, 1 warning in 26.99s`
- Fresh pre-QA exit code: 0
- Hotfix RED command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py -k "hands_working_lamp or hidden_login_a11y"`
- Hotfix RED result: `2 failed, 47 deselected, 1 warning in 2.69s`
- Hotfix RED exit code: 1
- Hotfix RED diagnostic rerun: `mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py -k "hands_working_lamp or hidden_login_a11y" --tb=short` failed `test_hands_working_lamp_lifecycle_and_show_login_cleanup` because `selectSession()` still fetched `/relay`, and failed `test_static_assets_v21_and_hidden_login_a11y_css_guard` because `[hidden] .bi::before` was absent.
- Hotfix GREEN command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py tests/test_friction_sensor.py tests/test_prompt_sync.py`
- Hotfix GREEN result: `188 passed, 1 warning in 26.82s`
- Hotfix GREEN exit code: 0
- Command: `python3 -m py_compile brain-viewer/store.py brain-viewer/server.py brain-viewer/acp_bridge.py`
- Result: no output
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
- Command: `git status --short`
- Result: modified viewer, tests, living docs, `CHANGELOG.md`, and `DESIGN.md`; untracked `tasks/in-progress/`. No prompts, agents, harnesses, MCP servers, cognitive-mode, or memory paths.
- Exit code: 0
- Stack-skill skip: root /home/mohammad/cognitive-lead-hq; markers scanned: brain-viewer/server.py, brain-viewer/store.py, brain-viewer/acp_bridge.py, brain-viewer/static/, tests/; matched stack skills: none; reason: brain-viewer uses Starlette, SQLite, and vanilla HTML/CSS/JS with no FastAPI, React, Vue, Next.js, or mobile framework.
- Live browser QA skip: the approved handoff forbids `systemctl --user restart` and live Playwright. Live `GET /` now serves `viewer.js?v=21` and `viewer.css?v=21` from disk, but the login glyph leak was not rechecked in Playwright. Offline Node tests cover the lamp and CSS guard.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Hard scope exclusions honored: no edits to prompts, agents, harnesses, MCP servers, cognitive-mode, memory, or host files
- [x] No `git commit`, `git add`, `git checkout`, `git push`, systemd restart, or live Playwright during implementation

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A stale unacked handoff could leave the Hands Working lamp spinning after a reload, or a foreign session SSE frame could paint the wrong chat. A missing `[hidden]` guard could keep leaking Bootstrap icon glyphs on the login view.
- **Rollback plan:** Revert the Task 516 edits to `brain-viewer/` and `tests/`, restore `?v=20` asset tags, and leave the persisted `relay_handoffs` schema unchanged. No schema migration is introduced.

---

## Execution Log & Reasoning

- Step 1: `NEXT_ID=516`, no backlog collision, QA budget `0/1`. Created the backlog file, `schedule_tasks` wrote `2.5h` and `2026-12-27`, `claim_next` moved the file and stamped `Started: 2026-12-27T14:32:42Z`. `claim_next` left `**File:**` on the backlog path and `**Status:** backlog`; both headers were corrected to the in-progress path.
- Step 2: Read `brain-viewer/README.md`, `brain-viewer/DECISIONS.md` (`ADR-024`), `tests/README.md`, and `tests/DECISIONS.md` (`ADR-016`). `search_memory` returned no matching project memories.
- CSS cause: `#viewer-view` uses class `.chat-workspace`. `brain-viewer/static/viewer.css` L177-178 sets `.chat-workspace { display: flex; }`, which overrides the user-agent `[hidden] { display: none }` rule. The same file already restates `[hidden] { display: none !important; }` at L90-91, and the live `?v=20` stylesheet serves that rule. Later badge rules at L1738-1746 set `display: inline-flex` on `.relay-delivery-badge` and siblings, and the `[hidden]` badge overrides at L1757-1759, L1793-1795, and L1806-1808 use `display: none` without `!important`. Login itself has zero Bootstrap icons. The 37 login glyphs are the hidden `#viewer-view` icons. The approved guard adds `#viewer-view[hidden]` and `.chat-workspace[hidden]` with `display: none !important`.
- Assumption A1: The plan names the delivery SSE event `relay_delivered`, but `brain-viewer/server.py` publishes `relay_handoff` and `viewer.js` already listens for `relay_handoff`. The lamp starts from that live event. The `relay_handoff` payload carries `session_id` and a nested `handoff` with `handoff_id`, `status`, and `created_at`.
- Assumption A2: Live handoff statuses are `delivered` and `exported`. `inbox_fallback` is treated as the failed lamp state when that status or a delivery warning arrives.
- Assumption A3: Acking only the newest handoff leaves an older unacked handoff active. The hydration test acks every open handoff before asserting `active_handoff` is `None`.
- Assumption A4: `get_active_relay_handoff` returns `dict(row)`, matching `list_relay_handoffs`. No `_handoff_row_to_dict` helper is added.
- Steps 4-6: Added `get_active_relay_handoff`, session and relay `active_handoff`, and `relay_handoff_acked` after a successful ack. `apply_relay_mode_directive` prepends the runtime directive for assisted and auto non-slash prompts. The chat UI renders `#relay-working-badge` with `textContent`, hydrates from session and relay reads, and clears on session switch and login. CSS adds the `[hidden]` guard and token-only lamp styles. Assets moved to `?v=21`.
- Step 7: GREEN suite and syntax/sync gates exited 0. One intermediate CSS-guard assertion failed because a blanket `?v=20` replacement rewrote the stale-version check; that assertion was restored to reject `?v=20`.
- Step 8: Updated `brain-viewer/README.md`, `ADR-025`, `tests/README.md`, `ADR-017`, and `CHANGELOG.md`. `DESIGN.md` relay row now names `#relay-working-badge` and `?v=21`.
- Step 9: `git diff --cached --name-only` was empty. Scope stayed inside the allowed viewer, test, and doc files. Fresh pre-QA rerun of the five-suite command reported `188 passed, 1 warning in 26.99s`. Syntax and sync gates exited 0. `tasks/qa/` was empty. `lint_task_file` passed on the in-progress task file.
- Step 10: `qa_transition` moved the task to `tasks/qa/516-hands-working-lamp-relay-prose-and-login-a11y.md`, synced the `**File:**` header, stamped `Submitted: 2026-12-27T14:41:24Z`, left `**Status:** in-progress`, staged the Task 516 files, and injected the factual diff.
- QA Round 1: `VERDICT: QA_REJECTED` with hotfix handoff `hoff_d7ce5cf83131`. F1, F2, F3, and F4 reproduce. Dispute: live `relay_handoffs.created_at` is INTEGER epoch milliseconds from `clock.now_epoch_ms()`, not an ISO-8601 string. The ISO path is still a boundary defect if a string arrives, because `Number("2026-...")` is `NaN` and the lamp resets to `00:00`.
- Hotfix Step 1 D8 cause: login markup has zero Bootstrap icons. All 37 `<i class="bi ...">` nodes sit inside `#viewer-view`. `context-reports/task-516-discovery.md` recorded those 37 private-use glyphs in the login accessibility snapshot while `#viewer-view` was `hidden`, `aria-hidden="true"`, and `inert`, and while HEAD CSS already had `[hidden] { display: none !important; }`. Restating that display guard cannot remove generated `::before` icon content. The verified leak is Bootstrap Icons `::before` text inside the hidden workspace. `tools/prompt-composer/theme.css` has no `[hidden]` override. Live HTML now serves `?v=21` from disk; this hotfix still does not restart the service or run Playwright.
- Hotfix Steps 2-4: RED focused tests failed on the `/relay` fetch and the missing `::before` guard. `selectSession()` now hydrates only from `GET /api/sessions/{id}`. `parseTimestampMs` accepts epoch milliseconds and ISO-8601 strings. Ack and delivery events require an exact `session_id`. CSS suppresses `[hidden] .bi::before`.
- Hotfix Step 5: GREEN suite `188 passed, 1 warning in 26.82s`. `qa_transition` rejects a `tasks/qa/` path, so the QA-lane restage uses `stage_and_inject_diff`.
- QA Round 2: `VERDICT: QA_PASSED`. F1-F4 resolved. Non-blocking note: live Playwright glyph confirmation waits for a later Manager restart.
- Code Review: `PO_REVIEW_PENDING`. Zero blockers. Two nits: whitespace-only relay directive input, and a duplicated Assumption A4 log line. Closure waits for the Manager literal `Approved for closure`.
- Assumption A4: `get_active_relay_handoff` returns `dict(row)`, matching `list_relay_handoffs`. No `_handoff_row_to_dict` helper is added.
- Stack-skill skip: root /home/mohammad/cognitive-lead-hq; markers scanned: brain-viewer/server.py, brain-viewer/store.py, brain-viewer/acp_bridge.py, brain-viewer/static/, tests/; matched stack skills: none; reason: brain-viewer uses Starlette, SQLite, and vanilla HTML/CSS/JS with no FastAPI, React, Vue, Next.js, or mobile framework.
- Pre-move closure audit: relayed `VERDICT: QA_PASSED` (QA Round 2), `PO_REVIEW_PENDING` (Code Reviewer, zero blockers), and Manager closure approval `"Approved for closure"` at `2026-12-27T15:30:55Z`. `AGENTS.md` and `docs/conventions.md` name no extra full-suite closure command, so the recorded `188 passed` GREEN run remains current.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `7305a554ea6b9522586835d096aca751bfa5797c`
<!-- END_GIT_DIFF -->
