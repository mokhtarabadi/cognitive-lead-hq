## Strict Manual Mode and Relay Mode Separation

Date: 2026-12-28
Status: accepted
Context: `agents/cognitive-executor.md` previously stated that a validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorized Relay Mode even when `.opencode/cognitive-mode.json` was `manual` and `COGNITIVE_MODE` was unset. Combined with a global systemd `COGNITIVE_MODE=relay` override, manual projects could silently execute relay flows.
Decision: Strictly separate Manual Mode and Relay Mode. Inbox handoff pointers apply only when Relay Mode is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`, and never override `manual` mode. If a pointer arrives while `manual` is active, halt and report `MODE_LOCKED_MANUAL`.
Consequences: Manual Mode remains airtight across all harnesses and projects. Enabling Relay Mode requires an explicit opt-in in config or environment.
Rollback: Restore the inbox-pointer override wording in `agents/cognitive-executor.md` and `agents/README.md`, then regenerate harness copies.

## Relay Rule-Violation Forwarding

Date: 2026-12-28
Status: accepted
Context: A Relay validation halt printed the rule-violation warning only in the local terminal, so the Brain could not self-correct the handoff.
Decision: Keep the halt. In Relay Mode, do not execute the violating step, forward the exact warning through `brain_turn(include_diff=False, context_paths=[])`, and follow `hands_action`. Manual Courier Mode still reports the warning to the Manager. An explicitly Manager-approved T2 Path B upgrade may use documented deploy commands on global runtime directories. Repository source edits still require native file tools.
Consequences: Relay rule violations return to the Brain without a Manager ferry step. Unapproved host writes stay forbidden.
Rollback: Restore the previous validation and edit-tool wording, then regenerate harness executor copies.

## Unified Prompt and Relay-Only Executor Contract

Date: 2026-12-27
Status: accepted
Context: The executor still named automatic mode, the manual prompt twin, stage artifacts, and the retired spin-guard helper after the bridge locked to `manual | relay`.
Decision: Point executor and discovery specs at `system-prompt.md` and Relay Mode. Keep inbox-pointer chaining, Human-Gate Idle, ZAC, friction sensors, and verification rules. Leave the legacy review-approval heading in place where tests still pin that scope guard.
Consequences: Generated harness executors describe `manual | relay` and the unified prompt.
Rollback: Restore the previous executor mode wording and regenerate harness copies.

## Relay Human-Gate Idle Rule

Date: 2026-12-27
Status: accepted
Context: Relay Mode still inherited the automatic review-approval relay, so Hands asked for closure approval in the shell. That answer arrived as a Hands turn and did not satisfy Brain ACP Chat provenance.
Decision: Scope `### Review-approval relay (automatic mode)` to direct automatic mode only. Add a Human-Gate Idle Rule to `### Relay Mode Protocol`: on `HUMAN_GATE_REQUIRED`, `RELAY_APPROVAL_REQUIRED`, `RELAY_PAUSED`, `PO_REVIEW_PENDING`, plan approval, or clarification, Hands must not call the shell `question` tool, must not ask for approval in the terminal, and must stop idle until the next inbox pointer. Regenerate all 8 harness executor copies from this source.
Consequences: Relay approvals stay in Brain ACP Chat. Direct automatic mode keeps the question-tool relay unchanged.
Rollback: Remove the scope guard and idle rule, then regenerate harness copies.

<!-- provenance: tasks/in-progress/517-relay-human-gate-idle-and-closure-provenance.md -->

## Retrospective Digest Trigger Without Autonomous Export

Date: 2026-12-27
Status: accepted
Context: Self-improvement previously depended on manual evidence scanning, and an executor that exported HQ issues without a Manager gate could file unapproved findings.
Decision: On `reflect`, `self-improve`, or `run retrospective`, the executor calls `build_retrospective_digest` with `project_root`, presents the read-only digest, and never calls `export_hq_sensor_issue` with `dry_run=False` until the Manager approves that finding row and confirms the duplicate check. The target repository slug is passed at runtime and is never hardcoded in `agents/cognitive-executor.md`.
Consequences: Every generated executor copy routes retrospective requests through the digest tool and keeps export behind an explicit Manager gate.
Rollback: Remove the retrospective trigger bullet from `agents/cognitive-executor.md` and regenerate harness copies.

<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->

## Always-English Hard Gate and Bounded Semantic Status Icons

Date: 2026-12-27
Status: accepted
Context: Executor copies could still mirror a non-English Manager input, and the previous prose rule banned every emoji, including restrained status markers that help visual scanning. Approval literals and machine channels still needed a strict English and plain-text gate.
Decision: Add a Language and Normalization Hard Gate to `agents/cognitive-executor.md`: think, log, and reply only in simple technical English, never mirror non-English input, and load `prompt-refactor` first for non-English, mixed-language, voice-dictated, or raw informal direct messages. Standalone English approval literals bypass that workflow unmodified. Replace the blanket emoji ban with at most one restrained semantic status icon per Manager-facing heading or status badge. Machine channels, verdicts, XML, commits, and code stay plain text. Approval gates continue to reject emoji-only replies. Regenerate all 8 harness executor copies from this source.
Consequences: Every generated executor copy enforces always-English replies and forced prompt-refactor loading. Visual scanning can use one status icon without weakening approval or audit guards.
Rollback: Restore the previous executor language and emoji wording, then regenerate prompts and harnesses.

<!-- provenance: tasks/in-progress/510-prompt-and-executor-upgrades-v9-105-0.md -->

## Split manual courier closure from the automatic review-approval relay

Date: 2026-12-24
Status: accepted
Context: The executor section labeled `Review-approval relay (manual mode)` required a question-tool relay, a pre-existing `PO_REVIEW_PENDING` line in `tasks/qa/<task>.md`, and a `brain_turn` call for closure XML. Manual mode locks `brain_turn`, and the external Brain cannot write the task file, so downstream manual closure halted even after the Manager approved the work.
Decision: Keep the automatic relay unchanged under `### Review-approval relay (automatic mode)`. Add `### Review-approval & closure (manual courier mode)` that applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides the config file; default is `manual`), forbids `brain_turn`, requires a standalone Hands-chat approval literal outside the closure XML, lets closure XML Step 1 record relayed `QA_PASSED` and `PO_REVIEW_PENDING` verdicts plus the approval timestamp, and requires any downstream full-suite closure test gate to pass with exit code 0 before move and `custom_context_commit_and_clean_task`. Manual Step 8 emits closure XML after Brain-chat approval, then requires the same literal in the Hands chat outside the XML. Capability Preflight relays through interactive automatic mode, and the unavailable-question pause is scoped to automatic mode and autopilot.
Consequences: Manual closure no longer deadlocks on missing bridge writes, a Hands-first XML emission order, or a Brain-chat-only approval. A literal quoted only inside closure XML does not authorize closing. Zero-Autonomous-Commit and the exact closure literals stay enforced. Harness executor copies must be regenerated from `agents/cognitive-executor.md`.
Rollback: Restore the single manual-labeled relay section and the previous manual Step 8 text, then regenerate prompts and harnesses.

<!-- provenance: tasks/in-progress/500-manual-closure-po-review-relay.md -->

## Unify Architecture to 100% Brain Turn and Permanently Eliminate Manual Mode

Date: 2026-11-08
Status: superseded by "Decouple True Manual Mode (Human Courier) from Automatic Mode (MCP Brain Bridge)"
Context: Maintaining dual modes (manual courier copy-pasting vs autonomous brain_turn) introduced prompt bloat, mode confusion, and human friction.
Decision: Permanently eliminate manual mode across all prompts, agents, protocols, and documentation. The platform operates 100% autonomously via `mcp-brain-bridge` (`brain_turn`). The Manager is strictly executive supervisor, never a courier.
Consequences: Zero copy-paste prompt templates survive; all turns chain directly through brain_turn.
Rollback: Revert to 9.77.0 prompt fragments.
Superseded-By: "Decouple True Manual Mode (Human Courier) from Automatic Mode (MCP Brain Bridge)" (2026-11-08)
Superseded-Reason: The decouple ADR restored manual mode as a first-class topology; this ADR's "permanent elimination" claim was reverted but never marked superseded, creating a contradiction in the decision log.

## Comprehensive Repository Audit: Purge Contradictions, Phantoms, and Cruft

Date: 2026-11-08
Status: accepted
Context: Over months of active evolution across 23 milestones, the repository accumulated historical drift, obsolete references, and redundant clauses across documentation and codebases.
Decision: Systematic audit across 5 domains (Prompts, Agents, Specifications, Skill Templates, FastMCP Servers). Fixed 25 findings: created missing docs (architecture.md, data_model.md), registered memory/web tools in capability.py, purged DSP violations, fixed broken citations, harmonized version references, updated permissions.
Consequences: Zero phantom references, all citations resolvable, system prompt reassembled cleanly at 9.77.0.
Rollback: Revert individual file changes per ADR.

## Decouple True Manual Mode (Human Courier) from Automatic Mode (MCP Brain Bridge)

Date: 2026-11-08
Status: accepted
Context: Version 9.71.0 inadvertently conflated manual and automatic modes by stating the Hands calls brain_turn directly in both modes and the Manager never ferries task text. This broke the workflow for external web Brain interfaces where no MCP bridge exists.
Decision: Decouple the topologies cleanly: MODE: manual restores the human courier model (Hands emits fenced prompts/paths, Manager copies to external Brain, Brain emits fenced XML, Manager copies to Hands). MODE: automatic maintains the 100% headless MCP bridge via brain_turn where Manager never ferries text.
Consequences: External web Brains and local MCP agents can both operate without protocol collisions.
Rollback: Revert to 9.75.0 prompt fragments.

## Headless external Brain turns stay on the CLI

Date: 2026-12-16
Status: accepted
Context: Manual mode cannot call MCP `brain_turn`. A live headless `agy` turn needs stream-json stdin and Brain Viewer `render_output`, but headless `agy` auto-denies MCP unless a permission flag or a global settings allow rule is present.
Decision: Document the headless turn in `agents/cognitive-executor.md`. Pass `--dangerously-skip-permissions` only on `command agy --agent cognitive-brain` with the stream-json flags. Leave interactive `agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, and `claude-brain` free of auto-approve flags. Do not edit global `settings.json` or add a second brain bridge.
Consequences: Regenerated harness executor copies carry the same contract. Viewer output stays Markdown because Mermaid renders as escaped source.
Rollback: Remove the headless section and regenerate the harnesses.

## Remove headless `render_output` Brain pipe from executor

Date: 2026-12-16
Status: accepted
Context: Task 484 replaced the `mcp-brain-viewer` MCP server (`render_output`, `viewer_status`, `/mcp`) with a loopback ACP Brain chat UI where the Manager talks directly to zero-tool `cognitive-brain` subprocesses (`agy`, `opencode`, `gemini`) and copies XML fences into Hands.
Decision: Remove `## Headless External Brain Turns (Manual Mode CLI Path)` from `agents/cognitive-executor.md` and remove `brain-viewer` MCP wiring from `scripts/build_antigravity_plugin.py`, regenerating all 8 harnesses. Keep manual mode as the default courier workflow and existing MCP `brain_turn` for automatic mode.
Consequences: Regenerated executor and brain copies carry zero `brain-viewer` or `render_output` references. `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` stay byte-identical.
Rollback: Restore the headless section in `agents/cognitive-executor.md` and `brain-viewer` wiring in `scripts/build_antigravity_plugin.py`, then regenerate harnesses.

# Architectural Decisions: agents

## Discovery-fed retries must ground with bodies, not prose

Date: 2026-11-06
Status: accepted
Context: A planning loop stalled with two consecutive `missing_context` answers. The Hands had fed citation-style prose (file paths with lines, no bodies) per the Discovery-fed wording, but prose-about-code cannot satisfy the Brain's No-Hallucination + Strict Grounding rules, so the second request was contractually correct and the loop hit its stop signal. The bridge's `context_paths` reader (server-side bodies, caps, `#L` slices) sat unused on the retry turn.
Decision: The executor's Discovery-fed planning section now binds the retry to verbatim code (capped ranges pasted inline) and/or `context_paths=[paths]`; a prose-only `[fed-context]` is a protocol violation that predicts its own second `missing_context`. The File context retrieval line mirrors the rule. A prompt-sync regression test fails if the sentences disappear.
Consequences: Fed retries arrive verifiable, so planning turns ground instead of re-requesting. Retry prompts grow by the quoted ranges; the existing caps and slices bound that cost.
Rollback: Revert the two paragraphs and the regression test; the stall behavior returns.

## Implementation Delegation Lane Beside Discovery

Date: 2026-10-28
Status: accepted
Context: Subagent Delegation covered read-only context discovery only. Implementation splits across subagents had no lane: no ownership rule, no verification duty, no stop condition on overlap.
Decision: Add "Subagent Delegation for Implementation" under the discovery section, unchanged otherwise: disjoint per-lane file lists, shared-nothing lanes, Hands verifies every lane gate after merging with per-lane evidence, overlap stops and reports. Single-file, coupled, and sequential work stays with the Hands by rule.
Consequences: The executor owns the full delegation contract; the shipped prompt stays free of lane machinery per the plugin-blind split.
Rollback: Delete the lane section; discovery delegation is unaffected.

## Brain results are returned whole, never field-shaped

Date: 2026-10-27
Status: accepted
Context: The Brain Bridge's Code-mode output discipline told the Hands to "return `{status, block_count: xml_blocks.length, model}` and keep the block whole instead of printing a prefix". The intent was to stop the model printing a truncated prefix of a large XML block, but the recipe licensed dropping the payload: a turn returning only `output` lost `xml_blocks`, and a turn returning only `blocks` lost `output`. The executed instructions were complete, yet the transcript and the agent's next turn held less than the server returned, so an audit could no longer see what the Brain actually said.
Decision: Replace the paragraph with a return-the-payload-whole rule: always return `status`, `output`, `xml_blocks` and any diagnostic/`truncated` field exactly as received, never slice, map, summarize or field-shape a `brain_turn` result, and manage size before the call with `compact_context`, a leaner prompt or `include_bundle=false`. The only acceptable cut is the runtime's own `maxOutputBytes`, which announces itself with `truncated: true` and requires re-reading the exact range. A prompt-sync test fails if the rule disappears or `block_count` returns.
Consequences: Every plan, verdict and XML block stays verbatim in the transcript, so a later turn or a reviewer can re-read it. The cost is a larger tool result per Brain turn; the pre-call tools absorb that, and the rule keeps the echo out of chat, where the plan presentation contract governs what the Manager sees.
Rollback: Restore the previous paragraph and drop the test; the trimmed-return behaviour returns.

## Plan approval shows the plan, not just the question

Date: 2026-10-26
Status: accepted
Context: The Manager received approval cards with nothing to approve. The executor told the Hands that in autopilot the Manager "sees only Relay questions and the final verdict report", the preflight asked for "one narrow question", and no paragraph required the plan body — which the Brain already returns in `output` — to reach either the chat or the question payload. The plan was available and got dropped at presentation time.
Decision: Add a Plan presentation contract to the executor: the full plan text goes into the assistant message before the `question` call, the question body repeats it, a bare ask is a protocol bug, and a revision round prints the revised plan in full before asking again. Fix the autopilot sentence so it names the plan as visible, and treat a plan that arrives as `REPORT` as a plan to surface rather than a verdict to file. Bind the preflight plan-gate sentence to the same contract. A regression test in `tests/test_prompt_sync.py` fails if the contract disappears or the suppressing sentence returns.
Consequences: A plan-approval card can no longer arrive without the plan. The plan text is duplicated on purpose — chat plus card — because a client may render only one of the two surfaces. No bridge code change: the bridge already delivers the plan in `output`, and a code validator over UI wording would add coupling without safety.
Rollback: Revert the executor paragraphs and the regression test; the previous behaviour returns.

