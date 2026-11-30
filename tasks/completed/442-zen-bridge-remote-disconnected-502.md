# Task 442: zen-bridge drops socket on RemoteDisconnected, breaking Brain turns

**File:** `tasks/qa/442-zen-bridge-remote-disconnected-502.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 66351e1..beb9617 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -18,6 +18,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 - **META 439 — custom-context tool contract hardening:** `Parse.Cloud.define`/`job` registrations are now first-class `sym:<file>#<name>` graph nodes with exact-match ranking ahead of token-overlap seeds; the same bounded extractor also covers the top named serverless/BaaS styles — Firebase Functions v1/v2, AWS Lambda CommonJS handlers, and Convex server functions — while anonymous default-export handlers (Supabase Edge Functions, Appwrite, Cloudflare Workers) remain file-level nodes with the gap documented. `explain_node` accepts exactly one of `label`, `id` or `node_id` with explicit conflict/ambiguity/miss results; `extract_signatures` keeps `file_path` canonical with a `path` alias and truthful truncation fields; injected `Factual Git Diff` lines are whitespace-clean in both `stage_and_inject_diff` and `qa_transition` with `skip_add` and ZAC unchanged. Slice README/DECISIONS gained ADR-016 and both `code-search` skill copies were synced. Verified with RTK-prefixed pytest suites plus `git diff --check` and `git diff --cached --check`.

+- **zen-bridge: answer `502 BadGatewayError` JSON on an upstream peer close (`RemoteDisconnected`) or a truncated response (`IncompleteRead`) instead of dropping the caller socket (Task 442, issue 36):** extended `ProxyHandler._proxy` with `(ConnectionResetError, http.client.HTTPException)` and an `OSError` backstop after the existing timeout handler, preserving 504 timeout and 502 URLError classifications. Added `tests/test_zen_bridge.py` covering peer disconnect, truncated read, timeout, and URLError classification guards. Recorded ADR-011 and updated the zen-bridge README failure contract. Live `~/.config/opencode/zen-bridge/proxy.py` sync and `zen-bridge` service restart remain a post-deploy Manager/Hands action after QA.
+
 ## [9.97.0] - 2026-11-27

 ### Changed
