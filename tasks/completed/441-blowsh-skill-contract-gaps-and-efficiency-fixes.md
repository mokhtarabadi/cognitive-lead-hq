# Task 441: Blowsh skill contract gaps and efficiency fixes

**File:** `tasks/qa/441-blowsh-skill-contract-gaps-and-efficiency-fixes.md`
**Source:** manager
**Type:** improvement
**Status:** in-progress
**Submitted:** 2026-11-30T10:23:22Z
**Started:** 2026-11-30T10:17:04Z

## Goal

Upgrade the blowsh runtime to the latest image and fix the blowsh skill contract gaps and efficiency issues reported in GitHub issue 35.

## Manager's Notes

- GitHub issue: https://github.com/mokhtarabadi/cognitive-lead-hq/issues/35
- Scope: `skill-templates/blowsh/SKILL.md`, synced global copy `~/.config/opencode/skills/blowsh/SKILL.md`, CHANGELOG update, and blowsh singleton upgrade evidence. No blowsh-mcp server code changes in this repo.
- Autopilot approved by Manager ("Approve plan (Recommended)").

## Local TODOs

- [x] Pull latest blowsh image and recreate `blowsh-singleton` with preserved config
- [x] Verify blowsh MCP initialize/tools smoke check and record version evidence
- [x] Fix P1 contract gaps in blowsh skill (type enum, guard trailer HTML-only, error-action table)
- [x] Fix P2 efficiency guidance (deadline values, enrich cost, parallel rule, focus seed-skip warning)
- [x] Fix P3 structure/DX (TL;DR, HEAD probe exception, canonical examples, runtime naming sentence)
- [x] Sync global installed skill copy and update CHANGELOG
- [x] Run verification, lint task file, stage and transition to QA

## Acceptance Criteria

- [x] `type` enum and default listed literally in the blowsh skill
- [x] Rule 6 states that the guard trailer is HTML-only, with a compensating instruction
- [x] Error → action table present and reachable from each tool section
- [x] Concrete `deadline_ms` / `deadline_s` starting values, and the 900 s default called out as a ceiling
- [x] `enrich` cost noted
- [x] One parallel-fan-out rule, stated consistently in both places
- [x] `focus` seed-skip promoted from parenthetical to warning
- [x] TL;DR block at the top
- [x] Blowsh singleton upgraded to latest pulled image and version evidence recorded

## Verification Evidence

- **Test command:** rtk test npx prettier --check skill-templates/blowsh/SKILL.md CHANGELOG.md tasks/in-progress/441-blowsh-skill-contract-gaps-and-efficiency-fixes.md
- **Expected result:** Prettier check passes with exit code 0; task lint passes; blowsh initialize returns latest version
- **Actual result:** All matched files use Prettier code style! Blowsh MCP initialize returned `blowsh-mcp 2.10.0` on `sha256:09fed64ccfcff8b01d4bbaaee1b95f254f5da46e5afcc8c94a7804b2c4e2235b`.
- **Exit code:** 0

- **Test command:** rtk test uv run --with pytest --with mcp==1.30.0 --with pathspec --with pyyaml pytest tests/ -q
- **Expected result:** full suite passes, exit code 0
- **Actual result:** 962 passed, 23 warnings in 81.32s
- **Exit code:** 0

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Recreating the blowsh singleton briefly interrupts blowsh MCP availability; skill edits could introduce inaccurate guidance if not checked against issue evidence.
- **Rollback plan:** Recreate singleton with previous image digest; revert skill/CHANGELOG/task changes via git diff review before closure (ZAC: no commit by Hands).

---

## Execution Log & Reasoning

**Autopilot locked (Manager approved plan).**

### 1) Blowsh upgrade

- Pulled `ghcr.io/mokhtarabadi/blowsh-mcp:latest`; Docker reported newer image downloaded.
- Inspected running `blowsh-singleton` before recreation: image `sha256:77b26924e8ed...`, port `127.0.0.1:8107:8107`, volume `browsh-profile-proxy:/data/browsh-profile:z`, restart `unless-stopped`, bridge network, env preserved (MCP HTTP 8107, Browsh budgets, proxy `http://100.74.8.111:7890`, bypass localhost).
- Recreated singleton with same config on `ghcr.io/mokhtarabadi/blowsh-mcp:latest`.
- Post-upgrade evidence: container image `sha256:09fed64ccfcff8b01d4bbaaee1b95f254f5da46e5afcc8c94a7804b2c4e2235b`, repo digest `ghcr.io/mokhtarabadi/blowsh-mcp@sha256:09fed64ccfcff8b01d4bbaaee1b95f254f5da46e5afcc8c94a7804b2c4e2235b`. MCP initialize returned `{"serverInfo":{"name":"blowsh-mcp","version":"2.10.0"}}`.

