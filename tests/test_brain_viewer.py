"""mcp-brain-viewer tests: store, auth boundary, loopback-only /mcp guard, SSE catch-up.

Sibling Docs: mcp-brain-viewer/README.md | Decisions: mcp-brain-viewer/DECISIONS.md
"""

import asyncio
import hashlib
import importlib
import json
import os
import shutil
import subprocess
import sys
import textwrap
import types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIEWER_DIR = ROOT / "mcp-brain-viewer"
STATIC = VIEWER_DIR / "static"
COMPOSER = ROOT / "tools" / "prompt-composer"
PKG = "mcp_brain_viewer_v481"


def _load_viewer():
    """Register the hyphenated viewer directory as an importable package."""
    if PKG not in sys.modules:
        pkg = types.ModuleType(PKG)
        pkg.__path__ = [str(VIEWER_DIR)]
        pkg.__package__ = PKG
        sys.modules[PKG] = pkg
    return {
        name: importlib.import_module(f"{PKG}.{name}")
        for name in ("clock", "auth", "store", "hub", "server")
    }


def _write_users(
    path: Path,
    password: str = "s3cret-pass",
    user_enabled: bool = True,
    auth_enabled: bool = True,
) -> None:
    """Write a planner-users.json document with one PBKDF2 manager user."""
    auth = _load_viewer()["auth"]
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac(
        auth.PBKDF2_ALGORITHM, password.encode("utf-8"), salt, auth.PBKDF2_ITERATIONS
    ).hex()
    payload = {
        "auth_enabled": auth_enabled,
        "users": [
            {
                "username": "manager",
                "role": "admin",
                "password_salt": salt.hex(),
                "password_hash": digest,
                "enabled": user_enabled,
            }
        ],
    }
    path.write_text(json.dumps(payload), encoding="utf-8")


def _make_app(tmp_path: Path, users_path: Path | None = None, heartbeat: float = 15.0):
    """Build a viewer app wired to a tmp store, FixedClock, and TestClient-friendly guard."""
    mods = _load_viewer()
    clock = mods["clock"].FixedClock(1_700_000_000_000)
    store = mods["store"].ViewerStore(tmp_path / "viewer.sqlite", clock)
    users = users_path or tmp_path / "planner-users.json"
    users.parent.mkdir(parents=True, exist_ok=True)
    if not users.is_file():
        _write_users(users)
    app = mods["server"].create_app(
        store,
        mods["auth"].UserStore(users),
        clock,
        static_dir=STATIC,
        composer_dir=COMPOSER,
        secure_cookies=False,
        heartbeat_seconds=heartbeat,
        allow_testclient=True,
    )
    return app, store, clock


def _login(client, password: str = "s3cret-pass"):
    """Log in and return the login response."""
    return client.post(
        "/api/auth/login", json={"username": "manager", "password": password}
    )


def _authed_client(app, base_url: str = "http://testserver"):
    """Return a logged-in TestClient and its CSRF token."""
    from starlette.testclient import TestClient

    client = TestClient(app, base_url=base_url)
    response = _login(client)
    assert response.status_code == 200, response.text
    return client, response.json()["csrf_token"]


# ---------------------------------------------------------------------------
# Store tests
# ---------------------------------------------------------------------------


def test_store_push_message_assigns_monotonic_seq(tmp_path):
    """One-shot push: created_seq == event_seq, FixedClock ms, visible via list_since(0)."""
    mods = _load_viewer()
    clock = mods["clock"].FixedClock(1_700_000_000_000)
    store = mods["store"].ViewerStore(tmp_path / "v.sqlite", clock)
    record = store.push_message("hello viewer")
    assert record["created_seq"] == record["event_seq"] == 1
    assert record["created_at_ms"] == 1_700_000_000_000
    assert record["status"] == "done"
    rows, latest = store.list_since(0)
    assert latest == 1
    assert [row["message_id"] for row in rows] == [record["message_id"]]
    assert rows[0]["content"] == "hello viewer"
    store.close()


def test_store_chunked_append_preserves_created_seq(tmp_path):
    """Streaming then append: content concatenates, created_seq holds, event_seq advances."""
    mods = _load_viewer()
    clock = mods["clock"].FixedClock(1_700_000_000_000)
    store = mods["store"].ViewerStore(tmp_path / "v.sqlite", clock)
    first = store.push_message("part1 ", final=False)
    assert first["status"] == "streaming"
    second = store.push_message(
        "part2", message_id=first["message_id"], mode="append", final=True
    )
    assert second["content"] == "part1 part2"
    assert second["created_seq"] == first["created_seq"]
    assert second["event_seq"] > first["event_seq"]
    assert second["status"] == "done"
    rows, latest = store.list_since(first["event_seq"])
    assert [row["message_id"] for row in rows] == [first["message_id"]]
    assert rows[0]["content"] == "part1 part2"
    assert latest == second["event_seq"]
    store.close()


def test_store_rejects_invalid_inputs(tmp_path):
    """Negative/boundary matrix: empty, unknown append, bad mode/id, oversize payloads."""
    import pytest

    mods = _load_viewer()
    clock = mods["clock"].FixedClock(1_700_000_000_000)
    store = mods["store"].ViewerStore(tmp_path / "v.sqlite", clock)
    limit = mods["store"].MAX_MESSAGE_BYTES

    with pytest.raises(ValueError):
        store.push_message("   ")
    with pytest.raises(ValueError):
        store.push_message("")
    with pytest.raises(KeyError):
        store.push_message("x", message_id="msg_missing1", mode="append")
    with pytest.raises(ValueError):
        store.push_message("x", mode="append")
    with pytest.raises(ValueError):
        store.push_message("x", mode="bogus")
    with pytest.raises(ValueError):
        store.push_message("x", message_id="bad id!")
    with pytest.raises(ValueError):
        store.push_message("x" * (limit + 1))

    big = store.push_message("y" * (limit - 10), final=False)
    with pytest.raises(ValueError):
        store.push_message("z" * 20, message_id=big["message_id"], mode="append")
    rows, _ = store.list_since(0)
    assert rows[0]["content"] == "y" * (limit - 10)
    store.close()

    exact_store = mods["store"].ViewerStore(tmp_path / "exact.sqlite", clock)
    exact = exact_store.push_message("a" * limit)
    assert exact["status"] == "done"
    assert len(exact["content"]) == limit
    exact_store.close()


def test_store_retention_prunes_oldest(tmp_path):
    """Bounded ring: max_messages=3 keeps only the newest three by created_seq."""
    mods = _load_viewer()
    clock = mods["clock"].FixedClock(1_700_000_000_000)
    store = mods["store"].ViewerStore(tmp_path / "v.sqlite", clock, max_messages=3)
    ids = [store.push_message(f"msg {i}")["message_id"] for i in range(5)]
    rows, latest = store.list_since(0)
    assert [row["message_id"] for row in rows] == ids[2:]
    assert latest == 5
    store.close()


def test_store_concurrent_pushes_serialize(tmp_path):
    """20 threaded pushes yield exactly the sequence set 1..20 with no lock errors."""
    mods = _load_viewer()
    clock = mods["clock"].FixedClock(1_700_000_000_000)
    store = mods["store"].ViewerStore(tmp_path / "v.sqlite", clock)

    def push(i):
        return store.push_message(f"concurrent {i}")["event_seq"]

    with ThreadPoolExecutor(max_workers=8) as pool:
        seqs = list(pool.map(push, range(20)))
    assert sorted(seqs) == list(range(1, 21))
    _, latest = store.list_since(0)
    assert latest == 20
    store.close()


# ---------------------------------------------------------------------------
# Auth and security boundary tests
# ---------------------------------------------------------------------------


