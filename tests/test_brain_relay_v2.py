# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""4-category matrix for the clean-room brain_turn v2 relay client."""

from __future__ import annotations

import hashlib
import json
import os
import socket
import stat
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

BRIDGE_DIR = Path(__file__).resolve().parent.parent / "mcp-brain-bridge"
if str(BRIDGE_DIR) not in sys.path:
    sys.path.insert(0, str(BRIDGE_DIR))

import relay_v2
import server as bridge


TOKEN = "bv_tok_test_secret_value_508"


class _Clock:
    """Deterministic monotonic clock. Sleep advances time and records calls."""

    def __init__(self) -> None:
        self.now = 0.0
        self.sleep_calls: list[float] = []

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleep_calls.append(seconds)
        self.now += float(seconds)


def _write_token(path: Path, secret: str = TOKEN, mode: int = 0o600) -> Path:
    path.write_text(secret + "\n", encoding="utf-8")
    os.chmod(path, mode)
    return path


def _project(tmp_path: Path, name: str = "proj") -> Path:
    root = tmp_path / name
    (root / "tasks").mkdir(parents=True)
    return root


def _pre(root: Path, task_id: str | None = None) -> SimpleNamespace:
    return SimpleNamespace(
        project_root=root,
        task_id=task_id,
        history_key=lambda: "relay-test",
    )


def _config(root_token: str = TOKEN, timeout_s: float = 5.0) -> relay_v2.RelayConfig:
    return relay_v2.RelayConfig(
        base_url="http://127.0.0.1:8110",
        token=root_token,
        token_source="test",
        timeout_s=timeout_s,
        max_prompt_chars=400_000,
    )


def _json_response(status: int, payload: dict) -> httpx.Response:
    return httpx.Response(status, json=payload)


def _turn_payload(status: str, content: str = "", message_id: str = "msg_1") -> dict:
    blocks = []
    if "<hands_" in content:
        blocks = [{"tag": "hands", "xml": content}]
    return {
        "turn": {"status": status, "turn_id": "turn_1", "error": "boom"},
        "assistant_message": {"message_id": message_id, "content": content, "role": "assistant"},
        "classification": {
            "kind": "HANDS_DISCOVERY" if "discovery" in content else "CONVERSATION",
            "handoff_kind": "discovery" if "discovery" in content else None,
            "gate_required": "implementation" in content,
            "required_approval": "plan" if "implementation" in content else None,
            "gate_label": "",
            "verdict": None,
            "review_status": None,
            "xml_count": len(blocks),
        },
        "xml_blocks": blocks,
    }


def _run_mock(tmp_path: Path, handler, *, timeout_s: float = 5.0, clock: _Clock | None = None, env=None, shape=None):
    clock = clock or _Clock()
    root = _project(tmp_path)
    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url="http://127.0.0.1:8110")
    environ = {
        "BRAIN_VIEWER_URL": "http://127.0.0.1:8110",
        "BRAIN_VIEWER_TOKEN": TOKEN,
        "BRAIN_RELAY_TIMEOUT_S": str(timeout_s),
    }
    if env:
        environ.update(env)
    try:
        return relay_v2.run_relay_turn(
            user_prompt="relay discover",
            pre=_pre(root),
            requested_root=str(root),
            mode_source="test",
            include_bundle=False,
            include_diff=False,
            context_paths=None,
            stage=None,
            task_candidate_fn=lambda *a, **k: None,
            diff_candidate_fn=lambda *a, **k: None,
            path_candidates_fn=lambda *a, **k: [],
            qa_like_fn=lambda _prompt: False,
            persist_fn=bridge.persist_brain_turn_output,
            shape_fn=shape or (lambda _result: None),
            env=environ,
            http_client=client,
            monotonic_fn=clock.monotonic,
            sleep_fn=clock.sleep,
            gmtime_fn=time.gmtime,
        )
    finally:
        client.close()


def test_relay_config_loopback_token_file_and_permission_guards(tmp_path, monkeypatch):
    """Happy, boundary, and negative guards for URL, token file, and caps."""
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    token_path = _write_token(tmp_path / "relay.token")

    default_cfg = relay_v2.load_relay_config({"BRAIN_VIEWER_TOKEN_FILE": str(token_path)})
    assert default_cfg.base_url == "http://127.0.0.1:8110"
    assert default_cfg.token == TOKEN

    assert relay_v2.validate_loopback_base_url("http://localhost:8110") == "http://localhost:8110"
    assert relay_v2.validate_loopback_base_url("http://[::1]:8110") == "http://[::1]:8110"

    with pytest.raises(relay_v2.RelayConfigError) as non_loop:
        relay_v2.validate_loopback_base_url("http://192.168.1.5:8110")
    assert non_loop.value.code == "RELAY_NON_LOOPBACK_URL"

    with pytest.raises(relay_v2.RelayConfigError) as creds:
        relay_v2.validate_loopback_base_url("http://user:pass@127.0.0.1:8110")
    assert creds.value.code == "RELAY_NON_LOOPBACK_URL"

    missing = tmp_path / "missing.token"
    with pytest.raises(relay_v2.RelayConfigError) as missing_err:
        relay_v2.load_relay_token({"BRAIN_VIEWER_TOKEN_FILE": str(missing)})
    assert missing_err.value.code == "RELAY_TOKEN_MISSING"

    target = _write_token(tmp_path / "real.token")
    link = tmp_path / "link.token"
    link.symlink_to(target)
    with pytest.raises(relay_v2.RelayConfigError) as link_err:
        relay_v2.load_relay_token({"BRAIN_VIEWER_TOKEN_FILE": str(link)})
    assert link_err.value.code == "RELAY_TOKEN_PERMISSIONS"

    loose = _write_token(tmp_path / "loose.token", mode=0o644)
    with pytest.raises(relay_v2.RelayConfigError) as loose_err:
        relay_v2.load_relay_token({"BRAIN_VIEWER_TOKEN_FILE": str(loose)})
    assert loose_err.value.code == "RELAY_TOKEN_PERMISSIONS"

    secret, source = relay_v2.load_relay_token({"BRAIN_VIEWER_TOKEN_FILE": str(token_path)})
    assert secret == TOKEN
    assert source.startswith("file:")

    overridden, override_source = relay_v2.load_relay_token(
        {
            "BRAIN_VIEWER_TOKEN": "env-token",
            "BRAIN_VIEWER_TOKEN_FILE": str(missing),
        }
    )
    assert overridden == "env-token"
    assert override_source == "env:BRAIN_VIEWER_TOKEN"

    with pytest.raises(relay_v2.RelayConfigError) as bad_timeout:
        relay_v2.load_relay_config(
            {
                "BRAIN_VIEWER_TOKEN": TOKEN,
                "BRAIN_RELAY_TIMEOUT_S": "0",
            }
        )
    assert bad_timeout.value.code == "RELAY_CONFIG_INVALID"

    with pytest.raises(relay_v2.RelayConfigError) as bad_cap:
        relay_v2.load_relay_config(
            {
                "BRAIN_VIEWER_TOKEN": TOKEN,
                "BRAIN_RELAY_MAX_PROMPT_CHARS": "nope",
            }
        )
    assert bad_cap.value.code == "RELAY_CONFIG_INVALID"
    _ = stat.S_IMODE(token_path.stat().st_mode)


def test_parse_sse_lines_and_compose_relay_prompt():
    """Pure SSE parsing and prompt composition stay deterministic."""
    lines = [
        ":keepalive",
        "event: ping",
        "data: {}",
        "",
        "data: first",
        "data: second",
        "",
        "event: done",
        "data: {\"turn_id\": \"turn_1\"}",
        "",
        "event: turn_error",
        "data: {\"turn_id\": \"turn_1\"}",
        "",
    ]
    events = list(relay_v2.iter_sse_events(lines))
    assert events[0] == ("ping", "{}")
    assert events[1] == ("message", "first\nsecond")
    assert events[2][0] == "done"
    assert events[3][0] == "turn_error"

    def task_fn(task_id, project_root=None):
        return {"path": "tasks/in-progress/task.md", "text": "TASK BODY"}

    def diff_fn(task_id, project_root=None):
        return {"path": "task-diff", "text": "DIFF BODY"}

    def paths_fn(paths, project_root=None):
        return [{"path": paths[0], "text": "PATH BODY"}]

    composed, meta = relay_v2.compose_relay_prompt(
        user_prompt="USER PROMPT",
        project_root="/tmp/proj",
        task_id="508",
        include_bundle=True,
        include_diff=True,
        context_paths=["mcp-brain-bridge/preflight.py"],
        max_prompt_chars=400_000,
        task_candidate_fn=task_fn,
        diff_candidate_fn=diff_fn,
        path_candidates_fn=paths_fn,
        qa_like_fn=lambda _prompt: False,
    )
    assert composed.startswith("USER PROMPT")
    assert composed.index("DIFF BODY") < composed.index("PATH BODY") < composed.index("TASK BODY")
    assert "AGENTS.md" not in composed
    assert meta["truncated_count"] == 0

    clipped, clipped_meta = relay_v2.compose_relay_prompt(
        user_prompt="USER",
        project_root="/tmp/proj",
        task_id="508",
        include_bundle=True,
        include_diff=True,
        context_paths=["a.py"],
        max_prompt_chars=130,
        task_candidate_fn=task_fn,
        diff_candidate_fn=lambda *a, **k: {"path": "task-diff", "text": "D" * 200},
        path_candidates_fn=paths_fn,
        qa_like_fn=lambda _prompt: False,
    )
    assert "truncated at" in clipped
    assert clipped_meta["truncated_count"] >= 1
    assert clipped_meta["truncated_count"] == len(clipped_meta["attachments_truncated"])

    failsafe, _failsafe_meta = relay_v2.compose_relay_prompt(
        user_prompt="QA Engineer adversarial review",
        project_root="/tmp/proj",
        task_id="508",
        include_bundle=False,
        include_diff=False,
        context_paths=None,
        max_prompt_chars=400_000,
        task_candidate_fn=task_fn,
        diff_candidate_fn=diff_fn,
        path_candidates_fn=paths_fn,
        qa_like_fn=lambda _prompt: True,
    )
    assert "[failsafe]" in failsafe
    assert "DIFF BODY" in failsafe


