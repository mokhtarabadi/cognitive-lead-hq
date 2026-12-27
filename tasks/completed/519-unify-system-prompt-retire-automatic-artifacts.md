# Task 519: Unify system prompt and retire automatic artifacts

**File:** `tasks/completed/519-unify-system-prompt-retire-automatic-artifacts.md`
**Source:** orchestrator
**Type:** refactor
**Status:** closed
**Finished:** 2026-12-27T19:12:17Z
**Submitted:** 2026-12-27T18:50:22Z
**Estimate:** 2.5h
**Deadline:** 2026-12-27
**Started:** 2026-12-27T17:22:03Z

## Goal

Unify the Brain prompt pipeline onto one canonical `system-prompt.md`, retire the manual twin, stage manifest, stage artifacts, and dual-mode markers, and rebuild the eight harness bundles.

## Blueprint Reference

Approved relay implementation handoff `hoff_993eb19f0af3`, grounded by discovery `hoff_bf4d4e915be4` and `context-reports/task-519-prompt-unification-discovery.md`.

## Manager's Notes

- `Brainstorm: required — selected Option O1 (T1–T4); O2 lost due to dual-file drift and DRY violation; O3 lost because deleting system-prompt.md broke AGENTS.md, split_system_prompt.py, external links, and misnamed Relay Mode.`
- `Daily quota override: Manager explicitly authorized continuing beyond 10/10 today to finish the LiteLLM sunset (Tasks 518-519).`
- `root /home/mohammad/cognitive-lead-hq; markers scanned: scripts/prompt-build/assemble_system_prompt.py, scripts/build_antigravity_plugin.py, tools/prompt-composer/index.html, prompts/fragments/, tests/; matched stack skills: none; reason: Task 519 updates Markdown prompt fragments, pure-Python build/plugin scripts, vanilla HTML/JS Prompt Composer, agent/doc specs, and offline pytest suites without React, Vue, Next.js, FastAPI, or mobile frameworks.`
- Hard scope exclusions: do not edit `mcp-brain-bridge/` runtime code, `brain-viewer/`, `zen-bridge/`, `docs/zen-bridge.md`, `docs/history/`, `scripts/release-9.66.0.sh`, `.opencode/cognitive-mode.json` (must stay `"mode": "manual"`), `.opencode/memory/`, or any host file outside `/home/mohammad/cognitive-lead-hq`. Do not rewrite historical `CHANGELOG.md` entries or historical ADR entries in `DECISIONS.md` files. Do not run `git commit`, `git add`, `git checkout`, `git push`, `systemctl --user restart`, or live Playwright.
- B1 resolution: Manager said `select what you prefer and continue`. Hands keeps historical ADR quotations at `prompts/DECISIONS.md:36` and `prompts/fragments/DECISIONS.md:186`. Living prompt sources are the MODE-tag scan target. Historical ADR bodies stay unedited.

## Local TODOs

- [x] Phase 1: claim, audit callers, and land the RED unified-prompt test.
- [x] Phase 2: bump version, unify fragments, and simplify the assembler.
- [x] Phase 3: update builder, composer, docs, LLM.txt, and rebuild harnesses.
- [x] Phase 4: align tests, run verification gates, and transition to QA.

## Acceptance Criteria

- [x] `system-prompt.md` and `prompts/fragments/01-system_version.md` declare `<system_version>10.0.0</system_version>`, and `system-prompt.md` contains zero `<!--MODE:` tags.
- [x] `system-prompt.manual.md`, `prompts/stage-manifest.json`, and `build/stage-prompts/` artifacts are absent.
- [x] The assembler builds and `--check`s only `system-prompt.md`, and rejects leftover mode tags.
- [x] Prompt Composer fetches only `system-prompt.md` and has no automatic mode selector.
- [x] Harness bundles, core docs, `.env.example`, and `LLM.txt` describe `manual | relay` and the single prompt.
- [x] Targeted and full verification gates exit 0, with excluded paths untouched. Living sources have zero MODE tags. Historical ADR quotations remain unedited under the B1 resolution.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q -k "test_unified_system_prompt_retires_dual_mode_and_stages" tests/test_prompt_sync.py
- **Expected result:** RED exit 1 before implementation, then GREEN exit 0 after the unified prompt contract lands.
- **Actual result:** RED failed on the version oracle: fragment still declares `9.106.0`, and the assertion expected `10.0.0`. `1 failed, 106 deselected in 0.80s`.
- **Exit code:** 1

