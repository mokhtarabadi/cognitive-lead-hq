# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""4-category matrix for safe tmux pointer delivery, auto-loop pause, and Telegram gates."""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest
from starlette.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
VIEWER_DIR = ROOT / "brain-viewer"
STATIC = VIEWER_DIR / "static"
TESTS_DIR = Path(__file__).resolve().parent

if str(VIEWER_DIR) not in sys.path:
    sys.path.insert(0, str(VIEWER_DIR))
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

IMPL_XML = (
    "<hands_implementation_task>\n"
    "<execution_phase>wire delivery</execution_phase>\n"
    "</hands_implementation_task>"
)
HOTFIX_XML = (
    "VERDICT: QA_REJECTED\n"
    "```xml\n"
    "<hands_implementation_task>\n"
    "<execution_phase>hotfix</execution_phase>\n"
    "</hands_implementation_task>\n"
    "```\n"
)


class FakeInbox:
    """Inbox stub that can return an unsafe trigger pointer."""

    def __init__(self, trigger_text: str) -> None:
        self.trigger_text = trigger_text
        self.calls = 0

    def deliver(self, *, project_root, handoff_id, xml_text, metadata):
        self.calls += 1
        inbox = Path(project_root) / "tasks" / ".relay" / "inbox" / f"{handoff_id}.xml"
        inbox.parent.mkdir(parents=True, exist_ok=True)
        inbox.write_text(xml_text, encoding="utf-8")
        os.chmod(inbox, 0o600)
        return {
            "inbox_path": str(inbox),
            "inbox_relpath": f"tasks/.relay/inbox/{handoff_id}.xml",
            "trigger_text": self.trigger_text,
            "bytes": len(xml_text.encode("utf-8")),
        }


class FakeTmux:
    """Scripted tmux runner. Records argv and never touches a live tmux server."""

    def __init__(self) -> None:
        self.calls: list[list[str]] = []
        self.panes: list[dict[str, str]] = []
        self.has_session = False
        self.fail: dict[str, tuple[int, str]] = {}
        self.spawn_command = "opencode"
        self.spawn_cwd = ""
        self.ready_after_lists = 0
        self._lists = 0

    def __call__(self, args: list[str]) -> tuple[int, str, str]:
        self.calls.append(list(args))
        verb = args[0] if args else ""
        if verb in self.fail:
            rc, err = self.fail[verb]
            return rc, "", err
        if verb == "list-panes":
            self._lists += 1
            if self.ready_after_lists and self._lists <= self.ready_after_lists:
                return 0, "", ""
            lines = []
            for pane in self.panes:
                lines.append(
                    "\t".join(
                        [
                            pane["session"],
                            pane["window"],
                            pane["pane_id"],
                            pane["command"],
                            pane["cwd"],
                        ]
                    )
                )
            return 0, "\n".join(lines), ""
        if verb == "has-session":
            return (0, "", "") if self.has_session else (1, "", "can't find session")
        if verb in {"new-session", "new-window"}:
            self.has_session = True
            session = ""
            window = "hands"
            if "-s" in args:
                session = args[args.index("-s") + 1]
            if "-t" in args:
                session = args[args.index("-t") + 1].lstrip("=")
            if "-n" in args:
                window = args[args.index("-n") + 1]
            self.panes = [
                {
                    "session": session,
                    "window": window,
                    "pane_id": "%9",
                    "command": self.spawn_command,
                    "cwd": self.spawn_cwd,
                }
            ]
            return 0, "", ""
        if verb in {"set-buffer", "paste-buffer", "send-keys", "delete-buffer"}:
            return 0, "", ""
        return 1, "", f"unexpected tmux verb {verb}"


class RecordingDelivery:
    """HandsDeliveryPort fake that records metadata and writes a 0600 inbox file."""

    def __init__(self) -> None:
        self.calls: list[dict] = []

    def deliver(self, *, project_root, handoff_id, xml_text, metadata):
        self.calls.append(
            {
                "project_root": str(project_root),
                "handoff_id": handoff_id,
                "xml_text": xml_text,
                "metadata": metadata,
            }
        )
        inbox = Path(project_root) / "tasks" / ".relay" / "inbox" / f"{handoff_id}.xml"
        inbox.parent.mkdir(parents=True, exist_ok=True)
        inbox.write_text(xml_text, encoding="utf-8")
        os.chmod(inbox, 0o600)
        driver = ""
        target = metadata.get("hands_target") if isinstance(metadata, dict) else None
        if isinstance(target, dict):
            driver = str(target.get("driver") or "")
        mode = "tmux" if driver == "tmux" else "inbox"
        return {
            "inbox_path": str(inbox),
            "inbox_relpath": f"tasks/.relay/inbox/{handoff_id}.xml",
            "trigger_text": f"Execute relay handoff tasks/.relay/inbox/{handoff_id}.xml",
            "bytes": len(xml_text.encode("utf-8")),
            "delivery_mode": mode,
            "tmux_delivered": mode == "tmux",
            "tmux_target": "hands:hands (%1)" if mode == "tmux" else "",
            "tmux_warning": "",
            "spawned": False,
        }


class FakeNotifier:
    """Async Telegram port fake. Records gate pings and never performs HTTP."""

    def __init__(self) -> None:
        self.calls: list[dict] = []

    async def notify_gate(self, *, session_id, project_slug, gate_kind, gate_label):
        self.calls.append(
            {
                "session_id": session_id,
                "project_slug": project_slug,
                "gate_kind": gate_kind,
                "gate_label": gate_label,
            }
        )
        return {"sent": True}


def _project(tmp_path: Path, name: str = "delivery-proj") -> Path:
    root = tmp_path / name
    (root / "tasks").mkdir(parents=True)
    return root


def _pane(root: Path, *, command: str = "agent", window: str = "hands", session: str = "cog") -> dict[str, str]:
    return {
        "session": session,
        "window": window,
        "pane_id": "%1",
        "command": command,
        "cwd": str(root.resolve()),
    }


def _deliver(adapter, root: Path, *, driver: str = "tmux", **target):
    hands = {
        "driver": driver,
        "tmux_session": "cog",
        "tmux_window": "hands",
        "hands_cli": "oc-hands",
        "auto_spawn": False,
        "telegram_ping": False,
    }
    hands.update(target)
    return adapter.deliver(
        project_root=root,
        handoff_id="hoff_abc123",
        xml_text=IMPL_XML,
        metadata={"hands_target": hands, "project_slug": "delivery-proj"},
    )


def test_safe_tmux_pointer_delivery_verification_and_fallback(tmp_path: Path) -> None:
    """Happy/Boundary/Negative matrix for verified one-line tmux pointer delivery."""
    from tmux_delivery import SafeTmuxPointerDelivery

    root = _project(tmp_path)
    tmux = FakeTmux()
    adapter = SafeTmuxPointerDelivery(tmux_runner=tmux, which_fn=lambda _name: "/usr/bin/opencode")

    inbox_only = _deliver(adapter, root, driver="inbox")
    inbox_path = Path(inbox_only["inbox_path"])
    assert inbox_path.is_file()
    assert oct(inbox_path.stat().st_mode & 0o777) == "0o600"
    assert tmux.calls == []
    assert inbox_only["delivery_mode"] == "inbox"
    assert inbox_only["tmux_delivered"] is False

    tmux.panes = [_pane(root, command="agent")]
    delivered = _deliver(adapter, root)
    assert delivered["delivery_mode"] == "tmux"
    assert delivered["tmux_delivered"] is True
    verbs = [call[0] for call in tmux.calls]
    assert "set-buffer" in verbs
    assert "paste-buffer" in verbs
    assert "send-keys" in verbs
    set_call = next(call for call in tmux.calls if call[0] == "set-buffer")
    assert set_call[:4] == ["set-buffer", "-b", set_call[2], "--"]
    assert set_call[-1] == "Execute relay handoff tasks/.relay/inbox/hoff_abc123.xml"
    paste_call = next(call for call in tmux.calls if call[0] == "paste-buffer")
    assert paste_call == ["paste-buffer", "-p", "-d", "-b", set_call[2], "-t", "%1"]
    enter_call = next(call for call in tmux.calls if call[0] == "send-keys")
    assert enter_call == ["send-keys", "-t", "%1", "Enter"]
    joined = " ".join(" ".join(call) for call in tmux.calls)
    assert "<hands_implementation_task>" not in joined
    assert IMPL_XML not in joined

    tmux.calls.clear()
    tmux.panes = [_pane(root, command="node", window="agent")]
    node_ok = _deliver(adapter, root, tmux_window="agent")
    assert node_ok["tmux_delivered"] is True

    tmux.calls.clear()
    tmux.panes = [_pane(root, command="node", window="other")]
    node_bad = _deliver(adapter, root, tmux_window="hands")
    assert node_bad["delivery_mode"] == "inbox_fallback"
    assert node_bad["tmux_delivered"] is False
    assert node_bad["tmux_warning"]
    assert not any(call[0] in {"set-buffer", "paste-buffer", "send-keys"} for call in tmux.calls)

    for command in ("bash", "zsh", "htop", "vim", "python3"):
        tmux.calls.clear()
        tmux.panes = [_pane(root, command=command)]
        refused = _deliver(adapter, root)
        assert Path(refused["inbox_path"]).is_file()
        assert oct(Path(refused["inbox_path"]).stat().st_mode & 0o777) == "0o600"
        assert refused["delivery_mode"] == "inbox_fallback"
        assert refused["tmux_delivered"] is False
        assert refused["tmux_warning"]
        assert not any(call[0] in {"set-buffer", "paste-buffer", "send-keys"} for call in tmux.calls)

    outside = tmp_path / "outside"
    outside.mkdir()
    tmux.calls.clear()
    tmux.panes = [_pane(root, command="agent")]
    tmux.panes[0]["cwd"] = str(outside.resolve())
    escaped = _deliver(adapter, root)
    assert Path(escaped["inbox_path"]).is_file()
    assert escaped["delivery_mode"] == "inbox_fallback"
    assert escaped["tmux_warning"]
    assert not any(call[0] in {"set-buffer", "paste-buffer", "send-keys"} for call in tmux.calls)

    for bad in (
        "Execute relay handoff tasks/.relay/inbox/hoff_abc123.xml\nextra",
        "Execute relay handoff tasks/.relay/inbox/hoff_abc123.xml; rm -rf /",
        "Execute relay handoff /tmp/hoff_abc123.xml",
    ):
        tmux.calls.clear()
        unsafe = SafeTmuxPointerDelivery(
            inbox_delivery=FakeInbox(bad),
            tmux_runner=tmux,
            which_fn=lambda _name: "/usr/bin/opencode",
        )
        result = _deliver(unsafe, root)
        assert result["delivery_mode"] == "inbox_fallback"
        assert result["tmux_warning"]
        assert tmux.calls == []

    tmux.calls.clear()
    tmux.panes = [_pane(root)]
    tmux.fail["set-buffer"] = (1, "no server")
    failed_set = _deliver(adapter, root)
    assert failed_set["delivery_mode"] == "inbox_fallback"
    assert Path(failed_set["inbox_path"]).is_file()

    tmux.fail.clear()
    tmux.calls.clear()
    tmux.fail["paste-buffer"] = (1, "paste failed")
    failed_paste = _deliver(adapter, root)
    assert failed_paste["delivery_mode"] == "inbox_fallback"
    assert any(call[0] == "delete-buffer" for call in tmux.calls)
    assert Path(failed_paste["inbox_path"]).is_file()


