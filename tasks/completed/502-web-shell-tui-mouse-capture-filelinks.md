# Task 502: Web shell TUI mouse capture file links

**File:** `tasks/qa/502-web-shell-tui-mouse-capture-filelinks.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-24T15:28:50Z
**Started:** 2026-12-24T15:21:47Z
**Estimate:** 3h
**Deadline:** 2026-12-25

## Goal

Make web-shell file-link clicks copy or preview workspace files on mouse-reporting fullscreen TUIs, including `~/` paths and hard-wrapped TUI box rows, without changing proxy security.

## Manager's Notes

Selected Option O1: browser-only capture-phase click interception and bounded TUI box-wrap stitching in `scripts/web-shell-filelinks.js`. Live discovery report: `context-reports/web-shell-filelinks-live-debug.md`.

Root causes:
- F1: fullscreen TUIs with `mouse_any=1` and `mouse_sgr=1` forward plain clicks to the PTY, so the agent tries `xdg-open` and shows `Can't open files without a display`.
- F2: `PATH_RE` does not accept leading `~/`, so home paths such as `~/.cursor/agents/cognitive-brain.md` never become links.
- F3: TUI box wraps use `isWrapped: false`, so `joinWrappedBufferLines` cannot stitch timestamped or box-bordered path rows.
- F4: `pollTerm` stops after 50 tries at 100 ms, so a late `window.term` never binds.

Decisions:
- D1: accept `~/` and stitch up to 4 hard-wrapped TUI rows after stripping box borders and right-aligned timestamps.
- D2: intercept matched file cells in the capture phase, map client points to buffer cells, and deduplicate Linkifier activations for 250 ms.
- D3: poll `window.term` for 60 seconds and lazily bind on the first capture-phase click; error toasts offer `Copy path` and `Dismiss`.
- D4: leave `scripts/web-shell-proxy.py` and every file-API security invariant unchanged. Out-of-root `~/` reads may return `403`; the toast then offers one-click path copy.

`Brainstorm: not required — single web-shell frontend click-capture domain with zero backend security policy changes`

## Local TODOs

- [x] Step 1: Verify next task ID, create, schedule, and claim the Kanban task file
- [x] Step 2: Write failing RED tests in `tests/test_web_shell.py`
- [x] Step 3: Implement D1, D2, and D3 in `scripts/web-shell-filelinks.js`
- [x] Step 4: Update Living Folder Docs, `docs/web-shell.md`, and `CHANGELOG.md`
- [x] Step 5: Final verification, task-file completion, lint gate, and atomic QA transition
- [x] QA hotfix (Round 1): fix V1 versioned extensions, V2 greedy stitch and partial dot-dir leak, V3 overlay click hijack
- [x] QA hotfix (Round 2): fix V4 sentence-ending periods and dangling-hyphen wrap stitch

## Acceptance Criteria

- [x] `~/` paths (e.g. `~/.cursor/agents/cognitive-brain.md`) are recognized without losing `~`, while extensionless directories (`~/cognitive-lead-hq`) and numeric durations (`19.2s`, `51.1k`) are rejected.
- [x] Bounded 4-row TUI box-wrap stitcher resolves 2-row timestamped relative paths, 3-row box-bordered absolute paths, and 2-row dot-split paths (`isWrapped: false`) on every constituent row without matching timestamps or adjacent prose.
- [x] Capture-phase `mousedown`/`mouseup`/`click` intercept blocks mouse-reporting PTY SGR leaks on matched file cells (`0` downstream events) and fires `POST /api/tmux/file` once (with `250ms` dedup against `Linkifier`).
- [x] Plain click copies content; `Alt+Click` opens the Preview drawer; `Escape` closes the drawer and refocuses the terminal.
- [x] Non-file cells (`[Copy]`, `[Esc]`, blank cells, timestamps) pass through untouched to xterm/TUI, drag `>= 6px` cancels clicks, and `Shift+Drag` native selection stays intact.
- [x] `pollTerm()` polls up to 60s (`300 × 200ms`) and capture-phase `mousedown` lazily binds `window.term` on the first click if not yet bound.
- [x] `403`/`404`/network error toasts render both `Copy path` (copies clicked raw path) and `Dismiss` buttons with zero `.innerHTML` writes.
- [x] `scripts/web-shell-filelinks.js` contains zero closing script tags and zero `.innerHTML` / `insertAdjacentHTML` / `outerHTML` / `document.write`; `scripts/web-shell-proxy.py` is unmodified.
- [x] `docs/web-shell.md`, `scripts/README.md`, `scripts/DECISIONS.md` (`ADR-020`), and `CHANGELOG.md` are updated and `python3 scripts/check_docs_sync.py` exits `0`.
- [x] `node --check scripts/web-shell-filelinks.js` and full `tests/test_web_shell.py` pass with exit `0`.

## Verification Evidence

### QA hotfix Round 1 RED

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -k "test_filelinks_tilde_and_tui_box_wrap_matrix or test_filelinks_capture_phase_mouse_intercept_and_lazy_bind" -q`
- **Expected result:** exit non-zero before the hotfix code edits.
- **Actual result:** `2 failed, 116 deselected in 1.58s`
- **Exit code:** 1
- **Raw rerun:** matrix failed on V1, `pathsOf("  config/openui-1.3.json")` returned `[]`. Capture matrix failed on V2b, `provideLinks` returned `["/home/mohammad/.cursor", "~/.cursor/agents/cognitive-brain.md/home/mohammad/.cursor/agents/cognitive-brain.md", "/home/mohammad/.cursor/agents/cognitive-brain.md"]`. The V3 overlay block sits after that V2b assertion, so it was not reached in the RED capture run. Pre-edit `isEventInScreen` still fell through to bounding-rect geometry when the target was outside `screenEl`.

### QA hotfix Round 1 GREEN

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q`
- **Expected result:** all web-shell tests pass with exit code 0.
- **Actual result:** `118 passed in 72.42s (0:01:12)`
- **Exit code:** 0

### Bash phase

1. `node --check scripts/web-shell-filelinks.js && echo SYNTAX_OK`
   - Expected: `SYNTAX_OK`, exit 0
   - Actual: `SYNTAX_OK`
   - Exit code: 0
2. `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q`
   - Expected: all tests pass, exit 0
   - Actual: `118 passed in 72.42s (0:01:12)`
   - Exit code: 0
3. `python3 scripts/check_docs_sync.py`
   - Expected: exit 0
   - Actual: `docs-sync: OK`
   - Exit code: 0
4. `git diff --name-only scripts/web-shell-proxy.py`
   - Expected: empty
   - Actual: empty
   - Exit code: 0
5. `git diff --cached --name-only`
   - Expected: no foreign staged files
   - Actual before re-inject: `CHANGELOG.md`, `docs/web-shell.md`, `scripts/DECISIONS.md`, `scripts/README.md`, `scripts/web-shell-filelinks.js`, `tasks/qa/502-web-shell-tui-mouse-capture-filelinks.md`, `tests/test_web_shell.py`
   - Exit code: 0

Targeted GREEN after the code fix: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -k "test_filelinks_tilde_and_tui_box_wrap_matrix or test_filelinks_capture_phase_mouse_intercept_and_lazy_bind or test_filelinks_node_matrix" -q` reported `3 passed, 115 deselected in 11.75s`.

Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`. Marker scan found no `build.gradle.kts`, Flask/FastAPI `pyproject.toml`, Next/Vite/Nuxt config, or Nest/Prisma markers. Matched skills: none. Reason: HQ scripts plus JS/Python tests, no product stack gate. `browser-qa` stays deferred because the brief forbids restarting host services.

Live browser QA was not run. The brief forbids restarting `web-shell.service`, and ttyd serves the file-link script from a hash-cached index that rebuilds only on restart.

### QA hotfix Round 2 RED

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -k "test_filelinks_tilde_and_tui_box_wrap_matrix" -q`
- **Expected result:** exit non-zero before the V4 code edits.
- **Actual result:** `1 failed, 117 deselected in 1.17s`
- **Exit code:** 1
- **Raw rerun:** `pathsOf("See docs/web-shell.md.")` returned `[]` instead of `["docs/web-shell.md"]`. The later hyphen-wrap assertions were not reached.

### QA hotfix Round 2 GREEN

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -k "test_filelinks_tilde_and_tui_box_wrap_matrix" -q`
- **Expected result:** the matrix test passes with exit code 0 after the V4 code edits.
- **Actual result:** `1 passed, 117 deselected in 0.17s`
- **Exit code:** 0

### QA hotfix Round 2 bash phase

1. `node --check scripts/web-shell-filelinks.js && echo SYNTAX_OK`
   - Expected: `SYNTAX_OK`, exit 0
   - Actual: `SYNTAX_OK`
   - Exit code: 0
2. `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q`
   - Expected: all tests pass, exit 0
   - Actual: `118 passed in 73.30s (0:01:13)`
   - Exit code: 0
3. `python3 scripts/check_docs_sync.py`
   - Expected: exit 0
   - Actual: `docs-sync: OK`
   - Exit code: 0
4. `git diff --name-only scripts/web-shell-proxy.py`
   - Expected: empty
   - Actual: empty
   - Exit code: 0
5. `git diff --cached --name-only`
   - Expected: no foreign staged files
   - Actual before Round 2 re-inject: `CHANGELOG.md`, `docs/web-shell.md`, `scripts/DECISIONS.md`, `scripts/README.md`, `scripts/web-shell-filelinks.js`, `tasks/qa/502-web-shell-tui-mouse-capture-filelinks.md`, `tests/test_web_shell.py`
   - Exit code: 0

Stack-skill skip for Round 2: repo root `/home/mohammad/cognitive-lead-hq`. Marker scan found nested MCP `pyproject.toml` files and `mcp-browser-server/package.json`, but no root Flask/FastAPI/Next/Vite/Nuxt/Nest/Prisma product marker. Matched skills: none. Reason: HQ scripts plus JS/Python tests, no product stack gate. `browser-qa` stays deferred because the brief forbids restarting host services.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Capture-phase interception could swallow TUI clicks that are not file paths, or a too-greedy stitcher could underline timestamps and prose.
- **Rollback plan:** Revert `scripts/web-shell-filelinks.js` and restart `web-shell.service`. Proxy security stays unchanged, so rollback does not touch file-API policy.

## Execution Log & Reasoning

Assumption A1: `parsePathToken` returns `{path, line, column, endLine}` or null, so the TUI stitcher must read `parsed.path` rather than treating the return value as a bare string.

Assumption A2: Existing Task 501 tests activate links through `provideLinks` and do not dispatch capture-phase mouse events, so adding capture listeners must not break those activations.

Buffer isolation: this task is judged only from the implementation XML, the live discovery report path, and the current file-link sources.

Step 1: `MAX_ID=501 NEXT_ID=502`. Collision scan printed nothing. `schedule_tasks` wrote `3h` and `2026-12-25`. `claim_next` moved the file to `tasks/in-progress/`. Verification: `TASK_CLAIMED_OK`.

Assumption A3: `claim_next` replaces only `**Status:** open`, but this task was created with `**Status:** backlog` as the implementation brief required. After the move, the `**File:**` and `**Status:**` headers were aligned to `tasks/in-progress/` and `in-progress` so the path-drift lint can pass.

