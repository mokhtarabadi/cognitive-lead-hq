# Task 517: Relay human-gate idle contract and closure provenance

**File:** `tasks/qa/517-relay-human-gate-idle-and-closure-provenance.md`
**Source:** orchestrator
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-27T15:53:43Z
**Estimate:** 1.5h
**Deadline:** 2026-12-27
**Started:** 2026-12-27T15:49:15Z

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



## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 0c0919f..9ca4de3 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -32,6 +32,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 517 — Relay human-gate idle and closure provenance (2026-12-27):** Relay Mode no longer sends Hands to the shell question tool on a human gate. `relay_v2.py` returns `hands_action` and an idle footer. A blocked unexported closure XML no longer hides `PO_REVIEW_PENDING`, while an authorized closure remains single-use.
+
 - **Task 516 — Hidden login glyph leak and delivery-badge cleanup (2026-12-27):** CSS now forces `display: none !important` on `[hidden]`, `#viewer-view[hidden]`, and `.chat-workspace[hidden]`, and suppresses `[hidden] .bi::before` so the 37 hidden workspace icon glyphs stay out of the login accessibility tree. `showLogin()` also clears `#relay-working-badge` and `#relay-delivery-badge`. QA hotfix: `selectSession()` no longer races a second `/relay` read, elapsed time parses ISO-8601 stamps, and `relay_handoff_acked` ignores a missing or foreign `session_id`.

 - **Task 515 — Full-auto relay chaining, Brain ACP Chat UI feedback, and test venv parity (2026-12-27):** a validated inbox pointer now authorizes Relay Mode QA and Code Review chaining even when git mode stays `manual`. Brain ACP Chat `?v=20` shows relay gate reasons, delivery target and handoff id, auto-loop state, and login workspace `aria-hidden` plus `inert`. The friction suite discovers `pathspec` from the context-server venv.
diff --git a/agents/DECISIONS.md b/agents/DECISIONS.md
index a57ad86..b5b3155 100644
--- a/agents/DECISIONS.md
+++ b/agents/DECISIONS.md
@@ -1,3 +1,14 @@
+## Relay Human-Gate Idle Rule
+
+Date: 2026-12-27
+Status: accepted
+Context: Relay Mode still inherited the automatic review-approval relay, so Hands asked for closure approval in the shell. That answer arrived as a Hands turn and did not satisfy Brain ACP Chat provenance.
+Decision: Scope `### Review-approval relay (automatic mode)` to direct automatic mode only. Add a Human-Gate Idle Rule to `### Relay Mode Protocol`: on `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, plan approval, or clarification, Hands must not call the shell `question` tool, must not ask for approval in the terminal, and must stop idle until the next inbox pointer. Regenerate all 8 harness executor copies from this source.
+Consequences: Relay approvals stay in Brain ACP Chat. Direct automatic mode keeps the question-tool relay unchanged.
+Rollback: Remove the scope guard and idle rule, then regenerate harness copies.
+
+<!-- provenance: tasks/in-progress/517-relay-human-gate-idle-and-closure-provenance.md -->
+
 ## Retrospective Digest Trigger Without Autonomous Export

 Date: 2026-12-27
diff --git a/agents/README.md b/agents/README.md
index d7b3ea8..52dd2cd 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -21,6 +21,7 @@ Defines the two OpenCode agent personas for the Cognitive Lead HQ: primary execu
 - Manager-facing output contract: plain, technical English Markdown (flat bullets/tables for 3+ parallel items); OpenChamber and OpenUI are retired.
 - Always-English hard gate: the executor thinks, logs, and replies only in simple technical English, never mirrors non-English input, and loads `prompt-refactor` first for non-English, mixed-language, voice-dictated, or raw informal direct messages. Standalone English approval literals bypass that gate unmodified. This contract ships in every generated harness executor copy.
 - Tri-mode relay protocol: in `relay` mode the executor reads provenance-locked inbox pointers under `tasks/.relay/inbox/`, prepends `Handoff-ID:` on follow-up `brain_turn` calls, and stops on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, or `HUMAN_GATE_REQUIRED`. A validated inbox pointer authorizes Relay Mode even when `.opencode/cognitive-mode.json` defaults to `manual` and shell `COGNITIVE_MODE` is unset. After QA transition, Hands chains QA and Code Review through `brain_turn` without asking the Manager to copy-paste, and falls back to Manual Mode only when `brain_turn` returns `MODE_LOCKED_MANUAL`. Agent prose names Brain ACP Chat and never couples to the viewer package name.
+- Relay human-gate idle: the review-approval question-tool relay applies only to direct `automatic` mode. On a Relay human gate, Hands prints one idle status line and waits for the next Brain ACP Chat inbox pointer. It does not call the shell `question` tool or relay a terminal approval.
 - Retrospective trigger: on `reflect`, `self-improve`, or `run retrospective`, the executor calls `build_retrospective_digest`, presents the read-only digest, and never exports an HQ issue with `dry_run=False` until the Manager approves that finding row and confirms the duplicate check. The target repository slug is passed at runtime and never hardcoded in the executor.
 - Bounded semantic status icons: Manager-facing Markdown may use at most one restrained status icon per heading or status badge. Machine channels, verdicts, XML, commits, and code stay plain text. Approval gates still reject emoji-only replies.
 - No runtime code here; changes are prompt-contract changes with system-wide effect.
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index 85b7cab..21f433a 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -184,7 +184,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked. The terminal `question`-tool requirement applies to direct `automatic` mode only — in `relay` mode (including validated inbox-pointer relay turns), Hands MUST NOT invoke the shell `question` tool for Brain approvals, clarifications, or `PO_REVIEW_PENDING`.

 ## Subagent Delegation for Context Discovery

@@ -664,6 +664,8 @@ needs no extra machinery.

 ### Review-approval relay (automatic mode)

+**Scope guard (direct automatic mode only — NOT relay mode):** This section applies ONLY to direct `automatic` mode without Brain ACP Chat. When `relay` mode is active (via `.opencode/cognitive-mode.json`, `COGNITIVE_MODE=relay`, or a validated inbox pointer `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`), skip this section completely, NEVER call the shell `question` tool on `PO_REVIEW_PENDING`, and follow `### Relay Mode Protocol` instead.
+
 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
 STOP — the file stays in `tasks/qa/`. When the Manager answers through the question tool, the next `brain_turn` must carry the complete result envelope verbatim in a clearly labeled `Question-tool answer (verbatim)` block. Do not paraphrase, summarize, normalize, truncate, or strip the envelope. Keep the required mode line, full active task context, and the Brain instruction outside the unchanged block. The surrounding mode line, task context, and instruction do not invalidate the answer envelope. Accept ONLY the exact standalone Manager answers "Approved for closure" or "Close task" (case-insensitive on these two phrases), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. These never count: "good", "thanks", "ok", "okay", "yes", "done", "fine",