## [2026-10-06] ADR-001: Initial Slice Baseline

- **Context:** Baseline documentation initialized via init-folder-docs.
- **Decision:** Adopting Living Folder Docs standard for this component.
- **Consequences:** All future structural or contract changes must be recorded here.
- **Rollback:** N/A (baseline adoption).

## Plugin lane contract and the tracked idle-loop brake

Date: 2026-10-21
Status: accepted
Context: The context executor is the agent's own instruction file, so it is where the Hands learns which plugins it owns. Its goal boundary named only two goal writes and never `goal_set`, cited a `src/loop.ts` range that holds neither the gate nor the handler, claimed the stop file is read at the project root when the code reads only the projectDir `.opencode/STOP_GOAL` path, and asserted a rule the plugin does not enforce anywhere. Because the goal plugin registers its idle handler for every project it loads, opening a goal inside HQ could let the plugin inject continuation prompts that fight the Brain Bridge.
Decision: Correct the citations to the real ones, replace the prompt-enforced idle ban with the honest description of what the plugin does, add the missing `goal_set` create trigger and the task-boundary compaction trigger, and ship a tracked `.opencode/STOP_GOAL` marker so the brake is a committed control rather than a local accident. The marker brakes only the idle loop and never blocks the five agent tools.
Consequences: The executor's goal lifecycle is three writes plus resume, the compaction lane covers the task boundary, and the idle loop stays silent in HQ by an actual mechanism instead of a promise. The root `STOP_GOAL` stays git-ignored; the `.opencode/STOP_GOAL` path is negated in `.gitignore` so the marker is tracked.
Rollback: Revert the executor wording and the `.gitignore` negation, delete the tracked marker, and re-run the assembler.

## Lanes consolidated in the executor, prompt goes blind

Date: 2026-10-21
Status: accepted
Context: The lane surface first landed split across the prompt fragments and the executor, which still taught the Brain plugin machinery. The Manager ordered full separation: the prompt emits only a plan and checklist, the executor owns every lane.
Decision: Move the remaining lane knowledge (exact tool signatures, WHEN triggers, evidence-gate and busy-lease strings, todolist caps, compact parameter contract, the Brain-has-no-tools WHY) into the executor's Goal Boundary, Micro-Task Tracking, and Compaction sections, and strip the same knowledge from the prompt fragments.
Consequences: The executor is the single file the Hands needs for which plugins it owns, how to call each, why, and when. The prompt carries zero tool names.
Rollback: Revert the executor sections and restore the fragment wording, then re-run the assembler.

## Prompts are for the LLM, not the auditor

Date: 2026-10-21
Status: accepted
Context: The executor carried file and line citations into the Goal Boundary. Those pointers serve human audits, but the executor is read by the agent every turn — for the LLM they are unverifiable noise.
Decision: Strip every code reference (source files, line ranges, server paths) from the executor, keeping all tool names, signatures, triggers, caps, and error strings. History records (DECISIONS, CHANGELOG, task files) keep their citations; the lane tests now assert the absence of code references in the executor.
Consequences: The executor reads as behavior only. A regression that re-adds a pointer fails the prompt-sync gate.
Rollback: Restore the citations from git history.

## Free-tier bash gate documented

Date: 2026-10-17
Status: accepted
Context: Upstream free-tier models discriminate by request-body tool list. Agents omitting bash receive 403 FreeTierError on free-tier models.
Decision: Document bash requirement in agent docs. Add free-tier smoke test to the review checklist. Make no permission changes.
Consequences: Agents intended for free-tier use keep bash. Hardening uses prompts and review, not tool removal.
Refs:

- https://github.com/anomalyco/opencode/issues/50627
- https://github.com/anomalyco/opencode/issues/53347
- https://github.com/anomalyco/opencode/issues/53885
- https://github.com/anomalyco/opencode/issues/54744
- https://github.com/anomalyco/opencode/issues/52880
- https://github.com/anomalyco/opencode/issues/49592

## Subagent Delegation Names the Session Tool

Date: 2026-10-27
Status: accepted
Context: The executor told the Hands to delegate discovery "using your `task` tool". No tool by that name exists in the session; delegation runs through the `subagent` tool. The sentence was inherited from another runtime's vocabulary.
Decision: Name the `subagent` tool explicitly. One-word-class fix; delegation targets and the 4-agent cap are unchanged.
Consequences: The delegation instruction resolves to a real tool. No behavior change beyond the name.
Rollback: Restore the prior sentence from git history.

## Prompt-refactor matrix row gains the execute pass

Date: 2026-11-02
Status: accepted
Context: The Skill Auto-Loading Matrix bound prompt-refactor to validate-translate-expand-structure with no execute step, and the Direct Input pipeline ended at Plan & Halt, so a refactored prompt had no instruction carrying it into execution.
Decision: Extend the matrix row to validate-translate-expand-structure-then-execute and add the After-Deliver execute sentence to the Direct Input protocol: the formatted prompt runs as the live instruction under plan approval, Zero-Autonomous-Commit, QA, and closure gates.
Consequences: Refactor-then-execute is one bound pass; Step 2 cannot authorize commit or push.
Rollback: Restore the prior matrix cell and drop the Direct Input sentence.

## Unified Context Manifest and Code Mode Tool Execution Protocol

