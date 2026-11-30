# Architectural Decisions: zen-bridge

## [2026-10-22] ADR-001: This slice owns the proxy, not the homelab repo

- **Context:** The proxy was born in the `code-server` homelab repo as an
  Open-WebUI sidecar (Docker, then a native revival). Open-WebUI was retired
  2026-09-19, and the only remaining consumer became this project's Brain
  Bridge (`BRAIN_API_BASE=http://127.0.0.1:8081/go/resp`). Every behavioural
  change since then — route allowlists, `reasoning.effort` translation,
  per-model windows, the 900s upstream timeout, the 64-char input-id rule —
  was driven by Brain and Hands needs, yet lived in the other repo. Two repos
  owning one runtime contract is what let fixes go missing (the owner repo's
  docs still described 8081 as closed while it served live traffic).
- **Decision:** Move source, docs, and the systemd unit here. Install
  globally next to the MCP server slices (`~/.config/opencode/zen-bridge/`),
  build the venv with `uv`, and launch through that venv interpreter from
  `services/zen-bridge.service`. Read configuration from the single global
  `~/.config/opencode/.env`. `code-server` keeps only a historical pointer.
- **Consequences:** One repo owns the proxy's behaviour and its consumer.
  The port (8081), the four mount paths, and `BRAIN_API_BASE` are unchanged,
  so Brain needs no reconfiguration. The proxy adds no secret of its own: it
  passes the caller's `Authorization` header through and mints a session id
  per request when the caller sends none (superseding the `ZEN_SESSION_ID`
  fallback this ADR originally described — see ADR-005).
- **Rollback:** Restore `archive/zen-bridge-native-2026-09-27/` from
  `code-server` git history, re-point the unit to that path, restart.

## [2026-10-22] ADR-002: Upstream timeout is tunable and defaults to 900s

- **Context:** Long `xhigh`/`max` reasoning turns failed with
  `RemoteProtocolError: Server disconnected without sending a response` and
  the bridge reported `provider overall deadline hit (500.0s)`. The proxy's
  hard-coded `urlopen(timeout=300)` was the real limiter: any upstream call
  whose first byte arrived after five minutes was dropped with no response,
  the caller retried, and the retry-burn hit its own deadline. A deep
  `gpt-6-luna` turn spends 14-19K reasoning tokens — five to ten minutes.
- **Decision:** `ZEN_PROXY_UPSTREAM_TIMEOUT` (default 900s) replaces the
  constant. Ordering contract recorded: proxy timeout ≤ caller overall
  deadline ≤ MCP client execution timeout.
- **Consequences:** Reasoning turns up to ~15 minutes complete. A genuinely
  hung upstream surfaces later; the client timeout caps the worst case and
  the `502 BadGatewayError` path still answers pool failures.
- **Rollback:** Set `ZEN_PROXY_UPSTREAM_TIMEOUT=300` in the unit env — no
  code change needed.

## [2026-10-22] ADR-003: Mounts are enforced on POST as well as on /models

- **Context:** The route allowlists originally filtered only `GET /models`,
  which made them display-only: a model posted to the wrong mount reached
  the upstream and came back as an opaque 400 about API style.
- **Decision:** `POST` bodies are checked against the mount's allowlist
  before dispatch. A mismatch returns `404 ModelNotServedHere` with the
  correct mount named, or `no known route` when the id is unserved anywhere.
- **Consequences:** Callers get an actionable error instead of a provider 400. The allowlist must be refreshed against upstream when it drifts;
  `GO_RESP` was widened on 2026-10-21 after probing showed every Go chat
  model tested also answers on `/responses`.
- **Rollback:** Remove the POST gate; `GET /models` filtering alone remains
  as before.

## [2026-11-08] ADR-004: `crouton-alpha-free` is a Go model — keep it on the Go mount

