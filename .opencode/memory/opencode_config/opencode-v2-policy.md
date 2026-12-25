---
tags: [opencode, plugins, smart-compact, install]
---

# OpenCode V2 plugin, compaction, and install policy

Supersedes: opencode_config/plugin_policy_magic_compact_2026_10_02, opencode_config/opencode_openchamber_versions_2026_11_02.

## Plugins

Three approved plugins live in the global `~/.config/opencode/opencode.json` `plugins` array (V2 key, never `plugin`):

- `github:mokhtarabadi/opencode-smart-compact`
- `github:mokhtarabadi/opencode-goal-plugin`
- `opencode-todolist` (also listed in `~/.config/opencode/cli.json`, whose `$schema` is `https://opencode.ai/v2/cli.json`)

Never install V1 `magic-compact`. `opencode-antigravity-auth` is NOT in the global plugins array.

## Smart Compact 200k Hands tuning

Repo `.opencode/smart-compact.jsonc` and global `~/.config/opencode/smart-compact.jsonc` use:

- `contextWindowTokens` 200000
- `warnAtTokens` 36000
- `emergencyAtTokens` 60000
- `autoTrimRatio` 0.20
- `warnRatio` 0.25
- `emergencyRatio` 0.45
- `rearmStep` 0.05
- `preserveRecentTurns` 1
- `taskMaxChars` 2048
- `taskMaxWords` 256
- `purgeErrors.turns` 2
- `stripReasoning.thresholdChars` 300
- `emergencyBudgetRatio` 0.5

Native compaction stays enabled: `auto: true`, `keep: {tokens: 20000}`.

## Mandatory post-task reset

After `custom_context_commit_and_clean_task` or `custom_context_qa_transition`, call `compact_context` with `keepTurns: 0` and `mode: compact` (or `mode: trim` when no turns need summarizing). Before heavy QA handoffs, call `compact_context` with `mode: trim` and `keepTurns: 1`.

## Install and refresh

- OpenCode V2 installs only from `https://opencode.ai/v2/install` (never the V1 installer). The binary lives at `~/.opencode/bin/opencode`.
- Git-spec plugins refresh via `plugin remove` + `plugin add`, then delete stale `~/.cache/opencode/npm/git-opencode-<plugin>-*/`. `plugin update` does not refresh git specs.
- A binary upgrade is not a global install sync. Follow `workflows/global-install-upgrade`.
- Stage prompt artifacts live only under `~/.config/opencode/build/stage-prompts/` (8 files). The config root holds `system-prompt.md` and `system-prompt.manual.md`.
- OpenChamber is retired. Browser QA runs via standalone `mcp-browser-server` (`:8109`, `browser-qa` skill), separate from `blowsh` (`:8107`).
