# Slice: agents

## Duties

Defines the two OpenCode agent personas for the Cognitive Lead HQ: primary executor and read-only discovery subagent, including permissions, execution discipline, and Kanban rules.

## Files

- `cognitive-executor.md` — Primary execution engine persona (XML task execution, ZAC, Brain Bridge).
- `cognitive-discovery.md` — Read-only context-gathering subagent (MCP-first scans, no edits).

## Key Risks & Invariants

- Permission drift: executor allows edit/question, discovery denies edit/bash; never invert.
- Persona changes must stay in sync with `system-prompt.md` fragments and `prompts/` sources.
- Plan approval surface: an approval question is only valid after the full plan body is visible in the same turn, and the question payload repeats it. A bare "Approve the plan?" ask is a protocol bug.
- Brain results cross into the transcript whole: `status`, `output`, `xml_blocks` and diagnostic/`truncated` fields are never sliced, field-shaped or summarized on return. Size is managed before the call (`compact_context`, leaner prompt, `include_bundle=false`), never after.
- Discovery-fed grounding: a retry without verbatim code or `context_paths` predicts its own second `missing_context` — prose-only fed-context is a protocol violation.
- Context-Paths manifest invariant (Relay Mode only): every discovery report ends with a machine-readable `### Context Manifest` (`Tree:` line followed by `Context-Paths:` with `#Lstart-end` slices) that the executor feeds directly into `brain_turn(context_paths=[...])`. The tree report is persisted at depth 3 or deeper, capped at 400 entries, and its path is the first line of the manifest. Turn classes (A/B/C) determine map depth: Class A (plan/implementation) requires full graph+tree+manifest, Class B (review/verdict) requires diff-scoped manifest, Class C (control) is exempt. In Manual Mode no manifest is emitted: discovery compiles one self-contained `context-reports/*.md` file via `read_source_files` and returns only that path line.
- Code Mode execution standard: all MCP servers run under `codemode: true`; every tool call routes through `execute` as `tools.<server>.<tool>` with `project_root` on each call, and `brain_turn` results return whole.
- Manager-facing output contract: plain, technical English Markdown (flat bullets/tables for 3+ parallel items); OpenChamber is retired (OpenUI remains an active skill and renderer).
- Always-English hard gate: the executor thinks, logs, and replies only in simple technical English, never mirrors non-English input, and loads `prompt-refactor` first for non-English, mixed-language, voice-dictated, or raw informal direct messages. Standalone English approval literals bypass that gate unmodified. This contract ships in every generated harness executor copy.
- Relay protocol: in `relay` mode the executor reads provenance-locked inbox pointers under `tasks/.relay/inbox/`, prepends `Handoff-ID:` on follow-up `brain_turn` calls, and stops on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, or `HUMAN_GATE_REQUIRED`. A Relay rule-violation halt does not execute the violating step. It forwards the exact warning through `brain_turn(include_diff=False, context_paths=[])` and then follows `hands_action`. Manual Mode and Relay Mode are strictly separated: inbox pointers apply only when `.opencode/cognitive-mode.json` is `relay` or `COGNITIVE_MODE=relay`, and never override `manual`. After QA transition in `relay` mode, Hands chains QA and Code Review through `brain_turn` without asking the Manager to copy-paste, and falls back to Manual Mode only when `brain_turn` returns `MODE_LOCKED_MANUAL`. Agent prose names Brain ACP Chat and never couples to the viewer package name.
- Relay human-gate idle: on a Relay human gate, Hands prints one idle status line and waits for the next Brain ACP Chat inbox pointer. It does not call the shell `question` tool or relay a terminal approval. The legacy review-approval question-tool section stays scoped away from relay mode.
- Retrospective trigger: on `reflect`, `self-improve`, or `run retrospective`, the executor calls `build_retrospective_digest`, presents the read-only digest, and never exports an HQ issue with `dry_run=False` until the Manager approves that finding row and confirms the duplicate check. The target repository slug is passed at runtime and never hardcoded in the executor.
- Bounded semantic status icons: Manager-facing Markdown may use at most one restrained status icon per heading or status badge. Machine channels, verdicts, XML, commits, and code stay plain text. Approval gates still reject emoji-only replies.
- No runtime code here; changes are prompt-contract changes with system-wide effect.
- Omitted-output recovery is mandatory: important Smart Compact, Code Mode, and Brain pointer losses use distinct bounded routes before the executor acts.
- Brain raw output is immutable: reject previews never replace artifact `full_output`; Hands uses the deterministic helper and executes only complete validated XML.
- Multi-harness parity: `scripts/build_antigravity_plugin.py` regenerates `harnesses/cognitive-lead-agy/agents/` (Antigravity) plus `agents/cognitive-discovery.md` and `skills/cognitive-executor/SKILL.md` for Cursor (`harnesses/cognitive-lead-cursor/` + `.cursor/`), Grok Build (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`) verbatim from this directory with each platform's frontmatter and tool-mapping banner. After editing any agent here, rebuild, run `--check` + `agy plugin validate --strict`, and reinstall all global targets (`agy plugin install`, `~/.cursor/`, `~/.grok/`, `~/.gemini/`); if new OpenCode tools or permission rules were added, update each harness's translation rule and ZAC guard script too.

### Free-tier bash gate

Custom agents must keep bash in the tool allowlist when the agent is expected to run on a free-tier model. Upstream free-tier models classify the caller by the request-body tool list. A call without bash is treated as third-party and receives 403 FreeTierError on free-tier models. Keep bash in the list for free-tier use. Harden behavior with scoped prompts and review, not with tool removal.

Review checklist addition:

- Free-tier smoke test before release: run the agent under review with opencode run using the --agent flag on a free-tier model and confirm a normal reply with no 403. Example with a known agent: opencode run --agent cognitive-executor --prompt smoke test reply OK. Repeat for each agent file found in opencode.json.

## Manual Mode Protocol

The executor reads `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` env override. Manual mode is the default: the Hands executes Brain-issued XML mechanically, compiles ALL discovery context into ONE self-contained `context-reports/*.md` file via one `custom_context.read_source_files` call, and hands fenced QA/review prompts to the Manager. Manual courier closure never calls `brain_turn`. The block applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual`). It requires a standalone Hands-chat approval literal outside the closure XML, directly above or alongside that XML. Closure XML Step 1 records the relayed `QA_PASSED` and `PO_REVIEW_PENDING` verdicts plus the approval timestamp, and any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` must pass with exit code 0 before move and `custom_context_commit_and_clean_task`. The only discovery reply is ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` No `### Context Manifest`, `Context-Paths` prose, `brain_turn`, Seat Check, or Brain Context-Map applies while the mode is locked. Relay sections remain intact and labeled for `COGNITIVE_MODE=relay`. The discovery agent keeps the `### Context Manifest` with concrete `#Lstart-end` paths in Relay Mode. SmartCompact is tuned for a 200k Hands window with lossless auto-trim at 20% (~40k) and a mandatory post-task `compact_context` reset. In Manual Mode, the Manager talks directly to zero-tool `cognitive-brain` subprocesses via the loopback ACP Brain chat (`brain-viewer/`) or interactive `*-brain` launchers (all free of auto-approve flags).
