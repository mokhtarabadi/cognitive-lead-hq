# Zed Editor + Persistent ACP Daemons (First-Class Hands Workspace)

Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace for this platform, paired with Brain ACP Chat. Each project selects `manual` or `relay` in its own `.opencode/cognitive-mode.json`; `COGNITIVE_MODE` overrides if set. All five active coding CLIs — OpenCode (`opencode`), Google Antigravity (`agy`), Grok Build (`grok`), Cursor (`cursor-agent`), and Gemini CLI (`gemini`) — run as switchable Agent Client Protocol (ACP v1) servers in Zed's Agent Panel while sharing the same `cognitive-executor` contract, the 8 loopback MCP singletons (`127.0.0.1:8101–8103, 8105–8109`), and Zero-Autonomous-Commit (ZAC) enforcement. Three additional harnesses (`Claude Code`, `OpenAI Codex`, and `Muse Code`) are scaffolded in `scripts/acp-hands.sh` and `harnesses/`.

## 1. Why Persistent ACP Daemons Are Required (`zed-industries/zed#60213`)

In raw Zed Remote SSH, the remote server spawns each `agent_servers` entry as a direct stdio subprocess. When Wi-Fi drops, a laptop sleeps, or SSH reconnects, Zed replaces the remote server process and closes stdin on the ACP subprocess (`zed-industries/zed#60213`), killing any in-flight task mid-edit.

To guarantee 100% disconnect survival across all five CLIs, this repository places a stdlib-only Python Unix-socket multiplexer (`scripts/acp_daemon.py`, wrapped by `scripts/acp-hands.sh`) behind five `systemd --user` services:

```
Zed Editor (Desktop/Mobile)
  └── SSH Remote (~/.zed_server)
        └── ~/.config/zed/settings.json (agent_servers)
              └── ~/.config/opencode/scripts/acp-hands.sh <opencode|agy|grok|cursor|gemini>
                    └── 0600 Unix Socket ($XDG_RUNTIME_DIR/cognitive-lead-acp/<name>.sock)
                          └── systemd --user (acp-opencode | acp-agy | acp-grok | acp-cursor | acp-gemini)
                                └── scripts/acp_daemon.py serve <name> -- <cli-cmd>
                                      └── Long-lived CLI child + 8 Loopback MCP Singletons
```

### Disconnect-Survival Guarantees

1. **Child stdin never closes on SSH drop:** When Zed disconnects, only the thin `attach` socket closes. The `systemd --user` daemon keeps the CLI child's stdin open and sends no `session/cancel`, so the active turn runs to completion on the server.
2. **Cached `initialize` & desktop-capability stripping:** The daemon caches the child's first `initialize` response (and startup notifications such as Grok's MCP server list) and answers reconnecting Zed clients immediately from cache. Desktop-only `fs` and `terminal` client capabilities are stripped from forwarded `initialize` requests so the server-side CLI always uses its native server filesystem and shell tools.
3. **Bounded offline FIFO replay (`session/load` / `session/resume`):** While no Zed client is attached, `session/update` notifications buffer per `sessionId` in a bounded FIFO (default 16 MiB, override `ACP_DAEMON_MAX_BUFFER_BYTES`) and replay automatically when Zed reloads or resumes the session. This daemon update replay is separate from agent-side message replay: OpenCode natively replays saved messages only on `session/load`, not on `session/resume` or `session/fork` (per the official OpenCode ACP docs).
4. **Offline permission queueing (never auto-approves):** If a child emits `session/request_permission` while detached, the daemon queues it until Zed reconnects and completes `initialize`, preserving ZAC and human-in-the-loop safety.
5. **Non-evicting status inspection:** Running `acp-status` or `~/.config/opencode/scripts/acp-hands.sh status` queries `_acpmux/status` over the socket without evicting an active Zed ACP session.

## 2. Five Active Switchable ACP Hands Matrix