def test_relay_v2_mock_transport_races_errors_and_secret_redaction(tmp_path, monkeypatch):
    """MockTransport races, HTTP errors, approval gates, and token redaction."""
    calls: list[str] = []

    def fast_handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {
                    "session": {
                        "session_id": "sess_1",
                        "project_slug": "proj",
                        "relay_mode": "manual",
                        "harness": "agy",
                    },
                    "relay_status": {"in_flight": False},
                },
            )
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202,
                {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}},
            )
        if "/turns/" in request.url.path:
            return _json_response(
                200,
                _turn_payload("done", "<hands_discovery_task>\n<context_phase>map</context_phase>\n</hands_discovery_task>"),
            )
        if request.url.path.endswith("/relay/export"):
            assert request.headers.get("X-Requested-With") == "brain-viewer"
            return _json_response(
                200,
                {
                    "ok": True,
                    "handoff": {"handoff_id": "hoff_1"},
                    "inbox_relpath": "tasks/.relay/inbox/hoff_1.xml",
                    "trigger_text": "Execute relay handoff tasks/.relay/inbox/hoff_1.xml",
                },
            )
        if request.url.path == "/api/events":
            raise AssertionError("fast-turn race must not open SSE")
        return _json_response(500, {"error": "unexpected"})

    fast = _run_mock(tmp_path, fast_handler)
    assert fast["status"] == "XML_EXTRACTED"
    assert fast["xml_blocks"]
    assert "/api/events" not in calls
    assert TOKEN not in json.dumps(fast)

    state = {"polls": 0}

    def post_subscribe_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
            )
        if request.url.path.endswith("/prompt"):
            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
        if "/turns/" in request.url.path:
            state["polls"] += 1
            status = "running" if state["polls"] == 1 else "done"
            content = "" if status == "running" else "plain reply"
            return _json_response(200, _turn_payload(status, content))
        if request.url.path == "/api/events":
            return httpx.Response(200, text="event: ping\ndata: {}\n\n", headers={"content-type": "text/event-stream"})
        return _json_response(404, {"error": "missing"})

    recovered = _run_mock(tmp_path / "post", post_subscribe_handler)
    assert recovered["status"] == "REPORT"
    assert recovered["output"] == "plain reply"
    assert state["polls"] >= 2

    drop_state = {"polls": 0}
    clock = _Clock()

    def drop_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
            )
        if request.url.path.endswith("/prompt"):
            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
        if request.url.path == "/api/events":
            raise httpx.ReadError("sse dropped")
        if "/turns/" in request.url.path:
            drop_state["polls"] += 1
            if drop_state["polls"] < 3:
                return _json_response(200, _turn_payload("running"))
            return _json_response(200, _turn_payload("done", "recovered after drop"))
        return _json_response(500, {"error": "unexpected"})

    dropped = _run_mock(tmp_path / "drop", drop_handler, clock=clock)
    assert dropped["output"] == "recovered after drop"
    assert clock.sleep_calls
    assert clock.sleep_calls[0] == pytest.approx(0.5)

    def error_case(status: int, path_suffix: str, code: str, *, in_flight: bool = False, turn_status: str = "done"):
        def handler(request: httpx.Request) -> httpx.Response:
            if request.url.path == "/api/projects/resolve":
                if status == 404 and path_suffix == "resolve":
                    return _json_response(404, {"error": f"unbound {TOKEN}"})
                return _json_response(
                    200,
                    {
                        "session": {"session_id": "sess_1", "harness": "agy"},
                        "relay_status": {"in_flight": in_flight},
                    },
                )
            if request.url.path.endswith("/prompt"):
                if status == 409:
                    return _json_response(409, {"error": "turn already in progress"})
                if status in {401, 403}:
                    return _json_response(status, {"error": f"denied {TOKEN}"})
                return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
            if "/turns/" in request.url.path:
                return _json_response(200, _turn_payload(turn_status, "ignored"))
            if request.url.path == "/api/events":
                return httpx.Response(200, text="event: ping\ndata: {}\n\n")
            if "/cancel" in request.url.path:
                raise AssertionError("timeout must not call /cancel")
            return _json_response(500, {"error": "unexpected"})

        case_dir = tmp_path / f"{code}-{path_suffix}-{int(in_flight)}-{turn_status}"
        result = _run_mock(case_dir, handler, timeout_s=1.0)
        assert result["status"] == "REPORT"
        assert result["diagnostics"]["code"] == code
        assert result["xml_blocks"] == []
        assert TOKEN not in json.dumps(result)
        assert TOKEN not in result["output"]
        return result

    error_case(404, "resolve", "RELAY_PROJECT_UNBOUND")
    error_case(200, "busy", "RELAY_SESSION_BUSY", in_flight=True)
    error_case(409, "prompt", "RELAY_SESSION_BUSY")
    error_case(401, "prompt", "RELAY_AUTH_FAILED")
    error_case(403, "prompt", "RELAY_FORBIDDEN")
    error_case(200, "turn", "RELAY_TURN_ERROR", turn_status="error")
    error_case(200, "turn", "RELAY_TURN_CANCELLED", turn_status="cancelled")

    timeout_clock = _Clock()
    cancel_hits = {"n": 0}

    def timeout_handler(request: httpx.Request) -> httpx.Response:
        if "/cancel" in request.url.path:
            cancel_hits["n"] += 1
            return _json_response(200, {"ok": True})
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
            )
        if request.url.path.endswith("/prompt"):
            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
        if "/turns/" in request.url.path:
            return _json_response(200, _turn_payload("running"))
        if request.url.path == "/api/events":
            raise httpx.ReadError("still running")
        return _json_response(500, {"error": "unexpected"})

    timed = _run_mock(tmp_path / "timeout", timeout_handler, timeout_s=1.0, clock=timeout_clock)
    assert timed["diagnostics"]["code"] == "RELAY_TIMEOUT"
    assert cancel_hits["n"] == 0
    assert timeout_clock.sleep_calls

    impl = (
        "<hands_implementation_task>\n"
        "<execution_phase>wire</execution_phase>\n"
        "</hands_implementation_task>"
    )

    def approval_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
            )
        if request.url.path.endswith("/prompt"):
            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
        if "/turns/" in request.url.path:
            return _json_response(200, _turn_payload("done", impl))
        if request.url.path.endswith("/relay/export"):
            return _json_response(409, {"error": "approval required"})
        return _json_response(500, {"error": "unexpected"})

    blocked = _run_mock(tmp_path / "approval", approval_handler)
    assert blocked["status"] == "REPORT"
    assert blocked["xml_blocks"] == []
    assert blocked["diagnostics"]["code"] == "RELAY_APPROVAL_REQUIRED"
    assert blocked["relay"]["gate_required"] is True
    assert blocked["output_address"]
    artifact = json.loads(
        (tmp_path / "approval" / "proj" / blocked["output_address"]).read_text(encoding="utf-8")
    )
    assert impl in artifact["full_output"]

    def forbidden_export(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
            )
        if request.url.path.endswith("/prompt"):
            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
        if "/turns/" in request.url.path:
            return _json_response(200, _turn_payload("done", impl))
        if request.url.path.endswith("/relay/export"):
            return _json_response(403, {"error": "insufficient scope"})
        return _json_response(500, {"error": "unexpected"})

    forbidden = _run_mock(tmp_path / "export403", forbidden_export)
    assert forbidden["xml_blocks"] == []
    assert forbidden["diagnostics"]["code"] == "RELAY_EXPORT_FORBIDDEN"

    big = "Z" * 80

    def oversized_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {"session": {"session_id": "sess_1", "harness": "agy"}, "relay_status": {"in_flight": False}},
            )
        if request.url.path.endswith("/prompt"):
            return _json_response(202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}})
        if "/turns/" in request.url.path:
            return _json_response(
                200,
                _turn_payload(
                    "done",
                    big
                    + "\n<hands_discovery_task>\n<context_phase>map</context_phase>\n</hands_discovery_task>",
                ),
            )
        if request.url.path.endswith("/relay/export"):
            return _json_response(
                200,
                {
                    "ok": True,
                    "handoff": {"handoff_id": "hoff_big"},
                    "inbox_relpath": "tasks/.relay/inbox/hoff_big.xml",
                    "trigger_text": "Execute relay handoff tasks/.relay/inbox/hoff_big.xml",
                },
            )
        return _json_response(500, {"error": "unexpected"})

    monkeypatch.setenv("BRAIN_OUTPUT_INLINE_MAX", "20")
    oversized = _run_mock(
        tmp_path / "big",
        oversized_handler,
        shape=bridge._shape_oversized_result,
    )
    assert oversized["output"].startswith("[brain-output]")
    assert str(oversized.get("xml", "")).startswith("[xml]")
    saved = json.loads(
        (tmp_path / "big" / "proj" / oversized["output_address"]).read_text(encoding="utf-8")
    )
    assert big in saved["full_output"]
    assert saved["xml_blocks"]

    seen = {"path": ""}

    class _Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            seen["path"] = self.path
            body = json.dumps(
                {"session": {"session_id": "sess_proxy", "harness": "agy"}, "relay_status": {"in_flight": False}}
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, _format, *_args):
            return

    server = HTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:1")
        monkeypatch.setenv("http_proxy", "http://127.0.0.1:1")
        cfg = relay_v2.RelayConfig(
            base_url=f"http://127.0.0.1:{server.server_address[1]}",
            token=TOKEN,
            token_source="test",
            timeout_s=2.0,
            max_prompt_chars=1000,
        )
        with relay_v2.RelayV2Client(cfg) as client:
            data, err = client.resolve_project(str(tmp_path))
        assert err is None
        assert data["session"]["session_id"] == "sess_proxy"
        assert seen["path"].startswith("/api/projects/resolve")
    finally:
        server.shutdown()
        server.server_close()


def _bound_resolve() -> httpx.Response:
    return _json_response(
        200,
        {
            "session": {"session_id": "sess_1", "harness": "agy"},
            "relay_status": {"in_flight": False},
        },
    )


def test_relay_v2_streaming_sse_error_reads_body_before_classify(tmp_path):
    """Unread SSE error streams must classify without httpx.ResponseNotRead."""

    def auth_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _bound_resolve()
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            return _json_response(200, _turn_payload("running"))
        if request.url.path == "/api/events":
            return httpx.Response(401, stream=httpx.ByteStream(b'{"error":"revoked"}'))
        return _json_response(500, {"error": "unexpected"})

    try:
        denied = _run_mock(tmp_path / "sse401", auth_handler)
    except httpx.ResponseNotRead as exc:
        raise AssertionError("streaming 401 must not raise ResponseNotRead") from exc
    assert denied["status"] == "REPORT"
    assert denied["diagnostics"]["code"] == "RELAY_AUTH_FAILED"
    assert denied["xml_blocks"] == []

    events = {"n": 0}

    def degrade_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _bound_resolve()
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if request.url.path == "/api/events":
            events["n"] += 1
            if events["n"] == 1:
                return httpx.Response(500, stream=httpx.ByteStream(b"internal error"))
            return httpx.Response(
                200,
                text="event: ping\ndata: {}\n\n",
                headers={"content-type": "text/event-stream"},
            )
        if "/turns/" in request.url.path:
            if events["n"] == 0:
                return _json_response(200, _turn_payload("running"))
            return _json_response(200, _turn_payload("done", "recovered after sse 500"))
        return _json_response(500, {"error": "unexpected"})

    try:
        recovered = _run_mock(tmp_path / "sse500", degrade_handler, clock=_Clock())
    except httpx.ResponseNotRead as exc:
        raise AssertionError("streaming 500 must not raise ResponseNotRead") from exc
    assert recovered["status"] == "REPORT"
    assert recovered["output"] == "recovered after sse 500"
    assert recovered["diagnostics"]["code"] is None


def test_relay_v2_ping_heartbeat_detects_silent_cancel(tmp_path):
    """Each SSE ping must re-poll so a silent cancel is seen before timeout."""
    clock = _Clock()
    state = {"polls": 0}

    class _PingStream(httpx.SyncByteStream):
        def __iter__(self):
            yield b"event: ping\ndata: {}\n\n"
            yield b"event: ping\ndata: {}\n\n"
            # Stay open until the heartbeat re-poll observes cancellation.
            while state["polls"] < 3 and clock.now < 2.0:
                clock.now += 0.25
                yield b"event: ping\ndata: {}\n\n"

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _bound_resolve()
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            state["polls"] += 1
            if state["polls"] < 3:
                return _json_response(200, _turn_payload("running"))
            return _json_response(200, _turn_payload("cancelled"))
        if request.url.path == "/api/events":
            return httpx.Response(
                200,
                stream=_PingStream(),
                headers={"content-type": "text/event-stream"},
            )
        return _json_response(500, {"error": "unexpected"})

    cancelled = _run_mock(tmp_path / "ping-cancel", handler, timeout_s=2.0, clock=clock)
    assert cancelled["status"] == "REPORT"
    assert cancelled["diagnostics"]["code"] == "RELAY_TURN_CANCELLED"
    assert cancelled["diagnostics"]["code"] != "RELAY_TIMEOUT"
    assert clock.now < 2.0
    assert state["polls"] >= 3


