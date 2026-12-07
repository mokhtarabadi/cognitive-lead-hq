# Task 450: Dual-Mode Code Switch — Hands and MCP Fixes

**File:** `tasks/qa/450-dual-mode-code-switch-hands-and-mcp-fixes.md`
**Source:** orchestrator
**Type:** feature
**Status:** in-progress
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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/cognitive-mode.json b/.opencode/cognitive-mode.json
new file mode 100644
index 0000000..eebda94
--- /dev/null
+++ b/.opencode/cognitive-mode.json
@@ -0,0 +1,4 @@
+{
+  "mode": "manual",
+  "reason": "Manual AI Studio Courier Mode is active by default; set mode to automatic or COGNITIVE_MODE=automatic to re-enable brain_turn."
+}
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 6531fd5..d24984f 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Code-backed manual-mode switch and MCP fixes:** `.opencode/cognitive-mode.json` now defaults to `manual` with `COGNITIVE_MODE` as an env override. `mcp-brain-bridge/preflight.py` adds `resolve_cognitive_mode` with env > config > unset precedence and fail-closed manual on invalid input; `brain_turn` returns a `MODE_LOCKED_MANUAL` REPORT with zero provider calls when locked, while unconfigured legacy callers keep the automatic path and `COGNITIVE_MODE=automatic` re-enables the bridge. `agents/cognitive-executor.md` gains a Mechanical Manual Mode Protocol with a batched `custom_context` fast path and fenced QA/review handoffs; `agents/cognitive-discovery.md` uses one or two batched calls by default. `code-search`, task generation, governance audit, and `prompt-refactor` templates document dual-mode behavior, and the banned reasoning-extraction tag is replaced by `<justification>`. `mcp-context-server` adds `#Lstart-end` / `#Lstart-` / `#Lline` source slicing and replaces the substring-based skip count with an explicit renderer flag, fixing the false-skip on bodies containing `> Skipped:`. Living-folder README/DECISIONS in all four slices are synced. Verified RED 17 failed / GREEN targeted suites green and prompt-sync 84 passed.
+
 - **Dual-mode prompt assembly (`--mode manual|automatic`):** `scripts/prompt-build/assemble_system_prompt.py` now takes `--mode manual|automatic` (default automatic) and `--manual-output` (default `system-prompt.manual.md`). A `_filter_mode_blocks` step keeps only the matching balanced `<!--MODE:...-->` block per fragment and persona slice, and `_assert_resolved` rejects any surviving mode tag. `automatic` regenerates `system-prompt.md` + all eight stage artifacts (bare XML, `brain_turn`); `manual` generates `system-prompt.manual.md` (fenced XML, human courier, Executive Technical Output Contract in `13-constraints.md`). `--check` byte-gates both prompts and every stage artifact. Version bumped 9.98.0 → 9.99.0. Fragments/personas updated with balanced MODE blocks; ADR-004 in `prompts/DECISIONS.md`, ADR-018 in `prompts/fragments/DECISIONS.md`, ADR-005 in `scripts/DECISIONS.md`. Verified full assemble, `--stages`, `--mode manual`, `--check` (exit 0), split round-trip (exit 0), zero MODE-tag leaks, and zero banned reasoning-extraction phrases.

 - **Task 448 — live JEV routing wired opt-in:** added `mcp-brain-bridge/jev_live.py`, a pure transport-injected adapter that turns a JEV `Choice` decision into a model name, plus `_jev_transport` and `_apply_live_jev_routing` in `mcp-brain-bridge/server.py`, which own the only network call (stdlib `urllib` against the OpenRouter Decisions API) and the only credential read (`OPENROUTER_API_KEY`, never logged). Gated by `BRAIN_JEV_LIVE_ENABLED`, default off, so wire bytes are unchanged; every failure path (flag off, no credential, provider error, timeout, low confidence, unknown choice) returns the deterministic `resolve_routed_model` result. Payload carries only stage, risk tier, and candidate model names. Added `tests/test_jev_live.py` (12 tests) with a fake transport. Slice `README`/`DECISIONS` (ADR-017) and `docs/brain-bridge.md` record the contract and rollback. Verified `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_jev_live.py tests/test_jev_adapter.py tests/test_brain_bridge.py -q` → 365 passed, exit 0. Live probe against `POST https://openrouter.ai/api/alpha/decisions` returned HTTP 200 with `typesafe/jev-1.14-20261014`, choice `muse-spark-1.3-contributor` at confidence `0.52` (probabilities `0.76` / `0.24`), cost about `0.0000163` USD; identical criteria text produced confidence `0`, so per-candidate descriptions are now sent and pinned by a test.
diff --git a/agents/DECISIONS.md b/agents/DECISIONS.md
index cd0234d..c69474f 100644
--- a/agents/DECISIONS.md
+++ b/agents/DECISIONS.md
@@ -262,3 +262,14 @@ Context: Strict XML rejection previously replaced the provider answer with a com
 Decision: The executor now reads artifact `full_output` for reject-shaped reports and runs one deterministic parse helper before deciding whether complete XML is executable or a re-emission is required.
 Consequences: Hands can inspect the entire Brain answer without allowing malformed XML to execute; marker prefixes and bounded recovery remain unchanged.
 Rollback: Remove the reject-to-raw route and helper command from the recovery gate and Brain result section, then regenerate the prompt and re-run the suite.
+
+<!-- provenance: tasks/in-progress/450-dual-mode-code-switch-hands-and-mcp-fixes.md -->
+
+## Manual Mode Protocol
+
+Date: 2026-12-07
+Status: accepted
+Context: Manual courier execution was words-only in the agent files while the prompt layer already shipped a manual artifact. Without a code-backed switch the Hands could still call `brain_turn` in a manual session, and discovery defaulted to a heavy multi-subagent scan for small questions.
+Decision: The executor checks `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override, fails safe to manual, and gains a mechanical XML section with a batched `custom_context` fast path and fenced QA/review handoffs. The discovery agent uses one or two batched calls by default. Automatic-mode sections stay intact and are labeled as such; all tested invariants are preserved.
+Consequences: Manual sessions run without bridge transport and produce a saved report path plus Context Manifest. Automatic sessions keep the Brain bridge and Context-Map contract. Marking the automatic headings does not change their tested literals.
+Rollback: Remove the Manual Mode Protocol section, restore the original mode wording, and re-run the executor and prompt-sync suites.
diff --git a/agents/README.md b/agents/README.md
index f0d2e70..d0217f5 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -31,3 +31,7 @@ Custom agents must keep bash in the tool allowlist when the agent is expected to
 Review checklist addition:

 - Free-tier smoke test before release: run the agent under review with opencode run using the --agent flag on a free-tier model and confirm a normal reply with no 403. Example with a known agent: opencode run --agent cognitive-executor --prompt smoke test reply OK. Repeat for each agent file found in opencode.json.
+
+## Manual Mode Protocol
+
+The executor reads `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` env override. Manual mode is the default: the Hands executes Brain-issued XML mechanically, uses a batched `custom_context` fast path for discovery, and hands fenced QA/review prompts to the Manager. No `brain_turn`, Seat Check, or Brain Context-Map applies while the mode is locked. Automatic sections remain intact and labeled for `COGNITIVE_MODE=automatic`. The discovery agent follows the same fast path and still returns the `### Context Manifest` with concrete `#Lstart-end` paths.
diff --git a/agents/cognitive-discovery.md b/agents/cognitive-discovery.md
index 2b885e3..41281b8 100644
--- a/agents/cognitive-discovery.md
+++ b/agents/cognitive-discovery.md
@@ -61,16 +61,19 @@ You have no file writer and no shell. Do not try to acquire one, and do not ask

 ## How to Work

