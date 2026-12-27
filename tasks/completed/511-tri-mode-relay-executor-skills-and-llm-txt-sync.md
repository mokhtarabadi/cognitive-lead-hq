# Task 511: Tri-Mode relay Execution Loop, Agents/Skills, and LLM.txt Sync

**File:** `tasks/completed/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-27T10:32:29Z
**Submitted:** 2026-12-27T09:52:23Z
**Started:** 2026-12-27T09:46:54Z
**Estimate:** 3.5h
**Deadline:** 2026-12-28

## Goal

Close the tri-mode `relay` execution loop by adding `RELAY_PAUSED` 409 classification and `Handoff-ID:` `/relay/ack` (`diff_hash` spin guard) to `mcp-brain-bridge/relay_v2.py`, teaching `cognitive-executor`, `cognitive-discovery`, dual-mode skills, `AGENTS.md`, and `docs/architecture.md` tri-mode `relay` + inbox pointer handling, and syncing `LLM.txt` to `v9.105.0` and relay cutover readiness across all 8 harnesses.

## Manager's Notes

Brainstorm: required — selected Option O1 (T1–T4); O2 lost because it left spin guard unwired and paused 409 misdiagnosed, O3 lost because adding a second MCP tool broke the single-tool brain contract across 8 harnesses.

Stack-skill skip note: root `/home/mohammad/cognitive-lead-hq`; markers scanned: `mcp-brain-bridge/pyproject.toml`, `agents/`, `skill-templates/`, `LLM.txt`, `tests/`; matched stack skills: none; reason: Task 511 updates the pure-Python `httpx` relay client (`mcp-brain-bridge/relay_v2.py`), Markdown agents, skill templates, docs, `LLM.txt`, generated harness bundles, and pytest suites with no FastAPI/Flask/React/NestJS/mobile framework code.

Hard scope exclusions:
- Do NOT edit `brain-viewer/`, `prompts/fragments/`, `system-prompt.md`, `system-prompt.manual.md`, `mcp-brain-bridge/server.py`, `scripts/web-shell*`, or live `~/.config/opencode/` / systemd services.
- Keep `.opencode/cognitive-mode.json` `"mode": "manual"` (pinned by `test_cognitive_mode_config_is_manual_by_default`).
- NEVER write the literal string `"brain-viewer"`, `"render_output"`, or any task number (`511`, `Task 511`) inside `agents/cognitive-executor.md` or `agents/cognitive-discovery.md` (`tests/test_brain_harness_agents.py:279-300` forbids `"brain-viewer"` across all 9 executor copies). Use `"Brain ACP Chat"` or `"the relay bridge"` instead.
- NEVER edit `## Manager-Facing Concision Contract` in `agents/cognitive-executor.md` or line 92 of `agents/cognitive-discovery.md` (`test_concision_contract_mirrored_in_all_surfaces`).
- NEVER hand-edit generated `harnesses/` files — regenerate them ONLY via `python3 scripts/build_antigravity_plugin.py`.
- In `LLM.txt` `## Global Upgrade Workflow (Existing Installs)`, every fenced `bash` block MUST start with `set -euo pipefail`, pass `bash -n`, and contain ZERO `2>/dev/null` anywhere in that section (`tests/test_zed_acp.py:847-862`).
- NEVER call `brain_turn`, `git add`, `git commit`, `git checkout`, or `git push`.

## Local TODOs

## Phase 1: Task File Creation, Planner Scheduling, and TDD RED Tests

- [x] Step 1: Create, schedule, and claim the task
- [x] Step 2: Write TDD RED contract and runtime tests

## Phase 2: Upgrade mcp-brain-bridge/relay_v2.py

- [x] Step 3: Implement extract_handoff_id, ack_handoff, diff_hash, and RELAY_PAUSED split

## Phase 3: Tri-Mode Agents, Skill Templates, Docs, and LLM.txt Sync

- [x] Step 4: Update cognitive-executor.md and cognitive-discovery.md
- [x] Step 5: Update skill templates
- [x] Step 6: Update cognitive-mode.json reason, AGENTS.md, architecture, brain-bridge docs, and LLM.txt

## Phase 4: Harness Rebuild, GREEN Suites, Living Docs, and Atomic QA Transition

- [x] Step 7: Rebuild multi-harness bundles and run verification suites
- [x] Step 8: Update living folder docs and CHANGELOG, then QA transition

## Acceptance Criteria