Date: 2026-11-06
Status: accepted
Context: Discovery returned prose summaries, the Hands fed prose `[fed-context]`, and the Brain correctly re-emitted `missing_context` — a grounding deadlock. Separately the bridge accepted `context_paths` but the sufficiency check ignored server-side `[path-injected:` bodies and the combined prompt dropped the rendered paths block, so grounded turns were falsely warned.
Decision: Discovery ends every report with one canonical machine-readable `### Context Manifest` (`Context-Paths:` with one `- path/to/file.ext#Lstart-end` entry per path, no bracketed inline-list alternative); the executor extracts it into `brain_turn(context_paths=[...])`, documents the Code Mode Tool Calling Protocol (`tools.<server>.<tool>` via `execute`), and normalizes non-English input to technical English before planning. The bridge folds rendered paths into the diagnostic prompt and grounds on an explicit server-derived flag, so a user-typed marker cannot spoof it. Fragments, system role, and `AGENTS.md` drop the Manager-as-courier model; prompt rebuilt to `9.71.0`.
Consequences: Fed retries arrive verifiable; sufficiency warnings fire only on truly ungrounded plan turns. Prompt-sync tests pin the canonical manifest structure, the discovery-summary parity, and the Code Mode section; bridge behavioral tests pin spoof-vs-rendered grounding.
Rollback: Revert the agent/fragment/bridge hunks, restore the version fragment, rebuild the prompt, and drop the new tests.

## Hands-driven QA/review chaining in both modes (QA round 2)

Date: 2026-11-06
Status: accepted
Context: The courier-model cleanup left manual-mode instructions telling the Manager to copy task files and QA/review prompts between the Hands and the Brain (both 09 summaries, the QA/Reviewer/Architect personas, the 02 role delivery line, and the 19 MODE declaration), while the executor already assigns `brain_turn` invocation to the Hands in both modes with the Manager gating approvals only.
Decision: The Hands invokes QA/review turns itself in manual mode too; the Manager only gates approvals and Relay questions. Fence expectations for manual XML delivery stay. A prompt-sync test fails on any Manager-ferries-task-text wording in the shipped prompt. No version change (still 9.71.0).
Consequences: One handoff contract across modes; manual turns no longer stall on human ferrying. Follow-up done under O1: the root notify step now reports the staged `tasks/qa/` path with QA/review chained.
Rollback: Restore the Manager-copy sentences from git history and drop the handoff test.

## Manual mode line + mismatch active voice (QA round 4 follow-up)

Date: 2026-11-06
Status: accepted
Context: The manual `brain_turn` mode line still ordered copy-paste relay output, and the combined mismatch summary used passive voice ("is chained") without directing the Hands to call.
Decision: Manual mode line forbids task-ferrying relay text and names Hands-direct QA/review invocation with approvals-only Manager role, mirrored in the mode-line memory shard and the bridge runbook. Mismatch summary converted to active voice. Handoff test extended to forbid the old mode-line phrase and pin the active-voice sentence. No version change.
Consequences: Emission contract matches the handoff contract in both modes.
Rollback: Restore the prior mode-line sentences and the passive mismatch line; drop the added assertions.

## Mismatch branch directs the invocation (QA round 5, autopilot O1)

Date: 2026-11-06
Status: accepted
Context: The combined mismatch summary output a sentence claiming a revised-plan turn was chained, without directing the Hands to invoke `brain_turn` with the discovery manifest first.
Decision: The branch now orders the Hands to invoke the revised-plan turn with the manifest via `context_paths` before stopping with the status message. The handoff test pins the directive sentence. No version change.
Consequences: A halted combined task always produces a grounded replan turn instead of an ungrounded claim.
Rollback: Restore the claim-only sentence and drop the directive assertion.

## Conditional/summary mismatch paths reconciled (QA round 6, autopilot O1)

Date: 2026-11-06
Status: accepted
Context: The conditional OTHERWISE path ordered halt-and-output-path while the summary halt branch ordered invoke-with-manifest — two incompatible next actions for the same mismatch.
Decision: Both paths direct the Hands to invoke the revised-plan turn with the discovery manifest via `context_paths`. The handoff test pins both sentences and forbids the old output-path wording. No version change.
Consequences: One unambiguous mismatch behavior across the combined template.
Rollback: Restore the output-path sentence and drop the new assertions.

## DONE follows the QA/review chain (QA round 7, autopilot partial O1)

Date: 2026-11-06
Status: accepted
Context: The implementation summary declared DONE right after the QA transition while the chaining step came after, permitting an early halt before QA/review.
Decision: Step 4 now marks implementation complete with an explicit continue; a final step declares DONE only after the QA/review turn is invoked. The handoff test pins the order. The round-7 marker-provenance claim (inline `[fed-context]` spoofing) is disputed — see the task log for evidence — with no behavior change. No version change.
Consequences: The summary sequence cannot terminate before the chain runs.
Rollback: Restore the early DONE sentence and drop the order assertion.

## OpenUI programs are validated before render

