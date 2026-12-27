# Task 515: Full-auto relay chaining, Brain ACP Chat UI feedback, and test venv parity

**File:** `tasks/qa/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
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
- [ ] Step 7: Run green verification, lint, QA transition, and relay QA chain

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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 2b212fe..b0e7a78 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -30,6 +30,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 515 — Full-auto relay chaining, Brain ACP Chat UI feedback, and test venv parity (2026-12-27):** a validated inbox pointer now authorizes Relay Mode QA and Code Review chaining even when git mode stays `manual`. Brain ACP Chat `?v=20` shows relay gate reasons, delivery target and handoff id, auto-loop state, and login workspace `aria-hidden` plus `inert`. The friction suite discovers `pathspec` from the context-server venv.
+
 - **Task 514 — Closure XML classification and relay auto-delivery observability (2026-12-27):** `brain-viewer/gate_classifier.py` now classifies closure XML with clause-aware fail-closed negation instead of raw substring matching, so a negated closure-tool reminder stays implementation XML. `brain-viewer/server.py` logs provenance-blocked or failed auto-delivery and publishes the failure `reason` on `relay_gate`.

 - **Task 513 — Brain viewer httpx unit dependency and graceful SSE shutdown (2026-12-27):** `services/brain-viewer.service` and `docs/brain-viewer.md` now pass `--with 'httpx>=0.27'`. The user unit sets `TimeoutStopSec=10`. Open `/api/events` streams wake on `shutdown_event` and Uvicorn stops with `timeout_graceful_shutdown=5`. The offline cutover snippet uses `set -euo pipefail` and `systemctl --user is-active --quiet` / `is-enabled --quiet` guards. Offline tests cover launch-dependency parity, prompt SSE unsubscribe, and `cogntive:agent` tmux pointer delivery.
diff --git a/DESIGN.md b/DESIGN.md
index 28fb6f5..af8834c 100644
--- a/DESIGN.md
+++ b/DESIGN.md
@@ -181,7 +181,7 @@ Both the **Multi-Voice Composer Tray** (`brain-viewer`) and the **Web Shell Reco
 | **Install App Button** (`#btn-install-app`, `#web-shell-install-app`) | Hidden when already `display-mode: standalone` or before `beforeinstallprompt` fires. | Prompt in flight: button disabled (single-flight re-entrancy guard) while awaiting `userChoice`. | Dismissed or unavailable: button hides cleanly with zero thrown errors. | `accepted` / `appinstalled`: button hides and announces installation via polite live region. |
 | **Project & Relay Strip** (`#relay-status-bar`, `#relay-popover`) | `--gd-surface` pill (`Manual · Unbound`) + compact `.btn-icon-only` `bi-link-45deg` bind trigger (`32x32px` desktop / `44x44px` coarse touch). | `--gd-info` / `--gd-accent` pill (`<project_slug> · <mode>`) while a turn or export runs. | `--gd-danger` border/text naming invalid project root, binding conflict (`409`), or blocked gate while preserving manual XML copy. | `--gd-warning` gate highlight (`Plan ready`, `Clarification needed`, `PO closure pending`) paired with a gate-specific polite live announcement and browser notification. |
 | **Send to Hands Action** (`.btn-relay-export` on XML cards) | Shown on assistant cards with `xml_count > 0` in bound sessions (`bi-send-arrow-up` + `.sr-only` `"Send to Hands"`). | Disabled with `aria-busy="true"` while `POST /api/sessions/{id}/relay/export` runs. | `--gd-danger` inline status showing exact `409`/`403` gate or path reason; XML copy stays active. | Swaps icon to `bi-check2` (`Exported`) and copies the 1-line `tasks/.relay/inbox/<id>.xml` trigger pointer to clipboard. |
-| **Relay Pause and tmux Driver** (`#btn-relay-pause`, `#relay-paused-badge`, `#relay-driver-select`, `#relay-tmux-window`, `?v=19`) | Pause button hidden while unbound. Driver defaults to inbox. Window defaults to `hands`. | Bound session shows icon-only pause (`bi-pause-circle`, `aria-pressed="false"`, `>=24x24px`, visible `:focus-visible`). | Paused badge uses `--gd-warning` on `--gd-raised` and reads `Paused` or `Paused · <reason>` via `textContent`. Pressed pause uses `--gd-danger` and `bi-play-circle`. tmux fallback surfaces `tmux_warning` inline and keeps XML copy active. | Resume clears the badge, restores `aria-pressed="false"`, and announces the new relay state through the polite live region. |
+| **Relay Pause and tmux Driver** (`#btn-relay-pause`, `#relay-paused-badge`, `#relay-driver-select`, `#relay-tmux-window`, `#relay-delivery-badge`, `?v=20`) | Pause button hidden while unbound. Driver defaults to inbox. Window defaults to `hands`. | Bound session shows icon-only pause (`bi-pause-circle`, `aria-pressed="false"`, `>=24x24px`, visible `:focus-visible`). | Paused badge uses `--gd-warning` on `--gd-raised` and reads `Paused` or `Paused · <reason>` via `textContent`. Pressed pause uses `--gd-danger` and `bi-play-circle`. tmux fallback surfaces `tmux_warning` inline and keeps XML copy active. | Resume clears the badge, restores `aria-pressed="false"`, and announces the new relay state through the polite live region. |

 ### Graphite Desk App Icons & Dual Installable PWA

diff --git a/agents/DECISIONS.md b/agents/DECISIONS.md
index 5971d9a..a57ad86 100644
--- a/agents/DECISIONS.md
+++ b/agents/DECISIONS.md
@@ -386,3 +386,14 @@ Consequences: Generated harness executor copies inherit the same relay protocol
 Rollback: Revert the relay bullets, headings, and discovery mode sentence, then rebuild harness bundles.

 <!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->