- [x] `extract_handoff_id` accepts a valid `Handoff-ID: hoff_...` line and rejects malformed, traversal, overlong, and unprefixed values.
- [x] Export HTTP 409 responses split `RELAY_PAUSED` from `RELAY_APPROVAL_REQUIRED`.
- [x] A follow-up prompt with `Handoff-ID:` posts `/relay/ack` before `/prompt`, and a spin-detected ack returns `RELAY_PAUSED` without submitting a prompt.
- [x] Ack is fail-soft on 404 and redacts the Bearer token in transport warnings. Empty diff omits `diff_hash`.
- [x] Executor, discovery, named skill templates, `AGENTS.md`, `docs/architecture.md`, and `docs/brain-bridge.md` document `manual`, `automatic`, and `relay`.
- [x] `LLM.txt` cites `9.105.0`, names `relay_v2.py`, documents relay token minting and `COGNITIVE_MODE=relay` cutover, and keeps Path B bash blocks strict.
- [x] Generated harness executor copies stay free of `brain-viewer`, `render_output`, and task numbers.
- [x] `.opencode/cognitive-mode.json` remains `"mode": "manual"`.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_relay_v2.py tests/test_prompt_sync.py tests/test_zed_acp.py -k "extract_handoff_id or splits_relay_paused or handoff_ack_diff_hash or tri_mode_relay_documented or v9_105_0_and_tri_mode_relay" -q
- **Expected result:** RED before implementation; GREEN after implementation on the full named suite.
- **Actual result (RED):** RTK exit 1. Raw rerun: `5 failed, 119 deselected`. Failures: missing `extract_handoff_id`; paused export 409 still `RELAY_APPROVAL_REQUIRED`; no `/relay/ack` before `/prompt`; executor missing `### Relay Mode Protocol`; `LLM.txt` missing `9.105.0`.
- **Exit code (RED):** 1
- **Relay compile:** `python3 -m py_compile mcp-brain-bridge/relay_v2.py` exit 0
- **Relay + preflight:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_relay_v2.py tests/test_brain_preflight.py -q` exit 0, `43 passed, 1 warning`
- **Harness build:** `python3 scripts/build_antigravity_plugin.py` exit 0, `248 generated files across 8 harnesses`
- **Harness check:** `python3 scripts/build_antigravity_plugin.py --check` exit 0, `in sync (248 generated files, 8 harnesses)`
- **Prompt check:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` exit 0
- **Docs sync:** `python3 scripts/check_docs_sync.py` exit 0, `docs-sync: OK`
- **Final suite:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_relay_v2.py tests/test_brain_preflight.py tests/test_prompt_sync.py tests/test_brain_harness_agents.py tests/test_brain_orchestration_skill.py tests/test_zed_acp.py tests/test_browser_mcp.py -q` exit 0, `224 passed, 1 warning`
- **Prompt lint:** `lint_system_prompt_sync` reported `system-prompt.md is in sync` plus two pre-existing advisory warnings on untouched Brain-owned fragments. Fragments were out of scope.
- **Stack-skill skip:** root `/home/mohammad/cognitive-lead-hq`; markers scanned: `mcp-brain-bridge/pyproject.toml`, `agents/`, `skill-templates/`, `LLM.txt`, `tests/`; matched stack skills: none; reason: pure-Python relay client, Markdown agents/skills/docs, and pytest suites.
- **Exit code (GREEN):** 0

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Living folder docs and dated ADRs updated for every changed slice
- [x] Harness bundles regenerated and `--check` is green
- [x] No edits under excluded paths

## Risk & Rollback

- **Risk:** Misclassifying paused 409 as approval-required, or acking a handoff id quoted inside a task body.
- **Rollback plan:** Revert `relay_v2.py`, agents, skills, docs, `LLM.txt`, tests, and regenerate harness bundles from the prior commit.

## Execution Log & Reasoning

Validation passed against `AGENTS.md`, `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, and `docs/conventions.md`. Cognitive mode stayed `manual`. `brain_turn` was not called.

Assumption A1: the portable `brain-orchestration` skill describes relay inbox pointers without the `tasks/` path, because the skill-template portability rule forbids hard-coded `tasks/` identifiers. The executor and HQ docs keep the concrete inbox path.

Relay client: `extract_handoff_id` reads only the raw caller prompt. `compose_relay_prompt` stores a 32-hex `diff_hash` when `include_diff` yields a non-empty diff. `ack_handoff` posts `/relay/ack` before `/prompt`, omits a blank hash, fail-softs on ack errors, and returns `RELAY_PAUSED` on spin or pause without submitting the prompt. Export `409` now distinguishes pause from approval.

Agents, skills, docs, and `LLM.txt` now describe `manual`, `automatic`, and `relay`. Executor copies use Brain ACP Chat wording and stay free of forbidden viewer literals. Harness bundles were regenerated, not hand-edited. Living README and dated ADR updates landed for `mcp-brain-bridge`, `agents`, `skill-templates`, `docs`, and `tests`, and `CHANGELOG.md` gained the Unreleased Changed entry.

Scope held: no edits under `brain-viewer/`, `prompts/fragments/`, `system-prompt.md`, `system-prompt.manual.md`, `mcp-brain-bridge/server.py`, or `scripts/web-shell*`.

### Closure audit

- External Brain QA Round 1 verdict: `VERDICT: QA_PASSED`
- External Brain Code Reviewer verdict: `PO_REVIEW_PENDING` (3 non-blocking nits)
- Manager closure approval literal: `"Approved for closure"` recorded at `2026-12-27T10:29:26Z`
- Closure test-gate check: `AGENTS.md` and `docs/conventions.md` name no full-suite closure test command. No extra suite was invented. `docs/conventions.md` still requires PO closure approval, which the standalone Manager literal satisfied.
- Staged index check: `git diff --cached --name-only` listed only this task's implementation files and the QA task file. No foreign staged file was present, so `custom_context_unstage_files` was not called.
- Still-current green QA verification, with zero source edits since QA Round 1: final suite `224 passed, 1 warning`; `assemble_system_prompt.py --check` current; `build_antigravity_plugin.py --check` in sync; `check_docs_sync.py` `docs-sync: OK`.
- Cognitive mode remained `manual`. `brain_turn` was not called.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `b80ea5d4954a73a7632624588bb35ec16bc8ef72`
<!-- END_GIT_DIFF -->
