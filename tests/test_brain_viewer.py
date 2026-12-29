# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""4-Category Test Matrix for the loopback ACP Brain chat bridge, store, and UI."""

from __future__ import annotations

import asyncio
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from contextlib import AsyncExitStack
from pathlib import Path
from types import SimpleNamespace

import acp
import acp.schema as s
import httpx
import pytest
from starlette.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
VIEWER_DIR = ROOT / "brain-viewer"
STATIC = VIEWER_DIR / "static"

if str(VIEWER_DIR) not in sys.path:
    sys.path.insert(0, str(VIEWER_DIR))


TEST_PBKDF2_ITERATIONS = 1_000


@pytest.fixture(autouse=True)
def _fast_viewer_pbkdf2(monkeypatch):
    """Speed up PBKDF2 in tests without weakening brain-viewer/auth.py production defaults."""
    import auth as viewer_auth

    monkeypatch.setattr(viewer_auth, "PBKDF2_ITERATIONS", TEST_PBKDF2_ITERATIONS)


def test_viewer_production_pbkdf2_iterations_pinned_at_600k():
    """Guard against accidental weakening of production PBKDF2 iterations in auth.py."""
    spec = importlib.util.spec_from_file_location(
        "_auth_prod_check", VIEWER_DIR / "auth.py"
    )
    assert spec and spec.loader
    fresh_auth = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fresh_auth)
    assert fresh_auth.PBKDF2_ITERATIONS == 600_000


def _load_viewer_modules():
    mods = {}
    for name in ("clock", "auth", "hub", "store", "audio", "acp_bridge", "server"):
        spec = importlib.util.spec_from_file_location(name, VIEWER_DIR / f"{name}.py")
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        if name == "auth":
            mod.PBKDF2_ITERATIONS = TEST_PBKDF2_ITERATIONS
        mods[name] = mod
    return mods


def _write_users(tmp_path: Path, enabled: bool = True) -> Path:
    import auth as viewer_auth

    salt = os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac(
        "sha256", b"secret-pass", bytes.fromhex(salt), viewer_auth.PBKDF2_ITERATIONS
    ).hex()
    users_path = tmp_path / "planner-users.json"
    users_path.parent.mkdir(parents=True, exist_ok=True)
    users_path.write_text(
        json.dumps(
            {
                "auth_enabled": True,
                "users": [
                    {
                        "username": "admin",
                        "password_salt": salt,
                        "password_hash": digest,
                        "enabled": enabled,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    return users_path


class _FakeAcpConn:
    """In-memory ACP connection fake supporting barriers, replay, errors, and config updates."""

    def __init__(
        self,
        client,
        *,
        gate: asyncio.Event | None = None,
        entered: asyncio.Event | None = None,
        raise_on_prompt: Exception | None = None,
        replay_on_load: bool = False,
        stop_reason_sequence: list[str] | None = None,
    ) -> None:
        self.client = client
        self.gate = gate
        self.entered = entered
        self.raise_on_prompt = raise_on_prompt
        self.replay_on_load = replay_on_load
        self.stop_reason_sequence = list(stop_reason_sequence or [])
        self.prompts = []
        self.config_calls = []
        self.cancelled = False
        self.closed = False
        self.config_options = [
            {
                "id": "model",
                "name": "Model",
                "currentValue": "gemini-2.5-pro",
                "options": [
                    {"value": "gemini-2.5-pro", "name": "Gemini 2.5 Pro"},
                    {"value": "claude-sonnet-4", "name": "Claude Sonnet 4"},
                ],
            },
            {
                "id": "variant",
                "name": "Variant",
                "currentValue": "high",
                "options": [
                    {"value": "low", "name": "Low"},
                    {"value": "high", "name": "High"},
                ],
            },
        ]

    async def initialize(self, **_kwargs):
        return s.InitializeResponse(
            protocol_version=1,
            agent_info=s.Implementation(
                name="fake-agy", title="Fake Agy", version="1.0.0"
            ),
        )

    async def new_session(self, cwd: str, mcp_servers: list):
        assert mcp_servers == []
        return SimpleNamespace(
            session_id="acp-sess-1", config_options=self.config_options
        )

    async def load_session(self, cwd: str, mcp_servers: list, session_id: str):
        assert mcp_servers == []
        if self.replay_on_load:
            await self.client.session_update(
                session_id,
                s.AgentThoughtChunk(
                    session_update="agent_thought_chunk",
                    content=s.TextContentBlock(
                        type="text", text="Old replayed thought"
                    ),
                ),
            )
            await self.client.session_update(
                session_id,
                s.AgentMessageChunk(
                    session_update="agent_message_chunk",
                    content=s.TextContentBlock(
                        type="text", text="Old replayed message"
                    ),
                ),
            )
        return SimpleNamespace(
            session_id=session_id, config_options=self.config_options
        )

    async def prompt(self, prompt: list, session_id: str):
        self.prompts.append((session_id, prompt))
        if self.raise_on_prompt is not None:
            raise self.raise_on_prompt
        idx = len(self.prompts) - 1
        forced_stop = (
            self.stop_reason_sequence[idx]
            if idx < len(self.stop_reason_sequence)
            else "end_turn"
        )
        is_prep = any(
            getattr(b, "type", None) == "text"
            and "Store the attached paste batch" in (getattr(b, "text", "") or "")
            for b in prompt
        )
        if is_prep:
            await self.client.session_update(
                session_id,
                s.AgentThoughtChunk(
                    session_update="agent_thought_chunk",
                    content=s.TextContentBlock(
                        type="text", text="Prep thought should be suppressed"
                    ),
                ),
            )
            await self.client.session_update(
                session_id,
                s.AgentMessageChunk(
                    session_update="agent_message_chunk",
                    content=s.TextContentBlock(type="text", text="ACK"),
                ),
            )
            return SimpleNamespace(stop_reason=forced_stop)
        await self.client.session_update(
            session_id,
            s.AgentThoughtChunk(
                session_update="agent_thought_chunk",
                content=s.TextContentBlock(type="text", text="Checking constraints..."),
            ),
        )
        await self.client.session_update(
            session_id,
            s.AgentMessageChunk(
                session_update="agent_message_chunk",
                content=s.TextContentBlock(
                    type="text",
                    text='```mermaid\nflowchart LR\nA-->B\n```\n\n```xml\n<hands_implementation_task id="1"/>\n```',
                ),
            ),
        )
        await self.client.session_update(
            session_id,
            s.UsageUpdate(session_update="usage_update", used=12000, size=100000),
        )
        if self.entered is not None:
            self.entered.set()
        if self.gate is not None:
            await self.gate.wait()
        return s.PromptResponse(
            stop_reason=forced_stop,
            usage=s.Usage(
                input_tokens=100, output_tokens=50, thought_tokens=20, total_tokens=170
            ),
        )

    async def set_config_option(self, config_id: str, session_id: str, value: str):
        self.config_calls.append((session_id, config_id, value))
        for opt in self.config_options:
            if opt["id"] == config_id:
                opt["currentValue"] = value
        return SimpleNamespace(config_options=self.config_options)

    async def cancel(self, session_id: str):
        self.cancelled = True

    async def close_session(self, session_id: str):
        self.closed = True


def _make_test_app(
    tmp_path: Path,
    *,
    gate: asyncio.Event | None = None,
    entered: asyncio.Event | None = None,
    raise_on_prompt: Exception | None = None,
    replay_on_load: bool = False,
    stop_reason_sequence: list[str] | None = None,
):
    mods = _load_viewer_modules()
    users_path = _write_users(tmp_path)
    db_path = tmp_path / "acp-chat.sqlite"
    fake_conns: list[_FakeAcpConn] = []
    fake_procs: list[SimpleNamespace] = []

    async def fake_connector(_spec, client, _cwd):
        conn = _FakeAcpConn(
            client,
            gate=gate,
            entered=entered,
            raise_on_prompt=raise_on_prompt,
            replay_on_load=replay_on_load,
            stop_reason_sequence=stop_reason_sequence,
        )
        proc = SimpleNamespace(returncode=None)
        fake_conns.append(conn)
        fake_procs.append(proc)
        return conn, proc, AsyncExitStack()

    hub = mods["hub"].ViewerHub()
    bridge = mods["acp_bridge"].AcpBridgeManager(
        workspace_root=ROOT,
        publish_fn=hub.publish,
        connector=fake_connector,
    )
    app = mods["server"].create_app(
        db_path=db_path,
        users_path=users_path,
        workspace_root=ROOT,
        bridge=bridge,
    )
    bridge._publish = app.state.hub.publish
    return app, users_path, fake_conns, fake_procs, mods


def test_mcp_endpoint_is_removed_and_health_reports_acp_chat(tmp_path):
    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json() == {"ok": True, "mode": "acp-chat"}
        assert client.get("/mcp").status_code == 404
        assert client.post("/mcp", json={}).status_code == 404


def test_happy_async_202_sse_lifecycle_and_config_switch(tmp_path):
    async def _run():
        app, _users, fake_conns, _procs, _mods = _make_test_app(tmp_path)
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                login = await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )
                assert login.status_code == 200

                harnesses = await client.get("/api/harnesses")
                assert harnesses.status_code == 200
                assert [h["id"] for h in harnesses.json()["harnesses"]] == [
                    "agy",
                    "opencode",
                    "grok",
                    "gemini",
                ]

                s1 = await client.post(
                    "/api/sessions", json={"harness": "agy", "title": "Tab 1"}
                )
                s2 = await client.post(
                    "/api/sessions", json={"harness": "opencode", "title": "Tab 2"}
                )
                assert s1.status_code == 201
                assert s2.status_code == 201
                sid1 = s1.json()["session"]["session_id"]

                q = app.state.hub.subscribe(sid1)
                try:
                    turn = await client.post(
                        f"/api/sessions/{sid1}/prompt", json={"text": "Hello Brain"}
                    )
                    assert turn.status_code == 202
                    assert turn.json()["accepted"] is True

                    events = []
                    while True:
                        ev_name, ev_data = await asyncio.wait_for(q.get(), timeout=2.0)
                        events.append((ev_name, ev_data))
                        if ev_name == "done":
                            break
                    assert [e[0] for e in events] == [
                        "status",
                        "thought",
                        "chunk",
                        "meta",
                        "meta",
                        "done",
                    ]
                    done_payload = events[-1][1]
                    assert done_payload["message"]["role"] == "assistant"
                    assert "flowchart LR" in done_payload["message"]["content"]
                    assert (
                        "Checking constraints..." in done_payload["message"]["thoughts"]
                    )
                finally:
                    app.state.hub.unsubscribe(q)

                state = await client.get(f"/api/sessions/{sid1}")
                assert state.status_code == 200
                assert state.json()["in_flight"] is False
                assert len(state.json()["messages"]) == 2

                cfg = await client.post(
                    f"/api/sessions/{sid1}/config",
                    json={"config_id": "model", "value": "claude-sonnet-4"},
                )
                assert cfg.status_code == 200
                assert fake_conns[0].config_calls == [
                    ("acp-sess-1", "model", "claude-sonnet-4")
                ]

                cancel = await client.post(f"/api/sessions/{sid1}/cancel")
                assert cancel.status_code == 200
                assert cancel.json()["cancelled"] is True
                assert fake_conns[0].cancelled is True

                deleted = await client.delete(f"/api/sessions/{sid1}")
                assert deleted.status_code == 200
                assert await client.get(f"/api/sessions/{sid1}") is not None
                assert (await client.get(f"/api/sessions/{sid1}")).status_code == 404

    asyncio.run(_run())


def test_boundary_paste_utf8_thresholds_and_session_load_replay_suppression(tmp_path):
    async def _run():
        app, _users, fake_conns, _procs, _mods = _make_test_app(
            tmp_path, replay_on_load=True
        )
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )
                s1 = await client.post("/api/sessions", json={"harness": "agy"})
                sid1 = s1.json()["session"]["session_id"]

                # 4095 bytes stays inline.
                q = app.state.hub.subscribe(sid1)
                r1 = await client.post(
                    f"/api/sessions/{sid1}/prompt", json={"text": "a" * 4095}
                )
                assert r1.status_code == 202
                assert r1.json()["user_message"]["pastes"] == []
                while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
                    pass

                # Multi-byte UTF-8 (< 4096 chars, >= 4096 bytes) converts to Pasted file chip + resource block.
                multibyte = "\u0633" * 2048  # 2048 chars == 4096 UTF-8 bytes
                assert len(multibyte) < 4096
                assert len(multibyte.encode("utf-8")) == 4096
                r2 = await client.post(
                    f"/api/sessions/{sid1}/prompt", json={"text": multibyte}
                )
                assert r2.status_code == 202
                assert r2.json()["user_message"]["pastes"][0]["name"] == "Pasted file"
                assert r2.json()["user_message"]["pastes"][0]["bytes"] == 4096
                while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
                    pass
                app.state.hub.unsubscribe(q)

                _, sent_blocks = fake_conns[0].prompts[1]
                assert any(
                    getattr(b, "type", None) == "resource"
                    and getattr(getattr(b, "resource", None), "text", None) == multibyte
                    for b in sent_blocks
                )

                # Empty/whitespace prompt returns 400.
                empty = await client.post(
                    f"/api/sessions/{sid1}/prompt", json={"text": "   \n  "}
                )
                assert empty.status_code == 400

                # session/load replay suppresses historical chunks on SSE.
                q2 = app.state.hub.subscribe("reloaded-sid")
                try:
                    await app.state.acp_bridge.open_session(
                        "reloaded-sid", "agy", resume_acp_session_id="acp-hist-1"
                    )
                    assert q2.empty()
                finally:
                    app.state.hub.unsubscribe(q2)

    asyncio.run(_run())


def test_negative_validation_fail_closed_envs_turn_error_and_sse_revocation(tmp_path):
    async def _run():
        app, users_path, _conns, _procs, mods = _make_test_app(
            tmp_path, raise_on_prompt=RuntimeError("boom")
        )
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                assert (await client.get("/api/sessions")).status_code == 401
                for bad_json in ("[]", '"hello"', "null", "{bad"):
                    resp = await client.post(
                        "/api/login",
                        content=bad_json,
                        headers={"Content-Type": "application/json"},
                    )
                    assert resp.status_code == 400

                await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )
                bad_harness = await client.post(
                    "/api/sessions", json={"harness": "unknown"}
                )
                assert bad_harness.status_code == 400

                for path in (
                    "/api/sessions/missing",
                    "/api/sessions/missing/prompt",
                    "/api/sessions/missing/config",
                    "/api/sessions/missing/cancel",
                ):
                    if path.endswith("/missing"):
                        assert (await client.get(path)).status_code == 404
                        assert (await client.delete(path)).status_code == 404
                    else:
                        assert (
                            await client.post(path, json={"text": "x"})
                        ).status_code == 404

                s1 = await client.post("/api/sessions", json={"harness": "agy"})
                sid1 = s1.json()["session"]["session_id"]

                for bad_body in ("[]", '"str"', "null"):
                    r = await client.post(
                        f"/api/sessions/{sid1}/prompt",
                        content=bad_body,
                        headers={"Content-Type": "application/json"},
                    )
                    assert r.status_code == 400
                    r_cfg = await client.post(
                        f"/api/sessions/{sid1}/config",
                        content=bad_body,
                        headers={"Content-Type": "application/json"},
                    )
                    assert r_cfg.status_code == 400

                for bad_pastes in (123, ["bad"], [{"text": 5}]):
                    r = await client.post(
                        f"/api/sessions/{sid1}/prompt",
                        json={"text": "hi", "pastes": bad_pastes},
                    )
                    assert r.status_code == 400

                # Spoofed client byte count is overwritten by server-computed UTF-8 length,
                # and ACP prompt exception emits SSE turn_error (not "error").
                q = app.state.hub.subscribe(sid1)
                try:
                    r = await client.post(
                        f"/api/sessions/{sid1}/prompt",
                        json={
                            "text": "hi",
                            "pastes": [{"id": "p1", "text": "hello", "bytes": 999999}],
                        },
                    )
                    assert r.status_code == 202
                    assert r.json()["user_message"]["pastes"][0]["bytes"] == 5
                    while True:
                        ev_name, ev_data = await asyncio.wait_for(q.get(), timeout=2.0)
                        if ev_name == "status":
                            continue
                        assert ev_name == "turn_error"
                        assert "boom" in ev_data["error"]
                        break
                finally:
                    app.state.hub.unsubscribe(q)

        # Fail-closed env builders when zero-tool profile/settings are missing.
        bridge_mod = mods["acp_bridge"]
        gemini_spec = next(h for h in bridge_mod.DEFAULT_HARNESSES if h.id == "gemini")
        assert (
            "-e" in gemini_spec.args
            and "none" in gemini_spec.args
            and "--acp" in gemini_spec.args
        )
        empty_root = tmp_path / "empty_repo"
        empty_root.mkdir()
        fake_home = tmp_path / "empty_home"
        fake_home.mkdir()
        old_home = Path.home()
        monkey_home = os.environ.get("HOME")
        os.environ["HOME"] = str(fake_home)
        try:
            with pytest.raises(RuntimeError):
                bridge_mod._opencode_brain_env(empty_root)
            with pytest.raises(RuntimeError):
                bridge_mod._gemini_brain_env(empty_root)
        finally:
            if monkey_home is None:
                os.environ.pop("HOME", None)
            else:
                os.environ["HOME"] = monkey_home

        # Disabling user revokes active SSE stream.
        app2, users2, _c, _p, _m = _make_test_app(tmp_path / "sse_revoke")
        with TestClient(app2, base_url="http://127.0.0.1:8110") as tc:
            assert (
                tc.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                ).status_code
                == 200
            )
            data = json.loads(users2.read_text(encoding="utf-8"))
            data["users"][0]["enabled"] = False
            users2.write_text(json.dumps(data), encoding="utf-8")
            with tc.stream("GET", "/api/events") as resp:
                assert resp.status_code == 401

    asyncio.run(_run())


def test_concurrency_in_flight_409_single_spawn_dead_recovery_and_cancel_on_delete(
    tmp_path,
):
    async def _run():
        gate = asyncio.Event()
        entered = asyncio.Event()
        app, _users, fake_conns, fake_procs, _mods = _make_test_app(
            tmp_path, gate=gate, entered=entered
        )
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )

                # Two concurrent open_session calls for the same id spawn only one subprocess.
                await asyncio.gather(
                    app.state.acp_bridge.open_session("race-sid", "agy"),
                    app.state.acp_bridge.open_session("race-sid", "agy"),
                )
                assert len(fake_conns) == 1

                s1 = await client.post("/api/sessions", json={"harness": "agy"})
                sid1 = s1.json()["session"]["session_id"]

                r1 = await client.post(
                    f"/api/sessions/{sid1}/prompt", json={"text": "Long turn"}
                )
                assert r1.status_code == 202
                await asyncio.wait_for(entered.wait(), timeout=2.0)

                # While blocked, GET reports in_flight=True + live pending snapshot, and 2nd POST returns 409.
                snap = await client.get(f"/api/sessions/{sid1}")
                assert snap.status_code == 200
                assert snap.json()["in_flight"] is True
                assert "flowchart LR" in snap.json()["pending"]["reply"]
                assert "Checking constraints..." in snap.json()["pending"]["thoughts"]

                conflict = await client.post(
                    f"/api/sessions/{sid1}/prompt", json={"text": "Overlap"}
                )
                assert conflict.status_code == 409

                # Deleting session while turn is blocked cancels cleanly without IntegrityError.
                deleted = await client.delete(f"/api/sessions/{sid1}")
                assert deleted.status_code == 200
                gate.set()

                # Dead subprocess is evicted and transparently reopened on next send_prompt.
                s2 = await client.post("/api/sessions", json={"harness": "agy"})
                sid2 = s2.json()["session"]["session_id"]
                before_count = len(fake_conns)
                fake_procs[-1].returncode = 1
                q2 = app.state.hub.subscribe(sid2)
                try:
                    r2 = await client.post(
                        f"/api/sessions/{sid2}/prompt", json={"text": "Recover"}
                    )
                    assert r2.status_code == 202
                    while (await asyncio.wait_for(q2.get(), timeout=2.0))[0] != "done":
                        pass
                finally:
                    app.state.hub.unsubscribe(q2)
                assert len(fake_conns) == before_count + 1

    asyncio.run(_run())


def test_acp_client_denies_all_permissions_and_filesystem_calls():
    mods = _load_viewer_modules()
    events = []
    client = mods["acp_bridge"].BrainAcpClient(
        lambda name, data: events.append((name, data))
    )

    async def _run():
        perm = await client.request_permission([], "s1", SimpleNamespace())
        assert perm.outcome.outcome == "cancelled"
        for call in (
            client.read_text_file("/etc/passwd", "s1"),
            client.write_text_file("x", "/tmp/x", "s1"),
            client.create_terminal("id", "s1"),
        ):
            with pytest.raises(acp.RequestError):
                await call

    asyncio.run(_run())


def test_large_paste_utf8_chunking_and_multi_resource_dispatch(tmp_path):
    async def _run():
        app, _users, fake_conns, _procs, mods = _make_test_app(tmp_path)
        bridge_mod = mods["acp_bridge"]
        limit = bridge_mod.MAX_RESOURCE_CHUNK_BYTES

        # 1. Multi-line >160 KB string preserves exact content and <= limit per chunk.
        multiline = ("line_0123456789abcdef\n" * 8000) + "TAIL_SENTINEL_160KB_OK\n"
        assert len(multiline.encode("utf-8")) > 160_000
        ml_chunks = bridge_mod._chunk_utf8_text(multiline, limit)
        assert len(ml_chunks) >= 3
        assert "".join(ml_chunks) == multiline
        assert all(len(c.encode("utf-8")) <= limit for c in ml_chunks)

        # 2. Single-line >130 KB multi-byte UTF-8 string (zero newlines) splits on valid UTF-8 boundaries.
        single_line = "\u0633\u0644\u0627\u0645\U0001f680" * 12000
        assert len(single_line.encode("utf-8")) > 130_000
        sl_chunks = bridge_mod._chunk_utf8_text(single_line, limit)
        assert len(sl_chunks) >= 3
        assert "".join(sl_chunks) == single_line
        assert all(len(c.encode("utf-8")) <= limit for c in sl_chunks)

        # 3. AcpBridgeManager.send_prompt sends multi-resource #part{i}of{n} for >64 KiB
        #    and single paste://<id> for <=64 KiB.
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )
                s1 = await client.post("/api/sessions", json={"harness": "agy"})
                sid1 = s1.json()["session"]["session_id"]

                q = app.state.hub.subscribe(sid1)
                try:
                    r_big = await client.post(
                        f"/api/sessions/{sid1}/prompt",
                        json={
                            "text": "Check tail",
                            "pastes": [{"id": "big1", "text": multiline}],
                        },
                    )
                    assert r_big.status_code == 202
                    while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
                        pass

                    r_small = await client.post(
                        f"/api/sessions/{sid1}/prompt",
                        json={
                            "text": "Check small",
                            "pastes": [{"id": "sm1", "text": "small-body"}],
                        },
                    )
                    assert r_small.status_code == 202
                    while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
                        pass
                finally:
                    app.state.hub.unsubscribe(q)

        assert len(fake_conns[0].prompts) == 3
        big_res = [
            b.resource
            for _sid, blk in fake_conns[0].prompts[:2]
            for b in blk
            if getattr(b, "type", None) == "resource"
        ]
        assert len(big_res) == len(ml_chunks)
        assert [r.uri for r in big_res] == [
            f"paste://big1#part{i}of{len(ml_chunks)}"
            for i in range(1, len(ml_chunks) + 1)
        ]
        assert "".join(r.text for r in big_res) == multiline
        assert "TAIL_SENTINEL_160KB_OK" in big_res[-1].text

        _, small_blocks = fake_conns[0].prompts[2]
        small_res = [
            b.resource for b in small_blocks if getattr(b, "type", None) == "resource"
        ]
        assert len(small_res) == 1
        assert small_res[0].uri == "paste://sm1"
        assert small_res[0].text == "small-body"

    asyncio.run(_run())


def test_strategy_c_multi_turn_ingestion_suppresses_ack_and_preserves_300kb_payload(
    tmp_path,
):
    async def _run():
        app, _users, fake_conns, _procs, mods = _make_test_app(tmp_path)
        limit_turn = mods["acp_bridge"].MAX_SINGLE_TURN_PASTE_BYTES
        payload = ("row_0123456789abcdef_\n" * 14000) + "TAIL_SENTINEL_300KB_OK\n"
        assert len(payload.encode("utf-8")) >= 300_000

        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )
                s1 = await client.post("/api/sessions", json={"harness": "agy"})
                sid1 = s1.json()["session"]["session_id"]

                q = app.state.hub.subscribe(sid1)
                events = []
                try:
                    resp = await client.post(
                        f"/api/sessions/{sid1}/prompt",
                        json={
                            "text": "Analyze 300KB file",
                            "pastes": [{"id": "big300", "text": payload}],
                        },
                    )
                    assert resp.status_code == 202
                    while True:
                        ev_name, ev_data = await asyncio.wait_for(q.get(), timeout=2.0)
                        events.append((ev_name, ev_data))
                        if ev_name == "done":
                            break
                finally:
                    app.state.hub.unsubscribe(q)

        # 3 turns: 2 preparatory batches + 1 final turn.
        assert len(fake_conns[0].prompts) == 3
        reconstructed = []
        for _acp_sid, blocks in fake_conns[0].prompts:
            res_blocks = [
                b.resource for b in blocks if getattr(b, "type", None) == "resource"
            ]
            batch_bytes = sum(len(r.text.encode("utf-8")) for r in res_blocks)
            assert batch_bytes <= limit_turn
            reconstructed.extend(r.text for r in res_blocks)
        assert "".join(reconstructed) == payload

        # Status events fired, preparatory ACK/thought suppressed, final message preserved.
        status_msgs = [d["message"] for n, d in events if n == "status"]
        assert any("batch 1/3" in m for m in status_msgs)
        assert any("batch 2/3" in m for m in status_msgs)
        assert not any(d.get("text") == "ACK" for n, d in events if n == "chunk")
        assert not any(
            "Prep thought" in d.get("text", "") for n, d in events if n == "thought"
        )
        done_msg = events[-1][1]["message"]
        assert "ACK" not in done_msg["content"]
        assert "Prep thought" not in done_msg["thoughts"]
        assert "flowchart LR" in done_msg["content"]
        assert "Checking constraints..." in done_msg["thoughts"]

    asyncio.run(_run())


def test_strategy_c_cancel_mid_ingestion_aborts_cleanly(tmp_path):
    async def _run():
        app, _users, fake_conns, _procs, _mods = _make_test_app(
            tmp_path, stop_reason_sequence=["cancelled"]
        )
        payload = ("row_0123456789abcdef_\n" * 14000) + "TAIL_SENTINEL_300KB_OK\n"
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )
                s1 = await client.post("/api/sessions", json={"harness": "agy"})
                sid1 = s1.json()["session"]["session_id"]
                q = app.state.hub.subscribe(sid1)
                try:
                    await client.post(
                        f"/api/sessions/{sid1}/prompt",
                        json={
                            "text": "Analyze",
                            "pastes": [{"id": "c1", "text": payload}],
                        },
                    )
                    while True:
                        ev_name, ev_data = await asyncio.wait_for(q.get(), timeout=2.0)
                        if ev_name == "done":
                            assert ev_data["stop_reason"] == "cancelled"
                            break
                finally:
                    app.state.hub.unsubscribe(q)
        assert len(fake_conns[0].prompts) == 1

    asyncio.run(_run())


def test_sse_stream_emits_retry_2000_hint(tmp_path):
    async def _run():
        app, _users, _c, _p, _m = _make_test_app(tmp_path)
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                login = await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )
                assert login.status_code == 200
                cookie = login.cookies["bv_session"]

            from starlette.requests import Request

            route = next(
                r for r in app.routes if getattr(r, "path", None) == "/api/events"
            )
            scope = {
                "type": "http",
                "method": "GET",
                "path": "/api/events",
                "query_string": b"",
                "headers": [(b"cookie", f"bv_session={cookie}".encode("ascii"))],
                "client": ("127.0.0.1", 12345),
            }
            resp = await route.endpoint(Request(scope))
            assert resp.status_code == 200
            it = resp.body_iterator
            try:
                first = await it.__anext__()
                second = await it.__anext__()
                assert first == "retry: 2000\n\n"
                assert second == "event: ping\ndata: {}\n\n"
            finally:
                await it.aclose()

    asyncio.run(_run())


def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
    viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
    assert (
        "https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js" in index_html
    )
    assert not (STATIC / "mermaid.min.js").exists()
    assert "mermaid.initialize" in viewer_js
    assert "mermaid.render" in viewer_js
    assert 'addEventListener("done"' in viewer_js
    assert 'addEventListener("turn_error"' in viewer_js
    assert 'addEventListener("status"' in viewer_js
    assert "selectSeq" in viewer_js
    assert "optgroup" in viewer_js
    assert "ignoreAuthRedirect" in viewer_js
    assert "AbortController" in viewer_js
    assert "visibilitychange" in viewer_js
    assert "jump-latest" in index_html and "jump-latest" in viewer_js
    assert "session-search" in index_html and "session-search" in viewer_js
    assert "btn-sidebar-toggle" in index_html and "btn-sidebar-toggle" in viewer_js
    assert "btn-retry-load" in index_html and "btn-retry-load" in viewer_js
    assert 'role="tablist"' in index_html
    assert 'id="toggle-thoughts"' in index_html
    assert 'id="paste-chips"' in index_html
    assert "btn-record-voice" in index_html and "btn-record-voice" in viewer_js
    assert "voice-tray" in index_html and "voice-tray" in viewer_js
    assert "btn-focus-mode" in index_html and "btn-focus-mode" in viewer_js
    assert (
        "btn-fullscreen-toggle" in index_html and "btn-fullscreen-toggle" in viewer_js
    )
    assert "focus-restore-bar" in index_html and "focus-restore-bar" in viewer_js
    assert "btn-exit-focus" in index_html and "btn-exit-focus" in viewer_js
    assert "session-more-btn" in viewer_js
    assert (
        "selection-comment-popover" in index_html
        and "selection-comment-popover" in viewer_js
    )
    assert (
        "btn-selection-comment" in index_html and "btn-selection-comment" in viewer_js
    )
    assert "review-comments-tray" in index_html and "review-comments-tray" in viewer_js
    assert "review-comments-list" in index_html and "review-comments-list" in viewer_js
    assert (
        "btn-clear-review-comments" in index_html
        and "btn-clear-review-comments" in viewer_js
    )
    # CDN-first: Google Fonts v2 + jsDelivr Bootstrap 5.3.3 (SRI); no vendored frontend assets.
    assert "https://fonts.googleapis.com/css2?" in index_html
    assert "family=Inter:wght@400;500;600;700" in index_html
    assert "family=JetBrains+Mono:wght@400;500;600;700" in index_html
    assert "family=Vazirmatn:wght@400;500;600;700" in index_html
    assert "display=swap" in index_html
    assert (
        "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
        in index_html
    )
    assert 'integrity="sha384-' in index_html
    assert 'crossorigin="anonymous"' in index_html
    assert "vendor/bootstrap.min.css" not in index_html
    assert "?v=21" in index_html
    assert "/composer/theme.css?v=21" in index_html
    assert "/static/viewer.css?v=21" in index_html
    assert "/static/viewer.js?v=21" in index_html
    assert 'id="btn-notify-settings"' in index_html
    assert 'id="notify-popover"' in index_html
    notify_btn = index_html.split('id="btn-notify-settings"', 1)[1].split("</button>", 1)[0]
    assert 'aria-haspopup="dialog"' in notify_btn
    status_tag = index_html.split('id="notify-permission-status"', 1)[1].split(">", 1)[0]
    assert 'role="status"' in status_tag
    assert 'aria-live="polite"' in status_tag
    popover_css = viewer_css.split(".notify-popover {", 1)[1].split("}", 1)[0]
    assert "position: fixed" in popover_css
    assert "width: 196px" in viewer_css
    assert "width: 260px" in viewer_css
    assert "padding-top: 4.25rem" in viewer_css
    assert "Copy XML" in viewer_js

    node = shutil.which("node")
    assert node, "node required"
    res = subprocess.run(
        [node, "--check", str(STATIC / "viewer.js")], capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr


def test_persisted_config_reapplied_openui_pref_first_turn_only_and_meta_telemetry(
    tmp_path,
):
    async def _run():
        app, _users, fake_conns, _procs, _mods = _make_test_app(tmp_path)
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )
                s1 = await client.post("/api/sessions", json={"harness": "agy"})
                assert s1.status_code == 201
                sid1 = s1.json()["session"]["session_id"]
                assert s1.json()["session"]["meta"]["agent"]["name"] == "fake-agy"

                c1 = await client.post(
                    f"/api/sessions/{sid1}/config",
                    json={"config_id": "model", "value": "claude-sonnet-4"},
                )
                c2 = await client.post(
                    f"/api/sessions/{sid1}/config",
                    json={"config_id": "variant", "value": "low"},
                )
                assert c1.status_code == 200 and c2.status_code == 200
                assert c2.json()["session"]["selected_config"] == {
                    "model": "claude-sonnet-4",
                    "variant": "low",
                }

                q = app.state.hub.subscribe(sid1)
                try:
                    await client.post(
                        f"/api/sessions/{sid1}/prompt", json={"text": "First turn"}
                    )
                    seen_meta = False
                    while True:
                        ev_name, _ev_data = await asyncio.wait_for(q.get(), timeout=2.0)
                        if ev_name == "meta":
                            seen_meta = True
                        if ev_name == "done":
                            break
                    assert seen_meta is True

                    await client.post(
                        f"/api/sessions/{sid1}/prompt", json={"text": "Second turn"}
                    )
                    while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
                        pass
                finally:
                    app.state.hub.unsubscribe(q)

                turn1_texts = [
                    b.text
                    for b in fake_conns[0].prompts[0][1]
                    if getattr(b, "type", None) == "text"
                ]
                turn2_texts = [
                    b.text
                    for b in fake_conns[0].prompts[1][1]
                    if getattr(b, "type", None) == "text"
                ]
                assert any("root = Stack" in t for t in turn1_texts)
                assert not any("Explicit Manager Request" in t for t in turn2_texts)
                assert any(
                    "Brain ACP Chat: Manager explicitly requests OpenUI Lang" in t
                    for t in turn2_texts
                )

                await app.state.acp_bridge.close_session(sid1)
                q2 = app.state.hub.subscribe(sid1)
                try:
                    await client.post(
                        f"/api/sessions/{sid1}/prompt", json={"text": "After restart"}
                    )
                    while (await asyncio.wait_for(q2.get(), timeout=2.0))[0] != "done":
                        pass
                finally:
                    app.state.hub.unsubscribe(q2)

                assert ("acp-sess-1", "model", "claude-sonnet-4") in fake_conns[
                    1
                ].config_calls
                assert ("acp-sess-1", "variant", "low") in fake_conns[1].config_calls

                state = await client.get(f"/api/sessions/{sid1}")
                meta = state.json()["session"]["meta"]
                assert meta["usage"]["used"] == 12000
                assert meta["usage"]["size"] == 100000
                assert (
                    meta["last_usage"].get(
                        "totalTokens", meta["last_usage"].get("total_tokens")
                    )
                    == 170
                )

    asyncio.run(_run())


def test_sqlite_store_migrates_legacy_chat_sessions_idempotently(tmp_path):
    import sqlite3

    mods = _load_viewer_modules()
    db_path = tmp_path / "legacy.sqlite"
    conn = sqlite3.connect(str(db_path))
    conn.executescript(
        """
        CREATE TABLE chat_sessions (
            session_id TEXT PRIMARY KEY,
            harness TEXT NOT NULL,
            title TEXT NOT NULL,
            acp_session_id TEXT NOT NULL DEFAULT '',
            config_options_json TEXT NOT NULL DEFAULT '[]',
            created_at INTEGER NOT NULL,
            updated_at INTEGER NOT NULL
        );
        INSERT INTO chat_sessions VALUES ('s1', 'agy', 'Legacy', 'acp1', '[]', 100, 100);
        """
    )
    conn.close()

    store = mods["store"].ViewerStore(db_path)
    try:
        sess = store.get_chat_session("s1")
        assert sess is not None
        assert sess["selected_config"] == {}
        assert sess["meta"] == {}
        assert sess["pinned"] is False
        assert sess["archived"] is False
        updated = store.update_chat_session(
            "s1",
            selected_config={"model": "m1"},
            meta={"usage": {"used": 5, "size": 10}},
        )
        assert updated["selected_config"] == {"model": "m1"}
        assert updated["meta"] == {"usage": {"used": 5, "size": 10}}
    finally:
        store.close()


def test_node_viewer_js_thought_throttling_incremental_poll_and_theme_toggle():
    node = shutil.which("node")
    assert node, "node binary required"
    script = """
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");

    const elements = {};
    let replaceFeedCalls = 0;

    function makeEl(id) {
      return {
        id, hidden: false, textContent: "", innerHTML: "", className: "", value: "",
        checked: false, disabled: false, style: {}, dataset: {}, children: [], attrs: {}, listeners: {},
        scrollTop: 0, scrollHeight: 100, clientHeight: 100, parentNode: null, isConnected: true,
        classList: {
          _set: new Set(),
          add(c) { this._set.add(c); },
          remove(c) { this._set.delete(c); },
          toggle(c, f) { if (f === undefined) { if (this._set.has(c)) { this._set.delete(c); return false; } this._set.add(c); return true; } if (f) this._set.add(c); else this._set.delete(c); return Boolean(f); },
          contains(c) { return this._set.has(c); }
        },
        setAttribute(k, v) { this.attrs[k] = v; },
        getAttribute(k) { return this.attrs[k]; },
        appendChild(c) { c.parentNode = this; this.children.push(c); return c; },
        insertBefore(c, ref) { c.parentNode = this; const idx = this.children.indexOf(ref); if (idx >= 0) this.children.splice(idx, 0, c); else this.children.push(c); return c; },
        removeChild(c) { const idx = this.children.indexOf(c); if (idx >= 0) { this.children.splice(idx, 1); c.parentNode = null; } return c; },
        replaceChildren() { if (this.id === "feed") replaceFeedCalls++; this.children = []; },
        addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
        contains(target) {
          if (target === this) return true;
          return this.children.some(c => c.contains && c.contains(target));
        },
        querySelector(sel) {
          const q = [...this.children];
          while (q.length) {
            const cur = q.shift();
            if (sel === ".msg-body" && cur.className === "msg-body") return cur;
            if (sel.includes('data-role="thoughts"') && cur.dataset && cur.dataset.role === "thoughts") return cur;
            if (sel.includes('data-role="status"') && cur.dataset && cur.dataset.role === "status") return cur;
            if (cur.children) q.push(...cur.children);
          }
          return null;
        },
        querySelectorAll(sel) {
          const out = [];
          const q = [...this.children];
          while (q.length) {
            const cur = q.shift();
            if (sel === "article.msg-card[data-message-id]" && cur.className.includes("msg-card") && cur.dataset.messageId) out.push(cur);
            if (sel.includes('data-role="thoughts"') && cur.dataset && cur.dataset.role === "thoughts") out.push(cur);
            if (sel === ".mermaid-body" && cur.className === "mermaid-body") out.push(cur);
            if (cur.children) q.push(...cur.children);
          }
          return out;
        },
        click() { (this.listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {} })); },
      };
    }

    for (const id of [
      "login-view","viewer-view","login-form","login-username","login-password","login-error",
      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
      "session-controls","harness-select","btn-new-chat","btn-empty-new-chat","config-controls",
      "toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar","session-tabs",
      "feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load","waiting-state",
      "feed","jump-latest","composer-form","paste-chips","chat-input","composer-size","btn-send","btn-cancel"
    ]) elements[id] = makeEl(id);

    const esList = [];
    class FakeEventSource {
      constructor(url) { this.url = url; this.readyState = 1; this.listeners = {}; esList.push(this); }
      addEventListener(n, fn) { (this.listeners[n] = this.listeners[n] || []).push(fn); }
      close() { this.readyState = 2; }
      emit(n, data) { (this.listeners[n] || []).forEach(fn => fn({ data: JSON.stringify(data) })); }
    }

    let docTheme = "dark";
    const storage = {};
    const sessionStateResp = {
      session: { session_id: "s1", harness: "agy", title: "T1", updated_at: Date.now(), config_options: [], meta: {} },
      messages: [{ message_id: "m1", role: "user", content: "Hi", thoughts: "", pastes: [] }],
      in_flight: true,
      pending: { reply: "", thoughts: "", status: "Thinking..." },
    };

    const sandbox = {
      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date,
      encodeURIComponent, AbortController: class { constructor(){ this.signal={}; } abort(){} },
      EventSource: FakeEventSource,
      setTimeout: () => 1, clearTimeout: () => {}, setInterval: () => 1, clearInterval: () => {},
      localStorage: { getItem: k => storage[k] || null, setItem: (k, v) => { storage[k] = String(v); } },
      addEventListener() {},
      navigator: {},
      document: {
        hidden: false,
        documentElement: { setAttribute(k, v) { if (k === "data-bs-theme") docTheme = v; } },
        getElementById: id => elements[id] || null,
        createElement: tag => makeEl(tag),
        addEventListener() {},
      },
      mermaid: {
        initialize() {},
        render() { return Promise.resolve({ svg: "<svg></svg>" }); },
      },
      BrainViewerSegmenter: { segmentBrainOutput: c => [{ type: "markdown", raw: c }] },
      BrainViewerMarkdown: { renderSafeMarkdown: c => c, sanitizeHtmlAllowlist: c => c },
      fetch(url) {
        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: [sessionStateResp.session] })) });
        if (url === "/api/sessions/s1") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify(sessionStateResp)) });
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
    };
    sandbox.window = sandbox;
    sandbox.globalThis = sandbox;
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);

    (async () => {
      await new Promise(r => setImmediate(r));
      const es = esList[0];
      assert(es, "SSE connected");

      for (let i = 0; i < 500; i++) es.emit("thought", { session_id: "s1", text: "t" + i + " " });
      const th = elements["feed"].children[1].querySelector('div[data-role="thoughts"]');
      assert.strictEqual(th.textContent, "", "thought DOM must stay empty while hidden");

      elements["toggle-thoughts"].checked = true;
      (elements["toggle-thoughts"].listeners.change || []).forEach(fn => fn());
      assert(th.textContent.includes("t0 ") && th.textContent.includes("t499 "), "buffered thoughts flush on toggle");

      const beforeReplace = replaceFeedCalls;
      if (es.onerror) es.onerror();
      if (es.onopen) es.onopen();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(replaceFeedCalls, beforeReplace, "incremental reconcile must not wipe #feed");

      elements["btn-theme-toggle"].click();
      assert.strictEqual(docTheme, "light");
      assert.strictEqual(elements["btn-theme-toggle"].getAttribute("aria-label"), "Switch to dark theme");
      elements["btn-theme-toggle"].click();
      assert.strictEqual(docTheme, "dark");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run(
        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr + res.stdout


def test_stale_brain_viewer_references_cleaned():
    aliases = (ROOT / "scripts" / "shell-aliases.sh").read_text(encoding="utf-8")
    assert "prompts/brain.md" in aliases
    assert "prompts/brain-viewer.md" not in aliases
    grok_cfg = (
        ROOT / "harnesses" / "cognitive-lead-grok" / "config.toml.template"
    ).read_text(encoding="utf-8")
    assert "brain-viewer" not in grok_cfg


def test_acp_slash_commands_and_openui_bypass(tmp_path):
    """Verify AvailableCommandsUpdate capture and slash-command OpenUI bypass."""
    import contextlib
    from types import SimpleNamespace
    import acp
    import acp.schema as s
    from acp_bridge import (
        ACP_CHAT_OPENUI_PREFERENCE,
        ACP_CHAT_OPENUI_REMINDER,
        AcpBridgeManager,
        _serialize_commands,
    )

    cmds = _serialize_commands(
        [
            {"name": "/usage", "description": "Show quota"},
            s.AvailableCommand(name="model", description="Switch model"),
        ]
    )
    assert cmds == [
        {"name": "usage", "description": "Show quota", "input_hint": ""},
        {"name": "model", "description": "Switch model", "input_hint": ""},
    ]

    recorded_prompts: list[list[str]] = []

    class _FakeConn:
        def __init__(self, on_update):
            self._on_update = on_update

        async def initialize(self, **_kw):
            return SimpleNamespace(
                agent_info=SimpleNamespace(name="agy", version="1.0")
            )

        async def new_session(self, **_kw):
            await self._on_update(
                "acp-s1",
                s.AvailableCommandsUpdate(
                    session_update="available_commands_update",
                    available_commands=[
                        s.AvailableCommand(name="usage", description="Quota")
                    ],
                ),
            )
            return SimpleNamespace(session_id="acp-s1", config_options=[], modes=None)

        async def prompt(self, *, prompt, session_id):
            texts = [getattr(b, "text", "") for b in prompt if hasattr(b, "text")]
            recorded_prompts.append(texts)
            return SimpleNamespace(stop_reason="end_turn", usage=None)

        async def cancel(self, **_kw):
            return None

    async def _fake_connect(_spec, client, _cwd):
        conn = _FakeConn(client.session_update)
        stack = contextlib.AsyncExitStack()
        return conn, None, stack

    events: list[tuple[str, dict]] = []

    async def _run():
        mgr = AcpBridgeManager(
            tmp_path,
            publish_fn=lambda evt, data: events.append((evt, data)),
            connector=_fake_connect,
        )
        acp_sid, _cfg = await mgr.open_session("local-1", "agy")
        assert acp_sid == "acp-s1"
        assert mgr.get_available_commands("local-1") == [
            {"name": "usage", "description": "Quota", "input_hint": ""}
        ]

        # Turn 1: full OpenUI preference prepended.
        await mgr.send_prompt("local-1", "agy", acp_sid, "Plan task X")
        # Turn 2: compact OpenUI reminder prepended.
        await mgr.send_prompt("local-1", "agy", acp_sid, "Refine step 2")
        # Turn 3: slash command bypasses OpenUI preference/reminder.
        await mgr.send_prompt("local-1", "agy", acp_sid, "/usage")

        assert ACP_CHAT_OPENUI_PREFERENCE in recorded_prompts[0][0]
        assert ACP_CHAT_OPENUI_REMINDER in recorded_prompts[1][0]
        assert recorded_prompts[2] == ["/usage"]
        assert any(evt == "commands" for evt, _ in events)

        # Boundary M5a: fresh session whose Turn 1 is /usage keeps display_pref_sent False,
        # so Turn 2 receives full ACP_CHAT_OPENUI_PREFERENCE.
        acp_sid2, _ = await mgr.open_session("local-2", "agy")
        await mgr.send_prompt("local-2", "agy", acp_sid2, "/usage")
        await mgr.send_prompt("local-2", "agy", acp_sid2, "Plan Y")
        assert recorded_prompts[3] == ["/usage"]
        assert ACP_CHAT_OPENUI_PREFERENCE in recorded_prompts[4][0]

        # Boundary M5b: paste-only turn still receives ACP_CHAT_OPENUI_PREFERENCE.
        acp_sid3, _ = await mgr.open_session("local-3", "agy")
        await mgr.send_prompt(
            "local-3", "agy", acp_sid3, "", pastes=[{"id": "p1", "text": "hello"}]
        )
        assert ACP_CHAT_OPENUI_PREFERENCE in recorded_prompts[5][0]
        await mgr.shutdown()

    asyncio.run(_run())


def test_grok_brain_env_fail_closed_and_available(tmp_path, monkeypatch):
    """Verify Grok zero-tool profile fails closed lazily and validates args_builder."""
    from acp_bridge import DEFAULT_HARNESSES, _grok_brain_args, _grok_brain_env

    fake_home = tmp_path / "empty-home"
    monkeypatch.setenv("HOME", str(fake_home))
    with pytest.raises(RuntimeError, match="Zero-tool Grok"):
        _grok_brain_env(tmp_path)

    grok_agent = fake_home / ".grok" / "agents" / "cognitive-brain.md"
    grok_agent.parent.mkdir(parents=True, exist_ok=True)
    grok_agent.write_text(
        (
            ROOT / "harnesses" / "cognitive-lead-grok" / "agents" / "cognitive-brain.md"
        ).read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    # Missing brain-profile directory must fail both env and args builders.
    with pytest.raises(RuntimeError, match="Grok brain profile is missing"):
        _grok_brain_env(tmp_path)
    with pytest.raises(RuntimeError, match="Grok brain profile is missing"):
        _grok_brain_args(tmp_path)

    profile = tmp_path / "harnesses" / "cognitive-lead-grok" / "brain-profile"
    cfg = profile / ".grok" / "config.toml"
    tools = profile / "disallowed-tools.txt"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    cfg.write_text("   \n", encoding="utf-8")
    tools.write_text("search_tool,use_tool\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="is empty"):
        _grok_brain_args(tmp_path)

    cfg.write_text('[mcp_servers.browser]\nurl = "http://127.0.0.1:9/mcp"\nenabled = false\n', encoding="utf-8")
    for bad_tools in ("   \n", "search_tool,,use_tool\n", "search_tool,\n"):
        tools.write_text(bad_tools, encoding="utf-8")
        with pytest.raises(RuntimeError, match="empty or malformed"):
            _grok_brain_env(tmp_path)
        with pytest.raises(RuntimeError, match="empty or malformed"):
            _grok_brain_args(tmp_path)

    env = _grok_brain_env(ROOT)
    assert isinstance(env, dict)
    assert env["GROK_CURSOR_MCPS_ENABLED"] == "0"
    assert env["GROK_CURSOR_RULES_ENABLED"] == "0"
    assert env["GROK_CURSOR_SKILLS_ENABLED"] == "0"
    assert env["GROK_CURSOR_AGENTS_ENABLED"] == "0"
    by_id = {h.id: h for h in DEFAULT_HARNESSES}
    assert "grok" in by_id
    assert by_id["grok"].args == ()
    assert by_id["grok"].args_builder is not None
    assert by_id["grok"].session_cwd_builder is not None
    assert by_id["grok"].session_cwd_builder(ROOT) == ROOT / "harnesses" / "cognitive-lead-grok" / "brain-profile"
    assert by_id["agy"].session_cwd_builder is None
    grok_args = by_id["grok"].args_builder(ROOT)
    assert "--no-subagents" in grok_args
    assert "--disallowed-tools" in grok_args
    assert "--disable-web-search" in grok_args
    assert "--cwd" in grok_args
    assert any(part.endswith("harnesses/cognitive-lead-grok/brain-profile") for part in grok_args)
    tool_arg = grok_args[grok_args.index("--disallowed-tools") + 1]
    assert "search_tool" in tool_arg.split(",")
    assert "use_tool" in tool_arg.split(",")
    assert "cursor" not in by_id

    # Importing acp_bridge without harnesses/ must still succeed for other harnesses.
    isolated_dir = tmp_path / "isolated" / "brain-viewer"
    isolated_dir.mkdir(parents=True)
    for py_file in (ROOT / "brain-viewer").glob("*.py"):
        shutil.copy2(py_file, isolated_dir / py_file.name)
    proc = subprocess.run(
        [sys.executable, "-c", f"import sys; sys.path.insert(0, {str(isolated_dir)!r}); import acp_bridge"],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr


def test_open_session_uses_session_cwd_builder(tmp_path):
    """Verify open_session passes session_cwd_builder output to load_session and new_session."""
    from contextlib import AsyncExitStack
    from types import SimpleNamespace
    from acp_bridge import AcpBridgeManager, HarnessSpec

    recorded: list[tuple[str, str]] = []
    custom_cwd = tmp_path / "isolated-cwd"
    custom_cwd.mkdir()

    class _RecordingConn:
        async def initialize(self, **_kwargs):
            return SimpleNamespace(agent_capabilities=None)

        async def load_session(self, cwd: str, mcp_servers: list, session_id: str):
            recorded.append(("load", cwd))
            return SimpleNamespace(config_options=[])

        async def new_session(self, cwd: str, mcp_servers: list):
            recorded.append(("new", cwd))
            return SimpleNamespace(session_id="sid-1", config_options=[])

        async def cancel(self, session_id: str):
            return None

        async def close_session(self, session_id: str):
            return None

    async def _fake_connect(_spec, _client, _cwd):
        return _RecordingConn(), AsyncExitStack()

    async def _run():
        with_builder = HarnessSpec(
            id="custom",
            label="Custom",
            command="custom",
            args=(),
            session_cwd_builder=lambda _root: custom_cwd,
        )
        without_builder = HarnessSpec(
            id="plain",
            label="Plain",
            command="plain",
            args=(),
        )
        mgr = AcpBridgeManager(
            tmp_path,
            lambda _evt, _payload: None,
            harnesses=(with_builder, without_builder),
            connector=_fake_connect,
        )
        await mgr.open_session("s1", "custom", resume_acp_session_id="old-1")
        await mgr.open_session("s2", "custom")
        await mgr.open_session("s3", "plain")
        await mgr.shutdown()

    asyncio.run(_run())
    assert recorded == [
        ("load", str(custom_cwd)),
        ("new", str(custom_cwd)),
        ("new", str(tmp_path)),
    ]


def test_store_and_patch_session_pin_archive_rename(tmp_path, monkeypatch):
    """Verify SQLite pinned/archived migration, PATCH /api/sessions/{id}, and slash auto-title guard."""
    from server import create_app
    from starlette.testclient import TestClient

    users_file = _write_users(tmp_path)
    db_file = tmp_path / "viewer.sqlite"

    class _FakeBridge:
        def list_harnesses(self):
            return [{"id": "agy", "label": "Agy", "available": True}]

        def get_in_flight_snapshot(self, _sid):
            return None

        def get_available_commands(self, _sid):
            return [{"name": "usage", "description": "Quota", "input_hint": ""}]

        def get_session_meta(self, _sid):
            return {}

        async def open_session(self, *_a, **_kw):
            return "acp-1", []

        async def send_prompt(self, *_a, **_kw):
            return {
                "acp_session_id": "acp-1",
                "reply": "ok",
                "thoughts": "",
                "stop_reason": "end_turn",
                "config_options": [],
                "meta": {},
            }

        async def close_session(self, _sid):
            return None

        async def shutdown(self):
            return None

    app = create_app(db_path=db_file, users_path=users_file, bridge=_FakeBridge())
    with TestClient(app) as client:
        assert (
            client.post(
                "/api/login", json={"username": "admin", "password": "secret-pass"}
            ).status_code
            == 200
        )
        s1 = client.post("/api/sessions", json={"harness": "agy"}).json()["session"][
            "session_id"
        ]
        s2 = client.post("/api/sessions", json={"harness": "agy"}).json()["session"][
            "session_id"
        ]

        # Pin s1 -> s1 sorts before newer s2 and updated_at stays unchanged.
        before_updated = next(
            s["updated_at"]
            for s in client.get("/api/sessions").json()["sessions"]
            if s["session_id"] == s1
        )
        patch_ok = client.patch(
            f"/api/sessions/{s1}", json={"pinned": True, "title": "Pinned Chat"}
        )
        assert patch_ok.status_code == 200
        assert patch_ok.json()["session"]["pinned"] is True
        assert patch_ok.json()["session"]["title"] == "Pinned Chat"
        assert patch_ok.json()["session"]["updated_at"] == before_updated
        listed = client.get("/api/sessions").json()["sessions"]
        assert listed[0]["session_id"] == s1

        # Archive s1 -> updated_at stays unchanged.
        arch = client.patch(f"/api/sessions/{s1}", json={"archived": True})
        assert arch.status_code == 200
        assert arch.json()["session"]["archived"] is True
        assert arch.json()["session"]["updated_at"] == before_updated

        # Negative cases: empty/too-long title, bad types, empty body -> 400; unknown -> 404.
        assert (
            client.patch(f"/api/sessions/{s1}", json={"title": "   "}).status_code
            == 400
        )
        assert (
            client.patch(f"/api/sessions/{s1}", json={"title": "x" * 121}).status_code
            == 400
        )
        assert (
            client.patch(f"/api/sessions/{s1}", json={"pinned": "true"}).status_code
            == 400
        )
        assert (
            client.patch(f"/api/sessions/{s1}", json={"archived": 1}).status_code == 400
        )
        assert client.patch(f"/api/sessions/{s1}", json={}).status_code == 400
        assert (
            client.patch("/api/sessions/missing-id", json={"pinned": True}).status_code
            == 404
        )

        # Unauthenticated PATCH returns 401 without triggering lifespan teardown.
        saved_cookie = client.cookies.get("bv_session")
        client.cookies.delete("bv_session")
        try:
            assert (
                client.patch(f"/api/sessions/{s1}", json={"pinned": True}).status_code
                == 401
            )
        finally:
            if saved_cookie is not None:
                client.cookies.set("bv_session", saved_cookie)

        # Slash command must not overwrite default "agy chat" title.
        resp = client.post(
            f"/api/sessions/{s2}/prompt", json={"text": "/usage", "pastes": []}
        )
        assert resp.status_code == 202
        assert resp.json()["session"]["title"] == "agy chat"


def test_sse_stream_replays_cached_commands_on_connect(tmp_path):
    """Verify GET /api/events immediately replays cached commands after ping."""
    from server import create_app

    users_file = _write_users(tmp_path)
    db_file = tmp_path / "sse-cmds.sqlite"

    class _FakeBridge:
        def list_harnesses(self):
            return [{"id": "agy", "label": "Agy", "available": True}]

        def get_in_flight_snapshot(self, _sid):
            return None

        def get_available_commands(self, sid):
            return (
                [{"name": "usage", "description": "Quota", "input_hint": ""}]
                if sid == "s-cmd"
                else []
            )

        def get_session_meta(self, _sid):
            return {}

        async def open_session(self, *_a, **_kw):
            return "acp-1", []

        async def shutdown(self):
            return None

    async def _run():
        app = create_app(db_path=db_file, users_path=users_file, bridge=_FakeBridge())
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                login = await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )
                assert login.status_code == 200
                cookie = login.cookies["bv_session"]

            from starlette.requests import Request

            route = next(
                r for r in app.routes if getattr(r, "path", None) == "/api/events"
            )
            scope = {
                "type": "http",
                "method": "GET",
                "path": "/api/events",
                "query_string": b"session_id=s-cmd",
                "headers": [(b"cookie", f"bv_session={cookie}".encode("ascii"))],
                "client": ("127.0.0.1", 12345),
            }
            resp = await route.endpoint(Request(scope))
            assert resp.status_code == 200
            it = resp.body_iterator
            try:
                first = await asyncio.wait_for(it.__anext__(), timeout=2.0)
                second = await asyncio.wait_for(it.__anext__(), timeout=2.0)
                third = await asyncio.wait_for(it.__anext__(), timeout=2.0)
                assert first == "retry: 2000\n\n"
                assert second == "event: ping\ndata: {}\n\n"
                assert third.startswith("event: commands\n")
                assert '"usage"' in third
                assert '"s-cmd"' in third
            finally:
                await it.aclose()

    asyncio.run(_run())


def test_segmenter_generic_code_fences_and_viewer_js_final_pass():
    """Verify generic fence segmentation, BarChart data-pct hydration, slash menu, inbox actions, and drafts."""
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")

    script = r"""
    const assert = require("assert");
    const fs = require("fs");
    const vm = require("vm");

    const segMod = require("./brain-viewer/static/segmenter.js");
    const segs = segMod.segmentBrainOutput(
      "Intro\n```bash\necho hi\n```\n```\nplain\n```\n```xml\n<hands_discovery_task></hands_discovery_task>\n```"
    );
    assert.strictEqual(segs.filter(s => s.type === "code").length, 2);
    assert.strictEqual(segs.find(s => s.type === "code" && s.lang === "bash").raw, "echo hi");
    assert.strictEqual(segs.find(s => s.type === "code" && s.lang === "text").raw, "plain");
    assert.strictEqual(segs.filter(s => s.type === "hands_xml").length, 1);

    function makeEl(tag, id) {
      const el = {
        tagName: tag.toUpperCase(),
        id: id || "",
        className: "",
        hidden: false,
        disabled: false,
        checked: false,
        value: "",
        textContent: "",
        _innerHTML: "",
        children: [],
        dataset: {},
        style: {},
        listeners: {},
        parentNode: null,
        classList: {
          _set: new Set(),
          add(c) { this._set.add(c); },
          remove(c) { this._set.delete(c); },
          toggle(c, force) {
            if (force === undefined) { if (this._set.has(c)) this._set.delete(c); else this._set.add(c); }
            else if (force) this._set.add(c); else this._set.delete(c);
          },
          contains(c) { return this._set.has(c); },
        },
        setAttribute(k, v) { if (k.startsWith("data-")) this.dataset[k.slice(5)] = String(v); },
        addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
        click() { (this.listeners.click || []).forEach(fn => fn({ stopPropagation() {}, preventDefault() {}, target: this })); },
        appendChild(ch) { ch.parentNode = this; this.children.push(ch); return ch; },
        removeChild(ch) { this.children = this.children.filter(x => x !== ch); ch.parentNode = null; },
        replaceChild(n, o) { const i = this.children.indexOf(o); if (i >= 0) { this.children[i] = n; n.parentNode = this; } },
        replaceChildren(...args) { this.children = []; args.forEach(a => this.appendChild(a)); },
        contains(target) { return target === this || this.children.some(c => c.contains && c.contains(target)); },
        querySelector(sel) { return this.querySelectorAll(sel)[0] || null; },
        querySelectorAll(sel) {
          const out = [];
          const walk = node => {
            if (!node || !node.children) return;
            for (const c of node.children) {
              let match = false;
              if (sel === ".openui-bar-fill[data-pct]" && c.classList.contains("openui-bar-fill") && c.dataset.pct) match = true;
              if (sel === ".slash-item" && c.className.includes("slash-item")) match = true;
              if (sel === ".fence-block" && c.className.includes("fence-block")) match = true;
              if (sel === ".copy-all-btn" && c.classList.contains("copy-all-btn")) match = true;
              if (sel === ".inbox-filter-btn" && c.className.includes("inbox-filter-btn")) match = true;
              if (sel === 'div[data-role="thoughts"]' && c.dataset.role === "thoughts") match = true;
              if (match) out.push(c);
              walk(c);
            }
          };
          walk(this);
          return out;
        },
        focus() {},
      };
      Object.defineProperty(el, "innerHTML", {
        get() { return el._innerHTML; },
        set(v) {
          el._innerHTML = String(v);
          el.children = [];
          for (const m of el._innerHTML.matchAll(/data-pct="(\d+)"/g)) {
            const bar = makeEl("div");
            bar.classList.add("openui-bar-fill");
            bar.dataset.pct = m[1];
            el.children.push(bar);
          }
        },
      });
      return el;
    }

    const ids = [
      "login-view","viewer-view","login-form","login-username","login-password","login-error",
      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
      "waiting-state","feed","jump-latest","composer-form","paste-chips","media-file-input",
      "slash-menu","chat-input","composer-size","btn-attach-media","btn-slash-cmds","btn-send","btn-cancel"
    ];
    const elements = {};
    ids.forEach(id => { elements[id] = makeEl("div", id); });
    const storage = {};
    const patchCalls = [];
    const copiedTexts = [];
    const esList = [];
    let promptShouldFail = false;

    class FakeEventSource {
      constructor(url) { this.url = url; this.readyState = 1; this.listeners = {}; esList.push(this); }
      addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); }
      emit(ev, data) { (this.listeners[ev] || []).forEach(fn => fn({ data: JSON.stringify(data) })); }
      close() { this.readyState = 2; }
    }

    const session1 = { session_id: "s1", harness: "agy", title: "Test", updated_at: "2026-12-17T00:00:02Z", config_options: [], meta: {}, pinned: false, archived: false };
    const session2 = { session_id: "s2", harness: "agy", title: "Second", updated_at: "2026-12-17T00:00:01Z", config_options: [], meta: {}, pinned: false, archived: false };
    const sessionState = {
      session: session1,
      commands: [
        { name: "usage", description: "Quota", input_hint: "" },
        { name: "plan", description: "Plan", input_hint: "<topic>" },
      ],
      messages: [
        {
          message_id: "m1",
          role: "assistant",
          content: '```openui-lang\nroot = BarChart(["A", "B"], [Series("S", [25, 50])])\n```\n```mermaid\ngraph TD\nA-->B\n```\n````markdown\ninner ```js\ncode\n```\n````',
          thoughts: "",
        }
      ],
      in_flight: false,
      pending: null,
    };

    const sandbox = {
      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date,
      isFinite, encodeURIComponent, AbortController: class { constructor(){ this.signal={}; } abort(){} },
      EventSource: FakeEventSource,
      setTimeout: () => 1, clearTimeout: () => {}, setInterval: () => 1, clearInterval: () => {},
      localStorage: {
        getItem: k => (k in storage ? storage[k] : null),
        setItem: (k, v) => { storage[k] = String(v); },
        removeItem: k => { delete storage[k]; },
      },
      addEventListener() {},
      navigator: { clipboard: { writeText(t) { copiedTexts.push(t); return Promise.resolve(); } } },
      document: {
        hidden: false,
        documentElement: { setAttribute() {} },
        getElementById: id => elements[id] || null,
        createElement: tag => makeEl(tag),
        createTextNode: t => makeEl("span"),
        addEventListener() {},
      },
      mermaid: { initialize() {}, render() { return Promise.resolve({ svg: "<svg></svg>" }); } },
      OpenUIPreview: require("./tools/prompt-composer/openui-preview.js"),
      BrainViewerSegmenter: segMod,
      BrainViewerMarkdown: require("./brain-viewer/static/safe-markdown.js"),
      fetch(url, opts) {
        if (opts && opts.method === "PATCH") {
          patchCalls.push({ url, body: JSON.parse(opts.body) });
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: Object.assign({}, session1, JSON.parse(opts.body)) })) });
        }
        if (url === "/api/sessions/s1/prompt" && opts && opts.method === "POST") {
          if (promptShouldFail) {
            return Promise.resolve({ ok: false, status: 500, text: () => Promise.resolve(JSON.stringify({ error: "boom" })) });
          }
          return Promise.resolve({ ok: true, status: 202, text: () => Promise.resolve(JSON.stringify({ user_message: { message_id: "u1" }, session: session1 })) });
        }
        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: [session1, session2] })) });
        if (url === "/api/sessions/s1") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify(sessionState)) });
        if (url === "/api/sessions/s2") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: session2, commands: [], messages: [], in_flight: false, pending: null })) });
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
    };
    sandbox.window = sandbox;
    sandbox.globalThis = sandbox;
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);

    (async () => {
      await new Promise(r => setImmediate(r));
      // 1. Real OpenUIPreview + real safe-markdown preserves 0/50/100 data-pct and strips malicious data-pct.
      const bars = elements["feed"].querySelectorAll(".openui-bar-fill[data-pct]");
      assert(bars.length === 2, "2 BarChart bars rendered");
      assert.strictEqual(bars[0].style.width, "50%");
      assert.strictEqual(bars[1].style.width, "100%");
      const sanitizedValid = sandbox.BrainViewerMarkdown.sanitizeHtmlAllowlist('<div data-pct="0"></div><div data-pct="100"></div>');
      assert(sanitizedValid.includes('data-pct="0"') && sanitizedValid.includes('data-pct="100"'));
      const sanitizedBad = sandbox.BrainViewerMarkdown.sanitizeHtmlAllowlist('<div data-pct="50;alert(1)"></div><div data-pct="101"></div><div data-pct="-1"></div><div data-pct="javascript:1"></div>');
      assert(!sanitizedBad.includes("data-pct"), "malicious/out-of-range data-pct must be stripped");

      // 2. All 3 fence blocks rendered collapsed by default, and Copy all fences uses 4 backticks for inner triple backticks.
      const fences = elements["feed"].querySelectorAll(".fence-block");
      assert.strictEqual(fences.length, 3, "3 fence blocks (openui, mermaid, markdown)");
      assert(fences.every(f => !f.open), "all fences collapsed by default");
      const copyAllBtn = elements["feed"].querySelectorAll(".copy-all-btn")[0];
      assert(copyAllBtn, "Copy all fences rendered");
      copyAllBtn.click();
      await new Promise(r => setImmediate(r));
      assert(copiedTexts[0].includes("````markdown\ninner ```js\ncode\n```\n````"), "inner triple backticks wrapped in 4 backticks");

      // 3. Slash command menu: zero-arg /usage -> no trailing space; /plan <topic> -> trailing space.
      assert.strictEqual(elements["btn-slash-cmds"].hidden, false, "slash button visible");
      elements["chat-input"].value = "/us";
      (elements["chat-input"].listeners.input || []).forEach(fn => fn());
      assert.strictEqual(elements["slash-menu"].hidden, false, "slash menu opened");
      elements["slash-menu"].querySelectorAll(".slash-item")[0].click();
      assert.strictEqual(elements["chat-input"].value, "/usage", "zero-arg /usage has no trailing space");
      elements["chat-input"].value = "/pl";
      (elements["chat-input"].listeners.input || []).forEach(fn => fn());
      elements["slash-menu"].querySelectorAll(".slash-item")[0].click();
      assert.strictEqual(elements["chat-input"].value, "/plan ", "/plan with input_hint has trailing space");

      // 4. Per-session JSON drafts isolate pastes across s1/s2, survive 500 error, clear only on 202.
      (elements["chat-input"].listeners.paste || []).forEach(fn => fn({
        clipboardData: { getData: () => "X".repeat(4500) },
        preventDefault() {},
      }));
      assert(JSON.parse(storage["bv_draft:s1"]).pastes.length === 1, "s1 paste chip saved in draft");
      // Switch to s2 -> s1 draft saved, s2 has empty pastes.
      const tabBtns = elements["session-tabs"].querySelectorAll(".session-tab-btn");
      // Find second tab button via DOM tree
      const rows = elements["session-tabs"].children;
      rows[1].children[0].children[0].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["paste-chips"].hidden, true, "s1 paste chip must not leak into s2");
      // Switch back to s1 -> paste chip restored.
      rows[0].children[0].children[0].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["paste-chips"].hidden, false, "s1 paste chip restored");

      // Failed 500 prompt preserves draft; 202 clears it.
      promptShouldFail = true;
      elements["btn-send"].click();
      (elements["composer-form"].listeners.submit || []).forEach(fn => fn({ preventDefault() {} }));
      await new Promise(r => setImmediate(r));
      assert(storage["bv_draft:s1"], "500 failure must preserve draft");
      promptShouldFail = false;
      (elements["composer-form"].listeners.submit || []).forEach(fn => fn({ preventDefault() {} }));
      await new Promise(r => setImmediate(r));
      assert.strictEqual(storage["bv_draft:s1"], undefined, "202 Accepted clears draft");

      // 5. Pin, inline rename, and archive PATCH calls + logout cleanup.
      const actRow = elements["session-tabs"].children[0].children[1].children;
      actRow[0].click(); // Pin
      actRow[1].click(); // Inline rename
      const renameInput = elements["session-tabs"].children[0].children[0].children[0].children[0].children[0];
      renameInput.value = "Renamed Chat";
      (renameInput.listeners.keydown || []).forEach(fn => fn({ key: "Enter", stopPropagation() {}, preventDefault() {} }));
      actRow[2].click(); // Archive active s1
      await new Promise(r => setImmediate(r));
      assert(patchCalls.some(c => c.body.pinned === true), "pin PATCH sent");
      assert(patchCalls.some(c => c.body.title === "Renamed Chat"), "inline rename PATCH sent");
      assert(patchCalls.some(c => c.body.archived === true), "archive PATCH sent");

      // 6. Logout hides #btn-slash-cmds and clears commands.
      elements["btn-logout"].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["btn-slash-cmds"].hidden, true, "logout hides slash button");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run(
        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr + res.stdout


def test_acp_media_attachments_capabilities_dispatch_and_validation(tmp_path):
    """Verify ACP prompt_capabilities image/audio capture, dispatch, and validation."""
    import base64
    from acp_bridge import AcpBridgeManager
    from server import create_app

    users_file = _write_users(tmp_path)
    db_file = tmp_path / "media.sqlite"
    recorded_prompts: list[list[object]] = []
    caps_flag = {"image": True, "audio": True}

    class _FakeMediaConn:
        async def initialize(self, **_kw):
            return SimpleNamespace(
                agent_info=SimpleNamespace(name="agy", version="1.0"),
                agent_capabilities=s.AgentCapabilities(
                    prompt_capabilities=s.PromptCapabilities(
                        image=caps_flag["image"],
                        audio=caps_flag["audio"],
                    )
                ),
            )

        async def new_session(self, **_kw):
            return SimpleNamespace(session_id="acp-m1", config_options=[], modes=None)

        async def prompt(self, *, prompt, session_id):
            recorded_prompts.append(list(prompt))
            return SimpleNamespace(stop_reason="end_turn", usage=None)

        async def cancel(self, **_kw):
            return None

    async def _fake_connect(_spec, _client, _cwd):
        return _FakeMediaConn(), None, AsyncExitStack()

    app = create_app(db_path=db_file, users_path=users_file)
    app.state.acp_bridge._connector = _fake_connect

    b64_png = base64.b64encode(b"\x89PNG\r\n\x1a\n").decode("ascii")
    b64_wav = base64.b64encode(b"RIFF\x00\x00\x00\x00WAVE").decode("ascii")

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                assert (
                    await client.post(
                        "/api/login",
                        json={"username": "admin", "password": "secret-pass"},
                    )
                ).status_code == 200
                created = await client.post("/api/sessions", json={"harness": "agy"})
                assert created.status_code == 201
                sess = created.json()["session"]
                assert sess["meta"]["prompt_capabilities"] == {
                    "image": True,
                    "audio": True,
                }
                sid = sess["session_id"]

                # Negative: malformed attachments -> 400 (M3: bad bytes, mismatched MIME, invalid base64).
                assert (
                    await client.post(
                        f"/api/sessions/{sid}/prompt",
                        json={"text": "x", "attachments": "bad"},
                    )
                ).status_code == 400
                assert (
                    await client.post(
                        f"/api/sessions/{sid}/prompt",
                        json={
                            "text": "x",
                            "attachments": [
                                {
                                    "kind": "video",
                                    "mime_type": "video/mp4",
                                    "data_b64": b64_png,
                                }
                            ],
                        },
                    )
                ).status_code == 400
                assert (
                    await client.post(
                        f"/api/sessions/{sid}/prompt",
                        json={
                            "text": "x",
                            "attachments": [
                                {
                                    "kind": "image",
                                    "mime_type": "image/png",
                                    "data_b64": "",
                                }
                            ],
                        },
                    )
                ).status_code == 400
                assert (
                    await client.post(
                        f"/api/sessions/{sid}/prompt",
                        json={
                            "text": "x",
                            "attachments": [
                                {
                                    "kind": "image",
                                    "mime_type": "image/png",
                                    "data_b64": b64_png,
                                    "bytes": "abc",
                                }
                            ],
                        },
                    )
                ).status_code == 400
                assert (
                    await client.post(
                        f"/api/sessions/{sid}/prompt",
                        json={
                            "text": "x",
                            "attachments": [
                                {
                                    "kind": "image",
                                    "mime_type": "text/html",
                                    "data_b64": b64_png,
                                }
                            ],
                        },
                    )
                ).status_code == 400
                assert (
                    await client.post(
                        f"/api/sessions/{sid}/prompt",
                        json={
                            "text": "x",
                            "attachments": [
                                {
                                    "kind": "image",
                                    "mime_type": "image/png",
                                    "data_b64": "!!!not-base64!!!",
                                }
                            ],
                        },
                    )
                ).status_code == 400

                # Happy: valid image + audio attachments dispatch image_block + audio_block,
                # and spoofed bytes is overwritten by server-computed decoded byte length.
                q = app.state.hub.subscribe(sid)
                try:
                    ok = await client.post(
                        f"/api/sessions/{sid}/prompt",
                        json={
                            "text": "Describe image and audio",
                            "pastes": [],
                            "attachments": [
                                {
                                    "kind": "image",
                                    "name": "shot.png",
                                    "mime_type": "image/png",
                                    "data_b64": b64_png,
                                    "bytes": 999999,
                                },
                                {
                                    "kind": "audio",
                                    "name": "voice.wav",
                                    "mime_type": "audio/wav",
                                    "data_b64": b64_wav,
                                    "bytes": 12,
                                },
                            ],
                        },
                    )
                    assert ok.status_code == 202
                    chips = ok.json()["user_message"]["pastes"]
                    assert chips[0]["bytes"] == 8
                    assert chips[1]["bytes"] == 12
                    while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
                        pass
                finally:
                    app.state.hub.unsubscribe(q)

    asyncio.run(_run())

    assert any(
        getattr(b, "type", None) == "image"
        and getattr(b, "mime_type", None) == "image/png"
        for b in recorded_prompts[0]
    )
    assert any(
        getattr(b, "type", None) == "audio"
        and getattr(b, "mime_type", None) == "audio/wav"
        for b in recorded_prompts[0]
    )

    # Boundary: agent advertising image=False rejects image attachment via turn_error cleanly,
    # and non-Pydantic SimpleNamespace capabilities fallback works (M4b).
    caps_flag["image"] = False
    caps_flag["audio"] = False
    mgr2 = AcpBridgeManager(
        tmp_path, publish_fn=lambda _e, _d: None, connector=_fake_connect
    )

    class _NsCapsConn(_FakeMediaConn):
        async def initialize(self, **_kw):
            return SimpleNamespace(
                agent_info=SimpleNamespace(name="ns-agent", version="1.0"),
                agent_capabilities=SimpleNamespace(
                    prompt_capabilities=SimpleNamespace(image=True, audio=False)
                ),
            )

    async def _fake_ns_connect(_spec, _client, _cwd):
        return _NsCapsConn(), None, AsyncExitStack()

    mgr3 = AcpBridgeManager(
        tmp_path, publish_fn=lambda _e, _d: None, connector=_fake_ns_connect
    )

    async def _check_unsupported():
        acp_sid, _ = await mgr2.open_session("local-u", "agy")
        with pytest.raises(ValueError, match="image prompt capability"):
            await mgr2.send_prompt(
                "local-u",
                "agy",
                acp_sid,
                "Check",
                attachments=[
                    {"kind": "image", "mime_type": "image/png", "data_b64": b64_png}
                ],
            )
        await mgr2.shutdown()

        await mgr3.open_session("local-ns", "agy")
        assert mgr3.get_session_meta("local-ns")["prompt_capabilities"] == {
            "image": True,
            "audio": False,
        }
        await mgr3.shutdown()

    asyncio.run(_check_unsupported())


def test_node_viewer_js_incremental_streaming_no_dom_rebuild_and_logout_paste_clear():
    """Verify O(delta) appendData streaming, bounded thought tail, and logout paste/input reset (M1 + M4a)."""
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")

    script = r"""
    const assert = require("assert");
    const fs = require("fs");
    const vm = require("vm");

    function makeEl(tag, id) {
      const el = {
        tagName: tag.toUpperCase(),
        id: id || "",
        className: "",
        hidden: false,
        disabled: false,
        checked: false,
        value: "",
        _textContent: "",
        _innerHTML: "",
        children: [],
        dataset: {},
        style: {},
        listeners: {},
        parentNode: null,
        replaceChildrenCount: 0,
        querySelectorCount: 0,
        classList: {
          _set: new Set(),
          add(c) { this._set.add(c); },
          remove(c) { this._set.delete(c); },
          toggle(c, force) {
            if (force === undefined) { if (this._set.has(c)) this._set.delete(c); else this._set.add(c); }
            else if (force) this._set.add(c); else this._set.delete(c);
          },
          contains(c) { return this._set.has(c); },
        },
        setAttribute(k, v) { if (k.startsWith("data-")) this.dataset[k.slice(5)] = String(v); },
        addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
        click() { (this.listeners.click || []).forEach(fn => fn({ stopPropagation() {}, preventDefault() {}, target: this })); },
        appendChild(ch) { ch.parentNode = this; this.children.push(ch); return ch; },
        removeChild(ch) { this.children = this.children.filter(x => x !== ch); ch.parentNode = null; },
        replaceChild(n, o) { const i = this.children.indexOf(o); if (i >= 0) { this.children[i] = n; n.parentNode = this; } },
        replaceChildren(...args) { this.replaceChildrenCount++; this.children = []; args.forEach(a => this.appendChild(a)); },
        contains(target) { return target === this || this.children.some(c => c.contains && c.contains(target)); },
        querySelector(sel) { this.querySelectorCount++; return this.querySelectorAll(sel)[0] || null; },
        querySelectorAll(sel) {
          const out = [];
          const walk = node => {
            if (!node || !node.children) return;
            for (const c of node.children) {
              if (!c.tagName) continue;
              let match = false;
              if (sel === '.stream-status[data-role="status"]' && c.dataset.role === "status") match = true;
              if (sel === '.thought-block[data-role="thoughts"]' && c.dataset.role === "thoughts") match = true;
              if (sel === ".msg-body" && c.className && c.className.includes("msg-body")) match = true;
              if (sel === ".openui-bar-fill[data-pct]" && c.classList.contains("openui-bar-fill") && c.dataset.pct) match = true;
              if (sel === ".fence-block" && c.className && c.className.includes("fence-block")) match = true;
              if (match) out.push(c);
              walk(c);
            }
          };
          walk(this);
          return out;
        },
        focus() {},
      };
      Object.defineProperty(el, "textContent", {
        get() {
          if (el.children.length && el.children[0].isTextNode) return el.children[0].data;
          return el._textContent;
        },
        set(v) { el._textContent = String(v); },
      });
      Object.defineProperty(el, "firstElementChild", {
        get() { return el.children.find(c => c.tagName) || null; },
      });
      Object.defineProperty(el, "innerHTML", {
        get() { return el._innerHTML; },
        set(v) { el._innerHTML = String(v); },
      });
      return el;
    }

    const ids = [
      "login-view","viewer-view","login-form","login-username","login-password","login-error",
      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
      "waiting-state","feed","jump-latest","composer-form","paste-chips","media-file-input",
      "slash-menu","chat-input","composer-size","btn-attach-media","btn-slash-cmds","btn-send","btn-cancel"
    ];
    const elements = {};
    ids.forEach(id => { elements[id] = makeEl("div", id); });
    const storage = {};
    const timers = new Map();
    const rafs = new Map();
    let nextId = 1;
    const esList = [];

    function flushRenderTicks() {
      for (const [id, fn] of Array.from(timers.entries())) {
        timers.delete(id);
        fn();
      }
      for (const [id, fn] of Array.from(rafs.entries())) {
        rafs.delete(id);
        fn();
      }
    }

    class FakeEventSource {
      constructor(url) { this.url = url; this.readyState = 1; this.listeners = {}; esList.push(this); }
      addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); }
      emit(ev, data) { (this.listeners[ev] || []).forEach(fn => fn({ data: JSON.stringify(data) })); }
      close() { this.readyState = 2; }
    }

    const realOpenUI = require("./tools/prompt-composer/openui-preview.js");
    let openuiCalls = 0;
    const wrappedOpenUI = {
      renderOpenUIHtml(raw) {
        openuiCalls++;
        return realOpenUI.renderOpenUIHtml(raw);
      },
    };

    const session1 = { session_id: "s1", harness: "agy", title: "Stream", updated_at: "2026-12-17T00:00:00Z", config_options: [], meta: {}, pinned: false, archived: false };
    const sandbox = {
      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date,
      isFinite, encodeURIComponent, AbortController: class { constructor(){ this.signal={}; } abort(){} },
      EventSource: FakeEventSource,
      setTimeout(fn) { const id = nextId++; timers.set(id, fn); return id; },
      clearTimeout(id) { timers.delete(id); },
      setInterval: () => 1, clearInterval: () => {},
      requestAnimationFrame(fn) { const id = nextId++; rafs.set(id, fn); return id; },
      cancelAnimationFrame(id) { rafs.delete(id); },
      localStorage: { getItem: k => (k in storage ? storage[k] : null), setItem: (k, v) => { storage[k] = String(v); }, removeItem: k => { delete storage[k]; } },
      addEventListener() {},
      navigator: {},
      document: {
        hidden: false,
        documentElement: { setAttribute() {} },
        getElementById: id => elements[id] || null,
        createElement: tag => makeEl(tag),
        createTextNode: t => ({ isTextNode: true, data: String(t || ""), appendData(s) { this.data += s; } }),
        addEventListener() {},
      },
      mermaid: { initialize() {}, render() { return Promise.resolve({ svg: "<svg></svg>" }); } },
      OpenUIPreview: wrappedOpenUI,
      BrainViewerSegmenter: require("./brain-viewer/static/segmenter.js"),
      BrainViewerMarkdown: require("./brain-viewer/static/safe-markdown.js"),
      fetch(url) {
        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: [session1] })) });
        if (url === "/api/sessions/s1") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: session1, commands: [], messages: [], in_flight: false, pending: null })) });
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
    };
    sandbox.window = sandbox;
    sandbox.globalThis = sandbox;
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);

    (async () => {
      await new Promise(r => setImmediate(r));
      const es = esList[0];
      assert(es, "SSE connected");

      // Turn thoughts ON and emit 200 chunks (~6 KB mixed Markdown + OpenUI) + 2,000 thought chunks (~18 KB).
      elements["toggle-thoughts"].checked = true;
      (elements["toggle-thoughts"].listeners.change || []).forEach(fn => fn());

      es.emit("status", { session_id: "s1", message: "Thinking..." });
      const card = elements["feed"].children[0];
      const msgBody = card.querySelector(".msg-body");
      const thoughtEl = card.querySelector('.thought-block[data-role="thoughts"]');
      const baseReplaceCount = msgBody.replaceChildrenCount;
      const baseQueryCount = card.querySelectorCount;

      const replyPayload = 'Intro\n```openui-lang\nroot = Stack([CardHeader("Title")])\n```\n' + "word ".repeat(1100);
      const step = Math.ceil(replyPayload.length / 200);
      for (let i = 0; i < replyPayload.length; i += step) {
        es.emit("chunk", { session_id: "s1", text: replyPayload.slice(i, i + step) });
        if ((i / step) % 40 === 0) flushRenderTicks();
      }
      flushRenderTicks();

      assert.strictEqual(openuiCalls, 0, "OpenUIPreview must NOT run during streaming");
      assert.strictEqual(msgBody.replaceChildrenCount, baseReplaceCount, ".msg-body replaceChildren must NOT run during chunk ticks");
      assert.strictEqual(card.querySelectorCount, baseQueryCount, "streamingCard.querySelector must NOT repeat per chunk");

      for (let i = 0; i < 2000; i++) {
        es.emit("thought", { session_id: "s1", text: "t" + String(i).padStart(4, "0") + " " });
      }
      flushRenderTicks();
      assert(thoughtEl.textContent.startsWith("...\n"), "live thought must be tail-capped");
      assert(thoughtEl.textContent.includes("t1999 "), "live thought tail includes newest chunk");
      assert(thoughtEl.textContent.length <= 8200, "live thought display stays bounded");

      es.emit("done", {
        session_id: "s1",
        message: { message_id: "m1", role: "assistant", content: replyPayload, thoughts: "full" },
        session: session1,
      });
      assert.strictEqual(openuiCalls, 1, "done renders full OpenUI exactly once");

      // M4a: paste chip + input cleared on logout.
      (elements["chat-input"].listeners.paste || []).forEach(fn => fn({
        clipboardData: { getData: () => "Z".repeat(4500) },
        preventDefault() {},
      }));
      elements["chat-input"].value = "unsent";
      assert.strictEqual(elements["paste-chips"].hidden, false);
      elements["btn-logout"].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["paste-chips"].hidden, true, "logout clears paste chips");
      assert.strictEqual(elements["chat-input"].value, "", "logout clears composer input");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run(
        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr + res.stdout


def test_sse_coalesces_chunk_thought_bursts_preserves_order_and_revokes_immediately(
    tmp_path,
):
    """Verify 50ms SSE coalescing preserves order and UserStore stat-cache invalidates on disable (M2)."""
    from starlette.requests import Request
    from server import create_app

    users_file = _write_users(tmp_path)
    db_file = tmp_path / "sse-coal.sqlite"

    async def _run():
        app = create_app(db_path=db_file, users_path=users_file)
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                login = await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )
                assert login.status_code == 200
                cookie = login.cookies["bv_session"]

            route = next(
                r for r in app.routes if getattr(r, "path", None) == "/api/events"
            )
            scope = {
                "type": "http",
                "method": "GET",
                "path": "/api/events",
                "query_string": b"session_id=s-coal",
                "headers": [(b"cookie", f"bv_session={cookie}".encode("ascii"))],
                "client": ("127.0.0.1", 12345),
            }
            resp = await route.endpoint(Request(scope))
            it = resp.body_iterator
            try:
                assert (
                    await asyncio.wait_for(it.__anext__(), timeout=2.0)
                    == "retry: 2000\n\n"
                )
                assert (
                    await asyncio.wait_for(it.__anext__(), timeout=2.0)
                    == "event: ping\ndata: {}\n\n"
                )

                for i in range(30):
                    app.state.hub.publish(
                        "thought", {"session_id": "s-coal", "text": f"th{i}-"}
                    )
                for i in range(30):
                    app.state.hub.publish(
                        "chunk", {"session_id": "s-coal", "text": f"ch{i}-"}
                    )
                app.state.hub.publish(
                    "done", {"session_id": "s-coal", "message": {"message_id": "m1"}}
                )

                frames = []
                while True:
                    frame = await asyncio.wait_for(it.__anext__(), timeout=2.0)
                    frames.append(frame)
                    if frame.startswith("event: done\n"):
                        break

                thought_frames = [f for f in frames if f.startswith("event: thought\n")]
                chunk_frames = [f for f in frames if f.startswith("event: chunk\n")]
                assert 0 < len(thought_frames) < 30
                assert 0 < len(chunk_frames) < 30
                thought_text = "".join(
                    json.loads(f.split("data: ", 1)[1])["text"] for f in thought_frames
                )
                chunk_text = "".join(
                    json.loads(f.split("data: ", 1)[1])["text"] for f in chunk_frames
                )
                assert thought_text == "".join(f"th{i}-" for i in range(30))
                assert chunk_text == "".join(f"ch{i}-" for i in range(30))
                assert frames[-1].startswith("event: done\n")

                # Disable user in planner-users.json -> stat cache invalidates and stream closes cleanly.
                _write_users(tmp_path, enabled=False)
                app.state.hub.publish(
                    "chunk", {"session_id": "s-coal", "text": "after-revoke"}
                )
                with pytest.raises(StopAsyncIteration):
                    await asyncio.wait_for(it.__anext__(), timeout=2.0)
            finally:
                await it.aclose()

    asyncio.run(_run())


def test_windowed_message_pagination_store_and_http_matrix(tmp_path):
    """Verify ViewerStore.list_messages_page and GET /api/sessions/{id}[/messages] pagination & bounds."""
    from server import create_app

    users_file = _write_users(tmp_path)
    db_file = tmp_path / "paged.sqlite"
    app = create_app(db_path=db_file, users_path=users_file)

    async def _run():
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                # Unauthenticated /messages -> 401
                assert (
                    await client.get("/api/sessions/s-any/messages")
                ).status_code == 401

                assert (
                    await client.post(
                        "/api/login",
                        json={"username": "admin", "password": "secret-pass"},
                    )
                ).status_code == 200
                sess = app.state.store.create_chat_session("agy", "Paged Chat")
                sid = sess["session_id"]
                for i in range(1, 56):
                    app.state.store.append_message(
                        sid, "user" if i % 2 else "assistant", f"msg-{i}"
                    )

                # Unknown session -> 404
                assert (
                    await client.get("/api/sessions/missing/messages")
                ).status_code == 404

                # Initial GET /api/sessions/{sid} returns latest 20 (36..55)
                s_resp = await client.get(f"/api/sessions/{sid}")
                assert s_resp.status_code == 200
                s_data = s_resp.json()
                assert [m["created_seq"] for m in s_data["messages"]] == list(
                    range(36, 56)
                )
                assert s_data["has_more"] is True
                assert s_data["oldest_seq"] == 36
                assert s_data["total_messages"] == 55

                # Older page 1: before_seq=36 -> 16..35
                p1 = (
                    await client.get(
                        f"/api/sessions/{sid}/messages?before_seq=36&limit=20"
                    )
                ).json()
                assert [m["created_seq"] for m in p1["messages"]] == list(range(16, 36))
                assert p1["has_more"] is True
                assert p1["oldest_seq"] == 16

                # Older page 2: before_seq=16 -> 1..15
                p2 = (
                    await client.get(
                        f"/api/sessions/{sid}/messages?before_seq=16&limit=20"
                    )
                ).json()
                assert [m["created_seq"] for m in p2["messages"]] == list(range(1, 16))
                assert p2["has_more"] is False
                assert p2["oldest_seq"] == 1

                # Older page 3: before_seq=1 -> []
                p3 = (
                    await client.get(
                        f"/api/sessions/{sid}/messages?before_seq=1&limit=20"
                    )
                ).json()
                assert p3["messages"] == []
                assert p3["has_more"] is False
                assert p3["oldest_seq"] is None

                # Delta after_seq=53 -> [54, 55]; after_seq=55 -> []
                d1 = (
                    await client.get(f"/api/sessions/{sid}?after_seq=53&limit=200")
                ).json()
                assert [m["created_seq"] for m in d1["messages"]] == [54, 55]
                assert d1["total_messages"] == 55
                d2 = (
                    await client.get(f"/api/sessions/{sid}/messages?after_seq=53")
                ).json()
                assert [m["created_seq"] for m in d2["messages"]] == [54, 55]
                d3 = (
                    await client.get(f"/api/sessions/{sid}/messages?after_seq=55")
                ).json()
                assert d3["messages"] == []

                # Negative/boundary validation -> 400 (including 64-bit overflow, huge ints, and underscores)
                for bad_q in (
                    "limit=0",
                    "limit=201",
                    "limit=abc",
                    "limit=1_0",
                    "before_seq=0",
                    "after_seq=-1",
                    "before_seq=10&after_seq=5",
                    "before_seq=9223372036854775808",
                    "after_seq=9223372036854775808",
                    "before_seq=999999999999999999999999999999",
                ):
                    assert (
                        await client.get(f"/api/sessions/{sid}/messages?{bad_q}")
                    ).status_code == 400
                    assert (
                        await client.get(f"/api/sessions/{sid}?{bad_q}")
                    ).status_code == 400

                with pytest.raises(ValueError):
                    app.state.store.list_messages_page(sid, before_seq=1 << 63)
                with pytest.raises(ValueError):
                    app.state.store.list_messages_page(sid, after_seq=1 << 63)

    asyncio.run(_run())


def test_node_viewer_js_windowed_history_scroll_anchor_lazy_mermaid_and_cleanup():
    """Verify windowed history, scroll-anchored prepend, lazy Mermaid, and dead-code removal in viewer.js."""
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")

    script = r"""
    const assert = require("assert");
    const fs = require("fs");
    const vm = require("vm");

    const viewerSrc = fs.readFileSync("brain-viewer/static/viewer.js", "utf8");
    assert(!viewerSrc.includes("STREAM_PLAIN_THRESHOLD"), "STREAM_PLAIN_THRESHOLD must be removed");
    assert(!viewerSrc.includes("function renderStreamingBody"), "renderStreamingBody must be removed");
    assert(!viewerSrc.includes("function renderMermaid("), "renderMermaid must be removed");

    function makeEl(tag, id) {
      const el = {
        tagName: tag.toUpperCase(),
        id: id || "",
        className: "",
        hidden: false,
        disabled: false,
        checked: false,
        open: false,
        value: "",
        accept: "",
        _textContent: "",
        _innerHTML: "",
        children: [],
        dataset: {},
        style: {},
        listeners: {},
        parentNode: null,
        scrollTop: 0,
        clientHeight: 400,
        classList: {
          _set: new Set(),
          add(c) { this._set.add(c); },
          remove(c) { this._set.delete(c); },
          toggle(c, force) {
            if (force === undefined) { if (this._set.has(c)) this._set.delete(c); else this._set.add(c); }
            else if (force) this._set.add(c); else this._set.delete(c);
          },
          contains(c) { return this._set.has(c); },
        },
        setAttribute(k, v) { if (k.startsWith("data-")) this.dataset[k.slice(5)] = String(v); },
        addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
        click() { (this.listeners.click || []).forEach(fn => fn({ stopPropagation() {}, preventDefault() {}, target: this })); },
        dispatchToggle(nextOpen) {
          this.open = Boolean(nextOpen);
          (this.listeners.toggle || []).forEach(fn => fn({ target: this }));
        },
        appendChild(ch) { ch.parentNode = this; this.children.push(ch); return ch; },
        insertBefore(ch, ref) {
          ch.parentNode = this;
          const idx = ref ? this.children.indexOf(ref) : -1;
          if (idx >= 0) this.children.splice(idx, 0, ch);
          else this.children.push(ch);
          return ch;
        },
        removeChild(ch) { this.children = this.children.filter(x => x !== ch); ch.parentNode = null; },
        replaceChild(n, o) { const i = this.children.indexOf(o); if (i >= 0) { this.children[i] = n; n.parentNode = this; } },
        replaceChildren(...args) { this.children = []; args.forEach(a => this.appendChild(a)); },
        contains(target) { return target === this || this.children.some(c => c.contains && c.contains(target)); },
        closest(sel) {
          let cur = this;
          while (cur) {
            if (sel === "details.fence-block" && cur.tagName === "DETAILS" && cur.className.includes("fence-block")) return cur;
            cur = cur.parentNode;
          }
          return null;
        },
        querySelector(sel) { return this.querySelectorAll(sel)[0] || null; },
        querySelectorAll(sel) {
          const out = [];
          const walk = node => {
            if (!node || !node.children) return;
            for (const c of node.children) {
              if (!c.tagName) continue;
              let match = false;
              if (sel === ".mermaid-body" && c.className.includes("mermaid-body")) match = true;
              if (sel === "details.fence-block" && c.tagName === "DETAILS" && c.className.includes("fence-block")) match = true;
              if (sel === "article.msg-card[data-message-id]" && c.tagName === "ARTICLE" && c.dataset.messageId) match = true;
              const idMatch = /^article\.msg-card\[data-message-id="([^"]+)"\]$/.exec(sel);
              if (idMatch && c.tagName === "ARTICLE" && c.dataset.messageId === idMatch[1]) match = true;
              if (sel === '.stream-status[data-role="status"]' && c.dataset.role === "status") match = true;
              if (sel === '.thought-block[data-role="thoughts"]' && c.dataset.role === "thoughts") match = true;
              if (sel === ".msg-body" && c.className.includes("msg-body")) match = true;
              if (match) out.push(c);
              walk(c);
            }
          };
          walk(this);
          return out;
        },
        focus() {},
      };
      Object.defineProperty(el, "firstChild", { get() { return el.children[0] || null; } });
      Object.defineProperty(el, "isConnected", { get() { return true; } });
      Object.defineProperty(el, "scrollHeight", {
        get() {
          if (el.id === "feed-viewport") return elements["feed"].children.length * 100;
          return el.children.length * 100;
        },
      });
      Object.defineProperty(el, "textContent", {
        get() { return el._textContent; },
        set(v) { el._textContent = String(v); },
      });
      Object.defineProperty(el, "innerHTML", {
        get() { return el._innerHTML; },
        set(v) { el._innerHTML = String(v); },
      });
      return el;
    }

    const ids = [
      "login-view","viewer-view","login-form","login-username","login-password","login-error",
      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
      "waiting-state","load-older-bar","btn-load-older","load-older-status","feed","jump-latest",
      "composer-form","paste-chips","media-file-input","slash-menu","chat-input","composer-size",
      "btn-attach-media","btn-slash-cmds","btn-send","btn-cancel"
    ];
    const elements = {};
    ids.forEach(id => { elements[id] = makeEl("div", id); });
    const storage = {};
    const fetchLog = [];
    const esList = [];
    let mermaidRenderCalls = 0;
    let resolveOlderFetch = null;
    let failOlderOnce = true;

    class FakeFileReader {
      readAsDataURL() {
        this.result = "data:image/png;base64,AA==";
        if (this.onload) this.onload();
      }
    }

    class FakeEventSource {
      constructor(url) { this.url = url; this.readyState = 1; this.listeners = {}; esList.push(this); }
      addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); }
      emit(ev, data) { (this.listeners[ev] || []).forEach(fn => fn({ data: JSON.stringify(data) })); }
      close() { this.readyState = 2; }
    }

    const makeMsg = i => ({
      message_id: "m" + i,
      created_seq: i,
      role: i % 2 ? "user" : "assistant",
      content: i === 40 ? '```mermaid\ngraph TD\nA-->B\n```' : "msg " + i,
      thoughts: "",
    });
    const s1 = { session_id: "s1", harness: "agy", title: "S1", updated_at: "2026-12-17T00:00:02Z", config_options: [], meta: { prompt_capabilities: { image: true, audio: false } }, pinned: false, archived: false };
    const s2 = { session_id: "s2", harness: "agy", title: "S2", updated_at: "2026-12-17T00:00:01Z", config_options: [], meta: {}, pinned: false, archived: false };

    const sandbox = {
      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date,
      isFinite, encodeURIComponent, AbortController: class { constructor(){ this.signal={}; } abort(){} },
      EventSource: FakeEventSource,
      setTimeout: () => 1, clearTimeout: () => {}, setInterval: () => 1, clearInterval: () => {},
      localStorage: { getItem: k => (k in storage ? storage[k] : null), setItem: (k, v) => { storage[k] = String(v); }, removeItem: k => { delete storage[k]; } },
      addEventListener() {},
      navigator: {},
      document: {
        hidden: false,
        documentElement: { setAttribute() {} },
        getElementById: id => elements[id] || null,
        createElement: tag => makeEl(tag),
        createTextNode: t => ({ isTextNode: true, data: String(t || ""), appendData(s) { this.data += s; } }),
        addEventListener() {},
      },
      mermaid: {
        initialize() {},
        render() { mermaidRenderCalls++; return Promise.resolve({ svg: "<svg></svg>" }); },
      },
      FileReader: FakeFileReader,
      OpenUIPreview: require("./tools/prompt-composer/openui-preview.js"),
      BrainViewerSegmenter: require("./brain-viewer/static/segmenter.js"),
      BrainViewerMarkdown: require("./brain-viewer/static/safe-markdown.js"),
      fetch(url) {
        fetchLog.push(url);
        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: [s1, s2] })) });
        if (url === "/api/sessions/s1") {
          const msgs = Array.from({ length: 20 }, (_, idx) => makeMsg(21 + idx));
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: s1, commands: [], messages: msgs, has_more: true, oldest_seq: 21, total_messages: 40, in_flight: false, pending: null })) });
        }
        if (url === "/api/sessions/s1/messages?before_seq=21&limit=20") {
          if (failOlderOnce) {
            failOlderOnce = false;
            return Promise.resolve({ ok: false, status: 500, text: () => Promise.resolve(JSON.stringify({ error: "db busy" })) });
          }
          const older = Array.from({ length: 20 }, (_, idx) => makeMsg(1 + idx));
          return new Promise(resolve => {
            resolveOlderFetch = () => resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ messages: older, has_more: false, oldest_seq: 1, total_messages: 40 })) });
            if (!sandbox.__holdOlder) resolveOlderFetch();
          });
        }
        if (url === "/api/sessions/s1?after_seq=40&limit=200") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: s1, commands: [], messages: [makeMsg(40), makeMsg(41)], has_more: false, oldest_seq: 1, total_messages: 41, in_flight: false, pending: null })) });
        }
        if (url === "/api/sessions/s2") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: s2, commands: [], messages: [makeMsg(101)], has_more: false, oldest_seq: 101, total_messages: 1, in_flight: false, pending: null })) });
        }
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
    };
    sandbox.window = sandbox;
    sandbox.globalThis = sandbox;
    vm.runInNewContext(viewerSrc, sandbox);

    (async () => {
      await new Promise(r => setImmediate(r));
      // (a) Initial render: 20 cards, load-older-bar visible, lazy Mermaid (0 calls while collapsed), mediaInputEl.accept="image/*".
      assert.strictEqual(elements["feed"].children.length, 20);
      assert.strictEqual(elements["load-older-bar"].hidden, false);
      assert.strictEqual(mermaidRenderCalls, 0);
      assert.strictEqual(elements["media-file-input"].accept, "image/*");

      // (b) Expand Mermaid <details> -> 1; theme -> light -> 2; close & theme -> dark -> stays 2; reopen -> 3.
      const mDetails = elements["feed"].children[19].querySelector("details.fence-block");
      mDetails.dispatchToggle(true);
      await new Promise(r => setImmediate(r));
      assert.strictEqual(mermaidRenderCalls, 1);
      elements["btn-theme-toggle"].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(mermaidRenderCalls, 2);
      mDetails.dispatchToggle(false);
      elements["btn-theme-toggle"].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(mermaidRenderCalls, 2);
      mDetails.dispatchToggle(true);
      await new Promise(r => setImmediate(r));
      assert.strictEqual(mermaidRenderCalls, 3);

      // (c) Older-page HTTP 500 error & Retry -> then load older messages -> prepends 1..20, preserves scroll anchor, hides bar, delta dedup appends only m41.
      elements["feed-viewport"].scrollTop = 120;
      elements["btn-load-older"].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["feed"].children.length, 20, "500 keeps mounted cards");
      assert.strictEqual(elements["load-older-status"].hidden, false);
      assert.strictEqual(elements["load-older-status"].classList.contains("is-error"), true);
      assert((elements["btn-load-older"].textContent || (elements["btn-load-older"].children || []).map(c => c.textContent || "").join("")).includes("Retry"), "button offers Retry on error");

      elements["btn-load-older"].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["load-older-status"].hidden, true);
      assert.strictEqual(elements["feed"].children.length, 40);
      assert.strictEqual(elements["feed"].children[0].dataset.messageId, "m1");
      assert.strictEqual(elements["feed"].children[19].dataset.messageId, "m20");
      assert.strictEqual(elements["feed"].children[20].dataset.messageId, "m21");
      assert.strictEqual(elements["feed-viewport"].scrollTop, 120 + 2000);
      assert.strictEqual(elements["load-older-bar"].hidden, true);

      if (esList[0].onerror) esList[0].onerror();
      if (esList[0].onopen) esList[0].onopen();
      await new Promise(r => setImmediate(r));
      assert(fetchLog.includes("/api/sessions/s1?after_seq=40&limit=200"), "delta reconcile used after_seq=40");
      assert.strictEqual(elements["feed"].children.length, 41, "delta dedup skips duplicate m40 and appends only m41");

      // (d) Real cross-tab race guard: start unresolved older fetch on s1, switch to s2, then resolve s1 fetch -> s2 stays intact.
      elements["session-tabs"].children[0].children[0].children[0].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["feed"].children.length, 20);
      sandbox.__holdOlder = true;
      resolveOlderFetch = null;
      elements["btn-load-older"].click();
      assert.strictEqual(typeof resolveOlderFetch, "function", "s1 older fetch is in-flight");
      elements["session-tabs"].children[1].children[0].children[0].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["feed"].children.length, 1);
      assert.strictEqual(elements["feed"].children[0].dataset.messageId, "m101");
      resolveOlderFetch();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["feed"].children.length, 1, "stale s1 older response discarded after tab switch");
      assert.strictEqual(elements["feed"].children[0].dataset.messageId, "m101");

      // (e) AC5: queueMediaFile surfaces inline error when audio is unsupported on s1.
      elements["session-tabs"].children[0].children[0].children[0].click();
      await new Promise(r => setImmediate(r));
      elements["media-file-input"].files = [{ name: "clip.wav", type: "audio/wav", size: 100 }];
      (elements["media-file-input"].listeners.change || []).forEach(fn => fn());
      assert.strictEqual(elements["feed-error"].hidden, false);
      assert(elements["feed-error-text"].textContent.toLowerCase().includes("audio"));
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run(
        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr + res.stdout


def test_audio_transcoder_and_http_voice_matrix(tmp_path, monkeypatch):
    """Verify AudioTranscoder and HTTP voice transcoding across Happy, Boundary, Negative, and Concurrency."""
    import base64
    import tempfile
    from audio import AudioTranscodeError, AudioTranscoder, resolve_ffmpeg_bin
    from server import create_app

    ffmpeg_bin = resolve_ffmpeg_bin()
    assert ffmpeg_bin, (
        "Host ffmpeg binary is required for happy-path real transcoding test"
    )

    webm_path = tmp_path / "sample.webm"
    gen = subprocess.run(
        [
            ffmpeg_bin,
            "-nostdin",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=440:duration=0.5",
            "-c:a",
            "libopus",
            "-f",
            "webm",
            str(webm_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert gen.returncode == 0, gen.stderr
    webm_bytes = webm_path.read_bytes()
    b64_webm = base64.b64encode(webm_bytes).decode("ascii")
    b64_wav = base64.b64encode(b"RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00").decode(
        "ascii"
    )

    users_file = _write_users(tmp_path)
    db_file = tmp_path / "voice.sqlite"
    recorded_prompts: list[list[object]] = []
    caps_flag = {"image": True, "audio": True}

    class _FakeVoiceConn:
        async def initialize(self, **_kw):
            return SimpleNamespace(
                agent_info=SimpleNamespace(name="agy", version="1.0"),
                agent_capabilities=s.AgentCapabilities(
                    prompt_capabilities=s.PromptCapabilities(
                        image=caps_flag["image"],
                        audio=caps_flag["audio"],
                    )
                ),
            )

        async def new_session(self, **_kw):
            return SimpleNamespace(session_id="acp-v1", config_options=[], modes=None)

        async def prompt(self, *, prompt, session_id):
            recorded_prompts.append(list(prompt))
            return SimpleNamespace(stop_reason="end_turn", usage=None)

        async def cancel(self, **_kw):
            return None

    async def _fake_connect(_spec, _client, _cwd):
        return _FakeVoiceConn(), None, AsyncExitStack()

    # 1. Happy (real FFmpeg + HTTP end-to-end + CSP media-src) & Boundary (canonical pass-through, non-bool transcode, 413)
    app = create_app(db_path=db_file, users_path=users_file)
    app.state.acp_bridge._connector = _fake_connect

    async def _run_http():
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                login_res = await client.post(
                    "/api/login", json={"username": "admin", "password": "secret-pass"}
                )
                assert login_res.status_code == 200
                csp = login_res.headers.get("content-security-policy", "")
                assert "media-src 'self' blob:" in csp

                created = await client.post("/api/sessions", json={"harness": "agy"})
                assert created.status_code == 201
                sid = created.json()["session"]["session_id"]

                # Happy: webm/opus with transcode=True -> audio/wav (.wav)
                q = app.state.hub.subscribe(sid)
                try:
                    ok = await client.post(
                        f"/api/sessions/{sid}/prompt",
                        json={
                            "text": "",
                            "pastes": [],
                            "attachments": [
                                {
                                    "id": "v1",
                                    "kind": "audio",
                                    "name": "voice-1.webm",
                                    "mime_type": "audio/webm; codecs=opus",
                                    "data_b64": b64_webm,
                                    "bytes": len(webm_bytes),
                                    "transcode": True,
                                }
                            ],
                        },
                    )
                    assert ok.status_code == 202, ok.text
                    chips = ok.json()["user_message"]["pastes"]
                    assert chips[0]["name"].endswith(".wav")
                    assert chips[0]["bytes"] > 44
                    assert chips[0]["preview"] == "audio/wav"
                    while (await asyncio.wait_for(q.get(), timeout=2.0))[0] != "done":
                        pass
                finally:
                    app.state.hub.unsubscribe(q)

                # Boundary: non-boolean transcode -> 400
                bad_flag = await client.post(
                    f"/api/sessions/{sid}/prompt",
                    json={
                        "text": "",
                        "attachments": [
                            {
                                "kind": "audio",
                                "name": "v.wav",
                                "mime_type": "audio/wav",
                                "data_b64": b64_wav,
                                "transcode": "yes",
                            }
                        ],
                    },
                )
                assert bad_flag.status_code == 400

                # Boundary: BRAIN_VIEWER_AUDIO_FORMAT=mp3 -> audio/mpeg (.mp3)
                monkeypatch.setenv("BRAIN_VIEWER_AUDIO_FORMAT", "mp3")
                q2 = app.state.hub.subscribe(sid)
                try:
                    ok_mp3 = await client.post(
                        f"/api/sessions/{sid}/prompt",
                        json={
                            "text": "",
                            "attachments": [
                                {
                                    "id": "v2",
                                    "kind": "audio",
                                    "name": "voice-2.webm",
                                    "mime_type": "audio/webm;codecs=opus",
                                    "data_b64": b64_webm,
                                    "transcode": True,
                                }
                            ],
                        },
                    )
                    assert ok_mp3.status_code == 202, ok_mp3.text
                    mp3_chips = ok_mp3.json()["user_message"]["pastes"]
                    assert mp3_chips[0]["name"].endswith(".mp3")
                    assert mp3_chips[0]["preview"] == "audio/mpeg"
                    while (await asyncio.wait_for(q2.get(), timeout=2.0))[0] != "done":
                        pass
                finally:
                    app.state.hub.unsubscribe(q2)
                monkeypatch.delenv("BRAIN_VIEWER_AUDIO_FORMAT", raising=False)

                # Negative: missing ffmpeg -> 503 without persisting DB message
                before_msgs = (await client.get(f"/api/sessions/{sid}")).json()[
                    "messages"
                ]
                monkeypatch.setenv("BRAIN_VIEWER_FFMPEG", "/nonexistent/ffmpeg")
                res_503 = await client.post(
                    f"/api/sessions/{sid}/prompt",
                    json={
                        "text": "",
                        "attachments": [
                            {
                                "kind": "audio",
                                "name": "v3.webm",
                                "mime_type": "audio/webm",
                                "data_b64": b64_webm,
                                "transcode": True,
                            }
                        ],
                    },
                )
                assert res_503.status_code == 503
                after_msgs = (await client.get(f"/api/sessions/{sid}")).json()[
                    "messages"
                ]
                assert len(after_msgs) == len(before_msgs)
                monkeypatch.delenv("BRAIN_VIEWER_FFMPEG", raising=False)

                # Negative: corrupt WebM audio -> real FFmpeg fails -> 422 without persisting DB message or leaking bv-audio-* dirs
                before_tmp = {
                    p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")
                }
                res_422 = await client.post(
                    f"/api/sessions/{sid}/prompt",
                    json={
                        "text": "",
                        "attachments": [
                            {
                                "kind": "audio",
                                "name": "corrupt.webm",
                                "mime_type": "audio/webm",
                                "data_b64": base64.b64encode(
                                    b"\x1a\x45\xdf\xa3not-valid-webm-body"
                                ).decode("ascii"),
                                "transcode": True,
                            }
                        ],
                    },
                )
                assert res_422.status_code == 422
                after_tmp = {
                    p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")
                }
                assert after_tmp == before_tmp
                assert len(
                    (await client.get(f"/api/sessions/{sid}")).json()["messages"]
                ) == len(before_msgs)

                # Security (V1): HLS #EXTM3U and ffconcat payloads rejected with 422 before spawning FFmpeg
                spawned_on_playlist = False

                async def _fail_if_spawned(*_a, **_kw):
                    nonlocal spawned_on_playlist
                    spawned_on_playlist = True
                    raise AssertionError(
                        "FFmpeg must never spawn on playlist/unrecognized payloads"
                    )

                monkeypatch.setattr(asyncio, "create_subprocess_exec", _fail_if_spawned)
                for bad_name, bad_payload in (
                    (
                        "evil.m3u8",
                        b"#EXTM3U\n#EXTINF:1,\nhttp://169.254.169.254/latest\n",
                    ),
                    ("evil.txt", b"ffconcat version 1.0\nfile '/etc/passwd'\n"),
                ):
                    res_sec = await client.post(
                        f"/api/sessions/{sid}/prompt",
                        json={
                            "text": "",
                            "attachments": [
                                {
                                    "kind": "audio",
                                    "name": bad_name,
                                    "mime_type": "audio/webm",
                                    "data_b64": base64.b64encode(bad_payload).decode(
                                        "ascii"
                                    ),
                                    "transcode": True,
                                }
                            ],
                        },
                    )
                    assert res_sec.status_code == 422
                assert spawned_on_playlist is False
                monkeypatch.undo()

                # Boundary: oversized transcoded output -> 413 without DB message
                tiny_app = create_app(
                    db_path=tmp_path / "tiny.sqlite",
                    users_path=users_file,
                    audio_transcoder=AudioTranscoder(max_output_bytes=16),
                )
                tiny_app.state.acp_bridge._connector = _fake_connect
                async with tiny_app.router.lifespan_context(tiny_app):
                    async with httpx.AsyncClient(
                        transport=httpx.ASGITransport(app=tiny_app),
                        base_url="http://127.0.0.1:8110",
                    ) as tiny_client:
                        assert (
                            await tiny_client.post(
                                "/api/login",
                                json={"username": "admin", "password": "secret-pass"},
                            )
                        ).status_code == 200
                        tiny_sid = (
                            await tiny_client.post(
                                "/api/sessions", json={"harness": "agy"}
                            )
                        ).json()["session"]["session_id"]
                        res_413 = await tiny_client.post(
                            f"/api/sessions/{tiny_sid}/prompt",
                            json={
                                "text": "",
                                "attachments": [
                                    {
                                        "kind": "audio",
                                        "name": "v4.webm",
                                        "mime_type": "audio/webm",
                                        "data_b64": b64_webm,
                                        "transcode": True,
                                    }
                                ],
                            },
                        )
                        assert res_413.status_code == 413
                        assert (
                            len(
                                (
                                    await tiny_client.get(f"/api/sessions/{tiny_sid}")
                                ).json()["messages"]
                            )
                            == 0
                        )

                # Negative: session with prompt_capabilities.audio=False -> 400 without invoking FFmpeg
                caps_flag["audio"] = False
                no_aud_sid = (
                    await client.post("/api/sessions", json={"harness": "agy"})
                ).json()["session"]["session_id"]
                called_ffmpeg = False

                async def _fail_if_called(*_a, **_kw):
                    nonlocal called_ffmpeg
                    called_ffmpeg = True
                    raise AssertionError(
                        "FFmpeg should not be invoked when audio capability is False"
                    )

                monkeypatch.setattr(
                    app.state.audio_transcoder, "transcode_attachment", _fail_if_called
                )
                res_no_cap = await client.post(
                    f"/api/sessions/{no_aud_sid}/prompt",
                    json={
                        "text": "",
                        "attachments": [
                            {
                                "kind": "audio",
                                "name": "v5.webm",
                                "mime_type": "audio/webm",
                                "data_b64": b64_webm,
                                "transcode": True,
                            }
                        ],
                    },
                )
                assert res_no_cap.status_code == 400
                assert called_ffmpeg is False

    asyncio.run(_run_http())

    # Verify dispatched ACP audio_block from Happy path
    wav_blocks = [b for b in recorded_prompts[0] if getattr(b, "type", None) == "audio"]
    assert len(wav_blocks) == 1
    assert wav_blocks[0].mime_type == "audio/wav"
    decoded_wav = base64.b64decode(wav_blocks[0].data)
    assert decoded_wav.startswith(b"RIFF") and b"WAVE" in decoded_wav[:16]

    # Boundary: canonical audio/wav with transcode=False passes through without invoking FFmpeg,
    # plus mocked argv (-t 200, -map 0:a:0), timeout -> 504 with clean temp dir, and Concurrency max_concurrency=1.
    async def _run_unit_matrix():
        t_pass = AudioTranscoder(ffmpeg_bin="/nonexistent/ffmpeg")
        att = {
            "id": "a1",
            "kind": "audio",
            "name": "clip.wav",
            "mime_type": "audio/wav",
            "data_b64": b64_wav,
            "bytes": 24,
            "transcode": False,
        }
        assert t_pass.needs_transcode(att) is False
        out_att = await t_pass.transcode_attachment(att)
        assert "transcode" not in out_att
        assert out_att["mime_type"] == "audio/wav"

        captured_cmds: list[list[str]] = []
        active = 0
        peak_active = 0

        class _FakeProc:
            def __init__(self, cmd, *, hang=False):
                self.cmd = cmd
                self.hang = hang
                self.returncode = 0
                self.killed = False

            async def communicate(self):
                nonlocal active, peak_active
                active += 1
                peak_active = max(peak_active, active)
                try:
                    if self.hang:
                        await asyncio.sleep(5)
                        return b"", b""
                    await asyncio.sleep(0.03)
                    Path(self.cmd[-1]).write_bytes(b"RIFF\x24\x00\x00\x00WAVEfmt ")
                    return b"", b""
                finally:
                    active -= 1

            def kill(self):
                self.killed = True
                self.returncode = -9

            async def wait(self):
                return self.returncode

        async def _fake_exec(*cmd, **_kw):
            captured_cmds.append(list(cmd))
            return _FakeProc(cmd, hang=False)

        monkeypatch.setattr(asyncio, "create_subprocess_exec", _fake_exec)
        t_conc = AudioTranscoder(ffmpeg_bin=ffmpeg_bin, max_concurrency=1)
        res1, res2 = await asyncio.gather(
            t_conc.transcode_bytes(b"\x1a\x45\xdf\xa3" + b"abc"),
            t_conc.transcode_bytes(b"\x1a\x45\xdf\xa3" + b"def"),
        )
        assert res1[0].startswith(b"RIFF") and res2[0].startswith(b"RIFF")
        assert peak_active == 1
        cmd0 = captured_cmds[0]
        idx_i = cmd0.index("-i")
        assert (
            cmd0.index("-protocol_whitelist") < idx_i
            and cmd0[cmd0.index("-protocol_whitelist") + 1] == "file"
        )
        assert cmd0.index("-f") < idx_i and cmd0[cmd0.index("-f") + 1] == "matroska"
        assert "-t" in cmd0 and cmd0[cmd0.index("-t") + 1] == "200"
        assert "-map" in cmd0 and cmd0[cmd0.index("-map") + 1] == "0:a:0"

        # Negative: FFmpeg timeout -> 504 + kills proc + cleans temp dir
        hung_procs: list[_FakeProc] = []

        async def _fake_hang_exec(*cmd, **_kw):
            p = _FakeProc(cmd, hang=True)
            hung_procs.append(p)
            return p

        monkeypatch.setattr(asyncio, "create_subprocess_exec", _fake_hang_exec)
        before_hang_tmp = {
            p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")
        }
        t_timeout = AudioTranscoder(ffmpeg_bin=ffmpeg_bin, timeout_seconds=0.1)
        try:
            await t_timeout.transcode_bytes(b"\x1a\x45\xdf\xa3" + b"abc")
            raise AssertionError("Expected AudioTranscodeError on timeout")
        except AudioTranscodeError as exc:
            assert exc.status_code == 504
        assert hung_procs[0].killed is True
        assert {
            p.name for p in Path(tempfile.gettempdir()).glob("bv-audio-*")
        } == before_hang_tmp

    asyncio.run(_run_unit_matrix())


def test_node_viewer_js_voice_recording_preview_delete_send_and_races():
    """Verify viewer.js voice recording, preview, delete, send, errors, and track/URL cleanup via Node VM."""
    node = shutil.which("node")
    assert node, "node required"
    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");

    function makeEl(id) {
      const classes = new Set();
      const listeners = {};
      const el = {
        id: id || "",
        hidden: false,
        disabled: false,
        value: "",
        src: "",
        textContent: "",
        innerHTML: "",
        scrollHeight: 20,
        scrollTop: 0,
        clientHeight: 200,
        children: [],
        dataset: {},
        style: {},
        listeners,
        classList: {
          add: c => classes.add(c),
          remove: c => classes.delete(c),
          toggle: (c, f) => (f === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (f ? classes.add(c) : classes.delete(c))),
          contains: c => classes.has(c),
        },
        get className() { return Array.from(classes).join(" "); },
        set className(v) { classes.clear(); String(v || "").split(/\s+/).filter(Boolean).forEach(c => classes.add(c)); },
        appendChild: c => { c.parentNode = el; el.children.push(c); return c; },
        insertBefore: (c, ref) => { c.parentNode = el; const i = ref ? el.children.indexOf(ref) : -1; if (i >= 0) el.children.splice(i, 0, c); else el.children.push(c); return c; },
        replaceChild: (n, o) => { const i = el.children.indexOf(o); if (i !== -1) { el.children[i] = n; n.parentNode = el; o.parentNode = null; } return o; },
        removeChild: c => { const i = el.children.indexOf(c); if (i !== -1) { el.children.splice(i, 1); c.parentNode = null; } return c; },
        replaceChildren: (...nodes) => { el.children = []; nodes.forEach(n => el.appendChild(n)); },
        addEventListener: (ev, fn) => { (listeners[ev] = listeners[ev] || []).push(fn); },
        setAttribute: () => {},
        removeAttribute: attr => { if (attr === "src") el.src = ""; },
        querySelector: () => null,
        querySelectorAll: () => [],
        contains: () => false,
        scrollIntoView: () => {},
        focus: () => {},
        pause: () => {},
        click: () => { (listeners.click || []).forEach(fn => fn({ preventDefault: () => {} })); },
      };
      return el;
    }

    const elements = {};
    [
      "login-view", "viewer-view", "login-form", "login-username", "login-password", "login-error",
      "inbox-sidebar", "sidebar-backdrop", "btn-sidebar-toggle", "active-chat-title",
      "session-search", "inbox-filters", "session-controls", "harness-select",
      "btn-new-chat", "btn-empty-new-chat", "config-controls", "toggle-thoughts",
      "conn-badge", "btn-theme-toggle", "btn-logout", "acp-meta-bar", "session-tabs",
      "feed-viewport", "feed-loading", "feed-error", "feed-error-text", "btn-retry-load",
      "waiting-state", "load-older-bar", "btn-load-older", "load-older-status",
      "feed", "jump-latest", "composer-form", "voice-tray", "voice-rec-dot", "voice-status",
      "voice-timer", "voice-preview-audio", "voice-meta", "btn-voice-stop", "btn-voice-cancel",
      "btn-voice-delete", "btn-voice-send", "paste-chips", "media-file-input",
      "btn-attach-media", "btn-record-voice", "slash-menu", "chat-input", "composer-size",
      "btn-slash-cmds", "btn-send", "btn-cancel"
    ].forEach(id => { elements[id] = makeEl(id); });
    elements["voice-tray"].hidden = true;
    elements["btn-record-voice"].hidden = true;
    elements["btn-attach-media"].hidden = true;

    let trackStops = 0;
    let nextStreamMode = "ok";
    let pendingGUMResolve = null;
    let holdGUM = false;
    let recorderInstances = [];
    let createdUrls = [];
    let revokedUrls = [];
    let promptBodies = [];
    let nextPromptFail503 = false;
    let emptyNextChunk = false;
    let chunkSizeOverride = null;
    let holdPromptResolve = null;
    let fakeNow = 1700000000000;

    const sessionsData = [
      {
        session_id: "s1",
        harness: "agy",
        title: "Audio Chat",
        in_flight: false,
        pinned: false,
        archived: false,
        meta: { prompt_capabilities: { image: false, audio: true } },
        selected_config: {},
      },
      {
        session_id: "s2",
        harness: "agy",
        title: "No Audio Chat",
        in_flight: false,
        pinned: false,
        archived: false,
        meta: { prompt_capabilities: { image: false, audio: false } },
        selected_config: {},
      },
      {
        session_id: "s3",
        harness: "agy",
        title: "Second Audio Chat",
        in_flight: false,
        pinned: false,
        archived: false,
        meta: { prompt_capabilities: { image: false, audio: true } },
        selected_config: {},
      },
    ];

    class FakeMediaRecorder {
      constructor(stream, opts) {
        this.stream = stream;
        this.mimeType = (opts && opts.mimeType) || "audio/webm;codecs=opus";
        this.state = "inactive";
        this.ondataavailable = null;
        this.onstop = null;
        this.onerror = null;
        recorderInstances.push(this);
      }
      start() {
        this.state = "recording";
        if (this.ondataavailable) {
          const sz = emptyNextChunk ? 0 : (chunkSizeOverride !== null ? chunkSizeOverride : 128);
          this.ondataavailable({
            data: { size: sz, type: this.mimeType },
          });
        }
      }
      stop() {
        this.state = "inactive";
        if (this.onstop) this.onstop();
      }
    }
    FakeMediaRecorder.isTypeSupported = m => m === "audio/webm;codecs=opus";

    class FakeBlob {
      constructor(parts, opts) {
        this.parts = parts || [];
        this.type = (opts && opts.type) || "";
        this.size = this.parts.reduce((acc, p) => acc + (p && p.size ? p.size : 0), 0);
      }
    }

    class FakeFileReader {
      readAsDataURL() {
        this.result = "data:audio/webm;base64,T1BVU0RBVEE=";
        if (this.onload) this.onload();
      }
    }

    let intervals = [];
    const sandbox = {
      console,
      Date: { now: () => fakeNow },
      Blob: FakeBlob,
      FileReader: FakeFileReader,
      MediaRecorder: FakeMediaRecorder,
      URL: {
        createObjectURL: () => {
          const u = "blob:http://127.0.0.1:8110/voice-" + (createdUrls.length + 1);
          createdUrls.push(u);
          return u;
        },
        revokeObjectURL: u => {
          revokedUrls.push(u);
        },
      },
      navigator: {
        mediaDevices: {
          getUserMedia: () => {
            if (holdGUM) {
              return new Promise(resolve => { pendingGUMResolve = resolve; });
            }
            if (nextStreamMode === "denied") {
              const err = new Error("Permission denied");
              err.name = "NotAllowedError";
              return Promise.reject(err);
            }
            return Promise.resolve({
              getTracks: () => [{ stop: () => { trackStops += 1; } }],
            });
          },
        },
      },
      document: {
        documentElement: { setAttribute: () => {}, removeAttribute: () => {} },
        hidden: false,
        getElementById: id => elements[id] || makeEl(id),
        createElement: tag => makeEl(tag),
        createTextNode: text => ({ textContent: text, appendData: () => {} }),
        addEventListener: () => {},
      },
      window: {
        isSecureContext: true,
        innerWidth: 1200,
        addEventListener: () => {},
        localStorage: { getItem: () => null, setItem: () => {}, removeItem: () => {} },
      },
      AbortController: class { abort() {} },
      EventSource: class { close() {} },
      TextEncoder: global.TextEncoder,
      BrainViewerSegmenter: { segmentBrainOutput: c => [{ type: "markdown", raw: c }] },
      BrainViewerMarkdown: { renderSafeMarkdown: c => c, sanitizeHtmlAllowlist: c => c },
      fetch: (url, opts) => {
        if (url === "/api/session") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
        }
        if (url === "/api/harnesses") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "agy" }] })) });
        }
        if (url === "/api/sessions") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: sessionsData })) });
        }
        if (url.startsWith("/api/sessions/s1") && (!opts || !opts.method || opts.method === "GET")) {
          return Promise.resolve({
            ok: true,
            status: 200,
            text: () => Promise.resolve(JSON.stringify({
              session: sessionsData[0],
              messages: [],
              has_more: false,
              oldest_seq: null,
              total_messages: 0,
            })),
          });
        }
        if (url.startsWith("/api/sessions/s2") && (!opts || !opts.method || opts.method === "GET")) {
          return Promise.resolve({
            ok: true,
            status: 200,
            text: () => Promise.resolve(JSON.stringify({
              session: sessionsData[1],
              messages: [],
              has_more: false,
              oldest_seq: null,
              total_messages: 0,
            })),
          });
        }
        if (url.startsWith("/api/sessions/s3") && (!opts || !opts.method || opts.method === "GET")) {
          return Promise.resolve({
            ok: true,
            status: 200,
            text: () => Promise.resolve(JSON.stringify({
              session: sessionsData[2],
              messages: [],
              has_more: false,
              oldest_seq: null,
              total_messages: 0,
            })),
          });
        }
        if (url === "/api/sessions/s1/prompt" && opts && opts.method === "POST") {
          const parsed = JSON.parse(opts.body);
          promptBodies.push(parsed);
          if (holdPromptResolve === "hold") {
            return new Promise(resolve => {
              holdPromptResolve = () => resolve({
                ok: true,
                status: 202,
                text: () => Promise.resolve(JSON.stringify({
                  accepted: true,
                  session: sessionsData[0],
                  user_message: {
                    message_id: "m-voice-late",
                    created_seq: 2,
                    role: "user",
                    content: "",
                    pastes: [{ id: "audio-late", name: "[audio] late.wav", bytes: 24044, preview: "audio/wav" }],
                  },
                })),
              });
            });
          }
          if (nextPromptFail503) {
            nextPromptFail503 = false;
            return Promise.resolve({
              ok: false,
              status: 503,
              text: () => Promise.resolve(JSON.stringify({ error: "FFmpeg is not installed on the server host." })),
            });
          }
          return Promise.resolve({
            ok: true,
            status: 202,
            text: () => Promise.resolve(JSON.stringify({
              accepted: true,
              session: sessionsData[0],
              user_message: {
                message_id: "m-voice-1",
                created_seq: 1,
                role: "user",
                content: "",
                pastes: [{ id: "audio-1", name: "[audio] voice-1.wav", bytes: 24044, preview: "audio/wav" }],
              },
            })),
          });
        }
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
      setTimeout: fn => { fn(); return 1; },
      clearTimeout: () => {},
      setInterval: fn => { intervals.push(fn); return intervals.length; },
      clearInterval: () => {},
      requestAnimationFrame: fn => { fn(); return 1; },
      cancelAnimationFrame: () => {},
    };
    sandbox.window.localStorage = sandbox.window.localStorage;
    sandbox.window.BrainViewerSegmenter = sandbox.BrainViewerSegmenter;
    sandbox.window.BrainViewerMarkdown = sandbox.BrainViewerMarkdown;
    sandbox.globalThis = sandbox;
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);

    (async () => {
      await new Promise(r => setImmediate(r));
      await new Promise(r => setImmediate(r));

      // Happy: audio=true reveals #btn-record-voice; record -> stop -> preview -> delete -> re-record -> send
      assert.strictEqual(elements["btn-record-voice"].hidden, false, "record button visible on audio-capable session");
      elements["btn-record-voice"].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["voice-tray"].hidden, false);
      assert.strictEqual(elements["btn-voice-stop"].hidden, false);
      assert.strictEqual(elements["btn-send"].disabled, true, "Send disabled while recording");

      elements["btn-voice-stop"].click();
      assert.strictEqual(trackStops, 1, "microphone track stopped on stop");
      assert.strictEqual(elements["voice-preview-audio"].hidden, false);
      assert.strictEqual(elements["voice-preview-audio"].src, createdUrls[0]);
      assert.strictEqual(elements["btn-voice-delete"].hidden, false);
      assert.strictEqual(elements["btn-voice-send"].hidden, false);

      // Delete revokes blob URL and hides tray
      elements["btn-voice-delete"].click();
      assert(revokedUrls.includes(createdUrls[0]), "delete revokes preview blob URL");
      assert.strictEqual(elements["voice-tray"].hidden, true);

      // Re-record -> Boundary: 503 preserves preview blob URL -> retry -> 202 sends transcode=true & revokes URL
      elements["btn-record-voice"].click();
      await new Promise(r => setImmediate(r));
      elements["btn-voice-stop"].click();
      const clip2Url = createdUrls[1];
      nextPromptFail503 = true;
      elements["btn-voice-send"].click();
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["feed-error"].hidden, false, "503 shows error");
      assert(elements["feed-error-text"].textContent.includes("FFmpeg"), "expected 503 FFmpeg msg, got: " + elements["feed-error-text"].textContent + " | promptBodies=" + promptBodies.length);
      assert.strictEqual(elements["voice-preview-audio"].hidden, false, "503 restores preview tray");
      assert.strictEqual(revokedUrls.includes(clip2Url), false, "503 does not revoke preview URL");

      elements["btn-voice-send"].click();
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(promptBodies[1].attachments[0].transcode, true);
      assert.strictEqual(promptBodies[1].attachments[0].mime_type, "audio/webm;codecs=opus");
      assert(revokedUrls.includes(clip2Url), "202 revokes preview blob URL");
      assert.strictEqual(elements["voice-tray"].hidden, true);

      // Negative: denied permission -> #feed-error + hidden tray
      nextStreamMode = "denied";
      elements["btn-record-voice"].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["feed-error"].hidden, false);
      assert(elements["feed-error-text"].textContent.toLowerCase().includes("permission"));
      assert.strictEqual(elements["voice-tray"].hidden, true);
      nextStreamMode = "ok";

      // Negative: 0-byte recording -> error, no preview
      emptyNextChunk = true;
      elements["btn-record-voice"].click();
      await new Promise(r => setImmediate(r));
      elements["btn-voice-stop"].click();
      assert.strictEqual(elements["feed-error"].hidden, false);
      assert.strictEqual(elements["voice-tray"].hidden, true);
      emptyNextChunk = false;

      // Concurrency/Race: switch tab while getUserMedia() is pending -> late resolve immediately stops track
      holdGUM = true;
      elements["btn-record-voice"].click();
      elements["session-tabs"].children[1].children[0].children[0].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["btn-record-voice"].hidden, true, "s2 audio=false hides record button");
      const stopsBefore = trackStops;
      pendingGUMResolve({ getTracks: () => [{ stop: () => { trackStops += 1; } }] });
      await new Promise(r => setImmediate(r));
      assert.strictEqual(trackStops, stopsBefore + 1, "late getUserMedia stream stopped immediately after tab switch");
      holdGUM = false;

      // Concurrency/Race: logout while recording stops active track
      elements["session-tabs"].children[0].children[0].children[0].click();
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));

      // Boundary: 180s auto-stop timer
      elements["btn-record-voice"].click();
      await new Promise(r => setImmediate(r));
      fakeNow += 181000;
      intervals[intervals.length - 1]();
      assert.strictEqual(elements["voice-preview-audio"].hidden, false, "180s timer auto-stops into preview");
      assert(elements["voice-status"].textContent.includes("3:00"), "auto-stop status mentions 3:00");
      elements["btn-voice-delete"].click();

      // Boundary: > 10 MB recorded blob -> error, no preview
      chunkSizeOverride = 10 * 1024 * 1024 + 1;
      elements["btn-record-voice"].click();
      await new Promise(r => setImmediate(r));
      elements["btn-voice-stop"].click();
      assert.strictEqual(elements["feed-error"].hidden, false);
      assert(elements["feed-error-text"].textContent.includes("10 MB"));
      assert.strictEqual(elements["voice-tray"].hidden, true);
      chunkSizeOverride = null;

      // Negative (V3): inactive MediaRecorder on stop resets tray and surfaces error instead of locking composer
      elements["btn-record-voice"].click();
      await new Promise(r => setImmediate(r));
      recorderInstances[recorderInstances.length - 1].state = "inactive";
      const stopsBeforeInactive = trackStops;
      elements["btn-voice-stop"].click();
      assert.strictEqual(elements["voice-tray"].hidden, true, "inactive recorder resets tray");
      assert.strictEqual(trackStops, stopsBeforeInactive + 1, "inactive recorder stops tracks");
      assert.strictEqual(elements["btn-send"].disabled, false, "composer unlocked after inactive recorder");
      assert.strictEqual(elements["feed-error"].hidden, false);

      // Negative: insecure context (isSecureContext === false, missing mediaDevices)
      const savedMD = sandbox.navigator.mediaDevices;
      sandbox.navigator.mediaDevices = undefined;
      sandbox.window.isSecureContext = false;
      elements["btn-record-voice"].click();
      assert.strictEqual(elements["feed-error"].hidden, false);
      assert(elements["feed-error-text"].textContent.includes("HTTPS or localhost"));
      sandbox.navigator.mediaDevices = savedMD;
      sandbox.window.isSecureContext = true;

      // Concurrency/Race (V2): cross-tab late 202 from s1 does NOT clobber active recording on s3
      elements["btn-record-voice"].click();
      await new Promise(r => setImmediate(r));
      elements["btn-voice-stop"].click();
      holdPromptResolve = "hold";
      elements["btn-voice-send"].click();
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      elements["session-tabs"].children[2].children[0].children[0].click();
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      elements["btn-record-voice"].click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["voice-tray"].hidden, false);
      assert.strictEqual(elements["btn-voice-stop"].hidden, false);
      holdPromptResolve();
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["voice-tray"].hidden, false, "late s1 202 did not hide s3 recording tray");
      assert.strictEqual(elements["btn-voice-stop"].hidden, false, "late s1 202 did not clobber s3 stop button");

      const stopsBeforeLogout = trackStops;
      elements["btn-logout"].click();
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(trackStops, stopsBeforeLogout + 1, "logout stops active microphone track");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run(
        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr + res.stdout


def test_node_viewer_js_focus_fullscreen_and_swipe_actions():
    """Verify viewer.js Focus Mode, Fullscreen API + CSS fallback, swipe/more row actions, and Escape chain."""
    node = shutil.which("node")
    assert node, "node required"
    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");

    function makeEl(idOrTag) {
      const classes = new Set();
      const listeners = {};
      const attrs = {};
      let rawText = "";
      const el = {
        id: idOrTag || "",
        tagName: String(idOrTag || "").toUpperCase(),
        hidden: false,
        disabled: false,
        value: "",
        src: "",
        get textContent() { return el.children.length ? el.children.map(c => c.textContent || "").join("") : rawText; },
        set textContent(v) { el.children = []; rawText = String(v == null ? "" : v); },
        innerHTML: "",
        tabIndex: 0,
        scrollHeight: 20,
        scrollTop: 0,
        clientHeight: 200,
        children: [],
        dataset: {},
        style: {},
        listeners,
        attrs,
        classList: {
          add: c => classes.add(c),
          remove: c => classes.delete(c),
          toggle: (c, f) => (f === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (f ? classes.add(c) : classes.delete(c))),
          contains: c => classes.has(c),
        },
        get className() { return Array.from(classes).join(" "); },
        set className(v) { classes.clear(); String(v || "").split(/\s+/).filter(Boolean).forEach(c => classes.add(c)); },
        appendChild: c => { c.parentNode = el; el.children.push(c); return c; },
        insertBefore: (c, ref) => { c.parentNode = el; const i = ref ? el.children.indexOf(ref) : -1; if (i >= 0) el.children.splice(i, 0, c); else el.children.push(c); return c; },
        replaceChild: (n, o) => { const i = el.children.indexOf(o); if (i !== -1) { el.children[i] = n; n.parentNode = el; o.parentNode = null; } return o; },
        removeChild: c => { const i = el.children.indexOf(c); if (i !== -1) { el.children.splice(i, 1); c.parentNode = null; } return c; },
        replaceChildren: (...nodes) => { el.children = []; nodes.forEach(n => el.appendChild(n)); },
        addEventListener: (ev, fn) => { (listeners[ev] = listeners[ev] || []).push(fn); },
        setAttribute: (k, v) => { attrs[k] = String(v); },
        getAttribute: k => attrs[k] || null,
        removeAttribute: attr => { delete attrs[attr]; if (attr === "src") el.src = ""; },
        querySelector: () => null,
        querySelectorAll: () => [],
        contains: () => false,
        scrollIntoView: () => {},
        focus: () => {},
        pause: () => {},
        click: () => { (listeners.click || []).forEach(fn => fn({ preventDefault: () => {}, stopPropagation: () => {} })); },
      };
      return el;
    }

    const elements = {};
    [
      "login-view", "viewer-view", "login-form", "login-username", "login-password", "login-error",
      "inbox-sidebar", "sidebar-backdrop", "btn-sidebar-toggle", "active-chat-title",
      "session-search", "inbox-filters", "session-controls", "harness-select",
      "btn-new-chat", "btn-empty-new-chat", "config-controls", "toggle-thoughts",
      "conn-badge", "btn-theme-toggle", "btn-logout", "acp-meta-bar", "session-tabs",
      "btn-focus-mode", "btn-fullscreen-toggle", "focus-restore-bar", "btn-exit-focus", "btn-focus-fullscreen",
      "feed-viewport", "feed-loading", "feed-error", "feed-error-text", "btn-retry-load",
      "waiting-state", "load-older-bar", "btn-load-older", "load-older-status",
      "feed", "jump-latest", "composer-form", "voice-tray", "voice-rec-dot", "voice-status",
      "voice-timer", "voice-preview-audio", "voice-meta", "btn-voice-stop", "btn-voice-cancel",
      "btn-voice-delete", "btn-voice-send", "paste-chips", "media-file-input",
      "btn-attach-media", "btn-record-voice", "slash-menu", "chat-input", "composer-size",
      "btn-slash-cmds", "btn-send", "btn-cancel"
    ].forEach(id => { elements[id] = makeEl(id); });
    elements["focus-restore-bar"].hidden = true;
    elements["slash-menu"].hidden = true;

    const storage = {};
    const docListeners = {};
    let fullscreenMode = "ok"; // "ok" | "reject" | "missing"
    let requestFullscreenCalls = 0;
    let exitFullscreenCalls = 0;
    let holdFullscreen = false;
    let resolvePendingFullscreen = null;
    let deleteRequests = 0;

    const sessionsData = [
      { session_id: "s1", harness: "agy", title: "Alpha Chat", in_flight: false, pinned: false, archived: false, meta: {}, selected_config: {} },
      { session_id: "s2", harness: "agy", title: "Beta Chat", in_flight: false, pinned: false, archived: false, meta: {}, selected_config: {} },
    ];

    let activeDoc = null;
    const docObj = {
      fullscreenElement: null,
      documentElement: {
        dir: "ltr",
        setAttribute: () => {},
        removeAttribute: () => {},
        requestFullscreen: () => {
          requestFullscreenCalls += 1;
          if (fullscreenMode === "reject") return Promise.reject(new Error("Fullscreen denied"));
          if (holdFullscreen) {
            return new Promise(resolve => {
              resolvePendingFullscreen = () => {
                activeDoc.fullscreenElement = activeDoc.documentElement;
                resolve();
              };
            });
          }
          activeDoc.fullscreenElement = activeDoc.documentElement;
          return Promise.resolve();
        },
      },
      exitFullscreen: () => {
        exitFullscreenCalls += 1;
        activeDoc.fullscreenElement = null;
        return Promise.resolve();
      },
      hidden: false,
      getElementById: id => elements[id] || makeEl(id),
      createElement: tag => makeEl(tag),
      createTextNode: text => ({ textContent: text, appendData: () => {} }),
      addEventListener: (ev, fn) => { (docListeners[ev] = docListeners[ev] || []).push(fn); },
    };
    activeDoc = docObj;

    const sandbox = {
      console,
      Date,
      document: docObj,
      window: {
        isSecureContext: true,
        innerWidth: 700,
        addEventListener: () => {},
        localStorage: {
          getItem: k => (k in storage ? storage[k] : null),
          setItem: (k, v) => { storage[k] = String(v); },
          removeItem: k => { delete storage[k]; },
        },
      },
      navigator: {},
      AbortController: class { abort() {} },
      EventSource: class { close() {} },
      TextEncoder: global.TextEncoder,
      BrainViewerSegmenter: { segmentBrainOutput: c => [{ type: "markdown", raw: c }] },
      BrainViewerMarkdown: { renderSafeMarkdown: c => c, sanitizeHtmlAllowlist: c => c },
      fetch: (url, opts) => {
        if (url === "/api/session") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
        }
        if (url === "/api/harnesses") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "agy" }] })) });
        }
        if (url === "/api/sessions") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: sessionsData })) });
        }
        if (url.startsWith("/api/sessions/s1") && (!opts || !opts.method || opts.method === "GET")) {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: sessionsData[0], messages: [], has_more: false, oldest_seq: null, total_messages: 0 })) });
        }
        if (url.startsWith("/api/sessions/s2") && (!opts || !opts.method || opts.method === "GET")) {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: sessionsData[1], messages: [], has_more: false, oldest_seq: null, total_messages: 0 })) });
        }
        if (url === "/api/logout") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
        }
        if (opts && opts.method === "DELETE") {
          deleteRequests += 1;
        }
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
      setTimeout,
      clearTimeout,
      setInterval: () => 1,
      clearInterval: () => {},
      requestAnimationFrame: fn => setTimeout(fn, 0),
    };
    sandbox.window.fetch = sandbox.fetch;
    sandbox.window.document = docObj;

    function fireDoc(ev, payload) {
      (docListeners[ev] || []).forEach(fn => fn(payload));
    }

    function fireTabs(ev, payload) {
      (elements["session-tabs"].listeners[ev] || []).forEach(fn => fn(payload));
    }

    (async () => {
      const code = fs.readFileSync("brain-viewer/static/viewer.js", "utf8");
      vm.runInNewContext(code, sandbox);
      for (let i = 0; i < 10; i++) await new Promise(r => setImmediate(r));

      // 1. Happy: Focus Mode toggle + persistence + Exit Focus
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), false);
      assert.strictEqual(elements["focus-restore-bar"].hidden, true);
      elements["btn-focus-mode"].click();
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), true, "focus-mode added");
      assert.strictEqual(elements["focus-restore-bar"].hidden, false, "restore bar visible in focus mode");
      assert.strictEqual(elements["btn-focus-mode"].getAttribute("aria-pressed"), "true");
      assert.strictEqual(storage["bv_focus_mode"], "1");
      elements["btn-exit-focus"].click();
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), false);
      assert.strictEqual(elements["focus-restore-bar"].hidden, true);
      assert.strictEqual(storage["bv_focus_mode"], "0");

      // Happy: Fullscreen toggle enters focus-mode + calls requestFullscreen, fullscreenchange exits focus-mode
      elements["btn-fullscreen-toggle"].click();
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(requestFullscreenCalls, 1);
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), true);
      docObj.fullscreenElement = null;
      fireDoc("fullscreenchange", {});
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), false, "fullscreenchange exits focus-mode when FS initiated it");

      // Happy: more button (⋯) single-open exclusivity + swipe-left/swipe-right
      const row0 = elements["session-tabs"].children[0];
      const row1 = elements["session-tabs"].children[1];
      const more0 = row0.children[0].children[1];
      const more1 = row1.children[0].children[1];
      more0.click();
      assert.strictEqual(row0.classList.contains("actions-open"), true);
      assert.strictEqual(more0.getAttribute("aria-expanded"), "true");
      assert.strictEqual(row0.children[1].children[0].tabIndex, 0);
      more1.click();
      assert.strictEqual(row0.classList.contains("actions-open"), false, "opening row 1 closes row 0");
      assert.strictEqual(row1.classList.contains("actions-open"), true);
      more1.click();
      assert.strictEqual(row1.classList.contains("actions-open"), false);

      // Swipe-left opens row 0, swipe-right closes row 0
      fireTabs("touchstart", { touches: [{ clientX: 200, clientY: 50 }], target: row0.children[0].children[0] });
      fireTabs("touchend", { changedTouches: [{ clientX: 140, clientY: 54 }] });
      assert.strictEqual(row0.classList.contains("actions-open"), true, "swipe-left opens row 0");
      fireTabs("touchstart", { touches: [{ clientX: 140, clientY: 54 }], target: row0.children[0].children[0] });
      fireTabs("touchend", { changedTouches: [{ clientX: 190, clientY: 57 }] });
      assert.strictEqual(row0.classList.contains("actions-open"), false, "swipe-right closes row 0");

      // 2. Boundary: vertical scroll gesture (dx=-40, dy=55) must NOT open row actions
      fireTabs("touchstart", { touches: [{ clientX: 200, clientY: 50 }], target: row0.children[0].children[0] });
      fireTabs("touchend", { changedTouches: [{ clientX: 160, clientY: 105 }] });
      assert.strictEqual(row0.classList.contains("actions-open"), false, "vertical scroll does not open actions");

      // Boundary: 1st Delete click keeps actions-open for 2nd confirmation click
      more0.click();
      assert.strictEqual(row0.classList.contains("actions-open"), true);
      row0.children[1].children[3].click();
      const row0AfterConfirm = elements["session-tabs"].children[0];
      assert.strictEqual(row0AfterConfirm.classList.contains("actions-open"), true, "first delete click keeps tray open");
      assert.strictEqual(row0AfterConfirm.children[1].children[3].textContent, "?");

      // 3. Negative: requestFullscreen rejection falls back cleanly to CSS focus-mode
      elements["btn-exit-focus"].click();
      fullscreenMode = "reject";
      elements["btn-fullscreen-toggle"].click();
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), true, "CSS focus-mode stays active on FS rejection");
      assert.strictEqual(elements["focus-restore-bar"].hidden, false);
      elements["btn-exit-focus"].click();
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), false);
      fullscreenMode = "ok";

      // Negative: Escape unwind priority: slash-menu -> row actions -> mobile drawer -> focus-mode
      elements["btn-focus-mode"].click();
      elements["viewer-view"].classList.add("sidebar-open");
      const row0Cur = elements["session-tabs"].children[0];
      row0Cur.children[0].children[1].click();
      elements["slash-menu"].hidden = false;
      fireDoc("keydown", { key: "Escape" });
      assert.strictEqual(elements["slash-menu"].hidden, true, "1st Escape closes slash-menu");
      assert.strictEqual(row0Cur.classList.contains("actions-open"), true);
      fireDoc("keydown", { key: "Escape" });
      assert.strictEqual(row0Cur.classList.contains("actions-open"), false, "2nd Escape closes row actions");
      assert.strictEqual(elements["viewer-view"].classList.contains("sidebar-open"), true);
      fireDoc("keydown", { key: "Escape" });
      assert.strictEqual(elements["viewer-view"].classList.contains("sidebar-open"), false, "3rd Escape closes mobile drawer");
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), true);
      fireDoc("keydown", { key: "Escape" });
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), false, "4th Escape exits focus-mode");

      // V1: Inline rename closes tray and resets tabIndex = -1 on all hidden action buttons
      row0Cur.children[0].children[1].click();
      assert.strictEqual(row0Cur.children[1].children[0].tabIndex, 0);
      row0Cur.children[1].children[1].click();
      assert.strictEqual(row0Cur.classList.contains("actions-open"), false, "rename closes actions-open");
      assert.strictEqual(row0Cur.children[1].getAttribute("aria-hidden"), "true", "rename sets aria-hidden=true");
      row0Cur.children[1].children.forEach(b => assert.strictEqual(b.tabIndex, -1, "rename resets action tabIndex=-1"));
      // Cancel inline rename via Escape on input
      const renameInput = row0Cur.children[0].children[0].children[0].children[0];
      (renameInput.listeners.keydown || []).forEach(fn => fn({ key: "Escape", preventDefault: () => {}, stopPropagation: () => {} }));

      // V3: Delete disarm on Escape + multi-touch and INPUT touch guard
      const row0V3 = elements["session-tabs"].children[0];
      row0V3.children[0].children[1].click();
      row0V3.children[1].children[3].click();
      const row0Armed = elements["session-tabs"].children[0];
      assert.strictEqual(row0Armed.children[1].children[3].textContent, "?");
      fireDoc("keydown", { key: "Escape" });
      assert.strictEqual(row0Armed.classList.contains("actions-open"), false, "Escape closes armed delete tray");
      assert.strictEqual(row0Armed.children[1].children[3].textContent, "×", "Escape disarms delete button");
      row0Armed.children[0].children[1].click();
      row0Armed.children[1].children[3].click();
      const row0ReArmed = elements["session-tabs"].children[0];
      assert.strictEqual(deleteRequests, 0, "re-arming delete does not fire DELETE");
      assert.strictEqual(row0ReArmed.children[1].children[3].textContent, "?");
      fireDoc("keydown", { key: "Escape" });

      fireTabs("touchstart", { touches: [{ clientX: 200, clientY: 50 }, { clientX: 210, clientY: 50 }], target: row0ReArmed.children[0].children[0] });
      fireTabs("touchend", { changedTouches: [{ clientX: 120, clientY: 50 }] });
      assert.strictEqual(row0ReArmed.classList.contains("actions-open"), false, "multi-touch does not open actions");

      fireTabs("touchstart", { touches: [{ clientX: 200, clientY: 50 }], target: { tagName: "INPUT", parentNode: row0ReArmed } });
      fireTabs("touchend", { changedTouches: [{ clientX: 120, clientY: 50 }] });
      assert.strictEqual(row0ReArmed.classList.contains("actions-open"), false, "INPUT target swipe does not open actions");

      // V5: Missing Fullscreen API fallback, Alt+Shift+F, outside click, RTL swipe
      const savedReqFs = docObj.documentElement.requestFullscreen;
      delete docObj.documentElement.requestFullscreen;
      elements["btn-fullscreen-toggle"].click();
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), true, "missing FS API falls back to CSS focus-mode");
      assert.strictEqual(elements["focus-restore-bar"].hidden, false);
      docObj.documentElement.requestFullscreen = savedReqFs;
      elements["btn-exit-focus"].click();

      fireDoc("keydown", { key: "f", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, preventDefault: () => {} });
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), true, "Alt+Shift+F enables focus-mode");
      fireDoc("keydown", { key: "f", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, preventDefault: () => {} });
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), false, "Alt+Shift+F disables focus-mode");

      row0ReArmed.children[0].children[1].click();
      assert.strictEqual(row0ReArmed.classList.contains("actions-open"), true);
      fireDoc("click", { target: elements["feed"] });
      assert.strictEqual(row0ReArmed.classList.contains("actions-open"), false, "outside click closes row actions");

      docObj.documentElement.dir = "rtl";
      fireTabs("touchstart", { touches: [{ clientX: 200, clientY: 50 }], target: row0ReArmed.children[0].children[0] });
      fireTabs("touchend", { changedTouches: [{ clientX: 260, clientY: 50 }] });
      assert.strictEqual(row0ReArmed.classList.contains("actions-open"), true, "RTL swipe-right opens actions");
      fireTabs("touchstart", { touches: [{ clientX: 260, clientY: 50 }], target: row0ReArmed.children[0].children[0] });
      fireTabs("touchend", { changedTouches: [{ clientX: 200, clientY: 50 }] });
      assert.strictEqual(row0ReArmed.classList.contains("actions-open"), false, "RTL swipe-left closes actions");
      docObj.documentElement.dir = "ltr";

      // 4. Concurrency/Race: Focus Mode closes open mobile drawer; Logout cleans up Focus + Fullscreen + row actions
      elements["viewer-view"].classList.add("sidebar-open");
      elements["btn-focus-mode"].click();
      assert.strictEqual(elements["viewer-view"].classList.contains("sidebar-open"), false, "focus-mode closes mobile drawer");
      elements["btn-fullscreen-toggle"].click();
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      row0Cur.children[0].children[1].click();
      const exitsBeforeLogout = exitFullscreenCalls;
      elements["btn-logout"].click();
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["viewer-view"].classList.contains("focus-mode"), false, "logout exits focus-mode");
      assert.strictEqual(elements["focus-restore-bar"].hidden, true, "logout hides restore bar");
      assert.strictEqual(row0Cur.classList.contains("actions-open"), false, "logout closes row actions");
      assert.strictEqual(exitFullscreenCalls, exitsBeforeLogout + 1, "logout exits browser fullscreen");
      assert.strictEqual(storage["bv_focus_mode"], "1", "logout preserves persisted bv_focus_mode preference");

      // Boundary: persisted bv_focus_mode="1" restores focus-mode on authenticated load
      const elements2 = {};
      Object.keys(elements).forEach(k => { elements2[k] = makeEl(k); });
      elements2["focus-restore-bar"].hidden = true;
      elements2["slash-menu"].hidden = true;
      const docObj2 = Object.assign({}, docObj, { fullscreenElement: null, getElementById: id => elements2[id] || makeEl(id) });
      activeDoc = docObj2;
      const sandbox2 = Object.assign({}, sandbox, {
        document: docObj2,
        window: Object.assign({}, sandbox.window, { document: docObj2 }),
      });
      vm.runInNewContext(code, sandbox2);
      for (let i = 0; i < 10; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements2["viewer-view"].classList.contains("focus-mode"), true, "persisted bv_focus_mode restores on load");

      // V2: Pending requestFullscreen() + logout race exits fullscreen automatically on resolution
      elements2["btn-exit-focus"].click();
      holdFullscreen = true;
      elements2["btn-fullscreen-toggle"].click();
      elements2["btn-logout"].click();
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      fireDoc("keydown", { key: "f", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, preventDefault: () => {} });
      assert.strictEqual(elements2["viewer-view"].classList.contains("focus-mode"), false, "Alt+Shift+F ignored while logged out");
      resolvePendingFullscreen();
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(docObj2.fullscreenElement, null, "pending fullscreen exits automatically after logout");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run(
        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr + res.stdout


def test_default_db_path_prefers_brain_viewer_with_legacy_wal_fallback(
    tmp_path, monkeypatch, capsys
):
    """Verify _default_db_path() handles fresh, legacy WAL fallback, migrated, and env override paths."""
    spec = importlib.util.spec_from_file_location(
        "_bv_server_db_check", VIEWER_DIR / "server.py"
    )
    assert spec and spec.loader
    server_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(server_mod)
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    monkeypatch.delenv("BRAIN_VIEWER_DB_PATH", raising=False)

    # 1. Fresh install: neither exists -> canonical brain-viewer path
    canonical = tmp_path / "brain-viewer" / "acp-chat.sqlite"
    legacy = tmp_path / "mcp-brain-viewer" / "acp-chat.sqlite"
    assert server_mod._default_db_path() == canonical

    # 2. Legacy fallback: only legacy exists -> returns legacy and logs notice to stderr
    legacy.parent.mkdir(parents=True, exist_ok=True)
    legacy.write_bytes(b"sqlite")
    assert server_mod._default_db_path() == legacy
    err = capsys.readouterr().err
    assert "legacy state DB" in err and str(legacy) in err

    # 3. Migrated: both exist -> prefers canonical brain-viewer path
    canonical.parent.mkdir(parents=True, exist_ok=True)
    canonical.write_bytes(b"sqlite")
    assert server_mod._default_db_path() == canonical

    # 4. Explicit override (and blank whitespace treated as unset) + legacy BRAIN_VIEWER_DB fallback
    custom = tmp_path / "custom.sqlite"
    legacy_env = tmp_path / "legacy_env.sqlite"
    monkeypatch.setenv("BRAIN_VIEWER_DB", str(legacy_env))
    assert server_mod._default_db_path() == legacy_env
    monkeypatch.setenv("BRAIN_VIEWER_DB_PATH", "   ")
    assert server_mod._default_db_path() == legacy_env
    monkeypatch.setenv("BRAIN_VIEWER_DB_PATH", str(custom))
    assert server_mod._default_db_path() == custom
    monkeypatch.delenv("BRAIN_VIEWER_DB", raising=False)
    monkeypatch.setenv("BRAIN_VIEWER_DB_PATH", "   ")
    assert server_mod._default_db_path() == canonical


def test_node_viewer_js_inline_selection_comments():
    """Verify viewer.js inline selection commenting across Markdown & OpenUI (Happy, Boundary, Negative, Race)."""
    node = shutil.which("node")
    assert node, "node required"
    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");

    const innerHtmlWrites = [];
    function makeEl(idOrTag) {
      const classes = new Set();
      const listeners = {};
      const attrs = {};
      let _innerHTML = "";
      const el = {
        id: idOrTag || "",
        tagName: String(idOrTag || "").toUpperCase(),
        nodeType: 1,
        hidden: false,
        disabled: false,
        value: "",
        src: "",
        textContent: "",
        tabIndex: 0,
        scrollHeight: 20,
        scrollTop: 0,
        clientHeight: 200,
        children: [],
        dataset: {},
        style: {},
        listeners,
        attrs,
        scrolledCalls: 0,
        get innerHTML() { return _innerHTML; },
        set innerHTML(v) {
          _innerHTML = String(v || "");
          if (el.id === "selection-comment-quote" || el.id === "review-comments-list" || el.id === "review-comments-tray") {
            innerHtmlWrites.push({ id: el.id, html: _innerHTML });
          }
        },
        classList: {
          add: c => classes.add(c),
          remove: c => classes.delete(c),
          toggle: (c, f) => (f === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (f ? classes.add(c) : classes.delete(c))),
          contains: c => classes.has(c),
        },
        get className() { return Array.from(classes).join(" "); },
        set className(v) { classes.clear(); String(v || "").split(/\s+/).filter(Boolean).forEach(c => classes.add(c)); },
        appendChild: c => { c.parentNode = el; el.children.push(c); return c; },
        insertBefore: (c, ref) => { c.parentNode = el; const i = ref ? el.children.indexOf(ref) : -1; if (i >= 0) el.children.splice(i, 0, c); else el.children.push(c); return c; },
        replaceChild: (n, o) => { const i = el.children.indexOf(o); if (i !== -1) { el.children[i] = n; n.parentNode = el; o.parentNode = null; } return o; },
        removeChild: c => { const i = el.children.indexOf(c); if (i !== -1) { el.children.splice(i, 1); c.parentNode = null; } return c; },
        replaceChildren: (...nodes) => { el.children = []; nodes.forEach(n => el.appendChild(n)); },
        addEventListener: (ev, fn) => { (listeners[ev] = listeners[ev] || []).push(fn); },
        setAttribute: (k, v) => { attrs[k] = String(v); },
        getAttribute: k => attrs[k] || null,
        removeAttribute: attr => { delete attrs[attr]; if (attr === "src") el.src = ""; },
        querySelector: sel => {
          const stack = [...el.children];
          while (stack.length) {
            const cur = stack.shift();
            if (sel.startsWith(".") && cur.classList && cur.classList.contains(sel.slice(1))) return cur;
            if (cur.tagName && cur.tagName.toLowerCase() === sel.toLowerCase()) return cur;
            if (cur.children) stack.push(...cur.children);
          }
          return null;
        },
        querySelectorAll: sel => {
          const out = [];
          const stack = [...el.children];
          while (stack.length) {
            const cur = stack.shift();
            if (sel.startsWith(".") && cur.classList && cur.classList.contains(sel.slice(1))) out.push(cur);
            if (cur.children) stack.push(...cur.children);
          }
          return out;
        },
        contains: node => {
          let cur = node;
          while (cur) {
            if (cur === el) return true;
            cur = cur.parentNode;
          }
          return false;
        },
        getBoundingClientRect: () => ({ left: 120, top: 200, right: 260, bottom: 224, width: 140, height: 24 }),
        scrollIntoView: () => { el.scrolledCalls += 1; },
        focus: () => {},
        pause: () => {},
        click: () => { (listeners.click || []).forEach(fn => fn({ target: el, preventDefault: () => {}, stopPropagation: () => {} })); },
      };
      return el;
    }

    const elements = {};
    [
      "login-view", "viewer-view", "login-form", "login-username", "login-password", "login-error",
      "inbox-sidebar", "sidebar-backdrop", "btn-sidebar-toggle", "active-chat-title",
      "session-search", "inbox-filters", "session-controls", "harness-select",
      "btn-new-chat", "btn-empty-new-chat", "config-controls", "toggle-thoughts",
      "conn-badge", "btn-theme-toggle", "btn-logout", "acp-meta-bar", "session-tabs",
      "btn-focus-mode", "btn-fullscreen-toggle", "focus-restore-bar", "btn-exit-focus", "btn-focus-fullscreen",
      "selection-comment-popover", "btn-selection-comment", "selection-comment-editor",
      "selection-comment-location", "selection-comment-quote", "selection-comment-input",
      "selection-comment-error", "btn-selection-comment-save", "btn-selection-comment-cancel",
      "review-comments-tray", "review-comments-count", "btn-clear-review-comments", "review-comments-list",
      "feed-viewport", "feed-loading", "feed-error", "feed-error-text", "btn-retry-load",
      "waiting-state", "load-older-bar", "btn-load-older", "load-older-status",
      "feed", "jump-latest", "composer-form", "voice-tray", "voice-rec-dot", "voice-status",
      "voice-timer", "voice-preview-audio", "voice-meta", "btn-voice-stop", "btn-voice-cancel",
      "btn-voice-delete", "btn-voice-send", "paste-chips", "media-file-input",
      "btn-attach-media", "btn-record-voice", "slash-menu", "chat-input", "composer-size",
      "btn-slash-cmds", "btn-send", "btn-cancel"
    ].forEach(id => { elements[id] = makeEl(id); });
    elements["selection-comment-popover"].hidden = true;
    elements["selection-comment-editor"].hidden = true;
    elements["selection-comment-error"].hidden = true;
    elements["review-comments-tray"].hidden = true;
    elements["slash-menu"].hidden = true;

    const storage = {};
    const docListeners = {};
    let currentSelection = null;
    let promptBodies = [];
    let nextPromptStatus = 202;
    let holdPromptResolve = null;
    let rejectPrompt500 = null;
    let mockRectTop = 220;
    let mockRectBottom = 240;

    const sessionsData = [
      { session_id: "s1", harness: "agy", title: "Review Chat", in_flight: false, pinned: false, archived: false, meta: {}, selected_config: {} },
      { session_id: "s2", harness: "agy", title: "Other Chat", in_flight: false, pinned: false, archived: false, meta: {}, selected_config: {} },
    ];
    const s1Messages = [
      { message_id: "m1", created_seq: 1, role: "assistant", content: "## Phase 2\nInline review target text here." },
      { message_id: "m2", created_seq: 2, role: "assistant", content: "Second assistant message." },
    ];

    const docObj = {
      documentElement: { dir: "ltr", setAttribute: () => {}, removeAttribute: () => {} },
      hidden: false,
      getElementById: id => elements[id] || makeEl(id),
      createElement: tag => makeEl(tag),
      createTextNode: text => ({ nodeType: 3, textContent: text, appendData: () => {} }),
      addEventListener: (ev, fn) => { (docListeners[ev] = docListeners[ev] || []).push(fn); },
    };

    const sandbox = {
      console,
      Date,
      document: docObj,
      window: {
        isSecureContext: true,
        innerWidth: 1200,
        innerHeight: 800,
        addEventListener: () => {},
        getSelection: () => currentSelection,
        localStorage: {
          getItem: k => (k in storage ? storage[k] : null),
          setItem: (k, v) => { storage[k] = String(v); },
          removeItem: k => { delete storage[k]; },
        },
        BrainViewerSegmenter: { segmentBrainOutput: c => [{ type: "markdown", raw: c }] },
        BrainViewerMarkdown: { renderSafeMarkdown: c => c, sanitizeHtmlAllowlist: c => c },
      },
      navigator: {},
      AbortController: class { abort() {} },
      EventSource: class { close() {} },
      TextEncoder: global.TextEncoder,
      BrainViewerSegmenter: { segmentBrainOutput: c => [{ type: "markdown", raw: c }] },
      BrainViewerMarkdown: { renderSafeMarkdown: c => c, sanitizeHtmlAllowlist: c => c },
      fetch: (url, opts) => {
        if (url === "/api/session") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
        }
        if (url === "/api/harnesses") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "agy" }] })) });
        }
        if (url === "/api/sessions") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: sessionsData })) });
        }
        if (url.startsWith("/api/sessions/s1/prompt") && opts && opts.method === "POST") {
          promptBodies.push(JSON.parse(opts.body));
          if (holdPromptResolve === "hold") {
            return new Promise(resolve => {
              holdPromptResolve = () => resolve({ ok: true, status: 202, text: () => Promise.resolve(JSON.stringify({ accepted: true })) });
            });
          }
          if (rejectPrompt500 === "hold") {
            return new Promise(resolve => {
              rejectPrompt500 = () => resolve({ ok: false, status: 500, text: () => Promise.resolve(JSON.stringify({ detail: "Server error" })) });
            });
          }
          if (nextPromptStatus !== 202) {
            const st = nextPromptStatus;
            nextPromptStatus = 202;
            return Promise.resolve({ ok: false, status: st, text: () => Promise.resolve(JSON.stringify({ detail: "Server error" })) });
          }
          return Promise.resolve({ ok: true, status: 202, text: () => Promise.resolve(JSON.stringify({ accepted: true })) });
        }
        if (url.startsWith("/api/sessions/s1") && (!opts || !opts.method || opts.method === "GET")) {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: sessionsData[0], messages: s1Messages, has_more: false, oldest_seq: 1, total_messages: 2 })) });
        }
        if (url.startsWith("/api/sessions/s2") && (!opts || !opts.method || opts.method === "GET")) {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: sessionsData[1], messages: [], has_more: false, oldest_seq: null, total_messages: 0 })) });
        }
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
      setTimeout,
      clearTimeout,
      setInterval: () => 1,
      clearInterval: () => {},
      requestAnimationFrame: fn => setTimeout(fn, 0),
    };
    sandbox.window.fetch = sandbox.fetch;
    sandbox.window.document = docObj;

    function fireDoc(ev, payload) {
      (docListeners[ev] || []).forEach(fn => fn(payload));
    }

    function fireFeed(ev, payload) {
      (elements["feed"].listeners[ev] || []).forEach(fn => fn(payload));
    }

    function makeSelection(text, startNode, endNode) {
      return {
        isCollapsed: !text,
        rangeCount: 1,
        toString: () => text,
        getRangeAt: () => ({
          startContainer: startNode,
          endContainer: endNode || startNode,
          getBoundingClientRect: () => ({ left: 140, top: mockRectTop, right: 280, bottom: mockRectBottom, width: 140, height: 20 }),
        }),
        removeAllRanges: () => { currentSelection = null; },
      };
    }

    (async () => {
      const code = fs.readFileSync("brain-viewer/static/viewer.js", "utf8");
      vm.runInNewContext(code, sandbox);
      for (let i = 0; i < 12; i++) await new Promise(r => setImmediate(r));

      // Build structured Markdown + OpenUI DOM inside rendered assistant msgCard 0
      const msgCard1 = elements["feed"].children[0];
      const msgCard2 = elements["feed"].children[1];
      assert(msgCard1 && msgCard1.classList.contains("msg-assistant"));
      const bodyEl1 = msgCard1.querySelector(".msg-body");

      const mdBody = makeEl("div");
      mdBody.className = "md-body";
      const h2 = makeEl("h2");
      h2.textContent = "Phase 2";
      const pEl = makeEl("p");
      const mdTextNode = { nodeType: 3, textContent: "Inline review target text here.", parentNode: pEl };
      pEl.appendChild(mdTextNode);
      mdBody.appendChild(h2);
      mdBody.appendChild(pEl);

      const openuiBody = makeEl("div");
      openuiBody.className = "openui-body";
      const surface = makeEl("div");
      surface.className = "openui-surface";
      const cardHdr = makeEl("div");
      cardHdr.className = "openui-card-header";
      const titleDiv = makeEl("div");
      titleDiv.className = "openui-title";
      titleDiv.textContent = "Blueprint Summary";
      cardHdr.appendChild(titleDiv);
      const tbl = makeEl("table");
      tbl.className = "openui-table";
      const td = makeEl("td");
      const openuiTextNode = { nodeType: 3, textContent: "Fallback to legacy DB", parentNode: td };
      td.appendChild(openuiTextNode);
      tbl.appendChild(td);

      const stepsWrap = makeEl("div");
      stepsWrap.className = "openui-steps";
      const step1 = makeEl("div");
      step1.className = "openui-step";
      const step1Body = makeEl("div");
      step1Body.className = "openui-step-body";
      const step1Strong = makeEl("strong");
      step1Strong.textContent = "Step One";
      step1Body.appendChild(step1Strong);
      step1.appendChild(step1Body);
      const step2 = makeEl("div");
      step2.className = "openui-step";
      const step2Body = makeEl("div");
      step2Body.className = "openui-step-body";
      const step2Strong = makeEl("strong");
      step2Strong.textContent = "Step Two";
      const step2Text = { nodeType: 3, textContent: "Step two details", parentNode: step2Body };
      step2Body.appendChild(step2Strong);
      step2Body.appendChild(step2Text);
      step2.appendChild(step2Body);
      stepsWrap.appendChild(step1);
      stepsWrap.appendChild(step2);

      surface.appendChild(stepsWrap);
      surface.appendChild(cardHdr);
      surface.appendChild(tbl);
      openuiBody.appendChild(surface);

      bodyEl1.replaceChildren(mdBody, openuiBody);

      // 1. Happy: Markdown selection -> popover -> editor -> save -> tray + localStorage
      currentSelection = makeSelection("Inline review target text", mdTextNode);
      fireFeed("mouseup", { target: pEl });
      assert.strictEqual(elements["selection-comment-popover"].hidden, false, "popover opens on Markdown selection");
      assert.strictEqual(elements["btn-selection-comment"].hidden, false);

      // Trailing document click right after mouseup must NOT close newly opened popover
      fireDoc("click", { target: pEl });
      assert.strictEqual(elements["selection-comment-popover"].hidden, false, "trailing click does not close popover");

      // Subsequent outside click closes popover
      fireDoc("click", { target: elements["feed"] });
      assert.strictEqual(elements["selection-comment-popover"].hidden, true, "outside click closes popover");

      // Re-open, click Comment trigger, add comment
      currentSelection = makeSelection("Inline review target text", mdTextNode);
      fireFeed("mouseup", { target: pEl });
      elements["btn-selection-comment"].click();
      assert.strictEqual(elements["selection-comment-editor"].hidden, false);
      assert(elements["selection-comment-location"].textContent.includes("Markdown"), "location includes Markdown");
      assert(elements["selection-comment-location"].textContent.includes("Phase 2"), "location includes Phase 2");
      assert(elements["selection-comment-quote"].textContent.includes("Inline review target text"));
      elements["selection-comment-input"].value = "Split into two helpers";
      elements["btn-selection-comment-save"].click();

      assert.strictEqual(elements["review-comments-tray"].hidden, false, "tray visible with 1 comment");
      assert(elements["review-comments-count"].textContent.includes("(1)"));
      assert(JSON.parse(storage["bv_review_comments:s1"]).length === 1);

      // Happy: OpenUI selection -> second comment -> count (2)
      currentSelection = makeSelection("Fallback to legacy DB", openuiTextNode);
      fireFeed("mouseup", { target: td });
      elements["btn-selection-comment"].click();
      assert(elements["selection-comment-location"].textContent.includes("OpenUI"), "location includes OpenUI");
      assert(elements["selection-comment-location"].textContent.includes("Blueprint Summary"), "location includes OpenUI card title");
      elements["selection-comment-input"].value = "Add WAL size metric";
      elements["btn-selection-comment-save"].click();
      assert(elements["review-comments-count"].textContent.includes("(2)"));

      // 2. Boundary: <2-char selection ignored; >1200-char clipped; Edit updates in place; Jump scrolls; session switch isolates
      currentSelection = makeSelection("a", mdTextNode);
      fireFeed("mouseup", { target: pEl });
      assert.strictEqual(elements["selection-comment-popover"].hidden, true, "<2 char selection ignored");

      const longText = "x".repeat(1350);
      currentSelection = makeSelection(longText, mdTextNode);
      fireFeed("mouseup", { target: pEl });
      elements["btn-selection-comment"].click();
      assert(elements["selection-comment-quote"].textContent.length <= 1203, ">1200 char selection clipped");
      elements["btn-selection-comment-cancel"].click();

      // V3: Multi-widget OpenUI anchor: step2 resolves "Step Two", while table td resolves "Blueprint Summary" (not "Step One")
      currentSelection = makeSelection("Step two details", step2Text);
      fireFeed("mouseup", { target: step2Body });
      elements["btn-selection-comment"].click();
      assert(elements["selection-comment-location"].textContent.includes("Step Two"), "step2 resolves Step Two");
      elements["btn-selection-comment-cancel"].click();

      // V4: Bottom-of-viewport editor clamping (vh=800, rect.top=750 -> top <= 520)
      mockRectTop = 750;
      mockRectBottom = 770;
      currentSelection = makeSelection("Inline review target text", mdTextNode);
      fireFeed("mouseup", { target: pEl });
      elements["btn-selection-comment"].click();
      assert(parseInt(elements["selection-comment-popover"].style.top, 10) <= 520, "editor clamped above bottom edge");
      elements["btn-selection-comment-cancel"].click();
      mockRectTop = 220;
      mockRectBottom = 240;

      // Edit 1st comment in place with real click bubbling check (V5)
      const item0 = elements["review-comments-list"].children[0];
      const jumpBtn = item0.children[0].children[1].children[0];
      const editBtn = item0.children[0].children[1].children[1];
      jumpBtn.click();
      assert.strictEqual(msgCard1.scrolledCalls, 1, "Jump calls scrollIntoView on target card");
      let editStopped = false;
      (editBtn.listeners.click || []).forEach(fn => fn({ target: editBtn, preventDefault: () => {}, stopPropagation: () => { editStopped = true; } }));
      if (!editStopped) fireDoc("click", { target: editBtn });
      assert.strictEqual(editStopped, true, "editBtn calls stopPropagation");
      assert.strictEqual(elements["selection-comment-editor"].hidden, false, "editor stays open after editBtn click");
      elements["selection-comment-input"].value = "Split into two pure helpers";
      elements["btn-selection-comment-save"].click();
      assert(elements["review-comments-count"].textContent.includes("(2)"), "Edit updates in place without duplicating");

      // V5: Deleting a comment currently open in the editor closes #selection-comment-popover
      (editBtn.listeners.click || []).forEach(fn => fn({ target: editBtn, preventDefault: () => {}, stopPropagation: () => {} }));
      assert.strictEqual(elements["selection-comment-popover"].hidden, false);
      const item0Del = elements["review-comments-list"].children[0].children[0].children[1].children[2];
      item0Del.click();
      assert.strictEqual(elements["selection-comment-popover"].hidden, true, "deleting edited comment closes popover");
      // Re-add the 1st comment so remaining assertions see 2 comments
      currentSelection = makeSelection("Inline review target text", mdTextNode);
      fireFeed("mouseup", { target: pEl });
      elements["btn-selection-comment"].click();
      elements["selection-comment-input"].value = "Split into two pure helpers";
      elements["btn-selection-comment-save"].click();
      assert(elements["review-comments-count"].textContent.includes("(2)"));

      // Session switch s1 -> s2 -> s1 isolates and restores
      elements["session-tabs"].children[1].children[0].children[0].click();
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["review-comments-tray"].hidden, true, "s2 has no queued comments");
      elements["session-tabs"].children[0].children[0].children[0].click();
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["review-comments-tray"].hidden, false, "s1 restores queued comments");
      assert(elements["review-comments-count"].textContent.includes("(2)"));

      // 3. Negative: user card / streaming / button / cross-card selections ignored; blank comment error; XSS textContent only; Escape order
      const userCard = makeEl("div");
      userCard.className = "msg-card msg-user";
      const userBody = makeEl("div");
      userBody.className = "msg-body";
      const userText = { nodeType: 3, textContent: "User prompt text", parentNode: userBody };
      userBody.appendChild(userText);
      userCard.appendChild(userBody);
      currentSelection = makeSelection("User prompt text", userText);
      fireFeed("mouseup", { target: userBody });
      assert.strictEqual(elements["selection-comment-popover"].hidden, true, "user card selection ignored");

      const streamPre = makeEl("pre");
      streamPre.className = "streaming-plain";
      const streamText = { nodeType: 3, textContent: "Streaming text", parentNode: streamPre };
      streamPre.appendChild(streamText);
      bodyEl1.appendChild(streamPre);
      currentSelection = makeSelection("Streaming text", streamText);
      fireFeed("mouseup", { target: streamPre });
      assert.strictEqual(elements["selection-comment-popover"].hidden, true, "streaming-plain selection ignored");
      bodyEl1.removeChild(streamPre);

      const btnEl = makeEl("button");
      const btnText = { nodeType: 3, textContent: "Button text", parentNode: btnEl };
      btnEl.appendChild(btnText);
      bodyEl1.appendChild(btnEl);
      currentSelection = makeSelection("Button text", btnText);
      fireFeed("mouseup", { target: btnEl });
      assert.strictEqual(elements["selection-comment-popover"].hidden, true, "BUTTON selection ignored");
      bodyEl1.removeChild(btnEl);

      const card2Body = msgCard2.querySelector(".msg-body");
      const card2Text = { nodeType: 3, textContent: "Second card", parentNode: card2Body };
      card2Body.appendChild(card2Text);
      currentSelection = makeSelection("Cross card", mdTextNode, card2Text);
      fireFeed("mouseup", { target: pEl });
      assert.strictEqual(elements["selection-comment-popover"].hidden, true, "cross-card selection ignored");

      // Blank comment error
      currentSelection = makeSelection("<img src=x onerror=alert(1)>", mdTextNode);
      fireFeed("mouseup", { target: pEl });
      elements["btn-selection-comment"].click();
      elements["selection-comment-input"].value = "   ";
      elements["btn-selection-comment-save"].click();
      assert.strictEqual(elements["selection-comment-error"].hidden, false, "blank comment shows error");
      assert.strictEqual(elements["selection-comment-editor"].hidden, false, "editor stays open on blank comment");

      // Escape closes selectionPopoverOpen BEFORE slash-menu
      elements["slash-menu"].hidden = false;
      fireDoc("keydown", { key: "Escape" });
      assert.strictEqual(elements["selection-comment-popover"].hidden, true, "1st Escape closes selection popover");
      assert.strictEqual(elements["slash-menu"].hidden, false, "slash-menu stays open until next Escape");
      elements["slash-menu"].hidden = true;

      // XSS payload stored in textContent only (zero innerHTML writes)
      currentSelection = makeSelection("<img src=x onerror=alert(1)>", mdTextNode);
      fireFeed("mouseup", { target: pEl });
      elements["btn-selection-comment"].click();
      elements["selection-comment-input"].value = "<script>alert(1)</script>";
      elements["btn-selection-comment-save"].click();
      assert.strictEqual(innerHtmlWrites.length, 0, "no innerHTML writes in quote or comment tray");

      // Remove the 3rd XSS comment so we test clean 2-comment submission
      elements["review-comments-list"].children[2].children[0].children[1].children[2].click();
      assert(elements["review-comments-count"].textContent.includes("(2)"));

      // 4. Concurrency/Race: HTTP 500 restores comments for retry; 202 clears tray & storage; late cross-tab 202 does not clobber s2
      nextPromptStatus = 500;
      elements["chat-input"].value = "";
      (elements["composer-form"].listeners.submit || []).forEach(fn => fn({ preventDefault: () => {} }));
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["review-comments-tray"].hidden, false, "500 error restores comments tray");
      assert(elements["review-comments-count"].textContent.includes("(2)"));

      // Happy submit with empty chat-input -> 202 Accepted
      (elements["composer-form"].listeners.submit || []).forEach(fn => fn({ preventDefault: () => {} }));
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      const sent = promptBodies[promptBodies.length - 1];
      assert(sent.text.includes("### Manager Inline Review Comments"), "payload has review header");
      assert(sent.text.includes("> **MANAGER REVIEW:** Split into two pure helpers"), "payload has 1st comment");
      assert(sent.text.includes("> **MANAGER REVIEW:** Add WAL size metric"), "payload has 2nd comment");
      assert(sent.text.includes("Fallback to legacy DB"), "payload has OpenUI quote");
      assert.strictEqual(elements["review-comments-tray"].hidden, true, "202 hides tray");
      assert.strictEqual(storage["bv_review_comments:s1"], undefined, "202 clears storage");

      // Cross-tab late 202 from s1 does NOT clobber s2's active queued comments
      elements["btn-send"].disabled = false;
      currentSelection = makeSelection("Inline review target text", mdTextNode);
      fireFeed("mouseup", { target: pEl });
      elements["btn-selection-comment"].click();
      elements["selection-comment-input"].value = "Late s1 comment";
      elements["btn-selection-comment-save"].click();
      holdPromptResolve = "hold";
      (elements["composer-form"].listeners.submit || []).forEach(fn => fn({ preventDefault: () => {} }));
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      elements["session-tabs"].children[1].children[0].children[0].click();
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      // Queue a comment on s2 while s1's POST is in flight
      const s2Card = makeEl("div");
      s2Card.className = "msg-card msg-assistant";
      const s2Body = makeEl("div");
      s2Body.className = "msg-body";
      const s2Text = { nodeType: 3, textContent: "S2 assistant text", parentNode: s2Body };
      s2Body.appendChild(s2Text);
      s2Card.appendChild(s2Body);
      elements["feed"].appendChild(s2Card);
      currentSelection = makeSelection("S2 assistant text", s2Text);
      fireFeed("mouseup", { target: s2Body });
      elements["btn-selection-comment"].click();
      elements["selection-comment-input"].value = "Keep s2 comment";
      elements["btn-selection-comment-save"].click();
      assert(elements["review-comments-count"].textContent.includes("(1)"));
      holdPromptResolve();
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["review-comments-tray"].hidden, false, "late s1 202 did not clobber s2 tray");
      assert(elements["review-comments-count"].textContent.includes("(1)"));
      assert.strictEqual(storage["bv_review_comments:s1"], undefined, "s1 storage cleared on late 202");

      // V2: Cross-tab HTTP 500 error isolation (s1 500 while viewing s2 must not leak s1 comments into s2)
      elements["session-tabs"].children[0].children[0].children[0].click();
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      elements["btn-send"].disabled = false;
      currentSelection = makeSelection("Inline review target text", mdTextNode);
      fireFeed("mouseup", { target: pEl });
      elements["btn-selection-comment"].click();
      elements["selection-comment-input"].value = "S1 500 isolated comment";
      elements["btn-selection-comment-save"].click();
      rejectPrompt500 = "hold";
      (elements["composer-form"].listeners.submit || []).forEach(fn => fn({ preventDefault: () => {} }));
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      elements["session-tabs"].children[1].children[0].children[0].click();
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      // Clear s2's prior queued comment before s1 500 resolves
      elements["btn-clear-review-comments"].click();
      assert.strictEqual(elements["review-comments-tray"].hidden, true);
      rejectPrompt500();
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["review-comments-tray"].hidden, true, "s1 500 did not leak comments into s2");
      elements["session-tabs"].children[0].children[0].children[0].click();
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["review-comments-tray"].hidden, false, "s1 restores comment after switching back");

      // Logout clears pendingComments, hides tray, closes popover
      elements["btn-logout"].click();
      for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(elements["review-comments-tray"].hidden, true, "logout hides review tray");
      assert.strictEqual(elements["selection-comment-popover"].hidden, true, "logout closes selection popover");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run(
        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr + res.stdout


def test_cdn_fonts_bootstrap_sri_csp_and_theme_tokens_light_dark(tmp_path):
    """Verify CDN-first fonts/Bootstrap CSP contract and no vendored font routes."""
    app, _users, _fake_conns, _procs, _mods = _make_test_app(tmp_path)
    with TestClient(app) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 200
        csp = resp.headers.get("content-security-policy", "")
        assert (
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com"
            in csp
        )
        assert "font-src 'self' data: https://fonts.gstatic.com" in csp
        assert "script-src 'self' https://cdn.jsdelivr.net" in csp
        assert "connect-src 'self'" in csp
        assert "frame-ancestors 'none'" in csp

        # Vendored/local font routes removed (CDN-first).
        for name in (
            "inter-latin-var.woff2",
            "vazirmatn-arabic-var.woff2",
            "jetbrains-mono-latin-var.woff2",
        ):
            assert client.get(f"/fonts/{name}").status_code == 404
        assert client.get("/composer/vendor/bootstrap.min.css").status_code == 404

    design_md = (ROOT / "DESIGN.md").read_text(encoding="utf-8")
    for font_name in ("Inter", "Vazirmatn", "JetBrains Mono"):
        assert font_name in design_md
    assert "Google Fonts v2 CDN" in design_md

    theme_css = (ROOT / "tools" / "prompt-composer" / "theme.css").read_text(
        encoding="utf-8"
    )
    assert "--gd-sans:" in theme_css
    assert "--gd-mono:" in theme_css
    assert "/fonts/" not in theme_css
    assert "@font-face" not in theme_css
    dark_block = theme_css.split('[data-bs-theme="dark"]', 1)[1].split(
        '[data-bs-theme="light"]', 1
    )[0]
    light_block = theme_css.split('[data-bs-theme="light"]', 1)[1].split("}", 1)[0]
    for block in (dark_block, light_block):
        assert "--bs-body-font-family: var(--gd-sans);" in block
        assert "--bs-font-monospace: var(--gd-mono);" in block

    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
    assert "--gd-font-mono" not in viewer_css
    assert "--gd-sans" in viewer_css
    assert "--gd-mono" in viewer_css
    assert "width: 260px" in viewer_css
    assert "2px solid transparent" in viewer_css
    assert "rgba(4, 7, 12, 0.72)" in viewer_css


def test_node_viewer_message_actions_sidebar_shortcuts_and_copy_failure():
    """RTL detection, message actions, sidebar/shortcuts, clipboard failure, and streaming direction (real Node VM)."""
    node = shutil.which("node")
    assert node, "node binary required"
    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");

    const elements = {};
    function makeEl(id) {
      const el = {
        id, tagName: String(id || "").toUpperCase(), dir: "", open: false,
        hidden: false, textContent: "", innerHTML: "", className: "", value: "",
        checked: false, disabled: false, style: {}, dataset: {}, children: [], attrs: {}, listeners: {},
        scrollTop: 0, scrollHeight: 100, clientHeight: 100, parentNode: null, isConnected: true,
        classList: {
          _set: new Set(),
          _sync() { if (this._owner) this._owner.className = Array.from(this._set).join(" "); },
          _seed() { if (this._owner && this._owner.className) { String(this._owner.className).split(/\s+/).filter(Boolean).forEach(x => this._set.add(x)); } },
          add(c) { this._seed(); this._set.add(c); this._sync(); },
          remove(c) { this._seed(); this._set.delete(c); this._sync(); },
          toggle(c, f) { if (f === undefined) { if (this._set.has(c)) { this._set.delete(c); this._sync(); return false; } this._set.add(c); this._sync(); return true; } if (f) this._set.add(c); else this._set.delete(c); this._sync(); return Boolean(f); },
          contains(c) { return this._set.has(c); }
        },
        setAttribute(k, v) { this.attrs[k] = String(v); if (k === "dir") this.dir = String(v); },
        getAttribute(k) { return this.attrs[k]; },
        removeAttribute(k) { delete this.attrs[k]; if (k === "dir") this.dir = ""; },
        appendChild(c) { c.parentNode = this; this.children.push(c); return c; },
        insertBefore(c, ref) { c.parentNode = this; const idx = this.children.indexOf(ref); if (idx >= 0) this.children.splice(idx, 0, c); else this.children.push(c); return c; },
        removeChild(c) { const idx = this.children.indexOf(c); if (idx >= 0) { this.children.splice(idx, 1); c.parentNode = null; } return c; },
        replaceChild(n, o) { const idx = this.children.indexOf(o); if (idx >= 0) { this.children[idx] = n; n.parentNode = this; o.parentNode = null; } return o; },
        replaceChildren(...items) { this.children = items.filter(Boolean); items.forEach(x => { if (x) x.parentNode = this; }); },
        addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
        focus() { this.focused = true; elements.__active = this; },
        blur() { this.focused = false; },
        select() {},
        contains(target) { if (target === this) return true; return this.children.some(c => c.contains && c.contains(target)); },
        querySelector(sel) { return this.querySelectorAll(sel)[0] || null; },
        querySelectorAll(sel) {
          const out = [];
          const q = [...this.children];
          while (q.length) {
            const cur = q.shift();
            const classes = (cur.className || "").split(/\s+/);
            if (sel === ".msg-meta" && classes.includes("msg-meta")) out.push(cur);
            if (sel === ".msg-meta-left" && classes.includes("msg-meta-left")) out.push(cur);
            if (sel === ".msg-body" && classes.includes("msg-body")) out.push(cur);
            if (sel === ".msg-actions" && classes.includes("msg-actions")) out.push(cur);
            if (sel === ".msg-time" && classes.includes("msg-time")) out.push(cur);
            if (sel === ".copy-response-btn" && classes.includes("copy-response-btn")) out.push(cur);
            if (sel === ".copy-all-btn" && classes.includes("copy-all-btn")) out.push(cur);
            if (sel === ".toggle-fences-btn" && classes.includes("toggle-fences-btn")) out.push(cur);
            if (sel === ".copy-prompt-btn" && classes.includes("copy-prompt-btn")) out.push(cur);
            if (sel === ".reuse-prompt-btn" && classes.includes("reuse-prompt-btn")) out.push(cur);
            if (sel === "details.fence-block" && cur.tagName === "DETAILS" && classes.includes("fence-block")) out.push(cur);
            if (sel.includes('data-role="thoughts"') && cur.dataset && cur.dataset.role === "thoughts") out.push(cur);
            if (sel.includes('data-role="status"') && cur.dataset && cur.dataset.role === "status") out.push(cur);
            if (sel === "article.msg-card[data-message-id]" && classes.includes("msg-card") && cur.dataset.messageId) out.push(cur);
            if (sel === ".mermaid-body" && classes.includes("mermaid-body")) out.push(cur);
            if (sel === "pre" && cur.tagName === "PRE") out.push(cur);
            if (sel === "pre.streaming-pre" && cur.tagName === "PRE" && (classes.includes("streaming-pre") || classes.includes("streaming-plain"))) out.push(cur);
            if (cur.children) q.push(...cur.children);
          }
          return out;
        },
        click() { (this.listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {} })); },
      };
      el.classList._owner = el;
      return el;
    }

    for (const id of [
      "login-view", "viewer-view", "login-form", "login-username", "login-password", "login-error",
      "inbox-sidebar", "sidebar-backdrop", "btn-sidebar-toggle", "active-chat-title",
      "session-search", "inbox-filters", "session-controls", "harness-select",
      "btn-new-chat", "btn-empty-new-chat", "config-controls", "toggle-thoughts",
      "conn-badge", "btn-theme-toggle", "btn-logout", "acp-meta-bar", "session-tabs",
      "btn-focus-mode", "btn-fullscreen-toggle", "focus-restore-bar", "btn-exit-focus", "btn-focus-fullscreen",
      "selection-comment-popover", "btn-selection-comment", "selection-comment-editor",
      "selection-comment-location", "selection-comment-quote", "selection-comment-input",
      "selection-comment-error", "btn-selection-comment-save", "btn-selection-comment-cancel",
      "review-comments-tray", "review-comments-count", "btn-clear-review-comments", "review-comments-list",
      "feed-viewport", "feed-loading", "feed-error", "feed-error-text", "btn-retry-load",
      "waiting-state", "load-older-bar", "btn-load-older", "load-older-status",
      "feed", "jump-latest", "composer-form", "voice-tray", "voice-rec-dot", "voice-status",
      "voice-timer", "voice-preview-audio", "voice-meta", "btn-voice-stop", "btn-voice-cancel",
      "btn-voice-delete", "btn-voice-send", "paste-chips", "media-file-input",
      "btn-attach-media", "btn-record-voice", "slash-menu", "chat-input", "composer-size",
      "btn-slash-cmds", "btn-send", "btn-cancel",
    ]) elements[id] = makeEl(id);
    elements["selection-comment-popover"].hidden = true;
    elements["selection-comment-editor"].hidden = true;
    elements["selection-comment-error"].hidden = true;
    elements["review-comments-tray"].hidden = true;
    elements["slash-menu"].hidden = true;

    const esList = [];
    class FakeEventSource {
      constructor(url) { this.url = url; this.readyState = 1; this.listeners = {}; esList.push(this); }
      addEventListener(n, fn) { (this.listeners[n] = this.listeners[n] || []).push(fn); }
      close() { this.readyState = 2; }
      emit(n, data) { (this.listeners[n] || []).forEach(fn => fn({ data: JSON.stringify(data) })); }
    }

    let docTheme = "dark";
    const storage = {};
    const copied = [];
    let failClipboard = false;
    const sessionStateResp = {
      session: { session_id: "s1", harness: "agy", title: "T1", updated_at: Date.now(), config_options: [], meta: {} },
      messages: [
        { message_id: "m1", role: "user", content: "Please refactor this prompt", thoughts: "", pastes: [], created_at: "2026-12-19T10:05:00Z" },
        { message_id: "m2", role: "assistant", content: "Hello world\n\n```python\nprint('hello')\n```\n\n```bash\necho hi\n```", thoughts: "", pastes: [], created_at: "2026-12-19T10:06:00Z" },
        { message_id: "m3", role: "assistant", content: "سلام دنیا", thoughts: "", pastes: [], created_at: "2026-12-19T10:07:00Z" },
      ],
      in_flight: false,
      pending: { reply: "", thoughts: "", status: "" },
    };

    const docListeners = {};
    const sandbox = {
      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date, setImmediate,
      encodeURIComponent, AbortController: class { constructor(){ this.signal={}; } abort(){} },
      EventSource: FakeEventSource,
      setTimeout: (fn, ms) => (typeof ms === "number" && ms >= 1000 ? 1 : setTimeout(fn, 0)), clearTimeout: (id) => clearTimeout(id), setInterval: () => 1, clearInterval: () => {},
      requestAnimationFrame: (fn) => setTimeout(fn, 0), cancelAnimationFrame: (id) => clearTimeout(id),
      localStorage: { getItem: k => Object.prototype.hasOwnProperty.call(storage, k) ? storage[k] : null, setItem: (k, v) => { storage[k] = String(v); }, removeItem: (k) => { delete storage[k]; } },
      matchMedia: () => ({ matches: false, addEventListener() {}, removeEventListener() {} }),
      addEventListener() {},
      navigator: { clipboard: { writeText: (t) => { if (failClipboard) return Promise.reject(new Error("denied")); copied.push(String(t)); return Promise.resolve(); } } },
      document: {
        hidden: false,
        documentElement: { setAttribute(k, v) { if (k === "data-bs-theme") docTheme = v; }, getAttribute(k) { return k === "data-bs-theme" ? docTheme : null; } },
        body: makeEl("body"),
        getElementById: id => elements[id] || null,
        createElement: tag => makeEl(tag),
        addEventListener(ev, fn) { (docListeners[ev] = docListeners[ev] || []).push(fn); },
        execCommand() { return false; },
      },
      mermaid: { initialize() {}, render() { return Promise.resolve({ svg: "<svg></svg>" }); } },
      fetch(url) {
        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: [sessionStateResp.session] })) });
        if (url.startsWith("/api/sessions/s1")) return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify(sessionStateResp)) });
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
    };
    sandbox.window = sandbox;
    sandbox.globalThis = sandbox;
    // Load the REAL markdown + segmenter modules, then viewer.js in the same VM context.
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/safe-markdown.js", "utf8"), sandbox);
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/segmenter.js", "utf8"), sandbox);
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);

    (async () => {
      for (let i = 0; i < 12; i++) await new Promise(r => setImmediate(r));

      const MD = sandbox.BrainViewerMarkdown;
      // --- Direction detection (fenced code / inline backticks / URLs ignored) ---
      assert.strictEqual(MD.detectTextDirection("سلام دنیا"), "rtl");
      assert.strictEqual(MD.detectTextDirection("Hello world"), "ltr");
      assert.strictEqual(MD.detectTextDirection("سلام\n```python\nprint('hello world foo bar baz qux')\n```"), "rtl");
      assert.strictEqual(MD.detectTextDirection("آدرس https://example.com/very/long/english/path و `identifier_one_two`"), "rtl");
      assert.strictEqual(MD.detectTextDirection("12345 !? 🚀"), "ltr");

      // --- Markdown renders RTL prose and isolates LTR code ---
      const rendered = MD.renderSafeMarkdown("سلام\n\n```js\nconst x = 1;\n```");
      assert(/<p dir="rtl">/.test(rendered), "expected RTL paragraph: " + rendered);
      assert(rendered.includes('<pre dir="ltr"><code dir="ltr">'), "expected LTR fence: " + rendered);

      // --- Sanitizer keeps valid dir and drops invalid values ---
      const sanitized = MD.sanitizeHtmlAllowlist('<p dir="evil">bad</p><p dir="rtl">سلام</p>');
      assert(!sanitized.includes('dir="evil"'), "invalid dir survived: " + sanitized);
      assert(sanitized.includes('dir="rtl"'), "valid dir dropped: " + sanitized);

      // --- Rendered DOM cards ---
      const cards = elements["feed"].querySelectorAll("article.msg-card[data-message-id]");
      assert(cards.length >= 3, "expected rendered message cards, got " + cards.length);
      const userCard = cards.find(c => c.dataset.messageId === "m1");
      const asstCard = cards.find(c => c.dataset.messageId === "m2");
      const rtlCard = cards.find(c => c.dataset.messageId === "m3");
      assert(userCard && asstCard && rtlCard, "missing user/assistant/rtl cards");

      const userTime = userCard.querySelector(".msg-time");
      const asstTime = asstCard.querySelector(".msg-time");
      assert(userTime && /\d{2}:\d{2}/.test(userTime.textContent), "user timestamp missing");
      assert(asstTime && /\d{2}:\d{2}/.test(asstTime.textContent), "assistant timestamp missing");

      // Assistant actions
      const copyResp = asstCard.querySelector(".copy-response-btn");
      const copyFences = asstCard.querySelector(".copy-all-btn");
      const toggleFences = asstCard.querySelector(".toggle-fences-btn");
      assert(copyResp, "copy response button missing");
      assert(copyFences, "copy fences button missing");
      assert(toggleFences, "toggle fences button missing");
      copyResp.click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(copied[copied.length - 1], sessionStateResp.messages[1].content);
      assert(elements["feed"].children.length > 0, "feed empty after copyResp");
      copyFences.click();
      await new Promise(r => setImmediate(r));
      assert(elements["feed"].children.length > 0, "feed empty after copyFences");
      assert(copied[copied.length - 1].includes("print('hello')"), "fences copy missing python body");
      assert(copied[copied.length - 1].includes("echo hi"), "fences copy missing bash body");
      const details = asstCard.querySelectorAll("details.fence-block");
      assert(details.length >= 2, "expected fenced blocks");
      assert(details.every(d => d.open === false), "fences should start collapsed");
      toggleFences.click();
      assert(details.every(d => d.open === true), "toggle should expand all fences");
      toggleFences.click();
      assert(details.every(d => d.open === false), "toggle should collapse all fences");
      assert(elements["feed"].children.length > 0, "feed empty after toggle");

      // User actions
      const copyPrompt = userCard.querySelector(".copy-prompt-btn");
      const reusePrompt = userCard.querySelector(".reuse-prompt-btn");
      assert(copyPrompt && reusePrompt, "user copy/reuse buttons missing");
      copyPrompt.click();
      await new Promise(r => setImmediate(r));
      assert.strictEqual(copied[copied.length - 1], sessionStateResp.messages[0].content);
      elements["chat-input"].value = "";
      reusePrompt.click();
      assert.strictEqual(elements["chat-input"].value, sessionStateResp.messages[0].content);
      assert(elements["feed"].children.length > 0, "feed empty after reuse");

      // Clipboard failure feedback: both clipboard and execCommand fail -> "Copy failed".
      failClipboard = true;
      assert.doesNotThrow(() => copyResp.click());
      for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r));
      assert.strictEqual(copyResp.textContent || (copyResp.children || []).map(c => c.textContent || "").join(""), "Copy failed", "got: " + copyResp.textContent);

      assert(elements["feed"].children.length > 0, "feed empty after clipboard");
      // Sidebar toggle persists
      elements["btn-sidebar-toggle"].click();
      assert.strictEqual(storage["bv_sidebar_collapsed"], "true");

      assert(elements["feed"].children.length > 0, "feed empty after clipboard/sidebar");
      // Alt+Shift+L theme toggle persists
      const keyFns = (docListeners["keydown"] || []);
      keyFns.forEach(fn => fn({ key: "L", altKey: true, shiftKey: true, ctrlKey: false, metaKey: false, target: { tagName: "BODY" }, preventDefault() {} }));
      assert.strictEqual(docTheme, "light");
      assert.strictEqual(storage["bv_theme"], "light");

      // Ctrl/Cmd+K focuses session search
      elements["session-search"].focused = false;
      keyFns.forEach(fn => fn({ key: "k", altKey: false, shiftKey: false, ctrlKey: true, metaKey: false, target: { tagName: "BODY" }, preventDefault() {} }));
      assert.strictEqual(elements["session-search"].focused, true);

      // Composer auto-RTL on input.
      elements["chat-input"].listeners["input"].forEach(fn => fn({}));
      elements["chat-input"].value = "سلام";
      elements["chat-input"].listeners["input"].forEach(fn => fn({}));
      assert.strictEqual(elements["chat-input"].dir, "rtl", "chat input should be RTL for Persian");
      elements["chat-input"].value = "Hello";
      elements["chat-input"].listeners["input"].forEach(fn => fn({}));
      assert.strictEqual(elements["chat-input"].dir, "ltr", "chat input should be LTR for English");

      // Streaming auto-RTL: the streaming pre gets dir BEFORE done arrives.
      const es = esList[esList.length - 1];
      assert(es, "expected EventSource instance");
      assert(elements["feed"].children.length > 0, "feed empty after ctrl+k");
      const _before = elements["feed"].children.length;
      es.emit("chunk", { session_id: "s1", text: "سلام دنیا" });
      const _after = elements["feed"].children.length;
      for (let i = 0; i < 8; i++) await new Promise(r => setTimeout(r, 0));
      const _later = elements["feed"].children.length;
      assert(_before > 0 && _after >= _before && _later >= _before, "feed lost cards before=" + _before + " after=" + _after + " later=" + _later);
      const streamCard = elements["feed"].children[elements["feed"].children.length - 1];
      const streamPre = streamCard.querySelector("pre");
      assert(streamPre, "streaming pre missing; feed=" + elements["feed"].children.map(c => c.className + "[" + (c.children || []).length + "]").join("|"));
      assert.strictEqual(streamPre.dir, "rtl", "streaming pre should be RTL before done");
      es.emit("done", { session_id: "s1", message: { message_id: "m4", role: "assistant", content: "Final response", created_at: "2026-12-19T10:08:00Z" } });
      for (let i = 0; i < 4; i++) await new Promise(r => setTimeout(r, 0));
      const finalCard = elements["feed"].children[elements["feed"].children.length - 1];
      assert(finalCard.querySelector(".copy-response-btn"), "finalized card missing copy-response-btn");
      console.log("VIEWER_ACTIONS_RTL_VM_OK");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run(
        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr + res.stdout
    assert "VIEWER_ACTIONS_RTL_VM_OK" in res.stdout, res.stderr + res.stdout


def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
    """Paste button and insert-only Golden Phrases menu matrix for the composer."""
    node = shutil.which("node")
    assert node, "node required"
    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
    assert "?v=21" in index_html
    assert 'id="btn-paste-clipboard"' in index_html
    assert 'id="btn-quick-phrases"' in index_html
    assert 'id="phrases-menu"' in index_html

    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");

    function makeEl(tag, id) {
      const classes = new Set();
      const listeners = {};
      const attrs = {};
      const el = {
        tagName: String(tag || "div").toUpperCase(),
        id: id || "",
        hidden: false,
        disabled: false,
        value: "",
        _text: "",
        innerHTML: "",
        innerHTMLWrites: 0,
        dir: "auto",
        scrollHeight: 48,
        selectionStart: 0,
        selectionEnd: 0,
        children: [],
        dataset: {},
        style: {},
        listeners,
        focused: false,
        classList: {
          add: c => classes.add(c),
          remove: c => classes.delete(c),
          toggle: (c, f) => (f === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (f ? classes.add(c) : classes.delete(c))),
          contains: c => classes.has(c),
        },
        get className() { return Array.from(classes).join(" "); },
        set className(v) { classes.clear(); String(v || "").split(/\s+/).filter(Boolean).forEach(c => classes.add(c)); },
        appendChild(c) { c.parentNode = el; el.children.push(c); return c; },
        replaceChildren(...nodes) { el._text = ""; el.children = []; nodes.forEach(n => el.appendChild(n)); },
        removeChild(c) { el.children = el.children.filter(x => x !== c); c.parentNode = null; return c; },
        addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
        setAttribute(k, v) {
          attrs[k] = String(v);
          if (k === "dir") el.dir = String(v);
          if (k === "aria-expanded") el.ariaExpanded = String(v);
        },
        getAttribute(k) { return attrs[k] == null ? null : attrs[k]; },
        removeAttribute(k) { delete attrs[k]; },
        querySelector(sel) { return el.querySelectorAll(sel)[0] || null; },
        querySelectorAll(sel) {
          const out = [];
          const walk = (node) => {
            (node.children || []).forEach(child => {
              if (sel.charAt(0) === "." && String(child.className).split(/\s+/).includes(sel.slice(1))) out.push(child);
              if (sel === String(child.tagName || "").toLowerCase()) out.push(child);
              walk(child);
            });
          };
          walk(el);
          return out;
        },
        contains(node) {
          if (node === el) return true;
          return (el.children || []).some(child => child === node || (child.contains && child.contains(node)));
        },
        closest() { return null; },
        focus() { el.focused = true; },
        click() { (listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {}, target: el })); },
        scrollIntoView() {},
      };
      Object.defineProperty(el, "innerHTML", {
        get() { return el._innerHTML || ""; },
        set(v) { el.innerHTMLWrites += 1; el._innerHTML = String(v); },
      });
      Object.defineProperty(el, "textContent", {
        get() {
          const childText = (el.children || []).map(child => String(child.textContent || "")).join("");
          if (el.children && el.children.length) return String(el._text || "") + childText;
          return String(el._text || "");
        },
        set(v) {
          el._text = String(v == null ? "" : v);
          el.children = [];
        },
      });
      return el;
    }

    const elements = {};
    [
      "login-view","viewer-view","login-form","login-username","login-password","login-error",
      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
      "btn-focus-mode","btn-fullscreen-toggle","focus-restore-bar","btn-exit-focus","btn-focus-fullscreen",
      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
      "waiting-state","load-older-bar","btn-load-older","load-older-status","feed","jump-latest",
      "composer-form","paste-chips","media-file-input","slash-menu","phrases-menu","chat-input",
      "composer-size","btn-attach-media","btn-record-voice","btn-slash-cmds","btn-paste-clipboard",
      "btn-quick-phrases","btn-send","btn-cancel","selection-comment-popover"
    ].forEach(id => { elements[id] = makeEl("div", id); });
    elements["paste-chips"].hidden = true;
    elements["slash-menu"].hidden = true;
    elements["phrases-menu"].hidden = true;
    elements["feed-error"].hidden = true;
    elements["btn-quick-phrases"].setAttribute("aria-expanded", "false");

    const storage = {};
    const promptPosts = [];
    const docListeners = {};
    let clipboardMode = "ok";
    let clipboardText = "";
    const sessions = [
      { session_id: "s1", harness: "agy", title: "One", updated_at: "2026-12-24T00:00:02Z", config_options: [], meta: {}, pinned: false, archived: false },
      { session_id: "s2", harness: "agy", title: "Two", updated_at: "2026-12-24T00:00:01Z", config_options: [], meta: {}, pinned: false, archived: false },
    ];

    const sandbox = {
      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date,
      TextEncoder, isFinite, encodeURIComponent,
      AbortController: class { constructor() { this.signal = {}; } abort() {} },
      EventSource: class { constructor() { this.readyState = 1; this.listeners = {}; } addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); } close() {} },
      setTimeout: () => 1,
      clearTimeout() {}, setInterval: () => 1, clearInterval() {},
      requestAnimationFrame: (fn) => { fn(); return 1; },
      localStorage: {
        getItem: k => (k in storage ? storage[k] : null),
        setItem: (k, v) => { storage[k] = String(v); },
        removeItem: k => { delete storage[k]; },
      },
      addEventListener() {},
      navigator: {
        clipboard: {
          readText() {
            if (clipboardMode === "denied") {
              const err = new Error("denied");
              err.name = "NotAllowedError";
              return Promise.reject(err);
            }
            if (clipboardMode === "missing") return undefined;
            return Promise.resolve(clipboardText);
          },
          writeText() { return Promise.resolve(); },
        },
      },
      document: {
        hidden: false,
        documentElement: { setAttribute() {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } } },
        body: makeEl("body"),
        getElementById: id => elements[id] || null,
        createElement: tag => makeEl(tag),
        createTextNode: t => ({ textContent: t, appendData() {} }),
        addEventListener(type, fn) { (docListeners[type] = docListeners[type] || []).push(fn); },
        querySelector() { return null; },
      },
      BrainViewerMarkdown: require("./brain-viewer/static/safe-markdown.js"),
      BrainViewerSegmenter: { segmentBrainOutput: c => [{ type: "markdown", raw: c }] },
      fetch(url, opts) {
        const method = (opts && opts.method) || "GET";
        if (String(url).includes("/prompt") && method === "POST") {
          promptPosts.push({ url, body: opts && opts.body });
          return Promise.resolve({ ok: true, status: 202, text: () => Promise.resolve(JSON.stringify({ user_message: { message_id: "u1" }, session: sessions[0] })) });
        }
        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions })) });
        if (url === "/api/logout") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
        if (String(url).startsWith("/api/sessions/")) {
          const sid = String(url).split("/")[3];
          const session = sessions.find(s => s.session_id === sid) || sessions[0];
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session, messages: [], commands: [{ name: "usage", description: "Quota", input_hint: "" }], has_more: false, oldest_seq: null, total_messages: 0 })) });
        }
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
    };
    sandbox.window = sandbox;
    sandbox.globalThis = sandbox;
    sandbox.window.localStorage = sandbox.localStorage;
    sandbox.window.BrainViewerMarkdown = sandbox.BrainViewerMarkdown;
    sandbox.window.addEventListener = sandbox.addEventListener;
    vm.createContext(sandbox);
    vm.runInContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox, { filename: "viewer.js" });

    const flush = async () => { for (let i = 0; i < 8; i++) await Promise.resolve(); };
    const input = elements["chat-input"];
    const pasteBtn = elements["btn-paste-clipboard"];
    const phrasesBtn = elements["btn-quick-phrases"];
    const menu = elements["phrases-menu"];
    const slash = elements["slash-menu"];

    function fireKey(key, target) {
      const evt = { key, preventDefault() { evt.prevented = true; }, stopPropagation() {}, target: target || input, shiftKey: false };
      if (key === "Escape") {
        (docListeners.keydown || []).forEach(fn => fn(evt));
        return evt;
      }
      (input.listeners.keydown || []).forEach(fn => fn(evt));
      return evt;
    }

    (async () => {
      await flush();
      await flush();
      for (let i = 0; i < 20 && !elements["session-tabs"].children.length; i++) await flush();

      // Happy: short paste inserts at the cursor and preserves surrounding text.
      input.value = "AA BB";
      input.selectionStart = 3;
      input.selectionEnd = 3;
      clipboardMode = "ok";
      clipboardText = "Hello world";
      pasteBtn.click();
      await flush();
      assert.strictEqual(input.value, "AA Hello worldBB");
      assert.strictEqual(input.dir, "ltr");
      assert.ok(storage["bv_draft:s1"], "draft saved after paste");
      assert.ok(input.focused, "composer focused after paste");
      assert.ok(String(pasteBtn.textContent || (pasteBtn.children || []).map(c => c.textContent || "").join("")).includes("Pasted"), pasteBtn.textContent);

      clipboardText = "سلام دنیا";
      input.value = "";
      input.selectionStart = 0;
      input.selectionEnd = 0;
      pasteBtn.click();
      await flush();
      assert.strictEqual(input.value, "سلام دنیا");
      assert.strictEqual(input.dir, "rtl");

      clipboardText = "A".repeat(4096);
      input.value = "keep";
      pasteBtn.click();
      await flush();
      assert.strictEqual(input.value, "keep");
      assert.strictEqual(elements["paste-chips"].hidden, false);
      assert.ok(elements["paste-chips"].children.some(c => String(c.textContent).includes("Pasted file")));
      assert.ok(storage["bv_draft:s1"].includes("Pasted file") || JSON.parse(storage["bv_draft:s1"]).pastes.length === 1);
      assert.ok(String(pasteBtn.textContent).includes("Attached"), pasteBtn.textContent);

      phrasesBtn.click();
      assert.strictEqual(menu.hidden, false);
      assert.strictEqual(phrasesBtn.getAttribute("aria-expanded"), "true");
      assert.strictEqual(menu.innerHTMLWrites, 0);
      menu.querySelectorAll(".phrase-item").forEach(button => {
        assert.strictEqual(button.children.length, 2, "phrase button must contain only head and preview");
        const literal = String(button.dataset.text || "");
        const preview = button.children[1];
        assert.strictEqual(String(preview.textContent), literal);
        const seen = String(button.textContent).split(literal).length - 1;
        const labelText = String(button.children[0].textContent || "");
        const allowed = (labelText.includes(literal) ? 1 : 0) + 1;
        assert.strictEqual(seen, allowed, "phrase literal must not be duplicated as raw button text: " + button.textContent);
      });
      const qa = menu.querySelectorAll(".phrase-item").find(b => String(b.textContent).includes("[QA Engineer], please perform adversarial testing."));
      assert.ok(qa, "QA phrase missing");
      input.value = "";
      qa.click();
      assert.strictEqual(input.value, "[QA Engineer], please perform adversarial testing.");
      assert.strictEqual(menu.hidden, true);
      assert.ok(JSON.parse(storage["bv_draft:s1"]).text.includes("[QA Engineer]"));

      phrasesBtn.click();
      fireKey("ArrowDown");
      fireKey("ArrowUp");
      fireKey("ArrowDown");
      const beforeEnter = input.value;
      fireKey("Enter");
      assert.notStrictEqual(input.value, beforeEnter);
      assert.strictEqual(menu.hidden, true);

      phrasesBtn.click();
      input.value = "";
      promptPosts.length = 0;
      function fireDocKey(key) {
        const evt = { key, preventDefault() { evt.prevented = true; }, stopPropagation() { evt.stopped = true; }, target: phrasesBtn, shiftKey: false };
        (docListeners.keydown || []).forEach(fn => fn(evt));
        return evt;
      }
      fireDocKey("ArrowDown");
      fireDocKey("ArrowUp");
      fireDocKey("ArrowDown");
      fireDocKey("Enter");
      assert.notStrictEqual(input.value, "");
      assert.strictEqual(menu.hidden, true);
      assert.strictEqual(promptPosts.length, 0, "document Enter must not POST");
      phrasesBtn.click();
      input.value = "";
      fireDocKey("Tab");
      assert.notStrictEqual(input.value, "");
      assert.strictEqual(promptPosts.length, 0);

      // Boundary: 4095 bytes inline, 4096 bytes chip, phrase append, multi-byte UTF-8.
      elements["paste-chips"].replaceChildren();
      elements["paste-chips"].hidden = true;
      clipboardText = "B".repeat(4095);
      input.value = "";
      input.selectionStart = 0;
      input.selectionEnd = 0;
      pasteBtn.click();
      await flush();
      assert.strictEqual(input.value.length, 4095);
      clipboardText = "C".repeat(4096);
      input.value = "stay";
      pasteBtn.click();
      await flush();
      assert.strictEqual(input.value, "stay");

      input.value = "Review note:";
      input.selectionStart = input.value.length;
      input.selectionEnd = input.value.length;
      phrasesBtn.click();
      const approve = menu.querySelectorAll(".phrase-item").find(b => b.textContent.includes("Approved for closure") || b.dataset.phrase === "Approved for closure");
      // dataset may live on the item; fall back to label text.
      const closure = menu.querySelectorAll(".phrase-item").find(b => String(b.textContent).includes("Approve closure") || String(b.textContent).includes("Approved for closure"));
      assert.ok(closure, "closure phrase missing");
      closure.click();
      assert.ok(input.value.startsWith("Review note:"));
      assert.ok(input.value.includes("Approved for closure"));
      assert.notStrictEqual(input.value, "Approved for closure");

      const persian = "س".repeat(2048);
      assert.ok(persian.length < 4096);
      assert.ok(Buffer.byteLength(persian, "utf8") >= 4096);
      clipboardText = persian;
      input.value = "";
      pasteBtn.click();
      await flush();
      assert.strictEqual(input.value, "");
      assert.strictEqual(elements["paste-chips"].hidden, false);

      // Negative: approval phrases insert only and never POST.
      promptPosts.length = 0;
      for (const literal of ["Approved", "Approved for closure", "Close task"]) {
        phrasesBtn.click();
        const items = menu.querySelectorAll(".phrase-item");
        const idx = items.findIndex(b => String(b.dataset.text || b.textContent).includes(literal) || String(b.textContent).includes(literal));
        assert.ok(idx >= 0, "missing phrase " + literal);
        input.value = "";
        items[idx].click();
        assert.strictEqual(input.value, literal);
        phrasesBtn.click();
        input.value = "";
        // Move highlight onto the approval phrase, then Enter inserts without sending.
        for (let step = 0; step < idx; step++) fireKey("ArrowDown");
        fireKey("Enter");
        assert.strictEqual(input.value, literal);
      }
      assert.strictEqual(promptPosts.length, 0, "approval phrases must not POST");

      clipboardText = "";
      elements["feed-error"].hidden = true;
      const chipCount = elements["paste-chips"].children.length;
      pasteBtn.click();
      await flush();
      assert.ok(String(pasteBtn.textContent).includes("Empty") || String(elements["composer-size"].textContent).includes("Empty"));
      assert.strictEqual(elements["paste-chips"].children.length, chipCount);
      assert.strictEqual(elements["feed-error"].hidden, true);

      clipboardMode = "denied";
      input.focused = false;
      pasteBtn.click();
      await flush();
      assert.strictEqual(elements["feed-error"].hidden, false);
      assert.ok(String(elements["feed-error-text"].textContent).includes("Ctrl+V"));
      assert.ok(input.focused);

      const savedNav = sandbox.navigator.clipboard;
      sandbox.navigator.clipboard = {};
      pasteBtn.click();
      await flush();
      assert.ok(String(elements["feed-error-text"].textContent).includes("Ctrl+V"));
      sandbox.navigator.clipboard = savedNav;
      clipboardMode = "ok";

      phrasesBtn.click();
      slash.hidden = false;
      elements["viewer-view"].classList.add("sidebar-open");
      fireKey("Escape");
      assert.strictEqual(menu.hidden, true);
      assert.strictEqual(slash.hidden, false);
      fireKey("Escape");
      assert.strictEqual(slash.hidden, true);

      phrasesBtn.click();
      assert.strictEqual(menu.hidden, false);
      (docListeners.click || []).forEach(fn => fn({ target: elements["feed"] }));
      assert.strictEqual(menu.hidden, true);

      // Concurrency: menus are mutually exclusive; session switch and logout close phrases.
      slash.hidden = false;
      phrasesBtn.click();
      assert.strictEqual(menu.hidden, false);
      assert.strictEqual(slash.hidden, true);
      input.value = "/";
      (input.listeners.input || []).forEach(fn => fn({}));
      assert.strictEqual(slash.hidden, false);
      assert.strictEqual(menu.hidden, true);

      phrasesBtn.click();
      const tabButtons = elements["session-tabs"].querySelectorAll(".session-tab-btn");
      assert.ok(tabButtons.length >= 2, "session tabs missing");
      tabButtons[1].click();
      await flush();
      assert.strictEqual(menu.hidden, true);
      assert.strictEqual(phrasesBtn.getAttribute("aria-expanded"), "false");

      const tabsAfterSwitch = elements["session-tabs"].querySelectorAll(".session-tab-btn");
      tabsAfterSwitch[0].click();
      await flush();
      let resolveClip = null;
      const savedRead = sandbox.navigator.clipboard.readText;
      sandbox.navigator.clipboard.readText = () => new Promise(resolve => { resolveClip = resolve; });
      input.value = "s1-keep";
      pasteBtn.click();
      await flush();
      tabsAfterSwitch[1].click();
      await flush();
      input.value = "s2-keep";
      elements["paste-chips"].replaceChildren();
      elements["paste-chips"].hidden = true;
      assert.ok(resolveClip, "clipboard promise was not started");
      resolveClip("SHOULD NOT LAND ON S2");
      await flush();
      assert.strictEqual(input.value, "s2-keep");
      assert.strictEqual(elements["paste-chips"].children.length, 0);
      sandbox.navigator.clipboard.readText = savedRead;

      phrasesBtn.click();
      elements["btn-logout"].click();
      await flush();
      assert.strictEqual(menu.hidden, true);
      assert.strictEqual(phrasesBtn.getAttribute("aria-expanded"), "false");

      console.log("VIEWER_PASTE_PHRASES_VM_OK");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run(
        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr + res.stdout
    assert "VIEWER_PASTE_PHRASES_VM_OK" in res.stdout, res.stderr + res.stdout


def test_sw_js_route_and_csp_worker_src(tmp_path):
    """Brain Chat serves a zero-cache /sw.js and allows same-origin workers."""
    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        resp = client.get("/sw.js")
        assert resp.status_code == 200
        assert "javascript" in resp.headers.get("content-type", "")
        assert resp.headers.get("cache-control") == "no-cache"
        assert resp.headers.get("service-worker-allowed") == "/"
        body = resp.text
        assert "notificationclick" in body
        assert "addEventListener(\"fetch\"" not in body
        assert "addEventListener('fetch'" not in body
        csp = resp.headers.get("content-security-policy", "")
        assert "worker-src 'self'" in csp


def test_node_viewer_js_notifications_and_session_scroll_settle() -> None:
    """Notification popover, SSE alerts, and content-visibility scroll settle matrix."""
    node = shutil.which("node")
    assert node, "node required"
    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");
    process.on("unhandledRejection", (e) => { throw e; });

    function makeEl(tag, id) {
      const listeners = {};
      const attrs = {};
      const el = {
        tagName: String(tag || "div").toUpperCase(),
        id: id || "",
        hidden: false,
        disabled: false,
        checked: false,
        value: "",
        _text: "",
        children: [],
        dataset: {},
        style: {},
        listeners,
        scrollTop: 0,
        scrollHeight: 0,
        clientHeight: 600,
        classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
        appendChild(c) { c.parentNode = el; el.children.push(c); return c; },
        replaceChildren(...nodes) { el.children = []; nodes.forEach(n => el.appendChild(n)); },
        removeChild(c) { el.children = el.children.filter(x => x !== c); return c; },
        addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
        setAttribute(k, v) { attrs[k] = String(v); },
        getAttribute(k) { return attrs[k] == null ? null : attrs[k]; },
        removeAttribute(k) { delete attrs[k]; },
        querySelector() { return null; },
        querySelectorAll() { return []; },
        contains() { return false; },
        closest() { return null; },
        focus() {},
        click() { (listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {}, target: el })); },
        dispatch(ev, extra) { (listeners[ev] || []).forEach(fn => fn(Object.assign({ preventDefault() {}, stopPropagation() {}, target: el }, extra || {}))); },
        scrollIntoView() {},
      };
      Object.defineProperty(el, "textContent", {
        get() { return el._text; },
        set(v) { el._text = String(v == null ? "" : v); },
      });
      Object.defineProperty(el, "innerHTML", {
        get() { return ""; },
        set() { el.innerHTMLWrites = (el.innerHTMLWrites || 0) + 1; },
      });
      return el;
    }

    const elements = {};
    [
      "login-view","viewer-view","login-form","login-username","login-password","login-error",
      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
      "btn-focus-mode","btn-fullscreen-toggle","focus-restore-bar","btn-exit-focus","btn-focus-fullscreen",
      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
      "waiting-state","load-older-bar","btn-load-older","load-older-status","feed","jump-latest",
      "composer-form","paste-chips","media-file-input","slash-menu","phrases-menu","chat-input",
      "composer-size","btn-attach-media","btn-record-voice","btn-slash-cmds","btn-paste-clipboard",
      "btn-quick-phrases","btn-send","btn-cancel","selection-comment-popover",
      "btn-notify-settings","notify-popover","notify-permission-status","btn-notify-permission",
      "toggle-notify-enabled","toggle-notify-unfocused","toggle-notify-sound","toggle-notify-preview",
      "btn-notify-test"
    ].forEach(id => { elements[id] = makeEl("div", id); });
    elements["notify-popover"].hidden = true;
    elements["jump-latest"].hidden = true;
    elements["phrases-menu"].hidden = true;
    elements["slash-menu"].hidden = true;
    elements["btn-notify-settings"].setAttribute("aria-expanded", "false");
    elements["toggle-notify-enabled"].checked = false;
    elements["toggle-notify-unfocused"].checked = true;
    elements["toggle-notify-preview"].checked = false;
    elements["toggle-notify-sound"].checked = false;

    const feed = elements["feed-viewport"];
    let height = 1800;
    Object.defineProperty(feed, "scrollHeight", { get() { return height; }, configurable: true });
    feed.clientHeight = 600;

    const storage = {};
    const fetches = [];
    const notes = [];
    const permissionCalls = [];
    const rafQueue = [];
    const observers = [];
    const timed = [];
    let fontsResolve = null;
    const fontsReady = new Promise(resolve => { fontsResolve = resolve; });
    const esInstances = [];
    let notifyReg = null;

    function Notification(title, opts) { notes.push({ title, body: opts && opts.body }); }
    Notification.permission = "granted";
    Notification.requestPermission = function () {
      permissionCalls.push(1);
      Notification.permission = "granted";
      return Promise.resolve("granted");
    };

    const sessions = [
      { session_id: "s1", harness: "agy", title: "One", updated_at: "2026-12-24T00:00:02Z", config_options: [], meta: {}, pinned: false, archived: false },
      { session_id: "s2", harness: "agy", title: "Two", updated_at: "2026-12-24T00:00:01Z", config_options: [], meta: {}, pinned: false, archived: false },
    ];

    const sandbox = {
      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date,
      TextEncoder, isFinite, encodeURIComponent,
      AbortController: class { constructor() { this.signal = {}; } abort() {} },
      EventSource: class {
        constructor() { this.readyState = 1; this.listeners = {}; esInstances.push(this); }
        addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); }
        close() {}
      },
      setTimeout: (fn, ms) => {
        if (typeof fn === "function" && Number(ms) >= 800) {
          timed.push({ fn, ms: Number(ms) });
          return timed.length;
        }
        if (typeof fn === "function") fn();
        return 1;
      },
      clearTimeout(id) {
        if (timed[id - 1]) timed[id - 1].fn = null;
      },
      setInterval: () => 1,
      clearInterval() {},
      requestAnimationFrame: (fn) => { rafQueue.push(fn); return rafQueue.length; },
      cancelAnimationFrame() {},
      ResizeObserver: class {
        constructor(cb) { this.cb = cb; observers.push(this); }
        observe() {}
        disconnect() { this.dead = true; }
      },
      Notification,
      localStorage: {
        getItem: k => (k in storage ? storage[k] : null),
        setItem: (k, v) => { storage[k] = String(v); },
        removeItem: k => { delete storage[k]; },
      },
      addEventListener() {},
      navigator: { serviceWorker: { register() { notifyReg = { showNotification(title, opts) { notes.push({ title, body: opts && opts.body, via: "sw" }); return Promise.resolve(); } }; return Promise.resolve(notifyReg); } } },
      document: {
        hidden: true,
        visibilityState: "hidden",
        title: "Brain ACP Chat",
        fonts: { ready: fontsReady },
        documentElement: { setAttribute() {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } } },
        body: makeEl("body"),
        getElementById: id => elements[id] || null,
        createElement: tag => makeEl(tag),
        createTextNode: t => ({ textContent: t, appendData() {} }),
        addEventListener(type, fn) { (docListeners[type] = docListeners[type] || []).push(fn); },
        querySelector() { return null; },
        hasFocus() { return !this.hidden; },
      },
      BrainViewerMarkdown: require("./brain-viewer/static/safe-markdown.js"),
      BrainViewerSegmenter: { segmentBrainOutput: c => [{ type: "markdown", raw: c }] },
      fetch(url, opts) {
        fetches.push(String(url));
        const method = (opts && opts.method) || "GET";
        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions })) });
        if (url === "/api/logout") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
        if (String(url).startsWith("/api/sessions/")) {
          const sid = String(url).split("/")[3].split("?")[0];
          const session = sessions.find(s => s.session_id === sid) || sessions[0];
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({
            session, messages: [{ message_id: "m1", role: "assistant", content: "hello", seq: 21 }],
            commands: [], has_more: true, oldest_seq: 21, total_messages: 40
          })) });
        }
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
    };
    const docListeners = {};
    sandbox.window = sandbox;
    sandbox.globalThis = sandbox;
    sandbox.window.localStorage = sandbox.localStorage;
    sandbox.window.Notification = Notification;
    sandbox.window.addEventListener = function (type, fn) { (winListeners[type] = winListeners[type] || []).push(fn); };
    const winListeners = {};
    vm.createContext(sandbox);
    vm.runInContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox, { filename: "viewer.js" });

    const flush = async () => { for (let i = 0; i < 12; i++) await Promise.resolve(); };
    function drainRaf() {
      const q = rafQueue.splice(0);
      q.forEach(fn => fn());
    }
    function emitSse(name, data) {
      const es = esInstances[esInstances.length - 1];
      assert(es, "sse missing");
      (es.listeners[name] || []).forEach(fn => fn({ data: JSON.stringify(data) }));
    }

    (async () => {
      await flush();
      await flush();
      assert.strictEqual(permissionCalls.length, 0, "permission must not be requested on load");

      const btn = elements["btn-notify-settings"];
      const pop = elements["notify-popover"];
      btn.click();
      assert.strictEqual(pop.hidden, false);
      assert.strictEqual(btn.getAttribute("aria-expanded"), "true");
      elements["btn-notify-permission"].click();
      await flush();
      assert.strictEqual(permissionCalls.length, 1);

      elements["toggle-notify-enabled"].checked = true;
      elements["toggle-notify-enabled"].dispatch("change");
      elements["toggle-notify-unfocused"].checked = true;
      sandbox.document.hidden = true;

      const before = notes.length;
      emitSse("done", { session_id: "s1", stop_reason: "end", message: { message_id: "m2", role: "assistant", content: "A".repeat(200), seq: 22 } });
      await flush();
      assert.ok(notes.length > before, "hidden done should notify");
      assert.strictEqual(notes[notes.length - 1].body, "Reply ready");
      assert.ok(String(sandbox.document.title).indexOf("(1)") === 0);
      assert.ok(String(sandbox.document.title).indexOf("Brain ACP Chat") !== -1);

      storage["bv_notify_preview"] = "1";
      elements["toggle-notify-preview"].checked = true;
      elements["toggle-notify-preview"].dispatch("change");
      emitSse("done", { session_id: "s1", stop_reason: "end", message: { message_id: "m3", role: "assistant", content: "snippet body", seq: 23 } });
      await flush();
      assert.ok(notes[notes.length - 1].body.length <= 120);
      assert.ok(notes[notes.length - 1].body.indexOf("snippet") !== -1);

      const cancelledBefore = notes.length;
      emitSse("done", { session_id: "s1", stop_reason: "cancelled", message: { message_id: "m4", role: "assistant", content: "nope", seq: 24 } });
      await flush();
      assert.strictEqual(notes.length, cancelledBefore);

      sandbox.document.hidden = false;
      sandbox.document.visibilityState = "visible";
      const focusedBefore = notes.length;
      emitSse("done", { session_id: "s1", stop_reason: "end", message: { message_id: "m5", role: "assistant", content: "focused", seq: 25 } });
      await flush();
      assert.strictEqual(notes.length, focusedBefore);

      (winListeners.focus || []).forEach(fn => fn());
      (docListeners.visibilitychange || []).forEach(fn => fn());
      assert.strictEqual(sandbox.document.title, "Brain ACP Chat");

      sandbox.document.hidden = true;
      height = 4000;
      feed.scrollTop = 3400;
      emitSse("turn_error", { session_id: "s1", error: "boom" });
      await flush();
      assert.ok(notes.some(n => /error|failed|boom/i.test(String(n.title) + String(n.body))));
      assert.strictEqual(feed.scrollTop, 4000);

      elements["phrases-menu"].hidden = false;
      pop.hidden = false;
      (docListeners.keydown || []).forEach(fn => fn({ key: "Escape", preventDefault() {}, stopPropagation() {}, target: elements["chat-input"] }));
      assert.strictEqual(pop.hidden, true, "Escape closes notify popover first");
      assert.strictEqual(elements["phrases-menu"].hidden, false);

      pop.hidden = false;
      sandbox.document.title = "(2) Brain ACP Chat";
      elements["btn-logout"].click();
      await flush();
      assert.strictEqual(pop.hidden, true);
      assert.strictEqual(sandbox.document.title, "Brain ACP Chat");
      assert.strictEqual(pop.innerHTMLWrites || 0, 0);

      // Logout clears the inbox, so sign back in and select a session before settle.
      elements["login-username"].value = "admin";
      elements["login-password"].value = "secret";
      elements["login-form"].dispatch("submit");
      await flush();
      await flush();
      height = 1800;
      feed.scrollTop = 0;
      const tab = elements["session-tabs"].children[0];
      const rowBtn = tab && tab.children && tab.children[0] && tab.children[0].children
        ? tab.children[0].children[0]
        : tab;
      assert(rowBtn && rowBtn.click, "session row missing after re-login");
      rowBtn.click();
      await flush();
      await flush();
      height = 3600;
      observers.filter(o => !o.dead).forEach(o => o.cb());
      drainRaf();
      height = 5400;
      observers.filter(o => !o.dead).forEach(o => o.cb());
      drainRaf();
      await flush();
      assert.strictEqual(feed.scrollTop, 5400, "settle must reach the true bottom, not the estimate");
      assert.strictEqual(elements["jump-latest"].hidden, true);
      assert.ok(!fetches.some(u => u.indexOf("before_seq=") !== -1), "settle must not load older messages");

      height = 5600;
      fontsResolve();
      await flush();
      observers.filter(o => !o.dead).forEach(o => o.cb());
      drainRaf();
      assert.strictEqual(feed.scrollTop, 5600);

      // User intent cancels settle.
      feed.dispatch("wheel");
      const held = feed.scrollTop;
      height = 7000;
      observers.filter(o => !o.dead).forEach(o => o.cb());
      drainRaf();
      assert.notStrictEqual(feed.scrollTop, 7000);

      height = 1800;
      feed.scrollTop = 0;
      rowBtn.click();
      await flush();
      await flush();
      for (let i = 0; i < 6; i++) drainRaf();
      assert.strictEqual(rafQueue.length, 0, "stable frames must stop rAF");
      const liveObs = observers.filter(o => !o.dead).slice(-1)[0];
      assert.ok(liveObs, "session observer must stay alive after rAF stops");
      height = 5400;
      liveObs.cb();
      assert.strictEqual(feed.scrollTop, 5400, "late ResizeObserver growth must still re-pin");
      assert.strictEqual(elements["jump-latest"].hidden, true);

      pop.hidden = false;
      const staleObs = liveObs;
      const tabs = elements["session-tabs"].children;
      const second = tabs[1] && tabs[1].children && tabs[1].children[0] && tabs[1].children[0].children
        ? tabs[1].children[0].children[0]
        : tabs[1];
      assert(second && second.click, "second session row missing");
      second.click();
      await flush();
      await flush();
      assert.strictEqual(pop.hidden, true, "selectSession closes notify popover");
      assert.strictEqual(staleObs.dead, true, "previous session observer must be dead");
      const s2Top = feed.scrollTop;
      height = 9000;
      staleObs.cb();
      assert.strictEqual(feed.scrollTop, s2Top, "stale observer must not move the new session");

      const swCallsBeforeDenied = notes.filter(n => n.via === "sw").length;
      Notification.permission = "denied";
      sandbox.document.hidden = true;
      emitSse("done", { session_id: "s2", stop_reason: "end", message: { message_id: "m9", role: "assistant", content: "denied", seq: 30 } });
      await flush();
      elements["btn-notify-test"].click();
      await flush();
      assert.strictEqual(notes.filter(n => n.via === "sw").length, swCallsBeforeDenied, "denied permission must not call showNotification");
      assert.strictEqual(elements["notify-permission-status"].textContent, "Grant browser permission first");

      Notification.permission = "granted";
      assert.ok(notifyReg, "service worker registration missing");
      notifyReg.showNotification = function () { return Promise.reject(new Error("sw rejected")); };
      elements["btn-notify-test"].click();
      await flush();
      await flush();

      console.log("VIEWER_NOTIFY_SCROLL_OK");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run(
        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr + res.stdout
    assert "VIEWER_NOTIFY_SCROLL_OK" in res.stdout, res.stderr + res.stdout


def test_node_viewer_js_multi_voice_drafts_download_and_font_scale() -> None:
    """4-category Node VM matrix for multi-voice drafts (up to 4), Download, IDB hydration race, and bv_font_scale_v1."""
    node = shutil.which("node")
    assert node, "node required"
    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
    assert 'id="voice-clips-list"' in index_html
    assert 'id="btn-voice-download"' in index_html
    assert 'id="btn-voice-add"' in index_html
    assert 'id="voice-count-badge"' in index_html
    assert 'id="btn-font-dec"' in index_html
    assert 'id="btn-font-reset"' in index_html
    assert 'id="btn-font-inc"' in index_html
    assert 'id="bv-a11y-status"' in index_html
    assert "--bv-font-scale" in viewer_css
    assert "--bv-text-base" in viewer_css

    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");

    function makeEl(tag, id) {
      const attrs = {};
      const listeners = {};
      const cls = new Set();
      const children = [];
      const styleMap = {};
      const el = {
        tagName: (tag || "DIV").toUpperCase(),
        id: id || "",
        hidden: false,
        disabled: false,
        checked: false,
        value: "",
        src: "",
        href: "",
        download: "",
        rel: "",
        textContent: "",
        dataset: {},
        children,
        parentNode: null,
        style: {
          setProperty(k, v) { styleMap[k] = v; },
          getPropertyValue(k) { return styleMap[k] || ""; },
          display: "",
        },
        classList: {
          add(...n) { n.forEach(x => cls.add(x)); },
          remove(...n) { n.forEach(x => cls.delete(x)); },
          contains(x) { return cls.has(x); },
          toggle(x, force) {
            if (force === undefined) { if (cls.has(x)) cls.delete(x); else cls.add(x); return cls.has(x); }
            if (force) cls.add(x); else cls.delete(x); return Boolean(force);
          },
        },
        setAttribute(k, v) { attrs[k] = String(v); },
        getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
        removeAttribute(k) { delete attrs[k]; if (k === "src") el.src = ""; },
        appendChild(c) { c.parentNode = el; children.push(c); return c; },
        removeChild(c) { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); c.parentNode = null; },
        replaceChildren(...items) {
          children.forEach(c => { c.parentNode = null; });
          children.length = 0;
          items.forEach(c => { if (c) { c.parentNode = el; children.push(c); } });
        },
        addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
        click() {
          if (el.disabled) return;
          if (el.tagName === "A" && el.download) downloads.push({ href: el.href, download: el.download });
          (listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {} }));
        },
        dispatchEvent(ev) {
          const type = ev && ev.type ? ev.type : "";
          (listeners[type] || []).forEach(fn => fn(ev || { preventDefault() {}, stopPropagation() {} }));
        },
        pause() { pauseCalls += 1; },
        focus() {},
        contains() { return false; },
        querySelector() { return null; },
        querySelectorAll() { return []; },
        getBoundingClientRect() { return { top: 0, bottom: 0, left: 0, right: 0, width: 0, height: 0 }; },
      };
      return el;
    }

    const downloads = [];
    const elements = {};
    const ids = [
      "login-view", "viewer-view", "login-form", "login-username", "login-password", "login-error",
      "inbox-sidebar", "sidebar-backdrop", "btn-sidebar-toggle", "active-chat-title", "session-search",
      "inbox-filters", "harness-select", "btn-new-chat", "btn-empty-new-chat", "session-controls",
      "config-controls", "toggle-thoughts", "conn-badge", "btn-focus-mode", "btn-fullscreen-toggle",
      "btn-exit-focus", "btn-focus-fullscreen", "focus-restore-bar", "btn-theme-toggle", "btn-logout",
      "btn-font-dec", "btn-font-reset", "btn-font-inc", "bv-a11y-status",
      "btn-notify-settings", "notify-popover", "notify-permission-status", "btn-notify-permission",
      "toggle-notify-enabled", "toggle-notify-unfocused", "toggle-notify-sound", "toggle-notify-preview",
      "btn-notify-test", "acp-meta-bar", "session-tabs", "feed-viewport", "feed-loading", "feed-error",
      "feed-error-text", "btn-retry-load", "waiting-state", "load-older-bar", "btn-load-older",
      "load-older-status", "feed", "jump-latest", "composer-form", "voice-tray", "voice-rec-dot",
      "voice-status", "voice-timer", "voice-preview-audio", "voice-meta", "voice-clips-list",
      "btn-voice-add", "btn-voice-download", "voice-count-badge", "btn-voice-stop", "btn-voice-cancel",
      "btn-voice-delete", "btn-voice-send", "paste-chips", "media-file-input", "btn-attach-media",
      "btn-record-voice", "slash-menu", "phrases-menu", "btn-paste-clipboard", "btn-quick-phrases",
      "chat-input", "composer-size", "btn-slash-cmds", "btn-send", "btn-cancel",
    ];
    ids.forEach(id => { elements[id] = makeEl("DIV", id); });
    elements["voice-tray"].hidden = true;
    elements["voice-clips-list"].hidden = true;
    elements["btn-voice-download"].hidden = true;
    elements["btn-voice-add"].hidden = true;
    elements["voice-count-badge"].hidden = true;
    elements["btn-record-voice"].hidden = true;

    const storage = { bv_font_scale_v1: "not-a-number" };
    const createdUrls = [];
    const revokedUrls = [];
    const promptBodies = [];
    let nextPromptFail503 = false;
    let holdPromptResolve = null;
    let trackStops = 0;
    let pauseCalls = 0;

    class FakeBlob {
      constructor(parts, opts) {
        this.parts = parts || [];
        this.type = (opts && opts.type) || "";
        this.size = this.parts.reduce((acc, p) => acc + (p && p.size ? p.size : 1024), 0) || 1024;
      }
    }
    class FakeMediaRecorder {
      constructor(stream, opts) {
        this.stream = stream;
        this.mimeType = (opts && opts.mimeType) || "audio/webm;codecs=opus";
        this.state = "inactive";
      }
      start() { this.state = "recording"; }
      stop() {
        this.state = "inactive";
        if (this.ondataavailable) this.ondataavailable({ data: new FakeBlob([{ size: 1024 }], { type: this.mimeType }) });
        if (this.onstop) this.onstop();
      }
    }
    FakeMediaRecorder.isTypeSupported = m => m === "audio/webm;codecs=opus";

    class FakeFileReader {
      readAsDataURL(file) {
        setImmediate(() => {
          const isImg = file && typeof file.type === "string" && file.type.startsWith("image/");
          this.result = isImg
            ? "data:image/png;base64,iVBORw0KGgo="
            : "data:audio/webm;codecs=opus;base64,QUJDRA==";
          if (this.onload) this.onload();
        });
      }
    }

    // Async controllable fake IndexedDB with delayed read for race testing.
    const idbData = new Map();
    let holdIdbGetAll = null;
    const fakeIdb = {
      open() {
        const req = {};
        setImmediate(() => {
          req.result = {
            objectStoreNames: { contains: () => true },
            transaction() {
              return {
                objectStore() {
                  return {
                    getAll() {
                      const r = {};
                      const finish = () => { r.result = Array.from(idbData.values()); if (r.onsuccess) r.onsuccess(); };
                      if (holdIdbGetAll) {
                        const fn = holdIdbGetAll;
                        holdIdbGetAll = null;
                        fn(finish);
                      } else {
                        setImmediate(finish);
                      }
                      return r;
                    },
                    put(rec) { idbData.set(rec.id, rec); const r = {}; setImmediate(() => { if (r.onsuccess) r.onsuccess(); }); return r; },
                    delete(k) { idbData.delete(k); const r = {}; setImmediate(() => { if (r.onsuccess) r.onsuccess(); }); return r; },
                    clear() { idbData.clear(); const r = {}; setImmediate(() => { if (r.onsuccess) r.onsuccess(); }); return r; },
                  };
                },
              };
            },
          };
          if (req.onsuccess) req.onsuccess();
        });
        return req;
      },
    };

    const sessionsData = [
      { session_id: "s1", harness: "gemini", title: "Session 1", pinned: 0, archived: 0, config_options: [], meta: { prompt_capabilities: { image: true, audio: true } } },
      { session_id: "s2", harness: "gemini", title: "Session 2", pinned: 0, archived: 0, config_options: [], meta: { prompt_capabilities: { image: true, audio: true } } },
    ];
    const docRoot = makeEl("HTML", "");
    const sandbox = {
      console,
      Promise,
      Set,
      Map,
      Array,
      Object,
      JSON,
      Math,
      Number,
      String,
      Boolean,
      RegExp,
      Error,
      Date,
      URL: {
        createObjectURL: () => { const u = "blob:http://127.0.0.1:8110/mv-" + createdUrls.length; createdUrls.push(u); return u; },
        revokeObjectURL: u => { revokedUrls.push(u); },
      },
      Blob: FakeBlob,
      MediaRecorder: FakeMediaRecorder,
      FileReader: FakeFileReader,
      AbortController: class { constructor() { this.signal = {}; } abort() {} },
      EventSource: class { constructor() {} addEventListener() {} close() {} },
      navigator: {
        mediaDevices: {
          getUserMedia: () => Promise.resolve({ getTracks: () => [{ stop: () => { trackStops += 1; } }] }),
        },
      },
      document: {
        documentElement: docRoot,
        body: makeEl("BODY", ""),
        head: makeEl("HEAD", ""),
        visibilityState: "visible",
        hidden: false,
        getElementById: id => elements[id] || null,
        createElement: tag => makeEl(tag, ""),
        querySelectorAll: () => [],
        querySelector: () => null,
        addEventListener: () => {},
      },
      window: {
        localStorage: {
          getItem: k => Object.prototype.hasOwnProperty.call(storage, k) ? storage[k] : null,
          setItem: (k, v) => { storage[k] = String(v); },
          removeItem: k => { delete storage[k]; },
        },
        indexedDB: fakeIdb,
        isSecureContext: true,
        addEventListener: () => {},
        matchMedia: () => ({ matches: false, addEventListener: () => {} }),
        scrollTo: () => {},
        innerWidth: 1280,
        innerHeight: 800,
      },
      fetch: (url, opts) => {
        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve('{"authenticated":true,"username":"admin"}') });
        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve('{"harnesses":[{"id":"gemini","label":"Gemini","available":true}]}') });
        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions: sessionsData })) });
        if (url === "/api/sessions/s1" || url === "/api/sessions/s2") {
          const sid = url.endsWith("s1") ? "s1" : "s2";
          const sess = sessionsData.find(s => s.session_id === sid);
          return Promise.resolve({
            ok: true,
            status: 200,
            text: () => Promise.resolve(JSON.stringify({
              session: sess,
              messages: [],
              prompt_capabilities: { image: true, audio: true },
              in_flight: false,
              has_more: false,
              total_messages: 0,
            })),
          });
        }
        if (url.endsWith("/prompt")) {
          const body = JSON.parse(opts.body);
          promptBodies.push(body);
          if (nextPromptFail503) {
            nextPromptFail503 = false;
            return Promise.resolve({ ok: false, status: 503, text: () => Promise.resolve('{"error":"FFmpeg unavailable"}') });
          }
          if (holdPromptResolve === "hold") {
            return new Promise(resolve => {
              holdPromptResolve = (status = 202) => resolve({
                ok: status >= 200 && status < 300,
                status,
                text: () => Promise.resolve(
                  status === 202
                    ? JSON.stringify({ accepted: true, session: sessionsData[0] })
                    : JSON.stringify({ error: "FFmpeg unavailable" })
                ),
              });
            });
          }
          return Promise.resolve({ ok: true, status: 202, text: () => Promise.resolve(JSON.stringify({ accepted: true, session: sessionsData[0] })) });
        }
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
      setTimeout: fn => { fn(); return 1; },
      clearTimeout: () => {},
      setInterval: () => 1,
      clearInterval: () => {},
      requestAnimationFrame: fn => { fn(); return 1; },
      cancelAnimationFrame: () => {},
    };
    sandbox.BrainViewerSegmenter = { segmentBrainOutput: t => [{ kind: "markdown", content: t }] };
    sandbox.BrainViewerMarkdown = { renderSafeMarkdown: () => makeEl("DIV", ""), detectTextDirection: () => "ltr" };
    sandbox.window.BrainViewerSegmenter = sandbox.BrainViewerSegmenter;
    sandbox.window.BrainViewerMarkdown = sandbox.BrainViewerMarkdown;
    sandbox.window.localStorage = sandbox.window.localStorage;
    sandbox.globalThis = sandbox;
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);

    const flush = async (n = 6) => { for (let i = 0; i < n; i++) await new Promise(r => setImmediate(r)); };

    (async () => {
      await flush();

      // Boundary: corrupted bv_font_scale_v1 recovers to 100%, clamps [0.85, 1.35]
      assert.strictEqual(elements["btn-font-reset"].textContent, "100%");
      assert.strictEqual(docRoot.style.getPropertyValue("--bv-font-scale"), "1");
      for (let i = 0; i < 12; i++) elements["btn-font-inc"].click();
      assert.strictEqual(docRoot.style.getPropertyValue("--bv-font-scale"), "1.35");
      assert.strictEqual(storage.bv_font_scale_v1, "1.35");
      assert.strictEqual(elements["btn-font-inc"].disabled, true);
      elements["btn-font-reset"].click();
      assert.strictEqual(docRoot.style.getPropertyValue("--bv-font-scale"), "1");
      for (let i = 0; i < 12; i++) elements["btn-font-dec"].click();
      assert.strictEqual(docRoot.style.getPropertyValue("--bv-font-scale"), "0.85");
      assert.strictEqual(elements["btn-font-dec"].disabled, true);

      // Happy: record 3 clips sequentially without wiping clip 1
      elements["btn-record-voice"].click(); await flush(3); elements["btn-voice-stop"].click();
      assert.strictEqual(elements["voice-preview-audio"].hidden, false);
      assert.strictEqual(elements["voice-clips-list"].hidden, true);
      assert.strictEqual(elements["voice-count-badge"].textContent, "1");

      // Download single clip produces sanitized UTC filename
      elements["btn-voice-download"].click();
      assert.strictEqual(downloads.length, 1);
      assert.match(downloads[0].download, /^brain-voice-\d{8}-\d{6}-1\.webm$/);
      assert.strictEqual(downloads[0].href, createdUrls[0]);

      elements["btn-voice-add"].click(); await flush(3); elements["btn-voice-stop"].click();
      elements["btn-voice-add"].click(); await flush(3); elements["btn-voice-stop"].click();
      assert.strictEqual(elements["voice-clips-list"].hidden, false);
      assert.strictEqual(elements["voice-preview-audio"].hidden, true);
      assert.strictEqual(elements["voice-clips-list"].children.length, 3);
      assert.strictEqual(elements["voice-count-badge"].textContent, "3");

      // F3: switching s1 -> s2 pauses rendered <audio> elements in #voice-clips-list
      const pausesBeforeSwitch = pauseCalls;
      elements["session-tabs"].children[1].children[0].children[0].click();
      await flush();
      assert.strictEqual(elements["voice-tray"].hidden, true, "s2 has no clips");
      assert.ok(pauseCalls >= pausesBeforeSwitch + 3, "F3: all 3 list audio elements paused on switch");
      elements["session-tabs"].children[0].children[0].children[0].click();
      await flush();
      assert.strictEqual(elements["voice-clips-list"].children.length, 3, "s1 clips preserved after round-trip");

      // Negative: 503 preserves all 3 clips and blob URLs
      nextPromptFail503 = true;
      elements["btn-voice-send"].click();
      await flush(8);
      assert.strictEqual(elements["voice-clips-list"].children.length, 3);
      assert.strictEqual(revokedUrls.length, 0, "503 must not revoke any blob URL");

      // Happy: 4th clip allowed; 5th clip blocked by combined cap of 4
      elements["btn-voice-add"].click(); await flush(3); elements["btn-voice-stop"].click();
      assert.strictEqual(elements["voice-clips-list"].children.length, 4);
      assert.strictEqual(elements["btn-record-voice"].disabled, true);
      assert.strictEqual(elements["btn-voice-add"].hidden, true);

      // Concurrency/Race: send 4 clips on s1, switch to s2, verify late 202 revokes only s1 clips
      holdPromptResolve = "hold";
      elements["btn-voice-send"].click();
      await flush(12);
      assert.strictEqual(typeof holdPromptResolve, "function", "4-clip send reached fetch");
      elements["session-tabs"].children[1].children[0].children[0].click();
      await flush();
      elements["btn-record-voice"].click(); await flush(3); elements["btn-voice-stop"].click();
      const s2ClipUrl = createdUrls[createdUrls.length - 1];
      holdPromptResolve();
      await flush(8);
      assert.strictEqual(revokedUrls.includes(s2ClipUrl), false, "late s1 202 must not revoke s2 clip");
      assert.strictEqual(elements["voice-preview-audio"].hidden, false);

      // F1: cross-session 503 send-failure does NOT leak s1 clips into s2
      elements["btn-voice-delete"].click();
      await flush();
      elements["session-tabs"].children[0].children[0].children[0].click();
      await flush();
      elements["btn-record-voice"].click(); await flush(3); elements["btn-voice-stop"].click();
      elements["btn-voice-add"].click(); await flush(3); elements["btn-voice-stop"].click();
      assert.strictEqual(elements["voice-clips-list"].children.length, 2);
      // Per-clip Remove button (2 -> 1 transitions back to legacy #voice-preview-audio)
      const row2Actions = elements["voice-clips-list"].children[1].children[0].children[1];
      const row2RemoveBtn = row2Actions.children[1];
      row2RemoveBtn.click();
      await flush();
      assert.strictEqual(elements["voice-preview-audio"].hidden, false, "2 -> 1 returns to single preview");
      assert.strictEqual(elements["voice-clips-list"].hidden, true);

      // Start delayed send via main #composer-form submit (same path as #btn-send type="submit")
      holdPromptResolve = "hold";
      elements["chat-input"].value = "note with voice";
      elements["composer-form"].dispatchEvent({ type: "submit", preventDefault() {}, stopPropagation() {} });
      await flush(12);
      assert.strictEqual(typeof holdPromptResolve, "function", "main #composer-form submit with clip reached fetch");
      elements["session-tabs"].children[1].children[0].children[0].click();
      await flush();
      assert.strictEqual(elements["voice-tray"].hidden, true);
      const s1FailResolver = holdPromptResolve;
      holdPromptResolve = null;
      // T1: true HTTP 503 failure while viewing s2 must NOT leak s1 clip onto s2, and s1 keeps its clip
      s1FailResolver(503);
      await flush(8);
      assert.strictEqual(elements["voice-tray"].hidden, true, "T1: s2 voice tray stays hidden on s1 503");
      assert.strictEqual(elements["voice-preview-audio"].hidden, true, "T1: s2 preview stays hidden on s1 503");
      elements["session-tabs"].children[0].children[0].children[0].click();
      await flush();
      assert.strictEqual(elements["voice-preview-audio"].hidden, false, "T1: s1 clip preserved after cross-session 503");

      // T2.2: mixed image + voice combined cap (2 images + 2 voice clips) & pending image survival across s1 -> s2 -> s1
      elements["media-file-input"].files = [
        { name: "a.png", type: "image/png", size: 128 },
        { name: "b.png", type: "image/png", size: 128 },
      ];
      elements["media-file-input"].dispatchEvent({ type: "change" });
      await flush(6);
      assert.strictEqual(elements["paste-chips"].children.length, 2, "2 pending image chips rendered");
      elements["btn-voice-add"].click(); await flush(3); elements["btn-voice-stop"].click();
      assert.strictEqual(elements["voice-clips-list"].children.length, 2, "2 voice clips queued alongside 2 images");
      assert.strictEqual(elements["btn-record-voice"].disabled, true, "cap 4 (2 images + 2 voice) disables record");
      assert.strictEqual(elements["btn-voice-add"].hidden, true, "cap 4 (2 images + 2 voice) hides + Add voice");
      elements["session-tabs"].children[1].children[0].children[0].click();
      await flush();
      assert.strictEqual(elements["paste-chips"].hidden, true, "s2 has no pending images");
      assert.strictEqual(elements["voice-tray"].hidden, true, "s2 has no voice clips");
      elements["session-tabs"].children[0].children[0].children[0].click();
      await flush();
      assert.strictEqual(elements["paste-chips"].children.length, 2, "s1 pending images survive round-trip");
      assert.strictEqual(elements["voice-clips-list"].children.length, 2, "s1 voice clips survive round-trip");
      assert.strictEqual(elements["btn-record-voice"].disabled, true, "combined cap 4 preserved on return");

      // Logout clears everything including IDB
      elements["btn-logout"].click();
      await flush();
      assert.strictEqual(idbData.size, 0, "logout clears IndexedDB store");

      // T2.1: Fresh boot with pre-seeded IDB clip + real holdIdbGetAll stale-hydration race guard
      const viewerSrc = fs.readFileSync("brain-viewer/static/viewer.js", "utf8");
      const fakePersistedBlob = new FakeBlob([{ size: 512 }], { type: "audio/webm;codecs=opus" });
      idbData.set("idb-s1-clip", {
        id: "idb-s1-clip",
        sessionId: "s1",
        blob: fakePersistedBlob,
        mimeType: "audio/webm;codecs=opus",
        ext: "webm",
        bytes: 512,
        durationSec: 2,
        createdAt: Date.now(),
        filename: "brain-voice-20261225-000000-1.webm",
      });
      let releaseS1Idb = null;
      holdIdbGetAll = (finish) => { releaseS1Idb = finish; };
      elements["voice-tray"].hidden = true;
      elements["voice-preview-audio"].hidden = true;
      elements["voice-clips-list"].hidden = true;
      elements["voice-count-badge"].hidden = true;
      elements["voice-count-badge"].textContent = "";
      elements["session-tabs"].replaceChildren();
      elements["paste-chips"].replaceChildren();
      elements["btn-record-voice"].disabled = false;
      const boot2Els = {};
      ids.forEach(id => { boot2Els[id] = makeEl("DIV", id); });
      boot2Els["voice-tray"].hidden = true;
      boot2Els["voice-preview-audio"].hidden = true;
      boot2Els["voice-clips-list"].hidden = true;
      boot2Els["btn-voice-download"].hidden = true;
      boot2Els["btn-voice-add"].hidden = true;
      boot2Els["voice-count-badge"].hidden = true;
      boot2Els["btn-record-voice"].hidden = true;
      const boot2Sandbox = Object.assign({}, sandbox, {
        document: Object.assign({}, sandbox.document, {
          getElementById: id => boot2Els[id] || null,
        }),
      });
      boot2Sandbox.globalThis = boot2Sandbox;
      vm.runInNewContext(viewerSrc, boot2Sandbox);
      await flush(8);
      assert.strictEqual(typeof releaseS1Idb, "function", "T2.1: fresh boot triggered s1 IDB hydration");
      // Switch to s2 BEFORE resolving s1's pending IDB read
      boot2Els["session-tabs"].children[1].children[0].children[0].click();
      await flush(6);
      releaseS1Idb();
      await flush(8);
      assert.strictEqual(boot2Els["voice-tray"].hidden, true, "T2.1: stale s1 IDB read discarded on s2");
      // Switch back to s1 -> hydrates persisted clip cleanly with fresh blob URL
      boot2Els["session-tabs"].children[0].children[0].children[0].click();
      await flush(8);
      assert.strictEqual(boot2Els["voice-preview-audio"].hidden, false, "T2.1: s1 hydrates persisted IDB clip");
      assert.strictEqual(boot2Els["voice-count-badge"].textContent, "1", "T2.1: hydrated clip badge is 1");

      // T2.3: Throwing indexedDB degrades cleanly to in-memory drafts
      const boot3Els = {};
      ids.forEach(id => { boot3Els[id] = makeEl("DIV", id); });
      boot3Els["voice-tray"].hidden = true;
      boot3Els["voice-preview-audio"].hidden = true;
      boot3Els["voice-clips-list"].hidden = true;
      boot3Els["btn-voice-download"].hidden = true;
      boot3Els["btn-voice-add"].hidden = true;
      boot3Els["voice-count-badge"].hidden = true;
      boot3Els["btn-record-voice"].hidden = true;
      const boot3Sandbox = Object.assign({}, sandbox, {
        document: Object.assign({}, sandbox.document, {
          getElementById: id => boot3Els[id] || null,
        }),
        window: Object.assign({}, sandbox.window, {
          indexedDB: { open() { throw new Error("SecurityError"); } },
        }),
      });
      boot3Sandbox.globalThis = boot3Sandbox;
      vm.runInNewContext(viewerSrc, boot3Sandbox);
      await flush(8);
      boot3Els["btn-record-voice"].click(); await flush(3); boot3Els["btn-voice-stop"].click();
      assert.strictEqual(boot3Els["voice-preview-audio"].hidden, false, "T2.3: clip recorded with throwing IDB");
      boot3Els["session-tabs"].children[1].children[0].children[0].click();
      await flush(4);
      assert.strictEqual(boot3Els["voice-tray"].hidden, true);
      boot3Els["session-tabs"].children[0].children[0].children[0].click();
      await flush(4);
      assert.strictEqual(boot3Els["voice-preview-audio"].hidden, false, "T2.3: memory fallback survives s1 -> s2 -> s1");

      console.log("MULTI_VOICE_AND_FONT_SCALE_OK");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run(
        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
    )
    assert res.returncode == 0, res.stderr + res.stdout
    assert "MULTI_VOICE_AND_FONT_SCALE_OK" in res.stdout, res.stderr + res.stdout


def test_brain_viewer_pwa_manifest_icons_csp_and_sri(tmp_path: Path) -> None:
    """Happy/Negative/Boundary checks for /manifest.webmanifest, PNG/SVG icons, CSP, and Bootstrap Icons SRI."""
    import struct

    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
    with TestClient(app) as client:
        html_resp = client.get("/")
        assert html_resp.status_code == 200
        csp = html_resp.headers.get("content-security-policy", "")
        assert "manifest-src 'self'" in csp
        assert "font-src 'self' data: https://fonts.gstatic.com https://cdn.jsdelivr.net" in csp
        html = html_resp.text
        assert 'rel="manifest" href="/manifest.webmanifest"' in html
        assert 'rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"' in html
        assert 'rel="icon" type="image/svg+xml" href="/icon.svg"' in html
        assert "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" in html
        assert "sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+" in html
        assert 'id="btn-install-app"' in html

        manifest_resp = client.get("/manifest.webmanifest")
        assert manifest_resp.status_code == 200
        assert "application/manifest+json" in manifest_resp.headers.get("content-type", "")
        assert manifest_resp.headers.get("cache-control") == "no-cache"
        manifest = manifest_resp.json()
        assert manifest["id"] == "/?app=brain-acp-chat"
        assert manifest["display"] == "standalone"
        assert manifest["start_url"] == "/"
        assert manifest["theme_color"] == "#0b0e14"
        assert manifest["background_color"] == "#0b0e14"
        assert {icon["sizes"] for icon in manifest["icons"]} == {"192x192", "512x512", "any"}
        assert any(icon.get("purpose") == "maskable" for icon in manifest["icons"])

        for route, expected_dim in (
            ("/apple-touch-icon.png", (180, 180)),
            ("/icon-192.png", (192, 192)),
            ("/icon-512.png", (512, 512)),
            ("/icon-maskable-512.png", (512, 512)),
        ):
            r = client.get(route)
            assert r.status_code == 200, route
            assert r.headers.get("content-type") == "image/png"
            assert r.content.startswith(b"\x89PNG\r\n\x1a\n")
            assert struct.unpack(">II", r.content[16:24]) == expected_dim

        svg_resp = client.get("/icon.svg")
        assert svg_resp.status_code == 200
        assert "image/svg+xml" in svg_resp.headers.get("content-type", "")
        svg_text = svg_resp.text
        assert "<svg" in svg_text and "</script" not in svg_text.lower()

        # Negative: POST rejected on GET-only manifest and icon routes.
        assert client.post("/manifest.webmanifest").status_code == 405
        assert client.post("/icon-192.png").status_code == 405

    sw_src = (STATIC / "sw.js").read_text(encoding="utf-8")
    assert 'addEventListener("fetch"' not in sw_src
    assert "addEventListener('fetch'" not in sw_src


def test_node_viewer_js_pwa_install_prompt_matrix() -> None:
    """4-category Node matrix for #btn-install-app beforeinstallprompt, standalone hide, double-click guard, and appinstalled."""
    node = shutil.which("node")
    assert node, "node required"
    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");

    function makeEl(tag, id) {
      const listeners = {};
      const children = [];
      const attrs = {};
      const classes = new Set();
      let rawText = "";
      const el = {
        tagName: (tag || "DIV").toUpperCase(),
        id: id || "",
        get className() { return Array.from(classes).join(" "); },
        set className(v) {
          classes.clear();
          String(v || "").split(/\s+/).filter(Boolean).forEach(c => classes.add(c));
        },
        hidden: id === "btn-install-app",
        disabled: false,
        checked: false,
        value: "",
        get textContent() { return children.length ? children.map(c => c.textContent).join("") : rawText; },
        set textContent(v) { children.length = 0; rawText = String(v == null ? "" : v); },
        dataset: {},
        children,
        style: { setProperty() {}, getPropertyValue() { return ""; } },
        classList: {
          add(...cs) { cs.forEach(c => c && classes.add(c)); },
          remove(...cs) { cs.forEach(c => classes.delete(c)); },
          toggle(c, force) {
            if (force === true) { classes.add(c); return true; }
            if (force === false) { classes.delete(c); return false; }
            if (classes.has(c)) { classes.delete(c); return false; }
            classes.add(c); return true;
          },
          contains(c) { return classes.has(c); },
        },
        setAttribute(k, v) { attrs[k] = String(v); },
        getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
        removeAttribute(k) { delete attrs[k]; },
        appendChild(c) { children.push(c); return c; },
        removeChild() {},
        replaceChildren(...items) { children.length = 0; rawText = ""; items.forEach(x => children.push(x)); },
        addEventListener(t, fn) { (listeners[t] = listeners[t] || []).push(fn); },
        click() { if (!el.disabled) (listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {} })); },
        querySelector(sel) {
          if (sel === "i.bi" || sel === "i") return children.find(c => c.tagName === "I" && c.classList.contains("bi")) || null;
          if (sel === ".sr-only" || sel === "span.sr-only") return children.find(c => c.tagName === "SPAN" && c.classList.contains("sr-only")) || null;
          for (const c of children) {
            if (sel.startsWith(".") && c.classList.contains(sel.slice(1))) return c;
            const nested = c.querySelector(sel);
            if (nested) return nested;
          }
          return null;
        },
        querySelectorAll(sel) {
          const out = [];
          for (const c of children) {
            if (sel.startsWith(".") && c.classList.contains(sel.slice(1))) out.push(c);
            out.push(...c.querySelectorAll(sel));
          }
          return out;
        },
        focus() {},
        pause() {},
      };
      return el;
    }

    function runBoot(standalone, authed = false, opts = {}) {
      const pendingTimers = [];
      const els = {};
      const ids = [
        "login-view", "viewer-view", "login-form", "login-username", "login-password", "login-error",
        "inbox-sidebar", "sidebar-backdrop", "btn-sidebar-toggle", "active-chat-title", "session-search",
        "inbox-filters", "harness-select", "btn-new-chat", "btn-empty-new-chat", "session-controls",
        "config-controls", "toggle-thoughts", "conn-badge", "btn-focus-mode", "btn-fullscreen-toggle",
        "btn-exit-focus", "btn-focus-fullscreen", "focus-restore-bar", "btn-theme-toggle", "btn-logout",
        "btn-install-app", "btn-font-dec", "btn-font-reset", "btn-font-inc", "bv-a11y-status",
        "btn-notify-settings", "notify-popover", "notify-permission-status", "btn-notify-permission",
        "toggle-notify-enabled", "toggle-notify-unfocused", "toggle-notify-sound", "toggle-notify-preview",
        "btn-notify-test", "acp-meta-bar", "session-tabs", "feed-viewport", "feed-loading", "feed-error",
        "feed-error-text", "btn-retry-load", "waiting-state", "load-older-bar", "btn-load-older",
        "load-older-status", "feed", "jump-latest", "composer-form", "voice-tray", "voice-rec-dot",
        "voice-status", "voice-timer", "voice-preview-audio", "voice-meta", "voice-clips-list",
        "btn-voice-add", "btn-voice-download", "voice-count-badge", "btn-voice-stop", "btn-voice-cancel",
        "btn-voice-delete", "btn-voice-send", "paste-chips", "media-file-input", "btn-attach-media",
        "btn-record-voice", "slash-menu", "phrases-menu", "btn-paste-clipboard", "btn-quick-phrases",
        "chat-input", "composer-size", "btn-slash-cmds", "btn-send", "btn-cancel",
      ];
      ids.forEach(id => { els[id] = makeEl("DIV", id); });
      const winListeners = {};
      const sandbox = {
        console, Promise, Set, Map, Array, Object, JSON, Math, Number, String, Boolean, RegExp, Error, Date,
        AbortController: class { constructor() { this.signal = {}; } abort() {} },
        EventSource: class { constructor() {} addEventListener() {} close() {} },
        navigator: { standalone: Boolean(opts.navStandalone) },
        document: {
          documentElement: makeEl("HTML", ""),
          body: makeEl("BODY", ""),
          head: makeEl("HEAD", ""),
          visibilityState: "visible",
          hidden: false,
          getElementById: id => els[id] || null,
          createElement: tag => makeEl(tag, ""),
          querySelectorAll: () => [],
          querySelector: () => null,
          addEventListener() {},
        },
        window: {
          localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
          matchMedia: q => ({ matches: standalone && q.includes("standalone"), addEventListener() {} }),
          addEventListener(t, fn) { (winListeners[t] = winListeners[t] || []).push(fn); },
          scrollTo() {},
        },
        fetch: (url) => {
          if (!authed) {
            return Promise.resolve({ ok: false, status: 401, text: () => Promise.resolve("{}") });
          }
          const u = String(url || "");
          if (u.includes("/api/auth/me")) {
            return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ username: "ops" })) });
          }
          if (u.includes("/api/sessions") && !u.includes("/messages") && !u.includes("/events")) {
            return Promise.resolve({
              ok: true, status: 200,
              text: () => Promise.resolve(JSON.stringify({
                sessions: [{ session_id: "s1", title: "Chat One", harness: "brain", pinned: false, archived: false, updated_at: "2026-12-25T19:00:00Z" }],
              })),
            });
          }
          if (u.includes("/messages")) {
            return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ messages: [], has_more: false })) });
          }
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
        },
        setTimeout: (fn, ms) => {
          if (opts.deferLongTimers && Number(ms) >= 500) {
            const id = pendingTimers.length + 1;
            pendingTimers.push({ id, fn, cleared: false });
            return id;
          }
          fn();
          return 1;
        },
        clearTimeout(id) {
          const hit = pendingTimers.find(t => t.id === id);
          if (hit) hit.cleared = true;
        },
        setInterval: () => 1,
        clearInterval() {},
        requestAnimationFrame: fn => { fn(); return 1; },
        cancelAnimationFrame() {},
      };
      sandbox.globalThis = sandbox;
      vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);
      return {
        els,
        fire: (t, ev) => (winListeners[t] || []).forEach(fn => fn(ev)),
        flushPendingTimers: () => {
          const copy = pendingTimers.splice(0);
          copy.forEach(t => { if (!t.cleared) t.fn(); });
        },
      };
    }

    const flush = async () => { for (let i = 0; i < 6; i++) await new Promise(r => setImmediate(r)); };

    (async () => {
      // Happy + Concurrency/Race: beforeinstallprompt reveals button; double-click calls prompt() exactly once
      const app1 = runBoot(false);
      assert.strictEqual(app1.els["btn-install-app"].hidden, true);
      let promptCalls = 0;
      let resolveChoice;
      app1.fire("beforeinstallprompt", {
        preventDefault() {},
        prompt() { promptCalls += 1; return Promise.resolve(); },
        userChoice: new Promise(r => { resolveChoice = r; }),
      });
      assert.strictEqual(app1.els["btn-install-app"].hidden, false);
      app1.els["btn-install-app"].click();
      app1.els["btn-install-app"].click();
      assert.strictEqual(promptCalls, 1, "double-click calls prompt() once");
      assert.strictEqual(app1.els["btn-install-app"].disabled, true);
      resolveChoice({ outcome: "accepted" });
      await flush();
      assert.strictEqual(app1.els["btn-install-app"].hidden, true);
      assert.ok(app1.els["bv-a11y-status"].textContent.includes("installed"));

      // Boundary: standalone mode keeps install button hidden even if beforeinstallprompt fires
      const app2 = runBoot(true);
      app2.fire("beforeinstallprompt", { preventDefault() {}, prompt() {}, userChoice: Promise.resolve({ outcome: "dismissed" }) });
      assert.strictEqual(app2.els["btn-install-app"].hidden, true);
      const app2b = runBoot(false, false, { navStandalone: true });
      app2b.fire("beforeinstallprompt", { preventDefault() {}, prompt() {}, userChoice: Promise.resolve({ outcome: "dismissed" }) });
      assert.strictEqual(app2b.els["btn-install-app"].hidden, true, "navigator.standalone keeps install button hidden");

      // Negative: appinstalled hides button cleanly
      const app3 = runBoot(false);
      app3.fire("beforeinstallprompt", { preventDefault() {}, prompt() {}, userChoice: Promise.resolve({ outcome: "dismissed" }) });
      assert.strictEqual(app3.els["btn-install-app"].hidden, false);
      app3.fire("appinstalled", {});
      assert.strictEqual(app3.els["btn-install-app"].hidden, true);

      // Dismissed outcome hides button without announcing "installed"
      const app4 = runBoot(false);
      app4.fire("beforeinstallprompt", {
        preventDefault() {},
        prompt() { return Promise.resolve(); },
        userChoice: Promise.resolve({ outcome: "dismissed" }),
      });
      assert.strictEqual(app4.els["btn-install-app"].hidden, false);
      app4.els["btn-install-app"].click();
      await flush();
      assert.strictEqual(app4.els["btn-install-app"].hidden, true);
      assert.ok(!app4.els["bv-a11y-status"].textContent.includes("installed"), "dismissed must not announce installed");

      // F3: dynamic icon DOM children on theme toggle, focus toggle, and session row actions
      const assertIconBtn = (btn, name) => {
        assert.ok(btn, `${name} must exist`);
        assert.ok(btn.querySelector("i.bi"), `${name} must contain <i class="bi ...">`);
        const sr = btn.querySelector(".sr-only");
        assert.ok(sr && sr.textContent.length > 0, `${name} must contain non-empty .sr-only`);
      };
      const app5 = runBoot(false, true, { deferLongTimers: true });
      await flush();
      app5.els["btn-theme-toggle"].click();
      assertIconBtn(app5.els["btn-theme-toggle"], "btn-theme-toggle after click");
      app5.els["btn-focus-mode"].click();
      assertIconBtn(app5.els["btn-focus-mode"], "btn-focus-mode after enter");
      assert.ok(app5.els["btn-focus-mode"].querySelector("i.bi").classList.contains("bi-arrows-angle-contract"));
      app5.els["btn-focus-mode"].click();
      assertIconBtn(app5.els["btn-focus-mode"], "btn-focus-mode after exit");
      assert.ok(app5.els["btn-focus-mode"].querySelector("i.bi").classList.contains("bi-arrows-angle-expand"));

      const moreBtns = app5.els["session-tabs"].querySelectorAll(".session-more-btn");
      assert.strictEqual(moreBtns.length, 1, "expected one rendered session more button");
      assertIconBtn(moreBtns[0], "session moreBtn");
      assert.strictEqual(moreBtns[0].getAttribute("aria-label"), "Actions for Chat One");
      assert.strictEqual(moreBtns[0].getAttribute("title"), "Chat actions");

      const actBtns = app5.els["session-tabs"].querySelectorAll(".session-act-btn");
      assert.strictEqual(actBtns.length, 4, "expected pin, rename, archive, delete buttons");
      actBtns.forEach((b, idx) => assertIconBtn(b, `session actBtn[${idx}]`));
      const renameBtn = actBtns[1];
      const deleteBtn = actBtns[3];
      assert.strictEqual(renameBtn.getAttribute("aria-label"), "Rename Chat One");
      assert.strictEqual(renameBtn.getAttribute("title"), "Rename chat");
      assert.strictEqual(deleteBtn.getAttribute("aria-label"), "Delete Chat One");
      assert.strictEqual(deleteBtn.getAttribute("title"), "Delete chat");

      // First click arms confirm-delete state (bi-check-lg + Confirm delete <title>); disarm timer restores bi-trash.
      deleteBtn.click();
      const armedDeleteBtn = app5.els["session-tabs"].querySelectorAll(".session-act-btn")[3];
      assertIconBtn(armedDeleteBtn, "session deleteBtn armed");
      assert.ok(armedDeleteBtn.querySelector("i.bi").classList.contains("bi-check-lg"), "armed delete must show bi-check-lg");
      assert.strictEqual(armedDeleteBtn.getAttribute("aria-label"), "Confirm delete Chat One");
      assert.strictEqual(armedDeleteBtn.getAttribute("title"), "Click again to confirm delete");
      app5.flushPendingTimers();
      const disarmedDeleteBtn = app5.els["session-tabs"].querySelectorAll(".session-act-btn")[3];
      assertIconBtn(disarmedDeleteBtn, "session deleteBtn disarmed");
      assert.ok(disarmedDeleteBtn.querySelector("i.bi").classList.contains("bi-trash"), "disarmed delete must restore bi-trash");
      assert.strictEqual(disarmedDeleteBtn.getAttribute("aria-label"), "Delete Chat One");
      assert.strictEqual(disarmedDeleteBtn.getAttribute("title"), "Delete chat");

      console.log("BRAIN_PWA_INSTALL_OK");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
    assert res.returncode == 0, res.stderr + res.stdout
    assert "BRAIN_PWA_INSTALL_OK" in res.stdout, res.stderr + res.stdout


def _login_cookie(client: TestClient) -> None:
    """Authenticate a TestClient with the seeded admin cookie session."""
    login = client.post("/api/login", json={"username": "admin", "password": "secret-pass"})
    assert login.status_code == 200, login.text


def _make_bound_project(tmp_path: Path, name: str = "relay-proj") -> Path:
    """Create a temp project root with a real tasks/ directory."""
    root = tmp_path / name
    (root / "tasks").mkdir(parents=True)
    return root


def test_gate_classifier_xml_extraction_and_approval_literals() -> None:
    """Happy/Boundary/Negative matrix for Hands XML extraction and approval literals."""
    from gate_classifier import (
        classify_assistant_message,
        extract_xml_blocks,
        is_closure_approval_literal,
        is_plan_approval_literal,
    )

    fenced = (
        "Plan body\n"
        "```xml\n"
        "<hands_implementation_task>\n"
        "<execution_phase>do work</execution_phase>\n"
        "</hands_implementation_task>\n"
        "```\n"
    )
    blocks, diags = extract_xml_blocks(fenced)
    assert diags == []
    assert len(blocks) == 1
    assert blocks[0]["tag"] == "hands_implementation_task"
    classified = classify_assistant_message(fenced)
    assert classified["kind"] == "HANDS_IMPLEMENTATION"
    assert classified["required_approval"] == "plan"
    assert classified["xml_count"] == 1

    discovery = (
        "<hands_discovery_task>\n"
        "<context_phase>map</context_phase>\n"
        "</hands_discovery_task>\n"
    )
    assert classify_assistant_message(discovery)["kind"] == "HANDS_DISCOVERY"

    closure = (
        "<hands_implementation_task>\n"
        "call custom_context_commit_and_clean_task then tasks/completed/ closed\n"
        "</hands_implementation_task>\n"
    )
    assert classify_assistant_message(closure)["kind"] == "HANDS_CLOSURE"

    hotfix = (
        "VERDICT: QA_REJECTED\n"
        "```xml\n"
        "<hands_implementation_task>\n"
        "<execution_phase>hotfix</execution_phase>\n"
        "</hands_implementation_task>\n"
        "```\n"
    )
    assert classify_assistant_message(hotfix)["kind"] == "HANDS_HOTFIX"

    python_fence = "```python\n<hands_implementation_task>\n</hands_implementation_task>\n```\n"
    hidden, _ = extract_xml_blocks(python_fence)
    assert hidden == []

    truncated = "<hands_implementation_task>\nno closer\n"
    trunc_blocks, trunc_diags = extract_xml_blocks(truncated)
    assert trunc_blocks == []
    assert "truncated_xml" in trunc_diags

    four_tick = (
        "````xml\n"
        "<hands_discovery_task>\n"
        "```python\nprint(1)\n```\n"
        "</hands_discovery_task>\n"
        "````\n"
    )
    four_blocks, four_diags = extract_xml_blocks(four_tick)
    assert four_diags == []
    assert four_blocks[0]["tag"] == "hands_discovery_task"

    early_close = (
        "```xml\n"
        "<hands_implementation_task>\n"
        "```python\n"
        "print('inner')\n"
        "```\n"
        "</hands_implementation_task>\n"
    )
    recovered, _ = extract_xml_blocks(early_close)
    assert recovered and recovered[0]["tag"] == "hands_implementation_task"

    assert is_plan_approval_literal("approved")
    assert is_plan_approval_literal(" Approved. ")
    assert not is_plan_approval_literal("please approve")
    assert not is_plan_approval_literal("approved for closure")
    assert is_closure_approval_literal("Approved for closure")
    assert is_closure_approval_literal("Close task!")
    assert not is_closure_approval_literal("approved")

    assert classify_assistant_message("PO_REVIEW_PENDING technical approval")["kind"] == (
        "HUMAN_GATE_PO_REVIEW"
    )
    assert classify_assistant_message("please clarify the scope?")["kind"] == "HUMAN_GATE_CLARIFY"
    assert classify_assistant_message("hello there")["kind"] == "CONVERSATION"


def test_brain_viewer_api_v2_auth_csrf_and_loopback_bearer(tmp_path: Path) -> None:
    """Happy/Boundary/Negative matrix for cookie CSRF and loopback Bearer tokens."""
    from auth import extract_bearer_token, is_loopback_direct_request, mint_api_token

    raw, digest = mint_api_token()
    assert raw.startswith("bv_tok_")
    assert digest
    assert extract_bearer_token("Bearer " + raw) == raw
    assert extract_bearer_token("bearer " + raw) == raw
    assert extract_bearer_token("Bearer") is None
    assert extract_bearer_token("Basic abc") is None
    assert is_loopback_direct_request("testclient", {})
    assert not is_loopback_direct_request("testclient", {"X-Forwarded-For": "1.1.1.1"})
    assert not is_loopback_direct_request("8.8.8.8", {})

    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        _login_cookie(client)
        missing_header = client.post("/api/tokens", json={"label": "cli"})
        assert missing_header.status_code == 403

        created = client.post(
            "/api/tokens",
            json={"label": "cli", "scopes": ["read"]},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert created.status_code == 201, created.text
        token = created.json()["token"]
        token_id = created.json()["record"]["token_id"]
        assert "token_hash" not in created.json()["record"]

        listed = client.get("/api/tokens", headers={"X-Requested-With": "brain-viewer"})
        assert listed.status_code == 200
        assert all("token_hash" not in row for row in listed.json()["tokens"])

        cross = client.post(
            "/api/login",
            json={"username": "admin", "password": "secret-pass"},
            headers={"Origin": "https://evil.example", "Host": "127.0.0.1:8110"},
        )
        assert cross.status_code == 403

        fetch_site = client.post(
            "/api/sessions",
            json={"harness": "agy"},
            headers={"Sec-Fetch-Site": "cross-site"},
        )
        assert fetch_site.status_code == 403

        bearer_list = client.get(
            "/api/sessions", headers={"Authorization": f"Bearer {token}"}
        )
        assert bearer_list.status_code == 200

        cookie_tokens = client.get(
            "/api/tokens",
            headers={"Authorization": f"Bearer {token}", "X-Requested-With": "brain-viewer"},
        )
        assert cookie_tokens.status_code == 403

        sess = client.post("/api/sessions", json={"harness": "agy", "title": "Bearer chat"})
        sid = sess.json()["session"]["session_id"]
        scoped = client.post(
            f"/api/sessions/{sid}/prompt",
            json={"text": "hello"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert scoped.status_code == 403

        forwarded = client.get(
            "/api/sessions",
            headers={
                "Authorization": f"Bearer {token}",
                "X-Forwarded-For": "203.0.113.9",
            },
        )
        assert forwarded.status_code == 403

        # F1: Host without an explicit port uses the Origin scheme default (80/443).
        port_mismatch = client.post(
            "/api/login",
            json={"username": "admin", "password": "secret-pass"},
            headers={"Origin": "http://127.0.0.1:9999", "Host": "127.0.0.1"},
        )
        assert port_mismatch.status_code == 403
        default_port_ok = client.post(
            "/api/login",
            json={"username": "admin", "password": "secret-pass"},
            headers={"Origin": "http://127.0.0.1", "Host": "127.0.0.1"},
        )
        assert default_port_ok.status_code == 200, default_port_ok.text

        chat_created = client.post(
            "/api/tokens",
            json={"label": "hands", "scopes": ["read", "chat", "relay"]},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert chat_created.status_code == 201, chat_created.text
        chat_token = chat_created.json()["token"]
        manager_spoof = client.post(
            f"/api/sessions/{sid}/prompt",
            json={"text": "Approved", "sender": "manager"},
            headers={"Authorization": f"Bearer {chat_token}"},
        )
        assert manager_spoof.status_code == 403
        assert manager_spoof.json()["error"] == "bearer tokens cannot send as manager"
        hands_prompt = client.post(
            f"/api/sessions/{sid}/prompt",
            json={"text": "from hands"},
            headers={"Authorization": f"Bearer {chat_token}"},
        )
        assert hands_prompt.status_code == 202, hands_prompt.text
        persisted = client.get(f"/api/sessions/{sid}")
        assert persisted.status_code == 200
        user_msgs = [m for m in persisted.json()["messages"] if m.get("role") == "user"]
        assert user_msgs
        assert user_msgs[-1]["sender"] == "hands"
        assert "active_gate" in persisted.json()

        users_path = tmp_path / "planner-users.json"
        users_doc = json.loads(users_path.read_text(encoding="utf-8"))
        users_doc["users"][0]["enabled"] = False
        users_path.write_text(json.dumps(users_doc), encoding="utf-8")
        disabled = client.get(
            "/api/sessions", headers={"Authorization": f"Bearer {chat_token}"}
        )
        assert disabled.status_code == 401
        users_doc["users"][0]["enabled"] = True
        users_path.write_text(json.dumps(users_doc), encoding="utf-8")
        restored = client.get(
            "/api/sessions", headers={"Authorization": f"Bearer {chat_token}"}
        )
        assert restored.status_code == 200

        revoked = client.delete(
            f"/api/tokens/{token_id}",
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert revoked.status_code == 200
        after = client.get("/api/sessions", headers={"Authorization": f"Bearer {token}"})
        assert after.status_code == 401

        from auth import hash_session_token

        raw_cookie = client.cookies.get("bv_session")
        assert raw_cookie
        store = app.state.store
        with store._lock:
            store._conn.execute(
                "UPDATE sessions SET expires_at = 0 WHERE token_hash = ?",
                (hash_session_token(raw_cookie),),
            )
            store._conn.commit()
        expired_logout = client.post("/api/logout")
        assert expired_logout.status_code == 200, expired_logout.text
        set_cookie = expired_logout.headers.get("set-cookie", "")
        assert "bv_session=" in set_cookie
        assert "Max-Age=0" in set_cookie or "max-age=0" in set_cookie.lower()

        _login_cookie(client)
        cross_logout = client.post(
            "/api/logout",
            headers={"Origin": "https://evil.example", "Host": "127.0.0.1:8110"},
        )
        assert cross_logout.status_code == 403

        db_path = tmp_path / "acp-chat.sqlite"
        users_path = tmp_path / "planner-users.json"
        tok_file = tmp_path / "cli-boot.token"
        cli = subprocess.run(
            [
                sys.executable,
                "brain-viewer/server.py",
                "--create-token",
                "cli-boot",
                "--token-scopes",
                "read,chat",
                "--db-path",
                str(db_path),
                "--users-path",
                str(users_path),
                "--out-file",
                str(tok_file),
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        assert cli.returncode == 0, cli.stderr + cli.stdout
        assert oct(tok_file.stat().st_mode & 0o777) == "0o600"
        minted = tok_file.read_text(encoding="utf-8").strip()
        assert minted.startswith("bv_tok_")
        listed = client.get("/api/sessions", headers={"Authorization": f"Bearer {minted}"})
        assert listed.status_code == 200, listed.text

    db_path = tmp_path / "acp-chat.sqlite"
    users_path = tmp_path / "planner-users.json"
    link_target = tmp_path / "cli-boot-real.token"
    link_target.write_text("placeholder\n", encoding="utf-8")
    link_path = tmp_path / "cli-boot-link.token"
    link_path.symlink_to(link_target)
    refused = subprocess.run(
        [
            sys.executable,
            "brain-viewer/server.py",
            "--create-token",
            "cli-boot",
            "--token-scopes",
            "read,chat",
            "--db-path",
            str(db_path),
            "--users-path",
            str(users_path),
            "--out-file",
            str(link_path),
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert refused.returncode != 0
    assert link_target.read_text(encoding="utf-8") == "placeholder\n"


def test_brain_viewer_project_binding_worktrees_and_turns_api(tmp_path: Path) -> None:
    """Happy/Boundary/Negative/Concurrency matrix for 1-to-1 project binding and turns."""
    from relay import validate_project_root

    root_a = _make_bound_project(tmp_path, "proj-a")
    root_b = _make_bound_project(tmp_path, "proj-b")
    (root_a / ".git").mkdir()
    (root_a / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    gitdir_b = tmp_path / "proj-b-gitdir"
    gitdir_b.mkdir()
    (gitdir_b / "HEAD").write_text("ref: refs/heads/feat-auth\n", encoding="utf-8")
    (root_b / ".git").write_text(f"gitdir: {gitdir_b}\n", encoding="utf-8")
    missing_tasks = tmp_path / "no-tasks"
    missing_tasks.mkdir()
    assert validate_project_root(str(root_a))[0] == root_a.resolve()
    assert validate_project_root("relative/path")[0] is None
    assert validate_project_root(str(missing_tasks))[0] is None
    assert validate_project_root("/tmp")[0] is None
    assert validate_project_root("/etc")[0] is None

    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        _login_cookie(client)
        s1 = client.post("/api/sessions", json={"harness": "agy", "title": "One"})
        s2 = client.post("/api/sessions", json={"harness": "agy", "title": "Two"})
        sid1 = s1.json()["session"]["session_id"]
        sid2 = s2.json()["session"]["session_id"]

        bound = client.patch(
            f"/api/sessions/{sid1}",
            json={
                "project_root": str(root_a),
                "relay_mode": "assisted",
                "hands_target": {"driver": "inbox", "hands_cli": "grok-hands"},
            },
        )
        assert bound.status_code == 200, bound.text
        assert bound.json()["session"]["project_root"] == str(root_a.resolve())
        assert bound.json()["session"]["relay_mode"] == "assisted"
        assert bound.json()["session"]["project_slug"] == "proj-a@main"

        bound_b = client.patch(
            f"/api/sessions/{sid2}", json={"project_root": str(root_b)}
        )
        assert bound_b.status_code == 200, bound_b.text
        assert bound_b.json()["session"]["project_root"] == str(root_b.resolve())
        assert bound_b.json()["session"]["project_slug"] == "proj-b@feat-auth"
        still_a = client.get(f"/api/sessions/{sid1}")
        assert still_a.json()["session"]["project_root"] == str(root_a.resolve())
        assert still_a.json()["session"]["project_slug"] == "proj-a@main"

        conflict = client.patch(
            f"/api/sessions/{sid2}", json={"project_root": str(root_a)}
        )
        assert conflict.status_code == 409
        assert conflict.json()["existing_session_id"] == sid1

        rebound = client.patch(
            f"/api/sessions/{sid2}",
            json={"project_root": str(root_a), "force_rebind": True},
        )
        assert rebound.status_code == 200, rebound.text
        first = client.get(f"/api/sessions/{sid1}")
        assert first.json()["session"]["project_root"] == ""

        bad_root = client.patch(
            f"/api/sessions/{sid2}", json={"project_root": str(missing_tasks)}
        )
        assert bad_root.status_code == 400

        unbound = client.patch(f"/api/sessions/{sid2}", json={"project_root": ""})
        assert unbound.status_code == 200
        assert unbound.json()["session"]["project_root"] == ""
        assert unbound.json()["session"]["relay_mode"] == "manual"

        client.patch(f"/api/sessions/{sid1}", json={"project_root": str(root_b)})
        projects = client.get("/api/projects")
        assert projects.status_code == 200
        roots = [row["project_root"] for row in projects.json()["projects"]]
        assert str(root_b.resolve()) in roots

        resolved = client.get(
            "/api/projects/resolve", params={"project_root": str(root_b)}
        )
        assert resolved.status_code == 200
        assert resolved.json()["session"]["session_id"] == sid1

        missing = client.get(
            "/api/projects/resolve", params={"project_root": str(root_a)}
        )
        assert missing.status_code == 404

        prompt = client.post(f"/api/sessions/{sid1}/prompt", json={"text": "Hello Brain"})
        assert prompt.status_code == 202
        turn_id = prompt.json()["turn_id"]
        assert turn_id
        # Allow the fake ACP turn to finish before reading the turn row.
        deadline = __import__("time").time() + 3
        turn_payload = None
        while __import__("time").time() < deadline:
            got = client.get(f"/api/sessions/{sid1}/turns/{turn_id}")
            if got.status_code == 200 and got.json()["turn"]["status"] == "done":
                turn_payload = got.json()
                break
            __import__("time").sleep(0.05)
        assert turn_payload is not None
        assert turn_payload["assistant_message"]["role"] == "assistant"
        msg_id = turn_payload["assistant_message"]["message_id"]
        fetched = client.get(f"/api/sessions/{sid1}/messages/{msg_id}")
        assert fetched.status_code == 200
        assert fetched.json()["message"]["message_id"] == msg_id

        bad_slug = client.patch(
            f"/api/sessions/{sid1}", json={"project_slug": "bad slug!!"}
        )
        assert bad_slug.status_code == 400

        # F3: archive sid2 on root_a after sid1 reclaims that root, then rename the archive.
        client.patch(f"/api/sessions/{sid2}", json={"project_root": str(root_a)})
        archived = client.patch(f"/api/sessions/{sid2}", json={"archived": True})
        assert archived.status_code == 200, archived.text
        reclaim = client.patch(
            f"/api/sessions/{sid1}", json={"project_root": str(root_a)}
        )
        assert reclaim.status_code == 200, reclaim.text
        renamed = client.patch(
            f"/api/sessions/{sid2}", json={"title": "Archived rename"}
        )
        assert renamed.status_code == 200, renamed.text
        live = client.get(f"/api/sessions/{sid1}")
        assert live.json()["session"]["project_root"] == str(root_a.resolve())
        assert live.json()["session"]["title"] != "Archived rename"

    cancel_root = tmp_path / "cancel-turn"
    cancel_root.mkdir()
    cancel_app, _users2, _conns2, _procs2, _mods2 = _make_test_app(
        cancel_root, stop_reason_sequence=["cancelled"]
    )
    with TestClient(cancel_app, base_url="http://127.0.0.1:8110") as client:
        _login_cookie(client)
        created = client.post("/api/sessions", json={"harness": "agy", "title": "Cancel"})
        sid = created.json()["session"]["session_id"]
        prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "stop now"})
        assert prompt.status_code == 202
        turn_id = prompt.json()["turn_id"]
        deadline = __import__("time").time() + 3
        turn_payload = None
        while __import__("time").time() < deadline:
            got = client.get(f"/api/sessions/{sid}/turns/{turn_id}")
            if got.status_code == 200 and got.json()["turn"]["status"] in (
                "done",
                "cancelled",
                "error",
            ):
                turn_payload = got.json()
                break
            __import__("time").sleep(0.05)
        assert turn_payload is not None
        assert turn_payload["turn"]["status"] == "cancelled"


def test_brain_viewer_relay_inbox_provenance_gates_and_symlink_safety(tmp_path: Path) -> None:
    """Happy/Boundary/Negative/Concurrency matrix for provenance-locked inbox export."""
    from relay import InboxFileDelivery, verify_export_provenance
    from gate_classifier import classify_assistant_message

    project = _make_bound_project(tmp_path, "inbox-proj")
    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
    store = None
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        _login_cookie(client)
        created = client.post("/api/sessions", json={"harness": "agy", "title": "Relay"})
        sid = created.json()["session"]["session_id"]
        store = app.state.store

        unbound = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert unbound.status_code == 400

        bound = client.patch(
            f"/api/sessions/{sid}", json={"project_root": str(project)}
        )
        assert bound.status_code == 200, bound.text

        impl_xml = (
            "<hands_implementation_task>\n"
            "<execution_phase>wire</execution_phase>\n"
            "</hands_implementation_task>"
        )
        store.append_message(sid, "user", "please implement", sender="manager")
        impl_msg = store.append_message(
            sid,
            "assistant",
            impl_xml,
            sender="system",
            gate_state="HANDS_IMPLEMENTATION",
            xml_count=1,
        )
        denied = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": impl_msg["message_id"]},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert denied.status_code == 409

        store.append_message(sid, "user", "approved", sender="hands")
        hands_approved = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": impl_msg["message_id"]},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert hands_approved.status_code == 409

        approval = store.append_message(sid, "user", "Approved.", sender="manager")
        impl_msg2 = store.append_message(
            sid,
            "assistant",
            impl_xml,
            sender="system",
            gate_state="HANDS_IMPLEMENTATION",
            xml_count=1,
        )
        exported = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": impl_msg2["message_id"]},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert exported.status_code == 200, exported.text
        payload = exported.json()
        assert payload["ok"] is True
        inbox = project / payload["inbox_relpath"]
        assert inbox.is_file()
        assert oct(inbox.stat().st_mode & 0o777) == "0o600"
        assert payload["trigger_text"].startswith("Execute relay handoff tasks/.relay/inbox/")

        no_header = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": impl_msg2["message_id"]},
        )
        assert no_header.status_code == 403

        discovery = store.append_message(
            sid,
            "assistant",
            "<hands_discovery_task>\n<context_phase>map</context_phase>\n</hands_discovery_task>",
            sender="system",
            gate_state="HANDS_DISCOVERY",
            xml_count=1,
        )
        disc = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": discovery["message_id"]},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert disc.status_code == 200, disc.text

        po = store.append_message(
            sid, "assistant", "PO_REVIEW_PENDING", sender="system", gate_state="HUMAN_GATE_PO_REVIEW"
        )
        closure_xml = (
            "<hands_implementation_task>\n"
            "custom_context_commit_and_clean_task tasks/completed/ closed\n"
            "</hands_implementation_task>"
        )
        blocked_msg = store.append_message(
            sid,
            "assistant",
            closure_xml,
            sender="system",
            gate_state="HANDS_CLOSURE",
            xml_count=1,
        )
        blocked_close = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": blocked_msg["message_id"]},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert blocked_close.status_code == 409
        # A later closure XML needs PO_REVIEW_PENDING and Manager approval after the last Hands XML.
        store.append_message(
            sid, "assistant", "PO_REVIEW_PENDING", sender="system", gate_state="HUMAN_GATE_PO_REVIEW"
        )
        store.append_message(sid, "user", "Close task", sender="manager")
        closure_msg = store.append_message(
            sid,
            "assistant",
            closure_xml,
            sender="system",
            gate_state="HANDS_CLOSURE",
            xml_count=1,
        )
        ok_close = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": closure_msg["message_id"]},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert ok_close.status_code == 200, ok_close.text
        _ = po

        closure_msg_2 = store.append_message(
            sid,
            "assistant",
            closure_xml,
            sender="system",
            gate_state="HANDS_CLOSURE",
            xml_count=1,
        )
        replay_close = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": closure_msg_2["message_id"]},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert replay_close.status_code == 409

        ack = client.post(
            f"/api/sessions/{sid}/relay/ack",
            json={"handoff_id": payload["handoff"]["handoff_id"], "status": "acked"},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert ack.status_code == 200
        bad_ack = client.post(
            f"/api/sessions/{sid}/relay/ack",
            json={"handoff_id": payload["handoff"]["handoff_id"], "status": "nope"},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert bad_ack.status_code == 400

        relay_state = client.get(f"/api/sessions/{sid}/relay")
        assert relay_state.status_code == 200
        assert relay_state.json()["project_root"] == str(project.resolve())

    # Provenance helper fail-closed cases.
    classification = classify_assistant_message(impl_xml)
    ok, reason, _approved = verify_export_provenance(
        classification,
        [{"message_id": "a1", "role": "assistant", "content": impl_xml, "sender": "system"}],
        "a1",
    )
    assert ok is False
    assert "Approved" in (reason or "")

    # Symlink refusal and concurrent inbox writes.
    link_root = _make_bound_project(tmp_path, "link-proj")
    relay_dir = link_root / "tasks" / ".relay"
    relay_dir.mkdir()
    target = tmp_path / "outside"
    target.mkdir()
    (relay_dir / "inbox").symlink_to(target)
    delivery = InboxFileDelivery()
    try:
        delivery.deliver(
            project_root=link_root,
            handoff_id="hoff_symlink",
            xml_text="<hands_discovery_task>\n</hands_discovery_task>",
            metadata={},
        )
        raise AssertionError("symlink inbox must be refused")
    except PermissionError as exc:
        assert "Symlink refused" in str(exc)

    safe_root = _make_bound_project(tmp_path, "race-proj")
    errors: list[str] = []

    def _write(hid: str) -> None:
        try:
            delivery.deliver(
                project_root=safe_root,
                handoff_id=hid,
                xml_text="<hands_discovery_task>\n</hands_discovery_task>",
                metadata={},
            )
        except Exception as exc:  # noqa: BLE001
            errors.append(str(exc))

    import threading

    threads = [
        threading.Thread(target=_write, args=(f"hoff_race_{i}",)) for i in range(4)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert errors == []
    written = list((safe_root / "tasks" / ".relay" / "inbox").glob("hoff_race_*.xml"))
    assert len(written) == 4


def test_node_viewer_js_relay_strip_export_and_gate_notifications() -> None:
    """Happy/Boundary/Negative/Concurrency Node VM matrix for the relay strip and export UI."""
    node = shutil.which("node")
    assert node, "node required"
    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
    viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
    assert 'id="btn-relay-settings"' in index_html
    assert 'id="relay-status-bar"' in index_html
    assert 'id="relay-popover"' in index_html
    assert 'id="relay-token-output"' in index_html
    assert "Manual · Unbound" in index_html
    assert "btn-relay-export" in viewer_js
    assert "relay_gate" in viewer_js
    assert "X-Requested-With" in viewer_js
    assert "textContent" in viewer_js
    assert "#relay-status-bar" in viewer_css
    assert ".btn-relay-export" in viewer_css

    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");
    process.on("unhandledRejection", (e) => { throw e; });

    function makeEl(tag, id) {
      const listeners = {};
      const attrs = {};
      const classes = new Set();
      const el = {
        tagName: String(tag || "div").toUpperCase(),
        id: id || "",
        hidden: false,
        disabled: false,
        checked: false,
        value: "",
        textContent: "",
        innerHTML: "",
        innerHTMLWrites: 0,
        children: [],
        dataset: {},
        style: {},
        listeners,
        classList: {
          add: c => classes.add(c),
          remove: c => classes.delete(c),
          toggle: (c, f) => (f === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (f ? classes.add(c) : classes.delete(c))),
          contains: c => classes.has(c),
        },
        setAttribute(k, v) { attrs[k] = String(v); },
        getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
        addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
        removeEventListener() {},
        appendChild(child) { el.children.push(child); child.parentNode = el; return child; },
        replaceChildren(...nodes) { el.children = nodes; },
        querySelector(sel) {
          const want = String(sel || "");
          const walk = (node) => {
            if (!node) return null;
            const cls = String(node.className || "");
            if (want.charAt(0) === "." && cls.split(/\s+/).indexOf(want.slice(1)) >= 0) return node;
            const kids = node.children || [];
            for (let i = 0; i < kids.length; i++) {
              const hit = walk(kids[i]);
              if (hit) return hit;
            }
            return null;
          };
          return walk(el);
        },
        querySelectorAll(sel) {
          const hits = [];
          const want = String(sel || "");
          const walk = (node) => {
            if (!node) return;
            const cls = String(node.className || "");
            if (want.indexOf("details.fence-block") >= 0 && String(node.tagName || "") === "DETAILS" && cls.indexOf("fence-block") >= 0) hits.push(node);
            (node.children || []).forEach(walk);
          };
          (el.children || []).forEach(walk);
          return hits;
        },
        closest() { return null; },
        focus() {},
        click() { (listeners.click || []).forEach(fn => fn({ stopPropagation() {}, preventDefault() {} })); },
        dispatch(ev, extra) { (listeners[ev] || []).forEach(fn => fn(Object.assign({ preventDefault() {}, stopPropagation() {}, target: el }, extra || {}))); },
        scrollHeight: 48,
      };
      Object.defineProperty(el, "innerHTML", {
        get() { return ""; },
        set() { el.innerHTMLWrites += 1; },
      });
      return el;
    }

    const elements = {};
    [
      "login-view","viewer-view","login-form","login-username","login-password","login-error",
      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
      "btn-focus-mode","btn-fullscreen-toggle","focus-restore-bar","btn-exit-focus","btn-focus-fullscreen",
      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
      "waiting-state","load-older-bar","btn-load-older","load-older-status","feed","jump-latest",
      "composer-form","paste-chips","media-file-input","slash-menu","phrases-menu","chat-input",
      "composer-size","btn-attach-media","btn-record-voice","btn-slash-cmds","btn-paste-clipboard",
      "btn-quick-phrases","btn-send","btn-cancel","selection-comment-popover",
      "btn-notify-settings","notify-popover","notify-permission-status","btn-notify-permission",
      "toggle-notify-enabled","toggle-notify-unfocused","toggle-notify-sound","toggle-notify-preview",
      "btn-notify-test","btn-relay-settings","relay-popover","relay-status-bar","relay-project-badge",
      "relay-gate-badge","relay-project-root","relay-mode-select","relay-tmux-session","relay-hands-cli",
      "relay-auto-spawn","relay-telegram-ping","relay-error","btn-relay-save","btn-relay-unbind",
      "btn-relay-create-token","relay-token-output","bv-a11y-status","btn-install-app",
      "btn-font-dec","btn-font-reset","btn-font-inc","btn-selection-comment","selection-comment-editor",
      "selection-comment-location","selection-comment-quote","selection-comment-input","selection-comment-error",
      "btn-selection-comment-save","btn-selection-comment-cancel","review-comments-tray","review-comments-count",
      "btn-clear-review-comments","review-comments-list","voice-tray","voice-rec-dot","voice-status",
      "voice-timer","voice-preview-audio","voice-meta","voice-clips-list","btn-voice-add","btn-voice-download",
      "voice-count-badge","btn-voice-stop","btn-voice-cancel","btn-voice-delete","btn-voice-send"
    ].forEach(id => { elements[id] = makeEl("div", id); });
    elements["relay-popover"].hidden = true;
    elements["relay-gate-badge"].hidden = true;
    elements["relay-token-output"].hidden = true;
    elements["relay-project-badge"].textContent = "Manual · Unbound";
    elements["notify-popover"].hidden = true;
    elements["jump-latest"].hidden = true;
    elements["phrases-menu"].hidden = true;
    elements["slash-menu"].hidden = true;

    const fetches = [];
    const notes = [];
    const copied = [];
    const esInstances = [];
    const docListeners = {};
    let exportStatus = 200;
    let s1Bound = false;
    const sessions = [
      { session_id: "s1", harness: "agy", title: "One", updated_at: "2026-12-26T00:00:02Z", config_options: [], meta: {}, pinned: false, archived: false, project_root: "", project_slug: "", relay_mode: "manual", hands_target: {} },
      { session_id: "s2", harness: "agy", title: "Two", updated_at: "2026-12-26T00:00:01Z", config_options: [], meta: {}, pinned: false, archived: false, project_root: "", project_slug: "", relay_mode: "manual", hands_target: {} },
    ];
    const boundSession = { session_id: "s1", harness: "agy", title: "One", updated_at: "2026-12-26T00:00:02Z", config_options: [], meta: {}, pinned: false, archived: false, project_root: "/tmp/proj", project_slug: "proj", relay_mode: "manual", hands_target: {} };
    const xmlMessage = { message_id: "m-xml", role: "assistant", content: "<hands_implementation_task></hands_implementation_task>", xml_count: 1, sender: "system", seq: 1 };
    function Notification(title, opts) { notes.push({ title: String(title), body: opts && opts.body }); }
    Notification.permission = "granted";
    const sandbox = {
      console,
      URL,
      URLSearchParams,
      Map,
      Set,
      Date,
      Promise,
      JSON,
      encodeURIComponent,
      TextEncoder,
      AbortController: class { constructor() { this.signal = {}; } abort() {} },
      setTimeout,
      clearTimeout,
      setInterval: () => 1,
      clearInterval() {},
      requestAnimationFrame: fn => { fn(); return 1; },
      cancelAnimationFrame() {},
      localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
      addEventListener() {},
      navigator: {
        clipboard: { writeText: (t) => { copied.push(String(t)); return Promise.resolve(); } },
        serviceWorker: { register: () => Promise.resolve({}) },
      },
      Notification,
      BrainViewerSegmenter: { segmentBrainOutput: (c) => [{ type: "markdown", raw: String(c || "") }] },
      BrainViewerMarkdown: {
        renderSafeMarkdown: (c) => String(c || ""),
        sanitizeHtmlAllowlist: (h) => String(h || ""),
        detectTextDirection: () => "ltr",
      },
      document: {
        title: "Brain ACP Chat",
        hidden: true,
        visibilityState: "hidden",
        hasFocus() { return false; },
        documentElement: { style: { setProperty() {} }, classList: { add() {}, remove() {}, contains() { return false; } }, setAttribute() {} },
        body: { appendChild() {}, classList: { add() {}, remove() {}, contains() { return false; } } },
        getElementById: id => elements[id] || null,
        querySelector: () => null,
        querySelectorAll: () => [],
        createElement: (tag) => makeEl(tag),
        createTextNode: (t) => ({ textContent: String(t), appendData() {} }),
        addEventListener(type, fn) { (docListeners[type] = docListeners[type] || []).push(fn); },
        hidden: true,
      },
      window: null,
      fetch: (url, opts) => {
        fetches.push({ url: String(url), opts: opts || {} });
        const path = String(url);
        if (path === "/api/session") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
        }
        if (path === "/api/harnesses") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
        }
        if (path === "/api/sessions") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions })) });
        }
        if (path === "/api/logout") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
        }
        if (path === "/api/tokens") {
          return Promise.resolve({ ok: true, status: 201, text: () => Promise.resolve(JSON.stringify({ ok: true, token: "bv_tok_test" })) });
        }
        if (path.indexOf("/relay/export") >= 0) {
          if (exportStatus === 409) {
            return Promise.resolve({ ok: false, status: 409, text: () => Promise.resolve(JSON.stringify({ error: "Implementation XML requires explicit Manager 'Approved' turn" })) });
          }
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ ok: true, trigger_text: "Execute relay handoff tasks/.relay/inbox/hoff_1.xml" })) });
        }
        if (path.indexOf("/api/sessions/") >= 0 && opts && opts.method === "PATCH") {
          s1Bound = true;
          sessions[0] = boundSession;
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: boundSession })) });
        }
        if (path.indexOf("/api/sessions/s2") === 0) {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: sessions[1], messages: [], commands: [], has_more: false, oldest_seq: null, total_messages: 0, in_flight: false, active_gate: null })) });
        }
        if (path.indexOf("/api/sessions/s1") === 0) {
          const session = s1Bound ? boundSession : sessions[0];
          const messages = s1Bound ? [xmlMessage] : [];
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session, messages, commands: [], has_more: false, oldest_seq: null, total_messages: messages.length, in_flight: false, active_gate: s1Bound ? { gate_required: true, gate_label: "Plan ready for approval" } : null })) });
        }
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
      EventSource: function EventSource() {
        this.listeners = {};
        esInstances.push(this);
        this.addEventListener = function (name, fn) { (this.listeners[name] = this.listeners[name] || []).push(fn); };
        this.close = function () {};
      },
      matchMedia: () => ({ matches: false, addEventListener() {} }),
    };
    sandbox.window = sandbox;
    sandbox.globalThis = sandbox;
    sandbox.window.localStorage = sandbox.localStorage;
    sandbox.window.addEventListener = sandbox.addEventListener;
    sandbox.window.matchMedia = sandbox.matchMedia;
    sandbox.window.Notification = Notification;
    sandbox.window.BrainViewerSegmenter = sandbox.BrainViewerSegmenter;
    sandbox.window.BrainViewerMarkdown = sandbox.BrainViewerMarkdown;
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);

    const flush = async () => { for (let i = 0; i < 20; i++) await new Promise(r => setImmediate(r)); };
    function findByClass(root, cls) {
      const hits = [];
      const walk = (node) => {
        if (!node) return;
        const names = String(node.className || "").split(/\s+/);
        if (names.indexOf(cls) >= 0) hits.push(node);
        (node.children || []).forEach(walk);
      };
      walk(root);
      return hits;
    }
    function emitSse(name, data) {
      const es = esInstances[esInstances.length - 1];
      assert(es, "sse missing");
      (es.listeners[name] || []).forEach(fn => fn({ data: JSON.stringify(data) }));
    }

    (async () => {
      await flush();
      assert.strictEqual(elements["relay-project-badge"].textContent, "Manual · Unbound");
      elements["btn-relay-settings"].click();
      assert.strictEqual(elements["relay-popover"].hidden, false);
      assert.strictEqual(elements["btn-relay-settings"].getAttribute("aria-expanded"), "true");

      elements["relay-project-root"].value = "/tmp/proj";
      elements["btn-relay-save"].click();
      await flush();
      const patch = fetches.find(f => f.opts && f.opts.method === "PATCH");
      assert.ok(patch, "save binding must PATCH the session");
      assert.strictEqual(patch.opts.headers["X-Requested-With"], "brain-viewer");

      elements["btn-relay-create-token"].click();
      await flush();
      const tokenPost = fetches.find(f => String(f.url) === "/api/tokens" && f.opts && f.opts.method === "POST");
      assert.ok(tokenPost, "create token must POST /api/tokens");
      assert.strictEqual(tokenPost.opts.headers["X-Requested-With"], "brain-viewer");
      assert.strictEqual(elements["relay-token-output"].hidden, false);
      assert.strictEqual(elements["relay-token-output"].value, "bv_tok_test");

      const exportBtn = findByClass(elements["feed"], "btn-relay-export")[0];
      assert.ok(exportBtn, ".btn-relay-export must render on a bound XML card");
      exportBtn.click();
      await flush();
      const exportPost = fetches.find(f => String(f.url).indexOf("/api/sessions/s1/relay/export") >= 0);
      assert.ok(exportPost, "export must POST /api/sessions/s1/relay/export");
      assert.strictEqual(exportPost.opts.headers["X-Requested-With"], "brain-viewer");
      assert.ok(copied.indexOf("Execute relay handoff tasks/.relay/inbox/hoff_1.xml") >= 0);
      const exportIcon = (exportBtn.children || []).find(c => String(c.className || "").indexOf("bi-check2") >= 0);
      assert.ok(exportIcon, "successful export swaps the icon to bi-check2");

      exportStatus = 409;
      exportBtn.click();
      await flush();
      assert.strictEqual(elements["relay-error"].hidden, false);
      assert.strictEqual(elements["relay-error"].textContent, "Implementation XML requires explicit Manager 'Approved' turn");
      assert.strictEqual(exportBtn.classList.contains("is-error"), true);
      assert.strictEqual(exportBtn.disabled, false);

      elements["toggle-notify-enabled"].checked = true;
      elements["toggle-notify-enabled"].dispatch("change");
      const notesBefore = notes.length;
      emitSse("done", { session_id: "s1", stop_reason: "end_turn", classification: { gate_required: true, gate_label: "Plan ready for approval" }, message: { message_id: "m-gate", role: "assistant", content: "plan", seq: 2 } });
      emitSse("relay_gate", { session_id: "s1", project_slug: "proj", gate_label: "Plan ready for approval", classification: { gate_required: true, gate_label: "Plan ready for approval" } });
      await flush();
      assert.strictEqual(notes.length, notesBefore + 1);
      assert.strictEqual(notes[notes.length - 1].title, "[proj] Plan ready for approval");
      assert.strictEqual(elements["relay-gate-badge"].hidden, false);

      const s2Btn = findByClass(elements["session-tabs"], "session-tab-btn").find(btn => String(btn.textContent || "").indexOf("Two") >= 0 || findByClass(btn, "session-tab-title").some(t => String(t.textContent || "") === "Two"));
      assert.ok(s2Btn, "second session tab must render");
      s2Btn.click();
      await flush();
      assert.strictEqual(elements["relay-gate-badge"].hidden, true);

      elements["btn-relay-settings"].click();
      elements["btn-relay-create-token"].click();
      await flush();
      assert.strictEqual(elements["relay-token-output"].value, "bv_tok_test");
      elements["btn-notify-settings"].click();
      assert.strictEqual(elements["notify-popover"].hidden, false);
      assert.strictEqual(elements["relay-popover"].hidden, false);
      (docListeners.keydown || []).forEach(fn => fn({ key: "Escape", preventDefault() {}, stopPropagation() {} }));
      assert.strictEqual(elements["relay-popover"].hidden, true);
      assert.strictEqual(elements["notify-popover"].hidden, false);
      assert.strictEqual(elements["relay-token-output"].value, "");
      assert.strictEqual(elements["relay-token-output"].hidden, true);

      elements["btn-logout"].click();
      await flush();
      assert.strictEqual(elements["relay-token-output"].value, "");
      assert.strictEqual(elements["relay-popover"].hidden, true);

      assert.strictEqual(elements["relay-project-badge"].innerHTMLWrites, 0);
      console.log("BRAIN_RELAY_STRIP_OK");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
    assert res.returncode == 0, res.stderr + res.stdout
    assert "BRAIN_RELAY_STRIP_OK" in res.stdout, res.stderr + res.stdout


def _implementation_xml(body: str) -> str:
    """Wrap one classifier sample in a line-anchored implementation block."""
    return (
        "<hands_implementation_task>\n"
        f"{body}\n"
        "</hands_implementation_task>\n"
    )


def test_gate_classifier_closure_negation_and_adversarial_bypasses() -> None:
    """Happy, boundary, and adversarial closure classification must fail closed."""
    from gate_classifier import classify_assistant_message

    # Happy: affirmative closure instructions stay closure.
    happy_closure = (
        "Call custom_context_commit_and_clean_task with task_file_path='tasks/completed/513.md'",
        "custom_context_commit_and_clean_task",
        "git mv tasks/qa/513.md tasks/completed/513.md\nSet **Status:** closed",
        "Move to tasks/completed/513.md and mark closed",
    )
    for body in happy_closure:
        classified = classify_assistant_message(_implementation_xml(body))
        assert classified["kind"] == "HANDS_CLOSURE", body
        assert classified["required_approval"] == "closure", body

    # Boundary: negated tool mentions and fail-closed scans stay implementation.
    negated = (
        (
            "Do NOT call custom_context_qa_transition or custom_context_commit_and_clean_task.",
            "plan",
        ),
        ("Never call custom_context_commit_and_clean_task before approval.", None),
        ("Without calling custom_context_commit_and_clean_task, update the memory shard.", None),
        ("Scan tasks/completed/*.md and fail closed on invalid input.", None),
        ("Do NOT move tasks/qa/513.md to tasks/completed/513.md or mark closed.", None),
    )
    for body, approval in negated:
        classified = classify_assistant_message(_implementation_xml(body))
        assert classified["kind"] == "HANDS_IMPLEMENTATION", body
        if approval is not None:
            assert classified["required_approval"] == approval, body

    # Negative: clause breaks and double negatives must not hide a real closure call.
    adversarial = (
        "Do NOT call custom_context_commit_and_clean_task before lint.\n"
        "Step 3: Call custom_context_commit_and_clean_task.",
        "Do NOT call custom_context_qa_transition; call custom_context_commit_and_clean_task.",
        "Do NOT run git commit, instead call custom_context_commit_and_clean_task.",
        "Do NOT run git commit — call custom_context_commit_and_clean_task.",
        "Never skip lint, call custom_context_commit_and_clean_task.",
        "Do not forget to call custom_context_commit_and_clean_task.",
        "Never run git commit and call custom_context_commit_and_clean_task.",
        "Do NOT move tasks/qa/513.md. Move tasks/qa/514.md to tasks/completed/514.md and set status: closed.",
    )
    for body in adversarial:
        classified = classify_assistant_message(_implementation_xml(body))
        assert classified["kind"] == "HANDS_CLOSURE", body


def test_node_viewer_js_relay_reason_delivery_badge_auto_and_login_a11y() -> None:
    """Happy/Boundary/Negative matrix for relay reason, delivery badge, auto loop, and login a11y."""
    import re

    node = shutil.which("node")
    assert node, "node required"
    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
    viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")

    # D8 static contract: hidden workspace stays out of the accessibility tree.
    viewer_tag = index_html.split('id="viewer-view"', 1)[1].split(">", 1)[0]
    assert "hidden" in viewer_tag
    assert 'aria-hidden="true"' in viewer_tag
    assert "inert" in viewer_tag
    assert 'id="relay-delivery-badge"' in index_html
    for tag in re.findall(r"<i\b[^>]*>", index_html):
        if "bi" in tag:
            assert 'aria-hidden="true"' in tag, tag
    assert "relay-delivery-badge" in viewer_js
    assert "data.reason" in viewer_js
    assert ".relay-delivery-badge" in viewer_css
    assert ".is-auto" in viewer_css

    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");
    process.on("unhandledRejection", (e) => { throw e; });

    function makeEl(tag, id) {
      const listeners = {};
      const attrs = {};
      const classes = new Set();
      const el = {
        tagName: String(tag || "div").toUpperCase(),
        id: id || "",
        hidden: false,
        disabled: false,
        checked: false,
        inert: false,
        value: "",
        title: "",
        textContent: "",
        innerHTMLWrites: 0,
        children: [],
        dataset: {},
        style: {},
        className: "",
        listeners,
        classList: {
          add: function () { for (var i = 0; i < arguments.length; i++) classes.add(arguments[i]); },
          remove: function () { for (var i = 0; i < arguments.length; i++) classes.delete(arguments[i]); },
          toggle: (c, f) => (f === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (f ? classes.add(c) : classes.delete(c))),
          contains: c => classes.has(c),
        },
        setAttribute(k, v) { attrs[k] = String(v); },
        getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
        removeAttribute(k) { delete attrs[k]; },
        addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
        removeEventListener() {},
        appendChild(child) { el.children.push(child); child.parentNode = el; return child; },
        replaceChildren(...nodes) { el.children = nodes; },
        querySelector(sel) {
          const want = String(sel || "");
          const walk = (node) => {
            if (!node) return null;
            const cls = String(node.className || "");
            if (want.charAt(0) === "." && cls.split(/\s+/).indexOf(want.slice(1)) >= 0) return node;
            const kids = node.children || [];
            for (let i = 0; i < kids.length; i++) {
              const hit = walk(kids[i]);
              if (hit) return hit;
            }
            return null;
          };
          return walk(el);
        },
        querySelectorAll() { return []; },
        closest() { return null; },
        focus() {},
        click() { (listeners.click || []).forEach(fn => fn({ stopPropagation() {}, preventDefault() {} })); },
        scrollHeight: 48,
      };
      Object.defineProperty(el, "innerHTML", {
        get() { return ""; },
        set() { el.innerHTMLWrites += 1; },
      });
      return el;
    }

    const elements = {};
    [
      "login-view","viewer-view","login-form","login-username","login-password","login-error",
      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
      "btn-focus-mode","btn-fullscreen-toggle","focus-restore-bar","btn-exit-focus","btn-focus-fullscreen",
      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
      "waiting-state","load-older-bar","btn-load-older","load-older-status","feed","jump-latest",
      "composer-form","paste-chips","media-file-input","slash-menu","phrases-menu","chat-input",
      "composer-size","btn-attach-media","btn-record-voice","btn-slash-cmds","btn-paste-clipboard",
      "btn-quick-phrases","btn-send","btn-cancel","selection-comment-popover",
      "btn-notify-settings","notify-popover","notify-permission-status","btn-notify-permission",
      "toggle-notify-enabled","toggle-notify-unfocused","toggle-notify-sound","toggle-notify-preview",
      "btn-notify-test","btn-relay-settings","relay-popover","relay-status-bar","relay-project-badge",
      "relay-gate-badge","relay-delivery-badge","relay-paused-badge","btn-relay-pause",
      "relay-project-root","relay-mode-select","relay-driver-select","relay-tmux-session",
      "relay-tmux-window","relay-hands-cli","relay-auto-spawn","relay-telegram-ping","relay-error",
      "btn-relay-save","btn-relay-unbind","btn-relay-create-token","relay-token-output","bv-a11y-status",
      "btn-install-app","btn-font-dec","btn-font-reset","btn-font-inc","btn-selection-comment",
      "selection-comment-editor","selection-comment-location","selection-comment-quote",
      "selection-comment-input","selection-comment-error","btn-selection-comment-save",
      "btn-selection-comment-cancel","review-comments-tray","review-comments-count",
      "btn-clear-review-comments","review-comments-list","voice-tray","voice-rec-dot","voice-status",
      "voice-timer","voice-preview-audio","voice-meta","voice-clips-list","btn-voice-add",
      "btn-voice-download","voice-count-badge","btn-voice-stop","btn-voice-cancel","btn-voice-delete",
      "btn-voice-send"
    ].forEach(id => { elements[id] = makeEl("div", id); });
    elements["relay-delivery-badge"].hidden = true;
    elements["relay-gate-badge"].hidden = true;
    elements["relay-error"].hidden = true;
    elements["viewer-view"].hidden = true;
    elements["viewer-view"].inert = true;
    elements["viewer-view"].setAttribute("aria-hidden", "true");

    const esInstances = [];
    const autoSession = {
      session_id: "s1", harness: "agy", title: "One", updated_at: "2026-12-26T00:00:02Z",
      config_options: [], meta: {}, pinned: false, archived: false,
      project_root: "/tmp/proj", project_slug: "proj", relay_mode: "auto",
      relay_paused: false, auto_hotfix_rounds: 2, hands_target: { driver: "tmux", tmux_session: "cogntive" }
    };
    const otherSession = {
      session_id: "s2", harness: "agy", title: "Two", updated_at: "2026-12-26T00:00:01Z",
      config_options: [], meta: {}, pinned: false, archived: false,
      project_root: "", project_slug: "", relay_mode: "manual", hands_target: {}
    };
    const sessions = [autoSession, otherSession];
    const sandbox = {
      console, URL, URLSearchParams, Map, Set, Date, Promise, JSON, encodeURIComponent, TextEncoder,
      AbortController: class { constructor() { this.signal = {}; } abort() {} },
      setTimeout, clearTimeout, setInterval: () => 1, clearInterval() {},
      requestAnimationFrame: fn => { fn(); return 1; },
      cancelAnimationFrame() {},
      localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
      addEventListener() {},
      navigator: {
        clipboard: { writeText: () => Promise.resolve() },
        serviceWorker: { register: () => Promise.resolve({}) },
      },
      Notification: function () {},
      BrainViewerSegmenter: { segmentBrainOutput: (c) => [{ type: "markdown", raw: String(c || "") }] },
      BrainViewerMarkdown: {
        renderSafeMarkdown: (c) => String(c || ""),
        sanitizeHtmlAllowlist: (h) => String(h || ""),
        detectTextDirection: () => "ltr",
      },
      document: {
        title: "Brain ACP Chat",
        hidden: true,
        visibilityState: "hidden",
        hasFocus() { return false; },
        documentElement: { style: { setProperty() {} }, classList: { add() {}, remove() {}, contains() { return false; } }, setAttribute() {} },
        body: { appendChild() {}, classList: { add() {}, remove() {}, contains() { return false; } } },
        getElementById: id => elements[id] || null,
        querySelector: () => null,
        querySelectorAll: () => [],
        createElement: (tag) => makeEl(tag),
        createTextNode: (t) => ({ textContent: String(t), appendData() {} }),
        addEventListener() {},
      },
      window: null,
      fetch: (url) => {
        const path = String(url);
        if (path === "/api/session") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
        }
        if (path === "/api/harnesses") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
        }
        if (path === "/api/sessions") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions })) });
        }
        if (path === "/api/logout") {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
        }
        if (path.indexOf("/api/sessions/s2") === 0) {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: otherSession, messages: [], commands: [], has_more: false, oldest_seq: null, total_messages: 0, in_flight: false, active_gate: null })) });
        }
        if (path.indexOf("/api/sessions/s1") === 0) {
          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session: autoSession, messages: [], commands: [], has_more: false, oldest_seq: null, total_messages: 0, in_flight: false, active_gate: null })) });
        }
        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
      },
      EventSource: function EventSource() {
        this.listeners = {};
        esInstances.push(this);
        this.addEventListener = function (name, fn) { (this.listeners[name] = this.listeners[name] || []).push(fn); };
        this.close = function () {};
      },
      matchMedia: () => ({ matches: false, addEventListener() {} }),
    };
    sandbox.Notification.permission = "denied";
    sandbox.window = sandbox;
    sandbox.globalThis = sandbox;
    sandbox.window.localStorage = sandbox.localStorage;
    sandbox.window.addEventListener = sandbox.addEventListener;
    sandbox.window.matchMedia = sandbox.matchMedia;
    sandbox.window.Notification = sandbox.Notification;
    sandbox.window.BrainViewerSegmenter = sandbox.BrainViewerSegmenter;
    sandbox.window.BrainViewerMarkdown = sandbox.BrainViewerMarkdown;
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);

    const flush = async () => { for (let i = 0; i < 20; i++) await new Promise(r => setImmediate(r)); };
    function findByClass(root, cls) {
      const hits = [];
      const walk = (node) => {
        if (!node) return;
        const names = String(node.className || "").split(/\s+/);
        if (names.indexOf(cls) >= 0) hits.push(node);
        (node.children || []).forEach(walk);
      };
      walk(root);
      return hits;
    }
    function emitSse(name, data) {
      const es = esInstances[esInstances.length - 1];
      assert(es, "sse missing");
      (es.listeners[name] || []).forEach(fn => fn({ data: JSON.stringify(data) }));
    }

    (async () => {
      await flush();
      // D8 chat state after authenticated boot.
      assert.strictEqual(elements["login-view"].hidden, true);
      assert.strictEqual(elements["login-view"].getAttribute("aria-hidden"), "true");
      assert.strictEqual(elements["login-view"].inert, true);
      assert.strictEqual(elements["viewer-view"].hidden, false);
      assert.notStrictEqual(elements["viewer-view"].getAttribute("aria-hidden"), "true");
      assert.strictEqual(elements["viewer-view"].inert, false);

      // D4 happy: auto session shows is-auto and loop count.
      assert.strictEqual(elements["relay-project-badge"].classList.contains("is-auto"), true);
      assert.ok(String(elements["relay-project-badge"].textContent).indexOf("· loop 2/3") >= 0);

      // D4 boundary: pause removes is-auto.
      emitSse("relay_state", { session_id: "s1", session: Object.assign({}, autoSession, { relay_paused: true, relay_pause_reason: "spin" }) });
      await flush();
      assert.strictEqual(elements["relay-project-badge"].classList.contains("is-auto"), false);
      emitSse("relay_state", { session_id: "s1", session: autoSession });
      await flush();

      // D2 happy + XSS negative: non-empty gate_label overrides empty classification label.
      const gateLabel = "Relay delivery failed: <img src=x> tmux pane missing";
      const reason = "<script>alert(1)</script> tmux pane missing";
      emitSse("relay_gate", {
        session_id: "s1",
        classification: { kind: "HANDS_DISCOVERY", gate_required: false, gate_label: "" },
        gate_label: gateLabel,
        reason: reason,
      });
      await flush();
      assert.strictEqual(elements["relay-gate-badge"].hidden, false);
      assert.strictEqual(elements["relay-gate-badge"].textContent, gateLabel);
      assert.strictEqual(elements["relay-gate-badge"].innerHTMLWrites, 0);
      assert.strictEqual(elements["relay-error"].hidden, false);
      assert.strictEqual(elements["relay-error"].textContent, reason);
      assert.strictEqual(elements["relay-error"].innerHTMLWrites, 0);
      const announced = String(elements["bv-a11y-status"].textContent || "");
      assert.ok(announced.indexOf(gateLabel) >= 0);
      assert.ok(announced.indexOf(reason) >= 0);

      // D3 happy delivery clears stale gate and error, then shows target and handoff id.
      emitSse("relay_handoff", {
        session_id: "s1",
        tmux_delivered: true,
        tmux_target: "cogntive:agent",
        handoff: { handoff_id: "hoff_abc123" },
        inbox_relpath: "tasks/.relay/inbox/hoff_abc123.xml",
      });
      await flush();
      assert.strictEqual(elements["relay-delivery-badge"].hidden, false);
      assert.strictEqual(elements["relay-delivery-badge"].textContent, "Delivered · cogntive:agent (hoff_abc123)");
      assert.strictEqual(elements["relay-delivery-badge"].title, "Delivered · cogntive:agent (hoff_abc123)");
      assert.strictEqual(elements["relay-error"].hidden, true);
      assert.strictEqual(elements["relay-gate-badge"].hidden, true);

      // D3 session isolation: switching sessions clears the delivery badge.
      const s2Btn = findByClass(elements["session-tabs"], "session-tab-btn").find(btn => String(btn.textContent || "").indexOf("Two") >= 0 || findByClass(btn, "session-tab-title").some(t => String(t.textContent || "") === "Two"));
      assert.ok(s2Btn, "second session tab must render");
      s2Btn.click();
      await flush();
      assert.strictEqual(elements["relay-delivery-badge"].hidden, true);
      assert.strictEqual(elements["relay-delivery-badge"].textContent, "");

      // Return to the auto session before the fallback case.
      const s1Btn = findByClass(elements["session-tabs"], "session-tab-btn").find(btn => String(btn.textContent || "").indexOf("One") >= 0 || findByClass(btn, "session-tab-title").some(t => String(t.textContent || "") === "One"));
      assert.ok(s1Btn, "first session tab must render");
      s1Btn.click();
      await flush();

      // D3 fallback keeps the warning and shows the exported handoff id.
      emitSse("relay_handoff", {
        session_id: "s1",
        tmux_delivered: false,
        tmux_warning: "pane busy",
        handoff: { handoff_id: "hoff_abc123" },
        inbox_relpath: "tasks/.relay/inbox/hoff_abc123.xml",
      });
      await flush();
      assert.strictEqual(elements["relay-delivery-badge"].hidden, false);
      assert.strictEqual(elements["relay-delivery-badge"].textContent, "Exported · hoff_abc123");
      assert.strictEqual(elements["relay-error"].textContent, "pane busy");

      // D8 logout restores the login tree and hides the workspace.
      elements["btn-logout"].click();
      await flush();
      assert.strictEqual(elements["login-view"].hidden, false);
      assert.notStrictEqual(elements["login-view"].getAttribute("aria-hidden"), "true");
      assert.strictEqual(elements["login-view"].inert, false);
      assert.strictEqual(elements["viewer-view"].hidden, true);
      assert.strictEqual(elements["viewer-view"].getAttribute("aria-hidden"), "true");
      assert.strictEqual(elements["viewer-view"].inert, true);

      console.log("BRAIN_RELAY_FEEDBACK_OK");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
    assert res.returncode == 0, res.stderr + res.stdout
    assert "BRAIN_RELAY_FEEDBACK_OK" in res.stdout, res.stderr + res.stdout


def test_hands_working_lamp_lifecycle_and_show_login_cleanup() -> None:
    """Hands Working lamp starts, hydrates, ignores foreign sessions, and clears on login."""
    node = shutil.which("node")
    assert node, "node required"
    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");

    function makeEl(tag, id) {
      const listeners = {};
      const classes = new Set();
      const attrs = {};
      const el = {
        tagName: String(tag || "div").toUpperCase(),
        id: id || "",
        hidden: false,
        disabled: false,
        checked: false,
        inert: false,
        value: "",
        title: "",
        textContent: "",
        innerHTMLWrites: 0,
        children: [],
        dataset: {},
        style: {},
        className: "",
        listeners,
        classList: {
          add: function () { for (var i = 0; i < arguments.length; i++) classes.add(arguments[i]); },
          remove: function () { for (var i = 0; i < arguments.length; i++) classes.delete(arguments[i]); },
          toggle: (c, f) => (f === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (f ? classes.add(c) : classes.delete(c))),
          contains: c => classes.has(c),
        },
        setAttribute(k, v) { attrs[k] = String(v); },
        getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
        removeAttribute(k) { delete attrs[k]; },
        addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
        removeEventListener() {},
        appendChild(child) { el.children.push(child); child.parentNode = el; return child; },
        replaceChildren(...nodes) { el.children = nodes; },
        querySelector() { return null; },
        querySelectorAll() { return []; },
        closest() { return null; },
        focus() {},
        click() { (listeners.click || []).forEach(fn => fn({ stopPropagation() {}, preventDefault() {} })); },
        scrollHeight: 48,
      };
      Object.defineProperty(el, "innerHTML", {
        get() { return ""; },
        set() { el.innerHTMLWrites += 1; },
      });
      return el;
    }

    const elements = {};
    [
      "login-view","viewer-view","login-form","login-username","login-password","login-error",
      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
      "btn-focus-mode","btn-fullscreen-toggle","focus-restore-bar","btn-exit-focus","btn-focus-fullscreen",
      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
      "waiting-state","load-older-bar","btn-load-older","load-older-status","feed","jump-latest",
      "composer-form","paste-chips","media-file-input","slash-menu","phrases-menu","chat-input",
      "composer-size","btn-attach-media","btn-record-voice","btn-slash-cmds","btn-paste-clipboard",
      "btn-quick-phrases","btn-send","btn-cancel","selection-comment-popover",
      "btn-notify-settings","notify-popover","notify-permission-status","btn-notify-permission",
      "toggle-notify-enabled","toggle-notify-unfocused","toggle-notify-sound","toggle-notify-preview",
      "btn-notify-test","btn-relay-settings","relay-popover","relay-status-bar","relay-project-badge",
      "relay-gate-badge","relay-delivery-badge","relay-working-badge","relay-working-text","relay-paused-badge","btn-relay-pause",
      "relay-project-root","relay-mode-select","relay-driver-select","relay-tmux-session",
      "relay-tmux-window","relay-hands-cli","relay-auto-spawn","relay-telegram-ping","relay-error",
      "btn-relay-save","btn-relay-unbind","btn-relay-create-token","relay-token-output","bv-a11y-status",
      "btn-install-app","btn-font-dec","btn-font-reset","btn-font-inc","btn-selection-comment",
      "selection-comment-editor","selection-comment-location","selection-comment-quote",
      "selection-comment-input","selection-comment-error","btn-selection-comment-save",
      "btn-selection-comment-cancel","review-comments-tray","review-comments-count",
      "btn-clear-review-comments","review-comments-list","voice-tray","voice-rec-dot","voice-status",
      "voice-timer","voice-preview-audio","voice-meta","voice-clips-list","btn-voice-add",
      "btn-voice-download","voice-count-badge","btn-voice-stop","btn-voice-cancel","btn-voice-delete",
      "btn-voice-send"
    ].forEach(id => { elements[id] = makeEl("div", id); });
    elements["relay-delivery-badge"].hidden = true;
    elements["relay-working-badge"].hidden = true;
    elements["relay-gate-badge"].hidden = true;
    elements["relay-error"].hidden = true;
    elements["viewer-view"].hidden = true;

    const intervals = [];
    const esInstances = [];
    const fetchUrls = [];
    const session = {
      session_id: "s1", harness: "agy", title: "One", updated_at: "2026-12-26T00:00:02Z",
      config_options: [], meta: {}, pinned: false, archived: false,
      project_root: "/tmp/proj", project_slug: "proj", relay_mode: "auto",
      relay_paused: false, auto_hotfix_rounds: 0, hands_target: { driver: "inbox" }
    };
    const other = {
      session_id: "s2", harness: "agy", title: "Two", updated_at: "2026-12-26T00:00:01Z",
      config_options: [], meta: {}, pinned: false, archived: false,
      project_root: "", project_slug: "", relay_mode: "manual", hands_target: {}
    };
    const activeHandoff = { handoff_id: "hoff_live01", status: "delivered", created_at: Date.now() - 65000, session_id: "s1" };
    const sandbox = {
      console, URL, URLSearchParams, Map, Set, Date, Promise, JSON, encodeURIComponent, TextEncoder,
      AbortController: class { constructor() { this.signal = {}; } abort() {} },
      setTimeout, clearTimeout,
      setInterval: (fn) => { const id = intervals.length + 1; intervals.push({ id, fn, cleared: false }); return id; },
      clearInterval: (id) => { intervals.forEach(item => { if (item.id === id) item.cleared = true; }); },
      requestAnimationFrame: fn => { fn(); return 1; },
      cancelAnimationFrame() {},
      localStorage: { getItem: () => null, setItem() {}, removeItem() {} },
      addEventListener() {},
      navigator: { clipboard: { writeText: () => Promise.resolve() }, serviceWorker: { register: () => Promise.resolve({}) } },
      Notification: function () {},
      BrainViewerSegmenter: { segmentBrainOutput: (c) => [{ type: "markdown", raw: String(c || "") }] },
      BrainViewerMarkdown: {
        renderSafeMarkdown: (c) => String(c || ""),
        sanitizeHtmlAllowlist: (h) => String(h || ""),
        detectTextDirection: () => "ltr",
      },
      document: {
        title: "Brain ACP Chat",
        hidden: true,
        visibilityState: "hidden",
        hasFocus() { return false; },
        documentElement: { style: { setProperty() {} }, classList: { add() {}, remove() {}, contains() { return false; } }, setAttribute() {} },
        body: { appendChild() {}, classList: { add() {}, remove() {}, contains() { return false; } } },
        getElementById: id => elements[id] || null,
        querySelector: () => null,
        querySelectorAll: () => [],
        createElement: (tag) => makeEl(tag),
        createTextNode: (t) => ({ textContent: String(t), appendData() {} }),
        addEventListener() {},
      },
      window: null,
      fetch: (url) => {
        const path = String(url);
        fetchUrls.push(path);
        const json = (body) => Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify(body)) });
        if (path === "/api/session") return json({ authenticated: true, username: "admin" });
        if (path === "/api/harnesses") return json({ harnesses: [{ id: "agy", label: "Agy", available: true }] });
        if (path === "/api/sessions") return json({ sessions: [session, other] });
        if (path === "/api/logout") return json({});
        if (path.indexOf("/api/sessions/s1/relay") === 0) return json({ session_id: "s1", active_handoff: activeHandoff });
        if (path.indexOf("/api/sessions/s1") === 0) {
          return json({ session: session, messages: [], commands: [], has_more: false, oldest_seq: null, total_messages: 0, in_flight: false, active_gate: null, active_handoff: activeHandoff });
        }
        if (path.indexOf("/api/sessions/s2") === 0) {
          return json({ session: other, messages: [], commands: [], has_more: false, oldest_seq: null, total_messages: 0, in_flight: false, active_gate: null, active_handoff: null });
        }
        if (path.indexOf("/prompt") >= 0) return Promise.resolve({ ok: true, status: 202, text: () => Promise.resolve(JSON.stringify({ turn_id: "t1" })) });
        return json({});
      },
      EventSource: function EventSource() {
        this.listeners = {};
        esInstances.push(this);
        this.addEventListener = function (name, fn) { (this.listeners[name] = this.listeners[name] || []).push(fn); };
        this.close = function () {};
      },
      matchMedia: () => ({ matches: false, addEventListener() {} }),
    };
    sandbox.Notification.permission = "denied";
    sandbox.window = sandbox;
    sandbox.globalThis = sandbox;
    sandbox.window.localStorage = sandbox.localStorage;
    sandbox.window.addEventListener = sandbox.addEventListener;
    sandbox.window.matchMedia = sandbox.matchMedia;
    sandbox.window.Notification = sandbox.Notification;
    sandbox.window.BrainViewerSegmenter = sandbox.BrainViewerSegmenter;
    sandbox.window.BrainViewerMarkdown = sandbox.BrainViewerMarkdown;
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);

    const flush = async () => { for (let i = 0; i < 24; i++) await new Promise(r => setImmediate(r)); };
    function emitSse(name, data) {
      const es = esInstances[esInstances.length - 1];
      assert(es, "sse missing");
      (es.listeners[name] || []).forEach(fn => fn({ data: JSON.stringify(data) }));
    }
    function findByClass(root, cls) {
      const hits = [];
      const walk = (node) => {
        if (!node) return;
        const names = String(node.className || "").split(/\s+/);
        if (names.indexOf(cls) >= 0) hits.push(node);
        (node.children || []).forEach(walk);
      };
      walk(root);
      return hits;
    }

    (async () => {
      await flush();
      const badge = elements["relay-working-badge"];
      const text = elements["relay-working-text"];
      assert.strictEqual(badge.hidden, false);
      assert.strictEqual(badge.classList.contains("is-working"), true);
      assert.ok(/\d{2}:\d{2}/.test(String(text.textContent || "")));
      assert.strictEqual(text.innerHTMLWrites, 0);
      // M1: session selection hydrates from GET /api/sessions/{id} and must not race a second /relay read.
      assert.strictEqual(fetchUrls.some(path => path.indexOf("/relay") >= 0), false);
      assert.match(String(text.textContent || ""), /01:0[4-7]/);
      assert.strictEqual(String(badge.title || ""), String(text.textContent || ""));

      const beforeForeign = String(text.textContent || "");
      emitSse("relay_handoff", {
        session_id: "s2",
        handoff: { handoff_id: "hoff_foreign", status: "delivered", created_at: Date.now() },
        tmux_delivered: true,
      });
      await flush();
      assert.strictEqual(String(text.textContent || ""), beforeForeign);

      // M3: foreign or missing ack session_id must not settle the active lamp.
      emitSse("relay_handoff_acked", {
        session_id: "s2",
        handoff_id: "hoff_live01",
        status: "acked",
        error: "",
        handoff: activeHandoff,
      });
      emitSse("relay_handoff_acked", {
        handoff_id: "hoff_live01",
        status: "acked",
      });
      await flush();
      assert.strictEqual(badge.classList.contains("is-working"), true);
      assert.strictEqual(String(text.textContent || ""), beforeForeign);

      emitSse("relay_handoff_acked", {
        session_id: "s1",
        handoff_id: "hoff_live01",
        status: "acked",
        error: "",
        spin_detected: false,
        handoff: activeHandoff,
      });
      await flush();
      assert.strictEqual(badge.classList.contains("is-acked"), true);
      assert.strictEqual(String(text.textContent || ""), "Hands replied · hoff_live01");
      assert.ok(intervals.some(item => item.cleared));

      elements["chat-input"].value = "next prompt";
      (elements["composer-form"].listeners.submit || []).forEach(fn => fn({ preventDefault() {} }));
      await flush();
      assert.strictEqual(badge.hidden, true);

      emitSse("relay_handoff", {
        session_id: "s1",
        handoff: { handoff_id: "hoff_live02", status: "exported", created_at: Date.now() },
        tmux_delivered: false,
      });
      await flush();
      assert.strictEqual(badge.hidden, false);
      assert.strictEqual(badge.classList.contains("is-working"), true);

      emitSse("relay_handoff_acked", {
        session_id: "s1",
        handoff_id: "hoff_live02",
        status: "failed",
        error: "pane refused",
        spin_detected: false,
        handoff: { handoff_id: "hoff_live02", status: "failed" },
      });
      await flush();
      assert.strictEqual(badge.classList.contains("is-failed"), true);
      assert.strictEqual(String(text.textContent || ""), "Hands failed · pane refused");

      // M2: ISO-8601 created_at must keep a real elapsed clock, and invalid stamps stay 00:00.
      emitSse("relay_handoff", {
        session_id: "s1",
        handoff: {
          handoff_id: "hoff_iso",
          status: "delivered",
          created_at: new Date(Date.now() - 65000).toISOString(),
        },
        tmux_delivered: true,
      });
      await flush();
      assert.match(String(text.textContent || ""), /01:0[4-7]/);
      assert.strictEqual(String(text.textContent || "").indexOf("NaN"), -1);

      emitSse("relay_handoff", {
        session_id: "s1",
        handoff: { handoff_id: "hoff_bad", status: "delivered", created_at: "not-a-time" },
        tmux_delivered: true,
      });
      await flush();
      assert.strictEqual(String(text.textContent || ""), "Hands working · 00:00");
      assert.strictEqual(String(text.textContent || "").indexOf("NaN"), -1);

      emitSse("relay_handoff", {
        session_id: "s1",
        handoff: { handoff_id: "hoff_fallback", status: "inbox_fallback", error: "" },
        tmux_warning: "unsafe pane",
        tmux_delivered: false,
      });
      await flush();
      assert.strictEqual(badge.classList.contains("is-failed"), true);
      assert.ok(String(text.textContent || "").indexOf("unsafe pane") >= 0);
      assert.ok(intervals.some(item => item.cleared));

      const tabs = findByClass(elements["session-tabs"], "session-tab-btn");
      assert.ok(tabs.length >= 1, "session tabs must render");
      // Force a delivery badge, then switch sessions and confirm both badges clear.
      elements["relay-delivery-badge"].hidden = false;
      elements["relay-delivery-badge"].textContent = "Delivered · hoff_live02";
      const otherBtn = tabs.find(btn => String(btn.textContent || "").indexOf("Two") >= 0) || tabs[tabs.length - 1];
      otherBtn.click();
      await flush();
      assert.strictEqual(badge.hidden, true);
      assert.strictEqual(elements["relay-delivery-badge"].hidden, true);

      emitSse("relay_handoff", {
        session_id: "s1",
        handoff: { handoff_id: "hoff_back", status: "delivered", created_at: Date.now() },
        tmux_delivered: true,
        tmux_target: "cog:hands",
      });
      await flush();
      elements["btn-logout"].click();
      await flush();
      assert.strictEqual(badge.hidden, true);
      assert.strictEqual(elements["relay-delivery-badge"].hidden, true);
      console.log("HANDS_WORKING_LAMP_OK");
    })().catch(err => { console.error(err); process.exit(1); });
    """
    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
    assert res.returncode == 0, res.stderr + res.stdout
    assert "HANDS_WORKING_LAMP_OK" in res.stdout, res.stderr + res.stdout


def test_static_assets_v21_and_hidden_login_a11y_css_guard() -> None:
    """Static assets use ?v=21 and the hidden login workspace stays out of the layout."""
    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
    viewer_css = (STATIC / "viewer.css").read_text(encoding="utf-8")
    sw_js = (STATIC / "sw.js").read_text(encoding="utf-8")
    assert "?v=21" in index_html
    assert "?v=20" not in index_html
    assert "?v=21" in sw_js
    assert "?v=20" not in sw_js
    badge = index_html.split('id="relay-working-badge"', 1)[1].split(">", 1)[0]
    assert 'role="status"' in badge
    assert 'aria-live="polite"' in badge
    assert "[hidden]" in viewer_css
    assert "#viewer-view[hidden]" in viewer_css
    assert ".chat-workspace[hidden]" in viewer_css
    guard = viewer_css.split("#viewer-view[hidden]", 1)[1].split("}", 1)[0]
    assert "display: none !important" in guard
    # M4: generated Bootstrap icon content inside a hidden workspace must be suppressed.
    assert "[hidden] .bi::before" in viewer_css
    assert "#viewer-view[hidden] .bi::before" in viewer_css
    assert ".chat-workspace[hidden] .bi::before" in viewer_css
    icon_guard = viewer_css.split("[hidden] .bi::before", 1)[1].split("}", 1)[0]
    assert "content: none !important" in icon_guard
    assert "display: none !important" in icon_guard
    assert "prefers-reduced-motion: reduce" in viewer_css
    reduced = viewer_css.rsplit("prefers-reduced-motion: reduce", 1)[1]
    assert ".relay-working-dot" in reduced
    assert "animation: none" in reduced or "animation:none" in reduced


def test_closure_provenance_allows_approval_after_blocked_closure_and_blocks_replays(
    tmp_path: Path,
) -> None:
    """A blocked closure must not hide PO review, and authorized closure stays single-use."""
    from concurrent.futures import ThreadPoolExecutor

    from gate_classifier import classify_assistant_message
    from relay import verify_export_provenance

    closure_xml = (
        "<hands_implementation_task>\n"
        "custom_context_commit_and_clean_task tasks/completed/ closed\n"
        "</hands_implementation_task>"
    )
    impl_xml = (
        "<hands_implementation_task>\n"
        "<execution_phase>wire</execution_phase>\n"
        "</hands_implementation_task>"
    )
    hotfix_xml = (
        "VERDICT: QA_REJECTED\n"
        "<hands_implementation_task>\n"
        "<execution_phase>hotfix</execution_phase>\n"
        "</hands_implementation_task>"
    )

    def _export(client, sid, message_id):
        return client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": message_id},
            headers={"X-Requested-With": "brain-viewer"},
        )

    project = _make_bound_project(tmp_path, "closure-b2")
    app, _users, _conns, _procs, _mods = _make_test_app(tmp_path)
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        _login_cookie(client)
        created = client.post("/api/sessions", json={"harness": "agy", "title": "Closure"})
        sid = created.json()["session"]["session_id"]
        bound = client.patch(f"/api/sessions/{sid}", json={"project_root": str(project)})
        assert bound.status_code == 200, bound.text
        store = app.state.store

        # Happy: Hands approval and a blocked closure do not consume the later Manager approval.
        store.append_message(
            sid, "assistant", "PO_REVIEW_PENDING", sender="system", gate_state="HUMAN_GATE_PO_REVIEW"
        )
        store.append_message(sid, "user", "Approved for closure", sender="hands")
        blocked = store.append_message(
            sid,
            "assistant",
            closure_xml,
            sender="system",
            gate_state="HANDS_CLOSURE",
            xml_count=1,
        )
        assert _export(client, sid, blocked["message_id"]).status_code == 409
        store.append_message(sid, "user", "Approved for closure", sender="manager")
        allowed = store.append_message(
            sid,
            "assistant",
            closure_xml,
            sender="system",
            gate_state="HANDS_CLOSURE",
            xml_count=1,
        )
        ok_close = _export(client, sid, allowed["message_id"])
        assert ok_close.status_code == 200, ok_close.text

        # Negative: replay after an authorized closure stays blocked, even with a second literal.
        replay = store.append_message(
            sid,
            "assistant",
            closure_xml,
            sender="system",
            gate_state="HANDS_CLOSURE",
            xml_count=1,
        )
        assert _export(client, sid, replay["message_id"]).status_code == 409
        store.append_message(sid, "user", "Approved for closure", sender="manager")
        replay_after_literal = store.append_message(
            sid,
            "assistant",
            closure_xml,
            sender="system",
            gate_state="HANDS_CLOSURE",
            xml_count=1,
        )
        assert _export(client, sid, replay_after_literal["message_id"]).status_code == 409

    # Boundary: repeated blocked closures still allow a later Close task.
    boundary_root = tmp_path / "boundary"
    boundary_root.mkdir()
    boundary_project = _make_bound_project(boundary_root, "closure-boundary")
    boundary_app, *_rest = _make_test_app(boundary_root)
    with TestClient(boundary_app, base_url="http://127.0.0.1:8110") as client:
        _login_cookie(client)
        created = client.post("/api/sessions", json={"harness": "agy", "title": "Boundary"})
        sid = created.json()["session"]["session_id"]
        assert (
            client.patch(
                f"/api/sessions/{sid}", json={"project_root": str(boundary_project)}
            ).status_code
            == 200
        )
        store = boundary_app.state.store
        store.append_message(
            sid, "assistant", "PO_REVIEW_PENDING", sender="system", gate_state="HUMAN_GATE_PO_REVIEW"
        )
        for _ in range(2):
            blocked = store.append_message(
                sid,
                "assistant",
                closure_xml,
                sender="system",
                gate_state="HANDS_CLOSURE",
                xml_count=1,
            )
            assert _export(client, sid, blocked["message_id"]).status_code == 409
        store.append_message(sid, "user", "Close task", sender="manager")
        allowed = store.append_message(
            sid,
            "assistant",
            closure_xml,
            sender="system",
            gate_state="HANDS_CLOSURE",
            xml_count=1,
        )
        assert _export(client, sid, allowed["message_id"]).status_code == 200

    # Boundary: synthetic dicts may omit message_id on preceding rows.
    classification = classify_assistant_message(closure_xml)
    valid_msgs = [
        {
            "role": "assistant",
            "content": "PO_REVIEW_PENDING",
            "gate_state": "HUMAN_GATE_PO_REVIEW",
        },
        {"role": "user", "sender": "manager", "content": "Approved for closure"},
        {
            "message_id": "close-1",
            "role": "assistant",
            "content": closure_xml,
            "gate_state": "HANDS_CLOSURE",
        },
    ]
    ok, reason, approved_by = verify_export_provenance(classification, valid_msgs, "close-1")
    assert ok is True
    assert reason is None
    assert approved_by is None
    denied_msgs = [
        {
            "role": "assistant",
            "content": "PO_REVIEW_PENDING",
            "gate_state": "HUMAN_GATE_PO_REVIEW",
        },
        {
            "message_id": "close-2",
            "role": "assistant",
            "content": closure_xml,
            "gate_state": "HANDS_CLOSURE",
        },
    ]
    denied_ok, denied_reason, _denied_by = verify_export_provenance(
        classification, denied_msgs, "close-2"
    )
    assert denied_ok is False
    assert "PO_REVIEW_PENDING" in (denied_reason or "")

    # Negative: implementation, hotfix, and a self-approving closure each invalidate the old review.
    negative_cases = (
        ("impl", impl_xml, "HANDS_IMPLEMENTATION", True, "Approved for closure"),
        ("hotfix", hotfix_xml, "HANDS_HOTFIX", True, "Approved for closure"),
        (
            "self",
            "PO_REVIEW_PENDING\n" + closure_xml,
            "HANDS_CLOSURE",
            False,
            "Close task",
        ),
    )
    for name, content, gate_state, seed_po, literal in negative_cases:
        case_root = tmp_path / name
        case_root.mkdir()
        case_project = _make_bound_project(case_root, f"closure-{name}")
        case_app, *_ignored = _make_test_app(case_root)
        with TestClient(case_app, base_url="http://127.0.0.1:8110") as client:
            _login_cookie(client)
            created = client.post("/api/sessions", json={"harness": "agy", "title": name})
            sid = created.json()["session"]["session_id"]
            assert (
                client.patch(
                    f"/api/sessions/{sid}", json={"project_root": str(case_project)}
                ).status_code
                == 200
            )
            store = case_app.state.store
            if seed_po:
                store.append_message(
                    sid,
                    "assistant",
                    "PO_REVIEW_PENDING",
                    sender="system",
                    gate_state="HUMAN_GATE_PO_REVIEW",
                )
            store.append_message(
                sid,
                "assistant",
                content,
                sender="system",
                gate_state=gate_state,
                xml_count=1,
            )
            store.append_message(sid, "user", literal, sender="manager")
            nxt = store.append_message(
                sid,
                "assistant",
                closure_xml,
                sender="system",
                gate_state="HANDS_CLOSURE",
                xml_count=1,
            )
            assert _export(client, sid, nxt["message_id"]).status_code == 409, name

    # Concurrency: pure provenance checks stay deterministic across threads.
    valid_classification = classify_assistant_message(closure_xml)
    replay_msgs = valid_msgs + [
        {
            "message_id": "close-replay",
            "role": "assistant",
            "content": closure_xml,
            "gate_state": "HANDS_CLOSURE",
        }
    ]

    def _check(kind: str) -> bool:
        if kind == "valid":
            ok_flag, _reason, _by = verify_export_provenance(
                valid_classification, valid_msgs, "close-1"
            )
            return ok_flag is True
        ok_flag, _reason, _by = verify_export_provenance(
            valid_classification, replay_msgs, "close-replay"
        )
        return ok_flag is False

    with ThreadPoolExecutor(max_workers=8) as pool:
        outcomes = list(pool.map(_check, ["valid", "replay"] * 8))
    assert outcomes == [True, True] * 8


def test_acp_bridge_references_unified_system_prompt_only(tmp_path, monkeypatch):
    """The ACP bridge must load the unified prompt and never name the retired manual twin."""
    source = (VIEWER_DIR / "acp_bridge.py").read_text(encoding="utf-8")
    assert "system-prompt.manual.md" not in source

    import acp_bridge

    repo = tmp_path / "repo"
    gemini_dir = repo / "harnesses" / "cognitive-lead-gemini"
    gemini_dir.mkdir(parents=True)
    (repo / "system-prompt.md").write_text("unified-prompt\n", encoding="utf-8")
    (gemini_dir / "settings.brain.json").write_text("{}", encoding="utf-8")
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))

    env = acp_bridge._gemini_brain_env(repo)
    assert env["GEMINI_SYSTEM_MD"] == str(repo / "system-prompt.md")


def test_cursor_excluded_from_brain_default_harnesses():
    """cursor-agent acp stays excluded until server-side tool disabling exists."""
    import acp_bridge

    ids = {spec.id for spec in acp_bridge.DEFAULT_HARNESSES}
    assert "cursor" not in ids
    assert {"agy", "opencode", "grok", "gemini"}.issubset(ids)


def test_agy_brain_env_fails_closed_without_zero_tool_agent(tmp_path, monkeypatch):
    """_agy_brain_env requires tools: [] and excludeDefaultComponents: true."""
    import acp_bridge

    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))

    empty_repo = tmp_path / "empty"
    empty_repo.mkdir()
    with pytest.raises(RuntimeError, match="cognitive-brain agent not found"):
        acp_bridge._agy_brain_env(empty_repo)

    agent_dir = empty_repo / "harnesses" / "cognitive-lead-agy" / "agents"
    agent_dir.mkdir(parents=True)
    agent_file = agent_dir / "cognitive-brain.md"
    agent_file.write_text("---\nname: cognitive-brain\ntools: [read]\n---\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="not zero-tool"):
        acp_bridge._agy_brain_env(empty_repo)

    # Spoofed body text must not bypass frontmatter-only validation.
    agent_file.write_text(
        "---\nname: cognitive-brain\ntools: [read]\n---\n"
        "tools: []\nexcludeDefaultComponents: true\n",
        encoding="utf-8",
    )
    with pytest.raises(RuntimeError, match="not zero-tool"):
        acp_bridge._agy_brain_env(empty_repo)

    agent_file.write_text(
        "---\nname: cognitive-brain\ntools: []\nexcludeDefaultComponents: true\n---\n",
        encoding="utf-8",
    )
    assert isinstance(acp_bridge._agy_brain_env(empty_repo), dict)


