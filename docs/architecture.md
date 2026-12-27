# Cognitive Lead AI HQ — Architecture

## Overview

The Cognitive Lead AI HQ is the headquarters repository for a multi-agent AI orchestration platform. It contains system prompts, MCP servers, agent definitions, and reusable skill templates. It is a **documentation and harness repository** — it ships prompts, agents, skills and MCP servers, and generates no target application code here.

## Topology

Three operating modes are selected by `.opencode/cognitive-mode.json` (`manual` default, `COGNITIVE_MODE` environment override): **Manual Mode (External Brain Courier, Default)**, **Automatic Mode (MCP Brain Bridge, Opt-In)**, and **Relay Mode (Brain ACP Chat API v2, Opt-In)**.

### Manual Mode (External Brain Courier, Default)

- `system-prompt.manual.md` is the shipped prompt; XML blocks are fenced for a clean copy-paste handoff.
- The Manager is the human courier between the external Brain and the Hands.
- The Hands compiles all discovery context into ONE self-contained `context-reports/*.md` file via `custom_context.read_source_files` and returns only that single path line; no Context-Paths manifest.
- `brain_turn` is locked: the bridge returns `MODE_LOCKED_MANUAL` without a provider call.

### Automatic Mode (MCP Brain Bridge, Opt-In)

- Set `mode` to `automatic` in the config or `COGNITIVE_MODE=automatic`.
- `system-prompt.md` plus the stage artifacts are the shipped prompt set; XML is bare.
- The active Hands CLI (from `harnesses/`) runs with `mcp-brain-bridge` active.
- The Hands calls `brain_turn` directly via the MCP server.
- The Manager supervises and approves gates, never ferrying task text.
- 100% headless MCP cycle.

### Relay Mode (Brain ACP Chat API v2, Opt-In)

- Set `mode` to `relay` in `.opencode/cognitive-mode.json`, or set `COGNITIVE_MODE=relay`.
- `relay_v2.py` calls the loopback brain-viewer API v2 instead of the direct provider bridge.
- Executable Hands XML is exported only as provenance-locked `tasks/.relay/inbox/<handoff_id>.xml` pointers.
- A follow-up `Handoff-ID:` line makes the relay client post `/relay/ack` with the staged `diff_hash` spin guard.
- Paused or capped sessions fail closed as `RELAY_PAUSED`; unapproved exports fail closed as `RELAY_APPROVAL_REQUIRED`.
- Cognitive mode is distinct from chat session delivery mode (`manual | assisted | auto`).

## System Architecture

### MCP Servers (Singletons on 127.0.0.1)

| Port | Server              | Purpose                                                 |
| ---- | ------------------- | ------------------------------------------------------- |
| 8101 | mcp-lint-server     | Task file linting and validation                        |
| 8102 | mcp-context-server  | Context gathering, graph building, signature extraction |
| 8103 | mcp-memory-server   | Persistent project memory                               |
| 8104 | retired             | No listener, kept for numbering continuity              |
| 8105 | mcp-brain-bridge    | Brain turn orchestration (the ONLY automation path)     |
| 8106 | mcp-telegram-server | Telegram integration                                    |
| 8107 | blowsh-singleton    | Public web search, fetch, crawl (SSRF-guarded)          |
| 8108 | mcp-planner-server  | Daily workload and queue circuit-breaking               |
| 8109 | mcp-browser-server  | Local headless Chromium UI/a11y QA (`@playwright/mcp`)  |

### Agent Architecture

- **Brain (Cognitive Lead AI):** Receives `system-prompt.manual.md` in external chat (Manual Mode) or the assembled `system-prompt.md` via MCP (Automatic Mode). Produces XML task blocks in both topologies, fenced for the human courier in Manual Mode and bare through the bridge in Automatic Mode.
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

`system-prompt.md` and `system-prompt.manual.md` are assembled from one fragment set in `prompts/fragments/`, in `prompts/manifest.txt` order, with `<!--INCLUDE:shared/validation-phase.md|NEXT_PHASE=...-->` partials, stage-to-persona routing in `prompts/stage-manifest.json`, and the assembler byte-identity gate proving each shipped file equals its mode's fragment view. `--mode automatic` writes `system-prompt.md` plus the stage artifacts; `--mode manual` writes `system-prompt.manual.md`; `--check` gates both prompts and every stage artifact. The `<personas>` block composes the seven verbatim persona slices (in `personas/manifest.txt` order) spliced between the `<personas>` wrapper and the `<auto_load>` block of `06-personas-catalog.md`, so that `<roster_ref>` follows the seven persona elements.

### Key Data Flows

- Brain → Hands: fenced XML task blocks pasted by the Manager in Manual Mode; bare XML task blocks via `brain_turn` in Automatic Mode
- Hands → Brain: context reports, execution logs, verification evidence
- Hands → Brain: every planning or verdict `brain_turn` carries a verified Context-Map (graph, capped directory tree, `context_paths` manifest) with one `Context-Map:` audit line beside the mode line
- Hands → Manager: approval requests, QA/review verdicts, closure requests
- Manager → Hands: approval words, relay answers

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
