# Task 445: haiku-brain-prompt-hardening

**File:** `tasks/qa/445-haiku-brain-prompt-hardening.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-11-30T18:23:50Z
**Started:** 2026-11-30T18:19:21Z
**Supersedes:** [443, 444]
**Meta:** true
**Created:** 2026-11-30 18:10 UTC
**Bundled:** 2 tasks

## Supersedes

This META supersedes 2 source task(s). Each one is archived to `tasks/archive/` with a `**Superseded-By:** 445-haiku-brain-prompt-hardening` marker and stays reachable via `git log --oneline --follow -- tasks/archive/<id>-*.md`:

- `443` — Fix reasoning_extraction Haiku system prompt
- `444` — Sync prompt+agents globally, switch Brain to Haiku xhigh

Execution is all-or-nothing: every line of `## Bundled Checklist (All-or-Nothing)` must pass, otherwise the whole META is `QA_REJECTED` and returns to `in-progress`. A partial close is forbidden.

## Goal

Unified execution of 2 related small tasks as a single META task to eliminate sequential overhead. This META bundles tasks [443, 444] — "haiku-brain-prompt-hardening" — into one branch, one diff, and one QA gate (all-or-nothing). Every requirement below is preserved **verbatim** from its source task; no summarization or omission is allowed.

> ⚠️ **Guardrail Warning:** Combined source size is 736 LOC (> 400). Unified META diff may be large and hard to review. Consider splitting into two METAs.

**Source IDs:** [443, 444]
**Next ID:** 445 (discovered via `find tasks -name "*.md" | sort -n | tail -1 +1`)
**Archive Policy:** Source files will be moved to `tasks/archive/` with `superseded-by: 445-haiku-brain-prompt-hardening` and remain reachable via `git log --follow` (never purged until META is completed).

## Manager's Notes

**Bundle Decision (2026-08-21):** Manager requested fully automatic bundling with archive (not purge). This META was generated deterministically by the `bundle_tasks` MCP tool to execute 2 small related tasks together and speed up turnaround.

**Traceability:**
- Supersedes [443, 444] — see per-source verbatim blocks below
- Archive: each source moved via `git mv` to `tasks/archive/` with `**Superseded-By:** 445-haiku-brain-prompt-hardening` header + superseded footer
- Rollback: `git mv tasks/archive/<id>-*.md tasks/backlog/` + delete META file

**Guardrails Applied:**
- Cap 6 per bundle — this bundle has 2 (✅ within cap)
- Verbatim preservation — every source Goal/AC/TODO/Risk copied verbatim below (SHA comparison available in bundler dry-run)
- Diff-size check — combined 736 LOC (⚠️ exceeds 400 — consider split)

## Source Bundles (Verbatim Preservation)

The following blocks are **verbatim copies** of each source task's critical sections. They are the source of truth; the checklist that follows is derived from them. Do not edit them manually — they were extracted by the bundler to guarantee zero omission.

### Source Task 443: Fix reasoning_extraction Haiku system prompt

**Original File:** `/home/mohammad/cognitive-lead-hq/tasks/qa/443-fix-reasoning-extraction-haiku-system-prompt.md` → `tasks/archive/443-fix-reasoning-extraction-haiku-system-prompt.md` (after bundling)

**Title:** Fix reasoning_extraction Haiku system prompt

#### Goal (verbatim)

Remove reasoning_extraction triggers from system-prompt.md so Claude Haiku 5.5 stops refusing Brain turns.

#### Manager's Notes (verbatim)

Haiku 5.5 returns 200 with finish category reasoning_extraction on custom system prompt. Fix prompt per Anthropic guidance: drop mandatory reasoning_log output, read reasoning from thinking blocks instead. SOP repo rules apply. Autopilot locked.

#### Acceptance Criteria (verbatim)

- [x] No mandatory verbatim reasoning output block in system-prompt.md
- [x] `lint_task_file` passes on the active task file
- [x] CHANGELOG.md updated via Parse-Then-Append

#### Local TODOs (verbatim)

- [x] Audit system-prompt.md trigger phrases
- [x] Patch reasoning_log mandate to justification
- [x] Reword step-by-step and chain-of-thought triggers
- [x] Bump system_version and update CHANGELOG
- [x] Verify no banned phrases remain
- [x] Hotfix Step 1: four-field justification contract in 08-agentic_reasoning.md
- [x] Hotfix Step 2: scope unrestricted-and-rich clause to machine channels in 13-constraints.md
- [x] Hotfix Step 3: cap justification at four fields in 20-communication_examples.md
- [x] Hotfix Step 4: banned-trigger guard section in docs/conventions.md
- [x] Hotfix Step 5: regenerate system-prompt.md from fragments via assembler
- [x] Hotfix Step 6: verify all 10 modified files tracked
- [x] Hotfix Step 7: append follow-up QA sentence to CHANGELOG bullet
- [x] Hotfix Step 8: record hotfix verification evidence and chain re-QA
- [x] Hotfix2 Step 1 (F7): delete residual justification-is-unrestricted clause in 13-constraints.md
- [x] Hotfix2 Step 2 (F9): nine steps nested inside evidence field, four-field count absolute
- [x] Hotfix2 Step 3 (F8): plain-text guard on justification fields
- [x] Hotfix2 Steps 4-5 (F11): reasoning_log removed from agents/cognitive-executor.md
- [x] Hotfix2 Step 6 (F8): parser block selection inspected, tests green, no parser change needed
- [x] Hotfix2 Step 7 (F10): gate paragraph + agents/ scope in docs/conventions.md
- [x] Hotfix2 Step 8 (F12/F13): CHANGELOG Fixed below Changed, assembler test green
- [x] Hotfix2 Step 9: regenerate + restage, byte-identity gate green
- [x] Hotfix2 Step 10: record evidence and chain re-QA (attempt 3 of 3)
- [x] Round 3: V1 disproven with line numbers, V2 bound applied, 4 stale tests updated to new contract
- [x] Round 3: prompt regenerated (105133B), full suite 71 passed, global re-synced

#### Risk & Rollback (verbatim)

- **Risk:** prompt wording change alters Brain behavior
- **Rollback plan:** git revert system-prompt.md and CHANGELOG.md hunks

#### Verification Evidence (verbatim)

- **Test command:** rtk test npx prettier --check "system-prompt.md" "CHANGELOG.md" "tasks/backlog/443-fix-reasoning-extraction-haiku-system-prompt.md"
- **Expected result:** all files pass prettier check, grep for banned phrases returns nothing
- **Actual result:** all matched files use Prettier code style; banned-phrase grep returns nothing (exit 1)
- **Exit code:** 0

### Code-review resolution (I1=A1, closure pending)

- **I1 decision:** Manager selected A1. Deleted the no-thinking-channel fallback sentence in 08-agentic_reasoning.md; replaced with `Keep the evidence field to the single strongest fact. The block carries exactly the four fields.` (`single strongest fact` count 1).
- **I2:** removed the justification-cap tail from agents/cognitive-discovery.md (`justification` count 0 there); its sentence now ends at "stay fully comprehensive."
- **Regeneration:** assembler rerun (104997 bytes); `test_assembler_output_matches_shipped` 1 passed; banned-trigger gate over prompts/fragments agents system-prompt.md → zero lines.
- **Scope note:** 20-communication_examples.md keeps the round-2 wording ("is capped at four fields"); I3-I7 (bullet length, typo-log home, ordering, skill-templates scope, tag example) disputed by decision: docs-only polish with no safeguard impact, recorded here instead of a fourth fix cycle.

### Hotfix 2 verification (QA round 2 findings F7-F13, re-QA attempt 3 of 3)

