# Task 450: Dual-Mode Code Switch — Hands and MCP Fixes

**File:** `tasks/completed/450-dual-mode-code-switch-hands-and-mcp-fixes.md`
**Source:** orchestrator
**Type:** feature
**Status:** closed
**Finished:** 2026-12-07T08:59:33Z
**Submitted:** 2026-12-07T08:22:29Z
**Started:** 2026-12-07T08:06:36Z

## Source Context

### Variant A: Orchestrator (`**Source:** orchestrator`)

## Goal

Implement the code-backed `.opencode/cognitive-mode.json` switch (`manual` default), the `mcp-brain-bridge` manual-mode lock guard, a mechanical manual workflow in `agents/cognitive-executor.md`, a simplified fast-path `agents/cognitive-discovery.md`, dual-mode skill updates (`code-search`, `kanban-lifecycle`, `governance/audit.md`, `prompt-refactor`), and `mcp-context-server` line-range slicing plus the false-skip bug fix.

## Blueprint Reference

Task 2 of the approved Option O1 blueprint. The preceding task completed the dual-mode prompt assembly with `system-prompt.manual.md` and `--mode manual|automatic`. A later task handles `tools/prompt-composer` and root documentation sync. Execution is in Manual AI Studio Relay Mode: no `brain_turn` calls.

## Manager's Notes

- Manual AI Studio Relay Mode is active by default. Do NOT call `brain_turn`.
- Native `edit`/`write` only; no python/sed/heredoc file writes.
- Keep `.opencode/STOP_GOAL` intact.
- Keep all tested invariants in `agents/cognitive-executor.md` intact: `### Review-approval relay (manual mode)`, `### Autopilot mode`, `Omitted-Output Recovery Gate`, `No-Manual-DTO Mandate`, `Manager-Facing Concision Contract` single exact copy in both agents, `prose-only [fed-context] is a protocol violation`, `do NOT emit copy-paste task ferrying instructions`, and ZAC shell denies.
- Keep `tests/test_agent_facing_tool_outputs.py` green: MCP server Python files must never contain `"Manager: You can now open"` or `"copy/paste it directly for the AI"`.
- Zero banned reasoning-extraction trigger phrases in `prompts/fragments/`, `agents/`, `system-prompt.md`, `system-prompt.manual.md`, or `skill-templates/prompt-refactor/SKILL.md`.
- Write full docstrings and inline comments on all new or updated Python helpers.
- Keep the `code-search` skill's two copies in sync: `skill-templates/code-search/SKILL.md` and the global skill copy.
- Claim via `claim_next` first; only on a quota refusal use the Manager's explicit daily-quota override via `git mv` + `sync_task_times`.

## Local TODOs

- [x] Create and claim the Kanban file
- [x] Write RED tests first across preflight, bridge, context server, and prompt/skill sync
- [x] Create `.opencode/cognitive-mode.json` and implement the mode lock in `mcp-brain-bridge`
- [x] Fix `mcp-context-server` line-range slicing and false-skip count
- [x] Update `agents/cognitive-executor.md` and simplify `agents/cognitive-discovery.md`
- [x] Update the four `skill-templates/` contracts
- [x] Update living folder docs, `CHANGELOG.md`, and run full verification

## Acceptance Criteria

