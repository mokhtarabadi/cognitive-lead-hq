---
tags: [skills, multi-harness, sync]
---

# Skill template single-source sync pattern

`skill-templates/<name>/SKILL.md` is the sole editable source of truth for all skills (including `code-search`). After editing any skill template, run `python3 scripts/build_antigravity_plugin.py` (with `--check` and `agy plugin validate --strict harnesses/cognitive-lead-agy`) to regenerate all 8 `harnesses/cognitive-lead-*/skills/` bundles, then sync global targets (`~/.config/opencode/skills/`, `agy plugin install`, `~/.cursor/skills/`, `~/.grok/skills/`, and the Gemini extension symlink).