Step 2 RED: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -k "test_filelinks_tilde_and_tui_box_wrap_matrix or test_filelinks_capture_phase_mouse_intercept_and_lazy_bind" -q` exited 1, `2 failed, 116 deselected`. Raw rerun confirmed the failures: tilde extraction returned `/.cursor/agents/cognitive-brain.md` instead of `~/.cursor/agents/cognitive-brain.md`, and the capture harness saw `mousedown` count `1` because no capture interceptor exists yet.

Pre-edit graph: scoped rebuild covered the file-link sources. `parsePathToken` is defined at `scripts/web-shell-filelinks.js` line 86 and returns an object. Stack-skill skip: repo root has no `package.json` framework marker, `pyproject.toml` Flask/FastAPI marker, or other stack skill match. Marker scan: no matching product-stack gate. Base gate is `node --check`, pytest, docs sync, and `lint_task_file`. `browser-qa` is deferred because the brief forbids restarting `web-shell.service`, and the injected script is served from the ttyd cache only after a restart.

QA hotfix Round 1: RED assertions were added for versioned extensions, complete-path stitch refusal, truncated dot-directory prefixes, and overlay click safety. RED exited 1. `parsePathToken` now validates only the final extension, so `config/openui-1.3.json`, `vendor/jquery-3.7.1.min.js`, and `logs/app.2026.12.24.log` pass while `foo/bar.123`, `foo/19.2s`, and `foo/9.104.2` stay rejected. `stitchTuiWrappedFromRow` refuses to join a complete path onto next-line prose or another path unless the next row starts with a split extension or line suffix. `extractFileLinksFromLine` skips a match whose next character continues the token or whose raw text ends in `.` or `-`. `provideLinks` drops a TUI segment already covered by a single-line entry. `isEventInScreen` returns `screenEl.contains(ev.target)` when `contains` exists, so overlay nodes never fall through to rect geometry.

Assumption A5: the capture harness delivers `mousedown` to an overlay target only when document capture does not stop the event, which is required for `overlayClicks === 1` after the V3 fix.

Assumption A6: the hotfix brief edits only `scripts/web-shell-filelinks.js`, `tests/test_web_shell.py`, and this task file, so living docs and `CHANGELOG.md` were inspected and left unchanged.

Replay verification: the same Round 1 hotfix brief arrived after the fixes were already on disk. RED was not re-created, because reverting the code would discard the completed hotfix. Fresh GREEN evidence: `node --check` printed `SYNTAX_OK`, `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q` reported `118 passed in 72.42s`, and `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`.

QA hotfix Round 2: V4 assertions were added for sentence-ending periods, `/repo/.gitignore` plus `src/main.c`, period-then-prose stitch refusal, and a dangling-hyphen wrap `foo.test-` plus `runner.js`. RED exited 1 because `See docs/web-shell.md.` extracted no path. `PATH_RE` now ends slash-path matches on `[A-Za-z0-9_+]`, so a sentence period or dangling hyphen is not consumed. `parsePathToken` rejects a final extension that ends with `-`, so `foo.test-` is not treated as a complete file. `stitchTuiWrappedFromRow` treats a sentence-ending complete path as already complete after stripping trailing dots, while a mid-wrap stem that ends in `.` and is followed by `md` still stitches.

Assumption A7: `unwrapToken` already strips one trailing period, so `parsePathToken("docs/web-shell.md.")` can succeed. The Round 2 guard still strips trailing dots before the completeness check so a sentence-ending prefix cannot be mistaken for a mid-wrap stem.

Assumption A8: the Round 2 brief edits only `scripts/web-shell-filelinks.js`, `tests/test_web_shell.py`, and this task file, so living docs and `CHANGELOG.md` were inspected and left unchanged. ADR-020 already records the browser-only stitch contract.

Pre-edit graph for Round 2: the previous graph was stale because `scripts/web-shell-filelinks.js` had changed. A scoped rebuild covered that file. `parsePathToken` and `stitchTuiWrappedFromRow` are contained by the same script.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 5018b3b..2a7ba16 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 502 — Web shell TUI mouse-capture file links (2026-12-24):** `scripts/web-shell-filelinks.js` now recognizes `~/` paths, stitches hard-wrapped TUI box rows, and intercepts matched file-cell clicks in the capture phase so mouse-reporting panes copy or preview instead of opening a no-display popup. The terminal poll lasts 60 seconds, the first click binds a late `window.term`, and rejected reads offer `Copy path` plus `Dismiss`. Proxy file-API security is unchanged.
+
 - **Task 501 — File-link and composer QA hotfix (2026-12-24):** nested system and sensitive pane directories now fail closed in `POST /api/tmux/file`. File-link clicks forward the sidebar `client_id`, show JSON error text, keep wrapped continuation rows clickable, mask every `scheme://` URI, copy through the browser clipboard with a `Tap to Copy` fallback, and auto-dismiss success toasts. Golden Phrases no longer duplicate the insert literal on the button, keyboard navigation works from the trigger button, and a late clipboard read cannot paste into a different session.

 - **Task 501 — Permanent task Type enum lint and cross-repo sync (2026-12-24):** `mcp-lint-server/server.py` now exports `VALID_TASK_TYPES` and `VALID_TASK_TYPES_STR` (`bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`) and validates `**Type:**` with a line-anchored regex on the pre-diff body only. Conventional Commit shorthands `feat` and `fix` are rejected with `feature` and `bug` hints, as are `bugfix`, trailing tokens, and Type lines that appear only inside the injected git diff. The same enum is copied into `docs/data_model.md`, `skill-templates/kanban-lifecycle/`, `prompts/fragments/13-constraints.md`, `agents/cognitive-executor.md`, both system prompts, and generated harness copies. `<system_version>` bumped `9.104.1` -> `9.104.2`. `_check_planner_metadata` now ignores planner-looking lines inside the injected git diff, so quoted `docs/data_model.md` template headers cannot fail a valid task after QA injection. Verification: RED `type_enum` `2 failed`; GREEN `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_mcp_servers.py tests/test_prompt_sync.py -k "type_enum" -q` (`2 passed`); full lint/prompt/harness suite `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_mcp_servers.py tests/test_session_lifecycle.py tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q` (`286 passed`); `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_planner_schedule.py -q` (`25 passed`); `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `check_docs_sync.py` exit `0`.
diff --git a/docs/web-shell.md b/docs/web-shell.md
index b23fccb..ee2d1ea 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -223,8 +223,8 @@ The served page includes an in-place `Ctrl+b s` tmux tree sidebar

 ## Clickable file links

-- `scripts/web-shell-filelinks.js` turns OSC 8 `file://` links and wrapped plain paths into clickable ranges. Any `scheme://` URI is masked so foreign hosts and web links stay unowned here. A wrapped path stays clickable on every continuation row.
-- A plain click copies the UTF-8 file through `POST /api/tmux/file`, including the sidebar `client_id` when present. With tmux `mouse on`, hold `Shift` and click to use the same copy path. `Alt+Click`, or the toast `Preview` button, opens the preview drawer. JSON errors show the server message and a `Dismiss` button. Success toasts auto-dismiss after 5 seconds. `Escape` closes the drawer and returns focus to the terminal only while the drawer is open.
+- `scripts/web-shell-filelinks.js` turns OSC 8 `file://` links, `~/` paths, and wrapped plain paths into clickable ranges. Any `scheme://` URI is masked so foreign hosts and web links stay unowned here. A wrapped path stays clickable on every continuation row. Hard-wrapped TUI rows with `isWrapped: false` are stitched across at most 4 rows after box borders and right-aligned timestamps are stripped, so a path split by a popup box or a timestamp stays one link.
+- On mouse-reporting fullscreen TUIs (`mouse_any=1`, `mouse_sgr=1`), capture-phase `mousedown`, `mouseup`, and `click` intercept a matched file cell so the click copies or previews instead of leaking SGR mouse reports to the PTY. Non-file cells, including `[Copy]`, `[Esc]`, blank cells, and timestamps, pass through untouched. A drag of 6px or more cancels the click. `Shift+Drag` keeps native selection. A plain click copies the UTF-8 file through `POST /api/tmux/file`, including the sidebar `client_id` when present. `Alt+Click`, or the toast `Preview` button, opens the preview drawer. The script polls for `window.term` for up to 60 seconds and also binds on the first capture-phase click. JSON errors, including `403` and `404`, show the server message plus `Copy path` and `Dismiss`. `Copy path` writes the clicked raw path. Success toasts auto-dismiss after 5 seconds. `Escape` closes the drawer and returns focus to the terminal only while the drawer is open.
 - The proxy resolves the active pane directory from `client_id` or `pane_id`. Relative paths resolve against that directory. Allowed roots are the pane git root and any safe directory listed in `WEB_SHELL_FILE_ROOTS`. `$HOME`, `/`, nested system directories such as `/etc/ssh`, and sensitive directories such as `$HOME/.ssh` are rejected unless an explicit safe extra root matches.
 - Secret names and directories are denied, including `.env`, `.env.local`, private keys, `*.pem`, `planner-users.json`, and `.git/config`. `.env.example`, `.env.sample`, and `.env.template` remain readable. Traversal, symlink escapes, directories, FIFOs, binaries, and non-UTF-8 files fail closed. Files larger than 1 MiB return `413`.
 - `WEB_SHELL_SIDEBAR=0` skips the proxy. A file-link click then shows a proxy-required notice and does not throw.
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index bdeb874..efef3ff 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -136,6 +136,13 @@
 - **Consequences:** Operators can copy or preview workspace files from the TUI without leaving the browser, while nested system directories, secret files, FIFOs, binaries, and path escapes fail closed. When `WEB_SHELL_SIDEBAR=0`, the proxy is absent and the client shows a proxy-required notice instead of throwing.
 - **Rollback:** Remove `scripts/web-shell-filelinks.js`, revert the launcher, proxy, and OSC 52 hook, and restart `web-shell.service`.

+## [2026-12-24] ADR-020: Capture-Phase File-Link Interception & TUI Box-Wrap Stitching
+
+- **Context:** Live Grok TUI panes run with `mouse_any=1`. A plain click on a blue path reaches the PTY, and the agent then tries to open the file with no display. Leading `~/` paths, hard-wrapped box rows, and a 5-second terminal poll also left those clicks unhandled.
+- **Decision:** Keep the fix browser-only in `scripts/web-shell-filelinks.js` (Option O1). Recognize `~/`, stitch at most 4 hard-wrapped TUI rows after stripping box borders and right-aligned timestamps, intercept matched file cells in the capture phase, poll `window.term` for 60 seconds, bind on the first click, and offer `Copy path` plus `Dismiss` when `POST /api/tmux/file` rejects the read. Do not relax proxy root checks, CSRF, or the secret denylist.
+- **Consequences:** Single-click copy works on desktop and mobile in mouse-reporting TUIs. An out-of-root `~/` path can still return `403`, and the toast then offers one-click path copy while repo-root enforcement stays intact. Non-file TUI cells and `Shift+Drag` selection stay untouched.
+- **Rollback:** Revert `scripts/web-shell-filelinks.js` and restart `web-shell.service`.
+
 ## [2026-12-20] ADR-018: Serialized in-place session close endpoint and two-click sidebar confirmation

 - **Context:** Users could create and switch tmux sessions in the web shell sidebar, but had no way to close old sessions without typing `tmux kill-session` inside the terminal. Closing a session while browser tabs were attached risked disconnecting sibling tabs or destroying the last remaining tmux session under concurrent clicks.