def test_safe_tmux_auto_spawn_session_window_and_bounds(tmp_path: Path) -> None:
    """Happy/Boundary/Negative matrix for lazy Hands auto-spawn and poll bounds."""
    from tmux_delivery import SafeTmuxPointerDelivery

    root = _project(tmp_path, "spawn-proj")
    clock = {"now": 0.0}
    sleeps: list[float] = []

    def monotonic() -> float:
        return clock["now"]

    def sleeper(seconds: float) -> None:
        sleeps.append(seconds)
        clock["now"] += seconds

    tmux = FakeTmux()
    tmux.spawn_cwd = str(root.resolve())
    tmux.spawn_command = "opencode"
    adapter = SafeTmuxPointerDelivery(
        tmux_runner=tmux,
        which_fn=lambda name: f"/opt/bin/{name}",
        monotonic_fn=monotonic,
        sleep_fn=sleeper,
        spawn_ready_timeout_s=3.0,
        spawn_poll_interval_s=0.25,
    )
    spawned = _deliver(adapter, root, auto_spawn=True, hands_cli="oc-hands", tmux_session="cog")
    assert spawned["spawned"] is True
    assert spawned["tmux_delivered"] is True
    spawn_calls = [call for call in tmux.calls if call[0] == "new-session"]
    assert spawn_calls
    assert spawn_calls[0][:2] == ["new-session", "-d"]
    assert "--" in spawn_calls[0]
    assert "/opt/bin/opencode" in spawn_calls[0]
    assert all(isinstance(part, str) for part in spawn_calls[0])

    tmux.calls.clear()
    tmux.has_session = True
    tmux.panes = []
    windowed = _deliver(
        adapter,
        root,
        auto_spawn=True,
        hands_cli="oc-hands",
        tmux_session="cog",
        tmux_window="agent",
    )
    assert windowed["tmux_delivered"] is True
    new_windows = [call for call in tmux.calls if call[0] == "new-window"]
    assert new_windows
    assert new_windows[0][:4] == ["new-window", "-d", "-t", "=cog"]

    tmux.calls.clear()
    tmux.panes = []
    tmux.has_session = False
    missing_cli = _deliver(adapter, root, auto_spawn=True, hands_cli="")
    assert missing_cli["delivery_mode"] == "inbox_fallback"
    assert missing_cli["tmux_warning"]
    assert not any(call[0] in {"new-session", "new-window"} for call in tmux.calls)

    missing_bin = SafeTmuxPointerDelivery(
        tmux_runner=tmux,
        which_fn=lambda _name: None,
        monotonic_fn=monotonic,
        sleep_fn=sleeper,
    )
    tmux.calls.clear()
    no_bin = _deliver(missing_bin, root, auto_spawn=True, hands_cli="oc-hands")
    assert no_bin["delivery_mode"] == "inbox_fallback"
    assert "not found" in no_bin["tmux_warning"]
    assert not any(call[0] in {"new-session", "new-window"} for call in tmux.calls)

    clock["now"] = 0.0
    tmux.calls.clear()
    tmux.panes = []
    tmux.has_session = False
    tmux.spawn_command = "bash"
    timed = SafeTmuxPointerDelivery(
        tmux_runner=tmux,
        which_fn=lambda name: f"/opt/bin/{name}",
        monotonic_fn=monotonic,
        sleep_fn=sleeper,
        spawn_ready_timeout_s=0.5,
        spawn_poll_interval_s=0.25,
    )
    late = _deliver(timed, root, auto_spawn=True, hands_cli="oc-hands")
    assert late["delivery_mode"] == "inbox_fallback"
    assert late["spawned"] is True
    assert late["tmux_warning"]
    assert clock["now"] <= 0.5 + 1e-6

    tmux.calls.clear()
    tmux.panes = [_pane(root, command="bash")]
    occupied = _deliver(adapter, root, auto_spawn=True, hands_cli="oc-hands")
    assert occupied["delivery_mode"] == "inbox_fallback"
    assert not any(call[0] in {"new-session", "new-window"} for call in tmux.calls)

    tmux.calls.clear()
    tmux.panes = [_pane(root, command="htop")]
    busy = _deliver(adapter, root, auto_spawn=True, hands_cli="oc-hands")
    assert busy["delivery_mode"] == "inbox_fallback"
    assert not any(call[0] in {"new-session", "new-window"} for call in tmux.calls)


def test_telegram_notifier_html_privacy_cooldown_and_redaction() -> None:
    """Happy/Boundary/Negative matrix for privacy-safe Telegram gate pings."""
    from clock import FixedClock
    from telegram_notifier import BotApiTelegramNotifier, format_gate_html

    html = format_gate_html("proj&<>\u200cname", "Gate <b>& more\u200c!")
    assert "&amp;" in html
    assert "&lt;" in html
    assert "&gt;" in html
    assert "\u200c" not in html
    assert "<script>" not in html
    assert len(html) <= 512
    assert "diff" not in html.lower()

    posts: list[tuple] = []

    async def http_post(url, payload, timeout_s):
        posts.append((url, payload, timeout_s))
        return 200, "ok"

    clock = FixedClock(1_700_000_000_000)
    notifier = BotApiTelegramNotifier(
        clock=clock,
        env={
            "BRAIN_VIEWER_TELEGRAM_BOT_TOKEN": "secret-bot-token",
            "BRAIN_VIEWER_TELEGRAM_CHAT_ID": "-1001",
            "BRAIN_VIEWER_TELEGRAM_THREAD_ID": "458",
        },
        http_post=http_post,
    )
    sent = asyncio.run(
        notifier.notify_gate(
            session_id="s1",
            project_slug="proj&x",
            gate_kind="HUMAN_GATE_PLAN",
            gate_label="Plan <ready>",
        )
    )
    assert sent["sent"] is True
    assert len(posts) == 1
    payload = posts[0][1]
    assert payload["parse_mode"] == "HTML"
    assert payload["message_thread_id"] == 458
    assert len(payload["text"]) <= 512
    assert "prompt" not in payload["text"].lower()
    assert "secret-bot-token" not in json.dumps(payload)

    bare = BotApiTelegramNotifier(clock=clock, env={}, http_post=http_post)
    missing = asyncio.run(
        bare.notify_gate(
            session_id="s1",
            project_slug="p",
            gate_kind="HUMAN_GATE_PLAN",
            gate_label="Plan",
        )
    )
    assert missing == {"sent": False, "reason": "telegram_unconfigured"}
    assert len(posts) == 1

    second = asyncio.run(
        notifier.notify_gate(
            session_id="s1",
            project_slug="proj",
            gate_kind="HUMAN_GATE_PLAN",
            gate_label="Plan",
        )
    )
    assert second["reason"] == "cooldown_active"
    assert len(posts) == 1

    other = asyncio.run(
        notifier.notify_gate(
            session_id="s1",
            project_slug="proj",
            gate_kind="HUMAN_GATE_PO_REVIEW",
            gate_label="PO",
        )
    )
    assert other["sent"] is True
    assert len(posts) == 2

    clock.advance(31)
    later = asyncio.run(
        notifier.notify_gate(
            session_id="s1",
            project_slug="proj",
            gate_kind="HUMAN_GATE_PLAN",
            gate_label="Plan",
        )
    )
    assert later["sent"] is True
    assert len(posts) == 3

    # M4: worst-case escaping must keep tags, entities, and the footer intact.
    worst = format_gate_html("&" * 64, "<" * 160)
    assert len(worst) <= 512
    assert worst.count("<b>") == worst.count("</b>")
    assert worst.count("<code>") == worst.count("</code>")
    assert "Open Brain ACP Chat to review and respond." in worst
    assert not worst.endswith("&")
    assert "&amp" not in worst or "&amp;" in worst
    trailing = worst.rsplit("&", 1)
    if len(trailing) == 2 and ";" not in trailing[1]:
        raise AssertionError("broken trailing HTML entity")

    async def boom(url, payload, timeout_s):
        raise RuntimeError(f"connect failed for {url}")

    leaky = BotApiTelegramNotifier(
        clock=FixedClock(1_700_000_100_000),
        env={
            "TELEGRAM_BOT_TOKEN": "secret-bot-token",
            "TELEGRAM_CHAT_ID": "42",
        },
        http_post=boom,
    )
    failed = asyncio.run(
        leaky.notify_gate(
            session_id="s2",
            project_slug="proj",
            gate_kind="HUMAN_GATE_PLAN",
            gate_label="Plan",
        )
    )
    assert failed["sent"] is False
    assert "secret-bot-token" not in failed["reason"]


def _wait_turn(client: TestClient, sid: str, turn_id: str) -> dict:
    deadline = time.time() + 4
    while time.time() < deadline:
        got = client.get(f"/api/sessions/{sid}/turns/{turn_id}")
        if got.status_code == 200 and got.json()["turn"]["status"] in {"done", "cancelled", "error"}:
            return got.json()
        time.sleep(0.05)
    raise AssertionError("turn did not finish")


