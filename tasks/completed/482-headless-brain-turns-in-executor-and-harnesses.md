# Task 482: Headless brain turns in the executor and harnesses

**File:** `tasks/completed/482-headless-brain-turns-in-executor-and-harnesses.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Submitted:** 2026-12-16T13:57:04Z
**Started:** 2026-12-16T13:52:04Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Make the headless `agy-brain` turn used in this session a supported Hands path inside `agents/cognitive-executor.md` and every harness that ships a prompt-only brain, instead of an ad-hoc command.

## Manager's Notes

- The working command is `agy-brain` with `--input-format stream-json`, `--output-format stream-json`, and `--disable-slash-commands`. A new session omits `--conversation`. A resumed session passes `--conversation=<id>`. The prompt is one NDJSON line: `{"event":"user","message":{"content":"..."}}`.
- The Manager watched the plan in the live Brain Viewer. The brain must call `render_output` so the browser shows the plan. Terminal text alone is the fallback when the viewer is down.
- Enhance the cognitive executor and the harness brain launchers (`agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, `claude-brain`) so this turn shape is documented and generated from the executor source. Do not invent a second brain bridge. Manual mode stays on the external brain CLI. Automatic mode keeps `brain_turn`.
- Pair this with the companion backlog task for multi-project support in the Brain Viewer. Do not implement until the Manager approves the brain plan.
- Zero-Autonomous-Commit. No `git push`.

## Local TODOs

- [x] Initial codebase exploration
- [x] Map the current `agy-brain` launcher and the executor brain-turn section
- [x] Specify the headless turn contract for each harness brain launcher
- [x] Verify functionality

## Acceptance Criteria

- [x] `agents/cognitive-executor.md` documents the headless brain turn: new session, resume by conversation id, stream-json stdin, and the viewer render requirement
- [x] Regenerated harness brain launchers match that contract, and `python3 scripts/build_antigravity_plugin.py --check` exits 0
- [x] A live `agy-brain` planning turn renders a card in the Brain Viewer through `render_output`
- [x] `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` stay byte-identical

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with mcp==1.30.0 --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/test_brain_harness_agents.py tests/test_prompt_sync.py -q
- **Expected result:** Exit code 0
- **Actual result:** Red gate before the executor edit: 1 failed, 102 passed, exit 1 (`test_headless_external_brain_turn_contract_is_in_executor_and_harnesses`). Green gate after the edit and `python3 scripts/build_antigravity_plugin.py`: 103 passed in 1.77s. QA round 2 after fixing test formatting, inaccurate wrapper docstring, and launcher/config non-leakage coverage: 103 passed in 1.39s (`rtk test ...` exit 0), `uvx ruff format --check tests/test_brain_harness_agents.py` exit 0, `python3 scripts/build_antigravity_plugin.py --check` printed `plugin (all): in sync (238 generated files, 8 harnesses)` exit 0, `agy plugin validate --strict harnesses/cognitive-lead-agy` printed `Validation passed`, `python3 scripts/prompt-build/assemble_system_prompt.py --check` exit 0, `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`, Prettier clean on all 16 changed Markdown files, `git diff HEAD -- system-prompt.md system-prompt.manual.md mcp-brain-bridge/ mcp-brain-viewer/` empty, live `command agy --agent cognitive-brain` stream-json new-session + `--conversation=<uuid>` resume + 200 KB NDJSON stdin probes exit 0. Live smoke card `msg_65690aab7b50` seq 7, project `default`, title `Verify: headless stream-json smoke`, conversation `c2b684ee-32eb-4fa3-a102-fda84fc56759`. Plan card `msg_216c04defdb5` seq 5 remains on the same feed.
- **Exit code:** 0

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A harness launcher change can attach auto-approve flags to a prompt-only brain, or a generated prompt can drift from `system-prompt.manual.md`.
- **Rollback plan:** Revert the executor and builder edits, regenerate harnesses with `python3 scripts/build_antigravity_plugin.py`, and reinstall the global brain profiles.

---

## Execution Log & Reasoning

- 2026-12-16 Autopilot locked for planning only. The Manager asked to plan this task the same way as the closed viewer task and to show the plan in the Brain Viewer. Implementation waits for an explicit plan approval. Assumption A1: a new `agy-brain` session renders to project `default`, because one viewer is connected on that feed. Task 483 is already closed and is out of this plan.
- Plan card `msg_216c04defdb5` seq 5, title `Plan: headless brain turns in executor and harnesses`, project `default`, source `agy-brain`, 13924 characters. Conversation `33ac1f4d-0e71-45e1-99ab-77e34c1f0b19`. No implementation XML was emitted.
- 2026-12-16 Manager plan approval quote: "Approved". Implementation XML is card `msg_1e2ff9e61344` on conversation `33ac1f4d-0e71-45e1-99ab-77e34c1f0b19`.
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`. Marker scan found no `build.gradle.kts`, `pyproject.toml` app, `package.json` app router, or `nest-cli.json` product stack. Matched workflow skills: `kanban-lifecycle`, `testing-verification`, `brain-orchestration`, `governance`. Reason: protocol docs, shell launcher audit, and Python build/test scripts only.
- Assumption A2: `scripts/shell-aliases.sh`, `harnesses/cognitive-lead-gemini/settings.brain.json`, and `harnesses/cognitive-lead-claude/scripts/launch-brain.sh` already matched the non-leakage contract, so those files were not edited. `claim_next` left `**File:**` on the backlog path; the header was corrected to `tasks/in-progress/` before lint.
- The executor section was added, harness copies were regenerated (238 files in sync), and global homes received the executor copy without a service restart. Interactive brain launchers were not given `--dangerously-skip-permissions`.
- 2026-12-16 **[QA Engineer — Round 1 Verdict: `QA_REJECTED`]** Audited the staged diff against `AGENTS.md` (Verification Mandate, Multi-Harness Sync, ZAC), `docs/conventions.md` (Edit Tool Discipline, Task-Number Reference Discipline, Banned Phrasings, Living Folder Docs), `agents/cognitive-executor.md`, `scripts/shell-aliases.sh`, `mcp-brain-viewer/static/viewer.js`, and global `~/.gemini/antigravity-cli/settings.json`. Core contract, live `command agy --agent cognitive-brain` stream-json new-session and `--conversation=<uuid>` resume probes, 200 KB NDJSON stdin framing, generated harness parity (238 files across 8 harnesses), global executor sync, and protected-path byte-identity (`system-prompt.md`, `system-prompt.manual.md`, `mcp-brain-bridge/`, `mcp-brain-viewer/static/viewer.js`, global `settings.json`) all held. Three concrete defects reproduced in the newly added tests in `tests/test_brain_harness_agents.py`:
  - F1 (`tests/test_brain_harness_agents.py`): `uvx ruff format --check tests/test_brain_harness_agents.py` exited 1 on newly added `"source=\"agy-brain\""` quoting.
  - F2 (`tests/test_brain_harness_agents.py`): the docstring of `test_prompt_only_brain_launchers_do_not_carry_the_headless_permission_flag` claimed the Hands `agy()` wrapper adds `--dangerously-skip-permissions` only when no agent was chosen; live dry-run (`CL_DRY_RUN=1 agy --agent cognitive-brain --input-format stream-json`) proved `agy()` adds `--dangerously-skip-permissions` unconditionally on non-subcommands and gates only `--agent cognitive-executor` on `_cl_has_flag "--agent"`.
  - F3 (`tests/test_brain_harness_agents.py`): non-leakage coverage checked only 3 flags in `scripts/shell-aliases.sh` and omitted `harnesses/cognitive-lead-claude/scripts/launch-brain.sh`, `harnesses/cognitive-lead-gemini/settings.brain.json`, `harnesses/cognitive-lead-opencode/brain-profile/opencode.json`, `harnesses/cognitive-lead-{agy,grok}/agents/cognitive-brain.md`, plus `--approval-mode=yolo`, `--force`, `--approve-mcps`, and `--permission-mode`; executor-copy coverage also checked `len(copies) >= 6` instead of pinning all 9 exact paths plus `--conversation="$CONVERSATION_ID"`, `final=true`, and `Never edit global \`settings.json\``.
  - Applied surgical remediation to `tests/test_brain_harness_agents.py` only; no edits to prompts, bridge, viewer, generated harnesses, or global settings.
