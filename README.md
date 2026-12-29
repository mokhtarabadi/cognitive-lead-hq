# Cognitive Lead AI HQ — Multi-Agent Software Agency & ACP Orchestration Platform

> **Zero-Autonomous-Commit (ZAC) · Dual-Mode Brain/Hands Orchestration · 8 Loopback MCP Singletons · Brain ACP Chat · Multi-Harness CLI Bundles**

Cognitive Lead AI HQ is the single source of truth for a multi-agent AI software engineering platform. It pairs a zero-tool **Brain** (architect, designer, planner, QA, and code reviewer) with a local **Hands** executor across **OpenCode**, **Google Antigravity (`agy`)**, **Cursor (`agent`)**, **Grok Build (`grok`)**, **Gemini CLI (`gemini`)**, **Claude**, **Codex**, and **Muse**, backed by eight supervised loopback MCP singletons and a dedicated web chat workbench (`brain-viewer/`).

---

## Quick Start (One-Prompt Install)

Paste one prompt into any AI coding agent inside your cloned repository.

Fresh Install:

```text
Please read the LLM.txt file in this project and follow its instructions to auto-configure everything for me.
```

Global Upgrade:

```text
Please read LLM.txt in this repository and follow its Global Upgrade Workflow step by step to sync all servers, Telegram, skills, agents, prompts, harnesses, prune leftovers, and restart systemd services.
```

- **Path A — Fresh Install:** [`LLM.txt`](LLM.txt) sections `## 1.` through `## 10.` handle first-time host installation.
- **Path B — Global Upgrade:** [`LLM.txt`](LLM.txt) `## Global Upgrade Workflow (Existing Installs)` is the step-by-step sync runbook. Standing invariants live in `project-memory` (`workflows/global-install-upgrade` and `workflows/upstream-upgrade-dep-sync`).

---

## Architecture & Dual-Mode Topology

```mermaid
flowchart LR
  M["Manager (Product Owner)"] <-->|Voice, Focus Mode & Inline Review| BV["Brain ACP Chat :8110\n(brain-viewer/)"]
  M <-->|Code & Terminal Side-by-Side| IDE["code-server :8080 / Zed ACP"]
  IDE --> H["Hands CLI\n(agy-hands, oc-hands, grok-hands, cursor, gemini)"]
  H <-->|Code Mode MCP| MCP["8 Loopback MCP Singletons\n(:8101–:8109)"]
  H <-->|relay mode only| BB["mcp-brain-bridge (:8105)\n-> Brain ACP Chat"]
```

- **`manual` mode (default):** `.opencode/cognitive-mode.json` (`mode: "manual"`). The Brain runs in Brain ACP Chat (`system-prompt.md`) or interactive `*-brain` launchers with zero tools; the Hands compiles discovery into one `context-reports/*.md` file and hands fenced QA/review prompts to the Manager.
- **`relay` mode (opt-in):** Set `mode: "relay"` or `COGNITIVE_MODE=relay`. The Hands calls `brain_turn` via `mcp-brain-bridge` (`system-prompt.md`), chaining discovery, planning, QA, and Code Review through Brain ACP Chat while keeping approvals and closure Manager-gated. Legacy `automatic` fails closed to `manual`.

### 9-Step Production Line

1. **Discovery** — Read-only context mapping (`cognitive-discovery` or `custom_context`).
2. **Brainstorming** — Multi-seat synthesis when cross-disciplinary ambiguity exists.
3. **Blueprint** — Grounded architecture and implementation checklist.
4. **Approval Gate** — Manager approves the visible plan before edits begin.
5. **Implementation** — Scoped edits with TDD Red-Green-Refactor (`testing-verification`).
6. **QA** — Adversarial testing (`QA_PASSED` / `QA_REJECTED`).
7. **Code Review** — Diff audit against blueprint and `DESIGN.md` (`PO_REVIEW_PENDING`).
8. **Final Acceptance & Atomic Commit** — Manager says `Approved for closure` / `Close task`, then `custom_context_commit_and_clean_task` commits.
9. **Next Task** — Planner quota check and transition.

---

