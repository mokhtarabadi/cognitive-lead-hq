# Task 502: Web shell TUI mouse capture file links

**File:** `tasks/completed/502-web-shell-tui-mouse-capture-filelinks.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-24T16:10:55Z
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

Closure gate check: `AGENTS.md` and `docs/conventions.md` name no additional full-suite closure test command beyond the verified web-shell suite, JS syntax check, and `scripts/check_docs_sync.py`. No extra command was invented.

External Brain QA (Round 3): `VERDICT: QA_PASSED` (2026-12-24T17:05:50+01:00) — V1–V4 verified resolved, 118/118 tests in `tests/test_web_shell.py`, `node --check`, and `scripts/check_docs_sync.py` exit `0`, `scripts/web-shell-proxy.py` untouched.

External Brain Code Review: `PO_REVIEW_PENDING` (2026-12-24T17:07:25+01:00) — 0 blockers, 0 should-fix, 2 non-blocking nits; technical approval granted.

Manager PO Closure Approval: `Approved for closure` (2026-12-24T17:08:11+01:00).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `54ccbbe8fa24e560145dc8b1ff656359c98a0b6c`
<!-- END_GIT_DIFF -->