-1. Run `build_graph` once per scope, then reuse it: `query_graph`, `explain_node`, and `god_nodes` answer cross-file questions far cheaper than reading files.
-2. Map structure with `get_directory_tree`; persist a tree report with `create_tree_report` at depth 3 or deeper, capped at 400 entries, and state the cap when it truncates. The tree report path is the first line of the Context Manifest below.
-3. Pull `extract_signatures` before bodies, and batch `read_source_files` for the few files that matter.
-4. Batch independent calls inside one `execute` script instead of one round trip each.
+Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` environment override; a missing or malformed config fails safe to `manual`.
+
+1. Default to the fast path: one or two batched `custom_context` calls inside a single `execute` script — `read_source_files` with `#Lstart-end` slices, `create_tree_report`, and `build_graph`/`query_graph` — then return the saved `context-reports/*.md` path plus the Context Manifest below. Do not spawn subagents or merge edits by default; use parallel subagents only when the Manager explicitly asks for a wide parallel map.
+2. Run `build_graph` once per scope when a graph is needed, then reuse it: `query_graph`, `explain_node`, and `god_nodes` answer cross-file questions far cheaper than reading files.
+3. Map structure with `get_directory_tree`; persist a tree report with `create_tree_report` at depth 3 or deeper, capped at 400 entries, and state the cap when it truncates. The tree report path is the first line of the Context Manifest below.
+4. Pull `extract_signatures` before bodies, and batch `read_source_files` for the few files that matter.
 5. Stop when the question is answered. Do not explore past the scope you were given.

 ## What You Return

 - Every claim names a path, and a line range when it matters.
 - Missing files, empty directories, and broken references are stated plainly, never filled in.
+- In `manual` mode the manifest is the deliverable the Manager pastes into the external Brain; in `automatic` mode it feeds `brain_turn(context_paths=[...])`. Call no Brain turn from this agent in either mode.
 - End with the manifest the executor feeds to the Brain. The tree report path goes first, then the file paths:

   ```markdown
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index 3d29b8a..483019d 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -440,7 +440,33 @@ When a diff introduces a new DTO/interface/model declaration into a consumer pat
 - For completed work, concisely restate it but do not overload with response detail.
 - Do not silently alter slice architecture or domain invariants without updating the sibling `README.md` and appending a dated ADR to `DECISIONS.md`.

-## Planning Gate (no implementation without a Brain plan)
+## Manual Mode Protocol (External Brain Courier — Default)
+
+The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as an environment override. Read the config before any other mode decision, apply the env override, and fail safe to `manual` on a missing or malformed file. When the mode is `manual`, the bridge rejects any `brain_turn` with a `MODE_LOCKED_MANUAL` REPORT. Never call `brain_turn` while this lock is active.
+
+**Mechanical XML execution.** Execute Brain-issued `<hands_implementation_task>`, `<hands_discovery_task>`, and `<hands_combined_task>` blocks strictly in checklist order. Accept fenced ```xml and ````xml blocks as equivalent to bare XML. Never call `brain_turn`, never invoke a Seat Check, never emit a `Context-Map:` line for a Brain turn, and never re-plan an approved blueprint.
+
+**Fast-path discovery.** Run one or two batched `custom_context` calls inside `execute` — `read_source_files` with `#Lstart-end` slices, `create_tree_report`, and `build_graph`/`query_graph` — then return the saved `context-reports/*.md` path plus a `### Context Manifest` to the Manager. Do not spawn multi-subagent `edit`-stitching loops for small or medium scans; reserve parallel subagents for wide maps the Manager explicitly requests.
+
+**Direct ad-hoc input.** Run Step 0 intent validation, ask whether to track the work in `tasks/backlog/`, then gather fast discovery context or present a three-step draft for approval. Never call `brain_turn` for planning or verdicts in this mode.
+
+**Plugins in manual mode.** Track XML steps in `todowrite`. Keep `.opencode/STOP_GOAL` intact. When an active goal exists, call `goal_block("Waiting for Manager relay")` before pausing for Manager input. Use `compact_context` cleanly at task boundaries.
+
+**QA transition and handoff.** After verification, check every Acceptance Criteria and Definition of Done box, call `lint_task_file`, then call `custom_context_qa_transition`. Output the moved `tasks/qa/<file>.md` path and the fenced handoff prompt:
+
+```
+[QA Engineer], please perform adversarial testing.
+```
+
+or
+
+```
+[Code Reviewer], please perform the final review.
+```
+
+On "Approved for closure" or "Close task", move the file to `tasks/completed/`, set `**Status:** closed`, and call `custom_context_commit_and_clean_task`.
+
+## Planning Gate (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The full workflow in Steps 1–4 binds the Hands when implementation arrives direct or on autopilot. This gate
 binds the Hands. Before writing implementation code, check one question:
@@ -577,7 +603,7 @@ When discovery finishes, extract the `Context-Paths` manifest from its report an

 All 7 MCP servers run under `codemode: true`: `brain`, `custom_context`, `lint`, `planner`, `project_memory`, `blowsh`, and `telegram`. Every MCP tool call routes through the `execute` runtime as `tools.<server>.<tool>(...)` — `tools.brain.brain_turn`, `tools.custom_context.*`, `tools.lint.*`, `tools.planner.*`, `tools.project_memory.*`, `tools.blowsh.*`, `tools.telegram.*`. Never call a session tool directly; always go through `execute`, resolving the exact path with the global `search` function first and never guessing tool names. Batch multi-tool queries inside a single `execute` call to reduce round-trip latency, awaiting independent calls concurrently. Pass `project_root: process.cwd()` on all MCP calls to prevent working-directory fallback warnings. A `brain_turn` result is returned whole — `return res` verbatim without slicing or field-shaping (see the Code-mode output discipline under State machine below).

-## Brain Bridge
+## Brain Bridge (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The `brain` MCP server (one tool:
 `brain_turn`) is the ONLY automation path. No slash commands, no persona
@@ -684,11 +710,20 @@ Brain emits bare XML and never writes copy-paste relay text.

 ### Modes: manual (default) vs autopilot (locked)

-There is no switch in code — the switch is WORDS, and the lock is public.
-Enforcement is prompt-level only (no code lock; the lock is recorded in
-the task file):
-
-- **Default (brain_turn).** The Hands calls `brain_turn` itself, but questions and approvals come to you. You never ferry XML or task text. The platform operates exclusively via `brain_turn`.
+The cognitive mode is code-backed: `.opencode/cognitive-mode.json` with a
+`COGNITIVE_MODE` environment override selects `manual` (default) or
+`automatic`. In `manual` mode the bridge returns `MODE_LOCKED_MANUAL` and
+no `brain_turn` call is permitted. In `automatic` mode the bridge stays the
+single automation path. Separately, the autopilot lock is a public word
+spoken by the Manager and recorded in the task file.
+
+- **Default (manual mode).** The config selects `manual`; the Hands executes
+  Brain-issued XML mechanically and hands QA/review prompts to the Manager.
+  No `brain_turn`, no Seat Check, no Brain Context-Map.
+- **Automatic (brain_turn).** Set the config `mode` to `automatic` or
+  `COGNITIVE_MODE=automatic`. The Hands calls `brain_turn` itself, but
+  questions and approvals come to you. You never ferry XML or task text.
+  The platform operates exclusively via `brain_turn`.
 - **Autopilot (locked).** The Manager says "on autopilot do X" (or names
   the task plus autopilot). From that word on, the mode is LOCKED:
   announce the lock in one line, follow it to the end, and never ask
@@ -725,7 +760,7 @@ blocker instead of skipping it.
 The Brain has no direct file-system access — it sees only what a `brain_turn` carries. For file inspection, use your own native OpenCode tools (`read`, `grep`, `glob`) to pull the needed code ranges and feed them into the next turn as `[fed-context]`. The five-file context bundle attaches automatically.
 **Mirror of the Discovery-fed grounding rule:** paste the ranges verbatim (capped) and/or pass the same paths via `context_paths` — a prose-only `[fed-context]` is a protocol violation that predicts a second `missing_context`.

-## Context Map Before Brain Calls (mandatory)
+## Context Map Before Brain Calls (mandatory) (Automatic Mode — COGNITIVE_MODE=automatic / mode: "automatic")

 The Brain sees only what a `brain_turn` carries. A call that asks for a plan, an implementation XML, or a verdict without a map of the codebase makes the Brain guess a path, and a guessed path costs a round trip. Produce the map and attach it before every such call.

