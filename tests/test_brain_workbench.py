"""Brain Review Workbench and cognitive-brain-ui profile tests.

Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""

import hashlib
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "scripts" / "build_antigravity_plugin.py"

# Digests captured before the generator learned cognitive-brain-ui.
PRE_EDIT_SHA256 = {
    "system-prompt.manual.md": "89f6357515e5a098a869c3a61a122cf231af7ff26429c5208ecbdc55780b6a6b",
    "harnesses/cognitive-lead-agy/agents/cognitive-brain.md": "dba3063131c0e56a8eb0878e16f0badb3e8d1d3b891f9524d71550bfa80f6df0",
    "harnesses/cognitive-lead-grok/agents/cognitive-brain.md": "e8552b445064cf37828a06bf6c25be610de6e5ca70e0ccf3cd249b149a3e92c0",
    "harnesses/cognitive-lead-opencode/agents/cognitive-brain.md": "8a713feb06688027e2b2e3ce036ed12da8aec64b47013d2c8fbbb61c797ab63c",
    "harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md": "8a713feb06688027e2b2e3ce036ed12da8aec64b47013d2c8fbbb61c797ab63c",
}


def _load_builder():
    """Load the harness generator as a module without installing it."""
    spec = importlib.util.spec_from_file_location("build_antigravity_plugin_wb", BUILDER_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _body_after_frontmatter(text: str) -> str:
    """Return the agent body that follows the closing frontmatter fence."""
    parts = text.split("---\n")
    assert parts[0] == "", "agent file must start with a frontmatter fence"
    body = "---\n".join(parts[2:])
    if body.startswith("\n"):
        body = body[1:]
    return body


def test_opencode_expected_files_emit_brain_ui_profile():
    """OpenCode expected files include the isolated brain-ui-profile set."""
    builder = _load_builder()
    files = builder.expected_opencode_files()
    keys = [
        builder.OPENCODE_PLUGIN / "agents" / "cognitive-brain-ui.md",
        builder.OPENCODE_PLUGIN / "brain-ui-profile" / "agents" / "cognitive-brain-ui.md",
        builder.OPENCODE_PLUGIN / "brain-ui-profile" / "opencode.json",
        builder.OPENCODE_PLUGIN / "brain-ui-profile" / ".opencode" / "agents" / "cognitive-brain-ui.md",
        builder.OPENCODE_PLUGIN / "brain-ui-profile" / ".opencode" / "opencode.json",
    ]
    for key in keys:
        assert key in files, key


def test_grok_expected_file_uses_ui_frontmatter():
    """Grok cognitive-brain-ui.md carries the workbench frontmatter."""
    builder = _load_builder()
    files = builder.expected_grok_files()
    raw = files[builder.GROK_PLUGIN / "agents" / "cognitive-brain-ui.md"].decode("utf-8")
    head = raw.split("---\n", 2)[1]
    assert "name: cognitive-brain-ui" in head
    assert "promptMode: full" in head
    assert "tools: []" in head
    assert "agentsMd: false" in head


def test_workbench_body_appends_contract_and_openui_skill():
    """The UI body starts with the manual prompt and then the OpenUI contract and skill."""
    builder = _load_builder()
    manual = builder._manual_prompt_body()
    body = builder._workbench_prompt_body()
    assert body.startswith(manual.rstrip("\n"))
    assert "<workbench_openui_output_contract>" in body
    skill_text = (ROOT / "skill-templates" / "openui" / "SKILL.md").read_text(encoding="utf-8")
    _, skill_body = builder._split_frontmatter(skill_text, ROOT / "skill-templates" / "openui" / "SKILL.md")
    assert skill_body.lstrip() in body
    assert "${{" not in body
    assert "<!--MODE:" not in body
    grok = builder.expected_grok_files()[
        builder.GROK_PLUGIN / "agents" / "cognitive-brain-ui.md"
    ].decode("utf-8")
    assert _body_after_frontmatter(grok).startswith(manual.rstrip("\n"))


def test_existing_brain_profiles_stay_byte_identical():
    """Manual prompt and terminal cognitive-brain files keep their pre-edit digests."""
    builder = _load_builder()
    for rel, digest in PRE_EDIT_SHA256.items():
        data = (ROOT / rel).read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest
        assert b"<workbench_openui_output_contract>" not in data
    manual = (ROOT / "system-prompt.manual.md").read_bytes()
    assert hashlib.sha256(builder._manual_prompt_body().encode("utf-8")) == hashlib.sha256(
        manual.lstrip(b"\n")
    ) or manual.decode("utf-8").lstrip("\n") == builder._manual_prompt_body()


def test_opencode_stale_roots_include_brain_ui_profile():
    """--check scans the new brain-ui-profile directory for stale files."""
    builder = _load_builder()
    roots = builder.HARNESS_REGISTRY["opencode"].stale_roots
    assert builder.OPENCODE_PLUGIN / "brain-ui-profile" in roots


import asyncio
import json
import os
import textwrap

import pytest

WB = ROOT / "tools" / "brain-workbench"
STATIC = WB / "static"


def _wb_ns():
    """Load the workbench namespace without putting it on sys.path."""
    key = "brain_workbench.ns"
    loaded = sys.modules.get(key)
    if loaded is not None:
        return loaded
    spec = importlib.util.spec_from_file_location(key, WB / "ns.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[key] = module
    spec.loader.exec_module(module)
    return module


def _wb_modules():
    """Import workbench modules under brain_workbench.* so `server` stays the bridge."""
    ns = _wb_ns()
    allowlist = ns.load("allowlist")
    auth = ns.load("auth")
    clock = ns.load("clock")
    wb_parser = ns.load("parser")
    server = ns.load("server")
    base = ns.load("runners.base")
    return allowlist, auth, clock, wb_parser, server, base.RunnerEvent, base.stream_subprocess_lines


def _users_mod():
    spec = importlib.util.spec_from_file_location(
        "manage_users_wb", ROOT / "mcp-planner-server" / "manage_users.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_users(path: Path, password: str, projects: list[str], enabled: bool = True) -> None:
    users = _users_mod()
    salt, digest = users._hash_password(password)
    payload = {
        "auth_enabled": enabled,
        "users": [
            {
                "username": "manager",
                "role": "admin",
                "password_salt": salt,
                "password_hash": digest,
                "allowed_projects": projects,
                "enabled": True,
            }
        ],
    }
    path.write_text(json.dumps(payload), encoding="utf-8")


def _client(app):
    import httpx

    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://wb")


def test_parser_and_node_segmenter_agree(tmp_path):
    """Python and browser segmenters keep Hands XML bytes identical."""
    _, _, _, wb_parser, _, _, _ = _wb_modules()
    inner = "<hands_implementation_task>\n  <step>keep me</step>\n</hands_implementation_task>"
    sample = textwrap.dedent(
        f"""\
        Hello **team**

        ```openui-lang
        root = Stack([hdr])
        ```

        ```mermaid
        graph TD
        ```

        ```xml
        {inner}
        ```

        ````xml
        {inner}
        ````
        """
    )
    py_segments = wb_parser.segment_brain_output(sample)
    script = textwrap.dedent(
        """
        const seg = require(process.argv[1]);
        const fs = require('fs');
        const text = fs.readFileSync(process.argv[2], 'utf8');
        process.stdout.write(JSON.stringify(seg.segmentBrainOutput(text)));
        """
    )
    sample_path = tmp_path / "turn.md"
    sample_path.write_text(sample, encoding="utf-8")
    proc = __import__("subprocess").run(
        ["node", "-e", script, str(STATIC / "segmenter.js"), str(sample_path)],
        check=True,
        capture_output=True,
        text=True,
    )
    js_segments = json.loads(proc.stdout)
    assert [item["type"] for item in py_segments] == [item["type"] for item in js_segments]
    py_xml = [item["raw"] for item in py_segments if item["type"] == "hands_xml"]
    js_xml = [item["raw"] for item in js_segments if item["type"] == "hands_xml"]
    assert py_xml == js_xml
    assert all(chunk == inner for chunk in py_xml)


def test_review_batch_matches_node():
    """The Python and browser review serializers emit the same message."""
    _, _, _, wb_parser, _, _, _ = _wb_modules()
    comments = [
        {"target_type": "text_quote", "block_index": 0, "quote_text": "alpha\nbeta", "comment_text": "fix this"},
        {"target_type": "openui_block", "block_index": 1, "quote_text": "root = Stack([])", "comment_text": "add a card"},
        {"target_type": "mermaid_block", "block_index": 2, "quote_text": "graph TD", "comment_text": "rename"},
        {"target_type": "xml_block", "block_index": 3, "quote_text": "<hands_implementation_task>", "comment_text": "ship it"},
    ]
    py_text = wb_parser.format_review_batch(comments, "please revise")
    script = textwrap.dedent(
        """
        const q = require(process.argv[1]);
        const comments = JSON.parse(process.argv[2]);
        process.stdout.write(q.formatReviewBatch(comments, process.argv[3]));
        """
    )
    proc = __import__("subprocess").run(
        ["node", "-e", script, str(STATIC / "review-queue.js"), json.dumps(comments), "please revise"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert proc.stdout == py_text
    assert py_text.startswith("> MANAGER REVIEW\n")
    assert "OpenUI Block #1" in py_text
    assert "Mermaid Diagram #2" in py_text
    assert "Hands XML #3" in py_text


def test_safe_markdown_neutralizes_xss():
    """Raw HTML and javascript: links stay inert in both renderers."""
    script = textwrap.dedent(
        """
        const md = require(process.argv[1]);
        const preview = require(process.argv[2]);
        const vectors = [
          '<script>alert(1)</script>',
          '<img src=x onerror=alert(1)>',
          '<svg onload=alert(1)>',
          '[x](javascript:alert(1))',
          '<a href="JaVaScRiPt:alert(1)">',
          '<iframe src="https://evil.test">',
        ];
        const rendered = vectors.map((item) => md.renderSafeMarkdown(item)).join('\\n');
        const allow = md.sanitizeHtmlAllowlist(rendered + '<img src=x onerror=alert(1)><script>alert(1)</script>');
        const openui = md.sanitizeHtmlAllowlist(preview.renderOpenUIHtml(
          'root = Card([CardHeader("t", "<img src=x onerror=alert(1)>")])\\n' +
          'root = Stack([CardHeader("Q", "ok"), KeyValue([{label: "A", value: "1"}])])'
        ));
        const blob = rendered + allow + openui;
        const bad = /<script\\b/i.test(blob) || /<[^>]*\\son[a-z]+\\s*=/i.test(blob) || /href\\s*=\\s*["']?\\s*javascript:/i.test(blob);
        if (bad) {
          console.error(rendered + allow + openui);
          process.exit(2);
        }
        if (!openui.includes('Q') && !openui.includes('Stack') && !openui.includes('openui')) {
          console.error(openui);
          process.exit(3);
        }
        """
    )
    proc = __import__("subprocess").run(
        ["node", "-e", script, str(STATIC / "safe-markdown.js"), str(ROOT / "tools" / "prompt-composer" / "openui-preview.js")],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout


def test_static_shell_has_no_inline_handlers_or_hex():
    """The shell stays CSP-friendly and token-colored."""
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    css = (STATIC / "workbench.css").read_text(encoding="utf-8")
    assert "onclick=" not in html
    assert "onchange=" not in html
    assert "<script>" not in html
    assert "http://" not in html and "https://" not in html
    assert not __import__("re").search(r"#[0-9a-fA-F]{3,8}\b", css)
    assert ".style." not in (STATIC / "app.js").read_text(encoding="utf-8")


def test_loopback_guard_rejects_public_bind():
    """0.0.0.0 is refused unless the operator opts in."""
    *_, server, _, _ = _wb_modules()
    with pytest.raises(SystemExit):
        server.assert_loopback_host("0.0.0.0", False)
    server.assert_loopback_host("127.0.0.1", False)
    server.assert_loopback_host("0.0.0.0", True)


def test_allowlist_rejects_escape_and_symlink(tmp_path):
    """Unknown ids, dot-dot, and symlink roots never become projects."""
    allowlist, *_ = _wb_modules()
    root = tmp_path / "repo"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    link = tmp_path / "escape"
    link.symlink_to(outside)
    allow = allowlist.ProjectAllowlist([root, link])
    assert len(allow.projects_for_user(["*"])) == 1
    assert allow.resolve_project_id("../etc", ["*"]) is None
    assert allow.resolve_project_id("missing", ["*"]) is None
    visible = allow.projects_for_user([str(outside)])
    assert visible == []


def test_subprocess_cancel_stops_the_process_group():
    """A set cancel event kills a sleeping child instead of waiting out the wall clock."""
    _, _, _, _, _, RunnerEvent, stream_lines = _wb_modules()

    async def _run():
        cancel = asyncio.Event()
        seen = []
        async for event in stream_lines(
            ["python3", "-c", "import time; print('hi', flush=True); time.sleep(30)"],
            Path("/tmp"),
            os.environ.copy(),
            cancel,
            wall_timeout_s=10,
            idle_timeout_s=5,
        ):
            seen.append(event)
            if event.kind == "chunk":
                cancel.set()
        return seen

    events = asyncio.run(_run())
    assert any(event.kind == "chunk" and "hi" in event.text for event in events)
    assert any(event.kind == "error" and event.exit_code == 130 for event in events)


class _ScriptedRunner:
    """Deterministic Brain stand-in for HTTP tests."""

    name = "oc-brain"

    def __init__(self, events):
        self.events = events

    async def stream_turn(self, prompt, context, cancel_event):
        for event in self.events:
            if cancel_event.is_set():
                yield type(event)(kind="error", text="cancelled", exit_code=130)
                return
            yield event


def test_auth_csrf_headers_and_sse(tmp_path):
    """Login, lockout, CSRF, CSP, allowlist 403, and a streamed turn."""
    allowlist, auth, clock, wb_parser, server, RunnerEvent, _ = _wb_modules()
    project = tmp_path / "repo"
    project.mkdir()
    users_path = tmp_path / "users.json"
    _write_users(users_path, "s3cret-pass", [str(project)])
    fixed = clock.FixedClock(1_700_000_000_000)
    store = _wb_ns().load("storage").WorkbenchStore(tmp_path / "wb.sqlite", fixed)
    allow = allowlist.ProjectAllowlist([project])
    runner = _ScriptedRunner(
        [
            RunnerEvent(kind="session", cli_session_id="cli-9"),
            RunnerEvent(kind="chunk", text="hello "),
            RunnerEvent(kind="chunk", text="world"),
            RunnerEvent(kind="done", exit_code=0),
        ]
    )
    app = server.create_app(
        store,
        auth.UserStore(users_path),
        allow,
        {"oc-brain": runner, "grok-brain": runner},
        fixed,
        static_dir=STATIC,
        composer_dir=ROOT / "tools" / "prompt-composer",
    )

    async def _run():
        async with _client(app) as client:
            page = await client.get("/")
            assert page.status_code == 200
            assert "script-src 'self'" in page.headers["content-security-policy"]
            assert "frame-ancestors 'none'" in page.headers["content-security-policy"]
            assert "unsafe-inline" not in page.headers["content-security-policy"]
            me = await client.get("/api/auth/me")
            assert me.status_code == 401
            assert me.headers["cache-control"] == "no-store"
            bad = await client.post("/api/auth/login", json={"username": "manager", "password": "nope"})
            assert bad.status_code == 401
            for _ in range(4):
                await client.post("/api/auth/login", json={"username": "manager", "password": "nope"})
            locked = await client.post("/api/auth/login", json={"username": "manager", "password": "nope"})
            assert locked.status_code == 429
            assert locked.headers.get("retry-after")
            fixed.advance(301)
            good = await client.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
            assert good.status_code == 200
            token = good.json()["csrf_token"]
            denied = await client.post("/api/sessions", json={"project_id": "x", "runner": "oc-brain"})
            assert denied.status_code == 403
            project_id = allow.projects_for_user(["*"])[0].project_id
            forged = await client.post(
                "/api/sessions",
                json={"project_id": project_id, "runner": "oc-brain"},
            )
            assert forged.status_code == 403
            created = await client.post(
                "/api/sessions",
                json={"project_id": project_id, "runner": "oc-brain"},
                headers={"X-CSRF-Token": token},
            )
            assert created.status_code == 201
            session_id = created.json()["session"]["id"]
            traversal = await client.post(
                "/api/sessions",
                json={"project_id": "../etc", "runner": "oc-brain"},
                headers={"X-CSRF-Token": token},
            )
            assert traversal.status_code == 403
            streamed = await client.post(
                f"/api/sessions/{session_id}/turns",
                json={"prompt": "hi"},
                headers={"X-CSRF-Token": token},
            )
            assert streamed.status_code == 200
            assert "event: chunk" in streamed.text
            assert "hello " in streamed.text
            detail = await client.get(f"/api/sessions/{session_id}")
            body = detail.json()
            assert body["session"]["cli_session_id"] == "cli-9"
            assert any(turn["role"] == "assistant" and "hello world" in turn["raw_text"] for turn in body["turns"])
            comment = await client.post(
                f"/api/sessions/{session_id}/comments",
                json={
                    "turn_id": body["turns"][1]["id"],
                    "target_type": "text_quote",
                    "block_index": 0,
                    "quote_text": "hello world",
                    "comment_text": "tighten this",
                },
                headers={"X-CSRF-Token": token},
            )
            assert comment.status_code == 201
            comment_id = comment.json()["comment"]["id"]
            batched = await client.post(
                f"/api/sessions/{session_id}/turns",
                json={"comment_ids": [comment_id], "intro_note": "batch"},
                headers={"X-CSRF-Token": token},
            )
            assert batched.status_code == 200
            detail = await client.get(f"/api/sessions/{session_id}")
            sent = [item for item in detail.json()["comments"] if item["id"] == comment_id][0]
            assert sent["status"] == "sent"

    asyncio.run(_run())
    store.close()


def test_missing_user_file_is_fail_closed(tmp_path):
    """A missing user file rejects login instead of opening the workbench."""
    allowlist, auth, clock, _, server, _, _ = _wb_modules()
    fixed = clock.FixedClock(1_700_000_000_000)
    store = _wb_ns().load("storage").WorkbenchStore(tmp_path / "wb.sqlite", fixed)
    app = server.create_app(
        store,
        auth.UserStore(tmp_path / "missing.json"),
        allowlist.ProjectAllowlist([]),
        {},
        fixed,
        static_dir=STATIC,
    )

    async def _run():
        async with _client(app) as client:
            response = await client.post("/api/auth/login", json={"username": "manager", "password": "x"})
            assert response.status_code == 401

    asyncio.run(_run())
    store.close()


def test_nested_xss_and_protocol_relative_url_are_neutralized():
    """M1: a broken tag cannot rebuild a script, and //host is not a relative URL."""
    script = textwrap.dedent(
        """
        const md = require(process.argv[1]);
        const html = md.sanitizeHtmlAllowlist('<<b/>script>alert(1)<</b/>/script>');
        if (/<script/i.test(html)) {
          console.error(html);
          process.exit(2);
        }
        if (md.sanitizeUrl('//evil.test/x') !== null) process.exit(3);
        """
    )
    proc = __import__("subprocess").run(
        ["node", "-e", script, str(STATIC / "safe-markdown.js")],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout


def test_subprocess_timeouts_and_pre_output_cancel_do_not_deadlock():
    """M2: idle timeout, output cap, and early cancel finish without waiting out the child."""
    _, _, _, _, _, _, stream_lines = _wb_modules()

    async def _collect(argv, cancel, **kwargs):
        events = []
        async for event in stream_lines(argv, Path("/tmp"), os.environ.copy(), cancel, **kwargs):
            events.append(event)
            if event.kind == "error":
                break
        return events

    async def _run():
        idle = await asyncio.wait_for(
            _collect(
                ["python3", "-c", "import time; time.sleep(30)"],
                asyncio.Event(),
                wall_timeout_s=10,
                idle_timeout_s=0.4,
            ),
            timeout=3,
        )
        assert idle[-1].exit_code == 124
        capped = await asyncio.wait_for(
            _collect(
                ["python3", "-c", "print('x' * 200, flush=True); import time; time.sleep(30)"],
                asyncio.Event(),
                wall_timeout_s=10,
                idle_timeout_s=5,
                max_output_bytes=8,
            ),
            timeout=3,
        )
        assert capped[-1].exit_code == 125
        cancel = asyncio.Event()
        started = asyncio.get_running_loop().time()
        task = asyncio.create_task(
            _collect(
                ["python3", "-c", "import time; time.sleep(30); print('late', flush=True)"],
                cancel,
                wall_timeout_s=30,
                idle_timeout_s=30,
            )
        )
        await asyncio.sleep(0.05)
        cancel.set()
        cancelled = await asyncio.wait_for(task, timeout=2)
        assert cancelled[-1].exit_code == 130
        assert asyncio.get_running_loop().time() - started < 2

    asyncio.run(_run())


def test_runners_drop_metadata_and_keep_opencode_inside_the_profile(tmp_path):
    """M3: OpenCode cwd is the UI profile, and JSON metadata is not a chat chunk."""
    ns = _wb_ns()
    base = ns.load("runners.base")
    oc = ns.load("runners.opencode_runner")
    grok = ns.load("runners.grok_runner")
    seen = {"oc_cwd": None, "grok_argv": None}

    async def fake_oc(argv, cwd, env, cancel_event, **kwargs):
        seen["oc_cwd"] = Path(cwd)
        yield base.RunnerEvent(kind="chunk", text='{"type":"step_start"}\n')
        yield base.RunnerEvent(kind="chunk", text='{"type":"text","text":"hello"}\n')
        yield base.RunnerEvent(kind="done", exit_code=0, text="")

    async def fake_grok(argv, cwd, env, cancel_event, **kwargs):
        seen["grok_argv"] = list(argv)
        yield base.RunnerEvent(kind="chunk", text='{"delta":{"text":"hi"}}\n')
        yield base.RunnerEvent(kind="chunk", text='{"text":"hi"}\n')
        yield base.RunnerEvent(kind="done", exit_code=0, text="")

    original_oc = oc.stream_subprocess_lines
    original_grok = grok.stream_subprocess_lines
    oc.stream_subprocess_lines = fake_oc
    grok.stream_subprocess_lines = fake_grok
    try:
        profile = tmp_path / "profile"
        profile.mkdir()
        oc_runner = oc.OpenCodeBrainRunner(profile_dir=profile, executable="opencode")
        grok_runner = grok.GrokBrainRunner(agent_file=tmp_path / "agent.md", executable="grok")
        context = base.RunnerContext("s", "name", tmp_path, None, [])

        async def _run():
            oc_events = [item async for item in oc_runner.stream_turn("prompt", context, asyncio.Event())]
            grok_events = [item async for item in grok_runner.stream_turn("prompt", context, asyncio.Event())]
            return oc_events, grok_events

        oc_events, grok_events = asyncio.run(_run())
    finally:
        oc.stream_subprocess_lines = original_oc
        grok.stream_subprocess_lines = original_grok

    assert seen["oc_cwd"] == profile
    assert [item.text for item in oc_events if item.kind == "chunk"] == ["hello"]
    chunks = [item.text for item in grok_events if item.kind == "chunk"]
    assert chunks == ["hi"]
    assert not any(item.text.startswith("{") for item in grok_events)
    session_ids = [item.cli_session_id for item in grok_events if item.kind == "session"]
    assert session_ids and session_ids[0]
    assert "-s" in seen["grok_argv"]
    assert session_ids[0] in seen["grok_argv"]


def test_comment_turn_and_auth_revocation_reject_bad_input(tmp_path):
    """M4: bad comments, sent edits, empty batches, and disabled users stay closed."""
    allowlist, auth, clock, _, server, _, _ = _wb_modules()
    project = tmp_path / "repo"
    project.mkdir()
    users_path = tmp_path / "users.json"
    _write_users(users_path, "s3cret-pass", [str(project)])
    fixed = clock.FixedClock(1_700_000_000_000)
    store = _wb_ns().load("storage").WorkbenchStore(tmp_path / "wb.sqlite", fixed)

    class _Quiet:
        async def stream_turn(self, prompt, context, cancel_event):
            yield _wb_ns().load("runners.base").RunnerEvent(kind="done", exit_code=0, text="")

    app = server.create_app(
        store,
        auth.UserStore(users_path),
        allowlist.ProjectAllowlist([project]),
        {"oc-brain": _Quiet(), "grok-brain": _Quiet()},
        fixed,
        static_dir=STATIC,
        composer_dir=ROOT / "tools" / "prompt-composer",
    )

    async def _run():
        async with _client(app) as client:
            good = await client.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
            token = good.json()["csrf_token"]
            headers = {"X-CSRF-Token": token}
            project_id = allowlist.ProjectAllowlist([project]).projects_for_user(["*"])[0].project_id
            created = await client.post(
                "/api/sessions",
                json={"project_id": project_id, "runner": "oc-brain"},
                headers=headers,
            )
            session_id = created.json()["session"]["id"]
            other = await client.post(
                "/api/sessions",
                json={"project_id": project_id, "runner": "oc-brain", "title": "other"},
                headers=headers,
            )
            other_id = other.json()["session"]["id"]
            await client.post(
                f"/api/sessions/{other_id}/turns",
                json={"prompt": "other-turn"},
                headers=headers,
            )
            other_detail = await client.get(f"/api/sessions/{other_id}")
            foreign_turn = other_detail.json()["turns"][0]["id"]
            await client.post(
                f"/api/sessions/{session_id}/turns",
                json={"prompt": "home-turn"},
                headers=headers,
            )
            detail = await client.get(f"/api/sessions/{session_id}")
            turn_id = [item["id"] for item in detail.json()["turns"] if item["role"] == "assistant"][0]
            missing = await client.post(
                f"/api/sessions/{session_id}/comments",
                json={"target_type": "text_quote", "comment_text": "x", "block_index": 0},
                headers=headers,
            )
            assert missing.status_code == 400
            foreign = await client.post(
                f"/api/sessions/{session_id}/comments",
                json={
                    "turn_id": foreign_turn,
                    "target_type": "text_quote",
                    "comment_text": "x",
                    "block_index": 0,
                },
                headers=headers,
            )
            assert foreign.status_code == 400
            bad_index = await client.post(
                f"/api/sessions/{session_id}/comments",
                json={
                    "turn_id": turn_id,
                    "target_type": "text_quote",
                    "comment_text": "x",
                    "block_index": "abc",
                },
                headers=headers,
            )
            assert bad_index.status_code == 400
            comment = await client.post(
                f"/api/sessions/{session_id}/comments",
                json={
                    "turn_id": turn_id,
                    "target_type": "text_quote",
                    "comment_text": "keep",
                    "block_index": 0,
                    "quote_text": "home",
                },
                headers=headers,
            )
            comment_id = comment.json()["comment"]["id"]
            await client.post(
                f"/api/sessions/{session_id}/turns",
                json={"comment_ids": [comment_id]},
                headers=headers,
            )
            patched = await client.patch(
                f"/api/sessions/{session_id}/comments/{comment_id}",
                json={"comment_text": "too late"},
                headers=headers,
            )
            assert patched.status_code == 404
            empty_batch = await client.post(
                f"/api/sessions/{session_id}/turns",
                json={"comment_ids": [comment_id], "prompt": "  "},
                headers=headers,
            )
            assert empty_batch.status_code == 400
            payload = json.loads(users_path.read_text(encoding="utf-8"))
            payload["users"][0]["enabled"] = False
            users_path.write_text(json.dumps(payload), encoding="utf-8")
            disabled = await client.get("/api/auth/me")
            assert disabled.status_code == 401
            payload["auth_enabled"] = False
            payload["users"][0]["enabled"] = True
            users_path.write_text(json.dumps(payload), encoding="utf-8")
            payload["auth_enabled"] = True
            payload["users"][0]["enabled"] = True
            users_path.write_text(json.dumps(payload), encoding="utf-8")
            relog = await client.post(
                "/api/auth/login", json={"username": "manager", "password": "s3cret-pass"}
            )
            assert relog.status_code == 200
            payload["auth_enabled"] = False
            users_path.write_text(json.dumps(payload), encoding="utf-8")
            revoked = await client.get("/api/auth/me")
            assert revoked.status_code == 401

    asyncio.run(_run())
    store.close()


def test_turn_stream_history_switch_and_conflict(tmp_path):
    """M5: one in-flight turn, error frames, history without the live prompt, and runner reset."""
    allowlist, auth, clock, _, server, RunnerEvent, _ = _wb_modules()
    project = tmp_path / "repo"
    project.mkdir()
    users_path = tmp_path / "users.json"
    _write_users(users_path, "s3cret-pass", [str(project)])
    fixed = clock.FixedClock(1_700_000_000_000)
    store = _wb_ns().load("storage").WorkbenchStore(tmp_path / "wb.sqlite", fixed)
    gate = asyncio.Event()

    class _Recording:
        def __init__(self, events, hold=False):
            self.events = events
            self.hold = hold
            self.contexts = []

        async def stream_turn(self, prompt, context, cancel_event):
            self.contexts.append(context)
            if self.hold:
                yield RunnerEvent(kind="chunk", text="hold")
                await gate.wait()
                yield RunnerEvent(kind="done", exit_code=0, text="")
                return
            for event in self.events:
                yield event

    oc = _Recording(
        [RunnerEvent(kind="session", cli_session_id="cli-oc"), RunnerEvent(kind="done", exit_code=0, text="")]
    )
    grok = _Recording([RunnerEvent(kind="done", exit_code=0, text="")])
    failing = _Recording([RunnerEvent(kind="done", exit_code=3, text="boom")])
    holding = _Recording([], hold=True)
    app = server.create_app(
        store,
        auth.UserStore(users_path),
        allowlist.ProjectAllowlist([project]),
        {"oc-brain": oc, "grok-brain": grok},
        fixed,
        static_dir=STATIC,
        composer_dir=ROOT / "tools" / "prompt-composer",
    )

    async def _run():
        async with _client(app) as client:
            token = (
                await client.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
            ).json()["csrf_token"]
            headers = {"X-CSRF-Token": token}
            project_id = allowlist.ProjectAllowlist([project]).projects_for_user(["*"])[0].project_id
            session_id = (
                await client.post(
                    "/api/sessions",
                    json={"project_id": project_id, "runner": "oc-brain"},
                    headers=headers,
                )
            ).json()["session"]["id"]
            first = await client.post(
                f"/api/sessions/{session_id}/turns",
                json={"prompt": "first-prompt"},
                headers=headers,
            )
            assert first.status_code == 200
            assert oc.contexts[0].history == []
            switched = await client.post(
                f"/api/sessions/{session_id}/turns",
                json={"prompt": "switch-me", "runner": "grok-brain"},
                headers=headers,
            )
            assert switched.status_code == 200
            assert grok.contexts[0].cli_session_id is None
            assert all(item.get("raw_text") != "switch-me" for item in grok.contexts[0].history)
            assert all(item.get("status") != "streaming" for item in grok.contexts[0].history)
        hold_app = server.create_app(
            store,
            auth.UserStore(users_path),
            allowlist.ProjectAllowlist([project]),
            {"oc-brain": failing, "grok-brain": holding},
            fixed,
            static_dir=STATIC,
        )
        async with _client(hold_app) as client2, _client(hold_app) as client3:
            token2 = (
                await client2.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
            ).json()["csrf_token"]
            token3 = (
                await client3.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
            ).json()["csrf_token"]
            headers2 = {"X-CSRF-Token": token2}
            headers3 = {"X-CSRF-Token": token3}
            failed = await client2.post(
                f"/api/sessions/{session_id}/turns",
                json={"prompt": "explode", "runner": "oc-brain"},
                headers=headers2,
            )
            assert failed.status_code == 200
            assert "event: error" in failed.text
            # ASGITransport returns the body only after the app finishes, so the
            # in-flight signal is the runner entering stream_turn, not an SSE line.
            hold_task = asyncio.create_task(
                client2.post(
                    f"/api/sessions/{session_id}/turns",
                    json={"prompt": "hold-me", "runner": "grok-brain"},
                    headers=headers2,
                )
            )
            for _ in range(50):
                if holding.contexts:
                    break
                await asyncio.sleep(0.05)
            assert holding.contexts
            conflict = await client3.post(
                f"/api/sessions/{session_id}/turns",
                json={"prompt": "second"},
                headers=headers3,
            )
            assert conflict.status_code == 409
            gate.set()
            held = await hold_task
            assert held.status_code == 200
            assert "hold" in held.text

    asyncio.run(_run())
    store.close()


def test_segmenters_keep_crlf_and_ignore_inner_opening_fences():
    """M6: CRLF input and a later ```python line stay inside the open fence."""
    _, _, _, wb_parser, _, _, _ = _wb_modules()
    raw = "before\r\n```openui-lang\r\nroot = Stack([])\r\n```python\r\nnot close\r\n```\r\n"
    parsed = wb_parser.segment_brain_output(raw)
    specials = [item for item in parsed if item["type"] == "openui"]
    assert len(specials) == 1
    assert "```python" in specials[0]["raw"]
    assert "not close" in specials[0]["raw"]
    script = textwrap.dedent(
        """
        const seg = require(process.argv[1]);
        const raw = process.argv[2];
        const items = seg.segmentBrainOutput(raw).filter((item) => item.type === "openui");
        if (items.length !== 1 || !items[0].raw.includes("```python") || !items[0].raw.includes("not close")) {
          console.error(JSON.stringify(items));
          process.exit(2);
        }
        """
    )
    proc = __import__("subprocess").run(
        ["node", "-e", script, str(STATIC / "segmenter.js"), raw],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout

