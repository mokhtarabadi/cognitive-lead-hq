# Architectural Decisions: skill-templates

## [2026-12-29] ADR-016: Retire brain-orchestration skill template

- **Context:** `skill-templates/brain-orchestration/SKILL.md` had zero runtime imports, duplicated workflow rules already enforced by unified `system-prompt.md` and `docs/architecture.md`, and multiplied into generated copies across five harnesses.
- **Decision:** Delete `skill-templates/brain-orchestration/`, remove its contract test and skills-registry bullet, update canonical skill counts (`27 -> 26` HQ skills, `28 -> 27` Cursor/Grok/Gemini skills, `248 -> 243` generated harness files), and enforce its absence in `tests/test_prompt_sync.py`.
- **Consequences:** Zero redundant skill copies remain in `harnesses/` or host skill directories, while unified `system-prompt.md` remains the single authoritative Brain workflow specification.
- **Rollback:** Restore `skill-templates/brain-orchestration/SKILL.md`, its registry entry, and `tests/test_brain_orchestration_skill.py`, then re-run `assemble_system_prompt.py` and `build_antigravity_plugin.py`.

## [2026-12-27] ADR-015: Brain orchestration skill describes the unified prompt

- **Context:** The portable Brain orchestration skill still routed `brain_turn` stages through a stage manifest and described `automatic` as a live third cognitive mode.
- **Decision:** Point portable authority at the deployed runbook and the unified system prompt. Keep admitted stage names for preflight. Describe `manual | relay`, and state that legacy `automatic` fails closed to `manual`.
- **Consequences:** Downstream harnesses no longer learn a retired stage-artifact route or a live automatic provider path from this skill.
- **Rollback:** Restore the stage-manifest routing sentence and the three-mode paragraph.

## [2026-12-27] ADR-014: Versioning profile gates one system prompt

- **Context:** The harness profile still told releases to regenerate stage-scoped prompt artifacts after a prompt-source change.
- **Decision:** Keep the portable SemVer and changelog core. The harness profile now verifies `<system_version>` on `system-prompt.md` only. Stage-artifact regeneration is no longer a release requirement.
- **Consequences:** A release that changes prompt sources regenerates and freshness-checks the unified prompt. Portable templates stay free of HQ paths.
- **Rollback:** Restore the stage-artifact sentence in the harness profile.

## [2026-10-06] ADR-001: Initial Slice Baseline

- **Context:** Baseline documentation initialized via init-folder-docs.
- **Decision:** Adopting Living Folder Docs standard for this component.
- **Consequences:** All future structural or contract changes must be recorded here.
- **Rollback:** N/A (baseline adoption).

## [2026-10-21] ADR-002: Telegram Message Formatting Is a Skill, Not an Inline Rule

- **Context:** The Telegram MCP server does not behave like the Bot API — `parse_mode: "Markdown"` strips code fences without creating entities, `*bold*` stays literal, payloads over 4096 characters fail with an opaque `GEN-ERR-184`, U+200C ZWNJ is dropped on the read path, and `send_message` has no `topic_id` so it lands in General. Without a shared rule, each Telegram skill re-derives (or ignores) the behavior and messages render broken.
- **Decision:** Add a dedicated `telegram-message-format` skill holding the nine binding authoring rules, the message templates, and the pre-send checklist. The two Telegram skills load it in their mandatory-skill phase; the HQ evidence document `docs/telegram-message-formatting.md` stays the reference the skill points at.
- **Consequences:** One place owns Telegram render correctness; the skill is discoverable through the agent skills registry and loadable on demand by any agent that sends a Telegram message. The template stays project-agnostic — no HQ paths, task numbers, or chat ids inside it.
- **Rollback:** Delete `skill-templates/telegram-message-format/`, remove the registry line, the skill-matrix row, and the skill references from the two Telegram skills.

## [2026-10-27] ADR-003: doc-coauthoring Goes Runtime-Neutral

- **Context:** The skill was written for another agent runtime: it named `Claude` in 22 places, `create_file`/`str_replace` for edits, Claude Artifacts for drafting, Claude-settings connectors for integrations, and `claude.ai` for reader testing. None of those exist in OpenCode sessions, so every instruction misfired.
- **Decision:** Remap to native tools: `write` creates the draft, `edit` makes every change, the `subagent` tool runs reader testing with a same-session fallback, and integrations resolve to MCP servers or pasted content. The three-stage workflow is unchanged.
- **Consequences:** The skill now executes in OpenCode without translation. A registry test fails on any reintroduced Claude-centric term.
- **Rollback:** Restore the prior SKILL.md from git history.

