---
tags: [skills, opencode]
---

# Skills load from ONE writable global root

OpenCode V2 merges skills from several sources. On a clean V2 machine there is exactly one writable global root: `~/.config/opencode/skills`. Keep `~/.agents/skills/` absent. Do not recreate it.

Roots to check after any skill change:

- `~/.config/opencode/skills` is the only global root to sync. It must contain **27** skill directories matching `skill-templates/`.
- `<project>/.opencode/skills` overrides the global copies inside that project only.

Symptom of a stale second root: retired skills keep showing up no matter what is deleted globally. Fix by deleting the extra root, not by syncing it.

Stray-docs trap: `cp -r skill-templates/*` also copies root `DECISIONS.md` and `README.md`, which are not skills. Always `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}` after every copy. Keep only `cognitive-executor.md` and `cognitive-discovery.md` in `~/.config/opencode/agents/`.