+
+## Authorize inbox-pointer Relay Mode and zero-copy-paste QA review chaining
+
+Date: 2026-12-27
+Status: accepted
+Context: Host relay mode can be active while git-tracked cognitive mode stays `manual` and the Hands shell leaves `COGNITIVE_MODE` unset. The executor still told Hands to call `brain_turn` only when relay mode was already visible locally, so inbox-delivered work stopped for a Manager copy-paste QA handoff.
+Decision: A validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes Relay Mode for that handoff. Hands prepends `Handoff-ID:` and chains QA and Code Review through `brain_turn`. Manual Mode fallback happens only when `brain_turn` returns `MODE_LOCKED_MANUAL`. Stop conditions remain `HUMAN_GATE_REQUIRED`, `RELAY_PAUSED`, and `MODE_LOCKED_MANUAL`.
+Consequences: Generated harness executor copies inherit the chaining rule after rebuild. Global harness reinstall stays a post-closure operator step when a handoff forbids host writes.
+Rollback: Revert the inbox-pointer sentences and the chaining rule, then rebuild harness bundles.
+
+<!-- provenance: tasks/in-progress/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md -->
diff --git a/agents/README.md b/agents/README.md
index 64dcdff..d7b3ea8 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -20,7 +20,7 @@ Defines the two OpenCode agent personas for the Cognitive Lead HQ: primary execu
 - Code Mode execution standard: all MCP servers run under `codemode: true`; every tool call routes through `execute` as `tools.<server>.<tool>` with `project_root` on each call, and `brain_turn` results return whole.
 - Manager-facing output contract: plain, technical English Markdown (flat bullets/tables for 3+ parallel items); OpenChamber and OpenUI are retired.
 - Always-English hard gate: the executor thinks, logs, and replies only in simple technical English, never mirrors non-English input, and loads `prompt-refactor` first for non-English, mixed-language, voice-dictated, or raw informal direct messages. Standalone English approval literals bypass that gate unmodified. This contract ships in every generated harness executor copy.
-- Tri-mode relay protocol: in `relay` mode the executor reads provenance-locked inbox pointers under `tasks/.relay/inbox/`, prepends `Handoff-ID:` on follow-up `brain_turn` calls, and stops on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, or `HUMAN_GATE_REQUIRED`. Agent prose names Brain ACP Chat and never couples to the viewer package name.
+- Tri-mode relay protocol: in `relay` mode the executor reads provenance-locked inbox pointers under `tasks/.relay/inbox/`, prepends `Handoff-ID:` on follow-up `brain_turn` calls, and stops on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, or `HUMAN_GATE_REQUIRED`. A validated inbox pointer authorizes Relay Mode even when `.opencode/cognitive-mode.json` defaults to `manual` and shell `COGNITIVE_MODE` is unset. After QA transition, Hands chains QA and Code Review through `brain_turn` without asking the Manager to copy-paste, and falls back to Manual Mode only when `brain_turn` returns `MODE_LOCKED_MANUAL`. Agent prose names Brain ACP Chat and never couples to the viewer package name.
 - Retrospective trigger: on `reflect`, `self-improve`, or `run retrospective`, the executor calls `build_retrospective_digest`, presents the read-only digest, and never exports an HQ issue with `dry_run=False` until the Manager approves that finding row and confirms the duplicate check. The target repository slug is passed at runtime and never hardcoded in the executor.
 - Bounded semantic status icons: Manager-facing Markdown may use at most one restrained status icon per heading or status badge. Machine channels, verdicts, XML, commits, and code stay plain text. Approval gates still reject emoji-only replies.
 - No runtime code here; changes are prompt-contract changes with system-wide effect.
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index c85e253..85b7cab 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -61,7 +61,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -429,7 +429,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -748,6 +748,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
+  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+  - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
+  - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
+  - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
+  - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 ### Saga self-sufficiency (autopilot/auto mode)

diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index 3629af2..adeb1b3 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,14 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-27] ADR-024: Relay gate reason, delivery badge, auto-loop styling, and login workspace a11y
+
+- **Context:** `relay_gate` published a delivery `reason`, but the chat UI ignored it and kept an empty classification label. Successful tmux delivery announced only `Delivered to tmux`, with no target or handoff id. Auto sessions had no loop counter or `.is-auto` state. The hidden `#viewer-view` stayed in the accessibility tree on the login screen.
+- **Decision:** Render `relay_gate.reason` through `setRelayError` and let a non-empty `gate_label` override the classification label, using text only. Show `#relay-delivery-badge` as `Delivered · <target> (<handoff_id>)` or `Exported · <handoff_id>`, and clear it on session switch. Add `.is-auto` and `· loop N/3` while an auto session is not paused. Start `#viewer-view` with `hidden`, `aria-hidden="true"`, and `inert`, and toggle those attributes in `showLogin` and `showChat`. Bump static assets to `?v=20`.
+- **Consequences:** Operators can see why a gate fired, where a handoff landed, and whether an auto loop is active. Login no longer exposes the hidden workspace to assistive tech. Live asset refresh still needs a Manager restart.
+- **Rollback:** Revert `brain-viewer/static/`, the viewer regression test, and this note.
+
+<!-- provenance: tasks/in-progress/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md -->
+
 ## [2026-12-27] ADR-023: Fail-closed clause-aware closure classification and auto-delivery observability

 - **Context:** Raw substring checks treated a negated `custom_context_commit_and_clean_task` reminder, or `fail closed` beside `tasks/completed/`, as closure XML. An approved implementation turn then failed the closure provenance gate and auto-delivery skipped silently. Provenance blocks and delivery exceptions also left no warning log and no SSE `reason`.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 203d1bf..0e8aa5d 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -15,7 +15,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - `tmux_delivery.py` — `SafeTmuxPointerDelivery` writes the `0600` inbox XML first, then pastes only a validated one-line pointer into a verified Hands pane. `driver="tmux"` checks the pane command allowlist and canonical cwd inside `project_root`. `node` is allowed only in the dedicated `tmux_window`. Unsafe panes, paths, triggers, spawn failures, and tmux errors fall back to inbox. Optional `auto_spawn` starts an allowlisted Hands CLI in a detached session or window and never replaces an occupied `bash` or `htop` pane. All tmux calls use list argv and never `shell=True`.
 - `telegram_notifier.py` — Opt-in Bot API Human-Gate notifier. Sends compact HTML with project slug and gate label only, escapes `&`/`<`/`>`, strips U+200C, caps the body at 512 chars, applies a 30s per-`(session_id, gate_kind)` cooldown, and redacts bot tokens from errors. Unconfigured env returns `telegram_unconfigured` with zero HTTP calls.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=19`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) plus pinned `bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI, icon-only chrome controls (`.btn-icon-only` + `.sr-only`), Chrome-installable PWA (`#btn-install-app`, `/manifest.webmanifest`, `pwa_icons.py` pure-stdlib `180`/`192`/`512`/`maskable-512` PNG + SVG icons), Dark/Light `--gd-sans` and `--gd-mono` token parity, persisted `A-`/`100%`/`A+` font zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), `#bv-a11y-status` polite live region, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#relay-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), Project & Relay strip (`#relay-status-bar`, `#relay-project-badge`, `#relay-gate-badge`, `#relay-paused-badge`, `#btn-relay-pause`, `#btn-relay-settings`, `#relay-popover`, `#relay-driver-select`, `#relay-tmux-window`) with `textContent`-only rendering, Pause/Resume kill switch, and `.btn-relay-export` Send to Hands export that copies the `tasks/.relay/inbox/<id>.xml` trigger pointer and surfaces `tmux_warning` on inbox fallback, `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs and `bv_voice_drafts_v1` IndexedDB store, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline multi-voice recording (`#btn-record-voice` with `#voice-count-badge` capability-gated + hybrid `#voice-tray` preserving `#voice-preview-audio` for single clip and `#voice-clips-list` for 2–4 clips + per-clip client Download with sanitized UTC filename + per-session `Map` + fail-soft `bv_voice_drafts_v1` IndexedDB persistence + `#btn-voice-add` up to combined cap 4 + retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `sw.js`, `?v=20`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) plus pinned `bootstrap-icons@1.11.3` CDN CSS with SHA-384 SRI, icon-only chrome controls (`.btn-icon-only` + `.sr-only`), Chrome-installable PWA (`#btn-install-app`, `/manifest.webmanifest`, `pwa_icons.py` pure-stdlib `180`/`192`/`512`/`maskable-512` PNG + SVG icons), Dark/Light `--gd-sans` and `--gd-mono` token parity, persisted `A-`/`100%`/`A+` font zoom (`bv_font_scale_v1`, `[0.85, 1.35]`), `#bv-a11y-status` polite live region, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#relay-popover` -> `#notify-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), Project & Relay strip (`#relay-status-bar`, `#relay-project-badge`, `#relay-gate-badge`, `#relay-delivery-badge`, `#relay-paused-badge`, `#btn-relay-pause`, `#btn-relay-settings`, `#relay-popover`, `#relay-driver-select`, `#relay-tmux-window`) with `textContent`-only rendering, `relay_gate.reason` inline on `#relay-error`, a non-empty gate label overriding the classification label, `#relay-delivery-badge` showing `Delivered · <target> (<handoff_id>)` or `Exported · <handoff_id>`, `.is-auto` plus `· loop N/3` on an active auto session, `#viewer-view` starting `hidden` with `aria-hidden="true"` and `inert`, Pause/Resume kill switch, and `.btn-relay-export` Send to Hands export that copies the `tasks/.relay/inbox/<id>.xml` trigger pointer and surfaces `tmux_warning` on inbox fallback, `#btn-notify-settings` / `#notify-popover` turn alerts with explicit-click permission, privacy-safe `Reply ready` bodies unless preview is enabled, and a `(N) Brain ACP Chat` title badge cleared on focus, visibility, or logout, one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs and `bv_voice_drafts_v1` IndexedDB store, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) plus `pinToBottomOnSessionLoad` settled scroll-to-bottom after `content-visibility` layout + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline multi-voice recording (`#btn-record-voice` with `#voice-count-badge` capability-gated + hybrid `#voice-tray` preserving `#voice-preview-audio` for single clip and `#voice-clips-list` for 2–4 clips + per-clip client Download with sanitized UTC filename + per-session `Map` + fail-soft `bv_voice_drafts_v1` IndexedDB persistence + `#btn-voice-add` up to combined cap 4 + retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

diff --git a/brain-viewer/static/index.html b/brain-viewer/static/index.html
index 95e24e2..50d4712 100644
--- a/brain-viewer/static/index.html
+++ b/brain-viewer/static/index.html
@@ -30,8 +30,8 @@
       integrity="sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+"
       crossorigin="anonymous"
     />
-    <link rel="stylesheet" href="/composer/theme.css?v=19" />
-    <link rel="stylesheet" href="/static/viewer.css?v=19" />
+    <link rel="stylesheet" href="/composer/theme.css?v=20" />
+    <link rel="stylesheet" href="/static/viewer.css?v=20" />
   </head>
   <body>
     <main class="app-root">
@@ -59,7 +59,7 @@
         </form>
       </section>

-      <section id="viewer-view" class="chat-workspace" hidden>
+      <section id="viewer-view" class="chat-workspace" hidden aria-hidden="true" inert>
         <aside id="inbox-sidebar" class="inbox-sidebar" aria-label="Chat inbox">
           <div class="inbox-top">
             <select
@@ -360,6 +360,7 @@
           >
             <span id="relay-project-badge" class="relay-project-badge">Manual · Unbound</span>
             <span id="relay-gate-badge" class="relay-gate-badge" hidden></span>
+            <span id="relay-delivery-badge" class="relay-delivery-badge" hidden></span>
             <span id="relay-paused-badge" class="relay-paused-badge" hidden>Paused</span>
             <button
               type="button"
