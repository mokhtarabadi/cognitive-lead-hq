---
tags: [workflows, global-install, harnesses, opencode, antigravity, cursor, grok, gemini]
---

# Global Install Upgrade Workflow

Role split: `LLM.txt` Path A handles fresh installs. `LLM.txt` Path B (`## Global Upgrade Workflow (Existing Installs)`) is the step-by-step executable upgrade runbook. `workflows/global-install-upgrade` and `workflows/upstream-upgrade-dep-sync` carry the standing invariants. Command text lives in `LLM.txt`.

The shipped Brain prompt is one unified `system-prompt.md` at `v10.0.2`. Dual prompts and the eight retired stage prompt files are gone.

1. Repo-to-Global Split. Repo `opencode.json` has permissions only. Global `~/.config/opencode/opencode.json` has 8 `type: "remote"` loopback URLs on `8101`-`8103` and `8105`-`8109`. `browser_run_code_unsafe` stays denied.

2. OpenCode (`~/.config/opencode/`). Sync all MCP servers, `mcp-common`, `mcp-planner-server` (`+ static/`), `mcp-browser-server` (`npm install --no-package-lock && npx playwright install chromium`), `zen-bridge`, and `scripts/`. Keep 27 skills: prune retired directories and remove `README.md`/`DECISIONS.md`. Keep 2 agents (`cognitive-executor.md`, `cognitive-discovery.md`). Sync only unified `system-prompt.md`. Prune `system-prompt.manual.md` and `build/stage-prompts/`. Also prune `~/.config/claude-brain/prompts/system-prompt.manual.md`. Remove the four retired LiteLLM files `jev_adapter.py`, `jev_live.py`, `loop_guard.py`, and `session_ledger.py`, then verify `LITELLM_ABSENT`. Run `uv sync --frozen` before restart. Keep `~/.agents/skills/` absent.

3. Antigravity. Run `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `agy plugin install` (27 skills, 3 agents, 8 MCPs). Preserve `settings.json`.

4. Cursor (`~/.cursor/`) and Grok (`~/.grok/`). Prune retired skills and sync 28 skills, hooks, agents, and rules. Preserve `~/.cursor/cli-config.json` and `~/.grok/config.toml`, including `[compat.cursor] hooks = false`.

5. Gemini CLI. Sync `GEMINI.md`. Keep the extension link `~/.gemini/extensions/cognitive-lead-gemini` (28 skills). Remove duplicate `~/.gemini/{skills,agents,policies/zac.toml}`.

6. Systemd. 16 units under `services/`, including `mcp-browser`, `acp-*`, `zen-bridge`, `brain-viewer`, `web-shell`, and `code-server`. Sync units, `daemon-reload`, and restart in order. After the restart block, wait `sleep 2` before the `:8081`, `:8108`, and `:8110` health checks. Never restart the self ACP daemon or OpenCode mid-turn. Verify with `diff -rq` and `is-active`.

7. Prompt-only Brain profiles. Sync `~/.config/opencode-brain/`, `~/.config/claude-brain/` (`chmod +x launch-brain.sh`), `~/.config/claude-brain/prompts/brain.md`, `~/.config/grok-brain/`, `~/.grok/agents/cognitive-brain.md`, and `~/.cursor/agents/cognitive-brain.md`. Never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.

Hands boundary: by default Hands runs repo preflight and read-only drift verification. With explicit Manager T2 approval (Approved on a global-sync plan), Hands may execute Path B host-dir file sync, dependency sync, plugin install, unit sync, and non-session daemon restarts while preserving all live credentials/configs and ZAC; mcp-brain.service, brain-viewer.service, web-shell.service, code-server.service, self-ACP/OpenCode restarts, and OS reboot still execute from the Manager's host shell, never mid-`brain_turn`.
