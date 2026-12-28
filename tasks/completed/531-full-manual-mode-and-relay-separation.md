# Task 531: Enforce Global Manual Mode and Full Manual/Relay Separation

**File:** `tasks/qa/531-full-manual-mode-and-relay-separation.md`
**Source:** manager
**Type:** chore
**Status:** in-progress
**Submitted:** 2026-12-28T14:13:41Z

## Goal

Enforce `manual` cognitive mode globally and across all local projects, strictly separate Manual Mode from Relay Mode so inbox pointers never override `manual`, clean stale relay artifacts, sync global harness/MCP installs, and restart `mcp-brain.service`.

## Manager's Notes

Manager requested directly (without Brain):
- Full change of cognitive mode to `manual` for all projects and globally.
- Ensure Manual Mode and Relay Mode are fully separated from each other.
- Restart services if needed, follow workflows, upgrade/sync all things, and clean up stale relay artifacts across HQ and other projects.
- Full audit and verification before reporting completion.

## Local TODOs

- [x] Audit cognitive-mode configs, systemd overrides, `.relay/inbox/` artifacts, and HQ mode-separation docs/code
- [x] Create Kanban task file in `tasks/in-progress/`
- [x] Update `agents/cognitive-executor.md` and `agents/README.md` to enforce strict Manual vs Relay separation (no inbox-pointer override of `manual`)
- [x] Regenerate multi-harness bundles (`build_antigravity_plugin.py`), verify `--check` and `agy plugin validate --strict`
- [x] Sync global harnesses, `mcp-brain-bridge` docs, and set global `~/.config/systemd/user/mcp-brain.service.d/override.conf` to `COGNITIVE_MODE=manual`
- [x] Restart `mcp-brain.service` and confirm `COGNITIVE_MODE=manual` and `MODE_LOCKED_MANUAL` live response from `brain_turn`
- [x] Switch `apex/.opencode/cognitive-mode.json` to `manual`, update `vpn-split-exit` (`.gitignore` + `AGENTS.md`) and `hesab-ketab` (`AGENTS.md` + `.opencode/cognitive-mode.json`)
- [x] Clean stale `.xml` files in `tasks/.relay/inbox/` across `cognitive-lead-hq`, `apex`, `dumble`, and `vpn-split-exit`
- [x] Update `CHANGELOG.md` and run verification tests

## Acceptance Criteria

- [x] Global `mcp-brain.service` runs with `COGNITIVE_MODE=manual` and `brain_turn` returns `MODE_LOCKED_MANUAL`.
- [x] Every project with `.opencode/cognitive-mode.json` (`cognitive-lead-hq`, `apex`, `dumble`, `vpn-split-exit`, `hesab-ketab`) is set to `"manual"`.
- [x] `agents/cognitive-executor.md` and `agents/README.md` strictly separate Manual Mode from Relay Mode (no inbox pointer silently overrides `manual`).
- [x] Stale `.relay/inbox/*.xml` files are cleaned up across all four projects, and `vpn-split-exit/.gitignore` ignores `tasks/.relay/`.
- [x] Generated harnesses match sources (`build_antigravity_plugin.py --check` exit 0, `agy plugin validate --strict` exit 0) and global installs are synced.
- [x] Relevant pytest verification passes with `rtk test ...` exit code 0.

## Verification Evidence

- **Test command:** `rtk test /home/mohammad/cognitive-lead-hq/mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_brain_preflight.py tests/test_brain_relay_v2.py -q`
- **Expected result:** All prompt-sync, preflight, and relay tests pass, exit code 0.
- **Actual result:** `167 passed, 1 warning in 10.09s`; `build_antigravity_plugin.py --check` in sync (248 generated files, 8 harnesses); `agy plugin validate --strict` passed; banned-phrase grep returned zero hits; `preflight.resolve_cognitive_mode` returned `('manual', 'config:.opencode/cognitive-mode.json')` for all 5 projects; `systemctl --user show mcp-brain.service` returned `ActiveState=active`, `SubState=running`, `NRestarts=0`, `Environment=MCP_TRANSPORT=streamable-http COGNITIVE_MODE=manual`.
- **Exit code:** 0

## Definition of Done

- [x] All Acceptance Criteria checked
- [x] `CHANGELOG.md` updated (Parse-Then-Append)
- [x] `## Execution Log & Reasoning` populated with audit findings and actions
- [x] `lint_task_file` passes
- [x] `custom_context_qa_transition` run (no autonomous `git commit`)

## Risk & Rollback

