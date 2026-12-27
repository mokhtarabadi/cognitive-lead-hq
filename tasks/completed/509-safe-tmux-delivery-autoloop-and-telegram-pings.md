# Task 509: Safe tmux pointer delivery, auto-loop kill switch, and Telegram gate pings

**File:** `tasks/qa/509-safe-tmux-delivery-autoloop-and-telegram-pings.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 4b682dd..6b3943b 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 509 — Safe tmux pointer delivery, auto-loop pause, and Telegram gate pings (2026-12-27):** Brain ACP Chat `?v=19` writes Hands XML to the `0600` inbox first, then pastes only a verified one-line pointer when `driver="tmux"`. Unsafe panes fall back to inbox. Auto mode caps hotfix rounds at 3, three identical `diff_hash` values trip a spin pause, and Pause/Resume is the operator kill switch. Opt-in Bot API Telegram pings stay HTML-escaped, cooldown-throttled, and free of prompts or diffs.
+
 - **Task 508 — Clean-room brain_turn v2 relay client (2026-12-27):** added cognitive mode `relay` and `mcp-brain-bridge/relay_v2.py`, a loopback-only client for brain-viewer API v2. Relay turns authenticate with a `0600` Bearer token, wait on `/api/events?session_id=...` with turn-poll fallback, and return executable Hands XML only after provenance-gated `/relay/export`. Discovery and hotfix XML may export from a Hands turn. Implementation and closure XML export only directly after the Manager approval turn; a later Hands prompt stays `RELAY_APPROVAL_REQUIRED`. The live viewer gate and `.opencode/cognitive-mode.json` `manual` default were left unchanged.

 - **Task 507 — Brain viewer API v2 auth, CSRF, and relay inbox (2026-12-26):** hardened Brain ACP Chat with same-origin cookie CSRF, loopback-only Bearer tokens (`bv_tok_`, scopes `read`/`chat`/`relay`), `--create-token` CLI bootstrap, schema v2 SQLite binding (`project_root` 1-to-1, `sender`/`gate_state`/`xml_count`, `api_tokens`, `relay_turns`, `relay_handoffs`), pure stdlib `gate_classifier.py` plus provenance-locked `relay.py` inbox export under gitignored `tasks/.relay/inbox`, API v2 routes (`/api/tokens`, `/api/projects`, `/api/projects/resolve`, turn/message inspect, `/relay`, `/relay/export`, `/relay/ack`), and a `?v=18` Project & Relay strip with `.btn-relay-export`. Implementation export requires Manager `approved`. Closure export requires `PO_REVIEW_PENDING` then Manager `Approved for closure` or `Close task` after the latest preceding Hands XML. QA hotfix: Host-without-port CSRF uses the Origin default port, archived binds skip the active-root uniqueness check, slug-only PATCH validates `project_slug`, expired-cookie logout returns `200`, cancelled turns persist `cancelled`, and every relay popover close wipes the minted token. Updated `DESIGN.md` 4-State UI Matrix, `brain-viewer/{README,DECISIONS}.md` (`ADR-020`), and `docs/brain-viewer.md`.
diff --git a/DESIGN.md b/DESIGN.md
index 42eaef0..28fb6f5 100644
--- a/DESIGN.md
+++ b/DESIGN.md
@@ -181,6 +181,7 @@ Both the **Multi-Voice Composer Tray** (`brain-viewer`) and the **Web Shell Reco
 | **Install App Button** (`#btn-install-app`, `#web-shell-install-app`) | Hidden when already `display-mode: standalone` or before `beforeinstallprompt` fires. | Prompt in flight: button disabled (single-flight re-entrancy guard) while awaiting `userChoice`. | Dismissed or unavailable: button hides cleanly with zero thrown errors. | `accepted` / `appinstalled`: button hides and announces installation via polite live region. |
 | **Project & Relay Strip** (`#relay-status-bar`, `#relay-popover`) | `--gd-surface` pill (`Manual · Unbound`) + compact `.btn-icon-only` `bi-link-45deg` bind trigger (`32x32px` desktop / `44x44px` coarse touch). | `--gd-info` / `--gd-accent` pill (`<project_slug> · <mode>`) while a turn or export runs. | `--gd-danger` border/text naming invalid project root, binding conflict (`409`), or blocked gate while preserving manual XML copy. | `--gd-warning` gate highlight (`Plan ready`, `Clarification needed`, `PO closure pending`) paired with a gate-specific polite live announcement and browser notification. |
 | **Send to Hands Action** (`.btn-relay-export` on XML cards) | Shown on assistant cards with `xml_count > 0` in bound sessions (`bi-send-arrow-up` + `.sr-only` `"Send to Hands"`). | Disabled with `aria-busy="true"` while `POST /api/sessions/{id}/relay/export` runs. | `--gd-danger` inline status showing exact `409`/`403` gate or path reason; XML copy stays active. | Swaps icon to `bi-check2` (`Exported`) and copies the 1-line `tasks/.relay/inbox/<id>.xml` trigger pointer to clipboard. |
+| **Relay Pause and tmux Driver** (`#btn-relay-pause`, `#relay-paused-badge`, `#relay-driver-select`, `#relay-tmux-window`, `?v=19`) | Pause button hidden while unbound. Driver defaults to inbox. Window defaults to `hands`. | Bound session shows icon-only pause (`bi-pause-circle`, `aria-pressed="false"`, `>=24x24px`, visible `:focus-visible`). | Paused badge uses `--gd-warning` on `--gd-raised` and reads `Paused` or `Paused · <reason>` via `textContent`. Pressed pause uses `--gd-danger` and `bi-play-circle`. tmux fallback surfaces `tmux_warning` inline and keeps XML copy active. | Resume clears the badge, restores `aria-pressed="false"`, and announces the new relay state through the polite live region. |

 ### Graphite Desk App Icons & Dual Installable PWA

diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index 4bf6bba..c4b9dc5 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,12 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-27] ADR-021: SafeTmuxPointerDelivery, Auto-Loop Pause/Spin Guard, and Least-Privilege Telegram Gate Alerts
+
+- **Context:** ADR-020 left Hands XML in a `0600` inbox file and required the operator to paste the trigger pointer. Auto relay loops could keep exporting hotfix XML, and Human-Gate turns had no opt-in operator ping outside the browser.
+- **Decision:** Always write the inbox XML first through `InboxFileDelivery`. When `hands_target.driver` is `tmux`, verify the target pane command allowlist and canonical cwd inside `project_root`, then paste only the validated one-line pointer with bracketed paste. Refuse raw XML in tmux argv, never use `shell=True`, and fall back to inbox on any refusal or tmux error. Lazy `auto_spawn` may start an allowlisted Hands CLI only when the target session or window is missing, and never replaces a pane occupied by `bash` or `htop`. Add schema v3 pause and loop columns. `POST /relay/pause` and `/relay/resume` require relay scope, CSRF, and `X-Requested-With: brain-viewer`. Pause returns `409` for Bearer export and suppresses Manager-turn auto-delivery. Auto mode allows hotfix rounds 1 through 3 and pauses on round 4. Three identical trailing `diff_hash` values pause the session. Approved Manager turns in `assisted` or `auto` may auto-deliver eligible XML; Hands turns never auto-deliver. Opt-in Telegram alerts use a Bot API token, HTML escaping, a 512-character cap, a 30-second cooldown, and token redaction. Ship `?v=19` pause, driver, and window controls.
+- **Consequences:** Operators can deliver a verified pointer without pasting raw Hands XML. Unsafe panes stay on the inbox path. The pause switch and spin guard stop runaway auto loops. Telegram pings stay optional and omit prompts, diffs, and secrets. Existing inbox export remains available when the driver is `inbox`.
+- **Rollback:** Revert `brain-viewer/{tmux_delivery.py,telegram_notifier.py,store.py,server.py,static/index.html,static/viewer.css,static/viewer.js,README.md}`, `docs/brain-viewer.md`, `DESIGN.md`, and restore `?v=18`. Ignore the additive schema v3 columns.
+
 ## [2026-12-26] ADR-020: API v2 Loopback Bearer Auth, Cookie CSRF, Worktree-Safe Project Binding, and Provenance-Locked Relay Inbox

 - **Context:** Brain ACP Chat cookie sessions lacked same-origin CSRF on mutations, had no scoped machine credentials for loopback Hands clients, could bind more than one live chat to the same worktree, and required operators to copy Hands XML by hand. Exporting implementation or closure XML without the exact Manager approval literals would skip the existing plan and closure gates.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index eb0cd02..45e58db 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -4,22 +4,24 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero

 ## Files

-- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive plus `project_root` / `project_slug` / `relay_mode` / `hands_target` / `force_rebind` binding) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (returns `turn_id`, persists `sender`/`gate_state`/`xml_count`, with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, per-frame `_require_auth` check (cookie or loopback Bearer with `read` scope), `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`, `relay_gate`). API v2 adds cookie-only `/api/tokens` (`GET`/`POST`/`DELETE`, `X-Requested-With: brain-viewer`), `GET /api/projects`, `GET /api/projects/resolve`, `GET /api/sessions/{id}/turns/{turn_id}`, `GET /api/sessions/{id}/messages/{message_id}`, `GET /api/sessions/{id}/relay`, `POST /api/sessions/{id}/relay/export`, and `POST /api/sessions/{id}/relay/ack`. Cookie-authenticated `POST`/`PATCH`/`DELETE` routes enforce same-origin CSRF (`Origin`/`Sec-Fetch-Site`); token and relay mutations also require `X-Requested-With: brain-viewer`. Bearer tokens are loopback-direct only and reject forwarded proxy headers with `403`. CLI `--create-token <label>` mints a `bv_tok_` token (`--token-scopes`, `--token-user`, `--out-file`) and exits without starting Uvicorn. Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
+- `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive plus `project_root` / `project_slug` / `relay_mode` / `hands_target` / `force_rebind` binding) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (returns `turn_id`, persists `sender`/`gate_state`/`xml_count`, with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, per-frame `_require_auth` check (cookie or loopback Bearer with `read` scope), `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`, `relay_gate`, `relay_state`, `relay_handoff`). API v2 adds cookie-only `/api/tokens` (`GET`/`POST`/`DELETE`, `X-Requested-With: brain-viewer`), `GET /api/projects`, `GET /api/projects/resolve`, `GET /api/sessions/{id}/turns/{turn_id}`, `GET /api/sessions/{id}/messages/{message_id}`, `GET /api/sessions/{id}/relay`, `POST /api/sessions/{id}/relay/export`, `POST /api/sessions/{id}/relay/ack`, `POST /api/sessions/{id}/relay/pause`, and `POST /api/sessions/{id}/relay/resume`. Pause blocks Bearer export with `409` and suppresses Manager-turn auto-delivery. Auto mode caps hotfix exports at 3 rounds. Three identical trailing `diff_hash` values on ack trip a spin pause. Approved Manager turns in `assisted` or `auto` auto-deliver eligible Hands XML. Opt-in Telegram gate pings use `BRAIN_VIEWER_TELEGRAM_BOT_TOKEN`, `BRAIN_VIEWER_TELEGRAM_CHAT_ID`, and optional `BRAIN_VIEWER_TELEGRAM_THREAD_ID`. Cookie-authenticated `POST`/`PATCH`/`DELETE` routes enforce same-origin CSRF (`Origin`/`Sec-Fetch-Site`); token and relay mutations also require `X-Requested-With: brain-viewer`. Bearer tokens are loopback-direct only and reject forwarded proxy headers with `403`. CLI `--create-token <label>` mints a `bv_tok_` token (`--token-scopes`, `--token-user`, `--out-file`) and exits without starting Uvicorn. Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
 - `audio.py` — Bounded async FFmpeg audio normalization (`AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `detect_audio_demuxer`, `resolve_ffmpeg_bin`): converts browser `MediaRecorder` captures (`audio/webm;codecs=opus`, `audio/ogg;codecs=opus`, `audio/mp4`) and non-canonical audio containers into canonical `audio/wav` (24 kHz mono PCM16, or `BRAIN_VIEWER_AUDIO_FORMAT=mp3` for 192 kbps MP3) with fixed argv (no `shell=True`), `-protocol_whitelist file` + magic-byte demuxer allowlisting before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + SIGKILL, bounded `asyncio.Semaphore(2)`, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, and canonical pass-through when `transcode=False`.
 - `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, uses `session_cwd_builder` so the Grok session cwd is `brain-profile` and sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
-- `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived`, schema-v2 `project_root` / `project_slug` / `relay_mode` / `hands_target_json`, and 1-to-1 active `project_root` via `idx_chat_sessions_active_project_root`, with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata, `sender` / `gate_state` / `xml_count`, and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row), `api_tokens` (hashed Bearer tokens, scopes, throttled `last_used_at`, revoke), `relay_turns`, and `relay_handoffs`. Binding a second active session to the same `project_root` raises `ProjectBindingConflictError` unless `force_rebind=True`.
+- `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived`, schema-v2 `project_root` / `project_slug` / `relay_mode` / `hands_target_json`, schema-v3 `relay_paused` / `relay_pause_reason` / `auto_hotfix_rounds` / `last_diff_hashes_json`, and 1-to-1 active `project_root` via `idx_chat_sessions_active_project_root`, with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata, `sender` / `gate_state` / `xml_count`, and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row), `api_tokens` (hashed Bearer tokens, scopes, throttled `last_used_at`, revoke), `relay_turns`, and `relay_handoffs`. Binding a second active session to the same `project_root` raises `ProjectBindingConflictError` unless `force_rebind=True`.
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, a sliding login rate limiter, loopback Bearer helpers (`TOKEN_PREFIX` `bv_tok_`, `mint_api_token`, `extract_bearer_token`, `is_loopback_direct_request`), and same-origin CSRF helper `check_same_origin_request`.
 - `gate_classifier.py` — Pure stdlib CommonMark-aware Hands XML extractor (`hands_discovery_task`, `hands_implementation_task`, `hands_combined_task`), exact English approval-literal guards (`approved` for plans; `Approved for closure` / `Close task` for closure), and deterministic assistant-message gate classification.
 - `relay.py` — Stdlib project-root validation, worktree-safe slug derivation, Hands target validation, provenance gate for inbox export, `HandsDeliveryPort`, and symlink-safe `InboxFileDelivery` under `tasks/.relay/inbox` (`0600` files, `0700` dirs).
+- `tmux_delivery.py` — `SafeTmuxPointerDelivery` writes the `0600` inbox XML first, then pastes only a validated one-line pointer into a verified Hands pane. `driver="tmux"` checks the pane command allowlist and canonical cwd inside `project_root`. `node` is allowed only in the dedicated `tmux_window`. Unsafe panes, paths, triggers, spawn failures, and tmux errors fall back to inbox. Optional `auto_spawn` starts an allowlisted Hands CLI in a detached session or window and never replaces an occupied `bash` or `htop` pane. All tmux calls use list argv and never `shell=True`.
+- `telegram_notifier.py` — Opt-in Bot API Human-Gate notifier. Sends compact HTML with project slug and gate label only, escapes `&`/`<`/`>`, strips U+200C, caps the body at 512 chars, applies a 30s per-`(session_id, gate_kind)` cooldown, and redacts bot tokens from errors. Unconfigured env returns `telegram_unconfigured` with zero HTTP calls.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=18`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) plus pinned `bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI, icon-only chrome controls (`.btn-icon-only` + `.sr-only`), Chrome-installable PWA (`#btn-install-app`, `/manifest.webmanifest`, `pwa_icons.py` pure-stdlib `180`/`192`/`512`/`maskable-512` PNG + SVG icons), Dark/Light `--gd-sans` and `--gd-mono` token parity, persisted `A-`/`100%`/`A+` font zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), `#bv-a11y-status` polite live region, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#relay-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), Project & Relay strip (`#relay-status-bar`, `#relay-project-badge`, `#relay-gate-badge`, `#btn-relay-settings`, `#relay-popover`) with `textContent`-only rendering, and `.btn-relay-export` Send to Hands export that copies the `tasks/.relay/inbox/<id>.xml` trigger pointer, `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs and `bv_voice_drafts_v1` IndexedDB store, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline multi-voice recording (`#btn-record-voice` with `#voice-count-badge` capability-gated + hybrid `#voice-tray` preserving `#voice-preview-audio` for single clip and `#voice-clips-list` for 2–4 clips + per-clip client Download with sanitized UTC filename + per-session `Map` + fail-soft `bv_voice_drafts_v1` IndexedDB persistence + `#btn-voice-add` up to combined cap 4 + retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=19`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) plus pinned `bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI, icon-only chrome controls (`.btn-icon-only` + `.sr-only`), Chrome-installable PWA (`#btn-install-app`, `/manifest.webmanifest`, `pwa_icons.py` pure-stdlib `180`/`192`/`512`/`maskable-512` PNG + SVG icons), Dark/Light `--gd-sans` and `--gd-mono` token parity, persisted `A-`/`100%`/`A+` font zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), `#bv-a11y-status` polite live region, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#relay-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), Project & Relay strip (`#relay-status-bar`, `#relay-project-badge`, `#relay-gate-badge`, `#relay-paused-badge`, `#btn-relay-pause`, `#btn-relay-settings`, `#relay-popover`, `#relay-driver-select`, `#relay-tmux-window`) with `textContent`-only rendering, Pause/Resume kill switch, and `.btn-relay-export` Send to Hands export that copies the `tasks/.relay/inbox/<id>.xml` trigger pointer and surfaces `tmux_warning` on inbox fallback, `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs and `bv_voice_drafts_v1` IndexedDB store, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline multi-voice recording (`#btn-record-voice` with `#voice-count-badge` capability-gated + hybrid `#voice-tray` preserving `#voice-preview-audio` for single clip and `#voice-clips-list` for 2–4 clips + per-clip client Download with sanitized UTC filename + per-session `Map` + fail-soft `bv_voice_drafts_v1` IndexedDB persistence + `#btn-voice-add` up to combined cap 4 + retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

 - **Zero-tool Brain:** `BrainAcpClient.request_permission` always returns `DeniedOutcome(outcome="cancelled")`, `read_text_file` / `write_text_file` / `create_terminal` raise `method_not_found`, and `new_session` passes `mcp_servers=[]`.
 - **Auth fails closed:** Missing `planner-users.json` or `auth_enabled: false` rejects every login, and disabling a user revokes live cookies, Bearer tokens whose `created_by` is inactive, and SSE streams immediately. Cookie mutations require same-origin CSRF. Loopback Bearer tokens fail closed on forwarded proxy headers, missing scopes, and revocation. Implementation and closure XML export fail closed without the exact Manager approval literals.
-- **Relay inbox isolation:** `tasks/.relay/` is gitignored. Inbox writes refuse symlink path components, stay under the bound `project_root`, and never auto-execute Hands XML from the chat UI.
+- **Relay inbox isolation:** `tasks/.relay/` is gitignored. Inbox writes refuse symlink path components, stay under the bound `project_root`, and never auto-execute Hands XML from the chat UI. tmux delivery pastes only the one-line inbox pointer after pane verification, and degrades to `inbox_fallback` instead of typing raw XML.
 - **No MCP surface:** `/mcp` returns `404`. Automated Brain turns exist only via `brain_turn` when `COGNITIVE_MODE=automatic`.

 ## UI Notes
diff --git a/brain-viewer/server.py b/brain-viewer/server.py
index d56d332..9cfa61e 100644
--- a/brain-viewer/server.py
+++ b/brain-viewer/server.py
@@ -11,6 +11,7 @@ import argparse
 import asyncio
 import base64
 import binascii
+import hashlib
 import json
 import os
 import secrets