### 2) Skill fixes (issue 35)

- Updated `skill-templates/blowsh/SKILL.md` with all requested acceptance criteria:
  - P1: literal `type` enum/default (`plain|html|markdown`, default `markdown`, `pdf` special case); Rule 6 states guard trailer is HTML-only and adds markdown/plain compensation; added Error → Action table and linked it from every tool section.
  - P2: concrete deadline starting values (quick fact 20-30s, normal search 45-60s, crawl 60-120s) and explicit 900s/900000ms ceiling; `enrich` cost noted (~3 extra renders, final confirmation pass only); one parallel fan-out rule stated consistently (max 2-3, prefer `query_variants`) in TL;DR, Rule 8, search, and deep-research loop; `focus` seed-skip promoted to warning.
  - P3: added TL;DR near top; relaxed content rule to allow status-only HEAD probe while forbidding page-content curl/wget; added canonical JSON call example per tool; added runtime naming sentence (`blowsh_*` direct vs `tools.blowsh.*` Code Mode).
- Synced global installed copy: `~/.config/opencode/skills/blowsh/SKILL.md`.

### 3) Docs

- Updated `CHANGELOG.md` via Parse-Then-Append under `## [Unreleased]` / `### Changed`.

### 4) Assumptions

- A1: "Latest version" interpreted as latest pulled `:latest` image; evidence recorded (v2.10.0, digest above). GitHub tags show v2.10.0 present.
- A2: Blowsh singleton recreation caused brief local interruption; service verified healthy after restart.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index b9386b5..66351e1 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- **Blowsh upgraded to latest and skill contract/efficiency fixes (Task 441, issue 35):** pulled `ghcr.io/mokhtarabadi/blowsh-mcp:latest` and recreated `blowsh-singleton` with preserved env/port/volume/restart/network/proxy config; MCP initialize verified `blowsh-mcp 2.10.0` on image `sha256:09fed64ccfcff8b01d4bbaaee1b95f254f5da46e5afcc8c94a7804b2c4e2235b`. Reworked `skill-templates/blowsh/SKILL.md` to satisfy issue 35 acceptance criteria: literal `type` enum/default, HTML-only guard trailer rule with markdown/plain compensation, Error → Action table, concrete `deadline_ms`/`deadline_s` starting values with 900 s ceiling, `enrich` cost note, one consistent parallel fan-out rule, `focus` seed-skip warning, top TL;DR, status-only HEAD probe exception, canonical call examples per tool, and runtime naming clarification. Synced the global installed skill copy; no blowsh-mcp server code changed in this repo.
+
 - **Task 440 — version memory refresh and stale install-leftover cleanup:** the `opencode_config/opencode_openchamber_versions_2026_11_02` shard now records the verified machine state — OpenCode v2.4.2, OpenChamber 2.8.1 under nvm node v26.13.1, the V2 `plugins` array holding smart-compact, goal-plugin and todolist, and the `cli.json` strip entry — replacing the 2026-11-22 revision. Machine-local clutter found during the global-install sync audit was removed: eight unread `system-prompt.<stage>.md` leftovers at the `~/.config/opencode/` root, keeping root `system-prompt.md` and every `build/stage-prompts/` artifact, plus three Windows-path pytest artifacts inside the Telegram MCP clone; the clone's `data/transcripts` cache is live runtime state and was kept. No server, skill, prompt or runtime behaviour change; full suite `962 passed`.

 - **Chore: sync global-install memory and archived headers after release with no code change:** recorded the zen-bridge install target and the zen-proxy retirement in `global-install-upgrade.md`, and applied the `Superseded-By` pointers the bundler wrote to the six archived task headers. No code, test, or runtime behaviour change; full suite `940 passed`.
diff --git a/skill-templates/blowsh/SKILL.md b/skill-templates/blowsh/SKILL.md
index b59aadf..f984469 100644
--- a/skill-templates/blowsh/SKILL.md
+++ b/skill-templates/blowsh/SKILL.md
@@ -6,9 +6,34 @@ description: Web search, fetch, crawl, and link extraction through the blowsh MC
 # Blowsh Web Tooling

 All live-web work goes through the `blowsh` MCP server's five tools. Never
-shell out to `curl`/`wget` for page content — the server handles JS
-rendering, encoding, and SSRF guards. Installation and runtime setup live in
-the server's `README.md` (`ghcr.io/mokhtarabadi/blowsh-mcp`, Docker).
+shell out to `curl`/`wget` for page content; a status-only HEAD probe is
+acceptable when you only need to confirm reachability or an HTTP status.
+The server handles JS rendering, encoding, and SSRF guards. Installation
+and runtime setup live in the server's `README.md`
+(`ghcr.io/mokhtarabadi/blowsh-mcp`, Docker).
+
+Runtime naming: direct MCP tools use `blowsh_search_web`,
+`blowsh_fetch_web`, `blowsh_fetch_web_batch`, `blowsh_crawl_web`, and
+`blowsh_extract_links`; in Code Mode call the same tools as
+`tools.blowsh.search_web`, `tools.blowsh.fetch_web`,
+`tools.blowsh.fetch_web_batch`, `tools.blowsh.crawl_web`, and
+`tools.blowsh.extract_links`. This document uses the direct names.
+
+## TL;DR
+
+- Pick the cheapest tool: `search_web` to find pages, `fetch_web` for one
+  page, `fetch_web_batch` for up to 10 known pages, `crawl_web` for docs or
+  wikis, `extract_links` for navigation.
+- Set a budget on every agent-loop call: search 45–60 s, quick fetch 20–30
+  s, crawl 60–120 s. The 900 s default is a ceiling, not a target.
+- `fetch_web_batch` is sequential on one browser slot; budget the sum, not
+  one render. Fan out at most 2–3 parallel searches; prefer `query_variants`
+  when latency matters.
+- Never cite guarded or error content. Guard trailers appear only in
+  `type: "html"` responses; for markdown/plain, treat mostly-nav plus a
+  human-verification sentence as guarded and confirm with `type: "html"`.
+- Log sources with URL and date. On errors, follow the Error → Action table;
+  do not retry the same failing request unchanged.

 ## Pick the cheapest tool

@@ -36,29 +61,47 @@ Returns ranked title/url/snippet results.
 - `query_variants`: up to 2 alternate formulations, searched sequentially
   inside the same call, merged with dedup into one flat array
 - `deadline_ms` (500–1800000 work budget, defaults to 900000 when
-  omitted), `enrich` (replace top-3 snippets with fetched markdown,
-  best-effort)
+  omitted; start at 45000–60000 for a normal search, 20000–30000 for a
+  quick fact, and treat 900000 as a ceiling, not a target), `enrich`
+  (replace top-3 snippets with fetched markdown, best-effort; costs about 3
+  extra renders — use only on the final confirmation pass)
 - The budget measures work, not queue wait: time spent behind the single
   browser slot is excluded, and a backstop caps wall clock at
   `deadline_ms` + 600 s. On expiry the call spends at most 2 s (or half
   the budget) on a browser-free fallback, then returns those partials or
   throws `deadline.hit`. It never hangs, and a bare `[]` always means
   genuine zero results.
-- Fan-out is safe but not free: parallel calls no longer fail while
-  queued, yet every render still serializes, so N parallel searches cost
-  roughly N renders of wall time. Prefer one call with `query_variants`
-  when latency matters.
+- Fan-out rule: parallel calls are safe, but renders serialize, so N
+  parallel searches cost roughly N renders of wall time. Fan out at most
+  2–3 searches at once; prefer one call with `query_variants` when latency
+  matters.
 - A synthetic `Instant Answer` result may lead the array with `url: ""`.
   Accept the empty URL; it counts toward `max_results`.
 - Works for Latin, Persian, Arabic, Cyrillic, and CJK queries. Use
   `query_variants` plus the matching `intent` for the best coverage.
+- On errors, see [Error → Action](#error--action).
+
+Canonical call:
+
+```json
+{
+  "query": "blowsh mcp crawl focus budget",
+  "intent": "web",
+  "max_results": 10,
+  "deadline_ms": 60000,
+  "query_variants": ["blowsh crawl_web focus resume"]
+}
+```

 ### 2. `blowsh_fetch_web` — read one page

 Full JS-rendered fetch as plain text, HTML, Markdown, or PDF-extracted
-text (`type: "pdf"` downloads directly, SSRF-guarded, 20 MB cap).
+text. `type` accepts `"plain" | "html" | "markdown"` (default `markdown`);
+`type: "pdf"` is a special case that downloads the PDF directly
+(SSRF-guarded, 20 MB cap).

-- `url` + `type` (required); `selector` (CSS, extract one element);
+- `url` (required) and `type` (`"plain" | "html" | "markdown" | "pdf"`,
+  default `markdown`); `selector` (CSS, extract one element);
   `max_chars` cap; `wait_ms` JS-settle polling budget
 - A 404/5xx fails the call with the status in the error (`[http 404]`)
   even when the body renders; bot-guard `401/403/429` on an HTML response
@@ -76,11 +119,26 @@ text (`type: "pdf"` downloads directly, SSRF-guarded, 20 MB cap).
 - `stitch`: follow `rel=next` pagination up to 6 parts, same-host
 - `tier`: `auto` (HTTP first, escalates to browser) | `1` (HTTP only) |
   `2` (browser directly); `offset`: resume from a prior `next_offset`
-- `deadline_ms` hard budget; `since_last`: one-line verdict when unchanged
+- `deadline_ms` hard budget (500–1800000; start at 20000–30000 for a quick
+  fact page and 45000–60000 for a normal render; 900000 is a ceiling, not a
+  target); `since_last`: one-line verdict when unchanged
 - Practical order for long pages: `toc` → `section`. `focus` cuts most
   noise but can surface link-list blocks first on wiki-style pages —
   follow with `section` when precision matters. Markdown extraction
   prefers the page-language paragraph on multi-language sites.
+- On errors, see [Error → Action](#error--action).
+
+Canonical call:
+
+```json
+{
+  "url": "https://example.com/docs/getting-started",
+  "type": "markdown",
+  "focus": "installation requirements",
+  "max_chars": 8000,
+  "deadline_ms": 30000
+}
+```

 ### 3. `blowsh_fetch_web_batch` — read up to 10 pages in one call

@@ -90,12 +148,25 @@ the sum of the renders, not one render. One failing URL does not fail the
 batch: each item returns `{url, ok, content|error}` and the batch envelope
 stays success, including SSRF-blocked URLs.

-- `urls` (1–10, required); `type`, `max_chars`, `selector`, `wait_ms`,
-  `deadline_ms` (per-item budget) applied to each page
+- `urls` (1–10, required); `type` (`"plain" | "html" | "markdown" | "pdf"`,
+  default `markdown`), `max_chars`, `selector`, `wait_ms`, `deadline_ms`
+  (per-item budget; start at 20000–30000 per page) applied to each page
 - Batch drops the other single-fetch options silently (`focus`, `toc`,
   `section`, `must_contain`, `archive`, `stitch`, `tier`, `links`,
   `media`, `since_last`, `offset`). When you need them, use serial
   `fetch_web` calls instead.
+- On errors, see [Error → Action](#error--action).
+
+Canonical call:
+
+```json
+{
+  "urls": ["https://example.com/docs/a", "https://example.com/docs/b"],
+  "type": "markdown",
+  "max_chars": 6000,
+  "deadline_ms": 30000
+}
+```

 ### 4. `blowsh_crawl_web` — multi-page extraction (docs, API refs, wikis)

@@ -104,10 +175,15 @@ focus-ranked fetching with adaptive per-host pacing.

 - `url` seed (required); `mode`: `full` (map + content, default) |
   `map` (seed-first URL inventory, very cheap) | `content` (BFS, no sitemap)
-- Budgets: `focus` (BM25 query — crawls only matching pages, seed
-  included: a non-matching seed is skipped, not fetched),
+- Budgets: `focus` (BM25 query — crawls only matching pages),
   `max_pages` (cap 200), `max_total_chars` (4000–500000),
-  `deadline_s` (5–600); `resume` token continues across calls (30 min)
+  `deadline_s` (5–600; start at 60–120 s and raise only when the stop reason
+  shows the crawl was still productive); `resume` token continues across
+  calls (30 min)
+- **Warning: focus seed-skip.** When `focus` is set, a non-matching seed is
+  skipped, not fetched. If you need the seed page content itself, either
+  omit `focus`, include terms that match the seed, or fetch the seed
+  separately with `fetch_web`.
 - `map` scope: the seed is always the first entry, then URLs under the
   seed path, then other host paths; explicit `max_depth` limits the map
   to that many path segments below the seed (`0` = seed only), and
@@ -119,6 +195,20 @@ focus-ranked fetching with adaptive per-host pacing.
 - Stop reasons: FrontierEmpty (done) | MaxPages | CharBudget |
   DepthLimit | Deadline | ThrottledOut | Cancelled. Treat them as
   honest signals, not failures.
+- On errors, see [Error → Action](#error--action).
+
+Canonical call:
+
+```json
+{
+  "url": "https://example.com/docs/",
+  "mode": "full",
+  "focus": "authentication api keys",
+  "max_pages": 10,
+  "max_depth": 2,
+  "deadline_s": 90
+}
+```

 ### 5. `blowsh_extract_links` — navigation without the DOM

@@ -127,6 +217,16 @@ page, dropping non-web protocols. Use to follow site navigation without
 fetching full content.

 - `url` (required), `limit` (1–200, default 50)
+- On errors, see [Error → Action](#error--action).
+
+Canonical call:
+
+```json
+{
+  "url": "https://example.com/docs/",
+  "limit": 50
+}
+```

 ## Rules

@@ -139,16 +239,38 @@ fetching full content.
    call instead of serial calls: one envelope plus cache reuse. They
    still fetch sequentially, so budget the sum.
 4. **Respect budgets:** set `deadline_ms`/`deadline_s` on every call in
-   agent loops. Fresh renders cost seconds; cached fetches are near
-   instant, so budgets prevent runaway loops.
+   agent loops. Start at 20–30 s for a quick fact, 45–60 s for a normal
+   search, and 60–120 s for a crawl. The 900000 ms / 900 s default is a
+   ceiling, not a target. Fresh renders cost seconds; cached fetches are
+   near instant, so budgets prevent runaway loops.
 5. **SSRF scope:** PDF fetch and crawling are server-guarded; never
    route `file://` or internal-host URLs through these tools.
-6. **Guarded pages:** HTML may carry a guard trailer comment (captcha,
-   rate-limit, consent wall). Treat guarded content as suspect — never
-   cite a guard page as a clean source.
+6. **Guarded pages:** the guard trailer comment (captcha, rate-limit,
+   consent wall) is emitted only when `type: "html"`. For `markdown`
+   (default) and `plain`, a detected guard may produce no in-band signal.
+   When guard status matters, fetch with `type: "html"` and inspect for the
+   trailer. For markdown/plain, treat mostly navigation plus a
+   human-verification sentence as guarded. Never cite guarded content as a
+   clean source.
 7. **Batch parity:** `fetch_web_batch` drops single-fetch options. A
    batch result never replaces a focused single fetch with `focus`,
    `section`, or `archive`.
+8. **Parallel fan-out:** fan out at most 2–3 parallel searches at once;
+   renders serialize behind one browser slot, so N parallel searches cost
+   roughly N renders of wall time. Prefer one `search_web` call with
+   `query_variants` when latency matters.
+
+## Error → Action
+
+| Signal                         | Action                                                                                                                                  |
+| ------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------- |
+| `deadline.hit` (search)        | Raise `deadline_ms` once for a cold render, or narrow the query; never re-run the same query unchanged.                                 |
+| `archive.stale`                | No snapshot exists; switch source and do not retry the same archive request.                                                            |
+| `[http 404]`                   | Try `archive: "auto"` once, then drop the URL if no useful snapshot exists.                                                             |
+| `empty.extraction`             | Do not retry the same URL unchanged; try `tier: 2`, then a different source.                                                            |
+| Guard trailer / suspected wall | Record as guarded, never cite, and find an alternate source. For markdown/plain, confirm with `type: "html"` when guard status matters. |
+| `ThrottledOut` (crawl)         | Lower `max_pages`, add `focus`, and retry once.                                                                                         |
+| Transport error twice in a row | Treat the server as unavailable; stop and report, do not burn turns retrying.                                                           |

 ## Deep Research Loop

@@ -175,8 +297,8 @@ round you re-plan from what you learned instead of blindly adding queries.
 ROUND 1 — wide sweep:
   Split the question into 4-6 sub-questions. Sketch the answer outline.
   For each sub-question: search_web(query, query_variants, intent).
-    Parallel calls are safe (queue wait is excluded from each budget),
-    but renders serialize — prefer query_variants when latency matters.
+    Fan out at most 2-3 parallel searches; renders serialize, so prefer
+    query_variants when latency matters.
     Collect candidate URLs, dedupe against VISITED.
   Probe (must_contain / toc / crawl_web map). Fetch winners via batch.
   Extract claims, update FINDINGS / VISITED / QUERIES_USED.
@@ -189,7 +311,8 @@ ROUND 2+ — targeted depth, only if GAPS non-empty:
       "criticism", "limitations", "benchmark", "official docs")
     - switch intent (code->paper, web->news) for a different source type
     - quote a distinctive phrase from a found source to find corroboration
-  Run refined queries in parallel, probe, fetch only novel URLs.
+  Run refined queries with the same fan-out rule (at most 2-3 parallel;
+  prefer query_variants), probe, fetch only novel URLs.
   Merge new claims into FINDINGS (corroborate or flag conflict).
   Update GAPS and confidence. Then re-plan.
```
<!-- END_GIT_DIFF -->
