# Task 508: Clean-room brain_turn v2 relay client over brain-viewer API v2

**File:** `tasks/qa/508-clean-room-brain-turn-v2-relay-client.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-27T06:23:19Z
**Started:** 2026-12-27T05:17:34Z
**Estimate:** 4h
**Deadline:** 2026-12-28

## Goal

Add a clean-room `brain_turn` v2 relay client that, when cognitive mode is `relay`, routes one turn through the loopback brain-viewer API v2 and returns executable Hands XML only after provenance-gated export.

## Manager's Notes

- Brainstorm: not required — Task 508 executes the Option O1 clean-room relay_v2 client already selected in the epic 7-seat brainstorm.
- Selected Option `O1`.
- Decisions:
  - `D1`: Add cognitive mode `relay` beside `manual` and `automatic`. Precedence stays `COGNITIVE_MODE` env, then `<project>/.opencode/cognitive-mode.json`, then `(None, "unset")`. Invalid env or malformed config still fails closed to `manual`.
  - `D2`: Implement a clean-room `mcp-brain-bridge/relay_v2.py` with zero LiteLLM, JEV, or legacy JSONL imports. Network and clocks are injectable.
  - `D3`: Talk only to loopback brain-viewer API v2: resolve, prompt with `sender=hands`, SSE `GET /api/events?session_id=...`, authoritative turn poll, and `POST .../relay/export`.
  - `D4`: Return executable `xml_blocks` only after `/relay/export` HTTP 200. Export `409` withholds XML as `RELAY_APPROVAL_REQUIRED`. Export `403` withholds XML as `RELAY_EXPORT_FORBIDDEN`. Raw text is still persisted.
  - `D5`: Keep `.opencode/cognitive-mode.json` at `manual`. Do not modify `brain-viewer/`, harnesses, agents, prompts, or systemd units. Do not restart services.
- Failure modes:
  - `F-M1`: Non-loopback URL, embedded credentials, or non-HTTP scheme fails closed as `RELAY_NON_LOOPBACK_URL`.
  - `F-M2`: Missing token, symlink token file, or group/world-readable token file fails closed as `RELAY_TOKEN_MISSING` or `RELAY_TOKEN_PERMISSIONS`.
  - `F-M3`: Unbound project returns `RELAY_PROJECT_UNBOUND`. Busy session or prompt `409` returns `RELAY_SESSION_BUSY`.
  - `F-M4`: Auth `401` is `RELAY_AUTH_FAILED`. Forbidden `403` is `RELAY_FORBIDDEN`. Turn error or cancel maps to `RELAY_TURN_ERROR` or `RELAY_TURN_CANCELLED`.
  - `F-M5`: Fast-turn, post-subscribe, and mid-stream SSE drop races recover through authoritative turn polling. Timeout returns `RELAY_TIMEOUT` and does not call `/cancel`.
  - `F-M6`: Bearer token never appears in the returned dict or error text.
  - `F-M7`: Ambient `HTTP_PROXY` must not intercept loopback traffic because the owned client sets `trust_env=False`.
- Stack-skill skip: root `/home/mohammad/cognitive-lead-hq`; markers scanned: `mcp-brain-bridge/pyproject.toml`, `pyproject.toml`, `package.json`; matched stack skills: none (`mcp-brain-bridge` is FastMCP + stdlib/`httpx`, not FastAPI); loaded `python-fastapi` for Python discipline only.
- Hard scope: do not modify `.opencode/cognitive-mode.json`, `brain-viewer/`, `harnesses/`, `agents/`, `system-prompt*.md`, `prompts/`, `scripts/web-shell-proxy.py`, or files under `~/.config/systemd/` or `~/.config/opencode/`.
- ZAC: no `git add`, `git commit`, `git checkout`, or `git push`.

## Local TODOs

### Phase 1: Task File Creation, Scheduling, Claiming & Core Relay Module

- [x] Step 1: Create this task file, schedule it, and claim it into `tasks/in-progress/`.
- [x] Step 2: Write RED preflight and relay tests, then record the expected failures.
- [x] Step 3: Add `relay` to `COGNITIVE_MODES` in `mcp-brain-bridge/preflight.py`.
- [x] Step 4: Create clean-room `mcp-brain-bridge/relay_v2.py`.

### Phase 2: Minimal Server Dispatch Wiring & GREEN Test Verification

- [x] Step 5: Wire the relay dispatch into `mcp-brain-bridge/server.py` and compile the touched modules.
- [x] Step 6: Run GREEN relay tests and the named regression suites.

### Phase 3: Living Folder Docs, CHANGELOG, Lint & QA Handoff

- [x] Step 7: Sync `mcp-brain-bridge/README.md`, `mcp-brain-bridge/DECISIONS.md`, `docs/brain-bridge.md`, and `CHANGELOG.md`, then run docs-sync.
- [x] Step 8: Re-run final verification, check acceptance boxes, and lint the task file.
- [x] QA Round 1 hotfix (F1-F3, M1): streaming SSE errors are read before classify, ping heartbeats re-poll silent cancels, malformed loopback URLs and omitted `turn_id` fail closed, and the missing oracles are covered.

## Acceptance Criteria

- [x] `COGNITIVE_MODES` includes `relay`, and `resolve_cognitive_mode` keeps env-over-config precedence with fail-closed `manual`.
- [x] `relay_v2.py` validates loopback URLs, loads a `0600` non-symlink token, parses SSE, and composes a prompt without legacy bundle spam.
- [x] `brain_turn` in `relay` mode calls brain-viewer API v2 and returns `XML_EXTRACTED` only after `/relay/export` succeeds.
- [x] Unapproved implementation or closure XML returns `REPORT`, empty `xml_blocks`, `RELAY_APPROVAL_REQUIRED`, and preserved raw output.
- [x] Fast-turn, post-subscribe, SSE-drop, busy, auth, forbidden, timeout, and secret-redaction cases are covered by tests.
- [x] Live brain-viewer integration proves discovery export, approval gating, same-project busy handling, and two-project isolation.
- [x] Legacy LiteLLM, JEV, and JSONL transcript paths stay unchanged for `automatic` mode.
- [x] Living docs, ADR-019, and `CHANGELOG.md` describe relay mode, and `scripts/check_docs_sync.py` exits 0.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_preflight.py tests/test_brain_relay_v2.py -k "relay" -q
- **Expected result:** RED before implementation; GREEN after implementation.
- **Actual result (RED):** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_preflight.py tests/test_brain_relay_v2.py -k "relay" -q` exited 2. Collection failed with `ModuleNotFoundError: No module named 'relay_v2'`. Raw diagnostic rerun of the same pytest command also exited 2. Separate raw run `mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_preflight.py -k "relay" -q` exited 1: `test_resolve_cognitive_mode_relay_config_and_env` failed because config mode `relay` resolved to `("manual", "fallback:invalid-config")`.
- **Exit code (RED):** 2
- **Test command (GREEN attempt):** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_preflight.py tests/test_brain_relay_v2.py -q`
- **Expected result:** all relay and preflight tests pass.
- **Actual result:** RTK exited 1. `35 passed, 1 failed`. The failing test is `test_relay_v2_live_brain_viewer_integration_and_concurrency`: after cookie `Approved`, the next `IMPLEMENT-TURN` returned `REPORT` with `RELAY_APPROVAL_REQUIRED` instead of `XML_EXTRACTED`. Raw diagnostic rerun of that test also failed on the same assertion.
- **Exit code (GREEN attempt):** 1
- **Blocker:** `verify_export_provenance` in `brain-viewer/relay.py` requires the latest preceding user turn to be Manager `approved`. Relay `brain_turn` stores `sender=hands` immediately before the assistant XML, so export stays `409`. Task 508 forbids editing `brain-viewer/`.
- **Path 2 compile:** `python3 -m py_compile mcp-brain-bridge/preflight.py mcp-brain-bridge/relay_v2.py mcp-brain-bridge/server.py tests/test_brain_preflight.py tests/test_brain_relay_v2.py` exited 0.
- **Path 2 relay suite:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_preflight.py tests/test_brain_relay_v2.py -q` exited 0. `36 passed, 1 warning in 6.01s`.
- **Path 2 regression:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_bridge.py tests/test_stage_prompts.py tests/test_brain_viewer.py -q` exited 0. `426 passed, 1 warning in 24.93s`.
- **Docs sync:** `python3 scripts/check_docs_sync.py` printed `docs-sync: OK` and exited 0.
- **Final suite:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_preflight.py tests/test_brain_relay_v2.py tests/test_brain_bridge.py tests/test_stage_prompts.py tests/test_brain_viewer.py -q` exited 0. `462 passed, 1 warning in 25.68s`.
- **Git scope:** `git diff --cached --name-only` was empty. `git status --short` showed only Task 508 bridge, test, and doc files plus the untracked task lane. `brain-viewer/` and `.opencode/cognitive-mode.json` had no diff.
- **QA Round 1 RED command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_relay_v2.py -q`
- **Expected result:** F1, F2, and F3 fail on the current relay client before the hotfix.
- **Actual result (RED):** RTK exited 1. `3 failed, 5 passed, 1 warning in 11.05s`. Failed tests: `test_relay_v2_streaming_sse_error_reads_body_before_classify`, `test_relay_v2_ping_heartbeat_detects_silent_cancel`, `test_relay_v2_malformed_loopback_url_and_missing_turn_id`. Raw diagnostic rerun exited 1 with the same three failures. Streaming `401` raised `httpx.ResponseNotRead` from `_extract_error_detail` because `.text` was read before `resp.read()`. The ping-cancel test advanced the injected clock to the `2.0` deadline because later `ping` frames did not re-poll. `http://[::1` raised uncaught `ValueError: Invalid IPv6 URL` instead of `RELAY_NON_LOOPBACK_URL`. The M1 human-gate, missing-project-root, failsafe, and held-turn oracles were already green and stay as regression coverage.
- **Exit code (QA Round 1 RED):** 1
- **QA Round 1 compile:** `python3 -m py_compile mcp-brain-bridge/preflight.py mcp-brain-bridge/relay_v2.py mcp-brain-bridge/server.py tests/test_brain_preflight.py tests/test_brain_relay_v2.py` exited 0.
- **QA Round 1 GREEN:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_preflight.py tests/test_brain_relay_v2.py -q` exited 0. `40 passed, 1 warning in 6.62s`.
- **QA Round 1 regression:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_bridge.py tests/test_stage_prompts.py tests/test_brain_viewer.py -q` exited 0. `426 passed, 1 warning in 27.34s`.
- **QA Round 1 docs sync:** `python3 scripts/check_docs_sync.py` printed `docs-sync: OK` and exited 0.
- **QA Round 1 git scope:** `git diff --cached --name-only` listed only Task 508 files: `CHANGELOG.md`, `docs/brain-bridge.md`, `mcp-brain-bridge/DECISIONS.md`, `mcp-brain-bridge/README.md`, `mcp-brain-bridge/preflight.py`, `mcp-brain-bridge/relay_v2.py`, `mcp-brain-bridge/server.py`, `tasks/qa/508-clean-room-brain-turn-v2-relay-client.md`, `tests/test_brain_preflight.py`, `tests/test_brain_relay_v2.py`. `lint_task_file` passed. `.opencode/cognitive-mode.json` remains `manual`.

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Stack-skill fallback skip recorded in Manager's Notes
- [x] `.opencode/cognitive-mode.json` remains `manual`
- [x] No systemd restart and no edits under the forbidden paths

## Risk & Rollback

- **Risk:** A relay client that trusts ambient proxies, leaks the Bearer token, or returns XML before export approval can expose the loopback Brain chat or execute unapproved Hands XML.
- **Rollback plan:** Remove `relay_v2.py`, restore `COGNITIVE_MODES` to `manual` and `automatic`, drop the server dispatch branch, and delete the new tests and docs. The live `mcp-brain.service` copy is not restarted by this task.

---

## Execution Log & Reasoning