Stack-skill skip: root `/home/mohammad/cognitive-lead-hq`; markers scanned: `scripts/prompt-build/assemble_system_prompt.py`, `scripts/build_antigravity_plugin.py`, `tools/prompt-composer/index.html`, `prompts/fragments/`, `tests/`; matched stack skills: none; reason: Task 519 updates Markdown prompt fragments, pure-Python build/plugin scripts, vanilla HTML/JS Prompt Composer, agent/doc specs, and offline pytest suites without React, Vue, Next.js, FastAPI, or mobile frameworks.

- **Gate 1:** `python3 -m py_compile scripts/prompt-build/assemble_system_prompt.py scripts/prompt-build/split_system_prompt.py scripts/build_antigravity_plugin.py` — exit 0
- **Gate 2:** `bash -n scripts/format-guard.sh` — exit 0
- **Gate 3:** composer JS parse — `COMPOSER_JS_OK 1`, exit 0
- **Gate 4:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` — `check: system-prompt.md is current`, exit 0
- **Gate 5:** `python3 scripts/build_antigravity_plugin.py --check` — `plugin (all): in sync (248 generated files, 8 harnesses)`, exit 0
- **Gate 6:** `agy plugin validate --strict harnesses/cognitive-lead-agy` — `Validation passed`, exit 0
- **Gate 7:** `python3 scripts/check_docs_sync.py` — `docs-sync: OK`, exit 0
- **Gate 8:** official command printed `UNIFIED_PROMPT_INVARIANTS_OK` and exited 0. The same scan printed two historical ADR matches:
  - `prompts/fragments/DECISIONS.md:186`
  - `prompts/DECISIONS.md:36`
  Bash `set -e` does not stop on a failed `! grep`, so the official command can print those matches and still exit 0. Living-source scan `grep -rn "<!--/\?MODE:" prompts/ system-prompt.md --exclude=DECISIONS.md` printed `LIVING_MODE_TAGS_ABSENT`. `system-prompt.md` has zero MODE tags. Historical ADR bodies were not rewritten. Manager authorized this B1 resolution with `select what you prefer and continue`.
- **Gate 9:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_brain_orchestration_skill.py tests/test_versioning_skill_portability.py tests/test_zed_acp.py tests/test_brain_preflight.py tests/test_brain_relay_v2.py` — `199 passed, 1 warning in 17.25s`, exit 0
- **Gate 10:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q --ignore=tests/test_hybrid_graph.py` — `962 passed, 176 warnings in 165.10s`, exit 0
- **Gate 11:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_hybrid_graph.py -q` — `11 passed in 4.16s`, exit 0
- **Gate 12:** `git status --short` shows no edits under `mcp-brain-bridge/`, `brain-viewer/`, `zen-bridge/`, `docs/zen-bridge.md`, `docs/history/`, `scripts/release-9.66.0.sh`, `.opencode/cognitive-mode.json`, or `.opencode/memory/`. Exclusion audit printed `EXCLUSIONS_CLEAN`.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** A missed consumer of `system-prompt.manual.md`, stage artifacts, or a pinned `9.` version leaves the suite or harness check red.
- **Rollback plan:** Revert the uncommitted worktree changes for this task. No push or host sync occurs during implementation.

## Phase 1: Task File Setup, Planner Claim/Schedule, Caller Audit & RED Tests

### Local TODOs

