---
status: active
tags: [opencode, versions, harnesses, browser-mcp]
---

# OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-19)

Refresh 2026-12-12: OpenCode v2.4.5 (`~/.opencode/bin/opencode`), Antigravity `agy 1.5.30` (`~/.local/bin/agy`), Grok Build `grok 1.0.106` (`~/.local/bin/grok`); approved plugins (`opencode-smart-compact`, `opencode-goal-plugin`, `opencode-todolist`, `opencode-antigravity-auth@2.1.2`); global `~/.config/opencode/` holds `system-prompt.md` and `system-prompt.manual.md` with stage artifacts under `build/stage-prompts/`. OpenChamber (`@openchamber/web`) REMOVED/uninstalled 2026-12-12 (Manager-approved). Zed + ACP is the target Hands workspace.

- OpenCode **v2.4.5** — binary at `~/.opencode/bin/opencode`, first on PATH, with the `opencode2` exec shim beside it. `~/.opencode/` is the OpenCode install, not a Freebuff artifact, and must be kept.
- Antigravity **agy 1.5.30** — `~/.local/bin/agy`; native ACP via `agy acp` (custom agent `cognitive-executor` listed).
- Grok Build **grok 1.0.106** — `~/.local/bin/grok`; ACP entrypoint is `grok agent stdio` (no top-level `grok acp`).
- OpenChamber **`@openchamber/web` REMOVED** — uninstalled 2026-12-12 and `openchamber startup disable` run (Manager-approved). Host leftovers intentionally NOT deleted (`~/.config/openchamber`, `~/openchamber-server-browser`, `~/.secrets/openchamber-ui-password`); Manager removes or keeps manually.
- Refresh 2026-12-19: headless browser verification now runs as the standalone loopback `@playwright/mcp@0.0.88` singleton (`mcp-browser-server/`, `http://127.0.0.1:8109/mcp`, `browser-qa` skill), completely decoupled from the retired OpenChamber web UI and separate from `blowsh` (`:8107`).
- Install-source rules: OpenCode V2 installs only from `https://opencode.ai/v2/install` (never the V1 URL on a V2 machine, or the binary downgrades). Verify with `opencode --version`.
- Global `cli.json` uses the native V2 shape (`$schema` https://opencode.ai/v2/cli.json, `plugins: ["opencode-todolist"]` for the TUI sidebar strip).
- **Plugin policy:** three plugins are approved — `github:mokhtarabadi/opencode-smart-compact`, `github:mokhtarabadi/opencode-goal-plugin`, and `opencode-todolist`. They live in the global `opencode.json` **`plugins`** array (the V2 key; `plugin` is not valid), while `cli.json` carries only `opencode-todolist`. Cached copies sit under `~/.cache/opencode/npm/`.
- Git-spec plugins do NOT refresh via `opencode plugin update` (it errors "Plugin is not configured") — the refresh path is `plugin remove` + `plugin add`, plus deleting the stale `~/.cache/opencode/npm/git-opencode-<plugin>-*/` directory so the next start re-fetches from GitHub.
- **A binary upgrade is not an install upgrade.** The OpenCode binary and the global install targets (`~/.config/opencode/` servers, skills, agents, prompts, plugins) are independent copies. Run the full chain in `.opencode/memory/workflows/global-install-upgrade.md` and `LLM.txt` §1 "Upgrading OpenCode".
- Stage artifacts live only under `~/.config/opencode/build/stage-prompts/`; the config root holds `system-prompt.md` alone. Older `system-prompt.<stage>.md` copies at the root were leftovers and have been removed.
- The Manager restarts OpenCode; the Hands prepares the install and says so.

Supersedes: opencode_config/opencode_openchamber_versions_2026_11_02 (prior revision verified 2026-12-12).

Refresh 2026-12-21 (verified with --version): agy 1.6.1, grok 1.0.116, opencode v2.4.5, gemini 0.73.0, cursor-agent 2026.12.04-3564be9; claude, codex, muse missing locally. No CLI binary upgrade was performed during this sync.