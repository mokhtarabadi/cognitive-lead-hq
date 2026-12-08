# Slice: scripts

## Duties

Maintenance tooling: docs-sync gate and system-prompt assembler/splitter. Enforces permission parity and prompt-build reproducibility.

## Files

- `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
- `build_antigravity_plugin.py` — Generates the Antigravity plugin's `agents/*.md` (verbatim OpenCode bodies with Antigravity frontmatter and platform banner) and `skills/*/` (splitting oversized `SKILL.md` bodies into `references/continued-*.md` to fit Antigravity's 24 KB limit). `--check` exits 1 on drift.
- `prompt-build/assemble_system_prompt.py` — Assembles `system-prompt.md` from `prompts/` in `manifest.txt` order. `--mode manual|automatic` selects the emission topology (`automatic` → `system-prompt.md` + stage artifacts; `manual` → `system-prompt.manual.md`); `--check` gates both prompts and all stage artifacts.
- `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
- `format-guard.sh` — OpenCode formatter guard: dispatches Markdown/code formatting (prettier, ruff, shfmt) on `write`/`edit`/`patch` while skipping byte-sensitive artifacts (fragments, shared partials, assembled prompts, task files with injected diffs).

## Key Risks & Invariants

- Defensive shell/Python protocol: strict mode, no error masking on data commands.
- Assembler output must be byte-identical to committed `system-prompt.md` (lint gate).
- Version bump in `<system_version>` required on every prompt rebuild.
- Every prompt release regenerates AND verifies the full prompt plus all eight stage artifacts before global install; `assemble_system_prompt.py --check` exits 1 on drift.
- Auto-format exclusions live in two places: `.prettierignore`, which prettier reads, and the `case` arm in `scripts/format-guard.sh`. Both directions are pinned by `test_format_guard_matches_prettierignore` and `test_prettierignore_covers_guard_arms`, so editing one without the other is a red test. The exclusion is defense in depth: these files are Prettier-stable today, and the guard keeps them that way rather than repairing them.
