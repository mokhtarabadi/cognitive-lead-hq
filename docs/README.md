# Slice: docs

## Duties

Human-readable spec hub for conventions, architecture-adjacent guides, service topology, and milestone history. Bound spec files (`conventions.md`, `brain-bridge.md`) govern Hands behavior.

## Files

- `conventions.md` — Syntax, naming, file boundaries, and automation patterns (bound spec).
- `architecture.md` — Repository topology for Manual and Relay modes and the prompt assembly pipeline. Legacy `automatic` fails closed to `manual`.
- `data_model.md` — Kanban task file schema, session transcripts, brain outputs, goal state, and memory shards.
- `brain-viewer.md` — Brain ACP Chat (`brain-viewer/`) operator guide (auth, `httpx` launch flag, graceful SSE stop, CDN-first fonts, Auto-RTL prose, voice recording + FFmpeg, Focus/Fullscreen, inline commenting).
- `code-server.md` — Browser IDE (`code-server`) setup, `systemd --user` unit, SSH/Cloudflare tunnel, and side-by-side Hands workflow.
- `antigravity.md` — Antigravity as a Hands: plugin contents, native replacements for OpenCode plugins, install steps.
- `cursor.md` — Cursor / Grok Build as a Hands: plugin bundle, `~/.cursor/` global setup, permissions, standalone `cursor-agent` identity, `grok` migration path.
- `grok.md` — Grok Build Terminal UI (`grok`) as a Hands: `~/.grok/` config, `PreToolUse` ZAC hook, plain-Markdown rules, launcher wrapper.
- `gemini-cli.md` — Gemini CLI (`gemini`) as a Hands: extension manifest, `BeforeTool` ZAC hook, Policy Engine TOML, launcher wrapper.
- `brain-bridge.md` — Brain Bridge protocol reference for QA/review turns and the environment table.
- `blowsh-proxy-options.md` — Overview of blowsh egress: direct by default, any HTTP proxy as an opt-in backend.
- `blowsh-direct-egress.md` — Default mode: no proxy container, direct egress.
- `compaction.md` — Context compaction and smart-compact usage.
- `opencode-shell-strategy.md` — Shell execution strategy.
- `services.md` — Service topology for MCP daemons.
- `zed-acp.md` — Zed Editor over SSH Remote + persistent ACP daemons (`acp-opencode`, `acp-agy`, `acp-grok`) as the first-class Hands workspace.
- `zen-bridge.md` — Loopback LiteLLM provider gateway (`zen-bridge.service`).
- `setup.md` — Environment setup guide.
- `kanban-board-manager-guide.md` — Manager guide for the Planner Kanban board and dashboard.
- `kanban-policies.md` — Kanban lane rules, WIP limits, and capacity policies.
- `planner-mcp-plan.md` — Architecture and roadmap for `mcp-planner-server`.
- `web-shell.md` — Loopback `scripts/web-shell-proxy.py` + `ttyd` + `tmux` browser shell with in-place `Ctrl+b s` tree sidebar (`web-shell.service`).
- `telegram-setup.md` — Telegram sync setup.
- `telegram-message-formatting.md` — Message formatting contract for the Telegram MCP (parse mode, length limit, ZWNJ, topic targeting).
- `living-folder-docs-roadmap.md` — Rollout roadmap for Living Folder Docs.
- `workflow-upgrade-v8.4.5.md` — Workflow upgrade notes.
- `history/` — Per-milestone summaries (milestone-1 through milestone-29).

## Key Risks & Invariants

- `conventions.md` is a bound spec for QA/Reviewer seats; edits change quality gates.
- Non-English translation still requires Step 0 validation first. Voice-dictated and mixed-language inputs also pass Step 0.7 normalization: strip fillers and false starts, resolve backtracking, and restore canonical English technical tokens before translation. Standalone English approval literals bypass `prompt-refactor` unmodified.
- History summaries are append-only; never rewrite past milestones.
- New cross-cutting rules must also land in `AGENTS.md` and the active skill templates.
- Relay docs distinguish cognitive mode from chat delivery mode, and `LLM.txt` records the `9.105.0` relay cutover without masking Path B shell failures.