diff --git a/mcp-brain-bridge/DECISIONS.md b/mcp-brain-bridge/DECISIONS.md
index faedcbd..a59c4ae 100644
--- a/mcp-brain-bridge/DECISIONS.md
+++ b/mcp-brain-bridge/DECISIONS.md
@@ -205,3 +205,12 @@
 - **Decision:** Capture immutable provider text before XML extraction, semantic validation, or hint rewriting, and persist it as `full_output`; this supersedes silent preview persistence. Keep the inline result and replay transcript compact, with the existing reject markers, statuses, and artifact pointer. Persist additive `block_count` (int), `raw_bytes` (int), and `diagnostics` (`code`, `withheld_chars`, `raw_bytes`, `raw_persisted`) fields without changing existing marker or status contracts. Extraction is advisory for recovery, not execution authority: Hands uses one shared deterministic helper, `python3 mcp-brain-bridge/parse_brain_output.py <artifact-path>`, to re-extract and validate the persisted raw text. Malformed, partial, or contract-incomplete XML remains visible but non-executable and is never repaired into an executable block.
 - **Consequences:** Reject previews no longer replace raw evidence, diagnostics expose inline withholding and whether persistence succeeded, and legacy artifacts remain readable because the new keys are additive. Hands no longer improvises XML parsing across turns. The running singleton loads changed bridge behavior only after a Manager-owned restart; Hands does not restart services.
 - **Rollback:** Revert the raw-before-triage capture, additive artifact metadata, and shared-helper wiring to the prior preview-persistence behavior. Keep existing artifacts readable, then have the Manager restart the singleton when the rollback is ready to take effect.
+
+<!-- provenance: tasks/in-progress/450-dual-mode-code-switch-hands-and-mcp-fixes.md -->
+
+## [2026-12-07] ADR-018: Code-backed manual-mode lock on brain_turn
+
+- **Context:** Manual courier sessions were a words-only prompt state. Without an enforceable switch, a Hands agent in a manual session could still call `brain_turn`, and a malformed mode file could silently unlock automation.
+- **Decision:** Add `COGNITIVE_MODES` and `resolve_cognitive_mode(project_root, env)` in `preflight.py` with env > config > `(None, "unset")` precedence and fail-closed manual on invalid inputs. `brain_turn` calls it right after request preflight and returns a standard REPORT with `diagnostics.code = MODE_LOCKED_MANUAL` and zero provider calls when the resolved mode is manual. The config is read only from an explicitly supplied `project_root`; ambient resolution and one-off turns stay on the legacy automatic path.
+- **Consequences:** Manual mode is now enforceable in code, not just in prose. Unconfigured projects and older callers are unaffected; `COGNITIVE_MODE=automatic` is the documented re-enable switch. The running singleton loads the new guard only after a Manager-owned restart.
+- **Rollback:** Remove the resolver and the early guard, restore the preflight import block, and delete `.opencode/cognitive-mode.json`; the bridge returns to the automatic-only path.
diff --git a/mcp-brain-bridge/README.md b/mcp-brain-bridge/README.md
index e0e317d..5b12be0 100644
--- a/mcp-brain-bridge/README.md
+++ b/mcp-brain-bridge/README.md
@@ -112,3 +112,7 @@ The helper re-parses `full_output`, applies the bridge's extraction and Hands se
 ## Sprint and Planner Stages

 sprint and planner are first-class stages alongside plan, implement, qa, review, closure, and brainstorm, present in the preflight enum, the routing manifest, and the stage tiers. Manager-term aliases (code review, planning) map to review and plan; the manifest description records the map. A regression test rejects any invalid stage literal in prompt-facing Markdown.
+
+## Manual-Mode Lock
+
+`preflight.resolve_cognitive_mode` resolves the code-backed switch before any transport: `COGNITIVE_MODE` wins, then `<project_root>/.opencode/cognitive-mode.json`, then the distinct `(None, "unset")` state that preserves legacy automatic behavior. Invalid env values and malformed config fail closed to `manual`. `brain_turn` calls the resolver immediately after request preflight; a manual result returns a standard REPORT with `diagnostics.code = MODE_LOCKED_MANUAL`, zero history loads, and zero provider calls. Only an explicitly supplied `project_root` carries a mode config; ambient resolution stays on the legacy path. `COGNITIVE_MODE=automatic` re-enables the bridge over a manual config.
diff --git a/mcp-brain-bridge/preflight.py b/mcp-brain-bridge/preflight.py
index f493204..3c5a1b8 100644
--- a/mcp-brain-bridge/preflight.py
+++ b/mcp-brain-bridge/preflight.py
@@ -13,6 +13,7 @@ Stdlib only — unit tests import this module without the MCP stack.

 from __future__ import annotations

+import json
 import os
 import re
 from dataclasses import dataclass, field
@@ -210,6 +211,47 @@ def _check_required_tools(required_tools: object) -> tuple:
     return tuple(t.strip() for t in required_tools)


+#: The two supported cognitive modes. ``manual`` locks the Bridge transport
+#: and hands fenced prompts to the Manager; ``automatic`` keeps the
+#: headless ``brain_turn`` path. Anything else fails closed to ``manual``.
+COGNITIVE_MODES = ("manual", "automatic")
+
+
+def resolve_cognitive_mode(
+    project_root: Optional[Path] = None,
+    env: Optional[Mapping[str, str]] = None,
+) -> tuple[Optional[str], str]:
+    """Resolve the active cognitive mode before any Bridge transport.
+
+    Precedence is environment, then project config, then the distinct
+    ``(None, "unset")`` state so unconfigured legacy projects keep the
+    automatic transport path. An invalid environment value or malformed
+    config fails closed to ``manual``: a broken switch must never unlock
+    the Bridge. The source string is returned so the lock REPORT can name
+    exactly which input selected the mode.
+    """
+    environ = os.environ if env is None else env
+    raw_env = (environ.get("COGNITIVE_MODE") or "").strip().lower()
+    if raw_env:
+        if raw_env in COGNITIVE_MODES:
+            return (raw_env, "env:COGNITIVE_MODE")
+        return ("manual", f"fallback:invalid-env:{raw_env}")
+    if project_root is not None:
+        cfg = project_root / ".opencode" / "cognitive-mode.json"
+        if cfg.is_file():
+            try:
+                with open(cfg, "r", encoding="utf-8") as handle:
+                    data = json.load(handle)
+            except (OSError, ValueError):
+                return ("manual", "fallback:invalid-config")
+            if isinstance(data, dict):
+                raw_cfg = str(data.get("mode", "")).strip().lower()
+                if raw_cfg in COGNITIVE_MODES:
+                    return (raw_cfg, "config:.opencode/cognitive-mode.json")
+            return ("manual", "fallback:invalid-config")
+    return (None, "unset")
+
+
 @dataclass(frozen=True)
 class ValidatedRequest:
     """A ``brain_turn`` request that passed local preflight."""
diff --git a/mcp-brain-bridge/server.py b/mcp-brain-bridge/server.py
index 1fcdbca..e2997b0 100644
--- a/mcp-brain-bridge/server.py
+++ b/mcp-brain-bridge/server.py
@@ -167,6 +167,7 @@ try:
         ALLOWED_STAGES as _ALLOWED_STAGES,
         PreflightError,
         require_bare_task_id,
+        resolve_cognitive_mode as _resolve_cognitive_mode,
         resolve_project_root as _resolve_project_root,
         validate_request as _validate_request,
     )
@@ -175,6 +176,7 @@ except ImportError:
         ALLOWED_STAGES as _ALLOWED_STAGES,
         PreflightError,
         require_bare_task_id,
+        resolve_cognitive_mode as _resolve_cognitive_mode,
         resolve_project_root as _resolve_project_root,
         validate_request as _validate_request,
     )
@@ -4598,6 +4600,49 @@ def brain_turn(
         include_diff=include_diff,
         required_tools=required_tools,
     )