def test_missing_or_disabled_users_file_fails_closed(tmp_path):
    """Missing planner-users.json and auth_enabled=false both reject login with 401."""
    from starlette.testclient import TestClient

    mods = _load_viewer()
    clock = mods["clock"].FixedClock(1_700_000_000_000)
    store = mods["store"].ViewerStore(tmp_path / "v.sqlite", clock)

    def build(users_path):
        return mods["server"].create_app(
            store,
            mods["auth"].UserStore(users_path),
            clock,
            static_dir=STATIC,
            composer_dir=COMPOSER,
            allow_testclient=True,
        )

    with TestClient(build(tmp_path / "missing.json")) as client:
        assert _login(client).status_code == 401
    disabled = tmp_path / "disabled.json"
    _write_users(disabled, auth_enabled=False)
    with TestClient(build(disabled)) as client:
        assert _login(client).status_code == 401
    store.close()


def test_login_rate_limiter_locks_out_and_resets(tmp_path):
    """Five bad passwords lock the next attempt (429 + Retry-After); window advance resets."""
    from starlette.testclient import TestClient

    app, store, clock = _make_app(tmp_path)
    with TestClient(app) as client:
        for _ in range(5):
            assert _login(client, "wrong-pass").status_code == 401
        locked = _login(client)
        assert locked.status_code == 429
        assert locked.headers.get("retry-after")
        clock.advance(301)
        assert _login(client).status_code == 200
    store.close()


def test_login_cookie_flags_and_immediate_revocation(tmp_path):
    """Cookie is HttpOnly SameSite=Lax; disabling the user revokes it at once."""
    from starlette.testclient import TestClient

    users_path = tmp_path / "planner-users.json"
    app, store, _clock = _make_app(tmp_path, users_path=users_path)
    with TestClient(app) as client:
        response = _login(client)
        assert response.status_code == 200
        set_cookie = "; ".join(response.headers.get_list("set-cookie"))
        assert "bv_session=" in set_cookie
        assert "HttpOnly" in set_cookie
        assert "samesite=lax" in set_cookie.lower()
        assert "Secure" not in set_cookie
        assert client.get("/api/auth/me").status_code == 200
        assert client.get("/api/messages").status_code == 200
    https_app, https_store, _hclock = _make_app(tmp_path / "https")
    with TestClient(https_app, base_url="https://testserver") as https_client:
        https_response = _login(https_client)
        secure_cookie = "; ".join(https_response.headers.get_list("set-cookie"))
        assert "Secure" in secure_cookie
    https_store.close()
    cookie_value = client.cookies.get("bv_session")
    _write_users(users_path, user_enabled=False)
    revoked_app, revoked_store, _rclock = _make_app(tmp_path, users_path=users_path)
    with TestClient(revoked_app) as revoked:
        revoked.cookies.set("bv_session", cookie_value)
        assert revoked.get("/api/auth/me").status_code == 401
    revoked_store.close()
    _write_users(users_path, auth_enabled=False)
    disabled_app, disabled_store, _dclock = _make_app(tmp_path, users_path=users_path)
    with TestClient(disabled_app) as disabled:
        disabled.cookies.set("bv_session", cookie_value)
        assert disabled.get("/api/auth/me").status_code == 401
    disabled_store.close()
    store.close()


def test_logout_requires_csrf_and_invalidates_session(tmp_path):
    """Logout without X-CSRF-Token is 403; with it, 200 and the session dies."""
    app, store, _clock = _make_app(tmp_path)
    client, csrf = _authed_client(app)
    assert client.post("/api/auth/logout").status_code == 403
    assert client.get("/api/auth/me").status_code == 200
    assert (
        client.post("/api/auth/logout", headers={"X-CSRF-Token": csrf}).status_code
        == 200
    )
    assert client.get("/api/auth/me").status_code == 401
    store.close()


def test_hsts_only_on_effective_https(tmp_path):
    """Direct/forwarded HTTPS (first hop) gets HSTS; HTTP-first chains never do."""
    from starlette.testclient import TestClient

    app, store, _clock = _make_app(tmp_path)
    with TestClient(app) as client:
        for proto in ("https", "HTTPS", "https, http", "https, https"):
            res = client.get("/", headers={"x-forwarded-proto": proto})
            assert res.status_code == 200
            assert res.headers.get("strict-transport-security", "").startswith(
                "max-age="
            )
            assert res.headers.get("x-frame-options") == "DENY"
            assert "default-src" in res.headers.get("content-security-policy", "")
            assert res.headers.get("x-content-type-options") == "nosniff"
        err = client.get("/api/auth/me", headers={"x-forwarded-proto": "https, http"})
        assert err.status_code == 401
        assert err.headers.get("strict-transport-security", "").startswith("max-age=")
        for headers in (
            {},
            {"x-forwarded-proto": "http"},
            {"x-forwarded-proto": "http, https"},
        ):
            plain = client.get("/", headers=headers)
            assert "strict-transport-security" not in plain.headers
    direct_app, direct_store, _dclock = _make_app(tmp_path / "direct")
    with TestClient(direct_app, base_url="https://testserver") as direct:
        res = direct.get("/")
        assert res.headers.get("strict-transport-security", "").startswith("max-age=")
    direct_store.close()
    store.close()


# ---------------------------------------------------------------------------
# /mcp loopback-only guard tests
# ---------------------------------------------------------------------------


def _mcp_payloads(text: str):
    """Decode JSON payloads from an SSE-framed MCP response body."""
    payloads = []
    for line in text.splitlines():
        if line.startswith("data:"):
            payloads.append(json.loads(line[len("data:") :].strip()))
    return payloads


def _mcp_open(client):
    """Initialize an MCP session and return its session id."""
    response = client.post(
        "/mcp",
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "viewer-test", "version": "0"},
            },
        },
        headers={"Accept": "application/json, text/event-stream"},
    )
    assert response.status_code == 200, response.text
    session_id = response.headers.get("mcp-session-id", "")
    client.post(
        "/mcp",
        json={"jsonrpc": "2.0", "method": "notifications/initialized"},
        headers={
            "Accept": "application/json, text/event-stream",
            "mcp-session-id": session_id,
        },
    )
    return session_id


def _mcp_call(client, session_id, name, arguments=None, *, extra_headers=None, path="/mcp"):
    """Call one MCP tool and return its structured result dict."""
    headers = {
        "Accept": "application/json, text/event-stream",
        "mcp-session-id": session_id,
    }
    if extra_headers:
        headers.update(extra_headers)
    response = client.post(
        path,
        json={
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments or {}},
        },
        headers=headers,
    )
    assert response.status_code == 200, response.text
    for payload in _mcp_payloads(response.text):
        result = payload.get("result") or {}
        structured = result.get("structuredContent")
        if isinstance(structured, dict):
            return structured
        for item in result.get("content") or []:
            if isinstance(item, dict) and isinstance(item.get("text"), str):
                return json.loads(item["text"])
    raise AssertionError(f"no tool result payload in: {response.text[:400]}")


def test_mcp_loopback_direct_reaches_tools(tmp_path):
    """Direct loopback /mcp calls render_output and viewer_status successfully."""
    from starlette.testclient import TestClient

    app, store, _clock = _make_app(tmp_path)
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        session_id = _mcp_open(client)
        status = _mcp_call(client, session_id, "viewer_status")
        assert status["ok"] is True
        assert status["formats"] == ["markdown", "openui", "mermaid", "xml"]
        rendered = _mcp_call(
            client, session_id, "render_output", {"content": "via mcp", "title": "T"}
        )
        assert rendered["ok"] is True
        assert rendered["chars"] == len("via mcp")
        rows, _ = store.list_since(0)
        assert rows[0]["content"] == "via mcp"
    store.close()


def test_mcp_proxy_headers_rejected_even_on_loopback(tmp_path):
    """Any proxy-forwarding header on /mcp fails closed with 403 forbidden."""
    from starlette.testclient import TestClient

    app, store, _clock = _make_app(tmp_path)
    proxy_headers = [
        "x-forwarded-for",
        "cf-connecting-ip",
        "x-forwarded-proto",
        "x-forwarded-host",
        "x-real-ip",
        "forwarded",
        "cf-ray",
    ]
    with TestClient(app) as client:
        for header in proxy_headers:
            response = client.post(
                "/mcp",
                json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                headers={header: "203.0.113.10"},
            )
            assert response.status_code == 403, header
            assert response.json() == {"error": "forbidden"}
    store.close()


def test_mcp_nonloopback_peer_rejected(tmp_path):
    """A raw ASGI call from a non-loopback client IP gets 403 before the MCP app."""
    app, store, _clock = _make_app(tmp_path)
    sent = []

    async def receive():
        return {"type": "http.request", "body": b""}

    async def send(message):
        sent.append(message)

    scope = {
        "type": "http",
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/mcp",
        "raw_path": b"/mcp",
        "query_string": b"",
        "root_path": "",
        "headers": [],
        "client": ("203.0.113.10", 54321),
        "server": ("testserver", 80),
    }
    asyncio.run(app(scope, receive, send))
    start = next(m for m in sent if m["type"] == "http.response.start")
    assert start["status"] == 403
    store.close()


# ---------------------------------------------------------------------------
# SSE + catch-up tests
# ---------------------------------------------------------------------------


def test_events_and_messages_require_auth(tmp_path):
    """Unauthenticated /api/events and /api/messages both return 401."""
    from starlette.testclient import TestClient

    app, store, _clock = _make_app(tmp_path)
    with TestClient(app) as client:
        assert client.get("/api/messages").status_code == 401
        with client.stream("GET", "/api/events") as response:
            assert response.status_code == 401
    store.close()


def test_messages_since_seq_filter_and_validation(tmp_path):
    """since_seq filters by event_seq and rejects negative/non-integer values."""
    app, store, _clock = _make_app(tmp_path)
    client, _csrf = _authed_client(app)
    first = store.push_message("A")
    store.push_message("B")
    store.push_message("2", message_id=first["message_id"], mode="append")
    res = client.get("/api/messages?since_seq=1")
    assert res.status_code == 200
    assert [m["content"] for m in res.json()["messages"]] == ["B", "A2"]
    empty = client.get("/api/messages?since_seq=3")
    assert empty.json()["messages"] == []
    assert client.get("/api/messages?since_seq=-1").status_code == 400
    assert client.get("/api/messages?since_seq=abc").status_code == 400
    store.close()


def _read_until_seq(lines, wanted):
    """Consume SSE lines until the data frame for event_seq == wanted; return frames seen.

    Named ping frames carry no id. They are skipped so a heartbeat cannot raise KeyError.
    """
    frames = []
    current = {}
    for line in lines:
        if line.startswith("id:"):
            current["id"] = int(line.split(":", 1)[1].strip())
        elif line.startswith("event:"):
            current["event"] = line.split(":", 1)[1].strip()
        elif line.startswith("data:"):
            current["data"] = json.loads(line.split(":", 1)[1].strip())
            if "id" in current:
                frames.append(dict(current))
            if current.get("id") == wanted:
                return frames
            current = {}
    return frames


def test_sse_replay_live_and_last_event_id(tmp_path):
    """SSE replays missed seqs once, streams live pushes, and honours Last-Event-ID."""
    from starlette.testclient import TestClient

    app, store, _clock = _make_app(tmp_path)
    client, _csrf = _authed_client(app)
    client.__enter__()
    store.push_message("A")
    store.push_message("B")

    def publish_live(text):
        hub = app.state.hub

        async def _publish():
            record = store.push_message(text)
            hub.publish("message", record)
            return record["event_seq"]

        return client.portal.call(_publish)

    with client.stream("GET", "/api/events?since_seq=1") as response:
        assert response.status_code == 200
        lines = response.iter_lines()
        frames = _read_until_seq(lines, 2)
        assert [f["id"] for f in frames] == [2]
        seq_c = publish_live("C")
        frames = _read_until_seq(lines, seq_c)
        assert [f["id"] for f in frames] == [seq_c]
        assert frames[0]["event"] == "message"
        assert frames[0]["data"]["content"] == "C"

    with client.stream(
        "GET", "/api/events", headers={"Last-Event-ID": str(seq_c)}
    ) as response:
        assert response.status_code == 200
        lines = response.iter_lines()
        seq_d = publish_live("D")
        frames = _read_until_seq(lines, seq_d)
        assert [f["id"] for f in frames] == [seq_d]
    client.__exit__(None, None, None)
    store.close()


def test_sse_emits_named_ping_and_closes_on_revocation(tmp_path):
    """SSE sends named ping events on connect/heartbeat and stops streaming once revoked."""
    from starlette.testclient import TestClient

    users_path = tmp_path / "planner-users.json"
    app, store, _clock = _make_app(tmp_path, users_path=users_path, heartbeat=0.05)
    with TestClient(app) as client:
        assert _login(client).status_code == 200
        with client.stream("GET", "/api/events?since_seq=0") as response:
            assert response.status_code == 200
            lines = response.iter_lines()
            seen_events = []
            for line in lines:
                if line.startswith("event:"):
                    seen_events.append(line.split(":", 1)[1].strip())
                    if len(seen_events) >= 2:
                        break
            # First ping on connect, second ping on 50ms heartbeat timeout.
            assert seen_events == ["ping", "ping"]
            # Revoke user mid-stream and verify no subsequent push is delivered.
            _write_users(users_path, user_enabled=False)
            hub = app.state.hub

            async def _push():
                record = store.push_message("secret-after-revoke")
                hub.publish("message", record)

            client.portal.call(_push)
            remaining = "".join(lines)
            assert "secret-after-revoke" not in remaining
    store.close()


def test_mcp_guard_closes_stray_websocket_cleanly(tmp_path):
    """Stray WebSocket upgrades hitting the fallback mount close with 1008 instead of crashing."""
    app, store, _clock = _make_app(tmp_path)
    sent = []

    async def receive():
        return {"type": "websocket.connect"}

    async def send(message):
        sent.append(message)

    for path in ("/api/ws", "/mcp"):
        sent.clear()
        scope = {
            "type": "websocket",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "scheme": "ws",
            "path": path,
            "raw_path": path.encode("ascii"),
            "query_string": b"",
            "root_path": "",
            "headers": [(b"x-forwarded-for", b"203.0.113.10")],
            "client": ("127.0.0.1", 54321),
            "server": ("testserver", 80),
            "subprotocols": [],
        }
        asyncio.run(app(scope, receive, send))
        assert sent == [{"type": "websocket.close", "code": 1008}], path
    store.close()