- [x] (1) `.opencode/cognitive-mode.json` contains `{"mode": "manual"}` and `resolve_cognitive_mode` in `mcp-brain-bridge/preflight.py` enforces env > config > safe-manual precedence, including invalid-env and malformed-config fail-safe plus the distinct `(None, "unset")` state.
- [x] (2) `mcp-brain-bridge/server.py` blocks `brain_turn` with a `MODE_LOCKED_MANUAL` `REPORT` (zero provider calls) when manual mode is locked or the config is malformed, while unset-config legacy behavior is preserved and `COGNITIVE_MODE=automatic` overrides manual config.
- [x] (3) `agents/cognitive-executor.md` and `agents/cognitive-discovery.md` support fast mechanical Manual Mode execution and fenced QA/review handoffs while preserving all automatic-mode contracts and tested verbatim invariants.
- [x] (4) `code-search`, `kanban-lifecycle/templates/01-generate.md`, `governance/templates/audit.md`, and `prompt-refactor/SKILL.md` document dual-mode awareness cleanly, and banned `<reasoning_log>` is removed from `prompt-refactor`.
- [x] (5) `mcp-context-server` `read_source_files` supports `#Lstart-end`, `#Lstart-`, and `#Lline` ranges, rejects malformed `#Lbad` without a blanket `"No files found"`, and fixes the `#L805` false-skip count.
- [x] (6) All new RED-then-GREEN unit tests, `test_prompt_sync.py`, `test_brain_preflight.py`, `test_brain_bridge.py`, `test_agent_facing_tool_outputs.py`, `test_tool_catalog_truth.py`, `test_agent_tool_gate.py`, and `lint_task_file` pass.

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec python -m pytest tests/test_brain_preflight.py tests/test_brain_bridge.py tests/test_mcp_servers.py tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_agent_facing_tool_outputs.py tests/test_agent_tool_gate.py tests/test_tool_catalog_truth.py tests/test_executor_recovery_gate.py tests/test_input_validation_pipeline.py tests/test_raw_output_recovery.py -q
- **Expected result:** All targeted suites pass; exit code 0
- **Actual result:** `623 passed, 22 warnings in 29.87s`
- **Exit code:** `0`
- **RED run (Step 2, before production edits):** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec python -m pytest tests/test_brain_preflight.py tests/test_brain_bridge.py tests/test_mcp_servers.py tests/test_prompt_sync.py -q` → `17 failed, 542 passed, 22 warnings in 12.16s`, exit `1`. Failures were exactly the new mode-resolution, mode-lock, `#L` slicing, false-skip, and dual-mode documentation tests. A prelude `grep -rn "reasoning_log" tests/` found only conversation-level uses in `tests/test_brain_bridge.py` (lines 149, 1950, 2295, 2506–2514), with no assertion pinning the tag on `prompt-refactor`.
- **GREEN — full targeted suite:** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec python -m pytest tests/test_brain_preflight.py tests/test_brain_bridge.py tests/test_mcp_servers.py tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_agent_facing_tool_outputs.py tests/test_agent_tool_gate.py tests/test_tool_catalog_truth.py tests/test_executor_recovery_gate.py tests/test_input_validation_pipeline.py tests/test_raw_output_recovery.py -q` → `623 passed, 22 warnings in 29.87s`, exit `0`.
- **Banned-phrase gate:** `grep -rnE 'reasoning_log|write down your analysis|step-by-step|chain-of-thought|show your work|explain your reasoning|reveal your reasoning|walk me through your thinking|reproduce your internal reasoning' prompts/fragments agents system-prompt.md system-prompt.manual.md skill-templates/prompt-refactor` → exit `1` (0 matches).
- **Format gate:** `uvx ruff format --check mcp-brain-bridge/preflight.py mcp-brain-bridge/server.py mcp-context-server/fsutil.py mcp-context-server/server.py tests/test_brain_preflight.py tests/test_brain_bridge.py tests/test_mcp_servers.py tests/test_prompt_sync.py` → `8 files already formatted`, exit `0`.
- **Prompt freshness:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` → `check: full prompt, manual prompt and 8 stage artifacts are current`, exit `0`.
- **Skip record (python-fastapi gate):** repo root `/home/mohammad/cognitive-lead-hq`; marker scan `mcp-brain-bridge/pyproject.toml` + `mcp-context-server/pyproject.toml`; matched skills list empty (no FastAPI app in scope); reason phrase: python-fastapi loaded for tooling-gate discipline only, pytest + ruff gate applies.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A mode guard that fires in automatic mode would disable the only automation path; a false-skip or range-parsing regression would break context gathering; edits to tested agent invariants would fail the prompt-sync suite.
- **Rollback plan:** Revert the affected files to their prior state, restore `.opencode/cognitive-mode.json` to `automatic`, regenerate prompt artifacts with the assembler, and re-run the full verification suite.

