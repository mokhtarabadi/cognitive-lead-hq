# Slice: docs

## Duties

Human-readable spec hub for conventions, architecture-adjacent guides, service topology, and milestone history. Bound spec files (`conventions.md`, `brain-bridge.md`) govern Hands behavior.

## Files

- `conventions.md` — Syntax, naming, file boundaries, and automation patterns (bound spec).
- `architecture.md` — Repository topology for Manual and Automatic modes and the prompt assembly pipeline.
- `antigravity.md` — Antigravity as a Hands: plugin contents, native replacements for OpenCode plugins, install steps.
- `cursor.md` — Cursor / Grok Build as a Hands: plugin bundle, `~/.cursor/` global setup, permissions, `grok` migration path.
- `grok.md` — Grok Build Terminal UI (`grok`) as a Hands: `~/.grok/` config, `PreToolUse` ZAC hook, plain-Markdown rules, launcher wrapper.
- `gemini-cli.md` — Gemini CLI (`gemini`) as a Hands: extension manifest, `BeforeTool` ZAC hook, Policy Engine TOML, launcher wrapper.
- `brain-bridge.md` — Brain Bridge protocol reference for QA/review turns and the environment table.
- `blowsh-proxy-options.md` — Overview of blowsh egress: direct by default, any HTTP proxy as an opt-in backend.
- `blowsh-direct-egress.md` — Default mode: no proxy container, direct egress.
- `compaction.md` — Context compaction and smart-compact usage.
- `opencode-shell-strategy.md` — Shell execution strategy.
- `services.md` — Service topology for MCP daemons.
- `zed-acp.md` — Zed Editor over SSH Remote + persistent ACP daemons (`acp-opencode`, `acp-agy`, `acp-grok`) as the first-class Hands workspace.
- `setup.md` — Environment setup guide.
- `telegram-setup.md` — Telegram sync setup.
- `telegram-message-formatting.md` — Message formatting contract for the Telegram MCP (parse mode, length limit, ZWNJ, topic targeting).
- `living-folder-docs-roadmap.md` — Rollout roadmap for Living Folder Docs.
- `workflow-upgrade-v8.4.5.md` — Workflow upgrade notes.
- `history/` — Per-milestone summaries (milestone-1 through milestone-23).

## Key Risks & Invariants

- `conventions.md` is a bound spec for QA/Reviewer seats; edits change quality gates.
- History summaries are append-only; never rewrite past milestones.
- New cross-cutting rules must also land in `AGENTS.md` and the active skill templates.