diff --git a/scripts/README.md b/scripts/README.md
index e313fc8..e791286 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -14,7 +14,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
 - `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, Light/Dark + Focus/Fullscreen controls, in-place switch/new-session/new-window, poll-safe two-click `×` -> `?` session close control with non-destructive inline action errors, paste control). See `docs/web-shell.md` and ADR-016.
 - `web-shell-tmux-restore.sh` — Bounded tmux-resurrect boot restore wrapper (validated timeout, once-per-server guard, process-group spinner cleanup). See ADR-015.
-- `web-shell-filelinks.js` — Clickable TUI file links injected after the mobile layer: OSC 8 and wrapped plain paths, click/`Shift+Click` copy through CSRF-protected `POST /api/tmux/file`, optional preview drawer on `Alt+Click` or toast `Preview`, `textContent`-only toast and drawer, and a request-sequence guard. Reads stay inside the active pane git root or `WEB_SHELL_FILE_ROOTS`, with a secret denylist, symlink containment, regular-file-only opens, and a 1 MiB UTF-8 cap. See `docs/web-shell.md` and ADR-019.
+- `web-shell-filelinks.js` — Clickable TUI file links injected after the mobile layer: OSC 8, `~/`, and wrapped plain paths, capture-phase click interception on mouse-reporting TUIs, 4-row box-wrap stitching, lazy first-click bind, plain-click copy through CSRF-protected `POST /api/tmux/file`, optional preview drawer on `Alt+Click` or toast `Preview`, `textContent`-only toast and drawer, and a request-sequence guard. Error toasts offer `Copy path` and `Dismiss` when a read is rejected. Reads stay inside the active pane git root or `WEB_SHELL_FILE_ROOTS`, with a secret denylist, symlink containment, regular-file-only opens, and a 1 MiB UTF-8 cap. See `docs/web-shell.md`, ADR-019, and ADR-020.
 - `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames including `^R` copy-mode search, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
 - `web-shell.tmux.conf` — Canonical tmux persistence config, installed as `~/.config/tmux/tmux.conf`: `tmux-resurrect` + `tmux-continuum` settings with `if-shell`-guarded plugin sourcing and the bounded `run-shell -b` restore wrapper. See ADR-015.
 - `gemini_oauth_login.py` — Single-shot Gemini CLI OAuth login for headless hosts: reads the client id/secret from the installed bundle, one stable PKCE S256 challenge, no TUI timer or retry-with-new-challenge, Google's exact error body on failure, and writes `~/.gemini/oauth_creds.json` in the CLI's own credential shape. `--state`/`--exchange` split the URL step from the code step.
diff --git a/scripts/web-shell-filelinks.js b/scripts/web-shell-filelinks.js
index 3825e64..196f4e7 100644
--- a/scripts/web-shell-filelinks.js
+++ b/scripts/web-shell-filelinks.js
@@ -11,8 +11,28 @@
     "CHANGELOG.md": true,
     "DECISIONS.md": true,
   };
+  var EXTENSIONLESS_NAMES = {
+    Makefile: true,
+    Dockerfile: true,
+    LICENSE: true,
+    README: true,
+    CHANGELOG: true,
+    AGENTS: true,
+    CLAUDE: true,
+    GEMINI: true,
+  };
+  // Slash-path matches must end on [A-Za-z0-9_+] so a sentence period or a
+  // dangling wrap hyphen is never consumed as part of the file name.
   var PATH_RE =
