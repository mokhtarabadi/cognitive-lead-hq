# Antigravity as a Hands

Antigravity (`agy` CLI, App, IDE) can run as a Hands for this platform. The integration is the plugin `harnesses/cognitive-lead-agy/`. It is additive: no OpenCode file changes (`opencode.json`, `agents/*.md`, `.opencode/*`, global OpenCode config).

Docs checked 2026-12-09 (updated and verified against `agy 1.6.5` on 2026-12-29): `antigravity.google/docs/{mcp,plugins,build-plugins,hooks,rules,subagents,cli/using,cli/modes}.md`.

## What works

| Need                           | Antigravity mechanism                                                                      | Status                                                                                 |
| ------------------------------ | ------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------- |
| MCP servers                    | Plugin `mcp_config.json`, Streamable HTTP via `serverUrl`                                  | All eight daemons (`8101-8103`, `8105-8109`) answer an MCP `initialize` on `127.0.0.1` |
| Custom agents                  | Plugin `agents/*.md` (`cognitive-executor` main, `cognitive-discovery` read-only subagent) | `agy plugin validate --strict` passes                                                  |
| Git deny list (ZAC)            | `PreToolUse` hook `scripts/zac_guard.py`                                                   | Denies add, commit, checkout, push; allows `git mv`                                    |
| Protocol and tool-name mapping | Plugin rule `rules/antigravity-hands.md` (always on)                                       | Loaded with the plugin                                                                 |
| Root rules                     | `AGENTS.md` is read natively                                                               | Already active                                                                         |

Code Mode (`execute` as `tools.<server>.<tool>`) is OpenCode-specific. Antigravity calls MCP tools with `call_mcp_tool` (lazy-loaded by default; mark hot tools `eager` in `mcp_config.json` if needed).

Agent frontmatter note: the `tools` allowlist covers built-in tools only (and defaults to empty when omitted or switched via `/agents`). Listing `call_mcp_tool`, `list_resources`, or `read_resource` there makes the session fail with "tool not found in registry" because MCP tools are injected automatically. The executor therefore explicitly allowlists Antigravity's built-in execution tools (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_subagents`, `define_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`); the read-only discovery agent allowlists `read_file` and `search_web`.

Headless runs (`agy -p`) cannot prompt for the `mcp` permission and auto-deny it. Test interactively, or add an `mcp(...)` allow rule under `permissions.allow` in Antigravity settings.

## OpenCode plugins versus native Antigravity features

| OpenCode plugin        | Antigravity equivalent                          | Action                                                         |
| ---------------------- | ----------------------------------------------- | -------------------------------------------------------------- |
| Smart Compact          | Native `/compact`                               | Not ported. Durable state stays in the task file.              |
| Goal plugin            | Native `/goal` and the `update_steps` checklist | Not ported. Evidence-gated completion stays an HQ Kanban rule. |
| todolist (`todowrite`) | Native `update_steps` live checklist            | Not ported.                                                    |

Gap to know: the Goal plugin's evidence gate (it executes recorded test commands before completing) has no native twin. In Antigravity the gate is the task file's Verification Evidence plus QA.

## Install

```bash
python3 scripts/build_antigravity_plugin.py --check
agy plugin validate --strict harnesses/cognitive-lead-agy
agy plugin install harnesses/cognitive-lead-agy
agy --agent cognitive-executor
```

Start the MCP daemons first (see `services.md`).

### Global permissions (no `--dangerously-skip-permissions` needed)

Add `"agentMode": "auto"` (to persist Auto mode and suppress the unconfigured-default notice introduced in `v1.5.7+`), `"usageIndicators"` (`v1.5.28+` opt-in status-line indicators), and the default permission rules from `harnesses/cognitive-lead-agy/settings.json.template` to `~/.gemini/antigravity-cli/settings.json` (see `LLM.txt` §7.11):

```json
{
  "agentMode": "auto",
  "usageIndicators": ["context", "quota", "reset"]
}
```

The file at `~/.gemini/antigravity-cli/settings.json` lives outside the repository. Keep its model, trusted workspaces, and credentials. When this permission contract changes, copy the template `permissions` rules into that file. Do not replace the rest of the file.

