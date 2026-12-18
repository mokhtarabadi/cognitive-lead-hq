# Task 489: ACP Daemon Clean Shutdown, 5-Target Status, and BrainViewer Google Fonts

**File:** `tasks/completed/489-acp-daemons-shutdown-and-brainviewer-google-fonts.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-18T08:39:06Z
**Submitted:** 2026-12-18T08:34:56Z
**Started:** 2026-12-18T08:29:52Z
**Estimate:** 3h
**Deadline:** 2026-12-20

## Goal

Fix the 5 persistent `acp-*` Zed daemons (`scripts/acp_daemon.py`, `services/acp-*.service`) so `systemctl --user stop` exits cleanly with code `0` without 90s SIGTERM timeouts and `DEFAULT_TARGETS` covers all 5 harnesses (`opencode`, `agy`, `grok`, `cursor`, `gemini`), and upgrade BrainViewer typography with Google Fonts (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`), updated `_CSP`, Light/Dark `--gd-sans` parity, and `--gd-mono` token alignment.

## Brainstorming Result

Brainstorm: not required — both workstreams have verified root causes in discovery evidence, low reversibility risk, and no unresolved cross-disciplinary ambiguity.

## Local TODOs

- [x] Phase 1: Task Setup & Bounded ACP Daemon Shutdown
- [x] Phase 2: BrainViewer Google Fonts, `DESIGN.md` Typography, & `_CSP` Allowlist
- [x] Phase 3: Living Folder Docs, `LLM.txt` Sync, & Full Verification

## Phase 1: Task Setup & Bounded ACP Daemon Shutdown (`scripts/acp_daemon.py`, `services/acp-*.service`)

- [x] **Step 1:** Create, schedule, and claim Task 489 (`489-acp-daemons-shutdown-and-brainviewer-google-fonts.md`).
- [x] **Step 2 (TDD Red — ACP Daemons):** Extend `test_systemd_units_and_zed_template_contract` and add `test_acp_daemon_default_targets_and_clean_shutdown_matrix` in `tests/test_zed_acp.py`, and confirm TDD Red failure.
- [x] **Step 3:** Update `scripts/acp_daemon.py` (`DEFAULT_TARGETS`, `stop_grace_seconds()`, `_signal_child_group()`, `_requested_shutdown`, `_client_writers`, `start_new_session`, and deadlock-free bounded teardown).
- [x] **Step 4:** Add `KillMode=mixed` and `TimeoutStopSec=15` to all 5 `services/acp-*.service` units and verify Phase 1 gate (`pytest tests/test_zed_acp.py -q`).

## Phase 2: BrainViewer Google Fonts, `DESIGN.md` Typography, & `_CSP` Allowlist

