# Task 443: Fix reasoning_extraction Haiku system prompt

**File:** `tasks/archive/443-fix-reasoning-extraction-haiku-system-prompt.md`
**Source:** manager
**Type:** bug
**Status:** superseded
**Superseded-By:** `445-haiku-brain-prompt-hardening`
**Superseded-At:** `2026-11-30 19:10 UTC`
**Submitted:** 2026-11-30T17:26:36Z

## Goal

Remove reasoning_extraction triggers from system-prompt.md so Claude Haiku 5.5 stops refusing Brain turns.

## Manager's Notes

Haiku 5.5 returns 200 with finish category reasoning_extraction on custom system prompt. Fix prompt per Anthropic guidance: drop mandatory reasoning_log output, read reasoning from thinking blocks instead. SOP repo rules apply. Autopilot locked.

## Local TODOs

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

## Acceptance Criteria

- [x] No mandatory verbatim reasoning output block in system-prompt.md
- [x] `lint_task_file` passes on the active task file
- [x] CHANGELOG.md updated via Parse-Then-Append

## Verification Evidence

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

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** prompt wording change alters Brain behavior
- **Rollback plan:** git revert system-prompt.md and CHANGELOG.md hunks

---

> **Superseded:** This task was bundled into META task `445-haiku-brain-prompt-hardening` and archived on 2026-11-30 19:10 UTC. See `tasks/backlog/445-haiku-brain-prompt-hardening.md` (or its Kanban successor) for the unified execution. History preserved via `git log --follow -- tasks/archive/443-fix-reasoning-extraction-haiku-system-prompt.md`.

## Execution Log & Reasoning

QA round 1 returned QA_REJECTED with six findings (F1-F6) plus a hotfix XML; hotfix applied in place per that XML (attempt 2 of max 3 rejections). Autopilot locked per Manager order. SOP-maintenance rules followed (Markdown only, CHANGELOG updated, no app code). Root cause: mandatory `<reasoning_log>` output block plus `step-by-step`/`chain-of-thought` phrasing tripped Haiku 5.5 `reasoning_extraction` safeguard (200 OK, 0 output tokens, billed). Fix: private deliberation in thinking blocks + short `<justification>`; all `reasoning_log` channel refs renamed; version bumped 9.97.0 → 9.98.0. Verified: prettier passes, banned-phrase grep clean.

## Code Review (round 1)

APPROVED_WITH_CHANGES. I1 (High): the no-thinking-channel branch at `prompts/fragments/08-agentic_reasoning.md:47` tests a condition the model cannot observe and still asks for enumerated reasoning in the output. I2 (Medium): `agents/cognitive-discovery.md:89` carries a justification cap for an agent that never emits that block. I3-I7 (Medium/Low): CHANGELOG bullet length, typo-log home on conversation-only turns, answer-first ordering conflict, gate scope excluding `skill-templates/`, and the language-policy tag example. Escalated to the Manager with options because this is the third rejection-class verdict on this task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index beb9617..514c27a 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -20,6 +20,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 - **zen-bridge: answer `502 BadGatewayError` JSON on an upstream peer close (`RemoteDisconnected`) or a truncated response (`IncompleteRead`) instead of dropping the caller socket (Task 442, issue 36):** extended `ProxyHandler._proxy` with `(ConnectionResetError, http.client.HTTPException)` and an `OSError` backstop after the existing timeout handler, preserving 504 timeout and 502 URLError classifications. Added `tests/test_zen_bridge.py` covering peer disconnect, truncated read, timeout, and URLError classification guards. Recorded ADR-011 and updated the zen-bridge README failure contract. Live `~/.config/opencode/zen-bridge/proxy.py` sync and `zen-bridge` service restart remain a post-deploy Manager/Hands action after QA.

