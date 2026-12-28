# Architectural Decisions: prompts

## [2026-12-28] ADR-009: Relay rule-violation forwarding and gated T2 global sync (`v10.0.2`)

- **Context:** Relay validation halts printed `RULE VIOLATION WARNING` only in the local terminal, so the Brain could not self-correct. Workspace Security and the Hands upgrade boundary also blocked every host-dir sync, including a Manager-approved T2 Path B upgrade. Cursor and Claude brain prompt copies could stay stale because U5 did not copy those files.
- **Decision:** In Relay Mode, halt the violating step and forward the exact warning through `brain_turn(include_diff=False, context_paths=[])` to the Senior Programmer, then follow `hands_action`. Keep the default outside-workspace ban. Allow Path B host sync only after explicit Manager `Approved` on a T2 plan, without restarting session-hosting daemons mid-turn. Copy the Cursor and Claude brain prompts in U5. Bump the shipped prompt to `10.0.2` and regenerate the harness bundles.
- **Consequences:** Relay rule violations return to the Brain without a Manager ferry step. An approved T2 plan can authorize documented Path B deploy commands. Unapproved runs stay preflight and read-only. Manual Courier validation still reports the warning to the Manager.
- **Rollback:** Restore the previous validation, constraint, upgrade, and U5 wording, set the version back to `10.0.1`, and regenerate `system-prompt.md` and the harness bundles.

## [2026-12-28] ADR-008: Relay execute_handoff continuation (`v10.0.1`)

- **Context:** Relay `brain_turn` returns `hands_action: "execute_handoff"` when executable XML is exported to the inbox, but Hands protocol text named only the idle wait and an unconditional discovery STOP. A later exported pointer could be read as a stop instead of the next handoff.
- **Decision:** Document that Hands executes a validated inbox pointer immediately when `hands_action` is `execute_handoff`, and idles only on `idle`, `idle_wait_for_brain_chat`, or the fail-closed relay codes. Bump the shipped prompt to `10.0.1` and regenerate the harness bundles.
- **Consequences:** Discovery and Step 9 turns continue from the returned `hands_action` without a Manager ferry step. Manual Courier discovery still returns only the report path.
- **Rollback:** Restore the previous fragment and executor wording, set the version back to `10.0.0`, and regenerate `system-prompt.md` and the harness bundles.

## [2026-12-27] ADR-007: One canonical system prompt (`v10.0.0`)

- **Context:** Dual-mode assembly kept `system-prompt.md` and `system-prompt.manual.md` in sync by filtering mode blocks. That split drifted from the live `manual | relay` topology and left stage artifacts in the release set.
- **Decision:** Assemble one `system-prompt.md` at `10.0.0`. Retire the manual twin, `prompts/stage-manifest.json`, stage artifacts, and mode tags. `--check` gates only the unified prompt and fails if a leftover mode tag or retired artifact remains.
- **Consequences:** Manual Courier and Brain ACP Chat Relay load the same prompt. Historical ADR text that quotes retired mode tags stays unchanged.
- **Rollback:** Restore the dual-mode assembler, both prompt artifacts, and version `9.106.0`.

## [2026-10-06] ADR-001: Initial Slice Baseline

- **Context:** Baseline documentation initialized via init-folder-docs.
- **Decision:** Adopting Living Folder Docs standard for this component.
- **Consequences:** All future structural or contract changes must be recorded here.
- **Rollback:** N/A (baseline adoption).

## [2026-11-23] ADR-002: Canonical Manager-Facing Concision Contract

- **Context:** The same answer-first rule and competing numeric length budgets existed in four shipped places, so agents optimized locally and produced verbose, inconsistent handoffs.
- **Decision:** One canonical Manager-Facing Concision Contract in the constraints fragment, mirrored verbatim into both cognitive agents; duplicate restatements retired; audited counts and vague modality corrected in the same pass; version bumped 9.93.0 → 9.94.0 and the artifact regenerated.
- **Consequences:** User-facing replies shorten to answer, reason, next action with a five-bullet ceiling; internal channels and verbatim pipeline strings are explicitly exempt.
- **Rollback:** Revert the fragment and the two agent files, decrement the version marker to 9.93.0, regenerate, and re-run both lints and the byte comparison.

<!-- provenance: tasks/in-progress/422-regenerate-stage-prompts-every-release.md -->

## [2026-11-24] ADR-003: Stage prompts are release artifacts, not optional copies

