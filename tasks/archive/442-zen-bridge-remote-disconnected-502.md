# Task 442: zen-bridge drops socket on RemoteDisconnected, breaking Brain turns

**File:** `tasks/completed/442-zen-bridge-remote-disconnected-502.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-11-30T14:53:56Z
**Submitted:** 2026-11-30T14:10:57Z
**Started:** 2026-11-30T13:44:16Z

## Goal

Fix zen-bridge so an upstream `http.client.RemoteDisconnected` (or similar peer disconnect) returns a structured `502 BadGatewayError` JSON response instead of dropping the caller socket.

## Manager's Notes

- GitHub issue: https://github.com/mokhtarabadi/cognitive-lead-hq/issues/36
- Issue title: "zen-bridge drops socket on RemoteDisconnected, breaking Brain turns"
- Observed: three Brain turns on 2026-11-30 returned terminal `PROVIDER_ERROR` with "Server disconnected without sending a response"; zen-bridge journal showed `RemoteDisconnected` tracebacks at `proxy.py:417` in `OPENER.open`.
- Root cause: `proxy.py` catches `HTTPError`, `URLError`, and `(TimeoutError, socket.timeout)` but not `RemoteDisconnected`/`ConnectionResetError`/`http.client.HTTPException`. `RemoteDisconnected` MRO includes `ConnectionResetError` and `BadStatusLine`/`HTTPException`, so it escapes and the socket is dropped.
- Fix must preserve the failure contract in `zen-bridge/README.md` and ADR-005: every failure answers with a parseable JSON error, never a dropped socket.
- Apply patch to repo source of truth `zen-bridge/proxy.py`; also sync live copy `~/.config/opencode/zen-bridge/proxy.py` and restart `zen-bridge.service` only after verification as needed by deployment flow.
- Add regression test and ADR update.

## Local TODOs

- [x] Create task and move to in-progress
- [x] Add failing regression test for RemoteDisconnected returning 502 BadGatewayError JSON
- [x] Patch `zen-bridge/proxy.py` to catch peer disconnect/HTTPException transport failures and return structured 502
- [x] Add `import http.client` and keep existing 504/502/400/413 classifications unchanged
- [x] Update `zen-bridge/DECISIONS.md` with ADR for the extended catch set
- [x] Update `zen-bridge/README.md` if failure contract table needs peer-disconnect clarity
- [x] Run targeted tests and record verification evidence
- [ ] Sync live `~/.config/opencode/zen-bridge/proxy.py` and restart zen-bridge service if approved/required (post-deploy, Manager/Hands deploy action after QA/approval)
- [x] Stage, lint, QA transition

## Acceptance Criteria

- [x] A `RemoteDisconnected` (or equivalent peer disconnect) from `OPENER.open` yields HTTP 502 with JSON `{"error":"BadGatewayError",...}` and no dropped socket/traceback path.
- [x] Existing classifications remain unchanged: upstream stall/timeout -> 504 `GatewayTimeout`; refused connection/URLError -> 502 `BadGatewayError`; malformed body -> 400; over-cap body -> 413; wrong/unknown route behavior remains as currently defined.
- [x] A regression test drives a mocked opener that raises `RemoteDisconnected` and asserts the 502 JSON response body.
- [ ] A live Brain `brain_turn` smoke completes without `PROVIDER_ERROR` under a simple prompt shape after the fix is deployed. (Post-deploy gate: live `~/.config/opencode/zen-bridge/proxy.py` sync and `zen-bridge` service restart are outside this run; verify after deploy.)
- [x] A new ADR in `zen-bridge/DECISIONS.md` records the extended catch set and the "never drop the socket" invariant.

## Verification Evidence

- **Test command:** `rtk test uv run --project mcp-brain-bridge --with pytest pytest tests/test_zen_bridge.py -q`
- **Expected result:** New RemoteDisconnected regression test passes; existing zen-bridge tests in scope pass.
- **Actual result (red, before patch):** `2 failed, 2 passed in 1.68s`, exit 1. Failed: `test_remote_disconnected_answers_502_json`, `test_truncated_upstream_read_answers_502_json` with `http.client.RemoteDisconnected: Remote end closed connection without response` (no HTTP response from proxy).
- **Actual result (green, after patch):** `4 passed in 1.62s`, exit 0.
- **Exit code:** 1 (red gate), 0 (green gate)
- **Compile gates:** `python3 -m py_compile zen-bridge/proxy.py` exit 0; `python3 -m py_compile tests/test_zen_bridge.py` exit 0.
- **Grep gates:** `grep -n "^import http.client" zen-bridge/proxy.py` -> `33:import http.client` (1 match); `grep -c "BadGatewayError" zen-bridge/proxy.py` -> `3`; `grep -c "BadGatewayError" zen-bridge/README.md` -> `2`; `grep -c "not present yet" zen-bridge/README.md` -> `0`; `grep -c "ADR-011" zen-bridge/DECISIONS.md` -> `1`; `grep -c "dropping the caller socket" CHANGELOG.md` -> `1`.
- **Exception order (_proxy fetch block):** `urllib.error.HTTPError` (422), `urllib.error.URLError` (426), `(TimeoutError, socket.timeout)` (455), `(ConnectionResetError, http.client.HTTPException)` (469), `OSError` (489).
- **AC4 post-deploy note:** Live `brain_turn` smoke is a post-deploy gate owned by Manager/Hands deploy action. Live copy `~/.config/opencode/zen-bridge/proxy.py` sync and `zen-bridge.service` restart are outside this run's workspace; verify AC4 after deploy.

### QA fix round 2 (rejection on V1/V2/M1/M2/M3)

- **Red run:** `rtk test uv run --project mcp-brain-bridge --with pytest pytest tests/test_zen_bridge.py -q` -> `1 failed, 5 passed in 3.17s`, exit 1. Failed: `test_oserror_backstop_keeps_json_parseable` (json.loads raised on invalid escape/control char in hand-built envelope). `test_malformed_status_line_answers_502_json` passed as expected.
- **Green run:** same command -> `6 passed in 2.65s`, exit 0.
- **Compile:** `python3 -m py_compile zen-bridge/proxy.py` exit 0; `python3 -m py_compile tests/test_zen_bridge.py` exit 0.
- **Grep gates:** `grep -n "^import json" zen-bridge/proxy.py` -> `34:import json` (1 match); `grep -c "json.dumps(" zen-bridge/proxy.py` -> `2`; `grep -c "BadGatewayError" zen-bridge/proxy.py` -> `3`; exception order in _proxy fetch block: HTTPError, URLError, (TimeoutError, socket.timeout), (ConnectionResetError, http.client.HTTPException), OSError; `grep -c "rtk test uv run --project mcp-brain-bridge" zen-bridge/README.md` -> `1`; `grep -c "not string concatenation" zen-bridge/DECISIONS.md` -> `1`.
- **QA note N2 deferred:** Identical escaping flaw in pre-existing `URLError` branch is deliberately deferred and belongs to a follow-up task.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Over-broad exception handling could mask unrelated bugs or change response classification; patching live proxy without restart leaves old behavior running.
- **Rollback plan:** Revert `zen-bridge/proxy.py`, `zen-bridge/DECISIONS.md`, README/test changes, restore previous live `~/.config/opencode/zen-bridge/proxy.py`, and restart `zen-bridge.service`.

---

## Execution Log & Reasoning

- **Autopilot flow:** Task created from GitHub issue 36, claimed to `tasks/in-progress/`, Brain plan obtained and Manager-approved via question tool. Brain implementation XML executed.
- **Root cause:** `ProxyHandler._proxy` caught `HTTPError`, `URLError`, and `(TimeoutError, socket.timeout)` but not `http.client.RemoteDisconnected`/`ConnectionResetError`/`http.client.HTTPException`. Peer disconnects during `OPENER.open()` or `resp.read()` escaped, dropping the caller socket with no HTTP response.
- **Fix (`zen-bridge/proxy.py`):** Re-added `import http.client`. Added `except (ConnectionResetError, http.client.HTTPException)` returning 502 `BadGatewayError` JSON, then an `OSError` backstop returning 502. Clause order preserved so `TimeoutError`/`URLError` keep 504/502 classifications.
- **Tests (`tests/test_zen_bridge.py`):** New regression suite loads proxy via `importlib`, binds `ThreadingHTTPServer` on port 0, monkeypatches `OPENER`. Covers RemoteDisconnected -> 502, IncompleteRead on read -> 502, TimeoutError -> 504 guard, URLError -> 502 guard.
- **Docs:** Added ADR-011 to `zen-bridge/DECISIONS.md`; updated `zen-bridge/README.md` failure contract table and Tests bullet; appended CHANGELOG Unreleased Fixed entry via Parse-Then-Append.
- **Verification:** Red `rtk test ... tests/test_zen_bridge.py -q` = 2 failed, 2 passed (exit 1); green = 4 passed (exit 0); py_compile both files exit 0; grep gates match expected counts/order.
- **AC4 pending deploy:** Live `~/.config/opencode/zen-bridge/proxy.py` sync and `zen-bridge.service` restart are post-deploy actions; live `brain_turn` smoke must be verified after deploy before closure.
- **QA round 2:** Brain QA returned QA_PASSED (hotfix V1-V2-M1-M2-M3 closed).
- **Code Review:** Brain Code Reviewer returned VERDICT: PO_REVIEW_PENDING (technical approval; non-blocking nits R1-R3; AC4 remains post-deploy gate).
- **Manager closure approval:** "approved for closure" (received 2026-11-30; AC4 remains unchecked pending live deploy/smoke).
- **Manager closure approval (verbatim):** "approved for closure"
- **AC4 deferred:** live `brain_turn` smoke runs after the Manager syncs `zen-bridge/proxy.py` to `~/.config/opencode/` and restarts the service. Post-deploy gate, not a code defect.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `cd080a678c32f60c99749aa1a239990f84f76b2f`
<!-- END_GIT_DIFF -->