diff --git a/tests/test_zen_bridge.py b/tests/test_zen_bridge.py
new file mode 100644
index 0000000..93763f8
--- /dev/null
+++ b/tests/test_zen_bridge.py
@@ -0,0 +1,192 @@
+"""Regression tests for the zen-bridge failure contract (Task 442).
+
+Why this file exists
+--------------------
+`zen-bridge/README.md` and ADR-005 state one invariant: every failure answers
+with a parseable JSON error, never with a dropped socket. The Brain Bridge
+reads that body to decide whether to retry or give up.
+
+An upstream peer close (`http.client.RemoteDisconnected`) or a truncated HTTP
+response (`http.client.IncompleteRead`) is not a `urllib.error.URLError`. Both
+escaped the three `except` clauses in `ProxyHandler._proxy`, the handler died,
+Python closed the socket with no status line, and the caller reported
+"Server disconnected without sending a response".
+
+Design notes
+------------
+* The module is loaded from its file path with `importlib` because the
+  directory name `zen-bridge` contains a hyphen and is not importable.
+* Importing the module does NOT bind a socket; binding happens only inside
+  `main()`. The test therefore owns the listener and the kernel picks the port.
+* The request is driven with `http.client.HTTPConnection`, not `urllib`, because
+  `urllib` raises `HTTPError` on any 5xx and would hide the assertion.
+* Only the module-level `OPENER` is replaced. The real handler, the real write
+  path, the real status line and the real body are exercised.
+"""
+
+from __future__ import annotations
+
+import http.client
+import importlib.util
+import json
+import sys
+import threading
+import urllib.error
+from pathlib import Path
+from types import SimpleNamespace
+
+import pytest
+
+REPO_ROOT = Path(__file__).resolve().parents[1]
+PROXY_PATH = REPO_ROOT / "zen-bridge" / "proxy.py"
+
+
+def _load_proxy_module():
+    """Load zen-bridge/proxy.py as a module without importing a package."""
+    if not PROXY_PATH.is_file():
+        pytest.skip(f"zen-bridge proxy not present at {PROXY_PATH}")
+    spec = importlib.util.spec_from_file_location(
+        "zen_bridge_proxy_under_test", PROXY_PATH
+    )
+    module = importlib.util.module_from_spec(spec)
+    # Register before exec so module-level introspection finds itself.
+    sys.modules[spec.name] = module
+    spec.loader.exec_module(module)
+    return module
+
+
+@pytest.fixture(scope="module")
+def zb_module():
+    """The proxy module under test, loaded once per test module."""
+    return _load_proxy_module()
+
+
+@pytest.fixture
+def zb_bridge_server(zb_module):
+    """Serve the real handler on an ephemeral loopback port for one test."""
+    server = zb_module.ThreadingProxy(("127.0.0.1", 0), zb_module.ProxyHandler)
+    thread = threading.Thread(target=server.serve_forever, daemon=True)
+    thread.start()
+    try:
+        yield server.server_address[0], server.server_address[1]
+    finally:
+        server.shutdown()
+        server.server_close()
+        thread.join(timeout=5)
+
+
+def _post(bridge_endpoint, path="/v1/responses"):
+    """POST a small JSON body and return (status, headers, raw body)."""
+    host, port = bridge_endpoint
+    conn = http.client.HTTPConnection(host, port, timeout=10)
+    try:
+        body = json.dumps({"model": "test-model", "input": "ping"}).encode()
+        conn.request(
+            "POST",
+            path,
+            body=body,
+            headers={
+                "Content-Type": "application/json",
+                "Authorization": "Bearer test-key",
+            },
+        )
+        response = conn.getresponse()
+        return response.status, dict(response.getheaders()), response.read()
+    finally:
+        conn.close()
+
+
+class _RaisingOpener:
+    """Opener stand-in whose open() raises the supplied exception."""
+
+    def __init__(self, exc):
+        self._exc = exc
+
+    def open(self, request, timeout=None):
+        raise self._exc
+
+
+class _TruncatedContext:
+    """Context manager whose response object fails on read()."""
+
+    def __init__(self, exc):
+        self._exc = exc
+
+    def __enter__(self):
+        def _raise_read():
+            raise self._exc
+
+        # status/headers are never reached because read() fails first, but the
+        # shapes are supplied so the double stays honest if the order changes.
+        return SimpleNamespace(read=_raise_read, status=200, headers={})
+
+    def __exit__(self, *exc_info):
+        return False
+
+
+class _TruncatedStream:
+    """Opener stand-in returning a response that dies mid-body."""
+
+    def __init__(self, exc):
+        self._exc = exc
+
+    def open(self, request, timeout=None):
+        return _TruncatedContext(self._exc)
+
+
+def test_remote_disconnected_answers_502_json(zb_module, zb_bridge_server, monkeypatch):
+    """A peer close at OPENER.open must answer 502 BadGatewayError JSON."""
+    exc = http.client.RemoteDisconnected(
+        "Remote end closed connection without response"
+    )
+    monkeypatch.setattr(zb_module, "OPENER", _RaisingOpener(exc))
+
+    status, headers, body = _post(zb_bridge_server)
+
+    assert status == 502, f"expected 502, got {status}: {body!r}"
+    assert headers.get("Content-Type") == "application/json"
+    payload = json.loads(body)
+    assert payload["error"] == "BadGatewayError"
+    assert "Remote end closed" in payload["message"]
+    assert int(headers["Content-Length"]) == len(body)
+
+
+def test_truncated_upstream_read_answers_502_json(
+    zb_module, zb_bridge_server, monkeypatch
+):
+    """A truncated body at resp.read() must answer 502, not drop the socket."""
+    exc = http.client.IncompleteRead(b'{"partial":', 42)
+    monkeypatch.setattr(zb_module, "OPENER", _TruncatedStream(exc))
+
+    status, headers, body = _post(zb_bridge_server)
+
+    assert status == 502, f"expected 502, got {status}: {body!r}"
+    assert json.loads(body)["error"] == "BadGatewayError"
+
+
+def test_timeout_still_answers_504(zb_module, zb_bridge_server, monkeypatch):
+    """Classification guard: a timeout must stay 504 and never become 502.
+
+    TimeoutError is an OSError subclass. If a future edit puts a broader clause
+    ahead of the timeout clause, this test fails instead of production silently
+    reporting a stall as a gateway error.
+    """
+    monkeypatch.setattr(
+        zb_module, "OPENER", _RaisingOpener(TimeoutError("read timed out"))
+    )
+
+    status, headers, body = _post(zb_bridge_server)
+
+    assert status == 504, f"expected 504, got {status}: {body!r}"
+    assert json.loads(body)["error"] == "GatewayTimeout"
+
+
+def test_urlerror_still_answers_502(zb_module, zb_bridge_server, monkeypatch):
+    """Classification guard: an unreachable upstream stays 502 BadGatewayError."""
+    exc = urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))
+    monkeypatch.setattr(zb_module, "OPENER", _RaisingOpener(exc))
+
+    status, headers, body = _post(zb_bridge_server)
+
+    assert status == 502, f"expected 502, got {status}: {body!r}"
+    assert json.loads(body)["error"] == "BadGatewayError"
\ No newline at end of file
diff --git a/zen-bridge/DECISIONS.md b/zen-bridge/DECISIONS.md
index 0ba1135..0260d1a 100644
--- a/zen-bridge/DECISIONS.md
+++ b/zen-bridge/DECISIONS.md
@@ -203,3 +203,38 @@ journal. No new env knobs. Install/restart remain Manager actions.
 - **Alternatives considered:** (a) keep the name and only document the role — rejected, the rename was a direct Manager instruction; (b) set `http_proxy` in the unit instead of bridge-specific keys — rejected, a global value would capture unrelated outbound calls made by the same process.
 - **Consequences:** the Brain -> bridge leg stays a direct loopback call even when the host sets a global proxy; only the bridge -> gateway leg can be tunnelled. Operators must use the new key names; the legacy body-cap alias stays for one cycle.
 - **Rollback:** revert the rename commit and restore the previous unit; no data or protocol change is involved.
+
+## [2026-11-30] ADR-011: peer disconnect answers 502 instead of dropping the socket
+
+- **Context:** Three Brain turns on 2026-11-30 ended in terminal
+  `PROVIDER_ERROR` with "Server disconnected without sending a response". The
+  bridge journal carried `http.client.RemoteDisconnected` tracebacks at the
+  `OPENER.open` call inside `ProxyHandler._proxy`. That handler caught
+  `HTTPError`, `URLError` and `(TimeoutError, socket.timeout)` only.
+  `RemoteDisconnected` derives from `ConnectionResetError` and
+  `http.client.HTTPException`; `IncompleteRead`, raised by `resp.read()` on a
+  truncated body, derives from `HTTPException` too. Neither is a `URLError`, so
+  both escaped, the handler died, and the socket closed with no status line —
+  the exact failure ADR-005 set out to eliminate.
+- **Decision:** Extend the catch set in `_proxy` with
+  `(ConnectionResetError, http.client.HTTPException)` answering 502
+  `BadGatewayError` in the same JSON envelope as the `URLError` path, plus an
+  `OSError` backstop answering the same envelope. Clause order stays
+  authoritative: `HTTPError`, then `URLError`, then
+  `(TimeoutError, socket.timeout)` for 504, then the peer-disconnect clause,
+  then `OSError`. `TimeoutError` and `URLError` are both `OSError` subclasses,
+  so any broader clause placed earlier would reclassify a 504 timeout as a 502
+  gateway error. `import http.client` returns to the module: the 2026-11-27
+  cleanup removed it as unused and it is used again.
+- **Consequences:** No transport exception can escape `do_POST` unseen. The
+  caller always receives a JSON status, which is the invariant the README
+  failure contract and ADR-005 already stated: never drop the socket.
+  Regression coverage lands in `tests/test_zen_bridge.py`, which also pins the
+  504 timeout classification and the 502 `URLError` classification, so a
+  future clause reorder fails the suite instead of production.
+  `socket.timeout` stays in the tuple although it is an alias of `TimeoutError`
+  since Python 3.10, because the deployed interpreter may be older.
+- **Rollback:** Revert the two clauses and the `import http.client` line in
+  `zen-bridge/proxy.py`, delete `tests/test_zen_bridge.py`, copy the previous
+  file to `~/.config/opencode/zen-bridge/`, then
+  `systemctl --user restart zen-bridge`.
diff --git a/zen-bridge/README.md b/zen-bridge/README.md
index 20e4f6d..4ed7376 100644
--- a/zen-bridge/README.md
+++ b/zen-bridge/README.md
@@ -21,15 +21,16 @@ Every failure answers with a parseable JSON error, never with a dropped
 socket. This matters because the Brain Bridge reads the body to decide
 whether to retry or to give up.

-| Case                                       | Status              | Error type                |
-| ------------------------------------------ | ------------------- | ------------------------- |
-| upstream did not answer inside the timeout | 504                 | `GatewayTimeout`          |
-| upstream unreachable (egress, TLS, DNS)    | 502                 | `BadGatewayError`         |
-| request body over the cap                  | 413                 | `PayloadTooLarge`         |
-| malformed or short request body            | 400                 | `BadRequest`              |
-| model owned by another mount               | 404                 | `ModelNotServedHere`      |
-| path matches no configured mount           | 404                 | `UnknownRoute`            |
-| stream ended without its terminal event    | 200 + in-band event | `UpstreamStreamTruncated` |
+| Case                                                  | Status              | Error type                |
+| ----------------------------------------------------- | ------------------- | ------------------------- |
+| upstream did not answer inside the timeout            | 504                 | `GatewayTimeout`          |
+| upstream unreachable (egress, TLS, DNS)               | 502                 | `BadGatewayError`         |
+| upstream closed the connection or sent malformed HTTP | 502                 | `BadGatewayError`         |
+| request body over the cap                             | 413                 | `PayloadTooLarge`         |
+| malformed or short request body                       | 400                 | `BadRequest`              |
+| model owned by another mount                          | 404                 | `ModelNotServedHere`      |
+| path matches no configured mount                      | 404                 | `UnknownRoute`            |
+| stream ended without its terminal event               | 200 + in-band event | `UpstreamStreamTruncated` |

 The last row is the one that cannot use a status: the status line is
 already on the wire, so the failure is reported inside the stream itself.
@@ -72,9 +73,10 @@ the response body are never written to the log.
 - `proxy.py` — the whole server (`BaseHTTPRequestHandler` + `ThreadingHTTPServer`, stdlib only).
 - `pyproject.toml` — no runtime dependencies; exists so the venv is built by `uv`.
 - `README.md` / `DECISIONS.md` — this slice's docs and ADRs.
-- Tests: `tests/test_zen_bridge.py` is not present yet; bridge behaviour is
-  covered indirectly by the Brain suites. Creating the slice-local suite is
-  open follow-up work.
+- Tests: `tests/test_zen_bridge.py` covers the failure contract — a peer
+  disconnect and a truncated body answer 502, a timeout answers 504, and an
+  unreachable upstream answers 502. Run it with
+  `uv run --project mcp-brain-bridge --with pytest pytest tests/test_zen_bridge.py -q`.

 ## Configuration

diff --git a/zen-bridge/proxy.py b/zen-bridge/proxy.py
index 8976c8c..411bf2e 100755
--- a/zen-bridge/proxy.py
+++ b/zen-bridge/proxy.py
@@ -30,6 +30,7 @@ Endpoints:

 from __future__ import annotations

+import http.client
 import os
 import re
 import secrets
@@ -464,6 +465,45 @@ class ProxyHandler(BaseHTTPRequestHandler):
             self.end_headers()
             self.wfile.write(payload)
             return
+
+        except (ConnectionResetError, http.client.HTTPException) as exc:
+            # Peer closed the exchange mid-flight, or spoke malformed HTTP.
+            # Neither is a URLError, so without this clause the exception
+            # escapes the handler, Python closes the socket with no status
+            # line, and the caller reports "Server disconnected without
+            # sending a response". Answering keeps the README failure
+            # contract: every failure is a parseable JSON error.
+            payload = (
+                '{"error":"BadGatewayError","message":"'
+                + str(exc).replace('"', "'")
+                + '"}'
+            ).encode()
+            self.send_response(502)
+            self.send_header("Content-Type", "application/json")
+            self.send_header("Content-Length", str(len(payload)))
+            self.send_header("Connection", "close")
+            self.end_headers()
+            self.wfile.write(payload)
+            return
+
+        except OSError as exc:
+            # Backstop for every remaining transport failure (TLS errors,
+            # dangling sockets, anything OSError-shaped). The clauses above
+            # stay authoritative for their own classifications: TimeoutError
+            # and URLError are OSError subclasses, so they are matched first
+            # and keep their 504 and 502 meanings.
+            payload = (
+                '{"error":"BadGatewayError","message":"'
+                + str(exc).replace('"', "'")
+                + '"}'
+            ).encode()
+            self.send_response(502)
+            self.send_header("Content-Type", "application/json")
+            self.send_header("Content-Length", str(len(payload)))
+            self.send_header("Connection", "close")
+            self.end_headers()
+            self.wfile.write(payload)
+            return
         self.send_response(status)
         for key, value in _strip_bad_response_headers(resp_headers).items():
             if key.lower() in (
```
<!-- END_GIT_DIFF -->