-    /(?:\.{1,2}\/|\/)?(?:[A-Za-z0-9._+-]+\/)+[A-Za-z0-9._+-]+\.[A-Za-z0-9._+-]+|\/[A-Za-z0-9._+\/-]+\.[A-Za-z0-9._+-]+|(?:AGENTS|DESIGN|README|CHANGELOG|DECISIONS)\.md/g;
+    /(?:~\/|\.{1,2}\/|\/)?(?:[A-Za-z0-9._~+-]+\/)+[A-Za-z0-9._~+-]+\.[A-Za-z0-9](?:[A-Za-z0-9._+-]*[A-Za-z0-9_+])?|\/[A-Za-z0-9._+\/~-]+\.[A-Za-z0-9](?:[A-Za-z0-9._+-]*[A-Za-z0-9_+])?|(?:AGENTS|DESIGN|README|CHANGELOG|DECISIONS)\.md/g;
+  var TUI_HORIZONTAL_BARRIER_RE = /[\u2500-\u2501\u250c-\u253f\u2550-\u2573]/;
+  var TUI_VERTICAL_BORDER_RE = /^[\u2502\u2503\u2551|]$/;
+  var TUI_RIGHT_TIMESTAMP_RE = /\s{2,}\d{1,2}:\d{2}(?:\s*(?:AM|PM))?$/i;
+  var TUI_LEAD_WRAP_RE = /^['"(\[`<]+/;
+  var TUI_TRAIL_WRAP_RE = /['")\]}>,;!?]+$/;
+  var TUI_PREFIX_START_RE = /^(?:file:\/\/|\/|~\/|\.{1,2}\/|[A-Za-z0-9._-]+\/)[A-Za-z0-9._~:/@+%-]*$/;
+  var TUI_CONT_TOKEN_RE = /^[A-Za-z0-9._~/@+%-]+(?::\d+(?::\d+)?)?$/;
+  var TUI_MAX_WRAP_ROWS = 4;

   /**
    * Parse a local file:// URI into a filesystem path plus optional line range.
@@ -79,6 +99,9 @@

   /**
    * Parse one path token, including optional :line:col or #Lstart-Lend suffixes.
+   * Slash paths are accepted only when the final extension starts with a letter
+   * and does not end with `-`, so versioned names such as openui-1.3.json stay
+   * valid while bar.123 and a dangling wrap stem such as foo.test- stay rejected.
    *
    * @param {string} token Raw token from a terminal line.
    * @returns {{path: string, line: number|null, column: number|null, endLine: number|null}|null}
@@ -88,6 +111,10 @@
     if (!text || /^https?:\/\//i.test(text) || /^javascript:/i.test(text)) {
       return null;
     }
+    // Foreign URI schemes stay unowned. file:// is handled below.
+    if (/^[a-zA-Z][a-zA-Z0-9+.-]*:\/\//.test(text) && !/^file:/i.test(text)) {
+      return null;
+    }
     if (/^\d{4}\/\d{1,2}\/\d{1,2}$/.test(text) || /^\d+\/\d+$/.test(text)) {
       return null;
     }
@@ -112,20 +139,54 @@
     if (!text) {
       return null;
     }
+    // Reject durations, sizes, versions, and IPv4-looking tokens that are not files.
+    if (
+      /^\d+(?:\.\d+)+$/.test(text) ||
+      /^\d+\.\d+[A-Za-z]+$/.test(text) ||
+      /^\d+(?:\.\d+)*[kKmMsS]$/.test(text)
+    ) {
+      return null;
+    }
     var hasSlash = text.indexOf("/") !== -1;
     var base = text.split("/").pop();
-    if (!hasSlash && !STANDALONE_NAMES[base]) {
+    if (!base) {
       return null;
     }
-    if (hasSlash && !/\.[A-Za-z0-9._+-]+$/.test(base) && !STANDALONE_NAMES[base]) {
+    if (!hasSlash && !STANDALONE_NAMES[base] && !EXTENSIONLESS_NAMES[base]) {
       return null;
     }
+    if (hasSlash && !STANDALONE_NAMES[base] && !EXTENSIONLESS_NAMES[base]) {
+      var dotIdx = base.lastIndexOf(".");
+      // Reject trailing dot (mid-wrap prefix like cognitive-brain.) or extensionless dirs (~/cognitive-lead-hq).
+      if (dotIdx === -1 || dotIdx === base.length - 1) {
+        return null;
+      }
+      if (dotIdx === 0) {
+        // Allow dotfiles like /repo/.gitignore or ~/.bashrc when they start with a letter and have no trailing punctuation.
+        if (!/^\.[A-Za-z][A-Za-z0-9._+-]*[A-Za-z0-9]$/.test(base) && !/^\.[A-Za-z]$/.test(base)) {
+          return null;
+        }
+      } else {
+        // Only the final extension after the last dot must start with a letter
+        // and must not end with `-`. Versioned/dated stems such as
+        // openui-1.3.json or jquery-3.7.1.min.js stay valid; foo.test- does not.
+        var ext = base.slice(dotIdx + 1);
+        if (!/^[A-Za-z](?:[A-Za-z0-9_-]{0,14}[A-Za-z0-9])?$/.test(ext)) {
+          return null;
+        }
+      }
+    }
     return { path: text, line: line, column: column, endLine: endLine };
   }

   /**
    * Find file-path links on one logical terminal line.
    * Any scheme:// URI is masked so foreign hosts and web links stay unowned here.
+   * A match is skipped when the next character continues the token or the raw
+   * text ends in `.` or `-`, so a truncated prefix such as /home/u/.cursor
+   * never becomes a link inside /home/u/.cursor/agents/file. PATH_RE already
+   * stops before a sentence-ending period, so See docs/web-shell.md. still
+   * yields docs/web-shell.md.
    *
    * @param {string} line Terminal line text.
    * @returns {Array<{path: string, text: string, start: number, end: number, line: number|null, column: number|null, endLine: number|null}>}
@@ -149,6 +210,12 @@
         raw += suffix[0];
         end += suffix[0].length;
       }
+      // Trailing token boundary: a slash, identifier char, or dangling `.`/`-`
+      // means this match is a directory prefix or mid-wrap fragment, not a file.
+      var nextCh = masked.charAt(end);
+      if (nextCh === "/" || /[A-Za-z0-9_~+-]/.test(nextCh) || /[.-]$/.test(raw)) {
+        continue;
+      }
       // Expand through wrapping punctuation already outside the match.
       var parsed = parsePathToken(raw);
       if (!parsed) {
@@ -222,6 +289,405 @@
     return { x: 0, y: 0 };
   }

+  /**
+   * Strip outer TUI box-drawing borders and trailing right-aligned timestamps
+   * from a terminal row while preserving exact 0-based buffer column indices.
+   *
+   * @param {string} rawText Line text from `bufferLine.translateToString(true)`.
+   * @returns {{ text: string, startCol: number, endCol: number, isBarrier: boolean }}
+   */
+  function sanitizeTuiRow(rawText) {
+    var raw = typeof rawText === "string" ? rawText : "";
+    // Horizontal or corner box-drawing lines always separate TUI widgets/panes.
+    if (!raw || TUI_HORIZONTAL_BARRIER_RE.test(raw)) {
+      return { text: "", startCol: 0, endCol: 0, isBarrier: true };
+    }
+    var left = 0;
+    var right = raw.length;
+    // Skip leading whitespace, optional single vertical box border, and inner padding.
+    while (left < right && /\s/.test(raw.charAt(left))) {
+      left += 1;
+    }
+    if (left < right && TUI_VERTICAL_BORDER_RE.test(raw.charAt(left))) {
+      left += 1;
+      while (left < right && /\s/.test(raw.charAt(left))) {
+        left += 1;
+      }
+    }
+    // Skip trailing whitespace, optional single vertical box border, and inner padding.
+    while (right > left && /\s/.test(raw.charAt(right - 1))) {
+      right -= 1;
+    }
+    if (right > left && TUI_VERTICAL_BORDER_RE.test(raw.charAt(right - 1))) {
+      right -= 1;
+      while (right > left && /\s/.test(raw.charAt(right - 1))) {
+        right -= 1;
+      }
+    }
+    var inner = raw.slice(left, right);
+    // Strip right-aligned TUI message timestamps (e.g. "     3:01 PM") without shifting startCol.
+    var tsMatch = TUI_RIGHT_TIMESTAMP_RE.exec(inner);
+    if (tsMatch) {
+      right = left + tsMatch.index;
+      while (right > left && /\s/.test(raw.charAt(right - 1))) {
+        right -= 1;
+      }
+      inner = raw.slice(left, right);
+    }
+    if (!inner) {
+      return { text: "", startCol: left, endCol: left, isBarrier: true };
+    }
+    return { text: inner, startCol: left, endCol: right, isBarrier: false };
+  }
+
+  /**
+   * Read and sanitize a 0-based terminal buffer row safely.
+   *
+   * @param {object} buffer Active xterm.js buffer (`term.buffer.active`).
+   * @param {number} y 0-based row index.
+   * @returns {{ text: string, startCol: number, endCol: number, isBarrier: boolean } | null}
+   */
+  function readSanitizedRow(buffer, y) {
+    if (!buffer || typeof buffer.getLine !== "function" || y < 0) {
+      return null;
+    }
+    if (typeof buffer.length === "number" && y >= buffer.length) {
+      return null;
+    }
+    var line = buffer.getLine(y);
+    if (!line || typeof line.translateToString !== "function") {
+      return null;
+    }
+    return sanitizeTuiRow(line.translateToString(true));
+  }
+
+  /**
+   * Normalize parsePathToken output to a path string.
+   * The parser returns an object; a bare string is accepted for safety.
+   *
+   * @param {string|{path: string}|null} parsed Parser result.
+   * @returns {string|null}
+   */
+  function pathFromParsed(parsed) {
+    if (typeof parsed === "string") {
+      return parsed;
+    }
+    return (parsed && parsed.path) || null;
+  }
+
+  /**
+   * Attempt to stitch a hard-wrapped TUI file path starting at row `startY`
+   * across up to `TUI_MAX_WRAP_ROWS` contiguous rows (`isWrapped === false`).
+   *
+   * Stops at the first row where the accumulated string validates via
+   * `parsePathToken`, except when the immediately following row starts with a
+   * split extension (`.ext`) or line suffix (`:123`) on a single-token row.
+   * A start row that already ends in a complete valid path, including one
+   * followed by a sentence-ending period, is not stitched onto next-line prose
+   * or another path. A dangling hyphen after a dot, such as foo.test-, is not
+   * a complete path and may still stitch with the next row.
+   *
+   * @param {object} buffer Active xterm.js buffer.
+   * @param {number} startY 0-based candidate start row.
+   * @returns {{ path: string, segments: Array<{ y: number, startCol: number, endCol: number }> } | null}
+   */
+  function stitchTuiWrappedFromRow(buffer, startY) {
+    var row0 = readSanitizedRow(buffer, startY);
+    if (!row0 || row0.isBarrier) {
+      return null;
+    }
+    var tailMatch = /([^\s]+)$/.exec(row0.text);
+    if (!tailMatch) {
+      return null;
+    }
+    var rawTail = tailMatch[1];
+    var leadMatch = TUI_LEAD_WRAP_RE.exec(rawTail);
+    var leadLen = leadMatch ? leadMatch[0].length : 0;
+    var prefix = rawTail.slice(leadLen);
+    // Reject non-file URI schemes such as https:// before checking path prefix syntax.
+    if (/^[a-zA-Z][a-zA-Z0-9+.-]*:\/\//.test(prefix) && !/^file:\/\//i.test(prefix)) {
+      return null;
+    }
+    if (!TUI_PREFIX_START_RE.test(prefix)) {
+      return null;
+    }
+    // If row startY already ends with a complete valid file path (including one
+    // followed by a sentence-ending period such as docs/web-shell.md.), do not
+    // stitch it with next-line prose unless row startY + 1 is a split extension
+    // (.md) or line suffix (:42).
+    var prefixTrimDot = prefix.replace(/\.+$/, "");
+    if (
+      pathFromParsed(parsePathToken(prefix)) ||
+      (prefixTrimDot !== prefix && pathFromParsed(parsePathToken(prefixTrimDot)))
+    ) {
+      var nextRowCheck = readSanitizedRow(buffer, startY + 1);
+      if (
+        !nextRowCheck ||
+        nextRowCheck.isBarrier ||
+        !/^(?:\.[A-Za-z](?:[A-Za-z0-9_-]{0,14}[A-Za-z0-9])?|:\d+(?::\d+)?)(?:$|\s)/.test(nextRowCheck.text)
+      ) {
+        return null;
+      }
+    }
+    var seg0Start = row0.startCol + tailMatch.index + leadLen;
+    var seg0End = seg0Start + prefix.length;
+    var segments = [{ y: startY, startCol: seg0Start, endCol: seg0End }];
+    var combined = prefix;
+    var bestMatch = null;
+
+    for (var offset = 1; offset < TUI_MAX_WRAP_ROWS; offset += 1) {
+      var curY = startY + offset;
+      var curRow = readSanitizedRow(buffer, curY);
+      if (!curRow || curRow.isBarrier) {
+        break;
+      }
+      // Every intermediate row between startY and the final continuation must be
+      // a single uninterrupted path token with no internal whitespace.
+      if (offset > 1) {
+        var prevRow = readSanitizedRow(buffer, curY - 1);
+        if (!prevRow || /\s/.test(prevRow.text)) {
+          break;
+        }
+      }
+      var headMatch = /^([^\s]+)/.exec(curRow.text);
+      if (!headMatch) {
+        break;
+      }
+      var rawHead = headMatch[1];
+      var cleanedHead = rawHead.replace(TUI_TRAIL_WRAP_RE, "");
+      // Reject TUI buttons like [Copy], [Esc], or non-path punctuation tokens.
+      if (!cleanedHead || !TUI_CONT_TOKEN_RE.test(cleanedHead)) {
+        break;
+      }
+      var nextCombined = combined + cleanedHead;
+      var nextSegments = segments.concat([
+        { y: curY, startCol: curRow.startCol, endCol: curRow.startCol + cleanedHead.length },
+      ]);
+      var parsed = parsePathToken(nextCombined);
+      var parsedPath = pathFromParsed(parsed);
+      combined = nextCombined;
+      segments = nextSegments;
+      if (parsedPath) {
+        bestMatch = { path: parsedPath, segments: segments.slice() };
+        // Peek one row ahead only for split extension/line suffixes (e.g. `.md` or `:42`)
+        // when the current row contained only the continuation token.
+        var peekRow = !/\s/.test(curRow.text) ? readSanitizedRow(buffer, curY + 1) : null;
+        if (
+          peekRow &&
+          !peekRow.isBarrier &&
+          /^(?:\.[A-Za-z][A-Za-z0-9]{0,9}|:\d+(?::\d+)?)(?:$|\s)/.test(peekRow.text)
+        ) {
+          continue;
+        }
+        break;
+      }
+    }
+    return bestMatch;
+  }
+
+  /**
+   * Find all TUI box-wrapped file links that include 0-based row `y`.
+   *
+   * @param {object} buffer Active xterm.js buffer.
+   * @param {number} y 0-based row index.
+   * @returns {Array<{ path: string, segments: Array<{ y: number, startCol: number, endCol: number }> }>}
+   */
+  function findTuiWrappedLinksForRow(buffer, y) {
+    var out = [];
+    if (!buffer || y < 0) {
+      return out;
+    }
+    var minStart = Math.max(0, y - (TUI_MAX_WRAP_ROWS - 1));
+    for (var s = minStart; s <= y; s += 1) {
+      var candidate = stitchTuiWrappedFromRow(buffer, s);
+      if (!candidate) {
+        continue;
+      }
+      for (var i = 0; i < candidate.segments.length; i += 1) {
+        if (candidate.segments[i].y === y) {
+          out.push(candidate);
+          break;
+        }
+      }
+    }
+    return out;
+  }
+
+  /**
+   * Resolve a box-wrapped TUI file link at an exact 0-based `(col, y)` buffer cell.
+   *
+   * @param {object} buffer Active xterm.js buffer.
+   * @param {number} col 0-based column index.
+   * @param {number} y 0-based row index.
+   * @returns {{ path: string, segments: Array<{ y: number, startCol: number, endCol: number }> } | null}
+   */
+  function extractTuiWrappedLinkAtCell(buffer, col, y) {
+    if (!buffer || col < 0 || y < 0) {
+      return null;
+    }
+    var matches = findTuiWrappedLinksForRow(buffer, y);
+    for (var i = 0; i < matches.length; i += 1) {
+      var segs = matches[i].segments;
+      for (var j = 0; j < segs.length; j += 1) {
+        if (segs[j].y === y && col >= segs[j].startCol && col < segs[j].endCol) {
+          return matches[i];
+        }
+      }
+    }
+    return null;
+  }
+
+  /**
+   * Resolve any clickable file link at 0-based buffer cell `(col, y)`.
+   * Checks single-line / native `isWrapped` matches first, then falls back to
+   * bounded TUI box-wrap stitching.
+   *
+   * @param {object} buffer Active xterm.js buffer.
+   * @param {number} col 0-based column index.
+   * @param {number} y 0-based row index.
+   * @returns {{ path: string, segments: Array<{ y: number, startCol: number, endCol: number }> } | null}
+   */
+  function findFileLinkAtCell(buffer, col, y) {
+    if (!buffer || col < 0 || y < 0) {
+      return null;
+    }
+    // 1. Check standard single-line and xterm isWrapped links first.
+    var joined = joinWrappedBufferLines(buffer, y);
+    if (joined && joined.text) {
+      var links = extractFileLinksFromLine(joined.text);
+      for (var i = 0; i < links.length; i += 1) {
+        var link = links[i];
+        var startPt = mapOffsetToBufferPoint(joined, link.start);
+        var endPt = mapOffsetToBufferPoint(joined, link.end - 1);
+        if (!startPt || !endPt) {
+          continue;
+        }
+        // A directory prefix such as /home/u/.cursor must not hide a wrapped file path.
+        var after = joined.text.charAt(link.end);
+        if (after === "/" || /[.-]$/.test(link.text)) {
+          continue;
+        }
+        var inRange =
+          (y > startPt.y || (y === startPt.y && col >= startPt.x)) &&
+          (y < endPt.y || (y === endPt.y && col <= endPt.x));
+        if (inRange) {
+          return {
+            path: link.path,
+            segments: [
+              {
+                y: y,
+                startCol: y === startPt.y ? startPt.x : 0,
+                endCol: y === endPt.y ? endPt.x + 1 : col + 1,
+              },
+            ],
+          };
+        }
+      }
+    }
+    // 2. Fallback to bounded TUI hard-wrap stitching (`isWrapped === false`).
+    return extractTuiWrappedLinkAtCell(buffer, col, y);
+  }
+
+  /**
+   * Map a browser client point onto a 0-based buffer cell.
+   * Uses public terminal geometry only. Out-of-bounds or invalid geometry returns null.
+   *
+   * @param {object} term xterm.js terminal.
+   * @param {object} screenEl Element whose bounding rect covers the cell grid.
+   * @param {number} clientX Pointer x in viewport pixels.
+   * @param {number} clientY Pointer y in viewport pixels.
+   * @returns {{ col: number, y: number, viewRow: number } | null}
+   */
+  function clientPointToBufferCell(term, screenEl, clientX, clientY) {
+    if (!term || !screenEl || typeof screenEl.getBoundingClientRect !== "function") {
+      return null;
+    }
+    var cols = term.cols;
+    var rows = term.rows;
+    if (!(cols > 0) || !(rows > 0) || typeof clientX !== "number" || typeof clientY !== "number") {
+      return null;
+    }
+    var rect = screenEl.getBoundingClientRect();
+    if (!rect || !(rect.width > 0) || !(rect.height > 0)) {
+      return null;
+    }
+    var right = typeof rect.right === "number" ? rect.right : rect.left + rect.width;
+    var bottom = typeof rect.bottom === "number" ? rect.bottom : rect.top + rect.height;
+    // Edges are exclusive so a point on the far border is outside the grid.
+    if (clientX < rect.left || clientX >= right || clientY < rect.top || clientY >= bottom) {
+      return null;
+    }
+    var col = Math.floor((clientX - rect.left) / (rect.width / cols));
+    var viewRow = Math.floor((clientY - rect.top) / (rect.height / rows));
+    if (col < 0 || col >= cols || viewRow < 0 || viewRow >= rows) {
+      return null;
+    }
+    var viewportY = 0;
+    if (term.buffer && term.buffer.active && typeof term.buffer.active.viewportY === "number") {
+      viewportY = term.buffer.active.viewportY || 0;
+    }
+    return { col: col, y: viewportY + viewRow, viewRow: viewRow };
+  }
+
+  /**
+   * Locate the xterm screen element, falling back to the terminal root.
+   *
+   * @param {object} term xterm.js terminal.
+   * @returns {object|null}
+   */
+  function getTermScreenEl(term) {
+    return (
+      (term && term.element && typeof term.element.querySelector === "function" && term.element.querySelector(".xterm-screen")) ||
+      (term && term.element) ||
+      null
+    );
+  }
+
+  /**
+   * Return true when the event belongs to the terminal screen and not the toast or drawer.
+   * When the DOM exposes contains(), an overlay target outside screenEl never falls
+   * through to bounding-rect geometry, so sidebar and mobile-bar clicks stay unowned.
+   *
+   * @param {object} ev Browser mouse event.
+   * @param {object} screenEl Terminal screen element.
+   * @returns {boolean}
+   */
+  function isEventInScreen(ev, screenEl) {
+    if (!ev || !screenEl) {
+      return false;
+    }
+    var node = ev.target;
+    while (node) {
+      if (node.id === "clws-filelinks-toast" || node.id === "clws-filelinks-drawer") {
+        return false;
+      }
+      node = node.parentNode;
+    }
+    if (ev.target) {
+      if (ev.target === screenEl) {
+        return true;
+      }
+      // When the DOM supports contains(), an element outside screenEl (such as the
+      // overlaid sidebar or mobile toolbar) must never fall through to rect geometry.
+      if (typeof screenEl.contains === "function") {
+        return screenEl.contains(ev.target);
+      }
+    }
+    if (
+      typeof screenEl.getBoundingClientRect === "function" &&
+      typeof ev.clientX === "number" &&
+      typeof ev.clientY === "number"
+    ) {
+      var rect = screenEl.getBoundingClientRect();
+      var right = typeof rect.right === "number" ? rect.right : rect.left + rect.width;
+      var bottom = typeof rect.bottom === "number" ? rect.bottom : rect.top + rect.height;
+      if (ev.clientX >= rect.left && ev.clientX < right && ev.clientY >= rect.top && ev.clientY < bottom) {
+        return true;
+      }
+    }
+    return false;
+  }
+
   /**
    * Format a byte count for the preview drawer header.
    *
@@ -258,6 +724,12 @@
     var toastTimer = null;
     var toastPaused = false;
     var toastPersistent = false;
+    var boundTerm = null;
+    var lastHandledClick = null;
+    var pendingCaptureClick = null;
+    var pendingShiftClick = null;
+    var suppressNextClickUntil = 0;
+    var captureBound = false;

     function ensureStyle() {
       if (doc.getElementById("clws-filelinks-style")) {
@@ -280,10 +752,13 @@
       }
     }

-    function button(label, onClick) {
+    function button(label, onClick, className) {
       var btn = doc.createElement("button");
       btn.type = "button";
       btn.textContent = label;
+      if (className) {
+        btn.className = className;
+      }
       btn.addEventListener("click", onClick);
       return btn;
     }
@@ -360,7 +835,7 @@
       // Keep the status text on the toast itself so assistive tech and tests can read it.
       toast.textContent = message;
       (actions || []).forEach(function (action) {
-        toast.appendChild(button(action.label, action.onClick));
+        toast.appendChild(button(action.label, action.onClick, action.className));
       });
       toast.hidden = false;
       toastPersistent = !!(options && options.persist);
@@ -436,6 +911,38 @@
       drawerOpen = true;
     }

+    /**
+     * Show a persistent file-read error with Copy path and Dismiss actions.
+     * Buttons are created with createElement and textContent only.
+     *
+     * @param {string} message Server or transport error text.
+     * @param {string} rawPath Path the operator clicked.
+     */
+    function showFileErrorToast(message, rawPath) {
+      showToast(
+        String(message || "File read failed"),
+        [
+          {
+            label: "Copy path",
+            className: "wsfl-toast-btn wsfl-toast-copy-path",
+            onClick: function () {
+              copyText(rawPath).then(function (copied) {
+                if (copied) {
+                  showToast("Copied path: " + String(rawPath || ""));
+                }
+              });
+            },
+          },
+          {
+            label: "Dismiss",
+            className: "wsfl-toast-btn wsfl-toast-dismiss",
+            onClick: hideToast,
+          },
+        ],
+        { persist: true }
+      );
+    }
+
     function copyText(text) {
       var value = String(text || "");
       function execFallback() {
@@ -541,9 +1048,7 @@
             return;
           }
           if (payload.error) {
-            showToast(String(payload.error), [{ label: "Dismiss", onClick: hideToast }], {
-              persist: true,
-            });
+            showFileErrorToast(String(payload.error), path);
             return;
           }
           lastPayload = payload;
@@ -571,10 +1076,41 @@
           if (seq !== activeRequestSeq) {
             return;
           }
-          showToast("File links require the web-shell proxy");
+          // Network failures still name the proxy and offer the clicked path.
+          showFileErrorToast("File links require the web-shell proxy", path);
         });
     }