- **Allow:** permission grants must be `action(target)`. `agy 1.5.30` ignores a bare name such as `write_file` and logs `invalid grant string`. Use `read_file(*)` and `write_file(*)` for file tools (`edit_file` is covered by `write_file`), `command(*)` for `run_command` and every other shell command, `read_file(/tmp)` and `write_file(/tmp)`, and all non-destructive `cognitive-lead_*` MCP tools (`context/*`, `lint/*`, `brain/*`, `web/*`, `telegram/*`, `planner/*`, `browser/*`, and `memory/{list_namespaces,search_memory,read_memory,store_memory,rebuild_memory_index}`). Tools with no permission action (`search_web`, `invoke_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`) are not allow-list entries. `mcp_config.json` sets `telegram.timeoutSeconds` to `300`. Deny beats ask beats allow, so the Git denies and the `rm` asks still win over `command(*)`. `agy acp` has no `--mode` flag. `agentMode` selects the startup execution mode (`auto`, `accept-edits`, `plan`, or `""` for default). Zed can still set the ACP session mode. `toolPermission` is a separate key and stays `request-review` so Deny and Ask rules keep winning. Do not set `toolPermission` to `always-proceed`. That matches `--dangerously-skip-permissions` and skips the Git denies. The `write_file(*)` and `command(*)` allows are what stop ACP from auto-denying a write or a shell call it cannot prompt for.
- **Ask:** `mcp(cognitive-lead_memory/delete_memory)`, `command(rm -rf)`, `command(rm)`, and `command(regex:.*\brm\b.*)`.
- **Deny:** `mcp(cognitive-lead_browser/browser_run_code_unsafe)`, `command(git add)`, `command(git checkout)`, `command(git commit)`, `command(git push)`, and `command(regex:.*\bgit(\s+-[^\s]+(\s+[^\s]+)?)*\s+(add|checkout|commit|push)\b.*)` (defense in depth alongside `zac-guard`). The prefix rules cover `git add .`. The regex covers flag forms such as `git -C <path> push` and absolute paths such as `/usr/bin/git push`.

### Auth, Usage, and Validation (`agy 1.6.5`)

- **Shell auth & quota:** `agy login` (`--no-browser`, `--status`), `agy logout`, and `agy usage` manage CLI OAuth credentials and inspect account quota directly from the shell.
- **Hook enforcement:** `PreToolUse` hooks in `hooks.json` returning `ask` or `deny` prompt or deny as configured even on tools without static permission resources.
- **Plugin hygiene:** `agy plugin validate --strict` warns on dot-prefixed paths or `__pycache__` directories under plugin folders; keep `scripts/__pycache__/` and `harnesses/cognitive-lead-agy/scripts/__pycache__/` clean before validating or bundling.

### Regenerating after OpenCode edits

The plugin's `agents/*.md` and `skills/*/` are generated from `agents/*.md` and `skill-templates/*/` by `scripts/build_antigravity_plugin.py`. Oversized `SKILL.md` files (>23 KB) are split into `SKILL.md` + `references/continued-*.md` so every byte stays readable under Antigravity's 24 KB body limit. After editing any OpenCode agent or skill template, run:

```bash
python3 scripts/build_antigravity_plugin.py
agy plugin install harnesses/cognitive-lead-agy
```

## Multi-account CLI with `agy-auth`

Official `agy` keeps one active account at a time. To manage multiple personal or work accounts for `agy` CLI and Antigravity Desktop, use `@fikrilal/agy-auth`:

### Install

```bash
npm install -g @fikrilal/agy-auth
agy-auth version
```

> Note: the unscoped npm package `agy-auth` is an unrelated project. Always install `@fikrilal/agy-auth`.

### Add, list, switch, and rotate accounts

```bash
# Sign in a new account via Google OAuth (or save the currently signed-in account)
agy-auth login --alias personal
agy-auth add --alias personal

# Add a second account and list stored accounts + quota
agy-auth login --alias work
agy-auth list
agy-auth list --all --live

# Switch by alias/query, toggle to previous, or switch CLI + Desktop with relaunch
agy-auth switch work
agy-auth switch -
agy-auth switch work --target=all --relaunch --live

# Auto-rotate to an account with remaining 5-hour quota, or compare quota groups
agy-auth rotate
agy-auth usage --all

# Inspect storage paths and credential health
agy-auth path
agy-auth status
```

### Storage and caveats

- **Storage:** Active credentials mirror to the OS keyring and `~/.gemini/antigravity-cli/antigravity-oauth-token`. Stored snapshots and backups are encrypted with AES-256-GCM under `~/.config/agy-auth/`. Back up `~/.config/agy-auth/encryption.key` separately; without it, encrypted snapshots cannot be recovered.
- **Restart required:** Always restart running `agy` and Antigravity Desktop sessions after switching, because active sessions keep the previous credential and install ID in memory.
- **Unofficial tool:** `agy-auth` is not affiliated with Google; review Google's terms and your organization's policies before using it with work or enterprise accounts.
- **Optional complement:** `zcop/agy-cli-manager` can be paired alongside `agy-auth` when you need live log-tailing for mid-task quota failover.