@@ -755,6 +757,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
+1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
+2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
+3. Output one short status line naming the gate label (for example, `Waiting in Brain ACP Chat for Manager action (<gate_label>). Hands is now idle.`) and STOP immediately.
+4. Stay idle until Brain ACP Chat delivers the next `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer after the Manager replies in Brain ACP Chat.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index e613f42..af64861 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,14 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-27] ADR-026: Split blocked closure XML from the authorized closure boundary
+
+- **Context:** `verify_export_provenance` treated every preceding `HANDS_CLOSURE` as a task boundary. A premature closure export that returned `409` then hid the active `PO_REVIEW_PENDING`, so a later Manager `Approved for closure` could not unlock the legitimate closure XML.
+- **Decision:** Replace the closure boundary scan with a forward state machine in `brain-viewer/relay.py`. An unauthorized `HANDS_CLOSURE` clears only the previous Manager literal and leaves `PO_REVIEW_PENDING` visible. An authorized `HANDS_CLOSURE`, `HANDS_IMPLEMENTATION`, or `HANDS_HOTFIX` resets the review boundary. The public function signature and `store.py` stay unchanged.
+- **Consequences:** A Manager closure approval after a blocked closure can export without a second review. Replay after an authorized closure still fails closed.
+- **Rollback:** Restore the previous `last_boundary_idx` scan in `verify_export_provenance`.
+
+<!-- provenance: tasks/in-progress/517-relay-human-gate-idle-and-closure-provenance.md -->
+
 ## [2026-12-27] ADR-025: Harness-agnostic Hands Working lamp, runtime relay directive, and hidden login guard

 - **Context:** Operators could not see whether Hands was still working after a relay delivery. Manual Brain prompts still asked the Manager to copy-paste XML even in assisted or auto sessions. The login accessibility tree still exposed 37 Bootstrap icon `::before` glyphs from the hidden `#viewer-view`, even though HEAD CSS already forced `[hidden] { display: none !important; }`.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 620fa76..109d50d 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -11,7 +11,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, a sliding login rate limiter, loopback Bearer helpers (`TOKEN_PREFIX` `bv_tok_`, `mint_api_token`, `extract_bearer_token`, `is_loopback_direct_request`), and same-origin CSRF helper `check_same_origin_request`.
 - `gate_classifier.py` — Pure stdlib CommonMark-aware Hands XML extractor (`hands_discovery_task`, `hands_implementation_task`, `hands_combined_task`), exact English approval-literal guards (`approved` for plans; `Approved for closure` / `Close task` for closure), and deterministic assistant-message gate classification. Closure classification is fail-closed and clause-aware via `_is_closure_task_xml`: a negated closure-tool mention or a `fail closed` scan of `tasks/completed/` stays implementation XML, while any affirmative closure-tool call, or a non-negated completed path plus an explicit closed-status directive, stays closure.
-- `relay.py` — Stdlib project-root validation, worktree-safe slug derivation, Hands target validation, provenance gate for inbox export, `HandsDeliveryPort`, and symlink-safe `InboxFileDelivery` under `tasks/.relay/inbox` (`0600` files, `0700` dirs).
+- `relay.py` — Stdlib project-root validation, worktree-safe slug derivation, Hands target validation, provenance gate for inbox export, `HandsDeliveryPort`, and symlink-safe `InboxFileDelivery` under `tasks/.relay/inbox` (`0600` files, `0700` dirs). Closure provenance keeps `PO_REVIEW_PENDING` after a blocked unexported `HANDS_CLOSURE`, while an authorized closure, a later implementation, or a later hotfix still resets the review boundary. Any prior `HANDS_CLOSURE` clears an earlier Manager closure literal, so a new closure XML needs a fresh Manager approval.
 - `tmux_delivery.py` — `SafeTmuxPointerDelivery` writes the `0600` inbox XML first, then pastes only a validated one-line pointer into a verified Hands pane. `driver="tmux"` checks the pane command allowlist and canonical cwd inside `project_root`. `node` is allowed only in the dedicated `tmux_window`. Unsafe panes, paths, triggers, spawn failures, and tmux errors fall back to inbox. Optional `auto_spawn` starts an allowlisted Hands CLI in a detached session or window and never replaces an occupied `bash` or `htop` pane. All tmux calls use list argv and never `shell=True`.
 - `telegram_notifier.py` — Opt-in Bot API Human-Gate notifier. Sends compact HTML with project slug and gate label only, escapes `&`/`<`/`>`, strips U+200C, caps the body at 512 chars, applies a 30s per-`(session_id, gate_kind)` cooldown, and redacts bot tokens from errors. Unconfigured env returns `telegram_unconfigured` with zero HTTP calls.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