def _wait_calls(bucket: list, count: int, timeout: float = 2.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if len(bucket) >= count:
            return
        time.sleep(0.05)
    raise AssertionError(f"expected {count} calls, saw {len(bucket)}")


def test_server_pause_resume_spin_guard_autodelivery_and_telegram(tmp_path: Path, monkeypatch) -> None:
    """Happy/Boundary/Negative/Concurrency matrix for pause, spin guard, and auto-delivery."""
    import test_brain_viewer as viewer_tests
    from store import ViewerStore

    # Additive v3 migration must preserve an existing v2 database.
    v2_path = tmp_path / "v2.sqlite"
    conn = sqlite3.connect(v2_path)
    conn.executescript(
        """
        CREATE TABLE chat_sessions (
            session_id TEXT PRIMARY KEY,
            harness TEXT NOT NULL,
            title TEXT NOT NULL,
            acp_session_id TEXT NOT NULL DEFAULT '',
            config_options_json TEXT NOT NULL DEFAULT '[]',
            selected_config_json TEXT NOT NULL DEFAULT '{}',
            meta_json TEXT NOT NULL DEFAULT '{}',
            pinned INTEGER NOT NULL DEFAULT 0,
            archived INTEGER NOT NULL DEFAULT 0,
            project_root TEXT NOT NULL DEFAULT '',
            project_slug TEXT NOT NULL DEFAULT '',
            relay_mode TEXT NOT NULL DEFAULT 'manual',
            hands_target_json TEXT NOT NULL DEFAULT '{}',
            created_at INTEGER NOT NULL,
            updated_at INTEGER NOT NULL
        );
        CREATE TABLE chat_messages (
            message_id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            thoughts TEXT NOT NULL DEFAULT '',
            pastes_json TEXT NOT NULL DEFAULT '[]',
            sender TEXT NOT NULL DEFAULT 'manager',
            gate_state TEXT NOT NULL DEFAULT '',
            xml_count INTEGER NOT NULL DEFAULT 0,
            created_seq INTEGER NOT NULL,
            created_at INTEGER NOT NULL
        );
        INSERT INTO chat_sessions (
            session_id, harness, title, created_at, updated_at
        ) VALUES ('keep', 'agy', 'Kept', 1, 1);
        INSERT INTO chat_messages (
            message_id, session_id, role, content, created_seq, created_at
        ) VALUES ('m-keep', 'keep', 'user', 'hello', 1, 1);
        """
    )
    conn.commit()
    conn.close()
    migrated = ViewerStore(v2_path)
    kept = migrated.get_chat_session("keep")
    assert kept is not None
    assert kept["title"] == "Kept"
    assert kept["relay_paused"] is False
    assert kept["auto_hotfix_rounds"] == 0
    assert kept["last_diff_hashes"] == []
    assert migrated.get_message("m-keep")["content"] == "hello"
    migrated.close()

    project = _project(tmp_path, "server-proj")
    delivery = RecordingDelivery()
    notifier = FakeNotifier()
    events: list[tuple[str, dict]] = []
    app, _users, _conns, _procs, _mods = viewer_tests._make_test_app(tmp_path)
    # Rebuild through create_app so injected ports are honored.
    mods = viewer_tests._load_viewer_modules()
    users_path = viewer_tests._write_users(tmp_path / "users2")
    (tmp_path / "users2").mkdir(exist_ok=True)
    users_path = viewer_tests._write_users(tmp_path / "users2")
    from acp_bridge import AcpBridgeManager
    from hub import ViewerHub

    hub = ViewerHub()
    orig_publish = hub.publish

    def capture(event_name, payload):
        events.append((event_name, payload))
        return orig_publish(event_name, payload)

    hub.publish = capture  # type: ignore[method-assign]
    bridge = AcpBridgeManager(
        workspace_root=ROOT,
        publish_fn=hub.publish,
        connector=app.state.acp_bridge._connector if hasattr(app.state.acp_bridge, "_connector") else None,
    )
    # Use the same fake connector factory as the shared test helper.
    fake_conns = []

    async def fake_connector(_spec, client, _cwd):
        conn = viewer_tests._FakeAcpConn(client)
        fake_conns.append(conn)
        proc = type("P", (), {"returncode": None})()
        from contextlib import AsyncExitStack

        return conn, proc, AsyncExitStack()

    bridge = AcpBridgeManager(workspace_root=ROOT, publish_fn=hub.publish, connector=fake_connector)
    app = mods["server"].create_app(
        db_path=tmp_path / "delivery.sqlite",
        users_path=users_path,
        workspace_root=ROOT,
        bridge=bridge,
        delivery_port=delivery,
        telegram_notifier=notifier,
    )
    # create_app owns its hub, so capture SSE from the live app hub rather than a discarded stub.
    live_hub = app.state.hub
    orig_live_publish = live_hub.publish

    def capture_live(event_name, payload):
        events.append((event_name, payload))
        return orig_live_publish(event_name, payload)

    live_hub.publish = capture_live  # type: ignore[method-assign]

    header = {"X-Requested-With": "brain-viewer"}
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        created = client.post("/api/sessions", json={"harness": "agy", "title": "Relay"})
        sid = created.json()["session"]["session_id"]
        bound = client.patch(
            f"/api/sessions/{sid}",
            json={
                "project_root": str(project),
                "relay_mode": "auto",
                "hands_target": {
                    "driver": "tmux",
                    "tmux_session": "cog",
                    "tmux_window": "hands",
                    "hands_cli": "oc-hands",
                    "auto_spawn": False,
                    "telegram_ping": True,
                },
            },
        )
        assert bound.status_code == 200, bound.text

        denied = client.post(f"/api/sessions/{sid}/relay/pause", json={"reason": "hold"})
        assert denied.status_code == 403

        paused = client.post(
            f"/api/sessions/{sid}/relay/pause",
            json={"reason": "hold"},
            headers=header,
        )
        assert paused.status_code == 200, paused.text
        assert paused.json()["session"]["relay_paused"] is True
        relay = client.get(f"/api/sessions/{sid}/relay")
        assert relay.json()["relay_paused"] is True
        assert relay.json()["relay_pause_reason"] == "hold"
        assert any(name == "relay_state" for name, _payload in events)

        token_resp = client.post(
            "/api/tokens",
            json={"label": "relay", "scopes": ["read", "chat", "relay"]},
            headers=header,
        )
        assert token_resp.status_code == 201, token_resp.text
        token = token_resp.json()["token"]
        bearer = {"Authorization": f"Bearer {token}", "X-Requested-With": "brain-viewer"}

        store = app.state.store
        store.append_message(sid, "user", "Approved.", sender="manager")
        impl = store.append_message(
            sid, "assistant", IMPL_XML, sender="system", gate_state="HANDS_IMPLEMENTATION", xml_count=1
        )
        blocked = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": impl["message_id"]},
            headers=bearer,
        )
        assert blocked.status_code == 409
        assert "paused" in blocked.json()["error"]

        resumed = client.post(
            f"/api/sessions/{sid}/relay/resume",
            json={"reset_loop": True},
            headers=header,
        )
        assert resumed.status_code == 200, resumed.text
        assert resumed.json()["session"]["relay_paused"] is False

        # Idempotent export reuses one message, so the auto cap needs distinct
        # hotfix messages. Three fresh exports stay inside the allowed rounds.
        hotfix = None
        for _round in range(3):
            hotfix = store.append_message(
                sid, "assistant", HOTFIX_XML, sender="system", gate_state="HANDS_HOTFIX", xml_count=1
            )
            ok = client.post(
                f"/api/sessions/{sid}/relay/export",
                json={"message_id": hotfix["message_id"]},
                headers=bearer,
            )
            assert ok.status_code == 200, ok.text
        assert hotfix is not None
        capped = store.append_message(
            sid, "assistant", HOTFIX_XML, sender="system", gate_state="HANDS_HOTFIX", xml_count=1
        )
        fourth = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": capped["message_id"]},
            headers=bearer,
        )
        assert fourth.status_code == 409
        assert fourth.json()["relay_paused"] is True
        state = client.get(f"/api/sessions/{sid}/relay").json()
        assert state["relay_paused"] is True
        assert state["auto_hotfix_rounds"] >= 3
        assert any(name == "relay_gate" for name, _payload in events)
        _wait_calls(notifier.calls, 1)

        resumed_loop = client.post(
            f"/api/sessions/{sid}/relay/resume",
            json={"reset_loop": True},
            headers=bearer,
        )
        assert resumed_loop.status_code == 200, resumed_loop.text
        assert resumed_loop.json()["session"]["auto_hotfix_rounds"] == 0
        assert resumed_loop.json()["session"]["relay_paused"] is False

        exported = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": hotfix["message_id"]},
            headers=bearer,
        )
        assert exported.status_code == 200, exported.text
        handoff_id = exported.json()["handoff"]["handoff_id"]

        def ack(diff_hash):
            return client.post(
                f"/api/sessions/{sid}/relay/ack",
                json={"handoff_id": handoff_id, "status": "acked", "diff_hash": diff_hash},
                headers=bearer,
            )

        first = ack("abc123")
        second = ack("abc123")
        assert first.status_code == 200 and first.json()["spin_detected"] is False
        assert second.status_code == 200 and second.json()["spin_detected"] is False
        third = ack("abc123")
        assert third.status_code == 200
        assert third.json()["spin_detected"] is True
        assert third.json()["relay_paused"] is True
        _wait_calls(notifier.calls, 2)

        client.post(
            f"/api/sessions/{sid}/relay/resume",
            json={"reset_loop": True},
            headers=header,
        )
        # M1: interleaved hotfix export must not poison the ack diff-hash streak.
        calls_before_spin = len(notifier.calls)
        for cycle in (1, 2, 3):
            exported_cycle = client.post(
                f"/api/sessions/{sid}/relay/export",
                json={"message_id": hotfix["message_id"]},
                headers=bearer,
            )
            assert exported_cycle.status_code == 200, exported_cycle.text
            cycle_handoff = exported_cycle.json()["handoff"]["handoff_id"]
            acked_cycle = client.post(
                f"/api/sessions/{sid}/relay/ack",
                json={
                    "handoff_id": cycle_handoff,
                    "status": "acked",
                    "diff_hash": "same_stuck_diff",
                },
                headers=bearer,
            )
            assert acked_cycle.status_code == 200, acked_cycle.text
            if cycle < 3:
                assert acked_cycle.json()["spin_detected"] is False
            else:
                assert acked_cycle.json()["spin_detected"] is True
                assert acked_cycle.json()["relay_paused"] is True
        _wait_calls(notifier.calls, calls_before_spin + 1)
        assert any(
            call.get("gate_kind") == "LOOP_SPIN_DETECTED"
            for call in notifier.calls[calls_before_spin:]
        )
        client.post(
            f"/api/sessions/{sid}/relay/resume",
            json={"reset_loop": True},
            headers=header,
        )
        distinct = ack("zzz999")
        assert distinct.status_code == 200
        assert distinct.json()["spin_detected"] is False
        empty = ack("")
        assert empty.status_code == 400
        too_long = ack("x" * 129)
        assert too_long.status_code == 400

    # Manager-turn auto-delivery and hands-turn silence.
    auto_root = tmp_path / "auto-app"
    auto_root.mkdir()
    project2 = _project(auto_root, "auto-proj")
    delivery2 = RecordingDelivery()
    notifier2 = FakeNotifier()
    app2, _u, _c, _p, mods2 = viewer_tests._make_test_app(auto_root)
    users2 = viewer_tests._write_users(auto_root)
    fake2 = []

    async def impl_prompt(self, prompt, session_id):
        import acp.schema as s

        # Line-anchored implementation XML is required for classifier extraction and auto-delivery.
        await self.client.session_update(
            session_id,
            s.AgentMessageChunk(
                session_update="agent_message_chunk",
                content=s.TextContentBlock(type="text", text=IMPL_XML),
            ),
        )
        return s.PromptResponse(stop_reason="end_turn")

    async def connector2(_spec, client, _cwd):
        conn = viewer_tests._FakeAcpConn(client)
        conn.prompt = impl_prompt.__get__(conn, viewer_tests._FakeAcpConn)
        fake2.append(conn)
        from contextlib import AsyncExitStack

        return conn, type("P", (), {"returncode": None})(), AsyncExitStack()

    hub2 = ViewerHub()
    bridge2 = AcpBridgeManager(workspace_root=ROOT, publish_fn=hub2.publish, connector=connector2)
    app2 = mods2["server"].create_app(
        db_path=auto_root / "auto.sqlite",
        users_path=users2,
        workspace_root=ROOT,
        bridge=bridge2,
        delivery_port=delivery2,
        telegram_notifier=notifier2,
    )
    events2: list[tuple] = []
    live_hub2 = app2.state.hub
    orig_live_publish2 = live_hub2.publish

    def capture_live2(event_name, payload):
        events2.append((event_name, payload))
        return orig_live_publish2(event_name, payload)

    live_hub2.publish = capture_live2  # type: ignore[method-assign]
    with TestClient(app2, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        created = client.post("/api/sessions", json={"harness": "agy", "title": "Auto"})
        sid = created.json()["session"]["session_id"]
        client.patch(
            f"/api/sessions/{sid}",
            json={
                "project_root": str(project2),
                "relay_mode": "assisted",
                "hands_target": {
                    "driver": "tmux",
                    "tmux_window": "hands",
                    "telegram_ping": True,
                },
            },
        )
        prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "Approved"})
        assert prompt.status_code == 202, prompt.text
        _wait_turn(client, sid, prompt.json()["turn_id"])
        _wait_calls(delivery2.calls, 1)
        assert delivery2.calls[0]["metadata"]["hands_target"]["driver"] == "tmux"
        # Delivery records the call before the handoff row is persisted.
        handoff_deadline = time.time() + 2
        handoffs = []
        while time.time() < handoff_deadline:
            handoffs = app2.state.store.list_relay_handoffs(sid)
            if handoffs:
                break
            time.sleep(0.05)
        assert handoffs
        time.sleep(0.2)
        # M2: an approved Manager implementation turn auto-delivers without a false gate ping.
        assert notifier2.calls == []
        assert not any(name == "relay_gate" for name, _payload in events2)

        before = len(delivery2.calls)
        denied_prompt = client.post(
            f"/api/sessions/{sid}/prompt", json={"text": "please implement this"}
        )
        assert denied_prompt.status_code == 202
        _wait_turn(client, sid, denied_prompt.json()["turn_id"])
        time.sleep(0.2)
        assert len(delivery2.calls) == before
        # M2: the unapproved implementation turn stays undelivered and raises the human gate.
        _wait_calls(notifier2.calls, 1)
        assert len(notifier2.calls) == 1
        assert notifier2.calls[0]["gate_kind"] == "HANDS_IMPLEMENTATION"
        assert any(name == "relay_gate" for name, _payload in events2)

        token_resp = client.post(
            "/api/tokens",
            json={"label": "hands", "scopes": ["read", "chat", "relay"]},
            headers=header,
        )
        token = token_resp.json()["token"]
        hands_prompt = client.post(
            f"/api/sessions/{sid}/prompt",
            json={"text": "Approved", "sender": "hands"},
            headers={"Authorization": f"Bearer {token}", "X-Requested-With": "brain-viewer"},
        )
        assert hands_prompt.status_code == 202, hands_prompt.text
        _wait_turn(client, sid, hands_prompt.json()["turn_id"])
        time.sleep(0.2)
        assert len(delivery2.calls) == before

        client.post(f"/api/sessions/{sid}/relay/pause", json={}, headers=header)
        paused_prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "Approved"})
        assert paused_prompt.status_code == 202
        _wait_turn(client, sid, paused_prompt.json()["turn_id"])
        time.sleep(0.2)
        assert len(delivery2.calls) == before

    # Human-gate Telegram opt-in, opt-out, and cancelled silence.
    gate_root = tmp_path / "gate-app"
    gate_root.mkdir()
    project3 = _project(gate_root, "gate-proj")
    notifier3 = FakeNotifier()
    app3, _u3, _c3, _p3, mods3 = viewer_tests._make_test_app(gate_root)
    users3 = viewer_tests._write_users(gate_root)

    async def gate_prompt(self, prompt, session_id):
        import acp.schema as s

        await self.client.session_update(
            session_id,
            s.AgentMessageChunk(
                session_update="agent_message_chunk",
                content=s.TextContentBlock(
                    type="text",
                    text="Please reply approved at the approval gate.",
                ),
            ),
        )
        stop = "cancelled" if getattr(self, "force_cancel", False) else "end_turn"
        return s.PromptResponse(stop_reason=stop)

    monkeypatch.setattr(viewer_tests._FakeAcpConn, "prompt", gate_prompt)
    hub3 = ViewerHub()

    async def connector3(_spec, client, _cwd):
        conn = viewer_tests._FakeAcpConn(client)
        from contextlib import AsyncExitStack

        return conn, type("P", (), {"returncode": None})(), AsyncExitStack()

    bridge3 = AcpBridgeManager(workspace_root=ROOT, publish_fn=hub3.publish, connector=connector3)
    app3 = mods3["server"].create_app(
        db_path=gate_root / "gate.sqlite",
        users_path=users3,
        workspace_root=ROOT,
        bridge=bridge3,
        delivery_port=RecordingDelivery(),
        telegram_notifier=notifier3,
    )
    with TestClient(app3, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        created = client.post("/api/sessions", json={"harness": "agy", "title": "Gate"})
        sid = created.json()["session"]["session_id"]
        client.patch(
            f"/api/sessions/{sid}",
            json={
                "project_root": str(project3),
                "hands_target": {"driver": "inbox", "telegram_ping": True},
            },
        )
        prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "plan?"})
        _wait_turn(client, sid, prompt.json()["turn_id"])
        _wait_calls(notifier3.calls, 1)
        assert notifier3.calls[0]["gate_kind"] == "HUMAN_GATE_PLAN"

        client.patch(
            f"/api/sessions/{sid}",
            json={"hands_target": {"driver": "inbox", "telegram_ping": False}},
        )
        before_ping = len(notifier3.calls)
        prompt2 = client.post(f"/api/sessions/{sid}/prompt", json={"text": "plan again?"})
        _wait_turn(client, sid, prompt2.json()["turn_id"])
        time.sleep(0.2)
        assert len(notifier3.calls) == before_ping

    cancel_root = tmp_path / "cancel-app"
    cancel_root.mkdir()
    notifier4 = FakeNotifier()
    app4, _u4, _c4, _p4, mods4 = viewer_tests._make_test_app(
        cancel_root, stop_reason_sequence=["cancelled"]
    )
    users4 = viewer_tests._write_users(cancel_root)
    hub4 = ViewerHub()

    async def connector4(_spec, client, _cwd):
        conn = viewer_tests._FakeAcpConn(client, stop_reason_sequence=["cancelled"])
        conn.force_cancel = True
        from contextlib import AsyncExitStack

        return conn, type("P", (), {"returncode": None})(), AsyncExitStack()

    bridge4 = AcpBridgeManager(workspace_root=ROOT, publish_fn=hub4.publish, connector=connector4)
    app4 = mods4["server"].create_app(
        db_path=cancel_root / "cancel.sqlite",
        users_path=users4,
        workspace_root=ROOT,
        bridge=bridge4,
        telegram_notifier=notifier4,
        delivery_port=RecordingDelivery(),
    )
    project4 = _project(cancel_root, "cancel-proj")
    with TestClient(app4, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        created = client.post("/api/sessions", json={"harness": "agy", "title": "Cancel"})
        sid = created.json()["session"]["session_id"]
        client.patch(
            f"/api/sessions/{sid}",
            json={
                "project_root": str(project4),
                "hands_target": {"driver": "inbox", "telegram_ping": True},
            },
        )
        prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "plan?"})
        _wait_turn(client, sid, prompt.json()["turn_id"])
        time.sleep(0.2)
        assert notifier4.calls == []

    # Concurrent diff-hash writes serialize under the SQLite lock.
    race_store = ViewerStore(tmp_path / "race.sqlite")
    race = race_store.create_chat_session("agy", title="Race")
    errors: list[BaseException] = []

    def worker(label: str) -> None:
        try:
            race_store.record_diff_hash(race["session_id"], label)
        except BaseException as exc:  # noqa: BLE001
            errors.append(exc)

    threads = [threading.Thread(target=worker, args=(f"hash{i}",)) for i in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert errors == []
    stored = race_store.get_chat_session(race["session_id"])
    assert stored is not None
    assert len(stored["last_diff_hashes"]) == 4
    race_store.close()


def test_node_viewer_js_v19_pause_driver_window_and_sse() -> None:
    """Happy/Boundary/Negative matrix for v19 pause, driver, window, and SSE rendering."""
    node = shutil.which("node")
    assert node, "node required"
    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
    viewer_js = (STATIC / "viewer.js").read_text(encoding="utf-8")
    assert "?v=21" in index_html
    assert 'id="btn-relay-pause"' in index_html
    assert 'id="relay-paused-badge"' in index_html
    assert 'id="relay-driver-select"' in index_html
    assert 'id="relay-tmux-window"' in index_html
    assert "closeRelayPopover({ wipeToken: true })" not in viewer_js

    script = r"""
    const fs = require("fs");
    const vm = require("vm");
    const assert = require("assert");
    const elements = {};
    let innerHTMLWrites = 0;
    const fetches = [];
    function makeEl(id) {
      const el = {
        id, hidden: false, textContent: "", value: "", checked: false, disabled: false,
        style: {}, dataset: {}, children: [], attrs: {}, listeners: {},
        scrollTop: 0, scrollHeight: 100, clientHeight: 80, parentNode: null,
        classList: {
          _set: new Set(),
          add(c) { this._set.add(c); },
          remove(c) { this._set.delete(c); },
          toggle(c, f) { if (f) this._set.add(c); else this._set.delete(c); },
          contains(c) { return this._set.has(c); }
        },
        setAttribute(k, v) { this.attrs[k] = String(v); },
        getAttribute(k) { return this.attrs[k]; },
        appendChild(c) { c.parentNode = this; this.children.push(c); return c; },
        insertBefore(c) { this.children.push(c); return c; },
        removeChild(c) { this.children = this.children.filter(x => x !== c); return c; },
        replaceChildren() { this.children = []; },
        addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
        contains() { return false; },
        querySelector() { return null; },
        querySelectorAll() { return []; },
        click() { (this.listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {} })); },
      };
      Object.defineProperty(el, "innerHTML", {
        get() { return ""; },
        set(_v) { innerHTMLWrites += 1; }
      });
      return el;
    }
    const ids = [
      "login-view","viewer-view","login-form","login-username","login-password","login-error",
      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
      "session-controls","harness-select","btn-new-chat","btn-empty-new-chat","config-controls",
      "toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar","session-tabs",
      "feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load","waiting-state",
      "feed","jump-latest","composer-form","paste-chips","chat-input","composer-size","btn-send","btn-cancel",
      "relay-status-bar","relay-project-badge","relay-gate-badge","relay-paused-badge","btn-relay-pause",
      "btn-relay-settings","relay-popover","relay-project-root","relay-mode-select","relay-driver-select",
      "relay-tmux-session","relay-tmux-window","relay-hands-cli","relay-auto-spawn","relay-telegram-ping",
      "relay-error","btn-relay-save","btn-relay-unbind","btn-relay-create-token","relay-token-output",
      "btn-notify-settings","notify-popover","notify-permission-status","btn-notify-permission",
      "toggle-notify-enabled","toggle-notify-unfocused","toggle-notify-sound","toggle-notify-preview",
      "btn-notify-test","bv-a11y-status"
    ];
    for (const id of ids) elements[id] = makeEl(id);
    elements["relay-driver-select"].value = "tmux";
    elements["relay-tmux-window"].value = "agent";
    elements["relay-project-root"].value = "/tmp/proj";
    elements["relay-mode-select"].value = "assisted";

    const esList = [];
    class FakeEventSource {
      constructor(url) { this.url = url; this.listeners = {}; esList.push(this); }
      addEventListener(n, fn) { (this.listeners[n] = this.listeners[n] || []).push(fn); }
      close() {}
      emit(n, data) { (this.listeners[n] || []).forEach(fn => fn({ data: JSON.stringify(data) })); }
    }
    let sessionId = "s1";
    let exportResolve = null;
    let pauseResolve = null;
    let deferPause = false;
    const sandbox = {
      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date,
      encodeURIComponent,
      AbortController: class { constructor(){ this.signal = {}; } abort(){} },
      EventSource: FakeEventSource,
      setTimeout: (fn) => { if (typeof fn === "function") fn(); return 1; },
      clearTimeout() {}, setInterval: () => 1, clearInterval() {},
      localStorage: { store: {}, getItem(k) { return this.store[k] || null; }, setItem(k, v) { this.store[k] = String(v); } },
      addEventListener() {},
      navigator: { clipboard: { writeText() { return Promise.resolve(); } } },
      document: {
        hidden: false,
        documentElement: { setAttribute() {} },
        getElementById: (id) => elements[id] || (elements[id] = makeEl(id)),
        createElement: (tag) => makeEl(tag),
        addEventListener() {},
        querySelector() { return null; },
        querySelectorAll() { return []; },
      },
      mermaid: { initialize() {}, render() { return Promise.resolve({ svg: "<svg></svg>" }); } },
      BrainViewerSegmenter: { segmentBrainOutput: () => [] },
      BrainViewerMarkdown: { renderSafeMarkdown: (c) => c, sanitizeHtmlAllowlist: (c) => c },
      fetch(url, opts) {
        fetches.push({ url, opts: opts || {} });
        const body = (payload, status) => Promise.resolve({
          ok: status >= 200 && status < 300,
          status,
          text: () => Promise.resolve(JSON.stringify(payload)),
        });
        if (url === "/api/session") return body({ ok: true }, 200);
        if (url === "/api/harnesses") return body({ harnesses: [{ id: "agy", label: "Agy", available: true }] }, 200);
        if (url === "/api/sessions") return body({ sessions: [
          { session_id: "s1", harness: "agy", title: "One", project_root: "/tmp/proj", relay_mode: "assisted", hands_target: { driver: "inbox", tmux_window: "hands" } },
          { session_id: "s2", harness: "agy", title: "Two", project_root: "/tmp/proj", relay_mode: "assisted", hands_target: {} }
        ] }, 200);
        if (String(url).startsWith("/api/sessions/s1") && (!opts || !opts.method || opts.method === "GET")) {
          return body({
            session: { session_id: "s1", harness: "agy", title: "One", project_root: "/tmp/proj", project_slug: "proj", relay_mode: "assisted", relay_paused: false, hands_target: { driver: "inbox", tmux_window: "hands" } },
            messages: [{ message_id: "m1", role: "assistant", content: "<hands_implementation_task></hands_implementation_task>", xml_count: 1, sender: "system", seq: 1 }],
            has_more: false
          }, 200);
        }
        if (String(url).startsWith("/api/sessions/s2") && (!opts || !opts.method || opts.method === "GET")) {
          return body({ session: { session_id: "s2", harness: "agy", title: "Two", project_root: "/tmp/other", relay_mode: "manual", hands_target: {} }, messages: [], has_more: false }, 200);
        }
        if (opts && opts.method === "PATCH") {
          const parsed = JSON.parse(opts.body);
          return body({ session: { session_id: sessionId, project_root: parsed.project_root, relay_mode: parsed.relay_mode, hands_target: parsed.hands_target, relay_paused: false } }, 200);
        }
        if (String(url).includes("/relay/pause")) {
          const pausedSession = { session_id: "s1", project_root: "/tmp/proj", project_slug: "proj", relay_mode: "assisted", relay_paused: true, relay_pause_reason: "hold", hands_target: {} };
          if (deferPause) {
            return new Promise((resolve) => {
              pauseResolve = () => resolve({
                ok: true,
                status: 200,
                text: () => Promise.resolve(JSON.stringify({ ok: true, session: pausedSession })),
              });
            });
          }
          return body({ ok: true, session: pausedSession }, 200);
        }
        if (String(url).includes("/relay/resume")) {
          return body({ ok: true, session: { session_id: sessionId, project_root: "/tmp/proj", relay_paused: false, relay_pause_reason: "", hands_target: {} } }, 200);
        }
        if (String(url).includes("/relay/export")) {
          return new Promise((resolve) => { exportResolve = () => resolve({ ok: false, status: 409, text: () => Promise.resolve(JSON.stringify({ error: "stale" })) }); });
        }
        return body({}, 200);
      },
    };
    sandbox.window = sandbox;
    sandbox.globalThis = sandbox;
    vm.runInNewContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox);

    (async () => {
      await new Promise((r) => setImmediate(r));
      await new Promise((r) => setImmediate(r));
      elements["btn-relay-save"].click();
      await new Promise((r) => setImmediate(r));
      const patch = fetches.find((item) => item.opts && item.opts.method === "PATCH");
      assert(patch, "save must PATCH the session");
      const saved = JSON.parse(patch.opts.body);
      assert.strictEqual(saved.hands_target.driver, "tmux");
      assert.strictEqual(saved.hands_target.tmux_window, "agent");
      assert.strictEqual(patch.opts.headers["X-Requested-With"], "brain-viewer");

      elements["btn-relay-pause"].click();
      await new Promise((r) => setImmediate(r));
      const pauseCall = fetches.find((item) => String(item.url).includes("/relay/pause"));
      assert(pauseCall, "pause click must POST pause");
      assert.strictEqual(pauseCall.opts.headers["X-Requested-With"], "brain-viewer");
      assert.strictEqual(elements["relay-paused-badge"].hidden, false);
      assert.strictEqual(elements["btn-relay-pause"].getAttribute("aria-pressed"), "true");

      elements["btn-relay-pause"].click();
      await new Promise((r) => setImmediate(r));
      const resumeCall = fetches.find((item) => String(item.url).includes("/relay/resume"));
      assert(resumeCall, "second click must POST resume");
      assert.strictEqual(elements["relay-paused-badge"].hidden, true);
      assert.strictEqual(elements["btn-relay-pause"].getAttribute("aria-pressed"), "false");

      const es = esList[esList.length - 1];
      assert(es, "SSE connected");
      es.emit("relay_state", { session_id: sessionId, session: { session_id: sessionId, project_root: "/tmp/proj", relay_paused: true, relay_pause_reason: "spin", hands_target: {} } });
      assert.strictEqual(elements["relay-paused-badge"].textContent, "Paused · spin");
      es.emit("relay_handoff", { session_id: sessionId, tmux_delivered: true, trigger_text: "Execute relay handoff tasks/.relay/inbox/h.xml" });
      es.emit("relay_handoff", { session_id: sessionId, tmux_delivered: false, tmux_warning: "pane refused" });
      assert.strictEqual(elements["relay-error"].textContent, "pane refused");
      es.emit("relay_handoff", { session_id: sessionId, tmux_delivered: true, trigger_text: "Execute relay handoff tasks/.relay/inbox/h.xml" });
      assert.strictEqual(elements["relay-error"].hidden, true);
      assert.strictEqual(elements["relay-error"].textContent, "");
      assert.strictEqual(innerHTMLWrites, 0);

      // M3: pause is single-flight and a late s1 response must not repaint s2.
      // The spin relay_state left the button on Resume, so clear pause before the deferred pause click.
      es.emit("relay_state", { session_id: sessionId, session: { session_id: sessionId, project_root: "/tmp/proj", project_slug: "proj", relay_mode: "assisted", relay_paused: false, relay_pause_reason: "", hands_target: {} } });
      assert.strictEqual(elements["relay-paused-badge"].hidden, true);
      deferPause = true;
      const pauseCountBefore = fetches.filter((item) => String(item.url).includes("/relay/pause")).length;
      elements["btn-relay-pause"].click();
      await new Promise((r) => setImmediate(r));
      assert.strictEqual(elements["btn-relay-pause"].disabled, true);
      assert.strictEqual(elements["btn-relay-pause"].getAttribute("aria-busy"), "true");
      elements["btn-relay-pause"].click();
      await new Promise((r) => setImmediate(r));
      const pauseCountAfter = fetches.filter((item) => String(item.url).includes("/relay/pause")).length;
      assert.strictEqual(pauseCountAfter, pauseCountBefore + 1);
      assert(typeof pauseResolve === "function", "deferred pause must stay in flight");
      const pauseTabs = (function walkTabs(root, hits) {
        if (!root) return hits;
        const names = String(root.className || "").split(/\s+/);
        if (names.indexOf("session-tab-btn") >= 0) hits.push(root);
        (root.children || []).forEach((child) => walkTabs(child, hits));
        return hits;
      })(elements["session-tabs"], []);
      const s2PauseTab = pauseTabs.find((btn) => String((btn.children[0] && btn.children[0].textContent) || "").indexOf("Two") >= 0) || pauseTabs[1];
      assert(s2PauseTab, "s2 tab must be clickable during pause");
      sessionId = "s2";
      s2PauseTab.click();
      for (let i = 0; i < 8; i++) await new Promise((r) => setImmediate(r));
      pauseResolve();
      for (let i = 0; i < 4; i++) await new Promise((r) => setImmediate(r));
      assert.strictEqual(elements["relay-paused-badge"].hidden, true);
      assert.notStrictEqual(elements["relay-project-badge"].textContent, "proj · assisted");
      assert.strictEqual(elements["relay-project-badge"].textContent, "project · manual");
      const s1PauseTab = pauseTabs.find((btn) => String((btn.children[0] && btn.children[0].textContent) || "").indexOf("One") >= 0) || pauseTabs[0];
      assert(s1PauseTab, "s1 tab must be clickable after the stale pause");
      sessionId = "s1";
      s1PauseTab.click();
      for (let i = 0; i < 8; i++) await new Promise((r) => setImmediate(r));
      deferPause = false;

      // Mid-flight export must ignore a stale 409 after the operator switches sessions.
      function walk(root, cls, hits) {
        if (!root) return hits;
        const names = String(root.className || "").split(/\s+/);
        if (names.indexOf(cls) >= 0) hits.push(root);
        (root.children || []).forEach((child) => walk(child, cls, hits));
        return hits;
      }
      const exportBtn = walk(elements["feed"], "btn-relay-export", [])[0];
      assert(exportBtn, "bound XML card must expose Send to Hands");
      elements["relay-error"].hidden = true;
      elements["relay-error"].textContent = "";
      exportBtn.click();
      await new Promise((r) => setImmediate(r));
      assert(typeof exportResolve === "function", "export request must stay in flight");
      const tabs = walk(elements["session-tabs"], "session-tab-btn", []);
      const s2Tab = tabs.find((btn) => String((btn.children[0] && btn.children[0].textContent) || "").indexOf("Two") >= 0) || tabs[1];
      assert(s2Tab, "s2 tab must be clickable");
      sessionId = "s2";
      s2Tab.click();
      for (let i = 0; i < 8; i++) await new Promise((r) => setImmediate(r));
      assert.strictEqual(elements["relay-error"].hidden, true);
      exportResolve();
      for (let i = 0; i < 4; i++) await new Promise((r) => setImmediate(r));
      assert.strictEqual(elements["relay-error"].hidden, true);
      assert.notStrictEqual(elements["relay-error"].textContent, "stale");
      console.log("VIEWER_V19_OK");
    })().catch((err) => { console.error(err); process.exit(1); });
    """
    res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
    assert res.returncode == 0, res.stderr + res.stdout
    assert "VIEWER_V19_OK" in res.stdout


def test_brain_viewer_service_unit_and_docs_cover_all_third_party_imports() -> None:
    """Fail if the user unit or operator docs omit a third-party launch dependency."""
    import ast

    viewer_files = sorted(VIEWER_DIR.glob("*.py"))
    local_stems = {path.stem for path in viewer_files}
    imported_roots: set[str] = set()
    for path in viewer_files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in tree.body:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported_roots.add(alias.name.split(".", 1)[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_roots.add(node.module.split(".", 1)[0])

    third_party = sorted(
        name
        for name in imported_roots
        if name not in sys.stdlib_module_names and name not in local_stems
    )
    dist_map = {
        "acp": "agent-client-protocol",
        "httpx": "httpx",
        "starlette": "starlette",
        "uvicorn": "uvicorn",
    }
    unmapped = [name for name in third_party if name not in dist_map]
    assert not unmapped, f"unmapped third-party imports: {unmapped}"
    required = [dist_map[name] for name in third_party]

    unit_text = (ROOT / "services" / "brain-viewer.service").read_text(encoding="utf-8")
    docs_text = (ROOT / "docs" / "brain-viewer.md").read_text(encoding="utf-8")
    exec_start = next(
        line for line in unit_text.splitlines() if line.startswith("ExecStart=")
    )
    uv_run = next(line for line in docs_text.splitlines() if line.startswith("uv run "))
    for pkg in required:
        needle = f"--with '{pkg}"
        assert needle in exec_start, f"{pkg} missing from unit ExecStart"
        assert needle in uv_run, f"{pkg} missing from docs uv run command"

    assert "TimeoutStopSec=10" in unit_text
    server_text = (VIEWER_DIR / "server.py").read_text(encoding="utf-8")
    assert "timeout_graceful_shutdown=5" in server_text
    assert "2>/dev/null" not in docs_text


def test_sse_events_exits_promptly_and_unsubscribes_on_shutdown_event(
    tmp_path: Path,
) -> None:
    """Open SSE streams must finish within 1.5s after shutdown_event is set."""
    import httpx
    import test_brain_viewer as viewer_tests

    viewer_tests._load_viewer_modules()
    users_path = viewer_tests._write_users(tmp_path)
    from server import create_app

    app = create_app(db_path=tmp_path / "chat.sqlite", users_path=users_path)
    assert isinstance(app.state.shutdown_event, asyncio.Event)

    async def _run() -> None:
        transport = httpx.ASGITransport(app=app)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://127.0.0.1:8110"
            ) as client:
                login = await client.post(
                    "/api/login",
                    json={"username": "admin", "password": "secret-pass"},
                )
                assert login.status_code == 200, login.text
                created = await client.post(
                    "/api/tokens",
                    json={"label": "sse-read", "scopes": ["read"]},
                    headers={"X-Requested-With": "brain-viewer"},
                )
                assert created.status_code == 201, created.text
                token = created.json()["token"]

                async def _consume() -> str:
                    chunks: list[str] = []
                    async with client.stream(
                        "GET",
                        "/api/events",
                        headers={"Authorization": f"Bearer {token}"},
                    ) as response:
                        assert response.status_code == 200, response.text
                        async for piece in response.aiter_text():
                            chunks.append(piece)
                    return "".join(chunks)

                # httpx ASGITransport buffers the body until the generator ends,
                # so the initial frames cannot be read before shutdown is armed.
                consume_task = asyncio.create_task(_consume())
                deadline = asyncio.get_running_loop().time() + 1.0
                while app.state.hub.subscriber_count() < 1:
                    if consume_task.done():
                        await consume_task
                        raise AssertionError("SSE stream ended before subscribe")
                    if asyncio.get_running_loop().time() > deadline:
                        consume_task.cancel()
                        raise AssertionError("SSE stream did not subscribe")
                    await asyncio.sleep(0)
                app.state.shutdown_event.set()
                body = await asyncio.wait_for(consume_task, timeout=1.5)
                assert "retry: 2000" in body
                assert "event: ping" in body
                assert app.state.hub.subscriber_count() == 0

    asyncio.run(_run())


def test_safe_tmux_pointer_delivery_accepts_cogntive_agent_pane(tmp_path: Path) -> None:
    """Live Cursor Hands topology cogntive:agent must accept a one-line pointer."""
    from tmux_delivery import SafeTmuxPointerDelivery

    root = _project(tmp_path)
    tmux = FakeTmux()
    tmux.panes = [
        {
            "session": "cogntive",
            "window": "agent",
            "pane_id": "%3",
            "command": "agent",
            "cwd": str(root.resolve()),
        }
    ]
    adapter = SafeTmuxPointerDelivery(
        tmux_runner=tmux, which_fn=lambda _name: "/usr/bin/cursor-agent"
    )
    delivered = _deliver(
        adapter,
        root,
        tmux_session="cogntive",
        tmux_window="agent",
        hands_cli="cursor-hands",
        auto_spawn=False,
    )
    assert delivered["delivery_mode"] == "tmux"
    assert delivered["tmux_delivered"] is True
    assert delivered["tmux_target"] == "cogntive:agent (%3)"
    joined = " ".join(" ".join(call) for call in tmux.calls)
    assert "<hands_implementation_task>" not in joined
    assert IMPL_XML not in joined


NEGATED_IMPL_XML = (
    "<hands_implementation_task>\n"
    "<execution_phase>Do NOT call custom_context_qa_transition or "
    "custom_context_commit_and_clean_task.</execution_phase>\n"
    "</hands_implementation_task>"
)
DISCOVERY_XML = (
    "<hands_discovery_task>\n"
    "<context_phase>map the relay gate</context_phase>\n"
    "</hands_discovery_task>"
)


class FailingDelivery:
    """Delivery port that raises the configured error on every deliver call."""

    def __init__(self, error: BaseException) -> None:
        self.error = error
        self.calls = 0

    def deliver(self, *, project_root, handoff_id, xml_text, metadata):
        self.calls += 1
        raise self.error


def _assisted_relay_app(tmp_path: Path, reply_xml: str, delivery):
    """Build a logged-in-ready assisted app whose Brain reply is ``reply_xml``."""
    import test_brain_viewer as viewer_tests
    from acp_bridge import AcpBridgeManager

    app, _users, _conns, _procs, mods = viewer_tests._make_test_app(tmp_path)
    users_path = viewer_tests._write_users(tmp_path)

    async def reply_prompt(self, prompt, session_id):
        import acp.schema as s

        # Line-anchored XML is required for classifier extraction and auto-delivery.
        await self.client.session_update(
            session_id,
            s.AgentMessageChunk(
                session_update="agent_message_chunk",
                content=s.TextContentBlock(type="text", text=reply_xml),
            ),
        )
        return s.PromptResponse(stop_reason="end_turn")

    async def connector(_spec, client, _cwd):
        conn = viewer_tests._FakeAcpConn(client)
        conn.prompt = reply_prompt.__get__(conn, viewer_tests._FakeAcpConn)
        from contextlib import AsyncExitStack

        return conn, type("P", (), {"returncode": None})(), AsyncExitStack()

    bridge = AcpBridgeManager(
        workspace_root=ROOT,
        publish_fn=lambda *_args, **_kwargs: None,
        connector=connector,
    )
    app = mods["server"].create_app(
        db_path=tmp_path / "relay-obs.sqlite",
        users_path=users_path,
        workspace_root=ROOT,
        bridge=bridge,
        delivery_port=delivery,
        telegram_notifier=FakeNotifier(),
    )
    events: list[tuple[str, dict]] = []
    live_hub = app.state.hub
    orig_publish = live_hub.publish

    def capture(event_name, payload):
        events.append((event_name, payload))
        return orig_publish(event_name, payload)

    live_hub.publish = capture  # type: ignore[method-assign]
    return app, events


def _bind_assisted(client: TestClient, project: Path) -> str:
    """Create a session and bind it to ``project`` in assisted relay mode."""
    created = client.post("/api/sessions", json={"harness": "agy", "title": "Obs"})
    sid = created.json()["session"]["session_id"]
    bound = client.patch(
        f"/api/sessions/{sid}",
        json={
            "project_root": str(project),
            "relay_mode": "assisted",
            "hands_target": {"driver": "inbox", "telegram_ping": False},
        },
    )
    assert bound.status_code == 200, bound.text
    return sid


def test_approved_implementation_with_negated_closure_reminder_auto_delivers(
    tmp_path: Path,
) -> None:
    """An approved implementation that only forbids the closure tool still auto-delivers."""
    import test_brain_viewer as viewer_tests

    project = _project(tmp_path, "negated-proj")
    delivery = RecordingDelivery()
    app, _events = _assisted_relay_app(tmp_path, NEGATED_IMPL_XML, delivery)
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        sid = _bind_assisted(client, project)
        prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "Approved"})
        assert prompt.status_code == 202, prompt.text
        _wait_turn(client, sid, prompt.json()["turn_id"])
        _wait_calls(delivery.calls, 1)
        assert len(delivery.calls) == 1
        messages = client.get(f"/api/sessions/{sid}").json()["messages"]
        assistant = [msg for msg in messages if msg.get("role") == "assistant"][-1]
        assert assistant["gate_state"] == "HANDS_IMPLEMENTATION"


