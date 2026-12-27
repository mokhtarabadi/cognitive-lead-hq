# Task 508: Clean-room brain_turn v2 relay client over brain-viewer API v2

**File:** `tasks/completed/508-clean-room-brain-turn-v2-relay-client.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-27T06:41:47Z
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
- **Closure test-gate check:** `AGENTS.md` and `docs/conventions.md` were searched for a full-suite closure command. Neither file names one, so no extra suite was invented. Closure relies on the already-recorded passing runs: `tests/test_brain_preflight.py` + `tests/test_brain_relay_v2.py` 40 passed, `tests/test_brain_bridge.py` + `tests/test_stage_prompts.py` + `tests/test_brain_viewer.py` 426 passed, and `scripts/check_docs_sync.py` `docs-sync: OK`.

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
- Closure gates recorded before the completed-lane move:
  - QA Engineer Round 2 verdict: `QA_PASSED` (Round 1 items `F1`–`F3` and `M1` verified closed).
  - Code Reviewer final review verdict: `PO_REVIEW_PENDING` (technically approved, zero blockers).
  - Manager closure approval: standalone literal `Approved for closure` recorded at `2026-12-27T06:40:11Z` (`2026-12-27T07:40:11+01:00`).
  - `AGENTS.md` and `docs/conventions.md` name no additional full-suite closure command.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `97100449f3fd0582e7ee60eb46eea8345adec7c4`
<!-- END_GIT_DIFF -->
