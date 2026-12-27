# Slice: prompt-composer

## Duties

Standalone Graphite Desk web tool for composing a Brain↔Hands message and copying the resulting Markdown. Deploy artifact served via GitHub Pages.

## Files

- `index.html` — Self-contained composer UI: project tabs in `localStorage`, a single-URL system prompt fetcher, preset commands, Markdown preview/export, and the OpenUI Lang Visual Preview card (`#openui-input`, `#openui-render-output`).
- `openui-preview.js` — Zero-CDN OpenUI Lang 1.0 parser and XSS-escaped HTML renderer (`window.OpenUIPreview` / CommonJS `module.exports`).
- `README.md` — This contract.
- `DECISIONS.md` — Architectural decisions for the slice.
- `theme.css` — Graphite Desk token adapter over the pinned CDN Bootstrap stylesheet, including `.openui-*` preview styles.
- Bootstrap 5.3.3 CSS/JS and Google Fonts load from pinned CDNs (jsDelivr SRI + Google Fonts v2 `display=swap`). No vendored third-party frontend assets. No build step.

## Key Risks & Invariants

- Single-file invariant: UI behavior stays in `index.html`. No build step. Bootstrap JS is the pinned CDN script. OpenUI preview and theme stay local.
- The system prompt is fetched from GitHub raw, not assembled here. The composer loads only `system-prompt.md` and shows a static `Unified Prompt` badge. There is no mode selector.
- Legacy `localStorage` entries may still carry `prompt-mode`. The composer deletes that key and does not throw.
- Presets insert text into the manager-message field only; they do not alter the fetched system prompt.
- ZAC compliance: the tool emits Markdown for the Manager to copy. It never commits, stages, or pushes anything.
- Deploy workflow (`.github/workflows/deploy-prompt-composer.yml`) serves this directory; path moves break Pages.