def test_autodelivery_provenance_block_and_delivery_error_log_warnings_and_emit_reason(
    tmp_path: Path, caplog
) -> None:
    """Blocked provenance and delivery errors must log a warning and emit SSE reason."""
    import logging

    import test_brain_viewer as viewer_tests

    caplog.set_level(logging.WARNING, logger="brain_viewer")

    # Part A: implementation XML without a prior Manager Approved turn stays blocked.
    blocked_root = tmp_path / "blocked"
    blocked_root.mkdir()
    project = _project(blocked_root, "blocked-proj")
    delivery = RecordingDelivery()
    app, events = _assisted_relay_app(blocked_root, IMPL_XML, delivery)
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        sid = _bind_assisted(client, project)
        prompt = client.post(
            f"/api/sessions/{sid}/prompt", json={"text": "please implement this"}
        )
        assert prompt.status_code == 202, prompt.text
        _wait_turn(client, sid, prompt.json()["turn_id"])
        time.sleep(0.2)
        assert delivery.calls == []
        blocked_logs = [
            rec.getMessage()
            for rec in caplog.records
            if rec.name == "brain_viewer" and rec.levelno == logging.WARNING
        ]
        assert any(
            "relay auto-delivery blocked" in line and sid in line and "Approved" in line
            for line in blocked_logs
        ), blocked_logs
        gate_events = [payload for name, payload in events if name == "relay_gate"]
        assert gate_events
        assert str(gate_events[-1].get("reason") or "").strip()

    # Part B: an ungated discovery delivery error must be logged and published.
    caplog.clear()
    fail_root = tmp_path / "fail"
    fail_root.mkdir()
    project_fail = _project(fail_root, "fail-proj")
    failing = FailingDelivery(OSError("tmux pane missing"))
    app_fail, events_fail = _assisted_relay_app(fail_root, DISCOVERY_XML, failing)
    with TestClient(app_fail, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        sid = _bind_assisted(client, project_fail)
        prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "map this"})
        assert prompt.status_code == 202, prompt.text
        _wait_turn(client, sid, prompt.json()["turn_id"])
        deadline = time.time() + 2
        while time.time() < deadline and failing.calls < 1:
            time.sleep(0.05)
        assert failing.calls == 1
        failed_logs = [
            rec.getMessage()
            for rec in caplog.records
            if rec.name == "brain_viewer" and rec.levelno == logging.WARNING
        ]
        assert any(
            "relay auto-delivery failed" in line and "tmux pane missing" in line
            for line in failed_logs
        ), failed_logs
        fail_gates = [payload for name, payload in events_fail if name == "relay_gate"]
        assert fail_gates
        assert fail_gates[-1].get("gate_label") == "Relay delivery failed: tmux pane missing"
        assert fail_gates[-1].get("reason") == "tmux pane missing"