| Zed Agent Panel Name  | `systemd --user` Unit  | Underlying Persistent Command                                                   | `cognitive-executor` & MCP Binding                                                                                                                                                                                                                   | ZAC Defense Layer                                                                                                                                          |
| --------------------- | ---------------------- | ------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `OpenCode (Hands)`    | `acp-opencode.service` | `opencode acp`                                                                  | `default_agent: "cognitive-executor"` in repo, `harnesses/cognitive-lead-opencode/`, and global `opencode.json`; 8 remote MCP singletons (`127.0.0.1:8101-8103, 8105-8109`)                                                                          | OpenCode V2 `permissions` shell deny (`git add/checkout/commit/push`)                                                                                      |
| `Antigravity (Hands)` | `acp-agy.service`      | `agy acp --agent cognitive-executor`                                            | Global plugin `~/.gemini/config/plugins/cognitive-lead/`, built from `harnesses/cognitive-lead-agy/`                                                                                                                                                 | `~/.gemini/antigravity-cli/settings.json` `permissions.deny` + plugin `zac_guard.py` `PreToolUse` hook (omits `--dangerously-skip-permissions` by default) |
| `Grok Build (Hands)`  | `acp-grok.service`     | `grok --no-auto-update agent --always-approve stdio` | `[agent] name = "cognitive-executor"` plus `~/.grok/agents/cognitive-executor.md`. The daemon route ignores `--agent-profile` and a `GROK_AGENT` path. Rules stay `~/.cursor/rules/cursor-hands.mdc`, `~/.grok/rules/grok-hands.md`, and `AGENTS.md` | `PreToolUse` hook `zac_guard_grok.py` (`failClosed: true`) + `[[permission.rules]]` in `~/.grok/config.toml`                                               |
| `Cursor (Hands)`      | `acp-cursor.service`   | `cursor-agent acp`                                                              | Generated `agents/cognitive-executor.md` + `cognitive-discovery.md` in `harnesses/cognitive-lead-cursor/` (`name: "cognitive-lead-cursor"`) and `~/.cursor/agents/`; `mcp.json`                                                                      | `~/.cursor/cli-config.json` `permissions.deny` + `beforeShellExecution` hook `zac_guard_cursor.py`                                                         |
| `Gemini CLI (Hands)`  | `acp-gemini.service`   | `gemini --acp --approval-mode auto_edit`                                        | `harnesses/cognitive-lead-gemini/` (`name: "cognitive-lead-gemini"`) with `agents/cognitive-executor.md` + `cognitive-discovery.md`; `mcpServers`                                                                                                    | Extension `policies/zac.toml` (`priority = 999`) + `BeforeTool` hook `zac_guard_gemini.py` + `excludeTools`                                                |

### 2.1. Scaffolded Future ACP Targets (`scripts/acp-hands.sh`)

| Target Flag | Plugin Bundle                      | Official ACP Adapter Command | Install Hint                                           |
| ----------- | ---------------------------------- | ---------------------------- | ------------------------------------------------------ |
| `claude`    | `harnesses/cognitive-lead-claude/` | `claude-agent-acp`           | `npm install -g @agentclientprotocol/claude-agent-acp` |
| `codex`     | `harnesses/cognitive-lead-codex/`  | `codex-acp`                  | `npm install -g @agentclientprotocol/codex-acp`        |
| `muse`      | `harnesses/cognitive-lead-muse/`   | `muse-code-acp`              | Install `muse-code-acp` in `PATH`                      |

## 3. Global Installation & Remote Zed Setup

### 3.1. Install the ACP Scripts and `systemd --user` Units

```bash
mkdir -p ~/.config/opencode/scripts ~/.config/systemd/user
cp scripts/acp_daemon.py scripts/acp-hands.sh ~/.config/opencode/scripts/
chmod +x ~/.config/opencode/scripts/acp_daemon.py ~/.config/opencode/scripts/acp-hands.sh

cp services/acp-opencode.service services/acp-agy.service services/acp-grok.service services/acp-cursor.service services/acp-gemini.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now acp-opencode.service acp-agy.service acp-grok.service acp-cursor.service acp-gemini.service
```