- **Context:** A version bump left every stage artifact on the previous release while the loader accepted any existing artifact. The full prompt looked current, but stage-scoped Brain turns silently used retired rules.
- **Decision:** Treat the full prompt and every declared stage artifact as one release set. Regenerate both, compare exact bytes with the freshness gate, and deploy both. Generated stage files remain ignored; the executable gate is the enforcement.
- **Consequences:** A release that skips stage regeneration now fails loudly. Stage scoping survives while artifacts are fresh, and a stale artifact can no longer override the current full prompt.
- **Rollback:** Revert the gate and release-script changes, decrement the version marker, and regenerate from the current fragments.

## [2026-12-06] ADR-004: Dual-mode prompt assembly (`--mode manual|automatic`)

- **Context:** Manual AI Studio courier mode was a words-only prompt state with no first-class artifact; the shipped `system-prompt.md` forbade fenced XML and Manager ferrying in both modes, so external web Brains could not work first-class.
- **Decision:** Parameterize the assembler with `--mode manual|automatic` and balanced `<!--MODE:...-->` blocks in fragments/personas. `automatic` generates `system-prompt.md` + stage artifacts (bare XML, `brain_turn`); `manual` generates `system-prompt.manual.md` (fenced XML, human courier, Executive Technical Output Contract). `--check` gates both prompts and all stage artifacts. Version bumped 9.98.0 → 9.99.0.
- **Consequences:** Both topologies ship from one fragment set with zero leaked mode tags; the bridge stays the single automation path for automatic mode; manual mode is a first-class generated artifact.
- **Rollback:** Revert fragment/assembler edits to 9.98.0 sources, regenerate `system-prompt.md` + stage artifacts, drop `system-prompt.manual.md`, and re-run the suite.

## [2026-12-27] ADR-005: Same-turn brainstorm continuity, voice normalization, and bounded semantic emoji (`v9.105.0`)

- **Context:** Grounded brainstorming stopped after the seven-seat report and forced a second turn for the Step 3 Markdown Blueprint. Voice-dictated mixed-language input lacked explicit backtracking and technical-token restoration. A blanket prose emoji ban also blocked restrained status markers while approval and machine-channel guards still needed to stay strict.
- **Decision:** Ship Option O1 at `<system_version>` `9.105.0`. T1: when codebase context is already grounded, Phase 1.5 emits the winning Step 3 Markdown Blueprint in the same turn and pauses once at Step 4; absent context still halts for Discovery. T2: Step 0.7 and `prompt-refactor` strip disfluencies, resolve backtracking, and restore canonical English technical tokens. T3: language policy and every executor copy forbid mirroring non-English input and keep standalone English approval-literal bypass. T4: bounded semantic icons replace the blanket prose ban, while approval gates still reject emoji-only replies and machine channels stay plain text. Option O2 lost because it doubled harness churn. Option O3 lost because it omitted Hands executor and voice upgrades.
- **Consequences:** The Manager can review a grounded brainstorm report and its Blueprint together. Voice and mixed-language input normalize before translation without HQ path leaks. Visual scanning improves without weakening approval or audit channels. Generated prompts, stage artifacts, and harness bundles regenerate from the fragments.
- **Rollback:** Restore the previous fragment, executor, skill, and conventions sources, regenerate prompts and harnesses at `9.104.2`, and re-run the sync checks.

<!-- provenance: tasks/in-progress/510-prompt-and-executor-upgrades-v9-105-0.md -->

## [2026-12-27] ADR-006: Passive friction scan and workspace HQ export (`v9.106.0`)

- **Context:** The self-improvement protocol scanned closed tasks and changelog lines only, and the HQ export recipe wrote `--body-file` under `/tmp`.
- **Decision:** Bump `<system_version>` to `9.106.0`. Add the passive friction log and opt-in `build_retrospective_digest` to the evidence scan, keep the single governed HQ slug in fragment 21, state the 2-per-retrospective and rolling 7-day UTC caps against `tasks/.sessions/hq-sensor-exports.jsonl`, and replace the `/tmp` body file with a workspace path under `tasks/.sessions/`. `export_hq_sensor_issue` automates dry-run, dedup, caps, approval gates, and cleanup.
- **Consequences:** Retrospectives can use durable sensor signals, and HQ export stays inside the workspace with Manager gates intact.
- **Rollback:** Restore fragment 21 and `01-system_version.md` to `9.105.0`, then regenerate prompts and harnesses.

<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->
