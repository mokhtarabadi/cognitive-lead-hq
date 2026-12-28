# Task 526: Web shell Persian Arabic font and RTL rendering

**File:** `tasks/completed/526-web-shell-persian-arabic-font-and-rtl-rendering.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Submitted:** 2026-12-28T08:21:46Z
**Started:** 2026-12-28T07:58:59Z
**Finished:** 2026-12-28T08:50:55Z
**Deadline:** 2026-12-28
**Estimate:** 1.5h

## Goal

Add Persian and Arabic font support (`Vazirmatn` / RTL-capable fallback stack) and proper RTL/BiDi text rendering in `web-shell` (`scripts/web-shell.sh`, `scripts/web-shell-proxy.py`, and injected `scripts/web-shell-*.js`) so Persian and Arabic text renders legibly and accurately in the web terminal.

## Manager's Notes

`[INFERRED]` constraints: Require a Discovery-First technical spike evaluating `xterm.js` RTL/BiDi shaping and font fallback so Persian and Arabic render cleanly without breaking LTR cursor geometry, ANSI escape sequences, or interactive TUIs (`tmux`, `vim`, `opencode`). Preserve `DESIGN.md` CDN-first zero-vendoring policy and existing `tests/test_web_shell.py` coverage.

Do not vendor font binaries. Load webfonts from a pinned CDN. Keep ASCII and TUI cursor alignment unchanged. The discovery spike must be verified before font or RTL implementation.

## Local TODOs

- [x] Run a discovery-first spike of `xterm.js` RTL/BiDi shaping and font fallback
- [x] Record spike evidence before any web-shell edit
- [x] Add Vazirmatn or an RTL-capable fallback stack through the CDN-first policy
- [x] Implement Persian and Arabic RTL/BiDi rendering in the web-shell scripts
- [x] Add Playwright visual or DOM checks plus offline `tests/test_web_shell.py` regressions
- [x] Confirm ASCII, ANSI, and TUI cursor alignment still hold

## Acceptance Criteria

- [x] Discovery spike is verified before implementation
- [x] Persian and Arabic font plus RTL rendering is implemented without breaking ASCII or TUI cursor alignment
- [x] Playwright visual or DOM checks pass for Persian and Arabic text
- [x] Offline `tests/test_web_shell.py` regression tests pass
- [x] `DESIGN.md` CDN-first zero-vendoring policy is preserved

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_web_shell.py
- **Expected result:** Offline web-shell regressions pass, and Playwright checks confirm Persian and Arabic rendering
- **Actual result:** RED selector exited 1 with `4 failed, 1 passed, 126 deselected in 5.97s` before script edits. After implementation and doc sync, the web-shell suite passed `131 passed in 82.86s`. The ordered post-doc command `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_web_shell.py tests/test_prompt_sync.py` passed `237 passed in 83.75s`. Live Chromium on ephemeral `127.0.0.1:59357` with `WEB_SHELL_RENDERER=dom` showed joined Persian and Arabic letterforms, restored `fontFamily` containing JetBrains Mono and Vazirmatn, loaded faces for both families, Google Fonts CSS and woff2 HTTP 200, ASCII ruler width `300` at cell `10`, and TUI box widths `320.25` / `320.03125` / `320.25`. `Alt+Shift+R` opened `#clws-rtl-reader` with Persian and Arabic paragraphs `dir="rtl"` and Vazirmatn in the computed font stack. `Escape` closed the drawer, `defaultPrevented` was true, and focus returned to `.xterm-helper-textarea`. `.xterm` stayed `ltr`. Font binary scan printed no files. The only console errors were the pre-existing Bootstrap Icons CDN CORS failure, which this diff did not touch. Ephemeral ttyd was stopped and production `127.0.0.1:7681` stayed up.
- **Exit code:** 0
- **RED command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_web_shell.py -k "renderer_overrides or rtl_script_injected or rtl_font_sync or chrome_vazirmatn or launcher_argv_defaults"` exited 1 before script edits.
- **Post-doc command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_web_shell.py tests/test_prompt_sync.py` exited 0 with `237 passed in 83.75s`.
- **Syntax:** `bash -n scripts/web-shell.sh` exited 0. `node --check` on the six web-shell scripts exited 0. `grep -iE "</script|innerHTML" scripts/web-shell-rtl.js` exited 1.
- **Vendored fonts:** the maxdepth-4 font binary scan printed no paths.
- **Staged names before QA transition:** `git diff --cached --name-only` printed nothing. `.opencode/cognitive-mode.json` stayed unstaged.
- **QA Round 1 RED:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_web_shell.py -k "qa_round1_regressions"` exited 1. Raw rerun failed because `fonts.load` ran 4 times before the stylesheet `load` event.
- **QA Round 1 GREEN:** the same targeted command exited 0 with `3 passed, 129 deselected in 0.59s` when combined with the existing RTL reader and chrome tests. `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_web_shell.py` exited 0 with `132 passed in 84.74s`. `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_web_shell.py tests/test_prompt_sync.py` exited 0 with `238 passed in 84.61s`. `node --check scripts/web-shell-rtl.js` exited 0. The `innerHTML` and closing-script grep exited 1.
- **Closure suite scope:** the handoff command `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q` omitted `tests/`. That invocation collected `mcp-lint-server/tests` (`from server import ...`) and bound `sys.modules["server"]` to `mcp-lint-server/server.py`. RTK exited 1 with `54 failed, 968 passed, 176 warnings in 224.40s`. The raw diagnostic rerun exited 1 with `52 failed, 970 passed, 176 warnings in 208.11s`. Both totals are 1022 collected tests. `AGENTS.md` and `tests/README.md` name the canonical runner `python -m pytest tests/ -q`. Collecting `tests/` bound `sys.modules["server"]` to `mcp-brain-bridge/server.py` and collected 1017 tests.
- **Closure full-suite command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` exited 0 with `1017 passed, 176 warnings in 252.46s`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** RTL or font changes can shift xterm cursor geometry and break interactive TUIs.
- **Rollback plan:** Revert the web-shell font and RTL patch and restore the previous injected scripts.