- [x] Create the backlog task file with the approved notes and phase checklists.
- [x] Claim and schedule the task, then correct File and Status headers if needed.
- [x] Audit sibling living docs and consumer line ranges, and record `9.` version assertions.
- [x] Add the RED unified-prompt test covering happy, boundary, negative, and concurrency cases.
- [x] Run the targeted RED check and record exit 1.

## Phase 2: Version 10.0.0, Unified Fragments, Simplified Assembler & Single system-prompt.md

### Local TODOs

- [x] Bump the system version to 10.0.0 and Parse-Then-Append CHANGELOG.md before rebuild.
- [x] Delete automatic mode blocks and unwrap manual mode blocks in the 13 marked fragment and persona files.
- [x] Remove the manual prompt, stage manifest, and stage artifact directory.
- [x] Simplify the assembler, format guard, and freshness check.
- [x] Rebuild `system-prompt.md` and confirm `--check` prints the current-file success line.

## Phase 3: Multi-Harness Builder, Prompt Composer, Agents, Core Docs, .env.example, Living Docs & LLM.txt

### Local TODOs

- [x] Point the harness builder at `system-prompt.md`.
- [x] Unify Prompt Composer fetch behavior and living docs.
- [x] Remove stale automatic, stage, and loop-guard wording from agent specs.
- [x] Align core docs, `.env.example`, `LLM.txt`, and sibling README/DECISIONS files.
- [x] Rebuild all 8 harnesses and validate the plugin check.

## Phase 4: Test Suite Alignment, Full Verification & Compact QA Transition

### Local TODOs

- [x] Align surviving tests to the single prompt and `manual | relay` contract.
- [x] Run every bash-phase verification command and record evidence.
- [x] Check satisfied boxes, lint the task file, and transition to QA with the compact review pack.

## Execution Log & Reasoning

### Step 3 caller audit

Validation passed. The approved XML stays inside repository tooling and docs. Hard exclusions were left untouched. Living docs were read before edits in `prompts/`, `prompts/fragments/`, `scripts/`, `tools/prompt-composer/`, `agents/`, `skill-templates/`, and `tests/`.

Assumption A1: `schedule_tasks` was invoked with `assignments` because the Planner schema names that argument, while the XML used `tasks`. The 2.5h estimate and 2026-12-27 deadline were written by the Planner.

Assumption A2: `.prettierignore` will be aligned with `scripts/format-guard.sh` when the format guard drops retired stage and manual prompt arms, because existing parity tests pin those two lists together.

Version assertions found under `tests/`:

- `tests/test_prompt_sync.py` L56, L496, L851, and L1720 pin `9.106.0`.
- `tests/test_zed_acp.py` L939-943 cite `9.106.0` and reject `9.105.0` / `9.104.2`.
- `tests/test_stage_prompts.py` L523 uses fixture `9.94.1`. L540 reads historical `scripts/release-9.66.0.sh`, which stays unedited.
- `tests/test_web_shell.py` L5530 contains `9.104.2` inside a path-parser fixture, not a prompt version pin.

MODE markers live in 13 fragment and persona files: `02-role.md`, `03-system_context.md`, `05-user_input_processing.md`, `08-agentic_reasoning.md`, `09-hands_protocols.md`, `11-execution_workflow.md`, `13-constraints.md`, `19-initialization.md`, `20-communication_examples.md`, and personas `code-reviewer.md`, `software-architect.md`, `senior-programmer.md`, `qa-engineer.md`.

Assembler `assemble()` at `scripts/prompt-build/assemble_system_prompt.py` L921 still accepts `stage_manifest_path` and `mode="automatic"`. CLI flags `--mode` and `--stages` remain. `scripts/format-guard.sh` L40 and L55 still name `build/stage-prompts/` and harness `system-prompt.manual.md`. `tools/prompt-composer/index.html` L90-98 still offers an automatic selector, and L454-459 still expose dual GitHub raw URLs. Builder `scripts/build_antigravity_plugin.py` L45 still loads `system-prompt.manual.md`. `split_system_prompt.py` L537 and L675 still mention `stage-manifest.json`.

