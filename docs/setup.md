# Setup Guide

This document covers installation and setup for all platform tools and dependencies.

## Prerequisites

- [Node.js](https://nodejs.org/) (v20+ LTS) and npm
- [OpenCode](https://opencode.ai) (latest version)
- [uv](https://docs.astral.sh/uv/) (for Python-based MCP servers)
- [GitHub CLI](https://cli.github.com/) (`gh`) — for GitHub operations

## GitHub CLI (gh)

The [GitHub CLI](https://cli.github.com/) (`gh`) is required for GitHub operations — pull request triage, issue management, CI/CD run analysis, and API queries. See the [`github` skill](../skill-templates/github/SKILL.md) for the canonical workflow reference.

### Verify Installation

```bash
gh --version
gh auth status
```

### Install (if missing)

**Debian/Ubuntu:**

```bash
(type -p wget >/dev/null || (sudo apt update && sudo apt-get install wget -y)) \
&& sudo mkdir -p -m 755 /etc/apt/keyrings \
&& out=$(mktemp) && wget -nv -O$out https://cli.github.com/packages/githubcli-archive-keyring.gpg \
&& cat $out | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg > /dev/null \
&& sudo chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg \
&& echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null \
&& sudo apt update \
&& sudo apt install gh -y
```

**macOS:**

```bash
brew install gh
```

### Authenticate

```bash
gh auth login
```

## MCP Servers

The project uses eight loopback HTTP MCP singletons (one process each, shared across sessions, `MCP_TRANSPORT=streamable-http`: `8101` lint, `8102` context, `8103` memory, `8105` brain, `8106` telegram, `8107` blowsh, `8108` planner, `8109` browser — see `docs/services.md`). `opencode.json` points at them via `type: "remote"` — no stdio entries remain.

**Code Mode:** every server runs in Code Mode (default `codemode: true`) — all tool schemas stay out of the system prompt and every call routes through `execute`. Manager decision 2026-11-06. See `docs/services.md` for the rationale table.

| Server               | Purpose                                                                       | Singleton (port)             |
| -------------------- | ----------------------------------------------------------------------------- | ---------------------------- |
| `mcp-context-server` | `.gitignore`-aware file reading, tree exploration                             | 8102 (`mcp-context.service`) |
| `mcp-memory-server`  | Persistent project memory (namespaces + index)                                | 8103 (`mcp-memory.service`)  |
| `mcp-lint-server`    | Task file linting and Markdown validation                                     | 8101 (`mcp-lint.service`)    |
| `mcp-brain-bridge`   | Unified Brain bridge: `brain_turn` (loopback Brain ACP Chat relay v2)         | 8105 (`mcp-brain.service`)   |
| `mcp-planner-server` | Kanban capacity, claim transitions & QA-budget dashboard                      | 8108 (`mcp-planner.service`) |
| `mcp-browser-server` | Local headless Chromium UI/a11y QA via Playwright MCP                         | 8109 (`mcp-browser.service`) |

Each unit launches its server via the persistent venv interpreter (`<dir>/.venv/bin/python <dir>/server.py`, never `uv run` — `uv` startup exceeds the V2 connect timeout under multi-session spawn load, 2026-09-29 fix), with `MCP_TRANSPORT=streamable-http` plus `MCP_HOST`/`MCP_PORT` in the unit environment.

> **Brain Bridge active:** QA/review run through one MCP
> (`brain_turn`).
> Global installs additionally run `blowsh` + `telegram`.

### Environment: MCP servers

**MCP servers self-load `.env`.** Each Python server reads
`<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env` at import
(first match wins; real process env wins over files; blank = unset). For a
global install that effective file is **`~/.config/opencode/.env`**; for
repo runs it is the repo-root `.env`. So keep `BRAIN_*` / `TELEGRAM_*`
in that file (`chmod 600`) and no unit needs an
`EnvironmentFile=`. Full detail: `docs/services.md` §Credentials.

```bash
# seed/refresh the global MCP credentials file
install -m 600 .env ~/.config/opencode/.env
systemctl --user restart mcp-brain mcp-telegram   # after key changes
```

For the first-class Zed Editor + SSH Remote + persistent ACP daemon workspace (`acp-opencode`, `acp-agy`, `acp-grok`), see [`docs/zed-acp.md`](zed-acp.md).

If you run OpenCode as a standalone daemon, give its unit `EnvironmentFile=%h/.config/opencode/.env` and let the Manager restart it.

## Development Tools

```bash
# Format all Markdown files
npx prettier --write "**/*.md"

# Run tests (RTK-first: passing suites collapse to a verdict summary)
rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/ mcp-lint-server/tests/ -q
```
