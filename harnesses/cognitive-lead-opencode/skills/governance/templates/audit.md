## Part 1: Agent Protocol Auditor — Project-Agnostic (from `audit-agents`)

# Skill: Agent Protocol Auditor (Project-Agnostic)

## 🛑 SCOPE CONFINEMENT (Priority 0)

- All file enumeration, inspection, and patch operations MUST be strictly confined to the caller's current working directory (`[PROJECT_ROOT]`).
- You are STRICTLY FORBIDDEN from traversing outside `[PROJECT_ROOT]` or referencing parent directories. Use generic placeholders like `[PROJECT_ROOT]/AGENTS.md`.
- **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
- **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
- **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
- **Retired Mode Config Is Deprecated**: Do not scaffold or treat `.opencode/cognitive-mode.json` as active tooling; classify it under the **Deprecated & Retired Artifacts Purge Rule** below for Manager-confirmed deletion.

## Target Audit Criteria

The `AGENTS.md` file MUST explicitly contain the following operational constraints, ideally within a `Task Management & Agent Rules` (or `Task Management & OpenCode Rules`) section:

- **Mandatory First-Read Rule**: MUST explicitly command the agent to read `AGENTS.md` first before any execution. Inside it, it must route the agent to read `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, and `docs/conventions.md` first.
- **Core File Locations**: MUST explicitly list paths for `AGENTS.md`, `DESIGN.md` (if present, else note absent per Absent-File Policy), `docs/conventions.md`, and the 5 Kanban directories (`tasks/backlog`, `tasks/in-progress`, `tasks/qa`, `tasks/completed`, `tasks/archive`). Only require `.opencode/skills/` when the project already contains `.opencode/` or `with_opencode: true` is set.
- **conventions.md Compliance**: The project MUST have a `docs/conventions.md` file containing the Universal DateTime Standard (UTC at rest, Epoch/ISO-8601 with Offset at API boundaries, Clock injection, Dual-Representation for future events, TZ=UTC Infrastructure), SOLID Programming Guidelines (SRP, OCP, LSP, ISP, DIP, Pragmatic Guardrails), Universal Financial Ledger Standard (snapshot-on-write, `$ifNull` precedence, discrepancy alerting, deep config merging), Defensive Shell Protocol (DSP) (`set -euo pipefail`, banned error masking, sidecar isolation), and Living Folder Docs Standard (colocated README.md and DECISIONS.md per feature slice/component, one-line code pointer standard, synchronization invariant).
- **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the Kanban directories (`tasks/backlog`, `tasks/in-progress`, `tasks/qa`, `tasks/completed`, `tasks/archive`) as their single source of truth.
- **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
- **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) Deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the Brain chat. Do not commit or close without explicit Manager approval.
- **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
- **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
- **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
- **Project Skills Table (local skills)**: On every audit, scan the project's local skill directories (`.opencode/skills/*/SKILL.md` or equivalent) and (re)build a **Project Skills** table in that project's `AGENTS.md` — one row per local skill: name, trigger (when to load), one-line duty, same column shape as the global Skill Auto-Loading Matrix. Two hard fails: audit without the Project Skills table fails, and a stale row (deleted skill still listed) fails the audit.
- **Complex Debugging**: Agents MUST be instructed not to guess blindly on complex bugs, but instead utilize the `debug-instrumentation` skill.
- **MCP Report Generation**: `AGENTS.md` MUST instruct agents to generate context reports (`custom_context_read_source_files`) and tree reports (`custom_context_create_tree_report` — "create a tree of the project") via the MCP server and hand the file path to the Manager instead of reading `context-reports/` files inline.
- **Explicit Staging Contract (F5)**: Verify that the active task's `Execution Log & Reasoning` or `summary_phase` passed a `modified_files` list to `stage_and_inject_diff` — blind `git add -A .` staging is banned because it sweeps parallel-session files into unrelated commits.
- **Parallel Index Isolation**: Verify the project documents the agent-managed round-trip for shared files — `custom_context_unstage_files` (index-only unstage) followed by `stage_and_inject_diff` with `skip_add=True` — and that `git commit`/`git checkout`/`git push` remain forbidden everywhere.
- **Edit Tool Discipline**: `AGENTS.md` MUST forbid all scripted file edits — agents may use ONLY native file-editing tools for creating or modifying files (python, shell, heredoc, and `sed -i` are banned for edits; shell stays read-only for file content — e.g. grep, cat, diff, ls, git status). A non-unique anchor must fail loudly, never be forced. `docs/conventions.md` MUST contain a matching `## Edit Tool Discipline` section.
- **Gatekeeper Validation (Halt Protocol)**: Agents MUST be instructed to evaluate tasks against project rules and HALT with a warning if the Orchestrator provides non-compliant instructions.
- **Context Bootstrapping**: `AGENTS.md` MUST explicitly instruct the Hands: "At the start of every task, you MUST call `search_memory` or `list_namespaces` to load any hidden project quirks relevant to your domain before implementing."
- **Context Report Generation**: `AGENTS.md` MUST instruct agents to compile discovery context into ONE self-contained report under `context-reports/` via `custom_context_read_source_files` and hand the path to the Manager before planning.
- **Buffer Isolation**: The shared validation phase MUST include a buffer-flush directive requiring Hands to treat every task as contextually independent, preventing cross-task context leakage. When the project uses session-keyed conversation threads, the rules MUST note that flushing covers working execution assumptions only — the conversation thread persists across tasks under the active session ID until sprint completion.
- **Defensive Shell Protocol (DSP)**: `AGENTS.md` MUST include a guardrail forbidding bash scripts without `set -euo pipefail` and banning `2>/dev/null` on data commands. `docs/conventions.md` MUST contain a `## Defensive Shell Protocol (DSP)` section.
- **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
- **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
- **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
- **Deprecated & Retired Artifacts Purge Rule**:
  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
- **Goal Plugin Runtime State**: Goal plugin file state (`[PROJECT_ROOT]/.opencode/goals/` per-session state plus evidence sidecars, the legacy `[PROJECT_ROOT]/.opencode/goal-state.json` and `[PROJECT_ROOT]/.opencode/goal-evidence.json` read fallbacks, `[PROJECT_ROOT]/STOP_GOAL`, `[PROJECT_ROOT]/.opencode/STOP_GOAL`) is runtime state only and MUST be gitignored. It is external scratch and never replaces decentralized task truth.

- **Living Folder Docs Sibling Inspection**: AGENTS.md MUST instruct agents to inspect sibling README.md and DECISIONS.md before editing code in any component or vertical slice directory, and update them when domain contracts or architectural decisions change.

---

## Core Document Templates

### 1. `architecture.md` Template

```markdown
# Architecture Overview

This document serves as a critical, living template designed to equip agents with a rapid and comprehensive understanding of the codebase's architecture, enabling efficient navigation and effective contribution from day one. Update this document as the codebase evolves.

## 1. Project Structure

[Project Root]/
├── backend/ # Contains all server-side code and APIs
│ ├── src/ # Main source code for backend services
│ │ ├── api/ # API endpoints and controllers
│ │ ├── client/ # Business logic and service implementations
│ │ ├── models/ # Database models/schemas
│ │ └── utils/ # Backend utility functions
│ ├── config/ # Backend configuration files
│ ├── tests/ # Backend unit and integration tests
│ └── Dockerfile # Dockerfile for backend deployment
├── frontend/ # Contains all client-side code for user interfaces
│ ├── src/ # Main source code for frontend applications
│ │ ├── components/ # Reusable UI components
│ │ ├── pages/ # Application pages/views
│ │ ├── assets/ # Images, fonts, and other static assets
│ │ ├── services/ # Frontend services for API interaction
│ │ └── store/ # State management (e.g., Redux, Vuex, Context API)
│ ├── public/ # Publicly accessible assets (e.g., index.html)
│ ├── tests/ # Frontend unit and E2E tests
│ └── package.json # Frontend dependencies and scripts
├── common/ # Shared code, types, and utilities used by both frontend and backend
│ ├── types/ # Shared TypeScript/interface definitions
│ └── utils/ # General utility functions
├── docs/ # Project documentation (e.g., API docs, setup guides)
├── scripts/ # Automation scripts (e.g., deployment, data seeding)
├── .github/ # GitHub Actions or other CI/CD configurations
├── .gitignore # Specifies intentionally untracked files to ignore
├── README.md # Project overview and quick start guide
└── ARCHITECTURE.md # This document

## 2. High-Level System Diagram

[User] <--> [Frontend Application] <--> [Backend Service 1] <--> [Database 1]
|
+--> [Backend Service 2] <--> [External API]

## 3. Core Components

### 3.1. Frontend

Name: [Web App, Mobile App]
Description: [Purpose, core interfaces, and roles]
Technologies: [e.g., React, Next.js, Jetpack Compose, Swift/Kotlin]
Deployment: [e.g., Vercel, Netlify, Play Store, App Store]

### 3.2. Backend Services

#### 3.2.1. Service Name 1

Name: [e.g., API Service]
Description: [Core business roles]
Technologies: [e.g., Spring Boot, Node.js Express, Go]
Deployment: [e.g., AWS ECS, Kubernetes]

## 4. Data Stores

### 4.1. Data Store 1

Name: [e.g., SQL Database]
Type: [e.g., PostgreSQL, MongoDB]
Purpose: [e.g., Account records]

## 5. External Integrations / APIs

- Service Name: [e.g., Stripe, SendGrid]
- Purpose: [e.g., Payments]
- Method: [e.g., REST, SDK]

## 6. Deployment & Infrastructure

- Provider: [e.g., AWS, GCP]
- CI/CD: [e.g., GitHub Actions]

## 7. Security Considerations

- Authentication: OAuth2/JWT
- Encryption: TLS + AES-256

## 8. Development & Testing Environment

Testing Frameworks: [e.g., Pytest, JUnit, Jest]

## 9. Future Considerations / Roadmap

[Planned changes or architectural debt]
```

### 2. DESIGN.md Template (Google Spec)

```markdown
# Design System Specification

---

name: custom-ui-system
colors:
primary: "#1D4ED8"
secondary: "#4B5563"
background: "#F3F4F6"
surface: "#FFFFFF"
text: "#111827"

---

## 1. Visual Theme & Atmosphere

[Rich prose outlining overall design mood, light/dark values, and whitespace philosophy]

## 2. Color Palette & Roles

- Primary foundation
- Interactive / CTAs
- Text hierarchy
- State colors (Success, error, warn)

## 3. Typography Rules

- Hierarchy (headline, body, label)
- letterSpacing, lineHeight, fontWeights

## 4. Component Stylings

- Buttons
- Cards
- Navigation
- Input fields

## 5. Layout Principles

- Spacing scales
- Breakpoints
```

### 3. `docs/conventions.md` Template

Generate a `docs/conventions.md` file containing the Universal DateTime Standard and SOLID Programming Guidelines:

```markdown
# Conventions

This document defines syntax rules, naming conventions, file boundaries, and automation patterns for this project.

## Universal DateTime Standard

All projects in this ecosystem MUST follow these datetime rules:

1. **UTC at Rest** — All databases and caches store datetimes in UTC with `TIMESTAMP WITH TIME ZONE`. Banned: naive or local-time storage.
2. **ISO-8601 with Offset / Epoch ms at API Boundaries** — APIs transmit datetimes as Unix Epoch milliseconds (int64) or ISO-8601 with offset (e.g., `2026-07-23T14:30:00+00:00`). Banned: timezone-naive strings.
3. **Clock Injection** — All current-time access must go through an injectable `Clock` abstraction. Banned: direct `new Date()`, `datetime.now()`, `time.Now()` in business logic.
4. **Dual-Representation for Future Events** — Calendar events expose both `event_start_local` (with timezone) and `event_start_epoch_ms` (absolute).
5. **`TZ=UTC` Infrastructure** — All environments run with `TZ=UTC`. Timezone display is a client-layer responsibility only.

## SOLID Programming Guidelines

Enforce these SOLID principles and pragmatic guardrails in every implementation:

1. **SRP** — One reason to change per module. Split merged concerns.
2. **OCP** — Open for extension, closed for modification. Use composition over inheritance.
3. **LSP** — Subtypes must be substitutable. Ban `NotImplementedError` overrides.
4. **ISP** — Small role-specific interfaces. Ban monolithic god-interfaces.
5. **DIP** — Depend on abstractions, not concretions. Core layer must not import adapters.

**Pragmatic Guardrails:** No abstraction for <3 trivial operations. Only extract interfaces with 2+ implementations. Apply YAGNI strictly. Prefer simpler designs unless a measurable requirement forces complexity.

## Universal Financial Ledger Standard

All financial, transactional, and countable data operations MUST enforce these mandates:

1. **Snapshot-on-Write for Mutable Totals:** Whenever a financial amount, inventory count, or balance is mutated, persist a read-only snapshot of the preceding state in the same transaction (sidecar table, audit log, or WAL). Banned: mutating without preserving the prior value.
2. **Mandatory `$ifNull` Precedence:** All aggregation queries on monetary fields MUST use explicit null-handling (`COALESCE`, `ISNULL`, `$ifNull`). Banned: passing nullable columns into mathematical operators.
3. **Observability Alerting on Discrepancies:** If a computed total diverges from its line-item sum by more than 0.01, emit a high-severity alert and prevent finalization.
4. **Deep Config Merging for Financial Settings:** Financial configuration updates MUST deeply merge nested properties. Banned: shallow object spread on financial config objects.

## Defensive Shell Protocol (DSP)

When writing or reviewing bash scripts, cron jobs, or container orchestration commands:

1. **Mandatory Strict Mode:** All scripts MUST start with `set -euo pipefail`.
2. **Banned Error Masking:** `2>/dev/null` is STRICTLY FORBIDDEN on data-generation, backup, archive, or database commands.
3. **No Post-Redirect Status Checks:** Never use `command > file; if [ $? -eq 0 ]` — the shell creates the file before running the command, masking failures.
4. **Sidecar Isolation for Hostless Backups:** Never rely on host file staging for Docker volume backups. Always use ephemeral containers (`docker run --rm -v volume:/data:ro alpine tar...`) with read-only mounts.

## Edit Tool Discipline

File edits use ONLY native file-editing tools (edit for replacements, file-write tools for new files). Using python, shell, heredoc, `sed -i`, or any script to create or modify files is strictly forbidden — scripted edits fail silently (replace-all on non-unique anchors, quoting and encoding mangling) while native tools fail loudly on a non-unique anchor.

1. **Default native only:** one replacement, one location, exact unique anchor. A no-match or multi-match error is a signal, never a retry hint.
2. **No scripted edits:** python, shell, heredoc, and `sed -i` are banned for creating or modifying files. Shell stays read-only for file content (e.g. grep, cat, diff, ls, git status).
3. **Verify always:** grep/diff after every edit.

## Task-Number Reference Discipline

Task numbers are provenance for humans, not reasoning material for the model. A bare task number in visible prompt prose invites hallucination: the model treats it as load-bearing context it cannot resolve.

1. **Allowed Homes (only):** code comments (`#`, `//`), `CHANGELOG.md` entries, task files, history archives, and HTML-comment markers (`<!-- -->`).
2. **Forbidden Homes:** visible prose in prompt fragments, agent instruction files, skill instructions, registry lines, section headings, and any Markdown the Brain or Hands reads as operating instructions.
3. **Authoring Rule:** when writing or editing prompt-facing Markdown, strip task-number parentheticals. Record provenance in the task file and CHANGELOG instead — never in the prompt text itself.

## Living Folder Docs Standard

All vertical slices and component directories across projects in this ecosystem MUST maintain colocated documentation and decision records:

1. **Folder Colocation** — Every domain component or vertical slice directory (e.g. `src/features/todos/`, `services/auth/`, `mcp-context-server/`) must contain:
   - `README.md` — Explains the component's core duties, directory layout, owned files, and critical invariants/risks.
   - `DECISIONS.md` — Chronological log of dated Architectural Decision Records (ADRs). Each entry must document Context, Decision, Consequences, and Rollback strategy.
2. **One-Line Code Pointer Standard** — Primary source files within the component directory must include a top-line comment pointing directly to the sibling docs:
   - JavaScript/TypeScript: `// Sibling Docs: <relative-path>/README.md | Decisions: <relative-path>/DECISIONS.md`
   - Python/Shell: `# Sibling Docs: <relative-path>/README.md | Decisions: <relative-path>/DECISIONS.md`
3. **Synchronization Invariant** — Whenever source code inside a component directory is added, refactored, or altered in behavior or data contract, the sibling `README.md` and `DECISIONS.md` MUST be inspected and updated within the same task. Silent overrides of existing architectural decisions are strictly forbidden.
```

---

Use this skill in two modes:

- **Phase 0 (Generation):** When `AGENTS.md` does not exist yet — generate it from the template below.
- **Audit Mode (Existing):** When `AGENTS.md` already exists — audit and patch it against the Target Audit Criteria.

---

## Mode 1: Phase 0 — Generate AGENTS.md & docs/conventions.md

Use this when a project has no `AGENTS.md` yet (new project onboarding).

### Workflow

1. Read the project's existing context (package configs, README, tech stack files) to determine the project name, description, and relevant tech stack skills.
2. Generate `AGENTS.md` at the project root using the template below.
3. Fill in the `[bracketed]` placeholders with the actual project details.
4. Generate `docs/conventions.md` using the conventions template above, if the project does not already have one.
5. Confirm both files were created.

### AGENTS.md Template

```markdown
# [Project Name] — Project Context Hub

## Project Overview

[Brief description of the project, its purpose, and tech stack]

## Setup & Dev Commands

- Build: [build command, e.g., npm run build]
- Test: [test command, e.g., npm test]
- Lint: [lint command, e.g., npm run lint]
- Dev: [dev server command, e.g., npm run dev]

## Actionable Guardrails (Do's & Don'ts)

- **Don't** [common anti-pattern to avoid]
  -> **Do** [preferred alternative]
- **Don't** [another anti-pattern]
  -> **Do** [preferred alternative]
- **Don't** read `context-reports/` markdown files yourself.
  -> **Do** generate them using the MCP server — context reports via `custom_context_read_source_files`, tree reports via `custom_context_create_tree_report` ("create a tree of the project") — and hand the file path to the Manager.
- **Don't** execute Git commands like `git add`, `git commit`, or `git mv` autonomously or try to guess when to stage code.
  -> **Do** execute Git commands ONLY when explicitly instructed by an Orchestrator task block. Otherwise, rely on the `custom_context_stage_and_inject_diff` MCP tool.
  -> **Exception:** `git mv` is permitted autonomously for moving task files between Kanban directories.
- **Don't** guess blindly when facing complex bugs, deadlocks, or silent timeouts.
  -> **Do** utilize the `debug-instrumentation` skill to inject strategic logs and trace the runtime execution path.
- **Don't** write bash scripts without strict mode or mask errors with `2>/dev/null` on data commands.
  -> **Do** follow the Defensive Shell Protocol: `set -euo pipefail`, ban error masking, sidecar isolation for Docker backups. See `docs/conventions.md`.
- **Don't** perform financial mutations without snapshotting the prior state or allow nulls in monetary aggregations.
  -> **Do** follow the Universal Financial Ledger Standard: snapshot-on-write, `$ifNull` precedence, discrepancy alerting, deep config merging. See `docs/conventions.md`.
- **Don't** leave task numbers in visible prompt prose, section headings, or skill instructions.
  -> **Do** keep task-number references in code comments, CHANGELOG entries, task files, history archives, and HTML comments only. See `docs/conventions.md`.
- **Don't** carry over assumptions, partial results, or architectural hypotheses from a previous task.
  -> **Do** flush context and treat every task as contextually independent (Buffer Isolation directive in validation-phase).
- **Don't** execute raw, informal, or non-English prompts directly.
  -> **Do** load the `prompt-refactor` skill to translate and expand the intent into an elite English spec first. (Note: If you receive a standard XML task block, skip this and execute normally).
- **Don't** attempt to resolve cross-disciplinary ambiguity within a single persona.
  -> **Do** trigger the Multi-Agent Brainstorming Loop if the Manager explicitly requests brainstorming or a task exhibits cross-disciplinary ambiguity. Interpret the `<brainstorming_session>` results in backlog tasks as non-functional guidelines that govern execution.
- **Don't** silently alter slice architecture or domain invariants without updating the sibling README.md and appending a dated ADR to DECISIONS.md.
  -> **Do** inspect sibling README.md and DECISIONS.md before modifying code, and keep them in sync with implementation changes.
- **Don't** skip the execution workflow for trivial, single-file changes.
  -> **Do** traverse the full workflow for every task; keep scope minimal for trivial changes.

## Documentation Sync Rules

When modifying this repository, you must keep these files synchronized:

1. Active task file in `tasks/` (single source of truth for current work items)
2. `CHANGELOG.md` (Keep a Changelog format)
3. `DESIGN.md` (UI/UX design system, if modified)
4. `docs/conventions.md` (syntax rules, datetime standard, SOLID guidelines)
5. Relevant `SKILL.md` files (if structural patterns were altered)

## 🛑 GATEKEEPER VALIDATION (HALT PROTOCOL)

You (the Hands) are the final gatekeeper. Before executing any implementation task, you MUST evaluate the Orchestrator's instructions against this file and any referenced specs (`DESIGN.md`, `architecture.md`, etc.). If the instructions violate project rules, ignore them. HALT immediately and output a `⚠️ RULE VIOLATION WARNING` back to the Manager explaining exactly what the Orchestrator got wrong, forcing it to self-correct.

## 🛑 CORE FILE LOCATIONS

You MUST strictly adhere to these exact paths. Do not create duplicates elsewhere:

- **Global Rules:** `AGENTS.md` (Root)
- **UI/UX Specs:** `DESIGN.md` (Root)
- **Agent Skills:** `.opencode/skills/<skill-name>/SKILL.md` (Local workspace — optional; only include if project utilizes OpenCode)
- **Active Tasks:** `tasks/backlog/<task-number>-<name>.md` (backlog), `tasks/in-progress/`, `tasks/qa/`, `tasks/completed/`, `tasks/archive/`

## 🛑 SKILL LOADING RULES

You MUST follow these skill loading rules in every session:

- **Task-Generator Skill:** Before creating any new task file, you MUST load the `kanban-lifecycle` skill using the `skill` tool to ensure the correct template format with `<!-- BEGIN_GIT_DIFF -->` / `<!-- END_GIT_DIFF -->` markers.
- **Project Skills:** Before implementing any task, you MUST load every available skill matching the project's tech stack (e.g., `android-kotlin`, `spring-boot`, `react-vite`). If a relevant skill exists, it MUST be loaded — this enforces framework-specific conventions and architectural rules.

## 🛑 CONTEXT BOOTSTRAPPING

At the start of every task, you MUST call `search_memory` or `list_namespaces` to load any hidden project quirks relevant to your domain before implementing.

## 🛑 MANDATORY END-OF-TASK SEQUENCE

When finishing an implementation task, execute these steps in order:

1. Update `CHANGELOG.md` with the task's changes.
2. Record reasoning and verification evidence in the active task file.
3. Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`. This tool atomically moves the task to `tasks/qa/`, synchronizes its `**File:**` header, stages modified files, and injects the diff. Do not move the task separately or manually edit its header.
4. Deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the Brain chat.
5. Do not commit or close the task until the Manager gives the explicit closure approval phrase. Discovery tasks remain in their current lane.
```

---

## Mode 2: Audit & Patch Existing AGENTS.md and docs/conventions.md

### 🛑 STRICT EXECUTION RULES (Priority 1)

1. **Primary Source of Truth**: You MUST read `AGENTS.md` at the project root using local file read tools.
2. **Read-Only First**: Evaluate the contents of both `AGENTS.md` and `docs/conventions.md` against the Target Audit Criteria before attempting any file modifications.
3. **Immutable Formatting**: If patching is required, maintain the exact Markdown list structure, headers, and spacing of the existing file.

### Target Audit Criteria

The `AGENTS.md` file MUST explicitly contain the following operational constraints, ideally within a `Task Management & Agent Rules` (or `Task Management & OpenCode Rules`) section:

- **Core File Locations**: MUST explicitly list paths for `AGENTS.md`, `DESIGN.md` (if present, else note absent per Absent-File Policy), `docs/conventions.md`, and the 5 Kanban directories (`tasks/backlog`, `tasks/in-progress`, `tasks/qa`, `tasks/completed`, `tasks/archive`). Only require `.opencode/skills/` when the project already contains `.opencode/` or `with_opencode: true` is set.

Additionally, the `docs/conventions.md` file MUST exist and contain:

- **Universal DateTime Standard**: UTC at rest, Epoch/ISO-8601 with Offset at API boundaries, Clock injection, Dual-Representation for future events, `TZ=UTC` Infrastructure.
- **SOLID Programming Guidelines**: SRP, OCP, LSP, ISP, DIP, and Pragmatic Guardrails (No abstraction for <3 trivial ops, 3-Implementation Rule, YAGNI, Occam's Razor).
- **Decentralized Task Management**: Agents MUST strictly use decentralized, individual task files in the `tasks/` directory as their single source of truth.
- **No Monolithic State**: Agents are strictly forbidden from creating `TODO.md` or `STATE.md`.
- **Zero-Autonomous-Commit**: Agents MUST be strictly forbidden from executing Git commands autonomously; they may only run Git commands when explicitly instructed by the Orchestrator. **Exception:** `git mv` is permitted for moving task files between Kanban directories (`backlog`, `in-progress`, `qa`, `completed`, `archive`).
- **Mandatory End-Of-Task Sequence**: MUST explicitly mandate a completion process: 1) Update CHANGELOG.md. 2) Write manual reasoning in the active task file. 3) Call `custom_context_qa_transition` once with the active task path and explicit `modified_files`; it atomically moves the task to `tasks/qa/`, synchronizes the header, stages the changes, and injects the diff. Do not perform a separate task move, header edit, or re-stage. 4) Deliver the `tasks/qa/` path plus a fenced QA/review prompt to the Manager for the Brain chat. Do not commit or close without explicit Manager approval.
- **UI/UX Enforcement**: Any UI/UX changes MUST enforce the guidelines defined in the project's `DESIGN.md`.
- **Task-Generator Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load the `kanban-lifecycle` skill before creating new task files.
- **Project Skill Loading**: `AGENTS.md` MUST explicitly instruct the Hands to load every available skill matching the project's tech stack before task implementation.
- **Project Skills Table (local skills)**: On every audit, scan the project's local skill directories (`.opencode/skills/*/SKILL.md` or equivalent) and (re)build a **Project Skills** table in that project's `AGENTS.md` — one row per local skill: name, trigger (when to load), one-line duty, same column shape as the global Skill Auto-Loading Matrix. Two hard fails: audit without the Project Skills table fails, and a stale row (deleted skill still listed) fails the audit.
- **Complex Debugging**: Agents MUST be instructed not to guess blindly on complex bugs, but instead utilize the `debug-instrumentation` skill.
- **MCP Report Generation**: `AGENTS.md` MUST instruct agents to generate context reports (`custom_context_read_source_files`) and tree reports (`custom_context_create_tree_report` — "create a tree of the project") via the MCP server and hand the file path to the Manager instead of reading `context-reports/` files inline.
- **Explicit Staging Contract (F5)**: Verify that the active task's `Execution Log & Reasoning` or `summary_phase` passed a `modified_files` list to `stage_and_inject_diff` — blind `git add -A .` staging is banned because it sweeps parallel-session files into unrelated commits.
- **Parallel Index Isolation**: Verify the project documents the agent-managed round-trip for shared files — `custom_context_unstage_files` (index-only unstage) followed by `stage_and_inject_diff` with `skip_add=True` — and that `git commit`/`git checkout`/`git push` remain forbidden everywhere.
- **Edit Tool Discipline**: `AGENTS.md` MUST forbid all scripted file edits — agents may use ONLY native file-editing tools for creating or modifying files (python, shell, heredoc, and `sed -i` are banned for edits; shell stays read-only for file content — e.g. grep, cat, diff, ls, git status). A non-unique anchor must fail loudly, never be forced. `docs/conventions.md` MUST contain a matching `## Edit Tool Discipline` section.
- **Gatekeeper Validation (Halt Protocol)**: Agents MUST be instructed to evaluate tasks against project rules and HALT with a warning if the Orchestrator provides non-compliant instructions.
- **Bilingual Prompt Refactoring & Brainstorming Protocol**: Agents MUST be instructed not to execute raw, informal, or non-English prompts directly. The `prompt-refactor` skill must be loaded, or the Phase 1.5 Multi-Agent Brainstorming Protocol triggered, to translate and expand intent first. Standard XML task blocks are exempt.
- **Context Bootstrapping**: `AGENTS.md` MUST explicitly instruct the Hands: "At the start of every task, you MUST call `search_memory` or `list_namespaces` to load any hidden project quirks relevant to your domain before implementing."
- **Buffer Isolation**: The shared validation phase MUST include a buffer-flush directive requiring Hands to treat every task as contextually independent, preventing cross-task context leakage. When the project uses session-keyed conversation threads, the rules MUST note that flushing covers working execution assumptions only — the conversation thread persists across tasks under the active session ID until sprint completion.
- **Defensive Shell Protocol (DSP)**: `AGENTS.md` MUST include a guardrail forbidding bash scripts without `set -euo pipefail` and banning `2>/dev/null` on data commands. `docs/conventions.md` MUST contain a `## Defensive Shell Protocol (DSP)` section.
- **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
- **Task-Number Reference Discipline**: `AGENTS.md` MUST include a guardrail restricting task-number references to code comments, CHANGELOG entries, task files, history archives, and HTML comments — never in visible prompt prose, headings, or skill instructions. `docs/conventions.md` MUST contain a `## Task-Number Reference Discipline` section.
- **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
- **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
- **Deprecated & Retired Artifacts Purge Rule**:
  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