## Primary Workspaces & Tools

| Workspace / Tool                                 | Port / Socket       | Purpose                                                                                                                                                                                                                                                                                                                                          | Guide                                                                      |
| ------------------------------------------------ | ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------- |
| **Brain ACP Chat** (`brain-viewer/`)             | `127.0.0.1:8110`    | Multi-tab zero-tool Brain chat with CDN-first typography, Auto-RTL prose, voice recording + FFmpeg, Focus/Fullscreen mode, inline Markdown and OpenUI review commenting (`> **MANAGER REVIEW:**`), browser notifications (`Alerts` popover, zero-cache `/sw.js`), one-click Paste, insert-only Golden Phrases, and settled session-switch scroll | [`docs/brain-viewer.md`](docs/brain-viewer.md)                             |
| **Web Shell** (`scripts/web-shell-proxy.py`)     | `127.0.0.1:7681`    | Loopback `ttyd` + `tmux` terminal with in-place `Ctrl+b s` tree sidebar, Light/Dark theme, Focus/Fullscreen mode, UTF-8 rendering, two-click session close, clickable TUI file links (`~/`, wrapped rows, preview drawer), and browser notifications (`Alerts` popover, tmux bell badges, zero-cache `/sw.js`)                                   | [`docs/web-shell.md`](docs/web-shell.md)                                   |
| **Browser IDE + Hands Terminal** (`code-server`) | `127.0.0.1:8080`    | VS Code in the browser (`services/code-server.service`) with code/diffs on the left and `agy-hands` / `oc-hands` / `grok-hands` in the right terminal                                                                                                                                                                                            | [`docs/code-server.md`](docs/code-server.md)                               |
| **Zed + Persistent ACP Daemons**                 | `0600` Unix sockets | Five `systemd --user` daemons (`acp-opencode`, `acp-agy`, `acp-grok`, `acp-cursor`, `acp-gemini`) managed by `scripts/acp-hands.sh`                                                                                                                                                                                                              | [`docs/zed-acp.md`](docs/zed-acp.md)                                       |
| **Planner Dashboard** (`mcp-planner-server/`)    | `127.0.0.1:8108`    | Capacity-aware Kanban board, lead-time metrics, and QA budget enforcement                                                                                                                                                                                                                                                                        | [`docs/kanban-board-manager-guide.md`](docs/kanban-board-manager-guide.md) |
| **Prompt Composer** (`tools/prompt-composer/`)   | Static / local      | Structured XML prompt and `DESIGN.md` token preview workbench                                                                                                                                                                                                                                                                                    | [`tools/prompt-composer/README.md`](tools/prompt-composer/README.md)       |

---

## Repository Structure

```text
cognitive-lead-hq/
├── agents/                 # Canonical Hands personas (cognitive-executor, cognitive-discovery)
├── brain-viewer/           # Loopback ACP Brain Chat bridge + responsive web UI
├── docs/                   # Architecture, conventions, harness guides, and runbooks
├── harnesses/              # Generated multi-harness bundles (8 targets, 248 files, never hand-edited)
├── mcp-brain-bridge/       # Brain turn MCP server (:8105)
├── mcp-browser-server/     # Local headless Chromium UI/a11y QA MCP (:8109)
├── mcp-common/             # Shared stdlib .env & configuration utilities
├── mcp-context-server/     # AST/tree-sitter graph, hybrid fastembed+RRF, 19 tools (:8102)
├── mcp-lint-server/        # Task file & Markdown linting MCP (:8101)
├── mcp-memory-server/      # Persistent project memory shards MCP (:8103)
├── mcp-planner-server/     # Kanban capacity & QA-budget MCP + dashboard (:8108)
├── prompts/                # Fragment sources assembled into system-prompt*.md
├── scripts/                # Build, harness sync, ACP daemon, and shell-alias scripts
├── services/               # 16 systemd --user units, launchd plists, and Windows templates
├── skill-templates/        # 27 canonical reusable skills synced to all harnesses
├── tasks/                  # Decentralized Kanban truth (backlog, in-progress, qa, completed, archive)
├── tests/                  # Pytest + Node VM regression suite
├── tools/                  # Prompt Composer and helper assets
└── zen-bridge/             # Loopback LiteLLM provider gateway (:8081)
```

