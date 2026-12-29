# Slice: agents

## Duties

Defines the two OpenCode agent personas for the Cognitive Lead HQ: primary executor and read-only discovery subagent, including permissions, execution discipline, and Kanban rules.

## Files

- `cognitive-executor.md` — Primary execution engine persona (XML task execution, ZAC, Kanban lifecycle).
- `cognitive-discovery.md` — Read-only context-gathering subagent (MCP-first scans, no edits).

## Key Risks & Invariants

- Permission drift: executor allows edit/question, discovery denies edit/bash; never invert.
- Persona changes must stay in sync with `system-prompt.md` fragments and `prompts/` sources.
- Plan approval surface: an approval question is only valid after the full plan body is visible in the same turn, and the question payload repeats it. A bare "Approve the plan?" ask is a protocol bug.
- Discovery compilation invariant: discovery compiles one self-contained `context-reports/*.md` file via `read_source_files` and returns only that single path line (no `### Context Manifest` or `Context-Paths` prose in chat).
- Code Mode execution standard: all 7 MCP servers run under `codemode: true`; every tool call routes through `execute` as `tools.<server>.<tool>` with `project_root` on each call.
- Manager-facing output contract: plain, technical English Markdown (flat bullets/tables for 3+ parallel items); OpenChamber is retired (OpenUI remains an active skill and renderer).
- Always-English hard gate: the executor thinks, logs, and replies only in simple technical English, never mirrors non-English input, and loads `prompt-refactor` first for non-English, mixed-language, voice-dictated, or raw informal direct messages. Standalone English approval literals bypass that gate unmodified. This contract ships in every generated harness executor copy.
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

## Single-Mode Workflow Protocol

The Hands executes Brain-issued XML mechanically, compiles ALL discovery context into ONE self-contained `context-reports/*.md` file via one `custom_context.read_source_files` call, and hands fenced QA/review prompts to the Manager. Closure requires a standalone Hands-chat approval literal (`Approved for closure` or `Close task`) outside the closure XML, directly above or alongside that XML. Closure XML Step 1 records the relayed `QA_PASSED` and `PO_REVIEW_PENDING` verdicts plus the approval timestamp, and any required full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` must pass with exit code 0 before move and `custom_context_commit_and_clean_task`. The only discovery reply is ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` SmartCompact is tuned for a 200k Hands window with lossless auto-trim at 20% (~40k) and a mandatory post-task `compact_context` reset. The Manager talks directly to zero-tool `cognitive-brain` subprocesses via the loopback ACP Brain chat (`brain-viewer/`) or interactive `*-brain` launchers (all free of auto-approve flags).
