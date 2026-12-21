---
tags:
  [
    workflows,
    global-install,
    harnesses,
    opencode,
    antigravity,
    cursor,
    grok,
    gemini,
  ]
---

# Global Install Upgrade Workflow (All 5 Harnesses)

Role split: `LLM.txt` handles initial installation; `project-memory` (`workflows/global-install-upgrade` and `workflows/upstream-upgrade-dep-sync`) governs ongoing upgrades.

Canonical multi-harness global install and upgrade workflow (`harnesses/cognitive-lead-*`):

1. **Repo-to-Global Split (`opencode.json`):** Repo `opencode.json` has no `mcp` section (permissions only, including `browser_*` allow and `browser_run_code_unsafe` denies); `~/.config/opencode/opencode.json` carries all 8 `type: "remote"` loopback URLs (`8101` lint, `8102` context, `8103` memory, `8105` brain, `8106` telegram, `8107` blowsh, `8108` planner, `8109` browser).
2. **OpenCode (`~/.config/opencode/`):** Copy `mcp-{context,memory,lint}-server`, `mcp-brain-bridge`, `mcp-common`, `mcp-planner-server` (+ `static/`), `mcp-browser-server` (`npm install --no-package-lock && npx playwright install chromium`), `zen-bridge`, `scripts/{acp_daemon.py,acp-hands.sh,shell-aliases.sh,web-shell-proxy.py}`, `agents/cognitive-{executor,discovery}.md`, `skill-templates/*/` (27 skills including `browser-qa`; remove `README.md`/`DECISIONS.md`), `system-prompt.md`, `system-prompt.manual.md`, and `build/stage-prompts/system-prompt.*.md` (8 stage artifacts). Run `uv sync --frozen` in each `.venv` server directory before restarting services. Keep `~/.agents/skills/` absent.
3. **Antigravity (`~/.gemini/config/plugins/cognitive-lead/`):** Run `python3 scripts/build_antigravity_plugin.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy`, and `agy plugin install harnesses/cognitive-lead-agy` (27 skills, 3 agents including the prompt-only `cognitive-brain`, 1 rule, 8 MCP servers, 1 hook). Keep `~/.gemini/antigravity-cli/settings.json` (`agentMode: "auto"`, `read_file(*)`, `write_file(*)`, `command(*)`, `mcp(cognitive-lead_browser/*)` allow, and `mcp(cognitive-lead_browser/browser_run_code_unsafe)` deny).
4. **Cursor (`~/.cursor/`) & Grok (`~/.grok/`):** Sync `harnesses/cognitive-lead-cursor/` -> `~/.cursor/` (28 skills = 27 HQ + `cognitive-executor`, `agents/cognitive-{discovery,executor}.md`, hooks, rules, `Mcp(browser:*)` allow and `Mcp(browser:browser_run_code_unsafe)` deny) and `harnesses/cognitive-lead-grok/` -> `~/.grok/` (28 skills, `agents/cognitive-{discovery,executor,brain}.md`, hooks, rules), preserving `~/.cursor/cli-config.json` and `~/.grok/config.toml`.
5. **Gemini CLI (extension-only):** Sync `~/.gemini/GEMINI.md` and keep `~/.gemini/extensions/cognitive-lead-gemini` linked to `harnesses/cognitive-lead-gemini` (28 skills = 27 HQ + `cognitive-executor`, 8 MCP servers, `mcp_browser_browser_run_code_unsafe` denied via `excludeTools` and `policies/zac.toml`). Never duplicate `~/.gemini/{skills,agents,policies}`.
6. **Systemd Units:** Sync `services/mcp-*.service` (including `services/mcp-browser.service`), `services/acp-*.service`, and `services/zen-bridge.service` to `~/.config/systemd/user/`, run `systemctl --user daemon-reload`, restart MCP units and non-self `acp-*` units, and verify with `diff -rq` and `systemctl --user is-active`.
7. **Prompt-Only Brain Profiles:** Sync `harnesses/cognitive-lead-opencode/brain-profile/` -> `~/.config/opencode-brain/` (isolated profile; `~/.config/opencode/agents/` keeps only `cognitive-executor` and `cognitive-discovery`), `harnesses/cognitive-lead-claude/{prompts,scripts}` -> `~/.config/claude-brain/` (`launch-brain.sh` keeps its executable bit), `harnesses/cognitive-lead-grok/brain-profile/{.grok/config.toml,disallowed-tools.txt}` -> `~/.config/grok-brain/`, the Gemini bundle `prompts/system-prompt.manual.md` plus `settings.brain.json` through the linked extension, `cognitive-brain.md` into `~/.grok/agents/`, and the Antigravity plugin through `agy plugin install` (3 agents). The `*-brain` shell launchers resolve installed copies first and fall back to repo bundle copies; never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.