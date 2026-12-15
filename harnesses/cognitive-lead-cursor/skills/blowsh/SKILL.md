---
name: blowsh
description: Web search, fetch, crawl, and link extraction through the blowsh MCP server. Use for all live-web research instead of raw curl or wget.
---

# Blowsh Web Tooling

All live-web work goes through the `blowsh` MCP server's five tools. Never
shell out to `curl`/`wget` for page content; a status-only HEAD probe is
acceptable when you only need to confirm reachability or an HTTP status.
The server handles JS rendering, encoding, and SSRF guards. Installation
and runtime setup live in the server's `README.md`
(`ghcr.io/mokhtarabadi/blowsh-mcp`, Docker).

Runtime naming: direct MCP tools use `blowsh_search_web`,
`blowsh_fetch_web`, `blowsh_fetch_web_batch`, `blowsh_crawl_web`, and
`blowsh_extract_links`; in Code Mode call the same tools as
`tools.blowsh.search_web`, `tools.blowsh.fetch_web`,
`tools.blowsh.fetch_web_batch`, `tools.blowsh.crawl_web`, and
`tools.blowsh.extract_links`. This document uses the direct names.

## TL;DR

- Pick the cheapest tool: `search_web` to find pages, `fetch_web` for one
  page, `fetch_web_batch` for up to 10 known pages, `crawl_web` for docs or
  wikis, `extract_links` for navigation.
- Set a budget on every agent-loop call: search 45–60 s, quick fetch 20–30
  s, crawl 60–120 s. The 900 s default is a ceiling, not a target.
- `fetch_web_batch` is sequential on one browser slot; budget the sum, not
  one render. Fan out at most 2–3 parallel searches; prefer `query_variants`
  when latency matters.
- Never cite guarded or error content. Guard trailers appear only in
  `type: "html"` responses; for markdown/plain, treat mostly-nav plus a
  human-verification sentence as guarded and confirm with `type: "html"`.
- Log sources with URL and date. On errors, follow the Error → Action table;
  do not retry the same failing request unchanged.

## Pick the cheapest tool

| Need                                   | Tool                     |
| -------------------------------------- | ------------------------ |
| Find candidate pages                   | `blowsh_search_web`      |
| Read one page                          | `blowsh_fetch_web`       |
| Read up to 10 known pages              | `blowsh_fetch_web_batch` |
| Extract a docs site or wiki            | `blowsh_crawl_web`       |
| Follow navigation without full content | `blowsh_extract_links`   |

## The five tools

### 1. `blowsh_search_web` — discover pages

Tiered keyless rendering: Google first, Startpage second, then a
DuckDuckGo/Bing/Brave/Mojeek consensus pool (one render at a time, so up to
six serialized renders per query). An engine that answers with a bot-block
page is skipped for about 10 minutes while another candidate is untried.
Returns ranked title/url/snippet results.

- `query` (required), `max_results` (1–30, default 10), `page` (1–10)
- `intent`: `auto` | `web` | `code` (adds GitHub vertical) | `paper`
  (arXiv) | `news` (HN) | `entity` (Wikipedia)
- `query_variants`: up to 2 alternate formulations, searched sequentially
  inside the same call, merged with dedup into one flat array
- `deadline_ms` (500–1800000 work budget, defaults to 900000 when
  omitted; start at 45000–60000 for a normal search, 20000–30000 for a
  quick fact, and treat 900000 as a ceiling, not a target), `enrich`
  (replace top-3 snippets with fetched markdown, best-effort; costs about 3
  extra renders — use only on the final confirmation pass)
- The budget measures work, not queue wait: time spent behind the single
  browser slot is excluded, and a backstop caps wall clock at
  `deadline_ms` + 600 s. On expiry the call spends at most 2 s (or half
  the budget) on a browser-free fallback, then returns those partials or
  throws `deadline.hit`. It never hangs, and a bare `[]` always means
  genuine zero results.
- Fan-out rule: parallel calls are safe, but renders serialize, so N
  parallel searches cost roughly N renders of wall time. Fan out at most
  2–3 searches at once; prefer one call with `query_variants` when latency
  matters.
- A synthetic `Instant Answer` result may lead the array with `url: ""`.
  Accept the empty URL; it counts toward `max_results`.
- Works for Latin, Persian, Arabic, Cyrillic, and CJK queries. Use
  `query_variants` plus the matching `intent` for the best coverage.