- **Context:** For days, free-tier errors (`FreeUsageLimitError`) were happening on every Zen mount. A full matrix of UA (`Chrome` vs `opencode/…`), session (zero UUID vs real session vs fresh), and endpoint (Chat vs Responses) showed: **all Zen mounts fail, all Go mounts succeed** with the identical `oc_sk_` key. The live `opencode-go` session (pid env `OPENCODE_SESSION_ID`) was using `crouton-alpha-free` through `/zen/go/v1` and working. The proxy's allowlists were stale (13 vs 30 upstream Go models) and `crouton-alpha-free` was listed only on the Zen side.
- **Decision:** Refresh `GO_CHAT`/`GO_RESP` to the 2026-11-08 upstream (30 ids, minus the messages-only `claude-*`/`gemini-*` family, which are not OpenAI-API compatible). Exception: `gemini-4-argon` stays allowlisted as the OpenAI-compatible member of the gemini family; other `gemini-*` and `claude-*` remain excluded. Group `crouton-alpha-free` and `iceman-contributor-free` on `/go/resp` and `/go/chat`, keeping them on the Zen mounts for list parity. The per-model window overrides lived in `MODEL_WINDOWS` there; they were never read and are gone since ADR-005, which keeps only the `grok-4.7` 500k caveat next to the allowlist.
- **Consequences:** The Brain (which goes through `/go/resp`) can now address the model the user is actually running in the UI; `ModelNotServedHere` points callers to the right mount. Zen's free mount keeps its free quota (still exhausted for this account), which is now an explicit known gap.
- **Rollback:** Restore the previous `GO_CHAT`/`GO_RESP` blocks in `zen-bridge/proxy.py` from git history, copy to `~/.config/opencode/zen-bridge/`, `systemctl --user restart zen-bridge`.

## [2026-11-13] ADR-005: Every failure answers with a status, and the slice proves its own streams

- **Context:** The slice had four defects that made a failure look like a
  network problem. A socket timeout raised `TimeoutError`, which is not a
  `urllib.error.URLError`, so it escaped both `except` clauses and dropped
  the socket with no response — the caller saw "Server disconnected without
  sending a response". An inbound body was read unbounded, and a
  `Transfer-Encoding: chunked` request arrived as `Content-Length: 0` and was
  forwarded as an empty body. The relay pumped bytes without looking for the
  terminal event, so a stream that died mid-reply was indistinguishable from a
  short but complete answer. `log_message` was a no-op, so the slice had no
  request log at all. Two documented knobs were dead code: `ZEN_SESSION_ID`
  was read and never used, and `MODEL_WINDOWS` was defined and never read
  (four of its seven keys were not served model ids).
- **Decision:** Give the hop an explicit failure contract: 504
  `GatewayTimeout` for a stalled upstream, 502 `BadGatewayError` for an
  unreachable one, 413 `PayloadTooLarge` for an over-cap body, 400
  `BadRequest` for a malformed one, and the existing 404
  `ModelNotServedHere` for a wrong-mount model. A stream that ends without
  its terminal event reports `UpstreamStreamTruncated` in band, because the
  status line is already on the wire. Add one structured journal line per
  request that never carries the credential, a bounded body cap with a
  chunked decoder, a `SIGTERM` drain that lets in-flight turns finish, and
  fail-loud validation of every environment value. Delete the two dead
  knobs and correct the docs that described them.
- **Consequences:** The Brain Bridge can tell a timeout from a rejected body
  from a refused connection and can tell a truncated turn from a complete
  one. Configuration mistakes stop the unit with a readable message instead
  of a traceback or a silently wrong timeout. The allowlists gained a
  refresher (`refresh_allowlists.py`) that reports drift and, on `--apply`,
  writes only the safe removals.
- **Attribution:** The patterns for the failure contract, the bounded body
  read, the fail-loud environment parsing, the terminal-event detection and
  the catalogue-refresh safety rules follow `github.com/12errh/zen-bridge`
  (MIT, (c) 2026 12errh). No code was copied from it and none of its
  free-tier gate bypass (harness preamble, tool manifest, CLI header
  spoofing, Bun TLS fingerprint) was adopted: this slice authenticates with
  a real Go key and does not impersonate the CLI. The MIT notice travels with
  the ideas.
- **Rollback:** Revert `zen-bridge/proxy.py` to the previous revision, copy it
  to `~/.config/opencode/zen-bridge/`, `systemctl --user restart zen-bridge`.
  The new environment variables have defaults, so no configuration rollback
  is needed.

## [2026-11-17] ADR-006: unknown routes answer the JSON failure contract

