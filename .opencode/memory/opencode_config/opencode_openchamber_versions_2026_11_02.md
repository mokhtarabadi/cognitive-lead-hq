---
status: active
tags: []
---

# OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-08)

Refresh 2026-12-08: OpenCode 2.4.2, OpenChamber 2.8.1 (2.9.0 latest on npm), 4 approved plugins (`opencode-smart-compact`, `opencode-goal-plugin`, `opencode-todolist`, `opencode-antigravity-auth@2.1.2`), and global `~/.config/opencode/` holds both `system-prompt.md` and `system-prompt.manual.md` with stage artifacts under `build/stage-prompts/`. Verified Task 451 global sync (all deployed artifacts byte-identical to HEAD).

- OpenCode **v2.4.2** — binary at `~/.opencode/bin/opencode`, first on PATH, with the `opencode2` exec shim beside it. `~/.opencode/` is the OpenCode install, not a Freebuff artifact, and must be kept.
- OpenChamber **2.8.1** — npm `@openchamber/web`, global under nvm node `v26.13.1` at `~/.nvm/versions/node/v26.13.1/bin/openchamber`; the earlier "mise node" note is stale.
- Install-source rules: OpenCode V2 installs only from `https://opencode.ai/v2/install` (never the V1 URL on a V2 machine, or the binary downgrades); OpenChamber installs as the npm package `@openchamber/web` via `npm install -g @openchamber/web@<version>` — no `openchamber update` package-level upgrade path exists. Verify with `opencode --version` and `openchamber --version`.
- Global `cli.json` uses the native V2 shape (`$schema` https://opencode.ai/v2/cli.json, `plugins: ["opencode-todolist"]` for the TUI sidebar strip).
- **Plugin policy:** three plugins are approved — `github:mokhtarabadi/opencode-smart-compact`, `github:mokhtarabadi/opencode-goal-plugin`, and `opencode-todolist`. They live in the global `opencode.json` **`plugins`** array (the V2 key; `plugin` is not valid), while `cli.json` carries only `opencode-todolist`. Cached copies sit under `~/.cache/opencode/npm/`.
- Git-spec plugins do NOT refresh via `opencode plugin update` (it errors "Plugin is not configured") — the refresh path is `plugin remove` + `plugin add`, plus deleting the stale `~/.cache/opencode/npm/git-opencode-<plugin>-*/` directory so the next start re-fetches from GitHub.
- **A binary upgrade is not an install upgrade.** The OpenCode binary, the OpenChamber package and the global install targets (`~/.config/opencode/` servers, skills, agents, prompts, plugins) are independent copies. Run the full chain in `.opencode/memory/workflows/global-install-upgrade.md` and `LLM.txt` §1 "Upgrading OpenCode / OpenChamber".
- Stage artifacts live only under `~/.config/opencode/build/stage-prompts/`; the config root holds `system-prompt.md` alone. Older `system-prompt.<stage>.md` copies at the root were leftovers and have been removed.
- The Manager restarts OpenCode and OpenChamber; the Hands prepares the install and says so.

Supersedes: opencode_config/opencode_openchamber_versions_2026_11_02 (prior revision verified 2026-11-22: OpenCode 2.3.2 / OpenChamber 2.7.3, mise node, `plugin` key wording — stale as of 2026-11-29).