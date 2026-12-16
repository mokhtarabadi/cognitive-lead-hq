# Task 482: Headless brain turns in the executor and harnesses

**File:** `tasks/completed/482-headless-brain-turns-in-executor-and-harnesses.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-16T14:11:04Z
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
**Factual Git Diff:** Stored in Commit Hash: `9f6ed1d432a44b9a8912e6294631641e2d8c7e37`
<!-- END_GIT_DIFF -->