+    /**
+     * Copy or preview one file link, dropping a Linkifier activate that repeats
+     * a capture-handled click on the same path within 250 ms.
+     *
+     * @param {object} ev Browser event, if any.
+     * @param {string} filePath Clicked path.
+     * @param {boolean} openPreview True for Alt preview.
+     * @param {string} source `capture` or `activate`.
+     */
+    function triggerFileLink(ev, filePath, openPreview, source) {
+      var now = Date.now();
+      var origin = source || "capture";
+      // Existing double-activate race tests must still issue two fetches.
+      // Dedup only suppresses Linkifier after this script already handled the click.
+      if (
+        origin === "activate" &&
+        lastHandledClick &&
+        lastHandledClick.source === "capture" &&
+        lastHandledClick.path === filePath &&
+        now - lastHandledClick.ts < 250
+      ) {
+        return;
+      }
+      lastHandledClick = { path: filePath, ts: now, source: origin };
+      if (ev && typeof ev.preventDefault === "function") {
+        ev.preventDefault();
+      }
+      requestFile(filePath, !!openPreview);
+    }
+
     function handleFileLinkClick(event, path) {
       if (event && typeof event.preventDefault === "function") {
         event.preventDefault();
@@ -619,23 +1155,186 @@
                   end: { x: end.x + 1, y: end.y + 1 },
                 },
                 activate: function (event) {
-                  handleFileLinkClick(event, link.path);
+                  triggerFileLink(event, link.path, Boolean(event && event.altKey), "activate");
                 },
               };
             });
+            // Desktop hover underlines also cover hard-wrapped TUI rows.
+            var tuiLinks = findTuiWrappedLinksForRow(active, y);
+            for (var t = 0; t < tuiLinks.length; t += 1) {
+              var match = tuiLinks[t];
+              for (var s = 0; s < match.segments.length; s += 1) {
+                var seg = match.segments[s];
+                if (seg.y !== y) {
+                  continue;
+                }
+                // Drop a TUI segment already covered by a single-line link on this row.
+                var overlapsSingle = false;
+                for (var f = 0; f < found.length; f += 1) {
+                  var existing = found[f];
+                  if (!existing || !existing.range || !existing.range.start || !existing.range.end) {
+                    continue;
+                  }
+                  if (existing.range.start.y !== seg.y + 1 || existing.range.end.y !== seg.y + 1) {
+                    continue;
+                  }
+                  var segStart = seg.startCol + 1;
+                  var segEnd = seg.endCol;
+                  if (existing.range.start.x <= segEnd && segStart <= existing.range.end.x) {
+                    overlapsSingle = true;
+                    break;
+                  }
+                }
+                if (overlapsSingle) {
+                  continue;
+                }
+                found.push({
+                  text: match.path,
+                  range: {
+                    start: { x: seg.startCol + 1, y: seg.y + 1 },
+                    end: { x: seg.endCol, y: seg.y + 1 },
+                  },
+                  activate: (function (linkPath) {
+                    return function (event) {
+                      triggerFileLink(event, linkPath, Boolean(event && event.altKey), "activate");
+                    };
+                  })(match.path),
+                });
+              }
+            }
             callback(found.length ? found : undefined);
           },
         });
       }
     }