def _lamp_client(tmp_path: Path):
    """Return an authenticated viewer app, client context is opened by the caller."""
    import test_brain_viewer as viewer_tests

    app, _users, _conns, _procs, _mods = viewer_tests._make_test_app(tmp_path)
    return app


def _insert_handoff(store, sid: str, handoff_id: str, *, status: str = "delivered") -> dict:
    """Persist one unacked relay handoff for lamp hydration tests."""
    return store.create_relay_handoff(
        session_id=sid,
        message_id=f"msg-{handoff_id}",
        project_root="/tmp/lamp-proj",
        kind="HANDS_IMPLEMENTATION",
        status=status,
        handoff_id=handoff_id,
    )


def test_active_handoff_hydrated_on_session_and_cleared_on_ack(tmp_path: Path) -> None:
    """Newest unacked handoff hydrates both session reads and clears after ack."""
    import test_brain_viewer as viewer_tests

    app = _lamp_client(tmp_path)
    header = {"X-Requested-With": "brain-viewer"}
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        created = client.post("/api/sessions", json={"harness": "agy", "title": "Lamp"})
        sid = created.json()["session"]["session_id"]
        store = app.state.store
        older = _insert_handoff(store, sid, "hoff_old001", status="exported")
        newer = _insert_handoff(store, sid, "hoff_new002", status="delivered")
        assert older["acked_at"] is None
        assert isinstance(newer["created_at"], int)
        assert newer["created_at"] > 0
        session_body = client.get(f"/api/sessions/{sid}").json()
        relay_body = client.get(f"/api/sessions/{sid}/relay").json()
        assert session_body["active_handoff"]["handoff_id"] == newer["handoff_id"]
        assert relay_body["active_handoff"]["handoff_id"] == newer["handoff_id"]
        acked = client.post(
            f"/api/sessions/{sid}/relay/ack",
            json={"handoff_id": newer["handoff_id"], "status": "acked"},
            headers=header,
        )
        assert acked.status_code == 200, acked.text
        # Acking the newest row leaves the older unacked handoff active.
        assert client.get(f"/api/sessions/{sid}").json()["active_handoff"]["handoff_id"] == older["handoff_id"]
        older_ack = client.post(
            f"/api/sessions/{sid}/relay/ack",
            json={"handoff_id": older["handoff_id"], "status": "acked"},
            headers=header,
        )
        assert older_ack.status_code == 200, older_ack.text
        assert client.get(f"/api/sessions/{sid}").json()["active_handoff"] is None
        assert client.get(f"/api/sessions/{sid}/relay").json()["active_handoff"] is None


