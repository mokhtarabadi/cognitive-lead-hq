---
created_at: '2026-12-08T06:26:45.723082+00:00'
status: active
tags: []
updated_at: '2026-12-08T06:26:45.723108+00:00'
---

# Smart Compact v0.4.0 verified (refreshed 2026-12-08)

- Global and project smart-compact configs are tuned for a 500k Hands window: contextWindowTokens 500000, warnAtTokens 90000, emergencyAtTokens 150000, autoTrimRatio 0.20, warnRatio 0.25, emergencyRatio 0.45, rearmStep 0.05, preserveRecentTurns 1, taskMaxChars 2048, taskMaxWords 256, purgeErrors.turns 2, stripReasoning.thresholdChars 300, emergencyBudgetRatio 0.5.
- Repo config .opencode/smart-compact.jsonc and global ~/.config/opencode/smart-compact.jsonc both carry the same 500k numbers; docs/compaction.md and LLM.txt are aligned.
- Mandatory post-task reset documented in agents/cognitive-executor.md: compact_context with keepTurns 0 and mode compact (or trim) after task closure/transition, and mode trim with keepTurns 1 before heavy QA handoffs.
- Plugin package version 0.4.0 (npm @mokhtarabadi/opencode-smart-compact); repo gates npm run typecheck, npm test, npm run verify:package.
- Smart Compact is V2-native and never mutates the stored transcript; per-session state lives in plugin storage.