- 2026-12-16 **[QA Engineer — Round 2 Verdict: `QA_PASSED`]** Re-verified all fixes and gates fresh against `AGENTS.md` (Verification Mandate) and `docs/conventions.md`:
  - `rtk test uv run --with pytest --with mcp==1.30.0 --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/test_brain_harness_agents.py tests/test_prompt_sync.py -q` -> `103 passed in 1.39s`, exit code `0`.
  - `uvx ruff format --check tests/test_brain_harness_agents.py` -> `1 file already formatted`, exit code `0`; `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (238 generated files, 8 harnesses)`, exit code `0`; `agy plugin validate --strict harnesses/cognitive-lead-agy` -> `Validation passed`; `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> exit code `0`; `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`; Prettier check clean on all 16 changed Markdown files; banned reasoning-extraction grep zero matches; task-number prose grep zero matches.
  - Non-leakage verified across `scripts/shell-aliases.sh`, `harnesses/cognitive-lead-claude/scripts/launch-brain.sh`, `harnesses/cognitive-lead-gemini/settings.brain.json`, `harnesses/cognitive-lead-opencode/brain-profile/opencode.json`, and `harnesses/cognitive-lead-{agy,grok}/agents/cognitive-brain.md` frontmatter, plus live dry-run proof contrasting `agy --agent cognitive-brain` vs `agy-brain`.
  - Protected paths untouched and byte-identical: `system-prompt.md`, `system-prompt.manual.md`, `mcp-brain-bridge/`, `mcp-brain-viewer/static/viewer.js` (Mermaid remains escaped `<pre><code>` source), and global `~/.gemini/antigravity-cli/settings.json`.
- 2026-12-16 **[Code Reviewer — Verdict: `APPROVED` / `PO_REVIEW_PENDING`]** Audited the full diff against Acceptance Criteria, `AGENTS.md`, `docs/conventions.md`, `docs/antigravity.md`, `agents/{README,DECISIONS}.md`, `scripts/{README,DECISIONS}.md`, and `CHANGELOG.md`:
  - All four Acceptance Criteria are verified with fresh evidence: `agents/cognitive-executor.md` documents the headless `command agy --agent cognitive-brain` turn (new session, `--conversation="$CONVERSATION_ID"` resume, 128 KB NDJSON stdin framing, Brain Viewer `render_output`, and headless-only `--dangerously-skip-permissions` exception with prompt-level guardrails); all 9 executor copies across source and harnesses match `scripts/build_antigravity_plugin.py --check` (238 files, 8 harnesses, exit 0) and global installs match without hand-editing generated harness files; live viewer cards exist on the `default` feed (`msg_216c04defdb5` seq 5, `msg_65690aab7b50` seq 7); `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` stay byte-identical.
  - Strict launcher non-leakage holds across interactive `agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, and `claude-brain`, `settings.brain.json`, and `launch-brain.sh`. `viewer.js` and global `settings.json` stay untouched.
  - Living Folder Docs (`agents/{README,DECISIONS}.md`, `docs/{antigravity,DECISIONS}.md`, `scripts/{README,DECISIONS}.md`) and `CHANGELOG.md` (Parse-Then-Append) are synchronized; Zero-Autonomous-Commit preserved.
  - Technical approval recorded: `APPROVED` and `PO_REVIEW_PENDING` — closure requires explicit Manager approval ("Approved for closure" or "Close task"). Task file remains in `tasks/qa/`.
- Manager closure quote: "Approved for closure"
- Closure: QA_PASSED and PO_REVIEW_PENDING were already recorded. The Manager approved closure. Moving the task to tasks/completed/482-headless-brain-turns-in-executor-and-harnesses.md and closing through custom_context_commit_and_clean_task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 7fd32fd..99cbe90 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 482 — Headless brain turns in the executor and harnesses (2026-12-16):** `agents/cognitive-executor.md` now documents the manual-mode headless `command agy --agent cognitive-brain` turn: stream-json stdin, resume by conversation id, Brain Viewer `render_output`, and `--dangerously-skip-permissions` only on that headless command. Interactive `agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, and `claude-brain` stay free of auto-approve flags. `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` stay byte-identical.
+
 - **Task 483 — Multi-project Brain Viewer feeds (2026-12-16):** one viewer process keeps a separate live feed per project slug. `render_output` resolves project from the tool argument, then `X-Brain-Project`, then `/mcp?project=`, then `default`. Appends cannot move a card to another project. The browser switcher uses `?project=`, and SSE `event: projects` carries metadata only. Legacy SQLite files gain the column from `mcp-brain-viewer/migrations/001_messages_project_up.sql`. QA round 1 hardened slug validation against leading/trailing control characters, made hub message fan-out and SSE live delivery fail closed on missing project tags, added `Cache-Control: no-store` to `/events` error responses, and fixed browser initial project selection, history Back navigation, project-switch timer/EventSource races, and logout UI cleanup.

 - **Task 481 — Drop Brain Workbench and build `mcp-brain-viewer` (2026-12-16):** removed the workbench (Tasks 478-480) locally and from the host, salvaged its vetted clock, auth, and renderer modules into `mcp-brain-viewer/`, and shipped a loopback-only Streamable HTTP MCP singleton on `127.0.0.1:8110` (`render_output`, `viewer_status`) with an authenticated SSE live viewer and poll fallback. Every `*-brain` harness profile now carries the `<brain_viewer_output_contract>` with a brain-viewer-only tool surface; both system prompts and `mcp-brain-bridge/` stay byte-identical. QA round 1 replaced SSE comment heartbeats with named `event: ping` frames, closes revoked streams before the next push, rejects stray WebSocket upgrades with code 1008, and writes a concrete launcher id into each harness `source` attribute.
diff --git a/agents/DECISIONS.md b/agents/DECISIONS.md
index ea99355..c30b491 100644
--- a/agents/DECISIONS.md
+++ b/agents/DECISIONS.md
@@ -27,6 +27,15 @@ Decision: Decouple the topologies cleanly: MODE: manual restores the human couri
 Consequences: External web Brains and local MCP agents can both operate without protocol collisions.
 Rollback: Revert to 9.75.0 prompt fragments.

+## Headless external Brain turns stay on the CLI
+
+Date: 2026-12-16
+Status: accepted
+Context: Manual mode cannot call MCP `brain_turn`. A live headless `agy` turn needs stream-json stdin and Brain Viewer `render_output`, but headless `agy` auto-denies MCP unless a permission flag or a global settings allow rule is present.
+Decision: Document the headless turn in `agents/cognitive-executor.md`. Pass `--dangerously-skip-permissions` only on `command agy --agent cognitive-brain` with the stream-json flags. Leave interactive `agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, and `claude-brain` free of auto-approve flags. Do not edit global `settings.json` or add a second brain bridge.
+Consequences: Regenerated harness executor copies carry the same contract. Viewer output stays Markdown because Mermaid renders as escaped source.
+Rollback: Remove the headless section and regenerate the harnesses.
+
 # Architectural Decisions: agents

 ## Discovery-fed retries must ground with bodies, not prose