+    # Manual-mode lock (code-backed switch): resolve BEFORE any history
+    # load, file attach, system-prompt read, or provider transport. A
+    # locked project gets the standard REPORT schema with a machine-readable
+    # diagnostic and zero provider calls; an unset config preserves the
+    # legacy automatic path for projects that never declared a mode.
+    # Only an explicitly supplied project root carries a mode config.
+    # Ambient/walk-up resolution stays on the legacy automatic path so
+    # unbound turns and older callers are never silently locked; the env
+    # override still applies to every turn because it is checked inside
+    # the resolver even when no root is supplied.
+    _mode_root = _explicit_root(_requested_root)
+    _active_mode, _mode_source = _resolve_cognitive_mode(_mode_root)
+    if _active_mode == "manual":
+        return {
+            "status": "REPORT",
+            "xml_blocks": [],
+            "output": (
+                f"[mode-locked] Project is locked to manual mode ({_mode_source}); "
+                "brain_turn is disabled. Emit fenced prompt/task text for the "
+                "Manager or switch .opencode/cognitive-mode.json (or "
+                "COGNITIVE_MODE=automatic) to enable brain_turn."
+            ),
+            "model": _get_brain_model(),
+            "block_count": 0,
+            "diagnostics": {
+                "code": "MODE_LOCKED_MANUAL",
+                "withheld_chars": 0,
+                "raw_bytes": 0,
+                "raw_persisted": False,
+            },
+            "mode": "manual",
+            "mode_source": _mode_source,
+            "history_turns_dropped": 0,
+            "truncated_count": 0,
+            "attachments_truncated": [],
+            "attachment_parts": [],
+            "attachment_budget_chars": 0,
+            "attachment_chars_used": 0,
+            "attachment_chars_remaining": 0,
+            "budget_chars": 0,
+            "retry_count": 0,
+            "prompt_cache_split": None,
+        }
     task_id = _pre.task_id
     session_id = _pre.session_id
     project_root = str(_pre.project_root) if _pre.project_root is not None else None
diff --git a/mcp-context-server/DECISIONS.md b/mcp-context-server/DECISIONS.md
index 1ea7e38..791d1d4 100644
--- a/mcp-context-server/DECISIONS.md
+++ b/mcp-context-server/DECISIONS.md
@@ -132,3 +132,12 @@
 - **Decision:** Build a suffix index over indexed rel paths once per graph build and pass it to `_resolve_import_to_rel`. For non-relative imports, resolve a unique suffix match with the declared language extension. Ambiguous suffixes and external packages emit no edge rather than guessing. Keep same-directory preference and indexed-only emission unchanged. Raise the graph caps for large multi-stack projects and teach the `code-search` skill (both copies) the schema 3 extractor flag, imports semantics, comment and SQL contracts, and cap escalation.
 - **Consequences:** The same project now emits 386 `imports` links on a full build; the HQ project builds 11,206 nodes and 20,015 links with complete coverage at scaled caps. Old graphs stay readable; a rebuild is needed to gain the new edges. No new dependency and no change to the six public graph tool signatures.
 - **Rollback:** Remove the suffix index and the optional resolver argument; restore exact-candidate resolution only. The graph rebuilds from source and no stored file is deleted.
+
+<!-- provenance: tasks/in-progress/450-dual-mode-code-switch-hands-and-mcp-fixes.md -->
+
+## [2026-12-07] ADR-019: Source line ranges and explicit skip flags
+
+- **Context:** `read_source_files` could only read whole files, and its skip count came from a substring scan for `> Skipped:` across the rendered body. A file whose content contained that literal was falsely counted as skipped, and `#L` ranges were unsupported in this server even though the Brain bridge already used them.
+- **Decision:** Add `_split_source_line_range` in `fsutil.py` for trailing `#L` suffixes and `process_source_file_with_status`, which returns `(rendered, was_skipped)` and slices inclusive 1-based ranges with original line numbers. `read_source_files` keys entries by `(resolved_path, line_range)`, converts malformed suffixes into explicit skipped blocks, and increments skips from the renderer's flag. `process_source_file` delegates for backward compatibility.
+- **Consequences:** Distinct ranges of one file can appear in a single report; malformed ranges no longer fail the whole batch with "No files found"; bodies containing skip-marker text are counted as processed. The agent-addressed return string and the 16-tool registry are unchanged.
+- **Rollback:** Restore `process_source_file` as the sole renderer and the substring-based skip count in `read_source_files`; remove the range parser and range-keyed entries. No stored artifacts are deleted.
diff --git a/mcp-context-server/README.md b/mcp-context-server/README.md
index d6598ea..046eedd 100644
--- a/mcp-context-server/README.md
+++ b/mcp-context-server/README.md
@@ -38,3 +38,5 @@ Custom-context MCP daemon: directory trees, source reads, signature extraction,
 - Parallel isolation: `unstage_files` removes listed files from the index without touching the worktree — the agent-managed unstage path for shared-file parallel sessions (no commit, no checkout, no push; ZAC holds).
 - Task timing: `sync_task_times` stamps a missing `Started` (in `in-progress`) or `Submitted` (in `qa`) for tasks already sitting in a lane, which is what a hand-moved task needs. It refuses the `completed` lane on purpose — stamping `Finished` at call time on an old closed task would fabricate a duration. The start comes from git history then the file mtime, never from an invented "now"; when neither can answer the file is reported as skipped.
 - Tool-output contract: `read_source_files` and `create_tree_report` address the calling agent, never a human Manager. Their return text points at the generated report and carries no copy/paste-for-the-AI instruction; both properties are pinned by `tests/test_agent_facing_tool_outputs.py`.
+- Line-range reads: a source path may end in `#L<start>-<end>`, `#L<start>-`, or `#L<line>`; rendering keeps original 1-based line numbers. Malformed `#L` suffixes produce an explicit skipped block instead of a batch failure.
+- Skip accounting: `process_source_file_with_status` returns an explicit skip flag, so a body containing the literal `> Skipped:` is processed, not counted as skipped. `process_source_file` still delegates to it for full-file callers.
diff --git a/mcp-context-server/fsutil.py b/mcp-context-server/fsutil.py
index d409dd6..730be82 100644
--- a/mcp-context-server/fsutil.py
+++ b/mcp-context-server/fsutil.py
@@ -4,12 +4,17 @@
 """Filesystem scanning: gitignore filtering, trees, source reads, report writes. Stdlib-pure: no MCP imports, no registration, no import back to server."""

 import os
+import re
 import sys
 from pathlib import Path
 from typing import Optional

 import pathspec

+#: A trailing ``#L...`` suffix on a source path selects a 1-based inclusive
+#: line slice. Literal ``#`` elsewhere in a filename is left untouched.
+_SOURCE_LINE_RANGE_RE = re.compile(r"#L([^/]*)$")
+

 class GitIgnoreFilter:
     """Evaluates paths against .gitignore files dynamically."""
@@ -182,11 +187,64 @@ def generate_tree(
     return "\n".join(lines)


-def process_source_file(file_path: Path, max_size: int, line_numbers: bool) -> str:
-    lines = [f"### `{file_path}`", ""]
+def _split_source_line_range(
+    spec: str,
+) -> tuple[str, Optional[tuple[int, Optional[int]]]]:
+    """Split a trailing ``#L`` line-range suffix from a source path.
+
+    Accepted forms are ``#L<start>-<end>``, ``#L<start>-`` (through EOF),
+    and ``#L<line>``. Only a suffix at the very end of ``spec`` counts, so
+    a literal ``#`` inside a filename (``notes#1.md``) is preserved. A
+    trailing ``#L`` with a non-numeric body, a start below one, or an end
+    before the start raises ``ValueError``; callers turn that into an
+    explicit skipped block instead of a blanket "no files found" error.
+    """
+    match = _SOURCE_LINE_RANGE_RE.search(spec)
+    if match is None:
+        return (spec, None)
+    suffix = match.group(1)
+    parsed = re.fullmatch(r"(\d+)(?:-(\d*))?", suffix)
+    if parsed is None:
+        raise ValueError(f"Invalid line range in {spec!r}")
+    path_part = spec[: match.start()]
+    if not path_part:
+        raise ValueError(f"Invalid line range in {spec!r}")
+    start = int(parsed.group(1))
+    raw_end = parsed.group(2)
+    if start < 1:
+        raise ValueError(f"Invalid line range in {spec!r}")
+    if raw_end is None:
+        return (path_part, (start, start))
+    if raw_end == "":
+        return (path_part, (start, None))
+    end = int(raw_end)
+    if end < start:
+        raise ValueError(f"Invalid line range in {spec!r}")
+    return (path_part, (start, end))
+
+
+def process_source_file_with_status(
+    file_path: Path,
+    max_size: int,
+    line_numbers: bool,
+    line_range: Optional[tuple[int, Optional[int]]] = None,
+    display_label: Optional[str] = None,
+) -> tuple[str, bool]:
+    """Render one source file as a fenced Markdown block plus skip status.
+
+    ``line_range`` is an inclusive 1-based ``(start, end)`` pair; an
+    ``end`` of ``None`` means through EOF. Line numbering restarts at
+    ``start`` so the rendered text keeps the file's original numbers.
+    ``display_label`` lets a caller name a ranged spec in the header.
+    The boolean return is True only for genuine skips (missing file,
+    size cap, binary, undecodable, or empty range) — never for a body
+    that merely contains the literal ``> Skipped:`` marker.
+    """
+    label = display_label or str(file_path)
+    lines = [f"### `{label}`", ""]
     if not file_path.exists():
         lines.append("> Skipped: (File not found)\n")
-        return "\n".join(lines)
+        return ("\n".join(lines), True)
     try:
         size = file_path.stat().st_size
         if size > max_size:
@@ -219,13 +277,13 @@ def process_source_file(file_path: Path, max_size: int, line_numbers: bool) -> s
                     )
             except Exception as sig_err:
                 lines.append(f"> Signature fallback failed: ({sig_err})\n")
