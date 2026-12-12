# Gemini CLI (`gemini`) as a Hands

Gemini CLI (`gemini`) runs as a Hands alongside OpenCode, Antigravity, Cursor (`agent`), and Grok Build (`grok`). It installs into `~/.gemini/{settings.json,GEMINI.md,policies/,extensions/,skills/,agents/}` and **never** collides with Antigravity (`~/.gemini/config/` and `~/.gemini/antigravity-cli/`). No OpenCode file is modified.

Docs checked 2026-12-08: `geminicli.com/docs/{extensions/reference,tools/mcp-server,cli/skills,hooks,hooks/reference,core/subagents,reference/policy-engine,cli/gemini-md,cli/cli-reference,cli/settings,cli/tutorials/task-planning}/`.

## What works

| Need                                  | Gemini CLI mechanism                                                                                                                                                                                                                                                                                | Status                                                                             |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| Extension bundle                      | `.agents/plugins/cognitive-lead-gemini/` (`gemini-extension.json`), linked into `~/.gemini/extensions/cognitive-lead`                                                                                                                                                                               | Ready (`gemini extensions link`)                                                   |
| MCP servers                           | `mcpServers` in `gemini-extension.json` using Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8108`, `trust: true`)                                                                                                                                                                           | Ready (`mcp_<server>_<tool>`)                                                      |
| Skills (25 HQ + `cognitive-executor`) | Extension `skills/` only (single carrier)                                                                                                                                                                                                                                                           | Keep `~/.agents/skills/` absent; no `~/.gemini/skills` copy                        |
| Read-only subagent                    | `agents/cognitive-discovery.md` inside the extension (`kind: local`, read-only tools)                                                                                                                                                                                                               | Generated from `agents/cognitive-discovery.md`                                     |
| Git deny list (ZAC)                   | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and the extension's `policies/zac.toml` (`priority = 999`)                                                                                                                                                                                 | Unit-tested (denies `git add/checkout/commit/push` even in `--approval-mode=yolo`) |
| Root rules                            | `~/.gemini/settings.json` sets `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}`, `"general": {"defaultApprovalMode": "auto_edit"}` (CLI launches still use `--approval-mode=yolo` via `scripts/shell-aliases.sh`), `"security": {"folderTrust": {"enabled": false}}`, plus `GEMINI.md` mapping | Loads `AGENTS.md` natively without untrusted-folder MCP disablement                |

## OpenCode plugins versus native Gemini CLI features

| OpenCode plugin        | Gemini CLI equivalent                                                 | Action      |
| ---------------------- | --------------------------------------------------------------------- | ----------- |
| Smart Compact          | Built-in `/compress` and `model.compressionThreshold`                 | Not ported. |
| Goal plugin            | Active Kanban task file + `write_todos` (no built-in `/goal` command) | Not ported. |
| todolist (`todowrite`) | Built-in `write_todos` (`Ctrl+T` to toggle checklist)                 | Not ported. |

## Install and launch

The extension is the single carrier for skills, agents, hooks and policies. Do
not also copy them into `~/.gemini/skills`, `~/.gemini/agents` or
`~/.gemini/policies`: gemini 0.73.0 then prints a `Skill conflict detected` line
per skill and a `Duplicate agent name` warning, and the global copies silently
win over the extension.

```bash
python3 scripts/build_antigravity_plugin.py --check
mkdir -p ~/.gemini/extensions
cp .agents/plugins/cognitive-lead-gemini/settings.json.template ~/.gemini/settings.json
cp .agents/plugins/cognitive-lead-gemini/GEMINI.md ~/.gemini/GEMINI.md
ln -sfn "$(pwd)/.agents/plugins/cognitive-lead-gemini" ~/.gemini/extensions/cognitive-lead
rm -rf ~/.gemini/skills ~/.gemini/agents
rm -f ~/.gemini/policies/zac.toml
```

Source `scripts/shell-aliases.sh` so `gemini` launches with
`--approval-mode=yolo --skip-trust` and `GEMINI_FORCE_FILE_STORAGE=true` while
subcommands (`gemini extensions`, `gemini mcp`, `gemini skills`, etc.) pass
through unchanged.

### Login on a headless/dedicated host

Use the helper, not the TUI. `gemini` performs its OAuth login inside the TUI,
where the manual-code prompt aborts after five minutes and retries with a
**fresh** PKCE challenge and a new URL — so a code copied from the earlier screen
answers `invalid_grant`, the retry prints a new link, and the error itself is
erased with the alternate screen when the terminal closes.

`scripts/gemini_oauth_login.py` does one authorization with one stable
challenge, no timer, and prints Google's exact error body on failure:

```bash
python3 scripts/gemini_oauth_login.py
```

Open the printed URL in a browser on any machine, sign in, approve, and paste
the code at the prompt. The code is exchanged immediately by the same process
that generated the challenge, so the verifier cannot drift. On success it writes
`~/.gemini/oauth_creds.json` (mode 0600) in the shape the CLI's own
`cacheCredentials` writes, and `gemini` starts already authenticated.

Modes: `--dry-run` prints the URL only. `--state PATH` saves the verifier and
stops, and a later `--state PATH --exchange <code>` performs the exchange — use
that when the URL and the code are answered in different processes. The state
file is owner-only and is deleted once the exchange succeeds.

`gemini` authenticates through Google OAuth only when
`security.auth.selectedType` and `security.auth.enforcedType` are both
`oauth-personal` in `~/.gemini/settings.json`; otherwise a failed attempt falls
back to the API-key dialog and rewrites `selectedType` to `gemini-api-key`.

The TUI path still exists as a fallback and needs a real terminal (never a tmux
relay or a pipe: non-TTY stdout makes the CLI abort with "Manual authorization is
required but the current session is non-interactive"):

```bash
GOOGLE_GENAI_USE_GCA=true gemini --skip-trust
```

Use only the URL printed by that same process: each start creates a fresh PKCE
challenge, so a code from an earlier URL answers `invalid_grant` and the CLI
prints a new link. Never open the same URL twice.

Verify either path with:

```bash
GEMINI_FORCE_FILE_STORAGE=true gemini -p "Reply with exactly: GEMINI_LIVE_OK"
```

> Server-side retirement (2026-06-18): unpaid-tier and Google One accounts are
> refused with "This client is no longer supported for Gemini Code Assist for
> individuals" even with a valid OAuth credential. Three supported ways forward:
> set `GOOGLE_CLOUD_PROJECT` to a Workspace/Cloud/Developer Program project,
> switch to `GEMINI_API_KEY` from AI Studio, or use the Antigravity CLI (already
> live on this host) as the Gemini path.