---

## Execution Log & Reasoning

### Claim and spike record

- Planner `schedule_tasks` wrote `**Deadline:** 2026-12-28` and left `**Estimate:** 1.5h`.
- Planner `claim_next` moved the file to `tasks/in-progress/` and stamped `**Started:** 2026-12-28T07:58:59Z`. Status became `in-progress`. The live planner left `**File:**` on the backlog path, so only that header was normalized to the in-progress path.
- Assumption A1: the approved Option O1 blueprint is the implementation plan. Reason: the relay handoff is the Manager-approved implementation XML.
- Verified empirical spike evidence is in `context-reports/task-526-rtl-spike.md`. `ttyd 1.7.7` truncates `-t fontFamily` at the comma. `webgl` and `canvas` render disconnected Persian/Arabic, while `dom` joins letterforms. `document.fonts.ready` resolved with `0` faces until explicit `document.fonts.load`. `WEB_SHELL_SIDEBAR=0` lacked a font-sync refresh hook.
- Brainstorm: required. Winning `option_ref: O1` (`dom` default + `scripts/web-shell-rtl.js` + chrome parity). Deciding `tradeoff_refs: T1, T2, T3`. `O2` rejected because `webgl` breaks Persian/Arabic joining by default. `O3` rejected because `bicon`/`fribidi` are absent and forcing RTL on `.xterm-rows` breaks TUI cursor alignment.
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`; markers `build.gradle.kts`, `pyproject.toml`, `package.json`; matched stack skills empty; reason: Web Shell is Bash, vanilla browser JavaScript, and pytest.
- Graph at claim time: `context-reports/graph_20261228_083135_853bd54b.json`, 15643 nodes, 27296 edges, coverage 107/107 files and 818/818 docs, complete.

### Implementation

- RED-first tests landed before script edits. The selector failed because the default renderer was still `webgl`, `scripts/web-shell-rtl.js` was missing, and the file-link preview font lacked Vazirmatn. The override test already passed.
- Created `scripts/web-shell-rtl.js`. The launcher now defaults `WEB_SHELL_RENDERER` to `dom`, injects the RTL script in both sidebar modes, and hashes `rtl_src` into the cache key. Chrome scripts use Vazirmatn and `dir="auto"` on dynamic labels. The sidebar gained `#web-shell-rtl-reader-btn`.
- `scripts/web-shell-filelinks.js` no longer reassigns `term.options`, because that assignment threw `Option "cols" can only be set in the constructor`.
- Living docs, ADR-026, `DESIGN.md`, and `CHANGELOG.md` were synced. `scripts/web-shell-proxy.py` and `.opencode/cognitive-mode.json` were left untouched.
- Assumption A2: the Bootstrap Icons CORS console error is outside this change. Reason: the launcher diff has no icon-link hunk, and the pinned stylesheet URL is unchanged.
- Assumption A3: production `web-shell.service` was not restarted. Reason: this handoff forbids that restart, so the live service still serves the previous cached index until a later authorized restart.

### QA Round 1 Hotfix

- QA Round 1 rejected V1-V4 inside `scripts/web-shell-rtl.js`. The task stayed in `tasks/qa/`.
- V1: `refreshTerminalFonts` now waits for `#web-shell-fonts` before `fonts.load`, and a synchronous `fonts.load` throw resolves fail-soft.
- V2: whitespace-only selection falls back to the viewport, and trailing blank rows are dropped before join.
- V3: `readTerminalSnapshot` reports `Terminal buffer unavailable`, the reader status uses `clws-rtl-reader-error`, and Copy writes `lastRenderedText`.
- V4: `CODE_TOKEN_RE` keeps leading `/` and `~/` inside path tokens and ignores empty backtick spans.
- RED exited 1 before the script edit. After the fix, web-shell passed 132 and the combined suite passed 238.

### Closure

- QA Round 2 verdict: `VERDICT: QA_PASSED` (V1–V4 verified closed; 132 web-shell tests, 238 combined tests, live Chromium verified).
- Code Reviewer verdict: `PO_REVIEW_PENDING` (0 blockers, 0 should-fix, 1 non-blocking NIT).
- Manager approval: `"Approved for closure"` in Brain ACP Chat at `2026-12-28T08:31:56Z`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `731555a76c0c4712d040c26dce41ff7ba2053d88`
<!-- END_GIT_DIFF -->
