# Task 516: Harness-agnostic Hands Working lamp, relay prose directive, and login a11y fix

**File:** `tasks/qa/516-hands-working-lamp-relay-prose-and-login-a11y.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index b0e7a78..0c0919f 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 516 — Harness-agnostic Hands Working lamp and relay prose directive (2026-12-27):** Brain ACP Chat `?v=21` hydrates `#relay-working-badge` from `active_handoff` and `relay_handoff`, then settles it on `relay_handoff_acked`. Assisted and auto sessions prepend `ACP_CHAT_RELAY_AUTO_DIRECTIVE` at runtime without editing prompt files.
+
 - **Task 512 — Passive friction sensor, retrospective digest, and Manager-gated HQ exporter (`v9.106.0`) (2026-12-27):** added stdlib-only `mcp-context-server/friction_sensor.py`, three `CustomContext` tools (`record_friction_event`, `build_retrospective_digest`, `export_hq_sensor_issue`), fail-soft hooks in `qa_transition`, `commit_and_clean_task`, and `relay_v2.py`, plus workspace `--body-file` export under `tasks/.sessions/`. Bumped `<system_version>` from `9.105.0` to `9.106.0` before prompt rebuild.

 - **Task 509 — Safe tmux pointer delivery, auto-loop pause, and Telegram gate pings (2026-12-27):** Brain ACP Chat `?v=19` writes Hands XML to the `0600` inbox first, then pastes only a verified one-line pointer when `driver="tmux"`. Unsafe panes fall back to inbox. Auto mode caps hotfix rounds at 3, three identical `diff_hash` values trip a spin pause, and Pause/Resume is the operator kill switch. Opt-in Bot API Telegram pings stay HTML-escaped, cooldown-throttled, and free of prompts or diffs.
@@ -30,6 +32,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 516 — Hidden login glyph leak and delivery-badge cleanup (2026-12-27):** CSS now forces `display: none !important` on `[hidden]`, `#viewer-view[hidden]`, and `.chat-workspace[hidden]`, and suppresses `[hidden] .bi::before` so the 37 hidden workspace icon glyphs stay out of the login accessibility tree. `showLogin()` also clears `#relay-working-badge` and `#relay-delivery-badge`. QA hotfix: `selectSession()` no longer races a second `/relay` read, elapsed time parses ISO-8601 stamps, and `relay_handoff_acked` ignores a missing or foreign `session_id`.
+
 - **Task 515 — Full-auto relay chaining, Brain ACP Chat UI feedback, and test venv parity (2026-12-27):** a validated inbox pointer now authorizes Relay Mode QA and Code Review chaining even when git mode stays `manual`. Brain ACP Chat `?v=20` shows relay gate reasons, delivery target and handoff id, auto-loop state, and login workspace `aria-hidden` plus `inert`. The friction suite discovers `pathspec` from the context-server venv.

 - **Task 514 — Closure XML classification and relay auto-delivery observability (2026-12-27):** `brain-viewer/gate_classifier.py` now classifies closure XML with clause-aware fail-closed negation instead of raw substring matching, so a negated closure-tool reminder stays implementation XML. `brain-viewer/server.py` logs provenance-blocked or failed auto-delivery and publishes the failure `reason` on `relay_gate`.
diff --git a/DESIGN.md b/DESIGN.md
index af8834c..12753d3 100644
--- a/DESIGN.md
+++ b/DESIGN.md
@@ -181,7 +181,7 @@ Both the **Multi-Voice Composer Tray** (`brain-viewer`) and the **Web Shell Reco
 | **Install App Button** (`#btn-install-app`, `#web-shell-install-app`) | Hidden when already `display-mode: standalone` or before `beforeinstallprompt` fires. | Prompt in flight: button disabled (single-flight re-entrancy guard) while awaiting `userChoice`. | Dismissed or unavailable: button hides cleanly with zero thrown errors. | `accepted` / `appinstalled`: button hides and announces installation via polite live region. |
 | **Project & Relay Strip** (`#relay-status-bar`, `#relay-popover`) | `--gd-surface` pill (`Manual · Unbound`) + compact `.btn-icon-only` `bi-link-45deg` bind trigger (`32x32px` desktop / `44x44px` coarse touch). | `--gd-info` / `--gd-accent` pill (`<project_slug> · <mode>`) while a turn or export runs. | `--gd-danger` border/text naming invalid project root, binding conflict (`409`), or blocked gate while preserving manual XML copy. | `--gd-warning` gate highlight (`Plan ready`, `Clarification needed`, `PO closure pending`) paired with a gate-specific polite live announcement and browser notification. |
 | **Send to Hands Action** (`.btn-relay-export` on XML cards) | Shown on assistant cards with `xml_count > 0` in bound sessions (`bi-send-arrow-up` + `.sr-only` `"Send to Hands"`). | Disabled with `aria-busy="true"` while `POST /api/sessions/{id}/relay/export` runs. | `--gd-danger` inline status showing exact `409`/`403` gate or path reason; XML copy stays active. | Swaps icon to `bi-check2` (`Exported`) and copies the 1-line `tasks/.relay/inbox/<id>.xml` trigger pointer to clipboard. |
-| **Relay Pause and tmux Driver** (`#btn-relay-pause`, `#relay-paused-badge`, `#relay-driver-select`, `#relay-tmux-window`, `#relay-delivery-badge`, `?v=20`) | Pause button hidden while unbound. Driver defaults to inbox. Window defaults to `hands`. | Bound session shows icon-only pause (`bi-pause-circle`, `aria-pressed="false"`, `>=24x24px`, visible `:focus-visible`). | Paused badge uses `--gd-warning` on `--gd-raised` and reads `Paused` or `Paused · <reason>` via `textContent`. Pressed pause uses `--gd-danger` and `bi-play-circle`. tmux fallback surfaces `tmux_warning` inline and keeps XML copy active. | Resume clears the badge, restores `aria-pressed="false"`, and announces the new relay state through the polite live region. |
+| **Relay Pause and tmux Driver** (`#btn-relay-pause`, `#relay-paused-badge`, `#relay-driver-select`, `#relay-tmux-window`, `#relay-delivery-badge`, `#relay-working-badge`, `?v=21`) | Pause button hidden while unbound. Driver defaults to inbox. Window defaults to `hands`. | Bound session shows icon-only pause (`bi-pause-circle`, `aria-pressed="false"`, `>=24x24px`, visible `:focus-visible`). | Paused badge uses `--gd-warning` on `--gd-raised` and reads `Paused` or `Paused · <reason>` via `textContent`. Pressed pause uses `--gd-danger` and `bi-play-circle`. tmux fallback surfaces `tmux_warning` inline and keeps XML copy active. | Resume clears the badge, restores `aria-pressed="false"`, and announces the new relay state through the polite live region. |

 ### Graphite Desk App Icons & Dual Installable PWA

diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index adeb1b3..e613f42 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,14 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-27] ADR-025: Harness-agnostic Hands Working lamp, runtime relay directive, and hidden login guard
+
+- **Context:** Operators could not see whether Hands was still working after a relay delivery. Manual Brain prompts still asked the Manager to copy-paste XML even in assisted or auto sessions. The login accessibility tree still exposed 37 Bootstrap icon `::before` glyphs from the hidden `#viewer-view`, even though HEAD CSS already forced `[hidden] { display: none !important; }`.
+- **Decision:** Persist no new schema. `get_active_relay_handoff` returns the newest unacked `delivered` or `exported` row, and both session reads expose it as `active_handoff`. A successful ack publishes `relay_handoff_acked`. The chat UI shows `#relay-working-badge` from that row and from `relay_handoff`, using text only. `selectSession()` hydrates the lamp from `GET /api/sessions/{id}` and does not issue a second `/relay` read. Elapsed time parses epoch milliseconds and ISO-8601 strings, and ack events fail closed unless `session_id` matches the active session. Option O1 prepends `ACP_CHAT_RELAY_AUTO_DIRECTIVE` at runtime for assisted and auto non-slash prompts instead of editing prompt files. CSS forces `display: none !important` on `[hidden]`, `#viewer-view[hidden]`, and `.chat-workspace[hidden]`, and suppresses `[hidden] .bi::before` generated content. Static assets stay on `?v=21`.
+- **Consequences:** The Hands Working lamp survives reloads and session switches without a stale `/relay` clobber. Assisted and auto Brain turns stop asking for manual XML ferrying while approval gates stay intact. Hidden login icon glyphs are suppressed at the generated-content layer.
+- **Rollback:** Revert `brain-viewer/`, the new regression tests, and this note. The `relay_handoffs` schema stays unchanged.
+
+<!-- provenance: tasks/in-progress/516-hands-working-lamp-relay-prose-and-login-a11y.md -->
+
 ## [2026-12-27] ADR-024: Relay gate reason, delivery badge, auto-loop styling, and login workspace a11y

 - **Context:** `relay_gate` published a delivery `reason`, but the chat UI ignored it and kept an empty classification label. Successful tmux delivery announced only `Delivered to tmux`, with no target or handoff id. Auto sessions had no loop counter or `.is-auto` state. The hidden `#viewer-view` stayed in the accessibility tree on the login screen.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 0e8aa5d..620fa76 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -4,10 +4,10 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero

 ## Files

-- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive plus `project_root` / `project_slug` / `relay_mode` / `hands_target` / `force_rebind` binding) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (returns `turn_id`, persists `sender`/`gate_state`/`xml_count`, with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, per-frame `_require_auth` check (cookie or loopback Bearer with `read` scope), `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`, `relay_gate`, `relay_state`, `relay_handoff`). Open SSE streams race the hub queue against `shutdown_event` and exit as soon as lifespan sets that event, then Uvicorn stops with `timeout_graceful_shutdown=5`. API v2 adds cookie-only `/api/tokens` (`GET`/`POST`/`DELETE`, `X-Requested-With: brain-viewer`), `GET /api/projects`, `GET /api/projects/resolve`, `GET /api/sessions/{id}/turns/{turn_id}`, `GET /api/sessions/{id}/messages/{message_id}`, `GET /api/sessions/{id}/relay`, `POST /api/sessions/{id}/relay/export`, `POST /api/sessions/{id}/relay/ack`, `POST /api/sessions/{id}/relay/pause`, and `POST /api/sessions/{id}/relay/resume`. Pause blocks Bearer export with `409` and suppresses Manager-turn auto-delivery. Auto mode caps hotfix exports at 3 rounds. Three identical trailing `diff_hash` values on ack trip a spin pause. Approved Manager turns in `assisted` or `auto` auto-deliver eligible Hands XML. Opt-in Telegram gate pings use `BRAIN_VIEWER_TELEGRAM_BOT_TOKEN`, `BRAIN_VIEWER_TELEGRAM_CHAT_ID`, and optional `BRAIN_VIEWER_TELEGRAM_THREAD_ID`. Cookie-authenticated `POST`/`PATCH`/`DELETE` routes enforce same-origin CSRF (`Origin`/`Sec-Fetch-Site`); token and relay mutations also require `X-Requested-With: brain-viewer`. Bearer tokens are loopback-direct only and reject forwarded proxy headers with `403`. CLI `--create-token <label>` mints a `bv_tok_` token (`--token-scopes`, `--token-user`, `--out-file`) and exits without starting Uvicorn. Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
+- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive plus `project_root` / `project_slug` / `relay_mode` / `hands_target` / `force_rebind` binding) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (returns `turn_id`, persists `sender`/`gate_state`/`xml_count`, with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, per-frame `_require_auth` check (cookie or loopback Bearer with `read` scope), `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`, `relay_gate`, `relay_state`, `relay_handoff`, `relay_handoff_acked`). `GET /api/sessions/{id}` and `GET /api/sessions/{id}/relay` return `active_handoff`, the newest unacked `delivered` or `exported` handoff, or `null` after ack. Open SSE streams race the hub queue against `shutdown_event` and exit as soon as lifespan sets that event, then Uvicorn stops with `timeout_graceful_shutdown=5`. API v2 adds cookie-only `/api/tokens` (`GET`/`POST`/`DELETE`, `X-Requested-With: brain-viewer`), `GET /api/projects`, `GET /api/projects/resolve`, `GET /api/sessions/{id}/turns/{turn_id}`, `GET /api/sessions/{id}/messages/{message_id}`, `GET /api/sessions/{id}/relay`, `POST /api/sessions/{id}/relay/export`, `POST /api/sessions/{id}/relay/ack`, `POST /api/sessions/{id}/relay/pause`, and `POST /api/sessions/{id}/relay/resume`. Pause blocks Bearer export with `409` and suppresses Manager-turn auto-delivery. Auto mode caps hotfix exports at 3 rounds. Three identical trailing `diff_hash` values on ack trip a spin pause. Approved Manager turns in `assisted` or `auto` auto-deliver eligible Hands XML. Opt-in Telegram gate pings use `BRAIN_VIEWER_TELEGRAM_BOT_TOKEN`, `BRAIN_VIEWER_TELEGRAM_CHAT_ID`, and optional `BRAIN_VIEWER_TELEGRAM_THREAD_ID`. Cookie-authenticated `POST`/`PATCH`/`DELETE` routes enforce same-origin CSRF (`Origin`/`Sec-Fetch-Site`); token and relay mutations also require `X-Requested-With: brain-viewer`. Bearer tokens are loopback-direct only and reject forwarded proxy headers with `403`. CLI `--create-token <label>` mints a `bv_tok_` token (`--token-scopes`, `--token-user`, `--out-file`) and exits without starting Uvicorn. Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
 - `audio.py` — Bounded async FFmpeg audio normalization (`AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `detect_audio_demuxer`, `resolve_ffmpeg_bin`): converts browser `MediaRecorder` captures (`audio/webm;codecs=opus`, `audio/ogg;codecs=opus`, `audio/mp4`) and non-canonical audio containers into canonical `audio/wav` (24 kHz mono PCM16, or `BRAIN_VIEWER_AUDIO_FORMAT=mp3` for 192 kbps MP3) with fixed argv (no `shell=True`), `-protocol_whitelist file` + magic-byte demuxer allowlisting before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + SIGKILL, bounded `asyncio.Semaphore(2)`, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, and canonical pass-through when `transcode=False`.
-- `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, uses `session_cwd_builder` so the Grok session cwd is `brain-profile` and sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
-- `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived`, schema-v2 `project_root` / `project_slug` / `relay_mode` / `hands_target_json`, schema-v3 `relay_paused` / `relay_pause_reason` / `auto_hotfix_rounds` / `last_diff_hashes_json`, and 1-to-1 active `project_root` via `idx_chat_sessions_active_project_root`, with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata, `sender` / `gate_state` / `xml_count`, and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row), `api_tokens` (hashed Bearer tokens, scopes, throttled `last_used_at`, revoke), `relay_turns`, and `relay_handoffs`. Binding a second active session to the same `project_root` raises `ProjectBindingConflictError` unless `force_rebind=True`.
+- `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, uses `session_cwd_builder` so the Grok session cwd is `brain-profile` and sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), prepends `ACP_CHAT_RELAY_AUTO_DIRECTIVE` for `assisted` and `auto` non-slash prompts (Option O1 runtime injection; omitted for `manual`, slash commands, and text that already contains the directive), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
+- `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived`, schema-v2 `project_root` / `project_slug` / `relay_mode` / `hands_target_json`, schema-v3 `relay_paused` / `relay_pause_reason` / `auto_hotfix_rounds` / `last_diff_hashes_json`, and 1-to-1 active `project_root` via `idx_chat_sessions_active_project_root`, with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata, `sender` / `gate_state` / `xml_count`, and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row), `api_tokens` (hashed Bearer tokens, scopes, throttled `last_used_at`, revoke), `relay_turns`, and `relay_handoffs` (`get_active_relay_handoff` returns the newest unacked delivered or exported row). Binding a second active session to the same `project_root` raises `ProjectBindingConflictError` unless `force_rebind=True`.
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, a sliding login rate limiter, loopback Bearer helpers (`TOKEN_PREFIX` `bv_tok_`, `mint_api_token`, `extract_bearer_token`, `is_loopback_direct_request`), and same-origin CSRF helper `check_same_origin_request`.
 - `gate_classifier.py` — Pure stdlib CommonMark-aware Hands XML extractor (`hands_discovery_task`, `hands_implementation_task`, `hands_combined_task`), exact English approval-literal guards (`approved` for plans; `Approved for closure` / `Close task` for closure), and deterministic assistant-message gate classification. Closure classification is fail-closed and clause-aware via `_is_closure_task_xml`: a negated closure-tool mention or a `fail closed` scan of `tasks/completed/` stays implementation XML, while any affirmative closure-tool call, or a non-negated completed path plus an explicit closed-status directive, stays closure.
@@ -15,7 +15,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - `tmux_delivery.py` — `SafeTmuxPointerDelivery` writes the `0600` inbox XML first, then pastes only a validated one-line pointer into a verified Hands pane. `driver="tmux"` checks the pane command allowlist and canonical cwd inside `project_root`. `node` is allowed only in the dedicated `tmux_window`. Unsafe panes, paths, triggers, spawn failures, and tmux errors fall back to inbox. Optional `auto_spawn` starts an allowlisted Hands CLI in a detached session or window and never replaces an occupied `bash` or `htop` pane. All tmux calls use list argv and never `shell=True`.
 - `telegram_notifier.py` — Opt-in Bot API Human-Gate notifier. Sends compact HTML with project slug and gate label only, escapes `&`/`<`/`>`, strips U+200C, caps the body at 512 chars, applies a 30s per-`(session_id, gate_kind)` cooldown, and redacts bot tokens from errors. Unconfigured env returns `telegram_unconfigured` with zero HTTP calls.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=20`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) plus pinned `bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI, icon-only chrome controls (`.btn-icon-only` + `.sr-only`), Chrome-installable PWA (`#btn-install-app`, `/manifest.webmanifest`, `pwa_icons.py` pure-stdlib `180`/`192`/`512`/`maskable-512` PNG + SVG icons), Dark/Light `--gd-sans` and `--gd-mono` token parity, persisted `A-`/`100%`/`A+` font zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), `#bv-a11y-status` polite live region, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#relay-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), Project & Relay strip (`#relay-status-bar`, `#relay-project-badge`, `#relay-gate-badge`, `#relay-delivery-badge`, `#relay-paused-badge`, `#btn-relay-pause`, `#btn-relay-settings`, `#relay-popover`, `#relay-driver-select`, `#relay-tmux-window`) with `textContent`-only rendering, `relay_gate.reason` inline on `#relay-error`, a non-empty gate label overriding the classification label, `#relay-delivery-badge` showing `Delivered · <target> (<handoff_id>)` or `Exported · <handoff_id>`, `.is-auto` plus `· loop N/3` on an active auto session, `#viewer-view` starting `hidden` with `aria-hidden="true"` and `inert`, Pause/Resume kill switch, and `.btn-relay-export` Send to Hands export that copies the `tasks/.relay/inbox/<id>.xml` trigger pointer and surfaces `tmux_warning` on inbox fallback, `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs and `bv_voice_drafts_v1` IndexedDB store, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline multi-voice recording (`#btn-record-voice` with `#voice-count-badge` capability-gated + hybrid `#voice-tray` preserving `#voice-preview-audio` for single clip and `#voice-clips-list` for 2–4 clips + per-clip client Download with sanitized UTC filename + per-session `Map` + fail-soft `bv_voice_drafts_v1` IndexedDB persistence + `#btn-voice-add` up to combined cap 4 + retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=21`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) plus pinned `bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI, icon-only chrome controls (`.btn-icon-only` + `.sr-only`), Chrome-installable PWA (`#btn-install-app`, `/manifest.webmanifest`, `pwa_icons.py` pure-stdlib `180`/`192`/`512`/`maskable-512` PNG + SVG icons), Dark/Light `--gd-sans` and `--gd-mono` token parity, persisted `A-`/`100%`/`A+` font zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), `#bv-a11y-status` polite live region, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#relay-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), Project & Relay strip (`#relay-status-bar`, `#relay-project-badge`, `#relay-gate-badge`, `#relay-delivery-badge`, `#relay-working-badge`, `#relay-paused-badge`, `#btn-relay-pause`, `#btn-relay-settings`, `#relay-popover`, `#relay-driver-select`, `#relay-tmux-window`) with `textContent`-only rendering, `relay_gate.reason` inline on `#relay-error`, a non-empty gate label overriding the classification label, `#relay-delivery-badge` showing `Delivered · <target> (<handoff_id>)` or `Exported · <handoff_id>`, `.is-auto` plus `· loop N/3` on an active auto session, `#relay-working-badge` Hands Working lamp with elapsed `mm:ss`, ack and failure states, and `textContent`-only rendering, CSS `[hidden]` / `#viewer-view[hidden]` / `.chat-workspace[hidden]` guard with `display: none !important`, plus `[hidden] .bi::before` suppression so hidden workspace icon glyphs stay out of the login accessibility tree, `#viewer-view` starting `hidden` with `aria-hidden="true"` and `inert`, Pause/Resume kill switch, and `.btn-relay-export` Send to Hands export that copies the `tasks/.relay/inbox/<id>.xml` trigger pointer and surfaces `tmux_warning` on inbox fallback, `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs and `bv_voice_drafts_v1` IndexedDB store, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline multi-voice recording (`#btn-record-voice` with `#voice-count-badge` capability-gated + hybrid `#voice-tray` preserving `#voice-preview-audio` for single clip and `#voice-clips-list` for 2–4 clips + per-clip client Download with sanitized UTC filename + per-session `Map` + fail-soft `bv_voice_drafts_v1` IndexedDB persistence + `#btn-voice-add` up to combined cap 4 + retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