Date: 2026-11-18
Status: accepted
Context: A render call shipped a `Table` row whose first cell was a one-element array instead of a plain string, and the renderer rejected the block with an arity-style diagnostic. Native issue 6813 documents the same failure class: a stray bracket produced "takes 2 arg(s), got 3" and was closed as invalid after the reporter confirmed the source defect. The executor's Output Contract named the components but gave no signatures, cell-type rule, or pre-render check, so the mistake had no contract-level guard.
Decision: Add an OpenUI validity gate to the executor's Output Contract with exact positional signatures for `Stack`, `Table`, `Callout`, `Steps` and `KeyValue`; require plain string or number cells; ban named arguments; require bracket balance and one statement per line; and read any diagnostic from the submitted source rather than its wording. Mirror the same rule into the hands-protocol fragment and pin both with regression assertions.
Consequences: The agent checks the program before sending it, so the known nested-cell and stray-bracket defects are caught at authoring time. A failed render is fixed at the source once instead of being retried verbatim. Version bumped with artifact regen.
Rollback: Remove the executor subsection, the fragment paragraph, the regression assertions, and restore the prior version; regenerate the prompt from fragments.

## `openchamber_render` calls pin the envelope, not just the program

Date: 2026-11-22
Status: accepted
Context: The OpenUI validity gate constrained the `openui-lang` program but never the tool-call envelope. A real render call failed with `parameters: Expected object` because the agent passed a JSON-encoded string instead of an object. The executor's Output Contract also described `ui` and `html` as flat fields, contrary to the tool's `action` + `parameters` schema, so the wording itself invited the mistake.
Decision: Add a call-envelope subsection before the program gate with the exact `action: "render.page"` / `parameters` object shape, an envelope self-check (object not string, one payload, `awaitAnswer` only for answer-bearing choices, direct call not `execute`), and a rebuild-not-retry rule. Correct the Output Contract wording to place `ui`/`html` inside `parameters`. Mirror the rule into the hands-protocol fragment.
Consequences: Both the program and the envelope are validated before a render call. A stringified `parameters` is recognized from its diagnostic and rebuilt rather than retried. Version bumped with artifact regen.
Rollback: Remove the executor subsection, the fragment sentence, the regression assertions, and restore the prior version; regenerate the prompt from fragments.

## META 417: Context Map, plan gate, and topology reconciliation

Date: 2026-11-22
Status: accepted
Context: The 67-finding audit (24 HIGH) showed the Brain plans from assumed context when no map is attached, the Hands can self-approve a plan on direct input, and five surfaces assert different topologies. The direct-input path bypassed both the Planning Gate and the context feed.
Decision: Add the mandatory Context Map Before Brain Calls contract (turn classes A/B/C, audit line, forbidden shapes) to the executor, with the discovery agent persisting the tree and the READMEs carrying the invariant. Add the plan-before-implementation gate on direct Manager input and the context-before-plan rule for the Brain. Reconcile topology (superseded-note on the courier ADR, single finalization sequence, per-autonomy mode templates). Consolidate approval literals with 13-constraints.md canonical. Version fragment 9.92.0, prompt regenerated, 14 new regression assertions plus 8 QA-round assertions (66 total at that round), plus the reopen-round assertions recorded in the task file and summarised in `prompts/fragments/DECISIONS.md` ADR-015.
Consequences: Every planning/verdict `brain_turn` carries a verified map; direct input cannot skip the Brain plan; one topology, one finalization path, one approval home.
Rollback: Revert the contract sections and restore the prior version; regenerate the prompt from fragments.

## META 417 second QA round: AGENTS.md single home

Date: 2026-11-22
Status: accepted
Context: Second QA found the context-map rule in two places inside `AGENTS.md` (guardrail plus bootstrapping sentence) and a duplicate bullet in the governance audit template.
Decision: Keep CONTEXT BOOTSTRAPPING as the single home in `AGENTS.md`; delete the guardrail duplicate and the template duplicate.
Consequences: One home per rule in every file the META touched.
Rollback: Restore the deleted lines from git history.

## META 417 final review: discovery agent noise strip

Date: 2026-11-23
Status: accepted
Context: Approved plan phase P6 under finding W17 directed stripping model-unverifiable embedding internals from `agents/cognitive-discovery.md`. The line survived unedited with no recorded deferral rationale, which reads as an omission rather than a decision.
Decision: Strip the embedding internals (model name, dimensions, chunk constants, RRF k, collection name, line-order anchor), keep every tool name and the `create_tree_report` capability, and add a one-line rationale for `query_graph`. Scope the fragments README invariant so it claims only what is true of the validation phase, with finalization owned by the executor.
Consequences: The discovery agent carries no constant the model cannot verify. Worked examples are validation-complete but their summary is illustrative; the executor's finalization sequence supplies the transition. Four residuals (I27-I30) registered as follow-up documentation debt.
Rollback: Restore the prior `custom_context.*` bullet from git history and the prior README invariant.

## Canonical user-facing response rule in both agents

Date: 2026-11-23
Status: accepted
Context: The executor carried two competing numeric length budgets and a duplicated answer-first clause, while the discovery agent ended with a softer wording; both diverged from the shipped prompt contract.
Decision: Both agent contracts now carry the Manager-Facing Concision Contract verbatim, with the executor's duplicate bullets retired and its Output Contract phrase aligned; the retired Type Drift Sentinel sentence now assigns the gate to manual review.
Consequences: One user-facing response rule across prompt, executor, and discovery agent; internal channels and frozen pipeline strings stay comprehensive and unchanged.
Rollback: Restore the prior bullets and final sentence from git history, decrement the version marker to 9.93.0, regenerate the prompt, and re-run both lints.

<!-- provenance: tasks/in-progress/423-portable-release-omitted-output-brain-skill.md -->

## Mandatory omitted-output recovery gate