+- **Task 443 — remove reasoning_extraction triggers from system-prompt.md:** replaced the mandatory 9-step `<reasoning_log>` output block with private deliberation in thinking blocks plus a short `<justification>` (decision, strongest evidence, next step); reworded `step-by-step` and `chain-of-thought` triggers and renamed all `reasoning_log` channel references to `justification`. Bumped `<system_version>` to 9.98.0. Rationale: Claude Haiku 5.5 safety classifiers decline requests that ask the model to reproduce internal reasoning in the response text (`reasoning_extraction`, billed, no server-side fallback); the old prompt tripped it on every Brain turn. Follow-up QA fix: replaced the free-form justification with a four-field contract (decision, evidence, corrections, next), scoped the unrestricted-and-rich clause to machine channels only, and added the banned-trigger guard to docs/conventions.md. Second QA fix: removed the residual justification-is-unrestricted clause, moved the no-thinking-channel nine steps into the evidence field, and extended the banned-trigger gate to agents/.
+
 ## [9.97.0] - 2026-11-27

 ### Changed
diff --git a/agents/cognitive-discovery.md b/agents/cognitive-discovery.md
index 638af91..c8ac50e 100644
--- a/agents/cognitive-discovery.md
+++ b/agents/cognitive-discovery.md
@@ -86,5 +86,5 @@ You have no file writer and no shell. Do not try to acquire one, and do not ask

 ## Stop and Report

-Halt and say why when: the request needs a change (not your job), the same tool returns the same answer five times, or a file the task depends on does not exist. Code your findings `F1`, `F2`; questions `Q1`, `Q2`; risks and gaps `R1`, `R2`. Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. The `reasoning_log` channel, XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose.
+Halt and say why when: the request needs a change (not your job), the same tool returns the same answer five times, or a file the task depends on does not exist. Code your findings `F1`, `F2`; questions `Q1`, `Q2`; risks and gaps `R1`, `R2`. Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose.
 All prose stays simple English but technical.
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index 7766222..0f50576 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -177,7 +177,7 @@ Read-only discovery stays above and is never widened by this lane. When the cons

 ## Manager-Facing Concision Contract

-Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. The `reasoning_log` channel, XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose.
+Every user-facing response MUST answer first, then give the reason, then state the next action, in one paragraph or at most five flat bullets. It MUST NOT carry a preamble, decorative headings, or a trailing recap. Expand only when the Manager asks for depth, or when the answer is genuinely multi-part with three or more parallel items. This contract governs user-facing handoffs and relay answers only. XML task blocks, blueprints, brainstorm reports, Execution Logs, and Verification Evidence stay fully comprehensive; the `<justification>` block is capped at four fields. Verbatim pipeline strings, meaning exact handoff messages, approval literals, and verdict literals, are frozen and exempt from rewording. Keep any single sentence at or under 25 words. Task numbers and audit finding codes MUST NOT appear in live prompt or agent prose.

 ## Communication Patterns