- On errors, see [Error → Action](#error--action).

Canonical call:

```json
{
  "query": "blowsh mcp crawl focus budget",
  "intent": "web",
  "max_results": 10,
  "deadline_ms": 60000,
  "query_variants": ["blowsh crawl_web focus resume"]
}
```

### 2. `blowsh_fetch_web` — read one page

Full JS-rendered fetch as plain text, HTML, Markdown, or PDF-extracted
text. `type` accepts `"plain" | "html" | "markdown"` (default `markdown`);
`type: "pdf"` is a special case that downloads the PDF directly
(SSRF-guarded, 20 MB cap).

- `url` (required) and `type` (`"plain" | "html" | "markdown" | "pdf"`,
  default `markdown`); `selector` (CSS, extract one element);
  `max_chars` cap; `wait_ms` JS-settle polling budget
- A 404/5xx fails the call with the status in the error (`[http 404]`)
  even when the body renders; bot-guard `401/403/429` on an HTML response
  still render so the guard trailer can be detected. Never cite an error
  page or a guarded page as content.
- Token savers: `focus` (BM25 relevance filter, cuts 50–80%), `toc`
  (heading outline only — then target with `section`), `links: false` /
  `media: false` (~30% cheaper each)
- `must_contain`: probe mode, returns MATCH/NO-MATCH + excerpts without
  loading full content into context
- `archive`: `auto` (Wayback rescue on 404/timeout when a snapshot
  exists; the original error returns unchanged when none exists) |
  `only` (straight to Wayback, `archive.stale` when none) | `off`;
  `deadline.hit` expiry is never rescued
- `stitch`: follow `rel=next` pagination up to 6 parts, same-host
- `tier`: `auto` (HTTP first, escalates to browser) | `1` (HTTP only) |
  `2` (browser directly); `offset`: resume from a prior `next_offset`
- `deadline_ms` hard budget (500–1800000; start at 20000–30000 for a quick
  fact page and 45000–60000 for a normal render; 900000 is a ceiling, not a
  target); `since_last`: one-line verdict when unchanged
- Practical order for long pages: `toc` → `section`. `focus` cuts most
  noise but can surface link-list blocks first on wiki-style pages —
  follow with `section` when precision matters. Markdown extraction
  prefers the page-language paragraph on multi-language sites.
- On errors, see [Error → Action](#error--action).

Canonical call:

```json
{
  "url": "https://example.com/docs/getting-started",
  "type": "markdown",
  "focus": "installation requirements",
  "max_chars": 8000,
  "deadline_ms": 30000
}
```

### 3. `blowsh_fetch_web_batch` — read up to 10 pages in one call

Same output shapes as fetch; URLs are fetched **sequentially** on the one
browser slot, reusing the render cache between items. Budget wall time as
the sum of the renders, not one render. One failing URL does not fail the
batch: each item returns `{url, ok, content|error}` and the batch envelope
stays success, including SSRF-blocked URLs.

- `urls` (1–10, required); `type` (`"plain" | "html" | "markdown" | "pdf"`,
  default `markdown`), `max_chars`, `selector`, `wait_ms`, `deadline_ms`
  (per-item budget; start at 20000–30000 per page) applied to each page
- Batch drops the other single-fetch options silently (`focus`, `toc`,
  `section`, `must_contain`, `archive`, `stitch`, `tier`, `links`,
  `media`, `since_last`, `offset`). When you need them, use serial
  `fetch_web` calls instead.
- On errors, see [Error → Action](#error--action).

Canonical call:

```json
{
  "urls": ["https://example.com/docs/a", "https://example.com/docs/b"],
  "type": "markdown",
  "max_chars": 6000,
  "deadline_ms": 30000
}
```

### 4. `blowsh_crawl_web` — multi-page extraction (docs, API refs, wikis)

Two-phase: sitemap discovery (cheap URL inventory) first, then
focus-ranked fetching with adaptive per-host pacing.

- `url` seed (required); `mode`: `full` (map + content, default) |
  `map` (seed-first URL inventory, very cheap) | `content` (BFS, no sitemap)
- Budgets: `focus` (BM25 query — crawls only matching pages),
  `max_pages` (cap 200), `max_total_chars` (4000–500000),
  `deadline_s` (5–600; start at 60–120 s and raise only when the stop reason
  shows the crawl was still productive); `resume` token continues across
  calls (30 min)
- **Warning: focus seed-skip.** When `focus` is set, a non-matching seed is
  skipped, not fetched. If you need the seed page content itself, either
  omit `focus`, include terms that match the seed, or fetch the seed
  separately with `fetch_web`.
- `map` scope: the seed is always the first entry, then URLs under the
  seed path, then other host paths; explicit `max_depth` limits the map
  to that many path segments below the seed (`0` = seed only), and
  omitting it returns the whole sitemap inventory (max 120 entries;
  `max_pages` does not apply in map mode)
- `max_depth`: full/content default 2 (0 = seed only); `per_page_max`,
  `include_paths` / `exclude_paths` globs, `same_host` (default true),
  `respect_robots` (default true), `since_last` (delta crawl)
- Stop reasons: FrontierEmpty (done) | MaxPages | CharBudget |
  DepthLimit | Deadline | ThrottledOut | Cancelled. Treat them as
  honest signals, not failures.
- On errors, see [Error → Action](#error--action).

Canonical call:

```json
{
  "url": "https://example.com/docs/",
  "mode": "full",
  "focus": "authentication api keys",
  "max_pages": 10,
  "max_depth": 2,
  "deadline_s": 90
}
```

### 5. `blowsh_extract_links` — navigation without the DOM

Returns deduplicated hyperlinks (text + absolute URL) of a JS-rendered
page, dropping non-web protocols. Use to follow site navigation without
fetching full content.

- `url` (required), `limit` (1–200, default 50)
- On errors, see [Error → Action](#error--action).

Canonical call:

```json
{
  "url": "https://example.com/docs/",
  "limit": 50
}
```

## Rules

1. **Single page → `fetch_web`.** Finding sites → `search_web`.
   Multi-page docs → `crawl_web` (`map` first when scoping). Link
   following → `extract_links`.
2. **Probe before guzzling:** `must_contain`, `toc`, or `map` mode
   first; fetch full bodies only for pages that matter.
3. **Batch independent fetches** (up to 10) in one `fetch_web_batch`
   call instead of serial calls: one envelope plus cache reuse. They
   still fetch sequentially, so budget the sum.
4. **Respect budgets:** set `deadline_ms`/`deadline_s` on every call in
   agent loops. Start at 20–30 s for a quick fact, 45–60 s for a normal
   search, and 60–120 s for a crawl. The 900000 ms / 900 s default is a
   ceiling, not a target. Fresh renders cost seconds; cached fetches are
   near instant, so budgets prevent runaway loops.
5. **SSRF scope:** PDF fetch and crawling are server-guarded; never
   route `file://` or internal-host URLs through these tools.
6. **Guarded pages:** the guard trailer comment (captcha, rate-limit,
   consent wall) is emitted only when `type: "html"`. For `markdown`
   (default) and `plain`, a detected guard may produce no in-band signal.
   When guard status matters, fetch with `type: "html"` and inspect for the
   trailer. For markdown/plain, treat mostly navigation plus a
   human-verification sentence as guarded. Never cite guarded content as a
   clean source.
7. **Batch parity:** `fetch_web_batch` drops single-fetch options. A
   batch result never replaces a focused single fetch with `focus`,
   `section`, or `archive`.
8. **Parallel fan-out:** fan out at most 2–3 parallel searches at once;
   renders serialize behind one browser slot, so N parallel searches cost
   roughly N renders of wall time. Prefer one `search_web` call with
   `query_variants` when latency matters.

## Error → Action

| Signal                         | Action                                                                                                                                  |
| ------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------- |
| `deadline.hit` (search)        | Raise `deadline_ms` once for a cold render, or narrow the query; never re-run the same query unchanged.                                 |
| `archive.stale`                | No snapshot exists; switch source and do not retry the same archive request.                                                            |
| `[http 404]`                   | Try `archive: "auto"` once, then drop the URL if no useful snapshot exists.                                                             |
| `empty.extraction`             | Do not retry the same URL unchanged; try `tier: 2`, then a different source.                                                            |
| Guard trailer / suspected wall | Record as guarded, never cite, and find an alternate source. For markdown/plain, confirm with `type: "html"` when guard status matters. |
| `ThrottledOut` (crawl)         | Lower `max_pages`, add `focus`, and retry once.                                                                                         |
| Transport error twice in a row | Treat the server as unavailable; stop and report, do not burn turns retrying.                                                           |

## Deep Research Loop

Use this for any question that needs depth: multi-source comparison,
contested claims, "best X" decisions, trend analysis. For a single fact,
one search plus one fetch is enough. The loop is adaptive: after every
round you re-plan from what you learned instead of blindly adding queries.

### State to keep across rounds (write it down each round)

- `QUESTIONS[]`: sub-questions, each with status (open / partial /
  answered) and confidence (strong / medium / weak / none).
- `VISITED`: set of normalized URLs already fetched (never re-fetch).
- `FINDINGS`: list of {claim, sources[], confidence}.
- `GAPS`: sub-questions still open, or claims with fewer than 2
  corroborating sources.
- `QUERIES_USED`: every query string already run (avoid semantic
  duplicates).
- `ROUND`: current round number, starting at 1.

### The loop

```
ROUND 1 — wide sweep:
  Split the question into 4-6 sub-questions. Sketch the answer outline.
  For each sub-question: search_web(query, query_variants, intent).
    Fan out at most 2-3 parallel searches; renders serialize, so prefer
    query_variants when latency matters.
    Collect candidate URLs, dedupe against VISITED.
  Probe (must_contain / toc / crawl_web map). Fetch winners via batch.
  Extract claims, update FINDINGS / VISITED / QUERIES_USED.
  Mark each sub-question status + confidence.

ROUND 2+ — targeted depth, only if GAPS non-empty:
  Re-read QUESTIONS: which are still open or partial?
  For each gap, generate 1-2 refined queries that:
    - add a qualifier the gap revealed (date, region, version, "vs",
      "criticism", "limitations", "benchmark", "official docs")
    - switch intent (code->paper, web->news) for a different source type
    - quote a distinctive phrase from a found source to find corroboration
  Run refined queries with the same fan-out rule (at most 2-3 parallel;
  prefer query_variants), probe, fetch only novel URLs.
  Merge new claims into FINDINGS (corroborate or flag conflict).
  Update GAPS and confidence. Then re-plan.

STOP when ANY of:
  (a) Saturation: a full round adds < ~10% novel facts
  (b) Query redundancy: new queries are semantically similar to ones
      already in QUERIES_USED (rephrase once, or stop)
  (c) All sub-questions answered at medium confidence or better
  (d) Budget: 5 search calls per branch exhausted (backstop, not primary)

Never stop solely because a cap fired. A crawl `Deadline`/`MaxPages` stop
is a signal to retry cheaper (smaller `max_pages`, tighter `focus`), not to
quit; a search `deadline.hit` means the budget was too small for a cold
render — raise it rather than re-running the same query blind. Search
budget: simple facts get 2-3 calls, complex questions up to 5 per branch.
Match scale to the question and stop on saturation, not just on budget.
```

### Query refinement recipes (when a gap persists)

- "X vs Y" → add "benchmark", "production", current year, "trade-offs"
- Missing numbers → "X cost per 1M", "X latency p95", "X pricing"
- Contested claim → "X criticism", "X limitations", "X vs [alternative]"
- Thin evidence → quote a distinctive phrase from the best source and
  search it (finds corroboration or contradiction)
- Stale data → add the current year; verify the source date before citing
- Too broad → add `site:` to a primary domain (docs, GitHub, arXiv)
- Too narrow → drop qualifiers, broaden to the category

### Confidence scoring (per claim, per sub-question)

- **strong**: 2+ independent primary sources agree (official docs,
  papers, announcements, primary benchmarks)
- **medium**: 1 primary OR 2+ secondary (blogs, forums, aggregators)
- **weak**: single secondary source
- **none**: no source or a single unverified source

A sub-question is "answered" only at medium+. A final recommendation
requires at least one strong claim per ranked option. Cite every claim
with a source URL and give each unique URL one number across the answer.

### Conflict handling

When two sources disagree, do not silently pick one. Record both with
their sources and dates, then either resolve by recency (newer wins,
note the older), resolve by source tier (primary > secondary), or leave
an explicit "unresolved conflict" in the final answer with both cites.

### Visited-set and dedup rules

- Normalize URLs: strip trailing slash, drop fragments.
- Never fetch the same URL twice, even across rounds.
- If a URL redirects, record the final URL in `VISITED`.
- A page that returned a guard or captcha is recorded as "guarded" and
  never re-fetched; find an alternate source.

### Final answer shape

```
## <question restated>

### Plan (sub-questions)
Q1 … Q2 … Qn …

### Findings (by sub-question)
Q1: <claim> [n] [n]  (confidence: strong)
   - supporting detail …
Q2: …

### Conflicts
- <claim A> [n] vs <claim B> [m]: resolution …

### Ranked options (if decision question)
1. <option> — evidence [n], trade-offs, confidence
2. …
Winner: <X> because …

### Sources
[n] <title> — <url>  (date, tier)
```

Before finishing, verify every sub-question from round 1 is addressed.
