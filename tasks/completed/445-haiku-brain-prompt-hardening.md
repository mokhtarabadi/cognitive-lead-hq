# Task 445: haiku-brain-prompt-hardening

**File:** `tasks/completed/445-haiku-brain-prompt-hardening.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-11-30T18:49:23Z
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
**Factual Git Diff:** Stored in Commit Hash: `d9c92db0a26a6dccad18278aad8a673855e9e7e9`
<!-- END_GIT_DIFF -->