@@ -756,14 +757,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=19"></script>
-    <script src="/static/safe-markdown.js?v=19"></script>
-    <script src="/static/segmenter.js?v=19"></script>
+    <script src="/composer/openui-preview.js?v=20"></script>
+    <script src="/static/safe-markdown.js?v=20"></script>
+    <script src="/static/segmenter.js?v=20"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=19"></script>
+    <script src="/static/viewer.js?v=20"></script>
   </body>
 </html>
diff --git a/brain-viewer/static/viewer.css b/brain-viewer/static/viewer.css
index adbebfa..2d91328 100644
--- a/brain-viewer/static/viewer.css
+++ b/brain-viewer/static/viewer.css
@@ -1737,6 +1737,7 @@ a:focus-visible {

 .relay-project-badge,
 .relay-gate-badge,
+.relay-delivery-badge,
 .relay-paused-badge {
   background: var(--gd-surface, #141a23);
   border: 1px solid var(--gd-border, #263141);
@@ -1793,6 +1794,24 @@ a:focus-visible {
   display: none;
 }

+.relay-delivery-badge {
+  border-color: var(--gd-success, #34d399);
+  color: var(--gd-success, #34d399);
+  max-width: 16rem;
+  overflow: hidden;
+  text-overflow: ellipsis;
+  white-space: nowrap;
+}
+
+.relay-delivery-badge[hidden] {
+  display: none;
+}
+
+.relay-project-badge.is-auto {
+  border-color: var(--gd-accent, #5eead4);
+  color: var(--gd-accent, #5eead4);
+}
+
 .relay-popover {
   background: var(--gd-surface, #141a23);
   border: 1px solid var(--gd-border, #263141);
diff --git a/brain-viewer/static/viewer.js b/brain-viewer/static/viewer.js
index df53fcc..5890ba0 100644
--- a/brain-viewer/static/viewer.js
+++ b/brain-viewer/static/viewer.js
@@ -86,6 +86,7 @@
   var relayStatusBarEl = document.getElementById("relay-status-bar");
   var relayProjectBadgeEl = document.getElementById("relay-project-badge");
   var relayGateBadgeEl = document.getElementById("relay-gate-badge");
+  var relayDeliveryBadgeEl = document.getElementById("relay-delivery-badge");
   var relayPausedBadgeEl = document.getElementById("relay-paused-badge");
   var btnRelayPauseEl = document.getElementById("btn-relay-pause");
   var relayProjectRootEl = document.getElementById("relay-project-root");
@@ -818,6 +819,18 @@
     }
   }

+  /**
+   * Show or clear the last Hands delivery badge.
+   * Uses textContent and title only so handoff ids cannot inject HTML.
+   */
+  function setRelayDeliveryBadge(text, title) {
+    if (!relayDeliveryBadgeEl) return;
+    var value = String(text || "");
+    relayDeliveryBadgeEl.textContent = value;
+    relayDeliveryBadgeEl.title = String(title || "");
+    relayDeliveryBadgeEl.hidden = !value;
+  }
+
   /** Show an inline relay error without destroying XML copy actions. */
   function setRelayError(message) {
     if (!relayErrorEl) return;
@@ -842,11 +855,18 @@
     var slug = sess.project_slug || "";
     if (classification !== undefined) activeRelayGate = classification || null;
     var gate = activeRelayGate;
+    var paused = Boolean(sess.relay_paused);
+    var autoRounds = Number(sess.auto_hotfix_rounds || 0);
     if (relayProjectBadgeEl) {
       var label = bound ? ((slug || "project") + " · " + mode) : "Manual · Unbound";
+      // Auto loops stay visible on the project badge until the session pauses.
+      if (bound && mode === "auto" && autoRounds > 0) {
+        label += " · loop " + autoRounds + "/3";
+      }
       relayProjectBadgeEl.textContent = label;
-      relayProjectBadgeEl.classList.remove("is-active", "is-error");
+      relayProjectBadgeEl.classList.remove("is-active", "is-error", "is-auto");
       if (inFlight || relayExportBusy) relayProjectBadgeEl.classList.add("is-active");
+      if (bound && mode === "auto" && !paused) relayProjectBadgeEl.classList.add("is-auto");
     }
     if (relayGateBadgeEl) {
       var gateLabel = gate && gate.gate_required ? String(gate.gate_label || "Action required") : "";
@@ -854,7 +874,6 @@
       relayGateBadgeEl.hidden = !gateLabel;
     }
     // Pause badge and toggle use textContent / aria only so Brain labels cannot inject HTML.
-    var paused = Boolean(sess.relay_paused);
     if (relayPausedBadgeEl) {
       var pauseReason = String(sess.relay_pause_reason || "");
       relayPausedBadgeEl.textContent = pauseReason ? "Paused · " + pauseReason : "Paused";
@@ -1586,7 +1605,11 @@
     setAvailableCommands([]);
     updateMediaCapabilities(null);
     loginViewEl.hidden = false;
+    loginViewEl.inert = false;
+    if (typeof loginViewEl.removeAttribute === "function") loginViewEl.removeAttribute("aria-hidden");
     viewerViewEl.hidden = true;
+    viewerViewEl.inert = true;
+    if (typeof viewerViewEl.setAttribute === "function") viewerViewEl.setAttribute("aria-hidden", "true");
     sessionControlsEl.hidden = true;
     btnLogoutEl.hidden = true;
     if (btnSidebarToggleEl) btnSidebarToggleEl.hidden = true;
@@ -1602,7 +1625,11 @@
   function showChat() {
     authenticated = true;
     loginViewEl.hidden = true;
+    loginViewEl.inert = true;
+    if (typeof loginViewEl.setAttribute === "function") loginViewEl.setAttribute("aria-hidden", "true");
     viewerViewEl.hidden = false;
+    viewerViewEl.inert = false;
+    if (typeof viewerViewEl.removeAttribute === "function") viewerViewEl.removeAttribute("aria-hidden");
     sessionControlsEl.hidden = false;
     btnLogoutEl.hidden = false;
     if (btnSidebarToggleEl) btnSidebarToggleEl.hidden = false;
@@ -3069,6 +3096,7 @@
         []
     );
     renderSessionMeta(data.session.meta);
+    setRelayDeliveryBadge("", "");
     renderRelayStrip(data.session, data.active_gate || null, Boolean(data.in_flight));
     feedEl.replaceChildren();
     clearStreamTimer();
@@ -3426,8 +3454,27 @@
     es.addEventListener("relay_gate", function (evt) {
       var data = safeJsonParse(evt.data);
       if (!data || data.session_id !== activeSessionId) return;
-      renderRelayStrip(activeRelaySession, data.classification || { gate_required: true, gate_label: data.gate_label }, false);
-      if (data.gate_label) announceA11y(String(data.gate_label));
+      // A non-empty gate_label overrides the classification label, including delivery errors.
+      var baseGate = data.classification
+        ? {
+            kind: data.classification.kind,
+            gate_required: data.classification.gate_required,
+            gate_label: data.classification.gate_label,
+          }
+        : { gate_required: true, gate_label: data.gate_label || "" };
+      if (data.gate_label) {
+        baseGate.gate_required = true;
+        baseGate.gate_label = String(data.gate_label);
+      }
+      renderRelayStrip(activeRelaySession, baseGate, false);
+      if (data.reason) setRelayError(String(data.reason));
+      var gateText = baseGate.gate_label ? String(baseGate.gate_label) : "";
+      var reasonText = data.reason ? String(data.reason) : "";
+      var announcement = gateText;
+      if (reasonText && announcement.indexOf(reasonText) < 0) {
+        announcement = announcement ? announcement + " " + reasonText : reasonText;
+      }
+      if (announcement) announceA11y(announcement);
       deliverTurnNotification("relay_gate", data);
     });
     es.addEventListener("relay_state", function (evt) {
@@ -3446,12 +3493,23 @@
     es.addEventListener("relay_handoff", function (evt) {
       var data = safeJsonParse(evt.data);
       if (!data || data.session_id !== activeSessionId) return;
+      var handoffId = data.handoff && data.handoff.handoff_id ? String(data.handoff.handoff_id) : "";
+      var target = data.tmux_target ? String(data.tmux_target) : "";
       if (data.tmux_delivered) {
         setRelayError("");
-        announceA11y("Delivered to tmux");
+        renderRelayStrip(activeRelaySession, null, false);
+        var delivered = "Delivered to tmux";
+        if (target && handoffId) delivered = "Delivered · " + target + " (" + handoffId + ")";
+        else if (handoffId) delivered = "Delivered · " + handoffId;
+        setRelayDeliveryBadge(delivered, delivered);
+        announceA11y(delivered);
         return;
       }
       // Fallback warnings stay inline and never hide the manual XML export controls.
+      if (handoffId) {
+        var exported = "Exported · " + handoffId;
+        setRelayDeliveryBadge(exported, data.inbox_relpath ? String(data.inbox_relpath) : exported);
+      }
       if (data.tmux_warning) {
         setRelayError(String(data.tmux_warning));
         announceA11y(String(data.tmux_warning));
@@ -3510,6 +3568,7 @@
     hidePhrasesMenu();
     closeNotifyPopover();
     activeRelayGate = null;
+    setRelayDeliveryBadge("", "");
     closeRelayPopover();
     clearStreamTimer();
     stopReconnectPoll();
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index 7010880..3da6857 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -42,7 +42,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -410,7 +410,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -729,6 +729,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
+  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+  - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
+  - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
+  - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
+  - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 ### Saga self-sufficiency (autopilot/auto mode)

diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index dba2416..42f26da 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -26,7 +26,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -394,7 +394,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -713,6 +713,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
+  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+  - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
+  - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
+  - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
+  - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 ### Saga self-sufficiency (autopilot/auto mode)

diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index c0f183b..1eeb8af 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -26,7 +26,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -394,7 +394,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -713,6 +713,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
+  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+  - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
+  - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
+  - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
+  - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 ### Saga self-sufficiency (autopilot/auto mode)

diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index 092c97d..efc4e65 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -24,7 +24,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -392,7 +392,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -711,6 +711,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
+  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+  - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
+  - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
+  - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
+  - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 ### Saga self-sufficiency (autopilot/auto mode)

diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index c3f3e2f..29b05e6 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -22,7 +22,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -390,7 +390,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -709,6 +709,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
+  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+  - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
+  - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
+  - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
+  - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 ### Saga self-sufficiency (autopilot/auto mode)

diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index ce83998..8be5bbe 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -23,7 +23,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -391,7 +391,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -710,6 +710,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
+  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+  - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
+  - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
+  - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
+  - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 ### Saga self-sufficiency (autopilot/auto mode)

diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index 1802160..ddf75e1 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -22,7 +22,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -390,7 +390,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -709,6 +709,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
+  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+  - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
+  - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
+  - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
+  - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 ### Saga self-sufficiency (autopilot/auto mode)

diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index c85e253..85b7cab 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -61,7 +61,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` QA/review call when `relay` mode is active.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -429,7 +429,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -748,6 +748,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
+  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+  - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
+  - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
+  - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
+  - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

 ### Saga self-sufficiency (autopilot/auto mode)

diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index e43d8d0..63cf8c7 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -122,3 +122,12 @@
 - **Rollback:** Remove the three regression tests and restore the previous classifier and server behavior.

 <!-- provenance: tasks/in-progress/514-fix-closure-xml-classification-and-relay-observability.md -->
+
+## [2026-12-27] ADR-016: Pin relay chaining, viewer feedback, login a11y, and friction venv parity
+
+- **Context:** Inbox-pointer Relay Mode chaining was undocumented, the chat UI ignored relay gate reasons and delivery targets, and the friction suite failed under the brain-bridge venv because `pathspec` lived only in the context-server venv.
+- **Decision:** Add `test_executor_inbox_pointer_authorizes_relay_qa_review_chaining` and `test_node_viewer_js_relay_reason_delivery_badge_auto_and_login_a11y`. Teach `_load_context_server()` to append `mcp-context-server/.venv` site-packages when `pathspec` is missing.
+- **Consequences:** A regression that restores copy-paste QA handoff, drops relay delivery feedback, or reintroduces the `pathspec` import failure fails offline.
+- **Rollback:** Remove the two regression tests and restore the previous friction loader.
+
+<!-- provenance: tasks/in-progress/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md -->
diff --git a/tests/README.md b/tests/README.md
index bc0d2bd..600c94d 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -16,12 +16,13 @@ Offline-only verification suite for the HQ platform: Brain Bridge turns, capabil
 - `test_executor_recovery_gate.py` — Pins mandatory recovery for omitted, truncated, and Brain-pointered output.
 - `test_brain_orchestration_skill.py` — Pins Brain participants, seats, stages, gates, and portable authority wording.
 - `test_brain_relay_v2.py` — Clean-room relay client: loopback guards, export provenance, `RELAY_PAUSED` split, and `Handoff-ID:` ack spin guard.
-- `test_brain_viewer.py` — Includes fail-closed closure classification for negated tool mentions, `fail closed` scans, and adversarial clause-break bypasses.
+- `test_brain_viewer.py` — Includes fail-closed closure classification for negated tool mentions, `fail closed` scans, adversarial clause-break bypasses, and a Node matrix for relay gate reason, delivery badge, auto-loop styling, and login workspace a11y.
 - `test_brain_viewer_relay_delivery.py` — Safe tmux pointer delivery, pause/spin guards, Telegram gates, AST launch-dependency parity, prompt SSE shutdown, `cogntive:agent` pane acceptance, approved auto-delivery of implementation XML that only negates the closure tool, and warning-log plus SSE `reason` coverage for provenance blocks and delivery errors.
 - `test_stage_prompts.py` — Stage routing, runtime freshness fallback, assembler freshness gate, and release ordering.
 - `test_session_lifecycle.py` / `test_loop_guard.py` — Session ledger lifecycle and spin-guard hashing.
 - `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
-- `test_friction_sensor.py` — Offline friction recording, digest aggregation, Manager-gated export, and fail-soft QA/commit/relay hooks.
+- `test_friction_sensor.py` — Offline friction recording, digest aggregation, Manager-gated export, and fail-soft QA/commit/relay hooks. `_load_context_server()` appends the context-server venv site-packages when `pathspec` is missing from the active test venv.
+- `test_prompt_sync.py` — Also pins inbox-pointer Relay Mode authorization and zero-copy-paste QA/review chaining in the executor and generated harness copies.
 - `test_litellm_double.py` — the shared offline LiteLLM double every Brain suite scripts through.
 - `golden/` — Golden fixtures for deterministic comparisons.

diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 03e5cd0..41d420b 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -983,10 +983,10 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert 'integrity="sha384-' in index_html
     assert 'crossorigin="anonymous"' in index_html
     assert "vendor/bootstrap.min.css" not in index_html
-    assert "?v=19" in index_html
-    assert "/composer/theme.css?v=19" in index_html
-    assert "/static/viewer.css?v=19" in index_html
-    assert "/static/viewer.js?v=19" in index_html
+    assert "?v=20" in index_html
+    assert "/composer/theme.css?v=20" in index_html
+    assert "/static/viewer.css?v=20" in index_html
+    assert "/static/viewer.js?v=20" in index_html
     assert 'id="btn-notify-settings"' in index_html
     assert 'id="notify-popover"' in index_html
     notify_btn = index_html.split('id="btn-notify-settings"', 1)[1].split("</button>", 1)[0]
@@ -5294,7 +5294,7 @@ def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
     node = shutil.which("node")
     assert node, "node required"
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
-    assert "?v=19" in index_html
+    assert "?v=20" in index_html
     assert 'id="btn-paste-clipboard"' in index_html
     assert 'id="btn-quick-phrases"' in index_html
     assert 'id="phrases-menu"' in index_html
@@ -8149,3 +8149,337 @@ def test_gate_classifier_closure_negation_and_adversarial_bypasses() -> None:
     for body in adversarial:
         classified = classify_assistant_message(_implementation_xml(body))
         assert classified["kind"] == "HANDS_CLOSURE", body
+
+
+def test_node_viewer_js_relay_reason_delivery_badge_auto_and_login_a11y() -> None:
+    """Happy/Boundary/Negative matrix for relay reason, delivery badge, auto loop, and login a11y."""
+    import re
+
+    node = shutil.which("node")
+    assert node, "node required"
+    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
+    viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
+    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
+
+    # D8 static contract: hidden workspace stays out of the accessibility tree.
+    viewer_tag = index_html.split('id="viewer-view"', 1)[1].split(">", 1)[0]
+    assert "hidden" in viewer_tag
+    assert 'aria-hidden="true"' in viewer_tag
+    assert "inert" in viewer_tag
+    assert 'id="relay-delivery-badge"' in index_html
+    for tag in re.findall(r"<i\b[^>]*>", index_html):
+        if "bi" in tag:
+            assert 'aria-hidden="true"' in tag, tag
+    assert "relay-delivery-badge" in viewer_js
+    assert "data.reason" in viewer_js
+    assert ".relay-delivery-badge" in viewer_css
+    assert ".is-auto" in viewer_css
+
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+    process.on("unhandledRejection", (e) => { throw e; });
+
+    function makeEl(tag, id) {
+      const listeners = {};
+      const attrs = {};
+      const classes = new Set();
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
+        querySelector(sel) {
+          const want = String(sel || "");
+          const walk = (node) => {
+            if (!node) return null;
+            const cls = String(node.className || "");
+            if (want.charAt(0) === "." && cls.split(/\s+/).indexOf(want.slice(1)) >= 0) return node;
+            const kids = node.children || [];
+            for (let i = 0; i < kids.length; i++) {
+              const hit = walk(kids[i]);
+              if (hit) return hit;
+            }
+            return null;
+          };
+          return walk(el);
+        },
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
+      "relay-gate-badge","relay-delivery-badge","relay-paused-badge","btn-relay-pause",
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
+    elements["relay-gate-badge"].hidden = true;
+    elements["relay-error"].hidden = true;
+    elements["viewer-view"].hidden = true;
+    elements["viewer-view"].inert = true;
+    elements["viewer-view"].setAttribute("aria-hidden", "true");
+
+    const esInstances = [];
+    const autoSession = {
+      session_id: "s1", harness: "agy", title: "One", updated_at: "2026-12-26T00:00:02Z",
+      config_options: [], meta: {}, pinned: false, archived: false,
+      project_root: "/tmp/proj", project_slug: "proj", relay_mode: "auto",
+      relay_paused: false, auto_hotfix_rounds: 2, hands_target: { driver: "tmux", tmux_session: "cogntive" }
+    };
+    const otherSession = {
+      session_id: "s2", harness: "agy", title: "Two", updated_at: "2026-12-26T00:00:01Z",
+      config_options: [], meta: {}, pinned: false, archived: false,
+      project_root: "", project_slug: "", relay_mode: "manual", hands_target: {}
+    };
+    const sessions = [autoSession, otherSession];
+    const sandbox = {
+      console, URL, URLSearchParams, Map, Set, Date, Promise, JSON, encodeURIComponent, TextEncoder,
+      AbortController: class { constructor() { this.signal = {}; } abort() {} },
+      setTimeout, clearTimeout, setInterval: () => 1, clearInterval() {},
+      requestAnimationFrame: fn => { fn(); return 1; },
+      cancelAnimationFrame() {},
+      localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
+      addEventListener() {},
+      navigator: {
+        clipboard: { writeText: () => Promise.resolve() },
+        serviceWorker: { register: () => Promise.resolve({}) },
+      },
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
+        if (path === "/api/session") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
+        }
+        if (path === "/api/harnesses") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
+        }
+        if (path === "/api/sessions") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions })) });
+        }
+        if (path === "/api/logout") {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+        }
+        if (path.indexOf("/api/sessions/s2") === 0) {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: otherSession, messages: [], commands: [], has_more: false, oldest_seq: null, total_messages: 0, in_flight: false, active_gate: null })) });
+        }
+        if (path.indexOf("/api/sessions/s1") === 0) {
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: autoSession, messages: [], commands: [], has_more: false, oldest_seq: null, total_messages: 0, in_flight: false, active_gate: null })) });
+        }
+        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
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
+    const flush = async () => { for (let i = 0; i < 20; i++) await new Promise(r => setImmediate(r)); };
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
+    function emitSse(name, data) {
+      const es = esInstances[esInstances.length - 1];
+      assert(es, "sse missing");
+      (es.listeners[name] || []).forEach(fn => fn({ data: JSON.stringify(data) }));
+    }
+
+    (async () => {
+      await flush();
+      // D8 chat state after authenticated boot.
+      assert.strictEqual(elements["login-view"].hidden, true);
+      assert.strictEqual(elements["login-view"].getAttribute("aria-hidden"), "true");
+      assert.strictEqual(elements["login-view"].inert, true);
+      assert.strictEqual(elements["viewer-view"].hidden, false);
+      assert.notStrictEqual(elements["viewer-view"].getAttribute("aria-hidden"), "true");
+      assert.strictEqual(elements["viewer-view"].inert, false);
+
+      // D4 happy: auto session shows is-auto and loop count.
+      assert.strictEqual(elements["relay-project-badge"].classList.contains("is-auto"), true);
+      assert.ok(String(elements["relay-project-badge"].textContent).indexOf("· loop 2/3") >= 0);
+
+      // D4 boundary: pause removes is-auto.
+      emitSse("relay_state", { session_id: "s1", session: Object.assign({}, autoSession, { relay_paused: true, relay_pause_reason: "spin" }) });
+      await flush();
+      assert.strictEqual(elements["relay-project-badge"].classList.contains("is-auto"), false);
+      emitSse("relay_state", { session_id: "s1", session: autoSession });
+      await flush();
+
+      // D2 happy + XSS negative: non-empty gate_label overrides empty classification label.
+      const gateLabel = "Relay delivery failed: <img src=x> tmux pane missing";
+      const reason = "<script>alert(1)</script> tmux pane missing";
+      emitSse("relay_gate", {
+        session_id: "s1",
+        classification: { kind: "HANDS_DISCOVERY", gate_required: false, gate_label: "" },
+        gate_label: gateLabel,
+        reason: reason,
+      });
+      await flush();
+      assert.strictEqual(elements["relay-gate-badge"].hidden, false);
+      assert.strictEqual(elements["relay-gate-badge"].textContent, gateLabel);
+      assert.strictEqual(elements["relay-gate-badge"].innerHTMLWrites, 0);
+      assert.strictEqual(elements["relay-error"].hidden, false);
+      assert.strictEqual(elements["relay-error"].textContent, reason);
+      assert.strictEqual(elements["relay-error"].innerHTMLWrites, 0);
+      const announced = String(elements["bv-a11y-status"].textContent || "");
+      assert.ok(announced.indexOf(gateLabel) >= 0);
+      assert.ok(announced.indexOf(reason) >= 0);
+
+      // D3 happy delivery clears stale gate and error, then shows target and handoff id.
+      emitSse("relay_handoff", {
+        session_id: "s1",
+        tmux_delivered: true,
+        tmux_target: "cogntive:agent",
+        handoff: { handoff_id: "hoff_abc123" },
+        inbox_relpath: "tasks/.relay/inbox/hoff_abc123.xml",
+      });
+      await flush();
+      assert.strictEqual(elements["relay-delivery-badge"].hidden, false);
+      assert.strictEqual(elements["relay-delivery-badge"].textContent, "Delivered · cogntive:agent (hoff_abc123)");
+      assert.strictEqual(elements["relay-delivery-badge"].title, "Delivered · cogntive:agent (hoff_abc123)");
+      assert.strictEqual(elements["relay-error"].hidden, true);
+      assert.strictEqual(elements["relay-gate-badge"].hidden, true);
+
+      // D3 session isolation: switching sessions clears the delivery badge.
+      const s2Btn = findByClass(elements["session-tabs"], "session-tab-btn").find(btn => String(btn.textContent || "").indexOf("Two") >= 0 || findByClass(btn, "session-tab-title").some(t => String(t.textContent || "") === "Two"));
+      assert.ok(s2Btn, "second session tab must render");
+      s2Btn.click();
+      await flush();
+      assert.strictEqual(elements["relay-delivery-badge"].hidden, true);
+      assert.strictEqual(elements["relay-delivery-badge"].textContent, "");
+
+      // Return to the auto session before the fallback case.
+      const s1Btn = findByClass(elements["session-tabs"], "session-tab-btn").find(btn => String(btn.textContent || "").indexOf("One") >= 0 || findByClass(btn, "session-tab-title").some(t => String(t.textContent || "") === "One"));
+      assert.ok(s1Btn, "first session tab must render");
+      s1Btn.click();
+      await flush();
+
+      // D3 fallback keeps the warning and shows the exported handoff id.
+      emitSse("relay_handoff", {
+        session_id: "s1",
+        tmux_delivered: false,
+        tmux_warning: "pane busy",
+        handoff: { handoff_id: "hoff_abc123" },
+        inbox_relpath: "tasks/.relay/inbox/hoff_abc123.xml",
+      });
+      await flush();
+      assert.strictEqual(elements["relay-delivery-badge"].hidden, false);
+      assert.strictEqual(elements["relay-delivery-badge"].textContent, "Exported · hoff_abc123");
+      assert.strictEqual(elements["relay-error"].textContent, "pane busy");
+
+      // D8 logout restores the login tree and hides the workspace.
+      elements["btn-logout"].click();
+      await flush();
+      assert.strictEqual(elements["login-view"].hidden, false);
+      assert.notStrictEqual(elements["login-view"].getAttribute("aria-hidden"), "true");
+      assert.strictEqual(elements["login-view"].inert, false);
+      assert.strictEqual(elements["viewer-view"].hidden, true);
+      assert.strictEqual(elements["viewer-view"].getAttribute("aria-hidden"), "true");
+      assert.strictEqual(elements["viewer-view"].inert, true);
+
+      console.log("BRAIN_RELAY_FEEDBACK_OK");
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
+    assert res.returncode == 0, res.stderr + res.stdout
+    assert "BRAIN_RELAY_FEEDBACK_OK" in res.stdout, res.stderr + res.stdout
+
diff --git a/tests/test_brain_viewer_relay_delivery.py b/tests/test_brain_viewer_relay_delivery.py
index 29e90b3..0db71d8 100644
--- a/tests/test_brain_viewer_relay_delivery.py
+++ b/tests/test_brain_viewer_relay_delivery.py
@@ -1118,7 +1118,7 @@ def test_node_viewer_js_v19_pause_driver_window_and_sse() -> None:
     assert node, "node required"
     index_html = (STATIC / "index.html").read_text(encoding="utf-8")
     viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
-    assert "?v=19" in index_html
+    assert "?v=20" in index_html
     assert 'id="btn-relay-pause"' in index_html
     assert 'id="relay-paused-badge"' in index_html
     assert 'id="relay-driver-select"' in index_html
diff --git a/tests/test_friction_sensor.py b/tests/test_friction_sensor.py
index 2b52859..eaaa423 100644
--- a/tests/test_friction_sensor.py
+++ b/tests/test_friction_sensor.py
@@ -529,7 +529,17 @@ def _git_repo(root: Path) -> None:


 def _load_context_server():
-    import importlib
+    """Load mcp-context-server/server.py cleanly even under sibling service venvs."""
+    import importlib.util
+
+    # Sibling venvs (e.g. mcp-brain-bridge/.venv) may lack mcp-context-server's pathspec dep.
+    if importlib.util.find_spec("pathspec") is None:
+        context_lib = REPO_ROOT / "mcp-context-server" / ".venv" / "lib"
+        if context_lib.is_dir():
+            for site_pkg in sorted(context_lib.glob("python*/site-packages")):
+                site_str = str(site_pkg)
+                if site_pkg.is_dir() and site_str not in sys.path:
+                    sys.path.append(site_str)

     server_path = REPO_ROOT / "mcp-context-server" / "server.py"
     spec = importlib.util.spec_from_file_location("context_server_friction", server_path)
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index e2e532f..dc50df0 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -1741,3 +1741,30 @@ def test_self_improvement_sensor_and_workspace_body_file_contract():
         REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "04-archive.md"
     )
     assert "build_retrospective_digest" in archive
+
+
+def test_executor_inbox_pointer_authorizes_relay_qa_review_chaining() -> None:
+    """Inbox pointers must authorize Relay Mode chaining even when git mode stays manual."""
+    copies = [
+        EXECUTOR,
+        REPO / "harnesses" / "cognitive-lead-cursor" / "agents" / "cognitive-executor.md",
+        REPO / "harnesses" / "cognitive-lead-opencode" / "agents" / "cognitive-executor.md",
+        REPO / "harnesses" / "cognitive-lead-grok" / "agents" / "cognitive-executor.md",
+    ]
+    for path in copies:
+        text = _read(path)
+        lower = text.lower()
+        assert "Execute relay handoff tasks/.relay/inbox/" in text, path
+        assert "cognitive-mode.json" in text, path
+        assert "manual" in lower, path
+        assert "COGNITIVE_MODE" in text, path
+        assert "unset" in lower, path
+        assert "Relay Mode" in text, path
+        assert "Handoff-ID:" in text, path
+        assert "brain_turn" in text, path
+        assert "QA" in text and "Code Review" in text, path
+        assert "copy-paste" in lower, path
+        assert "MODE_LOCKED_MANUAL" in text, path
+        assert "only if" in lower or "only when" in lower, path
+        assert "brain-viewer" not in text, path
+        assert "Task 515" not in text, path
```
<!-- END_GIT_DIFF -->