### 3.2. Configure Remote `~/.config/zed/settings.json`

Zed Remote SSH forwards your desktop settings to the remote host, where **remote `~/.config/zed/settings.json` overrides them**. Install the `agent_servers` block on the remote server from `zed/settings.json.template` (replacing `/ABSOLUTE_HOME` with your actual `$HOME`, e.g. `/home/mohammad`):

```json
{
  "agent_servers": {
    "OpenCode (Hands)": {
      "type": "custom",
      "command": "/home/mohammad/.config/opencode/scripts/acp-hands.sh",
      "args": ["opencode"],
      "env": {}
    },
    "Antigravity (Hands)": {
      "type": "custom",
      "command": "/home/mohammad/.config/opencode/scripts/acp-hands.sh",
      "args": ["agy"],
      "env": {}
    },
    "Grok Build (Hands)": {
      "type": "custom",
      "command": "/home/mohammad/.config/opencode/scripts/acp-hands.sh",
      "args": ["grok"],
      "env": {}
    },
    "Cursor (Hands)": {
      "type": "custom",
      "command": "/home/mohammad/.config/opencode/scripts/acp-hands.sh",
      "args": ["cursor"],
      "env": {}
    },
    "Gemini CLI (Hands)": {
      "type": "custom",
      "command": "/home/mohammad/.config/opencode/scripts/acp-hands.sh",
      "args": ["gemini"],
      "env": {}
    }
  }
}
```

### 3.3. Verify All Five Persistent Daemons

```bash
systemctl --user is-active acp-opencode acp-agy acp-grok acp-cursor acp-gemini
~/.config/opencode/scripts/acp-hands.sh status
```

Expected output shows `RUNNING` for `opencode`, `agy`, `grok`, `cursor`, and `gemini` with their active child PIDs and `0600` socket paths.

## 4. Daily Workflow: Zed + Brain ACP Chat

1. **Open the project in Zed over SSH Remote:** Connect from Zed Desktop or Mobile to the remote server and open `/home/mohammad/cognitive-lead-hq` (or any target project).
2. **Pick your Hands in Zed's Agent Panel:** Open the Agent Panel selector and choose `OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`, `Cursor (Hands)`, or `Gemini CLI (Hands)`.
3. **Run the live cognitive mode:**
   - Manual Mode (`manual`): load `system-prompt.md` in Brain ACP Chat or an external courier chat, then paste fenced `<hands_discovery_task>` or `<hands_implementation_task>` blocks into the Zed Agent Panel.
   - For discovery turns, the Hands compiles one `context-reports/<file>.md` bundle and replies with its path; open that file in Zed and send it to the Brain.
   - For implementation turns, review the changes in Zed's native Git diff viewer and pass `tasks/qa/<task>.md` back to the Brain for `[QA Engineer]` and `[Code Reviewer]`.
   - Relay Mode (`relay` or `COGNITIVE_MODE=relay`): the Hands chains `brain_turn` itself. The Manager approves in Brain ACP Chat and never ferries task text.
4. **Reconnecting after a network drop or closing your laptop:**
   - While you are offline, the `acp-*.service` daemon keeps the CLI child running until the task finishes and stages its diff into `tasks/qa/`.
   - When you reopen Zed and reconnect SSH: if the Agent Panel shows the upstream `#60213` disconnected banner (`Server exited` or `send failed`), run **`workspace: reload`** (`Cmd+Shift+P` / `Ctrl+Shift+P`) or open a new external agent thread and import/load the previous session from Thread History (`session/load` replays any offline updates).
   - You can also run `acp-status` in Zed's integrated terminal or inspect `tasks/in-progress/` and `tasks/qa/` directly in Zed's file tree.
5. **Integrated Terminal + `tmux` Complement:** For interactive TUI commands or watching live test logs alongside the Agent Panel, open Zed's integrated terminal (`Ctrl+\``) and run `tmux new -As hands` with `scripts/shell-aliases.sh` (`oc-hands`, `agy-hands`, `grok-hands`, `acp-status`).

