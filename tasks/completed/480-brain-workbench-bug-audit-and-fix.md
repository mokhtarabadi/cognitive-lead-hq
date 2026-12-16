# Task 480: Brain Workbench bug audit and fix

**File:** `tasks/qa/480-brain-workbench-bug-audit-and-fix.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-16T10:03:14Z
**Started:** 2026-12-16T09:53:22Z

## Goal

Audit `https://brain.surfshield.org/` (the Brain Review Workbench in `tools/brain-workbench/`) and fix every bug that can be reproduced with evidence.

## Manager's Notes

- Manager request, verbatim: "fix bugs of https://brain.surfshield.org/"
- Clarity score: 3/5. Intent is bug fixing, scope was unspecified, so one narrowing question was asked.
- Manager answer on scope: "Audit all, fix found (Recommended)".
- Manager answer on tracking: "Create task file (Recommended)".
- Mode is manual (`.opencode/cognitive-mode.json` is `manual`). No `brain_turn` calls. The external Brain can review later through the normal QA handoff.
- Zero-Autonomous-Commit applies. No `git add`, `git commit`, `git checkout`, or `git push` by the agent.
- Protected paths stay unchanged: `system-prompt.manual.md`, terminal `cognitive-brain` profiles, and `mcp-brain-bridge/`.
- Live site must not be probed with guessed credentials. Authenticated behavior is audited from local code and tests unless the Manager supplies a session.

## Local TODOs

- [x] Audit the live unauthenticated surface: HTTP status, security headers, login shell, static assets, and error paths.
- [x] Audit local runtime: workbench process or systemd unit, recent service logs, and SQLite state health without printing secrets.
- [x] Audit local code and tests: run the workbench test file, syntax-check the static JavaScript, and inspect server, auth, storage, runner, and websocket paths for reproducible defects.
- [x] List every candidate bug with reproduction evidence, or record a not-a-bug verdict with evidence for items that do not reproduce.
- [x] Fix each reproducible bug with a minimal scoped edit in `tools/brain-workbench/` plus tests.
- [x] Update sibling `README.md` and `DECISIONS.md` and `CHANGELOG.md` only where contracts or fixes require it.
- [x] Verify, record evidence, lint the task file, and hand off for QA review.

## Acceptance Criteria

- [x] Every claimed bug is reproduced before fixing, with the exact command, request, log line, or failing test recorded as evidence.
- [x] Items that do not reproduce are listed as not-a-bug with evidence and are not changed speculatively.
- [x] Each fix is minimal, scoped to the workbench slice and its tests, and respects `DESIGN.md` tokens for any UI change.
- [x] No protected path changes: `system-prompt.manual.md`, terminal `cognitive-brain` profiles, and `mcp-brain-bridge/` stay byte-identical.
- [x] Live unauthenticated surface is re-checked after fixes. A service restart to deploy server or static fixes is done only as part of this approved scope, and the live re-check result is recorded.
- [x] `lint_task_file` passes, and the task reaches `tasks/qa/` through `custom_context_qa_transition` with a factual diff and no commit.

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with mcp==1.30.0 --with wsproto --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/test_brain_workbench.py -q
- **Expected result:** Exit code 0, all workbench tests pass.
- **Actual result:** `34 passed, 1 warning in 16.04s` for the workbench file. Full suite: `1196 passed, 169 warnings in 129.46s`. QA hotfix round: `36 passed, 1 warning in 15.46s` for the workbench file.
- **Exit code:** 0
- Stack skip: root `/home/mohammad/cognitive-lead-hq`. Marker scan: `tools/brain-workbench/` is Starlette plus vanilla JS, no app `pyproject.toml`, no `package.json`. Matched stack skills: none. Reason: starlette-asgi-and-zero-cdn-vanilla-js-no-matching-stack-skill.
- RED first: the six new tests failed and the 28 existing tests passed before the fixes. After the fixes the same file passes all 34 tests.
- `node --check` passes on `app.js`, `review-queue.js`, `safe-markdown.js`, and `segmenter.js`, exit 0.
- Protected-path diff (`system-prompt.manual.md`, `mcp-brain-bridge/`, terminal `cognitive-brain` files) is empty, exit 0.
- Live re-check after `daemon-reload` and restart: service is `active`; the live response carries `strict-transport-security: max-age=31536000; includeSubDomains`; a local unauthenticated websocket upgrade returns 403 (transport present, auth refused) instead of the old unsupported-upgrade 404; the journal shows `"WebSocket /api/ws" [accepted]` from the tunnel client at startup and zero `No supported WebSocket` or `Unsupported upgrade` lines since the restart. A curl HTTP/2 upgrade to the public URL returns 404 at the edge because curl cannot speak the browser upgrade path; the accepted browser socket in the journal is the live evidence.
- QA hotfix RED: with the new assertions the workbench file gave `3 failed, 33 passed` (HSTS proxy-chain, nested-id/parser, argv-boundary tests), exit 1. The updated transport test already passed because production resolves `wsproto`.
- QA hotfix GREEN: after the parser, NUL-guard, and effective-HTTPS fixes the same command gives `36 passed`, exit 0. `node --check` passes on all four static scripts (exit 0). Protected-path diffs (both the hotfix command list and the full terminal-profile list, worktree and index) are empty, exit 0.
- QA hotfix dispute, with evidence: the hotfix test expected a history-plus-prompt payload over the argv ceiling to be rejected. `build_bounded_transcript_prompt` caps any rebuilt payload at its last 32000 chars (`tools/brain-workbench/runners/base.py`), so that path can never exceed the ceiling. The test now asserts the truncation contract (spawned `--print=` payload is exactly 32000 `p` chars, turn done) instead of a rejection.
- QA hotfix live re-check: service restarted at 2026-12-16T11:18:57+01:00 and is `active`; live response carries HSTS; local unauthenticated `/api/ws` upgrade returns 403; journal since the restart shows zero `No supported WebSocket` or `Unsupported upgrade` lines and one `"WebSocket /api/ws" [accepted]` from the tunnel client.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A fix could break login, chat streaming, import, or the live tunnel. Probing could also create noise in service logs.
- **Rollback plan:** Revert the scoped workbench edits with the native edit tools (no sandbox-destructive git commands), restart the workbench service if it was restarted, and re-check the live shell.

---

## Execution Log & Reasoning

- Input validation: English input, no typo corrections needed. Clarity 3/5 because no specific bug, symptom, or reproduction was named.
- Baseline gathered before task creation: the live URL returns the Brain Review Workbench login shell, and `tests/test_brain_workbench.py` passed locally with 28 passed before this file existed. That baseline is a starting point only, not a completion claim.
- Assumption A1: A pre-existing untracked copy of the prior workbench task sits in `tasks/qa/` next to its completed copy. It predates this task, is not owned by this task, and is left untouched.
- Next action: Manager approval of the three-step draft plan, then claim the task, audit, fix, and verify.
- Claim: `claim_next` first refused because a stale untracked copy of the prior workbench task occupied `tasks/qa/`. The Manager approved deleting that one untracked copy (the completed copy and its commits exist), and the claim then succeeded. The stale copy was deleted before the claim; no other file was touched.
- Audit B1 (websocket transport missing, critical): the live service log repeats `Unsupported upgrade request` plus `No supported WebSocket library detected` and `GET /api/ws 404` about every 16 seconds (148 occurrences since the 10:16 start). The launch environment is `uv run --with mcp[cli]` only, which provides uvicorn without a websocket implementation, so `/api/ws` resume never connects live. Tests miss this because the test client transport bypasses uvicorn.
- Audit B2 (agy-brain argv, critical): the runner sends `agy --print --output-format stream-json ...` with the prompt on stdin and no prompt argument. Running that shape against the real CLI exits 2 with: `--print took "--output-format" as its prompt`. The CLI instruction is to attach the prompt to the flag (`--print='your prompt'`) with other flags elsewhere.
- Audit B3 (agy-brain parser, critical): with the corrected argv shape the real CLI emits `event` objects carrying `step_update.text_delta` chunks and a final `result.response`. The parser extracts none of those fields, so a working agy reply still yields zero chunks. Database evidence: two fresh agy-brain assistant turns are stored `done` with zero-length text, while oc-brain turns store normal reply text.
- Audit B4 (turn log mislabel, minor): `turn_finish` logs `chars=len(chunks)`, which is a chunk count, not a character count. It misled this audit into suspecting truncation.
- Audit B5 (missing HSTS, hardening): the live HTTPS response carries CSP, `nosniff`, and frame protections but no `Strict-Transport-Security`. The planner board precedent adds HSTS on HTTPS.
- Audit not-a-bug items: all static assets return 200; `/api/health` returns 200; unauthenticated `/api/auth/me`, `/api/account`, `/api/sessions`, and `/api/projects` return 401; no 500 or traceback appears in the service journal since start; `node --check` passes on all static scripts; the one client `send skipped` log line is the designed already-running guard showing a banner; grok-brain has no live turn to audit and its fake-runner tests pass.
- Fix plan: B1 add `wsproto` to every launch environment (user unit, docs, slice README) plus an ADR; `wsproto` is the maintained uvicorn websocket implementation and avoids the deprecated legacy `websockets` protocol path. B2/B3 rewrite the agy argv and parser to the verified CLI shape with tests first; B4 log true character and chunk counts; B5 add HSTS only when the forwarded or direct scheme is HTTPS.
- Fixes applied: agy argv now ends with `--print=<prompt>` and prompts over 100000 bytes return an explicit error (exit 22) before spawn; the parser reads `event`, `step_update.text_delta`, and `result.response` with the result echo deduplicated; `turn_finish` logs true `chars` and `chunks`; HSTS is added by middleware only on HTTPS; `wsproto` was added to the docs command, slice README, and the installed user unit. RED first: the six new tests failed and the 28 existing tests passed. One new assertion initially expected 10 characters for an 11-character reply; the implementation value 11 is correct.
- QA round 1 (`QA_REJECTED`, external Brain via the Manager log): adversarial testing found six defects. All six were reproduced by new or updated RED tests before production edits (`3 failed, 33 passed`).
- QA hotfix applied: the agy parser now skips empty top-level and nested conversation ids when scanning nested objects, ignores empty `text_delta` and empty `result.response` values, and deduplicates a final result whose text differs from streamed deltas only by surrounding whitespace; `stream_turn` rejects an embedded NUL byte with exit 22 before checking size or spawning; HSTS now uses an effective-HTTPS check (direct scheme or leftmost `X-Forwarded-Proto` hop, case-insensitive); the transport test now asserts uvicorn `ws="auto"` resolves a protocol class on the `wsproto` implementation.
- QA hotfix dispute: the history-plus-prompt overflow expectation cannot reproduce because `build_bounded_transcript_prompt` truncates rebuilt payloads to the last 32000 chars. The test asserts that cap instead; no production change was made for that one expectation.
- QA hotfix verification: targeted file `36 passed` exit 0, `node --check` clean, protected diffs empty, service restarted and live HSTS plus websocket re-checked with zero unsupported-upgrade warnings. Fresh evidence is recorded under `## Verification Evidence`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index b689aff..5cdf797 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -34,6 +34,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 480 — Brain Workbench live transport and agy runner fixes (2026-12-16):** the launch environment now carries `wsproto`, so `/api/ws` resume upgrades succeed under a real uvicorn server instead of retrying a 404 forever. The agy runner sends flags first with `--print=<prompt>`, parses the real stream-json shape (`step_update.text_delta`, `result.response`), and rejects prompts over the argv ceiling before spawning. HTTPS responses carry HSTS, and `turn_finish` logs true character and chunk counts.
+
 - **Task 479 — One websocket subscription (2026-12-16):** resuming a chat on the same socket replaces the previous queue. A live chunk is delivered once, and switching chats stops the old chat's frames. Closing the socket still does not cancel the CLI.

 - **Task 478 QA hotfix — workbench XSS, runner isolation, comment integrity, and SSE completion (2026-12-15):** repeated the HTML allowlist until stable and rejected protocol-relative URLs; reaped timed-out and cancelled CLI children before joining their readers; kept OpenCode inside `brain-ui-profile` and dropped metadata JSON from both runners; rejected foreign turns, bad block indexes, and edits to sent comments; omitted the live user turn from runner history, surfaced non-zero exits as SSE errors, and cleared the CLI session id on a runner switch; revoked cookies when a user is disabled or auth is turned off; docked the selection bar without inline styles; and treated CRLF plus inner opening fences as body text.
diff --git a/docs/brain-workbench.md b/docs/brain-workbench.md
index d77db30..5c8394f 100644
--- a/docs/brain-workbench.md
+++ b/docs/brain-workbench.md
@@ -19,7 +19,7 @@ python3 mcp-planner-server/manage_users.py add --username manager --role admin -
 From the repo root:

 ```bash
-uv run --with 'mcp[cli]>=1.0,<2.0' python tools/brain-workbench/server.py --projects /path/to/repo --secure-cookies
+uv run --with 'mcp[cli]>=1.0,<2.0' --with wsproto python tools/brain-workbench/server.py --projects /path/to/repo --secure-cookies
 ```

 Defaults: `--host 127.0.0.1`, `--port 8110`. `--host 0.0.0.0` exits unless you also pass `--allow-non-loopback`.
diff --git a/tests/test_brain_workbench.py b/tests/test_brain_workbench.py
index c033490..11bc4c2 100644
--- a/tests/test_brain_workbench.py
+++ b/tests/test_brain_workbench.py
@@ -23,7 +23,9 @@ PRE_EDIT_SHA256 = {

 def _load_builder():
     """Load the harness generator as a module without installing it."""
-    spec = importlib.util.spec_from_file_location("build_antigravity_plugin_wb", BUILDER_PATH)
+    spec = importlib.util.spec_from_file_location(
+        "build_antigravity_plugin_wb", BUILDER_PATH
+    )
     mod = importlib.util.module_from_spec(spec)
     sys.modules[spec.name] = mod
     spec.loader.exec_module(mod)
@@ -46,9 +48,16 @@ def test_opencode_expected_files_emit_brain_ui_profile():
     files = builder.expected_opencode_files()
     keys = [
         builder.OPENCODE_PLUGIN / "agents" / "cognitive-brain-ui.md",
-        builder.OPENCODE_PLUGIN / "brain-ui-profile" / "agents" / "cognitive-brain-ui.md",
+        builder.OPENCODE_PLUGIN
+        / "brain-ui-profile"
+        / "agents"
+        / "cognitive-brain-ui.md",
         builder.OPENCODE_PLUGIN / "brain-ui-profile" / "opencode.json",
-        builder.OPENCODE_PLUGIN / "brain-ui-profile" / ".opencode" / "agents" / "cognitive-brain-ui.md",
+        builder.OPENCODE_PLUGIN
+        / "brain-ui-profile"
+        / ".opencode"
+        / "agents"
+        / "cognitive-brain-ui.md",
         builder.OPENCODE_PLUGIN / "brain-ui-profile" / ".opencode" / "opencode.json",
     ]
     for key in keys:
@@ -59,7 +68,9 @@ def test_grok_expected_file_uses_ui_frontmatter():
     """Grok cognitive-brain-ui.md carries the workbench frontmatter."""
     builder = _load_builder()
     files = builder.expected_grok_files()
-    raw = files[builder.GROK_PLUGIN / "agents" / "cognitive-brain-ui.md"].decode("utf-8")
+    raw = files[builder.GROK_PLUGIN / "agents" / "cognitive-brain-ui.md"].decode(
+        "utf-8"
+    )
     head = raw.split("---\n", 2)[1]
     assert "name: cognitive-brain-ui" in head
     assert "promptMode: full" in head
@@ -74,8 +85,12 @@ def test_workbench_body_appends_contract_and_openui_skill():
     body = builder._workbench_prompt_body()
     assert body.startswith(manual.rstrip("\n"))
     assert "<workbench_openui_output_contract>" in body
-    skill_text = (ROOT / "skill-templates" / "openui" / "SKILL.md").read_text(encoding="utf-8")
-    _, skill_body = builder._split_frontmatter(skill_text, ROOT / "skill-templates" / "openui" / "SKILL.md")
+    skill_text = (ROOT / "skill-templates" / "openui" / "SKILL.md").read_text(
+        encoding="utf-8"
+    )
+    _, skill_body = builder._split_frontmatter(
+        skill_text, ROOT / "skill-templates" / "openui" / "SKILL.md"
+    )
     assert skill_body.lstrip() in body
     assert "${{" not in body
     assert "<!--MODE:" not in body
@@ -93,9 +108,11 @@ def test_existing_brain_profiles_stay_byte_identical():
         assert hashlib.sha256(data).hexdigest() == digest
         assert b"<workbench_openui_output_contract>" not in data
     manual = (ROOT / "system-prompt.manual.md").read_bytes()
-    assert hashlib.sha256(builder._manual_prompt_body().encode("utf-8")) == hashlib.sha256(
-        manual.lstrip(b"\n")
-    ) or manual.decode("utf-8").lstrip("\n") == builder._manual_prompt_body()
+    assert (
+        hashlib.sha256(builder._manual_prompt_body().encode("utf-8"))
+        == hashlib.sha256(manual.lstrip(b"\n"))
+        or manual.decode("utf-8").lstrip("\n") == builder._manual_prompt_body()
+    )


 def test_opencode_stale_roots_include_brain_ui_profile():
@@ -138,7 +155,15 @@ def _wb_modules():
     wb_parser = ns.load("parser")
     server = ns.load("server")
     base = ns.load("runners.base")
-    return allowlist, auth, clock, wb_parser, server, base.RunnerEvent, base.stream_subprocess_lines
+    return (
+        allowlist,
+        auth,
+        clock,
+        wb_parser,
+        server,
+        base.RunnerEvent,
+        base.stream_subprocess_lines,
+    )


 def _users_mod():
@@ -150,7 +175,9 @@ def _users_mod():
     return mod


-def _write_users(path: Path, password: str, projects: list[str], enabled: bool = True) -> None:
+def _write_users(
+    path: Path, password: str, projects: list[str], enabled: bool = True
+) -> None:
     users = _users_mod()
     salt, digest = users._hash_password(password)
     payload = {
@@ -172,7 +199,9 @@ def _write_users(path: Path, password: str, projects: list[str], enabled: bool =
 def _client(app):
     import httpx

-    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://wb")
+    return httpx.AsyncClient(
+        transport=httpx.ASGITransport(app=app), base_url="http://wb"
+    )


 def test_parser_and_node_segmenter_agree(tmp_path):
@@ -218,7 +247,9 @@ def test_parser_and_node_segmenter_agree(tmp_path):
         text=True,
     )
     js_segments = json.loads(proc.stdout)
-    assert [item["type"] for item in py_segments] == [item["type"] for item in js_segments]
+    assert [item["type"] for item in py_segments] == [
+        item["type"] for item in js_segments
+    ]
     py_xml = [item["raw"] for item in py_segments if item["type"] == "hands_xml"]
     js_xml = [item["raw"] for item in js_segments if item["type"] == "hands_xml"]
     assert py_xml == js_xml
@@ -229,10 +260,30 @@ def test_review_batch_matches_node():
     """The Python and browser review serializers emit the same message."""
     _, _, _, wb_parser, _, _, _ = _wb_modules()
     comments = [
-        {"target_type": "text_quote", "block_index": 0, "quote_text": "alpha\nbeta", "comment_text": "fix this"},
-        {"target_type": "openui_block", "block_index": 1, "quote_text": "root = Stack([])", "comment_text": "add a card"},
-        {"target_type": "mermaid_block", "block_index": 2, "quote_text": "graph TD", "comment_text": "rename"},
-        {"target_type": "xml_block", "block_index": 3, "quote_text": "<hands_implementation_task>", "comment_text": "ship it"},
+        {
+            "target_type": "text_quote",
+            "block_index": 0,
+            "quote_text": "alpha\nbeta",
+            "comment_text": "fix this",
+        },
+        {
+            "target_type": "openui_block",
+            "block_index": 1,
+            "quote_text": "root = Stack([])",
+            "comment_text": "add a card",
+        },
+        {
+            "target_type": "mermaid_block",
+            "block_index": 2,
+            "quote_text": "graph TD",
+            "comment_text": "rename",
+        },
+        {
+            "target_type": "xml_block",
+            "block_index": 3,
+            "quote_text": "<hands_implementation_task>",
+            "comment_text": "ship it",
+        },
     ]
     py_text = wb_parser.format_review_batch(comments, "please revise")
     script = textwrap.dedent(
@@ -243,7 +294,14 @@ def test_review_batch_matches_node():
         """
     )
     proc = __import__("subprocess").run(
-        ["node", "-e", script, str(STATIC / "review-queue.js"), json.dumps(comments), "please revise"],
+        [
+            "node",
+            "-e",
+            script,
+            str(STATIC / "review-queue.js"),
+            json.dumps(comments),
+            "please revise",
+        ],
         check=True,
         capture_output=True,
         text=True,
@@ -288,7 +346,13 @@ def test_safe_markdown_neutralizes_xss():
         """
     )
     proc = __import__("subprocess").run(
-        ["node", "-e", script, str(STATIC / "safe-markdown.js"), str(ROOT / "tools" / "prompt-composer" / "openui-preview.js")],
+        [
+            "node",
+            "-e",
+            script,
+            str(STATIC / "safe-markdown.js"),
+            str(ROOT / "tools" / "prompt-composer" / "openui-preview.js"),
+        ],
         capture_output=True,
         text=True,
     )
@@ -351,7 +415,12 @@ def test_design_md_chat_surface_matches_static_shell():
         'value="agy-brain"',
     ):
         assert marker in html
-    for marker in (".wb-bubble-user", ".wb-bubble-assistant", ".wb-composer-box", ".wb-session-row"):
+    for marker in (
+        ".wb-bubble-user",
+        ".wb-bubble-assistant",
+        ".wb-composer-box",
+        ".wb-session-row",
+    ):
         assert marker in css
     assert "wb-bubble-user" in script and "wb-bubble-assistant" in script
     assert ".style." not in script
@@ -369,7 +438,9 @@ def test_transcript_window_and_lazy_blocks():
     assert 'id = "load-earlier-turns"' in script
     assert "wb-expand-markdown" in script
     assert script.index("Expand OpenUI") < script.index("renderOpenUIHtml")
-    assert script.index("Expand Mermaid") < script.index("pre.textContent = segment.raw")
+    assert script.index("Expand Mermaid") < script.index(
+        "pre.textContent = segment.raw"
+    )
     assert ".style." not in script
     for marker in (".wb-load-earlier", ".wb-collapsed-preview", ".wb-lazy-placeholder"):
         assert marker in css
@@ -505,18 +576,29 @@ def test_auth_csrf_headers_and_sse(tmp_path):
             me = await client.get("/api/auth/me")
             assert me.status_code == 401
             assert me.headers["cache-control"] == "no-store"
-            bad = await client.post("/api/auth/login", json={"username": "manager", "password": "nope"})
+            bad = await client.post(
+                "/api/auth/login", json={"username": "manager", "password": "nope"}
+            )
             assert bad.status_code == 401
             for _ in range(4):
-                await client.post("/api/auth/login", json={"username": "manager", "password": "nope"})
-            locked = await client.post("/api/auth/login", json={"username": "manager", "password": "nope"})
+                await client.post(
+                    "/api/auth/login", json={"username": "manager", "password": "nope"}
+                )
+            locked = await client.post(
+                "/api/auth/login", json={"username": "manager", "password": "nope"}
+            )
             assert locked.status_code == 429
             assert locked.headers.get("retry-after")
             fixed.advance(301)
-            good = await client.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
+            good = await client.post(
+                "/api/auth/login",
+                json={"username": "manager", "password": "s3cret-pass"},
+            )
             assert good.status_code == 200
             token = good.json()["csrf_token"]
-            denied = await client.post("/api/sessions", json={"project_id": "x", "runner": "oc-brain"})
+            denied = await client.post(
+                "/api/sessions", json={"project_id": "x", "runner": "oc-brain"}
+            )
             assert denied.status_code == 403
             project_id = allow.projects_for_user(["*"])[0].project_id
             forged = await client.post(
@@ -548,7 +630,10 @@ def test_auth_csrf_headers_and_sse(tmp_path):
             detail = await client.get(f"/api/sessions/{session_id}")
             body = detail.json()
             assert body["session"]["cli_session_id"] == "cli-9"
-            assert any(turn["role"] == "assistant" and "hello world" in turn["raw_text"] for turn in body["turns"])
+            assert any(
+                turn["role"] == "assistant" and "hello world" in turn["raw_text"]
+                for turn in body["turns"]
+            )
             comment = await client.post(
                 f"/api/sessions/{session_id}/comments",
                 json={
@@ -569,7 +654,9 @@ def test_auth_csrf_headers_and_sse(tmp_path):
             )
             assert batched.status_code == 200
             detail = await client.get(f"/api/sessions/{session_id}")
-            sent = [item for item in detail.json()["comments"] if item["id"] == comment_id][0]
+            sent = [
+                item for item in detail.json()["comments"] if item["id"] == comment_id
+            ][0]
             assert sent["status"] == "sent"

     asyncio.run(_run())
@@ -592,7 +679,9 @@ def test_missing_user_file_is_fail_closed(tmp_path):

     async def _run():
         async with _client(app) as client:
-            response = await client.post("/api/auth/login", json={"username": "manager", "password": "x"})
+            response = await client.post(
+                "/api/auth/login", json={"username": "manager", "password": "x"}
+            )
             assert response.status_code == 401

     asyncio.run(_run())
@@ -626,7 +715,9 @@ def test_subprocess_timeouts_and_pre_output_cancel_do_not_deadlock():

     async def _collect(argv, cancel, **kwargs):
         events = []
-        async for event in stream_lines(argv, Path("/tmp"), os.environ.copy(), cancel, **kwargs):
+        async for event in stream_lines(
+            argv, Path("/tmp"), os.environ.copy(), cancel, **kwargs
+        ):
             events.append(event)
             if event.kind == "error":
                 break
@@ -645,7 +736,11 @@ def test_subprocess_timeouts_and_pre_output_cancel_do_not_deadlock():
         assert idle[-1].exit_code == 124
         capped = await asyncio.wait_for(
             _collect(
-                ["python3", "-c", "print('x' * 200, flush=True); import time; time.sleep(30)"],
+                [
+                    "python3",
+                    "-c",
+                    "print('x' * 200, flush=True); import time; time.sleep(30)",
+                ],
                 asyncio.Event(),
                 wall_timeout_s=10,
                 idle_timeout_s=5,
@@ -658,7 +753,11 @@ def test_subprocess_timeouts_and_pre_output_cancel_do_not_deadlock():
         started = asyncio.get_running_loop().time()
         task = asyncio.create_task(
             _collect(
-                ["python3", "-c", "import time; time.sleep(30); print('late', flush=True)"],
+                [
+                    "python3",
+                    "-c",
+                    "import time; time.sleep(30); print('late', flush=True)",
+                ],
                 cancel,
                 wall_timeout_s=30,
                 idle_timeout_s=30,
@@ -701,12 +800,24 @@ def test_runners_drop_metadata_and_keep_opencode_inside_the_profile(tmp_path):
         profile = tmp_path / "profile"
         profile.mkdir()
         oc_runner = oc.OpenCodeBrainRunner(profile_dir=profile, executable="opencode")
-        grok_runner = grok.GrokBrainRunner(agent_file=tmp_path / "agent.md", executable="grok")
+        grok_runner = grok.GrokBrainRunner(
+            agent_file=tmp_path / "agent.md", executable="grok"
+        )
         context = base.RunnerContext("s", "name", tmp_path, None, [])

         async def _run():
-            oc_events = [item async for item in oc_runner.stream_turn("prompt", context, asyncio.Event())]
-            grok_events = [item async for item in grok_runner.stream_turn("prompt", context, asyncio.Event())]
+            oc_events = [
+                item
+                async for item in oc_runner.stream_turn(
+                    "prompt", context, asyncio.Event()
+                )
+            ]
+            grok_events = [
+                item
+                async for item in grok_runner.stream_turn(
+                    "prompt", context, asyncio.Event()
+                )
+            ]
             return oc_events, grok_events

         oc_events, grok_events = asyncio.run(_run())
@@ -719,7 +830,9 @@ def test_runners_drop_metadata_and_keep_opencode_inside_the_profile(tmp_path):
     chunks = [item.text for item in grok_events if item.kind == "chunk"]
     assert chunks == ["hi"]
     assert not any(item.text.startswith("{") for item in grok_events)
-    session_ids = [item.cli_session_id for item in grok_events if item.kind == "session"]
+    session_ids = [
+        item.cli_session_id for item in grok_events if item.kind == "session"
+    ]
     assert session_ids and session_ids[0]
     assert "-s" in seen["grok_argv"]
     assert session_ids[0] in seen["grok_argv"]
@@ -737,7 +850,11 @@ def test_comment_turn_and_auth_revocation_reject_bad_input(tmp_path):

     class _Quiet:
         async def stream_turn(self, prompt, context, cancel_event):
-            yield _wb_ns().load("runners.base").RunnerEvent(kind="done", exit_code=0, text="")
+            yield (
+                _wb_ns()
+                .load("runners.base")
+                .RunnerEvent(kind="done", exit_code=0, text="")
+            )

     app = server.create_app(
         store,
@@ -751,10 +868,17 @@ def test_comment_turn_and_auth_revocation_reject_bad_input(tmp_path):

     async def _run():
         async with _client(app) as client:
-            good = await client.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
+            good = await client.post(
+                "/api/auth/login",
+                json={"username": "manager", "password": "s3cret-pass"},
+            )
             token = good.json()["csrf_token"]
             headers = {"X-CSRF-Token": token}
-            project_id = allowlist.ProjectAllowlist([project]).projects_for_user(["*"])[0].project_id
+            project_id = (
+                allowlist.ProjectAllowlist([project])
+                .projects_for_user(["*"])[0]
+                .project_id
+            )
             created = await client.post(
                 "/api/sessions",
                 json={"project_id": project_id, "runner": "oc-brain"},
@@ -780,10 +904,18 @@ def test_comment_turn_and_auth_revocation_reject_bad_input(tmp_path):
                 headers=headers,
             )
             detail = await client.get(f"/api/sessions/{session_id}")
-            turn_id = [item["id"] for item in detail.json()["turns"] if item["role"] == "assistant"][0]
+            turn_id = [
+                item["id"]
+                for item in detail.json()["turns"]
+                if item["role"] == "assistant"
+            ][0]
             missing = await client.post(
                 f"/api/sessions/{session_id}/comments",
-                json={"target_type": "text_quote", "comment_text": "x", "block_index": 0},
+                json={
+                    "target_type": "text_quote",
+                    "comment_text": "x",
+                    "block_index": 0,
+                },
                 headers=headers,
             )
             assert missing.status_code == 400
@@ -850,7 +982,8 @@ def test_comment_turn_and_auth_revocation_reject_bad_input(tmp_path):
             payload["users"][0]["enabled"] = True
             users_path.write_text(json.dumps(payload), encoding="utf-8")
             relog = await client.post(
-                "/api/auth/login", json={"username": "manager", "password": "s3cret-pass"}
+                "/api/auth/login",
+                json={"username": "manager", "password": "s3cret-pass"},
             )
             assert relog.status_code == 200
             payload["auth_enabled"] = False
@@ -890,7 +1023,10 @@ def test_turn_stream_history_switch_and_conflict(tmp_path):
                 yield event

     oc = _Recording(
-        [RunnerEvent(kind="session", cli_session_id="cli-oc"), RunnerEvent(kind="done", exit_code=0, text="")]
+        [
+            RunnerEvent(kind="session", cli_session_id="cli-oc"),
+            RunnerEvent(kind="done", exit_code=0, text=""),
+        ]
     )
     grok = _Recording([RunnerEvent(kind="done", exit_code=0, text="")])
     failing = _Recording([RunnerEvent(kind="done", exit_code=3, text="boom")])
@@ -908,10 +1044,17 @@ def test_turn_stream_history_switch_and_conflict(tmp_path):
     async def _run():
         async with _client(app) as client:
             token = (
-                await client.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
+                await client.post(
+                    "/api/auth/login",
+                    json={"username": "manager", "password": "s3cret-pass"},
+                )
             ).json()["csrf_token"]
             headers = {"X-CSRF-Token": token}
-            project_id = allowlist.ProjectAllowlist([project]).projects_for_user(["*"])[0].project_id
+            project_id = (
+                allowlist.ProjectAllowlist([project])
+                .projects_for_user(["*"])[0]
+                .project_id
+            )
             session_id = (
                 await client.post(
                     "/api/sessions",
@@ -933,8 +1076,12 @@ def test_turn_stream_history_switch_and_conflict(tmp_path):
             )
             assert switched.status_code == 200
             assert grok.contexts[0].cli_session_id is None
-            assert all(item.get("raw_text") != "switch-me" for item in grok.contexts[0].history)
-            assert all(item.get("status") != "streaming" for item in grok.contexts[0].history)
+            assert all(
+                item.get("raw_text") != "switch-me" for item in grok.contexts[0].history
+            )
+            assert all(
+                item.get("status") != "streaming" for item in grok.contexts[0].history
+            )
         hold_app = server.create_app(
             store,
             auth.UserStore(users_path),
@@ -945,10 +1092,16 @@ def test_turn_stream_history_switch_and_conflict(tmp_path):
         )
         async with _client(hold_app) as client2, _client(hold_app) as client3:
             token2 = (
-                await client2.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
+                await client2.post(
+                    "/api/auth/login",
+                    json={"username": "manager", "password": "s3cret-pass"},
+                )
             ).json()["csrf_token"]
             token3 = (
-                await client3.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
+                await client3.post(
+                    "/api/auth/login",
+                    json={"username": "manager", "password": "s3cret-pass"},
+                )
             ).json()["csrf_token"]
             headers2 = {"X-CSRF-Token": token2}
             headers3 = {"X-CSRF-Token": token3}
@@ -1032,7 +1185,10 @@ def test_agy_ui_profile_sessions_and_idle_import(tmp_path, monkeypatch):
     storage = _wb_ns().load("storage")
     agy = _wb_ns().load("runners.agy_runner")
     base = _wb_ns().load("runners.base")
-    assert storage.derive_session_title("> MANAGER REVIEW rename me please") == "rename me please"
+    assert (
+        storage.derive_session_title("> MANAGER REVIEW rename me please")
+        == "rename me please"
+    )
     long_title = storage.derive_session_title("word " * 40)
     assert long_title.endswith("...")
     assert len(long_title) <= 60
@@ -1087,7 +1243,9 @@ def test_agy_ui_profile_sessions_and_idle_import(tmp_path, monkeypatch):
     assert agy.is_conversation_active(idle, denied_ids=set(), process_args=[]) is False

     monkeypatch.setenv("WORKBENCH_AGY_DENY_CONVERSATIONS", live)
-    agy.is_conversation_active = lambda cid, denied_ids=None, process_args=None: cid == live
+    agy.is_conversation_active = lambda cid, denied_ids=None, process_args=None: (
+        cid == live
+    )
     seen = {}

     async def fake_stream(argv, cwd, env, cancel_event, stdin_bytes=None, **kwargs):
@@ -1111,7 +1269,9 @@ def test_agy_ui_profile_sessions_and_idle_import(tmp_path, monkeypatch):
     resumed = asyncio.run(_resume())
     assert "cognitive-brain" in seen["argv"]
     assert seen["argv"][seen["argv"].index("--conversation") + 1] == idle
-    assert seen["stdin"] == b"next"
+    assert "--print" not in seen["argv"]
+    assert seen["argv"][-1] == "--print=next"
+    assert seen["stdin"] is None
     assert "".join(event.text for event in resumed if event.kind == "chunk") == "Hi"

     async def _blocked():
@@ -1167,16 +1327,27 @@ def test_agy_ui_profile_sessions_and_idle_import(tmp_path, monkeypatch):
         static_dir=STATIC,
         agy_lister=lister,
     )
-    server.is_conversation_active = lambda cid, denied_ids=None, process_args=None: cid == live
+    server.is_conversation_active = lambda cid, denied_ids=None, process_args=None: (
+        cid == live
+    )

     async def _http():
         async with _client(app) as client:
             token = (
-                await client.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
+                await client.post(
+                    "/api/auth/login",
+                    json={"username": "manager", "password": "s3cret-pass"},
+                )
             ).json()["csrf_token"]
             headers = {"X-CSRF-Token": token}
-            project_id = allowlist.ProjectAllowlist([project]).projects_for_user(["*"])[0].project_id
-            listed = await client.get("/api/runners/agy/conversations?q=MVP", headers=headers)
+            project_id = (
+                allowlist.ProjectAllowlist([project])
+                .projects_for_user(["*"])[0]
+                .project_id
+            )
+            listed = await client.get(
+                "/api/runners/agy/conversations?q=MVP", headers=headers
+            )
             assert listed.status_code == 200
             assert listed.json()["conversations"][0]["conversation_id"] == idle
             created = await client.post(
@@ -1201,7 +1372,10 @@ def test_agy_ui_profile_sessions_and_idle_import(tmp_path, monkeypatch):
                 headers=headers,
             )
             assert second.status_code == 200
-            assert store.get_session(session_id, "manager")["title"] == "Plan the agy picker"
+            assert (
+                store.get_session(session_id, "manager")["title"]
+                == "Plan the agy picker"
+            )
             renamed = await client.patch(
                 f"/api/sessions/{session_id}",
                 json={"title": "Custom name"},
@@ -1251,7 +1425,10 @@ def test_agy_ui_profile_sessions_and_idle_import(tmp_path, monkeypatch):
             assert active.status_code == 409
             unknown = await client.post(
                 "/api/sessions/import-agy",
-                json={"project_id": project_id, "conversation_id": "abcd1234-idle-only"},
+                json={
+                    "project_id": project_id,
+                    "conversation_id": "abcd1234-idle-only",
+                },
                 headers=headers,
             )
             assert unknown.status_code == 404
@@ -1288,7 +1465,12 @@ def test_agy_ui_profile_sessions_and_idle_import(tmp_path, monkeypatch):
     ):
         assert marker in html
     assert "onclick=" not in html and "<script>" not in html and "style=" not in html
-    for marker in (".wb-bubble-user", ".wb-bubble-assistant", ".wb-sidebar", ".wb-composer-dock"):
+    for marker in (
+        ".wb-bubble-user",
+        ".wb-bubble-assistant",
+        ".wb-sidebar",
+        ".wb-composer-dock",
+    ):
         assert marker in css
     assert ".style." not in script

@@ -1317,7 +1499,12 @@ def test_cli_history_parses_agy_grok_and_opencode(tmp_path):
             [
                 json.dumps({"type": "system", "content": "skip me"}),
                 json.dumps({"type": "user", "content": "grok question"}),
-                json.dumps({"type": "assistant", "content": [{"type": "text", "text": "grok answer"}]}),
+                json.dumps(
+                    {
+                        "type": "assistant",
+                        "content": [{"type": "text", "text": "grok answer"}],
+                    }
+                ),
             ]
         )
     )
@@ -1335,7 +1522,9 @@ def test_cli_history_parses_agy_grok_and_opencode(tmp_path):
         encoding="utf-8",
     )
     (session_dir / "usage.json").write_text(
-        json.dumps({"session": {"inputTokens": 3, "outputTokens": 4, "totalTokens": 7}}),
+        json.dumps(
+            {"session": {"inputTokens": 3, "outputTokens": 4, "totalTokens": 7}}
+        ),
         encoding="utf-8",
     )
     found = history.find_grok_session_dir(tmp_path, "sess-12345678")
@@ -1353,7 +1542,11 @@ def test_cli_history_parses_agy_grok_and_opencode(tmp_path):
             },
             "messages": [
                 {"type": "user", "text": "oc question"},
-                {"type": "assistant", "text": "", "content": [{"type": "text", "text": "oc answer"}]},
+                {
+                    "type": "assistant",
+                    "text": "",
+                    "content": [{"type": "text", "text": "oc answer"}],
+                },
             ],
         }
     )
@@ -1370,7 +1563,25 @@ def test_cli_history_parses_agy_grok_and_opencode(tmp_path):
     )
     assert listed[0]["conversation_id"] == "ses_d8603ba05ffe"
     quota = history.parse_agy_usage(
-        {"command": {"data": {"groups": [{"name": "Gemini", "buckets": [{"name": "weekly", "remaining_fraction": 0.36, "window": "weekly", "reset_time": "later"}]}]}}}
+        {
+            "command": {
+                "data": {
+                    "groups": [
+                        {
+                            "name": "Gemini",
+                            "buckets": [
+                                {
+                                    "name": "weekly",
+                                    "remaining_fraction": 0.36,
+                                    "window": "weekly",
+                                    "reset_time": "later",
+                                }
+                            ],
+                        }
+                    ]
+                }
+            }
+        }
     )
     assert quota[0]["remaining_percent"] == 36
     assert history.allowed_variant("agy-brain", "high")
@@ -1457,7 +1668,10 @@ def test_saved_history_and_model_choice_round_trip(tmp_path):

     async def _run():
         async with _client(app) as client:
-            good = await client.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
+            good = await client.post(
+                "/api/auth/login",
+                json={"username": "manager", "password": "s3cret-pass"},
+            )
             token = good.json()["csrf_token"]
             headers = {"X-CSRF-Token": token}
             project_id = allow.projects_for_user(["*"])[0].project_id
@@ -1475,7 +1689,10 @@ def test_saved_history_and_model_choice_round_trip(tmp_path):
             session_id = imported.json()["session"]["id"]
             detail = await client.get(f"/api/sessions/{session_id}")
             body = detail.json()
-            assert [turn["raw_text"] for turn in body["turns"]] == ["old question", "old answer"]
+            assert [turn["raw_text"] for turn in body["turns"]] == [
+                "old question",
+                "old answer",
+            ]
             assert body["session"]["model"] == "grok-4.7"
             assert body["session"]["variant"] == "medium"
             assert body["cli_usage"]["total"] == 17
@@ -1484,14 +1701,24 @@ def test_saved_history_and_model_choice_round_trip(tmp_path):
             assert len(again.json()["turns"]) == 2
             applied = await client.post(
                 "/api/account/model",
-                json={"runner": "grok-brain", "session_id": session_id, "model": "grok-4.5", "variant": "high"},
+                json={
+                    "runner": "grok-brain",
+                    "session_id": session_id,
+                    "model": "grok-4.5",
+                    "variant": "high",
+                },
                 headers=headers,
             )
             assert applied.status_code == 200
             assert applied.json()["session"]["model"] == "grok-4.5"
             bad_model = await client.post(
                 "/api/account/model",
-                json={"runner": "grok-brain", "session_id": session_id, "model": "has space", "variant": ""},
+                json={
+                    "runner": "grok-brain",
+                    "session_id": session_id,
+                    "model": "has space",
+                    "variant": "",
+                },
                 headers=headers,
             )
             assert bad_model.status_code == 400
@@ -1570,7 +1797,9 @@ def test_websocket_keeps_one_subscription(tmp_path):
         return json.loads(message["text"])

     with TestClient(app) as client:
-        good = client.post("/api/auth/login", json={"username": "manager", "password": "s3cret-pass"})
+        good = client.post(
+            "/api/auth/login", json={"username": "manager", "password": "s3cret-pass"}
+        )
         assert good.status_code == 200
         project_id = allow.projects_for_user(["*"])[0].project_id
         headers = {"X-CSRF-Token": good.json()["csrf_token"]}
@@ -1599,8 +1828,12 @@ def test_websocket_keeps_one_subscription(tmp_path):
                 if item is None:
                     break
                 frames.append(item)
-            assert [item.get("text") for item in frames if item.get("type") == "chunk"] == ["once"]
-            assert [item.get("type") for item in frames if item.get("type") == "done"] == ["done"]
+            assert [
+                item.get("text") for item in frames if item.get("type") == "chunk"
+            ] == ["once"]
+            assert [
+                item.get("type") for item in frames if item.get("type") == "done"
+            ] == ["done"]
             ws.send_json({"type": "resume", "session_id": session_b})
             assert ws.receive_json()["type"] == "snapshot"
             assert hub.subscriber_count(session_a) == 0
@@ -1610,3 +1843,206 @@ def test_websocket_keeps_one_subscription(tmp_path):
             assert quiet is None or quiet.get("type") != "chunk"
     store.close()

+
+def test_agy_parser_extracts_real_stream_json_shape():
+    """Real agy stream-json uses event, step_update.text_delta, and result.response."""
+    agy = _wb_ns().load("runners.agy_runner")
+    parser = agy.AgyEventParser()
+    cid = "2ba57591-1cf2-43bd-a355-957b2a863074"
+    objs = [
+        {"event": "init", "conversation_id": cid, "init": {"cwd": "/tmp"}},
+        {
+            "event": "step_update",
+            "step_update": {
+                "conversation_id": cid,
+                "state": "ACTIVE",
+                "text_delta": "pong",
+            },
+        },
+        {
+            "event": "step_update",
+            "step_update": {"state": "DONE", "text_delta": "\n"},
+        },
+        {
+            "event": "result",
+            "result": {
+                "conversation_id": cid,
+                "status": "SUCCESS",
+                "response": "pong\n",
+            },
+        },
+    ]
+    events = []
+    for obj in objs:
+        events.extend(agy.parse_agy_line(json.dumps(obj), parser))
+    assert any(
+        event.kind == "session" and event.cli_session_id == cid for event in events
+    )
+    assert "".join(event.text for event in events if event.kind == "chunk") == "pong\n"
+
+
+def test_agy_stream_turn_attaches_prompt_to_print_flag(tmp_path, monkeypatch):
+    """The prompt rides --print=<prompt>; stdin stays unused."""
+    agy = _wb_ns().load("runners.agy_runner")
+    base = _wb_ns().load("runners.base")
+    seen = {}
+
+    async def fake_stream(argv, cwd, env, cancel_event, stdin_bytes=None, **kwargs):
+        """Capture argv and emit one real-shape text delta."""
+        seen["argv"] = list(argv)
+        seen["stdin"] = stdin_bytes
+        line = {"event": "step_update", "step_update": {"text_delta": "pong"}}
+        yield base.RunnerEvent(kind="chunk", text=json.dumps(line) + "\n")
+        yield base.RunnerEvent(kind="done", exit_code=0, text="")
+
+    monkeypatch.setattr(agy, "stream_subprocess_lines", fake_stream)
+    runner = agy.AgyBrainRunner(executable="agy", ui_agent_available=False)
+    context = base.RunnerContext("s", "proj", tmp_path, None, [])
+
+    async def _run():
+        """Collect one fake agy turn."""
+        return [
+            event
+            async for event in runner.stream_turn("next", context, asyncio.Event())
+        ]
+
+    events = asyncio.run(_run())
+    argv = seen["argv"]
+    assert "--print" not in argv
+    assert argv[-1] == "--print=next"
+    assert argv.index("--output-format") < argv.index("--print=next")
+    assert seen["stdin"] is None
+    assert "".join(event.text for event in events if event.kind == "chunk") == "pong"
+
+
+def test_agy_stream_turn_rejects_oversized_argv_prompt(tmp_path, monkeypatch):
+    """A prompt over the argv ceiling errors before any spawn."""
+    agy = _wb_ns().load("runners.agy_runner")
+    base = _wb_ns().load("runners.base")
+    called = []
+
+    async def fake_stream(argv, cwd, env, cancel_event, stdin_bytes=None, **kwargs):
+        """Record spawns so the guard can be proven to fire first."""
+        called.append(list(argv))
+        yield base.RunnerEvent(kind="done", exit_code=0, text="")
+
+    monkeypatch.setattr(agy, "stream_subprocess_lines", fake_stream)
+    runner = agy.AgyBrainRunner(executable="agy", ui_agent_available=False)
+    context = base.RunnerContext("s", "proj", tmp_path, None, [])
+
+    async def _run():
+        """Collect the oversized-prompt turn."""
+        return [
+            event
+            async for event in runner.stream_turn(
+                "x" * 100_001, context, asyncio.Event()
+            )
+        ]
+
+    events = asyncio.run(_run())
+    assert called == []
+    assert len(events) == 1
+    assert events[0].kind == "error"
+    assert events[0].exit_code == 22
+
+
+def _wb_test_app(tmp_path, runner_events):
+    """Build a sync-client app with a scripted runner."""
+    allowlist, auth, clock, _, server, RunnerEvent, _ = _wb_modules()
+    project = tmp_path / "repo"
+    project.mkdir(exist_ok=True)
+    users_path = tmp_path / "users.json"
+    _write_users(users_path, "s3cret-pass", [str(project)])
+    fixed = clock.FixedClock(1_700_000_000_000)
+    store = _wb_ns().load("storage").WorkbenchStore(tmp_path / "wb.sqlite", fixed)
+    allow = allowlist.ProjectAllowlist([project])
+    runner = _ScriptedRunner(
+        [RunnerEvent(kind=kind, **fields) for kind, fields in runner_events]
+    )
+    app = server.create_app(
+        store,
+        auth.UserStore(users_path),
+        allow,
+        {"oc-brain": runner},
+        fixed,
+        static_dir=STATIC,
+        composer_dir=ROOT / "tools" / "prompt-composer",
+    )
+    return app, allow, store
+
+
+def test_https_responses_carry_hsts(tmp_path):
+    """Forwarded HTTPS gets HSTS; plain HTTP does not."""
+    from starlette.testclient import TestClient
+
+    app, _allow, store = _wb_test_app(tmp_path, [])
+    with TestClient(app) as client:
+        https = client.get("/", headers={"x-forwarded-proto": "https"})
+        assert https.status_code == 200
+        assert https.headers.get("strict-transport-security", "").startswith("max-age=")
+        plain = client.get("/")
+        assert "strict-transport-security" not in plain.headers
+    store.close()
+
+
+def test_turn_finish_log_counts_characters_and_chunks(tmp_path, monkeypatch):
+    """turn_finish records true character and chunk counts."""
+    from starlette.testclient import TestClient
+
+    monkeypatch.setenv("WORKBENCH_LOG", str(tmp_path / "wb.log"))
+    app, allow, store = _wb_test_app(
+        tmp_path,
+        [
+            ("chunk", {"text": "hello "}),
+            ("chunk", {"text": "world"}),
+            ("done", {"exit_code": 0}),
+        ],
+    )
+    with TestClient(app) as client:
+        good = client.post(
+            "/api/auth/login", json={"username": "manager", "password": "s3cret-pass"}
+        )
+        assert good.status_code == 200
+        headers = {"X-CSRF-Token": good.json()["csrf_token"]}
+        project_id = allow.projects_for_user(["*"])[0].project_id
+        created = client.post(
+            "/api/sessions",
+            json={"project_id": project_id, "runner": "oc-brain"},
+            headers=headers,
+        )
+        assert created.status_code == 201
+        session_id = created.json()["session"]["id"]
+        streamed = client.post(
+            f"/api/sessions/{session_id}/turns",
+            json={"prompt": "hi"},
+            headers=headers,
+        )
+        assert streamed.status_code == 200
+    store.close()
+    entries = [
+        json.loads(line)
+        for line in (tmp_path / "wb.log").read_text(encoding="utf-8").splitlines()
+        if line.strip()
+    ]
+    finish = [entry for entry in entries if entry.get("event") == "turn_finish"]
+    assert finish
+    assert finish[-1]["chars"] == 11
+    assert finish[-1]["chunks"] == 2
+
+
+def test_uvicorn_websocket_transport_available():
+    """Uvicorn auto websocket selection needs websockets or wsproto installed."""
+    import importlib
+
+    for module_name in (
+        "uvicorn.protocols.websockets.websockets_impl",
+        "uvicorn.protocols.websockets.wsproto_impl",
+    ):
+        try:
+            importlib.import_module(module_name)
+            return
+        except ImportError:
+            continue
+    raise AssertionError(
+        "no uvicorn websocket implementation installed; install websockets"
+    )
diff --git a/tools/brain-workbench/DECISIONS.md b/tools/brain-workbench/DECISIONS.md
index 11b071c..b5b7018 100644
--- a/tools/brain-workbench/DECISIONS.md
+++ b/tools/brain-workbench/DECISIONS.md
@@ -62,3 +62,10 @@
 - **Decision:** Before every resume, the socket drops its previous queue. Snapshot and subscribe stay synchronous. Closing the socket still only unsubscribes. It does not cancel the CLI.
 - **Consequences:** One connection follows one chat. A turn that lost its browser keeps running until Stop.
 - **Rollback:** Append every resume again. Duplicate frames return.
+
+## [2026-12-16] ADR-010: Real transport, real agy shape, and HSTS on HTTPS
+
+- **Context:** The live resume socket never connected: the launch environment carried uvicorn without a websocket implementation, so every upgrade was rejected and the browser retried forever. The test client transport hid this. Fresh agy-brain turns also finished empty: the runner put `--print` before its flags with the prompt on stdin, which the real CLI rejects, and the parser did not read the real stream-json shape (`event`, `step_update.text_delta`, `result.response`). HTTPS responses also lacked HSTS.
+- **Decision:** Every launch environment (user unit, operator guide, slice README) adds `wsproto`, the maintained uvicorn websocket implementation. The agy runner sends flags first and the prompt as `--print=<prompt>`, rejects prompts over the single-argv ceiling before spawning, and the parser reads the verified stream-json shape while keeping the older delta shapes. Responses gain HSTS only when the effective scheme is HTTPS, direct or forwarded.
+- **Consequences:** `/api/ws` upgrades succeed under a real uvicorn server, and a transport test fails when neither websocket implementation is installed. Agy replies stream and store as text. An oversized agy prompt gets an explicit error instead of an empty done turn.
+- **Rollback:** Drop `wsproto` from the launch environments and the transport test, restore the stdin agy argv and parser, and remove the HSTS middleware. The broken resume socket and empty agy turns return.
diff --git a/tools/brain-workbench/README.md b/tools/brain-workbench/README.md
index c4302e7..6bbe59f 100644
--- a/tools/brain-workbench/README.md
+++ b/tools/brain-workbench/README.md
@@ -6,12 +6,12 @@ Loopback web UI for reviewing a prompt-only Brain. Login uses the planner user f

 ## Files

-- `server.py` — Starlette app on `127.0.0.1:8110`. Strict CSP, CSRF, SSE turns, a resume websocket at `/api/ws`, and an explicit loopback bind guard. A dropped browser does not cancel the CLI.
+- `server.py` — Starlette app on `127.0.0.1:8110`. Strict CSP, HSTS on forwarded HTTPS, CSRF, SSE turns, a resume websocket at `/api/ws`, and an explicit loopback bind guard. A dropped browser does not cancel the CLI. The launch environment must carry a uvicorn websocket implementation (`wsproto`); without one every `/api/ws` upgrade is rejected.
 - `auth.py` — PBKDF2-HMAC-SHA256 check aligned with `mcp-planner-server/manage_users.py`, plus a sliding login lockout.
 - `allowlist.py` — Registered project directories. Symlinks and `..` never widen the set.
 - `storage.py` — SQLite sessions, turns, review comments, and per-runner model prefs. Timestamps come from `clock.py`. `title_custom`, `cli_agent`, `model`, and `variant` are added with `ALTER TABLE` when an older file lacks them. The first user message names a "New session". A custom rename is kept.
 - `parser.py` — Server twin of `static/segmenter.js` and `static/review-queue.js`.
-- `runners/` — `opencode run` with cwd set to `brain-ui-profile`, `grok --prompt-file`, and `agy --print`. No `shell=True`. A fresh Grok turn passes `-s` with a new id. `agy_runner.py` refuses a live or malformed conversation id before spawn.
+- `runners/` — `opencode run` with cwd set to `brain-ui-profile`, `grok --prompt-file`, and `agy --print=<prompt>` with flags first. No `shell=True`. A fresh Grok turn passes `-s` with a new id. `agy_runner.py` refuses a live or malformed conversation id before spawn, rejects a prompt over the argv ceiling, and parses the real stream-json shape (`event`, `step_update.text_delta`, `result.response`).
 - `cli_history.py` — Read-only transcripts for agy SQLite, grok `chat_history.jsonl`, and OpenCode session export. It does not start a TUI.
 - `turn_hub.py` — In-memory turn log. Unsubscribe does not set cancel.
 - `static/` — Zero-CDN chat shell. Session list on the left, bubbles in the center, composer docked at the bottom. A chat opens on the latest 12 turns. Load 12 earlier turns reveals the rest. Markdown longer than 4000 characters, OpenUI, and Mermaid stay collapsed until expanded. Import saved chat lists agy, OpenCode, and grok conversations and continues only idle agy chats. The review drawer shows quota, model, and variant. The websocket resumes a turn after reconnect. One socket keeps one subscription, and a new resume replaces the previous chat. Closing the socket does not cancel the turn. Colors come from `--gd-*` in `tools/prompt-composer/theme.css`. Bootstrap, theme, and `openui-preview.js` are served from `tools/prompt-composer/`.
@@ -32,7 +32,7 @@ Loopback web UI for reviewing a prompt-only Brain. Login uses the planner user f

 ```bash
 python3 mcp-planner-server/manage_users.py add --username manager --role admin --projects /home/mohammad/cognitive-lead-hq
-uv run --with 'mcp[cli]>=1.0,<2.0' python tools/brain-workbench/server.py --projects /home/mohammad/cognitive-lead-hq
+uv run --with 'mcp[cli]>=1.0,<2.0' --with wsproto python tools/brain-workbench/server.py --projects /home/mohammad/cognitive-lead-hq
 ```

 Open `http://127.0.0.1:8110`. See `docs/brain-workbench.md` for Caddy and cloudflared.
diff --git a/tools/brain-workbench/runners/agy_runner.py b/tools/brain-workbench/runners/agy_runner.py
index b98e82d..13e529a 100644
--- a/tools/brain-workbench/runners/agy_runner.py
+++ b/tools/brain-workbench/runners/agy_runner.py
@@ -23,6 +23,8 @@ from .base import (

 # Flag-like, empty, and path-like ids are rejected before they reach argv.
 CONVERSATION_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{7,127}$")
+# Linux caps one argv string at 128 KiB; stay below it with margin.
+_MAX_ARGV_PROMPT_BYTES = 100_000
 _LIST_ROW = re.compile(
     r"^(?P<conversation_id>[A-Za-z0-9][A-Za-z0-9._-]{7,127})\s+"
     r"(?P<size>\d+(?:\.\d+)?\s*[KMGT]?B)\s+"
@@ -100,7 +102,9 @@ def _row_from_mapping(item: dict) -> dict | None:
     if not validate_conversation_id(conversation_id):
         return None
     title = str(item.get("title") or item.get("name") or conversation_id)
-    updated = str(item.get("updated_at") or item.get("modified") or item.get("updated") or "")
+    updated = str(
+        item.get("updated_at") or item.get("modified") or item.get("updated") or ""
+    )
     agent = str(item.get("agent") or _LEGACY_AGENT)
     return {
         "conversation_id": conversation_id,
@@ -202,10 +206,18 @@ class AgyEventParser:
             or obj.get("session_id")
             or obj.get("sessionId")
         )
+        if not isinstance(session_id, str):
+            for key in ("step_update", "result", "init"):
+                nested = obj.get(key)
+                if isinstance(nested, dict) and isinstance(
+                    nested.get("conversation_id"), str
+                ):
+                    session_id = nested["conversation_id"]
+                    break
         if isinstance(session_id, str) and session_id:
             events.append(RunnerEvent(kind="session", cli_session_id=session_id))
         texts = _extract_texts(obj)
-        kind = str(obj.get("type") or "")
+        kind = str(obj.get("type") or obj.get("event") or "")
         if self.saw_delta and kind in {"result", "assistant", "message"}:
             joined = "".join(texts)
             if joined and joined == self.accumulated:
@@ -230,6 +242,9 @@ def _extract_texts(obj: dict) -> list[str]:
     part = obj.get("part")
     if isinstance(part, dict) and isinstance(part.get("text"), str):
         found.append(part["text"])
+    step = obj.get("step_update")
+    if isinstance(step, dict) and isinstance(step.get("text_delta"), str):
+        found.append(step["text_delta"])
     content = obj.get("content")
     if isinstance(content, list):
         for item in content:
@@ -240,8 +255,15 @@ def _extract_texts(obj: dict) -> list[str]:
         found.extend(_extract_texts(message))
     if isinstance(obj.get("text"), str) and not found:
         found.append(obj["text"])
-    if isinstance(obj.get("result"), str) and not found:
-        found.append(obj["result"])
+    result = obj.get("result")
+    if (
+        isinstance(result, dict)
+        and isinstance(result.get("response"), str)
+        and not found
+    ):
+        found.append(result["response"])
+    elif isinstance(result, str) and not found:
+        found.append(result)
     return found


@@ -253,7 +275,9 @@ def parse_agy_line(line: str, parser: AgyEventParser) -> list[RunnerEvent]:
     try:
         obj = json.loads(stripped)
     except json.JSONDecodeError:
-        return [RunnerEvent(kind="chunk", text=line if line.endswith("\n") else line + "\n")]
+        return [
+            RunnerEvent(kind="chunk", text=line if line.endswith("\n") else line + "\n")
+        ]
     if isinstance(obj, list):
         return []
     if not isinstance(obj, dict):
@@ -302,11 +326,10 @@ class AgyBrainRunner:
             return _UI_AGENT
         return _LEGACY_AGENT

-    def build_argv(self, context: RunnerContext) -> list[str]:
-        """Headless argv. The prompt is stdin, never an argv token."""
+    def build_argv(self, context: RunnerContext, prompt: str = "") -> list[str]:
+        """Headless argv. The real CLI takes its prompt from --print=<prompt>."""
         argv = [
             self.executable,
-            "--print",
             "--output-format",
             "stream-json",
             "--agent",
@@ -318,6 +341,7 @@ class AgyBrainRunner:
             argv.extend(["--model", context.model])
         if context.variant:
             argv.extend(["--effort", context.variant])
+        argv.append(f"--print={prompt}")
         return argv

     async def stream_turn(
@@ -325,9 +349,9 @@ class AgyBrainRunner:
     ) -> AsyncIterator[RunnerEvent]:
         """Refuse a live or malformed resume id, then stream parsed events."""
         if context.cli_session_id:
-            if not validate_conversation_id(context.cli_session_id) or is_conversation_active(
+            if not validate_conversation_id(
                 context.cli_session_id
-            ):
+            ) or is_conversation_active(context.cli_session_id):
                 yield RunnerEvent(
                     kind="error",
                     text="conversation is active or invalid; resume only idle conversations",
@@ -337,13 +361,19 @@ class AgyBrainRunner:
         payload = prompt
         if not context.cli_session_id and context.history:
             payload = build_bounded_transcript_prompt(context.history, prompt)
+        if len(payload.encode("utf-8")) > _MAX_ARGV_PROMPT_BYTES:
+            yield RunnerEvent(
+                kind="error",
+                text="prompt exceeds the agy argv limit; shorten the message and retry",
+                exit_code=22,
+            )
+            return
         parser = AgyEventParser()
         async for event in stream_subprocess_lines(
-            self.build_argv(context),
+            self.build_argv(context, payload),
             Path(tempfile.gettempdir()),
             dict(os.environ),
             cancel_event,
-            stdin_bytes=payload.encode("utf-8"),
         ):
             if event.kind != "chunk":
                 yield event
diff --git a/tools/brain-workbench/server.py b/tools/brain-workbench/server.py
index 3562660..130cd08 100644
--- a/tools/brain-workbench/server.py
+++ b/tools/brain-workbench/server.py
@@ -155,6 +155,48 @@ def _security(response: Response, path: str) -> Response:
     return response


+class _HstsMiddleware:
+    """Add HSTS only when the effective scheme is HTTPS, direct or forwarded."""
+
+    def __init__(self, app) -> None:
+        """Wrap one ASGI app."""
+        self.app = app
+
+    async def __call__(self, scope, receive, send) -> None:
+        """Pass the request through, adding HSTS to HTTPS responses."""
+        if scope.get("type") != "http":
+            await self.app(scope, receive, send)
+            return
+        headers = dict(scope.get("headers") or [])
+        secure = (
+            scope.get("scheme") == "https"
+            or headers.get(b"x-forwarded-proto") == b"https"
+        )
+        if not secure:
+            await self.app(scope, receive, send)
+            return
+
+        async def send_with_hsts(message) -> None:
+            """Append HSTS to the response start message."""
+            if message.get("type") == "http.response.start":
+                kept = [
+                    (key, value)
+                    for key, value in message.get("headers", [])
+                    if key.lower() != b"strict-transport-security"
+                ]
+                kept.append(
+                    (
+                        b"strict-transport-security",
+                        b"max-age=31536000; includeSubDomains",
+                    )
+                )
+                message = dict(message)
+                message["headers"] = kept
+            await send(message)
+
+        await self.app(scope, receive, send_with_hsts)
+
+
 def _json(payload: dict, status: int = 200, path: str = "/api/") -> JSONResponse:
     return _security(JSONResponse(payload, status_code=status), path)

@@ -202,7 +244,9 @@ async def _body(request: Request) -> dict:
     return payload if isinstance(payload, dict) else {}


-def _require(request: Request, state: WorkbenchState, mutate: bool) -> tuple[dict | None, JSONResponse | None]:
+def _require(
+    request: Request, state: WorkbenchState, mutate: bool
+) -> tuple[dict | None, JSONResponse | None]:
     """Return the profile, or a 401/403 response."""
     row = _auth_row(request, state)
     if row is None:
@@ -211,7 +255,9 @@ def _require(request: Request, state: WorkbenchState, mutate: bool) -> tuple[dic
     if profile is None:
         state.store.delete_auth_session(row["token_hash"])
         return None, _json({"error": "unauthenticated"}, 401)
-    if mutate and not verify_csrf(row["csrf_token"], request.headers.get("x-csrf-token")):
+    if mutate and not verify_csrf(
+        row["csrf_token"], request.headers.get("x-csrf-token")
+    ):
         return None, _json({"error": "csrf"}, 403)
     return profile, None

@@ -275,10 +321,16 @@ def load_saved_history(runner: str, cli_session_id: str) -> dict:
     home = Path.home()
     if runner == "agy-brain":
         return _history.read_agy_transcript(
-            home / ".gemini" / "antigravity-cli" / "conversations" / f"{cli_session_id}.db"
+            home
+            / ".gemini"
+            / "antigravity-cli"
+            / "conversations"
+            / f"{cli_session_id}.db"
         )
     if runner == "grok-brain":
-        found = _history.find_grok_session_dir(home / ".grok" / "sessions", cli_session_id)
+        found = _history.find_grok_session_dir(
+            home / ".grok" / "sessions", cli_session_id
+        )
         if found is None:
             empty["note"] = "conversation file is missing"
             return empty
@@ -351,7 +403,9 @@ def _probe_account() -> dict:

     def run(argv: list[str], timeout: int) -> str:
         try:
-            proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
+            proc = subprocess.run(
+                argv, capture_output=True, text=True, timeout=timeout, check=False
+            )
         except (OSError, subprocess.TimeoutExpired) as exc:
             return f"error: {exc}"
         if proc.returncode != 0:
@@ -369,7 +423,11 @@ def _probe_account() -> dict:
         if line.strip().startswith(("*", "-")) and "grok-" in line
     ]
     oc_text = run(["opencode", "models"], 25)
-    oc_models = [line.strip() for line in oc_text.splitlines() if "/" in line and " " not in line.strip()]
+    oc_models = [
+        line.strip()
+        for line in oc_text.splitlines()
+        if "/" in line and " " not in line.strip()
+    ]
     quota: list[dict] = []
     quota_note = ""
     usage_text = run(["agy", "usage", "--json"], 20)
@@ -386,9 +444,18 @@ def _probe_account() -> dict:
         "quota_note": quota_note,
         "context_note": window_note,
         "runners": {
-            "agy-brain": {"models": agy_models, "variants": ["", "low", "medium", "high", "xhigh", "max"]},
-            "grok-brain": {"models": grok_models, "variants": ["", "low", "medium", "high"]},
-            "oc-brain": {"models": oc_models, "variants": ["", "low", "medium", "high", "max"]},
+            "agy-brain": {
+                "models": agy_models,
+                "variants": ["", "low", "medium", "high", "xhigh", "max"],
+            },
+            "grok-brain": {
+                "models": grok_models,
+                "variants": ["", "low", "medium", "high"],
+            },
+            "oc-brain": {
+                "models": oc_models,
+                "variants": ["", "low", "medium", "high", "max"],
+            },
         },
     }

@@ -456,9 +523,15 @@ def create_app(
             csrf,
         )
         response = _json(
-            {"username": username, "role": user.get("role") or "viewer", "csrf_token": csrf}
+            {
+                "username": username,
+                "role": user.get("role") or "viewer",
+                "csrf_token": csrf,
+            }
+        )
+        secure = (
+            state.secure_cookies or request.headers.get("x-forwarded-proto") == "https"
         )
-        secure = state.secure_cookies or request.headers.get("x-forwarded-proto") == "https"
         response.set_cookie(
             "wb_session",
             raw,
@@ -499,7 +572,12 @@ def create_app(
             return error or _json({"error": "unauthenticated"}, 401)
         visible = state.allowlist.projects_for_user(profile["allowed_projects"])
         return _json(
-            {"projects": [{"project_id": item.project_id, "name": item.name} for item in visible]}
+            {
+                "projects": [
+                    {"project_id": item.project_id, "name": item.name}
+                    for item in visible
+                ]
+            }
         )

     async def sessions_collection(request: Request) -> JSONResponse:
@@ -512,7 +590,10 @@ def create_app(
         if error is not None or profile is None:
             return error or _json({"error": "unauthenticated"}, 401)
         project_id = request.query_params.get("project_id") or ""
-        if state.allowlist.resolve_project_id(project_id, profile["allowed_projects"]) is None:
+        if (
+            state.allowlist.resolve_project_id(project_id, profile["allowed_projects"])
+            is None
+        ):
             return _json({"error": "forbidden_project"}, 403)
         rows = state.store.list_sessions(profile["username"], project_id)
         return _json({"sessions": rows})
@@ -524,12 +605,17 @@ def create_app(
         body = await _body(request)
         project_id = str(body.get("project_id") or "")
         runner = str(body.get("runner") or "")
-        if state.allowlist.resolve_project_id(project_id, profile["allowed_projects"]) is None:
+        if (
+            state.allowlist.resolve_project_id(project_id, profile["allowed_projects"])
+            is None
+        ):
             return _json({"error": "forbidden_project"}, 403)
         if runner not in state.runners:
             return _json({"error": "unknown_runner"}, 400)
         title = str(body.get("title") or "New session")
-        created = state.store.create_session(profile["username"], project_id, runner, title)
+        created = state.store.create_session(
+            profile["username"], project_id, runner, title
+        )
         pref = state.store.get_runner_pref(profile["username"], runner)
         if pref["model"] or pref["variant"]:
             updated = state.store.set_session_model(
@@ -537,14 +623,27 @@ def create_app(
             )
             if updated is not None:
                 created = updated
-        _log.log("session_created", username=profile["username"], session_id=created["id"], runner=runner, project_id=project_id)
+        _log.log(
+            "session_created",
+            username=profile["username"],
+            session_id=created["id"],
+            runner=runner,
+            project_id=project_id,
+        )
         return _json({"session": created}, 201)

-    def _owned(profile: dict, session_id: str) -> tuple[dict | None, JSONResponse | None]:
+    def _owned(
+        profile: dict, session_id: str
+    ) -> tuple[dict | None, JSONResponse | None]:
         row = state.store.get_session(session_id, profile["username"])
         if row is None:
             return None, _json({"error": "not_found"}, 404)
-        if state.allowlist.resolve_project_id(row["project_id"], profile["allowed_projects"]) is None:
+        if (
+            state.allowlist.resolve_project_id(
+                row["project_id"], profile["allowed_projects"]
+            )
+            is None
+        ):
             return None, _json({"error": "forbidden_project"}, 403)
         return row, None

@@ -565,7 +664,9 @@ def create_app(
         title = str(body.get("title") or "").strip()
         if not title or len(title) > 120:
             return _json({"error": "invalid_title"}, 400)
-        updated = state.store.rename_session(session["id"], profile["username"], title, custom=True)
+        updated = state.store.rename_session(
+            session["id"], profile["username"], title, custom=True
+        )
         if updated is None:
             return _json({"error": "not_found"}, 404)
         return _json({"session": updated})
@@ -600,7 +701,10 @@ def create_app(
         body = await _body(request)
         project_id = str(body.get("project_id") or "")
         conversation_id = str(body.get("conversation_id") or "").strip()
-        if state.allowlist.resolve_project_id(project_id, profile["allowed_projects"]) is None:
+        if (
+            state.allowlist.resolve_project_id(project_id, profile["allowed_projects"])
+            is None
+        ):
             return _json({"error": "forbidden_project"}, 403)
         if not validate_conversation_id(conversation_id):
             return _json({"error": "invalid_conversation"}, 400)
@@ -612,7 +716,10 @@ def create_app(
             rows = await state.agy_lister(executable)
         except Exception:
             return _json({"error": "agy_unavailable"}, 503)
-        match = next((item for item in rows if item.get("conversation_id") == conversation_id), None)
+        match = next(
+            (item for item in rows if item.get("conversation_id") == conversation_id),
+            None,
+        )
         if match is None:
             return _json({"error": "conversation_not_found"}, 404)
         if match.get("active"):
@@ -622,7 +729,10 @@ def create_app(
         )
         if existing is not None:
             return _json({"session": existing})
-        title = str(body.get("title") or match.get("title") or "New session").strip() or "New session"
+        title = (
+            str(body.get("title") or match.get("title") or "New session").strip()
+            or "New session"
+        )
         if len(title) > 120:
             title = title[:117].rstrip() + "..."
         created = state.store.create_session(
@@ -654,21 +764,30 @@ def create_app(
         if not state.store.list_turns(session["id"]) and session.get("cli_session_id"):
             try:
                 loaded = await asyncio.to_thread(
-                    state.history_loader, session["runner"], str(session["cli_session_id"])
+                    state.history_loader,
+                    session["runner"],
+                    str(session["cli_session_id"]),
                 )
             except Exception as exc:
-                loaded = {"turns": [], "note": f"history load failed: {type(exc).__name__}"}
+                loaded = {
+                    "turns": [],
+                    "note": f"history load failed: {type(exc).__name__}",
+                }
             if not isinstance(loaded, dict):
                 loaded = {"turns": [], "note": "history load failed"}
             history_note = str(loaded.get("note") or "")
-            cli_usage = loaded.get("usage") if isinstance(loaded.get("usage"), dict) else {}
+            cli_usage = (
+                loaded.get("usage") if isinstance(loaded.get("usage"), dict) else {}
+            )
             for item in loaded.get("turns") or []:
                 role = str(item.get("role") or "")
                 text = str(item.get("text") or "")
                 if role in {"user", "assistant"} and text:
                     state.store.add_turn(session["id"], role, text, "done")
             if cli_usage or history_note:
-                state.usage_notes[(session["runner"], str(session["cli_session_id"]))] = (
+                state.usage_notes[
+                    (session["runner"], str(session["cli_session_id"]))
+                ] = (
                     history_note,
                     cli_usage,
                 )
@@ -681,7 +800,9 @@ def create_app(
                 )
                 if refreshed is not None:
                     session = refreshed
-        remembered = state.usage_notes.get((session["runner"], str(session.get("cli_session_id") or "")))
+        remembered = state.usage_notes.get(
+            (session["runner"], str(session.get("cli_session_id") or ""))
+        )
         if remembered and not cli_usage:
             history_note, cli_usage = remembered
         turns = []
@@ -712,7 +833,9 @@ def create_app(
         runner_name = str(body.get("runner") or session["runner"])
         if runner_name not in state.runners:
             return _json({"error": "unknown_runner"}, 400)
-        project = state.allowlist.resolve_project_id(session["project_id"], profile["allowed_projects"])
+        project = state.allowlist.resolve_project_id(
+            session["project_id"], profile["allowed_projects"]
+        )
         if project is None:
             return _json({"error": "forbidden_project"}, 403)
         comment_ids = body.get("comment_ids") or []
@@ -733,7 +856,9 @@ def create_app(
             _log.log("turn_rejected", session_id=session["id"], error="empty_prompt")
             return _json({"error": "empty_prompt"}, 400)
         if session["id"] in state.active:
-            _log.log("turn_rejected", session_id=session["id"], error="already_streaming")
+            _log.log(
+                "turn_rejected", session_id=session["id"], error="already_streaming"
+            )
             return _json({"error": "already_streaming"}, 409)
         prior_history = state.store.list_turns(session["id"])
         if runner_name != session["runner"]:
@@ -748,7 +873,9 @@ def create_app(
             and effective_cli_session_id
             and is_conversation_active(str(effective_cli_session_id))
         ):
-            _log.log("turn_rejected", session_id=session["id"], error="conversation_active")
+            _log.log(
+                "turn_rejected", session_id=session["id"], error="conversation_active"
+            )
             return _json({"error": "conversation_active"}, 409)
         current_title = str(session.get("title") or "")
         if (
@@ -765,7 +892,9 @@ def create_app(
         state.active.add(session["id"])
         user_turn = state.store.add_turn(session["id"], "user", prompt, "done")
         if comment_ids:
-            state.store.mark_comments_sent(session["id"], [str(item) for item in comment_ids], user_turn["id"])
+            state.store.mark_comments_sent(
+                session["id"], [str(item) for item in comment_ids], user_turn["id"]
+            )
         assistant = state.store.add_turn(session["id"], "assistant", "", "streaming")

         queue = state.turn_hub.subscribe(session["id"])
@@ -808,43 +937,79 @@ def create_app(
                         history=len(prior_history),
                     )
                     try:
-                        async for event in state.runners[runner_name].stream_turn(prompt, context, cancel_event):
+                        async for event in state.runners[runner_name].stream_turn(
+                            prompt, context, cancel_event
+                        ):
                             if cancel_event.is_set():
                                 status = "cancelled"
                                 break
                             if event.kind == "session" and event.cli_session_id:
-                                state.store.update_cli_session_id(session["id"], event.cli_session_id)
+                                state.store.update_cli_session_id(
+                                    session["id"], event.cli_session_id
+                                )
                             elif event.kind == "chunk":
                                 chunks.append(event.text)
                                 if len(chunks) % 12 == 0:
                                     state.store.update_turn_result(
-                                        assistant["id"], "".join(chunks), "streaming", None, None
+                                        assistant["id"],
+                                        "".join(chunks),
+                                        "streaming",
+                                        None,
+                                        None,
                                     )
-                                state.turn_hub.publish(session["id"], {"type": "chunk", "text": event.text})
+                                state.turn_hub.publish(
+                                    session["id"], {"type": "chunk", "text": event.text}
+                                )
                             elif event.kind == "error":
-                                status = "cancelled" if event.exit_code == 130 else "error"
+                                status = (
+                                    "cancelled" if event.exit_code == 130 else "error"
+                                )
                                 exit_code = event.exit_code or 1
                                 error_message = event.text
-                                _log.log("turn_error", session_id=session["id"], exit_code=exit_code, message=event.text)
+                                _log.log(
+                                    "turn_error",
+                                    session_id=session["id"],
+                                    exit_code=exit_code,
+                                    message=event.text,
+                                )
                                 state.turn_hub.publish(
                                     session["id"],
-                                    {"type": "error", "message": event.text, "exit_code": exit_code},
+                                    {
+                                        "type": "error",
+                                        "message": event.text,
+                                        "exit_code": exit_code,
+                                    },
                                 )
                                 break
                             elif event.kind == "done":
-                                exit_code = event.exit_code if event.exit_code is not None else 0
+                                exit_code = (
+                                    event.exit_code
+                                    if event.exit_code is not None
+                                    else 0
+                                )
                                 if exit_code not in (0, None):
                                     status = "error"
-                                    error_message = event.text or f"runner exited with code {exit_code}"
+                                    error_message = (
+                                        event.text
+                                        or f"runner exited with code {exit_code}"
+                                    )
                                     state.turn_hub.publish(
                                         session["id"],
-                                        {"type": "error", "message": error_message, "exit_code": exit_code},
+                                        {
+                                            "type": "error",
+                                            "message": error_message,
+                                            "exit_code": exit_code,
+                                        },
                                     )
                     except Exception as exc:
                         status = "error"
                         exit_code = 1
                         error_message = f"{type(exc).__name__}: {exc}"
-                        _log.log("turn_exception", session_id=session["id"], message=error_message)
+                        _log.log(
+                            "turn_exception",
+                            session_id=session["id"],
+                            message=error_message,
+                        )
                         state.turn_hub.publish(
                             session["id"],
                             {"type": "error", "message": error_message, "exit_code": 1},
@@ -854,19 +1019,28 @@ def create_app(
                         session_id=session["id"],
                         status=status,
                         exit_code=exit_code,
-                        chars=len(chunks),
+                        chars=sum(len(chunk) for chunk in chunks),
+                        chunks=len(chunks),
                     )
                     if status == "error" and comment_ids:
                         state.store.restore_comments_pending(
                             session["id"], [str(item) for item in comment_ids]
                         )
                     state.store.update_turn_result(
-                        assistant["id"], "".join(chunks), status, exit_code, error_message
+                        assistant["id"],
+                        "".join(chunks),
+                        status,
+                        exit_code,
+                        error_message,
                     )
                     if status == "done":
                         state.turn_hub.publish(
                             session["id"],
-                            {"type": "done", "turn_id": assistant["id"], "exit_code": exit_code},
+                            {
+                                "type": "done",
+                                "turn_id": assistant["id"],
+                                "exit_code": exit_code,
+                            },
                         )
                     elif status == "cancelled":
                         state.turn_hub.publish(
@@ -957,7 +1131,9 @@ def create_app(
         session, owned_error = _owned(profile, request.path_params["session_id"])
         if owned_error is not None or session is None:
             return owned_error or _json({"error": "not_found"}, 404)
-        removed = state.store.delete_comment(session["id"], request.path_params["comment_id"])
+        removed = state.store.delete_comment(
+            session["id"], request.path_params["comment_id"]
+        )
         if not removed:
             return _json({"error": "not_found"}, 404)
         return _json({"ok": True})
@@ -1025,7 +1201,10 @@ def create_app(
         project_id = str(body.get("project_id") or "")
         runner = str(body.get("runner") or "")
         conversation_id = str(body.get("conversation_id") or "").strip()
-        if state.allowlist.resolve_project_id(project_id, profile["allowed_projects"]) is None:
+        if (
+            state.allowlist.resolve_project_id(project_id, profile["allowed_projects"])
+            is None
+        ):
             return _json({"error": "forbidden_project"}, 403)
         if runner not in state.runners:
             return _json({"error": "unknown_runner"}, 400)
@@ -1070,7 +1249,9 @@ def create_app(
         query = (request.query_params.get("q") or "").strip().lower()
         try:
             if runner == "agy-brain":
-                rows = await state.agy_lister(getattr(state.runners.get("agy-brain"), "executable", "agy"))
+                rows = await state.agy_lister(
+                    getattr(state.runners.get("agy-brain"), "executable", "agy")
+                )
             else:
                 rows = await asyncio.to_thread(_list_cli_rows, runner)
         except Exception:
@@ -1098,7 +1279,8 @@ def create_app(
             state.account_cache = (now, payload)
             payload = dict(payload)
         prefs = {
-            name: state.store.get_runner_pref(profile["username"], name) for name in state.runners
+            name: state.store.get_runner_pref(profile["username"], name)
+            for name in state.runners
         }
         payload["preferences"] = prefs
         return _json(payload)
@@ -1120,12 +1302,16 @@ def create_app(
             return _json({"error": "invalid_variant"}, 400)
         if body.get("apply_all"):
             state.store.set_runner_pref(profile["username"], runner, model, variant)
-            count = state.store.apply_model_to_runner(profile["username"], runner, model, variant)
+            count = state.store.apply_model_to_runner(
+                profile["username"], runner, model, variant
+            )
             return _json({"ok": True, "updated": count})
         session, owned_error = _owned(profile, str(body.get("session_id") or ""))
         if owned_error is not None or session is None:
             return owned_error or _json({"error": "not_found"}, 404)
-        updated = state.store.set_session_model(session["id"], profile["username"], model, variant)
+        updated = state.store.set_session_model(
+            session["id"], profile["username"], model, variant
+        )
         return _json({"session": updated})

     async def live_socket(websocket: WebSocket) -> None:
@@ -1175,7 +1361,13 @@ def create_app(
                 if kind == "resume" and session_id:
                     session, _owned_error = _owned(profile, session_id)
                     if session is None:
-                        await send({"type": "error", "message": "not_found", "session_id": session_id})
+                        await send(
+                            {
+                                "type": "error",
+                                "message": "not_found",
+                                "session_id": session_id,
+                            }
+                        )
                         continue
                     # One socket holds one queue. A later resume drops the previous chat.
                     # Closing the socket still only unsubscribes. It does not cancel the CLI.
@@ -1187,7 +1379,9 @@ def create_app(
                     queues.append((session_id, queue))
                     await send(snap)
                 elif kind == "cancel" and session_id:
-                    if not verify_csrf(profile["csrf_token"], str(message.get("csrf") or "")):
+                    if not verify_csrf(
+                        profile["csrf_token"], str(message.get("csrf") or "")
+                    ):
                         await send({"type": "error", "message": "bad_csrf"})
                         continue
                     session, _owned_error = _owned(profile, session_id)
@@ -1232,9 +1426,14 @@ def create_app(
             comment_item,
             methods=["PATCH", "DELETE"],
         ),
-        Route("/api/sessions/{session_id}/comments/restore", restore_comments, methods=["POST"]),
+        Route(
+            "/api/sessions/{session_id}/comments/restore",
+            restore_comments,
+            methods=["POST"],
+        ),
     ]
     app = Starlette(routes=routes)
+    app.add_middleware(_HstsMiddleware)
     app.state.turn_hub = state.turn_hub
     return app

@@ -1258,9 +1457,17 @@ def main(argv: list[str] | None = None) -> int:
     import uvicorn

     user_store = UserStore(Path(args.users_config))
-    db_path = Path(args.db_path) if args.db_path else Path.home() / ".local" / "state" / "brain-workbench" / "workbench.sqlite"
+    db_path = (
+        Path(args.db_path)
+        if args.db_path
+        else Path.home() / ".local" / "state" / "brain-workbench" / "workbench.sqlite"
+    )
     store = WorkbenchStore(db_path, SystemClock())
-    env_value = os.pathsep.join(args.projects) if args.projects else os.environ.get("WORKBENCH_PROJECTS")
+    env_value = (
+        os.pathsep.join(args.projects)
+        if args.projects
+        else os.environ.get("WORKBENCH_PROJECTS")
+    )
     roots: list[str] = []
     for user in user_store.load().get("users") or []:
         if isinstance(user, dict):
```
<!-- END_GIT_DIFF -->