def test_openui_preview_browser_global_works_with_viewer_lookup():
    """Loading openui-preview.js as a browser script renders OpenUI via the viewer lookup."""
    node = shutil.which("node")
    assert node, "node binary required"
    script = textwrap.dedent(
        """
        const fs = require("fs");
        const vm = require("vm");
        const code = fs.readFileSync(process.argv[1], "utf8");
        const mdCode = fs.readFileSync(process.argv[2], "utf8");
        const sandbox = { window: null, globalThis: null, console };
        sandbox.window = sandbox;
        sandbox.globalThis = sandbox;
        vm.runInNewContext(code, sandbox);
        vm.runInNewContext(mdCode, sandbox);
        const fn =
          (sandbox.window.OpenUIPreview &&
            typeof sandbox.window.OpenUIPreview.renderOpenUIHtml === "function")
            ? sandbox.window.OpenUIPreview.renderOpenUIHtml
            : (typeof sandbox.window.renderOpenUIHtml === "function"
                ? sandbox.window.renderOpenUIHtml
                : null);
        if (!fn) process.exit(2);
        const rawHtml = fn('root = Stack([CardHeader("Plan", "Sub")])');
        const clean = sandbox.window.BrainViewerMarkdown.sanitizeHtmlAllowlist(rawHtml);
        if (!clean || !clean.includes("Plan")) {
          console.error("empty or missing render:", clean);
          process.exit(3);
        }
        """
    )
    proc = subprocess.run(
        [
            "node",
            "-e",
            script,
            str(COMPOSER / "openui-preview.js"),
            str(STATIC / "safe-markdown.js"),
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout


# ---------------------------------------------------------------------------
# Browser renderer tests (Node subprocess)
# ---------------------------------------------------------------------------


def test_node_renderers_neutralize_xss(tmp_path):
    """safe-markdown + OpenUI preview strip scripts, handlers, and javascript: URLs."""
    node = shutil.which("node")
    assert node, "node binary required for renderer tests"
    script = textwrap.dedent(
        """
        const md = require(process.argv[1]);
        const preview = require(process.argv[2]);
        if (typeof preview.renderOpenUIHtml !== "function") process.exit(2);
        const dirty = '<script>alert(1)<\\/script><p onclick="x()">hi<\\/p>' +
          '<a href="javascript:alert(1)">bad<\\/a><img src=x onerror=alert(1)>';
        const clean = md.sanitizeHtmlAllowlist(dirty);
        if (/<script/i.test(clean) || /onclick/i.test(clean) || /onerror/i.test(clean) ||
            /javascript:/i.test(clean)) {
          console.error(clean);
          process.exit(3);
        }
        if (md.sanitizeUrl("//evil.test/x") !== null) process.exit(4);
        if (md.sanitizeUrl("JaVaScRiPt:alert(1)") !== null) process.exit(5);
        const rendered = md.sanitizeHtmlAllowlist(
          preview.renderOpenUIHtml('root = Stack([Text("hello")])')
        );
        if (/<script|onclick|javascript:/i.test(rendered)) {
          console.error(rendered);
          process.exit(6);
        }
        const nested = md.sanitizeHtmlAllowlist('<<b/>script>alert(1)<</b/>/script>');
        if (/<script/i.test(nested)) process.exit(7);
        """
    )
    proc = subprocess.run(
        [
            "node",
            "-e",
            script,
            str(STATIC / "safe-markdown.js"),
            str(COMPOSER / "openui-preview.js"),
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout


def test_node_segmenter_splits_mixed_output(tmp_path):
    """Segmenter splits Markdown + openui + mermaid + Hands XML in order."""
    node = shutil.which("node")
    assert node, "node binary required for segmenter tests"
    inner = "<hands_implementation_task>\n  <step>keep me</step>\n</hands_implementation_task>"
    sample = (
        "Hello **team**\n\n"
        "```openui-lang\nroot = Stack([hdr])\n```\n\n"
        "```mermaid\ngraph TD\n```\n\n"
        f"```xml\n{inner}\n```\n\n"
        f"````xml\n{inner}\n````\n"
    )
    sample_path = tmp_path / "turn.md"
    sample_path.write_text(sample, encoding="utf-8")
    script = textwrap.dedent(
        """
        const seg = require(process.argv[1]);
        const fs = require('fs');
        const text = fs.readFileSync(process.argv[2], 'utf8');
        process.stdout.write(JSON.stringify(seg.segmentBrainOutput(text)));
        """
    )
    proc = subprocess.run(
        ["node", "-e", script, str(STATIC / "segmenter.js"), str(sample_path)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout
    segments = json.loads(proc.stdout)
    assert [item["type"] for item in segments] == [
        "markdown",
        "openui",
        "mermaid",
        "hands_xml",
        "hands_xml",
    ]
    xml_raws = [item["raw"] for item in segments if item["type"] == "hands_xml"]
    assert xml_raws == [inner, inner]


def test_static_shell_contract(tmp_path):
    """Viewer shell: no inline script/handlers/styles/CDN; resilient engine markers present."""
    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
    viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
    assert "<script>" not in index_html
    assert "onclick=" not in index_html
    assert "style=" not in index_html
    assert ".style." not in viewer_js
    lowered = (index_html + viewer_js + viewer_css).lower()
    assert "cdn." not in lowered
    assert "https://cdn" not in lowered
    for marker in (
        "EventSource",
        "Last-Event-ID",
        "35000",
        "Polling (3s)",
        "visibilitychange",
        "BrainViewerSegmenter",
        "BrainViewerMarkdown",
        "cardsById",
        "clearedBeforeSeq",
        "renderSafeMarkdown",
        "sanitizeHtmlAllowlist",
        'addEventListener("ping"',
        "es.onopen",
        "clearAllTimers",
        "if (!authenticated)",
        "window.renderOpenUIHtml",
    ):
        assert marker in viewer_js, marker
    assert "jump-latest" in index_html
    assert "login-view" in index_html
    assert "viewer-view" in index_html
    assert "--gd-" in viewer_css


# ---------------------------------------------------------------------------
# Harness isolation tests (Phase 3)
# ---------------------------------------------------------------------------

VIEWER_URL = "http://127.0.0.1:8110/mcp"
CONTRACT = "<brain_viewer_output_contract>"


def _harness_text(rel: str) -> str:
    """Read one generated harness file as UTF-8 text."""
    return (ROOT / rel).read_text(encoding="utf-8")


def test_protected_prompts_carry_no_viewer_contract():
    """system-prompt.md/manual and the brain bridge stay contract-free and untouched."""
    for rel in ("system-prompt.md", "system-prompt.manual.md"):
        assert CONTRACT not in _harness_text(rel), rel
    bridge = ROOT / "mcp-brain-bridge"
    for path in sorted(bridge.rglob("*.py")):
        assert CONTRACT not in path.read_text(encoding="utf-8"), str(path)


def test_wired_brain_profiles_carry_contract_and_viewer_only():
    """oc/agy/grok/gemini/claude brain profiles: contract in, brain-viewer only."""
    agy = _harness_text("harnesses/cognitive-lead-agy/agents/cognitive-brain.md")
    assert CONTRACT in agy
    assert "tools: []" in agy
    assert "inheritMcp: false" in agy
    assert "mcpServers:" in agy
    assert VIEWER_URL in agy
    assert 'commandExecutionPolicy: "off"' in agy
    assert "excludeDefaultComponents: true" in agy
    agy_mcp = _harness_text("harnesses/cognitive-lead-agy/mcp_config.json")
    assert '"brain-viewer"' in agy_mcp
    assert VIEWER_URL in agy_mcp

    grok = _harness_text("harnesses/cognitive-lead-grok/agents/cognitive-brain.md")
    assert CONTRACT in grok
    assert "brain-viewer__render_output" in grok
    assert "brain-viewer__viewer_status" in grok
    assert "promptMode: full" in grok
    assert "agentsMd: false" in grok
    grok_cfg = _harness_text("harnesses/cognitive-lead-grok/config.toml.template")
    assert "[mcp_servers.brain-viewer]" in grok_cfg
    assert VIEWER_URL in grok_cfg

    oc_agent = _harness_text(
        "harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md"
    )
    assert CONTRACT in oc_agent
    assert "effect: deny" in oc_agent
    assert "brain_viewer_*" in oc_agent
    oc_cfg = json.loads(
        _harness_text("harnesses/cognitive-lead-opencode/brain-profile/opencode.json")
    )
    assert oc_cfg["mcp"]["brain-viewer"]["type"] == "remote"
    assert oc_cfg["mcp"]["brain-viewer"]["url"] == VIEWER_URL

    gemini_settings = json.loads(
        _harness_text("harnesses/cognitive-lead-gemini/settings.brain.json")
    )
    assert gemini_settings["mcpServers"]["brain-viewer"]["httpUrl"] == VIEWER_URL
    assert gemini_settings["tools"]["core"] == []
    gemini_prompt = _harness_text(
        "harnesses/cognitive-lead-gemini/prompts/brain-viewer.md"
    )
    assert CONTRACT in gemini_prompt
    gemini_manual = _harness_text(
        "harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md"
    )
    assert CONTRACT not in gemini_manual

    launch = _harness_text("harnesses/cognitive-lead-claude/scripts/launch-brain.sh")
    assert "prompts/brain-viewer.md" in launch
    assert '--allowedTools "mcp__brain-viewer__*"' in launch
    assert VIEWER_URL in launch
    claude_prompt = _harness_text(
        "harnesses/cognitive-lead-claude/prompts/brain-viewer.md"
    )
    assert CONTRACT in claude_prompt
    claude_manual = _harness_text(
        "harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md"
    )
    assert CONTRACT not in claude_manual

    prompt_files = {
        "agy-brain": "harnesses/cognitive-lead-agy/agents/cognitive-brain.md",
        "grok-brain": "harnesses/cognitive-lead-grok/agents/cognitive-brain.md",
        "oc-brain": "harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md",
        "gemini-brain": "harnesses/cognitive-lead-gemini/prompts/brain-viewer.md",
        "claude-brain": "harnesses/cognitive-lead-claude/prompts/brain-viewer.md",
    }
    for source_name, rel in prompt_files.items():
        text = _harness_text(rel)
        assert "<harness-name>" not in text, rel
        assert f'source="{source_name}"' in text, rel
    ignore = (ROOT / ".prettierignore").read_text(encoding="utf-8")
    guard = (ROOT / "scripts" / "format-guard.sh").read_text(encoding="utf-8")
    assert "harnesses/*/prompts/brain-viewer.md" in ignore
    assert "harnesses/*/prompts/brain-viewer.md" in guard


def test_no_brain_ui_files_remain_in_harnesses():
    """Zero cognitive-brain-ui / brain-ui-profile paths survive under harnesses/."""
    leftovers = [
        str(path.relative_to(ROOT / "harnesses"))
        for path in (ROOT / "harnesses").rglob("*brain-ui*")
    ]
    assert leftovers == []


def test_store_migrates_legacy_rows_to_default_project(tmp_path):
    """A pre-project messages table gains the column, indexes, and default backfill."""
    import sqlite3

    mods = _load_viewer()
    db_path = tmp_path / "legacy.sqlite"
    conn = sqlite3.connect(db_path)
    conn.executescript(
        """
        CREATE TABLE seq_counter (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            last_seq INTEGER NOT NULL
        );
        INSERT INTO seq_counter (id, last_seq) VALUES (1, 2);
        CREATE TABLE messages (
            message_id TEXT PRIMARY KEY,
            created_seq INTEGER NOT NULL,
            event_seq INTEGER NOT NULL,
            source TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at_ms INTEGER NOT NULL,
            updated_at_ms INTEGER NOT NULL
        );
        INSERT INTO messages VALUES
            ('msg_old_a', 1, 1, 'agy-brain', 'A', 'alpha body', 'done', 1, 1),
            ('msg_old_b', 2, 2, 'agy-brain', 'B', 'beta body', 'done', 2, 2);
        """
    )
    conn.commit()
    conn.close()
    clock = mods["clock"].FixedClock(1_700_000_000_000)
    first = mods["store"].ViewerStore(db_path, clock)
    first.close()
    store = mods["store"].ViewerStore(db_path, clock)
    probe = sqlite3.connect(db_path)
    columns = {row[1] for row in probe.execute("PRAGMA table_info(messages)")}
    indexes = {row[1] for row in probe.execute("PRAGMA index_list(messages)")}
    probe.close()
    assert "project" in columns
    assert "idx_messages_project_created" in indexes
    assert "idx_messages_project_event" in indexes
    rows = store.list_messages(project="default")
    assert [row["message_id"] for row in rows] == ["msg_old_a", "msg_old_b"]
    assert {row["project"] for row in rows} == {"default"}
    store.close()


def test_normalize_project_slug_matrix():
    """Valid slugs normalize. Path, space, length, and control characters raise."""
    import pytest

    mods = _load_viewer()
    normalize = mods["store"].normalize_project
    assert normalize("cognitive-lead-hq") == "cognitive-lead-hq"
    assert normalize("Alpha_01.beta") == "alpha_01.beta"
    assert normalize("  My-Repo  ") == "my-repo"
    assert normalize("a") == "a"
    assert normalize("a" * 64) == "a" * 64
    assert normalize(None) == "default"
    assert normalize(None, default=None) is None
    for raw in (
        "",
        "   ",
        ".",
        "..",
        "../secret",
        ".hidden",
        "-dash",
        "_under",
        "a/b",
        "a\\b",
        "bad space",
        "a" * 65,
        "proj\nname",
        "proj\x00name",
        "alpha\n",
        "alpha\r\n",
        "\nalpha",
        "\talpha",
        "alpha\x0b",
        "alpha\x1f",
        "alpha\x7f",
        "café",
        "١٢٣",
    ):
        with pytest.raises(ValueError):
            normalize(raw)


def test_store_append_keeps_project_and_feeds_stay_disjoint(tmp_path):
    """Append inherits the owning project. A foreign project does not change the row."""
    import pytest

    mods = _load_viewer()
    clock = mods["clock"].FixedClock(1_700_000_000_000)
    store = mods["store"].ViewerStore(tmp_path / "v.sqlite", clock)
    alpha = store.push_message("A", message_id="mid_a", final=False, project="alpha")
    beta = store.push_message("B", message_id="mid_b", project="beta")
    with pytest.raises(mods["store"].ProjectMismatchError):
        store.push_message(
            "nope", message_id="mid_a", mode="append", project="beta"
        )
    kept = store.list_messages(project="alpha")
    assert kept[0]["content"] == "A"
    assert kept[0]["project"] == "alpha"
    inherited = store.push_message("+", message_id="mid_a", mode="append")
    assert inherited["content"] == "A+"
    assert inherited["project"] == "alpha"
    assert inherited["created_seq"] == alpha["created_seq"]
    assert [row["message_id"] for row in store.list_messages(project="alpha")] == ["mid_a"]
    assert [row["message_id"] for row in store.list_messages(project="beta")] == ["mid_b"]
    assert beta["project"] == "beta"
    store.close()


def test_render_output_project_precedence_and_status(tmp_path):
    """Tool argument beats header, header beats query, and omission uses default."""
    from starlette.testclient import TestClient

    app, store, _clock = _make_app(tmp_path)
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        session_id = _mcp_open(client)
        explicit = _mcp_call(
            client,
            session_id,
            "render_output",
            {"content": "from arg", "project": "alpha"},
            extra_headers={"X-Brain-Project": "beta"},
            path="/mcp?project=gamma",
        )
        assert explicit["ok"] is True
        assert explicit["project"] == "alpha"
        header = _mcp_call(
            client,
            session_id,
            "render_output",
            {"content": "from header"},
            extra_headers={"X-Brain-Project": "beta"},
            path="/mcp?project=gamma",
        )
        assert header["project"] == "beta"
        query = _mcp_call(
            client,
            session_id,
            "render_output",
            {"content": "from query"},
            path="/mcp?project=gamma",
        )
        assert query["project"] == "gamma"
        fallback = _mcp_call(
            client, session_id, "render_output", {"content": "from default"}
        )
        assert fallback["project"] == "default"
        status = _mcp_call(client, session_id, "viewer_status")
        names = [item["project"] for item in status["projects"]]
        assert names[0] == "default"
        assert {"alpha", "beta", "gamma", "default"} <= set(names)
        filtered = _mcp_call(
            client, session_id, "viewer_status", {"project": "alpha"}
        )
        assert filtered["project"] == "alpha"
        assert [item["project"] for item in filtered["projects"]] == ["alpha"]
        assert filtered["projects"][0]["message_count"] == 1
        bad = _mcp_call(
            client, session_id, "render_output", {"content": "nope", "project": "../secret"}
        )
        assert bad["ok"] is False
    store.close()


def test_api_projects_and_messages_are_isolated(tmp_path):
    """Authenticated project routes hide the other feed and reject a bad slug."""
    app, store, _clock = _make_app(tmp_path)
    store.push_message("alpha-only", project="alpha")
    store.push_message("beta-only", project="beta")
    client, _csrf = _authed_client(app)
    denied = client.get("/api/projects")
    assert denied.status_code == 200
    listed = [item["project"] for item in denied.json()["projects"]]
    assert listed[0] == "beta"
    alpha = client.get("/api/messages?project=alpha")
    assert [row["content"] for row in alpha.json()["messages"]] == ["alpha-only"]
    assert "beta-only" not in alpha.text
    assert client.get("/api/messages?project=../secret").status_code == 400
    anon_app, anon_store, _clock2 = _make_app(tmp_path / "anon")
    from starlette.testclient import TestClient as RawClient

    with RawClient(anon_app) as anon:
        assert anon.get("/api/projects").status_code == 401
        assert anon.get("/events").status_code == 401
    anon_store.close()
    store.close()


def test_sse_project_isolation_replay_and_named_ping(tmp_path):
    """An alpha stream replays only alpha and learns about beta as metadata."""
    from starlette.testclient import TestClient

    app, store, _clock = _make_app(tmp_path, heartbeat=30.0)
    client, _csrf = _authed_client(app)
    client.__enter__()
    store.push_message("alpha-replay", project="alpha")
    store.push_message("beta-secret-body", project="beta")

    def publish(project, text):
        hub = app.state.hub

        async def _publish():
            record = store.push_message(text, project=project)
            hub.publish("message", record)
            summary = next(
                item for item in store.list_projects() if item["project"] == project
            )
            hub.publish(
                "projects",
                {
                    "project": summary["project"],
                    "latest_event_seq": summary["latest_event_seq"],
                    "message_count": summary["message_count"],
                    "latest_title": summary["latest_title"],
                    "latest_updated_at": summary["latest_updated_at"],
                },
            )
            return record["event_seq"]

        return client.portal.call(_publish)

    with client.stream("GET", "/api/events?project=alpha&since_seq=0") as response:
        assert response.status_code == 200
        lines = response.iter_lines()
        frames = _read_until_seq(lines, 1)
        assert frames[0]["data"]["content"] == "alpha-replay"
        publish("beta", "beta-live-secret")
        seen = []
        for line in lines:
            if line.startswith("event:"):
                current = line.split(":", 1)[1].strip()
            elif line.startswith("data:"):
                payload = json.loads(line.split(":", 1)[1].strip())
                seen.append((current, payload))
                if current == "projects":
                    break
        assert seen[-1][0] == "projects"
        assert "content" not in seen[-1][1]
        blob = json.dumps(seen)
        assert "beta-live-secret" not in blob
        assert "beta-secret-body" not in blob
    with client.stream(
        "GET",
        "/events?project=alpha",
        headers={"Last-Event-ID": "1"},
    ) as response:
        assert response.status_code == 200
        lines = response.iter_lines()
        seq = publish("alpha", "alpha-live")
        frames = _read_until_seq(lines, seq)
        assert frames[-1]["data"]["content"] == "alpha-live"
        assert frames[-1]["event"] == "message"
    client.__exit__(None, None, None)
    store.close()


def test_sse_revokes_before_message_projects_and_ping(tmp_path):
    """A disabled user receives no later message, project summary, or ping."""
    from starlette.testclient import TestClient

    users_path = tmp_path / "planner-users.json"
    app, store, _clock = _make_app(tmp_path, users_path=users_path, heartbeat=0.05)
    with TestClient(app) as client:
        assert _login(client).status_code == 200
        with client.stream("GET", "/api/events?project=default&since_seq=0") as response:
            lines = response.iter_lines()
            seen = []
            for line in lines:
                if line.startswith("event:"):
                    seen.append(line.split(":", 1)[1].strip())
                elif line.startswith("data:") and seen:
                    if len(seen) >= 1:
                        break
            assert seen == ["ping"]
            # Flip enabled without a PBKDF rewrite so the next heartbeat sees it.
            current = users_path.read_text(encoding="utf-8")
            users_path.write_text(
                current.replace('"enabled": true', '"enabled": false'),
                encoding="utf-8",
            )
            hub = app.state.hub

            async def _push():
                record = store.push_message("secret-after-revoke", project="default")
                hub.publish("message", record)
                hub.publish(
                    "projects",
                    {
                        "project": "default",
                        "latest_event_seq": record["event_seq"],
                        "message_count": 1,
                        "latest_title": "",
                        "latest_updated_at": 1,
                    },
                )

            client.portal.call(_push)
            remaining = "".join(lines)
            assert "secret-after-revoke" not in remaining
            assert "event: projects" not in remaining
            assert "event: ping" not in remaining
    store.close()


def test_viewer_js_project_switch_contract():
    """The shell switches projects without adding a mermaid renderer."""
    viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
    for marker in (
        "?project=",
        "AbortController",
        ".close()",
        "activeGeneration",
        'addEventListener("projects"',
        "normalizeProjectSlug",
        "popstate",
    ):
        assert marker in viewer_js, marker
    assert 'aria-label="Projects"' in index_html
    assert "mermaid.initialize" not in viewer_js
    assert "mermaid.run" not in viewer_js


def test_hub_fails_closed_on_unscoped_message():
    """Project-scoped subscribers drop message frames without a matching project."""
    mods = _load_viewer()
    hub = mods["hub"].ViewerHub()
    q_alpha = hub.subscribe("alpha")
    q_all = hub.subscribe(None)
    hub.publish("message", {"event_seq": 1, "content": "unscoped"})
    hub.publish("message", {"event_seq": 2, "project": "", "content": "blank"})
    hub.publish("message", {"event_seq": 3, "project": "beta", "content": "beta"})
    assert q_alpha.empty()
    assert q_all.qsize() == 3
    hub.publish("projects", {"project": "beta", "latest_event_seq": 3})
    assert q_alpha.qsize() == 1
    assert q_alpha.get_nowait()[0] == "projects"


def test_mcp_append_replace_immutability_and_bad_hints(tmp_path):
    """Cross-project append/replace via header, query, or default fails without advancing seq."""
    from starlette.testclient import TestClient

    app, store, _clock = _make_app(tmp_path)
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        session_id = _mcp_open(client)
        created = _mcp_call(
            client,
            session_id,
            "render_output",
            {"content": "A", "message_id": "mid_lock", "final": False, "project": "alpha"},
        )
        assert created["ok"] is True
        seq_after_create = store.latest_seq()

        bad_header = _mcp_call(
            client,
            session_id,
            "render_output",
            {"content": "X", "message_id": "mid_lock", "mode": "append"},
            extra_headers={"X-Brain-Project": "beta"},
        )
        assert bad_header["ok"] is False

        bad_query = _mcp_call(
            client,
            session_id,
            "render_output",
            {"content": "X", "message_id": "mid_lock", "mode": "append"},
            path="/mcp?project=beta",
        )
        assert bad_query["ok"] is False

        bad_default_replace = _mcp_call(
            client,
            session_id,
            "render_output",
            {"content": "X", "message_id": "mid_lock", "mode": "replace"},
        )
        assert bad_default_replace["ok"] is False
        assert store.latest_seq() == seq_after_create
        assert store.list_messages(project="alpha")[0]["content"] == "A"

        inherited = _mcp_call(
            client,
            session_id,
            "render_output",
            {"content": "B", "message_id": "mid_lock", "mode": "append", "final": True},
        )
        assert inherited["ok"] is True
        assert inherited["project"] == "alpha"
        assert store.list_messages(project="alpha")[0]["content"] == "AB"

        bad_ctrl = _mcp_call(
            client,
            session_id,
            "render_output",
            {"content": "nope", "project": "alpha\n"},
        )
        assert bad_ctrl["ok"] is False

        assert (
            _mcp_call(
                client,
                session_id,
                "viewer_status",
                extra_headers={"X-Brain-Project": "../bad"},
            )["ok"]
            is False
        )
        assert (
            _mcp_call(client, session_id, "viewer_status", path="/mcp?project=../bad")[
                "ok"
            ]
            is False
        )
        assert _mcp_call(client, session_id, "viewer_status", {"project": ""})["ok"] is False
    store.close()


def test_sse_interleaved_replay_unknown_project_and_events_headers(tmp_path):
    """Interleaved replay stays scoped; unknown project is empty; /events sets no-store."""
    from starlette.testclient import TestClient

    app, store, _clock = _make_app(tmp_path, heartbeat=30.0)
    store.push_message("a1", project="alpha")
    store.push_message("b2", project="beta")
    store.push_message("a3", project="alpha")
    store.push_message("b4", project="beta")

    with TestClient(app) as client:
        res_401 = client.get("/events")
        assert res_401.status_code == 401
        assert res_401.headers.get("cache-control") == "no-store"

        assert _login(client).status_code == 200
        unknown = client.get("/api/messages?project=ghost")
        assert unknown.status_code == 200
        assert unknown.json()["messages"] == []
        assert unknown.json()["project"] == "ghost"
        assert client.get("/api/messages?project=alpha%0a").status_code == 400
        assert client.get("/api/messages?project=alpha&after_seq=-1").status_code == 400

        after = client.get("/api/messages?project=alpha&after_seq=1")
        assert [row["content"] for row in after.json()["messages"]] == ["a3"]

        with client.stream(
            "GET", "/events?project=alpha", headers={"Last-Event-ID": "1"}
        ) as response:
            assert response.status_code == 200
            frames = _read_until_seq(response.iter_lines(), 3)
            assert [f["id"] for f in frames] == [3]
            assert frames[0]["data"]["content"] == "a3"
    store.close()


def test_sse_revocation_on_projects_only_logout_and_ttl(tmp_path):
    """Logout, disable before projects-only, and session TTL expiry all end SSE cleanly."""
    from starlette.testclient import TestClient

    users_path = tmp_path / "planner-users.json"
    app, store, clock = _make_app(tmp_path, users_path=users_path, heartbeat=0.05)
    with TestClient(app) as client:
        # 1) Logout mid-stream prevents the next ping heartbeat.
        login = _login(client)
        assert login.status_code == 200
        csrf = login.json()["csrf_token"]
        with client.stream("GET", "/api/events?project=alpha&since_seq=999") as resp:
            lines = resp.iter_lines()
            for line in lines:
                if line.startswith("data:"):
                    break
            assert (
                client.post("/api/auth/logout", headers={"X-CSRF-Token": csrf}).status_code
                == 200
            )
            assert "".join(lines) == ""

        # 2) Disabled user stops before a projects-only summary from another project.
        assert _login(client).status_code == 200
        with client.stream("GET", "/api/events?project=alpha&since_seq=999") as resp:
            lines = resp.iter_lines()
            for line in lines:
                if line.startswith("data:"):
                    break
            current = users_path.read_text(encoding="utf-8")
            users_path.write_text(
                current.replace('"enabled": true', '"enabled": false'),
                encoding="utf-8",
            )

            async def _push_projects():
                app.state.hub.publish(
                    "projects",
                    {
                        "project": "beta",
                        "latest_event_seq": 1000,
                        "message_count": 1,
                        "latest_title": "Hidden",
                        "latest_updated_at": 1,
                    },
                )

            client.portal.call(_push_projects)
            assert "".join(lines) == ""

        # 3) Session TTL expiration mid-stream closes before the next ping.
        users_path.write_text(current, encoding="utf-8")
        assert _login(client).status_code == 200
        with client.stream("GET", "/api/events?project=alpha&since_seq=999") as resp:
            lines = resp.iter_lines()
            for line in lines:
                if line.startswith("data:"):
                    break
            clock.advance(12 * 3600 + 5)
            assert "".join(lines) == ""
    store.close()


def test_migration_down_and_reup_preserves_messages(tmp_path):
    """Down migration drops the project column while keeping bodies; re-open re-migrates."""
    import sqlite3

    mods = _load_viewer()
    db_path = tmp_path / "roundtrip.sqlite"
    clock = mods["clock"].FixedClock(1_700_000_000_000)
    store = mods["store"].ViewerStore(db_path, clock)
    store.push_message("keep-me", message_id="m1", project="alpha")
    store.close()

    down_sql = (VIEWER_DIR / "migrations" / "001_messages_project_down.sql").read_text(
        encoding="utf-8"
    )
    conn = sqlite3.connect(db_path)
    conn.executescript(down_sql)
    cols = {row[1] for row in conn.execute("PRAGMA table_info(messages)")}
    bodies = conn.execute("SELECT message_id, content FROM messages").fetchall()
    conn.close()
    assert "project" not in cols
    assert bodies == [("m1", "keep-me")]

    reopened = mods["store"].ViewerStore(db_path, clock)
    rows = reopened.list_messages(project="default")
    assert [(r["message_id"], r["content"], r["project"]) for r in rows] == [
        ("m1", "keep-me", "default")
    ]
    reopened.close()


def test_node_viewer_js_project_switching_and_logout_behavior():
    """Runtime simulation verifies initial load, project switch, Back nav, stale SSE, logout."""
    node = shutil.which("node")
    assert node, "node binary required"
    script = textwrap.dedent(
        """
        const fs = require("fs");
        const vm = require("vm");

        function boot(setup) {
          const elements = {};
          function makeEl(id) {
            return {
              id, hidden: false, textContent: "", innerHTML: "", className: "",
              value: "", dataset: {}, children: [], attrs: {}, listeners: {},
              setAttribute(k, v) { this.attrs[k] = v; },
              getAttribute(k) { return this.attrs[k]; },
              appendChild(c) { this.children.push(c); return c; },
              insertBefore(c, ref) {
                const idx = this.children.indexOf(ref);
                if (idx >= 0) this.children.splice(idx, 0, c); else this.children.push(c);
                return c;
              },
              replaceChildren() { this.children = []; },
              addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
              querySelector(sel) {
                const q = [...this.children];
                while (q.length) {
                  const cur = q.shift();
                  if (sel === ".msg-body" && cur.className === "msg-body") return cur;
                  const m = /\\[data-role="([^"]+)"\\]/.exec(sel);
                  if (m && cur.dataset && cur.dataset.role === m[1]) return cur;
                  if (cur.children) q.push(...cur.children);
                }
                return null;
              },
              click() { (this.listeners.click || []).forEach(fn => fn({ preventDefault() {} })); },
            };
          }
          for (const id of [
            "feed","conn-badge","waiting-state","login-view","viewer-view",
            "login-error","jump-latest","source-filters","project-nav",
            "project-status","feed-error","feed-error-text","feed-error-retry",
            "btn-reconnect","btn-clear","btn-logout","login-form","login-username","login-password"
          ]) elements[id] = makeEl(id);
          elements["project-nav"].hidden = true;
          elements["source-filters"].hidden = true;
          elements["viewer-view"].hidden = true;

          const storage = {};
          const historyStack = [{ state: null, url: setup.initialUrl || "http://127.0.0.1:8110/" }];
          let historyIdx = 0;
          const esInstances = [];
          const fetchCalls = [];
          const winListeners = {};

          class FakeEventSource {
            constructor(url) { this.url = url; this.closed = false; this.listeners = {}; esInstances.push(this); }
            addEventListener(name, fn) { (this.listeners[name] = this.listeners[name] || []).push(fn); }
            close() { this.closed = true; }
            emit(name, evt) {
              if (name === "open" && this.onopen) this.onopen(evt);
              if (name === "error" && this.onerror) this.onerror(evt);
              if (name === "message" && this.onmessage) this.onmessage(evt);
              (this.listeners[name] || []).forEach(fn => fn(evt));
            }
          }
          class FakeAbortController {
            constructor() { this.signal = { aborted: false }; }
            abort() { this.signal.aborted = true; }
          }
          const sandbox = {
            console, URL, URLSearchParams, Map, Set, Array, Number, String, JSON, Math, Error,
            Promise, encodeURIComponent, AbortController: FakeAbortController, EventSource: FakeEventSource,
            setTimeout: () => 1, clearTimeout: () => {}, setInterval: () => 1, clearInterval: () => {},
            navigator: {},
            document: {
              hidden: false, documentElement: { scrollHeight: 100, scrollTop: 0 },
              getElementById(id) { return elements[id] || null; },
              createElement(tag) { return makeEl(tag); },
              addEventListener() {},
            },
            fetch(url, opts) { fetchCalls.push({ url, opts }); return setup.fetch(url, opts); },
            BrainViewerSegmenter: { segmentBrainOutput: (c) => [{ type: "markdown", raw: c }] },
            BrainViewerMarkdown: { renderSafeMarkdown: (c) => c, sanitizeHtmlAllowlist: (c) => c },
          };
          sandbox.window = sandbox;
          sandbox.globalThis = sandbox;
          sandbox.innerHeight = 800;
          sandbox.scrollTo = () => {};
          sandbox.addEventListener = (ev, fn) => { (winListeners[ev] = winListeners[ev] || []).push(fn); };
          sandbox.localStorage = {
            getItem(k) { return Object.prototype.hasOwnProperty.call(storage, k) ? storage[k] : null; },
            setItem(k, v) { storage[k] = String(v); },
          };
          Object.defineProperty(sandbox, "location", {
            get() { const u = new URL(historyStack[historyIdx].url); return { href: u.toString(), search: u.search }; },
          });
          sandbox.history = {
            pushState(state, _, url) { historyStack.splice(historyIdx + 1); historyStack.push({ state, url }); historyIdx = historyStack.length - 1; },
            replaceState(state, _, url) { historyStack[historyIdx] = { state, url }; },
          };
          vm.runInNewContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
          return { elements, esInstances, fetchCalls, winListeners, setHistoryIdx: (i) => { historyIdx = i; } };
        }

        async function flush() {
          for (let i = 0; i < 30; i++) await new Promise(r => setImmediate(r));
        }

        (async () => {
          // 1) Initial load picks first available project when URL/storage are empty.
          const a = boot({
            initialUrl: "http://127.0.0.1:8110/",
            fetch(url) {
              if (url === "/api/auth/me") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ csrf_token: "t" }) });
              if (url === "/api/projects") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ projects: [{ project: "alpha", latest_event_seq: 3 }] }) });
              return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ messages: [], latest_seq: 3, latest_event_seq: 3 }) });
            },
          });
          await flush();
          const fA = a.fetchCalls.find(c => c.url.startsWith("/api/messages"));
          if (!fA || !fA.url.includes("project=alpha")) { console.error("expected alpha initial load", fA); process.exit(2); }
          if (!a.esInstances[0] || !a.esInstances[0].url.includes("project=alpha")) { console.error("expected alpha SSE"); process.exit(3); }

          // 2) Switch resets source-filters, Back returns to default, stale onerror does not kill new SSE, logout hides nav.
          const b = boot({
            initialUrl: "http://127.0.0.1:8110/",
            fetch(url) {
              if (url === "/api/auth/me") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ csrf_token: "t" }) });
              if (url === "/api/projects") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ projects: [{ project: "default", latest_event_seq: 2 }, { project: "beta", latest_event_seq: 1 }] }) });
              if (url.includes("project=default")) return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ messages: [
                { message_id: "m1", created_seq: 1, event_seq: 1, source: "agy-brain", title: "T1", content: "d1", status: "done", project: "default" },
                { message_id: "m2", created_seq: 2, event_seq: 2, source: "grok-brain", title: "T2", content: "d2", status: "done", project: "default" },
              ], latest_seq: 2, latest_event_seq: 2 }) });
              if (url.includes("project=beta")) return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ messages: [], latest_seq: 2, latest_event_seq: 2 }) });
              if (url === "/api/auth/logout") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ ok: true }) });
            },
          });
          await flush();
          if (b.elements["source-filters"].hidden) { console.error("expected 2 sources visible"); process.exit(4); }
          const oldEs = b.esInstances[0];
          b.elements["project-nav"].children.find(btn => btn.dataset.project === "beta").click();
          await flush();
          if (!b.elements["source-filters"].hidden) { console.error("source-filters leaked on switch"); process.exit(5); }
          const newEs = b.esInstances[1];
          oldEs.emit("error", {});
          if (newEs.closed) { console.error("stale EventSource.onerror killed new EventSource"); process.exit(6); }
          b.setHistoryIdx(0);
          (b.winListeners.popstate || []).forEach(fn => fn());
          await flush();
          const lastFetch = b.fetchCalls.filter(c => c.url.startsWith("/api/messages")).pop();
          if (!lastFetch.url.includes("project=default")) { console.error("popstate did not return to default", lastFetch); process.exit(7); }
          b.elements["btn-logout"].click();
          await flush();
          if (!b.elements["project-nav"].hidden || b.elements["project-nav"].children.length !== 0) { console.error("logout leaked project-nav"); process.exit(8); }
          if (!b.elements["source-filters"].hidden || b.elements["feed"].children.length !== 0) { console.error("logout leaked feed/sources"); process.exit(9); }

          // 3) Unknown project URL stays isolated and shows zero cards from other projects.
          const c = boot({
            initialUrl: "http://127.0.0.1:8110/?project=ghost",
            fetch(url) {
              if (url === "/api/auth/me") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ csrf_token: "t" }) });
              if (url === "/api/projects") return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ projects: [{ project: "alpha", latest_event_seq: 5 }] }) });
              return Promise.resolve({ status: 200, ok: true, json: () => Promise.resolve({ messages: [], latest_seq: 5, latest_event_seq: 5 }) });
            },
          });
          await flush();
          const fC = c.fetchCalls.find(x => x.url.startsWith("/api/messages"));
          if (!fC || !fC.url.includes("project=ghost") || c.elements["feed"].children.length !== 0) { console.error("ghost isolation failed", fC); process.exit(10); }
        })().catch(err => { console.error(err); process.exit(99); });
        """
    )
    proc = subprocess.run(
        ["node", "-e", script, str(STATIC / "viewer.js")],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout
