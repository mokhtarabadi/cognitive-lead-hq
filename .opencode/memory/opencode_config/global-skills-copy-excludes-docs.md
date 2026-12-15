---
tags: [skills, opencode]
---

# Global skills copy must exclude DECISIONS.md and README.md

`cp -r skill-templates/*` copies `DECISIONS.md` and `README.md` into `~/.config/opencode/skills/`. Always remove those two non-skill files after copying and verify the global skill directory count matches `skill-templates/` (`26` skills).
