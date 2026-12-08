---
created_at: "2026-12-08T14:48:29.176036+00:00"
status: active
tags: []
updated_at: "2026-12-08T16:30:00.000000+00:00"
---

# OpenCode plugin policy — Smart Compact (updated 2026-12-08)

THREE platform plugins are approved and installed: github:mokhtarabadi/opencode-smart-compact (V2-native context compaction), github:mokhtarabadi/opencode-goal-plugin (one long-running objective per session, evidence-gated completion), and opencode-todolist (V1 todowrite/todoread plus the TUI sidebar strip, also listed in ~/.config/opencode/cli.json). Smart Compact REPLACES the V1 magic-compact package, which fails to load on OpenCode 2. magic-compact must never be added.

- Global opencode.json plugins as verified 2026-12-08: ["github:mokhtarabadi/opencode-smart-compact", "github:mokhtarabadi/opencode-goal-plugin", "opencode-todolist"] (git specs track main; opencode plugin add rejects bare local paths). Earlier notes claiming opencode-antigravity-auth@2.1.2 was installed were wrong: that plugin is not in the global plugins array.
- Repo/global smart-compact config is tuned for a 200k Hands window: contextWindowTokens 200000, warnAtTokens 36000, emergencyAtTokens 60000, autoTrimRatio 0.20, warnRatio 0.25, emergencyRatio 0.45, rearmStep 0.05, preserveRecentTurns 1, taskMaxChars 2048, taskMaxWords 256, purgeErrors.turns 2, stripReasoning.thresholdChars 300, emergencyBudgetRatio 0.5. SmartCompact package is 0.4.0. Proportional retune from 500k/90k/150k when the Hands window moved from 500k to 200k.
- Project reference: .opencode/smart-compact.jsonc overrides global defaults per-project and carries the same 200k tuning (needs plugin 0.3.0+); the audit-agents skill ignores it (never flag/patch/delete/gitignore).
- Native OpenCode compaction stays on: compaction {auto: true, keep: {tokens: 20000}}.
- smart-compact is V2-native: per-session state in plugin storage applied to model-visible messages; never mutates the stored transcript.
- Agent tools: compact_context (keepTurns, mode), read_omitted_content (session-scoped Content ID), compact_stats (read-only, no inputs). Manager commands: /magic-compact, /magic-trim, /magic-stats.
- Repo gates: npm run typecheck, npm test, npm run verify:package. CI publishes via npm OIDC trusted publishing once the package name exists on npm.
- Rollback for smart-compact: opencode plugin remove github:mokhtarabadi/opencode-smart-compact; native compaction continues.
- Docs: docs/compaction.md is the full compaction guide; live contract is the Compaction section of agents/cognitive-executor.md. The system prompt is plugin-blind; prompts/archive/22-compaction_protocol.md is archived and never assembled.
- Mandatory post-task reset: after custom_context_commit_and_clean_task or custom_context_qa_transition, call compact_context with keepTurns 0 and mode compact (or mode trim when no turns need summarizing) before the next task; call compact_context with mode trim and keepTurns 1 before heavy QA handoffs.
- Refresh path for github-spec plugins: remove + add, plus deleting the stale cache dir; opencode plugin update does not see github-spec plugins.