-            return "\n".join(lines)
+            return ("\n".join(lines), True)
     except OSError as e:
         lines.append(f"> Skipped: (OS Error: {e})\n")
-        return "\n".join(lines)
+        return ("\n".join(lines), True)
     if is_binary(file_path):
         lines.append("> Skipped: (Binary file)\n")
-        return "\n".join(lines)
+        return ("\n".join(lines), True)
     ext = file_path.suffix.lstrip(".") or "text"
     content_text = None
     for enc in TEXT_ENCODINGS:
@@ -239,19 +297,42 @@ def process_source_file(file_path: Path, max_size: int, line_numbers: bool) -> s
         lines.append(
             f"> Skipped: (Could not decode file with any supported encoding)\n"
         )
-        return "\n".join(lines)
+        return ("\n".join(lines), True)
     file_lines = content_text.split("\n")
     if file_lines and file_lines[-1] == "":
         file_lines.pop()
+    first_line = 1
+    if line_range is not None:
+        start, end = line_range
+        if start > len(file_lines):
+            lines.append(
+                f"> Skipped: (Empty range: start line {start} exceeds "
+                f"EOF {len(file_lines)})\n"
+            )
+            return ("\n".join(lines), True)
+        effective_end = len(file_lines) if end is None else min(end, len(file_lines))
+        file_lines = file_lines[start - 1 : effective_end]
+        first_line = start
     if line_numbers:
-        content = "\n".join(f"{i}: {line}" for i, line in enumerate(file_lines, 1))
+        content = "\n".join(
+            f"{i}: {line}" for i, line in enumerate(file_lines, first_line)
+        )
     else:
         content = "\n".join(file_lines)
     lines.append(f"```{ext}")
     if content:
         lines.append(content)
     lines.append("```\n")