## [2026-11-02] ADR-004: Brief-first candidate approval in telegram-issue-sync

- **Context:** Phase 2 asked the Manager to reply with bare numeric message IDs, which are invisible in official Telegram apps, so the Manager could not join an ID to its message and risked syncing the wrong anchor.
- **Decision:** Each `question`-tool option now leads with a brief ([YYYY-MM-DD HH:MM] sender — first 80 chars, type/topic); the numeric ID stays the machine value only, and the closing prompt asks for option numbers, names, or All, with a numbered-list manual fallback and server-side number-to-ID mapping.
- **Consequences:** The Manager picks by visible brief instead of transcribing IDs; the sync registry still keys on numeric IDs.
- **Rollback:** Restore the prior Phase 2 steps from git history.

<!-- provenance: tasks/in-progress/422-regenerate-stage-prompts-every-release.md -->

## [2026-11-24] ADR-005: Stage-artifact regeneration is conditional and project-agnostic

- **Context:** A release omitted stage-prompt regeneration and shipped stale scoped prompts. The reusable versioning skill needed to prevent the same class of omission without embedding HQ-specific paths or commands.
- **Decision:** Add a conditional rule: repositories that generate stage-scoped prompt artifacts must regenerate the full set and pass their freshness gate before deployment. Concrete commands remain in the owning repository's docs and scripts.
- **Consequences:** Downstream projects receive the safeguard only when their architecture has stage artifacts. The template stays portable and contains no HQ scaffolding.
- **Rollback:** Remove the conditional item from the versioning skill and restore the prior Phase 2 numbering.

<!-- provenance: tasks/in-progress/423-portable-release-omitted-output-brain-skill.md -->

## [2026-11-24] ADR-006: Portable release core plus optional harness profile

- **Context:** The release skill hard-coded HQ files and tools, so downstream projects inherited instructions that did not apply to their repository.
- **Decision:** Split universal release rules into a portable core and move HQ safeguards into a clearly labeled optional Harness Profile. Add a new Brain orchestration template that names the deployed runbook and stage manifest instead of HQ repository paths.
- **Consequences:** Downstream projects receive portable release and Brain guidance. Portability is test-enforced for both templates; harness safeguards remain available where required.
- **Rollback:** Restore the prior skill bodies, remove the Brain template and registry row, and delete the two portability tests.

<!-- provenance: tasks/in-progress/424-raw-first-brain-output.md -->

## [2026-11-24] ADR-007: Brain skill describes raw-first deterministic recovery

- **Context:** The portable Brain skill described pointer recovery but not the raw-before-triage guarantee or the shared deterministic helper.
- **Decision:** Add one portable sentence stating that the deployed bridge preserves raw provider text and exposes one deterministic parse helper, so rejected extraction never hides the complete answer.
- **Consequences:** Downstream users know to read the artifact and validate with the helper before re-emitting, without inheriting HQ repository paths.
- **Rollback:** Remove the added sentence and regenerate the affected skill copy.

<!-- provenance: tasks/in-progress/450-dual-mode-code-switch-hands-and-mcp-fixes.md -->

## [2026-12-07] ADR-008: Dual-mode skill contracts and justification-only refactoring

- **Context:** Skill templates described a single automatic path: search always fed `brain_turn`, task generation always invoked it, and the audit skill treated every Brain call as mandatory. The prompt layer had already shipped a manual courier mode, so templates contradicted the enforced switch. `prompt-refactor` also instructed the target model to emit a banned reasoning-extraction tag.
- **Decision:** Branch `code-search`, `01-generate.md`, and `governance/audit.md` on `.opencode/cognitive-mode.json`: manual mode hands a report path or fenced QA/review prompt to the Manager, automatic mode keeps `brain_turn(context_paths=[...])`. Keep the cognitive-mode config in the audit scope-confinement ignore list. Replace `reasoning_log` in `prompt-refactor` with the four-field `<justification>` contract. Sync both installed skill copies.
- **Consequences:** Templates no longer force automation in a locked project, and downstream users get a portable manual path. The banned tag is gone from the refactor template and its installed copy.
- **Rollback:** Restore the unconditional `brain_turn` wording in the four templates and both installed copies, and re-run the prompt-sync suite.

<!-- provenance: tasks/in-progress/451-prompt-composer-docs-and-global-sync.md -->

## [2026-12-07] ADR-009: Brain-orchestration documents the code-backed dual-mode switch

