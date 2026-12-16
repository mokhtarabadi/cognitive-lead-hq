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
    spec = importlib.util.spec_from_file_location(
        "build_antigravity_plugin_wb", BUILDER_PATH
    )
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
        builder.OPENCODE_PLUGIN
        / "brain-ui-profile"
        / "agents"
        / "cognitive-brain-ui.md",
        builder.OPENCODE_PLUGIN / "brain-ui-profile" / "opencode.json",
        builder.OPENCODE_PLUGIN
        / "brain-ui-profile"
        / ".opencode"
        / "agents"
        / "cognitive-brain-ui.md",
        builder.OPENCODE_PLUGIN / "brain-ui-profile" / ".opencode" / "opencode.json",
    ]
    for key in keys:
        assert key in files, key


def test_grok_expected_file_uses_ui_frontmatter():
    """Grok cognitive-brain-ui.md carries the workbench frontmatter."""
    builder = _load_builder()
    files = builder.expected_grok_files()
    raw = files[builder.GROK_PLUGIN / "agents" / "cognitive-brain-ui.md"].decode(
        "utf-8"
    )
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
    skill_text = (ROOT / "skill-templates" / "openui" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    _, skill_body = builder._split_frontmatter(
        skill_text, ROOT / "skill-templates" / "openui" / "SKILL.md"
    )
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
    assert (
        hashlib.sha256(builder._manual_prompt_body().encode("utf-8"))
        == hashlib.sha256(manual.lstrip(b"\n"))
        or manual.decode("utf-8").lstrip("\n") == builder._manual_prompt_body()
    )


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
    return (
        allowlist,
        auth,
        clock,
        wb_parser,
        server,
        base.RunnerEvent,
        base.stream_subprocess_lines,
    )


def _users_mod():
    spec = importlib.util.spec_from_file_location(
        "manage_users_wb", ROOT / "mcp-planner-server" / "manage_users.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_users(
    path: Path, password: str, projects: list[str], enabled: bool = True
) -> None:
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

    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://wb"
    )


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
    assert [item["type"] for item in py_segments] == [
        item["type"] for item in js_segments
    ]
    py_xml = [item["raw"] for item in py_segments if item["type"] == "hands_xml"]
    js_xml = [item["raw"] for item in js_segments if item["type"] == "hands_xml"]
    assert py_xml == js_xml
    assert all(chunk == inner for chunk in py_xml)


def test_review_batch_matches_node():
    """The Python and browser review serializers emit the same message."""
    _, _, _, wb_parser, _, _, _ = _wb_modules()
    comments = [
        {
            "target_type": "text_quote",
            "block_index": 0,
            "quote_text": "alpha\nbeta",
            "comment_text": "fix this",
        },
        {
            "target_type": "openui_block",
            "block_index": 1,
            "quote_text": "root = Stack([])",
            "comment_text": "add a card",
        },
        {
            "target_type": "mermaid_block",
            "block_index": 2,
            "quote_text": "graph TD",
            "comment_text": "rename",
        },
        {
            "target_type": "xml_block",
            "block_index": 3,
            "quote_text": "<hands_implementation_task>",
            "comment_text": "ship it",
        },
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
        [
            "node",
            "-e",
            script,
            str(STATIC / "review-queue.js"),
            json.dumps(comments),
            "please revise",
        ],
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
        [
            "node",
            "-e",
            script,
            str(STATIC / "safe-markdown.js"),
            str(ROOT / "tools" / "prompt-composer" / "openui-preview.js"),
        ],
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


def test_design_md_chat_surface_matches_static_shell():
    """DESIGN.md names the workbench chat and the YAML palette stays put."""
    design = (ROOT / "DESIGN.md").read_text(encoding="utf-8")
    palette = "\n".join(
        (
            '  background: "#0B0E14"',
            '  surface: "#141A23"',
            '  surfaceRaised: "#1B2430"',
            '  border: "#263141"',
            '  text: "#E6EBF2"',
            '  textMuted: "#8C99AB"',
            '  accent: "#5EEAD4"',
            '  accentInk: "#04211D"',
            '  success: "#34D399"',
            '  warning: "#FBBF24"',
            '  danger: "#F87171"',
            '  info: "#7DD3FC"',
        )
    )
    assert palette in design
    for phrase in (
        "Brain Review Workbench",
        "session sidebar",
        "User bubble",
        "Composer dock",
        "review drawer",
    ):
        assert phrase in design
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    css = (STATIC / "workbench.css").read_text(encoding="utf-8")
    script = (STATIC / "app.js").read_text(encoding="utf-8")
    for marker in (
        "rename-session-dialog",
        "agy-import-dialog",
        "wb-composer-box",
        "account-pane",
        "import-runner",
        "model-select",
        "apply-model-all",
        'value="oc-brain"',
        'value="grok-brain"',
        'value="agy-brain"',
    ):
        assert marker in html
    for marker in (
        ".wb-bubble-user",
        ".wb-bubble-assistant",
        ".wb-composer-box",
        ".wb-session-row",
    ):
        assert marker in css
    assert "wb-bubble-user" in script and "wb-bubble-assistant" in script
    assert ".style." not in script
    assert "onclick=" not in html and "onchange=" not in html and "style=" not in html
    assert "cdn." not in html.lower()
    assert not __import__("re").search(r"#[0-9a-fA-F]{3,8}\b", css)


def test_transcript_window_and_lazy_blocks():
    """Large chats render a 12-turn window and do not draw OpenUI until expanded."""
    script = (STATIC / "app.js").read_text(encoding="utf-8")
    css = (STATIC / "workbench.css").read_text(encoding="utf-8")
    assert "const TURN_PAGE_SIZE = 12" in script
    assert "const MARKDOWN_COLLAPSE_CHARS = 4000" in script
    assert 'id = "load-earlier-turns"' in script
    assert "wb-expand-markdown" in script
    assert script.index("Expand OpenUI") < script.index("renderOpenUIHtml")
    assert script.index("Expand Mermaid") < script.index(
        "pre.textContent = segment.raw"
    )
    assert ".style." not in script
    for marker in (".wb-load-earlier", ".wb-collapsed-preview", ".wb-lazy-placeholder"):
        assert marker in css
    assert not __import__("re").search(r"#[0-9a-fA-F]{3,8}\b", css)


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


def test_missing_runner_binary_returns_an_error_event():
    """A missing executable becomes an SSE-ready error instead of a crashed stream."""
    _, _, _, _, _, RunnerEvent, stream_lines = _wb_modules()

    async def _run():
        seen = []
        async for event in stream_lines(
            ["wb-missing-bin-xyz"],
            Path("/tmp"),
            os.environ.copy(),
            asyncio.Event(),
            wall_timeout_s=2,
            idle_timeout_s=1,
        ):
            seen.append(event)
        return seen

    events = asyncio.run(_run())
    assert len(events) == 1
    assert events[0].kind == "error"
    assert events[0].exit_code == 127
    assert "wb-missing-bin-xyz" in events[0].text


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
            bad = await client.post(
                "/api/auth/login", json={"username": "manager", "password": "nope"}
            )
            assert bad.status_code == 401
            for _ in range(4):
                await client.post(
                    "/api/auth/login", json={"username": "manager", "password": "nope"}
                )
            locked = await client.post(
                "/api/auth/login", json={"username": "manager", "password": "nope"}
            )
            assert locked.status_code == 429
            assert locked.headers.get("retry-after")
            fixed.advance(301)
            good = await client.post(
                "/api/auth/login",
                json={"username": "manager", "password": "s3cret-pass"},
            )
            assert good.status_code == 200
            token = good.json()["csrf_token"]
            denied = await client.post(
                "/api/sessions", json={"project_id": "x", "runner": "oc-brain"}
            )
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
            assert any(
                turn["role"] == "assistant" and "hello world" in turn["raw_text"]
                for turn in body["turns"]
            )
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
            sent = [
                item for item in detail.json()["comments"] if item["id"] == comment_id
            ][0]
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
            response = await client.post(
                "/api/auth/login", json={"username": "manager", "password": "x"}
            )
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
        async for event in stream_lines(
            argv, Path("/tmp"), os.environ.copy(), cancel, **kwargs
        ):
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
                [
                    "python3",
                    "-c",
                    "print('x' * 200, flush=True); import time; time.sleep(30)",
                ],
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
                [
                    "python3",
                    "-c",
                    "import time; time.sleep(30); print('late', flush=True)",
                ],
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
        grok_runner = grok.GrokBrainRunner(
            agent_file=tmp_path / "agent.md", executable="grok"
        )
        context = base.RunnerContext("s", "name", tmp_path, None, [])

        async def _run():
            oc_events = [
                item
                async for item in oc_runner.stream_turn(
                    "prompt", context, asyncio.Event()
                )
            ]
            grok_events = [
                item
                async for item in grok_runner.stream_turn(
                    "prompt", context, asyncio.Event()
                )
            ]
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
    session_ids = [
        item.cli_session_id for item in grok_events if item.kind == "session"
    ]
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
            yield (
                _wb_ns()
                .load("runners.base")
                .RunnerEvent(kind="done", exit_code=0, text="")
            )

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
            good = await client.post(
                "/api/auth/login",
                json={"username": "manager", "password": "s3cret-pass"},
            )
            token = good.json()["csrf_token"]
            headers = {"X-CSRF-Token": token}
            project_id = (
                allowlist.ProjectAllowlist([project])
                .projects_for_user(["*"])[0]
                .project_id
            )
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
            turn_id = [
                item["id"]
                for item in detail.json()["turns"]
                if item["role"] == "assistant"
            ][0]
            missing = await client.post(
                f"/api/sessions/{session_id}/comments",
                json={
                    "target_type": "text_quote",
                    "comment_text": "x",
                    "block_index": 0,
                },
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
                "/api/auth/login",
                json={"username": "manager", "password": "s3cret-pass"},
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
        [
            RunnerEvent(kind="session", cli_session_id="cli-oc"),
            RunnerEvent(kind="done", exit_code=0, text=""),
        ]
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
                await client.post(
                    "/api/auth/login",
                    json={"username": "manager", "password": "s3cret-pass"},
                )
            ).json()["csrf_token"]
            headers = {"X-CSRF-Token": token}
            project_id = (
                allowlist.ProjectAllowlist([project])
                .projects_for_user(["*"])[0]
                .project_id
            )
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
            assert all(
                item.get("raw_text") != "switch-me" for item in grok.contexts[0].history
            )
            assert all(
                item.get("status") != "streaming" for item in grok.contexts[0].history
            )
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
                await client2.post(
                    "/api/auth/login",
                    json={"username": "manager", "password": "s3cret-pass"},
                )
            ).json()["csrf_token"]
            token3 = (
                await client3.post(
                    "/api/auth/login",
                    json={"username": "manager", "password": "s3cret-pass"},
                )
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


def test_agy_ui_profile_sessions_and_idle_import(tmp_path, monkeypatch):
    """Agy UI profile, migrated titles, idle resume, and the chat shell."""
    builder = _load_builder()
    files = builder.expected_files()
    ui = files[builder.PLUGIN / "agents" / "cognitive-brain-ui.md"].decode("utf-8")
    assert "name: cognitive-brain-ui" in ui.split("---", 2)[1]
    assert "tools: []" in ui
    assert "openui" in ui.lower()
    for rel, digest in PRE_EDIT_SHA256.items():
        raw = (ROOT / rel).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == digest

    allowlist, auth, clock, _, server, RunnerEvent, _ = _wb_modules()
    storage = _wb_ns().load("storage")
    agy = _wb_ns().load("runners.agy_runner")
    base = _wb_ns().load("runners.base")
    assert (
        storage.derive_session_title("> MANAGER REVIEW rename me please")
        == "rename me please"
    )
    long_title = storage.derive_session_title("word " * 40)
    assert long_title.endswith("...")
    assert len(long_title) <= 60

    legacy = tmp_path / "legacy.sqlite"
    import sqlite3

    conn = sqlite3.connect(legacy)
    conn.executescript(
        """
        CREATE TABLE sessions (
            id TEXT PRIMARY KEY,
            username TEXT NOT NULL,
            project_id TEXT NOT NULL,
            runner TEXT NOT NULL,
            title TEXT NOT NULL,
            cli_session_id TEXT,
            created_at_utc TEXT NOT NULL,
            updated_at_utc TEXT NOT NULL,
            updated_epoch_ms INTEGER NOT NULL
        );
        INSERT INTO sessions VALUES (
            'old', 'manager', 'proj', 'oc-brain', 'Kept', NULL, 't', 't', 1
        );
        """
    )
    conn.commit()
    conn.close()
    fixed = clock.FixedClock(1_700_000_000_000)
    migrated = storage.WorkbenchStore(legacy, fixed)
    kept = migrated.get_session("old", "manager")
    assert kept is not None
    assert kept["title"] == "Kept"
    assert kept["title_custom"] == 0
    migrated.close()

    sample = (
        "ID SIZE MODIFIED STATUS TITLE\n"
        "1b76c6d4-82bc-47db-97f6-fb5c6e3db269  1.0 MB  2026-12-15 19:51  idle  "
        "Brain Review Workbench MVP Plan\n"
    )
    parsed = agy.parse_agy_conversations_output(sample)
    assert parsed[0]["title"] == "Brain Review Workbench MVP Plan"
    assert parsed[0]["agent"] == "cognitive-brain"
    live = "0ce5b037-7ad5-4b98-b496-8d7d59caa055"
    assert agy.is_conversation_active(
        live,
        denied_ids={live},
        process_args=[f"/home/mohammad/.local/bin/agy --conversation {live}"],
    )
    idle = "1b76c6d4-82bc-47db-97f6-fb5c6e3db269"
    assert agy.is_conversation_active(idle, denied_ids=set(), process_args=[]) is False

    monkeypatch.setenv("WORKBENCH_AGY_DENY_CONVERSATIONS", live)
    agy.is_conversation_active = lambda cid, denied_ids=None, process_args=None: (
        cid == live
    )
    seen = {}

    async def fake_stream(argv, cwd, env, cancel_event, stdin_bytes=None, **kwargs):
        seen["argv"] = list(argv)
        seen["stdin"] = stdin_bytes
        yield RunnerEvent(kind="chunk", text='{"delta":{"text":"Hi"}}\n')
        yield RunnerEvent(kind="chunk", text='{"type":"result","result":"Hi"}\n')
        yield RunnerEvent(kind="chunk", text="[]\n")
        yield RunnerEvent(kind="done", exit_code=0, text="")

    agy.stream_subprocess_lines = fake_stream
    runner = agy.AgyBrainRunner(executable="agy", ui_agent_available=False)
    context = base.RunnerContext("s", "proj", tmp_path, idle, [], cli_agent=None)

    async def _resume():
        events = []
        async for event in runner.stream_turn("next", context, asyncio.Event()):
            events.append(event)
        return events

    resumed = asyncio.run(_resume())
    assert "cognitive-brain" in seen["argv"]
    assert seen["argv"][seen["argv"].index("--conversation") + 1] == idle
    assert "--print" not in seen["argv"]
    assert seen["argv"][-1] == "--print=next"
    assert seen["stdin"] is None
    assert "".join(event.text for event in resumed if event.kind == "chunk") == "Hi"

    async def _blocked():
        return [
            event
            async for event in runner.stream_turn(
                "nope",
                base.RunnerContext("s", "proj", tmp_path, live, []),
                asyncio.Event(),
            )
        ]

    blocked = asyncio.run(_blocked())
    assert blocked[0].exit_code == 16

    project = tmp_path / "repo"
    project.mkdir()
    users_path = tmp_path / "users.json"
    _write_users(users_path, "s3cret-pass", [str(project)])
    store = storage.WorkbenchStore(tmp_path / "app.sqlite", fixed)

    class _Recording:
        async def stream_turn(self, prompt, context, cancel_event):
            yield RunnerEvent(kind="chunk", text="ok")
            yield RunnerEvent(kind="done", exit_code=0, text="")

    rows = [
        {
            "conversation_id": idle,
            "title": "Brain Review Workbench MVP Plan",
            "updated_at": "2026-12-15 19:51",
            "agent": "cognitive-brain",
            "active": False,
        },
        {
            "conversation_id": live,
            "title": "live pane",
            "updated_at": "2026-12-16 06:33",
            "agent": "cognitive-brain",
            "active": True,
        },
    ]

    async def lister(_executable):
        return list(rows)

    app = server.create_app(
        store,
        auth.UserStore(users_path),
        allowlist.ProjectAllowlist([project]),
        {"oc-brain": _Recording(), "grok-brain": _Recording(), "agy-brain": runner},
        fixed,
        static_dir=STATIC,
        agy_lister=lister,
    )
    server.is_conversation_active = lambda cid, denied_ids=None, process_args=None: (
        cid == live
    )

    async def _http():
        async with _client(app) as client:
            token = (
                await client.post(
                    "/api/auth/login",
                    json={"username": "manager", "password": "s3cret-pass"},
                )
            ).json()["csrf_token"]
            headers = {"X-CSRF-Token": token}
            project_id = (
                allowlist.ProjectAllowlist([project])
                .projects_for_user(["*"])[0]
                .project_id
            )
            listed = await client.get(
                "/api/runners/agy/conversations?q=MVP", headers=headers
            )
            assert listed.status_code == 200
            assert listed.json()["conversations"][0]["conversation_id"] == idle
            created = await client.post(
                "/api/sessions",
                json={"project_id": project_id, "runner": "oc-brain"},
                headers=headers,
            )
            session_id = created.json()["session"]["id"]
            first = await client.post(
                f"/api/sessions/{session_id}/turns",
                json={"prompt": "Plan the agy picker"},
                headers=headers,
            )
            assert first.status_code == 200
            assert "Plan the agy picker" in first.text
            named = store.get_session(session_id, "manager")
            assert named["title"] == "Plan the agy picker"
            assert named["title_custom"] == 0
            second = await client.post(
                f"/api/sessions/{session_id}/turns",
                json={"prompt": "second message should not rename"},
                headers=headers,
            )
            assert second.status_code == 200
            assert (
                store.get_session(session_id, "manager")["title"]
                == "Plan the agy picker"
            )
            renamed = await client.patch(
                f"/api/sessions/{session_id}",
                json={"title": "Custom name"},
                headers=headers,
            )
            assert renamed.status_code == 200
            bad = await client.patch(
                f"/api/sessions/{session_id}",
                json={"title": "x" * 121},
                headers=headers,
            )
            assert bad.status_code == 400
            third = await client.post(
                f"/api/sessions/{session_id}/turns",
                json={"prompt": "still custom"},
                headers=headers,
            )
            assert third.status_code == 200
            assert store.get_session(session_id, "manager")["title"] == "Custom name"
            empty = await client.patch(
                f"/api/sessions/{session_id}",
                json={"title": ""},
                headers=headers,
            )
            assert empty.status_code == 400
            imported = await client.post(
                "/api/sessions/import-agy",
                json={"project_id": project_id, "conversation_id": idle},
                headers=headers,
            )
            assert imported.status_code == 201
            body = imported.json()["session"]
            assert body["runner"] == "agy-brain"
            assert body["cli_agent"] == "cognitive-brain"
            again = await client.post(
                "/api/sessions/import-agy",
                json={"project_id": project_id, "conversation_id": idle},
                headers=headers,
            )
            assert again.status_code == 200
            assert again.json()["session"]["id"] == body["id"]
            active = await client.post(
                "/api/sessions/import-agy",
                json={"project_id": project_id, "conversation_id": live},
                headers=headers,
            )
            assert active.status_code == 409
            unknown = await client.post(
                "/api/sessions/import-agy",
                json={
                    "project_id": project_id,
                    "conversation_id": "abcd1234-idle-only",
                },
                headers=headers,
            )
            assert unknown.status_code == 404
            malformed = await client.post(
                "/api/sessions/import-agy",
                json={"project_id": project_id, "conversation_id": "--flag"},
                headers=headers,
            )
            assert malformed.status_code == 400
            forbidden = await client.post(
                "/api/sessions/import-agy",
                json={"project_id": "nope", "conversation_id": idle},
                headers=headers,
            )
            assert forbidden.status_code == 403
            no_csrf = await client.post(
                "/api/sessions/import-agy",
                json={"project_id": project_id, "conversation_id": idle},
            )
            assert no_csrf.status_code in {401, 403}

    asyncio.run(_http())
    store.close()
    html = (STATIC / "index.html").read_text(encoding="utf-8")
    css = (STATIC / "workbench.css").read_text(encoding="utf-8")
    script = (STATIC / "app.js").read_text(encoding="utf-8")
    for marker in (
        "session-sidebar",
        "turns-container",
        "wb-composer-dock",
        "rename-session-dialog",
        "agy-import-dialog",
        'value="agy-brain"',
    ):
        assert marker in html
    assert "onclick=" not in html and "<script>" not in html and "style=" not in html
    for marker in (
        ".wb-bubble-user",
        ".wb-bubble-assistant",
        ".wb-sidebar",
        ".wb-composer-dock",
    ):
        assert marker in css
    assert ".style." not in script


def _proto_string(field: int, text: str) -> bytes:
    """One length-delimited protobuf field, short enough for a single length byte."""
    raw = text.encode("utf-8")
    assert len(raw) < 128
    return bytes([(field << 3) | 2, len(raw)]) + raw


def test_cli_history_parses_agy_grok_and_opencode(tmp_path):
    """Saved transcripts become bubbles without spawning a CLI."""
    history = _wb_ns().load("cli_history")
    steps = [
        (14, _proto_string(1, "Hello from the manager")),
        (132, _proto_string(1, "tool result that must stay hidden")),
        (15, _proto_string(3, "Hello from the brain")),
    ]
    parsed = history.parse_agy_steps(steps)
    assert [item["role"] for item in parsed["turns"]] == ["user", "assistant"]
    assert parsed["turns"][0]["text"] == "Hello from the manager"
    assert parsed["turns"][1]["text"] == "Hello from the brain"
    grok = history.parse_grok_chat(
        "\n".join(
            [
                json.dumps({"type": "system", "content": "skip me"}),
                json.dumps({"type": "user", "content": "grok question"}),
                json.dumps(
                    {
                        "type": "assistant",
                        "content": [{"type": "text", "text": "grok answer"}],
                    }
                ),
            ]
        )
    )
    assert grok == [
        {"role": "user", "text": "grok question"},
        {"role": "assistant", "text": "grok answer"},
    ]
    session_dir = tmp_path / "cwd" / "sess-12345678"
    session_dir.mkdir(parents=True)
    (session_dir / "chat_history.jsonl").write_text(
        json.dumps({"type": "user", "content": "on disk"}) + "\n", encoding="utf-8"
    )
    (session_dir / "summary.json").write_text(
        json.dumps({"current_model_id": "grok-4.7", "reasoning_effort": "medium"}),
        encoding="utf-8",
    )
    (session_dir / "usage.json").write_text(
        json.dumps(
            {"session": {"inputTokens": 3, "outputTokens": 4, "totalTokens": 7}}
        ),
        encoding="utf-8",
    )
    found = history.find_grok_session_dir(tmp_path, "sess-12345678")
    assert found == session_dir
    loaded = history.read_grok_transcript(found)
    assert loaded["model"] == "grok-4.7"
    assert loaded["variant"] == "medium"
    assert loaded["usage"]["total"] == 7
    assert loaded["context_window"] is None
    exported = history.parse_opencode_export(
        {
            "info": {
                "model": {"id": "muse", "providerID": "opencode-go", "variant": "max"},
                "tokens": {"input": 1, "output": 2, "reasoning": 0},
            },
            "messages": [
                {"type": "user", "text": "oc question"},
                {
                    "type": "assistant",
                    "text": "",
                    "content": [{"type": "text", "text": "oc answer"}],
                },
            ],
        }
    )
    assert exported["model"] == "opencode-go/muse"
    assert exported["variant"] == "max"
    assert exported["turns"][1]["text"] == "oc answer"
    table = history.parse_grok_session_table(
        "01a27a7e-f479-7cf1-a810-759dee4a023b 2026-12-15 2026-12-16 local (no summary)\n"
    )
    assert table[0]["title"] == "Grok session"
    assert table[0]["runner"] == "grok-brain"
    listed = history.parse_opencode_session_list(
        [{"id": "ses_d8603ba05ffe", "title": "Backlog", "updated": "2026-12-16"}]
    )
    assert listed[0]["conversation_id"] == "ses_d8603ba05ffe"
    quota = history.parse_agy_usage(
        {
            "command": {
                "data": {
                    "groups": [
                        {
                            "name": "Gemini",
                            "buckets": [
                                {
                                    "name": "weekly",
                                    "remaining_fraction": 0.36,
                                    "window": "weekly",
                                    "reset_time": "later",
                                }
                            ],
                        }
                    ]
                }
            }
        }
    )
    assert quota[0]["remaining_percent"] == 36
    assert history.allowed_variant("agy-brain", "high")
    assert history.allowed_variant("grok-brain", "")
    assert not history.allowed_variant("grok-brain", "xhigh")
    assert not history.safe_cli_id("../escape")


def test_turn_hub_resume_does_not_cancel():
    """A dropped subscriber keeps the turn flag clear and can rebuild the text."""
    hub = _wb_ns().load("turn_hub").TurnHub()
    session_id = "sess"
    first = hub.subscribe(session_id)
    hub.publish(session_id, {"type": "meta", "turn_id": "t1"})
    hub.publish(session_id, {"type": "chunk", "text": "hel"})
    hub.publish(session_id, {"type": "chunk", "text": "lo"})
    hub.unsubscribe(session_id, first)
    assert not hub.cancel_event(session_id).is_set()
    snap = hub.snapshot(session_id)
    assert snap["text"] == "hello"
    assert snap["status"] == "streaming"
    second = hub.subscribe(session_id)
    assert second.empty()
    hub.publish(session_id, {"type": "done", "turn_id": "t1"})
    assert hub.snapshot(session_id)["status"] == "done"
    hub.request_cancel(session_id)
    assert hub.cancel_event(session_id).is_set()
    hub.clear_turn(session_id)
    assert not hub.cancel_event("other").is_set()


def test_saved_history_and_model_choice_round_trip(tmp_path):
    """Import hydrates bubbles, a disconnect does not cancel, and model applies to one or all."""
    allowlist, auth, clock, _, server, RunnerEvent, _ = _wb_modules()
    project = tmp_path / "repo"
    project.mkdir()
    users_path = tmp_path / "users.json"
    _write_users(users_path, "s3cret-pass", [str(project)])
    fixed = clock.FixedClock(1_700_000_000_000)
    store = _wb_ns().load("storage").WorkbenchStore(tmp_path / "wb.sqlite", fixed)
    allow = allowlist.ProjectAllowlist([project])

    def loader(runner, cli_session_id):
        assert runner == "grok-brain"
        assert cli_session_id == "sess-12345678"
        return {
            "turns": [
                {"role": "user", "text": "old question"},
                {"role": "assistant", "text": "old answer"},
            ],
            "model": "grok-4.7",
            "variant": "medium",
            "usage": {"input": 9, "output": 8, "total": 17},
            "context_window": None,
            "note": "",
        }

    class _SlowRunner:
        name = "oc-brain"

        def __init__(self):
            self.saw_cancel = False
            self.finished = asyncio.Event()

        async def stream_turn(self, prompt, context, cancel_event):
            yield RunnerEvent(kind="chunk", text="partial")
            await asyncio.sleep(0.2)
            self.saw_cancel = cancel_event.is_set()
            yield RunnerEvent(kind="done", exit_code=0)
            self.finished.set()

    runner = _SlowRunner()
    app = server.create_app(
        store,
        auth.UserStore(users_path),
        allow,
        {"oc-brain": runner, "grok-brain": runner, "agy-brain": runner},
        fixed,
        static_dir=STATIC,
        composer_dir=ROOT / "tools" / "prompt-composer",
        history_loader=loader,
    )
    assert any(getattr(route, "path", "") == "/api/ws" for route in app.routes)

    async def _run():
        async with _client(app) as client:
            good = await client.post(
                "/api/auth/login",
                json={"username": "manager", "password": "s3cret-pass"},
            )
            token = good.json()["csrf_token"]
            headers = {"X-CSRF-Token": token}
            project_id = allow.projects_for_user(["*"])[0].project_id
            imported = await client.post(
                "/api/sessions/import-cli",
                json={
                    "project_id": project_id,
                    "runner": "grok-brain",
                    "conversation_id": "sess-12345678",
                    "title": "Saved grok",
                },
                headers=headers,
            )
            assert imported.status_code == 201
            session_id = imported.json()["session"]["id"]
            detail = await client.get(f"/api/sessions/{session_id}")
            body = detail.json()
            assert [turn["raw_text"] for turn in body["turns"]] == [
                "old question",
                "old answer",
            ]
            assert body["session"]["model"] == "grok-4.7"
            assert body["session"]["variant"] == "medium"
            assert body["cli_usage"]["total"] == 17
            assert body["context_window"] is None
            again = await client.get(f"/api/sessions/{session_id}")
            assert len(again.json()["turns"]) == 2
            applied = await client.post(
                "/api/account/model",
                json={
                    "runner": "grok-brain",
                    "session_id": session_id,
                    "model": "grok-4.5",
                    "variant": "high",
                },
                headers=headers,
            )
            assert applied.status_code == 200
            assert applied.json()["session"]["model"] == "grok-4.5"
            bad_model = await client.post(
                "/api/account/model",
                json={
                    "runner": "grok-brain",
                    "session_id": session_id,
                    "model": "has space",
                    "variant": "",
                },
                headers=headers,
            )
            assert bad_model.status_code == 400
            created = await client.post(
                "/api/sessions",
                json={"project_id": project_id, "runner": "oc-brain"},
                headers=headers,
            )
            fresh_id = created.json()["session"]["id"]
            async with client.stream(
                "POST",
                f"/api/sessions/{fresh_id}/turns",
                json={"prompt": "keep going"},
                headers=headers,
            ) as streamed:
                assert streamed.status_code == 200
                async for line in streamed.aiter_lines():
                    if "partial" in line:
                        break
            await asyncio.wait_for(runner.finished.wait(), timeout=2)
            assert runner.saw_cancel is False
            every = await client.post(
                "/api/account/model",
                json={
                    "runner": "oc-brain",
                    "model": "opencode-go/grok-4.7",
                    "variant": "max",
                    "apply_all": True,
                },
                headers=headers,
            )
            assert every.status_code == 200
            assert every.json()["updated"] >= 1
            assert store.get_runner_pref("manager", "oc-brain")["variant"] == "max"

    asyncio.run(_run())
    store.close()


def test_websocket_keeps_one_subscription(tmp_path):
    """A second resume replaces the previous queue. One chunk is delivered once."""
    import anyio
    from starlette.testclient import TestClient

    allowlist, auth, clock, _, server, _, _ = _wb_modules()
    project = tmp_path / "repo"
    project.mkdir()
    users_path = tmp_path / "users.json"
    _write_users(users_path, "s3cret-pass", [str(project)])
    fixed = clock.FixedClock(1_700_000_000_000)
    store = _wb_ns().load("storage").WorkbenchStore(tmp_path / "wb.sqlite", fixed)
    allow = allowlist.ProjectAllowlist([project])
    app = server.create_app(
        store,
        auth.UserStore(users_path),
        allow,
        {"oc-brain": _ScriptedRunner([])},
        fixed,
        static_dir=STATIC,
        composer_dir=ROOT / "tools" / "prompt-composer",
    )

    def take(ws, seconds):
        """Read one websocket text frame, or None when the socket stays quiet."""

        async def _one():
            with anyio.move_on_after(seconds):
                return await ws._send_rx.receive()
            return None

        message = ws.portal.call(_one)
        if message is None:
            return None
        if message["type"] == "websocket.close":
            return {"type": "close"}
        return json.loads(message["text"])

    with TestClient(app) as client:
        good = client.post(
            "/api/auth/login", json={"username": "manager", "password": "s3cret-pass"}
        )
        assert good.status_code == 200
        project_id = allow.projects_for_user(["*"])[0].project_id
        headers = {"X-CSRF-Token": good.json()["csrf_token"]}
        created = []
        for _ in range(2):
            response = client.post(
                "/api/sessions",
                json={"project_id": project_id, "runner": "oc-brain"},
                headers=headers,
            )
            assert response.status_code == 201
            created.append(response.json()["session"]["id"])
        session_a, session_b = created
        hub = app.state.turn_hub
        with client.websocket_connect("/api/ws") as ws:
            ws.send_json({"type": "resume", "session_id": session_a})
            assert ws.receive_json()["type"] == "snapshot"
            ws.send_json({"type": "resume", "session_id": session_a})
            assert ws.receive_json()["type"] == "snapshot"
            assert hub.subscriber_count(session_a) == 1
            hub.publish(session_a, {"type": "chunk", "text": "once"})
            hub.publish(session_a, {"type": "done", "turn_id": "t1"})
            frames = []
            while True:
                item = take(ws, 0.4)
                if item is None:
                    break
                frames.append(item)
            assert [
                item.get("text") for item in frames if item.get("type") == "chunk"
            ] == ["once"]
            assert [
                item.get("type") for item in frames if item.get("type") == "done"
            ] == ["done"]
            ws.send_json({"type": "resume", "session_id": session_b})
            assert ws.receive_json()["type"] == "snapshot"
            assert hub.subscriber_count(session_a) == 0
            assert hub.subscriber_count(session_b) == 1
            hub.publish(session_a, {"type": "chunk", "text": "from-a"})
            quiet = take(ws, 0.3)
            assert quiet is None or quiet.get("type") != "chunk"
    store.close()


def test_agy_parser_extracts_real_stream_json_shape():
    """Real agy stream-json uses event, step_update.text_delta, and result.response."""
    agy = _wb_ns().load("runners.agy_runner")
    parser = agy.AgyEventParser()
    cid = "2ba57591-1cf2-43bd-a355-957b2a863074"
    objs = [
        {"event": "init", "conversation_id": cid, "init": {"cwd": "/tmp"}},
        {
            "event": "step_update",
            "step_update": {
                "conversation_id": cid,
                "state": "ACTIVE",
                "text_delta": "pong",
            },
        },
        {
            "event": "step_update",
            "step_update": {"state": "DONE", "text_delta": "\n"},
        },
        {
            "event": "result",
            "result": {
                "conversation_id": cid,
                "status": "SUCCESS",
                "response": "pong\n",
            },
        },
    ]
    events = []
    for obj in objs:
        events.extend(agy.parse_agy_line(json.dumps(obj), parser))
    assert any(
        event.kind == "session" and event.cli_session_id == cid for event in events
    )
    assert "".join(event.text for event in events if event.kind == "chunk") == "pong\n"


def test_agy_stream_turn_attaches_prompt_to_print_flag(tmp_path, monkeypatch):
    """The prompt rides --print=<prompt>; stdin stays unused."""
    agy = _wb_ns().load("runners.agy_runner")
    base = _wb_ns().load("runners.base")
    seen = {}

    async def fake_stream(argv, cwd, env, cancel_event, stdin_bytes=None, **kwargs):
        """Capture argv and emit one real-shape text delta."""
        seen["argv"] = list(argv)
        seen["stdin"] = stdin_bytes
        line = {"event": "step_update", "step_update": {"text_delta": "pong"}}
        yield base.RunnerEvent(kind="chunk", text=json.dumps(line) + "\n")
        yield base.RunnerEvent(kind="done", exit_code=0, text="")

    monkeypatch.setattr(agy, "stream_subprocess_lines", fake_stream)
    runner = agy.AgyBrainRunner(executable="agy", ui_agent_available=False)
    context = base.RunnerContext("s", "proj", tmp_path, None, [])

    async def _run():
        """Collect one fake agy turn."""
        return [
            event
            async for event in runner.stream_turn("next", context, asyncio.Event())
        ]

    events = asyncio.run(_run())
    argv = seen["argv"]
    assert "--print" not in argv
    assert argv[-1] == "--print=next"
    assert argv.index("--output-format") < argv.index("--print=next")
    assert seen["stdin"] is None
    assert "".join(event.text for event in events if event.kind == "chunk") == "pong"


def test_agy_stream_turn_rejects_oversized_argv_prompt(tmp_path, monkeypatch):
    """A prompt over the argv ceiling errors before any spawn."""
    agy = _wb_ns().load("runners.agy_runner")
    base = _wb_ns().load("runners.base")
    called = []

    async def fake_stream(argv, cwd, env, cancel_event, stdin_bytes=None, **kwargs):
        """Record spawns so the guard can be proven to fire first."""
        called.append(list(argv))
        yield base.RunnerEvent(kind="done", exit_code=0, text="")

    monkeypatch.setattr(agy, "stream_subprocess_lines", fake_stream)
    runner = agy.AgyBrainRunner(executable="agy", ui_agent_available=False)
    context = base.RunnerContext("s", "proj", tmp_path, None, [])

    async def _run():
        """Collect the oversized-prompt turn."""
        return [
            event
            async for event in runner.stream_turn(
                "x" * 100_001, context, asyncio.Event()
            )
        ]

    events = asyncio.run(_run())
    assert called == []
    assert len(events) == 1
    assert events[0].kind == "error"
    assert events[0].exit_code == 22


def _wb_test_app(tmp_path, runner_events):
    """Build a sync-client app with a scripted runner."""
    allowlist, auth, clock, _, server, RunnerEvent, _ = _wb_modules()
    project = tmp_path / "repo"
    project.mkdir(exist_ok=True)
    users_path = tmp_path / "users.json"
    _write_users(users_path, "s3cret-pass", [str(project)])
    fixed = clock.FixedClock(1_700_000_000_000)
    store = _wb_ns().load("storage").WorkbenchStore(tmp_path / "wb.sqlite", fixed)
    allow = allowlist.ProjectAllowlist([project])
    runner = _ScriptedRunner(
        [RunnerEvent(kind=kind, **fields) for kind, fields in runner_events]
    )
    app = server.create_app(
        store,
        auth.UserStore(users_path),
        allow,
        {"oc-brain": runner},
        fixed,
        static_dir=STATIC,
        composer_dir=ROOT / "tools" / "prompt-composer",
    )
    return app, allow, store


def test_https_responses_carry_hsts(tmp_path):
    """Direct HTTPS and HTTPS-first proxy chains get HSTS; HTTP-first chains do not."""
    from starlette.testclient import TestClient

    app, _allow, store = _wb_test_app(tmp_path, [])
    with TestClient(app) as client:
        for proto in ("https", "HTTPS", "https, http", "https, https"):
            res = client.get("/", headers={"x-forwarded-proto": proto})
            assert res.status_code == 200
            assert res.headers.get("strict-transport-security", "").startswith(
                "max-age="
            )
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
    with TestClient(app, base_url="https://testserver") as direct_https:
        direct = direct_https.get("/")
        assert direct.status_code == 200
        assert direct.headers.get("strict-transport-security", "").startswith(
            "max-age="
        )
    store.close()


def test_turn_finish_log_counts_characters_and_chunks(tmp_path, monkeypatch):
    """turn_finish records true character and chunk counts."""
    from starlette.testclient import TestClient

    monkeypatch.setenv("WORKBENCH_LOG", str(tmp_path / "wb.log"))
    app, allow, store = _wb_test_app(
        tmp_path,
        [
            ("chunk", {"text": "hello "}),
            ("chunk", {"text": "world"}),
            ("done", {"exit_code": 0}),
        ],
    )
    with TestClient(app) as client:
        good = client.post(
            "/api/auth/login", json={"username": "manager", "password": "s3cret-pass"}
        )
        assert good.status_code == 200
        headers = {"X-CSRF-Token": good.json()["csrf_token"]}
        project_id = allow.projects_for_user(["*"])[0].project_id
        created = client.post(
            "/api/sessions",
            json={"project_id": project_id, "runner": "oc-brain"},
            headers=headers,
        )
        assert created.status_code == 201
        session_id = created.json()["session"]["id"]
        streamed = client.post(
            f"/api/sessions/{session_id}/turns",
            json={"prompt": "hi"},
            headers=headers,
        )
        assert streamed.status_code == 200
    store.close()
    entries = [
        json.loads(line)
        for line in (tmp_path / "wb.log").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    finish = [entry for entry in entries if entry.get("event") == "turn_finish"]
    assert finish
    assert finish[-1]["chars"] == 11
    assert finish[-1]["chunks"] == 2


def test_uvicorn_websocket_transport_available():
    """Uvicorn ws='auto' resolves a real protocol class backed by wsproto."""
    import importlib

    import uvicorn

    importlib.import_module("uvicorn.protocols.websockets.wsproto_impl")
    config = uvicorn.Config(app=lambda *args: None, ws="auto")
    config.load()
    assert config.ws_protocol_class is not None, (
        "no uvicorn websocket implementation resolved; install wsproto"
    )


def test_agy_parser_nested_ids_result_only_and_whitespace_dedup():
    """Nested ids survive empty top-level fields, empty deltas do not pollute, and whitespace-variant results dedup."""
    agy = _wb_ns().load("runners.agy_runner")
    cid = "2ba57591-1cf2-43bd-a355-957b2a863074"

    # Nested-only conversation_id with empty top-level sessionId and empty earlier nested id.
    parser_nested = agy.AgyEventParser()
    nested_events = agy.parse_agy_line(
        json.dumps(
            {
                "event": "result",
                "sessionId": "",
                "step_update": {"conversation_id": "", "text_delta": ""},
                "result": {
                    "conversation_id": cid,
                    "status": "SUCCESS",
                    "response": "only-result",
                },
            }
        ),
        parser_nested,
    )
    assert any(
        ev.kind == "session" and ev.cli_session_id == cid for ev in nested_events
    )
    assert [ev.text for ev in nested_events if ev.kind == "chunk"] == ["only-result"]

    # Empty step_update.text_delta emits zero chunks and does not block fallback text.
    parser_empty = agy.AgyEventParser()
    empty_events = agy.parse_agy_line(
        json.dumps(
            {
                "event": "step_update",
                "step_update": {"state": "DONE", "text_delta": ""},
            }
        ),
        parser_empty,
    )
    assert [ev for ev in empty_events if ev.kind == "chunk"] == []

    # Whitespace difference between streamed deltas and result.response does not duplicate text.
    for delta_text, result_text in (("pong", "pong\n"), ("pong\n", "pong")):
        parser_dup = agy.AgyEventParser()
        evs = []
        evs.extend(
            agy.parse_agy_line(
                json.dumps(
                    {
                        "event": "step_update",
                        "step_update": {"state": "ACTIVE", "text_delta": delta_text},
                    }
                ),
                parser_dup,
            )
        )
        evs.extend(
            agy.parse_agy_line(
                json.dumps(
                    {
                        "event": "result",
                        "result": {"status": "SUCCESS", "response": result_text},
                    }
                ),
                parser_dup,
            )
        )
        assert "".join(ev.text for ev in evs if ev.kind == "chunk") == delta_text


def test_agy_stream_turn_argv_boundaries_and_nul_rejection(tmp_path, monkeypatch):
    """Exact 100_000-byte and flag-like prompts pass; NUL bytes and UTF-8 byte overflows fail before spawn; history rebuilds stay capped at 32_000 chars."""
    agy = _wb_ns().load("runners.agy_runner")
    base = _wb_ns().load("runners.base")
    spawned = []

    async def fake_stream(argv, cwd, env, cancel_event, stdin_bytes=None, **kwargs):
        """Record argv and emit a clean done event."""
        spawned.append(list(argv))
        yield base.RunnerEvent(kind="done", exit_code=0, text="")

    monkeypatch.setattr(agy, "stream_subprocess_lines", fake_stream)
    runner = agy.AgyBrainRunner(executable="agy", ui_agent_available=False)

    async def _collect(prompt_text, history=None):
        """Run one turn and return collected RunnerEvent instances."""
        ctx = base.RunnerContext("s", "proj", tmp_path, None, history or [])
        return [
            ev async for ev in runner.stream_turn(prompt_text, ctx, asyncio.Event())
        ]

    # NUL byte rejected before spawn.
    nul_events = asyncio.run(_collect("hi\x00there"))
    assert spawned == []
    assert len(nul_events) == 1
    assert nul_events[0].kind == "error" and nul_events[0].exit_code == 22

    # Multi-byte UTF-8: 50,001 chars == 100,002 bytes > 100,000 byte limit.
    utf8_events = asyncio.run(_collect("آ" * 50_001))
    assert spawned == []
    assert len(utf8_events) == 1
    assert utf8_events[0].kind == "error" and utf8_events[0].exit_code == 22

    # History + prompt: build_bounded_transcript_prompt caps the rebuilt
    # payload at its last 32_000 chars, so this spawns truncated, never oversized.
    hist_events = asyncio.run(
        _collect(
            "p" * 99_950,
            history=[{"role": "user", "raw_text": "prior context " * 10}],
        )
    )
    assert len(spawned) == 1
    assert spawned[-1][-1] == "--print=" + ("p" * 32_000)
    assert hist_events[-1].kind == "done"
    spawned.clear()

    # Exact 100,000-byte boundary succeeds.
    exact_events = asyncio.run(_collect("x" * 100_000))
    assert len(spawned) == 1
    assert spawned[-1][-1] == "--print=" + ("x" * 100_000)
    assert exact_events[-1].kind == "done"

    # Flag-like prompt remains bound to --print=<prompt>.
    flag_events = asyncio.run(_collect("--help"))
    assert len(spawned) == 2
    assert spawned[-1][-1] == "--print=--help"
    assert flag_events[-1].kind == "done"