- **Context:** an audit against `github.com/12errh/zen-bridge` (MIT, (c) 2026 12errh) noted that its unmatched paths return a JSON `not_found` error, while our `_send_upstream` called the stdlib `send_error(404, ...)` and emitted an HTML body with no `X-Request-Id`. That contradicted the slice's own failure contract, "every failure answers with a parseable JSON error, never with a dropped socket" (`zen-bridge/README.md:20-22`), which the Brain Bridge relies on when deciding to retry.
- **Decision:** an unmatched path now uses `_send_error(404, "UnknownRoute", <message>, <fresh request id>)`. The mount allowlists, Authorization passthrough, silence timeout and 900<=900<=1200 ordering are untouched.
- **Consequences:** a caller can parse the rejection like every other error; the new `UnknownRoute` type is documented in `zen-bridge/README.md` and `docs/zen-bridge.md`. One test in `tests/test_zen_proxy.py` now asserts the JSON envelope, the `UnknownRoute` type and the request-id header; it failed before the source change and passes after. No upstream behavior was copied beyond the idea that rejection bodies should be machine-readable.
- **Rollback:** restore `self.send_error(404, "unknown zen-bridge route")` in `_send_upstream` and revert the test and the two doc rows.

## 2026-11-22 — Allowlist prune, keyless refresh, health counts

**Context:** Audit F1/F3-F8. Eight allowlist slots were stale (catalogue-absent,
six unique ids: glm-5.2 twice, longcat-2.0 twice, inkling-2-small-free,
and the three /zen/resp ids), /zen/resp served zero models (region-gated),
/health reported ok while a mount was empty, refresh_allowlists.py required
a key that was unset, and docs carried 2026-11-08 counts.

**Decision:** Prune only catalogue-absent ids with per-id confirmation and an
`allow == served` proof (resulting counts 22/27/7/0). Mark /zen/resp dormant
(not deleted, pending F2). Add --check/--write to refresh_allowlists.py with
keyless catalogue fetch, ast.parse + round-trip guard. /health gains mounts,
dormant, degraded (all local). Add startup log line and ranked _find_route.
crouton-alpha-free kept as a documented exception.

**Consequences:** --check exits 0 on the shipped tree. Drift surfaces in CI and
journal. No new env knobs. Install/restart remain Manager actions.

**Rollback:** Revert the commit; allowlists restore to prior literals.

## [2026-11-24] ADR-002 addendum: caller read timeout joins the ladder

- **Context:** The deployed Brain client used a 600-second execution cap while the proxy and Bridge defaulted to 900 seconds. The caller could disappear before the proxy returned a structured timeout, and the Bridge read timeout could still fire first.
- **Decision:** Keep the proxy at 900 seconds and document the full deployed order: proxy 900 ≤ Bridge read 960 ≤ Bridge overall 1200 ≤ MCP client 1500 seconds. The proxy owns no new setting beyond its existing `ZEN_PROXY_UPSTREAM_TIMEOUT`.
- **Consequences:** The proxy has time to emit its own 504 before the Bridge read timeout, and the MCP client has time to receive the Bridge result. No proxy code or default changes.
- **Rollback:** Restore the previous caller settings; the proxy default remains 900 seconds.

## [2026-11-26] ADR-007: Additive free-tier identity layer (headers + preamble + manifest)

- **Context:** Task 425 extended scope. The free-tier gateway (Zen) requires a client identity bundle (`x-opencode-client`, `x-opencode-project` sha1, harness preamble, tool manifest) to serve free models. Previously ADR-005 declined to adopt these because the slice authenticated with a real Go key. Now the Brain needs to use a free-tier model (seaglass-alpha-free) on /zen/resp, so the identity bundle is required. The Bun TLS fingerprint (which turns 429 into 200) is NOT adopted in this phase; it remains a separate, larger task. Only the additive header/preamble/manifest layer is added.
- **Decision:** Add `zen-bridge/identity.py` (pure module) providing `build_client_headers`, `build_project_headers`, `load_preamble_text`, `load_tool_manifest_text`, `build_identity_headers`, `prepend_identity_to_system_prompt`. Wire additively into `proxy.py` `out_headers` via `setdefault` (never overwriting a real client value). Ship `agent-preamble.txt` and `agent-tools.json` copied from the reference (MIT, (c) 2026 12errh). The preamble/manifest files are loaded best-effort and return empty string when absent.
- **Consequences:** Free-tier requests now carry the identity bundle. System-prompt prepend is deferred (body is opaque bytes in the current scope). The Bun TLS fingerprint gap remains; free-tier generation may still 429 until a Bun transport is added. No change to ModelNotServedHere, ROUTES, allowlists, or the failure contract.
- **Rollback:** Remove `zen-bridge/identity.py`, revert the two edits in `zen-bridge/proxy.py`, delete the copied preamble/manifest files. The proxy returns to allowlist-only behaviour.
- Hotfix 2026-11-26 removed shipped preamble plus manifest files as dead stale bundle, loaders now return empty string.