def test_relay_v2_malformed_loopback_url_and_missing_turn_id(tmp_path):
    """Malformed ports, IPv6, credential URLs, and omitted turn_id fail closed."""
    for raw in (
        "http://[::1",
        "http://127.0.0.1:notaport",
        "http://127.0.0.1:70000",
    ):
        with pytest.raises(relay_v2.RelayConfigError) as bad:
            relay_v2.validate_loopback_base_url(raw)
        assert bad.value.code == "RELAY_NON_LOOPBACK_URL"

    with pytest.raises(relay_v2.RelayConfigError) as creds:
        relay_v2.validate_loopback_base_url("http://alice:topsecret_pw@127.0.0.1:8110")
    assert creds.value.code == "RELAY_NON_LOOPBACK_URL"
    assert "topsecret_pw" not in creds.value.message

    def missing_turn(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _bound_resolve()
        if request.url.path.endswith("/prompt"):
            return _json_response(202, {"user_message": {"message_id": "u1"}})
        return _json_response(500, {"error": "unexpected"})

    omitted = _run_mock(tmp_path / "no-turn", missing_turn)
    assert omitted["status"] == "REPORT"
    assert omitted["diagnostics"]["code"] == "RELAY_PROTOCOL_ERROR"


def test_relay_v2_human_gate_and_missing_project_root(tmp_path):
    """Plan gates keep raw text, and a missing project root fails closed."""
    plan = "Plan ready for approval\n1. Keep the raw plan text."

    def gate_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _bound_resolve()
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            payload = _turn_payload("done", plan)
            payload["xml_blocks"] = []
            payload["classification"] = {
                "kind": "HUMAN_GATE_PLAN",
                "handoff_kind": None,
                "gate_required": True,
                "required_approval": "plan",
                "gate_label": "Plan ready for approval",
                "verdict": None,
                "review_status": None,
                "xml_count": 0,
            }
            return _json_response(200, payload)
        return _json_response(500, {"error": "unexpected"})

    gated = _run_mock(tmp_path / "human-gate", gate_handler)
    assert gated["status"] == "REPORT"
    assert gated["diagnostics"]["code"] == "HUMAN_GATE_REQUIRED"
    assert gated["relay"]["gate_required"] is True
    assert plan in gated["output"]
    assert "withheld" not in gated["output"].lower()
    assert "Executable Hands XML" not in gated["output"]

    missing_root = relay_v2.run_relay_turn(
        user_prompt="relay discover",
        pre=SimpleNamespace(project_root=None, task_id=None),
        requested_root=None,
        mode_source="test",
        include_bundle=False,
        include_diff=False,
        context_paths=None,
        stage=None,
        task_candidate_fn=lambda *a, **k: None,
        diff_candidate_fn=lambda *a, **k: None,
        path_candidates_fn=lambda *a, **k: [],
        qa_like_fn=lambda _prompt: False,
        persist_fn=bridge.persist_brain_turn_output,
        shape_fn=lambda _result: None,
        env={},
    )
    assert missing_root["status"] == "REPORT"
    assert missing_root["diagnostics"]["code"] == "RELAY_PROJECT_ROOT_REQUIRED"


def _free_port() -> int:
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = int(sock.getsockname()[1])
    sock.close()
    return port


def _prompt_text(prompt) -> str:
    parts = []
    for block in prompt or []:
        parts.append(str(getattr(block, "text", "") or ""))
    return "\n".join(parts)


def test_relay_v2_live_brain_viewer_integration_and_concurrency(tmp_path, monkeypatch):
    """Live loopback brain-viewer proves export, approval, busy, and isolation."""
    import asyncio
    from contextlib import AsyncExitStack
    from types import SimpleNamespace as NS

    import uvicorn

    tests_dir = Path(__file__).resolve().parent
    if str(tests_dir) not in sys.path:
        sys.path.insert(0, str(tests_dir))
    import test_brain_viewer as viewer_tests

    saved_server = sys.modules.get("server")
    mods = viewer_tests._load_viewer_modules()
    hold = threading.Event()
    entered = threading.Event()

    class _ScriptedConn(viewer_tests._FakeAcpConn):
        async def prompt(self, prompt: list, session_id: str):
            text = _prompt_text(prompt)
            self.prompts.append((session_id, prompt))
            if "HOLD-TURN" in text:
                entered.set()
                while not hold.is_set():
                    await asyncio.sleep(0.02)
                reply = "held turn finished"
            elif "DISCOVERY-TURN" in text:
                reply = (
                    "<hands_discovery_task>\n"
                    "<context_phase>map relay</context_phase>\n"
                    "</hands_discovery_task>"
                )
            elif "HOTFIX-TURN" in text:
                reply = (
                    "VERDICT: QA_REJECTED\n"
                    "```xml\n"
                    "<hands_implementation_task>\n"
                    "<execution_phase>hotfix relay</execution_phase>\n"
                    "</hands_implementation_task>\n"
                    "```"
                )
            elif "IMPLEMENT-TURN" in text or text.rstrip().endswith("Approved"):
                # Path 2: the Manager Approved turn itself emits the gated XML.
                reply = (
                    "<hands_implementation_task>\n"
                    "<execution_phase>wire relay</execution_phase>\n"
                    "</hands_implementation_task>"
                )
            else:
                reply = "plain brain reply"
            await self.client.session_update(
                session_id,
                viewer_tests.s.AgentMessageChunk(
                    session_update="agent_message_chunk",
                    content=viewer_tests.s.TextContentBlock(type="text", text=reply),
                ),
            )
            return viewer_tests.s.PromptResponse(
                stop_reason="end_turn",
                usage=viewer_tests.s.Usage(
                    input_tokens=1, output_tokens=1, thought_tokens=0, total_tokens=2
                ),
            )

    users_path = viewer_tests._write_users(tmp_path)
    db_path = tmp_path / "relay-live.sqlite"

    async def fake_connector(_spec, client, _cwd):
        conn = _ScriptedConn(client)
        proc = NS(returncode=None)
        return conn, proc, AsyncExitStack()

    hub = mods["hub"].ViewerHub()
    acp_bridge = mods["acp_bridge"].AcpBridgeManager(
        workspace_root=viewer_tests.ROOT,
        publish_fn=hub.publish,
        connector=fake_connector,
    )
    app = mods["server"].create_app(
        db_path=db_path,
        users_path=users_path,
        workspace_root=viewer_tests.ROOT,
        bridge=acp_bridge,
    )
    acp_bridge._publish = app.state.hub.publish
    if saved_server is not None:
        sys.modules["server"] = saved_server

    port = _free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", lifespan="on")
    uv_server = uvicorn.Server(config)
    thread = threading.Thread(target=uv_server.run, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"
    try:
        deadline = time.time() + 8
        while time.time() < deadline and not uv_server.started:
            time.sleep(0.05)
        assert uv_server.started

        token_path = tmp_path / "relay.token"
        mint = [
            sys.executable,
            str(viewer_tests.VIEWER_DIR / "server.py"),
            "--create-token",
            "brain-bridge-v2",
            "--token-scopes",
            "read,chat,relay",
            "--out-file",
            str(token_path),
            "--db-path",
            str(db_path),
            "--users-path",
            str(users_path),
        ]
        minted = __import__("subprocess").run(mint, check=False, capture_output=True, text=True)
        assert minted.returncode == 0, minted.stderr + minted.stdout
        assert stat.S_IMODE(token_path.stat().st_mode) == 0o600
        token = token_path.read_text(encoding="utf-8").strip()
        assert token.startswith("bv_tok_")

        proj_a = _project(tmp_path, "proj_a")
        proj_b = _project(tmp_path, "proj_b")
        for proj in (proj_a, proj_b):
            cfg_dir = proj / ".opencode"
            cfg_dir.mkdir()
            (cfg_dir / "cognitive-mode.json").write_text('{"mode": "relay"}', encoding="utf-8")

        origin = {"Origin": base, "X-Requested-With": "brain-viewer"}
        with httpx.Client(base_url=base, timeout=10.0) as cookie:
            login = cookie.post("/api/login", json={"username": "admin", "password": "secret-pass"})
            assert login.status_code == 200, login.text
            sessions = {}
            for name, proj in (("a", proj_a), ("b", proj_b)):
                created = cookie.post("/api/sessions", json={"harness": "agy", "title": f"relay {name}"}, headers=origin)
                assert created.status_code == 201, created.text
                sid = created.json()["session"]["session_id"]
                bound = cookie.patch(
                    f"/api/sessions/{sid}",
                    json={"project_root": str(proj)},
                    headers=origin,
                )
                assert bound.status_code == 200, bound.text
                sessions[name] = sid

            monkeypatch.delenv("COGNITIVE_MODE", raising=False)
            monkeypatch.delenv("BRAIN_VIEWER_TOKEN", raising=False)
            monkeypatch.setenv("BRAIN_VIEWER_URL", base)
            monkeypatch.setenv("BRAIN_VIEWER_TOKEN_FILE", str(token_path))
            monkeypatch.setenv("BRAIN_RELAY_TIMEOUT_S", "20")

            call = bridge.brain_turn.fn if hasattr(bridge.brain_turn, "fn") else bridge.brain_turn
            discovery = call(
                "DISCOVERY-TURN",
                project_root=str(proj_a),
                include_bundle=False,
                session_id="relay-live-a",
            )
            assert discovery["status"] == "XML_EXTRACTED", discovery
            inbox = proj_a / discovery["relay"]["inbox_relpath"]
            assert inbox.is_file()
            assert stat.S_IMODE(inbox.stat().st_mode) == 0o600
            assert discovery["relay"]["trigger_text"].startswith("Execute relay handoff tasks/.relay/inbox/")
            assert (proj_a / discovery["output_address"]).is_file()
            assert token not in json.dumps(discovery)

            resolved = cookie.get(
                "/api/projects/resolve",
                params={"project_root": str(proj_a)},
                headers={"Authorization": f"Bearer {token}"},
            )
            # Cookie client may also send the session cookie. Inspect messages with bearer separately.
            bearer = httpx.Client(base_url=base, timeout=10.0)
            try:
                snap = bearer.get(
                    f"/api/sessions/{sessions['a']}",
                    headers={"Authorization": f"Bearer {token}"},
                )
                assert snap.status_code == 200, snap.text
                user_msgs = [m for m in snap.json()["messages"] if m.get("role") == "user"]
                assert user_msgs[-1]["sender"] == "hands"
            finally:
                bearer.close()
            transcripts = list((proj_a / "tasks" / ".sessions").rglob("transcript.jsonl"))
            assert transcripts == []

            hotfix = call(
                "HOTFIX-TURN",
                project_root=str(proj_a),
                include_bundle=False,
                session_id="relay-live-a",
            )
            assert hotfix["status"] == "XML_EXTRACTED", hotfix
            assert hotfix["relay"]["classification"]["kind"] == "HANDS_HOTFIX"
            hotfix_inbox = proj_a / hotfix["relay"]["inbox_relpath"]
            assert hotfix_inbox.is_file()
            assert stat.S_IMODE(hotfix_inbox.stat().st_mode) == 0o600
            assert hotfix["relay"]["trigger_text"].startswith(
                "Execute relay handoff tasks/.relay/inbox/"
            )

            blocked = call(
                "IMPLEMENT-TURN",
                project_root=str(proj_a),
                include_bundle=False,
                session_id="relay-live-a",
            )
            assert blocked["status"] == "REPORT"
            assert blocked["xml_blocks"] == []
            assert blocked["diagnostics"]["code"] == "RELAY_APPROVAL_REQUIRED"
            assert blocked["relay"]["gate_required"] is True
            raw = json.loads((proj_a / blocked["output_address"]).read_text(encoding="utf-8"))
            assert "hands_implementation_task" in raw["full_output"]

            approved = cookie.post(
                f"/api/sessions/{sessions['a']}/prompt",
                json={"text": "Approved"},
                headers=origin,
            )
            assert approved.status_code == 202, approved.text
            approval_turn = approved.json()["turn_id"]
            relay_cfg = relay_v2.RelayConfig(
                base_url=base,
                token=token,
                token_source="test",
                timeout_s=20.0,
                max_prompt_chars=400_000,
            )
            with relay_v2.RelayV2Client(relay_cfg) as relay_client:
                turn_data, wait_err = relay_client.wait_for_turn(sessions["a"], approval_turn)
                assert wait_err is None, wait_err
                assert turn_data is not None
                assert turn_data["turn"]["status"] == "done"
                assistant_message_id = str(
                    (turn_data.get("assistant_message") or {}).get("message_id") or ""
                )
                assert assistant_message_id
                export_data, export_err = relay_client.export_handoff(
                    sessions["a"], assistant_message_id
                )
            assert export_err is None, export_err
            assert export_data is not None
            assert export_data["ok"] is True
            approved_inbox = proj_a / str(export_data["inbox_relpath"])
            assert approved_inbox.is_file()
            assert stat.S_IMODE(approved_inbox.stat().st_mode) == 0o600

            hijack = call(
                "IMPLEMENT-TURN",
                project_root=str(proj_a),
                include_bundle=False,
                session_id="relay-live-a",
            )
            assert hijack["status"] == "REPORT"
            assert hijack["xml_blocks"] == []
            assert hijack["diagnostics"]["code"] == "RELAY_APPROVAL_REQUIRED"
            assert hijack["relay"]["gate_required"] is True
            hijack_raw = json.loads((proj_a / hijack["output_address"]).read_text(encoding="utf-8"))
            assert "hands_implementation_task" in hijack_raw["full_output"]

            results: dict[str, dict] = {}

            def _call_hold():
                results["hold"] = call(
                    "HOLD-TURN",
                    project_root=str(proj_a),
                    include_bundle=False,
                    session_id="relay-live-a",
                )

            holder = threading.Thread(target=_call_hold)
            holder.start()
            assert entered.wait(8)
            busy = call(
                "DISCOVERY-TURN",
                project_root=str(proj_a),
                include_bundle=False,
                session_id="relay-live-a",
            )
            assert busy["diagnostics"]["code"] == "RELAY_SESSION_BUSY"
            hold.set()
            holder.join(10)
            assert not holder.is_alive()
            assert results["hold"]["status"] == "REPORT"
            assert results["hold"]["diagnostics"]["code"] is None
            assert results["hold"]["output"] == "held turn finished"

            pair: dict[str, dict] = {}

            def _call_project(key: str, root: Path):
                pair[key] = call(
                    "DISCOVERY-TURN",
                    project_root=str(root),
                    include_bundle=False,
                    session_id=f"relay-live-{key}",
                )

            t_a = threading.Thread(target=_call_project, args=("a2", proj_a))
            t_b = threading.Thread(target=_call_project, args=("b2", proj_b))
            t_a.start()
            t_b.start()
            t_a.join(15)
            t_b.join(15)
            assert pair["a2"]["status"] == "XML_EXTRACTED", pair["a2"]
            assert pair["b2"]["status"] == "XML_EXTRACTED", pair["b2"]
            inbox_a = (proj_a / pair["a2"]["relay"]["inbox_relpath"]).resolve()
            inbox_b = (proj_b / pair["b2"]["relay"]["inbox_relpath"]).resolve()
            assert str(inbox_a).startswith(str(proj_a.resolve()))
            assert str(inbox_b).startswith(str(proj_b.resolve()))
            assert inbox_a != inbox_b
            _ = resolved
    finally:
        hold.set()
        uv_server.should_exit = True
        thread.join(8)


def test_extract_handoff_id_happy_boundary_and_negative():
    """Handoff-ID extraction is line-anchored, bounded, and prefix-strict."""
    assert relay_v2.extract_handoff_id("Handoff-ID: hoff_abc123") == "hoff_abc123"
    assert relay_v2.extract_handoff_id("  Handoff-ID: hoff_abc123  ") == "hoff_abc123"
    assert relay_v2.extract_handoff_id("\thandoff-id: hoff_ABC_123") == "hoff_ABC_123"
    assert relay_v2.extract_handoff_id("HANDOFF-ID: hoff_x") == "hoff_x"

    assert relay_v2.extract_handoff_id("") is None
    assert relay_v2.extract_handoff_id("Handoff-ID:") is None
    assert relay_v2.extract_handoff_id("Handoff-ID: ../traversal") is None
    assert relay_v2.extract_handoff_id("Handoff-ID: hoff_bad;rm") is None
    assert relay_v2.extract_handoff_id("Handoff-ID: hoff_" + ("a" * 65)) is None
    assert relay_v2.extract_handoff_id("Handoff-ID: hoff_ok extra") is None
    assert relay_v2.extract_handoff_id("Handoff-ID: abc123") is None
    assert relay_v2.extract_handoff_id("prefix Handoff-ID: hoff_abc123") is None


def _relay_turn(
    tmp_path: Path,
    handler,
    *,
    user_prompt: str = "relay discover",
    include_bundle: bool = False,
    include_diff: bool = False,
    task_id: str | None = None,
    task_candidate_fn=None,
    diff_candidate_fn=None,
):
    """Run one mocked relay turn with caller-controlled prompt and attachments."""
    clock = _Clock()
    root = _project(tmp_path)
    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url="http://127.0.0.1:8110")
    environ = {
        "BRAIN_VIEWER_URL": "http://127.0.0.1:8110",
        "BRAIN_VIEWER_TOKEN": TOKEN,
        "BRAIN_RELAY_TIMEOUT_S": "5.0",
    }
    try:
        return relay_v2.run_relay_turn(
            user_prompt=user_prompt,
            pre=_pre(root, task_id=task_id),
            requested_root=str(root),
            mode_source="test",
            include_bundle=include_bundle,
            include_diff=include_diff,
            context_paths=None,
            stage=None,
            task_candidate_fn=task_candidate_fn or (lambda *a, **k: None),
            diff_candidate_fn=diff_candidate_fn or (lambda *a, **k: None),
            path_candidates_fn=lambda *a, **k: [],
            qa_like_fn=lambda _prompt: False,
            persist_fn=bridge.persist_brain_turn_output,
            shape_fn=lambda _result: None,
            env=environ,
            http_client=client,
            monotonic_fn=clock.monotonic,
            sleep_fn=clock.sleep,
            gmtime_fn=time.gmtime,
        )
    finally:
        client.close()


def _export_case(tmp_path: Path, export_status: int, export_payload: dict):
    """Drive one XML turn through /relay/export and return the relay result."""
    impl = (
        "<hands_implementation_task>\n"
        "<execution_phase>wire</execution_phase>\n"
        "</hands_implementation_task>"
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {
                    "session": {"session_id": "sess_1", "harness": "agy"},
                    "relay_status": {"in_flight": False},
                },
            )
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            return _json_response(200, _turn_payload("done", impl))
        if request.url.path.endswith("/relay/export"):
            return _json_response(export_status, export_payload)
        return _json_response(500, {"error": "unexpected"})

    return _relay_turn(tmp_path, handler)


def test_export_handoff_409_splits_relay_paused_from_approval_required(tmp_path):
    """Paused or capped export 409s are RELAY_PAUSED; approval 409s stay gated."""
    paused = _export_case(
        tmp_path / "paused-text",
        409,
        {"error": "relay is paused: operator hold"},
    )
    assert paused["diagnostics"]["code"] == "RELAY_PAUSED"
    assert "relay is paused: operator hold" in paused["output"]

    capped = _export_case(
        tmp_path / "paused-flag",
        409,
        {"error": "Auto hotfix cap reached", "relay_paused": True},
    )
    assert capped["diagnostics"]["code"] == "RELAY_PAUSED"
    assert "paused" in capped["output"].lower()
    assert "until Manager approval" not in capped["output"]

    approval = _export_case(
        tmp_path / "approval",
        409,
        {"error": "Manager approval required"},
    )
    assert approval["diagnostics"]["code"] == "RELAY_APPROVAL_REQUIRED"


def test_run_relay_turn_handoff_ack_diff_hash_spin_halt_and_fail_soft(tmp_path):
    """Follow-up Handoff-ID acks before prompt; spin halts; ack failures stay fail-soft."""
    diff_text = "DIFF BODY"
    expected_hash = hashlib.sha256(diff_text.encode("utf-8")).hexdigest()[:32]
    seen: list[tuple[str, dict | None]] = []

    def happy_handler(request: httpx.Request) -> httpx.Response:
        body = None
        if request.content:
            body = json.loads(request.content.decode("utf-8"))
        seen.append((request.url.path, body))
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {
                    "session": {"session_id": "sess_1", "harness": "agy"},
                    "relay_status": {"in_flight": False},
                },
            )
        if request.url.path.endswith("/relay/ack"):
            return _json_response(200, {"ok": True})
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            return _json_response(200, _turn_payload("done", "acked turn finished"))
        return _json_response(500, {"error": "unexpected"})

    happy = _relay_turn(
        tmp_path / "ack-happy",
        happy_handler,
        user_prompt="Handoff-ID: hoff_123\nQA follow-up",
        include_diff=True,
        task_id="511",
        diff_candidate_fn=lambda *a, **k: {"path": "task-diff", "text": diff_text},
    )
    ack_paths = [path for path, _body in seen]
    assert "/api/sessions/sess_1/relay/ack" in ack_paths
    assert ack_paths.index("/api/sessions/sess_1/relay/ack") < ack_paths.index(
        "/api/sessions/sess_1/prompt"
    )
    ack_body = next(body for path, body in seen if path.endswith("/relay/ack"))
    assert ack_body == {
        "handoff_id": "hoff_123",
        "status": "acked",
        "diff_hash": expected_hash,
    }
    assert happy["relay"]["acked_handoff_id"] == "hoff_123"
    assert happy["relay"]["ack_diff_hash"] == expected_hash
    assert happy["relay"]["ack_ok"] is True
    assert happy["output"] == "acked turn finished"

    quoted_calls: list[str] = []

    def quoted_handler(request: httpx.Request) -> httpx.Response:
        quoted_calls.append(request.url.path)
        if request.url.path.endswith("/relay/ack"):
            raise AssertionError("task-body Handoff-ID must not fire /relay/ack")
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {
                    "session": {"session_id": "sess_1", "harness": "agy"},
                    "relay_status": {"in_flight": False},
                },
            )
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            return _json_response(200, _turn_payload("done", "no ack from task body"))
        return _json_response(500, {"error": "unexpected"})

    quoted = _relay_turn(
        tmp_path / "ack-quoted",
        quoted_handler,
        user_prompt="plain follow-up",
        include_bundle=True,
        task_id="511",
        task_candidate_fn=lambda *a, **k: {
            "path": "tasks/in-progress/task.md",
            "text": "Handoff-ID: hoff_quoted\nTASK BODY",
        },
    )
    assert not any(path.endswith("/relay/ack") for path in quoted_calls)
    assert quoted["output"] == "no ack from task body"

    prompt_hits = {"n": 0}

    def spin_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {
                    "session": {"session_id": "sess_1", "harness": "agy"},
                    "relay_status": {"in_flight": False},
                },
            )
        if request.url.path.endswith("/relay/ack"):
            return _json_response(
                200,
                {
                    "ok": True,
                    "spin_detected": True,
                    "relay_paused": True,
                    "reason": "3 identical diffs",
                },
            )
        if request.url.path.endswith("/prompt"):
            prompt_hits["n"] += 1
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        return _json_response(500, {"error": "unexpected"})

    spun = _relay_turn(
        tmp_path / "ack-spin",
        spin_handler,
        user_prompt="Handoff-ID: hoff_spin\nQA follow-up",
        include_diff=True,
        task_id="511",
        diff_candidate_fn=lambda *a, **k: {"path": "task-diff", "text": diff_text},
    )
    assert spun["status"] == "REPORT"
    assert spun["diagnostics"]["code"] == "RELAY_PAUSED"
    assert spun["relay"]["spin_detected"] is True
    assert spun["relay"]["relay_paused"] is True
    assert prompt_hits["n"] == 0

    omitted: list[dict] = []

    def omit_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {
                    "session": {"session_id": "sess_1", "harness": "agy"},
                    "relay_status": {"in_flight": False},
                },
            )
        if request.url.path.endswith("/relay/ack"):
            omitted.append(json.loads(request.content.decode("utf-8")))
            return _json_response(200, {"ok": True})
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            return _json_response(200, _turn_payload("done", "ack without hash"))
        return _json_response(500, {"error": "unexpected"})

    no_diff = _relay_turn(
        tmp_path / "ack-nodiff",
        omit_handler,
        user_prompt="Handoff-ID: hoff_nodiff\nQA follow-up",
        include_diff=False,
    )
    assert "diff_hash" not in omitted[0]
    assert no_diff["output"] == "ack without hash"

    omitted.clear()
    empty = _relay_turn(
        tmp_path / "ack-emptydiff",
        omit_handler,
        user_prompt="Handoff-ID: hoff_empty\nQA follow-up",
        include_diff=True,
        task_id="511",
        diff_candidate_fn=lambda *a, **k: {"path": "task-diff", "text": "   "},
    )
    assert "diff_hash" not in omitted[0]
    assert empty["output"] == "ack without hash"

    def missing_ack(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {
                    "session": {"session_id": "sess_1", "harness": "agy"},
                    "relay_status": {"in_flight": False},
                },
            )
        if request.url.path.endswith("/relay/ack"):
            return _json_response(404, {"error": "unknown handoff"})
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            return _json_response(200, _turn_payload("done", "fail soft after 404"))
        return _json_response(500, {"error": "unexpected"})

    soft = _relay_turn(
        tmp_path / "ack-404",
        missing_ack,
        user_prompt="Handoff-ID: hoff_missing\nQA follow-up",
    )
    assert soft["relay"]["ack_warning"]
    assert soft["output"] == "fail soft after 404"

    def transport_ack(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {
                    "session": {"session_id": "sess_1", "harness": "agy"},
                    "relay_status": {"in_flight": False},
                },
            )
        if request.url.path.endswith("/relay/ack"):
            raise httpx.ConnectError(f"ack failed with Bearer {TOKEN}")
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            return _json_response(200, _turn_payload("done", "fail soft after transport"))
        return _json_response(500, {"error": "unexpected"})

    leaked = _relay_turn(
        tmp_path / "ack-transport",
        transport_ack,
        user_prompt="Handoff-ID: hoff_transport\nQA follow-up",
    )
    assert leaked["relay"]["ack_warning"]
    assert TOKEN not in leaked["relay"]["ack_warning"]
    assert leaked["output"] == "fail soft after transport"