- Validation: read `AGENTS.md`, `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, `docs/conventions.md`, and `.opencode/memory/index.md`. Loaded kanban-lifecycle, code-search, testing-verification, governance, python-fastapi, and project-memory. No rule violation. `.opencode/cognitive-mode.json` remains `manual`.
- Assumption A1: Planner `schedule_tasks` accepts `assignments`, not `spec`. Called `assignments="508:4h:2026-12-28"`. Planner wrote Estimate `4h` and Deadline `2026-12-28`.
- Assumption A2: `claim_next` moved the file to `tasks/in-progress/` but left `**File:**` on the backlog path and `**Status:** backlog`. Corrected both headers by hand. `**Started:** 2026-12-27T05:17:34Z` was stamped by the claim and was not edited.
- Call-site check: `COGNITIVE_MODES` and `resolve_cognitive_mode` live in `mcp-brain-bridge/preflight.py`. `server.py` imports the resolver as `_resolve_cognitive_mode`. Relay dispatch must sit immediately after the manual lock return so LiteLLM, JEV, and JSONL stay untouched.
- Brain-viewer contract: session SSE is `GET /api/events?session_id=`. Resolve, prompt `202`, turn inspect, and `/relay/export` match the supplied client. Discovery XML exports without approval. Implementation XML requires a prior Manager `Approved` cookie message.
- RED: relay tests were written before `relay_v2.py` and before `relay` entered `COGNITIVE_MODES`. The combined RTK command failed at collection because `relay_v2` was absent. The preflight relay test failed because unknown config mode `relay` failed closed to `manual`.
- Step 3: `COGNITIVE_MODES` is now `("manual", "automatic", "relay")`. Env still overrides config, and invalid inputs still fail closed to `manual`.
- Step 4: Added clean-room `mcp-brain-bridge/relay_v2.py`. `history_key` accepts both the `ValidatedRequest` method and a test-double string, because the live preflight object exposes a method.
- Step 5: `server.py` imports `run_relay_turn` and returns it when the resolved mode is `relay`, immediately after the manual lock. LiteLLM, JEV, and JSONL paths stay below that return. `py_compile` exited 0.
- GREEN repairs inside Task 508 tests: compose cap raised so the truncation marker can appear; busy cases use distinct temp dirs; session create expects HTTP 201; artifact reads join the project root because `output_address` is project-relative.
- Blocker B1: live implementation export cannot succeed after a Hands prompt. `brain-viewer/relay.py` `verify_export_provenance` requires the latest preceding user turn to be Manager `approved`. A relay `brain_turn` always stores a `sender=hands` user message immediately before the assistant XML, so `/relay/export` stays `409` even after a cookie `Approved`. Control check: the same XML exports only when the assistant message directly follows a Manager `Approved` user turn. Task 508 forbids editing `brain-viewer/`. Halted before docs and QA.
- Manager stop: stop here and generate a report for the Brain. No further implementation, docs, or QA transition until the Brain resolves B1.
- Path 2 resolution: keep `brain-viewer/relay.py` provenance unchanged. The live test now exports hotfix XML from a Hands turn, proves implementation export only on the Manager `Approved` turn whose fake reply emits `<hands_implementation_task>`, and proves a later Hands `IMPLEMENT-TURN` still returns `RELAY_APPROVAL_REQUIRED`. `preflight.py`, `relay_v2.py`, and `server.py` were left intact for this resume.
- Docs: README relay section, ADR-019, `docs/brain-bridge.md` relay note, and the Unreleased changelog bullet were updated. `check_docs_sync.py` exited 0. The blocker report stays out of the QA file list.
- QA Round 1 hotfix: F1 reads unread SSE error streams before `.json()` or `.text`, so a streaming `401` returns `RELAY_AUTH_FAILED` and a streaming `500` falls back to turn polling. F2 re-polls `GET /turns/{turn_id}` on every SSE `ping`, so a silent `cancelled` is observed before the deadline. F3 wraps `urlsplit` and port parsing, rejects ports outside 1..65535, and keeps userinfo out of the error text. An omitted `/prompt` `turn_id` now returns `RELAY_PROTOCOL_ERROR`. M1 added human-gate, missing-project-root, QA failsafe, and held-turn oracles. Docs were left unchanged because the diagnostic codes already existed. `brain-viewer/`, cognitive mode, harnesses, agents, and prompts were not touched.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 5165fbb..4b682dd 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 508 — Clean-room brain_turn v2 relay client (2026-12-27):** added cognitive mode `relay` and `mcp-brain-bridge/relay_v2.py`, a loopback-only client for brain-viewer API v2. Relay turns authenticate with a `0600` Bearer token, wait on `/api/events?session_id=...` with turn-poll fallback, and return executable Hands XML only after provenance-gated `/relay/export`. Discovery and hotfix XML may export from a Hands turn. Implementation and closure XML export only directly after the Manager approval turn; a later Hands prompt stays `RELAY_APPROVAL_REQUIRED`. The live viewer gate and `.opencode/cognitive-mode.json` `manual` default were left unchanged.
+
 - **Task 507 — Brain viewer API v2 auth, CSRF, and relay inbox (2026-12-26):** hardened Brain ACP Chat with same-origin cookie CSRF, loopback-only Bearer tokens (`bv_tok_`, scopes `read`/`chat`/`relay`), `--create-token` CLI bootstrap, schema v2 SQLite binding (`project_root` 1-to-1, `sender`/`gate_state`/`xml_count`, `api_tokens`, `relay_turns`, `relay_handoffs`), pure stdlib `gate_classifier.py` plus provenance-locked `relay.py` inbox export under gitignored `tasks/.relay/inbox`, API v2 routes (`/api/tokens`, `/api/projects`, `/api/projects/resolve`, turn/message inspect, `/relay`, `/relay/export`, `/relay/ack`), and a `?v=18` Project & Relay strip with `.btn-relay-export`. Implementation export requires Manager `approved`. Closure export requires `PO_REVIEW_PENDING` then Manager `Approved for closure` or `Close task` after the latest preceding Hands XML. QA hotfix: Host-without-port CSRF uses the Origin default port, archived binds skip the active-root uniqueness check, slug-only PATCH validates `project_slug`, expired-cookie logout returns `200`, cancelled turns persist `cancelled`, and every relay popover close wipes the minted token. Updated `DESIGN.md` 4-State UI Matrix, `brain-viewer/{README,DECISIONS}.md` (`ADR-020`), and `docs/brain-viewer.md`.

 - **Task 506 — Icon-first buttons and Chrome-installable PWA (2026-12-25):** updated `DESIGN.md` with `bootstrap-icons@1.11.3` pinned CDN CSS + verified SHA-384 SRI, `.btn-icon-only`/`.clws-icon-btn` accessibility contracts, Graphite Desk app icons, and 4-State UI Matrix. Added pure-stdlib `brain-viewer/pwa_icons.py` and public `GET`-only `/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, `/icon-maskable-512.png` routes on both `brain-viewer/server.py` (with `manifest-src 'self'` and `cdn.jsdelivr.net` in `font-src`, `?v=17`) and `scripts/web-shell-proxy.py` (keeping `/`, `/sw.js`, `/ws`, `/token`, `/api/tmux/*` Basic-Auth-locked `401`). Upgraded `scripts/web-shell.sh` (`SIDEBAR=1` HTTP manifest / `SIDEBAR=0` upgraded `192`/`512`/`maskable` `data:` fallback + `bootstrap-icons@1.11.3` SRI), converted chrome buttons across both apps to `bi-*` + `.sr-only`/`.clws-sr-only` icon controls, and wired `#btn-install-app` / `#web-shell-install-app` (`beforeinstallprompt` / `appinstalled`). Zero offline caching added to `sw.js`, zero vendored third-party assets.
diff --git a/docs/brain-bridge.md b/docs/brain-bridge.md
index ab170a5..bac072e 100644
--- a/docs/brain-bridge.md
+++ b/docs/brain-bridge.md
@@ -19,8 +19,9 @@ only; no copy-paste relay instructions` for a bridge turn, `MODE: MANUAL
    posture; they do not enable the bridge. The code-backed switch in
    `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` override) decides the
    topology: `manual` returns `MODE_LOCKED_MANUAL` with no provider call,
-   while `automatic` keeps the bridge path. External courier sessions use
-   `system-prompt.manual.md`; bridge sessions use `system-prompt.md`.
+   `automatic` keeps the LiteLLM bridge path, and `relay` routes
+   `brain_turn` through the loopback brain-viewer API v2. External courier
+   sessions use `system-prompt.manual.md`; bridge sessions use `system-prompt.md`.
 2. **The bridge loads the system prompt** from the global install
    (`~/.config/opencode/system-prompt.md`, override via
    `BRAIN_SYSTEM_PROMPT`) and sends system + history + new prompt
@@ -135,7 +136,12 @@ repo-root `.env`). Real process env wins; blank counts as unset. See
 | `BRAIN_SYSTEM_PROMPT`           | `~/.config/opencode/system-prompt.md`                                                                                                                |
 | `BRAIN_SESSIONS_ROOT`           | `~/.config/opencode/brain-sessions`                                                                                                                  |
 | `OPENCODE_SESSION_ID`           | _(ambient, set by OpenCode V2)_ — auto-binds the turn to the active session when `session_id` is omitted; explicit `session_id` always wins          |
-| `COGNITIVE_MODE`                | unset — falls back to `<project_root>/.opencode/cognitive-mode.json`; `manual` or `automatic` override the file; invalid values and malformed config fail safe to `manual` |
+| `COGNITIVE_MODE`                | unset — falls back to `<project_root>/.opencode/cognitive-mode.json`; `manual`, `automatic`, or `relay` override the file; invalid values and malformed config fail safe to `manual` |
+| `BRAIN_VIEWER_URL`              | `http://127.0.0.1:8110` — relay mode only; loopback hosts only |
+| `BRAIN_VIEWER_TOKEN`            | unset — relay Bearer token; overrides the token file when set |
+| `BRAIN_VIEWER_TOKEN_FILE`       | `~/.config/opencode/brain-viewer-relay.token` — must be a non-symlink `0600` file |
+| `BRAIN_RELAY_TIMEOUT_S`         | `900` — relay wait bound; timeout does not cancel the live Brain turn |
+| `BRAIN_RELAY_MAX_PROMPT_CHARS`  | `400000` — relay prompt cap after the user prompt |
 | `DECISION_MODEL`                | _(falls back to `BRAIN_MODEL` default)_                                                                                                              |
 | `DECISION_TEMPERATURE`          | `1.0`                                                                                                                                                |
 | `BRAIN_RISK_ROUTING_ENABLED`    | `true` (routing ON; set a falsy value to disable)                                                                                                    |
@@ -162,6 +168,10 @@ repo-root `.env`). Real process env wins; blank counts as unset. See
 | `BRAIN_HTTP_READ_TIMEOUT`       | `600` code default; deployed `960` — provider read timeout for one LiteLLM call                                                                      |
 | `BRAIN_OVERALL_DEADLINE_S`      | retired — the bridge does not retry, so no outer deadline exists                                                                                     |

+## Relay mode
+
+Set `mode` to `relay` in the project cognitive-mode file, or set `COGNITIVE_MODE=relay`. The bridge then calls brain-viewer on loopback instead of LiteLLM. Mint the token with `uv run python brain-viewer/server.py --create-token brain-bridge-v2 --token-scopes read,chat,relay --out-file ~/.config/opencode/brain-viewer-relay.token` and keep that file mode `0600`. Discovery and hotfix XML may export from a Hands turn. Implementation and closure XML export only directly after the Manager approval turn in Brain ACP Chat. A later Hands prompt does not unlock that gate. After a deploy, sync the updated bridge into the `mcp-brain.service` install and restart that unit only when the Manager orders the cutover.
+
 The deployed Brain uses `http://127.0.0.1:8081/go/resp` with
 `responses`, `muse-spark-1.3-contributor` as the default and T0 model,
 `gpt-6-luna` for T1/T2, and `BRAIN_REASONING_EFFORT=max`. Stage routing is
diff --git a/mcp-brain-bridge/DECISIONS.md b/mcp-brain-bridge/DECISIONS.md
index a59c4ae..9801793 100644
--- a/mcp-brain-bridge/DECISIONS.md
+++ b/mcp-brain-bridge/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: mcp-brain-bridge

+## [2026-12-27] ADR-019: Clean-Room brain_turn v2 Relay Mode over Brain Viewer API v2
+
+- **Context:** automatic `brain_turn` still spoke LiteLLM and a legacy JSONL transcript, while Brain ACP Chat already exposes loopback API v2, SSE, and provenance-gated inbox export. A relay client had to reuse that live chat without importing LiteLLM, JEV, or the old transcript path, and without changing the viewer gate.
+- **Decision:** add cognitive mode `relay` beside `manual` and `automatic`. `mcp-brain-bridge/relay_v2.py` is a clean-room client: loopback-only URL, `0600` non-symlink token, injectable HTTP client and clocks, SSE at `/api/events?session_id=...` with authoritative turn polling, and executable `xml_blocks` only after `POST /relay/export` returns HTTP 200. Path 2 keeps `brain-viewer/relay.py` provenance unchanged: discovery and hotfix XML may export from a Hands turn; implementation and closure XML export only directly after the Manager approval turn, and a later Hands prompt stays `RELAY_APPROVAL_REQUIRED`.
+- **Consequences:** `manual` still returns `MODE_LOCKED_MANUAL`. `automatic` keeps the LiteLLM path. Relay turns persist raw output under the project session artifacts and never write `transcript.jsonl`. Operators must mint a `read,chat,relay` token and point `BRAIN_VIEWER_URL` at loopback before enabling `relay`. The deployed `mcp-brain.service` copy is not restarted by this change.
+- **Rollback:** remove `relay_v2.py`, restore `COGNITIVE_MODES` to `manual` and `automatic`, drop the relay dispatch in `server.py`, and delete the relay tests and docs. Viewer provenance needs no rollback because it was not modified.
+
 ## [2026-12-03] ADR-017: Live JEV routing wired opt-in behind the pure resolver

 - **Context:** the shadow adapter records agreement only and never routes. The Manager ordered a real live JEV path. OpenRouter exposes JEV as a typed decision model (`typesafe/jev-1.14`) on the Decisions API, and `jev-router` as a model/effort router. Live routing adds latency, cost, and a new failure mode, so it cannot be unconditional.
diff --git a/mcp-brain-bridge/README.md b/mcp-brain-bridge/README.md
index 5b12be0..4df8bea 100644
--- a/mcp-brain-bridge/README.md
+++ b/mcp-brain-bridge/README.md
@@ -9,7 +9,8 @@ Brain Bridge MCP daemon: single-tool (`brain_turn`) automation path for planning
 - `server.py` — MCP daemon entrypoint exposing `brain_turn` (only automation path).
 - `parse_brain_output.py` — Shared deterministic Hands helper for inspecting and validating one persisted artifact without executing its XML.
 - `capability.py` — Capability preflight mapping required tools to AVAILABLE/UNAVAILABLE.
-- `preflight.py` — Request validation (project_root must hold `tasks/`, memory binding).
+- `preflight.py` — Request validation (project_root must hold `tasks/`, memory binding) and cognitive-mode resolution (`manual`, `automatic`, `relay`).
+- `relay_v2.py` — Clean-room `brain_turn` v2 client. When mode is `relay`, it talks only to the loopback brain-viewer API v2 and returns executable Hands XML only after provenance-gated `/relay/export`.
 - `loop_guard.py` — Diff-hash spin guard (same hash 3x stops autopilot fix loop).
 - `jev_adapter.py` — Default-off JEV shadow routing adapter (offline, advisory only; never changes live routing).
 - `jev_live.py` — Opt-in live JEV routing adapter (pure, transport-injected; `server.py` owns the network call and credential).
@@ -40,6 +41,17 @@ Brain Bridge MCP daemon: single-tool (`brain_turn`) automation path for planning
   returned on every failure path, and the credential is read only inside
   `server.py`, never logged.

+## Relay Mode (brain_turn v2)
+
+`mode: "relay"` in `<project>/.opencode/cognitive-mode.json`, or `COGNITIVE_MODE=relay`, routes `brain_turn` through `relay_v2.py` instead of the LiteLLM path. `manual` still locks the bridge. Invalid mode values still fail closed to `manual`.
+
+- `BRAIN_VIEWER_URL` defaults to `http://127.0.0.1:8110`. Only loopback hosts (`127.0.0.1`, `localhost`, `::1`) are accepted. Non-loopback URLs, embedded credentials, queries, and fragments fail closed as `RELAY_NON_LOOPBACK_URL`.
+- Bearer token precedence is `BRAIN_VIEWER_TOKEN`, then `BRAIN_VIEWER_TOKEN_FILE`, then `~/.config/opencode/brain-viewer-relay.token`. The file must be a non-symlink with mode `0600`. Mint with `uv run python brain-viewer/server.py --create-token brain-bridge-v2 --token-scopes read,chat,relay --out-file <path>`.
+- `BRAIN_RELAY_TIMEOUT_S` defaults to `900`. `BRAIN_RELAY_MAX_PROMPT_CHARS` defaults to `400000`. The owned HTTP client sets `trust_env=False` so ambient proxies cannot intercept loopback traffic.
+- The client resolves the bound session, submits the prompt with `sender=hands`, waits on `GET /api/events?session_id=...`, and falls back to `GET /api/sessions/{sid}/turns/{turn_id}` after a fast turn, a post-subscribe race, or an SSE drop. Timeout returns `RELAY_TIMEOUT` and does not call `/cancel`.
+- `/relay/export` provenance: `HANDS_DISCOVERY` and `HANDS_HOTFIX` may export from a `sender="hands"` turn. `HANDS_IMPLEMENTATION` and `HANDS_CLOSURE` export only when the assistant XML directly follows the Manager approval turn in Brain ACP Chat. A later `sender="hands"` prompt does not unlock that gate. Unapproved export withholds `xml_blocks`, returns `REPORT` with `RELAY_APPROVAL_REQUIRED`, and still persists the raw reply.
+- Post-deploy cutover: copy the updated bridge into the `mcp-brain.service` install, mint the `0600` token against the live brain-viewer database, and restart only when the Manager orders that cutover. This slice does not restart the unit.
+
 ## Transport: LiteLLM, No Retries

 Every turn goes through `litellm.responses(model="openai/<id>", api_base=BRAIN_API_BASE)`.