-    function pollTerm() {
+    /**
+     * Bind window.term once. Safe to call from the poller or the first click.
+     *
+     * @returns {boolean} True when a terminal is bound.
+     */
+    function ensureTermBound() {
+      if (boundTerm) {
+        return true;
+      }
       if (win.term && win.term.options) {
-        bindTerm(win.term);
+        boundTerm = win.term;
+        bindTerm(boundTerm);
+        return true;
+      }
+      return false;
+    }
+
+    function clearPendingCapture() {
+      pendingCaptureClick = null;
+      pendingShiftClick = null;
+      suppressNextClickUntil = 0;
+    }
+
+    function stopMouseEvent(ev) {
+      if (!ev) {
         return;
       }
-      if (pollCount++ < 50) {
-        win.setTimeout(pollTerm, 100);
+      if (typeof ev.preventDefault === "function") {
+        ev.preventDefault();
+      }
+      if (typeof ev.stopPropagation === "function") {
+        ev.stopPropagation();
+      }
+      if (typeof ev.stopImmediatePropagation === "function") {
+        ev.stopImmediatePropagation();
+      }
+    }
+
+    function onCaptureMouseDown(ev) {
+      // Lazy bind covers the case where the 60s poll has not seen window.term yet.
+      ensureTermBound();
+      if (!boundTerm || !ev || ev.button !== 0 || ev.ctrlKey || ev.metaKey) {
+        return;
+      }
+      var screenEl = getTermScreenEl(boundTerm);
+      if (!isEventInScreen(ev, screenEl)) {
+        return;
+      }
+      var cell = clientPointToBufferCell(boundTerm, screenEl, ev.clientX, ev.clientY);
+      if (!cell) {
+        return;
+      }
+      var hit = findFileLinkAtCell(boundTerm.buffer && boundTerm.buffer.active, cell.col, cell.y);
+      if (!hit) {
+        // Non-file cells, timestamps, and TUI buttons pass straight through.
+        return;
+      }
+      if (ev.shiftKey) {
+        // Leave Shift+Drag selection intact. Copy happens on mouseup only if nothing was selected.
+        pendingShiftClick = {
+          path: hit.path,
+          startX: ev.clientX,
+          startY: ev.clientY,
+          altKey: Boolean(ev.altKey),
+          ts: Date.now(),
+        };
+        return;
+      }
+      // Plain click and Alt+Click must not reach a mouse-reporting PTY.
+      stopMouseEvent(ev);
+      pendingCaptureClick = {
+        path: hit.path,
+        startX: ev.clientX,
+        startY: ev.clientY,
+        altKey: Boolean(ev.altKey),
+        ts: Date.now(),
+      };
+    }
+
+    function onCaptureMouseUp(ev) {
+      if (pendingCaptureClick) {
+        var pending = pendingCaptureClick;
+        pendingCaptureClick = null;
+        stopMouseEvent(ev);
+        suppressNextClickUntil = Date.now() + 300;
+        var fresh = Date.now() - pending.ts <= 5000;
+        var dx = ev.clientX - pending.startX;
+        var dy = ev.clientY - pending.startY;
+        // Movement of 6px or more is a drag, not a click.
+        if (fresh && dx * dx + dy * dy < 36) {
+          triggerFileLink(ev, pending.path, pending.altKey, "capture");
+        }
+        return;
+      }
+      if (pendingShiftClick) {
+        var shiftPending = pendingShiftClick;
+        pendingShiftClick = null;
+        var shiftFresh = Date.now() - shiftPending.ts <= 5000;
+        var sdx = ev.clientX - shiftPending.startX;
+        var sdy = ev.clientY - shiftPending.startY;
+        var selected =
+          boundTerm && typeof boundTerm.getSelection === "function" && boundTerm.getSelection();
+        if (shiftFresh && sdx * sdx + sdy * sdy < 36 && !selected) {
+          triggerFileLink(ev, shiftPending.path, shiftPending.altKey, "capture");
+        }
+      }
+    }
+
+    function onCaptureClick(ev) {
+      if (!suppressNextClickUntil || Date.now() > suppressNextClickUntil) {
+        return;
+      }
+      var screenEl = getTermScreenEl(boundTerm);
+      if (!isEventInScreen(ev, screenEl)) {
+        return;
+      }
+      suppressNextClickUntil = 0;
+      stopMouseEvent(ev);
+    }
+
+    function pollTerm() {
+      if (ensureTermBound()) {
+        return;
+      }
+      // 300 tries at 200 ms covers a slow ttyd Terminal construction (60 s).
+      if (pollCount++ < 300) {
+        win.setTimeout(pollTerm, 200);
       }
     }

@@ -651,6 +1350,16 @@
       }
     });

+    if (!captureBound && doc && typeof doc.addEventListener === "function") {
+      captureBound = true;
+      doc.addEventListener("mousedown", onCaptureMouseDown, true);
+      doc.addEventListener("mouseup", onCaptureMouseUp, true);
+      doc.addEventListener("click", onCaptureClick, true);
+    }
+    if (typeof win.addEventListener === "function") {
+      win.addEventListener("blur", clearPendingCapture);
+    }
+
     pollTerm();
   }

@@ -662,6 +1371,11 @@
     mapOffsetToBufferPoint: mapOffsetToBufferPoint,
     formatByteSize: formatByteSize,
     installFileLinks: installFileLinks,