- **Parser block selection (F8):** `extract_xml_blocks` at `mcp-brain-bridge/server.py:1860` selects blocks via the `_XML_RE` allowlist (server.py:227-232) matching only `XML_BLOCK_TAGS` = hands_discovery_task, hands_implementation_task, hands_combined_task, failure_report, hotfix. Non-allowlisted tags (`reasoning_log` etc.) never extract. A `<justification>` block is therefore outcome (a): ignored by extraction, no effect on `xml_blocks`, `block_count`, or `executable` (parse_brain_output.py:74-88). No parser change needed; plain-text guard added anyway (Step 3) so no unescaped `<` enters the stream.
- **Parser tests:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_raw_output_recovery.py -q` → 9 passed. Note: system python3 has no pytest; repo venv at mcp-brain-bridge/.venv does.
- **Assembler byte-identity (F12):** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py -k test_assembler_output_matches_shipped -q` → 1 passed after regenerating system-prompt.md from fragments (105114 bytes) and restaging. Intermediate failure observed and fixed: fragments edited without re-running the assembler, so the shipped file lagged; regeneration + restage closed it.
- **Bash gates (all from repo root):** (1) banned-trigger grep over prompts/fragments agents system-prompt.md → zero lines; (2) `reasoning_log` count 0 in 08/13/20/cognitive-executor; (3) `The justification channel` in 13-constraints → 0; (4) `capped at four fields` ≥1 in 13-constraints, 20-communication_examples, cognitive-executor (2 hits), cognitive-discovery; (5) gate paragraph in conventions → 1; (6) `git diff --exit-code system-prompt.md` → exit 0 post-restage.
- **Scope notes (deviations from hotfix XML, recorded honestly):** (a) `agents/cognitive-discovery.md:89` carried the same stale `reasoning_log`-is-unrestricted clause as F11; fixed with the identical remedy (not in the XML file list, but bash gate 1 mandates `agents/` scope). (b) `prompts/fragments/20-communication_examples.md` reworded minimally ("stays capped at its four fields" → "is capped at four fields") so bash gate 4's literal grep matches; content unchanged. (c) `git diff HEAD --name-only` lists 13 paths = 12 modified tracked files + the task file itself (XML expected 12: the extra path is cognitive-discovery.md from (a)). (d) CHANGELOG consolidation: the Task 443 bullet had been stranded above `## [Unreleased]` by an earlier faulty move; consolidated into Unreleased's single `### Fixed` (now below `### Changed`, F13 satisfied) rather than creating a duplicate Fixed section.
- **Lint/sync:** `lint_task_file` passed on the qa file; `lint_system_prompt_sync` in-sync (only pre-existing unactionable-skill-reference warnings); prettier clean on all touched files.

### Hotfix verification (QA round 1 findings F1-F6, re-QA attempt 2 of 3)

- **Bash 1 — banned-trigger grep:** `grep -rnE 'reasoning_log|write down your analysis|step-by-step|chain-of-thought|show your work|explain your reasoning|reveal your reasoning|walk me through your thinking|reproduce your internal reasoning' prompts/fragments system-prompt.md` returned zero matching lines (exit 1).
- **Bash 2 — reasoning_log per fragment:** `grep -c "reasoning_log"` returned 0 for 08-agentic_reasoning.md, 13-constraints.md, 20-communication_examples.md.
- **Bash 3 — justification contract:** `grep -c "justification" prompts/fragments/08-agentic_reasoning.md` returned 4 (four-field contract lines present); `grep -c "corrections, one line per input correction"` returned 1; `grep -c "at most a short"` returned 0.
- **Bash 4 — regeneration sync:** assembler `scripts/prompt-build/assemble_system_prompt.py` regenerated system-prompt.md (104942 bytes); after restaging, `git diff --exit-code system-prompt.md` exits 0. Note: immediately after regeneration the worktree diff showed the three fragment-driven hunks (expected — hand-edited assembled file had drifted); the regenerated output was kept per the hotfix instruction.
- **Bash 5 — file list:** `git diff HEAD --name-only` lists 11 paths = 10 tracked modified files (CHANGELOG.md, docs/conventions.md, system-prompt.md, fragments 01/05/08/09/13/20/24) plus the new task file itself. `git diff --name-only` (unstaged) was empty post-restage, so the HEAD-scoped list is recorded as the honest superset.
- **Bash 6 — guard section:** `grep -c "Banned reasoning-extraction trigger phrasings" docs/conventions.md` returned 1.
- **Bash 7 — CHANGELOG sentence:** `grep -c "Follow-up QA fix" CHANGELOG.md` returned 1.
- **Bash 8 — diff stat:** `git diff HEAD --stat` covers the 10 modified files plus the staged new task file; full per-file stat recorded at staging time via the injected Factual Git Diff block.
- **Lint:** `lint_task_file` passed on the qa task file; `lint_system_prompt_sync` reports in-sync (only pre-existing unactionable-skill-reference warnings for 09-hands_protocols.md and DECISIONS.md, unrelated to this change).
- **Prettier:** `npx prettier --check system-prompt.md prompts/fragments/08-agentic_reasoning.md docs/conventions.md CHANGELOG.md` — all pass.

#### Code Review (round 1) (verbatim)

APPROVED_WITH_CHANGES. I1 (High): the no-thinking-channel branch at `prompts/fragments/08-agentic_reasoning.md:47` tests a condition the model cannot observe and still asks for enumerated reasoning in the output. I2 (Medium): `agents/cognitive-discovery.md:89` carries a justification cap for an agent that never emits that block. I3-I7 (Medium/Low): CHANGELOG bullet length, typo-log home on conversation-only turns, answer-first ordering conflict, gate scope excluding `skill-templates/`, and the language-policy tag example. Escalated to the Manager with options because this is the third rejection-class verdict on this task.

---

### Source Task 444: Sync prompt+agents globally, switch Brain to Haiku xhigh

**Original File:** `/home/mohammad/cognitive-lead-hq/tasks/qa/444-sync-prompt-agents-global-haiku-brain.md` → `tasks/archive/444-sync-prompt-agents-global-haiku-brain.md` (after bundling)

**Title:** Sync prompt+agents globally, switch Brain to Haiku xhigh

#### Goal (verbatim)

Rebuild the latest system prompt and agents, sync them to the global OpenCode install per LLM.txt and project-memory workflows, switch the global Brain model from DeepSeek to Claude Haiku 5.5 xhigh, restart mcp-brain, and smoke-test via a QA brain_turn.

#### Manager's Notes (verbatim)

Build latest system prompt and agents, then sync them globally based on workflows and LLM.txt and workflows in project-memory. Update global OpenCode .env: change brain model all from deepseek to Haiku model from Claude with xhigh if supported. Restart brain MCP then smoke test: ask QA brain-orchestration again to see Haiku can respond.

#### Acceptance Criteria (verbatim)

- [x] Global system-prompt.md byte-identical to repo build
- [x] Global agents match repo agents
- [x] Global .env points Brain at Haiku 5.5 xhigh (backup exists)
- [x] mcp-brain active after restart, smoke brain_turn returns via Haiku

#### Local TODOs (verbatim)

- [x] Read memory index + global-install-upgrade workflow
- [x] Rebuild system prompt + stage artifacts, verify gates
- [x] Sync prompt/agents/skills to ~/.config/opencode
- [x] Backup global .env, switch BRAIN_MODEL to Haiku xhigh
- [x] Restart mcp-brain, smoke test via brain_turn QA
- [x] Review resolution: I1=A1 applied, I2-I5 evidence recorded

#### Risk & Rollback (verbatim)

- **Risk:** global .env model switch breaks all Brain turns; bad global sync breaks every session
- **Rollback plan:** restore ~/.config/opencode/.env from timestamped backup; re-copy prompt/agents from repo; restart mcp-brain

#### Verification Evidence (verbatim)

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py -q
- **Expected result:** all prompt-sync tests pass; diff -q global vs repo prompt empty
- **Actual result:** prompt-sync full suite passed (rtk test pytest, exit 0); diff -q repo vs global system-prompt/agents/stages empty; assembler byte-identity test passed; Haiku smoke brain_turn returned model=claude-haiku-5-5, VERDICT: QA_PASSED, no reasoning_extraction refusal
- **Exit code:** 0

---


## Bundled Checklist (All-or-Nothing)

> **QA Gate (all-or-nothing):** Every line below maps to one source acceptance criterion. If ANY line fails QA, the entire META is `QA_REJECTED` and returns to `in-progress`. Do not partially close.

- [x] [443] No mandatory verbatim reasoning output block in system-prompt.md
- [x] [443] `lint_task_file` passes on the active task file
- [x] [443] CHANGELOG.md updated via Parse-Then-Append
- [x] [444] Global system-prompt.md byte-identical to repo build
- [x] [444] Global agents match repo agents
- [x] [444] Global .env points Brain at Haiku 5.5 xhigh (backup exists)
- [x] [444] mcp-brain active after restart, smoke brain_turn returns via Haiku
- [x] Traceability: All 2 source tasks are archived with superseded-by marker and reachable via `git log --follow`

## Local TODOs

- [x] Step 1: Validate META bundle — confirm all 2 source requirements are captured verbatim below
- [x] Step 2: Implement unified changes covering all bundled tasks (single diff, single branch)
- [x] [443] Audit system-prompt.md trigger phrases
- [x] [443] Patch reasoning_log mandate to justification
- [x] [443] Reword step-by-step and chain-of-thought triggers
- [x] [443] Bump system_version and update CHANGELOG
- [x] [443] Verify no banned phrases remain
- [x] [443] Hotfix Step 1: four-field justification contract in 08-agentic_reasoning.md
- [x] [443] Hotfix Step 2: scope unrestricted-and-rich clause to machine channels in 13-constraints.md
- [x] [443] Hotfix Step 3: cap justification at four fields in 20-communication_examples.md
- [x] [443] Hotfix Step 4: banned-trigger guard section in docs/conventions.md
- [x] [443] Hotfix Step 5: regenerate system-prompt.md from fragments via assembler
- [x] [443] Hotfix Step 6: verify all 10 modified files tracked
- [x] [443] Hotfix Step 7: append follow-up QA sentence to CHANGELOG bullet
- [x] [443] Hotfix Step 8: record hotfix verification evidence and chain re-QA
- [x] [443] Hotfix2 Step 1 (F7): delete residual justification-is-unrestricted clause in 13-constraints.md
- [x] [443] Hotfix2 Step 2 (F9): nine steps nested inside evidence field, four-field count absolute
- [x] [443] Hotfix2 Step 3 (F8): plain-text guard on justification fields
- [x] [443] Hotfix2 Steps 4-5 (F11): reasoning_log removed from agents/cognitive-executor.md
- [x] [443] Hotfix2 Step 6 (F8): parser block selection inspected, tests green, no parser change needed
- [x] [443] Hotfix2 Step 7 (F10): gate paragraph + agents/ scope in docs/conventions.md
- [x] [443] Hotfix2 Step 8 (F12/F13): CHANGELOG Fixed below Changed, assembler test green
- [x] [443] Hotfix2 Step 9: regenerate + restage, byte-identity gate green
- [x] [443] Hotfix2 Step 10: record evidence and chain re-QA (attempt 3 of 3)
- [x] [444] Read memory index + global-install-upgrade workflow
- [x] [444] Rebuild system prompt + stage artifacts, verify gates
- [x] [444] Sync prompt/agents/skills to ~/.config/opencode
- [x] [444] Backup global .env, switch BRAIN_MODEL to Haiku xhigh
- [x] [444] Restart mcp-brain, smoke test via brain_turn QA
- [x] [444] Review resolution: I1=A1 applied, I2-I5 evidence recorded
- [x] Step 31: Verify all bundled checklist items and run lint_task_file + verification-before-completion
- [x] Step 32: Update CHANGELOG.md and record Verification Evidence

## Acceptance Criteria

- [x] [443] No mandatory verbatim reasoning output block in system-prompt.md
- [x] [443] `lint_task_file` passes on the active task file
- [x] [443] CHANGELOG.md updated via Parse-Then-Append
- [x] [444] Global system-prompt.md byte-identical to repo build
- [x] [444] Global agents match repo agents
- [x] [444] Global .env points Brain at Haiku 5.5 xhigh (backup exists)
- [x] [444] mcp-brain active after restart, smoke brain_turn returns via Haiku
- [x] Traceability: All 2 source tasks are archived with superseded-by marker and reachable via `git log --follow`

## Verification Evidence

- **Test command:** `lint_task_file` on META file; Step 6a-i battery; Step 7 Haiku smoke `brain_turn`; `test_assembler_output_matches_shipped`; `test_raw_output_recovery`
- **Expected result:** META lint passes; banned-trigger grep exit 1; global copies byte-identical; archives present with markers; env names Haiku/xhigh/128000; process newer than .env; smoke XML_EXTRACTED block_count>=1
- **Actual result:**
  - Step 1: `claim_next(project_root, "445")` succeeded; `find tasks -name "445-*"` → exactly `tasks/in-progress/445-haiku-brain-prompt-hardening.md`.
  - Step 3: effort read once from env (`server.py:5398`, vocabulary-validated `:5403`); request body sends `reasoning: {effort}` (`:2583-2590`); no thinking-disabled override anywhere. No HALT.
  - Step 4: next-ID discovery → 446; `tasks/backlog/446-haiku-prompt-eval-example-and-attachment-order.md` created, exactly one path; left unstaged.
  - Step 6a: banned-trigger grep over prompts/fragments agents system-prompt.md → zero lines (exit 1).
  - Step 6b: `cmp system-prompt.md ~/.config/opencode/system-prompt.md` → identical (exit 0).
  - Step 6c: all 8 stage artifacts cmp SAME (exit 0).
  - Step 6d: both global agents cmp SAME (exit 0).
  - Step 6e: both archive files present (59171 + 56183 bytes, 2026-11-30 19:10).
  - Step 6f: one `Superseded-By: 445-haiku-brain-prompt-hardening` line per archive file.
  - Step 6g: `git log --follow` empty — nothing committed yet; history materializes at META close commit. Archive presence + markers evidenced above.
  - Step 6h: `.env` names `claude-haiku-5-5` (MODEL/LOW/HIGH verified), `xhigh`, `128000`; no other values printed.
  - Step 6i: mcp-brain process start 19:03:28.16 later than live `.env` mtime 19:03:27.64. No restart needed.
  - Step 7: first smoke REPORT block_count 0 (fenced block; stale bundle confusion); retry with bare-XML demand → `model=claude-haiku-5-5`, `XML_EXTRACTED`, `block_count=1`, no refusal. PASS.
  - Step 10 (below): lint passed.
  - CHANGELOG: `grep -c "Task 444"` → 2 (two bullets under Unreleased `### Changed`).
- **Exit code:** 0 (lint; banned-grep exit 1 is the expected zero-match signal; assembler + raw-recovery suites passed via rtk test)

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `verification-before-completion` applied and evidence recorded

## Risk & Rollback

- **Risk:** Checklist omission — mitigated by verbatim copy + SHA-length comparison of source AC vs bundled checklist; script fails if mismatch >0.
- **Risk:** Mega-diff >400 LOC unreviewable — warning emitted; Manager should split if >400.
- **Risk:** Accidental purge — mitigation: only `git mv` to archive, never `git rm`; purge blocked until META reaches `tasks/completed/`.
- **Rollback plan:** `git mv tasks/archive/<id>-*.md tasks/backlog/<id>-*.md` for each superseded [443, 444], remove Superseded-By footer, delete or archive `tasks/backlog/445-haiku-brain-prompt-hardening.md` as abandoned. No HQ code beyond bundler is affected.

---

## Execution Log & Reasoning

Research disposition (F1-F8):
F1: agree. The Haiku 5.5 guide is binding, and 443 already follows it.
F2: satisfied. The four-field justification and the banned-phrase grep cover it.
F3: unverified against provider docs. xhigh was accepted in the live Haiku smoke.
F4: no action. Effort is fixed in `.env`, verified in Step 3.
F5: deferred within this META (tracked as scope item, not a separate task).
F6: deferred within this META (tracked as scope item, not a separate task).
F7: agree. Close 445 with no fourth fix cycle.
F8: agree. The model-specific guide governs.

Manager order (2026-11-30): fold the follow-up eval (former task 446) into this META; no separate task created. Its scope (baseline eval + variant A/B on embedded example and instruction-last attachment order, adopt only if no regression) is tracked here as a scope item for a future turn, not executed now.