def test_ack_relay_publishes_relay_handoff_acked_sse_event(tmp_path: Path) -> None:
    """Ack and failure publish relay_handoff_acked; an unknown id publishes nothing."""
    import test_brain_viewer as viewer_tests

    app = _lamp_client(tmp_path)
    events: list[tuple[str, dict]] = []
    live_hub = app.state.hub
    orig_publish = live_hub.publish

    def capture(event_name, payload):
        events.append((event_name, payload))
        return orig_publish(event_name, payload)

    live_hub.publish = capture  # type: ignore[method-assign]
    header = {"X-Requested-With": "brain-viewer"}
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        created = client.post("/api/sessions", json={"harness": "agy", "title": "Ack"})
        sid = created.json()["session"]["session_id"]
        store = app.state.store
        delivered = _insert_handoff(store, sid, "hoff_ack001", status="delivered")
        failed = _insert_handoff(store, sid, "hoff_fail002", status="exported")
        ack = client.post(
            f"/api/sessions/{sid}/relay/ack",
            json={"handoff_id": delivered["handoff_id"], "status": "acked"},
            headers=header,
        )
        assert ack.status_code == 200, ack.text
        acked_events = [payload for name, payload in events if name == "relay_handoff_acked"]
        assert len(acked_events) == 1
        payload = acked_events[0]
        assert payload["session_id"] == sid
        assert payload["handoff_id"] == delivered["handoff_id"]
        assert payload["status"] == "acked"
        assert payload["error"] == ""
        assert payload["spin_detected"] is False
        assert payload["handoff"]["handoff_id"] == delivered["handoff_id"]
        fail = client.post(
            f"/api/sessions/{sid}/relay/ack",
            json={"handoff_id": failed["handoff_id"], "status": "failed", "error": "pane refused"},
            headers=header,
        )
        assert fail.status_code == 200, fail.text
        failed_events = [payload for name, payload in events if name == "relay_handoff_acked"]
        assert len(failed_events) == 2
        assert failed_events[-1]["status"] == "failed"
        assert failed_events[-1]["error"] == "pane refused"
        assert failed_events[-1]["handoff_id"] == failed["handoff_id"]
        before = len([name for name, _payload in events if name == "relay_handoff_acked"])
        missing = client.post(
            f"/api/sessions/{sid}/relay/ack",
            json={"handoff_id": "hoff_missing", "status": "acked"},
            headers=header,
        )
        assert missing.status_code == 404
        after = len([name for name, _payload in events if name == "relay_handoff_acked"])
        assert after == before