diff --git a/brain-viewer/acp_bridge.py b/brain-viewer/acp_bridge.py
index f19bd8f..820678b 100644
--- a/brain-viewer/acp_bridge.py
+++ b/brain-viewer/acp_bridge.py
@@ -37,6 +37,37 @@ ACP_CHAT_OPENUI_REMINDER = (
     "+ Markdown/Mermaid/XML for substantive replies.]"
 )

+# Option O1: inject relay courier prose at runtime for assisted/auto sessions.
+# Editing system-prompt.manual.md would change every manual courier session and
+# is outside this viewer's prompt-file boundary. Session-scoped injection keeps
+# human approval gates intact while stopping copy-paste ferry instructions.
+ACP_CHAT_RELAY_AUTO_DIRECTIVE = (
+    "[Brain ACP Chat Relay Active: Automated inbox/tmux delivery is enabled for this session. "
+    "Do NOT ask the Manager to manually copy-paste XML blocks, discovery reports, or QA/review prompts. "
+    "Keep all human approval gates intact: stop for explicit Manager 'Approved' before emitting implementation XML, "
+    "and stop for explicit Manager 'Approved for closure' before emitting closure XML.]"
+)
+
+
+def apply_relay_mode_directive(text: str, relay_mode: str | None = None) -> str:
+    """Prepend the relay directive for assisted/auto non-slash prompts.
+
+    Manual sessions, omitted mode, slash commands, and text that already
+    contains the directive are returned unchanged so ACP slash parsing and
+    duplicate injection stay safe.
+    """
+    payload = text if isinstance(text, str) else ""
+    mode = str(relay_mode or "manual")
+    if mode not in ("assisted", "auto"):
+        return payload
+    if payload.lstrip().startswith("/"):
+        return payload
+    if ACP_CHAT_RELAY_AUTO_DIRECTIVE in payload:
+        return payload
+    if not payload:
+        return ACP_CHAT_RELAY_AUTO_DIRECTIVE
+    return ACP_CHAT_RELAY_AUTO_DIRECTIVE + "\n" + payload
+

 def _dump_obj(obj: Any) -> dict[str, Any]:
     """Safely convert a Pydantic model or dict into a plain JSON-serializable dict."""
@@ -771,6 +802,7 @@ class AcpBridgeManager:
         pastes: list[dict[str, str]] | None = None,
         saved_config: dict[str, str] | None = None,
         attachments: list[dict[str, Any]] | None = None,
+        relay_mode: str = "manual",
     ) -> dict[str, Any]:
         """Send one user turn (splitting >128 KiB pastes across preparatory Strategy C turns, plus optional image/audio blocks)."""
         live = self._live.get(local_session_id)
@@ -849,6 +881,8 @@ class AcpBridgeManager:
                             }

                 is_slash_cmd = text.lstrip().startswith("/")
+                # Relay prose rides on the user text block, never ahead of a slash command.
+                prompt_text = apply_relay_mode_directive(text, relay_mode)
                 sent_full_pref = False
                 final_blocks: list[Any] = []
                 # Never prepend display instructions before an ACP slash command so the agent parses `/cmd`.
@@ -858,8 +892,8 @@ class AcpBridgeManager:
                         sent_full_pref = True
                     else:
                         final_blocks.append(acp.text_block(ACP_CHAT_OPENUI_REMINDER))
-                if text.strip():
-                    final_blocks.append(acp.text_block(text))
+                if prompt_text.strip():
+                    final_blocks.append(acp.text_block(prompt_text))
                 if batches:
                     final_blocks.extend(batches[-1])
                 if media_blocks:
diff --git a/brain-viewer/server.py b/brain-viewer/server.py
index 285d51b..4786fc6 100644
--- a/brain-viewer/server.py
+++ b/brain-viewer/server.py
@@ -829,6 +829,7 @@ def create_app(
                 "in_flight": in_flight,
                 "pending": pending,
                 "active_gate": _active_gate_for_session(sid),
+                "active_handoff": store.get_active_relay_handoff(sid),
             }
         )

@@ -1109,6 +1110,7 @@ def create_app(
                         pastes=pastes,
                         saved_config=saved_cfg or None,
                         attachments=attachments or None,
+                        relay_mode=str(sess.get("relay_mode") or "manual"),
                     )
                 except asyncio.CancelledError:
                     store.update_relay_turn(turn_id, status="cancelled", finished=True)
@@ -1688,6 +1690,7 @@ def create_app(
                 "last_diff_hashes": list(sess.get("last_diff_hashes") or []),
                 "active_gate": _active_gate_for_session(sid),
                 "handoffs": store.list_relay_handoffs(sid),
+                "active_handoff": store.get_active_relay_handoff(sid),
             }
         )

@@ -1892,6 +1895,19 @@ def create_app(
                     },
                 )
                 _schedule_telegram_ping(spin_res, "LOOP_SPIN_DETECTED", spin_reason)
