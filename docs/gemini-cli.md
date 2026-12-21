# Gemini CLI (`gemini`) as a Hands

Gemini CLI (`gemini`) runs as a Hands alongside OpenCode, Antigravity, Cursor (`agent`), and Grok Build (`grok`). It installs into `~/.gemini/{settings.json,GEMINI.md,extensions/}` and **never** collides with Antigravity (`~/.gemini/config/` and `~/.gemini/antigravity-cli/`). No OpenCode file is modified.

Docs checked 2026-12-08: `geminicli.com/docs/{extensions/reference,tools/mcp-server,cli/skills,hooks,hooks/reference,core/subagents,reference/policy-engine,cli/gemini-md,cli/cli-reference,cli/settings,cli/tutorials/task-planning}/`.

## What works

| Need                                  | Gemini CLI mechanism                                                                                                                                                                                                                                                                                | Status                                                                                                                              |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| Extension bundle                      | `harnesses/cognitive-lead-gemini/` (`gemini-extension.json`, `"name": "cognitive-lead-gemini"`), linked into `~/.gemini/extensions/cognitive-lead-gemini`                                                                                                                                           | Ready (`gemini extensions link`)                                                                                                    |
| Persistent ACP daemon                 | `services/acp-gemini.service` via `scripts/acp-hands.sh serve gemini` (`gemini --acp --approval-mode auto_edit`)                                                                                                                                                                                    | Ready (`acp-gemini.service`)                                                                                                        |
| MCP servers                           | `mcpServers` in `gemini-extension.json` using Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8109`, `trust: true`)                                                                                                                                                                           | Ready (`mcp_<server>_<tool>`)                                                                                                       |
| Skills (27 HQ + `cognitive-executor`) | Extension `skills/` only (single carrier)                                                                                                                                                                                                                                                           | Keep `~/.agents/skills/` absent; no `~/.gemini/skills` copy                                                                         |
| Read-only subagent & executor parity  | `agents/cognitive-discovery.md` (`kind: local`, read-only tools) and `agents/cognitive-executor.md` inside the extension                                                                                                                                                                            | Generated from `agents/*.md`                                                                                                        |
| Git deny list (ZAC) & unsafe MCP deny | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and the extension's `policies/zac.toml` (`priority = 999`)                                                                                                                                                                                 | Unit-tested (denies `git add/checkout/commit/push` even in `--approval-mode=yolo` and denies `mcp_browser_browser_run_code_unsafe`) |
| Root rules                            | `~/.gemini/settings.json` sets `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}`, `"general": {"defaultApprovalMode": "auto_edit"}` (CLI launches still use `--approval-mode=yolo` via `scripts/shell-aliases.sh`), `"security": {"folderTrust": {"enabled": false}}`, plus `GEMINI.md` mapping | Loads `AGENTS.md` natively without untrusted-folder MCP disablement                                                                 |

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
cp harnesses/cognitive-lead-gemini/settings.json.template ~/.gemini/settings.json
cp harnesses/cognitive-lead-gemini/GEMINI.md ~/.gemini/GEMINI.md
ln -sfn "$(pwd)/harnesses/cognitive-lead-gemini" ~/.gemini/extensions/cognitive-lead-gemini
rm -f ~/.gemini/extensions/cognitive-lead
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
> live on this host) as the Gemini path. ACP mode (`gemini --acp`) rejects the
> same individual logins; set `GOOGLE_CLOUD_PROJECT` or
> `GOOGLE_CLOUD_PROJECT_ID`, or migrate to Antigravity.

## Brain mode (gemini-brain)

The Gemini bundle ships the prompt-only Brain inputs without a callable agent definition: `prompts/system-prompt.manual.md` (a verbatim copy of the built manual prompt) and `settings.brain.json`. The `gemini-brain` shell launcher wires them into a main-session run: `GEMINI_SYSTEM_MD` points at the prompt copy and replaces the built-in system prompt completely (it is not merged), `-e none` disables every extension, `GEMINI_FORCE_FILE_STORAGE=true` keeps credentials on the encrypted file backend, and `GEMINI_CLI_SYSTEM_SETTINGS_PATH` injects `settings.brain.json` as the system settings layer. That settings file sets `tools.core` to an empty allowlist and `mcp.allowed` to an empty list, so no built-in tool and no MCP server is offered (verified on 0.73.0: an empty `mcp.allowed` array is defined and denies every server, while `mcp.excluded` matches literal server names, not globs; the obsolete `tools.mcp` key is gone), and points `context.fileName` at a nonexistent filename with empty memory boundary markers, so no hierarchical context file is loaded next to the manual prompt. Prefer the installed extension copy under `~/.gemini/extensions/cognitive-lead-gemini` when present as a real directory; a symlinked extension install falls back to the bundle copy inside the repo clone, because Gemini refuses system settings reached through an insecure symlink parent (observed live on this host). The server-side retirement note above applies to Brain runs exactly as it does to Hands runs.