def test_acp_bridge_relay_auto_directive_gating(tmp_path: Path) -> None:
    """Relay directive is prepended only for assisted/auto non-slash prompts."""
    import contextlib
    from types import SimpleNamespace

    from acp_bridge import (
        ACP_CHAT_OPENUI_PREFERENCE,
        ACP_CHAT_RELAY_AUTO_DIRECTIVE,
        AcpBridgeManager,
        apply_relay_mode_directive,
    )

    assert apply_relay_mode_directive("Plan X", "manual") == "Plan X"
    assert apply_relay_mode_directive("Plan X", None) == "Plan X"
    assert apply_relay_mode_directive("/usage", "auto") == "/usage"
    once = apply_relay_mode_directive("Plan X", "auto")
    assert once.startswith(ACP_CHAT_RELAY_AUTO_DIRECTIVE)
    assert apply_relay_mode_directive(once, "assisted") == once

    recorded: list[list[str]] = []

    class _FakeConn:
        def __init__(self) -> None:
            self.session_id = "acp-relay"

        async def initialize(self, **_kw):
            return SimpleNamespace(agent_capabilities=None, agent_info=None)

        async def new_session(self, **_kw):
            return SimpleNamespace(session_id=self.session_id, config_options=[])

        async def prompt(self, *, prompt, session_id):
            recorded.append([getattr(block, "text", "") for block in prompt if hasattr(block, "text")])
            return SimpleNamespace(stop_reason="end_turn", usage=None)

        async def cancel(self, **_kw):
            return None

        async def close(self):
            return None

    async def _fake_connect(_spec, _client, _cwd):
        return _FakeConn(), None, contextlib.AsyncExitStack()

    async def _run() -> None:
        mgr = AcpBridgeManager(tmp_path, publish_fn=lambda *_a, **_k: None, connector=_fake_connect)
        acp_sid, _cfg = await mgr.open_session("local-relay", "agy")
        await mgr.send_prompt("local-relay", "agy", acp_sid, "Plan X", relay_mode="auto")
        await mgr.send_prompt("local-relay", "agy", acp_sid, "Plan Y", relay_mode="assisted")
        await mgr.send_prompt("local-relay", "agy", acp_sid, "Plan Z", relay_mode="manual")
        await mgr.send_prompt("local-relay", "agy", acp_sid, "/usage", relay_mode="auto")
        await mgr.send_prompt(
            "local-relay",
            "agy",
            acp_sid,
            ACP_CHAT_RELAY_AUTO_DIRECTIVE + "\nPlan again",
            relay_mode="auto",
        )
        await mgr.shutdown()

    asyncio.run(_run())
    assert ACP_CHAT_RELAY_AUTO_DIRECTIVE in recorded[0][-1] or ACP_CHAT_RELAY_AUTO_DIRECTIVE in "".join(recorded[0])
    assert ACP_CHAT_OPENUI_PREFERENCE in recorded[0][0]
    assert any(ACP_CHAT_RELAY_AUTO_DIRECTIVE in text for text in recorded[1])
    assert all(ACP_CHAT_RELAY_AUTO_DIRECTIVE not in text for text in recorded[2])
    assert recorded[3] == ["/usage"]
    joined = "\n".join(recorded[4])
    assert joined.count(ACP_CHAT_RELAY_AUTO_DIRECTIVE) == 1