- [x] **Step 5 (TDD Red — BrainViewer Fonts & CSP):** Extend `test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup` and add `test_google_fonts_csp_and_theme_tokens_light_dark` in `tests/test_brain_viewer.py`, and confirm TDD Red failure.
- [x] **Step 6:** Update `DESIGN.md` typography rules (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`).
- [x] **Step 7:** Update `tools/prompt-composer/theme.css` to define `--gd-sans` in `:root` and enforce identical font bindings in both Dark and Light themes.
- [x] **Step 8:** Update `_CSP` in `brain-viewer/server.py` (`style-src` `https://fonts.googleapis.com`, `font-src` `https://fonts.gstatic.com`).
- [x] **Step 9:** Update `brain-viewer/static/index.html` (`preconnect`, Google Fonts v2 stylesheet with `display=swap`, `?v=12` cache-bust).
- [x] **Step 10:** Update `brain-viewer/static/viewer.css` (`--gd-sans` on `body`, replace `--gd-font-mono` with `--gd-mono`) and verify Phase 2 gate (`pytest tests/test_brain_viewer.py -q`).

## Phase 3: Living Folder Docs, `LLM.txt` Sync, & Full Verification

- [x] **Step 11:** Update `scripts/{README,DECISIONS}.md`, `services/{README,DECISIONS}.md`, `brain-viewer/{README,DECISIONS}.md`, `docs/brain-viewer.md`, and `LLM.txt`.
- [x] **Step 12:** Run all verification gates and record exact output summaries and exit codes in `## Verification Evidence`.

## Acceptance Criteria

- [x] `scripts/acp_daemon.py` sets `DEFAULT_TARGETS = ("opencode", "agy", "grok", "cursor", "gemini")`, spawns POSIX children in their own session (`start_new_session=True`), closes client writers before `server.wait_closed()`, signals the child process group (`SIGTERM` -> `stop_grace_seconds()` -> `SIGKILL`), and exits `0` on intentional stops while returning `1` on unexpected child crashes.
- [x] All 5 `services/acp-*.service` units include `KillMode=mixed` and `TimeoutStopSec=15`.
- [x] `DESIGN.md`, `tools/prompt-composer/theme.css`, `brain-viewer/server.py`, `brain-viewer/static/index.html` (`?v=12`), and `brain-viewer/static/viewer.css` load `Inter`, `Vazirmatn`, and `JetBrains Mono` (`display=swap`) under `_CSP` (`https://fonts.googleapis.com`, `https://fonts.gstatic.com`) with Dark/Light `--gd-sans` parity and zero `--gd-font-mono` remnants.
- [x] All verification gates (`py_compile`, `bash -n`, `tests/test_zed_acp.py`, `tests/test_brain_viewer.py`, `scripts/check_docs_sync.py`, `--gd-font-mono` grep) pass cleanly.

## Verification Evidence

- **Syntax (`py_compile`):** `python3 -m py_compile scripts/acp_daemon.py brain-viewer/server.py` -> exited `0` (clean)
- **Syntax (`bash -n`):** `bash -n scripts/acp-hands.sh` -> exited `0` (clean)
- **ACP Daemons suite (`pytest tests/test_zed_acp.py -q`):** `rtk test /home/mohammad/.local/bin/uv run --with pytest pytest tests/test_zed_acp.py -q` -> `8 passed in 6.38s`, exited `0`
- **BrainViewer suite (`pytest tests/test_brain_viewer.py -q`):** `rtk test /home/mohammad/.local/bin/uv run --with 'agent-client-protocol>=0.6,<1.0' --with 'starlette>=0.40' --with 'uvicorn>=0.30' --with 'pytest' --with 'httpx' pytest tests/test_brain_viewer.py -q` -> `32 passed, 1 warning in 4.59s`, exited `0`
- **Docs sync (`python3 scripts/check_docs_sync.py`):** `docs-sync: OK`, exited `0`
- **Token hygiene (`grep -rn -- "--gd-font-mono" brain-viewer/static/viewer.css`):** `ZERO_MATCHES`, exited `0`

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append (or N/A noted if deferred to release) — N/A, deferred to release
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Aggressive `server.wait_closed()` timeout or process-group signalling could leave a stale socket if `unlink` fails, or CSP typos could block Google Fonts.
- **Rollback plan:** Revert edits to `scripts/acp_daemon.py`, `services/acp-*.service`, `DESIGN.md`, `tools/prompt-composer/theme.css`, `brain-viewer/`, `tests/`, and docs.

---

## Execution Log & Reasoning

Brainstorm: not required — both workstreams have verified root causes in discovery evidence, low reversibility risk, and no unresolved cross-disciplinary ambiguity.

- **Stack Skill Fallback Record:** root `/home/mohammad/cognitive-lead-hq`, marker scan list `pyproject.toml` / `brain-viewer/server.py` (Starlette ASGI) / stdlib `scripts/acp_daemon.py`, matched skills `python-fastapi` (for Python ASGI discipline), reason phrase `no dedicated starlette-only skill exists; python-fastapi loaded for ASGI/Python discipline only`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `b6653380fb80f29b7defa9ca46195cf61c4536e8`
<!-- END_GIT_DIFF -->