@@ -54,7 +55,6 @@ from pwa_icons import (
 from relay import (
     VALID_RELAY_MODES,
     HandsDeliveryPort,
-    InboxFileDelivery,
     derive_project_slug,
     validate_hands_target,
     validate_project_root,
@@ -62,6 +62,8 @@ from relay import (
     verify_export_provenance,
 )
 from store import ProjectBindingConflictError, ViewerStore
+from telegram_notifier import BotApiTelegramNotifier, TelegramNotifierPort
+from tmux_delivery import SafeTmuxPointerDelivery

 SESSION_COOKIE = "bv_session"
 SESSION_TTL_SECONDS = 12 * 3600
@@ -311,6 +313,7 @@ def create_app(
     bridge: AcpBridgeManager | None = None,
     audio_transcoder: AudioTranscoder | None = None,
     delivery_port: HandsDeliveryPort | None = None,
+    telegram_notifier: TelegramNotifierPort | None = None,
 ) -> Starlette:
     """Build the Starlette ACP Brain chat application."""
     live_clock = clock or SystemClock()
@@ -323,8 +326,49 @@ def create_app(
         workspace_root=repo_root, publish_fn=hub.publish
     )
     transcoder = audio_transcoder or AudioTranscoder()
-    delivery = delivery_port or InboxFileDelivery()
+    # Default delivery writes the inbox first, then pastes a verified tmux pointer.
+    delivery = delivery_port or SafeTmuxPointerDelivery()
+    notifier = telegram_notifier or BotApiTelegramNotifier(clock=live_clock)
     active_turns: dict[str, asyncio.Task] = {}
+    bg_tasks: set[asyncio.Task] = set()
+
+    def _publish_relay_state(sess: dict[str, Any] | None) -> None:
+        """Publish the current pause and loop fields for one session."""
+        if not sess:
+            return
+        hub.publish(
+            "relay_state",
+            {
+                "session_id": sess.get("session_id"),
+                "session": sess,
+                "relay_paused": bool(sess.get("relay_paused")),
+                "relay_pause_reason": str(sess.get("relay_pause_reason") or ""),
+                "auto_hotfix_rounds": int(sess.get("auto_hotfix_rounds") or 0),
+                "last_diff_hashes": list(sess.get("last_diff_hashes") or []),
+            },
+        )
+
+    def _schedule_telegram_ping(
+        sess: dict[str, Any] | None, gate_kind: str, gate_label: str
+    ) -> None:
+        """Fire one opt-in Telegram gate ping without blocking the turn."""
+        if not sess:
+            return
+        target = sess.get("hands_target") or {}
+        if not bool(target.get("telegram_ping")):
+            return
+
+        async def _ping() -> None:
+            await notifier.notify_gate(
+                session_id=str(sess.get("session_id") or ""),
+                project_slug=str(sess.get("project_slug") or ""),
+                gate_kind=str(gate_kind or "HUMAN_GATE"),
+                gate_label=str(gate_label or "Action required"),
+            )
+
+        task = asyncio.create_task(_ping())
+        bg_tasks.add(task)
+        task.add_done_callback(bg_tasks.discard)

     def _cookie_username(request: Request) -> str | None:
         """Validate the bv_session cookie and return the active username."""
@@ -1126,17 +1170,153 @@ def create_app(
                         "classification": summary,
                     },
                 )
-                if classification.get("gate_required") and result.get("stop_reason") != "cancelled":
-                    hub.publish(
-                        "relay_gate",
-                        {
-                            "session_id": sid,
-                            "turn_id": turn_id,
-                            "project_slug": (updated_sess or sess).get("project_slug") or "",
-                            "gate_label": classification.get("gate_label") or "",
-                            "classification": summary,
-                        },
+                if turn_status == "done":
+                    kind = str(classification.get("kind") or "")
+                    provenance_ok = False
+                    approved_by = None
+                    # Approved implementation/closure XML is a resolved gate, not a human ping.
+                    if kind in ("HANDS_IMPLEMENTATION", "HANDS_CLOSURE") and classification.get(
+                        "xml_blocks"
+                    ):
+                        provenance_ok, _prov_reason, approved_by = verify_export_provenance(
+                            classification,
+                            store.list_messages(sid),
+                            str(assistant_msg["message_id"]),
+                        )
+                    # Reset only after a passed review, PO gate, or approved Hands XML.
+                    if (
+                        classification.get("verdict") == "QA_PASSED"
+                        or kind == "HUMAN_GATE_PO_REVIEW"
+                        or (
+                            kind in ("HANDS_IMPLEMENTATION", "HANDS_CLOSURE")
+                            and provenance_ok
+                        )
+                    ):
+                        reset_sess = store.reset_relay_loop(sid)
+                        if reset_sess is not None:
+                            updated_sess = reset_sess
+                    unresolved_gate = bool(classification.get("gate_required")) and not (
+                        kind in ("HANDS_IMPLEMENTATION", "HANDS_CLOSURE") and provenance_ok
                     )
+                    if unresolved_gate and result.get("stop_reason") != "cancelled":
+                        hub.publish(
+                            "relay_gate",
+                            {
+                                "session_id": sid,
+                                "turn_id": turn_id,
+                                "project_slug": (updated_sess or sess).get("project_slug") or "",
+                                "gate_label": classification.get("gate_label") or "",
+                                "classification": summary,
+                            },
+                        )
+                        _schedule_telegram_ping(
+                            updated_sess or sess,
+                            str(classification.get("kind") or "HUMAN_GATE"),
+                            str(classification.get("gate_label") or "Action required"),
+                        )
+                    # Only a Manager turn may auto-deliver. Hands turns stay silent so
+                    # brain_turn v2 export does not double-poke the same XML.
+                    if sender == "manager" and result.get("stop_reason") != "cancelled":
+                        live_sess = store.get_chat_session(sid) or updated_sess or sess
+                        mode = str(live_sess.get("relay_mode") or "manual")
+                        eligible = {"HANDS_DISCOVERY", "HANDS_IMPLEMENTATION", "HANDS_CLOSURE"}
+                        if mode == "auto":
+                            eligible.add("HANDS_HOTFIX")
+                        if (
+                            bool((live_sess.get("project_root") or "").strip())
+                            and not live_sess.get("relay_paused")
+                            and mode in ("assisted", "auto")
+                            and bool(classification.get("xml_blocks"))
+                            and kind in eligible
+                        ):
+                            # Reuse the upfront provenance result for implementation/closure.
+                            if kind in ("HANDS_IMPLEMENTATION", "HANDS_CLOSURE"):
+                                ok = provenance_ok
+                            else:
+                                ok, _reason, approved_by = verify_export_provenance(
+                                    classification,
+                                    store.list_messages(sid),
+                                    str(assistant_msg["message_id"]),
+                                )
+                            if ok:
+                                xml_text = "\n\n".join(
+                                    block["xml"] for block in classification["xml_blocks"]
+                                )
+                                halted = False
+                                if kind == "HANDS_HOTFIX" and mode == "auto":
+                                    fingerprint = hashlib.sha256(
+                                        xml_text.encode("utf-8")
+                                    ).hexdigest()[:16]
+                                    loop_res = store.record_hotfix_round(sid, fingerprint)
+                                    if loop_res and loop_res.get("halted"):
+                                        halted = True
+                                        _publish_relay_state(loop_res)
+                                        hub.publish(
+                                            "relay_gate",
+                                            {
+                                                "session_id": sid,
+                                                "turn_id": turn_id,
+                                                "project_slug": live_sess.get("project_slug") or "",
+                                                "gate_label": loop_res.get("reason") or "",
+                                                "classification": summary,
+                                            },
+                                        )
+                                        _schedule_telegram_ping(
+                                            loop_res,
+                                            "AUTO_LOOP_HALTED",
+                                            str(loop_res.get("reason") or "Auto loop halted"),
+                                        )
+                                if not halted:
+                                    handoff_id = f"hoff_{uuid.uuid4().hex[:12]}"
+                                    try:
+                                        delivered = await asyncio.to_thread(
+                                            delivery.deliver,
+                                            project_root=Path(str(live_sess["project_root"])),
+                                            handoff_id=handoff_id,
+                                            xml_text=xml_text,
+                                            metadata={
+                                                "session_id": sid,
+                                                "message_id": assistant_msg["message_id"],
+                                                "kind": kind,
+                                                "hands_target": live_sess.get("hands_target") or {},
+                                                "project_slug": live_sess.get("project_slug") or "",
+                                            },
+                                        )
+                                    except (PermissionError, ValueError, OSError):
+                                        delivered = None
+                                    if delivered is not None:
+                                        handoff = store.create_relay_handoff(
+                                            session_id=sid,
+                                            message_id=str(assistant_msg["message_id"]),
+                                            project_root=str(live_sess["project_root"]),
+                                            kind=kind,
+                                            status=(
+                                                "delivered"
+                                                if delivered.get("tmux_delivered")
+                                                else "exported"
+                                            ),
+                                            inbox_path=str(delivered.get("inbox_path") or ""),
+                                            approved_by_message_id=str(approved_by or ""),
+                                            error=str(delivered.get("tmux_warning") or ""),
+                                            handoff_id=handoff_id,
+                                        )
+                                        hub.publish(
+                                            "relay_handoff",
+                                            {
+                                                "session_id": sid,
+                                                "turn_id": turn_id,
+                                                "handoff": handoff,
+                                                "inbox_relpath": delivered.get("inbox_relpath"),
+                                                "trigger_text": delivered.get("trigger_text"),
+                                                "delivery_mode": delivered.get("delivery_mode"),
+                                                "tmux_delivered": bool(
+                                                    delivered.get("tmux_delivered")
+                                                ),
+                                                "tmux_target": delivered.get("tmux_target") or "",
+                                                "tmux_warning": delivered.get("tmux_warning") or "",
+                                                "spawned": bool(delivered.get("spawned")),
+                                            },
+                                        )
             finally:
                 if active_turns.get(sid) is asyncio.current_task():
                     active_turns.pop(sid, None)
@@ -1444,21 +1624,73 @@ def create_app(
                 "project_slug": sess.get("project_slug") or "",
                 "relay_mode": sess.get("relay_mode") or "manual",
                 "hands_target": sess.get("hands_target") or {},
+                "relay_paused": bool(sess.get("relay_paused")),
+                "relay_pause_reason": str(sess.get("relay_pause_reason") or ""),
+                "auto_hotfix_rounds": int(sess.get("auto_hotfix_rounds") or 0),
+                "last_diff_hashes": list(sess.get("last_diff_hashes") or []),
                 "active_gate": _active_gate_for_session(sid),
                 "handoffs": store.list_relay_handoffs(sid),
             }
         )

-    async def export_relay(request: Request) -> JSONResponse:
+    async def pause_relay(request: Request) -> JSONResponse:
+        """Pause relay delivery for one bound or unbound session."""
         _principal, auth_err = _require_auth(
             request, scope="relay", check_csrf=True, require_explicit_header=True
         )
         if auth_err is not None:
             return auth_err
         sid = str(request.path_params.get("session_id") or "")
+        if store.get_chat_session(sid) is None:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        body = await _read_json_object(request, allow_empty=True)
+        if body is None:
+            return JSONResponse({"error": "invalid json"}, status_code=400)
+        reason = str(body.get("reason") or "")
+        updated = store.set_relay_paused(sid, True, reason)
+        if updated is None:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        _publish_relay_state(updated)
+        return JSONResponse({"ok": True, "session": updated})
+
+    async def resume_relay(request: Request) -> JSONResponse:
+        """Resume relay delivery and optionally reset the auto-loop counters."""
+        _principal, auth_err = _require_auth(
+            request, scope="relay", check_csrf=True, require_explicit_header=True
+        )
+        if auth_err is not None:
+            return auth_err
+        sid = str(request.path_params.get("session_id") or "")
+        if store.get_chat_session(sid) is None:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        body = await _read_json_object(request, allow_empty=True)
+        if body is None:
+            return JSONResponse({"error": "invalid json"}, status_code=400)
+        reset_loop = False
+        if "reset_loop" in body:
+            if not isinstance(body.get("reset_loop"), bool):
+                return JSONResponse({"error": "reset_loop must be a boolean"}, status_code=400)
+            reset_loop = bool(body.get("reset_loop"))
+        updated = store.set_relay_paused(sid, False, "", reset_loop=reset_loop)
+        if updated is None:
+            return JSONResponse({"error": "not found"}, status_code=404)
+        _publish_relay_state(updated)
+        return JSONResponse({"ok": True, "session": updated})
+
+    async def export_relay(request: Request) -> JSONResponse:
+        principal, auth_err = _require_auth(
+            request, scope="relay", check_csrf=True, require_explicit_header=True
+        )
+        if auth_err is not None:
+            return auth_err
+        assert principal is not None
+        sid = str(request.path_params.get("session_id") or "")
         sess = store.get_chat_session(sid)
         if sess is None:
             return JSONResponse({"error": "not found"}, status_code=404)
+        if sess.get("relay_paused") and principal.get("kind") == "bearer":
+            reason = str(sess.get("relay_pause_reason") or "operator paused")
+            return JSONResponse({"error": f"relay is paused: {reason}"}, status_code=409)
         if not (sess.get("project_root") or "").strip():
             return JSONResponse({"error": "session is unbound"}, status_code=400)
         body = await _read_json_object(request, allow_empty=True)
@@ -1487,9 +1719,36 @@ def create_app(
         if not ok:
             return JSONResponse({"error": reason}, status_code=409)
         xml_text = "\n\n".join(block["xml"] for block in classification["xml_blocks"])
+        if classification.get("kind") == "HANDS_HOTFIX" and sess.get("relay_mode") == "auto":
+            fingerprint = hashlib.sha256(xml_text.encode("utf-8")).hexdigest()[:16]
+            loop_res = store.record_hotfix_round(sid, fingerprint)
+            if loop_res and loop_res.get("halted"):
+                _publish_relay_state(loop_res)
+                hub.publish(
+                    "relay_gate",
+                    {
+                        "session_id": sid,
+                        "gate_label": loop_res.get("reason") or "",
+                        "project_slug": sess.get("project_slug") or "",
+                    },
+                )
+                _schedule_telegram_ping(
+                    loop_res,
+                    "AUTO_LOOP_HALTED",
+                    str(loop_res.get("reason") or "Auto loop halted"),
+                )
+                return JSONResponse(
+                    {
+                        "error": loop_res.get("reason"),
+                        "relay_paused": True,
+                        "auto_hotfix_rounds": loop_res.get("rounds"),
+                    },
+                    status_code=409,
+                )
         handoff_id = f"hoff_{uuid.uuid4().hex[:12]}"
         try:
-            delivered = delivery.deliver(
+            delivered = await asyncio.to_thread(
+                delivery.deliver,
                 project_root=Path(str(sess["project_root"])),
                 handoff_id=handoff_id,
                 xml_text=xml_text,
@@ -1497,6 +1756,8 @@ def create_app(
                     "session_id": sid,
                     "message_id": target["message_id"],
                     "kind": classification.get("kind"),
+                    "hands_target": sess.get("hands_target") or {},
+                    "project_slug": sess.get("project_slug") or "",
                 },
             )
         except PermissionError as exc:
@@ -1508,9 +1769,10 @@ def create_app(
             message_id=str(target["message_id"]),
             project_root=str(sess["project_root"]),
             kind=str(classification.get("kind") or ""),
-            status="exported",
+            status="delivered" if delivered.get("tmux_delivered") else "exported",
             inbox_path=str(delivered.get("inbox_path") or ""),
             approved_by_message_id=str(approved_by or ""),
+            error=str(delivered.get("tmux_warning") or ""),
             handoff_id=handoff_id,
         )
         return JSONResponse(
@@ -1519,6 +1781,11 @@ def create_app(
                 "handoff": handoff,
                 "inbox_relpath": delivered.get("inbox_relpath"),
                 "trigger_text": delivered.get("trigger_text"),
+                "delivery_mode": delivered.get("delivery_mode") or "inbox",
+                "tmux_delivered": bool(delivered.get("tmux_delivered")),
+                "tmux_target": delivered.get("tmux_target") or "",
+                "tmux_warning": delivered.get("tmux_warning") or "",
+                "spawned": bool(delivered.get("spawned")),
             }
         )

@@ -1543,19 +1810,52 @@ def create_app(
         if existing is None or existing.get("session_id") != sid:
             return JSONResponse({"error": "not found"}, status_code=404)
         updated = store.ack_relay_handoff(handoff_id, status=status, error=error)
-        return JSONResponse({"ok": True, "handoff": updated})
+        sess = store.get_chat_session(sid) or {}
+        spin_detected = False
+        spin_reason = ""
+        if "diff_hash" in body and body.get("diff_hash") is not None:
+            diff_hash = body.get("diff_hash")
+            if not isinstance(diff_hash, str) or not diff_hash.strip() or len(diff_hash) > 128:
+                return JSONResponse({"error": "invalid diff_hash"}, status_code=400)
+            spin_res = store.record_diff_hash(sid, diff_hash)
+            if spin_res is None:
+                return JSONResponse({"error": "not found"}, status_code=404)
+            spin_detected = bool(spin_res.get("spin_detected"))
+            spin_reason = str(spin_res.get("reason") or "")
+            sess = spin_res
+            if spin_detected:
+                _publish_relay_state(spin_res)
+                hub.publish(
+                    "relay_gate",
+                    {
+                        "session_id": sid,
+                        "gate_label": spin_reason,
+                        "project_slug": spin_res.get("project_slug") or "",
+                    },
+                )
+                _schedule_telegram_ping(spin_res, "LOOP_SPIN_DETECTED", spin_reason)
+        payload: dict[str, Any] = {
+            "ok": True,
+            "handoff": updated,
+            "spin_detected": spin_detected,
+            "relay_paused": bool(sess.get("relay_paused")),
+        }
+        if spin_detected:
+            payload["reason"] = spin_reason
+        return JSONResponse(payload)

     @asynccontextmanager
     async def lifespan(_app: Starlette):
         try:
             yield
         finally:
-            tasks = list(active_turns.values())
+            tasks = list(active_turns.values()) + list(bg_tasks)
             for task in tasks:
                 task.cancel()
             if tasks:
                 await asyncio.gather(*tasks, return_exceptions=True)
             active_turns.clear()
+            bg_tasks.clear()
             await acp_bridge.shutdown()
             store.close()

@@ -1612,6 +1912,8 @@ def create_app(
                 methods=["POST"],
             ),
             Route("/api/sessions/{session_id}/relay/ack", ack_relay, methods=["POST"]),
+            Route("/api/sessions/{session_id}/relay/pause", pause_relay, methods=["POST"]),
+            Route("/api/sessions/{session_id}/relay/resume", resume_relay, methods=["POST"]),
             Route("/api/events", sse_events, methods=["GET"]),
             Route("/events", sse_events, methods=["GET"]),
         ],
@@ -1623,6 +1925,8 @@ def create_app(
     app.state.active_turns = active_turns
     app.state.audio_transcoder = transcoder
     app.state.delivery_port = delivery
+    app.state.telegram_notifier = notifier
+    app.state.bg_tasks = bg_tasks
     app.add_middleware(_SecurityHeadersMiddleware)
     return app

diff --git a/brain-viewer/static/index.html b/brain-viewer/static/index.html
index 0a2cd8a..95e24e2 100644
--- a/brain-viewer/static/index.html
+++ b/brain-viewer/static/index.html
@@ -30,8 +30,8 @@
       integrity="sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+"
       crossorigin="anonymous"
     />
-    <link rel="stylesheet" href="/composer/theme.css?v=18" />
-    <link rel="stylesheet" href="/static/viewer.css?v=18" />
+    <link rel="stylesheet" href="/composer/theme.css?v=19" />
+    <link rel="stylesheet" href="/static/viewer.css?v=19" />
   </head>
   <body>
     <main class="app-root">
@@ -360,6 +360,19 @@
           >
             <span id="relay-project-badge" class="relay-project-badge">Manual · Unbound</span>
             <span id="relay-gate-badge" class="relay-gate-badge" hidden></span>
+            <span id="relay-paused-badge" class="relay-paused-badge" hidden>Paused</span>
+            <button
+              type="button"
+              id="btn-relay-pause"
+              class="btn btn-sm header-btn btn-icon-only"
+              title="Pause relay"
+              aria-label="Pause relay"
+              aria-pressed="false"
+              hidden
+            >
+              <i class="bi bi-pause-circle" aria-hidden="true"></i>
+              <span class="sr-only">Pause relay</span>
+            </button>
           </div>
           <div
             id="notify-popover"
@@ -415,8 +428,15 @@
               <option value="assisted">assisted</option>
               <option value="auto">auto</option>
             </select>
+            <label for="relay-driver-select">Delivery driver</label>
+            <select id="relay-driver-select">
+              <option value="inbox">Inbox file only</option>
+              <option value="tmux">Inbox + tmux pointer</option>
+            </select>
             <label for="relay-tmux-session">tmux session</label>
             <input id="relay-tmux-session" type="text" autocomplete="off" spellcheck="false" />
+            <label for="relay-tmux-window">tmux window</label>
+            <input id="relay-tmux-window" type="text" value="hands" autocomplete="off" spellcheck="false" />
             <label for="relay-hands-cli">Hands CLI</label>
             <select id="relay-hands-cli">
               <option value="">(default)</option>
@@ -736,14 +756,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=18"></script>
-    <script src="/static/safe-markdown.js?v=18"></script>
-    <script src="/static/segmenter.js?v=18"></script>
+    <script src="/composer/openui-preview.js?v=19"></script>
+    <script src="/static/safe-markdown.js?v=19"></script>
+    <script src="/static/segmenter.js?v=19"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=18"></script>
+    <script src="/static/viewer.js?v=19"></script>
   </body>
 </html>
diff --git a/brain-viewer/static/viewer.css b/brain-viewer/static/viewer.css
index 4fc56bd..adbebfa 100644
--- a/brain-viewer/static/viewer.css
+++ b/brain-viewer/static/viewer.css
@@ -1717,6 +1717,7 @@ a:focus-visible {
   .notify-toggle,
   #btn-notify-settings,
   #btn-relay-settings,
+  #btn-relay-pause,
   .btn-relay-export {
     min-height: 44px;
     min-width: 44px;
@@ -1735,7 +1736,8 @@ a:focus-visible {
 }

 .relay-project-badge,
-.relay-gate-badge {
+.relay-gate-badge,
+.relay-paused-badge {
   background: var(--gd-surface, #141a23);
   border: 1px solid var(--gd-border, #263141);
   border-radius: 999px;
@@ -1745,6 +1747,32 @@ a:focus-visible {
   padding: 0.12rem 0.55rem;
 }

+.relay-paused-badge {
+  background: var(--gd-raised, #1b2430);
+  border-color: var(--gd-warning, #fbbf24);
+  color: var(--gd-warning, #fbbf24);
+}
+
+.relay-paused-badge[hidden],
+#btn-relay-pause[hidden] {
+  display: none;
+}
+
+#btn-relay-pause {
+  min-height: 32px;
+  min-width: 32px;
+}
+
+#btn-relay-pause:focus-visible {
+  outline: 2px solid var(--gd-accent, #5eead4);
+  outline-offset: 2px;
+}
+
+#btn-relay-pause[aria-pressed="true"] {
+  border-color: var(--gd-danger, #f87171);
+  color: var(--gd-danger, #f87171);
+}
+
 .relay-project-badge.is-active {
   border-color: var(--gd-info, #7dd3fc);
   color: var(--gd-accent, #5eead4);
diff --git a/brain-viewer/static/viewer.js b/brain-viewer/static/viewer.js
index 9b02a89..df53fcc 100644
--- a/brain-viewer/static/viewer.js
+++ b/brain-viewer/static/viewer.js
@@ -86,9 +86,13 @@
   var relayStatusBarEl = document.getElementById("relay-status-bar");
   var relayProjectBadgeEl = document.getElementById("relay-project-badge");
   var relayGateBadgeEl = document.getElementById("relay-gate-badge");
+  var relayPausedBadgeEl = document.getElementById("relay-paused-badge");
+  var btnRelayPauseEl = document.getElementById("btn-relay-pause");
   var relayProjectRootEl = document.getElementById("relay-project-root");
   var relayModeSelectEl = document.getElementById("relay-mode-select");
+  var relayDriverSelectEl = document.getElementById("relay-driver-select");
   var relayTmuxSessionEl = document.getElementById("relay-tmux-session");
+  var relayTmuxWindowEl = document.getElementById("relay-tmux-window");
   var relayHandsCliEl = document.getElementById("relay-hands-cli");
   var relayAutoSpawnEl = document.getElementById("relay-auto-spawn");
   var relayTelegramPingEl = document.getElementById("relay-telegram-ping");
@@ -769,6 +773,7 @@
   var activeRelaySession = null;
   var activeRelayGate = null;
   var relayExportBusy = false;
+  var relayPauseBusy = false;

   /** Close the Project & Relay popover and wipe a one-time minted token. */
   function closeRelayPopover() {
@@ -800,7 +805,10 @@
     var target = sess.hands_target || {};
     if (relayProjectRootEl) relayProjectRootEl.value = sess.project_root || "";
     if (relayModeSelectEl) relayModeSelectEl.value = sess.relay_mode || "manual";
+    // Driver and window stay operator-controlled; missing values fall back to inbox/hands.
+    if (relayDriverSelectEl) relayDriverSelectEl.value = target.driver === "tmux" ? "tmux" : "inbox";
     if (relayTmuxSessionEl) relayTmuxSessionEl.value = target.tmux_session || "";
+    if (relayTmuxWindowEl) relayTmuxWindowEl.value = target.tmux_window || "hands";
     if (relayHandsCliEl) relayHandsCliEl.value = target.hands_cli || "";
     if (relayAutoSpawnEl) relayAutoSpawnEl.checked = Boolean(target.auto_spawn);
     if (relayTelegramPingEl) relayTelegramPingEl.checked = Boolean(target.telegram_ping);
@@ -845,9 +853,88 @@
       relayGateBadgeEl.textContent = gateLabel;
       relayGateBadgeEl.hidden = !gateLabel;
     }
+    // Pause badge and toggle use textContent / aria only so Brain labels cannot inject HTML.
+    var paused = Boolean(sess.relay_paused);
+    if (relayPausedBadgeEl) {
+      var pauseReason = String(sess.relay_pause_reason || "");
+      relayPausedBadgeEl.textContent = pauseReason ? "Paused · " + pauseReason : "Paused";
+      relayPausedBadgeEl.hidden = !paused;
+    }
+    if (btnRelayPauseEl) {
+      btnRelayPauseEl.hidden = !bound;
+      btnRelayPauseEl.setAttribute("aria-pressed", paused ? "true" : "false");
+      setButtonIcon(
+        btnRelayPauseEl,
+        paused ? "bi-play-circle" : "bi-pause-circle",
+        paused ? "Resume relay" : "Pause relay",
+        {
+          title: paused ? "Resume relay" : "Pause relay",
+          ariaLabel: paused ? "Resume relay" : "Pause relay",
+        }
+      );
+    }
     if (relayStatusBarEl) relayStatusBarEl.hidden = false;
   }

+  /**
+   * Toggle the operator pause kill switch for the active bound session.
+   * Resume sends reset_loop so a halted auto-loop can continue after review.
+   */
+  function toggleRelayPause() {
+    if (!activeSessionId || relayPauseBusy) return;
+    var paused = Boolean(activeRelaySession && activeRelaySession.relay_paused);
+    var path = paused ? "/relay/resume" : "/relay/pause";
+    var payload = paused ? { reset_loop: true } : {};
+    // Bind the response to the session that started the request.
+    var targetSessionId = activeSessionId;
+    relayPauseBusy = true;
+    if (btnRelayPauseEl) {
+      btnRelayPauseEl.disabled = true;
+      btnRelayPauseEl.setAttribute("aria-busy", "true");
+    }
+    function clearRelayPauseBusy() {
+      relayPauseBusy = false;
+      if (btnRelayPauseEl) {
+        btnRelayPauseEl.disabled = false;
+        btnRelayPauseEl.setAttribute("aria-busy", "false");
+      }
+    }
+    fetchWithTimeout("/api/sessions/" + encodeURIComponent(targetSessionId) + path, {
+      method: "POST",
+      credentials: "same-origin",
+      headers: { "Content-Type": "application/json", "X-Requested-With": "brain-viewer" },
+      body: JSON.stringify(payload),
+    })
+      .then(parseJsonResponse)
+      .then(function (res) {
+        clearRelayPauseBusy();
+        if (!res) return;
+        if (!res.ok || !res.data.session) {
+          if (activeSessionId === targetSessionId) {
+            var reason = (res.data && res.data.error) || "Failed to update relay pause";
+            setRelayError(reason);
+            announceA11y(reason);
+          }
+          return;
+        }
+        // Keep the in-memory session list current even if the operator switched chats.
+        sessions = sessions.map(function (s) {
+          return s.session_id === res.data.session.session_id ? res.data.session : s;
+        });
+        if (activeSessionId !== targetSessionId) return;
+        activeRelaySession = res.data.session;
+        setRelayError("");
+        renderRelayStrip(res.data.session, activeRelayGate, false);
+        announceA11y(res.data.session.relay_paused ? "Relay paused" : "Relay resumed");
+      })
+      .catch(function () {
+        clearRelayPauseBusy();
+        if (activeSessionId !== targetSessionId) return;
+        setRelayError("Failed to update relay pause");
+        announceA11y("Failed to update relay pause");
+      });
+  }
+
   /**
    * Export one assistant Hands XML card into the bound project inbox.
    * Success copies the one-line trigger pointer. Failures stay inline.
@@ -857,6 +944,8 @@
     if (relayExportBusy) return;
     var messageId = msg.message_id || "";
     if (!messageId) return;
+    // Capture the session that started the export so a later switch cannot paint a stale error.
+    var targetSessionId = activeSessionId;
     relayExportBusy = true;
     renderRelayStrip(activeRelaySession, activeRelayGate, true);
     if (exportBtn) {
@@ -865,7 +954,7 @@
         exportBtn.setAttribute("aria-busy", "true");
       }
     }
-    fetchWithTimeout("/api/sessions/" + encodeURIComponent(activeSessionId) + "/relay/export", {
+    fetchWithTimeout("/api/sessions/" + encodeURIComponent(targetSessionId) + "/relay/export", {
       method: "POST",
       credentials: "same-origin",
       headers: { "Content-Type": "application/json", "X-Requested-With": "brain-viewer" },
@@ -874,6 +963,8 @@
       .then(parseJsonResponse)
       .then(function (res) {
         relayExportBusy = false;
+        // Ignore UI mutations when the operator already switched away from the exporting session.
+        if (activeSessionId !== targetSessionId) return;
         renderRelayStrip(activeRelaySession, activeRelayGate, false);
         if (!res) return;
         if (!res.ok) {
@@ -888,6 +979,7 @@
           return;
         }
         var trigger = String((res.data && res.data.trigger_text) || "");
+        var warning = String((res.data && res.data.tmux_warning) || "");
         if (exportBtn) {
           setButtonIcon(exportBtn, "bi-check2", "Exported", {
             title: "Exported",
@@ -900,11 +992,13 @@
         if (trigger) {
           copyTextToClipboard(trigger).catch(function () {});
         }
-        announceA11y("Exported");
-        setRelayError("");
+        announceA11y(warning ? "Exported with tmux fallback" : "Exported");
+        // Inbox fallback still copies the trigger, then surfaces the tmux warning inline.
+        setRelayError(warning);
       })
       .catch(function () {
         relayExportBusy = false;
+        if (activeSessionId !== targetSessionId) return;
         renderRelayStrip(activeRelaySession, activeRelayGate, false);
         setRelayError("Export failed");
         announceA11y("Export failed");
@@ -956,7 +1050,13 @@

   /** Bind the Project & Relay popover controls. Missing DOM ids are ignored. */
   function installBrainRelayUi() {
-    closeRelayPopover({ wipeToken: true });
+    closeRelayPopover();
+    if (btnRelayPauseEl) {
+      btnRelayPauseEl.addEventListener("click", function (evt) {
+        if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
+        toggleRelayPause();
+      });
+    }
     if (btnRelaySettingsEl) {
       btnRelaySettingsEl.addEventListener("click", function (evt) {
         if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
@@ -967,10 +1067,12 @@
       btnRelaySaveEl.addEventListener("click", function () {
         var root = relayProjectRootEl ? String(relayProjectRootEl.value || "").trim() : "";
         var mode = relayModeSelectEl ? String(relayModeSelectEl.value || "manual") : "manual";
+        var driver = relayDriverSelectEl && relayDriverSelectEl.value === "tmux" ? "tmux" : "inbox";
+        var windowName = relayTmuxWindowEl ? String(relayTmuxWindowEl.value || "").trim() : "";
         var target = {
-          driver: "inbox",
+          driver: driver,
           tmux_session: relayTmuxSessionEl ? String(relayTmuxSessionEl.value || "").trim() : "",
-          tmux_window: "hands",
+          tmux_window: windowName || "hands",
           hands_cli: relayHandsCliEl ? String(relayHandsCliEl.value || "") : "",
           auto_spawn: Boolean(relayAutoSpawnEl && relayAutoSpawnEl.checked),
           telegram_ping: Boolean(relayTelegramPingEl && relayTelegramPingEl.checked),
@@ -1458,7 +1560,7 @@
     pendingComments = [];
     cancelSessionPin();
     closeNotifyPopover();
-    closeRelayPopover({ wipeToken: true });
+    closeRelayPopover();
     activeRelaySession = null;
     activeRelayGate = null;
     renderRelayStrip(null, null, false);
@@ -3328,6 +3430,33 @@
       if (data.gate_label) announceA11y(String(data.gate_label));
       deliverTurnNotification("relay_gate", data);
     });
+    es.addEventListener("relay_state", function (evt) {
+      var data = safeJsonParse(evt.data);
+      if (!data || data.session_id !== activeSessionId) return;
+      var next = data.session || data;
+      if (next && next.session_id) {
+        activeRelaySession = next;
+        sessions = sessions.map(function (s) {
+          return s.session_id === next.session_id ? Object.assign({}, s, next) : s;
+        });
+      }
+      renderRelayStrip(activeRelaySession, activeRelayGate, false);
+      announceA11y(next && next.relay_paused ? "Relay paused" : "Relay state updated");
+    });
+    es.addEventListener("relay_handoff", function (evt) {
+      var data = safeJsonParse(evt.data);
+      if (!data || data.session_id !== activeSessionId) return;
+      if (data.tmux_delivered) {
+        setRelayError("");
+        announceA11y("Delivered to tmux");
+        return;
+      }
+      // Fallback warnings stay inline and never hide the manual XML export controls.
+      if (data.tmux_warning) {
+        setRelayError(String(data.tmux_warning));
+        announceA11y(String(data.tmux_warning));
+      }
+    });
     es.addEventListener("turn_error", function (evt) {
       var data = safeJsonParse(evt.data);
       if (!data || data.session_id !== activeSessionId) return;
diff --git a/brain-viewer/store.py b/brain-viewer/store.py
index feb525b..eb50801 100644
--- a/brain-viewer/store.py
+++ b/brain-viewer/store.py
@@ -1,5 +1,5 @@
 # Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
-"""SQLite WAL store for ACP Brain chat sessions, messages, paste metadata, and auth sessions."""
+"""SQLite WAL store for ACP Brain chat sessions, messages, paste metadata, auth, and relay loop state."""

 from __future__ import annotations

@@ -14,6 +14,30 @@ from clock import Clock, SystemClock

 MAX_SQLITE_INT = (1 << 63) - 1
 LAST_USED_THROTTLE_MS = 60_000
+MAX_DIFF_HASH_HISTORY = 6
+
+
+def _parse_hash_list(raw: object) -> list[str]:
+    """Parse a JSON hash history into a list of non-empty strings."""
+    try:
+        parsed = json.loads(raw or "[]")
+    except (TypeError, ValueError, json.JSONDecodeError):
+        return []
+    if not isinstance(parsed, list):
+        return []
+    out: list[str] = []
+    for item in parsed:
+        if isinstance(item, str) and item:
+            out.append(item)
+    return out
+
+
+def _trailing_identical(items: list[str], count: int) -> bool:
+    """Return True when the last ``count`` hashes are identical and non-empty."""
+    if count <= 0 or len(items) < count:
+        return False
+    tail = items[-count:]
+    return bool(tail[0]) and len(set(tail)) == 1


 class ProjectBindingConflictError(ValueError):
@@ -43,6 +67,10 @@ CREATE TABLE IF NOT EXISTS chat_sessions (
     project_slug TEXT NOT NULL DEFAULT '',
     relay_mode TEXT NOT NULL DEFAULT 'manual',
     hands_target_json TEXT NOT NULL DEFAULT '{}',
+    relay_paused INTEGER NOT NULL DEFAULT 0,
+    relay_pause_reason TEXT NOT NULL DEFAULT '',
+    auto_hotfix_rounds INTEGER NOT NULL DEFAULT 0,
+    last_diff_hashes_json TEXT NOT NULL DEFAULT '[]',
     created_at INTEGER NOT NULL,
     updated_at INTEGER NOT NULL
 );
@@ -166,6 +194,23 @@ class ViewerStore:
                 self._conn.execute(
                     "ALTER TABLE chat_sessions ADD COLUMN hands_target_json TEXT NOT NULL DEFAULT '{}'"
                 )
+            # Schema v3 pause and loop columns are additive and default closed.
+            if "relay_paused" not in cols:
+                self._conn.execute(
+                    "ALTER TABLE chat_sessions ADD COLUMN relay_paused INTEGER NOT NULL DEFAULT 0"
+                )
+            if "relay_pause_reason" not in cols:
+                self._conn.execute(
+                    "ALTER TABLE chat_sessions ADD COLUMN relay_pause_reason TEXT NOT NULL DEFAULT ''"
+                )
+            if "auto_hotfix_rounds" not in cols:
+                self._conn.execute(
+                    "ALTER TABLE chat_sessions ADD COLUMN auto_hotfix_rounds INTEGER NOT NULL DEFAULT 0"
+                )
+            if "last_diff_hashes_json" not in cols:
+                self._conn.execute(
+                    "ALTER TABLE chat_sessions ADD COLUMN last_diff_hashes_json TEXT NOT NULL DEFAULT '[]'"
+                )
             msg_cols = {
                 row["name"]
                 for row in self._conn.execute("PRAGMA table_info(chat_messages)").fetchall()
@@ -253,6 +298,16 @@ class ViewerStore:
             "hands_target": json.loads(
                 (row["hands_target_json"] if "hands_target_json" in row.keys() else "{}") or "{}"
             ),
+            "relay_paused": bool(row["relay_paused"]) if "relay_paused" in row.keys() else False,
+            "relay_pause_reason": (
+                str(row["relay_pause_reason"] or "") if "relay_pause_reason" in row.keys() else ""
+            ),
+            "auto_hotfix_rounds": (
+                int(row["auto_hotfix_rounds"] or 0) if "auto_hotfix_rounds" in row.keys() else 0
+            ),
+            "last_diff_hashes": _parse_hash_list(
+                row["last_diff_hashes_json"] if "last_diff_hashes_json" in row.keys() else "[]"
+            ),
             "created_at": row["created_at"],
             "updated_at": row["updated_at"],
         }
@@ -398,12 +453,29 @@ class ViewerStore:
             else:
                 new_target = json.dumps(hands_target, ensure_ascii=False)
             # Empty project_root unbinds the session and resets relay defaults unless overridden.
+            new_paused = int(row["relay_paused"]) if "relay_paused" in row.keys() else 0
+            new_pause_reason = (
+                str(row["relay_pause_reason"] or "") if "relay_pause_reason" in row.keys() else ""
+            )
+            new_rounds = (
+                int(row["auto_hotfix_rounds"] or 0) if "auto_hotfix_rounds" in row.keys() else 0
+            )
+            new_hashes = (
+                str(row["last_diff_hashes_json"] or "[]")
+                if "last_diff_hashes_json" in row.keys()
+                else "[]"
+            )
             if project_root is not None and project_root == "":
                 new_root = ""
                 if project_slug is None:
                     new_slug = ""
                 if relay_mode is None:
                     new_mode = "manual"
+                # Unbind also clears the pause kill switch and auto-loop history.
+                new_paused = 0
+                new_pause_reason = ""
+                new_rounds = 0
+                new_hashes = "[]"
             elif new_root and new_archived == 0:
                 self._enforce_project_binding_locked(
                     session_id, new_root, force_rebind=force_rebind
@@ -414,7 +486,8 @@ class ViewerStore:
                 SET title = ?, acp_session_id = ?, config_options_json = ?,
                     selected_config_json = ?, meta_json = ?, pinned = ?, archived = ?,
                     project_root = ?, project_slug = ?, relay_mode = ?, hands_target_json = ?,
-                    updated_at = ?
+                    relay_paused = ?, relay_pause_reason = ?, auto_hotfix_rounds = ?,
+                    last_diff_hashes_json = ?, updated_at = ?
                 WHERE session_id = ?
                 """,
                 (
@@ -429,6 +502,10 @@ class ViewerStore:
                     new_slug,
                     new_mode,
                     new_target,
+                    new_paused,
+                    new_pause_reason,
+                    new_rounds,
+                    new_hashes,
                     new_updated,
                     session_id,
                 ),
@@ -887,6 +964,187 @@ class ViewerStore:
             ).fetchone()
         return dict(row) if row else None

+    def set_relay_paused(
+        self,
+        session_id: str,
+        paused: bool,
+        reason: str = "",
+        *,
+        reset_loop: bool = False,
+    ) -> dict[str, Any] | None:
+        """Atomically set or clear the relay pause kill switch."""
+        now = self._clock.now_epoch_ms()
+        with self._lock, self._conn:
+            row = self._conn.execute(
+                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
+            ).fetchone()
+            if row is None:
+                return None
+            # Resume clears the stored reason; pause keeps the operator or guard text.
+            next_reason = str(reason or "") if paused else ""
+            rounds = int(row["auto_hotfix_rounds"] or 0) if "auto_hotfix_rounds" in row.keys() else 0
+            hashes = (
+                str(row["last_diff_hashes_json"] or "[]")
+                if "last_diff_hashes_json" in row.keys()
+                else "[]"
+            )
+            if reset_loop:
+                rounds = 0
+                hashes = "[]"
+            self._conn.execute(
+                """
+                UPDATE chat_sessions
+                SET relay_paused = ?, relay_pause_reason = ?, auto_hotfix_rounds = ?,
+                    last_diff_hashes_json = ?, updated_at = ?
+                WHERE session_id = ?
+                """,
+                (1 if paused else 0, next_reason, rounds, hashes, now, session_id),
+            )
+            updated = self._conn.execute(
+                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
+            ).fetchone()
+        return self._row_to_session(updated) if updated else None
+
+    def reset_relay_loop(self, session_id: str) -> dict[str, Any] | None:
+        """Clear hotfix rounds and diff-hash history without changing pause state."""
+        now = self._clock.now_epoch_ms()
+        with self._lock, self._conn:
+            row = self._conn.execute(
+                "SELECT session_id FROM chat_sessions WHERE session_id = ?", (session_id,)
+            ).fetchone()
+            if row is None:
+                return None
+            self._conn.execute(
+                """
+                UPDATE chat_sessions
+                SET auto_hotfix_rounds = 0, last_diff_hashes_json = '[]', updated_at = ?
+                WHERE session_id = ?
+                """,
+                (now, session_id),
+            )
+            updated = self._conn.execute(
+                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
+            ).fetchone()
+        return self._row_to_session(updated) if updated else None
+
+    def record_hotfix_round(
+        self,
+        session_id: str,
+        fingerprint: str,
+        *,
+        max_rounds: int = 3,
+        spin_count: int = 3,
+    ) -> dict[str, Any] | None:
+        """Increment the auto-hotfix counter and pause when the round cap is exceeded.
+
+        ``last_diff_hashes_json`` stays owned by ``record_diff_hash`` so interleaved
+        hotfix exports cannot break consecutive ack diff-hash tracking. The allowed
+        auto loop is rounds 1..max_rounds; the next attempt pauses. ``fingerprint``
+        and ``spin_count`` are accepted for call-site symmetry with the diff-hash
+        guard; identical hotfix XML within the allowed rounds must still export.
+        """
+        _ = spin_count
+        _ = fingerprint
+        now = self._clock.now_epoch_ms()
+        with self._lock, self._conn:
+            row = self._conn.execute(
+                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
+            ).fetchone()
+            if row is None:
+                return None
+            current = int(row["auto_hotfix_rounds"] or 0) if "auto_hotfix_rounds" in row.keys() else 0
+            next_rounds = current + 1
+            halted = next_rounds > max(int(max_rounds), 0)
+            reason = ""
+            paused = int(row["relay_paused"] or 0) if "relay_paused" in row.keys() else 0
+            pause_reason = (
+                str(row["relay_pause_reason"] or "") if "relay_pause_reason" in row.keys() else ""
+            )
+            if halted:
+                reason = f"auto hotfix loop halted after {max_rounds} rounds"
+                paused = 1
+                pause_reason = reason
+            self._conn.execute(
+                """
+                UPDATE chat_sessions
+                SET auto_hotfix_rounds = ?, relay_paused = ?,
+                    relay_pause_reason = ?, updated_at = ?
+                WHERE session_id = ?
+                """,
+                (
+                    next_rounds,
+                    paused,
+                    pause_reason,
+                    now,
+                    session_id,
+                ),
+            )
+            updated = self._conn.execute(
+                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
+            ).fetchone()
+        session = self._row_to_session(updated) if updated else None
+        if session is None:
+            return None
+        return {
+            **session,
+            "halted": halted,
+            "reason": reason,
+            "rounds": next_rounds,
+        }
+
+    def record_diff_hash(
+        self,
+        session_id: str,
+        diff_hash: str,
+        *,
+        spin_count: int = 3,
+    ) -> dict[str, Any] | None:
+        """Append one diff hash and pause when the trailing hashes spin."""
+        now = self._clock.now_epoch_ms()
+        clean = str(diff_hash or "").strip()
+        with self._lock, self._conn:
+            row = self._conn.execute(
+                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
+            ).fetchone()
+            if row is None:
+                return None
+            hashes = _parse_hash_list(
+                row["last_diff_hashes_json"] if "last_diff_hashes_json" in row.keys() else "[]"
+            )
+            if clean:
+                hashes.append(clean)
+                hashes = hashes[-MAX_DIFF_HASH_HISTORY:]
+            spin = _trailing_identical(hashes, max(int(spin_count), 1))
+            paused = int(row["relay_paused"] or 0) if "relay_paused" in row.keys() else 0
+            pause_reason = (
+                str(row["relay_pause_reason"] or "") if "relay_pause_reason" in row.keys() else ""
+            )
+            reason = ""
+            if spin:
+                reason = "diff hash spin detected"
+                paused = 1
+                pause_reason = reason
+            self._conn.execute(
+                """
+                UPDATE chat_sessions
+                SET last_diff_hashes_json = ?, relay_paused = ?, relay_pause_reason = ?,
+                    updated_at = ?
+                WHERE session_id = ?
+                """,
+                (json.dumps(hashes, ensure_ascii=False), paused, pause_reason, now, session_id),
+            )
+            updated = self._conn.execute(
+                "SELECT * FROM chat_sessions WHERE session_id = ?", (session_id,)
+            ).fetchone()
+        session = self._row_to_session(updated) if updated else None
+        if session is None:
+            return None
+        return {
+            **session,
+            "spin_detected": spin,
+            "reason": reason,
+        }
+
     def create_relay_handoff(
         self,
         *,
diff --git a/brain-viewer/telegram_notifier.py b/brain-viewer/telegram_notifier.py
new file mode 100644
index 0000000..d18c535
--- /dev/null
+++ b/brain-viewer/telegram_notifier.py
@@ -0,0 +1,184 @@
+# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
+"""Opt-in privacy-safe Telegram Bot API Human-Gate notifier for brain-viewer.
+
+Sends compact HTML notifications (project slug + gate label only; zero raw
+prompts, diffs, code, or secrets) with per-(session_id, gate_kind) cooldown
+throttling. Uses a least-privilege Bot API token from env rather than
+personal/work Telethon user session credentials.
+"""
+
+from __future__ import annotations
+
+import html
+import os
+from typing import Any, Awaitable, Callable, Mapping, Protocol
+
+import httpx
+
+from clock import Clock, SystemClock
+
+DEFAULT_TELEGRAM_API_BASE = "https://api.telegram.org"
+DEFAULT_COOLDOWN_S = 30.0
+DEFAULT_TIMEOUT_S = 8.0
+MAX_GATE_HTML_CHARS = 512
+
+HttpPostFn = Callable[[str, dict[str, Any], float], Awaitable[tuple[int, str]]]
+
+
+class TelegramNotifierPort(Protocol):
+    """Outbound async port for opt-in Human-Gate Telegram alerts."""
+
+    async def notify_gate(
+        self,
+        *,
+        session_id: str,
+        project_slug: str,
+        gate_kind: str,
+        gate_label: str,
+    ) -> dict[str, Any]:
+        """Send one privacy-safe gate notification and return delivery metadata."""
+        ...
+
+
+def _escape_capped(raw: str, max_escaped: int) -> str:
+    """HTML-escape ``raw`` without exceeding ``max_escaped`` or splitting entities."""
+    out: list[str] = []
+    used = 0
+    for ch in raw:
+        piece = html.escape(ch, quote=False)
+        if used + len(piece) > max_escaped:
+            break
+        out.append(piece)
+        used += len(piece)
+    return "".join(out)
+
+
+def format_gate_html(project_slug: str, gate_label: str) -> str:
+    """Format a privacy-safe Telegram HTML ping compliant with telegram-suite rules.
+
+    Escapes ``&``, ``<``, ``>``, replaces U+200C ZWNJ with normal space, and
+    bounds escaped fields before wrapping in HTML tags so tags and entities are
+    never truncated while staying well under 512 chars.
+    """
+    raw_slug = (project_slug or "brain-chat").replace("\u200c", " ").strip()[:64]
+    raw_label = (gate_label or "Action required").replace("\u200c", " ").strip()[:160]
+    safe_slug = _escape_capped(raw_slug, 120)
+    safe_label = _escape_capped(raw_label, 240)
+    return (
+        f"<b>[Brain Relay]</b> <code>{safe_slug}</code>\n"
+        f"Gate: <b>{safe_label}</b>\n"
+        "Open Brain ACP Chat to review and respond."
+    )
+
+
+async def _default_http_post(
+    url: str, payload: dict[str, Any], timeout_s: float
+) -> tuple[int, str]:
+    """POST one JSON payload to the Telegram Bot API with a bounded timeout."""
+    async with httpx.AsyncClient(timeout=timeout_s) as client:
+        resp = await client.post(url, json=payload)
+        return int(resp.status_code), (resp.text or "")[:240]
+
+
+def _redact_token(text: str, token: str) -> str:
+    """Strip the raw Bot API token from any error string."""
+    if not token or not text:
+        return text
+    return text.replace(token, "[REDACTED_BOT_TOKEN]")
+
+
+class BotApiTelegramNotifier:
+    """Least-privilege Telegram Bot API Human-Gate notifier with cooldown dedup."""
+
+    def __init__(
+        self,
+        *,
+        clock: Clock | None = None,
+        env: Mapping[str, str] | None = None,
+        cooldown_s: float = DEFAULT_COOLDOWN_S,
+        timeout_s: float = DEFAULT_TIMEOUT_S,
+        api_base: str = DEFAULT_TELEGRAM_API_BASE,
+        http_post: HttpPostFn | None = None,
+    ) -> None:
+        """Wire clock, env snapshot, cooldown, timeout, and injectable HTTP post."""
+        self._clock = clock or SystemClock()
+        self._env = env
+        self._cooldown_ms = max(int(cooldown_s * 1000), 0)
+        self._timeout_s = max(float(timeout_s), 0.1)
+        self._api_base = (api_base or DEFAULT_TELEGRAM_API_BASE).rstrip("/")
+        self._http_post = http_post or _default_http_post
+        self._last_sent_ms: dict[tuple[str, str], int] = {}
+
+    def _read_config(self) -> tuple[str, str, int | None]:
+        """Read Bot API token, chat_id, and optional integer thread_id from env."""
+        environ = os.environ if self._env is None else self._env
+        token = (
+            environ.get("BRAIN_VIEWER_TELEGRAM_BOT_TOKEN")
+            or environ.get("TELEGRAM_BOT_TOKEN")
+            or ""
+        ).strip()
+        chat_id = (
+            environ.get("BRAIN_VIEWER_TELEGRAM_CHAT_ID")
+            or environ.get("TELEGRAM_CHAT_ID")
+            or ""
+        ).strip()
+        raw_thread = (
+            environ.get("BRAIN_VIEWER_TELEGRAM_THREAD_ID")
+            or environ.get("TELEGRAM_THREAD_ID")
+            or ""
+        ).strip()
+        thread_id: int | None = None
+        if raw_thread:
+            try:
+                parsed = int(raw_thread)
+                if parsed > 0:
+                    thread_id = parsed
+            except ValueError:
+                thread_id = None
+        return token, chat_id, thread_id
+
+    async def notify_gate(
+        self,
+        *,
+        session_id: str,
+        project_slug: str,
+        gate_kind: str,
+        gate_label: str,
+    ) -> dict[str, Any]:
+        """Send one HTML gate notification when configured and outside cooldown."""
+        token, chat_id, thread_id = self._read_config()
+        if not token or not chat_id:
+            return {"sent": False, "reason": "telegram_unconfigured"}
+
+        key = (str(session_id or ""), str(gate_kind or "HUMAN_GATE"))
+        now_ms = self._clock.now_epoch_ms()
+        last_ms = self._last_sent_ms.get(key)
+        if last_ms is not None and now_ms - last_ms < self._cooldown_ms:
+            return {"sent": False, "reason": "cooldown_active"}
+
+        payload: dict[str, Any] = {
+            "chat_id": chat_id,
+            "text": format_gate_html(project_slug, gate_label),
+            "parse_mode": "HTML",
+            "disable_web_page_preview": True,
+        }
+        if thread_id is not None:
+            payload["message_thread_id"] = thread_id
+
+        url = f"{self._api_base}/bot{token}/sendMessage"
+        # Stamp cooldown before the network call so a slow retry cannot double-send.
+        self._last_sent_ms[key] = now_ms
+        try:
+            status, body = await self._http_post(url, payload, self._timeout_s)
+        except Exception as exc:  # noqa: BLE001
+            return {
+                "sent": False,
+                "reason": _redact_token(f"telegram request failed: {exc}", token),
+            }
+        if 200 <= status < 300:
+            return {"sent": True, "status": status}
+        return {
+            "sent": False,
+            "status": status,
+            "reason": _redact_token(f"telegram HTTP {status}: {body}", token),
+        }
diff --git a/brain-viewer/tmux_delivery.py b/brain-viewer/tmux_delivery.py
new file mode 100644
index 0000000..04df672
--- /dev/null
+++ b/brain-viewer/tmux_delivery.py
@@ -0,0 +1,380 @@
+# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
+"""Safe 1-line tmux pointer delivery adapter on HandsDeliveryPort.
+
+Always writes the 0600 XML artifact via ``InboxFileDelivery`` first, then
+(only when ``hands_target.driver == "tmux"``) verifies the target tmux pane's
+command allowlist and canonical working directory before pasting a strictly
+validated 1-line inbox pointer via bracketed paste. Never sends raw XML to
+tmux, never invokes ``shell=True``, and degrades cleanly to ``inbox_fallback``
+on any tmux refusal or error.
+"""
+
+from __future__ import annotations
+
+import os
+from pathlib import Path
+import re
+import shutil
+import subprocess
+import time
+from typing import Any, Callable
+
+from relay import HandsDeliveryPort, InboxFileDelivery, validate_project_root
+
+# Strict single-line trigger pointer contract: zero newlines or shell metachars.
+TRIGGER_POINTER_RE = re.compile(
+    r"^Execute relay handoff tasks/\.relay/inbox/[A-Za-z0-9_.-]+\.xml$"
+)
+# Safe tmux session/window names: disallow leading '-' to prevent option injection.
+TMUX_SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9._-]{0,63}$")
+
+# Verified Hands CLI process names allowed to receive bracketed-paste pointers.
+SAFE_HANDS_COMMANDS: frozenset[str] = frozenset(
+    {"agent", "opencode", "cursor-agent", "grok", "gemini", "agy"}
+)
+# Node-wrapped CLIs (e.g. grok/gemini) are allowed only inside the dedicated window.
+NODE_COMMAND = "node"
+
+# Fixed static argv allowlist for lazy auto_spawn (never shell-interpolated).
+HANDS_CLI_ARGV: dict[str, tuple[str, ...]] = {
+    "oc-hands": ("opencode",),
+    "agy-hands": ("agy",),
+    "cursor-hands": ("cursor-agent",),
+    "grok-hands": ("grok",),
+    "gemini-hands": ("gemini",),
+}
+
+TmuxRunner = Callable[[list[str]], tuple[int, str, str]]
+
+
+def _default_tmux_runner(args: list[str]) -> tuple[int, str, str]:
+    """Run one tmux command with list argv and bounded timeout (never shell=True)."""
+    try:
+        proc = subprocess.run(
+            ["tmux", *args],
+            capture_output=True,
+            text=True,
+            timeout=10.0,
+            check=False,
+        )
+        return int(proc.returncode), proc.stdout or "", proc.stderr or ""
+    except (OSError, subprocess.TimeoutExpired) as exc:
+        return 1, "", str(exc)
+
+
+def _default_which(binary: str) -> str | None:
+    """Resolve an allowed CLI binary across PATH and standard user bin dirs."""
+    hit = shutil.which(binary)
+    if hit:
+        return hit
+    home = Path.home()
+    for base in (home / ".opencode" / "bin", home / ".local" / "bin"):
+        candidate = base / binary
+        if candidate.is_file() and os.access(candidate, os.X_OK):
+            return str(candidate)
+    return None
+
+
+def _derive_tmux_session(project_slug: str, project_root: Path) -> str:
+    """Derive a safe tmux session name from project_slug or directory basename."""
+    raw = (project_slug or "").split("@", 1)[0].strip() or project_root.name
+    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", raw).strip(".-")
+    if not cleaned:
+        cleaned = "hands"
+    if cleaned[0] == "-":
+        cleaned = "p" + cleaned
+    return cleaned[:64]
+
+
+def _pane_cwd_inside_root(pane_cwd: str, resolved_root: Path) -> bool:
+    """Return True iff canonical pane_cwd equals or is a child of resolved_root."""
+    if not pane_cwd or not pane_cwd.strip():
+        return False
+    try:
+        resolved_cwd = Path(pane_cwd.strip()).resolve(strict=True)
+    except OSError:
+        return False
+    return resolved_cwd == resolved_root or resolved_root in resolved_cwd.parents
+
+
+def _verify_pane(
+    pane: dict[str, str], *, resolved_root: Path, expected_window: str
+) -> tuple[bool, str]:
+    """Verify pane command allowlist and working directory before pasting."""
+    cmd = (pane.get("command") or "").strip().lower()
+    win = (pane.get("window") or "").strip()
+    cwd = (pane.get("cwd") or "").strip()
+    # node is accepted only inside the dedicated Hands window name.
+    cmd_ok = cmd in SAFE_HANDS_COMMANDS or (cmd == NODE_COMMAND and win == expected_window)
+    if not cmd_ok:
+        return (
+            False,
+            f"Refused tmux paste: pane command '{cmd or '<empty>'}' is not an allowed Hands CLI",
+        )
+    if not _pane_cwd_inside_root(cwd, resolved_root):
+        return (
+            False,
+            "Refused tmux paste: pane working directory is outside bound project_root",
+        )
+    return True, ""
+
+
+class SafeTmuxPointerDelivery:
+    """Compose InboxFileDelivery with verified 1-line tmux bracketed-paste delivery."""
+
+    def __init__(
+        self,
+        *,
+        inbox_delivery: HandsDeliveryPort | None = None,
+        tmux_runner: TmuxRunner | None = None,
+        which_fn: Callable[[str], str | None] | None = None,
+        monotonic_fn: Callable[[], float] = time.monotonic,
+        sleep_fn: Callable[[float], None] = time.sleep,
+        spawn_ready_timeout_s: float = 3.0,
+        spawn_poll_interval_s: float = 0.25,
+    ) -> None:
+        """Wire inbox delivery, tmux runner, binary lookup, and spawn poll clocks."""
+        self._inbox = inbox_delivery or InboxFileDelivery()
+        self._runner = tmux_runner or _default_tmux_runner
+        self._which = which_fn or _default_which
+        self._monotonic = monotonic_fn
+        self._sleep = sleep_fn
+        self._spawn_ready_timeout_s = max(float(spawn_ready_timeout_s), 0.0)
+        self._spawn_poll_interval_s = max(float(spawn_poll_interval_s), 0.01)
+
+    def _list_panes(self) -> tuple[list[dict[str, str]], str]:
+        """Return all live tmux panes, treating 'no server running' as empty list."""
+        rc, out, err = self._runner(
+            [
+                "list-panes",
+                "-a",
+                "-F",
+                "#{session_name}\t#{window_name}\t#{pane_id}\t#{pane_current_command}\t#{pane_current_path}",
+            ]
+        )
+        if rc != 0:
+            lower = err.lower()
+            # A missing tmux server is an empty pane list, not a hard crash.
+            if "no server running" in lower or "failed to connect" in lower or "can't find" in lower:
+                return [], err.strip()
+            return [], err.strip() or "tmux list-panes failed"
+        panes: list[dict[str, str]] = []
+        for raw_line in out.splitlines():
+            parts = raw_line.split("\t")
+            if len(parts) < 5:
+                continue
+            panes.append(
+                {
+                    "session": parts[0].strip(),
+                    "window": parts[1].strip(),
+                    "pane_id": parts[2].strip(),
+                    "command": parts[3].strip(),
+                    "cwd": parts[4].strip(),
+                }
+            )
+        return panes, ""
+
+    def _auto_spawn_pane(
+        self,
+        *,
+        tmux_session: str,
+        tmux_window: str,
+        resolved_root: Path,
+        hands_cli: str,
+    ) -> tuple[dict[str, str] | None, bool, str]:
+        """Lazily spawn a detached session/window running an allowlisted Hands CLI."""
+        argv = HANDS_CLI_ARGV.get((hands_cli or "").strip())
+        if not argv:
+            return None, False, "Select a Hands CLI to enable auto_spawn"
+        bin_path = self._which(argv[0])
+        if not bin_path:
+            return None, False, f"Hands CLI binary '{argv[0]}' not found on host"
+
+        rc_has, _, _ = self._runner(["has-session", "-t", f"={tmux_session}"])
+        # Missing session creates a detached session; an existing session gets a new window.
+        if rc_has != 0:
+            spawn_cmd = [
+                "new-session",
+                "-d",
+                "-s",
+                tmux_session,
+                "-n",
+                tmux_window,
+                "-c",
+                str(resolved_root),
+                "--",
+                bin_path,
+                *argv[1:],
+            ]
+        else:
+            spawn_cmd = [
+                "new-window",
+                "-d",
+                "-t",
+                f"={tmux_session}",
+                "-n",
+                tmux_window,
+                "-c",
+                str(resolved_root),
+                "--",
+                bin_path,
+                *argv[1:],
+            ]
+        rc_sp, _, err_sp = self._runner(spawn_cmd)
+        if rc_sp != 0:
+            return None, False, f"tmux auto_spawn failed: {(err_sp or '').strip()[:160]}"
+
+        deadline = self._monotonic() + self._spawn_ready_timeout_s
+        while True:
+            panes, _ = self._list_panes()
+            for pane in panes:
+                if pane["session"] == tmux_session and pane["window"] == tmux_window:
+                    ok, _ = _verify_pane(
+                        pane, resolved_root=resolved_root, expected_window=tmux_window
+                    )
+                    if ok:
+                        return pane, True, ""
+            remaining = deadline - self._monotonic()
+            if remaining <= 0.0:
+                break
+            self._sleep(min(self._spawn_poll_interval_s, remaining))
+        return (
+            None,
+            True,
+            f"Spawned {tmux_session}:{tmux_window}, but Hands CLI was not ready for paste",
+        )
+
+    def _fallback(
+        self, base: dict[str, Any], warning: str, *, spawned: bool = False
+    ) -> dict[str, Any]:
+        """Return an inbox_fallback result preserving the written 0600 file."""
+        return {
+            **base,
+            "delivery_mode": "inbox_fallback",
+            "tmux_delivered": False,
+            "tmux_target": "",
+            "tmux_warning": warning,
+            "spawned": spawned,
+        }
+
+    def deliver(
+        self,
+        *,
+        project_root: Path,
+        handoff_id: str,
+        xml_text: str,
+        metadata: dict[str, Any],
+    ) -> dict[str, Any]:
+        """Write 0600 inbox XML first, then optionally paste a verified 1-line pointer."""
+        # Inbox write always happens first so a tmux refusal still leaves the artifact.
+        base = self._inbox.deliver(
+            project_root=project_root,
+            handoff_id=handoff_id,
+            xml_text=xml_text,
+            metadata=metadata,
+        )
+        meta = metadata if isinstance(metadata, dict) else {}
+        hands_target = meta.get("hands_target")
+        if not isinstance(hands_target, dict) or hands_target.get("driver") != "tmux":
+            return {
+                **base,
+                "delivery_mode": "inbox",
+                "tmux_delivered": False,
+                "tmux_target": "",
+                "tmux_warning": "",
+                "spawned": False,
+            }
+
+        trigger_text = str(base.get("trigger_text") or "")
+        if not TRIGGER_POINTER_RE.fullmatch(trigger_text):
+            return self._fallback(base, "Refused unsafe relay trigger text")
+
+        resolved_root, root_err = validate_project_root(str(project_root))
+        if resolved_root is None:
+            return self._fallback(base, root_err or "invalid project_root")
+
+        raw_session = str(hands_target.get("tmux_session") or "").strip()
+        tmux_session = raw_session or _derive_tmux_session(
+            str(meta.get("project_slug") or ""), resolved_root
+        )
+        tmux_window = str(hands_target.get("tmux_window") or "hands").strip()
+        if not TMUX_SAFE_NAME_RE.fullmatch(tmux_session) or not TMUX_SAFE_NAME_RE.fullmatch(
+            tmux_window
+        ):
+            return self._fallback(base, "Invalid tmux session or window name")
+
+        panes, list_err = self._list_panes()
+        matching = [
+            p for p in panes if p["session"] == tmux_session and p["window"] == tmux_window
+        ]
+
+        target_pane: dict[str, str] | None = None
+        refusal_reason = ""
+        spawned = False
+
+        if matching:
+            # Never auto_spawn over an existing window; verify existing panes strictly.
+            for pane in matching:
+                ok, reason = _verify_pane(
+                    pane, resolved_root=resolved_root, expected_window=tmux_window
+                )
+                if ok:
+                    target_pane = pane
+                    break
+                if not refusal_reason:
+                    refusal_reason = reason
+            if target_pane is None:
+                return self._fallback(base, refusal_reason or "No verified Hands pane found")
+        elif hands_target.get("auto_spawn") is True:
+            target_pane, spawned, spawn_err = self._auto_spawn_pane(
+                tmux_session=tmux_session,
+                tmux_window=tmux_window,
+                resolved_root=resolved_root,
+                hands_cli=str(hands_target.get("hands_cli") or ""),
+            )
+            if target_pane is None:
+                return self._fallback(base, spawn_err, spawned=spawned)
+        else:
+            detail = (
+                f"tmux target {tmux_session}:{tmux_window} not found"
+                + (f" ({list_err})" if list_err else "")
+            )
+            return self._fallback(base, detail)
+
+        # Paste strictly the validated 1-line inbox pointer via bracketed paste.
+        buf_name = f"bv_relay_{re.sub(r'[^A-Za-z0-9_]', '_', handoff_id)[:48]}"
+        rc_set, _, err_set = self._runner(["set-buffer", "-b", buf_name, "--", trigger_text])
+        if rc_set != 0:
+            return self._fallback(
+                base,
+                f"tmux set-buffer failed: {(err_set or '').strip()[:160]}",
+                spawned=spawned,
+            )
+        rc_paste, _, err_paste = self._runner(
+            ["paste-buffer", "-p", "-d", "-b", buf_name, "-t", target_pane["pane_id"]]
+        )
+        if rc_paste != 0:
+            # paste-buffer -d deletes on success only; clean the named buffer on failure.
+            self._runner(["delete-buffer", "-b", buf_name])
+            return self._fallback(
+                base,
+                f"tmux paste-buffer failed: {(err_paste or '').strip()[:160]}",
+                spawned=spawned,
+            )
+        rc_enter, _, err_enter = self._runner(
+            ["send-keys", "-t", target_pane["pane_id"], "Enter"]
+        )
+        if rc_enter != 0:
+            return self._fallback(
+                base,
+                f"tmux send-keys Enter failed: {(err_enter or '').strip()[:160]}",
+                spawned=spawned,
+            )
+        return {
+            **base,
+            "delivery_mode": "tmux",
+            "tmux_delivered": True,
+            "tmux_target": f"{tmux_session}:{tmux_window} ({target_pane['pane_id']})",
+            "tmux_warning": "",
+            "spawned": spawned,
+        }
diff --git a/docs/brain-viewer.md b/docs/brain-viewer.md
index 1e9401e..454c976 100644
--- a/docs/brain-viewer.md
+++ b/docs/brain-viewer.md
@@ -37,9 +37,13 @@ systemctl --user enable --now brain-viewer.service
 - Bind a chat to an absolute worktree with `POST /api/sessions` or `PATCH /api/sessions/{id}` (`project_root`, optional `project_slug`, `relay_mode` `manual|assisted|auto`, `hands_target`, `force_rebind`). The root must exist, contain `tasks/`, and stay outside forbidden system directories. Empty `project_root` unbinds the session. A slug-only `PATCH` validates `project_slug` and returns `400` when the slug is invalid. A second active bind of the same canonical root returns `409` with `existing_session_id` unless `force_rebind` is true. Mutations on an archived session do not unbind or collide with the active owner of that root.
 - Resolve a bound session with `GET /api/projects` or `GET /api/projects/resolve?project_root=...`. Inspect relay state with `GET /api/sessions/{id}/relay`. Poll a finished turn with `GET /api/sessions/{id}/turns/{turn_id}` or one message with `GET /api/sessions/{id}/messages/{message_id}`.
 - `POST /api/sessions/{id}/prompt` returns `202` plus `turn_id`. SSE `done` includes a compact `classification` (`kind`, `handoff_kind`, `gate_required`, `gate_label`, `verdict`, `xml_count`, `xml_types`). Gate turns also publish `relay_gate`.
-- `POST /api/sessions/{id}/relay/export` writes Hands XML to `tasks/.relay/inbox/<handoff_id>.xml` and returns `trigger_text` (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`). `tasks/.relay/` is gitignored. Delivery refuses symlink path components and payloads over `1 MiB`.
+- `POST /api/sessions/{id}/relay/export` writes Hands XML to `tasks/.relay/inbox/<handoff_id>.xml` and returns `trigger_text` (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`). `tasks/.relay/` is gitignored. Delivery refuses symlink path components and payloads over `1 MiB`. `hands_target.driver` defaults to `inbox`. `driver="tmux"` still writes the inbox file, then pastes only that one-line pointer into a verified pane whose command is an allowlisted Hands CLI and whose cwd is inside `project_root`. `tmux_window` defaults to `hands`. `node` is accepted only inside that window. `auto_spawn` may start an allowlisted Hands CLI when the session or window is missing. Unsafe panes, paths, triggers, or tmux errors return `delivery_mode="inbox_fallback"` and keep the inbox file.
+- `POST /api/sessions/{id}/relay/pause` and `POST /api/sessions/{id}/relay/resume` require relay scope, same-origin CSRF, and `X-Requested-With: brain-viewer`. Both publish SSE `relay_state`. Pause makes Bearer export return `409` and suppresses Manager-turn auto-delivery. Resume accepts optional `reset_loop: true`. In `auto` mode, hotfix export rounds 1 through 3 succeed and round 4 pauses the session, publishes `relay_gate`, and returns `409`.
+- `POST /api/sessions/{id}/relay/ack` accepts optional `diff_hash` (non-empty, at most 128 chars). Three identical trailing hashes pause the session and publish `relay_state` plus `relay_gate`. Empty or longer hashes return `400`.
+- In `assisted` or `auto`, a finished Manager turn may auto-deliver eligible Hands XML after provenance checks. `sender="hands"` turns never auto-deliver. Paused sessions skip auto-delivery. Successful delivery publishes SSE `relay_handoff`.
+- Opt-in Telegram Human-Gate pings require `hands_target.telegram_ping=true` plus `BRAIN_VIEWER_TELEGRAM_BOT_TOKEN` and `BRAIN_VIEWER_TELEGRAM_CHAT_ID`. Optional `BRAIN_VIEWER_TELEGRAM_THREAD_ID` sets `message_thread_id`. Messages are HTML, omit prompts and diffs, and stay silent when unconfigured, cancelled, or inside the 30-second cooldown.
 - Provenance gates: discovery and hotfix XML export without a new approval. Implementation XML requires the latest preceding user turn after any prior implementation or closure XML to be Manager `approved`. Closure XML requires a `PO_REVIEW_PENDING` assistant turn and a later Manager `Approved for closure` or `Close task` turn after the most recent preceding implementation or closure XML, both strictly before the exported closure XML. A later closure XML cannot reuse an earlier task approval. Unapproved export returns `409`. Hands-sent approval literals do not satisfy the Manager gate.
-- `POST /api/sessions/{id}/relay/ack` records `acked` or `failed` for a handoff. The chat UI never auto-executes Hands XML.
+- `POST /api/sessions/{id}/relay/ack` records `acked` or `failed` for a handoff. The chat UI never auto-executes Hands XML. tmux paste sends only the inbox trigger pointer.

 ## Voice Recording & FFmpeg Transcoding

@@ -52,7 +56,7 @@ systemctl --user enable --now brain-viewer.service
 - **Focus Mode (`#btn-focus-mode`, `Alt+Shift+F`):** Collapses `#inbox-sidebar`, `.app-header`, and `#acp-meta-bar` via `.chat-workspace.focus-mode`, expands `.feed` and `.composer-box` to `980px`, persists the preference in `localStorage` (`bv_focus_mode`), and keeps the floating `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`) pinned at the top-end corner so controls are always reachable.
 - **Browser Fullscreen (`#btn-fullscreen-toggle`):** Pairs `.focus-mode` with `document.documentElement.requestFullscreen()` and syncs on `fullscreenchange`. If the Fullscreen API is unavailable or rejected, it falls back cleanly to CSS Focus Mode without throwing.
 - **Unified sidebar:** Desktop uses a `260px` collapsible sidebar (`#btn-sidebar-toggle`, persisted as `bv_sidebar_collapsed`); mobile (`<= 859px`) uses a slide-over drawer with backdrop.
-- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode; `Alt+Shift+L` toggles Light/Dark theme (`bv_theme`); `Ctrl/Cmd+K` focuses session search (expanding/opening the sidebar when needed). `Escape` unwinds strictly in order: inline rename -> `#selection-comment-popover` -> `#relay-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open sidebar row actions -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen. The compact `#relay-status-bar` under the header shows the bound project and any active gate (`Plan ready`, `Clarification needed`, `PO closure pending`). `#btn-relay-settings` opens `#relay-popover` to bind a project root, choose relay mode, and mint a loopback API token. Every close of `#relay-popover` wipes the one-time token field. `GET /api/sessions/{id}` returns `active_gate` so switching chats hydrates only that session's gate pill.
+- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode; `Alt+Shift+L` toggles Light/Dark theme (`bv_theme`); `Ctrl/Cmd+K` focuses session search (expanding/opening the sidebar when needed). `Escape` unwinds strictly in order: inline rename -> `#selection-comment-popover` -> `#relay-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open sidebar row actions -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen. The compact `#relay-status-bar` under the header shows the bound project, any active gate (`Plan ready`, `Clarification needed`, `PO closure pending`), `#relay-paused-badge`, and `#btn-relay-pause`. `#btn-relay-settings` opens `#relay-popover` to bind a project root, choose relay mode, delivery driver, tmux window, and mint a loopback API token. Every close of `#relay-popover` wipes the one-time token field. `GET /api/sessions/{id}` returns `active_gate` so switching chats hydrates only that session's gate pill.
 - **Composer Paste (`#btn-paste-clipboard`):** Reads `navigator.clipboard.readText()` and inserts at the caret only for the session that started the read. Text under `4096` UTF-8 bytes flashes `Pasted`. Text of `4096` UTF-8 bytes or more becomes a `Pasted file` chip and flashes `Attached`. An empty clipboard flashes `Empty`. A denied or missing clipboard API shows an error that names `Ctrl+V` and returns focus to `#chat-input`.
 - **Golden Phrases (`#btn-quick-phrases`, `#phrases-menu`):** Opens a curated insert-only menu. Clicking a phrase, including `Approved`, `Approved for closure`, and `Close task`, only fills `#chat-input`. Arrow keys, `Enter`, and `Tab` work while the trigger button is focused. Selection never submits the composer. The phrases menu and slash menu close each other.
 - **Swipe-to-Reveal & `⋯` Row Actions:** Each sidebar session row exposes a `⋯` (`.session-more-btn`) toggle and supports horizontal touch swipe-left (open) / swipe-right (close) with a vertical-scroll guard (`|dx| > |dy| * 1.2`) and single-open exclusivity.
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index b41c535..59104e2 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -983,10 +983,10 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert 'integrity="sha384-' in index_html
     assert 'crossorigin="anonymous"' in index_html
     assert "vendor/bootstrap.min.css" not in index_html
-    assert "?v=18" in index_html
-    assert "/composer/theme.css?v=18" in index_html
-    assert "/static/viewer.css?v=18" in index_html
-    assert "/static/viewer.js?v=18" in index_html
+    assert "?v=19" in index_html
+    assert "/composer/theme.css?v=19" in index_html
+    assert "/static/viewer.css?v=19" in index_html
+    assert "/static/viewer.js?v=19" in index_html
     assert 'id="btn-notify-settings"' in index_html
     assert 'id="notify-popover"' in index_html
     notify_btn = index_html.split('id="btn-notify-settings"', 1)[1].split("</button>", 1)[0]
@@ -5294,7 +5294,7 @@ def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
     node = shutil.which("node")
     assert node, "node required"
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
-    assert "?v=18" in index_html
+    assert "?v=19" in index_html
     assert 'id="btn-paste-clipboard"' in index_html
     assert 'id="btn-quick-phrases"' in index_html
     assert 'id="phrases-menu"' in index_html
diff --git a/tests/test_brain_viewer_relay_delivery.py b/tests/test_brain_viewer_relay_delivery.py
new file mode 100644
index 0000000..cf7b557
--- /dev/null
+++ b/tests/test_brain_viewer_relay_delivery.py
@@ -0,0 +1,1381 @@
+# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
+"""4-category matrix for safe tmux pointer delivery, auto-loop pause, and Telegram gates."""
+
+from __future__ import annotations
+
+import asyncio
+import json
+import os
+import shutil
+import sqlite3
+import subprocess
+import sys
+import threading
+import time
+from pathlib import Path
+
+import pytest
+from starlette.testclient import TestClient
+
+ROOT = Path(__file__).resolve().parent.parent
+VIEWER_DIR = ROOT / "brain-viewer"
+STATIC = VIEWER_DIR / "static"
+TESTS_DIR = Path(__file__).resolve().parent
+
+if str(VIEWER_DIR) not in sys.path:
+    sys.path.insert(0, str(VIEWER_DIR))
+if str(TESTS_DIR) not in sys.path:
+    sys.path.insert(0, str(TESTS_DIR))
+
+IMPL_XML = (
+    "<hands_implementation_task>\n"
+    "<execution_phase>wire delivery</execution_phase>\n"
+    "</hands_implementation_task>"
+)
+HOTFIX_XML = (
+    "VERDICT: QA_REJECTED\n"
+    "```xml\n"
+    "<hands_implementation_task>\n"
+    "<execution_phase>hotfix</execution_phase>\n"
+    "</hands_implementation_task>\n"
+    "```\n"
+)
+
+
+class FakeInbox:
+    """Inbox stub that can return an unsafe trigger pointer."""
+
+    def __init__(self, trigger_text: str) -> None:
+        self.trigger_text = trigger_text
+        self.calls = 0
+
+    def deliver(self, *, project_root, handoff_id, xml_text, metadata):
+        self.calls += 1
+        inbox = Path(project_root) / "tasks" / ".relay" / "inbox" / f"{handoff_id}.xml"
+        inbox.parent.mkdir(parents=True, exist_ok=True)
+        inbox.write_text(xml_text, encoding="utf-8")
+        os.chmod(inbox, 0o600)
+        return {
+            "inbox_path": str(inbox),
+            "inbox_relpath": f"tasks/.relay/inbox/{handoff_id}.xml",
+            "trigger_text": self.trigger_text,
+            "bytes": len(xml_text.encode("utf-8")),
+        }
+
+
+class FakeTmux:
+    """Scripted tmux runner. Records argv and never touches a live tmux server."""
+
+    def __init__(self) -> None:
+        self.calls: list[list[str]] = []
+        self.panes: list[dict[str, str]] = []
+        self.has_session = False
+        self.fail: dict[str, tuple[int, str]] = {}
+        self.spawn_command = "opencode"
+        self.spawn_cwd = ""
+        self.ready_after_lists = 0
+        self._lists = 0
+
+    def __call__(self, args: list[str]) -> tuple[int, str, str]:
+        self.calls.append(list(args))
+        verb = args[0] if args else ""
+        if verb in self.fail:
+            rc, err = self.fail[verb]
+            return rc, "", err
+        if verb == "list-panes":
+            self._lists += 1
+            if self.ready_after_lists and self._lists <= self.ready_after_lists:
+                return 0, "", ""
+            lines = []
+            for pane in self.panes:
+                lines.append(
+                    "\t".join(
+                        [
+                            pane["session"],
+                            pane["window"],
+                            pane["pane_id"],
+                            pane["command"],
+                            pane["cwd"],
+                        ]
+                    )
+                )
+            return 0, "\n".join(lines), ""
+        if verb == "has-session":
+            return (0, "", "") if self.has_session else (1, "", "can't find session")
+        if verb in {"new-session", "new-window"}:
+            self.has_session = True
+            session = ""
+            window = "hands"
+            if "-s" in args:
+                session = args[args.index("-s") + 1]
+            if "-t" in args:
+                session = args[args.index("-t") + 1].lstrip("=")
+            if "-n" in args:
+                window = args[args.index("-n") + 1]
+            self.panes = [
+                {
+                    "session": session,
+                    "window": window,
+                    "pane_id": "%9",
+                    "command": self.spawn_command,
+                    "cwd": self.spawn_cwd,
+                }
+            ]
+            return 0, "", ""
+        if verb in {"set-buffer", "paste-buffer", "send-keys", "delete-buffer"}:
+            return 0, "", ""
+        return 1, "", f"unexpected tmux verb {verb}"
+
+
+class RecordingDelivery:
+    """HandsDeliveryPort fake that records metadata and writes a 0600 inbox file."""
+
+    def __init__(self) -> None:
+        self.calls: list[dict] = []
+
+    def deliver(self, *, project_root, handoff_id, xml_text, metadata):
+        self.calls.append(
+            {
+                "project_root": str(project_root),
+                "handoff_id": handoff_id,
+                "xml_text": xml_text,
+                "metadata": metadata,
+            }
+        )
+        inbox = Path(project_root) / "tasks" / ".relay" / "inbox" / f"{handoff_id}.xml"
+        inbox.parent.mkdir(parents=True, exist_ok=True)
+        inbox.write_text(xml_text, encoding="utf-8")
+        os.chmod(inbox, 0o600)
+        driver = ""
+        target = metadata.get("hands_target") if isinstance(metadata, dict) else None
+        if isinstance(target, dict):
+            driver = str(target.get("driver") or "")
+        mode = "tmux" if driver == "tmux" else "inbox"
+        return {
+            "inbox_path": str(inbox),
+            "inbox_relpath": f"tasks/.relay/inbox/{handoff_id}.xml",
+            "trigger_text": f"Execute relay handoff tasks/.relay/inbox/{handoff_id}.xml",
+            "bytes": len(xml_text.encode("utf-8")),
+            "delivery_mode": mode,
+            "tmux_delivered": mode == "tmux",
+            "tmux_target": "hands:hands (%1)" if mode == "tmux" else "",
+            "tmux_warning": "",
+            "spawned": False,
+        }
+
+
+class FakeNotifier:
+    """Async Telegram port fake. Records gate pings and never performs HTTP."""
+
+    def __init__(self) -> None:
+        self.calls: list[dict] = []
+
+    async def notify_gate(self, *, session_id, project_slug, gate_kind, gate_label):
+        self.calls.append(
+            {
+                "session_id": session_id,
+                "project_slug": project_slug,
+                "gate_kind": gate_kind,
+                "gate_label": gate_label,
+            }
+        )
+        return {"sent": True}
+
+
+def _project(tmp_path: Path, name: str = "delivery-proj") -> Path:
+    root = tmp_path / name
+    (root / "tasks").mkdir(parents=True)
+    return root
+
+
+def _pane(root: Path, *, command: str = "agent", window: str = "hands", session: str = "cog") -> dict[str, str]:
+    return {
+        "session": session,
+        "window": window,
+        "pane_id": "%1",
+        "command": command,
+        "cwd": str(root.resolve()),
+    }
+
+
+def _deliver(adapter, root: Path, *, driver: str = "tmux", **target):
+    hands = {
+        "driver": driver,
+        "tmux_session": "cog",
+        "tmux_window": "hands",
+        "hands_cli": "oc-hands",
+        "auto_spawn": False,
+        "telegram_ping": False,
+    }
+    hands.update(target)
+    return adapter.deliver(
+        project_root=root,
+        handoff_id="hoff_abc123",
+        xml_text=IMPL_XML,
+        metadata={"hands_target": hands, "project_slug": "delivery-proj"},
+    )
+
+
+def test_safe_tmux_pointer_delivery_verification_and_fallback(tmp_path: Path) -> None:
+    """Happy/Boundary/Negative matrix for verified one-line tmux pointer delivery."""
+    from tmux_delivery import SafeTmuxPointerDelivery
+
+    root = _project(tmp_path)
+    tmux = FakeTmux()
+    adapter = SafeTmuxPointerDelivery(tmux_runner=tmux, which_fn=lambda _name: "/usr/bin/opencode")
+
+    inbox_only = _deliver(adapter, root, driver="inbox")
+    inbox_path = Path(inbox_only["inbox_path"])
+    assert inbox_path.is_file()
+    assert oct(inbox_path.stat().st_mode & 0o777) == "0o600"
+    assert tmux.calls == []
+    assert inbox_only["delivery_mode"] == "inbox"
+    assert inbox_only["tmux_delivered"] is False
+
+    tmux.panes = [_pane(root, command="agent")]
+    delivered = _deliver(adapter, root)
+    assert delivered["delivery_mode"] == "tmux"
+    assert delivered["tmux_delivered"] is True
+    verbs = [call[0] for call in tmux.calls]
+    assert "set-buffer" in verbs
+    assert "paste-buffer" in verbs
+    assert "send-keys" in verbs
+    set_call = next(call for call in tmux.calls if call[0] == "set-buffer")
+    assert set_call[:4] == ["set-buffer", "-b", set_call[2], "--"]
+    assert set_call[-1] == "Execute relay handoff tasks/.relay/inbox/hoff_abc123.xml"
+    paste_call = next(call for call in tmux.calls if call[0] == "paste-buffer")
+    assert paste_call == ["paste-buffer", "-p", "-d", "-b", set_call[2], "-t", "%1"]
+    enter_call = next(call for call in tmux.calls if call[0] == "send-keys")
+    assert enter_call == ["send-keys", "-t", "%1", "Enter"]
+    joined = " ".join(" ".join(call) for call in tmux.calls)
+    assert "<hands_implementation_task>" not in joined
+    assert IMPL_XML not in joined
+
+    tmux.calls.clear()
+    tmux.panes = [_pane(root, command="node", window="agent")]
+    node_ok = _deliver(adapter, root, tmux_window="agent")
+    assert node_ok["tmux_delivered"] is True
+
+    tmux.calls.clear()
+    tmux.panes = [_pane(root, command="node", window="other")]
+    node_bad = _deliver(adapter, root, tmux_window="hands")
+    assert node_bad["delivery_mode"] == "inbox_fallback"
+    assert node_bad["tmux_delivered"] is False
+    assert node_bad["tmux_warning"]
+    assert not any(call[0] in {"set-buffer", "paste-buffer", "send-keys"} for call in tmux.calls)
+
+    for command in ("bash", "zsh", "htop", "vim", "python3"):
+        tmux.calls.clear()
+        tmux.panes = [_pane(root, command=command)]
+        refused = _deliver(adapter, root)
+        assert Path(refused["inbox_path"]).is_file()
+        assert oct(Path(refused["inbox_path"]).stat().st_mode & 0o777) == "0o600"
+        assert refused["delivery_mode"] == "inbox_fallback"
+        assert refused["tmux_delivered"] is False
+        assert refused["tmux_warning"]
+        assert not any(call[0] in {"set-buffer", "paste-buffer", "send-keys"} for call in tmux.calls)
+
+    outside = tmp_path / "outside"
+    outside.mkdir()
+    tmux.calls.clear()
+    tmux.panes = [_pane(root, command="agent")]
+    tmux.panes[0]["cwd"] = str(outside.resolve())
+    escaped = _deliver(adapter, root)
+    assert Path(escaped["inbox_path"]).is_file()
+    assert escaped["delivery_mode"] == "inbox_fallback"
+    assert escaped["tmux_warning"]
+    assert not any(call[0] in {"set-buffer", "paste-buffer", "send-keys"} for call in tmux.calls)
+
+    for bad in (
+        "Execute relay handoff tasks/.relay/inbox/hoff_abc123.xml\nextra",
+        "Execute relay handoff tasks/.relay/inbox/hoff_abc123.xml; rm -rf /",
+        "Execute relay handoff /tmp/hoff_abc123.xml",
+    ):
+        tmux.calls.clear()
+        unsafe = SafeTmuxPointerDelivery(
+            inbox_delivery=FakeInbox(bad),
+            tmux_runner=tmux,
+            which_fn=lambda _name: "/usr/bin/opencode",
+        )
+        result = _deliver(unsafe, root)
+        assert result["delivery_mode"] == "inbox_fallback"
+        assert result["tmux_warning"]
+        assert tmux.calls == []
+
+    tmux.calls.clear()
+    tmux.panes = [_pane(root)]
+    tmux.fail["set-buffer"] = (1, "no server")
+    failed_set = _deliver(adapter, root)
+    assert failed_set["delivery_mode"] == "inbox_fallback"
+    assert Path(failed_set["inbox_path"]).is_file()
+
+    tmux.fail.clear()
+    tmux.calls.clear()
+    tmux.fail["paste-buffer"] = (1, "paste failed")
+    failed_paste = _deliver(adapter, root)
+    assert failed_paste["delivery_mode"] == "inbox_fallback"
+    assert any(call[0] == "delete-buffer" for call in tmux.calls)
+    assert Path(failed_paste["inbox_path"]).is_file()
+
+
+def test_safe_tmux_auto_spawn_session_window_and_bounds(tmp_path: Path) -> None:
+    """Happy/Boundary/Negative matrix for lazy Hands auto-spawn and poll bounds."""
+    from tmux_delivery import SafeTmuxPointerDelivery
+
+    root = _project(tmp_path, "spawn-proj")
+    clock = {"now": 0.0}
+    sleeps: list[float] = []
+
+    def monotonic() -> float:
+        return clock["now"]
+
+    def sleeper(seconds: float) -> None:
+        sleeps.append(seconds)
+        clock["now"] += seconds
+
+    tmux = FakeTmux()
+    tmux.spawn_cwd = str(root.resolve())
+    tmux.spawn_command = "opencode"
+    adapter = SafeTmuxPointerDelivery(
+        tmux_runner=tmux,
+        which_fn=lambda name: f"/opt/bin/{name}",
+        monotonic_fn=monotonic,
+        sleep_fn=sleeper,
+        spawn_ready_timeout_s=3.0,
+        spawn_poll_interval_s=0.25,
+    )
+    spawned = _deliver(adapter, root, auto_spawn=True, hands_cli="oc-hands", tmux_session="cog")
+    assert spawned["spawned"] is True
+    assert spawned["tmux_delivered"] is True
+    spawn_calls = [call for call in tmux.calls if call[0] == "new-session"]
+    assert spawn_calls
+    assert spawn_calls[0][:2] == ["new-session", "-d"]
+    assert "--" in spawn_calls[0]
+    assert "/opt/bin/opencode" in spawn_calls[0]
+    assert all(isinstance(part, str) for part in spawn_calls[0])
+
+    tmux.calls.clear()
+    tmux.has_session = True
+    tmux.panes = []
+    windowed = _deliver(
+        adapter,
+        root,
+        auto_spawn=True,
+        hands_cli="oc-hands",
+        tmux_session="cog",
+        tmux_window="agent",
+    )
+    assert windowed["tmux_delivered"] is True
+    new_windows = [call for call in tmux.calls if call[0] == "new-window"]
+    assert new_windows
+    assert new_windows[0][:4] == ["new-window", "-d", "-t", "=cog"]
+
+    tmux.calls.clear()
+    tmux.panes = []
+    tmux.has_session = False
+    missing_cli = _deliver(adapter, root, auto_spawn=True, hands_cli="")
+    assert missing_cli["delivery_mode"] == "inbox_fallback"
+    assert missing_cli["tmux_warning"]
+    assert not any(call[0] in {"new-session", "new-window"} for call in tmux.calls)
+
+    missing_bin = SafeTmuxPointerDelivery(
+        tmux_runner=tmux,
+        which_fn=lambda _name: None,
+        monotonic_fn=monotonic,
+        sleep_fn=sleeper,
+    )
+    tmux.calls.clear()
+    no_bin = _deliver(missing_bin, root, auto_spawn=True, hands_cli="oc-hands")
+    assert no_bin["delivery_mode"] == "inbox_fallback"
+    assert "not found" in no_bin["tmux_warning"]
+    assert not any(call[0] in {"new-session", "new-window"} for call in tmux.calls)
+
+    clock["now"] = 0.0
+    tmux.calls.clear()
+    tmux.panes = []
+    tmux.has_session = False
+    tmux.spawn_command = "bash"
+    timed = SafeTmuxPointerDelivery(
+        tmux_runner=tmux,
+        which_fn=lambda name: f"/opt/bin/{name}",
+        monotonic_fn=monotonic,
+        sleep_fn=sleeper,
+        spawn_ready_timeout_s=0.5,
+        spawn_poll_interval_s=0.25,
+    )
+    late = _deliver(timed, root, auto_spawn=True, hands_cli="oc-hands")
+    assert late["delivery_mode"] == "inbox_fallback"
+    assert late["spawned"] is True
+    assert late["tmux_warning"]
+    assert clock["now"] <= 0.5 + 1e-6
+
+    tmux.calls.clear()
+    tmux.panes = [_pane(root, command="bash")]
+    occupied = _deliver(adapter, root, auto_spawn=True, hands_cli="oc-hands")
+    assert occupied["delivery_mode"] == "inbox_fallback"
+    assert not any(call[0] in {"new-session", "new-window"} for call in tmux.calls)
+
+    tmux.calls.clear()
+    tmux.panes = [_pane(root, command="htop")]
+    busy = _deliver(adapter, root, auto_spawn=True, hands_cli="oc-hands")
+    assert busy["delivery_mode"] == "inbox_fallback"
+    assert not any(call[0] in {"new-session", "new-window"} for call in tmux.calls)
+
+
+def test_telegram_notifier_html_privacy_cooldown_and_redaction() -> None:
+    """Happy/Boundary/Negative matrix for privacy-safe Telegram gate pings."""
+    from clock import FixedClock
+    from telegram_notifier import BotApiTelegramNotifier, format_gate_html
+
+    html = format_gate_html("proj&<>\u200cname", "Gate <b>& more\u200c!")
+    assert "&amp;" in html
+    assert "&lt;" in html
+    assert "&gt;" in html
+    assert "\u200c" not in html
+    assert "<script>" not in html
+    assert len(html) <= 512
+    assert "diff" not in html.lower()
+
+    posts: list[tuple] = []
+
+    async def http_post(url, payload, timeout_s):
+        posts.append((url, payload, timeout_s))
+        return 200, "ok"
+
+    clock = FixedClock(1_700_000_000_000)
+    notifier = BotApiTelegramNotifier(
+        clock=clock,
+        env={
+            "BRAIN_VIEWER_TELEGRAM_BOT_TOKEN": "secret-bot-token",
+            "BRAIN_VIEWER_TELEGRAM_CHAT_ID": "-1001",
+            "BRAIN_VIEWER_TELEGRAM_THREAD_ID": "458",
+        },
+        http_post=http_post,
+    )
+    sent = asyncio.run(
+        notifier.notify_gate(
+            session_id="s1",
+            project_slug="proj&x",
+            gate_kind="HUMAN_GATE_PLAN",
+            gate_label="Plan <ready>",
+        )
+    )
+    assert sent["sent"] is True
+    assert len(posts) == 1
+    payload = posts[0][1]
+    assert payload["parse_mode"] == "HTML"
+    assert payload["message_thread_id"] == 458
+    assert len(payload["text"]) <= 512
+    assert "prompt" not in payload["text"].lower()
+    assert "secret-bot-token" not in json.dumps(payload)
+
+    bare = BotApiTelegramNotifier(clock=clock, env={}, http_post=http_post)
+    missing = asyncio.run(
+        bare.notify_gate(
+            session_id="s1",
+            project_slug="p",
+            gate_kind="HUMAN_GATE_PLAN",
+            gate_label="Plan",
+        )
+    )
+    assert missing == {"sent": False, "reason": "telegram_unconfigured"}
+    assert len(posts) == 1
+
+    second = asyncio.run(
+        notifier.notify_gate(
+            session_id="s1",
+            project_slug="proj",
+            gate_kind="HUMAN_GATE_PLAN",
+            gate_label="Plan",
+        )
+    )
+    assert second["reason"] == "cooldown_active"
+    assert len(posts) == 1
+
+    other = asyncio.run(
+        notifier.notify_gate(
+            session_id="s1",
+            project_slug="proj",
+            gate_kind="HUMAN_GATE_PO_REVIEW",
+            gate_label="PO",
+        )
+    )
+    assert other["sent"] is True
+    assert len(posts) == 2
+
+    clock.advance(31)
+    later = asyncio.run(
+        notifier.notify_gate(
+            session_id="s1",
+            project_slug="proj",
+            gate_kind="HUMAN_GATE_PLAN",
+            gate_label="Plan",
+        )
+    )
+    assert later["sent"] is True
+    assert len(posts) == 3
+
+    # M4: worst-case escaping must keep tags, entities, and the footer intact.
+    worst = format_gate_html("&" * 64, "<" * 160)
+    assert len(worst) <= 512
+    assert worst.count("<b>") == worst.count("</b>")
+    assert worst.count("<code>") == worst.count("</code>")
+    assert "Open Brain ACP Chat to review and respond." in worst
+    assert not worst.endswith("&")
+    assert "&amp" not in worst or "&amp;" in worst
+    trailing = worst.rsplit("&", 1)
+    if len(trailing) == 2 and ";" not in trailing[1]:
+        raise AssertionError("broken trailing HTML entity")
+
+    async def boom(url, payload, timeout_s):
+        raise RuntimeError(f"connect failed for {url}")
+
+    leaky = BotApiTelegramNotifier(
+        clock=FixedClock(1_700_000_100_000),
+        env={
+            "TELEGRAM_BOT_TOKEN": "secret-bot-token",
+            "TELEGRAM_CHAT_ID": "42",
+        },
+        http_post=boom,
+    )
+    failed = asyncio.run(
+        leaky.notify_gate(
+            session_id="s2",
+            project_slug="proj",
+            gate_kind="HUMAN_GATE_PLAN",
+            gate_label="Plan",
+        )
+    )
+    assert failed["sent"] is False
+    assert "secret-bot-token" not in failed["reason"]
+
+
+def _wait_turn(client: TestClient, sid: str, turn_id: str) -> dict:
+    deadline = time.time() + 4
+    while time.time() < deadline:
+        got = client.get(f"/api/sessions/{sid}/turns/{turn_id}")
+        if got.status_code == 200 and got.json()["turn"]["status"] in {"done", "cancelled", "error"}:
+            return got.json()
+        time.sleep(0.05)
+    raise AssertionError("turn did not finish")
+
+
+def _wait_calls(bucket: list, count: int, timeout: float = 2.0) -> None:
+    deadline = time.time() + timeout
+    while time.time() < deadline:
+        if len(bucket) >= count:
+            return
+        time.sleep(0.05)
+    raise AssertionError(f"expected {count} calls, saw {len(bucket)}")
+
+
+def test_server_pause_resume_spin_guard_autodelivery_and_telegram(tmp_path: Path, monkeypatch) -> None:
+    """Happy/Boundary/Negative/Concurrency matrix for pause, spin guard, and auto-delivery."""
+    import test_brain_viewer as viewer_tests
+    from store import ViewerStore
+
+    # Additive v3 migration must preserve an existing v2 database.
+    v2_path = tmp_path / "v2.sqlite"
+    conn = sqlite3.connect(v2_path)
+    conn.executescript(
+        """
+        CREATE TABLE chat_sessions (
+            session_id TEXT PRIMARY KEY,
+            harness TEXT NOT NULL,
+            title TEXT NOT NULL,
+            acp_session_id TEXT NOT NULL DEFAULT '',
+            config_options_json TEXT NOT NULL DEFAULT '[]',
+            selected_config_json TEXT NOT NULL DEFAULT '{}',
+            meta_json TEXT NOT NULL DEFAULT '{}',
+            pinned INTEGER NOT NULL DEFAULT 0,
+            archived INTEGER NOT NULL DEFAULT 0,
+            project_root TEXT NOT NULL DEFAULT '',
+            project_slug TEXT NOT NULL DEFAULT '',
+            relay_mode TEXT NOT NULL DEFAULT 'manual',
+            hands_target_json TEXT NOT NULL DEFAULT '{}',
+            created_at INTEGER NOT NULL,
+            updated_at INTEGER NOT NULL
+        );
+        CREATE TABLE chat_messages (
+            message_id TEXT PRIMARY KEY,
+            session_id TEXT NOT NULL,
+            role TEXT NOT NULL,
+            content TEXT NOT NULL,
+            thoughts TEXT NOT NULL DEFAULT '',
+            pastes_json TEXT NOT NULL DEFAULT '[]',
+            sender TEXT NOT NULL DEFAULT 'manager',
+            gate_state TEXT NOT NULL DEFAULT '',
+            xml_count INTEGER NOT NULL DEFAULT 0,
+            created_seq INTEGER NOT NULL,
+            created_at INTEGER NOT NULL
+        );
+        INSERT INTO chat_sessions (
+            session_id, harness, title, created_at, updated_at
+        ) VALUES ('keep', 'agy', 'Kept', 1, 1);
+        INSERT INTO chat_messages (
+            message_id, session_id, role, content, created_seq, created_at
+        ) VALUES ('m-keep', 'keep', 'user', 'hello', 1, 1);
+        """
+    )
+    conn.commit()
+    conn.close()
+    migrated = ViewerStore(v2_path)
+    kept = migrated.get_chat_session("keep")
+    assert kept is not None
+    assert kept["title"] == "Kept"
+    assert kept["relay_paused"] is False
+    assert kept["auto_hotfix_rounds"] == 0
+    assert kept["last_diff_hashes"] == []
+    assert migrated.get_message("m-keep")["content"] == "hello"
+    migrated.close()
+
+    project = _project(tmp_path, "server-proj")
+    delivery = RecordingDelivery()
+    notifier = FakeNotifier()
+    events: list[tuple[str, dict]] = []
+    app, _users, _conns, _procs, _mods = viewer_tests._make_test_app(tmp_path)
+    # Rebuild through create_app so injected ports are honored.
+    mods = viewer_tests._load_viewer_modules()
+    users_path = viewer_tests._write_users(tmp_path / "users2")
+    (tmp_path / "users2").mkdir(exist_ok=True)
+    users_path = viewer_tests._write_users(tmp_path / "users2")
+    from acp_bridge import AcpBridgeManager
+    from hub import ViewerHub
+
+    hub = ViewerHub()
+    orig_publish = hub.publish
+
+    def capture(event_name, payload):
+        events.append((event_name, payload))
+        return orig_publish(event_name, payload)
+
+    hub.publish = capture  # type: ignore[method-assign]
+    bridge = AcpBridgeManager(
+        workspace_root=ROOT,
+        publish_fn=hub.publish,
+        connector=app.state.acp_bridge._connector if hasattr(app.state.acp_bridge, "_connector") else None,
+    )
+    # Use the same fake connector factory as the shared test helper.
+    fake_conns = []
+
+    async def fake_connector(_spec, client, _cwd):
+        conn = viewer_tests._FakeAcpConn(client)
+        fake_conns.append(conn)
+        proc = type("P", (), {"returncode": None})()
+        from contextlib import AsyncExitStack
+
+        return conn, proc, AsyncExitStack()
+
+    bridge = AcpBridgeManager(workspace_root=ROOT, publish_fn=hub.publish, connector=fake_connector)
+    app = mods["server"].create_app(
+        db_path=tmp_path / "delivery.sqlite",
+        users_path=users_path,
+        workspace_root=ROOT,
+        bridge=bridge,
+        delivery_port=delivery,
+        telegram_notifier=notifier,
+    )
+    # create_app owns its hub, so capture SSE from the live app hub rather than a discarded stub.
+    live_hub = app.state.hub
+    orig_live_publish = live_hub.publish
+
+    def capture_live(event_name, payload):
+        events.append((event_name, payload))
+        return orig_live_publish(event_name, payload)
+
+    live_hub.publish = capture_live  # type: ignore[method-assign]
+
+    header = {"X-Requested-With": "brain-viewer"}
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        created = client.post("/api/sessions", json={"harness": "agy", "title": "Relay"})
+        sid = created.json()["session"]["session_id"]
+        bound = client.patch(
+            f"/api/sessions/{sid}",
+            json={
+                "project_root": str(project),
+                "relay_mode": "auto",
+                "hands_target": {
+                    "driver": "tmux",
+                    "tmux_session": "cog",
+                    "tmux_window": "hands",
+                    "hands_cli": "oc-hands",
+                    "auto_spawn": False,
+                    "telegram_ping": True,
+                },
+            },
+        )
+        assert bound.status_code == 200, bound.text
+
+        denied = client.post(f"/api/sessions/{sid}/relay/pause", json={"reason": "hold"})
+        assert denied.status_code == 403
+
+        paused = client.post(
+            f"/api/sessions/{sid}/relay/pause",
+            json={"reason": "hold"},
+            headers=header,
+        )
+        assert paused.status_code == 200, paused.text
+        assert paused.json()["session"]["relay_paused"] is True
+        relay = client.get(f"/api/sessions/{sid}/relay")
+        assert relay.json()["relay_paused"] is True
+        assert relay.json()["relay_pause_reason"] == "hold"
+        assert any(name == "relay_state" for name, _payload in events)
+
+        token_resp = client.post(
+            "/api/tokens",
+            json={"label": "relay", "scopes": ["read", "chat", "relay"]},
+            headers=header,
+        )
+        assert token_resp.status_code == 201, token_resp.text
+        token = token_resp.json()["token"]
+        bearer = {"Authorization": f"Bearer {token}", "X-Requested-With": "brain-viewer"}
+
+        store = app.state.store
+        store.append_message(sid, "user", "Approved.", sender="manager")
+        impl = store.append_message(
+            sid, "assistant", IMPL_XML, sender="system", gate_state="HANDS_IMPLEMENTATION", xml_count=1
+        )
+        blocked = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": impl["message_id"]},
+            headers=bearer,
+        )
+        assert blocked.status_code == 409
+        assert "paused" in blocked.json()["error"]
+
+        resumed = client.post(
+            f"/api/sessions/{sid}/relay/resume",
+            json={"reset_loop": True},
+            headers=header,
+        )
+        assert resumed.status_code == 200, resumed.text
+        assert resumed.json()["session"]["relay_paused"] is False
+
+        hotfix = store.append_message(
+            sid, "assistant", HOTFIX_XML, sender="system", gate_state="HANDS_HOTFIX", xml_count=1
+        )
+        for _round in range(3):
+            ok = client.post(
+                f"/api/sessions/{sid}/relay/export",
+                json={"message_id": hotfix["message_id"]},
+                headers=bearer,
+            )
+            assert ok.status_code == 200, ok.text
+        fourth = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": hotfix["message_id"]},
+            headers=bearer,
+        )
+        assert fourth.status_code == 409
+        assert fourth.json()["relay_paused"] is True
+        state = client.get(f"/api/sessions/{sid}/relay").json()
+        assert state["relay_paused"] is True
+        assert state["auto_hotfix_rounds"] >= 3
+        assert any(name == "relay_gate" for name, _payload in events)
+        _wait_calls(notifier.calls, 1)
+
+        resumed_loop = client.post(
+            f"/api/sessions/{sid}/relay/resume",
+            json={"reset_loop": True},
+            headers=bearer,
+        )
+        assert resumed_loop.status_code == 200, resumed_loop.text
+        assert resumed_loop.json()["session"]["auto_hotfix_rounds"] == 0
+        assert resumed_loop.json()["session"]["relay_paused"] is False
+
+        exported = client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": hotfix["message_id"]},
+            headers=bearer,
+        )
+        assert exported.status_code == 200, exported.text
+        handoff_id = exported.json()["handoff"]["handoff_id"]
+
+        def ack(diff_hash):
+            return client.post(
+                f"/api/sessions/{sid}/relay/ack",
+                json={"handoff_id": handoff_id, "status": "acked", "diff_hash": diff_hash},
+                headers=bearer,
+            )
+
+        first = ack("abc123")
+        second = ack("abc123")
+        assert first.status_code == 200 and first.json()["spin_detected"] is False
+        assert second.status_code == 200 and second.json()["spin_detected"] is False
+        third = ack("abc123")
+        assert third.status_code == 200
+        assert third.json()["spin_detected"] is True
+        assert third.json()["relay_paused"] is True
+        _wait_calls(notifier.calls, 2)
+
+        client.post(
+            f"/api/sessions/{sid}/relay/resume",
+            json={"reset_loop": True},
+            headers=header,
+        )
+        # M1: interleaved hotfix export must not poison the ack diff-hash streak.
+        calls_before_spin = len(notifier.calls)
+        for cycle in (1, 2, 3):
+            exported_cycle = client.post(
+                f"/api/sessions/{sid}/relay/export",
+                json={"message_id": hotfix["message_id"]},
+                headers=bearer,
+            )
+            assert exported_cycle.status_code == 200, exported_cycle.text
+            cycle_handoff = exported_cycle.json()["handoff"]["handoff_id"]
+            acked_cycle = client.post(
+                f"/api/sessions/{sid}/relay/ack",
+                json={
+                    "handoff_id": cycle_handoff,
+                    "status": "acked",
+                    "diff_hash": "same_stuck_diff",
+                },
+                headers=bearer,
+            )
+            assert acked_cycle.status_code == 200, acked_cycle.text
+            if cycle < 3:
+                assert acked_cycle.json()["spin_detected"] is False
+            else:
+                assert acked_cycle.json()["spin_detected"] is True
+                assert acked_cycle.json()["relay_paused"] is True
+        _wait_calls(notifier.calls, calls_before_spin + 1)
+        assert any(
+            call.get("gate_kind") == "LOOP_SPIN_DETECTED"
+            for call in notifier.calls[calls_before_spin:]
+        )
+        client.post(
+            f"/api/sessions/{sid}/relay/resume",
+            json={"reset_loop": True},
+            headers=header,
+        )
+        distinct = ack("zzz999")
+        assert distinct.status_code == 200
+        assert distinct.json()["spin_detected"] is False
+        empty = ack("")
+        assert empty.status_code == 400
+        too_long = ack("x" * 129)
+        assert too_long.status_code == 400
+
+    # Manager-turn auto-delivery and hands-turn silence.
+    auto_root = tmp_path / "auto-app"
+    auto_root.mkdir()
+    project2 = _project(auto_root, "auto-proj")
+    delivery2 = RecordingDelivery()
+    notifier2 = FakeNotifier()
+    app2, _u, _c, _p, mods2 = viewer_tests._make_test_app(auto_root)
+    users2 = viewer_tests._write_users(auto_root)
+    fake2 = []
+
+    async def impl_prompt(self, prompt, session_id):
+        import acp.schema as s
+
+        # Line-anchored implementation XML is required for classifier extraction and auto-delivery.
+        await self.client.session_update(
+            session_id,
+            s.AgentMessageChunk(
+                session_update="agent_message_chunk",
+                content=s.TextContentBlock(type="text", text=IMPL_XML),
+            ),
+        )
+        return s.PromptResponse(stop_reason="end_turn")
+
+    async def connector2(_spec, client, _cwd):
+        conn = viewer_tests._FakeAcpConn(client)
+        conn.prompt = impl_prompt.__get__(conn, viewer_tests._FakeAcpConn)
+        fake2.append(conn)
+        from contextlib import AsyncExitStack
+
+        return conn, type("P", (), {"returncode": None})(), AsyncExitStack()
+
+    hub2 = ViewerHub()
+    bridge2 = AcpBridgeManager(workspace_root=ROOT, publish_fn=hub2.publish, connector=connector2)
+    app2 = mods2["server"].create_app(
+        db_path=auto_root / "auto.sqlite",
+        users_path=users2,
+        workspace_root=ROOT,
+        bridge=bridge2,
+        delivery_port=delivery2,
+        telegram_notifier=notifier2,
+    )
+    events2: list[tuple] = []
+    live_hub2 = app2.state.hub
+    orig_live_publish2 = live_hub2.publish
+
+    def capture_live2(event_name, payload):
+        events2.append((event_name, payload))
+        return orig_live_publish2(event_name, payload)
+
+    live_hub2.publish = capture_live2  # type: ignore[method-assign]
+    with TestClient(app2, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        created = client.post("/api/sessions", json={"harness": "agy", "title": "Auto"})
+        sid = created.json()["session"]["session_id"]
+        client.patch(
+            f"/api/sessions/{sid}",
+            json={
+                "project_root": str(project2),
+                "relay_mode": "assisted",
+                "hands_target": {
+                    "driver": "tmux",
+                    "tmux_window": "hands",
+                    "telegram_ping": True,
+                },
+            },
+        )
+        prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "Approved"})
+        assert prompt.status_code == 202, prompt.text
+        _wait_turn(client, sid, prompt.json()["turn_id"])
+        _wait_calls(delivery2.calls, 1)
+        assert delivery2.calls[0]["metadata"]["hands_target"]["driver"] == "tmux"
+        # Delivery records the call before the handoff row is persisted.
+        handoff_deadline = time.time() + 2
+        handoffs = []
+        while time.time() < handoff_deadline:
+            handoffs = app2.state.store.list_relay_handoffs(sid)
+            if handoffs:
+                break
+            time.sleep(0.05)
+        assert handoffs
+        time.sleep(0.2)
+        # M2: an approved Manager implementation turn auto-delivers without a false gate ping.
+        assert notifier2.calls == []
+        assert not any(name == "relay_gate" for name, _payload in events2)
+
+        before = len(delivery2.calls)
+        denied_prompt = client.post(
+            f"/api/sessions/{sid}/prompt", json={"text": "please implement this"}
+        )
+        assert denied_prompt.status_code == 202
+        _wait_turn(client, sid, denied_prompt.json()["turn_id"])
+        time.sleep(0.2)
+        assert len(delivery2.calls) == before
+        # M2: the unapproved implementation turn stays undelivered and raises the human gate.
+        _wait_calls(notifier2.calls, 1)
+        assert len(notifier2.calls) == 1
+        assert notifier2.calls[0]["gate_kind"] == "HANDS_IMPLEMENTATION"
+        assert any(name == "relay_gate" for name, _payload in events2)
+
+        token_resp = client.post(
+            "/api/tokens",
+            json={"label": "hands", "scopes": ["read", "chat", "relay"]},
+            headers=header,
+        )
+        token = token_resp.json()["token"]
+        hands_prompt = client.post(
+            f"/api/sessions/{sid}/prompt",
+            json={"text": "Approved", "sender": "hands"},
+            headers={"Authorization": f"Bearer {token}", "X-Requested-With": "brain-viewer"},
+        )
+        assert hands_prompt.status_code == 202, hands_prompt.text
+        _wait_turn(client, sid, hands_prompt.json()["turn_id"])
+        time.sleep(0.2)
+        assert len(delivery2.calls) == before
+
+        client.post(f"/api/sessions/{sid}/relay/pause", json={}, headers=header)
+        paused_prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "Approved"})
+        assert paused_prompt.status_code == 202
+        _wait_turn(client, sid, paused_prompt.json()["turn_id"])
+        time.sleep(0.2)
+        assert len(delivery2.calls) == before
+
+    # Human-gate Telegram opt-in, opt-out, and cancelled silence.
+    gate_root = tmp_path / "gate-app"
+    gate_root.mkdir()
+    project3 = _project(gate_root, "gate-proj")
+    notifier3 = FakeNotifier()
+    app3, _u3, _c3, _p3, mods3 = viewer_tests._make_test_app(gate_root)
+    users3 = viewer_tests._write_users(gate_root)
+
+    async def gate_prompt(self, prompt, session_id):
+        import acp.schema as s
+
+        await self.client.session_update(
+            session_id,
+            s.AgentMessageChunk(
+                session_update="agent_message_chunk",
+                content=s.TextContentBlock(
+                    type="text",
+                    text="Please reply approved at the approval gate.",
+                ),
+            ),
+        )
+        stop = "cancelled" if getattr(self, "force_cancel", False) else "end_turn"
+        return s.PromptResponse(stop_reason=stop)
+
+    monkeypatch.setattr(viewer_tests._FakeAcpConn, "prompt", gate_prompt)
+    hub3 = ViewerHub()
+
+    async def connector3(_spec, client, _cwd):
+        conn = viewer_tests._FakeAcpConn(client)
+        from contextlib import AsyncExitStack
+
+        return conn, type("P", (), {"returncode": None})(), AsyncExitStack()
+
+    bridge3 = AcpBridgeManager(workspace_root=ROOT, publish_fn=hub3.publish, connector=connector3)
+    app3 = mods3["server"].create_app(
+        db_path=gate_root / "gate.sqlite",
+        users_path=users3,
+        workspace_root=ROOT,
+        bridge=bridge3,
+        delivery_port=RecordingDelivery(),
+        telegram_notifier=notifier3,
+    )
+    with TestClient(app3, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        created = client.post("/api/sessions", json={"harness": "agy", "title": "Gate"})
+        sid = created.json()["session"]["session_id"]
+        client.patch(
+            f"/api/sessions/{sid}",
+            json={
+                "project_root": str(project3),
+                "hands_target": {"driver": "inbox", "telegram_ping": True},
+            },
+        )
+        prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "plan?"})
+        _wait_turn(client, sid, prompt.json()["turn_id"])
+        _wait_calls(notifier3.calls, 1)
+        assert notifier3.calls[0]["gate_kind"] == "HUMAN_GATE_PLAN"
+
+        client.patch(
+            f"/api/sessions/{sid}",
+            json={"hands_target": {"driver": "inbox", "telegram_ping": False}},
+        )
+        before_ping = len(notifier3.calls)
+        prompt2 = client.post(f"/api/sessions/{sid}/prompt", json={"text": "plan again?"})
+        _wait_turn(client, sid, prompt2.json()["turn_id"])
+        time.sleep(0.2)
+        assert len(notifier3.calls) == before_ping
+
+    cancel_root = tmp_path / "cancel-app"
+    cancel_root.mkdir()
+    notifier4 = FakeNotifier()
+    app4, _u4, _c4, _p4, mods4 = viewer_tests._make_test_app(
+        cancel_root, stop_reason_sequence=["cancelled"]
+    )
+    users4 = viewer_tests._write_users(cancel_root)
+    hub4 = ViewerHub()
+
+    async def connector4(_spec, client, _cwd):
+        conn = viewer_tests._FakeAcpConn(client, stop_reason_sequence=["cancelled"])
+        conn.force_cancel = True
+        from contextlib import AsyncExitStack
+
+        return conn, type("P", (), {"returncode": None})(), AsyncExitStack()
+
+    bridge4 = AcpBridgeManager(workspace_root=ROOT, publish_fn=hub4.publish, connector=connector4)
+    app4 = mods4["server"].create_app(
+        db_path=cancel_root / "cancel.sqlite",
+        users_path=users4,
+        workspace_root=ROOT,
+        bridge=bridge4,
+        telegram_notifier=notifier4,
+        delivery_port=RecordingDelivery(),
+    )
+    project4 = _project(cancel_root, "cancel-proj")
+    with TestClient(app4, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        created = client.post("/api/sessions", json={"harness": "agy", "title": "Cancel"})
+        sid = created.json()["session"]["session_id"]
+        client.patch(
+            f"/api/sessions/{sid}",
+            json={
+                "project_root": str(project4),
+                "hands_target": {"driver": "inbox", "telegram_ping": True},
+            },
+        )
+        prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "plan?"})
+        _wait_turn(client, sid, prompt.json()["turn_id"])
+        time.sleep(0.2)
+        assert notifier4.calls == []
+
+    # Concurrent diff-hash writes serialize under the SQLite lock.
+    race_store = ViewerStore(tmp_path / "race.sqlite")
+    race = race_store.create_chat_session("agy", title="Race")
+    errors: list[BaseException] = []
+
+    def worker(label: str) -> None:
+        try:
+            race_store.record_diff_hash(race["session_id"], label)
+        except BaseException as exc:  # noqa: BLE001
+            errors.append(exc)
+
+    threads = [threading.Thread(target=worker, args=(f"hash{i}",)) for i in range(4)]
+    for thread in threads:
+        thread.start()
+    for thread in threads:
+        thread.join()
+    assert errors == []
+    stored = race_store.get_chat_session(race["session_id"])
+    assert stored is not None
+    assert len(stored["last_diff_hashes"]) == 4
+    race_store.close()
+
+
+def test_node_viewer_js_v19_pause_driver_window_and_sse() -> None:
+    """Happy/Boundary/Negative matrix for v19 pause, driver, window, and SSE rendering."""
+    node = shutil.which("node")
+    assert node, "node required"
+    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
+    viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
+    assert "?v=19" in index_html
+    assert 'id="btn-relay-pause"' in index_html
+    assert 'id="relay-paused-badge"' in index_html
+    assert 'id="relay-driver-select"' in index_html
+    assert 'id="relay-tmux-window"' in index_html
+    assert "closeRelayPopover({ wipeToken: true })" not in viewer_js
+
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+    const elements = {};
+    let innerHTMLWrites = 0;
+    const fetches = [];
+    function makeEl(id) {
+      const el = {
+        id, hidden: false, textContent: "", value: "", checked: false, disabled: false,
+        style: {}, dataset: {}, children: [], attrs: {}, listeners: {},
+        scrollTop: 0, scrollHeight: 100, clientHeight: 80, parentNode: null,
+        classList: {
+          _set: new Set(),
+          add(c) { this._set.add(c); },
+          remove(c) { this._set.delete(c); },
+          toggle(c, f) { if (f) this._set.add(c); else this._set.delete(c); },
+          contains(c) { return this._set.has(c); }
+        },
+        setAttribute(k, v) { this.attrs[k] = String(v); },
+        getAttribute(k) { return this.attrs[k]; },
+        appendChild(c) { c.parentNode = this; this.children.push(c); return c; },
+        insertBefore(c) { this.children.push(c); return c; },
+        removeChild(c) { this.children = this.children.filter(x => x !== c); return c; },
+        replaceChildren() { this.children = []; },
+        addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
+        contains() { return false; },
+        querySelector() { return null; },
+        querySelectorAll() { return []; },
+        click() { (this.listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {} })); },
+      };
+      Object.defineProperty(el, "innerHTML", {
+        get() { return ""; },
+        set(_v) { innerHTMLWrites += 1; }
+      });
+      return el;
+    }
+    const ids = [
+      "login-view","viewer-view","login-form","login-username","login-password","login-error",
+      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
+      "session-controls","harness-select","btn-new-chat","btn-empty-new-chat","config-controls",
+      "toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar","session-tabs",
+      "feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load","waiting-state",
+      "feed","jump-latest","composer-form","paste-chips","chat-input","composer-size","btn-send","btn-cancel",
+      "relay-status-bar","relay-project-badge","relay-gate-badge","relay-paused-badge","btn-relay-pause",
+      "btn-relay-settings","relay-popover","relay-project-root","relay-mode-select","relay-driver-select",
+      "relay-tmux-session","relay-tmux-window","relay-hands-cli","relay-auto-spawn","relay-telegram-ping",
+      "relay-error","btn-relay-save","btn-relay-unbind","btn-relay-create-token","relay-token-output",
+      "btn-notify-settings","notify-popover","notify-permission-status","btn-notify-permission",
+      "toggle-notify-enabled","toggle-notify-unfocused","toggle-notify-sound","toggle-notify-preview",
+      "btn-notify-test","bv-a11y-status"
+    ];
+    for (const id of ids) elements[id] = makeEl(id);
+    elements["relay-driver-select"].value = "tmux";
+    elements["relay-tmux-window"].value = "agent";
+    elements["relay-project-root"].value = "/tmp/proj";
+    elements["relay-mode-select"].value = "assisted";
+
+    const esList = [];
+    class FakeEventSource {
+      constructor(url) { this.url = url; this.listeners = {}; esList.push(this); }
+      addEventListener(n, fn) { (this.listeners[n] = this.listeners[n] || []).push(fn); }
+      close() {}
+      emit(n, data) { (this.listeners[n] || []).forEach(fn => fn({ data: JSON.stringify(data) })); }
+    }
+    let sessionId = "s1";
+    let exportResolve = null;
+    let pauseResolve = null;
+    let deferPause = false;
+    const sandbox = {
+      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date,
+      encodeURIComponent,
+      AbortController: class { constructor(){ this.signal = {}; } abort(){} },
+      EventSource: FakeEventSource,
+      setTimeout: (fn) => { if (typeof fn === "function") fn(); return 1; },
+      clearTimeout() {}, setInterval: () => 1, clearInterval() {},
+      localStorage: { store: {}, getItem(k) { return this.store[k] || null; }, setItem(k, v) { this.store[k] = String(v); } },
+      addEventListener() {},
+      navigator: { clipboard: { writeText() { return Promise.resolve(); } } },
+      document: {
+        hidden: false,
+        documentElement: { setAttribute() {} },
+        getElementById: (id) => elements[id] || (elements[id] = makeEl(id)),
+        createElement: (tag) => makeEl(tag),
+        addEventListener() {},
+        querySelector() { return null; },
+        querySelectorAll() { return []; },
+      },
+      mermaid: { initialize() {}, render() { return Promise.resolve({ svg: "<svg></svg>" }); } },
+      BrainViewerSegmenter: { segmentBrainOutput: () => [] },
+      BrainViewerMarkdown: { renderSafeMarkdown: (c) => c, sanitizeHtmlAllowlist: (c) => c },
+      fetch(url, opts) {
+        fetches.push({ url, opts: opts || {} });
+        const body = (payload, status) => Promise.resolve({
+          ok: status >= 200 && status < 300,
+          status,
+          text: () => Promise.resolve(JSON.stringify(payload)),
+        });
+        if (url === "/api/session") return body({ ok: true }, 200);
+        if (url === "/api/harnesses") return body({ harnesses: [{ id: "agy", label: "Agy", available: true }] }, 200);
+        if (url === "/api/sessions") return body({ sessions: [
+          { session_id: "s1", harness: "agy", title: "One", project_root: "/tmp/proj", relay_mode: "assisted", hands_target: { driver: "inbox", tmux_window: "hands" } },
+          { session_id: "s2", harness: "agy", title: "Two", project_root: "/tmp/proj", relay_mode: "assisted", hands_target: {} }
+        ] }, 200);
+        if (String(url).startsWith("/api/sessions/s1") && (!opts || !opts.method || opts.method === "GET")) {
+          return body({
+            session: { session_id: "s1", harness: "agy", title: "One", project_root: "/tmp/proj", project_slug: "proj", relay_mode: "assisted", relay_paused: false, hands_target: { driver: "inbox", tmux_window: "hands" } },
+            messages: [{ message_id: "m1", role: "assistant", content: "<hands_implementation_task></hands_implementation_task>", xml_count: 1, sender: "system", seq: 1 }],
+            has_more: false
+          }, 200);
+        }
+        if (String(url).startsWith("/api/sessions/s2") && (!opts || !opts.method || opts.method === "GET")) {
+          return body({ session: { session_id: "s2", harness: "agy", title: "Two", project_root: "/tmp/other", relay_mode: "manual", hands_target: {} }, messages: [], has_more: false }, 200);
+        }
+        if (opts && opts.method === "PATCH") {
+          const parsed = JSON.parse(opts.body);
+          return body({ session: { session_id: sessionId, project_root: parsed.project_root, relay_mode: parsed.relay_mode, hands_target: parsed.hands_target, relay_paused: false } }, 200);
+        }
+        if (String(url).includes("/relay/pause")) {
+          const pausedSession = { session_id: "s1", project_root: "/tmp/proj", project_slug: "proj", relay_mode: "assisted", relay_paused: true, relay_pause_reason: "hold", hands_target: {} };
+          if (deferPause) {
+            return new Promise((resolve) => {
+              pauseResolve = () => resolve({
+                ok: true,
+                status: 200,
+                text: () => Promise.resolve(JSON.stringify({ ok: true, session: pausedSession })),
+              });
+            });
+          }
+          return body({ ok: true, session: pausedSession }, 200);
+        }
+        if (String(url).includes("/relay/resume")) {
+          return body({ ok: true, session: { session_id: sessionId, project_root: "/tmp/proj", relay_paused: false, relay_pause_reason: "", hands_target: {} } }, 200);
+        }
+        if (String(url).includes("/relay/export")) {
+          return new Promise((resolve) => { exportResolve = () => resolve({ ok: false, status: 409, text: () => Promise.resolve(JSON.stringify({ error: "stale" })) }); });
+        }
+        return body({}, 200);
+      },
+    };
+    sandbox.window = sandbox;
+    sandbox.globalThis = sandbox;
+    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);
+
+    (async () => {
+      await new Promise((r) => setImmediate(r));
+      await new Promise((r) => setImmediate(r));
+      elements["btn-relay-save"].click();
+      await new Promise((r) => setImmediate(r));
+      const patch = fetches.find((item) => item.opts && item.opts.method === "PATCH");
+      assert(patch, "save must PATCH the session");
+      const saved = JSON.parse(patch.opts.body);
+      assert.strictEqual(saved.hands_target.driver, "tmux");
+      assert.strictEqual(saved.hands_target.tmux_window, "agent");
+      assert.strictEqual(patch.opts.headers["X-Requested-With"], "brain-viewer");
+
+      elements["btn-relay-pause"].click();
+      await new Promise((r) => setImmediate(r));
+      const pauseCall = fetches.find((item) => String(item.url).includes("/relay/pause"));
+      assert(pauseCall, "pause click must POST pause");
+      assert.strictEqual(pauseCall.opts.headers["X-Requested-With"], "brain-viewer");
+      assert.strictEqual(elements["relay-paused-badge"].hidden, false);
+      assert.strictEqual(elements["btn-relay-pause"].getAttribute("aria-pressed"), "true");
+
+      elements["btn-relay-pause"].click();
+      await new Promise((r) => setImmediate(r));
+      const resumeCall = fetches.find((item) => String(item.url).includes("/relay/resume"));
+      assert(resumeCall, "second click must POST resume");
+      assert.strictEqual(elements["relay-paused-badge"].hidden, true);
+      assert.strictEqual(elements["btn-relay-pause"].getAttribute("aria-pressed"), "false");
+
+      const es = esList[esList.length - 1];
+      assert(es, "SSE connected");
+      es.emit("relay_state", { session_id: sessionId, session: { session_id: sessionId, project_root: "/tmp/proj", relay_paused: true, relay_pause_reason: "spin", hands_target: {} } });
+      assert.strictEqual(elements["relay-paused-badge"].textContent, "Paused · spin");
+      es.emit("relay_handoff", { session_id: sessionId, tmux_delivered: true, trigger_text: "Execute relay handoff tasks/.relay/inbox/h.xml" });
+      es.emit("relay_handoff", { session_id: sessionId, tmux_delivered: false, tmux_warning: "pane refused" });
+      assert.strictEqual(elements["relay-error"].textContent, "pane refused");
+      es.emit("relay_handoff", { session_id: sessionId, tmux_delivered: true, trigger_text: "Execute relay handoff tasks/.relay/inbox/h.xml" });
+      assert.strictEqual(elements["relay-error"].hidden, true);
+      assert.strictEqual(elements["relay-error"].textContent, "");
+      assert.strictEqual(innerHTMLWrites, 0);
+
+      // M3: pause is single-flight and a late s1 response must not repaint s2.
+      // The spin relay_state left the button on Resume, so clear pause before the deferred pause click.
+      es.emit("relay_state", { session_id: sessionId, session: { session_id: sessionId, project_root: "/tmp/proj", project_slug: "proj", relay_mode: "assisted", relay_paused: false, relay_pause_reason: "", hands_target: {} } });
+      assert.strictEqual(elements["relay-paused-badge"].hidden, true);
+      deferPause = true;
+      const pauseCountBefore = fetches.filter((item) => String(item.url).includes("/relay/pause")).length;
+      elements["btn-relay-pause"].click();
+      await new Promise((r) => setImmediate(r));
+      assert.strictEqual(elements["btn-relay-pause"].disabled, true);
+      assert.strictEqual(elements["btn-relay-pause"].getAttribute("aria-busy"), "true");
+      elements["btn-relay-pause"].click();
+      await new Promise((r) => setImmediate(r));
+      const pauseCountAfter = fetches.filter((item) => String(item.url).includes("/relay/pause")).length;
+      assert.strictEqual(pauseCountAfter, pauseCountBefore + 1);
+      assert(typeof pauseResolve === "function", "deferred pause must stay in flight");
+      const pauseTabs = (function walkTabs(root, hits) {
+        if (!root) return hits;
+        const names = String(root.className || "").split(/\s+/);
+        if (names.indexOf("session-tab-btn") >= 0) hits.push(root);
+        (root.children || []).forEach((child) => walkTabs(child, hits));
+        return hits;
+      })(elements["session-tabs"], []);
+      const s2PauseTab = pauseTabs.find((btn) => String((btn.children[0] && btn.children[0].textContent) || "").indexOf("Two") >= 0) || pauseTabs[1];
+      assert(s2PauseTab, "s2 tab must be clickable during pause");
+      sessionId = "s2";
+      s2PauseTab.click();
+      for (let i = 0; i < 8; i++) await new Promise((r) => setImmediate(r));
+      pauseResolve();
+      for (let i = 0; i < 4; i++) await new Promise((r) => setImmediate(r));
+      assert.strictEqual(elements["relay-paused-badge"].hidden, true);
+      assert.notStrictEqual(elements["relay-project-badge"].textContent, "proj · assisted");
+      assert.strictEqual(elements["relay-project-badge"].textContent, "project · manual");
+      const s1PauseTab = pauseTabs.find((btn) => String((btn.children[0] && btn.children[0].textContent) || "").indexOf("One") >= 0) || pauseTabs[0];
+      assert(s1PauseTab, "s1 tab must be clickable after the stale pause");
+      sessionId = "s1";
+      s1PauseTab.click();
+      for (let i = 0; i < 8; i++) await new Promise((r) => setImmediate(r));
+      deferPause = false;
+
+      // Mid-flight export must ignore a stale 409 after the operator switches sessions.
+      function walk(root, cls, hits) {
+        if (!root) return hits;
+        const names = String(root.className || "").split(/\s+/);
+        if (names.indexOf(cls) >= 0) hits.push(root);
+        (root.children || []).forEach((child) => walk(child, cls, hits));
+        return hits;
+      }
+      const exportBtn = walk(elements["feed"], "btn-relay-export", [])[0];
+      assert(exportBtn, "bound XML card must expose Send to Hands");
+      elements["relay-error"].hidden = true;
+      elements["relay-error"].textContent = "";
+      exportBtn.click();
+      await new Promise((r) => setImmediate(r));
+      assert(typeof exportResolve === "function", "export request must stay in flight");
+      const tabs = walk(elements["session-tabs"], "session-tab-btn", []);
+      const s2Tab = tabs.find((btn) => String((btn.children[0] && btn.children[0].textContent) || "").indexOf("Two") >= 0) || tabs[1];
+      assert(s2Tab, "s2 tab must be clickable");
+      sessionId = "s2";
+      s2Tab.click();
+      for (let i = 0; i < 8; i++) await new Promise((r) => setImmediate(r));
+      assert.strictEqual(elements["relay-error"].hidden, true);
+      exportResolve();
+      for (let i = 0; i < 4; i++) await new Promise((r) => setImmediate(r));
+      assert.strictEqual(elements["relay-error"].hidden, true);
+      assert.notStrictEqual(elements["relay-error"].textContent, "stale");
+      console.log("VIEWER_V19_OK");
+    })().catch((err) => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    assert res.returncode == 0, res.stderr + res.stdout
+    assert "VIEWER_V19_OK" in res.stdout
```
<!-- END_GIT_DIFF -->
