# Slice: scripts

## Duties

Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands adapter generation, and the headless Gemini login helper. Enforces permission parity, prompt-build reproducibility, and a one-shot OAuth path for remote hosts.

## Files

- `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
- `build_antigravity_plugin.py` — Generates all four Hands plugin/extension adapters from OpenCode sources: Antigravity (`.agents/plugins/cognitive-lead/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), Cursor (`.agents/plugins/cognitive-lead-cursor/` + `.cursor/`), Grok Build TUI (`.agents/plugins/cognitive-lead-grok/`), and Gemini CLI (`.agents/plugins/cognitive-lead-gemini/`). Supports `--target all|antigravity|cursor|grok|gemini` and `--check`.
- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`) that inject default agent and auto-approve flags while passing CLI subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched.
- `web-shell.sh` — Localhost-only web shell: `ttyd` (basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, cached `ttyd -I` index injecting the OSC 52 bridge and the mobile layer) serving one shared tmux session (`WEB_SHELL_SESSION`, `WEB_SHELL_PORT`); `--tmux-attach` child wires `allow-passthrough`/`set-clipboard` before attach. See `docs/web-shell.md`.
- `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); embedded into the served page, never committed as minified HTML.
- `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
- `gemini_oauth_login.py` — Single-shot Gemini CLI OAuth login for headless hosts: reads the client id/secret from the installed bundle, one stable PKCE S256 challenge, no TUI timer or retry-with-new-challenge, Google's exact error body on failure, and writes `~/.gemini/oauth_creds.json` in the CLI's own credential shape. `--state`/`--exchange` split the URL step from the code step.
- `prompt-build/assemble_system_prompt.py` — Assembles `system-prompt.md` from `prompts/` in `manifest.txt` order. `--mode manual|automatic` selects the emission topology (`automatic` → `system-prompt.md` + stage artifacts; `manual` → `system-prompt.manual.md`); `--check` gates both prompts and all stage artifacts.
- `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
- `format-guard.sh` — OpenCode formatter guard: dispatches Markdown/code formatting (prettier, ruff, shfmt) on `write`/`edit`/`patch` while skipping byte-sensitive artifacts (fragments, shared partials, assembled prompts, task files with injected diffs).

## Key Risks & Invariants

- Defensive shell/Python protocol: strict mode, no error masking on data commands.
- Assembler output must be byte-identical to committed `system-prompt.md` (lint gate).
- Version bump in `<system_version>` required on every prompt rebuild.
- Every prompt release regenerates AND verifies the full prompt plus all eight stage artifacts before global install; `assemble_system_prompt.py --check` exits 1 on drift.
- Auto-format exclusions live in two places: `.prettierignore`, which prettier reads, and the `case` arm in `scripts/format-guard.sh`. Both directions are pinned by `test_format_guard_matches_prettierignore` and `test_prettierignore_covers_guard_arms`, so editing one without the other is a red test. The exclusion is defense in depth: these files are Prettier-stable today, and the guard keeps them that way rather than repairing them.
