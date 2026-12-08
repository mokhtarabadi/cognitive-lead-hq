# Architectural Decisions: prompt-composer

## [2026-10-06] ADR-001: Initial Slice Baseline

- **Context:** Baseline documentation initialized via init-folder-docs.
- **Decision:** Adopting Living Folder Docs standard for this component.
- **Consequences:** All future structural or contract changes must be recorded here.
- **Rollback:** N/A (baseline adoption).

<!-- provenance: tasks/in-progress/451-prompt-composer-docs-and-global-sync.md -->

## [2026-12-07] ADR-002: Manual system prompt default with a persisted mode switcher

- **Context:** The composer fetched only `system-prompt.md` from GitHub raw, which describes the Automatic Brain Bridge topology. Manual AI Studio Courier sessions need `system-prompt.manual.md`, and existing `localStorage` projects have no mode key.
- **Decision:** Replace the single URL constant with `SYSTEM_PROMPT_URLS` covering `manual` and `automatic`. Default new and legacy projects to `manual`, persist the choice in each project's `localStorage` state, and refetch the selected prompt through `onPromptModeChange()`. README now documents the actual web tool rather than a fragment assembler.
- **Consequences:** Opening the composer loads the courier prompt by default; switching to Automatic loads `system-prompt.md`. Existing saved projects remain readable because the mode falls back to `manual` at every read site.
- **Rollback:** Restore the single URL constant, remove the mode control and state key, and restore the prior README description.