+        # Broadcast completion only after the handoff row exists and the ack persisted.
+        if updated is not None:
+            hub.publish(
+                "relay_handoff_acked",
+                {
+                    "session_id": sid,
+                    "handoff_id": handoff_id,
+                    "status": status,
+                    "error": error,
+                    "spin_detected": spin_detected,
+                    "handoff": updated,
+                },
+            )
         payload: dict[str, Any] = {
             "ok": True,
             "handoff": updated,
diff --git a/brain-viewer/static/index.html b/brain-viewer/static/index.html
index 50d4712..162392a 100644
--- a/brain-viewer/static/index.html
+++ b/brain-viewer/static/index.html
@@ -30,8 +30,8 @@
       integrity="sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+"
       crossorigin="anonymous"
     />
-    <link rel="stylesheet" href="/composer/theme.css?v=20" />
-    <link rel="stylesheet" href="/static/viewer.css?v=20" />
+    <link rel="stylesheet" href="/composer/theme.css?v=21" />
+    <link rel="stylesheet" href="/static/viewer.css?v=21" />
   </head>
   <body>
     <main class="app-root">
@@ -361,6 +361,13 @@
             <span id="relay-project-badge" class="relay-project-badge">Manual · Unbound</span>
             <span id="relay-gate-badge" class="relay-gate-badge" hidden></span>
             <span id="relay-delivery-badge" class="relay-delivery-badge" hidden></span>
+            <span
+              id="relay-working-badge"
+              class="relay-working-badge"
+              role="status"
+              aria-live="polite"
+              hidden
+            ><span class="relay-working-dot" aria-hidden="true"></span><span id="relay-working-text"></span></span>
             <span id="relay-paused-badge" class="relay-paused-badge" hidden>Paused</span>
             <button
               type="button"
@@ -757,14 +764,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=20"></script>
-    <script src="/static/safe-markdown.js?v=20"></script>
-    <script src="/static/segmenter.js?v=20"></script>
+    <script src="/composer/openui-preview.js?v=21"></script>
+    <script src="/static/safe-markdown.js?v=21"></script>
+    <script src="/static/segmenter.js?v=21"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=20"></script>
+    <script src="/static/viewer.js?v=21"></script>
   </body>
 </html>
diff --git a/brain-viewer/static/sw.js b/brain-viewer/static/sw.js
index c521e61..66177f4 100644
--- a/brain-viewer/static/sw.js
+++ b/brain-viewer/static/sw.js
@@ -1,6 +1,7 @@
 /* Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
    Zero-cache notification service worker for Brain ACP Chat.
-   No fetch handler and no offline response cache. */
+   No fetch handler and no offline response cache.
+   Asset version ?v=21. */
 "use strict";

 self.addEventListener("install", function () {
diff --git a/brain-viewer/static/viewer.css b/brain-viewer/static/viewer.css
index 2d91328..4a47e4b 100644
--- a/brain-viewer/static/viewer.css
+++ b/brain-viewer/static/viewer.css
@@ -87,7 +87,20 @@
   opacity: 0.45;
 }

-[hidden] {
+/* Guarantee HTML [hidden] beats author flex/grid layout rules so hidden views and
+   Bootstrap Icon ::before glyphs never leak into Chromium's accessibility tree. */
+[hidden],
+#viewer-view[hidden],
+.chat-workspace[hidden] {
+  display: none !important;
+}
+
+/* Bootstrap Icons paint private-use ::before glyphs that can leak from a hidden
+   workspace into Chromium's accessibility snapshot even when the host is inert. */
+[hidden] .bi::before,
+#viewer-view[hidden] .bi::before,
+.chat-workspace[hidden] .bi::before {
+  content: none !important;
   display: none !important;
 }

@@ -1807,6 +1820,78 @@ a:focus-visible {
   display: none;
 }

+.relay-working-badge {
+  align-items: center;
+  background: var(--gd-surface);
+  border: 1px solid var(--gd-border);
+  border-radius: 999px;
+  color: var(--gd-text);
+  display: inline-flex;
+  font-size: 0.76rem;
+  gap: 0.35rem;
+  max-width: 16rem;
+  overflow: hidden;
+  padding: 0.12rem 0.55rem;
+  text-overflow: ellipsis;
+  white-space: nowrap;
+}
+
+.relay-working-badge[hidden] {
+  display: none !important;
+}
+
+.relay-working-dot {
+  background: var(--gd-accent);
+  border-radius: 50%;
+  display: inline-block;
+  flex-shrink: 0;
+  height: 0.5rem;
+  width: 0.5rem;
+}
+
+.relay-working-badge.is-working {
+  border-color: var(--gd-accent);
+  color: var(--gd-accent);
+}
+
+.relay-working-badge.is-working .relay-working-dot {
+  animation: relay-working-pulse 1.2s ease-in-out infinite;
+}
+
+.relay-working-badge.is-acked {
+  border-color: var(--gd-success);
+  color: var(--gd-success);
+}
+
+.relay-working-badge.is-acked .relay-working-dot {
+  background: var(--gd-success);
+}
+
+.relay-working-badge.is-failed {
+  border-color: var(--gd-danger);
+  color: var(--gd-danger);
+}
+
+.relay-working-badge.is-failed .relay-working-dot {
+  background: var(--gd-danger);
+}
+
+@keyframes relay-working-pulse {
+  0%,
+  100% {
+    opacity: 1;
+  }
+  50% {
+    opacity: 0.35;
+  }
+}
+
+@media (prefers-reduced-motion: reduce) {
+  .relay-working-badge.is-working .relay-working-dot {
+    animation: none;
+  }
+}
+
 .relay-project-badge.is-auto {
   border-color: var(--gd-accent, #5eead4);
   color: var(--gd-accent, #5eead4);
diff --git a/brain-viewer/static/viewer.js b/brain-viewer/static/viewer.js
index 5890ba0..0c0ea1e 100644
--- a/brain-viewer/static/viewer.js
+++ b/brain-viewer/static/viewer.js
@@ -87,6 +87,10 @@
   var relayProjectBadgeEl = document.getElementById("relay-project-badge");
   var relayGateBadgeEl = document.getElementById("relay-gate-badge");
   var relayDeliveryBadgeEl = document.getElementById("relay-delivery-badge");
+  var relayWorkingBadgeEl = document.getElementById("relay-working-badge");
+  var relayWorkingTextEl = document.getElementById("relay-working-text");
+  var relayWorkingTimer = null;
+  var relayWorkingCreatedAt = 0;
   var relayPausedBadgeEl = document.getElementById("relay-paused-badge");
   var btnRelayPauseEl = document.getElementById("btn-relay-pause");
   var relayProjectRootEl = document.getElementById("relay-project-root");
@@ -831,6 +835,101 @@
     relayDeliveryBadgeEl.hidden = !value;
   }

+  /** Parse epoch-millisecond numbers, numeric strings, or ISO-8601 UTC timestamps. */
+  function parseTimestampMs(val) {
+    if (typeof val === "number" && isFinite(val) && val > 0) return val;
+    if (typeof val === "string") {
+      var trimmed = val.trim();
+      if (!trimmed) return 0;
+      var numeric = Number(trimmed);
+      if (isFinite(numeric) && numeric > 0) return numeric;
+      var parsed = Date.parse(trimmed);
+      if (isFinite(parsed) && parsed > 0) return parsed;
+    }
+    return 0;
+  }
+
+  /** Format elapsed lamp time as mm:ss from epoch milliseconds or ISO-8601 UTC strings. */
+  function formatElapsedMmSs(createdAtMs, nowMs) {
+    var now = parseTimestampMs(nowMs);
+    if (!now) now = Date.now();
+    var start = parseTimestampMs(createdAtMs);
+    if (!start) start = now;
+    var elapsed = Math.max(0, Math.floor((now - start) / 1000));
+    var minutes = Math.floor(elapsed / 60);
+    var seconds = elapsed % 60;
+    return (minutes < 10 ? "0" : "") + minutes + ":" + (seconds < 10 ? "0" : "") + seconds;
+  }
+
+  /** Stop the Hands Working elapsed timer without changing the badge text. */
+  function stopRelayWorkingTimer() {
+    if (relayWorkingTimer !== null) {
+      clearInterval(relayWorkingTimer);
+      relayWorkingTimer = null;
+    }
+  }
+
+  /** Hide the Hands Working lamp and clear its timer and text. */
+  function clearRelayWorkingBadge() {
+    stopRelayWorkingTimer();
+    relayWorkingCreatedAt = 0;
+    if (relayWorkingBadgeEl) {
+      relayWorkingBadgeEl.hidden = true;
+      if (relayWorkingBadgeEl.classList) {
+        relayWorkingBadgeEl.classList.remove("is-working", "is-acked", "is-failed");
+      }
+    }
+    if (relayWorkingTextEl) relayWorkingTextEl.textContent = "";
+    if (relayWorkingBadgeEl) relayWorkingBadgeEl.title = "";
+  }
+
+  /**
+   * Render the harness-agnostic Hands Working lamp.
+   * Text uses textContent only so a handoff id or error cannot inject HTML.
+   */
+  function renderRelayWorkingBadge(handoff, state, extraText) {
+    if (!relayWorkingBadgeEl || !relayWorkingTextEl) return;
+    var row = handoff || {};
+    var handoffId = String(row.handoff_id || "");
+    relayWorkingBadgeEl.hidden = false;
+    if (relayWorkingBadgeEl.classList) {
+      relayWorkingBadgeEl.classList.remove("is-working", "is-acked", "is-failed");
+    }
+    if (state === "working") {
+      if (relayWorkingBadgeEl.classList) relayWorkingBadgeEl.classList.add("is-working");
+      relayWorkingCreatedAt = parseTimestampMs(row.created_at) || Date.now();
+      var paint = function () {
+        relayWorkingTextEl.textContent =
+          "Hands working · " + formatElapsedMmSs(relayWorkingCreatedAt, Date.now());
+        relayWorkingBadgeEl.title = relayWorkingTextEl.textContent;
+      };
+      stopRelayWorkingTimer();
+      paint();
+      relayWorkingTimer = setInterval(paint, 1000);
+      return;
+    }
+    stopRelayWorkingTimer();
+    if (state === "acked") {
+      if (relayWorkingBadgeEl.classList) relayWorkingBadgeEl.classList.add("is-acked");
+      relayWorkingTextEl.textContent = "Hands replied · " + handoffId;
+      relayWorkingBadgeEl.title = relayWorkingTextEl.textContent;
+      return;
+    }
+    if (relayWorkingBadgeEl.classList) relayWorkingBadgeEl.classList.add("is-failed");
+    var reason = String(extraText || row.error || "delivery failed");
+    relayWorkingTextEl.textContent = "Hands failed · " + reason;
+    relayWorkingBadgeEl.title = relayWorkingTextEl.textContent;
+  }
+
+  /** Hydrate the lamp from a session or relay payload, or clear it when idle. */
+  function hydrateRelayWorkingBadge(activeHandoff) {
+    if (activeHandoff && activeHandoff.handoff_id) {
+      renderRelayWorkingBadge(activeHandoff, "working");
+      return;
+    }
+    clearRelayWorkingBadge();
+  }
+
   /** Show an inline relay error without destroying XML copy actions. */
   function setRelayError(message) {
     if (!relayErrorEl) return;
@@ -1582,6 +1681,8 @@
     closeRelayPopover();
     activeRelaySession = null;
     activeRelayGate = null;
+    clearRelayWorkingBadge();
+    setRelayDeliveryBadge("", "");
     renderRelayStrip(null, null, false);
     clearNotifyTitle();
     renderReviewCommentsTray();
@@ -3097,6 +3198,7 @@
     );
     renderSessionMeta(data.session.meta);
     setRelayDeliveryBadge("", "");
+    hydrateRelayWorkingBadge(data.active_handoff || null);
     renderRelayStrip(data.session, data.active_gate || null, Boolean(data.in_flight));
     feedEl.replaceChildren();
     clearStreamTimer();
@@ -3493,6 +3595,17 @@
     es.addEventListener("relay_handoff", function (evt) {
       var data = safeJsonParse(evt.data);
       if (!data || data.session_id !== activeSessionId) return;
+      var handoffRow = data.handoff || {};
+      var handoffStatus = String(handoffRow.status || (data.tmux_delivered ? "delivered" : "exported"));
+      // Delivery starts the elapsed lamp. An inbox fallback settles it without a spinner.
+      if (handoffStatus === "inbox_fallback") {
+        renderRelayWorkingBadge(handoffRow, "failed", data.tmux_warning || handoffRow.error || "");
+      } else if (handoffStatus === "delivered" || handoffStatus === "exported") {
+        if (!handoffRow.created_at) {
+          handoffRow = Object.assign({}, handoffRow, { created_at: Date.now() });
+        }
+        renderRelayWorkingBadge(handoffRow, "working");
+      }
       var handoffId = data.handoff && data.handoff.handoff_id ? String(data.handoff.handoff_id) : "";
       var target = data.tmux_target ? String(data.tmux_target) : "";
       if (data.tmux_delivered) {
@@ -3515,6 +3628,16 @@
         announceA11y(String(data.tmux_warning));
       }
     });
+    es.addEventListener("relay_handoff_acked", function (evt) {
+      var data = safeJsonParse(evt.data);
+      if (!data || data.session_id !== activeSessionId) return;
+      var handoffObj = data.handoff || { handoff_id: data.handoff_id, error: data.error || "" };
+      renderRelayWorkingBadge(
+        handoffObj,
+        data.status === "acked" ? "acked" : "failed",
+        data.error || ""
+      );
+    });
     es.addEventListener("turn_error", function (evt) {
       var data = safeJsonParse(evt.data);
       if (!data || data.session_id !== activeSessionId) return;
@@ -3568,6 +3691,7 @@
     hidePhrasesMenu();
     closeNotifyPopover();
     activeRelayGate = null;
+    clearRelayWorkingBadge();
     setRelayDeliveryBadge("", "");
     closeRelayPopover();
     clearStreamTimer();
@@ -3734,6 +3858,14 @@
     ) {
       return;
     }
+    // A new prompt dismisses a settled Hands reply before the next turn starts.
+    if (
+      relayWorkingBadgeEl &&
+      relayWorkingBadgeEl.classList &&
+      relayWorkingBadgeEl.classList.contains("is-acked")
+    ) {
+      clearRelayWorkingBadge();
+    }
     hidePhrasesMenu();
     var originalDraft = chatInputEl.value;
     var originalPastes = pendingPastes.slice();
diff --git a/brain-viewer/store.py b/brain-viewer/store.py
index eb50801..9de74a5 100644
--- a/brain-viewer/store.py
+++ b/brain-viewer/store.py
@@ -1197,6 +1197,29 @@ class ViewerStore:
             ).fetchall()
         return [dict(r) for r in rows]

+    def get_active_relay_handoff(self, session_id: str) -> dict[str, Any] | None:
+        """Return the newest unacknowledged delivered or exported relay handoff.
+
+        ``GET /api/sessions/{id}`` and ``GET /api/sessions/{id}/relay`` use this
+        row to hydrate the harness-agnostic Hands Working lamp after a reload or
+        session switch. The query needs no schema migration and no harness poll.
+        """
+        # Latest open handoff whose delivery started and has not yet been acked.
+        with self._lock:
+            row = self._conn.execute(
+                """
+                SELECT * FROM relay_handoffs
+                WHERE session_id = ?
+                  AND status IN ('delivered', 'exported')
+                  AND acked_at IS NULL
+                ORDER BY created_at DESC, rowid DESC
+                LIMIT 1
+                """,
+                (session_id,),
+            ).fetchone()
+        # Reuse the same dict(row) conversion as list_relay_handoffs.
+        return dict(row) if row else None
+
     def get_relay_handoff(self, handoff_id: str) -> dict[str, Any] | None:
         """Return one relay handoff."""
         with self._lock:
diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 63cf8c7..960a48c 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -123,6 +123,15 @@

 <!-- provenance: tasks/in-progress/514-fix-closure-xml-classification-and-relay-observability.md -->

+## [2026-12-27] ADR-017: Pin Hands Working lamp, relay directive, ack SSE, and hidden login CSS
+
+- **Context:** Session reads did not expose an active relay handoff, ack did not publish a completion event, assisted and auto prompts lacked a runtime relay directive, and the login CSS guard was not pinned offline. QA later found a `/relay` hydration race, ISO timestamp reset, fail-open ack `session_id`, and a display-only guard that left Bootstrap `::before` glyphs in the login snapshot.
+- **Decision:** Add `test_active_handoff_hydrated_on_session_and_cleared_on_ack`, `test_ack_relay_publishes_relay_handoff_acked_sse_event`, `test_acp_bridge_relay_auto_directive_gating`, `test_active_handoff_isolated_across_concurrent_sessions`, `test_hands_working_lamp_lifecycle_and_show_login_cleanup`, and `test_static_assets_v21_and_hidden_login_a11y_css_guard`. The lamp test now rejects a `selectSession()` `/relay` fetch, accepts ISO-8601 elapsed time, ignores foreign or missing ack `session_id`, and settles `inbox_fallback`. The CSS test pins `[hidden] .bi::before` suppression. The hydration test asserts `created_at` is a positive integer.
+- **Consequences:** A regression that drops lamp hydration, ack SSE, relay-directive gating, session isolation, login cleanup, timestamp parsing, ack session isolation, or the `?v=21` hidden icon guard fails offline.
+- **Rollback:** Remove the six regression tests and restore the previous asset-version assertions.
+
+<!-- provenance: tasks/in-progress/516-hands-working-lamp-relay-prose-and-login-a11y.md -->
+
 ## [2026-12-27] ADR-016: Pin relay chaining, viewer feedback, login a11y, and friction venv parity

 - **Context:** Inbox-pointer Relay Mode chaining was undocumented, the chat UI ignored relay gate reasons and delivery targets, and the friction suite failed under the brain-bridge venv because `pathspec` lived only in the context-server venv.
diff --git a/tests/README.md b/tests/README.md
index 600c94d..7138127 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -16,8 +16,8 @@ Offline-only verification suite for the HQ platform: Brain Bridge turns, capabil
 - `test_executor_recovery_gate.py` — Pins mandatory recovery for omitted, truncated, and Brain-pointered output.
 - `test_brain_orchestration_skill.py` — Pins Brain participants, seats, stages, gates, and portable authority wording.
 - `test_brain_relay_v2.py` — Clean-room relay client: loopback guards, export provenance, `RELAY_PAUSED` split, and `Handoff-ID:` ack spin guard.
-- `test_brain_viewer.py` — Includes fail-closed closure classification for negated tool mentions, `fail closed` scans, adversarial clause-break bypasses, and a Node matrix for relay gate reason, delivery badge, auto-loop styling, and login workspace a11y.
-- `test_brain_viewer_relay_delivery.py` — Safe tmux pointer delivery, pause/spin guards, Telegram gates, AST launch-dependency parity, prompt SSE shutdown, `cogntive:agent` pane acceptance, approved auto-delivery of implementation XML that only negates the closure tool, and warning-log plus SSE `reason` coverage for provenance blocks and delivery errors.
+- `test_brain_viewer.py` — Includes fail-closed closure classification for negated tool mentions, `fail closed` scans, adversarial clause-break bypasses, a Node matrix for relay gate reason, delivery badge, auto-loop styling, and login workspace a11y, plus the Hands Working lamp lifecycle, ISO elapsed parsing, ack session isolation, and the `?v=21` hidden-login `::before` CSS guard.
+- `test_brain_viewer_relay_delivery.py` — Safe tmux pointer delivery, pause/spin guards, Telegram gates, AST launch-dependency parity, prompt SSE shutdown, `cogntive:agent` pane acceptance, approved auto-delivery of implementation XML that only negates the closure tool, warning-log plus SSE `reason` coverage for provenance blocks and delivery errors, `active_handoff` hydration, `relay_handoff_acked` SSE, relay-directive gating, and cross-session handoff isolation.
 - `test_stage_prompts.py` — Stage routing, runtime freshness fallback, assembler freshness gate, and release ordering.
 - `test_session_lifecycle.py` / `test_loop_guard.py` — Session ledger lifecycle and spin-guard hashing.
 - `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 41d420b..9a7018e 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -983,10 +983,10 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert 'integrity="sha384-' in index_html
     assert 'crossorigin="anonymous"' in index_html
     assert "vendor/bootstrap.min.css" not in index_html
-    assert "?v=20" in index_html
-    assert "/composer/theme.css?v=20" in index_html
-    assert "/static/viewer.css?v=20" in index_html
-    assert "/static/viewer.js?v=20" in index_html
+    assert "?v=21" in index_html
+    assert "/composer/theme.css?v=21" in index_html
+    assert "/static/viewer.css?v=21" in index_html
+    assert "/static/viewer.js?v=21" in index_html
     assert 'id="btn-notify-settings"' in index_html
     assert 'id="notify-popover"' in index_html
     notify_btn = index_html.split('id="btn-notify-settings"', 1)[1].split("</button>", 1)[0]
@@ -5294,7 +5294,7 @@ def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
     node = shutil.which("node")
     assert node, "node required"
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
-    assert "?v=20" in index_html
+    assert "?v=21" in index_html
     assert 'id="btn-paste-clipboard"' in index_html
     assert 'id="btn-quick-phrases"' in index_html
     assert 'id="phrases-menu"' in index_html
@@ -8483,3 +8483,367 @@ def test_node_viewer_js_relay_reason_delivery_badge_auto_and_login_a11y() -> Non
     assert res.returncode == 0, res.stderr + res.stdout
     assert "BRAIN_RELAY_FEEDBACK_OK" in res.stdout, res.stderr + res.stdout

+
+def test_hands_working_lamp_lifecycle_and_show_login_cleanup() -> None:
+    """Hands Working lamp starts, hydrates, ignores foreign sessions, and clears on login."""
+    node = shutil.which("node")
+    assert node, "node required"
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+
+    function makeEl(tag, id) {
+      const listeners = {};
+      const classes = new Set();
+      const attrs = {};
+      const el = {
+        tagName: String(tag || "div").toUpperCase(),
+        id: id || "",
+        hidden: false,
+        disabled: false,
+        checked: false,
+        inert: false,
+        value: "",
+        title: "",
+        textContent: "",
+        innerHTMLWrites: 0,
+        children: [],
+        dataset: {},
+        style: {},
+        className: "",
+        listeners,
+        classList: {
+          add: function () { for (var i = 0; i < arguments.length; i++) classes.add(arguments[i]); },
+          remove: function () { for (var i = 0; i < arguments.length; i++) classes.delete(arguments[i]); },
+          toggle: (c, f) => (f === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (f ? classes.add(c) : classes.delete(c))),
+          contains: c => classes.has(c),
+        },
+        setAttribute(k, v) { attrs[k] = String(v); },
+        getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
+        removeAttribute(k) { delete attrs[k]; },
+        addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
+        removeEventListener() {},
+        appendChild(child) { el.children.push(child); child.parentNode = el; return child; },
+        replaceChildren(...nodes) { el.children = nodes; },
+        querySelector() { return null; },
+        querySelectorAll() { return []; },
+        closest() { return null; },
+        focus() {},
+        click() { (listeners.click || []).forEach(fn => fn({ stopPropagation() {}, preventDefault() {} })); },
+        scrollHeight: 48,
+      };
+      Object.defineProperty(el, "innerHTML", {
+        get() { return ""; },
+        set() { el.innerHTMLWrites += 1; },
+      });
+      return el;
+    }
+
+    const elements = {};
+    [
+      "login-view","viewer-view","login-form","login-username","login-password","login-error",
+      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
+      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
+      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
+      "btn-focus-mode","btn-fullscreen-toggle","focus-restore-bar","btn-exit-focus","btn-focus-fullscreen",
+      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
+      "waiting-state","load-older-bar","btn-load-older","load-older-status","feed","jump-latest",
+      "composer-form","paste-chips","media-file-input","slash-menu","phrases-menu","chat-input",
+      "composer-size","btn-attach-media","btn-record-voice","btn-slash-cmds","btn-paste-clipboard",
+      "btn-quick-phrases","btn-send","btn-cancel","selection-comment-popover",
+      "btn-notify-settings","notify-popover","notify-permission-status","btn-notify-permission",
+      "toggle-notify-enabled","toggle-notify-unfocused","toggle-notify-sound","toggle-notify-preview",
+      "btn-notify-test","btn-relay-settings","relay-popover","relay-status-bar","relay-project-badge",
+      "relay-gate-badge","relay-delivery-badge","relay-working-badge","relay-working-text","relay-paused-badge","btn-relay-pause",
+      "relay-project-root","relay-mode-select","relay-driver-select","relay-tmux-session",
+      "relay-tmux-window","relay-hands-cli","relay-auto-spawn","relay-telegram-ping","relay-error",
+      "btn-relay-save","btn-relay-unbind","btn-relay-create-token","relay-token-output","bv-a11y-status",
+      "btn-install-app","btn-font-dec","btn-font-reset","btn-font-inc","btn-selection-comment",
+      "selection-comment-editor","selection-comment-location","selection-comment-quote",
+      "selection-comment-input","selection-comment-error","btn-selection-comment-save",
+      "btn-selection-comment-cancel","review-comments-tray","review-comments-count",
+      "btn-clear-review-comments","review-comments-list","voice-tray","voice-rec-dot","voice-status",
+      "voice-timer","voice-preview-audio","voice-meta","voice-clips-list","btn-voice-add",
+      "btn-voice-download","voice-count-badge","btn-voice-stop","btn-voice-cancel","btn-voice-delete",
+      "btn-voice-send"
+    ].forEach(id => { elements[id] = makeEl("div", id); });
+    elements["relay-delivery-badge"].hidden = true;
+    elements["relay-working-badge"].hidden = true;
+    elements["relay-gate-badge"].hidden = true;
+    elements["relay-error"].hidden = true;
+    elements["viewer-view"].hidden = true;
+
+    const intervals = [];
+    const esInstances = [];
+    const fetchUrls = [];
+    const session = {
+      session_id: "s1", harness: "agy", title: "One", updated_at: "2026-12-26T00:00:02Z",
+      config_options: [], meta: {}, pinned: false, archived: false,
+      project_root: "/tmp/proj", project_slug: "proj", relay_mode: "auto",
+      relay_paused: false, auto_hotfix_rounds: 0, hands_target: { driver: "inbox" }
+    };
+    const other = {
+      session_id: "s2", harness: "agy", title: "Two", updated_at: "2026-12-26T00:00:01Z",
+      config_options: [], meta: {}, pinned: false, archived: false,
+      project_root: "", project_slug: "", relay_mode: "manual", hands_target: {}
+    };
+    const activeHandoff = { handoff_id: "hoff_live01", status: "delivered", created_at: Date.now() - 65000, session_id: "s1" };
+    const sandbox = {
+      console, URL, URLSearchParams, Map, Set, Date, Promise, JSON, encodeURIComponent, TextEncoder,
+      AbortController: class { constructor() { this.signal = {}; } abort() {} },
+      setTimeout, clearTimeout,
+      setInterval: (fn) => { const id = intervals.length + 1; intervals.push({ id, fn, cleared: false }); return id; },
+      clearInterval: (id) => { intervals.forEach(item => { if (item.id === id) item.cleared = true; }); },
+      requestAnimationFrame: fn => { fn(); return 1; },
+      cancelAnimationFrame() {},
+      localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
+      addEventListener() {},
+      navigator: { clipboard: { writeText: () => Promise.resolve() }, serviceWorker: { register: () => Promise.resolve({}) } },
+      Notification: function () {},
+      BrainViewerSegmenter: { segmentBrainOutput: (c) => [{ type: "markdown", raw: String(c || "") }] },
+      BrainViewerMarkdown: {
+        renderSafeMarkdown: (c) => String(c || ""),
+        sanitizeHtmlAllowlist: (h) => String(h || ""),
+        detectTextDirection: () => "ltr",
+      },
+      document: {
+        title: "Brain ACP Chat",
+        hidden: true,
+        visibilityState: "hidden",
+        hasFocus() { return false; },
+        documentElement: { style: { setProperty() {} }, classList: { add() {}, remove() {}, contains() { return false; } }, setAttribute() {} },
+        body: { appendChild() {}, classList: { add() {}, remove() {}, contains() { return false; } } },
+        getElementById: id => elements[id] || null,
+        querySelector: () => null,
+        querySelectorAll: () => [],
+        createElement: (tag) => makeEl(tag),
+        createTextNode: (t) => ({ textContent: String(t), appendData() {} }),
+        addEventListener() {},
+      },
+      window: null,
+      fetch: (url) => {
+        const path = String(url);
+        fetchUrls.push(path);
+        const json = (body) => Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify(body)) });
+        if (path === "/api/session") return json({ authenticated: true, username: "admin" });
+        if (path === "/api/harnesses") return json({ harnesses: [{ id: "agy", label: "Agy", available: true }] });
+        if (path === "/api/sessions") return json({ sessions: [session, other] });
+        if (path === "/api/logout") return json({});
+        if (path.indexOf("/api/sessions/s1/relay") === 0) return json({ session_id: "s1", active_handoff: activeHandoff });
+        if (path.indexOf("/api/sessions/s1") === 0) {
+          return json({ session: session, messages: [], commands: [], has_more: false, oldest_seq: null, total_messages: 0, in_flight: false, active_gate: null, active_handoff: activeHandoff });
+        }
+        if (path.indexOf("/api/sessions/s2") === 0) {
+          return json({ session: other, messages: [], commands: [], has_more: false, oldest_seq: null, total_messages: 0, in_flight: false, active_gate: null, active_handoff: null });
+        }
+        if (path.indexOf("/prompt") >= 0) return Promise.resolve({ ok: true, status: 202, text: () => Promise.resolve(JSON.stringify({ turn_id: "t1" })) });
+        return json({});
+      },
+      EventSource: function EventSource() {
+        this.listeners = {};
+        esInstances.push(this);
+        this.addEventListener = function (name, fn) { (this.listeners[name] = this.listeners[name] || []).push(fn); };
+        this.close = function () {};
+      },
+      matchMedia: () => ({ matches: false, addEventListener() {} }),
+    };
+    sandbox.Notification.permission = "denied";
+    sandbox.window = sandbox;
+    sandbox.globalThis = sandbox;
+    sandbox.window.localStorage = sandbox.localStorage;
+    sandbox.window.addEventListener = sandbox.addEventListener;
+    sandbox.window.matchMedia = sandbox.matchMedia;
+    sandbox.window.Notification = sandbox.Notification;
+    sandbox.window.BrainViewerSegmenter = sandbox.BrainViewerSegmenter;
+    sandbox.window.BrainViewerMarkdown = sandbox.BrainViewerMarkdown;
+    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);
+
+    const flush = async () => { for (let i = 0; i < 24; i++) await new Promise(r => setImmediate(r)); };
+    function emitSse(name, data) {
+      const es = esInstances[esInstances.length - 1];
+      assert(es, "sse missing");
+      (es.listeners[name] || []).forEach(fn => fn({ data: JSON.stringify(data) }));
+    }
+    function findByClass(root, cls) {
+      const hits = [];
+      const walk = (node) => {
+        if (!node) return;
+        const names = String(node.className || "").split(/\s+/);
+        if (names.indexOf(cls) >= 0) hits.push(node);
+        (node.children || []).forEach(walk);
+      };
+      walk(root);
+      return hits;
+    }
+
+    (async () => {
+      await flush();
+      const badge = elements["relay-working-badge"];
+      const text = elements["relay-working-text"];
+      assert.strictEqual(badge.hidden, false);
+      assert.strictEqual(badge.classList.contains("is-working"), true);
+      assert.ok(/\d{2}:\d{2}/.test(String(text.textContent || "")));
+      assert.strictEqual(text.innerHTMLWrites, 0);
+      // M1: session selection hydrates from GET /api/sessions/{id} and must not race a second /relay read.
+      assert.strictEqual(fetchUrls.some(path => path.indexOf("/relay") >= 0), false);
+      assert.match(String(text.textContent || ""), /01:0[4-7]/);
+      assert.strictEqual(String(badge.title || ""), String(text.textContent || ""));
+
+      const beforeForeign = String(text.textContent || "");
+      emitSse("relay_handoff", {
+        session_id: "s2",
+        handoff: { handoff_id: "hoff_foreign", status: "delivered", created_at: Date.now() },
+        tmux_delivered: true,
+      });
+      await flush();
+      assert.strictEqual(String(text.textContent || ""), beforeForeign);
+
+      // M3: foreign or missing ack session_id must not settle the active lamp.
+      emitSse("relay_handoff_acked", {
+        session_id: "s2",
+        handoff_id: "hoff_live01",
+        status: "acked",
+        error: "",
+        handoff: activeHandoff,
+      });
+      emitSse("relay_handoff_acked", {
+        handoff_id: "hoff_live01",
+        status: "acked",
+      });
+      await flush();
+      assert.strictEqual(badge.classList.contains("is-working"), true);
+      assert.strictEqual(String(text.textContent || ""), beforeForeign);
+
+      emitSse("relay_handoff_acked", {
+        session_id: "s1",
+        handoff_id: "hoff_live01",
+        status: "acked",
+        error: "",
+        spin_detected: false,
+        handoff: activeHandoff,
+      });
+      await flush();
+      assert.strictEqual(badge.classList.contains("is-acked"), true);
+      assert.strictEqual(String(text.textContent || ""), "Hands replied · hoff_live01");
+      assert.ok(intervals.some(item => item.cleared));
+
+      elements["chat-input"].value = "next prompt";
+      (elements["composer-form"].listeners.submit || []).forEach(fn => fn({ preventDefault() {} }));
+      await flush();
+      assert.strictEqual(badge.hidden, true);
+
+      emitSse("relay_handoff", {
+        session_id: "s1",
+        handoff: { handoff_id: "hoff_live02", status: "exported", created_at: Date.now() },
+        tmux_delivered: false,
+      });
+      await flush();
+      assert.strictEqual(badge.hidden, false);
+      assert.strictEqual(badge.classList.contains("is-working"), true);
+
+      emitSse("relay_handoff_acked", {
+        session_id: "s1",
+        handoff_id: "hoff_live02",
+        status: "failed",
+        error: "pane refused",
+        spin_detected: false,
+        handoff: { handoff_id: "hoff_live02", status: "failed" },
+      });
+      await flush();
+      assert.strictEqual(badge.classList.contains("is-failed"), true);
+      assert.strictEqual(String(text.textContent || ""), "Hands failed · pane refused");
+
+      // M2: ISO-8601 created_at must keep a real elapsed clock, and invalid stamps stay 00:00.
+      emitSse("relay_handoff", {
+        session_id: "s1",
+        handoff: {
+          handoff_id: "hoff_iso",
+          status: "delivered",
+          created_at: new Date(Date.now() - 65000).toISOString(),
+        },
+        tmux_delivered: true,
+      });
+      await flush();
+      assert.match(String(text.textContent || ""), /01:0[4-7]/);
+      assert.strictEqual(String(text.textContent || "").indexOf("NaN"), -1);
+
+      emitSse("relay_handoff", {
+        session_id: "s1",
+        handoff: { handoff_id: "hoff_bad", status: "delivered", created_at: "not-a-time" },
+        tmux_delivered: true,
+      });
+      await flush();
+      assert.strictEqual(String(text.textContent || ""), "Hands working · 00:00");
+      assert.strictEqual(String(text.textContent || "").indexOf("NaN"), -1);
+
+      emitSse("relay_handoff", {
+        session_id: "s1",
+        handoff: { handoff_id: "hoff_fallback", status: "inbox_fallback", error: "" },
+        tmux_warning: "unsafe pane",
+        tmux_delivered: false,
+      });
+      await flush();
+      assert.strictEqual(badge.classList.contains("is-failed"), true);
+      assert.ok(String(text.textContent || "").indexOf("unsafe pane") >= 0);
+      assert.ok(intervals.some(item => item.cleared));
+
+      const tabs = findByClass(elements["session-tabs"], "session-tab-btn");
+      assert.ok(tabs.length >= 1, "session tabs must render");
+      // Force a delivery badge, then switch sessions and confirm both badges clear.
+      elements["relay-delivery-badge"].hidden = false;
+      elements["relay-delivery-badge"].textContent = "Delivered · hoff_live02";
+      const otherBtn = tabs.find(btn => String(btn.textContent || "").indexOf("Two") >= 0) || tabs[tabs.length - 1];
+      otherBtn.click();
+      await flush();
+      assert.strictEqual(badge.hidden, true);
+      assert.strictEqual(elements["relay-delivery-badge"].hidden, true);
+
+      emitSse("relay_handoff", {
+        session_id: "s1",
+        handoff: { handoff_id: "hoff_back", status: "delivered", created_at: Date.now() },
+        tmux_delivered: true,
+        tmux_target: "cog:hands",
+      });
+      await flush();
+      elements["btn-logout"].click();
+      await flush();
+      assert.strictEqual(badge.hidden, true);
+      assert.strictEqual(elements["relay-delivery-badge"].hidden, true);
+      console.log("HANDS_WORKING_LAMP_OK");
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    assert res.returncode == 0, res.stderr + res.stdout
+    assert "HANDS_WORKING_LAMP_OK" in res.stdout, res.stderr + res.stdout
+
+
+def test_static_assets_v21_and_hidden_login_a11y_css_guard() -> None:
+    """Static assets use ?v=21 and the hidden login workspace stays out of the layout."""
+    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
+    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
+    sw_js = (STATIC / "sw.js").read_text(encoding="utf-8")
+    assert "?v=21" in index_html
+    assert "?v=20" not in index_html
+    assert "?v=21" in sw_js
+    assert "?v=20" not in sw_js
+    badge = index_html.split('id="relay-working-badge"', 1)[1].split(">", 1)[0]
+    assert 'role="status"' in badge
+    assert 'aria-live="polite"' in badge
+    assert "[hidden]" in viewer_css
+    assert "#viewer-view[hidden]" in viewer_css
+    assert ".chat-workspace[hidden]" in viewer_css
+    guard = viewer_css.split("#viewer-view[hidden]", 1)[1].split("}", 1)[0]
+    assert "display: none !important" in guard
+    # M4: generated Bootstrap icon content inside a hidden workspace must be suppressed.
+    assert "[hidden] .bi::before" in viewer_css
+    assert "#viewer-view[hidden] .bi::before" in viewer_css
+    assert ".chat-workspace[hidden] .bi::before" in viewer_css
+    icon_guard = viewer_css.split("[hidden] .bi::before", 1)[1].split("}", 1)[0]
+    assert "content: none !important" in icon_guard
+    assert "display: none !important" in icon_guard
+    assert "prefers-reduced-motion: reduce" in viewer_css
+    reduced = viewer_css.rsplit("prefers-reduced-motion: reduce", 1)[1]
+    assert ".relay-working-dot" in reduced
+    assert "animation: none" in reduced or "animation:none" in reduced
+
diff --git a/tests/test_brain_viewer_relay_delivery.py b/tests/test_brain_viewer_relay_delivery.py
index 0db71d8..e41b95d 100644
--- a/tests/test_brain_viewer_relay_delivery.py
+++ b/tests/test_brain_viewer_relay_delivery.py
@@ -1118,7 +1118,7 @@ def test_node_viewer_js_v19_pause_driver_window_and_sse() -> None:
     assert node, "node required"
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
     viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
-    assert "?v=20" in index_html
+    assert "?v=21" in index_html
     assert 'id="btn-relay-pause"' in index_html
     assert 'id="relay-paused-badge"' in index_html
     assert 'id="relay-driver-select"' in index_html
@@ -1714,3 +1714,221 @@ def test_autodelivery_provenance_block_and_delivery_error_log_warnings_and_emit_
         assert fail_gates
         assert fail_gates[-1].get("gate_label") == "Relay delivery failed: tmux pane missing"
         assert fail_gates[-1].get("reason") == "tmux pane missing"
+
+
+def _lamp_client(tmp_path: Path):
+    """Return an authenticated viewer app, client context is opened by the caller."""
+    import test_brain_viewer as viewer_tests
+
+    app, _users, _conns, _procs, _mods = viewer_tests._make_test_app(tmp_path)
+    return app
+
+
+def _insert_handoff(store, sid: str, handoff_id: str, *, status: str = "delivered") -> dict:
+    """Persist one unacked relay handoff for lamp hydration tests."""
+    return store.create_relay_handoff(
+        session_id=sid,
+        message_id=f"msg-{handoff_id}",
+        project_root="/tmp/lamp-proj",
+        kind="HANDS_IMPLEMENTATION",
+        status=status,
+        handoff_id=handoff_id,
+    )
+
+
+def test_active_handoff_hydrated_on_session_and_cleared_on_ack(tmp_path: Path) -> None:
+    """Newest unacked handoff hydrates both session reads and clears after ack."""
+    import test_brain_viewer as viewer_tests
+
+    app = _lamp_client(tmp_path)
+    header = {"X-Requested-With": "brain-viewer"}
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        created = client.post("/api/sessions", json={"harness": "agy", "title": "Lamp"})
+        sid = created.json()["session"]["session_id"]
+        store = app.state.store
+        older = _insert_handoff(store, sid, "hoff_old001", status="exported")
+        newer = _insert_handoff(store, sid, "hoff_new002", status="delivered")
+        assert older["acked_at"] is None
+        assert isinstance(newer["created_at"], int)
+        assert newer["created_at"] > 0
+        session_body = client.get(f"/api/sessions/{sid}").json()
+        relay_body = client.get(f"/api/sessions/{sid}/relay").json()
+        assert session_body["active_handoff"]["handoff_id"] == newer["handoff_id"]
+        assert relay_body["active_handoff"]["handoff_id"] == newer["handoff_id"]
+        acked = client.post(
+            f"/api/sessions/{sid}/relay/ack",
+            json={"handoff_id": newer["handoff_id"], "status": "acked"},
+            headers=header,
+        )
+        assert acked.status_code == 200, acked.text
+        # Acking the newest row leaves the older unacked handoff active.
+        assert client.get(f"/api/sessions/{sid}").json()["active_handoff"]["handoff_id"] == older["handoff_id"]
+        older_ack = client.post(
+            f"/api/sessions/{sid}/relay/ack",
+            json={"handoff_id": older["handoff_id"], "status": "acked"},
+            headers=header,
+        )
+        assert older_ack.status_code == 200, older_ack.text
+        assert client.get(f"/api/sessions/{sid}").json()["active_handoff"] is None
+        assert client.get(f"/api/sessions/{sid}/relay").json()["active_handoff"] is None
+
+
+def test_ack_relay_publishes_relay_handoff_acked_sse_event(tmp_path: Path) -> None:
+    """Ack and failure publish relay_handoff_acked; an unknown id publishes nothing."""
+    import test_brain_viewer as viewer_tests
+
+    app = _lamp_client(tmp_path)
+    events: list[tuple[str, dict]] = []
+    live_hub = app.state.hub
+    orig_publish = live_hub.publish
+
+    def capture(event_name, payload):
+        events.append((event_name, payload))
+        return orig_publish(event_name, payload)
+
+    live_hub.publish = capture  # type: ignore[method-assign]
+    header = {"X-Requested-With": "brain-viewer"}
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        created = client.post("/api/sessions", json={"harness": "agy", "title": "Ack"})
+        sid = created.json()["session"]["session_id"]
+        store = app.state.store
+        delivered = _insert_handoff(store, sid, "hoff_ack001", status="delivered")
+        failed = _insert_handoff(store, sid, "hoff_fail002", status="exported")
+        ack = client.post(
+            f"/api/sessions/{sid}/relay/ack",
+            json={"handoff_id": delivered["handoff_id"], "status": "acked"},
+            headers=header,
+        )
+        assert ack.status_code == 200, ack.text
+        acked_events = [payload for name, payload in events if name == "relay_handoff_acked"]
+        assert len(acked_events) == 1
+        payload = acked_events[0]
+        assert payload["session_id"] == sid
+        assert payload["handoff_id"] == delivered["handoff_id"]
+        assert payload["status"] == "acked"
+        assert payload["error"] == ""
+        assert payload["spin_detected"] is False
+        assert payload["handoff"]["handoff_id"] == delivered["handoff_id"]
+        fail = client.post(
+            f"/api/sessions/{sid}/relay/ack",
+            json={"handoff_id": failed["handoff_id"], "status": "failed", "error": "pane refused"},
+            headers=header,
+        )
+        assert fail.status_code == 200, fail.text
+        failed_events = [payload for name, payload in events if name == "relay_handoff_acked"]
+        assert len(failed_events) == 2
+        assert failed_events[-1]["status"] == "failed"
+        assert failed_events[-1]["error"] == "pane refused"
+        assert failed_events[-1]["handoff_id"] == failed["handoff_id"]
+        before = len([name for name, _payload in events if name == "relay_handoff_acked"])
+        missing = client.post(
+            f"/api/sessions/{sid}/relay/ack",
+            json={"handoff_id": "hoff_missing", "status": "acked"},
+            headers=header,
+        )
+        assert missing.status_code == 404
+        after = len([name for name, _payload in events if name == "relay_handoff_acked"])
+        assert after == before
+
+
+def test_acp_bridge_relay_auto_directive_gating(tmp_path: Path) -> None:
+    """Relay directive is prepended only for assisted/auto non-slash prompts."""
+    import contextlib
+    from types import SimpleNamespace
+
+    from acp_bridge import (
+        ACP_CHAT_OPENUI_PREFERENCE,
+        ACP_CHAT_RELAY_AUTO_DIRECTIVE,
+        AcpBridgeManager,
+        apply_relay_mode_directive,
+    )
+
+    assert apply_relay_mode_directive("Plan X", "manual") == "Plan X"
+    assert apply_relay_mode_directive("Plan X", None) == "Plan X"
+    assert apply_relay_mode_directive("/usage", "auto") == "/usage"
+    once = apply_relay_mode_directive("Plan X", "auto")
+    assert once.startswith(ACP_CHAT_RELAY_AUTO_DIRECTIVE)
+    assert apply_relay_mode_directive(once, "assisted") == once
+
+    recorded: list[list[str]] = []
+
+    class _FakeConn:
+        def __init__(self) -> None:
+            self.session_id = "acp-relay"
+
+        async def initialize(self, **_kw):
+            return SimpleNamespace(agent_capabilities=None, agent_info=None)
+
+        async def new_session(self, **_kw):
+            return SimpleNamespace(session_id=self.session_id, config_options=[])
+
+        async def prompt(self, *, prompt, session_id):
+            recorded.append([getattr(block, "text", "") for block in prompt if hasattr(block, "text")])
+            return SimpleNamespace(stop_reason="end_turn", usage=None)
+
+        async def cancel(self, **_kw):
+            return None
+
+        async def close(self):
+            return None
+
+    async def _fake_connect(_spec, _client, _cwd):
+        return _FakeConn(), None, contextlib.AsyncExitStack()
+
+    async def _run() -> None:
+        mgr = AcpBridgeManager(tmp_path, publish_fn=lambda *_a, **_k: None, connector=_fake_connect)
+        acp_sid, _cfg = await mgr.open_session("local-relay", "agy")
+        await mgr.send_prompt("local-relay", "agy", acp_sid, "Plan X", relay_mode="auto")
+        await mgr.send_prompt("local-relay", "agy", acp_sid, "Plan Y", relay_mode="assisted")
+        await mgr.send_prompt("local-relay", "agy", acp_sid, "Plan Z", relay_mode="manual")
+        await mgr.send_prompt("local-relay", "agy", acp_sid, "/usage", relay_mode="auto")
+        await mgr.send_prompt(
+            "local-relay",
+            "agy",
+            acp_sid,
+            ACP_CHAT_RELAY_AUTO_DIRECTIVE + "\nPlan again",
+            relay_mode="auto",
+        )
+        await mgr.shutdown()
+
+    asyncio.run(_run())
+    assert ACP_CHAT_RELAY_AUTO_DIRECTIVE in recorded[0][-1] or ACP_CHAT_RELAY_AUTO_DIRECTIVE in "".join(recorded[0])
+    assert ACP_CHAT_OPENUI_PREFERENCE in recorded[0][0]
+    assert any(ACP_CHAT_RELAY_AUTO_DIRECTIVE in text for text in recorded[1])
+    assert all(ACP_CHAT_RELAY_AUTO_DIRECTIVE not in text for text in recorded[2])
+    assert recorded[3] == ["/usage"]
+    joined = "\n".join(recorded[4])
+    assert joined.count(ACP_CHAT_RELAY_AUTO_DIRECTIVE) == 1
+
+
+def test_active_handoff_isolated_across_concurrent_sessions(tmp_path: Path) -> None:
+    """Acking one session must not clear another session's active handoff."""
+    import test_brain_viewer as viewer_tests
+
+    app = _lamp_client(tmp_path)
+    header = {"X-Requested-With": "brain-viewer"}
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        s1 = client.post("/api/sessions", json={"harness": "agy", "title": "S1"}).json()["session"]["session_id"]
+        s2 = client.post("/api/sessions", json={"harness": "agy", "title": "S2"}).json()["session"]["session_id"]
+        store = app.state.store
+        h1 = _insert_handoff(store, s1, "hoff_s1aaaa")
+        h2 = _insert_handoff(store, s2, "hoff_s2bbbb")
+        ack2 = client.post(
+            f"/api/sessions/{s2}/relay/ack",
+            json={"handoff_id": h2["handoff_id"], "status": "acked"},
+            headers=header,
+        )
+        assert ack2.status_code == 200, ack2.text
+        assert client.get(f"/api/sessions/{s1}").json()["active_handoff"]["handoff_id"] == h1["handoff_id"]
+        assert client.get(f"/api/sessions/{s2}").json()["active_handoff"] is None
+        ack1 = client.post(
+            f"/api/sessions/{s1}/relay/ack",
+            json={"handoff_id": h1["handoff_id"], "status": "acked"},
+            headers=header,
+        )
+        assert ack1.status_code == 200, ack1.text
+        assert client.get(f"/api/sessions/{s1}/relay").json()["active_handoff"] is None
+        assert client.get(f"/api/sessions/{s2}/relay").json()["active_handoff"] is None
```
<!-- END_GIT_DIFF -->
