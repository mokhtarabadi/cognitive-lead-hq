---
created_at: '2026-12-19T18:03:38.388219+00:00'
status: active
tags: []
updated_at: '2026-12-19T18:03:38.388245+00:00'
---

All external third-party frontend CSS, fonts, and JS libraries across the repository MUST load from pinned CDNs (jsDelivr with verified SHA-384 SRI hashes for versioned CSS/JS packages, Google Fonts v2 with `display=swap` for webfonts). Never vendor third-party CSS, font binaries, or JS inside `vendor/` directories.