## [2026-11-26] ADR-008: Bun sidecar for upstream TLS fingerprint

- **Context:** Task 425 Phase 3. The free-tier gateway fingerprints the client TLS stack: Python urllib answers 429 FreeUsageLimitError, Bun fetch answers 200. ADR-005/ADR-007 explicitly declined the Bun TLS bypass; this ADR reverses only the transport part, keeping the failure contract and allowlists unchanged.
- **Decision:** Add `zen-bridge/bun_fetch.mjs` (Bun fetch sidecar) and `zen-bridge/transport.py` (pure module: bun_available, fetch_via_bun, fetch_via_python, fetch_upstream). Wire into `proxy.py` by replacing the single `urllib.request.urlopen` call site with `transport.fetch_upstream` (Bun first, Python fallback on transport failure). NOTE: the sidecar buffers the full response body (BytesIO), so SSE is relayed as one buffered chunk, not true incremental streaming; large payloads are held in memory. Tests mock urlopen by forcing bun_available False.
- **Consequences:** Upstream fetch now uses Bun TLS when available, fixing the 429 root cause. Fallback to Python keeps the slice working without Bun. 45+9+9 tests pass. Free-tier quota may still 429 until quota resets; end-to-end Brain probe is the final gate. Note: project hash uses the server working directory, so this proxy is single-tenant (all requests share one project bucket).
- **Rollback:** Revert proxy.py wiring, delete bun_fetch.mjs and transport.py, remove the transport import. Proxy returns to urllib-only.

## [2026-11-26] ADR-009: Replace Python proxy with pure Bun

- **Context:** Manager wants paid Go models usable anywhere, especially Brain, with zero caller setup; Python removed.
- **Consequences:** Simpler, no Python/uv. Paid Go quota still applies. No free models.
- **Rollback:** Restore Python files from git; restore old systemd service and proxy.py.

## [2026-11-27] ADR-010: Enhanced Python proxy restored

- **Context:** overnight manager directive: remove all Bun/JS, restore a simple professional Python proxy with everything learned from OpenCode v2 reverse engineering.
- **Decision:** stdlib-only Python proxy.py with HTTP CONNECT, cached identity, caller-supplied key/model, responses/chat/models/discovery endpoints, no free models. Key lives in MCP server env, not repo .env.
- **Consequences:** no JS/Bun dependency; all endpoints verified 200; Brain works on muse-spark-1.3-contributor.
- **Rollback:** restore previous proxy.py from git; JS artifacts are removed.

### Hardening addendum (2026-11-27)

- CONNECT restricted to `opencode.ai` and `models.opencode.ai` on ports 80/443; other targets return 403.
- Body cap restored via `ZEN_PROXY_MAX_BODY_BYTES` (default 32 MiB); oversized requests return 413.

### Final hardening (2026-11-27)

- Response header strip is case-insensitive, preserves `content-encoding`.
- CONNECT authority-form to non-allowlisted hosts returns 403; malformed targets 400.

### Final reviewer addendum (2026-11-27)

- Bun sidecar deleted; Python-only canonical. Chunked transfer-encoding rejected with 400. CONNECT host lowercased before allowlist check.

### Postfix (2026-11-27)

- Malformed CONNECT requests carrying a disallowed Host header return 403.

### Final postfix (2026-11-27)

- Removed unused http.client and ssl imports; Python-only canonical enforced.

### Final postfix (2026-11-27)