- **Risk:** Low-medium (affects global `mcp-brain.service` env override and sibling repo configs). `dumble` has active unrelated changes from another task, so only its stale `.relay/inbox/*.xml` files are cleaned (zero edits to `dumble` tracked files).
- **Rollback:** Restore `Environment="COGNITIVE_MODE=relay"` in `~/.config/systemd/user/mcp-brain.service.d/override.conf`, run `systemctl --user daemon-reload && systemctl --user restart mcp-brain.service`, and revert git changes in HQ/`apex`/`vpn-split-exit`/`hesab-ketab`.

## Execution Log & Reasoning

- Audit findings:
  1. `~/.config/systemd/user/mcp-brain.service.d/override.conf` forced `Environment="COGNITIVE_MODE=relay"` globally, overriding every project's `.opencode/cognitive-mode.json`.
  2. `apex/.opencode/cognitive-mode.json` was set to `{"mode": "relay"}`. `cognitive-lead-hq`, `dumble`, and `vpn-split-exit` were already `manual`. `hesab-ketab` had no `.opencode/cognitive-mode.json`.
  3. `agents/cognitive-executor.md` (lines 64, 432, 751) and `agents/README.md` (line 23) stated that a validated `tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes Relay Mode even when `.opencode/cognitive-mode.json` defaults to `manual` and `COGNITIVE_MODE` is unset.
  4. `vpn-split-exit/AGENTS.md` still mentioned "Automatic mode" and `vpn-split-exit/.gitignore` lacked `tasks/.relay/`. `hesab-ketab/AGENTS.md` assumed unconditional `brain_turn` chaining.
  5. Stale `.relay/inbox/*.xml` counts: HQ=68, `apex`=8, `dumble`=2, `vpn-split-exit`=3.
  6. Global drift: `~/.config/opencode/mcp-brain-bridge/{README.md,DECISIONS.md}` lagged behind HQ. All systemd unit files matched HQ. `build_antigravity_plugin.py --check` was in sync (248 generated files, 8 harnesses).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index bb4d4c4..c58c192 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -12,6 +12,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- Strictly separated Manual Mode from Relay Mode in `agents/cognitive-executor.md` and `agents/README.md`: inbox handoff pointers (`tasks/.relay/inbox/*.xml`) apply only when Relay Mode is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`, and never override `manual` mode. Regenerated all 8 harness bundles, synced global installs, switched global `mcp-brain.service` override and all local projects (`apex`, `hesab-ketab`, alongside existing `manual` HQ, `dumble`, and `vpn-split-exit`) to `manual`, and cleaned stale `.relay/inbox/*.xml` runtime artifacts (Task 531).
 - Summarized large generated diffs on Brain QA and Relay attach in `mcp-brain-bridge`: lockfiles, generated `harnesses/` copies, and `R098`-`R100` `tasks/archive/` renames now attach as compact `--name-status` / `--stat` lines with 16-hex raw section digests, while hand-authored code, doc, and test hunks stay verbatim and the on-disk Factual Git Diff is unchanged. `BRAIN_DIFF_SUMMARIZE_GENERATED=0` restores the raw attach (Task 525).
 - Deduplicated unchanged QA-to-review relay payloads in `mcp-brain-bridge`: after `QA_PASSED` in the same Brain session, a Code Reviewer turn sends compact hash-match references for an unchanged diff, task file, and `context_paths`, while the real 32-hex `diff_hash` still reaches `/relay/ack`. Full re-attach happens on a diff or file edit, session or ACP switch, compaction or usage drop, prior truncation, rejected QA, corrupt state, or `force_attach` / `BRAIN_RELAY_FORCE_ATTACH` (Task 528).

diff --git a/agents/DECISIONS.md b/agents/DECISIONS.md
index b4a2ae3..e47abf8 100644
--- a/agents/DECISIONS.md
+++ b/agents/DECISIONS.md
@@ -1,3 +1,12 @@
+## Strict Manual Mode and Relay Mode Separation
+
+Date: 2026-12-28
+Status: accepted
+Context: `agents/cognitive-executor.md` previously stated that a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorized Relay Mode even when `.opencode/cognitive-mode.json` was `manual` and `COGNITIVE_MODE` was unset. Combined with a global systemd `COGNITIVE_MODE=relay` override, manual projects could silently execute relay flows.
+Decision: Strictly separate Manual Mode and Relay Mode. Inbox handoff pointers apply only when Relay Mode is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`, and never override `manual` mode. If a pointer arrives while `manual` is active, halt and report `MODE_LOCKED_MANUAL`.
+Consequences: Manual Mode remains airtight across all harnesses and projects. Enabling Relay Mode requires an explicit opt-in in config or environment.
+Rollback: Restore the inbox-pointer override wording in `agents/cognitive-executor.md` and `agents/README.md`, then regenerate harness copies.
+
 ## Relay Rule-Violation Forwarding

 Date: 2026-12-28
diff --git a/agents/README.md b/agents/README.md
index 01b5de2..5bb03d5 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -20,7 +20,7 @@ Defines the two OpenCode agent personas for the Cognitive Lead HQ: primary execu
 - Code Mode execution standard: all MCP servers run under `codemode: true`; every tool call routes through `execute` as `tools.<server>.<tool>` with `project_root` on each call, and `brain_turn` results return whole.
 - Manager-facing output contract: plain, technical English Markdown (flat bullets/tables for 3+ parallel items); OpenChamber and OpenUI are retired.
 - Always-English hard gate: the executor thinks, logs, and replies only in simple technical English, never mirrors non-English input, and loads `prompt-refactor` first for non-English, mixed-language, voice-dictated, or raw informal direct messages. Standalone English approval literals bypass that gate unmodified. This contract ships in every generated harness executor copy.
-- Relay protocol: in `relay` mode the executor reads provenance-locked inbox pointers under `tasks/.relay/inbox/`, prepends `Handoff-ID:` on follow-up `brain_turn` calls, and stops on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, or `HUMAN_GATE_REQUIRED`. A Relay rule-violation halt does not execute the violating step. It forwards the exact warning through `brain_turn(include_diff=False, context_paths=[])` and then follows `hands_action`. A validated inbox pointer authorizes Relay Mode even when `.opencode/cognitive-mode.json` defaults to `manual` and shell `COGNITIVE_MODE` is unset. After QA transition, Hands chains QA and Code Review through `brain_turn` without asking the Manager to copy-paste, and falls back to Manual Mode only when `brain_turn` returns `MODE_LOCKED_MANUAL`. Agent prose names Brain ACP Chat and never couples to the viewer package name.
+- Relay protocol: in `relay` mode the executor reads provenance-locked inbox pointers under `tasks/.relay/inbox/`, prepends `Handoff-ID:` on follow-up `brain_turn` calls, and stops on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, or `HUMAN_GATE_REQUIRED`. A Relay rule-violation halt does not execute the violating step. It forwards the exact warning through `brain_turn(include_diff=False, context_paths=[])` and then follows `hands_action`. Manual Mode and Relay Mode are strictly separated: inbox pointers apply only when `.opencode/cognitive-mode.json` is `relay` or `COGNITIVE_MODE=relay`, and never override `manual`. After QA transition in `relay` mode, Hands chains QA and Code Review through `brain_turn` without asking the Manager to copy-paste, and falls back to Manual Mode only when `brain_turn` returns `MODE_LOCKED_MANUAL`. Agent prose names Brain ACP Chat and never couples to the viewer package name.
 - Relay human-gate idle: on a Relay human gate, Hands prints one idle status line and waits for the next Brain ACP Chat inbox pointer. It does not call the shell `question` tool or relay a terminal approval. The legacy review-approval question-tool section stays scoped away from relay mode.
 - Retrospective trigger: on `reflect`, `self-improve`, or `run retrospective`, the executor calls `build_retrospective_digest`, presents the read-only digest, and never exports an HQ issue with `dry_run=False` until the Manager approves that finding row and confirms the duplicate check. The target repository slug is passed at runtime and never hardcoded in the executor.
 - Bounded semantic status icons: Manager-facing Markdown may use at most one restrained status icon per heading or status badge. Machine channels, verdicts, XML, commits, and code stay plain text. Approval gates still reject emoji-only replies.
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index f2c9011..60dfa68 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -61,7 +61,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer applies only when **Relay Mode** is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay` — it NEVER overrides `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` when not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -429,7 +429,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. Manual Mode and Relay Mode are strictly separated: an incoming `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer NEVER overrides `manual` mode. If one arrives while `manual` is active, halt and report `MODE_LOCKED_MANUAL` to the Manager unless Relay Mode is explicitly enabled.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -747,8 +747,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
-- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
-  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining (Relay Mode only):**
+  - Execute `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers only when Relay Mode is explicitly active via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`; never override `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config.
   - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
   - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index cd2f69d..7642370 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -42,7 +42,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer applies only when **Relay Mode** is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay` — it NEVER overrides `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` when not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -410,7 +410,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. Manual Mode and Relay Mode are strictly separated: an incoming `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer NEVER overrides `manual` mode. If one arrives while `manual` is active, halt and report `MODE_LOCKED_MANUAL` to the Manager unless Relay Mode is explicitly enabled.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -728,8 +728,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
-- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
-  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining (Relay Mode only):**
+  - Execute `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers only when Relay Mode is explicitly active via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`; never override `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config.
   - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
   - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index 8674ab3..6214566 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -26,7 +26,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer applies only when **Relay Mode** is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay` — it NEVER overrides `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` when not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -394,7 +394,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. Manual Mode and Relay Mode are strictly separated: an incoming `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer NEVER overrides `manual` mode. If one arrives while `manual` is active, halt and report `MODE_LOCKED_MANUAL` to the Manager unless Relay Mode is explicitly enabled.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -712,8 +712,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
-- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
-  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining (Relay Mode only):**
+  - Execute `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers only when Relay Mode is explicitly active via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`; never override `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config.
   - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
   - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index 141901b..ff7aca3 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -26,7 +26,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer applies only when **Relay Mode** is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay` — it NEVER overrides `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` when not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -394,7 +394,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. Manual Mode and Relay Mode are strictly separated: an incoming `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer NEVER overrides `manual` mode. If one arrives while `manual` is active, halt and report `MODE_LOCKED_MANUAL` to the Manager unless Relay Mode is explicitly enabled.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -712,8 +712,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
-- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
-  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining (Relay Mode only):**
+  - Execute `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers only when Relay Mode is explicitly active via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`; never override `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config.
   - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
   - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index c737526..7f115a1 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -24,7 +24,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer applies only when **Relay Mode** is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay` — it NEVER overrides `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` when not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -392,7 +392,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. Manual Mode and Relay Mode are strictly separated: an incoming `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer NEVER overrides `manual` mode. If one arrives while `manual` is active, halt and report `MODE_LOCKED_MANUAL` to the Manager unless Relay Mode is explicitly enabled.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -710,8 +710,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
-- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
-  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining (Relay Mode only):**
+  - Execute `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers only when Relay Mode is explicitly active via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`; never override `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config.
   - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
   - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index 3dfb6a8..d6dbba7 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -22,7 +22,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer applies only when **Relay Mode** is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay` — it NEVER overrides `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` when not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -390,7 +390,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. Manual Mode and Relay Mode are strictly separated: an incoming `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer NEVER overrides `manual` mode. If one arrives while `manual` is active, halt and report `MODE_LOCKED_MANUAL` to the Manager unless Relay Mode is explicitly enabled.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -708,8 +708,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
-- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
-  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining (Relay Mode only):**
+  - Execute `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers only when Relay Mode is explicitly active via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`; never override `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config.
   - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
   - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index d9c9669..976472b 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -23,7 +23,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer applies only when **Relay Mode** is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay` — it NEVER overrides `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` when not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -391,7 +391,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. Manual Mode and Relay Mode are strictly separated: an incoming `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer NEVER overrides `manual` mode. If one arrives while `manual` is active, halt and report `MODE_LOCKED_MANUAL` to the Manager unless Relay Mode is explicitly enabled.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -709,8 +709,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
-- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
-  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining (Relay Mode only):**
+  - Execute `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers only when Relay Mode is explicitly active via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`; never override `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config.
   - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
   - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index 57b25aa..0575f93 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -22,7 +22,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer applies only when **Relay Mode** is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay` — it NEVER overrides `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` when not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -390,7 +390,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. Manual Mode and Relay Mode are strictly separated: an incoming `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer NEVER overrides `manual` mode. If one arrives while `manual` is active, halt and report `MODE_LOCKED_MANUAL` to the Manager unless Relay Mode is explicitly enabled.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -708,8 +708,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
-- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
-  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining (Relay Mode only):**
+  - Execute `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers only when Relay Mode is explicitly active via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`; never override `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config.
   - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
   - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index f2c9011..60dfa68 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -61,7 +61,7 @@ You are the primary execution engine for the Cognitive Lead AI platform. You rec
 - **A direct message from the Manager**: validate the intent first (typos, clarity 1-5). At 3 ask one narrowing question, at 2 or below halt. Then load the matching skills, state a short plan, and get explicit approval before writing code.
 - **A review verdict** (`QA_REJECTED`, `REJECTED_NEEDS_FIXES`, or `APPROVED_WITH_CHANGES`): fix only what reproduces, dispute the rest with evidence in the task file.
 - **Nothing actionable**: say so in one line instead of inventing work.
-- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes **Relay Mode** for that handoff even when `.opencode/cognitive-mode.json` defaults to `"manual"` and local shell `COGNITIVE_MODE` is unset. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` if the server is not in `relay` mode.
+- **A relay inbox handoff pointer** (`Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml`): read that `0600` XML file from the current project root (refuse symlinks or paths outside `tasks/.relay/inbox/`), validate it against `AGENTS.md`, execute its XML task phases in order, and prepend `Handoff-ID: <handoff_id>` on the first line of your follow-up `brain_turn` discovery, QA, or review call. Receiving a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer applies only when **Relay Mode** is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay` — it NEVER overrides `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config. The Brain MCP service enforces the runtime mode and fails closed with `MODE_LOCKED_MANUAL` when not in `relay` mode.
 - **Language & Normalization Hard Gate (all inputs):** Think, reason, log, and reply ONLY in simple, technical English — NEVER mirror Persian or any other non-English input language in thoughts or responses (non-English text is permitted ONLY inside delimited verbatim evidence quotes). For any non-English, mixed-language, voice-dictated, or raw informal direct message — except standalone English approval literals governed by the Approval Literals Guard — load `prompt-refactor` via the `skill` tool FIRST before planning or editing.
 - **A retrospective trigger** (`reflect`, `self-improve`, or `run retrospective`): call `build_retrospective_digest` with `project_root`, present the read-only digest without modifying any code or prompt files, and never call `export_hq_sensor_issue` with `dry_run=False` until the Manager explicitly approves that finding row and confirms the duplicate check (pass the target repository slug from the Brain protocol at runtime; never hardcode it).

@@ -429,7 +429,7 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat

 ## Manual Mode Protocol (External Brain Courier — Default)

-The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. An incoming validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer overrides the local git `"manual"` default for that handoff under the Relay Mode Protocol, falling back to Manual Mode only if `brain_turn` returns `MODE_LOCKED_MANUAL`.
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active. Manual Mode and Relay Mode are strictly separated: an incoming `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer NEVER overrides `manual` mode. If one arrives while `manual` is active, halt and report `MODE_LOCKED_MANUAL` to the Manager unless Relay Mode is explicitly enabled.

 **Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.

@@ -747,8 +747,8 @@ When the resolved cognitive mode is `relay` (`COGNITIVE_MODE=relay` or `.opencod
   - `RELAY_PAUSED`: the Manager paused the session, or the 3-round auto-hotfix / 3x identical-diff spin guard halted the loop. Stop immediately, report the pause reason to the Manager, and wait for Resume in Brain ACP Chat — never retry in a loop.
   - `RELAY_APPROVAL_REQUIRED` or `HUMAN_GATE_REQUIRED`: executable XML was withheld pending Manager approval in Brain ACP Chat (plan approval, clarification, or PO closure). Stop, surface the gate label to the Manager, and never send approval words on the Manager's behalf.
   - `RELAY_PROJECT_UNBOUND`, `RELAY_TOKEN_MISSING`, `RELAY_AUTH_FAILED`, `RELAY_SESSION_BUSY`: stop and report the exact diagnostic code and remediation to the Manager without retrying destructively.
-- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining:**
-  - Treat any task delivered via `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` as active Relay Mode regardless of `.opencode/cognitive-mode.json` or unset local shell `COGNITIVE_MODE`.
+- **Inbox-pointer authorization and zero-copy-paste QA/Review chaining (Relay Mode only):**
+  - Execute `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointers only when Relay Mode is explicitly active via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`; never override `manual` mode or an unset `COGNITIVE_MODE` with a `manual` config.
   - After `custom_context_qa_transition` moves an inbox-delivered implementation task to `tasks/qa/<task>.md`, NEVER stop to ask the Manager to copy-paste QA or Code Review prompts: immediately call `brain_turn` (`project_root=<root>`, passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[QA Engineer], please perform adversarial testing.` (or `[Code Reviewer], please perform the final review.` for docs/CSS/trivial changes).
   - When Brain returns `VERDICT: QA_REJECTED` with exported `HANDS_HOTFIX` XML, execute the hotfix and re-call `brain_turn` for QA (honoring the 3-round and diff-hash spin guards).
   - When Brain returns `VERDICT: QA_PASSED`, immediately call `brain_turn` (passing that QA task file through `context_paths`, first line `Handoff-ID: <handoff_id>`) with `[Code Reviewer], please perform the final review.`
```
<!-- END_GIT_DIFF -->