## Out of scope

Unofficial OpenCode OAuth bridges (`opencode-antigravity-auth`, Antigravity API proxies) are not used. Antigravity's terms forbid using its OAuth tokens in third-party software, and sharing or pooling entitlements across users.

## Workspace discovery

`agy` auto-discovers every directory under `.agents/plugins/` that has a root `plugin.json`. This repo keeps that directory empty. The Antigravity bundle is built at `harnesses/cognitive-lead-agy/` and installed only to `~/.gemini/config/plugins/cognitive-lead/`. The other harnesses also live under `harnesses/` and are installed into their own global homes. Opening this repo must not load a second `cognitive-executor`.

Antigravity shares `~/.gemini/` with Gemini CLI (`LLM.txt` §7.14) and may surface `~/.gemini/GEMINI.md` as `<RULE[user_global]>` alongside `rules/antigravity-hands.md`. Keep `~/.gemini/GEMINI.md` intact so Gemini CLI stays functional; Antigravity tool mappings remain governed by `rules/antigravity-hands.md`.

## Next targets

The goal is one repo that installs into OpenCode (`harnesses/cognitive-lead-opencode/`), Antigravity (`harnesses/cognitive-lead-agy/`), Cursor (`harnesses/cognitive-lead-cursor/`), Grok Build (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus scaffolded future targets (`harnesses/cognitive-lead-claude`, `harnesses/cognitive-lead-codex`, `harnesses/cognitive-lead-muse`). `scripts/build_antigravity_plugin.py` manages all 8 harnesses through `HARNESS_REGISTRY` and enforces globally unique manifest names. See `docs/zed-acp.md` for persistent ACP daemon setup.

## Brain agent (cognitive-brain)

The Antigravity bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the unified `system-prompt.md` (no platform banner inside the prompt body). Its frontmatter selects it as the primary agent (`mainAgent: true`, `subagent: false`), allows no tools (`tools: []`), disables command execution (`commandExecutionPolicy: "off"`), drops MCP and customization inheritance (`inheritMcp: false`, `inheritCustomizations: false`), and removes the default Antigravity prompt sections and default tools (`excludeDefaultComponents: true`), so `system-prompt.md` is the whole system prompt. Launch it through the `agy-brain` shell launcher or with `agy --agent cognitive-brain`; headless probes use `agy --agent cognitive-brain --print --disable-slash-commands --output-format json`.

Declaration audit (verified live on `agy` 1.5.30): the headless stream-json `init` event still declares the full built-in tool catalog, including task management and command execution, through both the workspace-agent route and the workspace-plugin route, even though the definition sets `tools: []`, `commandExecutionPolicy: "off"`, and `excludeDefaultComponents: true`. Upstream reports likewise show `disallowedTools` and `disabledTools` keys being ignored entirely. The generated definition therefore follows the documented contract and the model made zero tool calls during the live probe, but declaration-level zero-tool enforcement is an upstream gap on this version: re-inspect the `init` event after every `agy` upgrade instead of trusting the definition alone. Verified on 2026-12-29 against `agy 1.6.5` (`agy --agent cognitive-brain --disable-slash-commands --output-format json --print='Reply with OK only.'`): exited `0` with `status: "SUCCESS"`, `response: "OK\n"`, and `num_turns: 1` (single-turn text reply, zero tool calls); `--output-format json` omits the `stream-json` `init` catalog event, so the `1.5.30` declaration-audit finding remains the last `init`-event verification.

### Zero-tool ACP Brain chat (replaces headless `render_output` pipe)

The headless `command agy --agent cognitive-brain` + `render_output` Brain Viewer MCP pipe was removed. Instead, the loopback ACP Brain chat (`brain-viewer/`) spawns `agy acp --agent cognitive-brain --stdio` (and `opencode acp`, `gemini -e none --acp`, `grok --no-auto-update --cwd harnesses/cognitive-lead-grok/brain-profile --agent cognitive-brain --no-subagents --disable-web-search --disallowed-tools <brain-profile/disallowed-tools.txt> agent stdio`) with `mcp_servers=[]` and strict `DeniedOutcome` permission rejection. Interactive `agy-brain`, `grok-brain`, `oc-brain`, `gemini-brain`, and `claude-brain` remain free of auto-approve flags, and global `settings.json` stays untouched. The web chat renders Markdown, OpenUI, Mermaid 12.4.1 (pinned jsDelivr CDN with SRI, Copy fallback), and copyable XML fences.