Date: 2026-11-24
Status: accepted
Context: The executor mentioned cache retrieval but did not require recovery before acting on important omitted output, and it mixed three distinct loss paths.
Decision: Add a mandatory gate separating Smart Compact cache omission, Code Mode truncation, and Brain output-address stubbing, with bounded retries and live-file checks for cached code.
Consequences: Important plans, verdicts, XML blocks, and evidence are recovered before use; an unrecoverable loss is logged and surfaced instead of guessed.
Rollback: Remove the gate section and its two cross-references, then regenerate the prompt and re-run the suite.

<!-- provenance: tasks/in-progress/424-raw-first-brain-output.md -->

## Reject-shaped Brain reports preserve raw output

Date: 2026-11-24
Status: accepted
Context: Strict XML rejection previously replaced the provider answer with a compact preview before persistence, destroying the only raw copy and forcing a divergent re-emission.
Decision: The executor now reads artifact `full_output` for reject-shaped reports and runs one deterministic parse helper before deciding whether complete XML is executable or a re-emission is required.
Consequences: Hands can inspect the entire Brain answer without allowing malformed XML to execute; marker prefixes and bounded recovery remain unchanged.
Rollback: Remove the reject-to-raw route and helper command from the recovery gate and Brain result section, then regenerate the prompt and re-run the suite.

<!-- provenance: tasks/in-progress/450-dual-mode-code-switch-hands-and-mcp-fixes.md -->

## Manual Mode Protocol

Date: 2026-12-07
Status: accepted
Context: Manual courier execution was words-only in the agent files while the prompt layer already shipped a manual artifact. Without a code-backed switch the Hands could still call `brain_turn` in a manual session, and discovery defaulted to a heavy multi-subagent scan for small questions.
Decision: The executor checks `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override, fails safe to manual, and gains a mechanical XML section with a batched `custom_context` fast path and fenced QA/review handoffs. The discovery agent uses one or two batched calls by default. Automatic-mode sections stay intact and are labeled as such; all tested invariants are preserved.
Consequences: Manual sessions run without bridge transport and produce a saved report path plus Context Manifest. Automatic sessions keep the Brain bridge and Context-Map contract. Marking the automatic headings does not change their tested literals.
Rollback: Remove the Manual Mode Protocol section, restore the original mode wording, and re-run the executor and prompt-sync suites.

<!-- provenance: tasks/in-progress/452-memory-cleanup-500k-smart-compact-and-global-sync.md -->

## 500k SmartCompact tuning and mandatory post-task reset

Date: 2026-12-08
Status: accepted
Context: The Hands model is capped at 500k tokens, but the repo config used a 1M denominator with 200k/120k/160k lines that never fired early enough, and finished-task payloads lingered between tasks.
Decision: Tune `.opencode/smart-compact.jsonc` to 500k (`autoTrimRatio 0.20`, `warnAtTokens 90000`, `emergencyAtTokens 150000`, `preserveRecentTurns 1`, `taskMaxChars 2048`, `purgeErrors.turns 2`, `stripReasoning.thresholdChars 300`, `emergencyBudgetRatio 0.5`), and add a mandatory post-task `compact_context` reset (`keepTurns: 0`, `mode: "compact"` or `"trim"`) plus a pre-handoff trim to the executor's Manual Mode Protocol.
Consequences: Bulky tool output trims early without losing originals, and each task starts with a clean context. LLM.txt, docs/compaction.md, and the memory shards are aligned to the same numbers.
Rollback: Restore the prior 1M/200k config and executor wording, then re-run the prompt-sync suite.

<!-- provenance: tasks/in-progress/453-manual-mode-single-file-discovery-and-concise-handoff.md -->

## Single-file Manual Mode discovery handoff

Date: 2026-12-08
Status: accepted
Context: Manual courier discovery produced several report files and a `Context-Paths` manifest in chat, but the external Brain has no filesystem access, so manifests without file bodies were useless and the Manager had to ferry verbose prose.
Decision: The executor, discovery agent, and both agent READMEs now bind Manual Mode to ONE `custom_context.read_source_files` bundle (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`) and a one-line path-only reply. Automatic Mode keeps the `### Context Manifest`, `Context-Paths`, and `Context-Map` contracts unchanged. Subagent delegation for discovery is scoped to Automatic Mode or an explicit wide map.
Consequences: One self-contained file travels to the external Brain; no separate tree, graph, or signature reports and no manifest in Manual Mode chat. Prompt-sync tests pin both modes.
Rollback: Restore the prior fast-path and manifest paragraphs in both agents and the READMEs, then re-run the prompt-sync suite.

## OpenChamber render tools removed from the executor contract

Date: 2026-12-12
Status: accepted
Context: The executor's Output Contract required every Manager-facing handoff with 3+ items to render through `openchamber_render` (an `openui-lang` program with a strict call envelope and validity gate). The Manager approved dropping OpenChamber entirely in favor of a Zed + ACP workspace, so the chat-render surface and its four session tools retire with it.
Decision: Replace the Output Contract with plain technical English Markdown (prose for 1-2 items, flat coded bullets or tables for 3+), delete the `openchamber_render`/`openchamber_secret`/`openchamber_notify`/`openchamber_web` tool-surface line, and pin the absence with regression tests (the `openchamber_*` names join the phantom-token catalog).
Consequences: Handoffs read as ordinary Markdown in every harness; no render call can fail on envelope or bracket errors again. Prompt-sync and tool-catalog suites fail if any retired token returns to a live surface.
Rollback: Restore the prior Output Contract block and tool-surface line from git history, remove the phantom tokens and purge tests, regenerate prompts and plugin copies.

