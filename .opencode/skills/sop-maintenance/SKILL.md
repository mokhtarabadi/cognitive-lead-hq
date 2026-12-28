---
name: sop-maintenance
description: Rules for modifying the Cognitive Lead AI SOP repository
---

# HQ Rules for This Repository

This file defines the rules that AI agents must follow when modifying this Headquarters repository. `AGENTS.md` remains the primary router.

## General Rules

1. **All documentation must be written in Markdown (`.md`).** No other formats are permitted for SOP and rule documents.
2. **Every stack skill template must include the following four sections**, in this order:
   - **Project Structure** — Recommended directory layout and file organization.
   - **Naming Conventions** — File, class, function, variable, and route naming standards.
   - **Architectural Patterns** — The recommended architecture (e.g., layered, DDD, MVVM) and how to enforce it.
   - **Testing Strategies** — Unit, integration, and end-to-end test structure, frameworks, and naming.
3. **`CHANGELOG.md` must be updated** whenever the system prompt (`system-prompt.md`) or any stack rule document is modified. Follow the Keep a Changelog format.
4. **No target application code.** Write SOPs, skill templates, MCP servers, maintenance scripts, and platform tooling only. See the `AGENTS.md` exception list.
5. **Keep language neutral where possible**, but include framework-specific examples when they clarify a rule.
6. **All files must be validated** to ensure markdown formatting is correct before marking a task complete.
7. **Living Folder Docs.** Inspect sibling `README.md` and `DECISIONS.md` before editing a slice, and update them when contracts change.
8. **Zero-Autonomous-Commit.** Never run `git add`, `git commit`, `git checkout`, or `git push`. Stage through `custom_context_qa_transition`.

## Documentation Sync Rules

When modifying this repository, you must keep these files synchronized:

1. **Active task file** in `tasks/` — agents must read the active task file for context and update it with final status, technical changes, and architectural reasoning upon completion. Skip this item only when the Manager explicitly says no task is required.
2. **`DESIGN.md`** — if UI/UX changes are involved, consult and enforce the design spec. Include `DESIGN.md` updates in the documentation phase.
3. **`CHANGELOG.md`** — must be updated whenever `system-prompt.md` or any structural file is modified.
4. **No global state** — do not rely on legacy `STATE.md` or `TODO.md` files. All work tracking is decentralized to `tasks/`.
5. **Multi-harness sync** — edit `agents/*.md` and `skill-templates/*/`, then regenerate `harnesses/` with `scripts/build_antigravity_plugin.py`. Never hand-edit generated harness copies.