---

## Complete 27-Skill Agent Registry

All **27** canonical skills live in `skill-templates/` and sync into **28** global skill directories for Cursor, Grok, and Gemini CLI (27 HQ skills + `cognitive-executor`).

| Category                     | Skills                                                                                                                                                                                     |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Workflow & Governance**    | `brain-orchestration`, `code-search`, `doc-coauthoring`, `github`, `governance`, `kanban-lifecycle`, `project-memory`, `prompt-refactor`, `testing-verification`, `versioning-and-release` |
| **Operations & Tooling**     | `blowsh`, `browser-qa`, `database-migration`, `debug-instrumentation`, `design-md`, `telegram-suite`                                                                                       |
| **Backend & APIs**           | `flask-python`, `nestjs-prisma-vertical`, `node-hexagonal-api`, `python-fastapi`, `spring-boot`                                                                                            |
| **Frontend, Mobile & GenUI** | `android-kotlin`, `nextjs`, `openui`, `react-native-expo`, `react-vite`, `vue-nuxt`                                                                                                        |

---

## Multi-Harness Generation & Shell Launchers

`agents/*.md` and `skill-templates/*/` are the single editable source of truth. Run `python3 scripts/build_antigravity_plugin.py` to regenerate `harnesses/` (`--check` verifies 248 generated files across 8 harnesses). The platform runs 8 loopback MCP singletons on `127.0.0.1:8101`–`:8103` and `:8105`–`:8109`, and ships 16 systemd units under `services/`. Cursor, Grok, and Gemini CLI install 28 skills (27 canonical skills plus `cognitive-executor`).

Source `scripts/shell-aliases.sh` in `~/.bash_aliases` for role-locked launchers:

- **Hands launchers (ZAC-enforced):** `agy-hands` (or `agy`), `oc-hands`, `grok-hands` (or `grok`), `gemini-hands`, `cursor-hands`.
- **Zero-tool Brain launchers:** `agy-brain`, `oc-brain`, `grok-brain`, `gemini-brain`, `claude-brain`.

---

## Documentation Index

- [`AGENTS.md`](AGENTS.md) — Mandatory entry point, ZAC guardrails, and task lifecycle rules
- [`DESIGN.md`](DESIGN.md) — Dark/Light `--gd-*` design tokens and WCAG 2.2 AA UI baseline
- [`docs/architecture.md`](docs/architecture.md) — Dual-mode topology, MCP ports, and prompt assembly
- [`docs/conventions.md`](docs/conventions.md) — SOLID, DateTime, DSP, and multi-harness sync rules
- [`docs/brain-viewer.md`](docs/brain-viewer.md) — Brain ACP Chat setup, voice transcoding, Focus mode, and inline comments
- [`docs/web-shell.md`](docs/web-shell.md) — Loopback web shell, session close, file links, and notifications
- [`docs/zen-bridge.md`](docs/zen-bridge.md) — Loopback LiteLLM provider gateway on `127.0.0.1:8081`
- [`docs/telegram-setup.md`](docs/telegram-setup.md) — Telegram MCP credentials, accounts, and allowed roots
- [`docs/code-server.md`](docs/code-server.md) — `code-server` browser IDE + side-by-side Hands workflow
- [`docs/services.md`](docs/services.md) — Complete loopback MCP, ACP, and sidecar port map
- [`docs/zed-acp.md`](docs/zed-acp.md) — Zed Remote + persistent ACP daemon runbook
- [`docs/antigravity.md`](docs/antigravity.md) — Antigravity plugin install and permission grants
- [`docs/cursor.md`](docs/cursor.md) — Cursor Hands adapter, hooks, and MCP permissions
- [`docs/grok.md`](docs/grok.md) — Grok Build Terminal UI adapter and brain profile
- [`docs/gemini-cli.md`](docs/gemini-cli.md) — Gemini CLI extension link and brain settings
- [`docs/README.md`](docs/README.md) — Full `docs/` slice index