+    sanitizeTuiRow: sanitizeTuiRow,
+    extractTuiWrappedLinkAtCell: extractTuiWrappedLinkAtCell,
+    findTuiWrappedLinksForRow: findTuiWrappedLinksForRow,
+    findFileLinkAtCell: findFileLinkAtCell,
+    clientPointToBufferCell: clientPointToBufferCell,
   };

   if (typeof module !== "undefined" && module.exports) {
diff --git a/tests/test_web_shell.py b/tests/test_web_shell.py
index e2339cf..f29a820 100644
--- a/tests/test_web_shell.py
+++ b/tests/test_web_shell.py
@@ -5391,3 +5391,608 @@ async function runBrowser(options) {
     assert res.returncode == 0, f"filelinks matrix failed: {res.stdout}\n{res.stderr}"
     assert "FILELINKS_NODE_MATRIX_OK" in res.stdout

+
+def test_filelinks_tilde_and_tui_box_wrap_matrix() -> None:
+    """Tilde paths, TUI box wraps, and buffer-cell mapping for file links."""
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    assert FILELINKS_JS.is_file(), "scripts/web-shell-filelinks.js missing"
+    node_script = r"""
+const assert = require("assert");
+const api = require(process.argv[1]);
+
+function pathsOf(line) {
+  return api.extractFileLinksFromLine(line).map((item) => item.path);
+}
+
+// Happy: leading ~/ stays on the recognized path.
+const tilde = api.extractFileLinksFromLine("  ~/.cursor/agents/cognitive-brain.md");
+assert.strictEqual(tilde.length, 1);
+assert.strictEqual(tilde[0].path, "~/.cursor/agents/cognitive-brain.md");
+
+// Happy: live single-line relative path beside a right-aligned timestamp.
+const live = api.extractFileLinksFromLine(
+  "  context-reports/task564_giftradar_blocker_discovery.md   1:45 PM"
+);
+assert.strictEqual(live.length, 1);
+assert.strictEqual(live[0].path, "context-reports/task564_giftradar_blocker_discovery.md");
+
+function makeBuffer(rows) {
+  return {
+    length: rows.length,
+    getLine(index) {
+      const row = rows[index];
+      if (!row) return undefined;
+      return {
+        isWrapped: row.isWrapped,
+        translateToString() { return row.text; },
+      };
+    },
+  };
+}
+
+const wrapPath = "tasks/qa/501-web-shell-file-links-and-brain-viewer-composer.md";
+const wrapBuf = makeBuffer([
+  { text: "  tasks/qa/501-web-shell-file-links-     3:01 PM", isWrapped: false },
+  { text: "  and-brain-viewer-composer.md", isWrapped: false },
+  { text: "  ready for the external Brain.", isWrapped: false },
+]);
+assert.strictEqual(api.findFileLinkAtCell(wrapBuf, 5, 0).path, wrapPath);
+assert.strictEqual(api.findFileLinkAtCell(wrapBuf, 10, 1).path, wrapPath);
+assert.strictEqual(api.findFileLinkAtCell(wrapBuf, 43, 0), null);
+assert.strictEqual(api.findFileLinkAtCell(wrapBuf, 4, 2), null);
+
+const absPath = "/home/mohammad/cognitive-lead-hq/tasks/qa/501-web-shell-file-links-and-brain-viewer-composer.md";
+const popupBuf = makeBuffer([
+  { text: "┌───────────────────────────────────────────────────────────────┐", isWrapped: false },
+  { text: "│ Can't open files without a display                            │", isWrapped: false },
+  { text: "│ /home/mohammad/cognitive-lead-hq/tasks/qa/501-                │", isWrapped: false },
+  { text: "│ web-shell-file-links-and-brain-viewer-composer                │", isWrapped: false },
+  { text: "│ .md                                                           │", isWrapped: false },
+  { text: "│ [Copy]  [Esc]                                                 │", isWrapped: false },
+  { text: "└───────────────────────────────────────────────────────────────┘", isWrapped: false },
+]);
+assert.strictEqual(api.findFileLinkAtCell(popupBuf, 10, 2).path, absPath);
+assert.strictEqual(api.findFileLinkAtCell(popupBuf, 10, 3).path, absPath);
+assert.strictEqual(api.findFileLinkAtCell(popupBuf, 3, 4).path, absPath);
+assert.strictEqual(api.findFileLinkAtCell(popupBuf, 10, 1), null);
+assert.strictEqual(api.findFileLinkAtCell(popupBuf, 4, 5), null);
+assert.strictEqual(api.findFileLinkAtCell(popupBuf, 12, 5), null);
+
+const dotPath = "/home/mohammad/.cursor/agents/cognitive-brain.md";
+const dotBuf = makeBuffer([
+  { text: "│ /home/mohammad/.cursor/agents/cognitive-brain.                │", isWrapped: false },
+  { text: "│ md                                                            │", isWrapped: false },
+]);
+assert.strictEqual(api.findFileLinkAtCell(dotBuf, 20, 0).path, dotPath);
+assert.strictEqual(api.findFileLinkAtCell(dotBuf, 2, 1).path, dotPath);
+
+const proseBuf = makeBuffer([
+  { text: "  and the restarted lint server", isWrapped: false },
+  { text: "  exports the 11 task types.", isWrapped: false },
+]);
+assert.strictEqual(api.findFileLinkAtCell(proseBuf, 4, 0), null);
+assert.strictEqual(api.findFileLinkAtCell(proseBuf, 4, 1), null);
+
+const dash = "main ~/cognitive-lead-hq 113k / 256k | [Dashboard]";
+assert.deepStrictEqual(pathsOf(dash), []);
+const dashBuf = makeBuffer([{ text: dash, isWrapped: false }]);
+for (let col = 0; col < dash.length; col += 1) {
+  assert.strictEqual(api.findFileLinkAtCell(dashBuf, col, 0), null);
+}
+assert.deepStrictEqual(
+  pathsOf("Context compacted: 218.3k -> 51.1k tokens (19.2s) Thought for 3.0s"),
+  []
+);
+assert.deepStrictEqual(pathsOf("https://shell.surfshield.org/tasks/qa/501-test.md"), []);
+
+const mapped = api.clientPointToBufferCell(
+  { cols: 80, rows: 24, buffer: { active: { viewportY: 100 } } },
+  { getBoundingClientRect: () => ({ left: 10, top: 20, width: 800, height: 480, right: 810, bottom: 500 }) },
+  115,
+  65
+);
+assert.deepStrictEqual(mapped, { col: 10, y: 102, viewRow: 2 });
+const rectEl = {
+  getBoundingClientRect: () => ({ left: 10, top: 20, width: 800, height: 480, right: 810, bottom: 500 }),
+};
+const termGeo = { cols: 80, rows: 24, buffer: { active: { viewportY: 100 } } };
+assert.strictEqual(api.clientPointToBufferCell(termGeo, rectEl, 5, 65), null);
+assert.strictEqual(api.clientPointToBufferCell(termGeo, rectEl, 810, 65), null);
+assert.strictEqual(api.clientPointToBufferCell(termGeo, rectEl, 115, 500), null);
+
+// V1: Versioned/dated filenames pass; numeric final extensions stay rejected.
+assert.deepStrictEqual(pathsOf("  config/openui-1.3.json"), ["config/openui-1.3.json"]);
+assert.deepStrictEqual(pathsOf("  vendor/jquery-3.7.1.min.js"), ["vendor/jquery-3.7.1.min.js"]);
+assert.deepStrictEqual(pathsOf("  logs/app.2026.12.24.log"), ["logs/app.2026.12.24.log"]);
+assert.deepStrictEqual(pathsOf("  foo/bar.123 foo/19.2s foo/9.104.2"), []);
+
+// V2a: Complete file paths must never stitch with next-line prose or next-line file paths.
+const completeThenProse = makeBuffer([
+  { text: "  Edited scripts/web-shell.sh", isWrapped: false },
+  { text: "  is now ready.", isWrapped: false },
+]);
+assert.strictEqual(api.findFileLinkAtCell(completeThenProse, 10, 0).path, "scripts/web-shell.sh");
+assert.strictEqual(api.findFileLinkAtCell(completeThenProse, 2, 1), null);
+assert.deepStrictEqual(api.findTuiWrappedLinksForRow(completeThenProse, 0), []);
+assert.deepStrictEqual(api.findTuiWrappedLinksForRow(completeThenProse, 1), []);
+
+const adjacentFiles = makeBuffer([
+  { text: "  docs/web-shell.md", isWrapped: false },
+  { text: "  scripts/README.md", isWrapped: false },
+]);
+assert.deepStrictEqual(api.findTuiWrappedLinksForRow(adjacentFiles, 0), []);
+assert.deepStrictEqual(api.findTuiWrappedLinksForRow(adjacentFiles, 1), []);
+assert.strictEqual(api.findFileLinkAtCell(adjacentFiles, 4, 0).path, "docs/web-shell.md");
+assert.strictEqual(api.findFileLinkAtCell(adjacentFiles, 4, 1).path, "scripts/README.md");
+
+// V2b: Truncated dot-directory prefix inside a box-wrapped path must never match as a link.
+assert.deepStrictEqual(
+  pathsOf("│ /home/mohammad/.cursor/agents/cognitive-brain.                │"),
+  []
+);
+
+// V4: Sentence-ending periods stay clickable and must not stitch onto the next line.
+assert.deepStrictEqual(pathsOf("See docs/web-shell.md."), ["docs/web-shell.md"]);
+assert.deepStrictEqual(pathsOf("Updated scripts/web-shell-filelinks.js."), ["scripts/web-shell-filelinks.js"]);
+assert.deepStrictEqual(pathsOf("Check config/openui-1.3.json."), ["config/openui-1.3.json"]);
+assert.deepStrictEqual(pathsOf("  /repo/.gitignore and src/main.c"), ["/repo/.gitignore", "src/main.c"]);
+
+const periodThenProse = makeBuffer([
+  { text: "  See docs/web-shell.md.", isWrapped: false },
+  { text: "  Restart OpenCode.", isWrapped: false },
+]);
+assert.strictEqual(api.findFileLinkAtCell(periodThenProse, 8, 0).path, "docs/web-shell.md");
+assert.strictEqual(api.findFileLinkAtCell(periodThenProse, 4, 1), null);
+assert.deepStrictEqual(api.findTuiWrappedLinksForRow(periodThenProse, 0), []);
+assert.deepStrictEqual(api.findTuiWrappedLinksForRow(periodThenProse, 1), []);
+
+// V4: A hyphenated wrap after a dot (foo.test- + runner.js) stitches cleanly.
+const hyphenAfterDot = makeBuffer([
+  { text: "  tasks/qa/foo.test-", isWrapped: false },
+  { text: "  runner.js", isWrapped: false },
+]);
+assert.strictEqual(api.findFileLinkAtCell(hyphenAfterDot, 6, 0).path, "tasks/qa/foo.test-runner.js");
+assert.strictEqual(api.findFileLinkAtCell(hyphenAfterDot, 4, 1).path, "tasks/qa/foo.test-runner.js");
+
+console.log("FILELINKS_TUI_WRAP_MATRIX_OK");
+"""
+    res = subprocess.run(
+        ["node", "-e", node_script, str(FILELINKS_JS)],
+        capture_output=True,
+        text=True,
+        timeout=20,
+        check=False,
+    )
+    assert res.returncode == 0, f"filelinks TUI wrap matrix failed: {res.stdout}\n{res.stderr}"
+    assert "FILELINKS_TUI_WRAP_MATRIX_OK" in res.stdout
+
+
+def test_filelinks_capture_phase_mouse_intercept_and_lazy_bind() -> None:
+    """Capture-phase mouse intercept, lazy bind, dedup, and error toast actions."""
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    assert FILELINKS_JS.is_file(), "scripts/web-shell-filelinks.js missing"
+    node_script = r"""
+const assert = require("assert");
+const fs = require("fs");
+const vm = require("vm");
+
+function makeEl(tag) {
+  const el = {
+    tagName: String(tag).toUpperCase(),
+    id: "",
+    className: "",
+    hidden: false,
+    textContent: "",
+    children: [],
+    attributes: {},
+    style: {},
+    listeners: {},
+    parentNode: null,
+    setAttribute(k, v) { this.attributes[k] = String(v); if (k === "id") this.id = String(v); },
+    getAttribute(k) { return this.attributes[k] == null ? null : this.attributes[k]; },
+    appendChild(child) { child.parentNode = this; this.children.push(child); return child; },
+    removeChild(child) { this.children = this.children.filter((c) => c !== child); child.parentNode = null; },
+    addEventListener(type, fn, capture) {
+      (this.listeners[type] = this.listeners[type] || []).push({ fn, capture: !!capture });
+    },
+    contains(node) {
+      if (node === this) return true;
+      return (this.children || []).some((child) => child.contains && child.contains(node));
+    },
+    querySelector(sel) { return this.querySelectorAll(sel)[0] || null; },
+    querySelectorAll(sel) {
+      const out = [];
+      const walk = (node) => {
+        (node.children || []).forEach((child) => {
+          if (sel.charAt(0) === "#" && child.id === sel.slice(1)) out.push(child);
+          if (sel.charAt(0) === "." && String(child.className).split(/\s+/).includes(sel.slice(1))) out.push(child);
+          if (sel === String(child.tagName).toLowerCase()) out.push(child);
+          walk(child);
+        });
+      };
+      walk(this);
+      return out;
+    },
+    click() {
+      (this.listeners.click || []).forEach((entry) => entry.fn({ preventDefault() {}, stopPropagation() {} }));
+    },
+  };
+  return el;
+}
+
+function makeBuffer(rows) {
+  return {
+    length: rows.length,
+    viewportY: 10,
+    getLine(index) {
+      const row = rows[index];
+      if (!row) return undefined;
+      return {
+        isWrapped: !!row.isWrapped,
+        translateToString() { return row.text; },
+      };
+    },
+  };
+}
+
+function invoke(list, ev, captureOnly) {
+  (list || []).forEach((entry) => {
+    if (ev._immediate) return;
+    if (captureOnly === true && !entry.capture) return;
+    if (captureOnly === false && entry.capture) return;
+    entry.fn(ev);
+  });
+}
+
+async function boot(options) {
+  const body = makeEl("body");
+  const docListeners = {};
+  const document = {
+    body,
+    head: makeEl("head"),
+    createElement: (tag) => makeEl(tag),
+    getElementById(id) {
+      if (body.id === id) return body;
+      return body.querySelector("#" + id);
+    },
+    addEventListener(type, fn, capture) {
+      (docListeners[type] = docListeners[type] || []).push({ fn, capture: !!capture });
+    },
+  };
+  const screenEl = makeEl("div");
+  screenEl.className = "xterm-screen";
+  screenEl.getBoundingClientRect = () => ({
+    left: 0, top: 0, width: 800, height: 480, right: 800, bottom: 480,
+  });
+  const mouse = { mousedown: 0, mouseup: 0, click: 0 };
+  ["mousedown", "mouseup", "click"].forEach((type) => {
+    screenEl.addEventListener(type, () => { mouse[type] += 1; }, false);
+  });
+  const termEl = makeEl("div");
+  termEl.appendChild(screenEl);
+  termEl.querySelector = (sel) => (sel === ".xterm-screen" ? screenEl : null);
+
+  const rows = [];
+  for (let i = 0; i < 10; i += 1) rows.push({ text: "", isWrapped: false });
+  rows.push({ text: "  tasks/qa/501-web-shell-file-links-     3:01 PM", isWrapped: false });
+  rows.push({ text: "  and-brain-viewer-composer.md", isWrapped: false });
+  rows.push({ text: "  ready for the external Brain.", isWrapped: false });
+  rows.push({ text: "│ [Copy]  [Esc]                                                 │", isWrapped: false });
+  rows.push({ text: "  ~/.cursor/agents/cognitive-brain.md", isWrapped: false });
+  rows.push({ text: "│ /home/mohammad/.cursor/agents/cognitive-brain.                │", isWrapped: false });
+  rows.push({ text: "│ md                                                            │", isWrapped: false });
+  const buffer = makeBuffer(rows);
+
+  const fetches = [];
+  const writes = [];
+  const providers = [];
+  let focusCount = 0;
+  let selection = "";
+  const term = {
+    cols: 80,
+    rows: 24,
+    options: {},
+    element: termEl,
+    buffer: { active: buffer },
+    registerLinkProvider(provider) { providers.push(provider); return { dispose() {} }; },
+    focus() { focusCount += 1; },
+    getSelection() { return selection; },
+  };
+
+  const winListeners = {};
+  const win = {
+    term: options.deferTerm ? undefined : term,
+    location: { origin: "http://127.0.0.1:7681" },
+    setTimeout,
+    clearTimeout,
+    addEventListener(type, fn) {
+      (winListeners[type] = winListeners[type] || []).push(fn);
+    },
+  };
+
+  function dispatch(type, props) {
+    const ev = Object.assign({
+      type,
+      button: 0,
+      clientX: 55,
+      clientY: 10,
+      shiftKey: false,
+      altKey: false,
+      ctrlKey: false,
+      metaKey: false,
+      target: screenEl,
+      defaultPrevented: false,
+      _stopped: false,
+      _immediate: false,
+      preventDefault() { this.defaultPrevented = true; },
+      stopPropagation() { this._stopped = true; },
+      stopImmediatePropagation() { this._stopped = true; this._immediate = true; },
+    }, props || {});
+    invoke(docListeners[type], ev, true);
+    if (ev._stopped) return ev;
+    // Overlay nodes sit outside screenEl; deliver the event to the real target.
+    if (ev.target && ev.target !== screenEl && ev.target.listeners) {
+      invoke(ev.target.listeners[type], ev, true);
+      if (ev._stopped) return ev;
+      invoke(ev.target.listeners[type], ev, false);
+      if (ev._stopped) return ev;
+    }
+    invoke(termEl.listeners[type], ev, true);
+    if (ev._stopped) return ev;
+    invoke(screenEl.listeners[type], ev, null);
+    if (ev._stopped) return ev;
+    invoke(termEl.listeners[type], ev, false);
+    if (ev._stopped) return ev;
+    invoke(docListeners[type], ev, false);
+    return ev;
+  }
+
+  const sandbox = {
+    window: win,
+    document,
+    navigator: {
+      clipboard: {
+        writeText(text) { writes.push(text); return Promise.resolve(); },
+      },
+    },
+    fetch(url, init) {
+      fetches.push({ url, init });
+      return options.fetchImpl(url, init, fetches.length);
+    },
+    console,
+    setTimeout,
+    clearTimeout,
+    Promise,
+    URL,
+    module: undefined,
+  };
+  sandbox.globalThis = sandbox;
+  sandbox.window.document = document;
+  sandbox.window.fetch = sandbox.fetch;
+  sandbox.window.navigator = sandbox.navigator;
+  sandbox.window.location = win.location;
+  sandbox.window.addEventListener = win.addEventListener;
+  vm.createContext(sandbox);
+  vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox, { filename: "web-shell-filelinks.js" });
+
+  if (!options.deferTerm) {
+    await new Promise((r) => setTimeout(r, 30));
+    assert.ok(providers.length >= 1, "link provider registered");
+  }
+
+  // Buffer row 10 is viewport row 0 when viewportY is 10. Cell size is 10x20.
+  function pointFor(col, bufferY) {
+    const viewRow = bufferY - 10;
+    return { clientX: col * 10 + 4, clientY: viewRow * 20 + 8 };
+  }
+
+  return {
+    document, term, providers, fetches, writes, mouse, dispatch, pointFor, win, sandbox,
+    setSelection(value) { selection = value; },
+    focusCount() { return focusCount; },
+    docListeners,
+  };
+}
+
+const okFetch = async () => ({
+  ok: true,
+  status: 200,
+  headers: { get: () => "application/json" },
+  json: async () => ({
+    path: "tasks/qa/501-web-shell-file-links-and-brain-viewer-composer.md",
+    abs_path: "/repo/tasks/qa/501-web-shell-file-links-and-brain-viewer-composer.md",
+    size_bytes: 11,
+    line_count: 1,
+    content: "file body",
+  }),
+  text: async () => "",
+});
+
+(async () => {
+  const wrapPath = "tasks/qa/501-web-shell-file-links-and-brain-viewer-composer.md";
+
+  // Happy: plain click on a box-wrapped file cell never reaches MouseService and copies once.
+  {
+    const env = await boot({ fetchImpl: okFetch });
+    const pt = env.pointFor(5, 10);
+    env.dispatch("mousedown", pt);
+    env.dispatch("mouseup", pt);
+    env.dispatch("click", pt);
+    await new Promise((r) => setTimeout(r, 30));
+    assert.strictEqual(env.mouse.mousedown, 0);
+    assert.strictEqual(env.mouse.mouseup, 0);
+    assert.strictEqual(env.mouse.click, 0);
+    assert.strictEqual(env.fetches.length, 1);
+    assert.strictEqual(JSON.parse(env.fetches[0].init.body).path, wrapPath);
+    assert.deepStrictEqual(env.writes, ["file body"]);
+  }
+
+  // Happy: Alt+Click opens the preview drawer and Escape refocuses the terminal.
+  {
+    const env = await boot({ fetchImpl: okFetch });
+    const pt = env.pointFor(5, 10);
+    env.dispatch("mousedown", Object.assign({ altKey: true }, pt));
+    env.dispatch("mouseup", Object.assign({ altKey: true }, pt));
+    await new Promise((r) => setTimeout(r, 30));
+    assert.strictEqual(env.mouse.mousedown, 0);
+    assert.strictEqual(env.mouse.mouseup, 0);
+    const drawer = env.document.getElementById("clws-filelinks-drawer");
+    assert.ok(drawer && drawer.hidden === false);
+    const pre = drawer.querySelector("pre");
+    assert.ok(pre && String(pre.textContent).includes("file body"));
+    (env.docListeners.keydown || []).forEach((entry) => entry.fn({ key: "Escape", preventDefault() {} }));
+    assert.strictEqual(drawer.hidden, true);
+    assert.ok(env.focusCount() >= 1);
+  }
+
+  // Negative: non-file cells pass through and do not fetch.
+  {
+    const env = await boot({ fetchImpl: okFetch });
+    const cells = [
+      env.pointFor(4, 13),
+      env.pointFor(12, 13),
+      env.pointFor(70, 12),
+      env.pointFor(43, 10),
+    ];
+    for (const pt of cells) {
+      const before = env.fetches.length;
+      const downBefore = env.mouse.mousedown;
+      const upBefore = env.mouse.mouseup;
+      env.dispatch("mousedown", pt);
+      env.dispatch("mouseup", pt);
+      assert.strictEqual(env.mouse.mousedown, downBefore + 1);
+      assert.strictEqual(env.mouse.mouseup, upBefore + 1);
+      assert.strictEqual(env.fetches.length, before);
+    }
+  }
+
+  // Boundary: a 10px drag cancels the plain click. Shift+Drag selects; Shift+Click copies.
+  {
+    const env = await boot({ fetchImpl: okFetch });
+    const pt = env.pointFor(5, 10);
+    env.dispatch("mousedown", pt);
+    env.dispatch("mouseup", { clientX: pt.clientX + 10, clientY: pt.clientY });
+    await new Promise((r) => setTimeout(r, 20));
+    assert.strictEqual(env.fetches.length, 0);
+
+    const downBefore = env.mouse.mousedown;
+    env.dispatch("mousedown", Object.assign({ shiftKey: true }, pt));
+    assert.strictEqual(env.mouse.mousedown, downBefore + 1);
+    env.setSelection("selected text");
+    env.dispatch("mouseup", Object.assign({}, pt, { shiftKey: true, clientX: pt.clientX + 10 }));
+    await new Promise((r) => setTimeout(r, 20));
+    assert.strictEqual(env.fetches.length, 0);
+
+    env.setSelection("");
+    env.dispatch("mousedown", Object.assign({ shiftKey: true }, pt));
+    env.dispatch("mouseup", Object.assign({ shiftKey: true }, pt));
+    await new Promise((r) => setTimeout(r, 30));
+    assert.strictEqual(env.fetches.length, 1);
+  }
+
+  // Race: Linkifier activate within 250ms of a capture click must not fetch again.
+  // Lazy first click binds window.term. A 403 toast offers Copy path and Dismiss.
+  {
+    const env = await boot({ fetchImpl: okFetch });
+    const pt = env.pointFor(5, 10);
+    env.dispatch("mousedown", pt);
+    env.dispatch("mouseup", pt);
+    await new Promise((r) => setTimeout(r, 30));
+    assert.strictEqual(env.fetches.length, 1);
+    const found = [];
+    env.providers[0].provideLinks(11, (items) => found.push(...(items || [])));
+    assert.ok(found.length >= 1, "box-wrapped row must expose a link");
+    found[0].activate({ preventDefault() {}, altKey: false }, found[0].text);
+    await new Promise((r) => setTimeout(r, 20));
+    assert.strictEqual(env.fetches.length, 1);
+  }
+
+  {
+    const env = await boot({ deferTerm: true, fetchImpl: okFetch });
+    assert.strictEqual(env.providers.length, 0);
+    env.sandbox.window.term = env.term;
+    env.win.term = env.term;
+    const pt = env.pointFor(5, 10);
+    env.dispatch("mousedown", pt);
+    env.dispatch("mouseup", pt);
+    await new Promise((r) => setTimeout(r, 30));
+    assert.strictEqual(env.providers.length, 1);
+    assert.strictEqual(env.fetches.length, 1);
+  }
+
+  {
+    const env = await boot({
+      fetchImpl: async () => ({
+        ok: false,
+        status: 403,
+        headers: { get: () => "application/json" },
+        json: async () => ({ error: "path outside allowed root" }),
+        text: async () => "",
+      }),
+    });
+    // Out-of-root ~/ path: Copy path writes the clicked raw path, Dismiss hides the toast.
+    const pt = env.pointFor(4, 14);
+    env.dispatch("mousedown", pt);
+    env.dispatch("mouseup", pt);
+    await new Promise((r) => setTimeout(r, 30));
+    const toast = env.document.getElementById("clws-filelinks-toast");
+    assert.ok(toast, "error toast missing");
+    assert.ok(String(toast.textContent).includes("path outside allowed root"));
+    const copyPath = toast.querySelectorAll("button").find((b) => b.textContent === "Copy path");
+    const dismiss = toast.querySelectorAll("button").find((b) => b.textContent === "Dismiss");
+    assert.ok(copyPath, "Copy path missing");
+    assert.ok(dismiss, "Dismiss missing");
+    assert.ok(String(copyPath.className).includes("wsfl-toast-copy-path"));
+    assert.ok(String(dismiss.className).includes("wsfl-toast-dismiss"));
+    copyPath.click();
+    await new Promise((r) => setTimeout(r, 10));
+    assert.ok(env.writes.includes("~/.cursor/agents/cognitive-brain.md"));
+    dismiss.click();
+    assert.strictEqual(toast.hidden, true);
+  }
+
+  // V2b: provideLinks on a dot-split wrap must not emit the truncated directory prefix.
+  {
+    const env = await boot({ fetchImpl: okFetch });
+    const found = [];
+    env.providers[0].provideLinks(16, (items) => found.push(...(items || [])));
+    const texts = found.map((item) => item.text);
+    assert.deepStrictEqual(texts, ["/home/mohammad/.cursor/agents/cognitive-brain.md"]);
+    assert.ok(!texts.includes("/home/mohammad/.cursor"));
+  }
+
+  // V3: an overlay click whose pixels sit on a file cell must not be hijacked.
+  {
+    const env = await boot({ fetchImpl: okFetch });
+    const overlayBtn = env.document.createElement("button");
+    overlayBtn.id = "clws-sidebar-toggle";
+    env.document.body.appendChild(overlayBtn);
+    let overlayClicks = 0;
+    overlayBtn.addEventListener("mousedown", () => { overlayClicks += 1; });
+    overlayBtn.addEventListener("click", () => { overlayClicks += 1; });
+    const pt = env.pointFor(5, 10);
+    const down = env.dispatch("mousedown", Object.assign({ target: overlayBtn }, pt));
+    env.dispatch("mouseup", Object.assign({ target: overlayBtn }, pt));
+    assert.strictEqual(down.defaultPrevented, false);
+    assert.strictEqual(overlayClicks, 1);
+    assert.strictEqual(env.fetches.length, 0);
+  }
+
+  console.log("FILELINKS_CAPTURE_MATRIX_OK");
+})().catch((err) => {
+  console.error(err);
+  process.exit(1);
+});
+"""
+    res = subprocess.run(
+        ["node", "-e", node_script, str(FILELINKS_JS)],
+        capture_output=True,
+        text=True,
+        timeout=30,
+        check=False,
+    )
+    assert res.returncode == 0, f"filelinks capture matrix failed: {res.stdout}\n{res.stderr}"
+    assert "FILELINKS_CAPTURE_MATRIX_OK" in res.stdout
+
```
<!-- END_GIT_DIFF -->
