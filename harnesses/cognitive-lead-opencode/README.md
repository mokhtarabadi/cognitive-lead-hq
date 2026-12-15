# Cognitive Lead OpenCode Baseline Plugin (`cognitive-lead-opencode`)

Packages the canonical OpenCode V2 Hands configuration (`default_agent: "cognitive-executor"`, `cognitive-discovery` subagent, 25 HQ skills, 7 loopback MCP singletons, and Zero-Autonomous-Commit permissions) as a self-contained plugin bundle under `harnesses/cognitive-lead-opencode/`.

## What is Included

- `plugin.json`: Unique plugin manifest (`"name": "cognitive-lead-opencode"`).
- `opencode.json.template`: Canonical OpenCode V2 configuration (`default_agent: "cognitive-executor"`, 7 remote MCP singletons on `127.0.0.1:8101-8103, 8105-8108`, and V2 `permission` rules).
- `agents/cognitive-executor.md` & `agents/cognitive-discovery.md`: Generated verbatim from `agents/*.md` by `scripts/build_antigravity_plugin.py`.
- `agents/cognitive-brain.md` & `brain-profile/`: Prompt-only Brain agent generated verbatim from `system-prompt.manual.md` (deny-all primary agent, no banner inside the prompt body), plus an isolated profile whose `opencode.json` sets `default_agent: "cognitive-brain"`. The Brain profile installs to `~/.config/opencode-brain/`, never into the main profile.
- `skills/*/`: All 25 HQ skills generated verbatim from `skill-templates/*/`.
- `scripts/zac_guard.py`: Shared Zero-Autonomous-Commit command guard helper.

## Install & Sync

Existing `.opencode/` and `~/.config/opencode/opencode.json` workflows remain 100% intact. To install or refresh from this plugin bundle into a global OpenCode home:

```bash
python3 scripts/build_antigravity_plugin.py --check
mkdir -p ~/.config/opencode/agents ~/.config/opencode/skills
cp harnesses/cognitive-lead-opencode/agents/cognitive-{executor,discovery}.md ~/.config/opencode/agents/
mkdir -p ~/.config/opencode-brain/agents
cp -r harnesses/cognitive-lead-opencode/brain-profile/. ~/.config/opencode-brain/
cp -r harnesses/cognitive-lead-opencode/skills/* ~/.config/opencode/skills/
```

Merge `opencode.json.template` into `~/.config/opencode/opencode.json` (preserving your `model` and provider settings). Supports both interactive CLI (`opencode`) and persistent ACP (`opencode acp` via `acp-opencode.service`).
