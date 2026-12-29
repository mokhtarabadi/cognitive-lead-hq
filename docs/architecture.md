# Cognitive Lead AI HQ — Architecture

## Overview

The Cognitive Lead AI HQ is the headquarters repository for a multi-agent AI orchestration platform. It contains system prompts, MCP servers, agent definitions, and reusable skill templates. It is a **documentation and harness repository** — it ships prompts, agents, skills and MCP servers, and generates no target application code here.

## Topology

The platform runs a single supervised workflow:

- `system-prompt.md` is the shipped prompt loaded in Brain ACP Chat (`brain-viewer/`) or any external chat; XML blocks are fenced for clean copy-paste handoffs.
- The Manager approves plans (`Approved`) and closures (`Approved for closure` / `Close task`, pasted directly above closure XML in the Hands chat) and relays discovery reports (`context-reports/*.md`) and task files (`tasks/qa/*.md`) between Brain and Hands.
- The Hands compiles all discovery context into ONE self-contained `context-reports/*.md` file via `custom_context.read_source_files` and returns only that single path line; no Context-Paths manifest.
- Automated `brain_turn`, `mcp-brain-bridge/` (`127.0.0.1:8105`), `relay_v2`, `.opencode/cognitive-mode.json`, and `tmux` relay delivery are retired.

## System Architecture

### MCP Servers (Singletons on 127.0.0.1)

| Port | Server              | Purpose                                                 |
| ---- | ------------------- | ------------------------------------------------------- |
| 8101 | mcp-lint-server     | Task file linting and validation                        |
| 8102 | mcp-context-server  | Context gathering, graph building, signature extraction |
| 8103 | mcp-memory-server   | Persistent project memory                               |
| 8104 | retired             | No listener, kept for numbering continuity              |
| 8105 | retired             | No listener (former `mcp-brain-bridge`, retired)        |
| 8106 | mcp-telegram-server | Telegram integration                                    |
| 8107 | blowsh-singleton    | Public web search, fetch, crawl (SSRF-guarded)          |
| 8108 | mcp-planner-server  | Daily workload and queue circuit-breaking               |
| 8109 | mcp-browser-server  | Local headless Chromium UI/a11y QA (`@playwright/mcp`)  |

### Agent Architecture

- **Brain (Cognitive Lead AI):** Receives the unified `system-prompt.md` in Brain ACP Chat or external chat. Produces fenced XML task blocks for clean copy-paste handoffs.
- **Hands (Cognitive Executor):** Local execution agent. Reads task files, executes XML instructions, runs tests, stages diffs, manages Kanban state.
- **Cognitive Discovery:** Read-only subagent for context gathering.

### 9-Step Production Line

1. Discovery (context gathering)
2. Brainstorming (if cross-disciplinary)
3. Blueprint (architectural design)
4. Approval Gate (Manager approves plan)
5. Implementation (Hands executes)
6. QA (adversarial testing)
7. Code Review (audit vs blueprint)
8. Final PO Acceptance and Atomic Commit
9. Next Task Transition

### Assembly Pipeline

`system-prompt.md` is assembled from one fragment set in `prompts/fragments/`, in `prompts/manifest.txt` order, with `<!--INCLUDE:shared/validation-phase.md|NEXT_PHASE=...-->` partials and the assembler byte-identity gate proving the shipped file equals its fragment view. `--check` gates the single prompt and fails if a leftover mode tag or retired artifact remains. The `<personas>` block composes the seven verbatim persona slices (in `personas/manifest.txt` order) spliced between the `<personas>` wrapper and the `<auto_load>` block of `06-personas-catalog.md`, so that `<roster_ref>` follows the seven persona elements.

### Key Data Flows

- Brain → Hands: fenced XML task blocks relayed by the Manager
- Hands → Brain: saved context reports (`context-reports/*.md`), task files (`tasks/qa/*.md`), execution logs, verification evidence
- Hands → Manager: approval requests, QA/review handoffs, closure prompts
- Manager → Hands: approval words (`Approved`, `Approved for closure`, `Close task`)

## Layer Boundaries

- `prompts/` — Brain-facing instructions (system prompt fragments)
- `agents/` — Hands-facing agent definitions
- `harnesses/` — Generated multi-harness bundles (never hand-edited)
- `mcp-*/` — MCP server implementations (Python, stdlib-only where specified)
- `services/` — `systemd --user`, launchd, and Windows singleton definitions
- `skill-templates/` — Reusable skill definitions
- `tasks/` — Kanban task files (single source of truth for work items)
- `docs/` — Project documentation and conventions
- `scripts/` — Build and maintenance scripts