- **Living Folder Docs Standard**: docs/conventions.md MUST contain a ## Living Folder Docs Standard section, and AGENTS.md must mandate sibling doc inspection before component edits.
- **Multi-Harness Parity (when applicable)**: When a repo builds multi-CLI harness bundles from `agents/*.md` and `skill-templates/*/`, `AGENTS.md` MUST forbid hand-editing generated `harnesses/` copies and require regenerating + validating them via `scripts/build_antigravity_plugin.py`. Keep `AGENTS.md` concise (respecting hierarchical discovery and size budgets such as Codex CLI's 32 KiB limit) by routing deep specs into `docs/` and `skill-templates/`.

### Resolution Protocol

1. **Evaluation**: Compare the active `AGENTS.md` text against the Target Audit Criteria. Also check if `docs/conventions.md` exists and contains both the DateTime Standard and SOLID Guidelines.
   - **Absent-File Policy (Mandatory)**: For `DESIGN.md`, `docs/architecture.md`, and `docs/data_model.md` — if any of these files do NOT exist in `[PROJECT_ROOT]`, audit them as `OPTIONAL — SKIPPED GRACEFULLY` with an explicit note. DO NOT flag as fatal errors, non-compliance violations, or missing-file failures. DO NOT hallucinate or scaffold them.
2. **Patching**: If any constraints are missing, ambiguous, or incorrect in `AGENTS.md`, use the `edit` tool to inject the exact missing rules. If `docs/conventions.md` is missing or incomplete, generate or patch it using the conventions template from Mode 1.
3. **Halt on Success**: If both files already comply 100%, DO NOT execute any write operations.

### Deprecated Sections Resolution

- **Deprecated Sections Purge**: If any file contains deprecated sections (`## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`), strip those sections cleanly. Do NOT add them back. Record the removal in the audit report under a dedicated "Deprecated Sections Purged" note.
- **Lite Mode Purge**: If any live file (excluding `tasks/archive/`, `tasks/completed/`, `docs/history/`, `CHANGELOG.md` history, and `prompts/archive/`) contains Lite Mode markers (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`, `Escalating from Lite Mode`), strip the Lite Mode block and every bypass/escalation/justification sentence, keep the full execution workflow unconditional, and record under "Deprecated Sections Purged". Do NOT add them back.
- **Deprecated & Retired Artifacts Resolution**: Auto-purge retired prose from active docs while preserving historical records and negative-assertion tests; list retired files/directories for Manager-confirmed deletion; audit `.env` files by key names only (never print values) and require a mode `0600` backup inside a `0700` directory plus explicit Manager confirmation before removing any key.

### Summary Phase

Upon completion, output a strict, formatted summary for the Manager:

### Agent Audit Summary

**Audit Status:** [PASSED | FIXED]
**AGENTS.md Violations:** [List of missing/incorrect rules, or "None"]
**conventions.md Status:** [COMPLIANT | MISSING | INCOMPLETE]
**conventions.md Actions:** [Description of the patch applied, or "Already compliant"]
**Actions Taken:** [Description of the patches applied, or "Both files already compliant"]

---
