# Cognitive Lead AI HQ — Project Context Hub

## 🛑 MANDATORY FIRST-READ RULE

The very first file the agent MUST read before performing any task is `AGENTS.md`.
This file acts as the primary router. You MUST load and read the following documents first before executing any code changes to guarantee 100% structural and stylistic alignment:

1. `DESIGN.md` — Enforces colors, typography, layout scale, component styling, and RTL language configurations.
2. `docs/architecture.md` — Defines project structure, layer boundaries, and key data flow policies.
3. `docs/data_model.md` — Defines database entities, schemas, pointers, and object relationships.
4. `docs/conventions.md` — Defines syntax rules, naming conventions, file boundaries, and localization paths.

> **Absent-File Policy:** If a referenced core file (e.g., `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) does NOT exist in the repository, SKIP it gracefully with an explicit internal note. DO NOT HALT. DO NOT HALLUCINATE its contents. Proceed to the next step. This policy applies to all validation phases, discovery tasks, and implementation tasks.

## Project Overview

This repository is the **Single Source of Truth** for the unified multi-harness Cognitive Lead AI platform — generating one canonical `system-prompt.md` (`v10.0.2`) and 8 `harnesses/` CLI bundles from `prompts/`, `agents/`, and `skill-templates/`, alongside Python MCP servers, `services/`, and `scripts/`.

## Setup & Dev Commands

- Run custom context MCP: `mcp-context-server/.venv/bin/python mcp-context-server/server.py`
- Format Markdown: `npx prettier --write "**/*.md"`
- Canonical pytest: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`
- Targeted `mcp-brain-bridge/.venv` runs get an ABI-matched `pathspec` fallback from `tests/conftest.py`.

## Actionable Guardrails (Do's & Don'ts)

- **Don't** generate target application code (product features, user-facing apps) in this repository.
  -> **Do** write structured framework-specific SOPs and reusable Markdown templates.
  -> **Exception:** MCP servers (`mcp-context-server/`, `mcp-memory-server/`, `mcp-lint-server/`, `mcp-brain-bridge/`, `mcp-planner-server/`, `mcp-browser-server/`, `mcp-common/`), `brain-viewer/`, `zen-bridge/`, `services/`, maintenance scripts (`scripts/`), and tooling required for the Cognitive Lead AI platform itself ARE permitted. Telegram MCP lives outside this repo at `~/.config/opencode/mcp-telegram-server/`.
- **Don't** edit `system-prompt.md` without updating the version identifier.
  -> **Do** increment the version inside `<system_version>` at the very top of `system-prompt.md`, update the active task file in `tasks/`, and log a formal entry in `CHANGELOG.md`.
- **Don't** dump raw, multi-thousand-line files inline into the chat or rely on human copy-paste ferrying.
  -> **Do** generate structured context reports via `custom_context.read_source_files` and tree reports via `custom_context.create_tree_report`, extract targeted line ranges (`#Lstart-end`), and feed them directly into `brain_turn(context_paths=[...])` in Relay Mode. In Manual Mode, compile all discovery context into ONE self-contained `context-reports/*.md` file via `custom_context.read_source_files` and hand only that single path line to the external Brain; no Context-Paths manifest.
- **Do** keep technical English inside: translate user non-English input to technical English immediately upon ingestion, before planning or task generation.
- **Do** run all MCP servers under the Universal Code Mode Policy (`codemode: true` default): route every MCP tool call through the `execute` runtime as `tools.<server>.<tool>`.
- **Don't** create monolithic state files like `TODO.md` or `STATE.md`.
  -> **Do** use the decentralized `tasks/` directory with individual task files as the single source of truth.
- **Don't** make UI/UX changes without reading `DESIGN.md` first.
  -> **Do** follow `DESIGN.md` tokens always — colors, typography, spacing, and component styling come only from `DESIGN.md`. Never hard-code values. If `DESIGN.md` is missing, STOP for UI work and request it — do not proceed from memory (the Absent-File skip applies to non-UI tasks only).
- **Don't** vendor third-party frontend CSS, font binaries, or JS inside `vendor/` directories.
  -> **Do** use pinned CDNs for external frontend libraries: jsDelivr with verified SHA-384 SRI hashes for versioned CSS/JS packages, and Google Fonts v2 with `display=swap` for webfonts (zero vendored third-party frontend assets).
- **Don't** execute `git add`, `git commit`, `git checkout`, or `git push` autonomously or try to guess when to stage code — these commands are STRICTLY FORBIDDEN.
  -> **Do** execute Git commands ONLY when explicitly instructed by an Orchestrator task block. Otherwise, rely on `custom_context_qa_transition` (or `custom_context_stage_and_inject_diff` for parallel hunk isolation).
  -> **Exception:** the ONLY permitted autonomous Git operation is `git mv` for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
- **Don't** guess blindly when facing complex bugs, deadlocks, race conditions, or silent failures.
  -> **Do** utilize the `debug-instrumentation` skill to inject strategic logs and trace the runtime execution path.
- **Don't** write bash scripts without strict mode or mask errors with `2>/dev/null` on data commands.
  -> **Do** follow the Defensive Shell Protocol: `set -euo pipefail`, ban error masking, sidecar isolation for Docker backups. See `docs/conventions.md`.
- **Don't** create or modify files with python, shell, heredoc, `sed -i`, or any script.
  -> **Do** use native file-editing tools only; shell stays read-only for file content (e.g. grep, cat, diff, ls, git status). A non-unique anchor must fail loudly, never be forced. See `docs/conventions.md`.
- **Don't** perform financial mutations without snapshotting the prior state or allow nulls in monetary aggregations.
  -> **Do** follow the Universal Financial Ledger Standard: snapshot-on-write, `$ifNull` precedence, discrepancy alerting, deep config merging. See `docs/conventions.md`.
- **Don't** carry over assumptions, partial results, or architectural hypotheses from a previous task.
  -> **Do** flush context and treat every task as contextually independent (Buffer Isolation directive in validation-phase). Flushing covers working execution assumptions only — the Brain session thread persists across tasks under the active session ID (`brain_turn(session_id=...)`), so conversational context survives task boundaries while each task is still judged on its own evidence.
- **Don't** execute raw, informal, or non-English prompts directly.
  -> **Do** ALWAYS process through the Input Validation Pipeline first: Validate → Translate → Enrich → Refactor → Execute. Load `prompt-refactor` for raw, informal, non-English, mixed-language, or voice-dictated input. If the input is unclear, HALT and request clarification. NEVER proceed to task generation with unvalidated input. In Manual Mode the external Brain runs Step 0 in chat; in Relay Mode the Hands feeds direct input to a `brain_turn` planning round. (Note: If you receive a standard XML task block, skip this and execute normally).
- **Don't** attempt to resolve cross-disciplinary ambiguity within a single persona.
  -> **Do** trigger the Multi-Agent Brainstorming Loop if the Manager explicitly requests brainstorming or a task exhibits cross-disciplinary ambiguity. Interpret the `<brainstorming_session>` results in backlog tasks as non-functional guidelines that govern execution.
- **Don't** skip the execution workflow for trivial, single-file changes.
  -> **Do** traverse the full workflow for every task; keep scope minimal for trivial changes.
- **Don't** guess or assume intent from ambiguous, fragmented, or unclear Manager input.
  -> **Do** HALT immediately, output a clarification request in simple English, and ask targeted questions to confirm the exact intent before proceeding.
- **Don't** issue multi-step or large tasks without loading relevant skills and structuring work as a Goal.
  -> **Do** instruct the Hands to load all relevant skills from `<agent_skills_registry>` and treat multi-phase implementations as Goal units with explicit verification gates.
- **Don't** execute independent file scans, signature extractions, or decoupled module changes serially.
  -> **Do** spawn parallel subagents (up to 4 concurrent agents) via `cognitive-discovery` or disjoint implementation lanes for genuinely wide multi-directory/independent workstreams, avoiding subagent sprawl on focused lookups.
- **Don't** reference task numbers in Markdown prose (prompts, skills, docs, headings).
  -> **Do** reference task numbers ONLY in code comments, `CHANGELOG.md`, task files, history archives, and HTML comments. See Task-Number Reference Discipline in `docs/conventions.md`.
- **Don't** silently alter slice architecture or domain invariants.
  -> **Do** inspect the sibling `README.md` and `DECISIONS.md` before editing code in any component or vertical slice directory, and update them when domain contracts or architectural decisions change. See Living Folder Docs in `docs/conventions.md`.

## Documentation Sync Rules

When modifying this repository, you must keep these files synchronized:

1. Active task file in `tasks/` (single source of truth for current work items)
2. `CHANGELOG.md` (Keep a Changelog format)
3. `DESIGN.md` (UI/UX design system, if modified)
4. Relevant `SKILL.md` files (if structural patterns were altered)
5. **Multi-Harness Sync (OpenCode → Antigravity, Cursor, Grok Build, Gemini CLI):** OpenCode files (`agents/*.md`, `skill-templates/*/`) remain the sole source of truth. Never hand-edit generated files inside `harnesses/cognitive-lead*/{agents,skills}/`. Whenever you edit `agents/*.md` or `skill-templates/*/`, run `python3 scripts/build_antigravity_plugin.py`, verify with `--check` and `agy plugin validate --strict harnesses/cognitive-lead-agy`, and reinstall all global targets (`agy plugin install harnesses/cognitive-lead-agy`, `~/.cursor/{skills,agents,rules}/`, `~/.grok/{skills,agents,rules}/`, and the Gemini CLI extension link `~/.gemini/extensions/cognitive-lead-gemini` plus `~/.gemini/{settings.json,GEMINI.md}`; never duplicate `~/.gemini/{skills,agents,policies}/`). Whenever you add or rename OpenCode tools, MCP servers, permissions, or protocol rules, update the hand-written adapter files for Antigravity (`harnesses/cognitive-lead-agy/`, `docs/antigravity.md`), Cursor (`harnesses/cognitive-lead-cursor/`, `docs/cursor.md`), Grok Build (`harnesses/cognitive-lead-grok/`, `docs/grok.md`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`, `docs/gemini-cli.md`) as well (see `docs/conventions.md`). Keep `~/.agents/skills/` absent per the OpenCode single-global-skill-root rule. **Lifecycle split:** `LLM.txt` handles initial installation; `project-memory` (`workflows/global-install-upgrade`, `workflows/upstream-upgrade-dep-sync`) governs ongoing upgrades.

## 🛑 GATEKEEPER VALIDATION (HALT PROTOCOL)

You (the Hands) are the final gatekeeper. Before executing any implementation task, you MUST evaluate the Orchestrator's instructions against this file and any referenced specs (`DESIGN.md`, `architecture.md`, etc.). If the instructions violate project rules, ignore them. HALT immediately and output a `⚠️ RULE VIOLATION WARNING` back to the Manager explaining exactly what the Orchestrator got wrong, forcing it to self-correct.

## 🛑 CORE FILE LOCATIONS

You MUST strictly adhere to these exact paths. Do not create duplicates elsewhere:

- **Global Rules:** `AGENTS.md` (Root)
- **UI/UX Specs:** `DESIGN.md` (Root) — if absent, skip gracefully per Absent-File Policy
- **Conventions:** `docs/conventions.md` (syntax, datetime, SOLID, financial, DSP)
- **Agent Skills:** `.opencode/skills/<skill-name>/SKILL.md` (Local workspace)
- **Active Tasks:** `tasks/backlog/<task-number>-<name>.md` (backlog), `tasks/in-progress/`, `tasks/qa/`, `tasks/completed/`, `tasks/archive/`
- **Bundle Tool:** `bundle_tasks` MCP tool (`mcp-context-server/server.py`) — deterministic meta-task bundler for `kanban-lifecycle`
- **Cognitive Mode:** `.opencode/cognitive-mode.json` selects `manual` (default) or `relay`; `COGNITIVE_MODE` overrides it. Manual Mode uses `system-prompt.md` and an external Brain courier. Relay Mode uses the same `system-prompt.md` and routes `brain_turn` through the loopback Brain ACP Chat relay. Legacy `automatic` fails closed to `manual`.

## 🛑 HQ-ONLY RULES (cognitive-lead-hq — Local, NOT part of global governance)

These extensions apply ONLY inside this Headquarters repository. They are intentionally NOT enforced by the global `skill-templates/governance` skill (which is project-agnostic) and MUST NOT be audited or scaffolded in third-party projects.

- **AC/DoD Box-Checking at Implementation Time**: `prompts/fragments/09-hands_protocols.md` MUST instruct the Hands to check AC/DoD boxes (`- [x]`) during the implementation `<summary_phase>`, not defer to a closure task. The global audit skill never creates or audits this file — it is HQ-only.
- **HQ Prompt Fragment System**: The `prompts/fragments/*` directory (including `09-hands_protocols.md`), `agents/cognitive-executor.md`, `skill-templates/*`, and `09-hands_*.md` are HQ-only scaffolding. They MUST NOT be created, audited, or referenced when the governance skill runs outside this repository. Inside HQ they are the source of truth for Hands protocols; outside HQ they are `OPTIONAL — HQ-ONLY, SKIPPED`.
- **Enforcement Location**: These rules live ONLY in this `AGENTS.md`. Do NOT add them to `skill-templates/governance/SKILL.md` — that template must remain fully project-agnostic.

## 🛑 META-TASK BUNDLE LIFECYCLE

A meta-task bundles 2–6 small related tasks into one META for unified execution. This is a **fully automatic, MCP-driven** workflow (never manual copy-paste).

1. **Creation:** Manager invokes the `bundle_tasks` MCP tool with `task_ids: [id, ...]`, `title: "<title>"` and optional `dry_run`/`force`. The tool:
   - discovers `NEXT_ID` via `find tasks -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` (ALL dirs including archive, no collision)
   - validates each ID exists in `tasks/backlog|in-progress|qa|completed` (active only, archive excluded), rejects >6 without `--force`, warns if combined LOC >400
   - slugifies `--title` to kebab-case, writes `tasks/backlog/<NEXT_ID>-<slug>.md` with canonical template + `**Supersedes:** [ids]` + `**Meta:** true` + per-source verbatim appendices (`### Source Task XX: Title` with Goal/AC/TODO/Risk copied verbatim, zero omission)
   - generates `## Bundled Checklist (All-or-Nothing)` — every source AC line prefixed `[XX]`, single QA gate
2. **Auto-Archive:** unless `--dry-run`, each source file is moved via `git mv <src> tasks/archive/<src>` (fallback to filesystem `mv` + `git add` for untracked) and patched:
   - `**File:**` → `tasks/archive/<file>`, `**Status:** superseded`, `**Superseded-By:** <META_ID>-<slug>`, `**Superseded-At:** YYYY-MM-DD`, superseded footer before `## Execution Log`
   - History stays reachable: `git log --oneline --follow -- tasks/archive/<file>` — never `git rm` until META reaches `tasks/completed/`
   - Rollback: `git mv tasks/archive/<id>-*.md tasks/backlog/` + delete META
3. **Kanban:** META follows the normal lifecycle `tasks/backlog/<META>` → `tasks/in-progress/<META>` → `tasks/qa/<META>` → `tasks/completed/<META>` with one injected `Factual Git Diff`. QA is all-or-nothing: if ANY bundled criterion fails, the entire META is `QA_REJECTED`.
4. **Verification:** `bundle_tasks` with `dry_run: true` for preview, `lint_task_file` on META, `git log --follow` on archived sources

## 🛑 SKILL LOADING RULES

You MUST follow these skill loading rules in every session:

- **Kanban Lifecycle Skill:** Before creating any new task file, you MUST load the `kanban-lifecycle` skill using the `skill` tool to ensure the correct template format with `<!-- BEGIN_GIT_DIFF -->` / `<!-- END_GIT_DIFF -->` markers.
- **Project Skills:** Before implementing any task, you MUST load every available skill matching the project's tech stack (e.g., `android-kotlin`, `spring-boot`, `react-vite`, `node-hexagonal-api`, `python-fastapi`). If a relevant skill exists, it MUST be loaded — this enforces framework-specific conventions and architectural rules.

## 🛑 PROJECT SKILLS (Local, Audited)

| Name              | Trigger (when to load)             | Duty (one line)                                          |
| ----------------- | ---------------------------------- | -------------------------------------------------------- |
| `sop-maintenance` | When modifying this SOP repository | Rules for modifying the Cognitive Lead AI SOP repository |

## 🛑 CONTEXT BOOTSTRAPPING

At the start of every task, you MUST call `search_memory` or `list_namespaces` to load any hidden project quirks relevant to your domain before implementing. Before any `brain_turn` planning or verdict request, load `code-search`, produce the graph, a capped directory tree at depth 3 or deeper via `get_directory_tree`/`create_tree_report`, extract signatures, and pass a verified `context_paths` manifest, then record one `Context-Map:` line beside the mode line. Never pass a bare label, directory, or wildcard in `context_paths`.

## 🛑 BRAIN BRIDGE

- Multi-project root resolution: always pass `project_root` (or set `BRAIN_PROJECT_ROOT` per project launch) when more than one project is active; a bridge log line about falling back to the install dir is a defect report, not a warning to ignore.
- The code-backed switch in `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` overrides) returns a `MODE_LOCKED_MANUAL` REPORT and disables `brain_turn` while `manual` is active. Set the config to `relay` (`COGNITIVE_MODE=relay`) to enable the bridge. Legacy `automatic` fails closed to `manual`. HQ keeps the committed `.opencode/cognitive-mode.json` at `"manual"` and uses `COGNITIVE_MODE=relay` in `mcp-brain.service.d/override.conf` when relay cutover is required.

## 🛑 MANDATORY END-OF-TASK SEQUENCE

> Session note: closing a task file does not close the Brain thread — history persists across tasks under the active session ID until the session ends.

When finishing a task, you MUST execute these exact steps in order:

1. **Update Changelog:** You MUST insert a formal entry into CHANGELOG.md logging your modifications.
2. **Write your Summary:** Manually write your architectural reasoning, local TODO checks, and execution notes into the active task file under "Execution Log & Reasoning".
3. **Atomic QA Transition (Staging + Move + Diff Injection):** Run `lint_task_file`, then call `custom_context_qa_transition(task_file_path, modified_files)` once — it atomically moves implementation tasks to `tasks/qa/`, updates the `**File:**` header, stages `modified_files`, and injects the factual diff. Never run a separate `git mv` + manual header edit + re-stage for QA transition, and never run `git commit` afterward. Reserve `custom_context_unstage_files` + `custom_context_stage_and_inject_diff(skip_add=True)` strictly for parallel-session hunk isolation. Discovery tasks stay in place.
4. **Closure (Manager-authorized only):** Move the task to `tasks/completed/` and update its status to `closed` ONLY after the Manager explicitly says "Approved for closure" or "Close task"; after that closure move, update the `**File:**` metadata to the new `tasks/completed/` path; then use `custom_context_commit_and_clean_task` as the ONLY commit path.
5. **Notify Manager:** Read the active task file's `**File:**` path and confirm its lane. Relay Mode notification: "Reasoning logged, Git diff injected, QA/review chained via `brain_turn`. Manager, approvals and Relay answers only — no ferrying." Manual Mode notification: "Task implemented, reasoning logged, Git diff injected; QA/review prompt ready for the external Brain."
