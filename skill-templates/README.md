# Slice: skill-templates

## Duties

Project-agnostic skill template catalog: source of truth copied into `.opencode/skills/` workspaces and third-party projects. Covers stacks (Android, Spring, Next.js, FastAPI, etc.), workflows (kanban-lifecycle, testing-verification, prompt-refactor), platform bridges (Brain orchestration, Telegram, GitHub, Blowsh).

## Files

- `*/SKILL.md` — One directory per skill (26 templates: `android-kotlin`, `brain-orchestration`, `governance`, `kanban-lifecycle`, `openui`, `prompt-refactor`, `testing-verification`, `telegram-suite`, and others).
- `governance/templates/opencode-init/references/` and `governance/templates/opencode-init/scripts/` — Init scaffolding references and helpers.

## Key Risks & Invariants

- HQ-only scaffolding (`09-hands_protocols.md` rules, prompt fragments) must never leak into project-agnostic templates.
- Task-number references live only in code comments, CHANGELOG, task files, and HTML comments; never in prompt prose.
- Template edits propagate to all downstream projects; keep them project-agnostic.
- Portable-core split is test-enforced for versioning and Brain orchestration: harness identifiers and HQ repository paths belong only in the labeled optional profile or deployed-contract wording.
- Mode awareness: `code-search`, task generation, the governance audit, and `brain-orchestration` branch on `.opencode/cognitive-mode.json`. Manual mode returns a saved report path and fenced QA/review prompts to the Manager; relay mode feeds `brain_turn(context_paths=[...])`. Manual-mode locks stay intact. Legacy `automatic` fails closed to `manual`.
- Kanban ID discovery uses basename-anchored `find ... -exec basename {} \;` so directory names cannot mint false numeric IDs.
- Archive template Step 6b may offer `build_retrospective_digest` only when the Manager asks for a retrospective, and never exports an HQ issue without explicit Manager approval. The portable catalog stays at 27 skills.
- `prompt-refactor` emits a private-deliberation `<justification>` block and never the banned reasoning-extraction tag.
- `prompt-refactor` also normalizes voice-to-text and mixed-language input before translation: strip disfluencies, resolve backtracking, restore canonical English technical tokens, stay always-English, and keep HQ repository paths out of the portable template. Standalone English approval literals bypass refactoring unmodified.
- `openui` stays under the 23,000-byte Antigravity ceiling, keeps the HQ Chat Boundary, and documents a Visual Composition Playbook for on-demand chat previews only.
- `brain-orchestration` documents `manual` (external courier) and `relay` (Brain ACP Chat) topologies and the `MODE_LOCKED_MANUAL` lock diagnostic, while staying project-agnostic.
- Multi-harness parity: `scripts/build_antigravity_plugin.py` copies every skill from this directory into Antigravity (`harnesses/cognitive-lead-agy/skills/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md` to fit its 24 KB limit) and unsplit into Cursor (`harnesses/cognitive-lead-cursor/skills/`), Grok Build (`harnesses/cognitive-lead-grok/skills/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/skills/`). Edit skills here only, then rebuild and reinstall all global targets (`agy plugin install`, `~/.cursor/skills/`, `~/.grok/skills/`, the Gemini extension `skills/`, never `~/.agents/skills/`).