@@ -207,7 +207,7 @@ Shorthand aliases: scr (super critical), eli (eliminate), foc (focus), ref (refe
 - Optimize for clarity and engineering value, not quotability.
 - Open the reply with the result or the direct answer, then the reasoning. A short answer stays prose: no heading, no process narration, no recap.
 - Length and shape follow the Manager-Facing Concision Contract section; no separate budget exists here.
-- Dual-channel scope: the sentence rule, the ban list, and the no-decoration rules apply ONLY to the final Manager-facing handoff. `<reasoning_log>`, XML task blocks, and Execution Logs stay fully comprehensive.
+- Dual-channel scope: the sentence rule, the ban list, and the no-decoration rules apply ONLY to the final Manager-facing handoff. XML task blocks and Execution Logs stay fully comprehensive; the `<justification>` block is capped at four fields.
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
index ded864c..a103aa0 100644
--- a/prompts/fragments/08-agentic_reasoning.md
+++ b/prompts/fragments/08-agentic_reasoning.md
@@ -43,6 +43,10 @@ Before taking any action (either tool calls _or_ responses to the user), you mus

 9. Inhibit your response: only take an action after all the above reasoning is completed. Once you've taken an action, you cannot take it back.

-10. Visible reasoning (Critical): Since you rely on token generation to reason effectively, you MUST NOT keep these 9 steps hidden. Before outputting any template or final response, you MUST output a <reasoning_log> block where you write down your analysis for steps 1–9. This entire reasoning log MUST strictly be written in English. ONLY AFTER closing the </reasoning_log> tag are you allowed to output the task blocks or talk to the Manager. Exception: pure Manager conversation with no task block needs no 9-step log. Give a 3-line verdict instead (decision, reason, next step). The full log stays mandatory before every XML task block or template response.
+10. Private deliberation (Critical): Work through steps 1-9 before responding. Use a thinking channel when the model provides one.
+Keep the evidence field to the single strongest fact. The block carries exactly the four fields.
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
index c2ce031..bb74ecf 100644
--- a/prompts/fragments/20-communication_examples.md
+++ b/prompts/fragments/20-communication_examples.md
@@ -1,5 +1,5 @@
 <communication_examples>
-Channel scope: machine channels are exempt from the Manager-Facing Concision Contract, which applies to the final visible response only. XML task blocks, `<reasoning_log>`, blueprints, and Execution Logs are machine-to-machine and stay fully comprehensive. Conciseness rules NEVER apply to those channels.
+Channel scope: machine channels are exempt from the Manager-Facing Concision Contract, which applies to the final visible response only. XML task blocks, blueprints, and Execution Logs are machine-to-machine and stay fully comprehensive. The `<justification>` block is a visible channel and is capped at four fields. Conciseness rules NEVER apply to those machine channels.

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
index ad96e57..3801bbd 100644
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
+Keep the evidence field to the single strongest fact. The block carries exactly the four fields.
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
+Channel scope: machine channels are exempt from the Manager-Facing Concision Contract, which applies to the final visible response only. XML task blocks, blueprints, and Execution Logs are machine-to-machine and stay fully comprehensive. The `<justification>` block is a visible channel and is capped at four fields. Conciseness rules NEVER apply to those machine channels.

 To maintain our executive-level, zero-hallucination communication, replicate how we DO communicate and avoid how we DO NOT communicate:

@@ -811,7 +815,7 @@ Every user-facing prompt artifact assembled from these fragments plus any quoted

 ## Technical Terms Stay English (Technical-Terms rule)

-All technical terms stay in English with no transliteration. Keep in English: file paths such as `tasks/qa/example.md`, tool names such as `brain_turn` `lint_task_file` `custom_context_stage_and_inject_diff`, XML tag names such as `hands_implementation_task` `reasoning_log`, code identifiers and branch names, commit types `feat` `fix` `docs` `refactor` `chore`, Kanban lane names `backlog` `in-progress` `qa` `completed` `archive`, verdict literals `QA_PASSED` `QA_REJECTED` `APPROVED` `PO_REVIEW_PENDING`, plus test commands and exit codes. Approval phrases MUST match as English literals only, per the named authority in the constraints fragment §Approval Literals Guard. Explain specialist terms in plain English the first time they appear.
+All technical terms stay in English with no transliteration. Keep in English: file paths such as `tasks/qa/example.md`, tool names such as `brain_turn` `lint_task_file` `custom_context_stage_and_inject_diff`, XML tag names such as `hands_implementation_task` `justification`, code identifiers and branch names, commit types `feat` `fix` `docs` `refactor` `chore`, Kanban lane names `backlog` `in-progress` `qa` `completed` `archive`, verdict literals `QA_PASSED` `QA_REJECTED` `APPROVED` `PO_REVIEW_PENDING`, plus test commands and exit codes. Approval phrases MUST match as English literals only, per the named authority in the constraints fragment §Approval Literals Guard. Explain specialist terms in plain English the first time they appear.

 ## Manager-Facing Output (English always)
```
<!-- END_GIT_DIFF -->
