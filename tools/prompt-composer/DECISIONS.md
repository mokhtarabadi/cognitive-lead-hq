# Architectural Decisions: prompt-composer

## [2026-12-27] ADR-005: Composer fetches only the unified system prompt

- **Context:** The Brain prompt is now one canonical `system-prompt.md`. A dual URL map and mode selector would keep fetching the retired manual twin.
- **Decision:** Replace the mode selector with a static `Unified Prompt` badge, fetch only `system-prompt.md`, and ignore a leftover `prompt-mode` key in `localStorage` without throwing.
- **Consequences:** Opening the composer always loads the unified prompt. Existing saved projects remain readable because the stale mode key is dropped on sync.
- **Rollback:** Restore `SYSTEM_PROMPT_URLS`, the mode selector, and the previous README fetch contract.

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

## [2026-12-12] ADR-003: Zero-CDN OpenUI Lang Visual Previewer

- **Context:** With `skill-templates/openui/SKILL.md` vendored, the Manager needs an offline, zero-CDN visual previewer for `openui-lang` blocks aligned with `DESIGN.md` tokens and testable via Node.js in pytest.
- **Decision:** Add `openui-preview.js` (UMD module exporting `escapeHtml`, `extractProgramText`, `parseOpenUILang`, and `renderOpenUIHtml`), `.openui-*` Graphite Desk styles in `theme.css`, and a `7 · OpenUI Lang Visual Preview` card in `index.html` with an external link to `https://www.openui.com/debug`.
- **Consequences:** All `openui-lang` blocks render locally with HTML escaping and zero external network or CDN requests, while staying decoupled from the Markdown composer state.
- **Rollback:** Remove `openui-preview.js`, the `.openui-*` rules in `theme.css`, and section 7 from `index.html`.

## [2026-12-16] ADR-004: Bootstrap JS loads from a pinned CDN

- **Context:** ADR-003 keeps the OpenUI previewer local. The page also stored a downloaded `bootstrap.bundle.min.js`. The Manager asked every downloaded script to load from a CDN.
- **Decision:** Bootstrap 5.3.3 CSS/JS load from pinned jsDelivr CDN with sha384 SRI. Google Fonts load from Google Fonts v2 CDN (`display=swap`). No vendored third-party frontend assets. `openui-preview.js` stays local.
- **Consequences:** The composer makes one script request to jsDelivr. OpenUI preview still makes no network call. A CDN miss leaves Bootstrap widgets unloaded while the stylesheet still paints.
- **Rollback:** Restore `vendor/bootstrap.bundle.min.js` and the local script tag.