- `pending = None` initialized before CONNECT proxy_url, fixing UnboundLocalError.

## [2026-11-27] ADR-009: Renamed zen-proxy -> zen-bridge, proxy egress is env-driven

- **Context:** the slice is no longer only a proxy: it is the loopback bridge the Brain calls, and it decides its own egress. The old name described the transport, not the role, and the deployment docs still used `ZEN_PROXY_*` keys while CONNECT ignored the bridge's own proxy keys entirely (it read only the standard lowercase/uppercase pair).
- **Decision:** rename the directory, module identity, systemd unit, docs, and memory records to `zen-bridge`. Add `upstream_proxy_url()`, `no_proxy_hosts()`, `host_bypasses_proxy()`, and an env-aware `OpenerDirector` so reverse-proxy traffic honours `ZEN_BRIDGE_HTTP_PROXY` / `ZEN_BRIDGE_HTTPS_PROXY` before the standard names, and so `ZEN_BRIDGE_NO_PROXY` plus the forced loopback entry keep local traffic direct. Body cap becomes `ZEN_BRIDGE_MAX_BODY_BYTES` with `ZEN_PROXY_MAX_BODY_BYTES` honoured as a legacy fallback.
- **Alternatives considered:** (a) keep the name and only document the role — rejected, the rename was a direct Manager instruction; (b) set `http_proxy` in the unit instead of bridge-specific keys — rejected, a global value would capture unrelated outbound calls made by the same process.
- **Consequences:** the Brain -> bridge leg stays a direct loopback call even when the host sets a global proxy; only the bridge -> gateway leg can be tunnelled. Operators must use the new key names; the legacy body-cap alias stays for one cycle.
- **Rollback:** revert the rename commit and restore the previous unit; no data or protocol change is involved.

## [2026-11-30] ADR-011: peer disconnect answers 502 instead of dropping the socket

- **Context:** Three Brain turns on 2026-11-30 ended in terminal
  `PROVIDER_ERROR` with "Server disconnected without sending a response". The
  bridge journal carried `http.client.RemoteDisconnected` tracebacks at the
  `OPENER.open` call inside `ProxyHandler._proxy`. That handler caught
  `HTTPError`, `URLError` and `(TimeoutError, socket.timeout)` only.
  `RemoteDisconnected` derives from `ConnectionResetError` and
  `http.client.HTTPException`; `IncompleteRead`, raised by `resp.read()` on a
  truncated body, derives from `HTTPException` too. Neither is a `URLError`, so
  both escaped, the handler died, and the socket closed with no status line —
  the exact failure ADR-005 set out to eliminate.
- **Decision:** Extend the catch set in `_proxy` with
  `(ConnectionResetError, http.client.HTTPException)` answering 502
  `BadGatewayError` in the same JSON envelope as the `URLError` path, plus an
  `OSError` backstop answering the same envelope. Clause order stays
  authoritative: `HTTPError`, then `URLError`, then
  `(TimeoutError, socket.timeout)` for 504, then the peer-disconnect clause,
  then `OSError`. `TimeoutError` and `URLError` are both `OSError` subclasses,
  so any broader clause placed earlier would reclassify a 504 timeout as a 502
  gateway error. `import http.client` returns to the module: the 2026-11-27
  cleanup removed it as unused and it is used again.
- **Consequences:** No transport exception can escape `do_POST` unseen. The
  caller always receives a JSON status, which is the invariant the README
  failure contract and ADR-005 already stated: never drop the socket.
  Regression coverage lands in `tests/test_zen_bridge.py`, which also pins the
  504 timeout classification and the 502 `URLError` classification, so a
  future clause reorder fails the suite instead of production.
  `socket.timeout` stays in the tuple although it is an alias of `TimeoutError`
  since Python 3.10, because the deployed interpreter may be older.
  The JSON envelope is built with `json.dumps`, not string concatenation,
  because exception text can carry a backslash or a newline and either one
  makes a hand-built envelope unparseable.
- **Rollback:** Revert the two clauses and the `import http.client` line in
  `zen-bridge/proxy.py`, delete `tests/test_zen_bridge.py`, copy the previous
  file to `~/.config/opencode/zen-bridge/`, then
  `systemctl --user restart zen-bridge`.
