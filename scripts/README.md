# Slice: scripts

## Duties

Maintenance tooling: docs-sync gate and system-prompt assembler/splitter. Enforces permission parity and prompt-build reproducibility.

## Files

- `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
- `build_antigravity_plugin.py` — Generates all four Hands plugin/extension adapters from OpenCode sources: Antigravity (`.agents/plugins/cognitive-lead/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), Cursor (`.agents/plugins/cognitive-lead-cursor/` + `.cursor/`), Grok Build TUI (`.agents/plugins/cognitive-lead-grok/`), and Gemini CLI (`.agents/plugins/cognitive-lead-gemini/`). Supports `--target all|antigravity|cursor|grok|gemini` and `--check`.
- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`) that inject default agent and auto-approve flags while passing CLI subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched.
- `prompt-build/assemble_system_prompt.py` — Assembles `system-prompt.md` from `prompts/` in `manifest.txt` order. `--mode manual|automatic` selects the emission topology (`automatic` → `system-prompt.md` + stage artifacts; `manual` → `system-prompt.manual.md`); `--check` gates both prompts and all stage artifacts.
- `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
- `format-guard.sh` — OpenCode formatter guard: dispatches Markdown/code formatting (prettier, ruff, shfmt) on `write`/`edit`/`patch` while skipping byte-sensitive artifacts (fragments, shared partials, assembled prompts, task files with injected diffs).

## Key Risks & Invariants

- Defensive shell/Python protocol: strict mode, no error masking on data commands.
- Assembler output must be byte-identical to committed `system-prompt.md` (lint gate).
- Version bump in `<system_version>` required on every prompt rebuild.
- Every prompt release regenerates AND verifies the full prompt plus all eight stage artifacts before global install; `assemble_system_prompt.py --check` exits 1 on drift.
- Auto-format exclusions live in two places: `.prettierignore`, which prettier reads, and the `case` arm in `scripts/format-guard.sh`. Both directions are pinned by `test_format_guard_matches_prettierignore` and `test_prettierignore_covers_guard_arms`, so editing one without the other is a red test. The exclusion is defense in depth: these files are Prettier-stable today, and the guard keeps them that way rather than repairing them.