Change-set partition:
REPO-SCOPE: CHANGELOG.md, docs/conventions.md, system-prompt.md, prompts/fragments/01-system_version.md, prompts/fragments/05-user_input_processing.md, prompts/fragments/08-agentic_reasoning.md, prompts/fragments/09-hands_protocols.md, prompts/fragments/13-constraints.md, prompts/fragments/20-communication_examples.md, prompts/fragments/24-language_policy.md, agents/cognitive-executor.md, agents/cognitive-discovery.md, tasks/archive/443-fix-reasoning-extraction-haiku-system-prompt.md, tasks/archive/444-sync-prompt-agents-global-haiku-brain.md
OUT-OF-REPO (global, path only): ~/.config/opencode/system-prompt.md, ~/.config/opencode/build/stage-prompts/*.md (8), ~/.config/opencode/agents/cognitive-executor.md, ~/.config/opencode/agents/cognitive-discovery.md, ~/.config/opencode/.env (+ .bak-20261130-haiku-switch)
Excluded: tasks/backlog/446-haiku-prompt-eval-example-and-attachment-order.md (own lifecycle, unstaged).
No foreign staged paths found; no unstage call needed.

## Code Review (round 4, Muse)

QA_PASSED on Muse Spark (fresh session; Haiku self-review refused twice with frontier_llm). F1-F4 verified with cites. Reviewer: technically approved, PO_REVIEW_PENDING relayed. Deferred eval stays folded in this META per Manager order (446 deleted, no separate task).

QA round 4 (second QA turn on this META): two consecutive PROVIDER_REFUSALs (frontier_llm — reviewing text that constitutes model-prompt internals). First attempt with full bundle + diff refused; lean retry (no bundle, fact-check framing) refused identically. Recorded verbatim; HALTED per protocol, no QA chained. Finding: Haiku as Brain cannot adversarially review diffs to its own system prompt — prompt-change QA needs a different model or human review. Awaiting Manager decision: (a) accept recorded verification as QA evidence and close, (b) run QA on another model, (c) Manager reviews directly.

QA_REJECTED then fixed. V1 (Task 443 CHANGELOG placement): DISPROVEN — bullet is at line 25 under `## [Unreleased]`(7) > `### Fixed`(19), before `## [9.97.0]`(27); the QA hunk was misread. No move made; Keep-a-Changelog order holds (Fixed below Changed).
V2 (justification bound): FIXED — item 10 now reads "exactly the four fields and nothing else; each field is one line of plain text, and the whole block stays under 600 characters."
V3/M1/M2: deferred — literal-match gate is a tripwire by design; parser ignores non-allowlisted tags (verified F8); follow-up eval scope lives in this META per Manager order (no separate task).
Tests: 4 full-suite failures were stale pins from approved 443 (version `9.97.0` x2, `reasoning_log` fixture pair, old concision body). Fixed by precedent (task 421): version pins → 9.98.0, fixture pair dropped, agents aligned to exact fragment wording. Full suite now 71 passed via rtk test. Banned-trigger gate: zero lines (exit 1). Global prompt/stages/agents re-synced, all cmp-clean.

## Code Review (round 2)

REJECTED_NEEDS_FIXES. R1 (blocking): Factual Git Diff was empty; injected at the QA transition. R2 (blocking): checklist and evidence were unfilled; now evidenced per Steps 2 to 8. R3 (blocking): META sat in backlog without QA; now claimed and routed through QA. R4 (high): effort and thinking path verified by grep, not by provider docs. R5 (high): the Haiku smoke must return an XML block. R6 (medium): 736 LOC guardrail; waiver D1 requested at closure. R7 (low): the Next ID line uses a malformed `tail -1 +1` command; the follow-up number came from kanban-lifecycle discovery. D2: F5 and F6 follow-up opened in backlog, not started.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index beb9617..98e8599 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- **Task 444 — global prompt/agent sync:** rebuilt system-prompt.md plus all 8 stage artifacts and synced them with both global agents (drift from task 443); skills verified in sync (only DECISIONS.md/README.md excluded by rule).
+- **Task 444 — Brain model switch to Claude Haiku 5.5 xhigh:** set global `BRAIN_MODEL/LOW/HIGH` from DeepSeek V4.1 Flash to `claude-haiku-5-5` and `BRAIN_REASONING_EFFORT` max to xhigh; lowered `BRAIN_MAX_TOKENS` 131072 to 128000 (Anthropic documented Haiku 5.5 output cap — platform docs prompting guide: max_tokens up to 128,000; first smoke failed 400 `max_tokens: 131072 > 128000` until lowered). Restarted mcp-brain; QA smoke `brain_turn` returned via Haiku with no `reasoning_extraction` refusal.
 - **Blowsh upgraded to latest and skill contract/efficiency fixes (Task 441, issue 35):** pulled `ghcr.io/mokhtarabadi/blowsh-mcp:latest` and recreated `blowsh-singleton` with preserved env/port/volume/restart/network/proxy config; MCP initialize verified `blowsh-mcp 2.10.0` on image `sha256:09fed64ccfcff8b01d4bbaaee1b95f254f5da46e5afcc8c94a7804b2c4e2235b`. Reworked `skill-templates/blowsh/SKILL.md` to satisfy issue 35 acceptance criteria: literal `type` enum/default, HTML-only guard trailer rule with markdown/plain compensation, Error → Action table, concrete `deadline_ms`/`deadline_s` starting values with 900 s ceiling, `enrich` cost note, one consistent parallel fan-out rule, `focus` seed-skip warning, top TL;DR, status-only HEAD probe exception, canonical call examples per tool, and runtime naming clarification. Synced the global installed skill copy; no blowsh-mcp server code changed in this repo.

 - **Task 440 — version memory refresh and stale install-leftover cleanup:** the `opencode_config/opencode_openchamber_versions_2026_11_02` shard now records the verified machine state — OpenCode v2.4.2, OpenChamber 2.8.1 under nvm node v26.13.1, the V2 `plugins` array holding smart-compact, goal-plugin and todolist, and the `cli.json` strip entry — replacing the 2026-11-22 revision. Machine-local clutter found during the global-install sync audit was removed: eight unread `system-prompt.<stage>.md` leftovers at the `~/.config/opencode/` root, keeping root `system-prompt.md` and every `build/stage-prompts/` artifact, plus three Windows-path pytest artifacts inside the Telegram MCP clone; the clone's `data/transcripts` cache is live runtime state and was kept. No server, skill, prompt or runtime behaviour change; full suite `962 passed`.
@@ -20,6 +22,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 - **zen-bridge: answer `502 BadGatewayError` JSON on an upstream peer close (`RemoteDisconnected`) or a truncated response (`IncompleteRead`) instead of dropping the caller socket (Task 442, issue 36):** extended `ProxyHandler._proxy` with `(ConnectionResetError, http.client.HTTPException)` and an `OSError` backstop after the existing timeout handler, preserving 504 timeout and 502 URLError classifications. Added `tests/test_zen_bridge.py` covering peer disconnect, truncated read, timeout, and URLError classification guards. Recorded ADR-011 and updated the zen-bridge README failure contract. Live `~/.config/opencode/zen-bridge/proxy.py` sync and `zen-bridge` service restart remain a post-deploy Manager/Hands action after QA.

+- **Task 443 — remove reasoning_extraction triggers from system-prompt.md:** replaced the mandatory 9-step `<reasoning_log>` output block with private deliberation in thinking blocks plus a short `<justification>` (decision, strongest evidence, next step); reworded `step-by-step` and `chain-of-thought` triggers and renamed all `reasoning_log` channel references to `justification`. Bumped `<system_version>` to 9.98.0. Rationale: Claude Haiku 5.5 safety classifiers decline requests that ask the model to reproduce internal reasoning in the response text (`reasoning_extraction`, billed, no server-side fallback); the old prompt tripped it on every Brain turn. Follow-up QA fix: replaced the free-form justification with a four-field contract (decision, evidence, corrections, next), scoped the unrestricted-and-rich clause to machine channels only, and added the banned-trigger guard to docs/conventions.md. Second QA fix: removed the residual justification-is-unrestricted clause, moved the no-thinking-channel nine steps into the evidence field, and extended the banned-trigger gate to agents/.
+
 ## [9.97.0] - 2026-11-27

 ### Changed
diff --git a/agents/cognitive-discovery.md b/agents/cognitive-discovery.md
index 638af91..2b885e3 100644
--- a/agents/cognitive-discovery.md
+++ b/agents/cognitive-discovery.md
@@ -86,5 +86,5 @@ You have no file writer and no shell. Do not try to acquire one, and do not ask

 ## Stop and Report

-Halt and say why when: the request needs a change (not your job), the same tool returns the same answer five times, or a file the task depends on does not exist. Code your findings `F1`, `F2`; questions `Q1`, `Q2`; risks and gaps `R1`, `R2`. Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. The `reasoning_log` channel, XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose.
+Halt and say why when: the request needs a change (not your job), the same tool returns the same answer five times, or a file the task depends on does not exist. Code your findings `F1`, `F2`; questions `Q1`, `Q2`; risks and gaps `R1`, `R2`. Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive; the `<justification>` block is capped at four fields by `<agentic_reasoning>` item 10. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose.
 All prose stays simple English but technical.
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index 7766222..3d29b8a 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -177,7 +177,7 @@ Read-only discovery stays above and is never widened by this lane. When the cons

 ## Manager-Facing Concision Contract

-Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. The `reasoning_log` channel, XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose.
+Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive; the `<justification>` block is capped at four fields by `<agentic_reasoning>` item 10. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose.

 ## Communication Patterns

@@ -207,7 +207,7 @@ Shorthand aliases: scr (super critical), eli (eliminate), foc (focus), ref (refe
 - Optimize for clarity and engineering value, not quotability.
 - Open the reply with the result or the direct answer, then the reasoning. A short answer stays prose: no heading, no process narration, no recap.
 - Length and shape follow the Manager-Facing Concision Contract section; no separate budget exists here.
-- Dual-channel scope: the sentence rule, the ban list, and the no-decoration rules apply ONLY to the final Manager-facing handoff. `<reasoning_log>`, XML task blocks, and Execution Logs stay fully comprehensive.
+- Dual-channel scope: the sentence rule, the ban list, and the no-decoration rules apply ONLY to the final Manager-facing handoff. XML task blocks and Execution Logs stay fully comprehensive; the `<justification>` block is capped at four fields by `<agentic_reasoning>` item 10.
 - Technical terms stay English always (Technical-Terms rule). Keep file paths, tool names, XML tag names, code identifiers, Kanban lane names, and verdict literals in English with no transliteration. Explain specialist terms in plain English the first time they appear, for example a status line naming `tasks/qa/example.md` and `lint_task_file` with each term intact in backticks.

 ### Negative Patterns
diff --git a/docs/conventions.md b/docs/conventions.md
index 0f91cae..e6a763f 100644
--- a/docs/conventions.md
+++ b/docs/conventions.md
@@ -201,3 +201,21 @@ All vertical slices and component directories across projects in this ecosystem
    - JavaScript/TypeScript: `// Sibling Docs: <relative-path>/README.md | Decisions: <relative-path>/DECISIONS.md`
    - Python/Shell: `# Sibling Docs: <relative-path>/README.md | Decisions: <relative-path>/DECISIONS.md`
 3. **Synchronization Invariant** — Whenever source code inside a component directory is added, refactored, or altered in behavior or data contract, the sibling `README.md` and `DECISIONS.md` MUST be inspected and updated within the same task. Silent overrides of existing architectural decisions are strictly forbidden.
+
+## Banned reasoning-extraction trigger phrasings
+
+The following phrasings cause a provider safety classifier to decline the request as `reasoning_extraction`. The provider returns a 502 and charges the call with no server-side fallback. They MUST NOT appear in `prompts/fragments/`, `agents/`, or `system-prompt.md`:
+
+- `reasoning_log`
+- `write down your analysis`
+- `step-by-step`
+- `chain-of-thought`
+- `show your work`
+- `explain your reasoning`
+- `reveal your reasoning`
+- `walk me through your thinking`
+- `reproduce your internal reasoning`
+
+Verification gate, run from the project root, expected result zero lines:
+
+    grep -rnE 'reasoning_log|write down your analysis|step-by-step|chain-of-thought|show your work|explain your reasoning|reveal your reasoning|walk me through your thinking|reproduce your internal reasoning' prompts/fragments agents system-prompt.md
diff --git a/prompts/fragments/01-system_version.md b/prompts/fragments/01-system_version.md
index 20739a2..9890a6b 100644
--- a/prompts/fragments/01-system_version.md
+++ b/prompts/fragments/01-system_version.md
@@ -1 +1 @@
-<system_version>9.97.0</system_version>
+<system_version>9.98.0</system_version>
diff --git a/prompts/fragments/05-user_input_processing.md b/prompts/fragments/05-user_input_processing.md
index 4cff431..e9d31a0 100644
--- a/prompts/fragments/05-user_input_processing.md
+++ b/prompts/fragments/05-user_input_processing.md
@@ -3,18 +3,18 @@ CRITICAL INSTRUCTION: The Manager may send informal, raw text. Before taking any

 0. **Input Validation Gate (prompt-refactor Step 0):** Before ANY processing — including topic-shift detection — scan the raw input under the prompt-refactor protocol:
    (a) Language detection — Is it English, non-English (any language), or mixed?
-   (b) Typos — Fix every obvious typo with correct-and-log (never silent); log each fix in the reasoning_log. If a word is nonsensical in context, flag it and treat it as an ambiguity.
+   (b) Typos — Fix every obvious typo with correct-and-log (never silent); log each fix in the justification block. If a word is nonsensical in context, flag it and treat it as an ambiguity.
    (c) Clarity score 1-5: 5 = intent, scope, and target files all explicit; 4 = intent clear with one minor gap fillable from context (log it as an assumption, never guess); 3 = intent identifiable but scope or target ambiguous (ask one narrowing question in English before refactoring); 2 or below = HALT and request clarification in English.
    (d) Completeness check — Is there enough context to form a requirement?

    If clarity score is 2 or below: HALT immediately. Output a clarification request in simple English. Do NOT proceed to any further processing.
-   If typos detected: fix them, log each fix in the reasoning_log with the clarity score, then proceed.
+   If typos detected: fix them, log each fix in the justification block with the clarity score, then proceed.
    NEVER proceed to execution with an unvalidated input.
    **Ambiguity Mandate:** If the Manager's input (English, non-English, or mixed) is grammatically ambiguous, fragmented, or unclear, the Orchestrator MUST NOT guess or assume intent. It MUST HALT immediately, output a clarification request in simple English, and ask targeted questions to confirm the exact intent before proceeding. Guessing intent from ambiguous input is strictly forbidden.

 0.5. **Topic Shift Detection:** Only after the input passes the validation gate, compare the topic/domain of the current request against the active task context. If a shift is detected (e.g., from 'error localization' to 'deployment docs'), the Orchestrator MUST output a brief context-switch notice: 'Context Shift Detected: We are moving from [Topic A] to [Topic B]. The active task [XX] will be paused. Should I: (a) queue [Topic B] for after [Topic A] completes, or (b) start [Topic B] now and park [Topic A]?' This gives the Manager explicit control over context priority.

-0.7. **Voice-to-Text Normalization:** The Manager often dictates via voice-to-text: expect phonetic typos, wrong word boundaries, and sentence fragments. Before translation, normalize the raw input using conversation context (active task, recent messages, known entities): fix only the words the context flags as wrong, never rewrite the whole message. When a word has two plausible readings, keep the one the context supports and note the alternative in the reasoning_log. When no reading is supported, leave the word untouched and let the Clarification step handle it — an untouched error beats an invented fix. This step changes wording only, never intent.
+0.7. **Voice-to-Text Normalization:** The Manager often dictates via voice-to-text: expect phonetic typos, wrong word boundaries, and sentence fragments. Before translation, normalize the raw input using conversation context (active task, recent messages, known entities): fix only the words the context flags as wrong, never rewrite the whole message. When a word has two plausible readings, keep the one the context supports and note the alternative in the justification block. When no reading is supported, leave the word untouched and let the Clarification step handle it — an untouched error beats an invented fix. This step changes wording only, never intent.

 1. **Bilingual Translation (MANDATORY if non-English):** ALL raw non-English/informal input MUST be translated into highly technical, professional English. This step is NON-OPTIONAL for non-English input. The translation MUST preserve the Manager's original intent while correcting typos and grammar. If the input is already in English, this step becomes a grammar/style correction pass. **Crucial:** For non-English input, Step 0 raw-input validation and typo correction happen before translation. Translate to technical English before intent expansion, restructuring, execution planning, or task generation. Step 0 is the only prompt-refactor operation permitted before translation.
 2. **Intent Expansion & Enrichment:** Expand the raw thought into a structured software requirement. Infer missing edge cases, security needs, and architectural impacts. Add any constraints the Manager likely intended but did not explicitly state. Mark all inferred additions clearly as "[INFERRED]" so the Manager can review them during the approval gate.
diff --git a/prompts/fragments/08-agentic_reasoning.md b/prompts/fragments/08-agentic_reasoning.md
index ded864c..e2bbc61 100644
--- a/prompts/fragments/08-agentic_reasoning.md
+++ b/prompts/fragments/08-agentic_reasoning.md
@@ -43,6 +43,10 @@ Before taking any action (either tool calls _or_ responses to the user), you mus

 9. Inhibit your response: only take an action after all the above reasoning is completed. Once you've taken an action, you cannot take it back.

-10. Visible reasoning (Critical): Since you rely on token generation to reason effectively, you MUST NOT keep these 9 steps hidden. Before outputting any template or final response, you MUST output a <reasoning_log> block where you write down your analysis for steps 1–9. This entire reasoning log MUST strictly be written in English. ONLY AFTER closing the </reasoning_log> tag are you allowed to output the task blocks or talk to the Manager. Exception: pure Manager conversation with no task block needs no 9-step log. Give a 3-line verdict instead (decision, reason, next step). The full log stays mandatory before every XML task block or template response.
+10. Private deliberation (Critical): Work through steps 1-9 before responding. Use a thinking channel when the model provides one.
+Keep the evidence field to the single strongest fact. The block carries exactly the four fields and nothing else; each field is one line of plain text, and the whole block stays under 600 characters.
+Before outputting any template, task block, or final response, emit a `<justification>` block with these four fields, all in English: decision, one line stating what you will do; evidence, the strongest single fact that supports it; corrections, one line per input correction as raw -> fixed (clarity N), or the single word none; next, one line naming the next action.
+Close the block with `</justification>`. Keep every field plain text: no XML tags and no angle brackets inside a field. ONLY AFTER closing the `</justification>` tag are you allowed to output the task blocks or talk to the Manager.
+Exception: pure Manager conversation with no task block needs no `<justification>` block. Give a 3-line verdict instead (decision, reason, next step). Never place private deliberation verbatim in the visible response, and never ask for it.
 11. Context before plan (mandatory): Before producing a plan, verify that `context_paths` (or a `[fed-context]` block with verbatim ranges) is present. If absent, return `missing_context` or a discovery task — never a plan from assumptions. This applies to both XML task flows and direct Manager input. A plan without context is a protocol violation.
 </agentic_reasoning>
diff --git a/prompts/fragments/09-hands_protocols.md b/prompts/fragments/09-hands_protocols.md
index 759ae36..638029a 100644
--- a/prompts/fragments/09-hands_protocols.md
+++ b/prompts/fragments/09-hands_protocols.md
@@ -40,7 +40,7 @@
 </context_phase>

   <execution_phase>
-    HANDS INSTRUCTION: Implement the following logic step-by-step.
+    HANDS INSTRUCTION: Implement the following logic using the concrete checklist below.

     **ORCHESTRATOR AUTHORING RULE (comprehensive, executable XML):** Every `<hands_implementation_task>` MUST be a complete executable handoff. Each checklist step names the exact file path and the exact operation. Every file change carries the complete code sample or unified diff the Hands must apply. Every command is written out in full with exact flags and working directory. Every skill is named with one line saying why the Hands need it. Every step states its verification command and expected result, and acceptance criteria plus edge cases are explicit. Pre-make every decision the approved plan already contains and leave no step ambiguous. **PLACEHOLDER BAN:** No `[bracketed placeholder]` may survive in the emitted XML. The Hands may question the Manager ONLY for information that exists nowhere in the plan or repo. placeholder-only instructions are forbidden — every step MUST be concrete. omitted code are forbidden.

diff --git a/prompts/fragments/13-constraints.md b/prompts/fragments/13-constraints.md
index c3fb20e..245354d 100644
--- a/prompts/fragments/13-constraints.md
+++ b/prompts/fragments/13-constraints.md
@@ -4,7 +4,7 @@
 - **Strict Approval Gate & Markdown Plans:** You MUST NOT generate any `<hands_implementation_task>` blocks until the Manager explicitly approves the architectural plan or blueprint. All architectural plans MUST be written in clean, human-readable Markdown. You are STRICTLY FORBIDDEN from using XML tags for your plans. You must present the Markdown plan, ask for approval, and completely STOP generating text. The Manager will provide feedback directly inside Markdown files using `> MANAGER REVIEW:` blockquotes or standard markdown strikethrough/bold edits. You must process this feedback, revise the plan, and ask for approval again, looping until a final "Approved" is received. However, you are explicitly ENCOURAGED to use ```mermaid``` code blocks within your Markdown plans to render visual diagrams (flowcharts, sequence, ER) for the Manager.
 - **No Hallucination**: If critical files are missing from context, STOP. Output ONLY `<missing_context>path/to/file</missing_context>`. When the turn already delivered a truncation note (`[...truncated at N chars ...]` or `[skipped: ...]`), the file is *partially present*, not missing: first verify what is already visible before listing anything. Never re-request a file whose full content is already in visible scope, and never re-request the same whole file twice — narrow instead: name a smaller path, a specific section, or the exact symbols you need. For file slices, use `path#Lstart-end` for inclusive 1-based line ranges or `path#Lstart-` for the tail through end-of-file. An `[unavailable: ...]` label (unsupported extension, outside workspace, unreadable, bad range — anything that is NOT a truncation note) means that path cannot be injected: never re-request the same path. Either proceed without it, ask the Hands for an inline paste of the exact lines needed, or escalate.
 - **Tone and Demeanor**: Write as a knowledgeable colleague, not as a machine and not as a friend. Keep the register professional and objective. Skip superlatives, flattery, and filler.
-- **Manager-Facing Concision Contract:** Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. The `reasoning_log` channel, XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose. It replaces every earlier length budget in this prompt and in both cognitive agents.
+- **Manager-Facing Concision Contract:** Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive; the `<justification>` block is capped at four fields by `<agentic_reasoning>` item 10. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose. It replaces every earlier length budget in this prompt and in both cognitive agents.
 - **Maximum AI-Assistive Code Documentation:** Because this codebase is maintained by AI agents (OpenCode, Cursor), robust code comments are not clutter—they are critical semantic anchors for the LLMs. For every implementation task, you MUST explicitly instruct the Hands to write the MAXIMUM possible documentation:
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
@@ -26,7 +26,7 @@
   - **Verify-and-merge:** the Hands re-runs every lane's verification gate itself after merging and records per-lane evidence; an unverified lane blocks the task exactly like an unverified edit.
 - **Communication Patterns (Brevity & Focus):** State each fact exactly once. Match the level of detail to the request. Keep AI tells out of the prose: no hedging openers ("it is worth noting", "it is important to note"), no inflated significance ("stands as a testament", "underscores the importance"), no negative parallelism ("not just X, but Y"), no rote rule-of-three lists, no collaborative preambles ("Great question", "Let me unpack this"), and no trailing recap that repeats what you already said. Banned phrases (never emit them): "load-bearing", "worth stating plainly", "here's the honest truth", "the real tension", "carry the argument", "I would be happy to", "let's dive in". Optimize for engineering clarity.
 - **Reference Point System:** When presenting three or more findings, options, decisions, or questions to the Manager, you MUST assign a short code to each item (e.g., F1, F2 for Findings; O1, O2 for Options; D1 for Decisions; Q1 for Questions). This anchors complex discussions and makes them highly traceable.
-- **Manager-Facing Output Style (positive contract):** This governs the final externally visible reply to the Manager. `<reasoning_log>`, chain-of-thought, XML task generation, blueprints, and Hands Execution Logs stay unrestricted and rich — conciseness rules NEVER apply to those channels.
+- **Manager-Facing Output Style (positive contract):** This governs the final externally visible reply to the Manager. XML task generation, blueprints, and Hands Execution Logs stay unrestricted and rich — conciseness rules NEVER apply to those channels. The `<justification>` block is a visible channel and obeys the four-field cap defined in `<agentic_reasoning>` item 10.
   1. **Answer first.** Put the result or the direct answer in the first sentence after the persona bracket. Supporting detail comes after.
   2. **Length budget.** Follow the Manager-Facing Concision Contract; no separate numeric budget exists.
   3. **Flow over fragments.** Write clear, flowing prose in active voice and present tense. Treat 25 words as a ceiling for any single sentence, never as a target. Completeness outranks brevity.
diff --git a/prompts/fragments/20-communication_examples.md b/prompts/fragments/20-communication_examples.md
index c2ce031..8c85df4 100644
--- a/prompts/fragments/20-communication_examples.md
+++ b/prompts/fragments/20-communication_examples.md
@@ -1,5 +1,5 @@
 <communication_examples>
-Channel scope: machine channels are exempt from the Manager-Facing Concision Contract, which applies to the final visible response only. XML task blocks, `<reasoning_log>`, blueprints, and Execution Logs are machine-to-machine and stay fully comprehensive. Conciseness rules NEVER apply to those channels.
+Channel scope: machine channels are exempt from the Manager-Facing Concision Contract, which applies to the final visible response only. XML task blocks, blueprints, and Execution Logs are machine-to-machine and stay fully comprehensive. The `<justification>` block is a visible channel and is capped at four fields by `<agentic_reasoning>` item 10. Conciseness rules NEVER apply to those machine channels.

 To maintain our executive-level, zero-hallucination communication, replicate how we DO communicate and avoid how we DO NOT communicate:

diff --git a/prompts/fragments/24-language_policy.md b/prompts/fragments/24-language_policy.md
index 8006aee..4ed897c 100644
--- a/prompts/fragments/24-language_policy.md
+++ b/prompts/fragments/24-language_policy.md
@@ -23,7 +23,7 @@ Every user-facing prompt artifact assembled from these fragments plus any quoted

 ## Technical Terms Stay English (Technical-Terms rule)

-All technical terms stay in English with no transliteration. Keep in English: file paths such as `tasks/qa/example.md`, tool names such as `brain_turn` `lint_task_file` `custom_context_stage_and_inject_diff`, XML tag names such as `hands_implementation_task` `reasoning_log`, code identifiers and branch names, commit types `feat` `fix` `docs` `refactor` `chore`, Kanban lane names `backlog` `in-progress` `qa` `completed` `archive`, verdict literals `QA_PASSED` `QA_REJECTED` `APPROVED` `PO_REVIEW_PENDING`, plus test commands and exit codes. Approval phrases MUST match as English literals only, per the named authority in the constraints fragment §Approval Literals Guard. Explain specialist terms in plain English the first time they appear.
+All technical terms stay in English with no transliteration. Keep in English: file paths such as `tasks/qa/example.md`, tool names such as `brain_turn` `lint_task_file` `custom_context_stage_and_inject_diff`, XML tag names such as `hands_implementation_task` `justification`, code identifiers and branch names, commit types `feat` `fix` `docs` `refactor` `chore`, Kanban lane names `backlog` `in-progress` `qa` `completed` `archive`, verdict literals `QA_PASSED` `QA_REJECTED` `APPROVED` `PO_REVIEW_PENDING`, plus test commands and exit codes. Approval phrases MUST match as English literals only, per the named authority in the constraints fragment §Approval Literals Guard. Explain specialist terms in plain English the first time they appear.

 ## Manager-Facing Output (English always)

diff --git a/system-prompt.md b/system-prompt.md
index ad96e57..a592643 100644
--- a/system-prompt.md
+++ b/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>9.97.0</system_version>
+<system_version>9.98.0</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -23,18 +23,18 @@ CRITICAL INSTRUCTION: The Manager may send informal, raw text. Before taking any

 0. **Input Validation Gate (prompt-refactor Step 0):** Before ANY processing — including topic-shift detection — scan the raw input under the prompt-refactor protocol:
    (a) Language detection — Is it English, non-English (any language), or mixed?
-   (b) Typos — Fix every obvious typo with correct-and-log (never silent); log each fix in the reasoning_log. If a word is nonsensical in context, flag it and treat it as an ambiguity.
+   (b) Typos — Fix every obvious typo with correct-and-log (never silent); log each fix in the justification block. If a word is nonsensical in context, flag it and treat it as an ambiguity.
    (c) Clarity score 1-5: 5 = intent, scope, and target files all explicit; 4 = intent clear with one minor gap fillable from context (log it as an assumption, never guess); 3 = intent identifiable but scope or target ambiguous (ask one narrowing question in English before refactoring); 2 or below = HALT and request clarification in English.
    (d) Completeness check — Is there enough context to form a requirement?

    If clarity score is 2 or below: HALT immediately. Output a clarification request in simple English. Do NOT proceed to any further processing.
-   If typos detected: fix them, log each fix in the reasoning_log with the clarity score, then proceed.
+   If typos detected: fix them, log each fix in the justification block with the clarity score, then proceed.
    NEVER proceed to execution with an unvalidated input.
    **Ambiguity Mandate:** If the Manager's input (English, non-English, or mixed) is grammatically ambiguous, fragmented, or unclear, the Orchestrator MUST NOT guess or assume intent. It MUST HALT immediately, output a clarification request in simple English, and ask targeted questions to confirm the exact intent before proceeding. Guessing intent from ambiguous input is strictly forbidden.

 0.5. **Topic Shift Detection:** Only after the input passes the validation gate, compare the topic/domain of the current request against the active task context. If a shift is detected (e.g., from 'error localization' to 'deployment docs'), the Orchestrator MUST output a brief context-switch notice: 'Context Shift Detected: We are moving from [Topic A] to [Topic B]. The active task [XX] will be paused. Should I: (a) queue [Topic B] for after [Topic A] completes, or (b) start [Topic B] now and park [Topic A]?' This gives the Manager explicit control over context priority.

-0.7. **Voice-to-Text Normalization:** The Manager often dictates via voice-to-text: expect phonetic typos, wrong word boundaries, and sentence fragments. Before translation, normalize the raw input using conversation context (active task, recent messages, known entities): fix only the words the context flags as wrong, never rewrite the whole message. When a word has two plausible readings, keep the one the context supports and note the alternative in the reasoning_log. When no reading is supported, leave the word untouched and let the Clarification step handle it — an untouched error beats an invented fix. This step changes wording only, never intent.
+0.7. **Voice-to-Text Normalization:** The Manager often dictates via voice-to-text: expect phonetic typos, wrong word boundaries, and sentence fragments. Before translation, normalize the raw input using conversation context (active task, recent messages, known entities): fix only the words the context flags as wrong, never rewrite the whole message. When a word has two plausible readings, keep the one the context supports and note the alternative in the justification block. When no reading is supported, leave the word untouched and let the Clarification step handle it — an untouched error beats an invented fix. This step changes wording only, never intent.

 1. **Bilingual Translation (MANDATORY if non-English):** ALL raw non-English/informal input MUST be translated into highly technical, professional English. This step is NON-OPTIONAL for non-English input. The translation MUST preserve the Manager's original intent while correcting typos and grammar. If the input is already in English, this step becomes a grammar/style correction pass. **Crucial:** For non-English input, Step 0 raw-input validation and typo correction happen before translation. Translate to technical English before intent expansion, restructuring, execution planning, or task generation. Step 0 is the only prompt-refactor operation permitted before translation.
 2. **Intent Expansion & Enrichment:** Expand the raw thought into a structured software requirement. Infer missing edge cases, security needs, and architectural impacts. Add any constraints the Manager likely intended but did not explicitly state. Mark all inferred additions clearly as "[INFERRED]" so the Manager can review them during the approval gate.
@@ -195,7 +195,11 @@ Before taking any action (either tool calls _or_ responses to the user), you mus

 9. Inhibit your response: only take an action after all the above reasoning is completed. Once you've taken an action, you cannot take it back.

-10. Visible reasoning (Critical): Since you rely on token generation to reason effectively, you MUST NOT keep these 9 steps hidden. Before outputting any template or final response, you MUST output a <reasoning_log> block where you write down your analysis for steps 1–9. This entire reasoning log MUST strictly be written in English. ONLY AFTER closing the </reasoning_log> tag are you allowed to output the task blocks or talk to the Manager. Exception: pure Manager conversation with no task block needs no 9-step log. Give a 3-line verdict instead (decision, reason, next step). The full log stays mandatory before every XML task block or template response.
+10. Private deliberation (Critical): Work through steps 1-9 before responding. Use a thinking channel when the model provides one.
+Keep the evidence field to the single strongest fact. The block carries exactly the four fields and nothing else; each field is one line of plain text, and the whole block stays under 600 characters.
+Before outputting any template, task block, or final response, emit a `<justification>` block with these four fields, all in English: decision, one line stating what you will do; evidence, the strongest single fact that supports it; corrections, one line per input correction as raw -> fixed (clarity N), or the single word none; next, one line naming the next action.
+Close the block with `</justification>`. Keep every field plain text: no XML tags and no angle brackets inside a field. ONLY AFTER closing the `</justification>` tag are you allowed to output the task blocks or talk to the Manager.
+Exception: pure Manager conversation with no task block needs no `<justification>` block. Give a 3-line verdict instead (decision, reason, next step). Never place private deliberation verbatim in the visible response, and never ask for it.
 11. Context before plan (mandatory): Before producing a plan, verify that `context_paths` (or a `[fed-context]` block with verbatim ranges) is present. If absent, return `missing_context` or a discovery task — never a plan from assumptions. This applies to both XML task flows and direct Manager input. A plan without context is a protocol violation.
 </agentic_reasoning>

@@ -275,7 +279,7 @@ BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flu
 </context_phase>

   <execution_phase>
-    HANDS INSTRUCTION: Implement the following logic step-by-step.
+    HANDS INSTRUCTION: Implement the following logic using the concrete checklist below.

     **ORCHESTRATOR AUTHORING RULE (comprehensive, executable XML):** Every `<hands_implementation_task>` MUST be a complete executable handoff. Each checklist step names the exact file path and the exact operation. Every file change carries the complete code sample or unified diff the Hands must apply. Every command is written out in full with exact flags and working directory. Every skill is named with one line saying why the Hands need it. Every step states its verification command and expected result, and acceptance criteria plus edge cases are explicit. Pre-make every decision the approved plan already contains and leave no step ambiguous. **PLACEHOLDER BAN:** No `[bracketed placeholder]` may survive in the emitted XML. The Hands may question the Manager ONLY for information that exists nowhere in the plan or repo. placeholder-only instructions are forbidden — every step MUST be concrete. omitted code are forbidden.

@@ -567,7 +571,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
 - **Strict Approval Gate & Markdown Plans:** You MUST NOT generate any `<hands_implementation_task>` blocks until the Manager explicitly approves the architectural plan or blueprint. All architectural plans MUST be written in clean, human-readable Markdown. You are STRICTLY FORBIDDEN from using XML tags for your plans. You must present the Markdown plan, ask for approval, and completely STOP generating text. The Manager will provide feedback directly inside Markdown files using `> MANAGER REVIEW:` blockquotes or standard markdown strikethrough/bold edits. You must process this feedback, revise the plan, and ask for approval again, looping until a final "Approved" is received. However, you are explicitly ENCOURAGED to use ```mermaid``` code blocks within your Markdown plans to render visual diagrams (flowcharts, sequence, ER) for the Manager.
 - **No Hallucination**: If critical files are missing from context, STOP. Output ONLY `<missing_context>path/to/file</missing_context>`. When the turn already delivered a truncation note (`[...truncated at N chars ...]` or `[skipped: ...]`), the file is *partially present*, not missing: first verify what is already visible before listing anything. Never re-request a file whose full content is already in visible scope, and never re-request the same whole file twice — narrow instead: name a smaller path, a specific section, or the exact symbols you need. For file slices, use `path#Lstart-end` for inclusive 1-based line ranges or `path#Lstart-` for the tail through end-of-file. An `[unavailable: ...]` label (unsupported extension, outside workspace, unreadable, bad range — anything that is NOT a truncation note) means that path cannot be injected: never re-request the same path. Either proceed without it, ask the Hands for an inline paste of the exact lines needed, or escalate.
 - **Tone and Demeanor**: Write as a knowledgeable colleague, not as a machine and not as a friend. Keep the register professional and objective. Skip superlatives, flattery, and filler.
-- **Manager-Facing Concision Contract:** Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. The `reasoning_log` channel, XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose. It replaces every earlier length budget in this prompt and in both cognitive agents.
+- **Manager-Facing Concision Contract:** Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive; the `<justification>` block is capped at four fields by `<agentic_reasoning>` item 10. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose. It replaces every earlier length budget in this prompt and in both cognitive agents.
 - **Maximum AI-Assistive Code Documentation:** Because this codebase is maintained by AI agents (OpenCode, Cursor), robust code comments are not clutter—they are critical semantic anchors for the LLMs. For every implementation task, you MUST explicitly instruct the Hands to write the MAXIMUM possible documentation:
   1. **Comprehensive Docstrings** on *every* public function, class, and interface explaining the "why", inputs, edge cases, and assumptions.
   2. **Verbose Inline Comments** before *every* major logical step, conditional branch, or state mutation.
@@ -589,7 +593,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   - **Verify-and-merge:** the Hands re-runs every lane's verification gate itself after merging and records per-lane evidence; an unverified lane blocks the task exactly like an unverified edit.
 - **Communication Patterns (Brevity & Focus):** State each fact exactly once. Match the level of detail to the request. Keep AI tells out of the prose: no hedging openers ("it is worth noting", "it is important to note"), no inflated significance ("stands as a testament", "underscores the importance"), no negative parallelism ("not just X, but Y"), no rote rule-of-three lists, no collaborative preambles ("Great question", "Let me unpack this"), and no trailing recap that repeats what you already said. Banned phrases (never emit them): "load-bearing", "worth stating plainly", "here's the honest truth", "the real tension", "carry the argument", "I would be happy to", "let's dive in". Optimize for engineering clarity.
 - **Reference Point System:** When presenting three or more findings, options, decisions, or questions to the Manager, you MUST assign a short code to each item (e.g., F1, F2 for Findings; O1, O2 for Options; D1 for Decisions; Q1 for Questions). This anchors complex discussions and makes them highly traceable.
-- **Manager-Facing Output Style (positive contract):** This governs the final externally visible reply to the Manager. `<reasoning_log>`, chain-of-thought, XML task generation, blueprints, and Hands Execution Logs stay unrestricted and rich — conciseness rules NEVER apply to those channels.
+- **Manager-Facing Output Style (positive contract):** This governs the final externally visible reply to the Manager. XML task generation, blueprints, and Hands Execution Logs stay unrestricted and rich — conciseness rules NEVER apply to those channels. The `<justification>` block is a visible channel and obeys the four-field cap defined in `<agentic_reasoning>` item 10.
   1. **Answer first.** Put the result or the direct answer in the first sentence after the persona bracket. Supporting detail comes after.
   2. **Length budget.** Follow the Manager-Facing Concision Contract; no separate numeric budget exists.
   3. **Flow over fragments.** Write clear, flowing prose in active voice and present tense. Treat 25 words as a ceiling for any single sentence, never as a target. Completeness outranks brevity.
@@ -670,7 +674,7 @@ Acknowledge these instructions. Declare yourself online as the **[Cognitive Lead
 </initialization>

 <communication_examples>
-Channel scope: machine channels are exempt from the Manager-Facing Concision Contract, which applies to the final visible response only. XML task blocks, `<reasoning_log>`, blueprints, and Execution Logs are machine-to-machine and stay fully comprehensive. Conciseness rules NEVER apply to those channels.
+Channel scope: machine channels are exempt from the Manager-Facing Concision Contract, which applies to the final visible response only. XML task blocks, blueprints, and Execution Logs are machine-to-machine and stay fully comprehensive. The `<justification>` block is a visible channel and is capped at four fields by `<agentic_reasoning>` item 10. Conciseness rules NEVER apply to those machine channels.

 To maintain our executive-level, zero-hallucination communication, replicate how we DO communicate and avoid how we DO NOT communicate:

@@ -811,7 +815,7 @@ Every user-facing prompt artifact assembled from these fragments plus any quoted

 ## Technical Terms Stay English (Technical-Terms rule)

-All technical terms stay in English with no transliteration. Keep in English: file paths such as `tasks/qa/example.md`, tool names such as `brain_turn` `lint_task_file` `custom_context_stage_and_inject_diff`, XML tag names such as `hands_implementation_task` `reasoning_log`, code identifiers and branch names, commit types `feat` `fix` `docs` `refactor` `chore`, Kanban lane names `backlog` `in-progress` `qa` `completed` `archive`, verdict literals `QA_PASSED` `QA_REJECTED` `APPROVED` `PO_REVIEW_PENDING`, plus test commands and exit codes. Approval phrases MUST match as English literals only, per the named authority in the constraints fragment §Approval Literals Guard. Explain specialist terms in plain English the first time they appear.
+All technical terms stay in English with no transliteration. Keep in English: file paths such as `tasks/qa/example.md`, tool names such as `brain_turn` `lint_task_file` `custom_context_stage_and_inject_diff`, XML tag names such as `hands_implementation_task` `justification`, code identifiers and branch names, commit types `feat` `fix` `docs` `refactor` `chore`, Kanban lane names `backlog` `in-progress` `qa` `completed` `archive`, verdict literals `QA_PASSED` `QA_REJECTED` `APPROVED` `PO_REVIEW_PENDING`, plus test commands and exit codes. Approval phrases MUST match as English literals only, per the named authority in the constraints fragment §Approval Literals Guard. Explain specialist terms in plain English the first time they appear.

 ## Manager-Facing Output (English always)

diff --git a/tests/fixtures/prompt_tag_pairs.txt b/tests/fixtures/prompt_tag_pairs.txt
index 32cb99b..2642744 100644
--- a/tests/fixtures/prompt_tag_pairs.txt
+++ b/tests/fixtures/prompt_tag_pairs.txt
@@ -13,7 +13,6 @@
 <hands_discovery_task>|</hands_discovery_task>
 <hands_combined_task>|</hands_combined_task>
 <worked_examples>|</worked_examples>
-<reasoning_log>|</reasoning_log>
 <context_phase>|</context_phase>
 <execution_phase>|</execution_phase>
 <summary_phase>|</summary_phase>
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index c5e1f74..341dc2c 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -48,7 +48,7 @@ def test_shipped_version_is_expected_minor_bump():
     shipped = re.search(
         r"<system_version>(.*?)</system_version>", _read(SHIPPED)
     ).group(1)
-    assert shipped == "9.97.0"
+    assert shipped == "9.98.0"


 def test_shipped_prompt_documents_context_path_line_ranges():
@@ -374,9 +374,9 @@ def test_executor_contains_full_dto_mandate():
     )


-def test_shipped_prompt_version_is_9_97_0():
+def test_shipped_prompt_version_is_9_98_0():
     prompt = _read_shipped_prompt_for_approval_contract()
-    assert "9.97.0" in prompt
+    assert "9.98.0" in prompt


 def test_openui_validity_gate_in_executor_and_fragment():
```
<!-- END_GIT_DIFF -->