def test_active_handoff_isolated_across_concurrent_sessions(tmp_path: Path) -> None:
    """Acking one session must not clear another session's active handoff."""
    import test_brain_viewer as viewer_tests

    app = _lamp_client(tmp_path)
    header = {"X-Requested-With": "brain-viewer"}
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        s1 = client.post("/api/sessions", json={"harness": "agy", "title": "S1"}).json()["session"]["session_id"]
        s2 = client.post("/api/sessions", json={"harness": "agy", "title": "S2"}).json()["session"]["session_id"]
        store = app.state.store
        h1 = _insert_handoff(store, s1, "hoff_s1aaaa")
        h2 = _insert_handoff(store, s2, "hoff_s2bbbb")
        ack2 = client.post(
            f"/api/sessions/{s2}/relay/ack",
            json={"handoff_id": h2["handoff_id"], "status": "acked"},
            headers=header,
        )
        assert ack2.status_code == 200, ack2.text
        assert client.get(f"/api/sessions/{s1}").json()["active_handoff"]["handoff_id"] == h1["handoff_id"]
        assert client.get(f"/api/sessions/{s2}").json()["active_handoff"] is None
        ack1 = client.post(
            f"/api/sessions/{s1}/relay/ack",
            json={"handoff_id": h1["handoff_id"], "status": "acked"},
            headers=header,
        )
        assert ack1.status_code == 200, ack1.text
        assert client.get(f"/api/sessions/{s1}/relay").json()["active_handoff"] is None
        assert client.get(f"/api/sessions/{s2}/relay").json()["active_handoff"] is None


def test_closure_autodelivers_after_prior_blocked_hands_closure(
    tmp_path: Path, caplog
) -> None:
    """A Manager closure approval must auto-deliver after an earlier blocked closure XML."""
    import logging

    import test_brain_viewer as viewer_tests

    caplog.set_level(logging.WARNING, logger="brain_viewer")
    closure_xml = (
        "<hands_implementation_task>\n"
        "custom_context_commit_and_clean_task tasks/completed/ closed\n"
        "</hands_implementation_task>"
    )
    project = _project(tmp_path, "closure-auto")
    delivery = RecordingDelivery()
    app, _events = _assisted_relay_app(tmp_path, closure_xml, delivery)
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        sid = _bind_assisted(client, project)
        store = app.state.store
        store.append_message(
            sid, "assistant", "PO_REVIEW_PENDING", sender="system", gate_state="HUMAN_GATE_PO_REVIEW"
        )
        store.append_message(
            sid,
            "user",
            "Hands relayed the closure gate and is waiting.",
            sender="hands",
        )
        store.append_message(
            sid,
            "assistant",
            closure_xml,
            sender="system",
            gate_state="HANDS_CLOSURE",
            xml_count=1,
        )
        prompt = client.post(
            f"/api/sessions/{sid}/prompt", json={"text": "Approved for closure"}
        )
        assert prompt.status_code == 202, prompt.text
        turn = _wait_turn(client, sid, prompt.json()["turn_id"])
        assert turn["turn"]["status"] == "done"
        _wait_calls(delivery.calls, 1)
        assert len(delivery.calls) == 1
        messages = client.get(f"/api/sessions/{sid}").json()["messages"]
        assistant = [msg for msg in messages if msg.get("role") == "assistant"][-1]
        assert assistant["gate_state"] == "HANDS_CLOSURE"
        blocked_logs = [
            rec.getMessage()
            for rec in caplog.records
            if rec.name == "brain_viewer"
            and rec.levelno == logging.WARNING
            and "relay auto-delivery blocked" in rec.getMessage()
            and assistant["message_id"] in rec.getMessage()
        ]
        assert blocked_logs == []


def _tmux_relay_export_app(tmp_path: Path, name: str):
    """Build a bound-ready viewer app whose tmux runner is the in-memory fake."""
    import test_brain_viewer as viewer_tests
    from tmux_delivery import SafeTmuxPointerDelivery

    project = _project(tmp_path, name)
    tmux = FakeTmux()
    tmux.panes = [_pane(project, session="cog", window="hands")]
    mods = viewer_tests._load_viewer_modules()
    users_dir = tmp_path / f"{name}-users"
    users_dir.mkdir(parents=True, exist_ok=True)
    users_path = viewer_tests._write_users(users_dir)
    from acp_bridge import AcpBridgeManager
    from hub import ViewerHub

    async def fake_connector(_spec, client, _cwd):
        conn = viewer_tests._FakeAcpConn(client)
        proc = type("P", (), {"returncode": None})()
        from contextlib import AsyncExitStack

        return conn, proc, AsyncExitStack()

    hub = ViewerHub()
    bridge = AcpBridgeManager(workspace_root=ROOT, publish_fn=hub.publish, connector=fake_connector)
    app = mods["server"].create_app(
        db_path=tmp_path / f"{name}.sqlite",
        users_path=users_path,
        workspace_root=ROOT,
        bridge=bridge,
        delivery_port=SafeTmuxPointerDelivery(
            tmux_runner=tmux, which_fn=lambda _name: "/usr/bin/opencode"
        ),
        telegram_notifier=FakeNotifier(),
    )
    return app, project, tmux


def _bind_tmux_session(client: TestClient, project: Path, *, relay_mode: str = "assisted") -> str:
    """Create one session bound to ``project`` with a verified tmux Hands target."""
    created = client.post("/api/sessions", json={"harness": "agy", "title": "Export"})
    assert created.status_code == 201, created.text
    sid = created.json()["session"]["session_id"]
    bound = client.patch(
        f"/api/sessions/{sid}",
        json={
            "project_root": str(project),
            "relay_mode": relay_mode,
            "hands_target": {
                "driver": "tmux",
                "tmux_session": "cog",
                "tmux_window": "hands",
                "hands_cli": "oc-hands",
                "auto_spawn": False,
                "telegram_ping": False,
            },
        },
    )
    assert bound.status_code == 200, bound.text
    return sid


def _mint_relay_bearer(client: TestClient) -> dict[str, str]:
    """Mint a loopback Bearer token that may call relay export."""
    token_resp = client.post(
        "/api/tokens",
        json={"label": "relay-export", "scopes": ["read", "chat", "relay"]},
        headers={"X-Requested-With": "brain-viewer"},
    )
    assert token_resp.status_code == 201, token_resp.text
    token = token_resp.json()["token"]
    return {"Authorization": f"Bearer {token}", "X-Requested-With": "brain-viewer"}


def _append_exportable_hotfix(store, sid: str) -> dict:
    """Store one QA-rejected hotfix assistant message that Bearer export may send."""
    return store.append_message(
        sid,
        "assistant",
        HOTFIX_XML,
        sender="system",
        gate_state="HANDS_HOTFIX",
        xml_count=1,
    )


def test_export_relay_bearer_defaults_inbox_only_without_tmux_and_rejects_non_bool(
    tmp_path: Path,
) -> None:
    """Bearer export defaults to inbox-only and rejects a non-boolean deliver_tmux."""
    import test_brain_viewer as viewer_tests

    app, project, tmux = _tmux_relay_export_app(tmp_path, "bearer-inbox")
    header = {"X-Requested-With": "brain-viewer"}
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        sid = _bind_tmux_session(client, project, relay_mode="auto")
        bearer = _mint_relay_bearer(client)
        hotfix = _append_exportable_hotfix(app.state.store, sid)

        exported = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={},
            headers=bearer,
        )
        assert exported.status_code == 200, exported.text
        payload = exported.json()
        assert payload["delivery_mode"] == "inbox"
        assert payload["tmux_delivered"] is False
        assert payload["reused"] is False
        assert tmux.calls == []
        inbox = Path(payload["handoff"]["inbox_path"])
        assert inbox.is_file()
        assert inbox.stat().st_mode & 0o777 == 0o600

        as_string = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": hotfix["message_id"], "deliver_tmux": "false"},
            headers=bearer,
        )
        assert as_string.status_code == 400, as_string.text
        as_int = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": hotfix["message_id"], "deliver_tmux": 1},
            headers=bearer,
        )
        assert as_int.status_code == 400, as_int.text
        _ = header


def test_export_relay_cookie_defaults_to_tmux_delivery(tmp_path: Path) -> None:
    """Cookie export keeps the previous tmux delivery default."""
    import test_brain_viewer as viewer_tests

    app, project, tmux = _tmux_relay_export_app(tmp_path, "cookie-tmux")
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        sid = _bind_tmux_session(client, project, relay_mode="assisted")
        _append_exportable_hotfix(app.state.store, sid)
        exported = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={},
            headers={"X-Requested-With": "brain-viewer"},
        )
        assert exported.status_code == 200, exported.text
        payload = exported.json()
        assert payload["delivery_mode"] == "tmux"
        assert payload["tmux_delivered"] is True
        assert payload["reused"] is False
        paste_calls = [call for call in tmux.calls if call and call[0] == "paste-buffer"]
        assert len(paste_calls) == 1


def test_export_relay_reuses_existing_handoff_without_duplicate_file_or_double_round(
    tmp_path: Path,
) -> None:
    """Repeat export of one hotfix message reuses the handoff and does not recount rounds."""
    import test_brain_viewer as viewer_tests

    app, project, tmux = _tmux_relay_export_app(tmp_path, "reuse-export")
    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
        viewer_tests._login_cookie(client)
        sid = _bind_tmux_session(client, project, relay_mode="auto")
        bearer = _mint_relay_bearer(client)
        hotfix = _append_exportable_hotfix(app.state.store, sid)
        msg_id = hotfix["message_id"]

        first = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": msg_id},
            headers=bearer,
        )
        assert first.status_code == 200, first.text
        handoff_id_1 = first.json()["handoff"]["handoff_id"]
        inbox_path_1 = Path(first.json()["handoff"]["inbox_path"])
        rounds_1 = client.get(f"/api/sessions/{sid}/relay").json()["auto_hotfix_rounds"]
        inbox_dir = project / "tasks" / ".relay" / "inbox"
        hoff_count_1 = len(list(inbox_dir.glob("hoff_*.xml")))
        assert inbox_path_1.is_file()
        assert hoff_count_1 == 1

        second = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": msg_id},
            headers=bearer,
        )
        assert second.status_code == 200, second.text
        second_payload = second.json()
        assert second_payload["handoff"]["handoff_id"] == handoff_id_1
        assert second_payload["reused"] is True
        assert second_payload["delivery_mode"] == "inbox"
        assert second_payload["tmux_delivered"] is False
        assert len(list(inbox_dir.glob("hoff_*.xml"))) == 1
        rounds_2 = client.get(f"/api/sessions/{sid}/relay").json()["auto_hotfix_rounds"]
        assert rounds_2 == rounds_1

        third = client.post(
            f"/api/sessions/{sid}/relay/export",
            json={"message_id": msg_id, "deliver_tmux": True},
            headers=bearer,
        )
        assert third.status_code == 200, third.text
        third_payload = third.json()
        assert third_payload["handoff"]["handoff_id"] == handoff_id_1
        assert third_payload["reused"] is True
        assert third_payload["tmux_delivered"] is True
        assert len(list(inbox_dir.glob("hoff_*.xml"))) == 1
        rounds_3 = client.get(f"/api/sessions/{sid}/relay").json()["auto_hotfix_rounds"]
        assert rounds_3 == rounds_1
        assert any(call and call[0] == "paste-buffer" for call in tmux.calls)