diff --git a/mcp-brain-bridge/preflight.py b/mcp-brain-bridge/preflight.py
index 3c5a1b8..4de32cd 100644
--- a/mcp-brain-bridge/preflight.py
+++ b/mcp-brain-bridge/preflight.py
@@ -211,10 +211,12 @@ def _check_required_tools(required_tools: object) -> tuple:
     return tuple(t.strip() for t in required_tools)


-#: The two supported cognitive modes. ``manual`` locks the Bridge transport
-#: and hands fenced prompts to the Manager; ``automatic`` keeps the
-#: headless ``brain_turn`` path. Anything else fails closed to ``manual``.
-COGNITIVE_MODES = ("manual", "automatic")
+#: The three supported cognitive modes. ``manual`` locks the Bridge transport
+#: and hands fenced prompts to the Manager; ``automatic`` keeps the legacy
+#: direct LiteLLM ``brain_turn`` path; ``relay`` routes ``brain_turn`` v2
+#: through the live loopback ``brain-viewer`` API v2 and SSE stream.
+#: Anything else fails closed to ``manual``.
+COGNITIVE_MODES = ("manual", "automatic", "relay")


 def resolve_cognitive_mode(
diff --git a/mcp-brain-bridge/relay_v2.py b/mcp-brain-bridge/relay_v2.py
new file mode 100644
index 0000000..8c49f23
--- /dev/null
+++ b/mcp-brain-bridge/relay_v2.py
@@ -0,0 +1,1061 @@
+"""Clean-room brain_turn v2 relay client over brain-viewer API v2.
+
+Routes ``brain_turn`` when ``mode == "relay"`` directly to the live loopback
+``brain-viewer`` daemon (default ``http://127.0.0.1:8110``) using Bearer
+token authentication, SSE streaming at ``GET /api/events?session_id=...``,
+authoritative turn polling at ``GET /api/sessions/{sid}/turns/{turn_id}``,
+and server-side provenance-gated handoff export at
+``POST /api/sessions/{sid}/relay/export``.
+
+This module is intentionally decoupled from legacy LiteLLM, JEV routing,
+Responses API replay, and JSONL conversation transcripts. All network and
+time primitives are injectable for offline deterministic testing.
+"""
+
+from __future__ import annotations
+
+from dataclasses import dataclass
+import json
+import os
+from pathlib import Path
+import stat
+import time
+from typing import Any, Callable, Iterable, Iterator, Mapping, Optional
+from urllib.parse import urlsplit
+
+import httpx
+
+DEFAULT_BRAIN_VIEWER_URL = "http://127.0.0.1:8110"
+DEFAULT_RELAY_TIMEOUT_S = 900.0
+DEFAULT_RELAY_MAX_PROMPT_CHARS = 400_000
+LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
+SSE_READ_TIMEOUT_CAP_S = 25.0
+POLL_BACKOFF_INITIAL_S = 0.5
+POLL_BACKOFF_MAX_S = 2.0
+TERMINAL_TURN_STATUSES = frozenset({"done", "cancelled", "error"})
+
+
+class RelayConfigError(RuntimeError):
+    """Raised when relay configuration fails closed before network I/O."""
+
+    def __init__(self, code: str, message: str) -> None:
+        super().__init__(message)
+        self.code = code
+        self.message = message
+
+
+@dataclass(frozen=True)
+class RelayConfig:
+    """Validated loopback configuration for one brain_turn v2 relay call."""
+
+    base_url: str
+    token: str
+    token_source: str
+    timeout_s: float
+    max_prompt_chars: int
+
+
+def _default_token_path() -> Path:
+    """Return the default 0600 token path under the current user's config dir."""
+    return Path.home() / ".config" / "opencode" / "brain-viewer-relay.token"
+
+
+def validate_loopback_base_url(raw_url: str) -> str:
+    """Validate that the brain-viewer URL points strictly to local loopback.
+
+    Refuses non-loopback hosts, malformed ports/IPv6 brackets, embedded
+    credentials, non-HTTP(S) schemes, query strings, or fragments so
+    Bearer secrets can never leave localhost or leak via error messages.
+    """
+    cleaned = (raw_url or "").strip().rstrip("/")
+    if not cleaned:
+        cleaned = DEFAULT_BRAIN_VIEWER_URL
+    try:
+        parsed = urlsplit(cleaned)
+        host = (parsed.hostname or "").lower()
+        port = parsed.port
+    except ValueError as exc:
+        raise RelayConfigError(
+            "RELAY_NON_LOOPBACK_URL",
+            "BRAIN_VIEWER_URL is malformed; expected a direct loopback http(s) origin.",
+        ) from exc
+    bad_port = port is not None and not (1 <= port <= 65535)
+    if (
+        parsed.scheme not in {"http", "https"}
+        or parsed.username is not None
+        or parsed.password is not None
+        or host not in LOOPBACK_HOSTS
+        or bad_port
+        or parsed.query
+        or parsed.fragment
+    ):
+        safe_desc = f"{parsed.scheme or '<no-scheme>'}://{host or '<no-host>'}"
+        raise RelayConfigError(
+            "RELAY_NON_LOOPBACK_URL",
+            (
+                "BRAIN_VIEWER_URL must be a direct loopback http(s) origin "
+                f"(127.0.0.1, localhost, or ::1); refused: {safe_desc}"
+            ),
+        )
+    return cleaned
+
+
+def load_relay_token(env: Mapping[str, str]) -> tuple[str, str]:
+    """Resolve the Bearer token from env or a 0600 non-symlink file.
+
+    Precedence: ``BRAIN_VIEWER_TOKEN`` env var, then
+    ``BRAIN_VIEWER_TOKEN_FILE`` (or default
+    ``~/.config/opencode/brain-viewer-relay.token``). Fails closed on
+    missing files, symlinks, or group/world-readable POSIX modes.
+    """
+    raw_env = (env.get("BRAIN_VIEWER_TOKEN") or "").strip()
+    if raw_env:
+        return raw_env, "env:BRAIN_VIEWER_TOKEN"
+
+    raw_path = (env.get("BRAIN_VIEWER_TOKEN_FILE") or "").strip()
+    token_path = Path(raw_path).expanduser() if raw_path else _default_token_path()
+
+    # Refuse symlinks before stat/open so an attacker cannot redirect reads.
+    if token_path.is_symlink():
+        raise RelayConfigError(
+            "RELAY_TOKEN_PERMISSIONS",
+            f"Refusing symlink relay token file: {token_path}",
+        )
+    if not token_path.exists() or not token_path.is_file():
+        raise RelayConfigError(
+            "RELAY_TOKEN_MISSING",
+            (
+                f"Relay Bearer token file not found at {token_path}. Mint one with: "
+                "uv run python brain-viewer/server.py --create-token brain-bridge-v2 "
+                f"--token-scopes read,chat,relay --out-file {token_path}"
+            ),
+        )
+    try:
+        st = os.stat(token_path)
+    except OSError as exc:
+        raise RelayConfigError(
+            "RELAY_TOKEN_MISSING",
+            f"Unable to stat relay token file {token_path}: {exc}",
+        ) from exc
+
+    # Require owner-only access (no group or other read/write/exec bits).
+    if stat.S_IMODE(st.st_mode) & 0o077 != 0:
+        raise RelayConfigError(
+            "RELAY_TOKEN_PERMISSIONS",
+            (
+                f"Relay token file {token_path} has overly permissive mode "
+                f"{oct(stat.S_IMODE(st.st_mode))}; chmod 600 required."
+            ),
+        )
+
+    try:
+        secret = token_path.read_text(encoding="utf-8").strip()
+    except (OSError, UnicodeDecodeError) as exc:
+        raise RelayConfigError(
+            "RELAY_TOKEN_MISSING",
+            f"Unable to read relay token file {token_path}: {exc}",
+        ) from exc
+
+    if not secret:
+        raise RelayConfigError(
+            "RELAY_TOKEN_MISSING",
+            f"Relay token file {token_path} is empty.",
+        )
+    return secret, f"file:{token_path}"
+
+
+def _parse_positive_float(raw: Optional[str], default: float, env_name: str) -> float:
+    """Parse a positive finite float env var, failing closed on bad values."""
+    if raw is None or not str(raw).strip():
+        return default
+    try:
+        val = float(str(raw).strip())
+    except ValueError as exc:
+        raise RelayConfigError(
+            "RELAY_CONFIG_INVALID", f"{env_name} must be a positive number"
+        ) from exc
+    if not (val > 0.0) or val == float("inf"):
+        raise RelayConfigError(
+            "RELAY_CONFIG_INVALID", f"{env_name} must be a positive finite number"
+        )
+    return val
+
+
+def _parse_positive_int(raw: Optional[str], default: int, env_name: str) -> int:
+    """Parse a positive integer env var, failing closed on bad values."""
+    if raw is None or not str(raw).strip():
+        return default
+    try:
+        val = int(str(raw).strip())
+    except ValueError as exc:
+        raise RelayConfigError(
+            "RELAY_CONFIG_INVALID", f"{env_name} must be a positive integer"
+        ) from exc
+    if val <= 0:
+        raise RelayConfigError(
+            "RELAY_CONFIG_INVALID", f"{env_name} must be a positive integer"
+        )
+    return val
+
+
+def load_relay_config(env: Optional[Mapping[str, str]] = None) -> RelayConfig:
+    """Load and validate all relay v2 settings from environment and disk."""
+    environ = os.environ if env is None else env
+    base_url = validate_loopback_base_url(
+        environ.get("BRAIN_VIEWER_URL", DEFAULT_BRAIN_VIEWER_URL)
+    )
+    token, token_source = load_relay_token(environ)
+    timeout_s = _parse_positive_float(
+        environ.get("BRAIN_RELAY_TIMEOUT_S"),
+        DEFAULT_RELAY_TIMEOUT_S,
+        "BRAIN_RELAY_TIMEOUT_S",
+    )
+    max_prompt_chars = _parse_positive_int(
+        environ.get("BRAIN_RELAY_MAX_PROMPT_CHARS"),
+        DEFAULT_RELAY_MAX_PROMPT_CHARS,
+        "BRAIN_RELAY_MAX_PROMPT_CHARS",
+    )
+    return RelayConfig(
+        base_url=base_url,
+        token=token,
+        token_source=token_source,
+        timeout_s=timeout_s,
+        max_prompt_chars=max_prompt_chars,
+    )
+
+
+def iter_sse_events(lines: Iterable[str]) -> Iterator[tuple[str, str]]:
+    """Parse WHATWG text/event-stream lines into (event_name, data) pairs.
+
+    Comments (leading ':') are ignored, multi-line ``data:`` fields join
+    with ``\\n``, and blank lines dispatch each buffered event.
+    """
+    event_name = "message"
+    data_lines: list[str] = []
+    for raw_line in lines:
+        line = raw_line.rstrip("\r\n")
+        if not line:
+            if data_lines:
+                yield event_name, "\n".join(data_lines)
+            event_name = "message"
+            data_lines = []
+            continue
+        if line.startswith(":"):
+            continue
+        field, sep, value = line.partition(":")
+        if sep and value.startswith(" "):
+            value = value[1:]
+        if field == "event":
+            event_name = value or "message"
+        elif field == "data":
+            data_lines.append(value)
+    if data_lines:
+        yield event_name, "\n".join(data_lines)
+
+
+def _redact_secret(text: str, secret: Optional[str]) -> str:
+    """Ensure a raw Bearer token never leaks into diagnostics or output."""
+    if not secret or not text:
+        return text
+    return text.replace(secret, "[REDACTED_TOKEN]")
+
+
+def compose_relay_prompt(
+    *,
+    user_prompt: str,
+    project_root: str,
+    task_id: Optional[str],
+    include_bundle: bool,
+    include_diff: bool,
+    context_paths: Optional[list[str]],
+    max_prompt_chars: int,
+    task_candidate_fn: Callable[..., Optional[dict[str, Any]]],
+    diff_candidate_fn: Callable[..., Optional[dict[str, Any]]],
+    path_candidates_fn: Callable[..., list[dict[str, Any]]],
+    qa_like_fn: Callable[[object], bool],
+) -> tuple[str, dict[str, Any]]:
+    """Build the outbound Brain ACP Chat prompt without legacy bundle spam.
+
+    Priority order under ``max_prompt_chars``:
+    1. ``user_prompt`` (always preserved first)
+    2. Factual Git Diff (explicit ``include_diff=True`` or QA/review failsafe)
+    3. Explicitly requested ``context_paths``
+    4. Task working file (when ``include_bundle=True`` and ``task_id`` is set)
+    """
+    base_prompt = str(user_prompt or "")
+    candidates: list[dict[str, Any]] = []
+
+    # Priority 1: Factual Git Diff for QA/Review turns or explicit include_diff.
+    if task_id:
+        failsafe = (not include_diff) and bool(qa_like_fn(base_prompt))
+        if include_diff or failsafe:
+            diff_cand = diff_candidate_fn(task_id, project_root=project_root)
+            if diff_cand is not None:
+                candidates.append(
+                    {
+                        "slot": "failsafe" if failsafe else "diff",
+                        "path": str(diff_cand.get("path") or f"task-{task_id}-diff"),
+                        "text": str(diff_cand.get("text") or ""),
+                    }
+                )
+
+    # Priority 2: Server-injected explicit context_paths slices/files.
+    if context_paths:
+        try:
+            for pcand in path_candidates_fn(context_paths, project_root=project_root):
+                candidates.append(
+                    {
+                        "slot": "paths",
+                        "path": str(pcand.get("path") or "context"),
+                        "text": str(pcand.get("text") or ""),
+                    }
+                )
+        except OSError:
+            pass
+
+    # Priority 3: Task working file (stripped of diff) when include_bundle is True.
+    if include_bundle and task_id:
+        task_cand = task_candidate_fn(task_id, project_root=project_root)
+        if task_cand is not None:
+            marker_hint = f"[task-file {str(task_id).strip()}:"
+            if marker_hint not in base_prompt:
+                candidates.append(
+                    {
+                        "slot": "task",
+                        "path": str(task_cand.get("path") or f"task-{task_id}"),
+                        "text": str(task_cand.get("text") or ""),
+                    }
+                )
+
+    # Allocate remaining character budget after user_prompt.
+    remaining = max(max_prompt_chars - len(base_prompt), 0)
+    sections: list[str] = [base_prompt] if base_prompt else []
+    attachment_parts: list[dict[str, Any]] = []
+    attachments_truncated: list[str] = []
+    chars_used = 0
+
+    for cand in candidates:
+        body = cand["text"]
+        if not body:
+            continue
+        header = f"\n\n--- [{cand['slot']}] {cand['path']} ---\n"
+        needed = len(header) + len(body)
+        if needed <= remaining:
+            sections.append(header + body)
+            remaining -= needed
+            chars_used += needed
+            attachment_parts.append(
+                {"slot": cand["slot"], "path": cand["path"], "chars": len(body), "truncated": False}
+            )
+        elif remaining > len(header) + 64:
+            keep = remaining - len(header) - 64
+            clipped = (
+                body[:keep]
+                + f"\n[...truncated at {keep} chars for relay prompt cap...]"
+            )
+            sections.append(header + clipped)
+            used_here = len(header) + len(clipped)
+            remaining = max(remaining - used_here, 0)
+            chars_used += used_here
+            attachments_truncated.append(cand["path"])
+            attachment_parts.append(
+                {"slot": cand["slot"], "path": cand["path"], "chars": keep, "truncated": True}
+            )
+        else:
+            attachments_truncated.append(cand["path"])
+            attachment_parts.append(
+                {"slot": cand["slot"], "path": cand["path"], "chars": 0, "truncated": True}
+            )
+
+    composed = "".join(sections)
+    meta = {
+        "attachment_parts": attachment_parts,
+        "attachments_truncated": attachments_truncated,
+        "truncated_count": len(attachments_truncated),
+        "attachment_budget_chars": max(max_prompt_chars - len(base_prompt), 0),
+        "attachment_chars_used": chars_used,
+        "attachment_chars_remaining": remaining,
+        "budget_chars": len(composed),
+    }
+    return composed, meta
+
+
+def _extract_error_detail(resp: httpx.Response, secret: str) -> str:
+    """Extract a concise redacted error message from a JSON or text response."""
+    # Streaming responses (e.g. non-200 /api/events) must be read before
+    # accessing .json() or .text to avoid httpx.ResponseNotRead.
+    try:
+        if not getattr(resp, "is_stream_consumed", True):
+            resp.read()
+    except Exception:
+        pass
+    try:
+        payload = resp.json()
+        if isinstance(payload, dict) and payload.get("error"):
+            return _redact_secret(str(payload["error"]), secret)
+    except Exception:
+        pass
+    try:
+        snippet = (resp.text or "").strip()[:240]
+    except Exception:
+        snippet = ""
+    return _redact_secret(snippet or f"HTTP {resp.status_code}", secret)
+
+
+class RelayV2Client:
+    """Synchronous loopback HTTP + SSE client for brain-viewer API v2.
+
+    Uses ``trust_env=False`` and ``follow_redirects=False`` when owning the
+    ``httpx.Client`` so ambient proxy variables can never intercept loopback
+    traffic or attach forwarded headers that brain-viewer rejects with 403.
+    """
+
+    def __init__(
+        self,
+        config: RelayConfig,
+        *,
+        http_client: Optional[httpx.Client] = None,
+        monotonic_fn: Callable[[], float] = time.monotonic,
+        sleep_fn: Callable[[float], None] = time.sleep,
+    ) -> None:
+        self.config = config
+        self._monotonic = monotonic_fn
+        self._sleep = sleep_fn
+        self._owns_client = http_client is None
+        if http_client is None:
+            self._client = httpx.Client(
+                base_url=config.base_url,
+                headers={"Authorization": f"Bearer {config.token}"},
+                trust_env=False,
+                follow_redirects=False,
+                timeout=httpx.Timeout(connect=10.0, read=30.0, write=15.0, pool=10.0),
+            )
+        else:
+            self._client = http_client
+
+    def close(self) -> None:
+        """Close the underlying httpx.Client if owned by this instance."""
+        if self._owns_client:
+            self._client.close()
+
+    def __enter__(self) -> "RelayV2Client":
+        return self
+
+    def __exit__(self, *_exc: object) -> None:
+        self.close()
+
+    def _auth_headers(self, *, explicit: bool = False) -> dict[str, str]:
+        """Build per-request loopback Bearer headers (zero forwarded headers)."""
+        headers = {"Authorization": f"Bearer {self.config.token}"}
+        if explicit:
+            headers["X-Requested-With"] = "brain-viewer"
+        return headers
+
+    def _classify_http_error(
+        self, resp: httpx.Response, *, not_found_code: str = "RELAY_NOT_FOUND"
+    ) -> tuple[str, str]:
+        """Map non-2xx HTTP status codes to stable machine diagnostic codes."""
+        detail = _extract_error_detail(resp, self.config.token)
+        if resp.status_code == 401:
+            return "RELAY_AUTH_FAILED", f"brain-viewer authentication failed (401): {detail}"
+        if resp.status_code == 403:
+            return "RELAY_FORBIDDEN", f"brain-viewer rejected request (403): {detail}"
+        if resp.status_code == 404:
+            return not_found_code, detail
+        if resp.status_code == 409:
+            return "RELAY_SESSION_BUSY", f"brain-viewer session busy (409): {detail}"
+        if resp.status_code == 400:
+            return "RELAY_BAD_REQUEST", f"brain-viewer rejected payload (400): {detail}"
+        return (
+            "RELAY_HTTP_ERROR",
+            f"brain-viewer returned HTTP {resp.status_code}: {detail}",
+        )
+
+    def resolve_project(
+        self, project_root: str
+    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
+        """Resolve a bound Brain ACP Chat session for ``project_root``."""
+        try:
+            resp = self._client.get(
+                "/api/projects/resolve",
+                params={"project_root": project_root},
+                headers=self._auth_headers(),
+            )
+        except httpx.HTTPError as exc:
+            return None, (
+                "RELAY_CONNECTION_ERROR",
+                _redact_secret(
+                    f"Could not reach brain-viewer at {self.config.base_url}: {exc}",
+                    self.config.token,
+                ),
+            )
+        if resp.status_code != 200:
+            return None, self._classify_http_error(
+                resp, not_found_code="RELAY_PROJECT_UNBOUND"
+            )
+        try:
+            data = resp.json()
+        except ValueError:
+            return None, ("RELAY_PROTOCOL_ERROR", "Invalid JSON from /api/projects/resolve")
+        return data, None
+
+    def submit_prompt(
+        self, session_id: str, text: str
+    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
+        """Submit one Hands-originated prompt to the bound Brain ACP Chat."""
+        try:
+            resp = self._client.post(
+                f"/api/sessions/{session_id}/prompt",
+                json={"text": text, "sender": "hands"},
+                headers=self._auth_headers(),
+            )
+        except httpx.HTTPError as exc:
+            return None, (
+                "RELAY_CONNECTION_ERROR",
+                _redact_secret(f"Prompt submission failed: {exc}", self.config.token),
+            )
+        if resp.status_code != 202:
+            return None, self._classify_http_error(resp)
+        try:
+            data = resp.json()
+        except ValueError:
+            return None, ("RELAY_PROTOCOL_ERROR", "Invalid JSON from /prompt")
+        return data, None
+
+    def get_turn(
+        self, session_id: str, turn_id: str
+    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
+        """Fetch the authoritative persisted turn, message, and classification."""
+        try:
+            resp = self._client.get(
+                f"/api/sessions/{session_id}/turns/{turn_id}",
+                headers=self._auth_headers(),
+            )
+        except httpx.HTTPError as exc:
+            return None, (
+                "RELAY_CONNECTION_ERROR",
+                _redact_secret(f"Turn poll failed: {exc}", self.config.token),
+            )
+        if resp.status_code != 200:
+            return None, self._classify_http_error(resp)
+        try:
+            data = resp.json()
+        except ValueError:
+            return None, ("RELAY_PROTOCOL_ERROR", "Invalid JSON from /turns/{turn_id}")
+        return data, None
+
+    def wait_for_turn(
+        self, session_id: str, turn_id: str
+    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
+        """Wait for ``turn_id`` to reach a terminal status via SSE + poll fallback.
+
+        Eliminates fast-turn races by checking ``GET /turns/{turn_id}`` both
+        before opening SSE and immediately upon receiving the first post-subscribe
+        SSE frame (``event: ping``). Any SSE disconnect degrades seamlessly to
+        bounded exponential polling up to ``config.timeout_s``.
+        """
+        deadline = self._monotonic() + self.config.timeout_s
+
+        # Fast-turn check before opening an SSE stream.
+        initial, init_err = self.get_turn(session_id, turn_id)
+        if init_err is not None:
+            if init_err[0] in {"RELAY_AUTH_FAILED", "RELAY_FORBIDDEN", "RELAY_NOT_FOUND"}:
+                return None, init_err
+        elif initial and str((initial.get("turn") or {}).get("status") or "") in TERMINAL_TURN_STATUSES:
+            return initial, None
+
+        backoff = POLL_BACKOFF_INITIAL_S
+        while self._monotonic() < deadline:
+            remaining = deadline - self._monotonic()
+            if remaining <= 0.0:
+                break
+            read_timeout = min(SSE_READ_TIMEOUT_CAP_S, max(remaining, 0.1))
+            sse_timeout = httpx.Timeout(
+                connect=min(10.0, max(remaining, 0.1)),
+                read=read_timeout,
+                write=10.0,
+                pool=10.0,
+            )
+            try:
+                with self._client.stream(
+                    "GET",
+                    "/api/events",
+                    params={"session_id": session_id},
+                    headers=self._auth_headers(),
+                    timeout=sse_timeout,
+                ) as resp:
+                    if resp.status_code != 200:
+                        try:
+                            resp.read()
+                        except httpx.HTTPError:
+                            pass
+                        err = self._classify_http_error(resp)
+                        if err[0] in {"RELAY_AUTH_FAILED", "RELAY_FORBIDDEN", "RELAY_NOT_FOUND"}:
+                            return None, err
+                    else:
+                        checked_post_subscribe = False
+                        for event_name, raw_data in iter_sse_events(resp.iter_lines()):
+                            if self._monotonic() >= deadline:
+                                break
+                            # Re-poll on the first post-subscribe frame and on every
+                            # ping heartbeat so a silent cancel is never missed.
+                            if (not checked_post_subscribe) or event_name == "ping":
+                                checked_post_subscribe = True
+                                snap, snap_err = self.get_turn(session_id, turn_id)
+                                if snap_err is not None and snap_err[0] in {
+                                    "RELAY_AUTH_FAILED",
+                                    "RELAY_FORBIDDEN",
+                                    "RELAY_NOT_FOUND",
+                                }:
+                                    return None, snap_err
+                                if (
+                                    snap
+                                    and str((snap.get("turn") or {}).get("status") or "")
+                                    in TERMINAL_TURN_STATUSES
+                                ):
+                                    return snap, None
+
+                            if event_name in {"done", "turn_error"}:
+                                try:
+                                    payload = json.loads(raw_data)
+                                except ValueError:
+                                    payload = {}
+                                if isinstance(payload, dict) and payload.get("turn_id") == turn_id:
+                                    return self.get_turn(session_id, turn_id)
+            except httpx.HTTPError:
+                # Mid-stream drop or read timeout falls through to authoritative poll.
+                pass
+
+            polled, poll_err = self.get_turn(session_id, turn_id)
+            if poll_err is not None:
+                if poll_err[0] in {"RELAY_AUTH_FAILED", "RELAY_FORBIDDEN", "RELAY_NOT_FOUND"}:
+                    return None, poll_err
+            elif (
+                polled
+                and str((polled.get("turn") or {}).get("status") or "") in TERMINAL_TURN_STATUSES
+            ):
+                return polled, None
+
+            remaining_after = deadline - self._monotonic()
+            if remaining_after <= 0.0:
+                break
+            self._sleep(min(backoff, remaining_after))
+            backoff = min(backoff * 2.0, POLL_BACKOFF_MAX_S)
+
+        # Final authoritative check right at deadline before declaring timeout.
+        final_snap, _final_err = self.get_turn(session_id, turn_id)
+        if (
+            final_snap
+            and str((final_snap.get("turn") or {}).get("status") or "") in TERMINAL_TURN_STATUSES
+        ):
+            return final_snap, None
+        return None, (
+            "RELAY_TIMEOUT",
+            (
+                f"Timed out after {self.config.timeout_s:.1f}s waiting for "
+                f"turn {turn_id} on session {session_id}. The live Brain turn "
+                "was left running in Brain ACP Chat."
+            ),
+        )
+
+    def export_handoff(
+        self, session_id: str, message_id: str
+    ) -> tuple[Optional[dict[str, Any]], Optional[tuple[str, str]]]:
+        """Request server-side provenance verification and inbox export for XML."""
+        try:
+            resp = self._client.post(
+                f"/api/sessions/{session_id}/relay/export",
+                json={"message_id": message_id},
+                headers=self._auth_headers(explicit=True),
+            )
+        except httpx.HTTPError as exc:
+            return None, (
+                "RELAY_EXPORT_FAILED",
+                _redact_secret(f"Relay export request failed: {exc}", self.config.token),
+            )
+        if resp.status_code == 200:
+            try:
+                return resp.json(), None
+            except ValueError:
+                return None, ("RELAY_EXPORT_FAILED", "Invalid JSON from /relay/export")
+        detail = _extract_error_detail(resp, self.config.token)
+        if resp.status_code == 409:
+            return None, ("RELAY_APPROVAL_REQUIRED", detail)
+        if resp.status_code == 403:
+            return None, ("RELAY_EXPORT_FORBIDDEN", detail)
+        return None, ("RELAY_EXPORT_FAILED", f"Export failed (HTTP {resp.status_code}): {detail}")
+
+
+def _resolve_effective_project_root(
+    *,
+    pre_project_root: Optional[Path],
+    requested_root: Optional[str],
+    env: Mapping[str, str],
+) -> Optional[Path]:
+    """Resolve a canonical project directory holding tasks/ for relay lookup."""
+    candidates: list[Path] = []
+    if pre_project_root is not None:
+        candidates.append(Path(pre_project_root))
+    if requested_root and str(requested_root).strip():
+        candidates.append(Path(str(requested_root).strip()))
+    for key in ("BRAIN_PROJECT_ROOT", "BRAIN_WORKSPACE_ROOT"):
+        raw = (env.get(key) or "").strip()
+        if raw:
+            candidates.append(Path(raw))
+    for cand in candidates:
+        try:
+            resolved = cand.expanduser().resolve()
+        except OSError:
+            continue
+        if resolved.is_dir() and (resolved / "tasks").is_dir():
+            return resolved
+    return None
+
+
+def _error_report(
+    *,
+    code: str,
+    message: str,
+    mode_source: str,
+    relay_meta: Optional[dict[str, Any]] = None,
+    prompt_meta: Optional[dict[str, Any]] = None,
+) -> dict[str, Any]:
+    """Build a canonical brain_turn REPORT payload for any fail-closed path."""
+    pmeta = prompt_meta or {}
+    return {
+        "status": "REPORT",
+        "xml_blocks": [],
+        "output": f"[{code}] {message}",
+        "output_address": None,
+        "block_count": 0,
+        "diagnostics": {
+            "code": code,
+            "withheld_chars": 0,
+            "raw_bytes": 0,
+            "raw_persisted": False,
+        },
+        "model": "brain-viewer-relay",
+        "mode": "relay",
+        "mode_source": mode_source,
+        "relay": relay_meta or {},
+        "history_turns_dropped": 0,
+        "truncated_count": int(pmeta.get("truncated_count", 0)),
+        "attachments_truncated": list(pmeta.get("attachments_truncated", [])),
+        "attachment_parts": list(pmeta.get("attachment_parts", [])),
+        "attachment_budget_chars": int(pmeta.get("attachment_budget_chars", 0)),
+        "attachment_chars_used": int(pmeta.get("attachment_chars_used", 0)),
+        "attachment_chars_remaining": int(pmeta.get("attachment_chars_remaining", 0)),
+        "budget_chars": int(pmeta.get("budget_chars", 0)),
+        "retry_count": 0,
+        "prompt_cache_split": None,
+        "tool_calls": [],
+    }
+
+
+def run_relay_turn(
+    *,
+    user_prompt: str,
+    pre: Any,
+    requested_root: Optional[str],
+    mode_source: str,
+    include_bundle: bool,
+    include_diff: bool,
+    context_paths: Optional[list[str]],
+    stage: Optional[str],
+    task_candidate_fn: Callable[..., Optional[dict[str, Any]]],
+    diff_candidate_fn: Callable[..., Optional[dict[str, Any]]],
+    path_candidates_fn: Callable[..., list[dict[str, Any]]],
+    qa_like_fn: Callable[[object], bool],
+    persist_fn: Callable[..., Optional[str]],
+    shape_fn: Callable[[dict[str, Any]], None],
+    env: Optional[Mapping[str, str]] = None,
+    http_client: Optional[httpx.Client] = None,
+    monotonic_fn: Callable[[], float] = time.monotonic,
+    sleep_fn: Callable[[float], None] = time.sleep,
+    gmtime_fn: Callable[..., Any] = time.gmtime,
+) -> dict[str, Any]:
+    """Execute one clean-room brain_turn v2 round-trip over brain-viewer API v2.
+
+    Guarantees:
+    - Zero LiteLLM, JEV, or legacy JSONL transcript side effects.
+    - Raw provider reply persisted before oversized pointer shaping.
+    - Executable ``xml_blocks`` returned ONLY after ``/relay/export`` succeeds
+      with HTTP 200; any ``409`` approval block or ``403`` scope error withholds
+      ``xml_blocks`` and returns a structured ``REPORT`` with raw text preserved.
+    """
+    environ = os.environ if env is None else env
+    _ = stage  # Preserved in signature for future telemetry/routing hooks.
+
+    effective_root = _resolve_effective_project_root(
+        pre_project_root=getattr(pre, "project_root", None),
+        requested_root=requested_root,
+        env=environ,
+    )
+    if effective_root is None:
+        return _error_report(
+            code="RELAY_PROJECT_ROOT_REQUIRED",
+            message=(
+                "Relay mode requires an explicit project_root containing tasks/ "
+                "(or BRAIN_PROJECT_ROOT) to resolve the bound Brain ACP Chat session."
+            ),
+            mode_source=mode_source,
+        )
+
+    try:
+        config = load_relay_config(environ)
+    except RelayConfigError as exc:
+        return _error_report(
+            code=exc.code,
+            message=exc.message,
+            mode_source=mode_source,
+        )
+
+    composed_prompt, prompt_meta = compose_relay_prompt(
+        user_prompt=user_prompt,
+        project_root=str(effective_root),
+        task_id=getattr(pre, "task_id", None),
+        include_bundle=include_bundle,
+        include_diff=include_diff,
+        context_paths=context_paths,
+        max_prompt_chars=config.max_prompt_chars,
+        task_candidate_fn=task_candidate_fn,
+        diff_candidate_fn=diff_candidate_fn,
+        path_candidates_fn=path_candidates_fn,
+        qa_like_fn=qa_like_fn,
+    )
+
+    with RelayV2Client(
+        config,
+        http_client=http_client,
+        monotonic_fn=monotonic_fn,
+        sleep_fn=sleep_fn,
+    ) as client:
+        resolved_data, resolve_err = client.resolve_project(str(effective_root))
+        if resolve_err is not None or not resolved_data:
+            code, msg = resolve_err or ("RELAY_PROJECT_UNBOUND", "Project is unbound")
+            return _error_report(
+                code=code,
+                message=msg,
+                mode_source=mode_source,
+                relay_meta={"project_root": str(effective_root)},
+                prompt_meta=prompt_meta,
+            )
+
+        session_doc = resolved_data.get("session") or {}
+        relay_status = resolved_data.get("relay_status") or {}
+        session_id = str(session_doc.get("session_id") or "")
+        project_slug = str(session_doc.get("project_slug") or "")
+        relay_mode = str(session_doc.get("relay_mode") or "manual")
+        base_relay_meta: dict[str, Any] = {
+            "session_id": session_id,
+            "project_root": str(effective_root),
+            "project_slug": project_slug,
+            "relay_mode": relay_mode,
+            "harness": str(session_doc.get("harness") or ""),
+        }
+
+        if not session_id:
+            return _error_report(
+                code="RELAY_PROTOCOL_ERROR",
+                message="brain-viewer /api/projects/resolve omitted session_id",
+                mode_source=mode_source,
+                relay_meta=base_relay_meta,
+                prompt_meta=prompt_meta,
+            )
+
+        if relay_status.get("in_flight"):
+            return _error_report(
+                code="RELAY_SESSION_BUSY",
+                message=(
+                    f"Bound Brain ACP Chat session {session_id} already has a turn "
+                    "in progress. Wait for completion before retrying."
+                ),
+                mode_source=mode_source,
+                relay_meta=base_relay_meta,
+                prompt_meta=prompt_meta,
+            )
+
+        submit_data, submit_err = client.submit_prompt(session_id, composed_prompt)
+        if submit_err is not None or not submit_data:
+            code, msg = submit_err or ("RELAY_HTTP_ERROR", "Prompt submission failed")
+            return _error_report(
+                code=code,
+                message=msg,
+                mode_source=mode_source,
+                relay_meta=base_relay_meta,
+                prompt_meta=prompt_meta,
+            )
+
+        turn_id = str(submit_data.get("turn_id") or "")
+        if not turn_id:
+            return _error_report(
+                code="RELAY_PROTOCOL_ERROR",
+                message="brain-viewer /prompt omitted turn_id",
+                mode_source=mode_source,
+                relay_meta=base_relay_meta,
+                prompt_meta=prompt_meta,
+            )
+        user_message_id = str((submit_data.get("user_message") or {}).get("message_id") or "")
+        base_relay_meta["turn_id"] = turn_id
+        base_relay_meta["user_message_id"] = user_message_id
+
+        turn_data, wait_err = client.wait_for_turn(session_id, turn_id)
+        if wait_err is not None or not turn_data:
+            code, msg = wait_err or ("RELAY_TIMEOUT", "Turn did not complete")
+            return _error_report(
+                code=code,
+                message=msg,
+                mode_source=mode_source,
+                relay_meta=base_relay_meta,
+                prompt_meta=prompt_meta,
+            )
+
+        turn_row = turn_data.get("turn") or {}
+        turn_status = str(turn_row.get("status") or "")
+        if turn_status == "error":
+            return _error_report(
+                code="RELAY_TURN_ERROR",
+                message=_redact_secret(
+                    str(turn_row.get("error") or "Brain turn failed"),
+                    config.token,
+                ),
+                mode_source=mode_source,
+                relay_meta=base_relay_meta,
+                prompt_meta=prompt_meta,
+            )
+        if turn_status == "cancelled":
+            return _error_report(
+                code="RELAY_TURN_CANCELLED",
+                message="Brain turn was cancelled in Brain ACP Chat.",
+                mode_source=mode_source,
+                relay_meta=base_relay_meta,
+                prompt_meta=prompt_meta,
+            )
+
+        assistant_msg = turn_data.get("assistant_message") or {}
+        assistant_message_id = str(assistant_msg.get("message_id") or "")
+        raw_output = str(assistant_msg.get("content") or "")
+        classification = turn_data.get("classification") or {}
+        raw_blocks = turn_data.get("xml_blocks") or []
+        extracted_xml = [
+            str(b.get("xml") or "")
+            for b in raw_blocks
+            if isinstance(b, dict) and b.get("xml")
+        ]
+
+        base_relay_meta["assistant_message_id"] = assistant_message_id
+        base_relay_meta["classification"] = {
+            "kind": classification.get("kind"),
+            "handoff_kind": classification.get("handoff_kind"),
+            "gate_required": bool(classification.get("gate_required")),
+            "required_approval": classification.get("required_approval"),
+            "gate_label": str(classification.get("gate_label") or ""),
+            "verdict": classification.get("verdict"),
+            "review_status": classification.get("review_status"),
+            "xml_count": len(extracted_xml),
+        }
+        base_relay_meta["gate_required"] = bool(classification.get("gate_required"))
+        base_relay_meta["gate_label"] = str(classification.get("gate_label") or "")
+
+        final_xml_blocks: list[str] = []
+        inline_text = raw_output
+        diag_code: Optional[str] = None
+
+        # Provenance lock: any executable XML MUST clear brain-viewer /relay/export.
+        if extracted_xml and assistant_message_id:
+            export_data, export_err = client.export_handoff(session_id, assistant_message_id)
+            if export_err is None and export_data and export_data.get("ok"):
+                final_xml_blocks = extracted_xml
+                handoff = export_data.get("handoff") or {}
+                base_relay_meta["handoff_id"] = str(handoff.get("handoff_id") or "")
+                base_relay_meta["inbox_relpath"] = str(export_data.get("inbox_relpath") or "")
+                base_relay_meta["trigger_text"] = str(export_data.get("trigger_text") or "")
+                base_relay_meta["gate_required"] = False
+            else:
+                # Fail closed: withhold executable xml_blocks while preserving raw output.
+                err_code, err_msg = export_err or (
+                    "RELAY_EXPORT_FAILED",
+                    "Relay export refused",
+                )
+                diag_code = err_code
+                final_xml_blocks = []
+                base_relay_meta["gate_required"] = True
+                base_relay_meta["gate_label"] = err_msg
+                inline_text = (
+                    f"[{err_code}] {err_msg}\n\n"
+                    "Executable Hands XML was withheld until Manager approval is "
+                    "recorded in Brain ACP Chat."
+                )
+        elif bool(classification.get("gate_required")):
+            diag_code = "HUMAN_GATE_REQUIRED"
+
+    raw_bytes = len(raw_output.encode("utf-8"))
+    diagnostics = {
+        "code": diag_code,
+        "withheld_chars": max(len(raw_output) - len(inline_text), 0),
+        "raw_bytes": raw_bytes,
+        "raw_persisted": False,
+    }
+    artifact_diagnostics = dict(diagnostics)
+    artifact_diagnostics["raw_persisted"] = True
+
+    # Persist full immutable raw output before oversized pointer shaping.
+    history_key = f"relay_{session_id}"
+    if hasattr(pre, "history_key"):
+        # ValidatedRequest.history_key is a method; test doubles may
+        # expose either a callable or an already-resolved string.
+        candidate_key = pre.history_key
+        resolved_key = candidate_key() if callable(candidate_key) else candidate_key
+        if resolved_key:
+            history_key = str(resolved_key)
+    output_address: Optional[str] = None
+    try:
+        output_address = persist_fn(
+            str(effective_root),
+            history_key,
+            getattr(pre, "task_id", None),
+            turn_id,
+            final_xml_blocks,
+            raw_output,
+            False,
+            clock=gmtime_fn,
+            block_count=len(final_xml_blocks),
+            raw_bytes=raw_bytes,
+            diagnostics=artifact_diagnostics,
+        )
+        if output_address:
+            diagnostics["raw_persisted"] = True
+    except OSError:
+        output_address = None
+
+    if diag_code and diag_code != "HUMAN_GATE_REQUIRED" and output_address:
+        inline_text += (
+            f"\n[brain-output] Raw Brain reply preserved at {output_address}. "
+            "Read it with native file tools; do not execute withheld XML."
+        )
+
+    result: dict[str, Any] = {
+        "status": "XML_EXTRACTED" if final_xml_blocks else "REPORT",
+        "xml_blocks": final_xml_blocks,
+        "output": inline_text,
+        "output_address": output_address,
+        "block_count": len(final_xml_blocks),
+        "diagnostics": diagnostics,
+        "model": f"brain-viewer:{base_relay_meta.get('harness') or 'acp'}",
+        "mode": "relay",
+        "mode_source": mode_source,
+        "relay": base_relay_meta,
+        "history_turns_dropped": 0,
+        "truncated_count": int(prompt_meta["truncated_count"]),
+        "attachments_truncated": list(prompt_meta["attachments_truncated"]),
+        "attachment_parts": list(prompt_meta["attachment_parts"]),
+        "attachment_budget_chars": int(prompt_meta["attachment_budget_chars"]),
+        "attachment_chars_used": int(prompt_meta["attachment_chars_used"]),
+        "attachment_chars_remaining": int(prompt_meta["attachment_chars_remaining"]),
+        "budget_chars": int(prompt_meta["budget_chars"]),
+        "retry_count": 0,
+        "prompt_cache_split": None,
+        "tool_calls": [],
+    }
+    shape_fn(result)
+    return result
diff --git a/mcp-brain-bridge/server.py b/mcp-brain-bridge/server.py
index e2997b0..4743a01 100644
--- a/mcp-brain-bridge/server.py
+++ b/mcp-brain-bridge/server.py
@@ -181,6 +181,17 @@ except ImportError:
         validate_request as _validate_request,
     )

+# Clean-room relay client: same guarded import as preflight. Required so
+# mode ``relay`` can dispatch without touching the LiteLLM transport.
+try:
+    from mcp_brain_bridge.relay_v2 import (  # type: ignore[import-not-found]
+        run_relay_turn as _run_relay_v2_turn,
+    )
+except ImportError:
+    from relay_v2 import (  # type: ignore[import-not-found]
+        run_relay_turn as _run_relay_v2_turn,
+    )
+
 # Capability preflight lives in capability, the session ledger in
 # session_ledger (both stdlib-only, zero coupling back to this module).
 # Same guarded import as preflight above; REQUIRED for the same reason.
@@ -4643,6 +4654,25 @@ def brain_turn(
             "retry_count": 0,
             "prompt_cache_split": None,
         }
+    # Relay mode leaves the legacy LiteLLM path untouched and returns only
+    # the brain-viewer API v2 result, including provenance-gated XML.
+    if _active_mode == "relay":
+        return _run_relay_v2_turn(
+            user_prompt=user_prompt,
+            pre=_pre,
+            requested_root=_requested_root,
+            mode_source=_mode_source,
+            include_bundle=include_bundle,
+            include_diff=include_diff,
+            context_paths=context_paths,
+            stage=stage,
+            task_candidate_fn=_task_candidate,
+            diff_candidate_fn=_diff_candidate,
+            path_candidates_fn=_path_candidates,
+            qa_like_fn=_qa_like_prompt,
+            persist_fn=persist_brain_turn_output,
+            shape_fn=_shape_oversized_result,
+        )
     task_id = _pre.task_id
     session_id = _pre.session_id
     project_root = str(_pre.project_root) if _pre.project_root is not None else None
diff --git a/tests/test_brain_preflight.py b/tests/test_brain_preflight.py
index 8835e27..6b48d2e 100644
--- a/tests/test_brain_preflight.py
+++ b/tests/test_brain_preflight.py
@@ -411,3 +411,37 @@ def test_resolve_cognitive_mode_missing_file_and_unset_env_is_unset(
     proj = _mk_project(tmp_path)
     monkeypatch.delenv("COGNITIVE_MODE", raising=False)
     assert preflight.resolve_cognitive_mode(proj) == (None, "unset")
+
+
+def test_resolve_cognitive_mode_relay_config_and_env(tmp_path, monkeypatch):
+    """Relay is a first-class mode, while invalid inputs still fail closed."""
+    proj = _mk_project(tmp_path)
+    cfg = proj / ".opencode"
+    cfg.mkdir(parents=True)
+    (cfg / "cognitive-mode.json").write_text('{"mode": "relay"}', encoding="utf-8")
+    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
+    assert preflight.resolve_cognitive_mode(proj) == (
+        "relay",
+        "config:.opencode/cognitive-mode.json",
+    )
+
+    (cfg / "cognitive-mode.json").write_text('{"mode": "manual"}', encoding="utf-8")
+    monkeypatch.setenv("COGNITIVE_MODE", "relay")
+    assert preflight.resolve_cognitive_mode(proj) == ("relay", "env:COGNITIVE_MODE")
+
+    (cfg / "cognitive-mode.json").write_text('{"mode": "relay"}', encoding="utf-8")
+    monkeypatch.setenv("COGNITIVE_MODE", "manual")
+    assert preflight.resolve_cognitive_mode(proj) == ("manual", "env:COGNITIVE_MODE")
+
+    monkeypatch.setenv("COGNITIVE_MODE", "bogus")
+    assert preflight.resolve_cognitive_mode(proj) == (
+        "manual",
+        "fallback:invalid-env:bogus",
+    )
+
+    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
+    (cfg / "cognitive-mode.json").write_text("{not json", encoding="utf-8")
+    assert preflight.resolve_cognitive_mode(proj) == (
+        "manual",
+        "fallback:invalid-config",
+    )
diff --git a/tests/test_brain_relay_v2.py b/tests/test_brain_relay_v2.py
new file mode 100644
index 0000000..3c27276
--- /dev/null
+++ b/tests/test_brain_relay_v2.py
@@ -0,0 +1,1117 @@
+# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
+"""4-category matrix for the clean-room brain_turn v2 relay client."""
+
+from __future__ import annotations
+
+import json
+import os
+import socket
+import stat
+import sys
+import threading
+import time
+from http.server import BaseHTTPRequestHandler, HTTPServer
+from pathlib import Path
+from types import SimpleNamespace
+
+import httpx
+import pytest
+
+BRIDGE_DIR = Path(__file__).resolve().parent.parent / "mcp-brain-bridge"
+if str(BRIDGE_DIR) not in sys.path:
+    sys.path.insert(0, str(BRIDGE_DIR))
+
+import relay_v2
+import server as bridge
+
+
+TOKEN = "bv_tok_test_secret_value_508"
+
+
+class _Clock:
+    """Deterministic monotonic clock. Sleep advances time and records calls."""
+
+    def __init__(self) -> None:
+        self.now = 0.0
+        self.sleep_calls: list[float] = []
+
+    def monotonic(self) -> float:
+        return self.now
+
+    def sleep(self, seconds: float) -> None:
+        self.sleep_calls.append(seconds)
+        self.now += float(seconds)
+
+
+def _write_token(path: Path, secret: str = TOKEN, mode: int = 0o600) -> Path:
+    path.write_text(secret + "\n", encoding="utf-8")
+    os.chmod(path, mode)
+    return path
+
+
+def _project(tmp_path: Path, name: str = "proj") -> Path:
+    root = tmp_path / name
+    (root / "tasks").mkdir(parents=True)
+    return root
+
+
+def _pre(root: Path, task_id: str | None = None) -> SimpleNamespace:
+    return SimpleNamespace(
+        project_root=root,
+        task_id=task_id,
+        history_key=lambda: "relay-test",
+    )
+
+
+def _config(root_token: str = TOKEN, timeout_s: float = 5.0) -> relay_v2.RelayConfig:
+    return relay_v2.RelayConfig(
+        base_url="http://127.0.0.1:8110",
+        token=root_token,
+        token_source="test",
+        timeout_s=timeout_s,
+        max_prompt_chars=400_000,
+    )
+
+
+def _json_response(status: int, payload: dict) -> httpx.Response:
+    return httpx.Response(status, json=payload)
+
+
+def _turn_payload(status: str, content: str = "", message_id: str = "msg_1") -> dict:
+    blocks = []
+    if "<hands_" in content:
+        blocks = [{"tag": "hands", "xml": content}]
+    return {
+        "turn": {"status": status, "turn_id": "turn_1", "error": "boom"},
+        "assistant_message": {"message_id": message_id, "content": content, "role": "assistant"},
+        "classification": {
+            "kind": "HANDS_DISCOVERY" if "discovery" in content else "CONVERSATION",
+            "handoff_kind": "discovery" if "discovery" in content else None,
+            "gate_required": "implementation" in content,
+            "required_approval": "plan" if "implementation" in content else None,
+            "gate_label": "",
+            "verdict": None,
+            "review_status": None,
+            "xml_count": len(blocks),
+        },
+        "xml_blocks": blocks,
+    }
+
+
+def _run_mock(tmp_path: Path, handler, *, timeout_s: float = 5.0, clock: _Clock | None = None, env=None, shape=None):
+    clock = clock or _Clock()
+    root = _project(tmp_path)
+    transport = httpx.MockTransport(handler)
+    client = httpx.Client(transport=transport, base_url="http://127.0.0.1:8110")
+    environ = {
+        "BRAIN_VIEWER_URL": "http://127.0.0.1:8110",
+        "BRAIN_VIEWER_TOKEN": TOKEN,
+        "BRAIN_RELAY_TIMEOUT_S": str(timeout_s),
+    }
+    if env:
+        environ.update(env)
+    try:
+        return relay_v2.run_relay_turn(
+            user_prompt="relay discover",
+            pre=_pre(root),
+            requested_root=str(root),
+            mode_source="test",
+            include_bundle=False,
+            include_diff=False,
+            context_paths=None,
+            stage=None,
+            task_candidate_fn=lambda *a, **k: None,
+            diff_candidate_fn=lambda *a, **k: None,
+            path_candidates_fn=lambda *a, **k: [],
+            qa_like_fn=lambda _prompt: False,
+            persist_fn=bridge.persist_brain_turn_output,
+            shape_fn=shape or (lambda _result: None),
+            env=environ,
+            http_client=client,
+            monotonic_fn=clock.monotonic,
+            sleep_fn=clock.sleep,
+            gmtime_fn=time.gmtime,
+        )
+    finally:
+        client.close()
+
+
+def test_relay_config_loopback_token_file_and_permission_guards(tmp_path, monkeypatch):
+    """Happy, boundary, and negative guards for URL, token file, and caps."""
+    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
+    token_path = _write_token(tmp_path / "relay.token")
+
+    default_cfg = relay_v2.load_relay_config({"BRAIN_VIEWER_TOKEN_FILE": str(token_path)})
+    assert default_cfg.base_url == "http://127.0.0.1:8110"
+    assert default_cfg.token == TOKEN
+
+    assert relay_v2.validate_loopback_base_url("http://localhost:8110") == "http://localhost:8110"
+    assert relay_v2.validate_loopback_base_url("http://[::1]:8110") == "http://[::1]:8110"
+
+    with pytest.raises(relay_v2.RelayConfigError) as non_loop:
+        relay_v2.validate_loopback_base_url("http://192.168.1.5:8110")
+    assert non_loop.value.code == "RELAY_NON_LOOPBACK_URL"
+
+    with pytest.raises(relay_v2.RelayConfigError) as creds:
+        relay_v2.validate_loopback_base_url("http://user:pass@127.0.0.1:8110")
+    assert creds.value.code == "RELAY_NON_LOOPBACK_URL"
+
+    missing = tmp_path / "missing.token"
+    with pytest.raises(relay_v2.RelayConfigError) as missing_err:
+        relay_v2.load_relay_token({"BRAIN_VIEWER_TOKEN_FILE": str(missing)})
+    assert missing_err.value.code == "RELAY_TOKEN_MISSING"
+
+    target = _write_token(tmp_path / "real.token")
+    link = tmp_path / "link.token"
+    link.symlink_to(target)
+    with pytest.raises(relay_v2.RelayConfigError) as link_err:
+        relay_v2.load_relay_token({"BRAIN_VIEWER_TOKEN_FILE": str(link)})
+    assert link_err.value.code == "RELAY_TOKEN_PERMISSIONS"
+
+    loose = _write_token(tmp_path / "loose.token", mode=0o644)
+    with pytest.raises(relay_v2.RelayConfigError) as loose_err:
+        relay_v2.load_relay_token({"BRAIN_VIEWER_TOKEN_FILE": str(loose)})
+    assert loose_err.value.code == "RELAY_TOKEN_PERMISSIONS"
+
+    secret, source = relay_v2.load_relay_token({"BRAIN_VIEWER_TOKEN_FILE": str(token_path)})
+    assert secret == TOKEN
+    assert source.startswith("file:")
+
+    overridden, override_source = relay_v2.load_relay_token(
+        {
+            "BRAIN_VIEWER_TOKEN": "env-token",
+            "BRAIN_VIEWER_TOKEN_FILE": str(missing),
+        }
+    )
+    assert overridden == "env-token"
+    assert override_source == "env:BRAIN_VIEWER_TOKEN"
+
+    with pytest.raises(relay_v2.RelayConfigError) as bad_timeout:
+        relay_v2.load_relay_config(
+            {
+                "BRAIN_VIEWER_TOKEN": TOKEN,
+                "BRAIN_RELAY_TIMEOUT_S": "0",
+            }
+        )
+    assert bad_timeout.value.code == "RELAY_CONFIG_INVALID"
+
+    with pytest.raises(relay_v2.RelayConfigError) as bad_cap:
+        relay_v2.load_relay_config(
+            {
+                "BRAIN_VIEWER_TOKEN": TOKEN,
+                "BRAIN_RELAY_MAX_PROMPT_CHARS": "nope",
+            }
+        )
+    assert bad_cap.value.code == "RELAY_CONFIG_INVALID"
+    _ = stat.S_IMODE(token_path.stat().st_mode)
+
+
+def test_parse_sse_lines_and_compose_relay_prompt():
+    """Pure SSE parsing and prompt composition stay deterministic."""
+    lines = [
+        ":keepalive",
+        "event: ping",
+        "data: {}",
+        "",
+        "data: first",
+        "data: second",
+        "",
+        "event: done",
+        "data: {\"turn_id\": \"turn_1\"}",
+        "",
+        "event: turn_error",
+        "data: {\"turn_id\": \"turn_1\"}",
+        "",
+    ]
+    events = list(relay_v2.iter_sse_events(lines))
+    assert events[0] == ("ping", "{}")
+    assert events[1] == ("message", "first\nsecond")
+    assert events[2][0] == "done"
+    assert events[3][0] == "turn_error"
+
+    def task_fn(task_id, project_root=None):
+        return {"path": "tasks/in-progress/task.md", "text": "TASK BODY"}
+
+    def diff_fn(task_id, project_root=None):
+        return {"path": "task-diff", "text": "DIFF BODY"}
+
+    def paths_fn(paths, project_root=None):
+        return [{"path": paths[0], "text": "PATH BODY"}]
+
+    composed, meta = relay_v2.compose_relay_prompt(
+        user_prompt="USER PROMPT",
+        project_root="/tmp/proj",
+        task_id="508",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=["mcp-brain-bridge/preflight.py"],
+        max_prompt_chars=400_000,
+        task_candidate_fn=task_fn,
+        diff_candidate_fn=diff_fn,
+        path_candidates_fn=paths_fn,
+        qa_like_fn=lambda _prompt: False,
+    )
+    assert composed.startswith("USER PROMPT")
+    assert composed.index("DIFF BODY") < composed.index("PATH BODY") < composed.index("TASK BODY")
+    assert "AGENTS.md" not in composed
+    assert meta["truncated_count"] == 0
+
+    clipped, clipped_meta = relay_v2.compose_relay_prompt(
+        user_prompt="USER",
+        project_root="/tmp/proj",
+        task_id="508",
+        include_bundle=True,
+        include_diff=True,
+        context_paths=["a.py"],
+        max_prompt_chars=130,
+        task_candidate_fn=task_fn,
+        diff_candidate_fn=lambda *a, **k: {"path": "task-diff", "text": "D" * 200},
+        path_candidates_fn=paths_fn,
+        qa_like_fn=lambda _prompt: False,
+    )
+    assert "truncated at" in clipped
+    assert clipped_meta["truncated_count"] >= 1
+    assert clipped_meta["truncated_count"] == len(clipped_meta["attachments_truncated"])
+
+    failsafe, _failsafe_meta = relay_v2.compose_relay_prompt(
+        user_prompt="QA Engineer adversarial review",
+        project_root="/tmp/proj",
+        task_id="508",
+        include_bundle=False,
+        include_diff=False,
+        context_paths=None,
+        max_prompt_chars=400_000,
+        task_candidate_fn=task_fn,
+        diff_candidate_fn=diff_fn,
+        path_candidates_fn=paths_fn,
+        qa_like_fn=lambda _prompt: True,
+    )
+    assert "[failsafe]" in failsafe
+    assert "DIFF BODY" in failsafe
+
+
+def test_relay_v2_mock_transport_races_errors_and_secret_redaction(tmp_path, monkeypatch):
+    """MockTransport races, HTTP errors, approval gates, and token redaction."""
+    calls: list[str] = []
+
+    def fast_handler(request: httpx.Request) -> httpx.Response:
+        calls.append(request.url.path)
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {
+                    "session": {
+                        "session_id": "sess_1",
+                        "project_slug": "proj",
+                        "relay_mode": "manual",
+                        "harness": "agy",
+                    },
+                    "relay_status": {"in_flight": False},
+                },
+            )
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202,
+                {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}},
+            )
+        if "/turns/" in request.url.path:
+            return _json_response(
+                200,
+                _turn_payload("done", "<hands_discovery_task>\n<context_phase>map</context_phase>\n</hands_discovery_task>"),
+            )
+        if request.url.path.endswith("/relay/export"):
+            assert request.headers.get("X-Requested-With") == "brain-viewer"
+            return _json_response(
+                200,
+                {
+                    "ok": True,
+                    "handoff": {"handoff_id": "hoff_1"},
+                    "inbox_relpath": "tasks/.relay/inbox/hoff_1.xml",
+                    "trigger_text": "Execute relay handoff tasks/.relay/inbox/hoff_1.xml",
+                },
+            )
+        if request.url.path == "/api/events":
+            raise AssertionError("fast-turn race must not open SSE")
+        return _json_response(500, {"error": "unexpected"})
+
+    fast = _run_mock(tmp_path, fast_handler)
+    assert fast["status"] == "XML_EXTRACTED"
+    assert fast["xml_blocks"]
+    assert "/api/events" not in calls
+    assert TOKEN not in json.dumps(fast)
+
+    state = {"polls": 0}
+
+    def post_subscribe_handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
+            )
+        if request.url.path.endswith("/prompt"):
+            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
+        if "/turns/" in request.url.path:
+            state["polls"] += 1
+            status = "running" if state["polls"] == 1 else "done"
+            content = "" if status == "running" else "plain reply"
+            return _json_response(200, _turn_payload(status, content))
+        if request.url.path == "/api/events":
+            return httpx.Response(200, text="event: ping\ndata: {}\n\n", headers={"content-type": "text/event-stream"})
+        return _json_response(404, {"error": "missing"})
+
+    recovered = _run_mock(tmp_path / "post", post_subscribe_handler)
+    assert recovered["status"] == "REPORT"
+    assert recovered["output"] == "plain reply"
+    assert state["polls"] >= 2
+
+    drop_state = {"polls": 0}
+    clock = _Clock()
+
+    def drop_handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
+            )
+        if request.url.path.endswith("/prompt"):
+            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
+        if request.url.path == "/api/events":
+            raise httpx.ReadError("sse dropped")
+        if "/turns/" in request.url.path:
+            drop_state["polls"] += 1
+            if drop_state["polls"] < 3:
+                return _json_response(200, _turn_payload("running"))
+            return _json_response(200, _turn_payload("done", "recovered after drop"))
+        return _json_response(500, {"error": "unexpected"})
+
+    dropped = _run_mock(tmp_path / "drop", drop_handler, clock=clock)
+    assert dropped["output"] == "recovered after drop"
+    assert clock.sleep_calls
+    assert clock.sleep_calls[0] == pytest.approx(0.5)
+
+    def error_case(status: int, path_suffix: str, code: str, *, in_flight: bool = False, turn_status: str = "done"):
+        def handler(request: httpx.Request) -> httpx.Response:
+            if request.url.path == "/api/projects/resolve":
+                if status == 404 and path_suffix == "resolve":
+                    return _json_response(404, {"error": f"unbound {TOKEN}"})
+                return _json_response(
+                    200,
+                    {
+                        "session": {"session_id": "sess_1", "harness": "agy"},
+                        "relay_status": {"in_flight": in_flight},
+                    },
+                )
+            if request.url.path.endswith("/prompt"):
+                if status == 409:
+                    return _json_response(409, {"error": "turn already in progress"})
+                if status in {401, 403}:
+                    return _json_response(status, {"error": f"denied {TOKEN}"})
+                return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
+            if "/turns/" in request.url.path:
+                return _json_response(200, _turn_payload(turn_status, "ignored"))
+            if request.url.path == "/api/events":
+                return httpx.Response(200, text="event: ping\ndata: {}\n\n")
+            if "/cancel" in request.url.path:
+                raise AssertionError("timeout must not call /cancel")
+            return _json_response(500, {"error": "unexpected"})
+
+        case_dir = tmp_path / f"{code}-{path_suffix}-{int(in_flight)}-{turn_status}"
+        result = _run_mock(case_dir, handler, timeout_s=1.0)
+        assert result["status"] == "REPORT"
+        assert result["diagnostics"]["code"] == code
+        assert result["xml_blocks"] == []
+        assert TOKEN not in json.dumps(result)
+        assert TOKEN not in result["output"]
+        return result
+
+    error_case(404, "resolve", "RELAY_PROJECT_UNBOUND")
+    error_case(200, "busy", "RELAY_SESSION_BUSY", in_flight=True)
+    error_case(409, "prompt", "RELAY_SESSION_BUSY")
+    error_case(401, "prompt", "RELAY_AUTH_FAILED")
+    error_case(403, "prompt", "RELAY_FORBIDDEN")
+    error_case(200, "turn", "RELAY_TURN_ERROR", turn_status="error")
+    error_case(200, "turn", "RELAY_TURN_CANCELLED", turn_status="cancelled")
+
+    timeout_clock = _Clock()
+    cancel_hits = {"n": 0}
+
+    def timeout_handler(request: httpx.Request) -> httpx.Response:
+        if "/cancel" in request.url.path:
+            cancel_hits["n"] += 1
+            return _json_response(200, {"ok": True})
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
+            )
+        if request.url.path.endswith("/prompt"):
+            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
+        if "/turns/" in request.url.path:
+            return _json_response(200, _turn_payload("running"))
+        if request.url.path == "/api/events":
+            raise httpx.ReadError("still running")
+        return _json_response(500, {"error": "unexpected"})
+
+    timed = _run_mock(tmp_path / "timeout", timeout_handler, timeout_s=1.0, clock=timeout_clock)
+    assert timed["diagnostics"]["code"] == "RELAY_TIMEOUT"
+    assert cancel_hits["n"] == 0
+    assert timeout_clock.sleep_calls
+
+    impl = (
+        "<hands_implementation_task>\n"
+        "<execution_phase>wire</execution_phase>\n"
+        "</hands_implementation_task>"
+    )
+
+    def approval_handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
+            )
+        if request.url.path.endswith("/prompt"):
+            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
+        if "/turns/" in request.url.path:
+            return _json_response(200, _turn_payload("done", impl))
+        if request.url.path.endswith("/relay/export"):
+            return _json_response(409, {"error": "approval required"})
+        return _json_response(500, {"error": "unexpected"})
+
+    blocked = _run_mock(tmp_path / "approval", approval_handler)
+    assert blocked["status"] == "REPORT"
+    assert blocked["xml_blocks"] == []
+    assert blocked["diagnostics"]["code"] == "RELAY_APPROVAL_REQUIRED"
+    assert blocked["relay"]["gate_required"] is True
+    assert blocked["output_address"]
+    artifact = json.loads(
+        (tmp_path / "approval" / "proj" / blocked["output_address"]).read_text(encoding="utf-8")
+    )
+    assert impl in artifact["full_output"]
+
+    def forbidden_export(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
+            )
+        if request.url.path.endswith("/prompt"):
+            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
+        if "/turns/" in request.url.path:
+            return _json_response(200, _turn_payload("done", impl))
+        if request.url.path.endswith("/relay/export"):
+            return _json_response(403, {"error": "insufficient scope"})
+        return _json_response(500, {"error": "unexpected"})
+
+    forbidden = _run_mock(tmp_path / "export403", forbidden_export)
+    assert forbidden["xml_blocks"] == []
+    assert forbidden["diagnostics"]["code"] == "RELAY_EXPORT_FORBIDDEN"
+
+    big = "Z" * 80
+
+    def oversized_handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _json_response(
+                200,
+                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
+            )
+        if request.url.path.endswith("/prompt"):
+            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
+        if "/turns/" in request.url.path:
+            return _json_response(
+                200,
+                _turn_payload(
+                    "done",
+                    big
+                    + "\n<hands_discovery_task>\n<context_phase>map</context_phase>\n</hands_discovery_task>",
+                ),
+            )
+        if request.url.path.endswith("/relay/export"):
+            return _json_response(
+                200,
+                {
+                    "ok": True,
+                    "handoff": {"handoff_id": "hoff_big"},
+                    "inbox_relpath": "tasks/.relay/inbox/hoff_big.xml",
+                    "trigger_text": "Execute relay handoff tasks/.relay/inbox/hoff_big.xml",
+                },
+            )
+        return _json_response(500, {"error": "unexpected"})
+
+    monkeypatch.setenv("BRAIN_OUTPUT_INLINE_MAX", "20")
+    oversized = _run_mock(
+        tmp_path / "big",
+        oversized_handler,
+        shape=bridge._shape_oversized_result,
+    )
+    assert oversized["output"].startswith("[brain-output]")
+    assert str(oversized.get("xml", "")).startswith("[xml]")
+    saved = json.loads(
+        (tmp_path / "big" / "proj" / oversized["output_address"]).read_text(encoding="utf-8")
+    )
+    assert big in saved["full_output"]
+    assert saved["xml_blocks"]
+
+    seen = {"path": ""}
+
+    class _Handler(BaseHTTPRequestHandler):
+        def do_GET(self):  # noqa: N802
+            seen["path"] = self.path
+            body = json.dumps(
+                {"session": {"session_id": "sess_proxy", "harness": "agy"}, "relay_status": {"in_flight": False}}
+            ).encode("utf-8")
+            self.send_response(200)
+            self.send_header("Content-Type", "application/json")
+            self.send_header("Content-Length", str(len(body)))
+            self.end_headers()
+            self.wfile.write(body)
+
+        def log_message(self, _format, *_args):
+            return
+
+    server = HTTPServer(("127.0.0.1", 0), _Handler)
+    thread = threading.Thread(target=server.serve_forever, daemon=True)
+    thread.start()
+    try:
+        monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:1")
+        monkeypatch.setenv("http_proxy", "http://127.0.0.1:1")
+        cfg = relay_v2.RelayConfig(
+            base_url=f"http://127.0.0.1:{server.server_address[1]}",
+            token=TOKEN,
+            token_source="test",
+            timeout_s=2.0,
+            max_prompt_chars=1000,
+        )
+        with relay_v2.RelayV2Client(cfg) as client:
+            data, err = client.resolve_project(str(tmp_path))
+        assert err is None
+        assert data["session"]["session_id"] == "sess_proxy"
+        assert seen["path"].startswith("/api/projects/resolve")
+    finally:
+        server.shutdown()
+        server.server_close()
+
+
+def _bound_resolve() -> httpx.Response:
+    return _json_response(
+        200,
+        {
+            "session": {"session_id": "sess_1", "harness": "agy"},
+            "relay_status": {"in_flight": False},
+        },
+    )
+
+
+def test_relay_v2_streaming_sse_error_reads_body_before_classify(tmp_path):
+    """Unread SSE error streams must classify without httpx.ResponseNotRead."""
+
+    def auth_handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _bound_resolve()
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            return _json_response(200, _turn_payload("running"))
+        if request.url.path == "/api/events":
+            return httpx.Response(401, stream=httpx.ByteStream(b'{"error":"revoked"}'))
+        return _json_response(500, {"error": "unexpected"})
+
+    try:
+        denied = _run_mock(tmp_path / "sse401", auth_handler)
+    except httpx.ResponseNotRead as exc:
+        raise AssertionError("streaming 401 must not raise ResponseNotRead") from exc
+    assert denied["status"] == "REPORT"
+    assert denied["diagnostics"]["code"] == "RELAY_AUTH_FAILED"
+    assert denied["xml_blocks"] == []
+
+    events = {"n": 0}
+
+    def degrade_handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _bound_resolve()
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if request.url.path == "/api/events":
+            events["n"] += 1
+            if events["n"] == 1:
+                return httpx.Response(500, stream=httpx.ByteStream(b"internal error"))
+            return httpx.Response(
+                200,
+                text="event: ping\ndata: {}\n\n",
+                headers={"content-type": "text/event-stream"},
+            )
+        if "/turns/" in request.url.path:
+            if events["n"] == 0:
+                return _json_response(200, _turn_payload("running"))
+            return _json_response(200, _turn_payload("done", "recovered after sse 500"))
+        return _json_response(500, {"error": "unexpected"})
+
+    try:
+        recovered = _run_mock(tmp_path / "sse500", degrade_handler, clock=_Clock())
+    except httpx.ResponseNotRead as exc:
+        raise AssertionError("streaming 500 must not raise ResponseNotRead") from exc
+    assert recovered["status"] == "REPORT"
+    assert recovered["output"] == "recovered after sse 500"
+    assert recovered["diagnostics"]["code"] is None
+
+
+def test_relay_v2_ping_heartbeat_detects_silent_cancel(tmp_path):
+    """Each SSE ping must re-poll so a silent cancel is seen before timeout."""
+    clock = _Clock()
+    state = {"polls": 0}
+
+    class _PingStream(httpx.SyncByteStream):
+        def __iter__(self):
+            yield b"event: ping\ndata: {}\n\n"
+            yield b"event: ping\ndata: {}\n\n"
+            # Stay open until the heartbeat re-poll observes cancellation.
+            while state["polls"] < 3 and clock.now < 2.0:
+                clock.now += 0.25
+                yield b"event: ping\ndata: {}\n\n"
+
+    def handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _bound_resolve()
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            state["polls"] += 1
+            if state["polls"] < 3:
+                return _json_response(200, _turn_payload("running"))
+            return _json_response(200, _turn_payload("cancelled"))
+        if request.url.path == "/api/events":
+            return httpx.Response(
+                200,
+                stream=_PingStream(),
+                headers={"content-type": "text/event-stream"},
+            )
+        return _json_response(500, {"error": "unexpected"})
+
+    cancelled = _run_mock(tmp_path / "ping-cancel", handler, timeout_s=2.0, clock=clock)
+    assert cancelled["status"] == "REPORT"
+    assert cancelled["diagnostics"]["code"] == "RELAY_TURN_CANCELLED"
+    assert cancelled["diagnostics"]["code"] != "RELAY_TIMEOUT"
+    assert clock.now < 2.0
+    assert state["polls"] >= 3
+
+
+def test_relay_v2_malformed_loopback_url_and_missing_turn_id(tmp_path):
+    """Malformed ports, IPv6, credential URLs, and omitted turn_id fail closed."""
+    for raw in (
+        "http://[::1",
+        "http://127.0.0.1:notaport",
+        "http://127.0.0.1:70000",
+    ):
+        with pytest.raises(relay_v2.RelayConfigError) as bad:
+            relay_v2.validate_loopback_base_url(raw)
+        assert bad.value.code == "RELAY_NON_LOOPBACK_URL"
+
+    with pytest.raises(relay_v2.RelayConfigError) as creds:
+        relay_v2.validate_loopback_base_url("http://alice:topsecret_pw@127.0.0.1:8110")
+    assert creds.value.code == "RELAY_NON_LOOPBACK_URL"
+    assert "topsecret_pw" not in creds.value.message
+
+    def missing_turn(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _bound_resolve()
+        if request.url.path.endswith("/prompt"):
+            return _json_response(202, {"user_message": {"message_id": "u1"}})
+        return _json_response(500, {"error": "unexpected"})
+
+    omitted = _run_mock(tmp_path / "no-turn", missing_turn)
+    assert omitted["status"] == "REPORT"
+    assert omitted["diagnostics"]["code"] == "RELAY_PROTOCOL_ERROR"
+
+
+def test_relay_v2_human_gate_and_missing_project_root(tmp_path):
+    """Plan gates keep raw text, and a missing project root fails closed."""
+    plan = "Plan ready for approval\n1. Keep the raw plan text."
+
+    def gate_handler(request: httpx.Request) -> httpx.Response:
+        if request.url.path == "/api/projects/resolve":
+            return _bound_resolve()
+        if request.url.path.endswith("/prompt"):
+            return _json_response(
+                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
+            )
+        if "/turns/" in request.url.path:
+            payload = _turn_payload("done", plan)
+            payload["xml_blocks"] = []
+            payload["classification"] = {
+                "kind": "HUMAN_GATE_PLAN",
+                "handoff_kind": None,
+                "gate_required": True,
+                "required_approval": "plan",
+                "gate_label": "Plan ready for approval",
+                "verdict": None,
+                "review_status": None,
+                "xml_count": 0,
+            }
+            return _json_response(200, payload)
+        return _json_response(500, {"error": "unexpected"})
+
+    gated = _run_mock(tmp_path / "human-gate", gate_handler)
+    assert gated["status"] == "REPORT"
+    assert gated["diagnostics"]["code"] == "HUMAN_GATE_REQUIRED"
+    assert gated["relay"]["gate_required"] is True
+    assert plan in gated["output"]
+    assert "withheld" not in gated["output"].lower()
+    assert "Executable Hands XML" not in gated["output"]
+
+    missing_root = relay_v2.run_relay_turn(
+        user_prompt="relay discover",
+        pre=SimpleNamespace(project_root=None, task_id=None),
+        requested_root=None,
+        mode_source="test",
+        include_bundle=False,
+        include_diff=False,
+        context_paths=None,
+        stage=None,
+        task_candidate_fn=lambda *a, **k: None,
+        diff_candidate_fn=lambda *a, **k: None,
+        path_candidates_fn=lambda *a, **k: [],
+        qa_like_fn=lambda _prompt: False,
+        persist_fn=bridge.persist_brain_turn_output,
+        shape_fn=lambda _result: None,
+        env={},
+    )
+    assert missing_root["status"] == "REPORT"
+    assert missing_root["diagnostics"]["code"] == "RELAY_PROJECT_ROOT_REQUIRED"
+
+
+def _free_port() -> int:
+    sock = socket.socket()
+    sock.bind(("127.0.0.1", 0))
+    port = int(sock.getsockname()[1])
+    sock.close()
+    return port
+
+
+def _prompt_text(prompt) -> str:
+    parts = []
+    for block in prompt or []:
+        parts.append(str(getattr(block, "text", "") or ""))
+    return "\n".join(parts)
+
+
+def test_relay_v2_live_brain_viewer_integration_and_concurrency(tmp_path, monkeypatch):
+    """Live loopback brain-viewer proves export, approval, busy, and isolation."""
+    import asyncio
+    from contextlib import AsyncExitStack
+    from types import SimpleNamespace as NS
+
+    import uvicorn
+
+    tests_dir = Path(__file__).resolve().parent
+    if str(tests_dir) not in sys.path:
+        sys.path.insert(0, str(tests_dir))
+    import test_brain_viewer as viewer_tests
+
+    saved_server = sys.modules.get("server")
+    mods = viewer_tests._load_viewer_modules()
+    hold = threading.Event()
+    entered = threading.Event()
+
+    class _ScriptedConn(viewer_tests._FakeAcpConn):
+        async def prompt(self, prompt: list, session_id: str):
+            text = _prompt_text(prompt)
+            self.prompts.append((session_id, prompt))
+            if "HOLD-TURN" in text:
+                entered.set()
+                while not hold.is_set():
+                    await asyncio.sleep(0.02)
+                reply = "held turn finished"
+            elif "DISCOVERY-TURN" in text:
+                reply = (
+                    "<hands_discovery_task>\n"
+                    "<context_phase>map relay</context_phase>\n"
+                    "</hands_discovery_task>"
+                )
+            elif "HOTFIX-TURN" in text:
+                reply = (
+                    "VERDICT: QA_REJECTED\n"
+                    "```xml\n"
+                    "<hands_implementation_task>\n"
+                    "<execution_phase>hotfix relay</execution_phase>\n"
+                    "</hands_implementation_task>\n"
+                    "```"
+                )
+            elif "IMPLEMENT-TURN" in text or text.rstrip().endswith("Approved"):
+                # Path 2: the Manager Approved turn itself emits the gated XML.
+                reply = (
+                    "<hands_implementation_task>\n"
+                    "<execution_phase>wire relay</execution_phase>\n"
+                    "</hands_implementation_task>"
+                )
+            else:
+                reply = "plain brain reply"
+            await self.client.session_update(
+                session_id,
+                viewer_tests.s.AgentMessageChunk(
+                    session_update="agent_message_chunk",
+                    content=viewer_tests.s.TextContentBlock(type="text", text=reply),
+                ),
+            )
+            return viewer_tests.s.PromptResponse(
+                stop_reason="end_turn",
+                usage=viewer_tests.s.Usage(
+                    input_tokens=1, output_tokens=1, thought_tokens=0, total_tokens=2
+                ),
+            )
+
+    users_path = viewer_tests._write_users(tmp_path)
+    db_path = tmp_path / "relay-live.sqlite"
+
+    async def fake_connector(_spec, client, _cwd):
+        conn = _ScriptedConn(client)
+        proc = NS(returncode=None)
+        return conn, proc, AsyncExitStack()
+
+    hub = mods["hub"].ViewerHub()
+    acp_bridge = mods["acp_bridge"].AcpBridgeManager(
+        workspace_root=viewer_tests.ROOT,
+        publish_fn=hub.publish,
+        connector=fake_connector,
+    )
+    app = mods["server"].create_app(
+        db_path=db_path,
+        users_path=users_path,
+        workspace_root=viewer_tests.ROOT,
+        bridge=acp_bridge,
+    )
+    acp_bridge._publish = app.state.hub.publish
+    if saved_server is not None:
+        sys.modules["server"] = saved_server
+
+    port = _free_port()
+    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", lifespan="on")
+    uv_server = uvicorn.Server(config)
+    thread = threading.Thread(target=uv_server.run, daemon=True)
+    thread.start()
+    base = f"http://127.0.0.1:{port}"
+    try:
+        deadline = time.time() + 8
+        while time.time() < deadline and not uv_server.started:
+            time.sleep(0.05)
+        assert uv_server.started
+
+        token_path = tmp_path / "relay.token"
+        mint = [
+            sys.executable,
+            str(viewer_tests.VIEWER_DIR / "server.py"),
+            "--create-token",
+            "brain-bridge-v2",
+            "--token-scopes",
+            "read,chat,relay",
+            "--out-file",
+            str(token_path),
+            "--db-path",
+            str(db_path),
+            "--users-path",
+            str(users_path),
+        ]
+        minted = __import__("subprocess").run(mint, check=False, capture_output=True, text=True)
+        assert minted.returncode == 0, minted.stderr + minted.stdout
+        assert stat.S_IMODE(token_path.stat().st_mode) == 0o600
+        token = token_path.read_text(encoding="utf-8").strip()
+        assert token.startswith("bv_tok_")
+
+        proj_a = _project(tmp_path, "proj_a")
+        proj_b = _project(tmp_path, "proj_b")
+        for proj in (proj_a, proj_b):
+            cfg_dir = proj / ".opencode"
+            cfg_dir.mkdir()
+            (cfg_dir / "cognitive-mode.json").write_text('{"mode": "relay"}', encoding="utf-8")
+
+        origin = {"Origin": base, "X-Requested-With": "brain-viewer"}
+        with httpx.Client(base_url=base, timeout=10.0) as cookie:
+            login = cookie.post("/api/login", json={"username": "admin", "password": "secret-pass"})
+            assert login.status_code == 200, login.text
+            sessions = {}
+            for name, proj in (("a", proj_a), ("b", proj_b)):
+                created = cookie.post("/api/sessions", json={"harness": "agy", "title": f"relay {name}"}, headers=origin)
+                assert created.status_code == 201, created.text
+                sid = created.json()["session"]["session_id"]
+                bound = cookie.patch(
+                    f"/api/sessions/{sid}",
+                    json={"project_root": str(proj)},
+                    headers=origin,
+                )
+                assert bound.status_code == 200, bound.text
+                sessions[name] = sid
+
+            monkeypatch.delenv("COGNITIVE_MODE", raising=False)
+            monkeypatch.delenv("BRAIN_VIEWER_TOKEN", raising=False)
+            monkeypatch.setenv("BRAIN_VIEWER_URL", base)
+            monkeypatch.setenv("BRAIN_VIEWER_TOKEN_FILE", str(token_path))
+            monkeypatch.setenv("BRAIN_RELAY_TIMEOUT_S", "20")
+
+            call = bridge.brain_turn.fn if hasattr(bridge.brain_turn, "fn") else bridge.brain_turn
+            discovery = call(
+                "DISCOVERY-TURN",
+                project_root=str(proj_a),
+                include_bundle=False,
+                session_id="relay-live-a",
+            )
+            assert discovery["status"] == "XML_EXTRACTED", discovery
+            inbox = proj_a / discovery["relay"]["inbox_relpath"]
+            assert inbox.is_file()
+            assert stat.S_IMODE(inbox.stat().st_mode) == 0o600
+            assert discovery["relay"]["trigger_text"].startswith("Execute relay handoff tasks/.relay/inbox/")
+            assert (proj_a / discovery["output_address"]).is_file()
+            assert token not in json.dumps(discovery)
+
+            resolved = cookie.get(
+                "/api/projects/resolve",
+                params={"project_root": str(proj_a)},
+                headers={"Authorization": f"Bearer {token}"},
+            )
+            # Cookie client may also send the session cookie. Inspect messages with bearer separately.
+            bearer = httpx.Client(base_url=base, timeout=10.0)
+            try:
+                snap = bearer.get(
+                    f"/api/sessions/{sessions['a']}",
+                    headers={"Authorization": f"Bearer {token}"},
+                )
+                assert snap.status_code == 200, snap.text
+                user_msgs = [m for m in snap.json()["messages"] if m.get("role") == "user"]
+                assert user_msgs[-1]["sender"] == "hands"
+            finally:
+                bearer.close()
+            transcripts = list((proj_a / "tasks" / ".sessions").rglob("transcript.jsonl"))
+            assert transcripts == []
+
+            hotfix = call(
+                "HOTFIX-TURN",
+                project_root=str(proj_a),
+                include_bundle=False,
+                session_id="relay-live-a",
+            )
+            assert hotfix["status"] == "XML_EXTRACTED", hotfix
+            assert hotfix["relay"]["classification"]["kind"] == "HANDS_HOTFIX"
+            hotfix_inbox = proj_a / hotfix["relay"]["inbox_relpath"]
+            assert hotfix_inbox.is_file()
+            assert stat.S_IMODE(hotfix_inbox.stat().st_mode) == 0o600
+            assert hotfix["relay"]["trigger_text"].startswith(
+                "Execute relay handoff tasks/.relay/inbox/"
+            )
+
+            blocked = call(
+                "IMPLEMENT-TURN",
+                project_root=str(proj_a),
+                include_bundle=False,
+                session_id="relay-live-a",
+            )
+            assert blocked["status"] == "REPORT"
+            assert blocked["xml_blocks"] == []
+            assert blocked["diagnostics"]["code"] == "RELAY_APPROVAL_REQUIRED"
+            assert blocked["relay"]["gate_required"] is True
+            raw = json.loads((proj_a / blocked["output_address"]).read_text(encoding="utf-8"))
+            assert "hands_implementation_task" in raw["full_output"]
+
+            approved = cookie.post(
+                f"/api/sessions/{sessions['a']}/prompt",
+                json={"text": "Approved"},
+                headers=origin,
+            )
+            assert approved.status_code == 202, approved.text
+            approval_turn = approved.json()["turn_id"]
+            relay_cfg = relay_v2.RelayConfig(
+                base_url=base,
+                token=token,
+                token_source="test",
+                timeout_s=20.0,
+                max_prompt_chars=400_000,
+            )
+            with relay_v2.RelayV2Client(relay_cfg) as relay_client:
+                turn_data, wait_err = relay_client.wait_for_turn(sessions["a"], approval_turn)
+                assert wait_err is None, wait_err
+                assert turn_data is not None
+                assert turn_data["turn"]["status"] == "done"
+                assistant_message_id = str(
+                    (turn_data.get("assistant_message") or {}).get("message_id") or ""
+                )
+                assert assistant_message_id
+                export_data, export_err = relay_client.export_handoff(
+                    sessions["a"], assistant_message_id
+                )
+            assert export_err is None, export_err
+            assert export_data is not None
+            assert export_data["ok"] is True
+            approved_inbox = proj_a / str(export_data["inbox_relpath"])
+            assert approved_inbox.is_file()
+            assert stat.S_IMODE(approved_inbox.stat().st_mode) == 0o600
+
+            hijack = call(
+                "IMPLEMENT-TURN",
+                project_root=str(proj_a),
+                include_bundle=False,
+                session_id="relay-live-a",
+            )
+            assert hijack["status"] == "REPORT"
+            assert hijack["xml_blocks"] == []
+            assert hijack["diagnostics"]["code"] == "RELAY_APPROVAL_REQUIRED"
+            assert hijack["relay"]["gate_required"] is True
+            hijack_raw = json.loads((proj_a / hijack["output_address"]).read_text(encoding="utf-8"))
+            assert "hands_implementation_task" in hijack_raw["full_output"]
+
+            results: dict[str, dict] = {}
+
+            def _call_hold():
+                results["hold"] = call(
+                    "HOLD-TURN",
+                    project_root=str(proj_a),
+                    include_bundle=False,
+                    session_id="relay-live-a",
+                )
+
+            holder = threading.Thread(target=_call_hold)
+            holder.start()
+            assert entered.wait(8)
+            busy = call(
+                "DISCOVERY-TURN",
+                project_root=str(proj_a),
+                include_bundle=False,
+                session_id="relay-live-a",
+            )
+            assert busy["diagnostics"]["code"] == "RELAY_SESSION_BUSY"
+            hold.set()
+            holder.join(10)
+            assert not holder.is_alive()
+            assert results["hold"]["status"] == "REPORT"
+            assert results["hold"]["diagnostics"]["code"] is None
+            assert results["hold"]["output"] == "held turn finished"
+
+            pair: dict[str, dict] = {}
+
+            def _call_project(key: str, root: Path):
+                pair[key] = call(
+                    "DISCOVERY-TURN",
+                    project_root=str(root),
+                    include_bundle=False,
+                    session_id=f"relay-live-{key}",
+                )
+
+            t_a = threading.Thread(target=_call_project, args=("a2", proj_a))
+            t_b = threading.Thread(target=_call_project, args=("b2", proj_b))
+            t_a.start()
+            t_b.start()
+            t_a.join(15)
+            t_b.join(15)
+            assert pair["a2"]["status"] == "XML_EXTRACTED", pair["a2"]
+            assert pair["b2"]["status"] == "XML_EXTRACTED", pair["b2"]
+            inbox_a = (proj_a / pair["a2"]["relay"]["inbox_relpath"]).resolve()
+            inbox_b = (proj_b / pair["b2"]["relay"]["inbox_relpath"]).resolve()
+            assert str(inbox_a).startswith(str(proj_a.resolve()))
+            assert str(inbox_b).startswith(str(proj_b.resolve()))
+            assert inbox_a != inbox_b
+            _ = resolved
+    finally:
+        hold.set()
+        uv_server.should_exit = True
+        thread.join(8)
```
<!-- END_GIT_DIFF -->