---

## Execution Log & Reasoning

Execution in Manual AI Studio Relay Mode; no `brain_turn` was called and `.opencode/STOP_GOAL` stayed intact. Four parallel discovery agents mapped the bridge, context server, agents, and skill templates before any edit. All source edits used native `edit`/`write` only.

**Step 1 — Task file.** Discovered `NEXT_ID=450` with the canonical basename command, confirmed zero backlog collision and zero duplicate active IDs, wrote the canonical orchestrator template, passed `lint_task_file`, and claimed via `tools.planner.claim_next`. Synced the `**File:**` header to `tasks/in-progress/` after the claim. No quota override was needed.

**Step 2 — RED first.** Added six mode-precedence tests, four bridge-lock/zero-transport tests, three context-server range/false-skip tests, and five prompt/skill-sync tests before touching production code. Full RED command failed 17 for exactly the new behaviors. `grep -rn "reasoning_log" tests/` found only conversation-level bridge tests, so no stale prompt-refactor assertion needed updating.

**Step 3 — Mode switch.** Created `.opencode/cognitive-mode.json` defaulting to `manual`. Added `COGNITIVE_MODES` and `resolve_cognitive_mode` to `mcp-brain-bridge/preflight.py`: env wins, then config, then `(None, "unset")`, with fail-closed manual on invalid env or malformed JSON. Added a guard in `brain_turn` immediately after request preflight that returns a standard REPORT with `diagnostics.code = MODE_LOCKED_MANUAL` and zero history/transport work. Scoped config lookup to an explicitly supplied `project_root` after observing that ambient root resolution made 40 legacy tests lock; unbound turns and unconfigured projects keep the automatic path, and the env override still applies to every turn.

**Step 4 — Context server.** Added `_split_source_line_range` and `process_source_file_with_status` to `fsutil.py`; the latter returns an explicit skip flag and slices inclusive 1-based ranges with original line numbers, keeping `process_source_file` as a compatibility delegate. `read_source_files` now parses suffixes, keys entries by `(resolved_path, line_range)` so two ranges of one file coexist, turns malformed suffixes into explicit skipped blocks, and counts skips from the renderer flag instead of a body substring.

**Step 5 — Agents.** Added `## Manual Mode Protocol` to the executor with mechanical XML execution, fenced QA/review handoffs, batched fast-path discovery, ad-hoc input handling, and plugin behavior. Labeled the Planning Gate, Brain Bridge, and Context Map sections as automatic-mode only, and rewrote the mode section to explain the code-backed switch. Simplified discovery to a one-or-two-call batched `custom_context` default while preserving frontmatter denies, the Context Manifest block, and the full concision paragraph. All tested verbatim invariants stayed intact.

**Step 6 — Skills.** Both `code-search` copies now branch on the mode, use the `#L` fast path by default, and avoid four-subagent edit-merging for small scans. Task generation and governance audit branch on the same config; the cognitive-mode config joins the audit ignore list. `prompt-refactor` replaced the banned reasoning-extraction tag with the four-field `<justification>` contract in both copies.

**Step 7 — Docs and verification.** Synced README and DECISIONS in all four slices with dated ADRs, appended a Parse-Then-Append CHANGELOG entry under `[Unreleased]`, and ran the full gate. The banned-phrase grep, format check, assembler freshness check, and full targeted suite all pass. Known environment noise: 22 pytest warnings; no failures.

PO closure approval (verbatim): "Approved for closure". QA_PASSED and Code Review APPROVED / PO_REVIEW_PENDING recorded; moving to tasks/completed/ and committing via custom_context_commit_and_clean_task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `60d8664a929d2e3a4dfe648ea64ca31b06bb7ffb`
<!-- END_GIT_DIFF -->