def test_relay_v2_human_gate_and_export_refusal_instruct_idle_without_shell_question(tmp_path):
    """Human gates and export refusals must idle Hands without a shell question prompt."""
    idle = "do not invoke the shell question tool"
    plan = "Plan ready for approval\n1. Keep the raw plan text."
    po = "VERDICT review complete\nPO_REVIEW_PENDING"

    def _gate_handler(content: str, kind: str, label: str):
        def handler(request: httpx.Request) -> httpx.Response:
            if request.url.path == "/api/projects/resolve":
                return _bound_resolve()
            if request.url.path.endswith("/prompt"):
                return _json_response(
                    202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
                )
            if "/turns/" in request.url.path:
                payload = _turn_payload("done", content)
                payload["xml_blocks"] = []
                payload["classification"] = {
                    "kind": kind,
                    "handoff_kind": None,
                    "gate_required": True,
                    "required_approval": "closure" if kind == "HUMAN_GATE_PO_REVIEW" else "plan",
                    "gate_label": label,
                    "verdict": None,
                    "review_status": None,
                    "xml_count": 0,
                }
                return _json_response(200, payload)
            return _json_response(500, {"error": "unexpected"})

        return handler

    # Happy: plan and PO review gates keep raw text and instruct idle.
    for idx, (content, kind, label) in enumerate(
        (
            (plan, "HUMAN_GATE_PLAN", "Plan ready for approval"),
            (po, "HUMAN_GATE_PO_REVIEW", "PO closure approval required"),
        )
    ):
        gated = _run_mock(tmp_path / f"gate-{idx}", _gate_handler(content, kind, label))
        assert gated["status"] == "REPORT"
        assert gated["diagnostics"]["code"] == "HUMAN_GATE_REQUIRED"
        assert gated["relay"]["gate_required"] is True
        assert gated["relay"]["hands_action"] == "idle_wait_for_brain_chat"
        assert content in gated["output"]
        assert idle in gated["output"]
        assert "withheld" not in gated["output"].lower()
        assert "Executable Hands XML" not in gated["output"]

    # Boundary: paused and approval-required exports also idle.
    paused = _export_case(
        tmp_path / "idle-paused",
        409,
        {"error": "relay is paused: operator hold"},
    )
    assert paused["diagnostics"]["code"] == "RELAY_PAUSED"
    assert paused["relay"]["hands_action"] == "idle_wait_for_brain_chat"
    assert idle in paused["output"]

    refused = _export_case(
        tmp_path / "idle-approval",
        409,
        {"error": "Manager approval required"},
    )
    assert refused["diagnostics"]["code"] == "RELAY_APPROVAL_REQUIRED"
    assert refused["relay"]["hands_action"] == "idle_wait_for_brain_chat"
    assert idle in refused["output"]

    # Negative: an exported discovery handoff executes and does not idle.
    discovery = (
        "<hands_discovery_task>\n"
        "<context_phase>map</context_phase>\n"
        "</hands_discovery_task>"
    )

    def export_ok(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/projects/resolve":
            return _bound_resolve()
        if request.url.path.endswith("/prompt"):
            return _json_response(
                202, {"turn_id": "turn_1", "user_message": {"message_id": "user_1"}}
            )
        if "/turns/" in request.url.path:
            return _json_response(200, _turn_payload("done", discovery))
        if request.url.path.endswith("/relay/export"):
            return _json_response(
                200,
                {
                    "ok": True,
                    "inbox_relpath": "tasks/.relay/inbox/hoff_ok.xml",
                    "trigger_text": "Execute relay handoff tasks/.relay/inbox/hoff_ok.xml",
                    "handoff": {"handoff_id": "hoff_ok"},
                },
            )
        return _json_response(500, {"error": "unexpected"})

    exported = _run_mock(tmp_path / "idle-export", export_ok)
    assert exported["status"] == "XML_EXTRACTED"
    assert exported["relay"]["hands_action"] == "execute_handoff"
    assert idle not in exported["output"]


def test_brain_bridge_server_runs_without_litellm_and_fails_closed_for_automatic(
    tmp_path, monkeypatch
):
    """The surviving bridge imports with no provider package and locks retired modes."""
    import importlib.util
    from concurrent.futures import ThreadPoolExecutor

    repo = Path(__file__).resolve().parent.parent
    gated = (
        repo / "mcp-brain-bridge" / "server.py",
        repo / "mcp-brain-bridge" / "pyproject.toml",
        repo / "mcp-brain-bridge" / "uv.lock",
    )
    monkeypatch.setitem(sys.modules, "litellm", None)
    spec = importlib.util.spec_from_file_location(
        "brain_bridge_nolitellm", BRIDGE_DIR / "server.py"
    )
    assert spec is not None and spec.loader is not None
    loaded = importlib.util.module_from_spec(spec)
    sys.modules["brain_bridge_nolitellm"] = loaded
    spec.loader.exec_module(loaded)
    call = loaded.brain_turn.fn if hasattr(loaded.brain_turn, "fn") else loaded.brain_turn

    # Negative: import succeeds with the provider package blocked, and gated files stay clean.
    for path in gated:
        text = path.read_text(encoding="utf-8")
        assert "litellm" not in text.lower(), path

    def _locked_project(name: str, mode_text: str | None) -> Path:
        root = _project(tmp_path, name)
        if mode_text is not None:
            cfg = root / ".opencode"
            cfg.mkdir()
            (cfg / "cognitive-mode.json").write_text(mode_text, encoding="utf-8")
        return root

    def _assert_manual_lock(result: dict) -> None:
        assert result["status"] == "REPORT"
        assert result["diagnostics"]["code"] == "MODE_LOCKED_MANUAL"
        assert result["mode"] == "manual"
        assert result["xml_blocks"] == []
        assert result["model"] == "manual-locked"
        guidance = result["output"]
        assert "relay" in guidance
        assert "COGNITIVE_MODE=automatic" not in guidance

    # Boundary: retired automatic and an unset switch both fail closed to manual.
    automatic = _locked_project("auto-lock", '{"mode": "manual"}')
    monkeypatch.setenv("COGNITIVE_MODE", "automatic")
    _assert_manual_lock(
        call("q", project_root=str(automatic), include_bundle=False, session_id="auto-lock")
    )
    unset = _locked_project("unset-lock", None)
    monkeypatch.delenv("COGNITIVE_MODE", raising=False)
    _assert_manual_lock(
        call("q", project_root=str(unset), include_bundle=False, session_id="unset-lock")
    )

    # Happy: relay mode dispatches to the relay turn with the six server helpers.
    seen: dict = {}

    def _fake_relay(**kwargs):
        seen.clear()
        seen.update(kwargs)
        return {
            "status": "REPORT",
            "xml_blocks": [],
            "output": "mocked-relay",
            "mode": "relay",
            "model": "brain-viewer-relay",
        }

    monkeypatch.setattr(loaded, "_run_relay_v2_turn", _fake_relay)
    relay_root = _locked_project("relay-dispatch", '{"mode": "relay"}')
    monkeypatch.setenv("COGNITIVE_MODE", "relay")
    relay_result = call(
        "relay please",
        project_root=str(relay_root),
        include_bundle=False,
        session_id="relay-dispatch",
    )
    assert relay_result["output"] == "mocked-relay"
    assert seen["task_candidate_fn"] is loaded._task_candidate
    assert seen["diff_candidate_fn"] is loaded._diff_candidate
    assert seen["path_candidates_fn"] is loaded._path_candidates
    assert seen["qa_like_fn"] is loaded._qa_like_prompt
    assert seen["persist_fn"] is loaded.persist_brain_turn_output
    assert seen["shape_fn"] is loaded._shape_oversized_result

    # Concurrency: manual locks and mocked relay turns stay isolated across threads.
    monkeypatch.delenv("COGNITIVE_MODE", raising=False)

    def _isolated_relay(**kwargs):
        root = str(kwargs.get("requested_root") or "")
        return {
            "status": "REPORT",
            "xml_blocks": [],
            "output": f"relay:{root}",
            "mode": "relay",
            "model": "brain-viewer-relay",
        }

    monkeypatch.setattr(loaded, "_run_relay_v2_turn", _isolated_relay)
    jobs = []
    for idx in range(8):
        kind = "manual" if idx % 2 == 0 else "relay"
        root = _locked_project(f"conc-{idx}", '{"mode": "%s"}' % kind)
        jobs.append((kind, root))

    def _run(job):
        kind, root = job
        result = call(
            f"turn-{root.name}",
            project_root=str(root),
            include_bundle=False,
            session_id=f"conc-{root.name}",
        )
        return kind, str(root), result

    with ThreadPoolExecutor(max_workers=8) as pool:
        outcomes = list(pool.map(_run, jobs))
    assert len(outcomes) == 8
    for kind, root, result in outcomes:
        if kind == "manual":
            _assert_manual_lock(result)
            assert "relay:" not in result["output"]
        else:
            assert result["output"] == f"relay:{root}"
            assert result["mode"] == "relay"


def test_wait_for_turn_repolls_during_continuous_chunk_stream_without_ping(tmp_path):
    """Continuous chunk frames must re-poll the turn after the stream poll interval."""
    clock = _Clock()
    state = {"polls": 0, "stream_ended": False}
    progress: list[tuple[int, str]] = []

    class _ChunkStream(httpx.SyncByteStream):
        def __iter__(self):
            # Keep the SSE body open with chunk frames only: no ping and no done.
            while clock.now < 40.0 and state["polls"] < 3:
                clock.now += 1.0
                yield b'event: chunk\ndata: {"text":"tok"}\n\n'
            state["stream_ended"] = True

    def handler(request: httpx.Request) -> httpx.Response:
        if "/turns/" in request.url.path:
            state["polls"] += 1
            if state["polls"] < 3:
                return _json_response(200, _turn_payload("running"))
            # Live terminal status is "done"; the approved case means this completed turn.
            return _json_response(200, _turn_payload("done", "stream poll finished"))
        if request.url.path == "/api/events":
            return httpx.Response(
                200,
                stream=_ChunkStream(),
                headers={"content-type": "text/event-stream"},
            )
        return _json_response(500, {"error": "unexpected"})

    transport = httpx.MockTransport(handler)
    http_client = httpx.Client(transport=transport, base_url="http://127.0.0.1:8110")
    try:
        client = relay_v2.RelayV2Client(
            _config(timeout_s=50.0),
            http_client=http_client,
            monotonic_fn=clock.monotonic,
            sleep_fn=clock.sleep,
        )
        turn, err = client.wait_for_turn(
            "sess_1",
            "turn_1",
            on_progress=lambda ticks, stage: progress.append((ticks, stage)),
        )
    finally:
        http_client.close()

    assert err is None, err
    assert turn is not None
    assert turn["turn"]["status"] == "done"
    assert state["stream_ended"] is False
    assert clock.now >= relay_v2.SSE_STREAM_POLL_INTERVAL_S
    assert progress
    _ = tmp_path


def test_export_handoff_sends_deliver_tmux_false_and_wait_invokes_progress(tmp_path):
    """Export posts deliver_tmux false, and a failing progress callback stays fail-soft."""
    seen: dict[str, dict] = {}
    polls = {"count": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/relay/export"):
            seen["body"] = json.loads(request.content.decode("utf-8"))
            return _json_response(
                200,
                {
                    "ok": True,
                    "handoff": {"handoff_id": "hoff_export"},
                    "inbox_relpath": "tasks/.relay/inbox/hoff_export.xml",
                    "trigger_text": "Execute relay handoff tasks/.relay/inbox/hoff_export.xml",
                },
            )
        if "/turns/" in request.url.path:
            # First poll stays running so the wait reaches a ping and invokes progress.
            polls["count"] += 1
            if polls["count"] == 1:
                return _json_response(200, _turn_payload("running"))
            return _json_response(200, _turn_payload("done", "finished after progress"))
        if request.url.path == "/api/events":
            return httpx.Response(
                200,
                text="event: ping\ndata: {}\n\n",
                headers={"content-type": "text/event-stream"},
            )
        return _json_response(500, {"error": "unexpected"})

    transport = httpx.MockTransport(handler)
    http_client = httpx.Client(transport=transport, base_url="http://127.0.0.1:8110")
    boom_calls: list[tuple[int, str]] = []

    def _boom(ticks: int, stage: str) -> None:
        boom_calls.append((ticks, stage))
        raise RuntimeError("progress sink failed")

    try:
        client = relay_v2.RelayV2Client(_config(), http_client=http_client)
        exported, export_err = client.export_handoff("sess_1", "msg_9")
        turn, wait_err = client.wait_for_turn("sess_1", "turn_1", on_progress=_boom)
    finally:
        http_client.close()

    assert export_err is None, export_err
    assert exported is not None and exported["ok"] is True
    assert seen["body"]["message_id"] == "msg_9"
    assert seen["body"]["deliver_tmux"] is False
    assert wait_err is None, wait_err
    assert turn is not None
    assert turn["turn"]["status"] == "done"
    assert len(boom_calls) >= 1
    _ = tmp_path


def test_brain_turn_mcp_async_keepalive_preserves_sync_and_cleans_up_on_error(monkeypatch):
    """Async MCP brain_turn keeps the sync function and always cancels its keepalive task."""
    import asyncio
    import inspect
    from types import SimpleNamespace

    assert inspect.iscoroutinefunction(bridge.brain_turn) is False
    tool = bridge.mcp._tool_manager.get_tool("brain_turn")
    assert tool is not None
    assert tool.is_async is True
    properties = (tool.parameters or {}).get("properties") or {}
    assert "ctx" not in properties
    assert tool.description == bridge.brain_turn.__doc__
    assert "BARE task number" in (tool.description or "")

    class _FakeContext:
        """Minimal FastMCP Context stand-in that records keepalive notifications."""

        def __init__(self, *, fail: bool = False) -> None:
            self.fail = fail
            self.calls: list[tuple] = []
            self.request_context = SimpleNamespace(meta=None)

        async def report_progress(self, progress, total=None, message=None):
            self.calls.append(("progress", progress, message))
            if self.fail:
                raise RuntimeError("disconnected")

        async def log(self, level, message, *, logger_name=None):
            self.calls.append(("log", level, message, logger_name))
            if self.fail:
                raise RuntimeError("disconnected")

        async def info(self, message, **_extra):
            self.calls.append(("info", message))
            if self.fail:
                raise RuntimeError("disconnected")

    monkeypatch.setattr(bridge, "MCP_KEEPALIVE_INTERVAL_S", 0.02)

    def _slow_ok(*_args, **_kwargs):
        time.sleep(0.07)
        return "ok"

    monkeypatch.setattr(bridge, "_brain_turn_impl", _slow_ok)
    ok_ctx = _FakeContext()

    async def _invoke_ok():
        result = await tool.fn(
            "keepalive",
            include_bundle=False,
            ctx=ok_ctx,
        )
        pending = [
            task
            for task in asyncio.all_tasks()
            if task is not asyncio.current_task() and not task.done()
        ]
        return result, pending

    ok_result, ok_pending = asyncio.run(_invoke_ok())
    assert ok_result == "ok"
    assert len(ok_ctx.calls) >= 2
    assert all(call[0] == "info" for call in ok_ctx.calls)
    assert ok_pending == []

    def _boom(*_args, **_kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(bridge, "_brain_turn_impl", _boom)
    fail_ctx = _FakeContext(fail=True)

    async def _invoke_boom():
        with pytest.raises(RuntimeError, match="boom"):
            await tool.fn("keepalive-error", include_bundle=False, ctx=fail_ctx)
        pending = [
            task
            for task in asyncio.all_tasks()
            if task is not asyncio.current_task() and not task.done()
        ]
        return pending

    boom_pending = asyncio.run(_invoke_boom())
    assert boom_pending == []

    monkeypatch.setattr(bridge, "_brain_turn_impl", _slow_ok)
    soft_ctx = _FakeContext(fail=True)

    async def _invoke_soft():
        result = await tool.fn("keepalive-soft", include_bundle=False, ctx=soft_ctx)
        pending = [
            task
            for task in asyncio.all_tasks()
            if task is not asyncio.current_task() and not task.done()
        ]
        return result, pending

    soft_result, soft_pending = asyncio.run(_invoke_soft())
    assert soft_result == "ok"
    assert soft_pending == []

    token_ctx = _FakeContext()
    token_ctx.request_context = SimpleNamespace(meta=SimpleNamespace(progressToken="tok-1"))

    async def _invoke_token():
        result = await tool.fn("keepalive-token", include_bundle=False, ctx=token_ctx)
        pending = [
            task
            for task in asyncio.all_tasks()
            if task is not asyncio.current_task() and not task.done()
        ]
        return result, pending

    token_result, token_pending = asyncio.run(_invoke_token())
    assert token_result == "ok"
    assert len(token_ctx.calls) >= 2
    assert all(call[0] == "progress" for call in token_ctx.calls)
    assert token_pending == []

    class _InfoOnlyContext:
        """Keepalive stand-in with info and report_progress, but no log method."""

        def __init__(self) -> None:
            self.calls: list[tuple] = []
            self.request_context = SimpleNamespace(meta=None)

        async def report_progress(self, progress, total=None, message=None):
            self.calls.append(("progress", progress, message))

        async def info(self, message, **_extra):
            self.calls.append(("info", message))

    info_ctx = _InfoOnlyContext()

    async def _invoke_info_only():
        result = await tool.fn("keepalive-info", include_bundle=False, ctx=info_ctx)
        pending = [
            task
            for task in asyncio.all_tasks()
            if task is not asyncio.current_task() and not task.done()
        ]
        return result, pending

    info_result, info_pending = asyncio.run(_invoke_info_only())
    assert info_result == "ok"
    assert len(info_ctx.calls) >= 2
    assert all(call[0] == "info" for call in info_ctx.calls)
    assert info_pending == []


def _short_hash(text: str) -> str:
    """Return the same 32-hex digest the relay ack already uses."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:32]


def _build_qa_task_workspace(tmp_path: Path) -> Path:
    """Create a QA task file and one attached source file for dedup tests."""
    root = tmp_path
    (root / "tasks" / "qa").mkdir(parents=True)
    (root / "src").mkdir()
    diff_body = ("UNIQUE_DIFF_MARKER_528\n" * 40)[:800]
    (root / "tasks" / "qa" / "528-sample.md").write_text(
        "\n".join(
            [
                "# Task 528: sample",
                "",
                "## Goal",
                "",
                "UNIQUE_TASK_GOAL_528",
                "",
                "## Execution Log & Reasoning",
                "",
                "QA workspace fixture.",
                "",
                "## Factual Git Diff",
                "",
                "<!-- BEGIN_GIT_DIFF -->",
                diff_body,
                "<!-- END_GIT_DIFF -->",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (root / "src" / "app.py").write_text(
        "UNIQUE_SOURCE_MARKER_528 = True\n",
        encoding="utf-8",
    )
    return root


class _DedupRecorder:
    """Capture submitted prompts, ack hashes, and the next Brain reply."""

    def __init__(self) -> None:
        self.session = {
            "session_id": "sess_528",
            "acp_session_id": "acp_1",
            "harness": "agy",
            "meta": {"usage": {"used": 50000}},
        }
        self.reply = "VERDICT: QA_PASSED"
        self.prompts: list[str] = []
        self.acks: list[dict] = []
        self.turn_seq = 0

    def handler(self, request: httpx.Request) -> httpx.Response:
        body = None
        if request.content:
            body = json.loads(request.content.decode("utf-8"))
        if request.url.path == "/api/projects/resolve":
            return _json_response(
                200,
                {
                    "session": dict(self.session),
                    "relay_status": {"in_flight": False},
                },
            )
        if request.url.path.endswith("/relay/ack"):
            self.acks.append(body or {})
            return _json_response(200, {"ok": True})
        if request.url.path.endswith("/prompt"):
            self.prompts.append(str((body or {}).get("text") or ""))
            self.turn_seq += 1
            return _json_response(
                202,
                {
                    "turn_id": f"turn_{self.turn_seq}",
                    "user_message": {"message_id": f"user_{self.turn_seq}"},
                },
            )
        if "/turns/" in request.url.path:
            turn_id = f"turn_{self.turn_seq}"
            payload = _turn_payload("done", self.reply, message_id=f"msg_{self.turn_seq}")
            payload["turn"]["turn_id"] = turn_id
            return _json_response(200, payload)
        return _json_response(500, {"error": "unexpected"})


def _run_dedup_turn(
    root: Path,
    recorder: _DedupRecorder,
    *,
    user_prompt: str,
    stage: str | None,
    force_attach: bool = False,
    env: dict | None = None,
) -> dict:
    """Run one mocked relay turn against the dedup workspace."""
    clock = _Clock()
    transport = httpx.MockTransport(recorder.handler)
    client = httpx.Client(transport=transport, base_url="http://127.0.0.1:8110")
    environ = {
        "BRAIN_VIEWER_URL": "http://127.0.0.1:8110",
        "BRAIN_VIEWER_TOKEN": TOKEN,
        "BRAIN_RELAY_TIMEOUT_S": "5.0",
    }
    if env:
        environ.update(env)
    call_kwargs = {}
    if force_attach:
        call_kwargs["force_attach"] = True
    try:
        return relay_v2.run_relay_turn(
            user_prompt=user_prompt,
            pre=_pre(root, task_id="528"),
            requested_root=str(root),
            mode_source="test",
            include_bundle=True,
            include_diff=True,
            context_paths=["src/app.py"],
            stage=stage,
            task_candidate_fn=bridge._task_candidate,
            diff_candidate_fn=bridge._diff_candidate,
            path_candidates_fn=bridge._path_candidates,
            qa_like_fn=bridge._qa_like_prompt,
            persist_fn=bridge.persist_brain_turn_output,
            shape_fn=lambda _result: None,
            env=environ,
            http_client=client,
            monotonic_fn=clock.monotonic,
            sleep_fn=clock.sleep,
            gmtime_fn=time.gmtime,
            **call_kwargs,
        )
    finally:
        client.close()


def _qa_then_ready(root: Path, recorder: _DedupRecorder) -> dict:
    """Complete one QA_PASSED turn and return its relay result."""
    recorder.reply = "adversarial notes\nVERDICT: QA_PASSED"
    return _run_dedup_turn(
        root,
        recorder,
        user_prompt="[QA Engineer], please perform adversarial testing.",
        stage="qa",
    )


def test_qa_passed_to_review_reuses_unchanged_diff_and_attachments_while_keeping_ack_diff_hash(
    tmp_path,
):
    """Unchanged QA_PASSED to review reuses attachments and keeps the ack hash."""
    root = _build_qa_task_workspace(tmp_path)
    recorder = _DedupRecorder()
    qa = _qa_then_ready(root, recorder)
    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[0]
    assert "UNIQUE_SOURCE_MARKER_528" in recorder.prompts[0]
    assert "UNIQUE_TASK_GOAL_528" in recorder.prompts[0]
    state_path = root / "tasks" / ".sessions" / "relay-payload-state.json"
    assert state_path.is_file()
    assert stat.S_IMODE(state_path.stat().st_mode) == 0o600
    stored = state_path.read_text(encoding="utf-8")
    assert "UNIQUE_DIFF_MARKER_528" not in stored
    assert "UNIQUE_SOURCE_MARKER_528" not in stored

    recorder.reply = "review notes\nPO_REVIEW_PENDING"
    review = _run_dedup_turn(
        root,
        recorder,
        user_prompt="Handoff-ID: hoff_aabbccddeeff\n[Code Reviewer], please perform the final review.",
        stage="review",
    )
    review_prompt = recorder.prompts[1]
    diff_text = str(bridge._diff_candidate("528", project_root=str(root)).get("text") or "")
    expected_hash = _short_hash(diff_text)
    assert "UNIQUE_DIFF_MARKER_528" not in review_prompt
    assert "UNIQUE_SOURCE_MARKER_528" not in review_prompt
    assert "[diff-unchanged]" in review_prompt
    assert "[paths-unchanged]" in review_prompt
    assert "[task-unchanged]" in review_prompt
    assert expected_hash in review_prompt
    assert qa["relay"]["turn_id"] in review_prompt
    dedup = review["relay"]["payload_dedup"]
    assert dedup["applied"] is True
    assert dedup["reason"] == "unchanged_qa_passed_to_review"
    assert dedup["chars_saved"] > 0
    assert recorder.acks[-1]["diff_hash"] == expected_hash

    recorder.reply = "second review\nPO_REVIEW_PENDING"
    again = _run_dedup_turn(
        root,
        recorder,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[2]
    assert again["relay"]["payload_dedup"]["applied"] is False
    assert again["relay"]["payload_dedup"]["reason"] == "no_prior_qa_passed"


def test_review_reattaches_full_payload_after_diff_file_or_task_edit(tmp_path):
    """Diff, source, or task-only edits change what the review turn re-attaches."""
    # Sub-case A: edited diff forces a full re-attach.
    root_a = _build_qa_task_workspace(tmp_path / "diff-edit")
    rec_a = _DedupRecorder()
    _qa_then_ready(root_a, rec_a)
    task_a = root_a / "tasks" / "qa" / "528-sample.md"
    task_a.write_text(
        task_a.read_text(encoding="utf-8").replace(
            "UNIQUE_DIFF_MARKER_528", "UNIQUE_DIFF_EDITED_528"
        ),
        encoding="utf-8",
    )
    rec_a.reply = "PO_REVIEW_PENDING"
    edited = _run_dedup_turn(
        root_a,
        rec_a,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert "UNIQUE_DIFF_EDITED_528" in rec_a.prompts[-1]
    assert "UNIQUE_SOURCE_MARKER_528" in rec_a.prompts[-1]
    assert "UNIQUE_TASK_GOAL_528" in rec_a.prompts[-1]
    assert edited["relay"]["payload_dedup"]["applied"] is False
    assert edited["relay"]["payload_dedup"]["reason"] == "diff_changed"

    # Sub-case B: edited source file forces a full re-attach.
    root_b = _build_qa_task_workspace(tmp_path / "file-edit")
    rec_b = _DedupRecorder()
    _qa_then_ready(root_b, rec_b)
    (root_b / "src" / "app.py").write_text(
        "UNIQUE_SOURCE_EDITED_528 = True\n",
        encoding="utf-8",
    )
    rec_b.reply = "PO_REVIEW_PENDING"
    file_edit = _run_dedup_turn(
        root_b,
        rec_b,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert "UNIQUE_DIFF_MARKER_528" in rec_b.prompts[-1]
    assert "UNIQUE_SOURCE_EDITED_528" in rec_b.prompts[-1]
    assert "UNIQUE_TASK_GOAL_528" in rec_b.prompts[-1]
    assert file_edit["relay"]["payload_dedup"]["applied"] is False
    assert file_edit["relay"]["payload_dedup"]["reason"] == "file_changed"

    # Sub-case C: only the task working body changed.
    root_c = _build_qa_task_workspace(tmp_path / "task-edit")
    rec_c = _DedupRecorder()
    _qa_then_ready(root_c, rec_c)
    task_c = root_c / "tasks" / "qa" / "528-sample.md"
    task_c.write_text(
        task_c.read_text(encoding="utf-8").replace(
            "QA workspace fixture.",
            "QA workspace fixture.\nQA Round 1: QA_PASSED",
        ),
        encoding="utf-8",
    )
    rec_c.reply = "PO_REVIEW_PENDING"
    task_edit = _run_dedup_turn(
        root_c,
        rec_c,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    prompt_c = rec_c.prompts[-1]
    assert "QA Round 1: QA_PASSED" in prompt_c
    assert "UNIQUE_DIFF_MARKER_528" not in prompt_c
    assert "UNIQUE_SOURCE_MARKER_528" not in prompt_c
    dedup_c = task_edit["relay"]["payload_dedup"]
    assert dedup_c["applied"] is True
    assert "diff" in dedup_c["deduped_slots"]
    assert "task" not in dedup_c["deduped_slots"]


def test_review_reattaches_full_payload_on_session_or_acp_session_switch(tmp_path):
    """A Brain session or ACP session switch re-attaches the full payload."""
    root = _build_qa_task_workspace(tmp_path / "session")
    recorder = _DedupRecorder()
    recorder.session["session_id"] = "sess_A"
    _qa_then_ready(root, recorder)
    recorder.session["session_id"] = "sess_B"
    recorder.reply = "PO_REVIEW_PENDING"
    switched = _run_dedup_turn(
        root,
        recorder,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[-1]
    assert switched["relay"]["payload_dedup"]["applied"] is False

    root_acp = _build_qa_task_workspace(tmp_path / "acp")
    rec_acp = _DedupRecorder()
    rec_acp.session["session_id"] = "sess_A"
    rec_acp.session["acp_session_id"] = "acp_1"
    _qa_then_ready(root_acp, rec_acp)
    rec_acp.session["acp_session_id"] = "acp_2"
    rec_acp.reply = "PO_REVIEW_PENDING"
    acp_switch = _run_dedup_turn(
        root_acp,
        rec_acp,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert "UNIQUE_DIFF_MARKER_528" in rec_acp.prompts[-1]
    assert acp_switch["relay"]["payload_dedup"]["applied"] is False
    assert acp_switch["relay"]["payload_dedup"]["reason"] == "acp_session_switched"


def test_review_reattaches_full_payload_on_compaction_boundary_or_usage_drop(tmp_path):
    """Usage drop, compaction marker change, or explicit compacted flag re-attaches."""
    root = _build_qa_task_workspace(tmp_path / "usage")
    recorder = _DedupRecorder()
    recorder.session["meta"] = {"usage": {"used": 80000}}
    _qa_then_ready(root, recorder)
    recorder.session["meta"] = {"usage": {"used": 20000}}
    recorder.reply = "PO_REVIEW_PENDING"
    dropped = _run_dedup_turn(
        root,
        recorder,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[-1]
    assert dropped["relay"]["payload_dedup"]["applied"] is False
    assert dropped["relay"]["payload_dedup"]["reason"] == "usage_drop_compaction"

    root_epoch = _build_qa_task_workspace(tmp_path / "epoch")
    rec_epoch = _DedupRecorder()
    rec_epoch.session["meta"] = {"compaction_epoch": 1}
    _qa_then_ready(root_epoch, rec_epoch)
    rec_epoch.session["meta"] = {"compaction_epoch": 2}
    rec_epoch.reply = "PO_REVIEW_PENDING"
    epoch = _run_dedup_turn(
        root_epoch,
        rec_epoch,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert "UNIQUE_DIFF_MARKER_528" in rec_epoch.prompts[-1]
    assert epoch["relay"]["payload_dedup"]["applied"] is False
    assert epoch["relay"]["payload_dedup"]["reason"] == "compaction_boundary"

    root_direct = _build_qa_task_workspace(tmp_path / "direct")
    diff_cand = bridge._diff_candidate("528", project_root=str(root_direct))
    task_cand = bridge._task_candidate("528", project_root=str(root_direct))
    path_cand = bridge._path_candidates(["src/app.py"], project_root=str(root_direct))[0]
    valid_state = {
        "session_id": "sess_528",
        "acp_session_id": "acp_1",
        "task_id": "528",
        "turn_id": "turn_qa",
        "qa_passed": True,
        "usage_used": 50000,
        "compaction_marker": "",
        "diff": {
            "path": str(diff_cand.get("path") or ""),
            "hash": _short_hash(str(diff_cand.get("text") or "")),
            "chars": len(str(diff_cand.get("text") or "")),
            "truncated": False,
        },
        "task": {
            "path": str(task_cand.get("path") or ""),
            "hash": _short_hash(str(task_cand.get("text") or "")),
            "chars": len(str(task_cand.get("text") or "")),
            "truncated": False,
        },
        "paths": {
            str(path_cand.get("path") or "src/app.py"): {
                "hash": _short_hash(str(path_cand.get("text") or "")),
                "chars": len(str(path_cand.get("text") or "")),
                "truncated": False,
            }
        },
    }
    composed, meta = relay_v2.compose_relay_prompt(
        user_prompt="[Code Reviewer], please perform the final review.",
        project_root=str(root_direct),
        task_id="528",
        include_bundle=True,
        include_diff=True,
        context_paths=["src/app.py"],
        max_prompt_chars=400_000,
        task_candidate_fn=bridge._task_candidate,
        diff_candidate_fn=bridge._diff_candidate,
        path_candidates_fn=bridge._path_candidates,
        qa_like_fn=bridge._qa_like_prompt,
        stage="review",
        prior_payload_state=valid_state,
        current_session={
            "session_id": "sess_528",
            "acp_session_id": "acp_1",
            "meta": {"usage": {"used": 50000}},
        },
        compacted=True,
    )
    assert "UNIQUE_DIFF_MARKER_528" in composed
    assert meta["dedup"]["applied"] is False
    assert meta["dedup"]["reason"] == "explicit_compaction_boundary"


def test_review_reattaches_on_force_attach_env_qa_rejected_truncated_and_mcp_schema(
    tmp_path,
):
    """Force attach, rejected QA, prior truncation, and the MCP schema stay fail-closed."""
    import inspect

    root = _build_qa_task_workspace(tmp_path / "force")
    recorder = _DedupRecorder()
    _qa_then_ready(root, recorder)
    recorder.reply = "PO_REVIEW_PENDING"
    forced = _run_dedup_turn(
        root,
        recorder,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
        force_attach=True,
    )
    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[-1]
    assert forced["relay"]["payload_dedup"]["applied"] is False
    assert forced["relay"]["payload_dedup"]["reason"] == "force_attach"

    root_env = _build_qa_task_workspace(tmp_path / "env")
    rec_env = _DedupRecorder()
    _qa_then_ready(root_env, rec_env)
    rec_env.reply = "PO_REVIEW_PENDING"
    env_forced = _run_dedup_turn(
        root_env,
        rec_env,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
        env={"BRAIN_RELAY_FORCE_ATTACH": "1"},
    )
    assert "UNIQUE_DIFF_MARKER_528" in rec_env.prompts[-1]
    assert env_forced["relay"]["payload_dedup"]["applied"] is False
    assert env_forced["relay"]["payload_dedup"]["reason"] == "force_attach"

    root_rej = _build_qa_task_workspace(tmp_path / "rejected")
    rec_rej = _DedupRecorder()
    rec_rej.reply = "```\nVERDICT: QA_PASSED\n```\nVERDICT: QA_REJECTED"
    _run_dedup_turn(
        root_rej,
        rec_rej,
        user_prompt="[QA Engineer], please perform adversarial testing.",
        stage="qa",
    )
    rec_rej.reply = "PO_REVIEW_PENDING"
    rejected = _run_dedup_turn(
        root_rej,
        rec_rej,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert "UNIQUE_DIFF_MARKER_528" in rec_rej.prompts[-1]
    assert rejected["relay"]["payload_dedup"]["applied"] is False
    assert rejected["relay"]["payload_dedup"]["reason"] == "no_prior_qa_passed"

    root_trunc = _build_qa_task_workspace(tmp_path / "trunc")
    diff_cand = bridge._diff_candidate("528", project_root=str(root_trunc))
    task_cand = bridge._task_candidate("528", project_root=str(root_trunc))
    path_cand = bridge._path_candidates(["src/app.py"], project_root=str(root_trunc))[0]
    prior = {
        "session_id": "sess_528",
        "acp_session_id": "acp_1",
        "task_id": "528",
        "turn_id": "turn_qa",
        "qa_passed": True,
        "usage_used": None,
        "compaction_marker": "",
        "diff": {
            "path": str(diff_cand.get("path") or ""),
            "hash": _short_hash(str(diff_cand.get("text") or "")),
            "chars": len(str(diff_cand.get("text") or "")),
            "truncated": True,
        },
        "task": {
            "path": str(task_cand.get("path") or ""),
            "hash": _short_hash(str(task_cand.get("text") or "")),
            "chars": len(str(task_cand.get("text") or "")),
            "truncated": False,
        },
        "paths": {
            str(path_cand.get("path") or "src/app.py"): {
                "hash": _short_hash(str(path_cand.get("text") or "")),
                "chars": len(str(path_cand.get("text") or "")),
                "truncated": False,
            }
        },
    }
    composed, meta = relay_v2.compose_relay_prompt(
        user_prompt="[Code Reviewer], please perform the final review.",
        project_root=str(root_trunc),
        task_id="528",
        include_bundle=True,
        include_diff=True,
        context_paths=["src/app.py"],
        max_prompt_chars=400_000,
        task_candidate_fn=bridge._task_candidate,
        diff_candidate_fn=bridge._diff_candidate,
        path_candidates_fn=bridge._path_candidates,
        qa_like_fn=bridge._qa_like_prompt,
        stage="review",
        prior_payload_state=prior,
        current_session={
            "session_id": "sess_528",
            "acp_session_id": "acp_1",
            "meta": {},
        },
    )
    assert "UNIQUE_DIFF_MARKER_528" in composed
    assert meta["dedup"]["applied"] is False
    assert meta["dedup"]["reason"] == "prior_truncated"

    assert inspect.iscoroutinefunction(bridge.brain_turn) is False
    tool = bridge.mcp._tool_manager.get_tool("brain_turn")
    assert tool is not None
    assert "force_attach" in tool.parameters["properties"]
    assert "ctx" not in tool.parameters["properties"]
    assert tool.description == bridge.brain_turn.__doc__


def test_relay_payload_state_fails_closed_on_corrupt_json_or_symlink(tmp_path):
    """Corrupt or symlinked payload state falls back to a full review attach."""
    root = _build_qa_task_workspace(tmp_path / "corrupt")
    recorder = _DedupRecorder()
    _qa_then_ready(root, recorder)
    state_path = root / "tasks" / ".sessions" / "relay-payload-state.json"
    state_path.write_text("{corrupt-json", encoding="utf-8")
    recorder.reply = "PO_REVIEW_PENDING"
    corrupt = _run_dedup_turn(
        root,
        recorder,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert "UNIQUE_DIFF_MARKER_528" in recorder.prompts[-1]
    assert corrupt["relay"]["payload_dedup"]["applied"] is False

    root_link = _build_qa_task_workspace(tmp_path / "symlink")
    sessions = root_link / "tasks" / ".sessions"
    sessions.mkdir(parents=True)
    outside = root_link / "outside.txt"
    outside.write_text("sentinel", encoding="utf-8")
    (sessions / "relay-payload-state.json").symlink_to(outside)
    rec_link = _DedupRecorder()
    qa = _qa_then_ready(root_link, rec_link)
    assert qa["status"] == "REPORT"
    assert outside.read_text(encoding="utf-8") == "sentinel"
    rec_link.reply = "PO_REVIEW_PENDING"
    linked = _run_dedup_turn(
        root_link,
        rec_link,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert "UNIQUE_DIFF_MARKER_528" in rec_link.prompts[-1]
    assert linked["relay"]["payload_dedup"]["applied"] is False
    assert outside.read_text(encoding="utf-8") == "sentinel"


def test_payload_manifest_truncation_isolated_per_slot_on_shared_task_path(tmp_path):
    """Shared diff/task filenames must track truncation per (slot, path) and dropped slots."""
    root = _build_qa_task_workspace(tmp_path / "slot-isolation")
    task_file = root / "tasks" / "qa" / "528-sample.md"
    large_goal = "GOAL_PADDING_BLOCK_528 " * 220
    diff_body = ("UNIQUE_DIFF_MARKER_528\n" * 12)[:260]
    task_file.write_text(
        "\n".join(
            [
                "# Task 528: sample",
                "",
                "## Goal",
                "",
                large_goal,
                "",
                "## Factual Git Diff",
                "",
                "<!-- BEGIN_GIT_DIFF -->",
                diff_body,
                "<!-- END_GIT_DIFF -->",
                "",
            ]
        ),
        encoding="utf-8",
    )
    qa_prompt = "[QA Engineer], please perform adversarial testing."
    diff_cand = bridge._diff_candidate("528", project_root=str(root))
    assert diff_cand is not None
    # Budget fits base prompt + full diff, but forces the shared-path task slot to truncate or drop.
    tight_budget = len(qa_prompt) + len(str(diff_cand.get("text") or "")) + 220
    _, qa_meta = relay_v2.compose_relay_prompt(
        user_prompt=qa_prompt,
        project_root=str(root),
        task_id="528",
        include_bundle=True,
        include_diff=True,
        context_paths=None,
        max_prompt_chars=tight_budget,
        task_candidate_fn=bridge._task_candidate,
        diff_candidate_fn=bridge._diff_candidate,
        path_candidates_fn=bridge._path_candidates,
        qa_like_fn=bridge._qa_like_prompt,
        stage="qa",
    )
    manifest = qa_meta["payload_manifest"]
    assert manifest["diff"]["truncated"] is False
    assert manifest["task"]["truncated"] is True

    prior_state = {
        "session_id": "sess_528",
        "acp_session_id": "acp_1",
        "task_id": "528",
        "turn_id": "turn_qa_1",
        "qa_passed": True,
        "usage_used": 50000,
        "compaction_marker": "",
        "diff": manifest["diff"],
        "task": manifest["task"],
        "paths": manifest["paths"],
    }
    review_prompt, review_meta = relay_v2.compose_relay_prompt(
        user_prompt="[Code Reviewer], please perform the final review.",
        project_root=str(root),
        task_id="528",
        include_bundle=True,
        include_diff=True,
        context_paths=None,
        max_prompt_chars=400_000,
        task_candidate_fn=bridge._task_candidate,
        diff_candidate_fn=bridge._diff_candidate,
        path_candidates_fn=bridge._path_candidates,
        qa_like_fn=bridge._qa_like_prompt,
        stage="review",
        prior_payload_state=prior_state,
        current_session={
            "session_id": "sess_528",
            "acp_session_id": "acp_1",
            "meta": {"usage": {"used": 50000}},
        },
    )
    assert review_meta["dedup"]["applied"] is True
    assert "[diff-unchanged]" in review_prompt
    assert "[task-unchanged]" not in review_prompt
    assert "GOAL_PADDING_BLOCK_528" in review_prompt

    # Case 2: diff itself is truncated while a smaller same-path task body fits or drops.
    root_diff_trunc = _build_qa_task_workspace(tmp_path / "diff-truncated")
    task_file_2 = root_diff_trunc / "tasks" / "qa" / "528-sample.md"
    huge_diff = ("HUGE_DIFF_LINE_528\n" * 400)
    task_file_2.write_text(
        "\n".join(
            [
                "# Task 528: sample",
                "",
                "## Goal",
                "",
                "SHORT_GOAL_528",
                "",
                "## Factual Git Diff",
                "",
                "<!-- BEGIN_GIT_DIFF -->",
                huge_diff,
                "<!-- END_GIT_DIFF -->",
                "",
            ]
        ),
        encoding="utf-8",
    )
    _, qa_meta_2 = relay_v2.compose_relay_prompt(
        user_prompt=qa_prompt,
        project_root=str(root_diff_trunc),
        task_id="528",
        include_bundle=True,
        include_diff=True,
        context_paths=None,
        max_prompt_chars=1200,
        task_candidate_fn=bridge._task_candidate,
        diff_candidate_fn=bridge._diff_candidate,
        path_candidates_fn=bridge._path_candidates,
        qa_like_fn=bridge._qa_like_prompt,
        stage="qa",
    )
    manifest_2 = qa_meta_2["payload_manifest"]
    assert manifest_2["diff"]["truncated"] is True
    prior_state_2 = {
        "session_id": "sess_528",
        "acp_session_id": "acp_1",
        "task_id": "528",
        "turn_id": "turn_qa_2",
        "qa_passed": True,
        "usage_used": 50000,
        "compaction_marker": "",
        "diff": manifest_2["diff"],
        "task": manifest_2["task"],
        "paths": manifest_2["paths"],
    }
    review_prompt_2, review_meta_2 = relay_v2.compose_relay_prompt(
        user_prompt="[Code Reviewer], please perform the final review.",
        project_root=str(root_diff_trunc),
        task_id="528",
        include_bundle=True,
        include_diff=True,
        context_paths=None,
        max_prompt_chars=400_000,
        task_candidate_fn=bridge._task_candidate,
        diff_candidate_fn=bridge._diff_candidate,
        path_candidates_fn=bridge._path_candidates,
        qa_like_fn=bridge._qa_like_prompt,
        stage="review",
        prior_payload_state=prior_state_2,
        current_session={
            "session_id": "sess_528",
            "acp_session_id": "acp_1",
            "meta": {"usage": {"used": 50000}},
        },
    )
    assert review_meta_2["dedup"]["applied"] is False
    assert review_meta_2["dedup"]["reason"] == "prior_truncated"
    assert "HUGE_DIFF_LINE_528" in review_prompt_2


def test_review_fails_closed_on_vanished_diff_acp_reset_unavailable_non_qa_and_tmp_cleanup(
    tmp_path, monkeypatch
):
    """Vanished diff, cleared ACP ID, unavailable stubs, non-QA stage, and failed saves stay safe."""
    # Sub-case A: diff block emptied between QA_PASSED and review forces full re-attach.
    root_a = _build_qa_task_workspace(tmp_path / "vanished-diff")
    rec_a = _DedupRecorder()
    _qa_then_ready(root_a, rec_a)
    task_a = root_a / "tasks" / "qa" / "528-sample.md"
    task_a.write_text(
        "# Task 528: sample\n\n## Goal\n\nUNIQUE_TASK_GOAL_528\n\n"
        "## Factual Git Diff\n\n<!-- BEGIN_GIT_DIFF -->\n<!-- END_GIT_DIFF -->\n",
        encoding="utf-8",
    )
    rec_a.reply = "PO_REVIEW_PENDING"
    vanished = _run_dedup_turn(
        root_a,
        rec_a,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert vanished["relay"]["payload_dedup"]["applied"] is False
    assert vanished["relay"]["payload_dedup"]["reason"] == "diff_changed"
    assert "UNIQUE_SOURCE_MARKER_528" in rec_a.prompts[-1]

    # Sub-case B: ACP session reset from acp_1 to empty fails closed.
    root_b = _build_qa_task_workspace(tmp_path / "acp-reset")
    rec_b = _DedupRecorder()
    rec_b.session["acp_session_id"] = "acp_1"
    _qa_then_ready(root_b, rec_b)
    rec_b.session["acp_session_id"] = ""
    rec_b.reply = "PO_REVIEW_PENDING"
    acp_reset = _run_dedup_turn(
        root_b,
        rec_b,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert acp_reset["relay"]["payload_dedup"]["applied"] is False
    assert acp_reset["relay"]["payload_dedup"]["reason"] == "acp_session_switched"
    assert "UNIQUE_DIFF_MARKER_528" in rec_b.prompts[-1]

    # Sub-case C: unavailable context_paths entry is never hashed or deduplicated.
    root_c = _build_qa_task_workspace(tmp_path / "unavailable-path")
    _, qa_meta_c = relay_v2.compose_relay_prompt(
        user_prompt="[QA Engineer], please perform adversarial testing.",
        project_root=str(root_c),
        task_id="528",
        include_bundle=True,
        include_diff=True,
        context_paths=["src/app.py", "src/missing.py"],
        max_prompt_chars=400_000,
        task_candidate_fn=bridge._task_candidate,
        diff_candidate_fn=bridge._diff_candidate,
        path_candidates_fn=bridge._path_candidates,
        qa_like_fn=bridge._qa_like_prompt,
        stage="qa",
    )
    manifest_c = qa_meta_c["payload_manifest"]
    assert "src/app.py" in manifest_c["paths"]
    assert "src/missing.py" not in manifest_c["paths"]
    prior_c = {
        "session_id": "sess_528",
        "acp_session_id": "acp_1",
        "task_id": "528",
        "turn_id": "turn_qa_c",
        "qa_passed": True,
        "usage_used": 50000,
        "compaction_marker": "",
        "diff": manifest_c["diff"],
        "task": manifest_c["task"],
        "paths": manifest_c["paths"],
    }
    rev_c, rev_meta_c = relay_v2.compose_relay_prompt(
        user_prompt="[Code Reviewer], please perform the final review.",
        project_root=str(root_c),
        task_id="528",
        include_bundle=True,
        include_diff=True,
        context_paths=["src/app.py", "src/missing.py"],
        max_prompt_chars=400_000,
        task_candidate_fn=bridge._task_candidate,
        diff_candidate_fn=bridge._diff_candidate,
        path_candidates_fn=bridge._path_candidates,
        qa_like_fn=bridge._qa_like_prompt,
        stage="review",
        prior_payload_state=prior_c,
        current_session={
            "session_id": "sess_528",
            "acp_session_id": "acp_1",
            "meta": {"usage": {"used": 50000}},
        },
    )
    assert rev_meta_c["dedup"]["applied"] is True
    assert "UNIQUE_SOURCE_MARKER_528" not in rev_c
    assert "[unavailable:" in rev_c
    assert "[paths-unchanged] src/missing.py" not in rev_c

    # Sub-case D: explicit non-QA stage cannot arm qa_passed dedup.
    root_d = _build_qa_task_workspace(tmp_path / "non-qa-stage")
    rec_d = _DedupRecorder()
    rec_d.reply = "Plan summary quoting prior verdict.\nVERDICT: QA_PASSED"
    _run_dedup_turn(
        root_d,
        rec_d,
        user_prompt="Review the architectural plan before implementation.",
        stage="plan",
    )
    rec_d.reply = "PO_REVIEW_PENDING"
    after_plan = _run_dedup_turn(
        root_d,
        rec_d,
        user_prompt="[Code Reviewer], please perform the final review.",
        stage="review",
    )
    assert after_plan["relay"]["payload_dedup"]["applied"] is False
    assert after_plan["relay"]["payload_dedup"]["reason"] == "no_prior_qa_passed"
    assert "UNIQUE_DIFF_MARKER_528" in rec_d.prompts[-1]

    # Sub-case E: failed os.replace cleans up its temp file in tasks/.sessions/.
    root_e = _build_qa_task_workspace(tmp_path / "tmp-cleanup")
    def _boom_replace(_src, _dst):
        raise OSError("simulated replace failure")
    monkeypatch.setattr(relay_v2.os, "replace", _boom_replace)
    saved = relay_v2._save_payload_state(root_e, "sess_528", {"qa_passed": True})
    assert saved is False
    assert list((root_e / "tasks" / ".sessions").glob("*.tmp")) == []


def test_relay_compose_summarizes_large_generated_diff_and_preserves_dedup_hash_sensitivity(
    tmp_path,
):
    """compose_relay_prompt keeps >450k generated diffs below 400k, preserves dedup, and invalidates on equal-delta lock edits."""
    root = tmp_path / "relay-525"
    (root / "tasks" / "qa").mkdir(parents=True)
    big_lock_lines = "\n".join(f'+sha256 = "{"b" * 80}-{i}"' for i in range(2500))
    big_harness_lines = "\n".join(
        f"+generated line {i:04d} " + ("c" * 90) for i in range(2200)
    )
    diff_v1 = (
        "diff --git a/uv.lock b/uv.lock\n"
        "index 1111111..2222222 100644\n"
        "--- a/uv.lock\n"
        "+++ b/uv.lock\n"
        "@@ -1,1 +1,2500 @@\n"
        '-version = "1.0.0"\n'
        '+version = "1.0.1"\n'
        + big_lock_lines
        + "\n"
        "diff --git a/harnesses/codex/AGENTS.md b/harnesses/codex/AGENTS.md\n"
        "new file mode 100644\n"
        "index 0000000..3333333\n"
        "--- /dev/null\n"
        "+++ b/harnesses/codex/AGENTS.md\n"
        "@@ -0,0 +1,2200 @@\n"
        + big_harness_lines
        + "\n"
        "diff --git a/mcp-brain-bridge/server.py b/mcp-brain-bridge/server.py\n"
        "index 4444444..5555555 100644\n"
        "--- a/mcp-brain-bridge/server.py\n"
        "+++ b/mcp-brain-bridge/server.py\n"
        "@@ -10,1 +10,2 @@\n"
        "+RELAY_HAND_CODE_SENTINEL_525 = True\n"
    )
    assert len(diff_v1) > 450_000
    task_file = root / "tasks" / "qa" / "525-sample.md"
    task_file.write_text(
        "# Task 525: sample\n\n## Goal\n\nGoal body.\n\n## Factual Git Diff\n\n"
        f"<!-- BEGIN_GIT_DIFF -->\n\n```diff\n{diff_v1}\n```\n<!-- END_GIT_DIFF -->\n",
        encoding="utf-8",
    )

    qa_prompt, qa_meta = relay_v2.compose_relay_prompt(
        user_prompt="[QA Engineer], please perform adversarial testing.",
        project_root=str(root),
        task_id="525",
        include_bundle=True,
        include_diff=True,
        context_paths=None,
        max_prompt_chars=400_000,
        task_candidate_fn=bridge._task_candidate,
        diff_candidate_fn=bridge._diff_candidate,
        path_candidates_fn=bridge._path_candidates,
        qa_like_fn=bridge._qa_like_prompt,
        stage="qa",
    )
    assert len(qa_prompt) < 30_000
    assert qa_meta["truncated_count"] == 0
    assert "[generated-diff-summary: 2 file(s) summarized" in qa_prompt
    assert "RELAY_HAND_CODE_SENTINEL_525 = True" in qa_prompt
    assert qa_meta["payload_manifest"]["diff"]["truncated"] is False
    hash_v1 = qa_meta["diff_hash"]
    assert isinstance(hash_v1, str) and len(hash_v1) == 32

    prior_state = {
        "session_id": "sess_525",
        "acp_session_id": "acp_1",
        "task_id": "525",
        "turn_id": "turn_qa_525",
        "qa_passed": True,
        "usage_used": 50000,
        "compaction_marker": "",
        "diff": qa_meta["payload_manifest"]["diff"],
        "task": qa_meta["payload_manifest"]["task"],
        "paths": qa_meta["payload_manifest"]["paths"],
    }
    rev_prompt, rev_meta = relay_v2.compose_relay_prompt(
        user_prompt="[Code Reviewer], please perform the final review.",
        project_root=str(root),
        task_id="525",
        include_bundle=True,
        include_diff=True,
        context_paths=None,
        max_prompt_chars=400_000,
        task_candidate_fn=bridge._task_candidate,
        diff_candidate_fn=bridge._diff_candidate,
        path_candidates_fn=bridge._path_candidates,
        qa_like_fn=bridge._qa_like_prompt,
        stage="review",
        prior_payload_state=prior_state,
        current_session={
            "session_id": "sess_525",
            "acp_session_id": "acp_1",
            "meta": {"usage": {"used": 50000}},
        },
    )
    assert rev_meta["dedup"]["applied"] is True
    assert "[diff-unchanged]" in rev_prompt
    assert rev_meta["diff_hash"] == hash_v1

    # Equal-delta 1-char edit inside uv.lock MUST change diff_hash and invalidate review dedup.
    diff_v2 = diff_v1.replace('+version = "1.0.1"', '+version = "1.0.2"', 1)
    task_file.write_text(
        "# Task 525: sample\n\n## Goal\n\nGoal body.\n\n## Factual Git Diff\n\n"
        f"<!-- BEGIN_GIT_DIFF -->\n\n```diff\n{diff_v2}\n```\n<!-- END_GIT_DIFF -->\n",
        encoding="utf-8",
    )
    rev_changed, rev_changed_meta = relay_v2.compose_relay_prompt(
        user_prompt="[Code Reviewer], please perform the final review.",
        project_root=str(root),
        task_id="525",
        include_bundle=True,
        include_diff=True,
        context_paths=None,
        max_prompt_chars=400_000,
        task_candidate_fn=bridge._task_candidate,
        diff_candidate_fn=bridge._diff_candidate,
        path_candidates_fn=bridge._path_candidates,
        qa_like_fn=bridge._qa_like_prompt,
        stage="review",
        prior_payload_state=prior_state,
        current_session={
            "session_id": "sess_525",
            "acp_session_id": "acp_1",
            "meta": {"usage": {"used": 50000}},
        },
    )
    assert rev_changed_meta["diff_hash"] != hash_v1
    assert rev_changed_meta["dedup"]["applied"] is False
    assert rev_changed_meta["dedup"]["reason"] == "diff_changed"
    assert "RELAY_HAND_CODE_SENTINEL_525 = True" in rev_changed


