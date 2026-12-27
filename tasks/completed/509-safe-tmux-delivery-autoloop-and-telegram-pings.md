# Task 509: Safe tmux pointer delivery, auto-loop kill switch, and Telegram gate pings

**File:** `tasks/completed/509-safe-tmux-delivery-autoloop-and-telegram-pings.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-27T08:33:44Z
**Submitted:** 2026-12-27T07:43:29Z
**Started:** 2026-12-27T07:24:32Z
**Estimate:** 5h
**Deadline:** 2026-12-29

## Goal

Deliver verified one-line tmux inbox pointers, a three-round auto-loop with a Pause/Resume kill switch, and opt-in privacy-safe Telegram Human-Gate pings for Brain ACP Chat.

## Manager's Notes

- Brainstorm: required — approved 7-seat session selected Option `O1`.
- Winning option `O1`: always write the `0600` inbox XML first, then paste only a validated one-line pointer into a verified Hands pane; lazy `:hands` auto-spawn; Manager-turn auto-delivery in `assisted`/`auto`; three-round hotfix cap plus diff-hash spin guard; Pause/Resume kill switch; opt-in Bot API Telegram gate pings.
- Deciding tradeoffs `T1`–`T4` named by the approved implementation order:
  - `T1`: paste a one-line inbox pointer, never raw Hands XML, so ADR-020's ban on chat-UI XML execution stays intact.
  - `T2`: verify pane command allowlist and canonical cwd inside `project_root` before any paste; `node` is allowed only in the dedicated tmux window.
  - `T3`: fail closed to `inbox_fallback` on unsafe pane, path, trigger, spawn, or tmux error, and keep the written inbox file.
  - `T4`: cap auto hotfix rounds at 3, trip a pause on three identical trailing diff hashes, and expose an operator Pause/Resume kill switch.
- Why `O2`/`O3` lost: the implementation order ranks `O1` as the winner and rejects the alternatives. The raw seven-seat report was not present in the repository or this session transcript, so the rejection reasons are not restated here. Assumption A1.
- Failure modes `F-M1`–`F-M6` bound by the implementation order:
  - `F-M1`: unsafe pane command or cwd outside `project_root` refuses paste and falls back to inbox.
  - `F-M2`: multiline, newline, shell-metachar, or non-inbox trigger text is refused before any tmux call.
  - `F-M3`: missing Hands CLI, missing binary, or spawn timeout falls back to inbox without pasting.
  - `F-M4`: auto-spawn never replaces an existing window occupied by `bash` or `htop`.
  - `F-M5`: pause blocks Bearer export and Manager-turn auto-delivery; round 4 and the third identical diff hash auto-pause.
  - `F-M6`: Telegram pings stay opt-in, HTML-escaped, cooldown-throttled, and redact bot tokens from errors.
- Stack-skill skip: root `/home/mohammad/cognitive-lead-hq`; markers scanned: `pyproject.toml`, `package.json`, `brain-viewer/server.py`; matched stack skills: none (`brain-viewer` is Starlette + vanilla JS, not FastAPI/React); loaded `python-fastapi` for Python typing/boundary discipline only.
- Hard scope: do not modify `scripts/web-shell-proxy.py`, `scripts/web-shell*.js`, `brain-viewer/static/sw.js`, `mcp-brain-bridge/`, `.opencode/cognitive-mode.json`, `harnesses/`, `agents/`, `system-prompt*.md`, `prompts/`, systemd units, or `~/.config/opencode/`.
- Never call `shell=True` in `tmux_delivery.py`. Tests never send live tmux keys or live Telegram HTTP.
- ZAC: no `git add`, `git commit`, `git checkout`, or `git push`. Do not restart services.

## Local TODOs

## Phase 1: Task file, RED tests, and core adapters

- [x] Create, schedule, and claim this task file
- [x] Write the 4-category RED suite in `tests/test_brain_viewer_relay_delivery.py`
- [x] Implement `brain-viewer/tmux_delivery.py`
- [x] Implement `brain-viewer/telegram_notifier.py`

## Phase 2: Schema v3 and server orchestration

- [x] Add additive SQLite schema v3 columns and atomic loop helpers in `brain-viewer/store.py`
- [x] Add pause/resume, auto-delivery, spin guard, and Telegram scheduling in `brain-viewer/server.py`

## Phase 3: v19 UI and review nits

- [x] Bump static assets to `?v=19` and add pause, driver, and tmux window controls
- [x] Fold the export session-switch guard and unused popover argument fix into `viewer.js`
- [x] Update the two `?v=18` pins in `tests/test_brain_viewer.py`

## Phase 4: Verification, docs, and QA handoff

- [x] Run GREEN delivery tests and regression suites
- [x] Sync `DESIGN.md`, living docs, `docs/brain-viewer.md`, and `CHANGELOG.md`
- [x] Lint the task file and move it to QA
- [x] QA Round 1 hotfix (F1-F4, M1-M4)

## Acceptance Criteria

- [x] `driver="inbox"` writes a `0600` inbox file and makes zero tmux calls
- [x] Verified `driver="tmux"` pastes only the one-line pointer and never places raw XML in tmux argv
- [x] Unsafe pane, path, trigger, spawn, or tmux error returns `inbox_fallback` and keeps the inbox file
- [x] `auto_spawn` creates a detached allowlisted Hands pane and never replaces an occupied `bash` or `htop` window
- [x] Telegram gate HTML escapes `&`, `<`, `>`, strips U+200C, stays at or under 512 chars, and redacts bot tokens
- [x] Schema v3 migration preserves v2 sessions and initializes pause and loop fields
- [x] Pause and resume enforce relay auth, CSRF, and `X-Requested-With: brain-viewer`
- [x] Pause returns `409` for Bearer export and suppresses Manager-turn auto-delivery
- [x] Auto hotfix rounds 1–3 succeed; round 4 pauses, publishes `relay_gate`, and returns `409`
- [x] Three identical trailing `diff_hash` values trip the spin guard; empty or longer than 128 chars returns `400`
- [x] Approved Manager turns auto-deliver in `assisted`/`auto`; unapproved and `sender="hands"` turns do not
- [x] Opt-in `telegram_ping` fires once on a human gate and stays silent when disabled or cancelled
- [x] UI `?v=19` exposes pause, driver, and window controls and renders relay state with `textContent` only
- [x] Hard-scope files remain unchanged and docs-sync exits 0

## Verification Evidence

- **Test command (RED):** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer_relay_delivery.py -q`
- **Expected result:** RED before implementation; GREEN after implementation with exit code 0
- **Actual result (RED):** RTK exit 1, 5 failed. Raw rerun: `ModuleNotFoundError: tmux_delivery`, `ModuleNotFoundError: telegram_notifier`, `KeyError: relay_paused`, and `?v=19` missing from `index.html`.
- **Exit code (RED):** 1
- **Compile:** `python3 -m py_compile brain-viewer/tmux_delivery.py brain-viewer/telegram_notifier.py brain-viewer/store.py brain-viewer/server.py tests/test_brain_viewer_relay_delivery.py` exit 0
- **JS syntax:** `node --check brain-viewer/static/viewer.js` exit 0
- **GREEN delivery:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer_relay_delivery.py -q` exit 0, 5 passed, 1 warning, 4.39s
- **Regression:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py tests/test_brain_relay_v2.py tests/test_brain_preflight.py -q` exit 0, 85 passed, 1 warning, 27.87s
- **Web shell:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q` exit 0, 127 passed, 93.24s
- **Bash combined:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py tests/test_brain_relay_v2.py tests/test_brain_preflight.py tests/test_web_shell.py -q` exit 0, 212 passed, 1 warning, 109.52s
- **Post-doc re-run:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py tests/test_brain_relay_v2.py -q` exit 0, 58 passed, 1 warning, 21.86s
- **Docs sync:** `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`, exit 0
- **Task lint:** `lint_task_file` on `tasks/in-progress/509-safe-tmux-delivery-autoloop-and-telegram-pings.md` passed with zero errors.
- **Hard scope:** `git status --short` and `git diff --name-only` showed no edits under `scripts/web-shell-proxy.py`, `scripts/web-shell*.js`, `brain-viewer/static/sw.js`, `mcp-brain-bridge/`, `.opencode/cognitive-mode.json`, `harnesses/`, `agents/`, `system-prompt*.md`, or `prompts/`. `git diff --cached --name-only` was empty before QA transition.
- **Stack-skill skip:** root `/home/mohammad/cognitive-lead-hq`; markers scanned: `pyproject.toml`, `package.json`, `brain-viewer/server.py`; matched stack skills: none; reason: brain-viewer is Starlette plus vanilla JS, so the FastAPI strict tooling gate was not executed. Gate used: `rtk test` suites, `py_compile`, `node --check`, and `lint_task_file`.
- **Browser QA skip:** live `brain-viewer.service` was not restarted, and the deployed unit does not serve this dirty worktree. UI proof is the Node VM harness in the delivery suite plus `node --check`.
- **Repair notes:** first GREEN failed because SSE capture patched a discarded hub; capture now wraps `app.state.hub.publish`. Auto-delivery uses line-anchored implementation XML. The v19 Node harness returns empty markdown segments so `innerHTMLWrites` stays 0 while the export button still mounts.

### QA Round 1 hotfix RED

- **Test command (RED):** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer_relay_delivery.py -q`
- **Expected result:** RED before the hotfix; M1 cycle 3 misses spin, M2 approved turn fires a false gate ping, M3 leaves `#relay-error` visible after a successful tmux handoff, and M4 truncates worst-case HTML.
- **Actual result (RED):** RTK exit 1, 3 failed, 2 passed, 1 warning, 12.01s. Raw rerun `mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer_relay_delivery.py -q --tb=short` exit 1:
  - `test_telegram_notifier_html_privacy_cooldown_and_redaction`: `assert worst.count("<b>") == worst.count("</b>")` failed with `2 == 1` after `format_gate_html("&" * 64, "<" * 160)` was sliced at 512 chars.
  - `test_server_pause_resume_spin_guard_autodelivery_and_telegram`: M1 cycle 3 `assert acked_cycle.json()["spin_detected"] is True` failed with `False is True`.
  - `test_node_viewer_js_v19_pause_driver_window_and_sse`: Node harness failed at `relay-error.hidden` expected `true`, actual `false` after `tmux_delivered: true`.
- **M2 diagnostic (same unfixed server):** approved Manager `Approved` turn delivered once, then `notifier` recorded `HANDS_IMPLEMENTATION` and `relay_gate` was published. The unapproved `"please implement this"` turn left delivery count at 1 and published a second `HANDS_IMPLEMENTATION` ping. The suite assertion `notifier2.calls == []` was not reached because M1 failed first.
- **Exit code (RED):** 1

### QA Round 1 hotfix GREEN

- **Compile:** `python3 -m py_compile brain-viewer/tmux_delivery.py brain-viewer/telegram_notifier.py brain-viewer/store.py brain-viewer/server.py tests/test_brain_viewer_relay_delivery.py` exit 0
- **JS syntax:** `node --check brain-viewer/static/viewer.js` exit 0
- **GREEN delivery:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer_relay_delivery.py -q` exit 0, 5 passed, 1 warning, 3.44s
- **Regression:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py tests/test_brain_relay_v2.py tests/test_brain_preflight.py tests/test_web_shell.py -q` exit 0, 212 passed, 1 warning, 109.13s
- **Docs sync:** `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`, exit 0
- **Repair notes:** first post-fix RTK delivery run failed because `list_relay_handoffs` raced the auto-delivery persist; the test now waits for the handoff row. The Node M3 click now clears the earlier spin `relay_state` so the deferred request is a pause, not a resume. A raw delivery rerun after the first RTK failure passed 5 tests before that wait was added; the final RTK delivery run is the recorded GREEN.
- **Staged names before restage:** `git diff --cached --name-only` listed only the existing QA file set: `CHANGELOG.md`, `DESIGN.md`, `brain-viewer/DECISIONS.md`, `brain-viewer/README.md`, `brain-viewer/server.py`, `brain-viewer/static/index.html`, `brain-viewer/static/viewer.css`, `brain-viewer/static/viewer.js`, `brain-viewer/store.py`, `brain-viewer/telegram_notifier.py`, `brain-viewer/tmux_delivery.py`, `docs/brain-viewer.md`, the QA task file, `tests/test_brain_viewer.py`, and `tests/test_brain_viewer_relay_delivery.py`.
- **Closure gate:** `AGENTS.md` and `docs/conventions.md` name no mandatory full-suite closure test command, so none was invented. Pre-move `git diff --cached --name-only` listed only the 15 staged files. Worktree code matched the index. Recorded green runs remain current: delivery suite `5 passed`, regression suite `212 passed`, `py_compile` exit 0, `node --check` exit 0, and `docs-sync: OK`.

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] `python3 scripts/check_docs_sync.py` prints `docs-sync: OK`

## Risk & Rollback

- **Risk:** A mistaken tmux paste could type into the wrong pane, and an auto-loop could keep exporting hotfix XML.
- **Rollback plan:** Revert the Task 509 code, test, and doc files, restore `?v=18`, and ignore the additive schema v3 columns. Existing inbox export remains the delivery path.

## Execution Log & Reasoning

Manual mode stayed locked. `brain_turn` was not called.

Assumption A1: the raw seven-seat report was absent from the repo and transcript, so `O2`/`O3` rejection reasons were not restated.
Assumption A2: hotfix halt is `next_rounds > max_rounds` (default 3), not fingerprint spin. Identical hotfix XML may export on rounds 1 through 3. The ack `diff_hash` guard still pauses on three identical trailing hashes.
Assumption A3: `claim_next` moved the file and left `**File:**` on the backlog path with `**Status:** backlog`. Those two headers were corrected by hand. Planner-stamped `**Started:**`, `**Estimate:**`, and `**Deadline:**` were left unchanged.

Delivery always writes the `0600` inbox XML through `InboxFileDelivery`, then pastes only a validated one-line pointer when `driver="tmux"`. Pane command allowlist and canonical cwd are checked before `set-buffer`, `paste-buffer`, and `send-keys`. `node` is accepted only in the dedicated window. Unsafe panes, paths, triggers, spawn failures, and tmux errors return `inbox_fallback` and keep the inbox file. Auto-spawn uses list argv and never replaces an occupied `bash` or `htop` window. `tmux_delivery.py` never calls `shell=True`. Tests inject fake runners and never send live tmux keys.

Schema v3 adds `relay_paused`, `relay_pause_reason`, `auto_hotfix_rounds`, and `last_diff_hashes_json` with idempotent `ALTER TABLE` migration. Pause and resume require relay scope, CSRF, and `X-Requested-With: brain-viewer`. Pause returns `409` for Bearer export and suppresses Manager-turn auto-delivery. Auto mode allows hotfix rounds 1 through 3 and pauses on round 4. Approved Manager turns in `assisted` or `auto` may auto-deliver eligible XML after provenance checks. Hands turns never auto-deliver.

Telegram pings stay opt-in through `hands_target.telegram_ping`. `format_gate_html` escapes `&`, `<`, `>`, strips U+200C, and caps the body at 512 characters with `parse_mode="HTML"`. Unconfigured env, cooldown, cancelled turns, and disabled ping make zero HTTP calls. Bot tokens are redacted from error strings. Fire-and-forget ping tasks are cancelled in lifespan shutdown.

UI assets moved from `?v=18` to `?v=19`. The status bar gained `#relay-paused-badge` and `#btn-relay-pause`. The relay popover gained `#relay-driver-select` and `#relay-tmux-window`. Pause, driver, and window state render with `textContent`. `exportRelayXml` ignores stale session-switch results, and `closeRelayPopover()` no longer takes an unused wipe argument. Pause styling uses `--gd-warning`, `--gd-danger`, and `--gd-raised` with the existing viewer.css token fallbacks.

Living docs updated: `brain-viewer/README.md`, ADR-021 in `brain-viewer/DECISIONS.md`, the `DESIGN.md` 4-State row, `docs/brain-viewer.md`, and one `[Unreleased]` `CHANGELOG.md` bullet. `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`.

Services were not restarted. No live Telegram HTTP requests were sent. No `git add`, `git commit`, `git checkout`, or `git push` was run.

QA Round 1 hotfix stayed on the existing QA file. `record_hotfix_round` no longer writes `last_diff_hashes_json`, so interleaved hotfix export and ack keep a consecutive diff-hash streak. Approved implementation and closure turns verify provenance before the gate ping, reset the loop only when provenance holds, and auto-deliver without a false Human-Gate Telegram ping. Unapproved implementation XML still stays undelivered and raises `relay_gate`. Pause is single-flight, ignores a late response after a session switch, and a successful tmux handoff clears `#relay-error`. `format_gate_html` caps escaped slug and label before wrapping tags, so worst-case entities cannot split or drop the footer. Assumption A4: the M3 harness had to emit an unpaused `relay_state` before the deferred pause click, because the preceding spin event left the button on Resume. Assumption A5: the auto-delivery handoff assertion needed a short persist wait because delivery records the call before the handoff row exists.

Closure gate logged before the move. QA Round 2 verdict: `VERDICT: QA_PASSED`. Code Review verdict: `APPROVED` -> `PO_REVIEW_PENDING` (non-blocking test-setup `[NIT]` only). Manager explicit closure approval literal: `"Approved for closure"` at `2026-12-27T08:31:30Z` (`2026-12-27T09:31:30+01:00`). `AGENTS.md` and `docs/conventions.md` name no mandatory full-suite closure test command, so no suite command was invented. Pre-move staged scope was exactly the 15 files, and the recorded green runs remain current with zero code edits since QA Round 2: delivery suite `5 passed`, regression suite `212 passed`, `py_compile`, `node --check`, and `docs-sync: OK`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `fe2b1ccada15107b29d29334d47c6e6f333cc445`
<!-- END_GIT_DIFF -->