## 5. Troubleshooting & Rollback

| Symptom                                        | Check & Fix                                                                                                                                                                  |
| ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Zed reports `cannot connect to ACP daemon`     | Run `systemctl --user status acp-opencode acp-agy acp-grok acp-cursor acp-gemini` and `acp-status`; start any stopped unit with `systemctl --user restart acp-<name>`.       |
| Thread shows dead after SSH drop (`zed#60213`) | Check `acp-status` in Zed's terminal (`in_flight=1` means the child is still working; `in_flight=0` means it finished). Run `workspace: reload` in Zed or check `tasks/qa/`. |
| Inspect raw ACP wire traffic                   | In Zed run `dev: open acp logs`, or check daemon stderr with `journalctl --user -u acp-opencode -n 50 --no-pager`.                                                           |

**Rollback:** Stop and disable the units (`systemctl --user disable --now acp-opencode acp-agy acp-grok acp-cursor acp-gemini`) and point `~/.config/zed/settings.json` directly at `opencode acp`, `agy acp --agent cognitive-executor`, or `grok --no-auto-update agent --always-approve stdio`.

## 6. Prompt-Only Brain Isolation Matrix

Verified 2026-12-21 on this host. "Prompt-only" means the Brain agent receives the manual system prompt with no Hands MCP servers and no client tools.

| Harness     | Version             | Isolation mechanism                                                                                                                                                                                 | Evidence status                                                                                                                                                                                                           |
| ----------- | ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Grok Build  | 2.0.31 [unified]    | Interactive `grok-brain` stays supported with `--agent cognitive-brain`, profile `--cwd`, the 23-ID deny list, and `GROK_CURSOR_*_ENABLED=0`. `brain-viewer` excludes `grok` fail-closed alongside `cursor` because `agent stdio` rejects `--agent` and ignores project `[agent]` overrides. | Interactive launcher remains the supported Brain path. Brain ACP must not boot Grok until agent selection works on the background service.                                                                                 |
| OpenCode    | v2.6.7              | Brain profile with `default_agent: cognitive-brain`.                                                                                                                                                | Live ACP probe replied: "MCP servers connected: none. Client tools available: none." `OPENCODE_CONFIG_DIR` and `OPENCODE_DISABLE_PROJECT_CONFIG` were not found in the fetched V2 docs, so their status stays unverified. |
| Antigravity | 1.6.5               | Agent frontmatter `tools: []`, `inheritMcp: false`, `inheritCustomizations: false`, `commandExecutionPolicy: "off"`, `excludeDefaultComponents: true`.                                              | Live probe quota-blocked on 2026-12-21; declaration-level enforcement was last verified on 1.5.30 as an upstream gap.                                                                                                     |
| Gemini CLI  | 0.73.0              | `-e none`, `GEMINI_CLI_SYSTEM_SETTINGS_PATH=settings.brain.json` with `tools.core: []` and `mcp.allowed: []`.                                                                                       | The local 0.73.0 package proves an empty `mcp.allowed` denies all servers; ACP rejects individual Code Assist logins unless `GOOGLE_CLOUD_PROJECT` or `GOOGLE_CLOUD_PROJECT_ID` is set.                                   |
| Claude Code | not installed local | `--strict-mcp-config`, `--tools ""`, `--setting-sources ""`, `--system-prompt-file`.                                                                                                                | Verified in the official CLI reference.                                                                                                                                                                                   |
| Codex       | not installed local | Adapter `@agentclientprotocol/codex-acp`.                                                                                                                                                           | Adapter confirmed; zero-MCP flags unverified.                                                                                                                                                                             |
| Muse Code   | not installed local | `muse acp`.                                                                                                                                                                                         | Official docs: MCP servers from settings and project skills/rules do not start unless `--trust-workspace` is passed.                                                                                                      |