diff --git a/agents/README.md b/agents/README.md
index 063098c..99f282e 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -34,4 +34,4 @@ Review checklist addition:

 ## Manual Mode Protocol

-The executor reads `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` env override. Manual mode is the default: the Hands executes Brain-issued XML mechanically, compiles ALL discovery context into ONE self-contained `context-reports/*.md` file via one `custom_context.read_source_files` call, and hands fenced QA/review prompts to the Manager. The only discovery reply is ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `### Context Manifest`, `Context-Paths` prose, `brain_turn`, Seat Check, or Brain Context-Map applies while the mode is locked. Automatic sections remain intact and labeled for `COGNITIVE_MODE=automatic`. The discovery agent keeps the `### Context Manifest` with concrete `#Lstart-end` paths in Automatic Mode only. SmartCompact is tuned for a 200k Hands window with lossless auto-trim at 20% (~40k) and a mandatory post-task `compact_context` reset.
+The executor reads `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` env override. Manual mode is the default: the Hands executes Brain-issued XML mechanically, compiles ALL discovery context into ONE self-contained `context-reports/*.md` file via one `custom_context.read_source_files` call, and hands fenced QA/review prompts to the Manager. The only discovery reply is ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `### Context Manifest`, `Context-Paths` prose, `brain_turn`, Seat Check, or Brain Context-Map applies while the mode is locked. Automatic sections remain intact and labeled for `COGNITIVE_MODE=automatic`. The discovery agent keeps the `### Context Manifest` with concrete `#Lstart-end` paths in Automatic Mode only. SmartCompact is tuned for a 200k Hands window with lossless auto-trim at 20% (~40k) and a mandatory post-task `compact_context` reset. A non-interactive manual Brain turn uses `command agy --agent cognitive-brain` with stream-json stdin, renders through `render_output`, and keeps `--dangerously-skip-permissions` off the interactive `*-brain` launchers.
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index f608746..c00e98c 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -450,6 +450,41 @@ or

 On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.