- **Context:** The portable Brain orchestration skill framed manual vs autopilot purely as approval posture while the platform added a code-backed `manual`/`automatic` mode switch. The skill would otherwise contradict the enforced `MODE_LOCKED_MANUAL` lock.
- **Decision:** Add a portable note that a project mode setting selects external courier vs MCP bridge, manual returns fenced XML plus a report handoff, automatic runs `brain_turn`, and `MODE_LOCKED_MANUAL` means no Brain call. Keep every reference deployment-contract, not HQ repository paths.
- **Consequences:** Downstream harness projects get accurate dual-mode guidance; portability tests still reject HQ-specific paths.
- **Rollback:** Remove the added paragraph from `## Modes and Approvals`, the README note, and this ADR; re-sync the installed copy.

## [2026-12-12] ADR-010: Vendor Single-File OpenUI 1.3 Blueprint (`openui/SKILL.md`)

- **Context:** Downstream projects and on-demand visual previews need OpenUI 1.3 and OpenUI Lang 1.0 guidance without reintroducing retired OpenChamber chat-render mandates or exceeding Antigravity's 23 KB per-skill cap.
- **Decision:** Add a single-file `<18 KB` `skill-templates/openui/SKILL.md` blueprint covering `@openuidev/*` (React, Vue, Svelte, Angular, Channels), SwiftUI, Jetpack Compose, `openui-server`, and OpenUI Lang 1.0 grammar, scoped strictly to OpenUI projects or explicit Manager requests.
- **Consequences:** All 26 skill templates fit cleanly within Antigravity's per-file limit without reference splitting, while default HQ Brain/Hands handoffs remain plain technical English Markdown.
- **Rollback:** Delete `skill-templates/openui/`, remove the registry and matrix rows, and rebuild multi-harness plugins.

## [2026-12-27] ADR-011: Voice normalization in prompt-refactor and OpenUI visual composition playbook

- **Context:** Voice-dictated and mixed-language input needed portable disfluency, backtracking, and technical-token rules. On-demand OpenUI chat previews also needed a compact composition order without dropping the HQ Chat Boundary or exceeding the 23,000-byte cap.
- **Decision:** Add a Voice-to-Text and Mixed-Language Normalization subsection to `prompt-refactor` before translation. Keep the template always-English, free of HQ repository paths, and able to bypass standalone English approval literals. Append a Visual Composition Playbook to `openui/SKILL.md` that uses existing OpenUI 1.3 signatures and stays strictly under 23,000 bytes.
- **Consequences:** Downstream projects get the same voice-normalization workflow. OpenUI previews can open with header, KPI strip, callout, table, and steps without changing default Markdown handoffs.
- **Rollback:** Remove the new prompt-refactor subsection and OpenUI playbook section, then rebuild harness skill copies.

<!-- provenance: tasks/in-progress/510-prompt-and-executor-upgrades-v9-105-0.md -->

## [2026-12-27] ADR-012: Tri-mode skill awareness and basename-anchored task ID scan

- **Context:** Portable skills still described only manual and automatic mode after relay became a code-backed cognitive mode. The kanban ID scan also grepped full `find` paths, so a numeric directory name could mint a false next ID.
- **Decision:** Document `relay` beside `manual` and `automatic` in `brain-orchestration`, `code-search`, task generation, and the governance audit, while keeping every manual-mode lock. Change the kanban ID command to `find tasks/ -type f -name "*.md" -exec basename {} \;` before the numeric grep. Keep HQ repository paths out of the portable brain-orchestration template.
- **Consequences:** Downstream skills can describe relay without unlocking manual mode. ID discovery matches the generator template and ignores directory-name digits.
- **Rollback:** Restore the dual-mode sentences and the previous `find ... | grep` ID command, then rebuild harness skill copies.

<!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->

## [2026-12-27] ADR-013: Opt-in retrospective digest in the archive template

- **Context:** Milestone archive runs had no portable reminder that a retrospective digest exists, and an unguarded export would violate Manager approval.
- **Decision:** After Memory Validation, archive Step 6b may offer `build_retrospective_digest` only if the Manager asks for a retrospective. The template never modifies files or calls `export_hq_sensor_issue` with `dry_run=False` without explicit Manager approval. No HQ repository slug and no harness literals are added. The skill count stays 27.
- **Consequences:** Downstream archive runs can surface a read-only digest without creating a 28th skill or filing issues autonomously.
- **Rollback:** Remove Step 6b from `skill-templates/kanban-lifecycle/templates/04-archive.md` and rebuild harness skill copies.

<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->