diff --git a/brain-viewer/relay.py b/brain-viewer/relay.py
index 28ec0cf..8c0f00a 100644
--- a/brain-viewer/relay.py
+++ b/brain-viewer/relay.py
@@ -242,43 +242,52 @@ def verify_export_provenance(
         return True, None, str(latest_user.get("message_id") or "") or None

     if kind == "HANDS_CLOSURE":
-        # Scope the gate to the current task: ignore PO review and approval from earlier Hands XML.
-        last_boundary_idx = -1
-        for idx, msg in enumerate(preceding):
-            if msg.get("role") == "assistant" and _message_kind(msg) in (
-                "HANDS_CLOSURE",
-                "HANDS_IMPLEMENTATION",
-            ):
-                last_boundary_idx = idx
-        scoped = preceding[last_boundary_idx + 1 :]
-        po_idx = None
-        for idx, msg in enumerate(scoped):
-            if msg.get("role") != "assistant":
-                continue
-            content = str(msg.get("content") or "")
-            if msg.get("gate_state") == "HUMAN_GATE_PO_REVIEW" or "PO_REVIEW_PENDING" in content:
-                po_idx = idx
-        if po_idx is None:
-            return (
-                False,
-                "Closure XML requires PO_REVIEW_PENDING followed by explicit Manager 'Approved for closure' or 'Close task'",
-                None,
-            )
-        approval_msg: dict[str, Any] | None = None
-        for msg in scoped[po_idx + 1 :]:
-            if (
-                msg.get("role") == "user"
-                and msg.get("sender") == "manager"
-                and is_closure_approval_literal(str(msg.get("content") or ""))
-            ):
-                approval_msg = msg
-        if approval_msg is None:
-            return (
-                False,
-                "Closure XML requires PO_REVIEW_PENDING followed by explicit Manager 'Approved for closure' or 'Close task'",
-                None,
-            )
-        return True, None, str(approval_msg.get("message_id") or "") or None
+        # Forward state machine separates two fail-closed provenance invariants:
+        # 1. Task-closure boundary: HANDS_IMPLEMENTATION, HANDS_HOTFIX, or an
+        #    authorized HANDS_CLOSURE (already preceded by PO_REVIEW_PENDING +
+        #    Manager closure literal) resets seen_po_review so prior reviews
+        #    cannot be replayed across tasks. An unauthorized/blocked HANDS_CLOSURE
+        #    never had Manager approval, so it MUST NOT erase the active task's
+        #    PO_REVIEW_PENDING.
+        # 2. Single-use Manager approval: ANY preceding HANDS_CLOSURE clears any
+        #    earlier Manager closure approval so a new closure XML always needs
+        #    a Manager literal after both PO_REVIEW_PENDING and prior closure XML.
+        seen_po_review = False
+        has_manager_approval = False
+        approved_by: str | None = None
+        for msg in preceding:
+            role = str(msg.get("role") or "")
+            if role == "assistant":
+                prev_kind = _message_kind(msg)
+                if prev_kind in ("HANDS_IMPLEMENTATION", "HANDS_HOTFIX"):
+                    seen_po_review = False
+                    has_manager_approval = False
+                    approved_by = None
+                    continue
+                if prev_kind == "HANDS_CLOSURE":
+                    # Only an authorized prior closure consumes the review boundary.
+                    if seen_po_review and has_manager_approval:
+                        seen_po_review = False
+                    has_manager_approval = False
+                    approved_by = None
+                    continue
+                # Preserve the exact PO_REVIEW_PENDING detection already used in this module.
+                content = str(msg.get("content") or "")
+                if msg.get("gate_state") == "HUMAN_GATE_PO_REVIEW" or "PO_REVIEW_PENDING" in content:
+                    seen_po_review = True
+                    has_manager_approval = False
+                    approved_by = None
+            elif role == "user" and str(msg.get("sender") or "") == "manager":
+                if seen_po_review and is_closure_approval_literal(str(msg.get("content") or "")):
+                    has_manager_approval = True
+                    approved_by = str(msg.get("message_id") or "") or None
+        if seen_po_review and has_manager_approval:
+            return True, None, approved_by
+        return (
+            False,
+            "Closure XML requires PO_REVIEW_PENDING followed by explicit Manager 'Approved for closure' or 'Close task'",
+            None,
+        )

     return False, "export kind is not allowed", None

diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index 3da6857..d26efd4 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -165,7 +165,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked. The terminal `question`-tool requirement applies to direct `automatic` mode only — in `relay` mode (including validated inbox-pointer relay turns), Hands MUST NOT invoke the shell `question` tool for Brain approvals, clarifications, or `PO_REVIEW_PENDING`.

 ## Subagent Delegation for Context Discovery

@@ -645,6 +645,8 @@ needs no extra machinery.

 ### Review-approval relay (automatic mode)

+**Scope guard (direct automatic mode only — NOT relay mode):** This section applies ONLY to direct `automatic` mode without Brain ACP Chat. When `relay` mode is active (via `.opencode/cognitive-mode.json`, `COGNITIVE_MODE=relay`, or a validated inbox pointer `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`), skip this section completely, NEVER call the shell `question` tool on `PO_REVIEW_PENDING`, and follow `### Relay Mode Protocol` instead.
+
 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
 STOP — the file stays in `tasks/qa/`. When the Manager answers through the question tool, the next `brain_turn` must carry the complete result envelope verbatim in a clearly labeled `Question-tool answer (verbatim)` block. Do not paraphrase, summarize, normalize, truncate, or strip the envelope. Keep the required mode line, full active task context, and the Brain instruction outside the unchanged block. The surrounding mode line, task context, and instruction do not invalidate the answer envelope. Accept ONLY the exact standalone Manager answers "Approved for closure" or "Close task" (case-insensitive on these two phrases), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. These never count: "good", "thanks", "ok", "okay", "yes", "done", "fine",
@@ -736,6 +738,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
+1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
+2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
+3. Output one short status line naming the gate label (for example, `Waiting in Brain ACP Chat for Manager action (<gate_label>). Hands is now idle.`) and STOP immediately.
+4. Stay idle until Brain ACP Chat delivers the next `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer after the Manager replies in Brain ACP Chat.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index 42f26da..ec24701 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -149,7 +149,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked. The terminal `question`-tool requirement applies to direct `automatic` mode only — in `relay` mode (including validated inbox-pointer relay turns), Hands MUST NOT invoke the shell `question` tool for Brain approvals, clarifications, or `PO_REVIEW_PENDING`.

 ## Subagent Delegation for Context Discovery

@@ -629,6 +629,8 @@ needs no extra machinery.

 ### Review-approval relay (automatic mode)

+**Scope guard (direct automatic mode only — NOT relay mode):** This section applies ONLY to direct `automatic` mode without Brain ACP Chat. When `relay` mode is active (via `.opencode/cognitive-mode.json`, `COGNITIVE_MODE=relay`, or a validated inbox pointer `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`), skip this section completely, NEVER call the shell `question` tool on `PO_REVIEW_PENDING`, and follow `### Relay Mode Protocol` instead.
+
 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
 STOP — the file stays in `tasks/qa/`. When the Manager answers through the question tool, the next `brain_turn` must carry the complete result envelope verbatim in a clearly labeled `Question-tool answer (verbatim)` block. Do not paraphrase, summarize, normalize, truncate, or strip the envelope. Keep the required mode line, full active task context, and the Brain instruction outside the unchanged block. The surrounding mode line, task context, and instruction do not invalidate the answer envelope. Accept ONLY the exact standalone Manager answers "Approved for closure" or "Close task" (case-insensitive on these two phrases), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. These never count: "good", "thanks", "ok", "okay", "yes", "done", "fine",
@@ -720,6 +722,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
+1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
+2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
+3. Output one short status line naming the gate label (for example, `Waiting in Brain ACP Chat for Manager action (<gate_label>). Hands is now idle.`) and STOP immediately.
+4. Stay idle until Brain ACP Chat delivers the next `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer after the Manager replies in Brain ACP Chat.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index 1eeb8af..97377ef 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -149,7 +149,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked. The terminal `question`-tool requirement applies to direct `automatic` mode only — in `relay` mode (including validated inbox-pointer relay turns), Hands MUST NOT invoke the shell `question` tool for Brain approvals, clarifications, or `PO_REVIEW_PENDING`.

 ## Subagent Delegation for Context Discovery

@@ -629,6 +629,8 @@ needs no extra machinery.

 ### Review-approval relay (automatic mode)

+**Scope guard (direct automatic mode only — NOT relay mode):** This section applies ONLY to direct `automatic` mode without Brain ACP Chat. When `relay` mode is active (via `.opencode/cognitive-mode.json`, `COGNITIVE_MODE=relay`, or a validated inbox pointer `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`), skip this section completely, NEVER call the shell `question` tool on `PO_REVIEW_PENDING`, and follow `### Relay Mode Protocol` instead.
+
 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
 STOP — the file stays in `tasks/qa/`. When the Manager answers through the question tool, the next `brain_turn` must carry the complete result envelope verbatim in a clearly labeled `Question-tool answer (verbatim)` block. Do not paraphrase, summarize, normalize, truncate, or strip the envelope. Keep the required mode line, full active task context, and the Brain instruction outside the unchanged block. The surrounding mode line, task context, and instruction do not invalidate the answer envelope. Accept ONLY the exact standalone Manager answers "Approved for closure" or "Close task" (case-insensitive on these two phrases), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. These never count: "good", "thanks", "ok", "okay", "yes", "done", "fine",
@@ -720,6 +722,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
+1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
+2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
+3. Output one short status line naming the gate label (for example, `Waiting in Brain ACP Chat for Manager action (<gate_label>). Hands is now idle.`) and STOP immediately.
+4. Stay idle until Brain ACP Chat delivers the next `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer after the Manager replies in Brain ACP Chat.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index efc4e65..ada9544 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -147,7 +147,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked. The terminal `question`-tool requirement applies to direct `automatic` mode only — in `relay` mode (including validated inbox-pointer relay turns), Hands MUST NOT invoke the shell `question` tool for Brain approvals, clarifications, or `PO_REVIEW_PENDING`.

 ## Subagent Delegation for Context Discovery

@@ -627,6 +627,8 @@ needs no extra machinery.

 ### Review-approval relay (automatic mode)

+**Scope guard (direct automatic mode only — NOT relay mode):** This section applies ONLY to direct `automatic` mode without Brain ACP Chat. When `relay` mode is active (via `.opencode/cognitive-mode.json`, `COGNITIVE_MODE=relay`, or a validated inbox pointer `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`), skip this section completely, NEVER call the shell `question` tool on `PO_REVIEW_PENDING`, and follow `### Relay Mode Protocol` instead.
+
 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
 STOP — the file stays in `tasks/qa/`. When the Manager answers through the question tool, the next `brain_turn` must carry the complete result envelope verbatim in a clearly labeled `Question-tool answer (verbatim)` block. Do not paraphrase, summarize, normalize, truncate, or strip the envelope. Keep the required mode line, full active task context, and the Brain instruction outside the unchanged block. The surrounding mode line, task context, and instruction do not invalidate the answer envelope. Accept ONLY the exact standalone Manager answers "Approved for closure" or "Close task" (case-insensitive on these two phrases), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. These never count: "good", "thanks", "ok", "okay", "yes", "done", "fine",
@@ -718,6 +720,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
+1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
+2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
+3. Output one short status line naming the gate label (for example, `Waiting in Brain ACP Chat for Manager action (<gate_label>). Hands is now idle.`) and STOP immediately.
+4. Stay idle until Brain ACP Chat delivers the next `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer after the Manager replies in Brain ACP Chat.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index 29b05e6..de35aa0 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -145,7 +145,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked. The terminal `question`-tool requirement applies to direct `automatic` mode only — in `relay` mode (including validated inbox-pointer relay turns), Hands MUST NOT invoke the shell `question` tool for Brain approvals, clarifications, or `PO_REVIEW_PENDING`.

 ## Subagent Delegation for Context Discovery

@@ -625,6 +625,8 @@ needs no extra machinery.

 ### Review-approval relay (automatic mode)

+**Scope guard (direct automatic mode only — NOT relay mode):** This section applies ONLY to direct `automatic` mode without Brain ACP Chat. When `relay` mode is active (via `.opencode/cognitive-mode.json`, `COGNITIVE_MODE=relay`, or a validated inbox pointer `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`), skip this section completely, NEVER call the shell `question` tool on `PO_REVIEW_PENDING`, and follow `### Relay Mode Protocol` instead.
+
 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
 STOP — the file stays in `tasks/qa/`. When the Manager answers through the question tool, the next `brain_turn` must carry the complete result envelope verbatim in a clearly labeled `Question-tool answer (verbatim)` block. Do not paraphrase, summarize, normalize, truncate, or strip the envelope. Keep the required mode line, full active task context, and the Brain instruction outside the unchanged block. The surrounding mode line, task context, and instruction do not invalidate the answer envelope. Accept ONLY the exact standalone Manager answers "Approved for closure" or "Close task" (case-insensitive on these two phrases), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. These never count: "good", "thanks", "ok", "okay", "yes", "done", "fine",
@@ -716,6 +718,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
+1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
+2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
+3. Output one short status line naming the gate label (for example, `Waiting in Brain ACP Chat for Manager action (<gate_label>). Hands is now idle.`) and STOP immediately.
+4. Stay idle until Brain ACP Chat delivers the next `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer after the Manager replies in Brain ACP Chat.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index 8be5bbe..cb8ac65 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -146,7 +146,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked. The terminal `question`-tool requirement applies to direct `automatic` mode only — in `relay` mode (including validated inbox-pointer relay turns), Hands MUST NOT invoke the shell `question` tool for Brain approvals, clarifications, or `PO_REVIEW_PENDING`.

 ## Subagent Delegation for Context Discovery

@@ -626,6 +626,8 @@ needs no extra machinery.

 ### Review-approval relay (automatic mode)

+**Scope guard (direct automatic mode only — NOT relay mode):** This section applies ONLY to direct `automatic` mode without Brain ACP Chat. When `relay` mode is active (via `.opencode/cognitive-mode.json`, `COGNITIVE_MODE=relay`, or a validated inbox pointer `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`), skip this section completely, NEVER call the shell `question` tool on `PO_REVIEW_PENDING`, and follow `### Relay Mode Protocol` instead.
+
 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
 STOP — the file stays in `tasks/qa/`. When the Manager answers through the question tool, the next `brain_turn` must carry the complete result envelope verbatim in a clearly labeled `Question-tool answer (verbatim)` block. Do not paraphrase, summarize, normalize, truncate, or strip the envelope. Keep the required mode line, full active task context, and the Brain instruction outside the unchanged block. The surrounding mode line, task context, and instruction do not invalidate the answer envelope. Accept ONLY the exact standalone Manager answers "Approved for closure" or "Close task" (case-insensitive on these two phrases), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. These never count: "good", "thanks", "ok", "okay", "yes", "done", "fine",
@@ -717,6 +719,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
+1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
+2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
+3. Output one short status line naming the gate label (for example, `Waiting in Brain ACP Chat for Manager action (<gate_label>). Hands is now idle.`) and STOP immediately.
+4. Stay idle until Brain ACP Chat delivers the next `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer after the Manager replies in Brain ACP Chat.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index ddf75e1..ed84077 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -145,7 +145,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked. The terminal `question`-tool requirement applies to direct `automatic` mode only — in `relay` mode (including validated inbox-pointer relay turns), Hands MUST NOT invoke the shell `question` tool for Brain approvals, clarifications, or `PO_REVIEW_PENDING`.

 ## Subagent Delegation for Context Discovery

@@ -625,6 +625,8 @@ needs no extra machinery.

 ### Review-approval relay (automatic mode)

+**Scope guard (direct automatic mode only — NOT relay mode):** This section applies ONLY to direct `automatic` mode without Brain ACP Chat. When `relay` mode is active (via `.opencode/cognitive-mode.json`, `COGNITIVE_MODE=relay`, or a validated inbox pointer `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`), skip this section completely, NEVER call the shell `question` tool on `PO_REVIEW_PENDING`, and follow `### Relay Mode Protocol` instead.
+
 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
 STOP — the file stays in `tasks/qa/`. When the Manager answers through the question tool, the next `brain_turn` must carry the complete result envelope verbatim in a clearly labeled `Question-tool answer (verbatim)` block. Do not paraphrase, summarize, normalize, truncate, or strip the envelope. Keep the required mode line, full active task context, and the Brain instruction outside the unchanged block. The surrounding mode line, task context, and instruction do not invalidate the answer envelope. Accept ONLY the exact standalone Manager answers "Approved for closure" or "Close task" (case-insensitive on these two phrases), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. These never count: "good", "thanks", "ok", "okay", "yes", "done", "fine",
@@ -716,6 +718,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
+1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
+2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
+3. Output one short status line naming the gate label (for example, `Waiting in Brain ACP Chat for Manager action (<gate_label>). Hands is now idle.`) and STOP immediately.
+4. Stay idle until Brain ACP Chat delivers the next `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer after the Manager replies in Brain ACP Chat.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index 85b7cab..21f433a 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -184,7 +184,7 @@ Bounded-retry rule: at most two recovery attempts per omitted payload; on exhaus

 ## Capability Preflight (session start)

-Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked.
+Before approval-sensitive work (plan approval, review approval, closure), check the capability manifest: every `brain_turn` prints a `capability-manifest:` diagnostic line to stderr mapping each required tool to `AVAILABLE`, `UNAVAILABLE_REQUIRED`, or `UNAVAILABLE_OPTIONAL`. A step whose required tool is `UNAVAILABLE_REQUIRED` (for example the `question` tool) is never silently skipped. Emit the relay block the turn returned (missing tool names, stage, one narrow question, one answer slot) through the mode-appropriate channel: interactive automatic mode relays it to the Manager verbatim and pauses with the relayed question as the named blocker; autopilot halts with the relay block as the named blocker. Approval collection follows the single approval rule. For closure, accept either the exact standalone Manager answer "Approved for closure" or "Close task" (case-insensitive), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. The plan gate accepts "approved" in any case. Blanket acknowledgements ("ok", "yes", "looks good", emoji) never count as approval at any gate. At plan-approval you MUST collect the decision via the question tool whose body carries the full plan text (see the Plan presentation contract), with one answer slot; at the PO_REVIEW_PENDING relay and any closure approval gate, one narrow question and one answer slot. Prose-only approval asks are forbidden because an auto-continue loop can roll past prose. This holds in automatic mode and autopilot. In automatic mode and autopilot, If question is UNAVAILABLE_REQUIRED, emit the relay block and pause with it as the named blocker; never skip. Only hard blockers may use prose. In manual courier mode, closure approval is the standalone Hands-chat literal defined in Review-approval & closure (manual courier mode); a missing question tool is not a closure blocker, and brain_turn stays locked. The terminal `question`-tool requirement applies to direct `automatic` mode only — in `relay` mode (including validated inbox-pointer relay turns), Hands MUST NOT invoke the shell `question` tool for Brain approvals, clarifications, or `PO_REVIEW_PENDING`.

 ## Subagent Delegation for Context Discovery

@@ -664,6 +664,8 @@ needs no extra machinery.

 ### Review-approval relay (automatic mode)

+**Scope guard (direct automatic mode only — NOT relay mode):** This section applies ONLY to direct `automatic` mode without Brain ACP Chat. When `relay` mode is active (via `.opencode/cognitive-mode.json`, `COGNITIVE_MODE=relay`, or a validated inbox pointer `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`), skip this section completely, NEVER call the shell `question` tool on `PO_REVIEW_PENDING`, and follow `### Relay Mode Protocol` instead.
+
 When a review turn returns technical approval (`PO_REVIEW_PENDING` with the
 technical-vs-final notice), relay the verdict to the Manager verbatim via the question tool with one narrow question and
 STOP — the file stays in `tasks/qa/`. When the Manager answers through the question tool, the next `brain_turn` must carry the complete result envelope verbatim in a clearly labeled `Question-tool answer (verbatim)` block. Do not paraphrase, summarize, normalize, truncate, or strip the envelope. Keep the required mode line, full active task context, and the Brain instruction outside the unchanged block. The surrounding mode line, task context, and instruction do not invalidate the answer envelope. Accept ONLY the exact standalone Manager answers "Approved for closure" or "Close task" (case-insensitive on these two phrases), or either exact phrase as the answer value in an unmodified question-tool result of the form `User has answered your questions: "<question>"="<answer>"` when that result answers the immediately preceding relayed closure-approval question. Compare only the answer value, not the quoted question/header, and do not require the approval phrase to be the entire Hands message. The existing bare "approved" exception remains limited to the Manager's direct answer to that immediately preceding closure-approval question, including the exact answer value "approved" in its question-tool result. These never count: "good", "thanks", "ok", "okay", "yes", "done", "fine",
@@ -755,6 +757,12 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
   - Stop for the Manager only when `brain_turn` returns `HUMAN_GATE_REQUIRED` (`PO_REVIEW_PENDING`, plan approval, or clarification), `RELAY_PAUSED`, or `MODE_LOCKED_MANUAL`. Fallback to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.

+**Human-Gate Idle Rule (No Shell `question` Tool):** Whenever `brain_turn` returns `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, a plan waiting for `Approved`, a clarification question, or any `REPORT` with zero executable XML blocks (`hands_action: "idle_wait_for_brain_chat"`):
+1. NEVER invoke the shell `question` tool to ask the Manager for approval, closure confirmation, or clarification.
+2. NEVER ask the Manager to type `Approved`, `Approved for closure`, or `Close task` in the Hands terminal, and NEVER send a follow-up `brain_turn` relaying a terminal answer.
+3. Output one short status line naming the gate label (for example, `Waiting in Brain ACP Chat for Manager action (<gate_label>). Hands is now idle.`) and STOP immediately.
+4. Stay idle until Brain ACP Chat delivers the next `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer after the Manager replies in Brain ACP Chat.
+
 ### Saga self-sufficiency (autopilot/auto mode)

 When a Brain XML says the Manager copies, pastes, or ferries —
diff --git a/mcp-brain-bridge/DECISIONS.md b/mcp-brain-bridge/DECISIONS.md
index 77f5911..e4e207a 100644
--- a/mcp-brain-bridge/DECISIONS.md
+++ b/mcp-brain-bridge/DECISIONS.md
@@ -1,5 +1,14 @@
 # Architectural Decisions: mcp-brain-bridge

+## [2026-12-27] ADR-022: Relay hands_action and human-gate idle footer
+
+- **Context:** Relay turns returned a human-gate report without telling Hands to stop. Callers could still open a shell approval prompt, and the answer would not count as a Brain ACP Chat Manager turn.
+- **Decision:** `run_relay_turn` sets `relay["hands_action"]` to `execute_handoff`, `idle_wait_for_brain_chat`, or `idle`. Paused, approval-required, and export-failed outputs append an idle footer. `HUMAN_GATE_REQUIRED` keeps the raw Brain reply and appends an idle notice that does not use withheld-XML wording.
+- **Consequences:** Relay callers can idle on a gate without a second terminal approval path. Existing plan-gate assertions stay valid because the raw plan text remains in `output`.
+- **Rollback:** Remove `hands_action` and the idle footer sentences from `relay_v2.py`.
+
+<!-- provenance: tasks/in-progress/517-relay-human-gate-idle-and-closure-provenance.md -->
+
 ## [2026-12-27] ADR-021: Fail-soft passive relay friction capture

 - **Context:** Relay pauses, timeouts, and ack warnings were visible only in the turn report, so a later retrospective could not reconstruct them from a durable project log.
diff --git a/mcp-brain-bridge/README.md b/mcp-brain-bridge/README.md
index ba85877..d8dc944 100644
--- a/mcp-brain-bridge/README.md
+++ b/mcp-brain-bridge/README.md
@@ -50,6 +50,7 @@ Brain Bridge MCP daemon: single-tool (`brain_turn`) automation path for planning
 - `BRAIN_RELAY_TIMEOUT_S` defaults to `900`. `BRAIN_RELAY_MAX_PROMPT_CHARS` defaults to `400000`. The owned HTTP client sets `trust_env=False` so ambient proxies cannot intercept loopback traffic.
 - The client resolves the bound session, submits the prompt with `sender=hands`, waits on `GET /api/events?session_id=...`, and falls back to `GET /api/sessions/{sid}/turns/{turn_id}` after a fast turn, a post-subscribe race, or an SSE drop. Timeout returns `RELAY_TIMEOUT` and does not call `/cancel`.
 - `/relay/export` provenance: `HANDS_DISCOVERY` and `HANDS_HOTFIX` may export from a `sender="hands"` turn. `HANDS_IMPLEMENTATION` and `HANDS_CLOSURE` export only when the assistant XML directly follows the Manager approval turn in Brain ACP Chat. A later `sender="hands"` prompt does not unlock that gate. Unapproved export withholds `xml_blocks`, returns `REPORT` with `RELAY_APPROVAL_REQUIRED`, and still persists the raw reply. Paused or capped export `409` responses return `RELAY_PAUSED` instead.
+- `relay["hands_action"]` is `execute_handoff` when executable XML is returned, `idle_wait_for_brain_chat` when `gate_required` is true, and `idle` otherwise. Human-gate, paused, and export-refusal outputs end with an instruction to stop, go idle, and not invoke the shell question tool. Human-gate text keeps the raw Brain reply and does not add withheld-XML wording.
 - Follow-up turns that echo `Handoff-ID: <handoff_id>` on the raw caller prompt post `/relay/ack` before `/prompt`. The ack carries the staged 32-hex `diff_hash` when `include_diff` produced a non-empty diff. A spin or pause ack returns `RELAY_PAUSED` and never submits the prompt. Ack `404` and transport errors stay fail-soft in `ack_warning`, with the Bearer token redacted.
 - Passive relay friction is fail-soft. Ack warnings, relay pauses, relay timeouts, and paused export turns append one JSONL record to `tasks/.sessions/friction-sensors.jsonl` with mode `0600`, symlink refusal, and token redaction. A sensor write never fails a relay turn. The helper stays stdlib-only and does not import `mcp-context-server`.
 - Post-deploy cutover: copy the updated bridge into the `mcp-brain.service` install, mint the `0600` token against the live brain-viewer database, and restart only when the Manager orders that cutover. This slice does not restart the unit.
diff --git a/mcp-brain-bridge/relay_v2.py b/mcp-brain-bridge/relay_v2.py
index 1e47cd2..ecbc355 100644
--- a/mcp-brain-bridge/relay_v2.py
+++ b/mcp-brain-bridge/relay_v2.py
@@ -1202,15 +1202,42 @@ def run_relay_turn(
                         f"[{err_code}] {err_msg}\n\n"
                         "Executable Hands XML was withheld because the relay session "
                         "is paused. Resume the session in Brain ACP Chat before continuing."
+                        " Stop now and go idle; do not invoke the shell question tool."
                     )
                 else:
                     inline_text = (
                         f"[{err_code}] {err_msg}\n\n"
                         "Executable Hands XML was withheld until Manager approval is "
                         "recorded in Brain ACP Chat."
+                        " Stop now and go idle; do not invoke the shell question tool or relay approvals from the terminal."
                     )
         elif bool(classification.get("gate_required")):
             diag_code = "HUMAN_GATE_REQUIRED"
+            base_relay_meta["gate_required"] = True
+            gate_label = str(
+                classification.get("gate_label") or "Manager action required"
+            ).strip()
+            # Keep raw Brain prose intact and avoid "withheld" / "Executable Hands XML"
+            # so plan/review gates preserve their human-readable contract while
+            # stopping Hands from invoking the shell question tool.
+            idle_notice = (
+                f"[HUMAN_GATE_REQUIRED] {gate_label}. "
+                "Stop now and go idle; do not invoke the shell question tool. "
+                "Wait for the Manager to reply in Brain ACP Chat and deliver the next inbox handoff."
+            )
+            inline_text = (
+                f"{inline_text.rstrip()}\n\n{idle_notice}"
+                if inline_text.strip()
+                else idle_notice
+            )
+
+        # Hands action is derived after export and gate handling so callers can idle without a shell prompt.
+        if final_xml_blocks:
+            base_relay_meta["hands_action"] = "execute_handoff"
+        elif bool(base_relay_meta.get("gate_required")):
+            base_relay_meta["hands_action"] = "idle_wait_for_brain_chat"
+        else:
+            base_relay_meta["hands_action"] = "idle"

     raw_bytes = len(raw_output.encode("utf-8"))
     diagnostics = {
diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 960a48c..36a8472 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -123,6 +123,15 @@

 <!-- provenance: tasks/in-progress/514-fix-closure-xml-classification-and-relay-observability.md -->

+## [2026-12-27] ADR-018: Pin relay human-gate idle and blocked-closure provenance
+
+- **Context:** Relay human gates could still be answered through the shell question tool, and a blocked closure XML hid the review that a later Manager approval needed.
+- **Decision:** Add `test_executor_relay_mode_forbids_shell_question_tool_on_human_gates`, `test_relay_v2_human_gate_and_export_refusal_instruct_idle_without_shell_question`, `test_closure_provenance_allows_approval_after_blocked_closure_and_blocks_replays`, and `test_closure_autodelivers_after_prior_blocked_hands_closure`. The matrix covers idle metadata, raw gate text, approval after a blocked closure, replay denial, implementation and hotfix resets, and concurrent pure provenance checks.
+- **Consequences:** A regression that restores shell approval on Relay gates, drops `hands_action`, or lets a blocked closure hide `PO_REVIEW_PENDING` fails offline.
+- **Rollback:** Remove the four regression tests and restore the previous executor, relay client, and provenance behavior.
+
+<!-- provenance: tasks/in-progress/517-relay-human-gate-idle-and-closure-provenance.md -->
+
 ## [2026-12-27] ADR-017: Pin Hands Working lamp, relay directive, ack SSE, and hidden login CSS

 - **Context:** Session reads did not expose an active relay handoff, ack did not publish a completion event, assisted and auto prompts lacked a runtime relay directive, and the login CSS guard was not pinned offline. QA later found a `/relay` hydration race, ISO timestamp reset, fail-open ack `session_id`, and a display-only guard that left Bootstrap `::before` glyphs in the login snapshot.
diff --git a/tests/README.md b/tests/README.md
index 7138127..07918c9 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -16,8 +16,8 @@ Offline-only verification suite for the HQ platform: Brain Bridge turns, capabil
 - `test_executor_recovery_gate.py` — Pins mandatory recovery for omitted, truncated, and Brain-pointered output.
 - `test_brain_orchestration_skill.py` — Pins Brain participants, seats, stages, gates, and portable authority wording.
 - `test_brain_relay_v2.py` — Clean-room relay client: loopback guards, export provenance, `RELAY_PAUSED` split, and `Handoff-ID:` ack spin guard.
-- `test_brain_viewer.py` — Includes fail-closed closure classification for negated tool mentions, `fail closed` scans, adversarial clause-break bypasses, a Node matrix for relay gate reason, delivery badge, auto-loop styling, and login workspace a11y, plus the Hands Working lamp lifecycle, ISO elapsed parsing, ack session isolation, and the `?v=21` hidden-login `::before` CSS guard.
-- `test_brain_viewer_relay_delivery.py` — Safe tmux pointer delivery, pause/spin guards, Telegram gates, AST launch-dependency parity, prompt SSE shutdown, `cogntive:agent` pane acceptance, approved auto-delivery of implementation XML that only negates the closure tool, warning-log plus SSE `reason` coverage for provenance blocks and delivery errors, `active_handoff` hydration, `relay_handoff_acked` SSE, relay-directive gating, and cross-session handoff isolation.
+- `test_brain_viewer.py` — Includes fail-closed closure classification for negated tool mentions, `fail closed` scans, adversarial clause-break bypasses, a Node matrix for relay gate reason, delivery badge, auto-loop styling, and login workspace a11y, plus the Hands Working lamp lifecycle, ISO elapsed parsing, ack session isolation, the `?v=21` hidden-login `::before` CSS guard, and closure provenance after a blocked `HANDS_CLOSURE`.
+- `test_brain_viewer_relay_delivery.py` — Safe tmux pointer delivery, pause/spin guards, Telegram gates, AST launch-dependency parity, prompt SSE shutdown, `cogntive:agent` pane acceptance, approved auto-delivery of implementation XML that only negates the closure tool, warning-log plus SSE `reason` coverage for provenance blocks and delivery errors, `active_handoff` hydration, `relay_handoff_acked` SSE, relay-directive gating, cross-session handoff isolation, and closure auto-delivery after a prior blocked `HANDS_CLOSURE`.
 - `test_stage_prompts.py` — Stage routing, runtime freshness fallback, assembler freshness gate, and release ordering.
 - `test_session_lifecycle.py` / `test_loop_guard.py` — Session ledger lifecycle and spin-guard hashing.
 - `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
diff --git a/tests/test_brain_relay_v2.py b/tests/test_brain_relay_v2.py
index b8c99fb..584a754 100644
--- a/tests/test_brain_relay_v2.py
+++ b/tests/test_brain_relay_v2.py
@@ -1467,3 +1467,105 @@ def test_run_relay_turn_handoff_ack_diff_hash_spin_halt_and_fail_soft(tmp_path):
     assert leaked["relay"]["ack_warning"]
     assert TOKEN not in leaked["relay"]["ack_warning"]
     assert leaked["output"] == "fail soft after transport"
+
+
+def test_relay_v2_human_gate_and_export_refusal_instruct_idle_without_shell_question(tmp_path):
+    """Human gates and export refusals must idle Hands without a shell question prompt."""
+    idle = "do not invoke the shell question tool"
+    plan = "Plan ready for approval\n1. Keep the raw plan text."
+    po = "VERDICT review complete\nPO_REVIEW_PENDING"
+
+    def _gate_handler(content: str, kind: str, label: str):
+        def handler(request: httpx.Request) -> httpx.Response:
+            if request.url.path == "/api/projects/resolve":
+                return _bound_resolve()
+            if request.url.path.endswith("/prompt"):
+                return _json_response(
+                    202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+                )
+            if "/turns/" in request.url.path:
+                payload = _turn_payload("done", content)
+                payload["xml_blocks"] = []
+                payload["classification"] = {
+                    "kind": kind,
+                    "handoff_kind": None,
+                    "gate_required": True,
+                    "required_approval": "closure" if kind == "HUMAN_GATE_PO_REVIEW" else "plan",
+                    "gate_label": label,
+                    "verdict": None,
+                    "review_status": None,
+                    "xml_count": 0,
+                }
+                return _json_response(200, payload)
+            return _json_response(500, {"error": "unexpected"})
+
+        return handler
+
+    # Happy: plan and PO review gates keep raw text and instruct idle.
+    for idx, (content, kind, label) in enumerate(
+        (
+            (plan, "HUMAN_GATE_PLAN", "Plan ready for approval"),
+            (po, "HUMAN_GATE_PO_REVIEW", "PO closure approval required"),
+        )
+    ):
+        gated = _run_mock(tmp_path / f"gate-{idx}", _gate_handler(content, kind, label))
+        assert gated["status"] == "REPORT"
+        assert gated["diagnostics"]["code"] == "HUMAN_GATE_REQUIRED"
+        assert gated["relay"]["gate_required"] is True
+        assert gated["relay"]["hands_action"] == "idle_wait_for_brain_chat"
+        assert content in gated["output"]
+        assert idle in gated["output"]
+        assert "withheld" not in gated["output"].lower()
+        assert "Executable Hands XML" not in gated["output"]
+
+    # Boundary: paused and approval-required exports also idle.
+    paused = _export_case(
+        tmp_path / "idle-paused",
+        409,
+        {"error": "relay is paused: operator hold"},
+    )
+    assert paused["diagnostics"]["code"] == "RELAY_PAUSED"
+    assert paused["relay"]["hands_action"] == "idle_wait_for_brain_chat"
+    assert idle in paused["output"]
+
+    refused = _export_case(
+        tmp_path / "idle-approval",
+        409,
+        {"error": "Manager approval required"},
+    )
+    assert refused["diagnostics"]["code"] == "RELAY_APPROVAL_REQUIRED"
+    assert refused["relay"]["hands_action"] == "idle_wait_for_brain_chat"
+    assert idle in refused["output"]
+
+    # Negative: an exported discovery handoff executes and does not idle.
+    discovery = (
+        "<hands_discovery_task>\n"
+        "<context_phase>map</context_phase>\n"
+        "</hands_discovery_task>"
+    )
+
+    def export_ok(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _bound_resolve()
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            return _json_response(200, _turn_payload("done", discovery))
+        if request.url.path.endswith("/relay/export"):
+            return _json_response(
+                200,
+                {
+                    "ok": True,
+                    "inbox_relpath": "tasks/.relay/inbox/hoff_ok.xml",
+                    "trigger_text": "Execute relay handoff tasks/.relay/inbox/hoff_ok.xml",
+                    "handoff": {"handoff_id": "hoff_ok"},
+                },
+            )
+        return _json_response(500, {"error": "unexpected"})
+
+    exported = _run_mock(tmp_path / "idle-export", export_ok)
+    assert exported["status"] == "XML_EXTRACTED"
+    assert exported["relay"]["hands_action"] == "execute_handoff"
+    assert idle not in exported["output"]
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 9a7018e..71fa5d8 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -8847,3 +8847,254 @@ def test_static_assets_v21_and_hidden_login_a11y_css_guard() -> None:
     assert ".relay-working-dot" in reduced
     assert "animation: none" in reduced or "animation:none" in reduced

+
+def test_closure_provenance_allows_approval_after_blocked_closure_and_blocks_replays(
+    tmp_path: Path,
+) -> None:
+    """A blocked closure must not hide PO review, and authorized closure stays single-use."""
+    from concurrent.futures import ThreadPoolExecutor
+
+    from gate_classifier import classify_assistant_message
+    from relay import verify_export_provenance
+
+    closure_xml = (
+        "<hands_implementation_task>\n"
+        "custom_context_commit_and_clean_task tasks/completed/ closed\n"
+        "</hands_implementation_task>"
+    )
+    impl_xml = (
+        "<hands_implementation_task>\n"
+        "<execution_phase>wire</execution_phase>\n"
+        "</hands_implementation_task>"
+    )
+    hotfix_xml = (
+        "VERDICT: QA_REJECTED\n"
+        "<hands_implementation_task>\n"
+        "<execution_phase>hotfix</execution_phase>\n"
+        "</hands_implementation_task>"
+    )
+
+    def _export(client, sid, message_id):
+        return client.post(
+            f"/api/sessions/{sid}/relay/export",
+            json={"message_id": message_id},
+            headers={"X-Requested-With": "brain-viewer"},
+        )
+
+    project = _make_bound_project(tmp_path, "closure-b2")
+    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        _login_cookie(client)
+        created = client.post("/api/sessions", json={"harness": "agy", "title": "Closure"})
+        sid = created.json()["session"]["session_id"]
+        bound = client.patch(f"/api/sessions/{sid}", json={"project_root": str(project)})
+        assert bound.status_code == 200, bound.text
+        store = app.state.store
+
+        # Happy: Hands approval and a blocked closure do not consume the later Manager approval.
+        store.append_message(
+            sid, "assistant", "PO_REVIEW_PENDING", sender="system", gate_state="HUMAN_GATE_PO_REVIEW"
+        )
+        store.append_message(sid, "user", "Approved for closure", sender="hands")
+        blocked = store.append_message(
+            sid,
+            "assistant",
+            closure_xml,
+            sender="system",
+            gate_state="HANDS_CLOSURE",
+            xml_count=1,
+        )
+        assert _export(client, sid, blocked["message_id"]).status_code == 409
+        store.append_message(sid, "user", "Approved for closure", sender="manager")
+        allowed = store.append_message(
+            sid,
+            "assistant",
+            closure_xml,
+            sender="system",
+            gate_state="HANDS_CLOSURE",
+            xml_count=1,
+        )
+        ok_close = _export(client, sid, allowed["message_id"])
+        assert ok_close.status_code == 200, ok_close.text
+
+        # Negative: replay after an authorized closure stays blocked, even with a second literal.
+        replay = store.append_message(
+            sid,
+            "assistant",
+            closure_xml,
+            sender="system",
+            gate_state="HANDS_CLOSURE",
+            xml_count=1,
+        )
+        assert _export(client, sid, replay["message_id"]).status_code == 409
+        store.append_message(sid, "user", "Approved for closure", sender="manager")
+        replay_after_literal = store.append_message(
+            sid,
+            "assistant",
+            closure_xml,
+            sender="system",
+            gate_state="HANDS_CLOSURE",
+            xml_count=1,
+        )
+        assert _export(client, sid, replay_after_literal["message_id"]).status_code == 409
+
+    # Boundary: repeated blocked closures still allow a later Close task.
+    boundary_root = tmp_path / "boundary"
+    boundary_root.mkdir()
+    boundary_project = _make_bound_project(boundary_root, "closure-boundary")
+    boundary_app, *_rest = _make_test_app(boundary_root)
+    with TestClient(boundary_app, base_url="http://127.0.0.1:8110") as client:
+        _login_cookie(client)
+        created = client.post("/api/sessions", json={"harness": "agy", "title": "Boundary"})
+        sid = created.json()["session"]["session_id"]
+        assert (
+            client.patch(
+                f"/api/sessions/{sid}", json={"project_root": str(boundary_project)}
+            ).status_code
+            == 200
+        )
+        store = boundary_app.state.store
+        store.append_message(
+            sid, "assistant", "PO_REVIEW_PENDING", sender="system", gate_state="HUMAN_GATE_PO_REVIEW"
+        )
+        for _ in range(2):
+            blocked = store.append_message(
+                sid,
+                "assistant",
+                closure_xml,
+                sender="system",
+                gate_state="HANDS_CLOSURE",
+                xml_count=1,
+            )
+            assert _export(client, sid, blocked["message_id"]).status_code == 409
+        store.append_message(sid, "user", "Close task", sender="manager")
+        allowed = store.append_message(
+            sid,
+            "assistant",
+            closure_xml,
+            sender="system",
+            gate_state="HANDS_CLOSURE",
+            xml_count=1,
+        )
+        assert _export(client, sid, allowed["message_id"]).status_code == 200
+
+    # Boundary: synthetic dicts may omit message_id on preceding rows.
+    classification = classify_assistant_message(closure_xml)
+    valid_msgs = [
+        {
+            "role": "assistant",
+            "content": "PO_REVIEW_PENDING",
+            "gate_state": "HUMAN_GATE_PO_REVIEW",
+        },
+        {"role": "user", "sender": "manager", "content": "Approved for closure"},
+        {
+            "message_id": "close-1",
+            "role": "assistant",
+            "content": closure_xml,
+            "gate_state": "HANDS_CLOSURE",
+        },
+    ]
+    ok, reason, approved_by = verify_export_provenance(classification, valid_msgs, "close-1")
+    assert ok is True
+    assert reason is None
+    assert approved_by is None
+    denied_msgs = [
+        {
+            "role": "assistant",
+            "content": "PO_REVIEW_PENDING",
+            "gate_state": "HUMAN_GATE_PO_REVIEW",
+        },
+        {
+            "message_id": "close-2",
+            "role": "assistant",
+            "content": closure_xml,
+            "gate_state": "HANDS_CLOSURE",
+        },
+    ]
+    denied_ok, denied_reason, _denied_by = verify_export_provenance(
+        classification, denied_msgs, "close-2"
+    )
+    assert denied_ok is False
+    assert "PO_REVIEW_PENDING" in (denied_reason or "")
+
+    # Negative: implementation, hotfix, and a self-approving closure each invalidate the old review.
+    negative_cases = (
+        ("impl", impl_xml, "HANDS_IMPLEMENTATION", True, "Approved for closure"),
+        ("hotfix", hotfix_xml, "HANDS_HOTFIX", True, "Approved for closure"),
+        (
+            "self",
+            "PO_REVIEW_PENDING\n" + closure_xml,
+            "HANDS_CLOSURE",
+            False,
+            "Close task",
+        ),
+    )
+    for name, content, gate_state, seed_po, literal in negative_cases:
+        case_root = tmp_path / name
+        case_root.mkdir()
+        case_project = _make_bound_project(case_root, f"closure-{name}")
+        case_app, *_ignored = _make_test_app(case_root)
+        with TestClient(case_app, base_url="http://127.0.0.1:8110") as client:
+            _login_cookie(client)
+            created = client.post("/api/sessions", json={"harness": "agy", "title": name})
+            sid = created.json()["session"]["session_id"]
+            assert (
+                client.patch(
+                    f"/api/sessions/{sid}", json={"project_root": str(case_project)}
+                ).status_code
+                == 200
+            )
+            store = case_app.state.store
+            if seed_po:
+                store.append_message(
+                    sid,
+                    "assistant",
+                    "PO_REVIEW_PENDING",
+                    sender="system",
+                    gate_state="HUMAN_GATE_PO_REVIEW",
+                )
+            store.append_message(
+                sid,
+                "assistant",
+                content,
+                sender="system",
+                gate_state=gate_state,
+                xml_count=1,
+            )
+            store.append_message(sid, "user", literal, sender="manager")
+            nxt = store.append_message(
+                sid,
+                "assistant",
+                closure_xml,
+                sender="system",
+                gate_state="HANDS_CLOSURE",
+                xml_count=1,
+            )
+            assert _export(client, sid, nxt["message_id"]).status_code == 409, name
+
+    # Concurrency: pure provenance checks stay deterministic across threads.
+    valid_classification = classify_assistant_message(closure_xml)
+    replay_msgs = valid_msgs + [
+        {
+            "message_id": "close-replay",
+            "role": "assistant",
+            "content": closure_xml,
+            "gate_state": "HANDS_CLOSURE",
+        }
+    ]
+
+    def _check(kind: str) -> bool:
+        if kind == "valid":
+            ok_flag, _reason, _by = verify_export_provenance(
+                valid_classification, valid_msgs, "close-1"
+            )
+            return ok_flag is True
+        ok_flag, _reason, _by = verify_export_provenance(
+            valid_classification, replay_msgs, "close-replay"
+        )
+        return ok_flag is False
+
+    with ThreadPoolExecutor(max_workers=8) as pool:
+        outcomes = list(pool.map(_check, ["valid", "replay"] * 8))
+    assert outcomes == [True, True] * 8
+
diff --git a/tests/test_brain_viewer_relay_delivery.py b/tests/test_brain_viewer_relay_delivery.py
index e41b95d..04a2e72 100644
--- a/tests/test_brain_viewer_relay_delivery.py
+++ b/tests/test_brain_viewer_relay_delivery.py
@@ -1932,3 +1932,63 @@ def test_active_handoff_isolated_across_concurrent_sessions(tmp_path: Path) -> N
         assert ack1.status_code == 200, ack1.text
         assert client.get(f"/api/sessions/{s1}/relay").json()["active_handoff"] is None
         assert client.get(f"/api/sessions/{s2}/relay").json()["active_handoff"] is None
+
+
+def test_closure_autodelivers_after_prior_blocked_hands_closure(
+    tmp_path: Path, caplog
+) -> None:
+    """A Manager closure approval must auto-deliver after an earlier blocked closure XML."""
+    import logging
+
+    import test_brain_viewer as viewer_tests
+
+    caplog.set_level(logging.WARNING, logger="brain_viewer")
+    closure_xml = (
+        "<hands_implementation_task>\n"
+        "custom_context_commit_and_clean_task tasks/completed/ closed\n"
+        "</hands_implementation_task>"
+    )
+    project = _project(tmp_path, "closure-auto")
+    delivery = RecordingDelivery()
+    app, _events = _assisted_relay_app(tmp_path, closure_xml, delivery)
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        sid = _bind_assisted(client, project)
+        store = app.state.store
+        store.append_message(
+            sid, "assistant", "PO_REVIEW_PENDING", sender="system", gate_state="HUMAN_GATE_PO_REVIEW"
+        )
+        store.append_message(
+            sid,
+            "user",
+            "Hands relayed the closure gate and is waiting.",
+            sender="hands",
+        )
+        store.append_message(
+            sid,
+            "assistant",
+            closure_xml,
+            sender="system",
+            gate_state="HANDS_CLOSURE",
+            xml_count=1,
+        )
+        prompt = client.post(
+            f"/api/sessions/{sid}/prompt", json={"text": "Approved for closure"}
+        )
+        assert prompt.status_code == 202, prompt.text
+        turn = _wait_turn(client, sid, prompt.json()["turn_id"])
+        assert turn["turn"]["status"] == "done"
+        _wait_calls(delivery.calls, 1)
+        assert len(delivery.calls) == 1
+        messages = client.get(f"/api/sessions/{sid}").json()["messages"]
+        assistant = [msg for msg in messages if msg.get("role") == "assistant"][-1]
+        assert assistant["gate_state"] == "HANDS_CLOSURE"
+        blocked_logs = [
+            rec.getMessage()
+            for rec in caplog.records
+            if rec.name == "brain_viewer"
+            and rec.levelno == logging.WARNING
+            and "relay auto-delivery blocked" in rec.getMessage()
+            and assistant["message_id"] in rec.getMessage()
+        ]
+        assert blocked_logs == []
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index dc50df0..c8bf738 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -1768,3 +1768,37 @@ def test_executor_inbox_pointer_authorizes_relay_qa_review_chaining() -> None:
         assert "only if" in lower or "only when" in lower, path
         assert "brain-viewer" not in text, path
         assert "Task 515" not in text, path
+
+
+def test_executor_relay_mode_forbids_shell_question_tool_on_human_gates():
+    """Relay Mode must idle on human gates and must not call the shell question tool."""
+    copies = [EXECUTOR]
+    copies.extend(sorted((REPO / "harnesses").glob("*/agents/cognitive-executor.md")))
+    copies.extend(sorted((REPO / "harnesses").glob("*/skills/cognitive-executor/SKILL.md")))
+    assert len(copies) >= 9, f"expected source + generated executor copies, got {len(copies)}"
+    scope_guard = (
+        "**Scope guard (direct automatic mode only — NOT relay mode):** This section applies ONLY to direct `automatic` mode without Brain ACP Chat."
+    )
+    for path in copies:
+        text = _read(path)
+        automatic = text.split("### Review-approval relay (automatic mode)", 1)[1].split(
+            "### Review-approval & closure (manual courier mode)", 1
+        )[0]
+        assert scope_guard in automatic, path
+        assert "skip this section completely" in automatic, path
+        assert "NEVER call the shell `question` tool on `PO_REVIEW_PENDING`" in automatic, path
+        relay = text.split('### Relay Mode Protocol (COGNITIVE_MODE=relay / mode: "relay")', 1)[1]
+        assert "Human-Gate Idle Rule" in relay, path
+        for needle in (
+            "HUMAN_GATE_REQUIRED",
+            "RELAY_APPROVAL_REQUIRED",
+            "RELAY_PAUSED",
+            "PO_REVIEW_PENDING",
+        ):
+            assert needle in relay, f"{needle!r} missing from Relay Mode Protocol in {path}"
+        assert "NEVER invoke the shell `question` tool" in relay, path
+        assert "go idle" in relay.lower() or "Hands is now idle" in relay, path
+        assert "Brain ACP Chat" in relay, path
+        assert "brain-viewer" not in text, path
+        assert "render_output" not in text, path
+        assert "Task 517" not in text, path
```
<!-- END_GIT_DIFF -->