+## Headless External Brain Turns (Manual Mode CLI Path)
+
+When `.opencode/cognitive-mode.json` is `manual` and Hands invokes an external Brain CLI non-interactively (instead of web-chat copy-paste), follow this contract strictly:
+
+1. **Mode Boundary:** Manual mode forbids MCP `brain_turn`. Automatic mode keeps its existing MCP `brain_turn` workflow unchanged. Never create or call a second MCP brain bridge.
+2. **Command Shape and Session Lifecycle (`agy`):** Always invoke `command agy` directly with explicit `--agent cognitive-brain` so the Hands `agy()` shell wrapper never injects `--agent cognitive-executor`:
+   - **New session (omit `--conversation`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     Capture the conversation UUID returned in the `stream-json` output and record it for follow-up turns on the same task.
+   - **Resume session (pass `--conversation=`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --conversation="$CONVERSATION_ID" \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     If resume fails because the conversation ID is invalid or expired, retry at most once as a fresh session (omitting `--conversation`) and log the reset explicitly.
+3. **NDJSON Stdin Framing (128 KB `argv` Limit):** Always send the prompt over `stdin` as one programmatically serialized NDJSON line — never as a positional CLI argument — because Linux enforces a 128 KB `argv` limit:
+   ```bash
+   PAYLOAD_JSON="$(printf '%s' "$PROMPT_TEXT" | python3 -c 'import json, sys; print(json.dumps({"event": "user", "message": {"content": sys.stdin.read()}}))')"
+   ```
+4. **Brain Viewer `render_output` Requirement:** Every substantive headless Brain turn (plans, blueprints, reviews, QA verdicts, structured analyses) MUST instruct the Brain to render its response to the live Brain Viewer (`127.0.0.1:8110`) via `brain-viewer` `render_output` (`title`, `source="agy-brain"`, `project` set to the active viewer project with one retry omitting `project` if rejected, `final=true`). Keep terminal output to a brief 2–3 line confirmation, printing the full response to terminal only if `render_output` errors or the viewer is unreachable. Use plain Markdown headings, numbered steps, and tables instead of Mermaid diagrams because `viewer.js` renders Mermaid blocks as escaped source.
+5. **Scoped `agy` MCP Permission Exception (No Global Settings Edit):** Headless `agy` auto-denies MCP tool calls (including `render_output`) unless `--dangerously-skip-permissions` is present or a settings allow rule exists. Never edit global `settings.json`. Because `docs/antigravity.md` confirms headless `agy` init still declares built-in tools even when the agent sets `tools` to an empty list, `--dangerously-skip-permissions` is allowed ONLY on this Hands-launched headless `command agy --agent cognitive-brain --input-format stream-json --output-format stream-json --disable-slash-commands` path, paired with explicit prompt-level viewer-only guardrails (zero repository edits, zero shell commands, `brain-viewer` tools only).
+6. **Strict Launcher Non-Leakage:** Never attach `--dangerously-skip-permissions` or any broad auto-approve flag to interactive `agy-brain` in `scripts/shell-aliases.sh` or to `grok-brain`, `oc-brain`, `gemini-brain`, or `claude-brain` (including `settings.brain.json` and `launch-brain.sh`).
+
 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index cb55ac1..72ee577 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -162,3 +162,10 @@
 - **Decision:** Author agents and skills only in `agents/*.md` and `skill-templates/`. Generate every harness under `harnesses/`. Install the runtime only into the global homes named in `docs/conventions.md`. Leave `.agents/plugins/` without a `plugin.json`. Do not emit a project `.cursor/` agent or rule copy. Gemini uses the extension link only.
 - **Consequences:** Opening this repo does not install a second agent. `agy plugin install harnesses/cognitive-lead-agy` updates `~/.gemini/config/plugins/cognitive-lead/`. Cursor and Grok keep reading `~/.cursor/` and `~/.grok/`.
 - **Rollback:** Move `harnesses/cognitive-lead-agy` back under `.agents/plugins/cognitive-lead`, restore the project `.cursor/` outputs in the builder, and reinstall the plugin from that path.
+
+## [2026-12-16] ADR-024: Headless agy-brain turn is a documented CLI path
+
+- **Context:** Manual mode cannot call MCP `brain_turn`. A non-interactive Brain turn still has to show its plan in the Brain Viewer, and headless `agy` auto-denies MCP unless the command passes a permission flag.
+- **Decision:** `docs/antigravity.md` records the stream-json stdin command, the resume flag, and the headless-only `--dangerously-skip-permissions` exception. Interactive brain launchers stay free of that flag. Global `settings.json` stays untouched. Viewer cards stay Markdown because Mermaid renders as escaped source.
+- **Consequences:** The same contract is generated into every harness executor copy from `agents/cognitive-executor.md`.
+- **Rollback:** Remove the subsection and regenerate the harnesses.
diff --git a/docs/antigravity.md b/docs/antigravity.md
index e72cce7..ad19c63 100644
--- a/docs/antigravity.md
+++ b/docs/antigravity.md
@@ -136,3 +136,9 @@ The goal is one repo that installs into OpenCode (`harnesses/cognitive-lead-open
 The Antigravity bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the built manual system prompt (no platform banner inside the prompt body). Its frontmatter selects it as the primary agent (`mainAgent: true`, `subagent: false`), allows no tools (`tools: []`), disables command execution (`commandExecutionPolicy: "off"`), drops MCP and customization inheritance (`inheritMcp: false`, `inheritCustomizations: false`), and removes the default Antigravity prompt sections and default tools (`excludeDefaultComponents: true`), so the manual prompt is the whole system prompt. Launch it through the `agy-brain` shell launcher or with `agy --agent cognitive-brain`; headless probes use `agy --agent cognitive-brain --print --disable-slash-commands --output-format json`.

 Declaration audit (verified live on `agy` 1.5.30): the headless stream-json `init` event still declares the full built-in tool catalog, including task management and command execution, through both the workspace-agent route and the workspace-plugin route, even though the definition sets `tools: []`, `commandExecutionPolicy: "off"`, and `excludeDefaultComponents: true`. Upstream reports likewise show `disallowedTools` and `disabledTools` keys being ignored entirely. The generated definition therefore follows the documented contract and the model made zero tool calls during the live probe, but declaration-level zero-tool enforcement is an upstream gap on this version: re-inspect the `init` event after every `agy` upgrade instead of trusting the definition alone.
+
+### Supported headless agy-brain turn
+
+Hands launches a non-interactive Brain turn with `command agy` so the Hands `agy()` wrapper cannot replace the agent. A new session omits `--conversation`. A resumed session passes `--conversation=<uuid>`. The flags are `--agent cognitive-brain`, `--input-format stream-json`, `--output-format stream-json`, and `--disable-slash-commands`. The prompt is one NDJSON line on stdin, `{"event":"user","message":{"content":"..."}}`, because the Linux argv limit is 128 KB.
+
+Headless `agy` auto-denies MCP, including Brain Viewer `render_output`, unless the same command also passes `--dangerously-skip-permissions`. That flag stays on this headless Hands command only. Do not write a global `settings.json` allow rule. The init event still advertises built-in tools, so the prompt must keep the turn to viewer tools and forbid repository edits and shell commands. Interactive `agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, and `claude-brain` do not receive that flag. Viewer cards use Markdown headings, numbered steps, and tables. Mermaid stays escaped source in `viewer.js`.
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index f678a5e..f39601d 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -431,6 +431,41 @@ or

 On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.

+## Headless External Brain Turns (Manual Mode CLI Path)
+
+When `.opencode/cognitive-mode.json` is `manual` and Hands invokes an external Brain CLI non-interactively (instead of web-chat copy-paste), follow this contract strictly:
+
+1. **Mode Boundary:** Manual mode forbids MCP `brain_turn`. Automatic mode keeps its existing MCP `brain_turn` workflow unchanged. Never create or call a second MCP brain bridge.
+2. **Command Shape and Session Lifecycle (`agy`):** Always invoke `command agy` directly with explicit `--agent cognitive-brain` so the Hands `agy()` shell wrapper never injects `--agent cognitive-executor`:
+   - **New session (omit `--conversation`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     Capture the conversation UUID returned in the `stream-json` output and record it for follow-up turns on the same task.
+   - **Resume session (pass `--conversation=`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --conversation="$CONVERSATION_ID" \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     If resume fails because the conversation ID is invalid or expired, retry at most once as a fresh session (omitting `--conversation`) and log the reset explicitly.
+3. **NDJSON Stdin Framing (128 KB `argv` Limit):** Always send the prompt over `stdin` as one programmatically serialized NDJSON line — never as a positional CLI argument — because Linux enforces a 128 KB `argv` limit:
+   ```bash
+   PAYLOAD_JSON="$(printf '%s' "$PROMPT_TEXT" | python3 -c 'import json, sys; print(json.dumps({"event": "user", "message": {"content": sys.stdin.read()}}))')"
+   ```
+4. **Brain Viewer `render_output` Requirement:** Every substantive headless Brain turn (plans, blueprints, reviews, QA verdicts, structured analyses) MUST instruct the Brain to render its response to the live Brain Viewer (`127.0.0.1:8110`) via `brain-viewer` `render_output` (`title`, `source="agy-brain"`, `project` set to the active viewer project with one retry omitting `project` if rejected, `final=true`). Keep terminal output to a brief 2–3 line confirmation, printing the full response to terminal only if `render_output` errors or the viewer is unreachable. Use plain Markdown headings, numbered steps, and tables instead of Mermaid diagrams because `viewer.js` renders Mermaid blocks as escaped source.
+5. **Scoped `agy` MCP Permission Exception (No Global Settings Edit):** Headless `agy` auto-denies MCP tool calls (including `render_output`) unless `--dangerously-skip-permissions` is present or a settings allow rule exists. Never edit global `settings.json`. Because `docs/antigravity.md` confirms headless `agy` init still declares built-in tools even when the agent sets `tools` to an empty list, `--dangerously-skip-permissions` is allowed ONLY on this Hands-launched headless `command agy --agent cognitive-brain --input-format stream-json --output-format stream-json --disable-slash-commands` path, paired with explicit prompt-level viewer-only guardrails (zero repository edits, zero shell commands, `brain-viewer` tools only).
+6. **Strict Launcher Non-Leakage:** Never attach `--dangerously-skip-permissions` or any broad auto-approve flag to interactive `agy-brain` in `scripts/shell-aliases.sh` or to `grok-brain`, `oc-brain`, `gemini-brain`, or `claude-brain` (including `settings.brain.json` and `launch-brain.sh`).
+
 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index e73e9ea..93f7c29 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -415,6 +415,41 @@ or

 On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.

+## Headless External Brain Turns (Manual Mode CLI Path)
+
+When `.opencode/cognitive-mode.json` is `manual` and Hands invokes an external Brain CLI non-interactively (instead of web-chat copy-paste), follow this contract strictly:
+
+1. **Mode Boundary:** Manual mode forbids MCP `brain_turn`. Automatic mode keeps its existing MCP `brain_turn` workflow unchanged. Never create or call a second MCP brain bridge.
+2. **Command Shape and Session Lifecycle (`agy`):** Always invoke `command agy` directly with explicit `--agent cognitive-brain` so the Hands `agy()` shell wrapper never injects `--agent cognitive-executor`:
+   - **New session (omit `--conversation`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     Capture the conversation UUID returned in the `stream-json` output and record it for follow-up turns on the same task.
+   - **Resume session (pass `--conversation=`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --conversation="$CONVERSATION_ID" \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     If resume fails because the conversation ID is invalid or expired, retry at most once as a fresh session (omitting `--conversation`) and log the reset explicitly.
+3. **NDJSON Stdin Framing (128 KB `argv` Limit):** Always send the prompt over `stdin` as one programmatically serialized NDJSON line — never as a positional CLI argument — because Linux enforces a 128 KB `argv` limit:
+   ```bash
+   PAYLOAD_JSON="$(printf '%s' "$PROMPT_TEXT" | python3 -c 'import json, sys; print(json.dumps({"event": "user", "message": {"content": sys.stdin.read()}}))')"
+   ```
+4. **Brain Viewer `render_output` Requirement:** Every substantive headless Brain turn (plans, blueprints, reviews, QA verdicts, structured analyses) MUST instruct the Brain to render its response to the live Brain Viewer (`127.0.0.1:8110`) via `brain-viewer` `render_output` (`title`, `source="agy-brain"`, `project` set to the active viewer project with one retry omitting `project` if rejected, `final=true`). Keep terminal output to a brief 2–3 line confirmation, printing the full response to terminal only if `render_output` errors or the viewer is unreachable. Use plain Markdown headings, numbered steps, and tables instead of Mermaid diagrams because `viewer.js` renders Mermaid blocks as escaped source.
+5. **Scoped `agy` MCP Permission Exception (No Global Settings Edit):** Headless `agy` auto-denies MCP tool calls (including `render_output`) unless `--dangerously-skip-permissions` is present or a settings allow rule exists. Never edit global `settings.json`. Because `docs/antigravity.md` confirms headless `agy` init still declares built-in tools even when the agent sets `tools` to an empty list, `--dangerously-skip-permissions` is allowed ONLY on this Hands-launched headless `command agy --agent cognitive-brain --input-format stream-json --output-format stream-json --disable-slash-commands` path, paired with explicit prompt-level viewer-only guardrails (zero repository edits, zero shell commands, `brain-viewer` tools only).
+6. **Strict Launcher Non-Leakage:** Never attach `--dangerously-skip-permissions` or any broad auto-approve flag to interactive `agy-brain` in `scripts/shell-aliases.sh` or to `grok-brain`, `oc-brain`, `gemini-brain`, or `claude-brain` (including `settings.brain.json` and `launch-brain.sh`).
+
 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index 566bede..56c2561 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -415,6 +415,41 @@ or

 On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.

+## Headless External Brain Turns (Manual Mode CLI Path)
+
+When `.opencode/cognitive-mode.json` is `manual` and Hands invokes an external Brain CLI non-interactively (instead of web-chat copy-paste), follow this contract strictly:
+
+1. **Mode Boundary:** Manual mode forbids MCP `brain_turn`. Automatic mode keeps its existing MCP `brain_turn` workflow unchanged. Never create or call a second MCP brain bridge.
+2. **Command Shape and Session Lifecycle (`agy`):** Always invoke `command agy` directly with explicit `--agent cognitive-brain` so the Hands `agy()` shell wrapper never injects `--agent cognitive-executor`:
+   - **New session (omit `--conversation`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     Capture the conversation UUID returned in the `stream-json` output and record it for follow-up turns on the same task.
+   - **Resume session (pass `--conversation=`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --conversation="$CONVERSATION_ID" \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     If resume fails because the conversation ID is invalid or expired, retry at most once as a fresh session (omitting `--conversation`) and log the reset explicitly.
+3. **NDJSON Stdin Framing (128 KB `argv` Limit):** Always send the prompt over `stdin` as one programmatically serialized NDJSON line — never as a positional CLI argument — because Linux enforces a 128 KB `argv` limit:
+   ```bash
+   PAYLOAD_JSON="$(printf '%s' "$PROMPT_TEXT" | python3 -c 'import json, sys; print(json.dumps({"event": "user", "message": {"content": sys.stdin.read()}}))')"
+   ```
+4. **Brain Viewer `render_output` Requirement:** Every substantive headless Brain turn (plans, blueprints, reviews, QA verdicts, structured analyses) MUST instruct the Brain to render its response to the live Brain Viewer (`127.0.0.1:8110`) via `brain-viewer` `render_output` (`title`, `source="agy-brain"`, `project` set to the active viewer project with one retry omitting `project` if rejected, `final=true`). Keep terminal output to a brief 2–3 line confirmation, printing the full response to terminal only if `render_output` errors or the viewer is unreachable. Use plain Markdown headings, numbered steps, and tables instead of Mermaid diagrams because `viewer.js` renders Mermaid blocks as escaped source.
+5. **Scoped `agy` MCP Permission Exception (No Global Settings Edit):** Headless `agy` auto-denies MCP tool calls (including `render_output`) unless `--dangerously-skip-permissions` is present or a settings allow rule exists. Never edit global `settings.json`. Because `docs/antigravity.md` confirms headless `agy` init still declares built-in tools even when the agent sets `tools` to an empty list, `--dangerously-skip-permissions` is allowed ONLY on this Hands-launched headless `command agy --agent cognitive-brain --input-format stream-json --output-format stream-json --disable-slash-commands` path, paired with explicit prompt-level viewer-only guardrails (zero repository edits, zero shell commands, `brain-viewer` tools only).
+6. **Strict Launcher Non-Leakage:** Never attach `--dangerously-skip-permissions` or any broad auto-approve flag to interactive `agy-brain` in `scripts/shell-aliases.sh` or to `grok-brain`, `oc-brain`, `gemini-brain`, or `claude-brain` (including `settings.brain.json` and `launch-brain.sh`).
+
 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index 3a7fd5b..8accf8d 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -413,6 +413,41 @@ or

 On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.

+## Headless External Brain Turns (Manual Mode CLI Path)
+
+When `.opencode/cognitive-mode.json` is `manual` and Hands invokes an external Brain CLI non-interactively (instead of web-chat copy-paste), follow this contract strictly:
+
+1. **Mode Boundary:** Manual mode forbids MCP `brain_turn`. Automatic mode keeps its existing MCP `brain_turn` workflow unchanged. Never create or call a second MCP brain bridge.
+2. **Command Shape and Session Lifecycle (`agy`):** Always invoke `command agy` directly with explicit `--agent cognitive-brain` so the Hands `agy()` shell wrapper never injects `--agent cognitive-executor`:
+   - **New session (omit `--conversation`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     Capture the conversation UUID returned in the `stream-json` output and record it for follow-up turns on the same task.
+   - **Resume session (pass `--conversation=`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --conversation="$CONVERSATION_ID" \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     If resume fails because the conversation ID is invalid or expired, retry at most once as a fresh session (omitting `--conversation`) and log the reset explicitly.
+3. **NDJSON Stdin Framing (128 KB `argv` Limit):** Always send the prompt over `stdin` as one programmatically serialized NDJSON line — never as a positional CLI argument — because Linux enforces a 128 KB `argv` limit:
+   ```bash
+   PAYLOAD_JSON="$(printf '%s' "$PROMPT_TEXT" | python3 -c 'import json, sys; print(json.dumps({"event": "user", "message": {"content": sys.stdin.read()}}))')"
+   ```
+4. **Brain Viewer `render_output` Requirement:** Every substantive headless Brain turn (plans, blueprints, reviews, QA verdicts, structured analyses) MUST instruct the Brain to render its response to the live Brain Viewer (`127.0.0.1:8110`) via `brain-viewer` `render_output` (`title`, `source="agy-brain"`, `project` set to the active viewer project with one retry omitting `project` if rejected, `final=true`). Keep terminal output to a brief 2–3 line confirmation, printing the full response to terminal only if `render_output` errors or the viewer is unreachable. Use plain Markdown headings, numbered steps, and tables instead of Mermaid diagrams because `viewer.js` renders Mermaid blocks as escaped source.
+5. **Scoped `agy` MCP Permission Exception (No Global Settings Edit):** Headless `agy` auto-denies MCP tool calls (including `render_output`) unless `--dangerously-skip-permissions` is present or a settings allow rule exists. Never edit global `settings.json`. Because `docs/antigravity.md` confirms headless `agy` init still declares built-in tools even when the agent sets `tools` to an empty list, `--dangerously-skip-permissions` is allowed ONLY on this Hands-launched headless `command agy --agent cognitive-brain --input-format stream-json --output-format stream-json --disable-slash-commands` path, paired with explicit prompt-level viewer-only guardrails (zero repository edits, zero shell commands, `brain-viewer` tools only).
+6. **Strict Launcher Non-Leakage:** Never attach `--dangerously-skip-permissions` or any broad auto-approve flag to interactive `agy-brain` in `scripts/shell-aliases.sh` or to `grok-brain`, `oc-brain`, `gemini-brain`, or `claude-brain` (including `settings.brain.json` and `launch-brain.sh`).
+
 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index 89bac59..de36ce1 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -411,6 +411,41 @@ or

 On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.

+## Headless External Brain Turns (Manual Mode CLI Path)
+
+When `.opencode/cognitive-mode.json` is `manual` and Hands invokes an external Brain CLI non-interactively (instead of web-chat copy-paste), follow this contract strictly:
+
+1. **Mode Boundary:** Manual mode forbids MCP `brain_turn`. Automatic mode keeps its existing MCP `brain_turn` workflow unchanged. Never create or call a second MCP brain bridge.
+2. **Command Shape and Session Lifecycle (`agy`):** Always invoke `command agy` directly with explicit `--agent cognitive-brain` so the Hands `agy()` shell wrapper never injects `--agent cognitive-executor`:
+   - **New session (omit `--conversation`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     Capture the conversation UUID returned in the `stream-json` output and record it for follow-up turns on the same task.
+   - **Resume session (pass `--conversation=`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --conversation="$CONVERSATION_ID" \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     If resume fails because the conversation ID is invalid or expired, retry at most once as a fresh session (omitting `--conversation`) and log the reset explicitly.
+3. **NDJSON Stdin Framing (128 KB `argv` Limit):** Always send the prompt over `stdin` as one programmatically serialized NDJSON line — never as a positional CLI argument — because Linux enforces a 128 KB `argv` limit:
+   ```bash
+   PAYLOAD_JSON="$(printf '%s' "$PROMPT_TEXT" | python3 -c 'import json, sys; print(json.dumps({"event": "user", "message": {"content": sys.stdin.read()}}))')"
+   ```
+4. **Brain Viewer `render_output` Requirement:** Every substantive headless Brain turn (plans, blueprints, reviews, QA verdicts, structured analyses) MUST instruct the Brain to render its response to the live Brain Viewer (`127.0.0.1:8110`) via `brain-viewer` `render_output` (`title`, `source="agy-brain"`, `project` set to the active viewer project with one retry omitting `project` if rejected, `final=true`). Keep terminal output to a brief 2–3 line confirmation, printing the full response to terminal only if `render_output` errors or the viewer is unreachable. Use plain Markdown headings, numbered steps, and tables instead of Mermaid diagrams because `viewer.js` renders Mermaid blocks as escaped source.
+5. **Scoped `agy` MCP Permission Exception (No Global Settings Edit):** Headless `agy` auto-denies MCP tool calls (including `render_output`) unless `--dangerously-skip-permissions` is present or a settings allow rule exists. Never edit global `settings.json`. Because `docs/antigravity.md` confirms headless `agy` init still declares built-in tools even when the agent sets `tools` to an empty list, `--dangerously-skip-permissions` is allowed ONLY on this Hands-launched headless `command agy --agent cognitive-brain --input-format stream-json --output-format stream-json --disable-slash-commands` path, paired with explicit prompt-level viewer-only guardrails (zero repository edits, zero shell commands, `brain-viewer` tools only).
+6. **Strict Launcher Non-Leakage:** Never attach `--dangerously-skip-permissions` or any broad auto-approve flag to interactive `agy-brain` in `scripts/shell-aliases.sh` or to `grok-brain`, `oc-brain`, `gemini-brain`, or `claude-brain` (including `settings.brain.json` and `launch-brain.sh`).
+
 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index b6589e9..9c8e578 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -412,6 +412,41 @@ or

 On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.

+## Headless External Brain Turns (Manual Mode CLI Path)
+
+When `.opencode/cognitive-mode.json` is `manual` and Hands invokes an external Brain CLI non-interactively (instead of web-chat copy-paste), follow this contract strictly:
+
+1. **Mode Boundary:** Manual mode forbids MCP `brain_turn`. Automatic mode keeps its existing MCP `brain_turn` workflow unchanged. Never create or call a second MCP brain bridge.
+2. **Command Shape and Session Lifecycle (`agy`):** Always invoke `command agy` directly with explicit `--agent cognitive-brain` so the Hands `agy()` shell wrapper never injects `--agent cognitive-executor`:
+   - **New session (omit `--conversation`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     Capture the conversation UUID returned in the `stream-json` output and record it for follow-up turns on the same task.
+   - **Resume session (pass `--conversation=`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --conversation="$CONVERSATION_ID" \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     If resume fails because the conversation ID is invalid or expired, retry at most once as a fresh session (omitting `--conversation`) and log the reset explicitly.
+3. **NDJSON Stdin Framing (128 KB `argv` Limit):** Always send the prompt over `stdin` as one programmatically serialized NDJSON line — never as a positional CLI argument — because Linux enforces a 128 KB `argv` limit:
+   ```bash
+   PAYLOAD_JSON="$(printf '%s' "$PROMPT_TEXT" | python3 -c 'import json, sys; print(json.dumps({"event": "user", "message": {"content": sys.stdin.read()}}))')"
+   ```
+4. **Brain Viewer `render_output` Requirement:** Every substantive headless Brain turn (plans, blueprints, reviews, QA verdicts, structured analyses) MUST instruct the Brain to render its response to the live Brain Viewer (`127.0.0.1:8110`) via `brain-viewer` `render_output` (`title`, `source="agy-brain"`, `project` set to the active viewer project with one retry omitting `project` if rejected, `final=true`). Keep terminal output to a brief 2–3 line confirmation, printing the full response to terminal only if `render_output` errors or the viewer is unreachable. Use plain Markdown headings, numbered steps, and tables instead of Mermaid diagrams because `viewer.js` renders Mermaid blocks as escaped source.
+5. **Scoped `agy` MCP Permission Exception (No Global Settings Edit):** Headless `agy` auto-denies MCP tool calls (including `render_output`) unless `--dangerously-skip-permissions` is present or a settings allow rule exists. Never edit global `settings.json`. Because `docs/antigravity.md` confirms headless `agy` init still declares built-in tools even when the agent sets `tools` to an empty list, `--dangerously-skip-permissions` is allowed ONLY on this Hands-launched headless `command agy --agent cognitive-brain --input-format stream-json --output-format stream-json --disable-slash-commands` path, paired with explicit prompt-level viewer-only guardrails (zero repository edits, zero shell commands, `brain-viewer` tools only).
+6. **Strict Launcher Non-Leakage:** Never attach `--dangerously-skip-permissions` or any broad auto-approve flag to interactive `agy-brain` in `scripts/shell-aliases.sh` or to `grok-brain`, `oc-brain`, `gemini-brain`, or `claude-brain` (including `settings.brain.json` and `launch-brain.sh`).
+
 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index f309960..fda0c3e 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -411,6 +411,41 @@ or

 On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.

+## Headless External Brain Turns (Manual Mode CLI Path)
+
+When `.opencode/cognitive-mode.json` is `manual` and Hands invokes an external Brain CLI non-interactively (instead of web-chat copy-paste), follow this contract strictly:
+
+1. **Mode Boundary:** Manual mode forbids MCP `brain_turn`. Automatic mode keeps its existing MCP `brain_turn` workflow unchanged. Never create or call a second MCP brain bridge.
+2. **Command Shape and Session Lifecycle (`agy`):** Always invoke `command agy` directly with explicit `--agent cognitive-brain` so the Hands `agy()` shell wrapper never injects `--agent cognitive-executor`:
+   - **New session (omit `--conversation`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     Capture the conversation UUID returned in the `stream-json` output and record it for follow-up turns on the same task.
+   - **Resume session (pass `--conversation=`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --conversation="$CONVERSATION_ID" \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     If resume fails because the conversation ID is invalid or expired, retry at most once as a fresh session (omitting `--conversation`) and log the reset explicitly.
+3. **NDJSON Stdin Framing (128 KB `argv` Limit):** Always send the prompt over `stdin` as one programmatically serialized NDJSON line — never as a positional CLI argument — because Linux enforces a 128 KB `argv` limit:
+   ```bash
+   PAYLOAD_JSON="$(printf '%s' "$PROMPT_TEXT" | python3 -c 'import json, sys; print(json.dumps({"event": "user", "message": {"content": sys.stdin.read()}}))')"
+   ```
+4. **Brain Viewer `render_output` Requirement:** Every substantive headless Brain turn (plans, blueprints, reviews, QA verdicts, structured analyses) MUST instruct the Brain to render its response to the live Brain Viewer (`127.0.0.1:8110`) via `brain-viewer` `render_output` (`title`, `source="agy-brain"`, `project` set to the active viewer project with one retry omitting `project` if rejected, `final=true`). Keep terminal output to a brief 2–3 line confirmation, printing the full response to terminal only if `render_output` errors or the viewer is unreachable. Use plain Markdown headings, numbered steps, and tables instead of Mermaid diagrams because `viewer.js` renders Mermaid blocks as escaped source.
+5. **Scoped `agy` MCP Permission Exception (No Global Settings Edit):** Headless `agy` auto-denies MCP tool calls (including `render_output`) unless `--dangerously-skip-permissions` is present or a settings allow rule exists. Never edit global `settings.json`. Because `docs/antigravity.md` confirms headless `agy` init still declares built-in tools even when the agent sets `tools` to an empty list, `--dangerously-skip-permissions` is allowed ONLY on this Hands-launched headless `command agy --agent cognitive-brain --input-format stream-json --output-format stream-json --disable-slash-commands` path, paired with explicit prompt-level viewer-only guardrails (zero repository edits, zero shell commands, `brain-viewer` tools only).
+6. **Strict Launcher Non-Leakage:** Never attach `--dangerously-skip-permissions` or any broad auto-approve flag to interactive `agy-brain` in `scripts/shell-aliases.sh` or to `grok-brain`, `oc-brain`, `gemini-brain`, or `claude-brain` (including `settings.brain.json` and `launch-brain.sh`).
+
 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index f608746..c00e98c 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -450,6 +450,41 @@ or

 On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.

+## Headless External Brain Turns (Manual Mode CLI Path)
+
+When `.opencode/cognitive-mode.json` is `manual` and Hands invokes an external Brain CLI non-interactively (instead of web-chat copy-paste), follow this contract strictly:
+
+1. **Mode Boundary:** Manual mode forbids MCP `brain_turn`. Automatic mode keeps its existing MCP `brain_turn` workflow unchanged. Never create or call a second MCP brain bridge.
+2. **Command Shape and Session Lifecycle (`agy`):** Always invoke `command agy` directly with explicit `--agent cognitive-brain` so the Hands `agy()` shell wrapper never injects `--agent cognitive-executor`:
+   - **New session (omit `--conversation`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     Capture the conversation UUID returned in the `stream-json` output and record it for follow-up turns on the same task.
+   - **Resume session (pass `--conversation=`):**
+     ```bash
+     printf '%s\n' "$PAYLOAD_JSON" | command agy \
+       --agent cognitive-brain \
+       --conversation="$CONVERSATION_ID" \
+       --input-format stream-json \
+       --output-format stream-json \
+       --disable-slash-commands \
+       --dangerously-skip-permissions
+     ```
+     If resume fails because the conversation ID is invalid or expired, retry at most once as a fresh session (omitting `--conversation`) and log the reset explicitly.
+3. **NDJSON Stdin Framing (128 KB `argv` Limit):** Always send the prompt over `stdin` as one programmatically serialized NDJSON line — never as a positional CLI argument — because Linux enforces a 128 KB `argv` limit:
+   ```bash
+   PAYLOAD_JSON="$(printf '%s' "$PROMPT_TEXT" | python3 -c 'import json, sys; print(json.dumps({"event": "user", "message": {"content": sys.stdin.read()}}))')"
+   ```
+4. **Brain Viewer `render_output` Requirement:** Every substantive headless Brain turn (plans, blueprints, reviews, QA verdicts, structured analyses) MUST instruct the Brain to render its response to the live Brain Viewer (`127.0.0.1:8110`) via `brain-viewer` `render_output` (`title`, `source="agy-brain"`, `project` set to the active viewer project with one retry omitting `project` if rejected, `final=true`). Keep terminal output to a brief 2–3 line confirmation, printing the full response to terminal only if `render_output` errors or the viewer is unreachable. Use plain Markdown headings, numbered steps, and tables instead of Mermaid diagrams because `viewer.js` renders Mermaid blocks as escaped source.
+5. **Scoped `agy` MCP Permission Exception (No Global Settings Edit):** Headless `agy` auto-denies MCP tool calls (including `render_output`) unless `--dangerously-skip-permissions` is present or a settings allow rule exists. Never edit global `settings.json`. Because `docs/antigravity.md` confirms headless `agy` init still declares built-in tools even when the agent sets `tools` to an empty list, `--dangerously-skip-permissions` is allowed ONLY on this Hands-launched headless `command agy --agent cognitive-brain --input-format stream-json --output-format stream-json --disable-slash-commands` path, paired with explicit prompt-level viewer-only guardrails (zero repository edits, zero shell commands, `brain-viewer` tools only).
+6. **Strict Launcher Non-Leakage:** Never attach `--dangerously-skip-permissions` or any broad auto-approve flag to interactive `agy-brain` in `scripts/shell-aliases.sh` or to `grok-brain`, `oc-brain`, `gemini-brain`, or `claude-brain` (including `settings.brain.json` and `launch-brain.sh`).
+
 ## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 2069506..e8f7003 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: scripts

+## [2026-12-16] ADR-012: Headless agy permission flag stays out of the brain launchers
+
+- **Context:** Headless `agy` auto-denies MCP, so a non-interactive Brain turn that must call `render_output` needs `--dangerously-skip-permissions`. Putting that flag inside `agy-brain()` would attach it to every interactive prompt-only session.
+- **Decision:** Leave `agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, and `claude-brain` free of auto-approve flags. The exception is only the Hands `command agy --agent cognitive-brain` stream-json invocation documented in `agents/cognitive-executor.md`.
+- **Consequences:** Interactive brain dry-runs stay free of the flag. A headless turn that forgets the flag cannot render a viewer card.
+- **Rollback:** Remove the executor section. The launcher functions do not need a revert.
+
 ## [2026-10-24] ADR-002: Prompt split covers `night_mode` and the trailing Markdown section

 - **Context:** `system-prompt.md` is a generated artifact, but `split_system_prompt.py` still knew 20 top-level tags. The prompt had since gained `<night_mode>` (tag 23) and a plain-Markdown language-policy section after the last tag, so rebuilding from fragments dropped both: the round-trip test in `tests/test_mcp_servers.py` failed with `<night_mode>` missing from the assembled output. Rebuilding also renumbered every fragment, renaming ~20 tracked files for no content change.
diff --git a/scripts/README.md b/scripts/README.md
index dc19845..3fbbab2 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -8,7 +8,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada

 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the prompt-only `cognitive-brain` profiles from `system-prompt.manual.md` plus the `<brain_viewer_output_contract>` and the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain-viewer.md` and `settings.brain.json`, Claude `launch-brain.sh`). `system-prompt.manual.md` itself stays untouched.
-- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the prompt-only Brain agent with no auto-approve flags.
+- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the prompt-only Brain agent with no auto-approve flags. The headless `command agy --agent cognitive-brain` permission exception lives in `agents/cognitive-executor.md` and is not added to these functions.
 - `web-shell.sh` — Localhost-only web shell: `ttyd` (basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, cached `ttyd -I` index injecting the OSC 52 bridge and the mobile layer) serving one shared tmux session (`WEB_SHELL_SESSION`, `WEB_SHELL_PORT`); `--tmux-attach` child wires `allow-passthrough`/`set-clipboard` before attach. See `docs/web-shell.md`.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); embedded into the served page, never committed as minified HTML.
 - `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
diff --git a/tests/test_brain_harness_agents.py b/tests/test_brain_harness_agents.py
index efa30fe..dedbd2e 100644
--- a/tests/test_brain_harness_agents.py
+++ b/tests/test_brain_harness_agents.py
@@ -268,3 +268,155 @@ def test_brain_launchers_dry_run_no_auto_approve_flags():
     for line in lines:
         for flag in forbidden:
             assert flag not in line, f"auto-approve flag leaked: {line}"
+
+
+def _executor_copies() -> list[Path]:
+    """Return the source executor and every generated Hands copy."""
+    copies = [ROOT / "agents" / "cognitive-executor.md"]
+    copies.extend(sorted((ROOT / "harnesses").glob("*/agents/cognitive-executor.md")))
+    copies.extend(
+        sorted((ROOT / "harnesses").glob("*/skills/cognitive-executor/SKILL.md"))
+    )
+    return copies
+
+
+def test_headless_external_brain_turn_contract_is_in_executor_and_harnesses():
+    """The headless manual-mode brain turn is documented once and copied everywhere.
+
+    Manual mode stays on the external CLI. Automatic mode keeps the existing
+    bridge. The agy permission exception stays on the headless command only.
+    """
+    required = (
+        "Headless External Brain Turns (Manual Mode CLI Path)",
+        "command agy",
+        "--agent cognitive-brain",
+        "--input-format stream-json",
+        "--output-format stream-json",
+        "--disable-slash-commands",
+        "--conversation",
+        '--conversation="$CONVERSATION_ID"',
+        '{"event": "user", "message": {"content":',
+        "128 KB",
+        "render_output",
+        'source="agy-brain"',
+        "final=true",
+        "--dangerously-skip-permissions",
+        "Never edit global `settings.json`",
+        "agy-brain",
+        "grok-brain",
+        "oc-brain",
+        "gemini-brain",
+        "claude-brain",
+        "escaped source",
+    )
+    copies = _executor_copies()
+    # Source executor + 5 harness agents + 3 harness executor skills = 9 copies.
+    expected_rel = [
+        "agents/cognitive-executor.md",
+        "harnesses/cognitive-lead-agy/agents/cognitive-executor.md",
+        "harnesses/cognitive-lead-cursor/agents/cognitive-executor.md",
+        "harnesses/cognitive-lead-gemini/agents/cognitive-executor.md",
+        "harnesses/cognitive-lead-grok/agents/cognitive-executor.md",
+        "harnesses/cognitive-lead-opencode/agents/cognitive-executor.md",
+        "harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md",
+        "harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md",
+        "harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md",
+    ]
+    assert [str(path.relative_to(ROOT)) for path in copies] == expected_rel
+    for path in copies:
+        text = path.read_text(encoding="utf-8")
+        # The contract phrases must survive frontmatter and tool-mapping banners.
+        for phrase in required:
+            assert phrase in text, f"{path.relative_to(ROOT)} missing {phrase!r}"
+
+
+def test_prompt_only_brain_launchers_do_not_carry_the_headless_permission_flag():
+    """Interactive brain launchers and configs stay free of auto-approve flags.
+
+    The Hands agy() wrapper adds --dangerously-skip-permissions unconditionally
+    on non-subcommands and injects --agent cognitive-executor only when --agent
+    is absent, which is why headless Brain turns invoke `command agy` directly.
+    """
+    text = ALIASES.read_text(encoding="utf-8")
+    # Isolate each prompt-only function from the Hands wrappers above it.
+    start = text.index("agy-brain()")
+    brain_block = text[start:]
+    for name in ("agy-brain", "grok-brain", "gemini-brain", "oc-brain", "claude-brain"):
+        assert f"{name}()" in brain_block
+    forbidden_flags = (
+        "--dangerously-skip-permissions",
+        "--always-approve",
+        "--yolo",
+        "--approval-mode=yolo",
+        "--force",
+        "--approve-mcps",
+        "--permission-mode",
+    )
+    for flag in forbidden_flags:
+        assert flag not in brain_block, f"flag leaked into brain launchers: {flag}"
+
+    # Underlying harness brain scripts and configs must also stay free of auto-approve flags.
+    claude_launch = (builder.CLAUDE_PLUGIN / "scripts" / "launch-brain.sh").read_text(
+        encoding="utf-8"
+    )
+    for flag in forbidden_flags:
+        assert flag not in claude_launch, f"flag leaked into launch-brain.sh: {flag}"
+
+    gemini_settings_text = (builder.GEMINI_PLUGIN / "settings.brain.json").read_text(
+        encoding="utf-8"
+    )
+    for token in (
+        "--dangerously-skip-permissions",
+        "yolo",
+        "auto_edit",
+        "always-proceed",
+        "defaultApprovalMode",
+    ):
+        assert token not in gemini_settings_text, (
+            f"auto-approve token leaked into settings.brain.json: {token}"
+        )
+
+    opencode_brain_cfg = (
+        builder.OPENCODE_PLUGIN / "brain-profile" / "opencode.json"
+    ).read_text(encoding="utf-8")
+    for token in ("dangerously-skip-permissions", "always-proceed"):
+        assert token not in opencode_brain_cfg
+
+    for brain_agent in (
+        builder.PLUGIN / "agents" / "cognitive-brain.md",
+        builder.GROK_PLUGIN / "agents" / "cognitive-brain.md",
+    ):
+        frontmatter = brain_agent.read_text(encoding="utf-8").split("---\n")[1]
+        for token in ("dangerously-skip-permissions", "always-proceed"):
+            assert token not in frontmatter
+
+    # Hands agy() injects --dangerously-skip-permissions on non-subcommands and
+    # gates only --agent cognitive-executor on _cl_has_flag "--agent".
+    agy_fn = text.split("agy()", 1)[1].split("\nagent()", 1)[0]
+    assert '_cl_has_flag "--agent"' in agy_fn
+    assert "--agent cognitive-executor" in agy_fn
+    assert "--dangerously-skip-permissions" in agy_fn
+
+    # Dry-run proves why headless turns use `command agy` instead of the agy() wrapper.
+    probe = subprocess.run(
+        [
+            "bash",
+            "-c",
+            (
+                f"source {ALIASES}; "
+                "CL_DRY_RUN=1 agy --agent cognitive-brain --input-format stream-json; "
+                "CL_DRY_RUN=1 agy-brain --input-format stream-json"
+            ),
+        ],
+        check=False,
+        capture_output=True,
+        text=True,
+    )
+    assert probe.returncode == 0, probe.stderr
+    wrapper_line, brain_line = [
+        line for line in probe.stdout.splitlines() if line.strip()
+    ]
+    assert "--dangerously-skip-permissions" in wrapper_line
+    assert "--agent cognitive-executor" not in wrapper_line
+    assert "--dangerously-skip-permissions" not in brain_line
+    assert "agy --agent cognitive-brain --input-format stream-json" == brain_line
```
<!-- END_GIT_DIFF -->