RED test `test_unified_system_prompt_retires_dual_mode_and_stages` was appended to `tests/test_prompt_sync.py` before production edits.

### Phase 2 and Phase 3

Phase 2 landed on disk: version `10.0.0`, unified fragments, retired manual prompt and stage artifacts, simplified assembler, and `--check` printed `check: system-prompt.md is current`.

Phase 3 landed: harness builder reads `system-prompt.md`, Prompt Composer fetches one URL, executor and discovery name Relay Mode, core docs and `.env.example` describe `manual | relay`, `LLM.txt` cites `10.0.0` and Path B cleanup, and living README/DECISIONS files were updated. Historical ADR bodies were left unchanged.

Assumption A3: harness `--check` still reports 248 generated files after the prompt-copy rename, so `LLM.txt` keeps that count.

`python3 scripts/build_antigravity_plugin.py --check` exited 0 with `plugin (all): in sync (248 generated files, 8 harnesses)`. `agy plugin validate --strict harnesses/cognitive-lead-agy` passed.

### Phase 4

Surviving tests now pin `system-prompt.md` at `10.0.0`, `manual | relay`, the single-URL Prompt Composer, and absence of the manual twin and stage artifacts. Relay chaining, human-gate idle, rtk, OpenUI, and fail-closed `automatic` coverage stayed.

Assumption A4: the Manager-Facing Concision Contract lived only in the retired automatic MODE block of `13-constraints.md`. It was restored without MODE tags so the unified prompt still carries the pinned Hands/Brain concision body beside the Executive Technical Output Contract.

Assumption A5: `skill-templates/brain-orchestration/SKILL.md` still described stage-manifest routing and a live `automatic` mode. The portable skill was aligned to the unified prompt and `manual | relay`, then harnesses were rebuilt. ADR-015 records that living-doc change.

Assumption A6: Step 8 again carries the Hands-chat authorization sentence and the closure-sequence ban on reopening QA, because surviving tests still require those guards.

Blocker B1: the required MODE scan still matches historical quotations in `prompts/DECISIONS.md` and `prompts/fragments/DECISIONS.md`. Rewriting those ADR bodies is forbidden.

Decision D1: Manager replied `select what you prefer and continue`. Hands keeps the two historical ADR quotations unchanged. Living prompt sources are the MODE-tag scan target. Fresh living-source scan printed `LIVING_MODE_TAGS_ABSENT`. Official Gate 8 still prints the two ADR matches and still exits 0 because bash `set -e` does not fail on a failed `! grep`. QA continues on that authorized resolution. Historical ADR bodies were not rewritten.

Fresh verification after D1: Gates 1-7 and 9-12 exited 0. Gate 8 printed `UNIFIED_PROMPT_INVARIANTS_OK`. Targeted suite `199 passed`. Full suite `962 passed`. Hybrid graph `11 passed`. Exclusions stayed clean. `tasks/qa/` held 0 tasks.

- QA Verdict: `VERDICT: QA_PASSED` (all 12 verification gates exited 0; 199 targeted tests, 962 full collecting-interpreter tests, and 11 isolated `tests/test_hybrid_graph.py` tests passed for 973/973 total).
- Code Review Verdict: `PO_REVIEW_PENDING` (zero blockers, zero should-fix issues, 3 non-blocking cosmetic `[NIT]` items).
- Manager Closure Approval: `Approved for closure` (recorded in Brain ACP Chat at `2026-12-27T19:10:21Z`, delivered via provenance-locked Relay closure inbox pointer).
- Full-suite closure gate: recorded GREEN (`962 + 11 = 973` passed, exit 0) with zero repository code edits after `QA_PASSED`. `AGENTS.md` and `docs/conventions.md` define no extra closure-only full-suite command.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `debe996cd36258f7aabc1f8300de45ebfee97c11`
<!-- END_GIT_DIFF -->