<!-- provenance: tasks/in-progress/464-drop-openchamber-and-purge-openui.md -->

## Allow HQ global harness config directories in executor `external_directory`

Date: 2026-12-12
Status: accepted
Context: `agents/cognitive-executor.md` gated all `external_directory` access as `ask` except `/tmp/**`. Multi-harness sync and ACP tasks routinely update `~/.config/opencode/**`, `~/.config/zed/**`, `~/.config/systemd/user/**`, `~/.cursor/**`, `~/.grok/**`, and `~/.gemini/**`, causing interactive prompts that block non-interactive XML execution.
Decision: Add explicit `external_directory` `allow` rules in `agents/cognitive-executor.md` (and `opencode.json`) for `*/.config/opencode/**`, `*/.config/zed/**`, `*/.config/systemd/user/**`, `*/.cursor/**`, `*/.grok/**`, and `*/.gemini/**`, while keeping `*` as `ask`.
Consequences: OpenCode executor tasks can sync global harness configs without interactive prompts while arbitrary external directories remain gated.
Rollback: Remove the six `external_directory` allow rules from `agents/cognitive-executor.md` and `opencode.json`.

## Register OpenUI Skill in Executor Skill Auto-Loading Matrix

Date: 2026-12-12
Status: accepted
Context: The vendored `openui` skill template needs auto-loading coverage when building OpenUI applications or when the Manager explicitly requests OpenUI Lang output.
Decision: Add an `openui` row to `agents/cognitive-executor.md` under `## Skill Auto-Loading Matrix`, keeping default handoffs in plain technical English Markdown.
Consequences: The executor loads `openui` on explicit OpenUI triggers while preserving the purged OpenChamber/chat-render contract.
Rollback: Remove the `openui` row from `agents/cognitive-executor.md` and rebuild multi-harness plugins.

## Document tri-mode relay inbox pointers in the executor and discovery agents

Date: 2026-12-27
Status: accepted
Context: Cognitive mode `relay` already routes `brain_turn` through the loopback Brain ACP Chat relay, but the executor and discovery agents still described only manual and automatic operation. Hands therefore had no inbox-pointer or fail-closed relay-code contract.
Decision: Teach `cognitive-executor.md` to execute `tasks/.relay/inbox/` pointers, prepend `Handoff-ID:` on follow-up turns, and stop on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, and `HUMAN_GATE_REQUIRED`. Teach `cognitive-discovery.md` that automatic or relay mode feeds `brain_turn(context_paths=[...])`. Keep viewer package names and task numbers out of both agent files.
Consequences: Generated harness executor copies inherit the same relay protocol after rebuild. Manual-mode locks and the concision contract stay unchanged.
Rollback: Revert the relay bullets, headings, and discovery mode sentence, then rebuild harness bundles.

<!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->

## Authorize inbox-pointer Relay Mode and zero-copy-paste QA review chaining

Date: 2026-12-27
Status: accepted
Context: Host relay mode can be active while git-tracked cognitive mode stays `manual` and the Hands shell leaves `COGNITIVE_MODE` unset. The executor still told Hands to call `brain_turn` only when relay mode was already visible locally, so inbox-delivered work stopped for a Manager copy-paste QA handoff.
Decision: A validated `Execute relay handoff tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes Relay Mode for that handoff. Hands prepends `Handoff-ID:` and chains QA and Code Review through `brain_turn`. Manual Mode fallback happens only when `brain_turn` returns `MODE_LOCKED_MANUAL`. Stop conditions remain `HUMAN_GATE_REQUIRED`, `RELAY_PAUSED`, and `MODE_LOCKED_MANUAL`.
Consequences: Generated harness executor copies inherit the chaining rule after rebuild. Global harness reinstall stays a post-closure operator step when a handoff forbids host writes.
Rollback: Revert the inbox-pointer sentences and the chaining rule, then rebuild harness bundles.

<!-- provenance: tasks/in-progress/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md -->

## Retire Relay Mode and dual-mode prose in favor of one direct workflow

Date: 2026-12-29
Status: accepted
Context: Maintaining both Relay Mode (`brain_turn`, `relay_v2`, `.opencode/cognitive-mode.json`, `inbox` pointers) and Manual Courier Mode added redundant prose and conflicting instructions across `agents/cognitive-executor.md`, `agents/cognitive-discovery.md`, `AGENTS.md`, and all generated harness copies.
Decision: Remove all Relay Mode, `brain_turn`, `COGNITIVE_MODE`, `cognitive-mode.json`, `relay["hands_action"]`, and `Manual Courier Mode` branching. Document one direct workflow: Brain produces fenced XML in Brain ACP Chat (or any chat), Manager approves plans (`Approved`) and closures (`Approved for closure` / `Close task`, pasted above closure XML in the Hands chat) and relays saved `context-reports/*.md` / `tasks/qa/*.md` paths. Update MCP server count from `8` to `7`.
Consequences: Regenerated `system-prompt.md` and all 8 harness bundles carry one unambiguous contract with zero dead relay tooling references.
Rollback: Revert the single-mode simplification commit and rebuild prompt and harnesses.