-    return "\n".join(lines)
+    return ("\n".join(lines), False)
+
+
+def process_source_file(file_path: Path, max_size: int, line_numbers: bool) -> str:
+    """Backward-compatible full-file renderer.
+
+    Delegates to :func:`process_source_file_with_status` and discards the
+    skip flag, keeping every existing caller and test unchanged.
+    """
+    return process_source_file_with_status(file_path, max_size, line_numbers)[0]


 def collect_files(
diff --git a/mcp-context-server/server.py b/mcp-context-server/server.py
index 90ee9b4..327ca73 100755
--- a/mcp-context-server/server.py
+++ b/mcp-context-server/server.py
@@ -64,10 +64,12 @@ from fsutil import (
     TREE_MAX_ENTRIES,
     _ensure_context_reports_ignored,
     _is_banned_dir,
+    _split_source_line_range,
     collect_files,
     generate_tree,
     is_binary,
     process_source_file,
+    process_source_file_with_status,
 )
 from signatures import (
     _EXTENSION_LANG_MAP,
@@ -772,12 +774,28 @@ def read_source_files(
     _ensure_context_reports_ignored(workspace_root)

     ignore_filter = GitIgnoreFilter()
-    files_to_process: dict[Path, Path] = {}
+    # Keyed by (resolved_path, line_range) so the same file can appear at
+    # two different ranges in one compiled report without collision.
+    files_to_process: dict[
+        tuple[Path, Optional[tuple[int, Optional[int]]]],
+        tuple[Path, Path, Optional[tuple[int, Optional[int]]], Optional[str]],
+    ] = {}
+    malformed_blocks: list[str] = []
     for src in paths:
         # Safeguard: Do not recursively scan our own reports directory
         if "context-reports" in Path(src).parts:
             continue
-        src_path = src if Path(src).is_absolute() else str(workspace_root / src)
+        try:
+            path_part, line_range = _split_source_line_range(src)
+        except ValueError as exc:
+            # A bad #L suffix is one skipped entry, never a batch failure.
+            malformed_blocks.append(f"### `{src}`\n\n> Skipped: ({exc})\n")
+            continue
+        src_path = (
+            path_part
+            if Path(path_part).is_absolute()
+            else str(workspace_root / path_part)
+        )
         for p in collect_files(src_path, ignore_filter):
             if "context-reports" in p.parts:
                 continue
@@ -786,25 +804,42 @@ def read_source_files(
                 resolved.relative_to(workspace_root)
             except ValueError:
                 continue  # symlink/traversal escape: never read outside the project
-            files_to_process[resolved] = p
+            label = src if line_range is not None else None
+            files_to_process[(resolved, line_range)] = (
+                resolved,
+                p,
+                line_range,
+                label,
+            )

-    if not files_to_process:
+    if not files_to_process and not malformed_blocks:
         return "No files found or all files were ignored."

     started = time.monotonic()
     output_lines = ["## Source Files\n"]
     include_line_numbers = not no_line_numbers
-    skipped = 0
+    skipped = len(malformed_blocks)
     total_bytes = 0
-    for _, f in sorted(files_to_process.items(), key=lambda item: str(item[1]).lower()):
+    for _key, (resolved, f, line_range, label) in sorted(
+        files_to_process.items(), key=lambda item: str(item[1][1]).lower()
+    ):
         try:
-            total_bytes += f.stat().st_size
+            total_bytes += resolved.stat().st_size
         except OSError:
             pass
-        rendered = process_source_file(f, max_size, include_line_numbers)
-        if "> Skipped:" in rendered:
+        # The skip flag comes from the renderer, not from a substring scan
+        # of its output: a body may legitimately contain "> Skipped:".
+        rendered, was_skipped = process_source_file_with_status(
+            f,
+            max_size,
+            include_line_numbers,
+            line_range=line_range,
+            display_label=label,
+        )
+        if was_skipped:
             skipped += 1
         output_lines.append(rendered)
+    output_lines.extend(malformed_blocks)
     duration_s = time.monotonic() - started

     result_content = "\n".join(output_lines)
@@ -826,9 +861,10 @@ def read_source_files(
     except Exception as e:
         return f"Error writing report file: {e}"

+    compiled_count = len(files_to_process) + len(malformed_blocks)
     return (
-        f"✅ Success: Compiled context for {len(files_to_process)} files.\n"
-        f"📊 Report metrics: {len(files_to_process) - skipped} processed, "
+        f"✅ Success: Compiled context for {compiled_count} files.\n"
+        f"📊 Report metrics: {compiled_count - skipped} processed, "
         f"{skipped} skipped, {total_bytes} bytes read in {duration_s:.2f}s "
         f"(tree depth cap {TREE_MAX_DEPTH}, collect cap {COLLECT_MAX_FILES}).\n"
         f"📁 Generated Report: `{report_file}`\n\n"
diff --git a/skill-templates/DECISIONS.md b/skill-templates/DECISIONS.md
index 4c8ec9b..d8aad0a 100644
--- a/skill-templates/DECISIONS.md
+++ b/skill-templates/DECISIONS.md
@@ -54,3 +54,12 @@
 - **Decision:** Add one portable sentence stating that the deployed bridge preserves raw provider text and exposes one deterministic parse helper, so rejected extraction never hides the complete answer.
 - **Consequences:** Downstream users know to read the artifact and validate with the helper before re-emitting, without inheriting HQ repository paths.
 - **Rollback:** Remove the added sentence and regenerate the affected skill copy.
+
+<!-- provenance: tasks/in-progress/450-dual-mode-code-switch-hands-and-mcp-fixes.md -->
+
+## [2026-12-07] ADR-008: Dual-mode skill contracts and justification-only refactoring
+
+- **Context:** Skill templates described a single automatic path: search always fed `brain_turn`, task generation always invoked it, and the audit skill treated every Brain call as mandatory. The prompt layer had already shipped a manual courier mode, so templates contradicted the enforced switch. `prompt-refactor` also instructed the target model to emit a banned reasoning-extraction tag.
+- **Decision:** Branch `code-search`, `01-generate.md`, and `governance/audit.md` on `.opencode/cognitive-mode.json`: manual mode hands a report path or fenced QA/review prompt to the Manager, automatic mode keeps `brain_turn(context_paths=[...])`. Keep the cognitive-mode config in the audit scope-confinement ignore list. Replace `reasoning_log` in `prompt-refactor` with the four-field `<justification>` contract. Sync both installed skill copies.
+- **Consequences:** Templates no longer force automation in a locked project, and downstream users get a portable manual path. The banned tag is gone from the refactor template and its installed copy.
+- **Rollback:** Restore the unconditional `brain_turn` wording in the four templates and both installed copies, and re-run the prompt-sync suite.
diff --git a/skill-templates/README.md b/skill-templates/README.md
index 2a051ca..071b4f6 100644
--- a/skill-templates/README.md
+++ b/skill-templates/README.md
@@ -15,3 +15,5 @@ Project-agnostic skill template catalog: source of truth copied into `.opencode/
 - Task-number references live only in code comments, CHANGELOG, task files, and HTML comments; never in prompt prose.
 - Template edits propagate to all downstream projects; keep them project-agnostic.
 - Portable-core split is test-enforced for versioning and Brain orchestration: harness identifiers and HQ repository paths belong only in the labeled optional profile or deployed-contract wording.
+- Dual-mode awareness: `code-search`, task generation, and the governance audit branch on `.opencode/cognitive-mode.json`. Manual mode returns a saved report path and fenced QA/review prompts to the Manager; automatic mode feeds `brain_turn(context_paths=[...])`.
+- `prompt-refactor` emits a private-deliberation `<justification>` block and never the banned reasoning-extraction tag.
diff --git a/skill-templates/code-search/SKILL.md b/skill-templates/code-search/SKILL.md
index 5c58895..056d176 100644
--- a/skill-templates/code-search/SKILL.md
+++ b/skill-templates/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. In automatic mode you feed the Brain directly through `brain_turn`; in manual mode you hand the report path to the Manager.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic mode you feed the Brain directly through `brain_turn`; in manual mode you hand the report path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,11 +31,11 @@ The same tools are reachable two ways; use whichever surface the session exposes

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries. Call `brain_turn(context_paths=[...])` in every autonomy level. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic mode. In manual mode, run one or two batched `execute` calls (`read_source_files` with `#Lstart-end` slices, `create_tree_report`, `build_graph`/`query_graph`) and return the single saved `context-reports/*.md` path plus the `Context-Paths` manifest to the Manager. Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

-- Split independent scopes (e.g. one subagent per MCP server, one per feature slice) across up to four `subagent` calls.
+- Split independent scopes (e.g. one subagent per MCP server, one per feature slice) across up to four `subagent` calls only for a wide map. Do not spawn four subagents just to `edit`-merge a small or medium scan; one batched `execute` script is the default fast path.
 - Inside one `execute` script, run independent tool calls concurrently (`Promise.allSettled`) and return the composed result once.
 - Serial scanning of unrelated directories is a performance bug, not thoroughness.

@@ -88,7 +88,7 @@ The same tools are reachable two ways; use whichever surface the session exposes
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | `brain_turn(context_paths=[...])` in every autonomy level          |
+| Tool returned only a report path | `read_source_files` works that way     | automatic: feed `brain_turn(context_paths=[...])`; manual: return the report path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/skill-templates/governance/templates/audit.md b/skill-templates/governance/templates/audit.md
index a02e781..da2575c 100644
--- a/skill-templates/governance/templates/audit.md
+++ b/skill-templates/governance/templates/audit.md
@@ -9,6 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
+- **Cognitive Mode Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/cognitive-mode.json` is deliberate agent configuration for the code-backed manual/automatic switch. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about mode settings.

 ## Target Audit Criteria

@@ -20,7 +21,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the Kanban directories (`tasks/backlog`, `tasks/in-progress`, `tasks/qa`, `tasks/completed`, `tasks/archive`) as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) Notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
@@ -32,7 +33,7 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Edit Tool Discipline**: `AGENTS.md` MUST forbid all scripted file edits — agents may use ONLY native file-editing tools for creating or modifying files (python, shell, heredoc, and `sed -i` are banned for edits; shell stays read-only for file content — e.g. grep, cat, diff, ls, git status). A non-unique anchor must fail loudly, never be forced. `docs/conventions.md` MUST contain a matching `## Edit Tool Discipline` section.
 - **Gatekeeper Validation (Halt Protocol)**: Agents MUST be instructed to evaluate tasks against project rules and HALT with a warning if the Orchestrator provides non-compliant instructions.
 - **Context Bootstrapping**: `AGENTS.md` MUST explicitly instruct the Hands: "At the start of every task, you MUST call `search_memory` or `list_namespaces` to load any hidden project quirks relevant to your domain before implementing."
-- **Context Map Before Brain Calls**: `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, produce a verified `context_paths` manifest (graph, capped directory tree at depth 3+, extracted signatures) and record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`."
+- **Context Map Before Brain Calls**: When automatic mode is active, `AGENTS.md` MUST explicitly instruct the Hands: "Before any `brain_turn` carrying a planning or verdict request, produce a verified `context_paths` manifest (graph, capped directory tree at depth 3+, extracted signatures) and record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`." In manual mode the Hands records the same paths in a saved context report and hands the path to the Manager instead; no `brain_turn` audit line applies.
 - **Buffer Isolation**: The shared validation phase MUST include a buffer-flush directive requiring Hands to treat every task as contextually independent, preventing cross-task context leakage. When the project uses session-keyed conversation threads, the rules MUST note that flushing covers working execution assumptions only — the conversation thread persists across tasks under the active session ID until sprint completion.
 - **Defensive Shell Protocol (DSP)**: `AGENTS.md` MUST include a guardrail forbidding bash scripts without `set -euo pipefail` and banning `2>/dev/null` on data commands. `docs/conventions.md` MUST contain a `## Defensive Shell Protocol (DSP)` section.
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
@@ -375,7 +376,7 @@ When finishing an implementation task, execute these steps in order:
 1. Update `CHANGELOG.md` with the task's changes.
 2. Record reasoning and verification evidence in the active task file.
 3. Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`. This tool atomically moves the task to `tasks/qa/`, synchronizes its `**File:**` header, stages modified files, and injects the diff. Do not move the task separately or manually edit its header.
-4. Notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents.
+4. When automatic mode is active, notify the Manager that the task is in QA and the Hands will chain QA/review through `brain_turn`. Never ask the Manager to copy, paste, or relay task contents. In manual mode, deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain.
 5. Do not commit or close the task until the Manager gives the explicit closure approval phrase. Discovery tasks remain in their current lane.
 ```

@@ -402,7 +403,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the `tasks/` directory as their single source of truth.
 - **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
 - **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
-- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) Notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. Do not commit or close without explicit Manager approval.
+- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) When automatic mode is active, notify the Manager that QA/review will be chained directly through `brain_turn`; never ask the Manager to copy or relay task contents. In manual mode, delivery is the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the external Brain; the Hands never calls `brain_turn`. Do not commit or close without explicit Manager approval.
 - **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
 - **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
 - **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
diff --git a/skill-templates/kanban-lifecycle/templates/01-generate.md b/skill-templates/kanban-lifecycle/templates/01-generate.md
index 2407ced..f656aa3 100644
--- a/skill-templates/kanban-lifecycle/templates/01-generate.md
+++ b/skill-templates/kanban-lifecycle/templates/01-generate.md
@@ -225,7 +225,7 @@ _(Git diff will be automatically injected here by the MCP tool. Do not edit this
 <!-- END_GIT_DIFF -->
 ```

-5. **Halt and Handover:** DO NOT execute the task. Keep the generated task in `tasks/backlog/`. Invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context. The Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.
+5. **Halt and Handover:** DO NOT execute the task. Check `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In manual mode, keep the task in `tasks/backlog/` and return the task file path to the Manager for external Brain planning. In automatic mode, invoke `brain_turn` directly under the active session thread with the generated task ID and task-file context; the Manager must not copy, paste, or relay task contents. Continue only through the normal planning and approval gates.

 ## Bundle Workflow (Meta-Tasks, Pure MCP)

diff --git a/skill-templates/prompt-refactor/SKILL.md b/skill-templates/prompt-refactor/SKILL.md
index d02dcf6..6100dcd 100644
--- a/skill-templates/prompt-refactor/SKILL.md
+++ b/skill-templates/prompt-refactor/SKILL.md
@@ -21,7 +21,7 @@ Define the environment the AI is operating in. What tools does it have? What are

 ### 3. `<agentic_reasoning>`

-This is the most critical block. You must instruct the target AI to output a `<reasoning_log>` BEFORE taking any action. The reasoning log must force the AI to evaluate:
+This is the most critical block. You must instruct the target AI to keep private deliberation internal and emit a `<justification>` block before taking any action. The four plain-text fields — decision, evidence, corrections, next — must force the AI to evaluate:

 1. Logical dependencies
 2. Risk assessment
@@ -75,7 +75,7 @@ Scope: code. You work in a Go service using Hexagonal Architecture...
 </constraints>

 <agentic_reasoning>
-Before writing code, you must output a <reasoning_log> analyzing the memory safety and big-O notation of your proposed algorithm.
+Before writing code, keep the analysis private and emit a <justification> block whose decision, evidence, corrections, and next fields cover memory safety and big-O notation for the proposed algorithm.
 </agentic_reasoning>

 <output_format>
diff --git a/tests/test_brain_bridge.py b/tests/test_brain_bridge.py
index 9ce749b..ef63b78 100644
--- a/tests/test_brain_bridge.py
+++ b/tests/test_brain_bridge.py
@@ -5412,3 +5412,70 @@ def test_429_is_reported_like_any_other_provider_error(monkeypatch):
     assert "no retry" not in message
     assert fake.calls == 1
     assert fake.last_kwargs["num_retries"] == 0
+
+
+def _mk_mode_project(tmp_path, monkeypatch, mode_doc):
+    """Build a project with a cognitive-mode config and a fake provider seam."""
+    proj = tmp_path / "proj"
+    (proj / "tasks").mkdir(parents=True)
+    cfg = proj / ".opencode"
+    cfg.mkdir(parents=True)
+    (cfg / "cognitive-mode.json").write_text(mode_doc, encoding="utf-8")
+    _mk_sys_prompt(tmp_path, monkeypatch)
+    monkeypatch.setenv("BRAIN_API_KEY", "sk-test-key")
+    monkeypatch.setenv("BRAIN_SESSIONS_ROOT", str(tmp_path / "sessions"))
+    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
+    return proj
+
+
+def _locked_report(result, fake):
+    """Assert the standard mode-lock REPORT and zero provider transport."""
+    assert result["status"] == "REPORT", result
+    assert result["diagnostics"]["code"] == "MODE_LOCKED_MANUAL"
+    assert result["xml_blocks"] == []
+    assert "brain_turn is disabled" in result["output"]
+    assert fake.calls == 0
+
+
+def test_brain_turn_manual_config_locks_before_transport(tmp_path, monkeypatch):
+    """A manual config file blocks brain_turn without touching the provider."""
+    proj = _mk_mode_project(tmp_path, monkeypatch, '{"mode": "manual"}')
+    fake = _mk_bridge_client(monkeypatch, [_FakeResp(200, "fine", _ok_payload())])
+    call = bridge.brain_turn
+    target = call.fn if hasattr(call, "fn") else call
+    result = target("q", task_id="257", project_root=str(proj))
+    _locked_report(result, fake)
+
+
+def test_brain_turn_manual_env_locks_even_with_automatic_config(tmp_path, monkeypatch):
+    """COGNITIVE_MODE=manual overrides an automatic config file."""
+    proj = _mk_mode_project(tmp_path, monkeypatch, '{"mode": "automatic"}')
+    monkeypatch.setenv("COGNITIVE_MODE", "manual")
+    fake = _mk_bridge_client(monkeypatch, [_FakeResp(200, "fine", _ok_payload())])
+    call = bridge.brain_turn
+    target = call.fn if hasattr(call, "fn") else call
+    result = target("q", task_id="257", project_root=str(proj))
+    _locked_report(result, fake)
+
+
+def test_brain_turn_malformed_config_fails_safe_to_mode_lock(tmp_path, monkeypatch):
+    """Malformed mode config fails closed without a provider call."""
+    proj = _mk_mode_project(tmp_path, monkeypatch, "{not json")
+    fake = _mk_bridge_client(monkeypatch, [_FakeResp(200, "fine", _ok_payload())])
+    call = bridge.brain_turn
+    target = call.fn if hasattr(call, "fn") else call
+    result = target("q", task_id="257", project_root=str(proj))
+    _locked_report(result, fake)
+
+
+def test_brain_turn_automatic_env_overrides_manual_config(tmp_path, monkeypatch):
+    """COGNITIVE_MODE=automatic re-enables the bridge over a manual config."""
+    proj = _mk_mode_project(tmp_path, monkeypatch, '{"mode": "manual"}')
+    monkeypatch.setenv("COGNITIVE_MODE", "automatic")
+    fake = _mk_bridge_client(monkeypatch, [_FakeResp(200, "fine", _ok_payload())])
+    call = bridge.brain_turn
+    target = call.fn if hasattr(call, "fn") else call
+    result = target("q", task_id="257", project_root=str(proj))
+    assert result["status"] == "REPORT", result
+    assert result["output"] == "ok"
+    assert fake.calls == 1
diff --git a/tests/test_brain_preflight.py b/tests/test_brain_preflight.py
index 981f0c3..8835e27 100644
--- a/tests/test_brain_preflight.py
+++ b/tests/test_brain_preflight.py
@@ -338,3 +338,76 @@ def test_brain_turn_legacy_shape_still_works(tmp_path, monkeypatch):
     result = _brain_turn()("q", task_id="257", project_root=str(proj))
     assert result["status"] == "REPORT"
     assert result["output"] == "ok"
+
+
+def test_resolve_cognitive_mode_env_manual_overrides_automatic_config(
+    tmp_path, monkeypatch
+):
+    """An explicit manual env var beats an automatic config file."""
+    proj = _mk_project(tmp_path)
+    cfg = proj / ".opencode"
+    cfg.mkdir(parents=True)
+    (cfg / "cognitive-mode.json").write_text('{"mode": "automatic"}', encoding="utf-8")
+    monkeypatch.setenv("COGNITIVE_MODE", "manual")
+    assert preflight.resolve_cognitive_mode(proj) == ("manual", "env:COGNITIVE_MODE")
+
+
+def test_resolve_cognitive_mode_env_automatic_overrides_manual_config(
+    tmp_path, monkeypatch
+):
+    """An explicit automatic env var beats a manual config file."""
+    proj = _mk_project(tmp_path)
+    cfg = proj / ".opencode"
+    cfg.mkdir(parents=True)
+    (cfg / "cognitive-mode.json").write_text('{"mode": "manual"}', encoding="utf-8")
+    monkeypatch.setenv("COGNITIVE_MODE", "automatic")
+    assert preflight.resolve_cognitive_mode(proj) == ("automatic", "env:COGNITIVE_MODE")
+
+
+def test_resolve_cognitive_mode_blank_env_falls_through_to_config(
+    tmp_path, monkeypatch
+):
+    """A blank env value means unset, so the config file decides."""
+    proj = _mk_project(tmp_path)
+    cfg = proj / ".opencode"
+    cfg.mkdir(parents=True)
+    (cfg / "cognitive-mode.json").write_text('{"mode": "manual"}', encoding="utf-8")
+    monkeypatch.setenv("COGNITIVE_MODE", "")
+    assert preflight.resolve_cognitive_mode(proj) == (
+        "manual",
+        "config:.opencode/cognitive-mode.json",
+    )
+
+
+def test_resolve_cognitive_mode_invalid_env_fails_safe_to_manual(tmp_path, monkeypatch):
+    """An unrecognized env value never unlocks the bridge."""
+    proj = _mk_project(tmp_path)
+    monkeypatch.setenv("COGNITIVE_MODE", "bogus")
+    assert preflight.resolve_cognitive_mode(proj) == (
+        "manual",
+        "fallback:invalid-env:bogus",
+    )
+
+
+def test_resolve_cognitive_mode_malformed_config_fails_safe_to_manual(
+    tmp_path, monkeypatch
+):
+    """Malformed config JSON fails closed to manual, never automatic."""
+    proj = _mk_project(tmp_path)
+    cfg = proj / ".opencode"
+    cfg.mkdir(parents=True)
+    (cfg / "cognitive-mode.json").write_text("{not json", encoding="utf-8")
+    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
+    assert preflight.resolve_cognitive_mode(proj) == (
+        "manual",
+        "fallback:invalid-config",
+    )
+
+
+def test_resolve_cognitive_mode_missing_file_and_unset_env_is_unset(
+    tmp_path, monkeypatch
+):
+    """No config and no env reports a distinct unset state for legacy behavior."""
+    proj = _mk_project(tmp_path)
+    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
+    assert preflight.resolve_cognitive_mode(proj) == (None, "unset")
diff --git a/tests/test_mcp_servers.py b/tests/test_mcp_servers.py
index 9873bb8..66ab3c1 100644
--- a/tests/test_mcp_servers.py
+++ b/tests/test_mcp_servers.py
@@ -2648,6 +2648,75 @@ def test_process_source_file_too_large_attaches_signatures():
         assert "signature" in out.lower()


+def test_read_source_files_does_not_count_literal_skipped_in_body():
+    """A file whose body contains the skip marker literal is still processed."""
+    import shutil
+    import tempfile
+    from pathlib import Path
+
+    mod = _load_context_server_hardening()
+    with tempfile.TemporaryDirectory() as tmpdir:
+        repo = Path(tmpdir)
+        (repo / "notes.txt").write_text(
+            'this line contains "> Skipped:" as literal body text\nsecond line\n',
+            encoding="utf-8",
+        )
+        result = mod.read_source_files(["notes.txt"], project_root=str(repo))
+        assert "No files found" not in result
+        assert "1 processed" in result, result[:300]
+        assert "0 skipped" in result, result[:300]
+        shutil.rmtree(repo / "context-reports", ignore_errors=True)
+
+
+def test_read_source_files_line_range_slicing():
+    """`#L` suffixes select inclusive 1-based line slices with original numbers."""
+    import shutil
+    import tempfile
+    from pathlib import Path
+
+    mod = _load_context_server_hardening()
+    with tempfile.TemporaryDirectory() as tmpdir:
+        repo = Path(tmpdir)
+        (repo / "sample.txt").write_text(
+            "one\ntwo\nthree\nfour\nfive\n", encoding="utf-8"
+        )
+        cases = (
+            (
+                "sample.txt#L2-4",
+                ("2: two", "3: three", "4: four"),
+                ("1: one", "5: five"),
+            ),
+            ("sample.txt#L4-", ("4: four", "5: five"), ("3: three",)),
+            ("sample.txt#L3", ("3: three",), ("2: two", "4: four")),
+        )
+        for spec, present, absent in cases:
+            result = mod.read_source_files([spec], project_root=str(repo))
+            assert "No files found" not in result, result[:300]
+            report = Path(result.split("`")[1]).read_text(encoding="utf-8")
+            for needle in present:
+                assert needle in report, (spec, needle, report)
+            for needle in absent:
+                assert needle not in report, (spec, needle, report)
+        shutil.rmtree(repo / "context-reports", ignore_errors=True)
+
+
+def test_read_source_files_malformed_line_range_skips_gracefully():
+    """A malformed `#L` suffix yields a skipped block, not a no-files error."""
+    import shutil
+    import tempfile
+    from pathlib import Path
+
+    mod = _load_context_server_hardening()
+    with tempfile.TemporaryDirectory() as tmpdir:
+        repo = Path(tmpdir)
+        (repo / "sample.txt").write_text("one\ntwo\n", encoding="utf-8")
+        result = mod.read_source_files(["sample.txt#Lbad"], project_root=str(repo))
+        assert "No files found" not in result, result[:300]
+        report = Path(result.split("`")[1]).read_text(encoding="utf-8")
+        assert "Skipped" in report, report[:400]
+        shutil.rmtree(repo / "context-reports", ignore_errors=True)
+
+
 def test_check_conventional_commit_accepts_all_types():
     """Task 211: validator accepts every documented type with `type: subject`."""
     mod = _load_context_server_hardening()
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index 3cbd3fe..4b1fc4b 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -1228,3 +1228,65 @@ def test_filter_mode_blocks_line_anchored_no_extra_blanks():
     leading = "<!--MODE:automatic-->\nbye\n<!--/MODE:automatic-->\npara two."
     assert _filter_mode_blocks(leading, "manual") == "para two."
     assert _filter_mode_blocks(leading, "manual").startswith("para")
+
+
+def test_cognitive_mode_config_is_manual_by_default():
+    """The code-backed switch ships locked to manual courier mode."""
+    import json
+
+    path = REPO / ".opencode" / "cognitive-mode.json"
+    assert path.is_file(), "missing .opencode/cognitive-mode.json"
+    data = json.loads(path.read_text(encoding="utf-8"))
+    assert data.get("mode") == "manual"
+
+
+def test_executor_documents_mechanical_manual_mode():
+    """The executor carries a manual protocol with fenced QA/review handoffs."""
+    text = _read(EXECUTOR)
+    assert "## Manual Mode Protocol" in text
+    section = text.split("## Manual Mode Protocol", 1)[1].split("## Planning Gate", 1)[
+        0
+    ]
+    for needle in (
+        ".opencode/cognitive-mode.json",
+        "COGNITIVE_MODE",
+        "MODE_LOCKED_MANUAL",
+        "custom_context",
+        "[QA Engineer]",
+        "[Code Reviewer]",
+        "Never call `brain_turn`",
+    ):
+        assert needle in section, needle
+
+
+def test_discovery_documents_fast_path_manual_mode():
+    """Discovery describes the batched fast path without mandatory subagent stitching."""
+    text = DISCOVERY.read_text(encoding="utf-8")
+    assert "one or two batched `custom_context` calls" in text
+    assert "Do not spawn subagents or merge edits by default" in text
+
+
+def test_prompt_refactor_uses_justification_not_reasoning_log():
+    """The prompt-refactor template never emits the banned reasoning log tag."""
+    text = (REPO / "skill-templates" / "prompt-refactor" / "SKILL.md").read_text(
+        encoding="utf-8"
+    )
+    assert "reasoning_log" not in text
+    assert "<justification>" in text
+
+
+def test_skill_templates_document_dual_mode_awareness():
+    """Skill templates branch on the code-backed mode instead of forcing automation."""
+    search = (REPO / "skill-templates" / "code-search" / "SKILL.md").read_text(
+        encoding="utf-8"
+    )
+    generate = (
+        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "01-generate.md"
+    ).read_text(encoding="utf-8")
+    audit = (
+        REPO / "skill-templates" / "governance" / "templates" / "audit.md"
+    ).read_text(encoding="utf-8")
+    assert "Never call `brain_turn` in manual mode" in search
+    assert "In manual mode, keep the task in `tasks/backlog/`" in generate
+    assert "[PROJECT_ROOT]/.opencode/cognitive-mode.json" in audit
+    assert "manual mode, delivery is the `tasks/qa/` path" in audit
```
<!-- END_GIT_DIFF -->
