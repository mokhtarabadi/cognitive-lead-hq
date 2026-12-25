---
tags: [project, prompts, build]
---

# system-prompt.md is a generated build artifact

`system-prompt.md` is NOT a hand-edited source file.

## Source structure

- `prompts/manifest.txt`: **20** fragment entries, running from `01-system_version.md` through `24-language_policy.md`.
- `prompts/fragments/personas/*.md`: **7** persona files (the seven seats).
- `prompts/stage-manifest.json`: stage-to-persona routing.
- `prompts/shared/validation-phase.md`: shared validation partial included by marker.

## Edit and regenerate workflow

Supersedes: project/fragment-edit-regenerate-workflow.

1. Edit the fragment in `prompts/fragments/` or the shared partial in `prompts/shared/`. Never hand-edit `system-prompt.md`.
2. Bump `prompts/fragments/01-system_version.md` when prompt behavior changes.
3. Format edited Markdown with Prettier before regeneration.
4. Run `python3 scripts/prompt-build/assemble_system_prompt.py`, then `--mode manual`, `--stages`, and `--check`.
5. Run `lint_system_prompt_sync()`.
6. Run `python3 scripts/build_antigravity_plugin.py` so harness copies stay in sync.

The assembler reads `prompts/manifest.txt`, resolves `<!--INCLUDE:...-->` markers, and writes the generated prompts. `--check` gates the full prompt, the manual prompt, and every stage artifact.
