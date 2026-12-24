# Task 501: Web shell file links and brain viewer composer

**File:** `tasks/qa/501-web-shell-file-links-and-brain-viewer-composer.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-24T13:20:56Z
**Started:** 2026-12-24T13:07:51Z
**Estimate:** 4h
**Deadline:** 2026-12-25

## Goal

Deliver clickable TUI file links (hybrid click-to-copy plus optional preview drawer backed by hardened `POST /api/tmux/file` and tmux `xterm*:hyperlinks`) in `scripts/web-shell*`, and add a one-click Paste button plus an insert-only Golden Phrases dropdown in `brain-viewer`.

## Manager's Notes

Selected Option O1 (Hybrid Click-to-Copy + Optional Preview Drawer + Hardened Active-Pane File API + Brain-Viewer Paste & Insert-Only Phrases); deciding tradeoffs T1, T2, T3, T4; rejected O2 (no preview fallback) and O3 (extra click per copy).

Assumption: the implementation brief wrote `**Type:** feat`, but `docs/data_model.md` and `lint_task_file` accept `feature`, not `feat`. The task file uses `feature` so the required lint gate can pass.

## Local TODOs

- [x] Phase 1: tmux hyperlinks and hardened proxy file API
- [x] Step 1: create, schedule, and claim the task
- [x] Phase 2: web-shell frontend file links and preview drawer
- [x] Phase 3: brain-viewer paste button and golden phrases dropdown
- [x] Phase 4: living folder docs, verification, and QA transition
- [x] QA hotfix: nested roots, file-link errors, phrase keyboard, and paste session guard
- [x] Phase 5: permanent task Type enum synchronization

## Acceptance Criteria

- [x] `tmux` `terminal-features` contains `xterm*:hyperlinks` exactly once across repeated attaches
- [x] Authenticated same-origin `POST /api/tmux/file` returns UTF-8 file content for relative, absolute, and local `file://` paths inside the active pane git root, with `Cache-Control: no-store` and `X-Content-Type-Options: nosniff`
- [x] File API enforces the 1 MiB cap, secret denylist, traversal/symlink rejection, regular-file-only reads, and `WEB_SHELL_FILE_ROOTS`
- [x] Missing auth returns 401, foreign or missing Origin returns 403, and non-POST is rejected
- [x] Concurrent file reads complete without blocking `GET /api/tmux/tree`
- [x] `scripts/web-shell-filelinks.js` is injected after the mobile layer, included in the index cache key, and uses no `innerHTML` or closing script tag
- [x] Plain click and Shift+Click copy file content; Alt+Click or toast Preview opens the drawer; Escape closes it and refocuses the terminal
- [x] Brain viewer `?v=14` assets expose Paste and an insert-only Golden Phrases menu
- [x] Approval phrases insert into the composer and never POST a prompt
- [x] Living docs, ADRs, and CHANGELOG describe the new contracts
- [x] Web shell and brain viewer suites, syntax checks, and docs sync exit 0
- [x] `mcp-lint-server/server.py` exports `VALID_TASK_TYPES` (11 canonical values) and `VALID_TASK_TYPES_STR`, validates `**Type:**` strictly on `pre_diff` with a line-anchored regex, rejects `feat`, `fix`, `bugfix`, trailing tokens, and diff-only headers, and emits an actionable error listing allowed values plus `feature`/`bug` hints on `feat`/`fix`
- [x] `docs/data_model.md`, `skill-templates/kanban-lifecycle/{SKILL.md,templates/01-generate.md,templates/02-lint.md,templates/04-archive.md}`, `prompts/fragments/13-constraints.md`, `system-prompt.md`, `system-prompt.manual.md`, `agents/cognitive-executor.md`, and generated harness copies all carry the exact `VALID_TASK_TYPES_STR` enum and distinguish Conventional Commit shorthands (`feat`, `fix`) from task `**Type:**` values (`feature`, `bug`)
- [x] `<system_version>` is bumped from `9.104.1` to `9.104.2`, prompts/stages/harnesses are regenerated and pass `--check`, and cross-repo parity tests in `tests/test_mcp_servers.py` and `tests/test_prompt_sync.py` fail if any surface drifts

## Verification Evidence

- **Syntax command:** `bash -n scripts/web-shell.sh && python3 -m py_compile scripts/web-shell-proxy.py && node --check scripts/web-shell-osc52.js && node --check scripts/web-shell-filelinks.js && node --check brain-viewer/static/viewer.js`
- **Expected result:** `SYNTAX_OK`
- **Actual result:** `SYNTAX_OK`
- **Exit code:** `0`

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q`
- **Expected result:** all web shell tests pass
- **Actual result:** `116 passed in 63.22s`
- **Exit code:** `0`

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py -q`
- **Expected result:** all brain viewer tests pass
- **Actual result:** `35 passed, 1 warning in 6.70s`
- **Exit code:** `0`
- **Note:** `brain-viewer/.venv` is absent. Both suites used `mcp-brain-bridge/.venv/bin/python`, which imports `pytest`, `httpx`, `starlette`, and `acp`.

- **Docs command:** `python3 scripts/check_docs_sync.py`
- **Expected result:** `docs-sync: OK`
- **Actual result:** `docs-sync: OK`
- **Exit code:** `0`

- **Stack skip:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan `package.json`, `pyproject.toml`, `pom.xml`, `build.gradle`, `Cargo.toml` (none at root); matched skills list empty for this slice; reason: stdlib Python plus Bash plus vanilla browser JS, and Brain Viewer is Starlette rather than a root FastAPI app. `python-fastapi` was loaded for typing discipline only. The FastAPI `uv`/`ruff`/`basedpyright` gate was not run.
- **JS skip:** no JS framework stack skill matches `scripts/web-shell-*.js` or `brain-viewer/static/*.js`.
- **Browser QA note:** live Playwright verification was not in the authorized bash phase. UI contracts were proven by the Node VM suites inside the two pytest files.

### QA hotfix evidence

- **RED command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py tests/test_brain_viewer.py -k "file_read_api or filelinks_node_matrix or paste_button_and_golden_phrases" -q`
- **RED result:** `3 failed, 148 deselected` — `/etc/ssh` was not unsafe, `file://` and `ssh://` paths leaked into link extraction, and paste feedback stayed `Paste`.
- **RED exit code:** `1`

- **Syntax command:** `bash -n scripts/web-shell.sh && python3 -m py_compile scripts/web-shell-proxy.py && node --check scripts/web-shell-osc52.js && node --check scripts/web-shell-filelinks.js && node --check brain-viewer/static/viewer.js`
- **Expected result:** `SYNTAX_OK`
- **Actual result:** `SYNTAX_OK`
- **Exit code:** `0`

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q`
- **Expected result:** all web shell tests pass
- **Actual result:** `116 passed in 67.73s`
- **Exit code:** `0`

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_brain_viewer.py -q`
- **Expected result:** all brain viewer tests pass
- **Actual result:** `35 passed, 1 warning in 6.76s`
- **Exit code:** `0`

- **Docs command:** `python3 scripts/check_docs_sync.py`
- **Expected result:** `docs-sync: OK`
- **Actual result:** `docs-sync: OK`
- **Exit code:** `0`

### Phase 5 verification evidence

- **RED command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_mcp_servers.py tests/test_prompt_sync.py -k "type_enum" -q`
- **RED result:** `2 failed, 196 deselected` — `VALID_TASK_TYPES` and `VALID_TASK_TYPES_STR` were absent, and the parity surfaces did not yet carry the enum.
- **RED exit code:** `1`

- **GREEN type_enum command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_mcp_servers.py tests/test_prompt_sync.py -k "type_enum" -q`
- **Expected result:** both type-enum tests pass
- **Actual result:** `2 passed, 196 deselected in 1.13s`
- **Exit code:** `0`

- **Syntax and freshness command:** `python3 -m py_compile mcp-lint-server/server.py scripts/web-shell-proxy.py && bash -n scripts/web-shell.sh && node --check scripts/web-shell-osc52.js && node --check scripts/web-shell-filelinks.js && node --check brain-viewer/static/viewer.js && python3 scripts/prompt-build/assemble_system_prompt.py --check && python3 scripts/build_antigravity_plugin.py --check && python3 scripts/check_docs_sync.py`
- **Expected result:** prompt check current, plugin in sync, docs-sync OK
- **Actual result:** `check: full prompt, manual prompt and 8 stage artifacts are current`; `plugin (all): in sync (248 generated files, 8 harnesses)`; `docs-sync: OK`
- **Exit code:** `0`

- **Antigravity command:** `agy plugin validate --strict harnesses/cognitive-lead-agy`
- **Expected result:** validation passed
- **Actual result:** `Validation passed` (`skills 27 · agents 3 · rules 1 · hooks 1 · mcpServers 8`)
- **Exit code:** `0`

- **Bash-phase suite command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_mcp_servers.py tests/test_session_lifecycle.py tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q`
- **Expected result:** exit 0
- **Actual result:** `56 failed, 230 passed` — every failure is `ModuleNotFoundError: No module named 'pathspec'` while importing `mcp-context-server`. The brain-bridge venv does not ship `pathspec`.
- **Exit code:** `1`
- **Diagnostic rerun:** same pytest files without `rtk`, exit `1`, same `pathspec` import error.

- **Canonical full-suite command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_mcp_servers.py tests/test_session_lifecycle.py tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q`
- **Expected result:** all listed suites pass
- **Actual result:** `286 passed, 22 warnings in 34.92s`
- **Exit code:** `0`

- **Web and viewer command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py tests/test_brain_viewer.py -q`
- **Expected result:** both suites stay green
- **Actual result:** `151 passed, 1 warning in 75.26s`
- **Exit code:** `0`

- **lint_all_tasks command:** `lint_all_tasks(include_archive=False)`
- **Expected result:** zero issues
- **Actual result:** `Scanned 31 task files. Found 0 total issues.`
- **Exit code:** `0`

- **lint_system_prompt_sync command:** `lint_system_prompt_sync`
- **Expected result:** `system-prompt.md` in sync
- **Actual result:** in sync, with two pre-existing unactionable skill-reference warnings (`09-hands_protocols.md` line 196, `DECISIONS.md` line 94). No prompt drift.
- **Exit code:** `0`

- **Stack skip:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan `package.json`, `pyproject.toml`, `pom.xml`, `build.gradle`, `Cargo.toml` (none at root); matched skills list empty; reason: Phase 5 changes lint Python, Markdown docs, generated prompts, and harness copies. No matching application stack skill.

- **Post-CHANGELOG docs command:** `python3 scripts/check_docs_sync.py`
- **Expected result:** `docs-sync: OK`
- **Actual result:** `docs-sync: OK`
- **Exit code:** `0`

- **Post-injection planner regression command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_planner_schedule.py -q`
- **Expected result:** planner lint tests pass, including diff-quoted template headers
- **Actual result:** `25 passed in 0.93s`
- **Exit code:** `0`

- **Workspace planner check:** import `mcp-lint-server/server.py` and run `_check_planner_metadata` plus `_check_task_file_structure` on the in-progress task file after the injected diff
- **Expected result:** no issues
- **Actual result:** `planner []` and `struct []`
- **Exit code:** `0`

- **Live lint MCP note:** `lint_task_file` and `lint_all_tasks` on port `8101` still run `~/.config/opencode/mcp-lint-server/server.py` dated `2026-11-15`. That daemon scans the whole file, so the injected `docs/data_model.md` template lines still report 5 planner issues. This task forbids writes outside the workspace, so the global daemon was not replaced. The workspace linter is the Phase 5 source of truth.
- **Live MCP result after injection:** `5` planner issues on this task file
- **Live MCP exit:** failure until the global lint copy is synced

- **Pre-transition lint_task_file command:** `lint_task_file` after the stale injected diff was cleared
- **Expected result:** task file lint passes
- **Actual result:** `passed Task File linting`
- **Exit code:** `0`

- **Pre-transition lint_all_tasks command:** `lint_all_tasks(include_archive=False)` after the stale injected diff was cleared
- **Expected result:** zero issues
- **Actual result:** `Scanned 31 task files. Found 0 total issues.`
- **Exit code:** `0`

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** A file-read API can leak secrets or escape the workspace if containment, symlink resolution, or the denylist is incomplete. Frontend link handlers can steal TUI Escape or mouse events.
- **Rollback plan:** Revert the web-shell and brain-viewer files listed in the implementation brief, remove `scripts/web-shell-filelinks.js`, and restart the web-shell and brain-viewer services.

## Phase 1: Tmux Hyperlinks & Hardened Proxy File API

### Local TODOs

- [x] Write failing hyperlinks and file API tests
- [x] Add idempotent `xterm*:hyperlinks`
- [x] Implement hardened `POST /api/tmux/file`

## Phase 2: Web-Shell Frontend File Links & Preview Drawer

### Local TODOs

- [x] Write failing file-link frontend tests
- [x] Expose clipboard hook, add filelinks script, and wire injection

## Phase 3: Brain-Viewer Paste Button & Golden Phrases Dropdown

### Local TODOs

- [x] Write failing paste and phrases tests
- [x] Implement Paste button and insert-only phrases menu

## Phase 4: Living Folder Docs, Verification & QA Transition

### Local TODOs

- [x] Update sibling docs, user docs, and CHANGELOG
- [x] Run the verification suite and record evidence

## Phase 5: Permanent Task Type Enum Synchronization

### Local TODOs

- [x] Write failing linter and cross-repo parity tests
- [x] Harden `lint_task_file` with `VALID_TASK_TYPES` and anchored `pre_diff` checks
- [x] Sync data model, kanban skill, prompts, agents, and regenerated harness copies
- [x] Bump `<system_version>` to `9.104.2` and regenerate prompt artifacts
- [x] Record Phase 5 verification evidence and return the task to QA

## Execution Log & Reasoning

- Validation: AGENTS.md and referenced specs exist. Cognitive mode is manual. `brain_turn` was not called.
- Stack skip: no JS framework skill matches vanilla browser JS in `scripts/web-shell-*.js` or `brain-viewer/static/*.js`. `python-fastapi` was loaded for typing discipline only. The full FastAPI toolchain was not run because this repo has no matching application `pyproject.toml` and the proxy is stdlib-only.
- Assumption A1: task type is `feature` because lint rejects `feat`.
- Step 1: `schedule_tasks` wrote Estimate `4h` and Deadline `2026-12-25`. `claim_next` moved the file to `tasks/in-progress/`. `claim_next` left the `**File:**` header and `**Status:**` on the backlog values, so both headers were corrected to the in-progress path and status before implementation.
- Assumption A2: reuse the existing stricter `PANE_ID_RE` (`^%[0-9]{1,8}$`) instead of redefining the brief's looser pattern.
- Assumption A3: append `xterm*:hyperlinks` with the existing `FEATURES` normalization and `tmux set-option -s terminal-features`, matching clipboard and extkeys.
- Phase 1: RED `rtk test ... -k "hyperlinks or file_read_api"` failed as required. GREEN added the hyperlinks guard, stdlib file helpers, active-pane CWD resolution, and `POST /api/tmux/file`. Existing stricter `PANE_ID_RE` was reused. GET returns 405. File reads run in `asyncio.to_thread`.
- Phase 2: RED failed on the missing filelinks script and outdated cache-key/order assertions. GREEN exposed `window.__webShellClipboard`, added `scripts/web-shell-filelinks.js`, and injected it after the mobile layer. Toast status text is also written to the toast element so the Node mock can observe the proxy-required notice. Full web shell suite: 116 passed.
- Phase 3: the brief filter `v=14` is invalid pytest syntax, so RED used `-k "paste_button_and_golden_phrases or cdn_mermaid"`. GREEN bumped assets to `?v=14`, added Paste and insert-only Golden Phrases, and reused the native paste chip path. Composer buttons kept the existing `btn btn-sm header-btn` classes. Approval phrases never submit. Full brain viewer suite: 35 passed.
- Phase 4: sibling docs, ADRs, user docs, and CHANGELOG were updated. `WEB_SHELL_FILE_ROOTS` was added to the web-shell env table. Final gates all exited 0. `lint_task_file` passed.
- Assumption A4: both pytest suites used `mcp-brain-bridge/.venv/bin/python` because `brain-viewer/.venv` does not exist.
- QA hotfix: moved the task file from `tasks/qa/` back to `tasks/in-progress/` and restored the in-progress `**File:**` header. `brain_turn` was not called.
- RED: nested `/etc/ssh` failed `_is_unsafe_root`, URI masking missed `file://` and `ssh://`, and the paste button did not flash `Pasted`.
- GREEN: `_is_unsafe_root` rejects nested forbidden and sensitive directories. File links forward `client_id`, surface JSON errors, keep wrapped rows clickable, copy through `navigator.clipboard`, and show empty-file previews. Phrase buttons no longer set raw `textContent`. Document keydown handles phrase navigation when the trigger is focused. Paste reads are bound to the session that started them.
- Assumption A5: VM-realm link ranges are compared by `x` and `y` fields because `deepStrictEqual` rejects cross-realm objects. Phrase labels that equal the insert literal, such as `Close task`, are allowed to appear in both the label and the preview; the regression check fails if a third raw copy is present.
- Hotfix suites: web shell `116 passed`, brain viewer `35 passed`, docs sync `OK`.
- Phase 5: reopened the existing task from `tasks/qa/` to `tasks/in-progress/` with `git mv`, restored the in-progress `**File:**` header and `**Status:**`, and folded the Type-enum work into this same task. `brain_turn` was not called.
- Assumption A6: global harness reinstall into home directories is skipped because the implementation block forbids writes outside the workspace.
- Assumption A7: the bash-phase interpreter `mcp-brain-bridge/.venv/bin/python` cannot import `pathspec`, so `tests/test_mcp_servers.py` context-server cases fail on that interpreter. The same file list is green under `uv run --offline --project mcp-context-server --with pytest`, which is the HQ full-suite interpreter.
- Assumption A8: `lint_system_prompt_sync` warnings on `prompts/fragments/09-hands_protocols.md` line 196 and `DECISIONS.md` line 94 predate this phase and do not indicate prompt drift.
- Phase 5 RED: `type_enum` failed twice before `VALID_TASK_TYPES` and the synced surfaces existed.
- Phase 5 GREEN: lint exports the 11-value enum, anchors Type checks on `pre_diff`, and rejects `feat`, `fix`, `bugfix`, trailing tokens, and diff-only headers. Docs, kanban templates, `13-constraints.md`, `agents/cognitive-executor.md`, both system prompts, and generated harness copies carry `VALID_TASK_TYPES_STR`. Version is `9.104.2`.
- Phase 5 gates: type_enum `2 passed`; canonical suite `286 passed`; web shell plus brain viewer `151 passed`; prompt `--check`, plugin `--check`, `agy plugin validate --strict`, and docs sync exit `0`; `lint_all_tasks` scanned 31 files with 0 issues before the new diff was injected.
- Assumption A9: after QA diff injection, the live lint daemon on port 8101 still runs the 2026-11-15 global `mcp-lint-server` copy and flags quoted data-model template headers. The workspace linter now scopes planner checks to the pre-diff body. Global sync is skipped because this task forbids writes outside the workspace.
- Post-injection repair: moved the task back to `tasks/in-progress/`, restored the in-progress `**File:**` header, scoped `_check_planner_metadata` to `pre_diff`, and added a regression test. Workspace planner and structure checks on the injected file return no issues. Planner schedule suite `25 passed`.
- Cleared the stale injected diff before the second QA transition so the pre-transition lint sees only the hand-authored body. `custom_context_qa_transition` re-injects the factual diff.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 47d48fe..5018b3b 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,10 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 501 — File-link and composer QA hotfix (2026-12-24):** nested system and sensitive pane directories now fail closed in `POST /api/tmux/file`. File-link clicks forward the sidebar `client_id`, show JSON error text, keep wrapped continuation rows clickable, mask every `scheme://` URI, copy through the browser clipboard with a `Tap to Copy` fallback, and auto-dismiss success toasts. Golden Phrases no longer duplicate the insert literal on the button, keyboard navigation works from the trigger button, and a late clipboard read cannot paste into a different session.
+
+- **Task 501 — Permanent task Type enum lint and cross-repo sync (2026-12-24):** `mcp-lint-server/server.py` now exports `VALID_TASK_TYPES` and `VALID_TASK_TYPES_STR` (`bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`) and validates `**Type:**` with a line-anchored regex on the pre-diff body only. Conventional Commit shorthands `feat` and `fix` are rejected with `feature` and `bug` hints, as are `bugfix`, trailing tokens, and Type lines that appear only inside the injected git diff. The same enum is copied into `docs/data_model.md`, `skill-templates/kanban-lifecycle/`, `prompts/fragments/13-constraints.md`, `agents/cognitive-executor.md`, both system prompts, and generated harness copies. `<system_version>` bumped `9.104.1` -> `9.104.2`. `_check_planner_metadata` now ignores planner-looking lines inside the injected git diff, so quoted `docs/data_model.md` template headers cannot fail a valid task after QA injection. Verification: RED `type_enum` `2 failed`; GREEN `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_mcp_servers.py tests/test_prompt_sync.py -k "type_enum" -q` (`2 passed`); full lint/prompt/harness suite `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_mcp_servers.py tests/test_session_lifecycle.py tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q` (`286 passed`); `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_planner_schedule.py -q` (`25 passed`); `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `check_docs_sync.py` exit `0`.
+
 - **Task 500 — Manual-mode closure deadlock on the review-approval relay (2026-12-24):** split `agents/cognitive-executor.md` into `### Review-approval relay (automatic mode)` and `### Review-approval & closure (manual courier mode)`. Automatic mode keeps the question-tool relay, the pre-existing `PO_REVIEW_PENDING` log check, and the Senior Programmer `brain_turn` closure XML. Manual courier mode applies whenever the resolved cognitive mode is `manual` (`COGNITIVE_MODE` overrides `.opencode/cognitive-mode.json`; default is `manual`), forbids `brain_turn`, requires a standalone Hands-chat `Approved for closure` or `Close task` literal outside the closure XML, lets closure XML Step 1 record relayed `QA_PASSED` and `PO_REVIEW_PENDING` verdicts plus the approval timestamp, and requires any downstream full-suite closure test gate from `AGENTS.md` or `docs/conventions.md` to pass with exit code 0 before move and `custom_context_commit_and_clean_task`. Manual Step 8 in `prompts/fragments/11-execution_workflow.md` emits closure XML after Brain-chat approval, then requires the same literal in the Hands chat outside the XML. Capability Preflight relays through interactive automatic mode, and the unavailable-question pause is scoped to automatic mode and autopilot. Prompt version stayed `9.104.1`. Regenerated `system-prompt.md`, `system-prompt.manual.md`, stage prompts, and harness copies. Verification: hotfix RED `3 failed`; GREEN `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py -q` (`151 passed`); `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q` (`165 passed`); `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `check_docs_sync.py` exit `0`.

 - **Task 499 — Grok false Cursor hook load error (2026-12-22):** added `[compat.cursor] hooks = false` to `harnesses/cognitive-lead-grok/config.toml.template` and documented it as the required pair with `[features] cursor_hook_entries` off in `docs/grok.md`, the Grok harness `README.md`, and `rules/grok-hands.md`; `~/.cursor/hooks.json` stays for the Cursor CLI and `~/.grok/hooks/zac_guard_grok.py` remains the live Grok guard. Added an ADR to `docs/DECISIONS.md` and template/doc assertions to `tests/test_grok_gemini_adapters.py`. Verification: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_grok_gemini_adapters.py tests/test_cursor_zac_guard.py -q` (`29 passed`), `python3 scripts/build_antigravity_plugin.py --check` (`in sync, 248 generated files`), `python3 scripts/check_docs_sync.py` (`OK`), and live `grok inspect --json` (`hookLoadErrors: null`, one `zac_guard_grok.py` hook).
@@ -24,6 +28,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 501 — Web shell file links and Brain Viewer composer paste (2026-12-24):** added idempotent `xterm*:hyperlinks`, injected `scripts/web-shell-filelinks.js`, and a CSRF-protected `POST /api/tmux/file` that reads UTF-8 workspace files inside the active pane root or `WEB_SHELL_FILE_ROOTS` with a secret denylist, symlink containment, and a 1 MiB cap. Plain click and `Shift+Click` copy file content; `Alt+Click` or toast `Preview` opens a drawer. Brain Viewer `?v=14` adds `#btn-paste-clipboard` with the existing 4 KB chip threshold and an insert-only `#phrases-menu` whose approval literals never POST a prompt. Phase 5 adds the canonical `VALID_TASK_TYPES` source of truth, red-first linter and parity tests, and regenerates prompts, stages, and all 8 harnesses at `<system_version>` `9.104.2`.
+
 - **Task 496 — Web shell serialized session close endpoint and two-click sidebar confirmation (2026-12-20):** added `asyncio.Lock`-serialized `POST /api/tmux/kill-session` in `scripts/web-shell-proxy.py` enforcing Basic auth (`401`), `POST`-only (`405`), same-origin CSRF (`403`), `application/json` (`415`), `SESSION_RE`/`CLIENT_ID_RE` validation (`400`), exact `=<session>` existence checks (`404`), `409` refusal on the last remaining session, and pre-kill migration of every live attached client to a deterministic surviving fallback (`web` if present, else first sorted) with baseline security headers and refreshed tree output. Added a poll-safe, TUI-safe two-click `×` -> `?` session close control (`.clws-kill-sess`, `4s` timeout, disabled on sole session, non-destructive `actionError`, `DESIGN.md` `--gd-*` tokens, `textContent`-only rendering, sessions only) in `scripts/web-shell-sidebar.js`. Added 4 red-first TDD tests in `tests/test_web_shell.py` (`112 passed in 53.10s` via `rtk test`), and synced `docs/web-shell.md`, `scripts/README.md`, and `scripts/DECISIONS.md` (`ADR-018`).

 - **Task 494 — Headless browser MCP server (`@playwright/mcp@0.0.88`) and 8-harness wiring (2026-12-19):** added `mcp-browser-server/` (`.gitignore`, pinned `package.json`, DSP `run-browser-mcp.sh`, `README.md`, `DECISIONS.md` `ADR-001`) and `services/mcp-browser.service` (`http://127.0.0.1:8109/mcp`, `--headless --isolated`, `MemoryMax=1536M`, `TasksMax=256`, `TZ=UTC`, zero secrets), keeping local UI QA strictly separate from `blowsh` (`:8107`). Created fresh `skill-templates/browser-qa/SKILL.md` (< 23 KB) strictly from live `tools/list` (25 real tools, noting `browser_run_code_unsafe` as forbidden for standard QA and default omission of `--allowed-hosts` to avoid HTTP `403` on portful `Host` headers); added pointer in `skill-templates/testing-verification/SKILL.md`. Updated `services/{README,DECISIONS}.md` (`ADR-006`), `docs/architecture.md`, `agents/cognitive-executor.md` (`7 -> 8` MCP servers), root `opencode.json`, all 8 harnesses + 4 translation rule files, `scripts/build_antigravity_plugin.py` banners (all Brain profiles kept zero-MCP), and `prompts/fragments/{01-system_version,07-agent_skills_registry}.md` (`9.103.0 -> 9.104.0`). Updated 3 version pins in `tests/test_prompt_sync.py`. Regenerated `system-prompt.md`, `system-prompt.manual.md`, 8 stage prompts, and 248 files across 8 harnesses. Phase 5 restored the V2 Repo-to-Global Split in `opencode.json` (Option D1: permissions only, no `mcp` block), updated `gemini-extension.json` to `27+1 skills`, synchronized `README.md`, `LLM.txt` (version `9.104.0`, 8 MCPs, 27/28 skills), `docs/{services,cursor,gemini-cli,antigravity,grok,README}.md`, `brain-viewer/README.md` (`?v=13`), and `.opencode/memory/` shards + regenerated `index.md` (`41 memories indexed`), and updated `tests/test_zed_acp.py` skill-count needles (`26/27 -> 27/28`). Verification: `tests/test_browser_mcp.py` `25 passed` (incl. live loopback handshake & 1:1 skill/README tool parity, D1 split, V1 `browser_run_code_unsafe` denies, V2 strict host/origin validation, V3 `node >=20`, V5–V7 `LLM.txt` provisioning order & `docs/cursor.md` 8 daemons); `test_zed_acp` + `test_tool_catalog_truth` + `test_skill_registry` + `test_brain_harness_agents` + `test_stage_prompts` `87 passed`; `test_prompt_sync` (`not test_prompt_composer_defaults_to_manual_prompt`) `89 passed, 1 deselected`; `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict` (`skills 27 · mcpServers 8`), and `check_docs_sync.py` all exit `0`; `ZERO_TASK_NUMBER_LEAKS`; `AGENTS.md` untouched (`19186` bytes).
diff --git a/LLM.txt b/LLM.txt
index 45c7cb0..0b4a9d3 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -1016,7 +1016,7 @@ rm -rf /tmp/cognitive-lead-hq

 ## 9. Customize the Manager Profile

-Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `COGNITIVE_MODE=automatic` or `"mode": "automatic"` re-enables the Brain Bridge. The current `AGENTS.md` / `<system_version>` `9.104.1` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.
+Copies of `system-prompt.md` and `system-prompt.manual.md` have been saved to `~/.config/opencode/` for your convenience. Manual Mode (`.opencode/cognitive-mode.json` `manual`, the default) uses the manual artifact; `COGNITIVE_MODE=automatic` or `"mode": "automatic"` re-enables the Brain Bridge. The current `AGENTS.md` / `<system_version>` `9.104.2` design keeps the operational framework (personas, workflows, constraints, Clarification Halt, Goal-Oriented Tasks, Parallel Agent Execution) in the system prompt while project-specific Manager configuration lives in your project's `AGENTS.md` file.

 **Instruction for AI:** If you are setting this up for a new user, advise them to add a `## Manager Notes` section to their project's `AGENTS.md` with their identity, background, technical skills, and leadership goals. The system prompt handles HOW the AI works; the project's AGENTS.md handles WHO it works for.

diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index cb43db5..764fd9a 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -88,7 +88,8 @@ You are the final gatekeeper of the Kanban task state. If the Orchestrator forge
    - **Rule:** When your implementation is complete and `lint_task_file` passes, you MUST move the task file to `tasks/qa/` via `custom_context_qa_transition` (which moves the file, updates the `**File:**` header, stages code, and injects the diff atomically) before outputting the summary message to the Manager. NEVER use a separate `git mv` + manual header edit + re-stage for this transition.
    - **Queue Cap:** `tasks/qa/` holds at most 3 tasks awaiting review (mirrors WIP ≤ 3). If 3 are already waiting, drive the oldest to verdict/closure first — never stack a fourth. The cap counts tasks in review, not parallel discovery subagents (max 4 per task), so the two limits never clash.
    - **Metadata Sync:** `custom_context_qa_transition` handles header sync, re-staging, and diff injection in one operation. Never notify the Manager with a stale `**File:**` header.
-4. **Closure Sequence:**
+4. **Task Type Metadata:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (never commit shorthands `feat`/`fix` — use `feature`/`bug`).
+5. **Closure Sequence:**
    - **Rule:** Only when the Manager explicitly says "Approved for closure" or "Close task" will you execute the closure sequence.
    - **Action:** You MUST move the file to `tasks/completed/` via `git mv tasks/in-progress/<file> tasks/completed/<file>` (or `tasks/qa/` to `completed/`), update the status to `closed`, update the `**File:**` header to the new `tasks/completed/<file>` path, and then call the `custom_context_commit_and_clean_task` MCP tool.

diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index d009bd2..40c3b88 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -104,6 +104,13 @@
 - **Consequences:** Both Dark and Light themes render consistent Latin, Persian/RTL, and monospace typography with zero FOIT offline fallback (`display=swap`) and strict CSP compliance.
 - **Rollback:** Revert `DESIGN.md`, `tools/prompt-composer/theme.css`, `brain-viewer/server.py`, `brain-viewer/static/{index.html,viewer.css}`, and `tests/test_brain_viewer.py` font/CSP changes and bump asset query strings back to `?v=11`.

+## [2026-12-24] ADR-016: Composer paste button and insert-only Golden Phrases
+
+- **Context:** The composer already turned native pastes of 4 KB or more into chips, but operators still had to focus the textarea and use the browser paste shortcut. Approval literals such as `Approved for closure` must never be submitted by a convenience control.
+- **Decision:** Add `#btn-paste-clipboard`, which reads the clipboard and reuses the same insert-or-chip path as native paste. Add `#btn-quick-phrases` and `#phrases-menu` with curated workflow phrases rendered through `textContent` only. Selecting a phrase, including approval literals, inserts text and never calls send or `POST /api/sessions/*/prompt`. `Escape` closes `#phrases-menu` before `#slash-menu`. Assets bump to `?v=14`.
+- **Consequences:** One-click paste matches the existing 4 KB chip contract, and Golden Phrases stay insert-only so approval gates remain explicit Manager actions.
+- **Rollback:** Revert `brain-viewer/static/{index.html,viewer.css,viewer.js}` and restore `?v=13`.
+
 ## [2026-12-19] ADR-015: CDN-First Fonts & Bootstrap (Zero Vendoring), Auto-RTL, and Minimal Chat Ergonomics

 - **Context:** Brain ACP Chat and web-shell needed one typography/UI contract. The Manager directed CDN-first delivery (no vendored third-party frontend assets), Persian/Arabic readability, and compact message actions; an earlier self-hosted WOFF2 approach was superseded.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 109d446..243b43c 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -11,7 +11,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, and a sliding login rate limiter.
 - `clock.py` — Injectable UTC clock (`Clock`, `SystemClock`, `FixedClock`).
-- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `?v=13`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) with Dark/Light `--gd-sans` and `--gd-mono` token parity, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline voice recording (`#btn-record-voice` capability-gated + `#voice-tray` live timer up to `3:00` + `<audio controls>` `blob:` preview + Delete/Cancel + `Send voice` with retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.
+- `static/` — Responsive two-pane chat inbox UI (`index.html`, `viewer.css`, `viewer.js`, `safe-markdown.js`, `segmenter.js`, `?v=14`) Google Fonts v2 typography (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) with Dark/Light `--gd-sans` and `--gd-mono` token parity, `#acp-meta-bar` telemetry strip, Focus Mode (`#btn-focus-mode` + persisted `bv_focus_mode` collapsing sidebar, header, and meta bar), Browser Fullscreen (`#btn-fullscreen-toggle` with graceful CSS fallback when `requestFullscreen` is unavailable or denied), floating always-reachable `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`), `Alt+Shift+F` shortcut and prioritized `Escape` unwind (`#selection-comment-popover` -> `#phrases-menu` -> `#slash-menu` -> open row actions -> mobile drawer -> Focus Mode), one-click `#btn-paste-clipboard` with `>= 4 KB` chip parity, and insert-only `#btn-quick-phrases` / `#phrases-menu` workflow phrases that never auto-send approval literals, inline selection commenting (`#selection-comment-popover`, `#review-comments-tray`, `bv_review_comments:<id>` `localStorage` queue, `Jump`/`Edit`/`Clear all`, structured `### Manager Inline Review Comments` with `> **MANAGER REVIEW:**` submission across Markdown, OpenUI, and Code fences), windowed message history (`MESSAGE_PAGE_SIZE = 20`, `#load-older-bar` scroll-anchored prepend on click or upward scroll `<= 80px`, `after_seq` delta reconciliation, `.msg-card` `content-visibility: auto`), lazy Mermaid rendering on `<details>` expand (`toggle`), O(delta) `Text.appendData` streaming into a single reused `<pre class="streaming-plain">` + adaptive `requestAnimationFrame` (`120–350ms`) + rolling `STREAM_THOUGHT_TAIL_CHARS = 8192` live thought tail-capping (full Markdown/OpenUI rendered once on `done`), `AbortController` fetch timeouts, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, 256 KiB cap, cleared only on `202 Accepted`), logout cleanup of `pendingPastes`/`pendingAttachments`/`chatInputEl`, active voice capture/preview URLs, Focus Mode, Fullscreen, and row actions, smart auto-scroll (`userPinnedToBottom` passive scroll tracking) + `Jump to latest`, inbox search + `All`/`Pinned`/`Archived` filters + swipe-to-reveal and `⋯` single-open sidebar row actions (pin/inline-rename/archive/2-click delete) + compact responsive header, slash-command popover (`#slash-menu`, `#btn-slash-cmds`), media attach (`#btn-attach-media` + dynamic `mediaInputEl.accept` + inline validation errors + clipboard file paste), inline voice recording (`#btn-record-voice` capability-gated + `#voice-tray` live timer up to `3:00` + `<audio controls>` `blob:` preview + Delete/Cancel + `Send voice` with retry preservation on error and zero-leak `MediaStreamTrack`/object-URL cleanup), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict integer `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration, and mobile drawer. Renders Markdown, OpenUI (`openui-preview.js`), Mermaid `12.4.1` (pinned jsDelivr CDN with SRI, no downloaded JS), and copyable XML/code fences.

 ## Key Risks & Invariants

diff --git a/brain-viewer/static/index.html b/brain-viewer/static/index.html
index 08f3c56..99db085 100644
--- a/brain-viewer/static/index.html
+++ b/brain-viewer/static/index.html
@@ -16,8 +16,8 @@
       integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
       crossorigin="anonymous"
     />
-    <link rel="stylesheet" href="/composer/theme.css?v=13" />
-    <link rel="stylesheet" href="/static/viewer.css?v=13" />
+    <link rel="stylesheet" href="/composer/theme.css?v=14" />
+    <link rel="stylesheet" href="/static/viewer.css?v=14" />
   </head>
   <body>
     <main class="app-root">
@@ -421,6 +421,7 @@
               aria-label="Slash commands"
               hidden
             ></div>
+            <div id="phrases-menu" class="slash-menu phrases-menu" role="menu" aria-label="Golden workflow phrases" hidden></div>
             <textarea
               id="chat-input"
               class="composer-input"
@@ -463,6 +464,8 @@
                 >
                   /
                 </button>
+                <button id="btn-paste-clipboard" type="button" class="btn btn-sm header-btn" title="Paste from clipboard" aria-label="Paste from clipboard">Paste</button>
+                <button id="btn-quick-phrases" type="button" class="btn btn-sm header-btn" title="Insert workflow phrase" aria-label="Insert workflow phrase" aria-haspopup="menu" aria-expanded="false" aria-controls="phrases-menu">Phrases ▾</button>
                 <button
                   type="button"
                   id="btn-cancel"
@@ -485,14 +488,14 @@
       </section>
     </main>

-    <script src="/composer/openui-preview.js?v=13"></script>
-    <script src="/static/safe-markdown.js?v=13"></script>
-    <script src="/static/segmenter.js?v=13"></script>
+    <script src="/composer/openui-preview.js?v=14"></script>
+    <script src="/static/safe-markdown.js?v=14"></script>
+    <script src="/static/segmenter.js?v=14"></script>
     <script
       src="https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js"
       integrity="sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"
       crossorigin="anonymous"
     ></script>
-    <script src="/static/viewer.js?v=13"></script>
+    <script src="/static/viewer.js?v=14"></script>
   </body>
 </html>
diff --git a/brain-viewer/static/viewer.css b/brain-viewer/static/viewer.css
index 5541c47..395f18a 100644
--- a/brain-viewer/static/viewer.css
+++ b/brain-viewer/static/viewer.css
@@ -1028,6 +1028,75 @@ a:focus-visible {
   white-space: nowrap;
 }

+.phrases-menu {
+  z-index: 26;
+}
+
+.phrase-item {
+  align-items: flex-start;
+  background: transparent;
+  border: 1px solid transparent;
+  border-radius: 0.35rem;
+  color: var(--gd-text, #e6ebf2);
+  cursor: pointer;
+  display: flex;
+  flex-direction: column;
+  gap: 0.2rem;
+  min-height: 28px;
+  padding: 0.4rem 0.55rem;
+  text-align: start;
+  width: 100%;
+}
+
+.phrase-item:hover,
+.phrase-item.active,
+.phrase-item:focus-visible {
+  background: var(--gd-raised, #1b2430);
+  border-color: var(--gd-accent, #5eead4);
+  outline: 2px solid var(--gd-accent, #5eead4);
+  outline-offset: 1px;
+}
+
+.phrase-item-head {
+  align-items: center;
+  display: flex;
+  gap: 0.45rem;
+}
+
+.phrase-badge {
+  color: var(--gd-accent, #5eead4);
+  font-size: 0.72rem;
+  font-weight: 600;
+}
+
+.phrase-label {
+  color: var(--gd-text, #e6ebf2);
+  font-size: 0.82rem;
+  font-weight: 600;
+}
+
+.phrase-preview {
+  color: var(--gd-muted, #8c99ab);
+  direction: ltr;
+  font-family: var(
+    --gd-mono,
+    "JetBrains Mono",
+    ui-monospace,
+    SFMono-Regular,
+    Menlo,
+    Consolas,
+    monospace
+  );
+  font-size: 0.75rem;
+  unicode-bidi: isolate;
+}
+
+@media (pointer: coarse) {
+  .phrase-item {
+    min-height: 44px;
+  }
+}
+
 .load-older-bar {
   align-items: center;
   display: flex;
diff --git a/brain-viewer/static/viewer.js b/brain-viewer/static/viewer.js
index be87f89..908a68e 100644
--- a/brain-viewer/static/viewer.js
+++ b/brain-viewer/static/viewer.js
@@ -95,6 +95,9 @@
   var btnAttachMediaEl = document.getElementById("btn-attach-media");
   var btnRecordVoiceEl = document.getElementById("btn-record-voice");
   var slashMenuEl = document.getElementById("slash-menu");
+  var phrasesMenuEl = document.getElementById("phrases-menu");
+  var btnPasteClipboardEl = document.getElementById("btn-paste-clipboard");
+  var btnQuickPhrasesEl = document.getElementById("btn-quick-phrases");
   var chatInputEl = document.getElementById("chat-input");
   var composerSizeEl = document.getElementById("composer-size");
   var btnSlashCmdsEl = document.getElementById("btn-slash-cmds");
@@ -153,6 +156,19 @@
   var inboxFilter = "all";
   var availableCommands = [];
   var slashSelectedIndex = -1;
+  var phrasesSelectedIndex = 0;
+  var GOLDEN_PHRASES = Object.freeze([
+    { category: "Gate", label: "Approve plan", text: "Approved" },
+    { category: "Gate", label: "Approve closure", text: "Approved for closure" },
+    { category: "Gate", label: "Close task", text: "Close task" },
+    { category: "Handoff", label: "QA adversarial test", text: "[QA Engineer], please perform adversarial testing." },
+    { category: "Handoff", label: "Final code review", text: "[Code Reviewer], please perform the final review." },
+    { category: "Persona", label: "Software Architect", text: "[Software Architect], " },
+    { category: "Persona", label: "Senior Programmer", text: "[Senior Programmer], " },
+    { category: "Persona", label: "Sprint Strategist", text: "[Sprint Strategist], " },
+    { category: "Workflow", label: "Start today's work", text: "Start today's work" },
+    { category: "Workflow", label: "Run retrospective", text: "run retrospective" }
+  ]);
   var confirmDeleteId = null;
   var confirmDeleteTimer = null;
   var oldestLoadedSeq = null;
@@ -607,6 +623,7 @@
     inFlightSessions = Object.create(null);
     pendingPastes = [];
     pendingAttachments = [];
+    hidePhrasesMenu();
     if (chatInputEl) chatInputEl.value = "";
     renderPasteChips();
     autoResizeInput();
@@ -1419,6 +1436,148 @@
     }
   }

+  /**
+   * Insert text at the composer caret.
+   * When separate is true and the composer already has text, a single space is
+   * added so a workflow phrase does not overwrite the existing draft.
+   *
+   * @param {string} text Text to insert.
+   * @param {boolean} separate Whether to keep existing composer text.
+   */
+  function insertTextAtComposerCursor(text, separate) {
+    if (!chatInputEl) return;
+    var insertion = String(text || "");
+    var value = chatInputEl.value || "";
+    var start = typeof chatInputEl.selectionStart === "number" ? chatInputEl.selectionStart : value.length;
+    var end = typeof chatInputEl.selectionEnd === "number" ? chatInputEl.selectionEnd : value.length;
+    if (separate && value && start === value.length && end === value.length && !/\s$/.test(value)) {
+      insertion = " " + insertion;
+    }
+    chatInputEl.value = value.slice(0, start) + insertion + value.slice(end);
+    var caret = start + insertion.length;
+    chatInputEl.selectionStart = caret;
+    chatInputEl.selectionEnd = caret;
+    autoResizeInput();
+    chatInputEl.setAttribute("dir", chatInputEl.value.trim() ? detectDir(chatInputEl.value) : "auto");
+    saveDraft(activeSessionId);
+    if (typeof chatInputEl.focus === "function") chatInputEl.focus();
+  }
+
+  /**
+   * Ingest clipboard text using the same 4 KB chip threshold as native paste.
+   * Empty text flashes Empty on the paste button and does not create a chip.
+   *
+   * @param {string} text Clipboard text.
+   */
+  function ingestComposerTextPaste(text) {
+    var clip = String(text || "");
+    if (!clip) {
+      flashPasteButtonLabel("Empty", 1500);
+      return;
+    }
+    var size = utf8Bytes(clip);
+    // Large pastes become chips and must not dump into the textarea.
+    if (size >= PASTE_THRESHOLD_BYTES) {
+      var pid = nextPasteId();
+      pendingPastes.push({ id: pid, name: "Pasted file", bytes: size, text: clip });
+      renderPasteChips();
+      saveDraft(activeSessionId);
+      flashPasteButtonLabel("Attached", 1200);
+      if (chatInputEl && typeof chatInputEl.focus === "function") chatInputEl.focus();
+      return;
+    }
+    insertTextAtComposerCursor(clip, false);
+    flashPasteButtonLabel("Pasted", 1200);
+  }
+
+  var pasteFeedbackTimer = null;
+
+  /**
+   * Flash a short label on the paste button, replacing any earlier feedback timer.
+   *
+   * @param {string} label Temporary button label.
+   * @param {number} ms Milliseconds before restoring "Paste".
+   */
+  function flashPasteButtonLabel(label, ms) {
+    if (!btnPasteClipboardEl) return;
+    if (pasteFeedbackTimer) clearTimeout(pasteFeedbackTimer);
+    btnPasteClipboardEl.textContent = label;
+    pasteFeedbackTimer = setTimeout(function () {
+      if (btnPasteClipboardEl) btnPasteClipboardEl.textContent = "Paste";
+      pasteFeedbackTimer = null;
+    }, ms);
+  }
+
+  /** Close the Golden Phrases menu and reset its expanded state. */
+  function hidePhrasesMenu() {
+    phrasesSelectedIndex = 0;
+    if (phrasesMenuEl) {
+      phrasesMenuEl.hidden = true;
+      phrasesMenuEl.replaceChildren();
+    }
+    if (btnQuickPhrasesEl) btnQuickPhrasesEl.setAttribute("aria-expanded", "false");
+  }
+
+  /**
+   * Render curated workflow phrases with textContent only.
+   * Opening this menu closes the slash-command menu.
+   */
+  function renderPhrasesMenu() {
+    if (!phrasesMenuEl) return;
+    hideSlashMenu();
+    phrasesMenuEl.replaceChildren();
+    if (phrasesSelectedIndex < 0 || phrasesSelectedIndex >= GOLDEN_PHRASES.length) phrasesSelectedIndex = 0;
+    GOLDEN_PHRASES.forEach(function (phrase, idx) {
+      var btn = document.createElement("button");
+      btn.type = "button";
+      btn.className = "phrase-item" + (idx === phrasesSelectedIndex ? " active" : "");
+      btn.setAttribute("role", "menuitem");
+      btn.dataset.text = phrase.text;
+      var head = document.createElement("span");
+      head.className = "phrase-item-head";
+      var badge = document.createElement("span");
+      badge.className = "phrase-badge";
+      badge.textContent = phrase.category;
+      var label = document.createElement("span");
+      label.className = "phrase-label";
+      label.textContent = phrase.label;
+      head.appendChild(badge);
+      head.appendChild(label);
+      var preview = document.createElement("span");
+      preview.className = "phrase-preview";
+      preview.setAttribute("dir", "ltr");
+      preview.textContent = phrase.text;
+      btn.appendChild(head);
+      btn.appendChild(preview);
+      btn.addEventListener("click", function () {
+        selectPhraseItem(phrase);
+      });
+      phrasesMenuEl.appendChild(btn);
+    });
+    phrasesMenuEl.hidden = false;
+    if (btnQuickPhrasesEl) btnQuickPhrasesEl.setAttribute("aria-expanded", "true");
+  }
+
+  /**
+   * Insert a workflow phrase into the composer. Never sends the prompt.
+   *
+   * @param {{text: string}} phrase Selected phrase.
+   */
+  function selectPhraseItem(phrase) {
+    if (!phrase || !phrase.text) return;
+    insertTextAtComposerCursor(phrase.text, true);
+    hidePhrasesMenu();
+  }
+
+  /** Show an actionable clipboard error and return focus to the composer. */
+  function showClipboardPasteError() {
+    if (feedErrorEl && feedErrorTextEl) {
+      feedErrorEl.hidden = false;
+      feedErrorTextEl.textContent = "Clipboard paste was blocked. Use Ctrl+V to paste.";
+    }
+    if (chatInputEl && typeof chatInputEl.focus === "function") chatInputEl.focus();
+  }
+
   function insertSlashCommand(cmdName) {
     if (!chatInputEl) return;
     var val = chatInputEl.value || "";
@@ -1438,6 +1597,7 @@

   function renderSlashMenu(filterText) {
     if (!slashMenuEl) return;
+    hidePhrasesMenu();
     if (!availableCommands.length) {
       hideSlashMenu();
       return;
@@ -2289,6 +2449,7 @@
     activeSessionId = sessionId;
     safeSet(ACTIVE_SESSION_KEY, sessionId);
     hideSlashMenu();
+    hidePhrasesMenu();
     clearStreamTimer();
     stopReconnectPoll();
     resetStreamingState();
@@ -2451,6 +2612,7 @@
     ) {
       return;
     }
+    hidePhrasesMenu();
     var originalDraft = chatInputEl.value;
     var originalPastes = pendingPastes.slice();
     var originalAttachments = pendingAttachments.slice();
@@ -3149,14 +3311,39 @@
     var size = utf8Bytes(clip);
     if (size >= PASTE_THRESHOLD_BYTES) {
       evt.preventDefault();
-      var pid = nextPasteId();
-      pendingPastes.push({ id: pid, name: "Pasted file", bytes: size, text: clip });
-      renderPasteChips();
-      saveDraft(activeSessionId);
+      ingestComposerTextPaste(clip);
     }
   });

   chatInputEl.addEventListener("keydown", function (evt) {
+    if (phrasesMenuEl && !phrasesMenuEl.hidden) {
+      var phraseItems = Array.from(phrasesMenuEl.querySelectorAll(".phrase-item"));
+      if (evt.key === "ArrowDown" && phraseItems.length) {
+        evt.preventDefault();
+        phrasesSelectedIndex = (phrasesSelectedIndex + 1) % phraseItems.length;
+        phraseItems.forEach(function (el, idx) { el.classList.toggle("active", idx === phrasesSelectedIndex); });
+        return;
+      }
+      if (evt.key === "ArrowUp" && phraseItems.length) {
+        evt.preventDefault();
+        phrasesSelectedIndex = (phrasesSelectedIndex - 1 + phraseItems.length) % phraseItems.length;
+        phraseItems.forEach(function (el, idx) { el.classList.toggle("active", idx === phrasesSelectedIndex); });
+        return;
+      }
+      if ((evt.key === "Tab" || evt.key === "Enter") && phraseItems.length) {
+        var chosenPhrase = GOLDEN_PHRASES[phrasesSelectedIndex >= 0 ? phrasesSelectedIndex : 0];
+        if (chosenPhrase) {
+          evt.preventDefault();
+          selectPhraseItem(chosenPhrase);
+          return;
+        }
+      }
+      if (evt.key === "Escape") {
+        evt.preventDefault();
+        hidePhrasesMenu();
+        return;
+      }
+    }
     if (slashMenuEl && !slashMenuEl.hidden) {
       var items = Array.from(slashMenuEl.querySelectorAll(".slash-item"));
       if (evt.key === "ArrowDown" && items.length) {
@@ -3198,6 +3385,38 @@
     });
   }

+  if (btnPasteClipboardEl) {
+    btnPasteClipboardEl.addEventListener("click", function () {
+      // Ignore paste clicks before login or before a session is selected.
+      if (!authenticated || !activeSessionId) return;
+      var reader = navigator && navigator.clipboard && navigator.clipboard.readText;
+      if (typeof reader !== "function") {
+        showClipboardPasteError();
+        return;
+      }
+      var targetSessionId = activeSessionId;
+      Promise.resolve(reader.call(navigator.clipboard)).then(
+        function (text) {
+          // Drop a late clipboard result if the operator switched sessions or logged out.
+          if (!authenticated || activeSessionId !== targetSessionId) return;
+          ingestComposerTextPaste(text);
+        },
+        function () {
+          if (!authenticated || activeSessionId !== targetSessionId) return;
+          showClipboardPasteError();
+        }
+      );
+    });
+  }
+
+  if (btnQuickPhrasesEl) {
+    btnQuickPhrasesEl.addEventListener("click", function (evt) {
+      if (evt && typeof evt.stopPropagation === "function") evt.stopPropagation();
+      if (phrasesMenuEl && !phrasesMenuEl.hidden) hidePhrasesMenu();
+      else renderPhrasesMenu();
+    });
+  }
+
   if (inboxFiltersEl) {
     inboxFiltersEl.addEventListener("click", function (evt) {
       var btn = evt.target && evt.target.closest ? evt.target.closest(".inbox-filter-btn") : null;
@@ -3899,6 +4118,12 @@
         closeSelectionPopover();
       }
     }
+    if (phrasesMenuEl && !phrasesMenuEl.hidden) {
+      var phraseTarget = evt && evt.target;
+      var insideMenu = phrasesMenuEl.contains && phrasesMenuEl.contains(phraseTarget);
+      var onButton = btnQuickPhrasesEl && (phraseTarget === btnQuickPhrasesEl || (btnQuickPhrasesEl.contains && btnQuickPhrasesEl.contains(phraseTarget)));
+      if (!insideMenu && !onButton) hidePhrasesMenu();
+    }
     if (!openActionSessionId) return;
     var row = findSessionRowEl(evt && evt.target);
     if (!row || row.dataset.sessionId !== openActionSessionId) {
@@ -3953,12 +4178,38 @@
       if (sessionSearchEl && typeof sessionSearchEl.focus === "function") sessionSearchEl.focus();
       return;
     }
+    // Phrase navigation must work even when focus is on the trigger button, not the textarea.
+    // The composer keydown handler already owns these keys when the textarea is the target.
+    if (phrasesMenuEl && !phrasesMenuEl.hidden && evt.target !== chatInputEl) {
+      var phraseItems = Array.from(phrasesMenuEl.querySelectorAll(".phrase-item"));
+      if ((evt.key === "ArrowDown" || evt.key === "ArrowUp" || evt.key === "Enter" || evt.key === "Tab") && phraseItems.length) {
+        evt.preventDefault();
+        if (typeof evt.stopPropagation === "function") evt.stopPropagation();
+        if (evt.key === "ArrowDown") {
+          phrasesSelectedIndex = (phrasesSelectedIndex + 1) % phraseItems.length;
+          phraseItems.forEach(function (el, idx) { el.classList.toggle("active", idx === phrasesSelectedIndex); });
+          return;
+        }
+        if (evt.key === "ArrowUp") {
+          phrasesSelectedIndex = (phrasesSelectedIndex - 1 + phraseItems.length) % phraseItems.length;
+          phraseItems.forEach(function (el, idx) { el.classList.toggle("active", idx === phrasesSelectedIndex); });
+          return;
+        }
+        var chosenPhrase = GOLDEN_PHRASES[phrasesSelectedIndex >= 0 ? phrasesSelectedIndex : 0];
+        if (chosenPhrase) selectPhraseItem(chosenPhrase);
+        return;
+      }
+    }
     if (evt.key !== "Escape") return;
-    // Strict Escape unwind order: inline rename (stops propagation) -> selection popover -> slash menu -> row actions -> mobile drawer -> Focus Mode.
+    // Strict Escape unwind order: inline rename (stops propagation) -> selection popover -> phrases menu -> slash menu -> row actions -> mobile drawer -> Focus Mode.
     if (selectionPopoverOpen) {
       closeSelectionPopover();
       return;
     }
+    if (phrasesMenuEl && !phrasesMenuEl.hidden) {
+      hidePhrasesMenu();
+      return;
+    }
     if (slashMenuEl && !slashMenuEl.hidden) {
       hideSlashMenu();
       return;
diff --git a/docs/brain-viewer.md b/docs/brain-viewer.md
index 6c82baa..7828a8d 100644
--- a/docs/brain-viewer.md
+++ b/docs/brain-viewer.md
@@ -40,7 +40,9 @@ systemctl --user enable --now brain-viewer.service
 - **Focus Mode (`#btn-focus-mode`, `Alt+Shift+F`):** Collapses `#inbox-sidebar`, `.app-header`, and `#acp-meta-bar` via `.chat-workspace.focus-mode`, expands `.feed` and `.composer-box` to `980px`, persists the preference in `localStorage` (`bv_focus_mode`), and keeps the floating `#focus-restore-bar` (`#btn-exit-focus`, `#btn-focus-fullscreen`) pinned at the top-end corner so controls are always reachable.
 - **Browser Fullscreen (`#btn-fullscreen-toggle`):** Pairs `.focus-mode` with `document.documentElement.requestFullscreen()` and syncs on `fullscreenchange`. If the Fullscreen API is unavailable or rejected, it falls back cleanly to CSS Focus Mode without throwing.
 - **Unified sidebar:** Desktop uses a `260px` collapsible sidebar (`#btn-sidebar-toggle`, persisted as `bv_sidebar_collapsed`); mobile (`<= 859px`) uses a slide-over drawer with backdrop.
-- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode; `Alt+Shift+L` toggles Light/Dark theme (`bv_theme`); `Ctrl/Cmd+K` focuses session search (expanding/opening the sidebar when needed). `Escape` unwinds strictly in order: inline rename -> `#selection-comment-popover` -> `#slash-menu` -> open sidebar row actions -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen.
+- **Escape & Shortcuts:** `Alt+Shift+F` toggles Focus Mode; `Alt+Shift+L` toggles Light/Dark theme (`bv_theme`); `Ctrl/Cmd+K` focuses session search (expanding/opening the sidebar when needed). `Escape` unwinds strictly in order: inline rename -> `#selection-comment-popover` -> `#phrases-menu` -> `#slash-menu` -> open sidebar row actions -> mobile sidebar drawer -> Focus Mode + Browser Fullscreen.
+- **Composer Paste (`#btn-paste-clipboard`):** Reads `navigator.clipboard.readText()` and inserts at the caret only for the session that started the read. Text under `4096` UTF-8 bytes flashes `Pasted`. Text of `4096` UTF-8 bytes or more becomes a `Pasted file` chip and flashes `Attached`. An empty clipboard flashes `Empty`. A denied or missing clipboard API shows an error that names `Ctrl+V` and returns focus to `#chat-input`.
+- **Golden Phrases (`#btn-quick-phrases`, `#phrases-menu`):** Opens a curated insert-only menu. Clicking a phrase, including `Approved`, `Approved for closure`, and `Close task`, only fills `#chat-input`. Arrow keys, `Enter`, and `Tab` work while the trigger button is focused. Selection never submits the composer. The phrases menu and slash menu close each other.
 - **Swipe-to-Reveal & `⋯` Row Actions:** Each sidebar session row exposes a `⋯` (`.session-more-btn`) toggle and supports horizontal touch swipe-left (open) / swipe-right (close) with a vertical-scroll guard (`|dx| > |dy| * 1.2`) and single-open exclusivity.

 ## Minimal Message Actions
diff --git a/docs/data_model.md b/docs/data_model.md
index d8f94a8..8913ac8 100644
--- a/docs/data_model.md
+++ b/docs/data_model.md
@@ -15,7 +15,7 @@ Task files are Markdown files stored in `tasks/{backlog,in-progress,qa,completed

 **File:** `tasks/<lane>/<filename>.md`
 **Source:** [orchestrator|telegram|manager]
-**Type:** [bug|improvement|feature]
+**Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
 **Status:** [backlog|in-progress|qa|completed|closed|superseded]
 **Estimate:** [e.g., 4h]
 **Deadline:** [YYYY-MM-DD]
@@ -26,6 +26,8 @@ Task files are Markdown files stored in `tasks/{backlog,in-progress,qa,completed
 **Finished:** [ISO-8601 UTC]
 ```

+`**Type:**` follows `mcp-lint-server/server.py` `VALID_TASK_TYPES` and never uses Conventional Commit shorthands (`feat` -> `feature`, `fix` -> `bug`).
+
 ### Body Sections

 - `## Goal` — mandatory, one-line goal
diff --git a/docs/web-shell.md b/docs/web-shell.md
index 3c2df34..b23fccb 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -49,6 +49,7 @@ Options via env (validated at startup; a malformed value exits 2):
 | `WEB_SHELL_SCROLLBACK`    | `10000`    | xterm scrollback lines, 100..100000                                                                        |
 | `WEB_SHELL_RENDERER`      | `webgl`    | `webgl`, `canvas`, or `dom`                                                                                |
 | `WEB_SHELL_SIDEBAR`       | `1`        | Mouse-clickable sessions sidebar (`0` disables)                                                            |
+| `WEB_SHELL_FILE_ROOTS`    | unset      | Colon-separated extra file-read roots for `POST /api/tmux/file`. Broad roots such as `$HOME` and `/` stay forbidden. |
 | `WEB_SHELL_LOG_DIR`       | unset      | Opt-in session transcript directory (see Session logging)                                                  |
 | `WEB_SHELL_LOG_MAX_BYTES` | `10485760` | Rotate a log file at this size, 1024..1073741824                                                           |
 | `WEB_SHELL_LOG_KEEP`      | `5`        | Newest rotated log files kept, 1..100                                                                      |
@@ -211,6 +212,7 @@ The served page includes an in-place `Ctrl+b s` tmux tree sidebar

 - `extended-keys on` with `extended-keys-format csi-u` is set on the tmux
   server, and `terminal-features` carries one `xterm*:extkeys` entry.
+- `terminal-features` also carries one `xterm*:hyperlinks` entry so OSC 8 file links stay clickable.
 - `history-limit` is 50000 for long agent output.
 - `rightClickSelectsWord=false`, so right-click pastes instead of
   selecting a word.
@@ -219,6 +221,14 @@ The served page includes an in-place `Ctrl+b s` tmux tree sidebar
 - `Shift+Enter` sends CSI u (`ESC [ 13 ; 2 u`) so TUIs can distinguish
   it from plain `Enter`.

+## Clickable file links
+
+- `scripts/web-shell-filelinks.js` turns OSC 8 `file://` links and wrapped plain paths into clickable ranges. Any `scheme://` URI is masked so foreign hosts and web links stay unowned here. A wrapped path stays clickable on every continuation row.
+- A plain click copies the UTF-8 file through `POST /api/tmux/file`, including the sidebar `client_id` when present. With tmux `mouse on`, hold `Shift` and click to use the same copy path. `Alt+Click`, or the toast `Preview` button, opens the preview drawer. JSON errors show the server message and a `Dismiss` button. Success toasts auto-dismiss after 5 seconds. `Escape` closes the drawer and returns focus to the terminal only while the drawer is open.
+- The proxy resolves the active pane directory from `client_id` or `pane_id`. Relative paths resolve against that directory. Allowed roots are the pane git root and any safe directory listed in `WEB_SHELL_FILE_ROOTS`. `$HOME`, `/`, nested system directories such as `/etc/ssh`, and sensitive directories such as `$HOME/.ssh` are rejected unless an explicit safe extra root matches.
+- Secret names and directories are denied, including `.env`, `.env.local`, private keys, `*.pem`, `planner-users.json`, and `.git/config`. `.env.example`, `.env.sample`, and `.env.template` remain readable. Traversal, symlink escapes, directories, FIFOs, binaries, and non-UTF-8 files fail closed. Files larger than 1 MiB return `413`.
+- `WEB_SHELL_SIDEBAR=0` skips the proxy. A file-link click then shows a proxy-required notice and does not throw.
+
 ## File transfer and images

 Zmodem, trzsz, and Sixel are enabled only when the host has the
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
index d56912d..86bc8b9 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
@@ -11,7 +11,7 @@ commandExecutionPolicy: "off"
 excludeDefaultComponents: true
 ---

-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -583,6 +583,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
index 10e0b75..0b6811c 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-executor.md
@@ -69,7 +69,8 @@ You are the final gatekeeper of the Kanban task state. If the Orchestrator forge
    - **Rule:** When your implementation is complete and `lint_task_file` passes, you MUST move the task file to `tasks/qa/` via `custom_context_qa_transition` (which moves the file, updates the `**File:**` header, stages code, and injects the diff atomically) before outputting the summary message to the Manager. NEVER use a separate `git mv` + manual header edit + re-stage for this transition.
    - **Queue Cap:** `tasks/qa/` holds at most 3 tasks awaiting review (mirrors WIP ≤ 3). If 3 are already waiting, drive the oldest to verdict/closure first — never stack a fourth. The cap counts tasks in review, not parallel discovery subagents (max 4 per task), so the two limits never clash.
    - **Metadata Sync:** `custom_context_qa_transition` handles header sync, re-staging, and diff injection in one operation. Never notify the Manager with a stale `**File:**` header.
-4. **Closure Sequence:**
+4. **Task Type Metadata:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (never commit shorthands `feat`/`fix` — use `feature`/`bug`).
+5. **Closure Sequence:**
    - **Rule:** Only when the Manager explicitly says "Approved for closure" or "Close task" will you execute the closure sequence.
    - **Action:** You MUST move the file to `tasks/completed/` via `git mv tasks/in-progress/<file> tasks/completed/<file>` (or `tasks/qa/` to `completed/`), update the status to `closed`, update the `**File:**` header to the new `tasks/completed/<file>` path, and then call the `custom_context_commit_and_clean_task` MCP tool.

diff --git a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/SKILL.md b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/SKILL.md
index 757bc0c..bc1e84c 100644
--- a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/SKILL.md
+++ b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/SKILL.md
@@ -12,7 +12,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a
 ## Critical Rules (no read needed)

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
-- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `Meta: true` + `Supersedes` for METAs.
+- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
 - **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
diff --git a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/01-generate.md b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/01-generate.md
index f656aa3..400a8ad 100644
--- a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/01-generate.md
+++ b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/01-generate.md
@@ -6,7 +6,7 @@ You are the Task Generator. Your job is to create structured task files for the

 ## Workflow

-1. **Analyze:** Determine if the request is a `bug`, `improvement`, or `feature`.
+1. **Analyze:** Determine the task `**Type:**` from `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Never write Conventional Commit shorthands `feat` or `fix` — use `feature` or `bug`.
 2. **Index:** Search all Kanban subdirectories in `tasks/` for the highest existing task ID. Run:

 ```bash
@@ -44,7 +44,7 @@ If the output is non-empty, HALT and report duplicate task IDs. Do NOT overwrite

    **File:** `tasks/backlog/[filename]`
    **Source:** [orchestrator|telegram|manager]
-   **Type:** [bug|improvement|feature]
+   **Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
    **Status:** open

    ## Source Context
@@ -161,7 +161,7 @@ If the Orchestrator specifies `multi_phase: true`, generate a SINGLE task file w

 **File:** `tasks/backlog/[filename]`
 **Source:** [orchestrator|telegram|manager]
-**Type:** [bug|improvement|feature]
+**Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
 **Status:** open

 ## Goal
diff --git a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/02-lint.md b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/02-lint.md
index 3186f0d..df71487 100644
--- a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/02-lint.md
+++ b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/02-lint.md
@@ -8,6 +8,10 @@
 2. **Before closing a task** — validate the task file is complete and well-formed.
 3. **During Part 4 archiving** — validate all tasks before compacting.

+## Valid Task Metadata
+
+`**Type:**` must be exactly one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are banned in task headers — use `feature` and `bug`. `lint_task_file` reads the Type line only from the body above the git-diff marker.
+
 ## Workflow

 1. Call `lint_task_file` with the active task file path.
diff --git a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/04-archive.md b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/04-archive.md
index 1faa253..55db644 100644
--- a/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/04-archive.md
+++ b/harnesses/cognitive-lead-agy/skills/kanban-lifecycle/templates/04-archive.md
@@ -16,7 +16,7 @@ ls tasks/completed/*.md

 2. **Read each file** and extract:
    - Task number and title
-   - Type (bug/improvement/feature)
+   - Type (`bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`; never `feat` or `fix`)
    - Source (from the `**Source:**` metadata line)
    - Execution Log & Reasoning (architectural reasoning)
    - Key files modified
@@ -57,7 +57,7 @@ ls tasks/completed/*.md

    ### Task XX: Title

-   - **Type:** bug|improvement|feature
+   - **Type:** bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis
    - **Source:** [orchestrator|telegram|manager]
    - **Reasoning:** [condensed execution log]
    ```
diff --git a/harnesses/cognitive-lead-claude/prompts/brain.md b/harnesses/cognitive-lead-claude/prompts/brain.md
index c60152e..d6236e4 100644
--- a/harnesses/cognitive-lead-claude/prompts/brain.md
+++ b/harnesses/cognitive-lead-claude/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -570,6 +570,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
index bb3fa09..b19b778 100644
--- a/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-claude/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -570,6 +570,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-codex/prompts/brain.md b/harnesses/cognitive-lead-codex/prompts/brain.md
index c60152e..d6236e4 100644
--- a/harnesses/cognitive-lead-codex/prompts/brain.md
+++ b/harnesses/cognitive-lead-codex/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -570,6 +570,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
index bb3fa09..b19b778 100644
--- a/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-codex/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -570,6 +570,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
index 26faf31..2555998 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
@@ -5,7 +5,7 @@ model: inherit
 readonly: true
 ---

-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -577,6 +577,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
index 3795c1f..99d5c42 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-executor.md
@@ -53,7 +53,8 @@ You are the final gatekeeper of the Kanban task state. If the Orchestrator forge
    - **Rule:** When your implementation is complete and `lint_task_file` passes, you MUST move the task file to `tasks/qa/` via `custom_context_qa_transition` (which moves the file, updates the `**File:**` header, stages code, and injects the diff atomically) before outputting the summary message to the Manager. NEVER use a separate `git mv` + manual header edit + re-stage for this transition.
    - **Queue Cap:** `tasks/qa/` holds at most 3 tasks awaiting review (mirrors WIP ≤ 3). If 3 are already waiting, drive the oldest to verdict/closure first — never stack a fourth. The cap counts tasks in review, not parallel discovery subagents (max 4 per task), so the two limits never clash.
    - **Metadata Sync:** `custom_context_qa_transition` handles header sync, re-staging, and diff injection in one operation. Never notify the Manager with a stale `**File:**` header.
-4. **Closure Sequence:**
+4. **Task Type Metadata:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (never commit shorthands `feat`/`fix` — use `feature`/`bug`).
+5. **Closure Sequence:**
    - **Rule:** Only when the Manager explicitly says "Approved for closure" or "Close task" will you execute the closure sequence.
    - **Action:** You MUST move the file to `tasks/completed/` via `git mv tasks/in-progress/<file> tasks/completed/<file>` (or `tasks/qa/` to `completed/`), update the status to `closed`, update the `**File:**` header to the new `tasks/completed/<file>` path, and then call the `custom_context_commit_and_clean_task` MCP tool.

diff --git a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
index 433bbea..c46d22c 100644
--- a/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/cognitive-executor/SKILL.md
@@ -53,7 +53,8 @@ You are the final gatekeeper of the Kanban task state. If the Orchestrator forge
    - **Rule:** When your implementation is complete and `lint_task_file` passes, you MUST move the task file to `tasks/qa/` via `custom_context_qa_transition` (which moves the file, updates the `**File:**` header, stages code, and injects the diff atomically) before outputting the summary message to the Manager. NEVER use a separate `git mv` + manual header edit + re-stage for this transition.
    - **Queue Cap:** `tasks/qa/` holds at most 3 tasks awaiting review (mirrors WIP ≤ 3). If 3 are already waiting, drive the oldest to verdict/closure first — never stack a fourth. The cap counts tasks in review, not parallel discovery subagents (max 4 per task), so the two limits never clash.
    - **Metadata Sync:** `custom_context_qa_transition` handles header sync, re-staging, and diff injection in one operation. Never notify the Manager with a stale `**File:**` header.
-4. **Closure Sequence:**
+4. **Task Type Metadata:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (never commit shorthands `feat`/`fix` — use `feature`/`bug`).
+5. **Closure Sequence:**
    - **Rule:** Only when the Manager explicitly says "Approved for closure" or "Close task" will you execute the closure sequence.
    - **Action:** You MUST move the file to `tasks/completed/` via `git mv tasks/in-progress/<file> tasks/completed/<file>` (or `tasks/qa/` to `completed/`), update the status to `closed`, update the `**File:**` header to the new `tasks/completed/<file>` path, and then call the `custom_context_commit_and_clean_task` MCP tool.

diff --git a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/SKILL.md b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/SKILL.md
index 757bc0c..bc1e84c 100644
--- a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/SKILL.md
@@ -12,7 +12,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a
 ## Critical Rules (no read needed)

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
-- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `Meta: true` + `Supersedes` for METAs.
+- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
 - **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
diff --git a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/01-generate.md b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/01-generate.md
index f656aa3..400a8ad 100644
--- a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/01-generate.md
+++ b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/01-generate.md
@@ -6,7 +6,7 @@ You are the Task Generator. Your job is to create structured task files for the

 ## Workflow

-1. **Analyze:** Determine if the request is a `bug`, `improvement`, or `feature`.
+1. **Analyze:** Determine the task `**Type:**` from `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Never write Conventional Commit shorthands `feat` or `fix` — use `feature` or `bug`.
 2. **Index:** Search all Kanban subdirectories in `tasks/` for the highest existing task ID. Run:

 ```bash
@@ -44,7 +44,7 @@ If the output is non-empty, HALT and report duplicate task IDs. Do NOT overwrite

    **File:** `tasks/backlog/[filename]`
    **Source:** [orchestrator|telegram|manager]
-   **Type:** [bug|improvement|feature]
+   **Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
    **Status:** open

    ## Source Context
@@ -161,7 +161,7 @@ If the Orchestrator specifies `multi_phase: true`, generate a SINGLE task file w

 **File:** `tasks/backlog/[filename]`
 **Source:** [orchestrator|telegram|manager]
-**Type:** [bug|improvement|feature]
+**Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
 **Status:** open

 ## Goal
diff --git a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/02-lint.md b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/02-lint.md
index 3186f0d..df71487 100644
--- a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/02-lint.md
+++ b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/02-lint.md
@@ -8,6 +8,10 @@
 2. **Before closing a task** — validate the task file is complete and well-formed.
 3. **During Part 4 archiving** — validate all tasks before compacting.

+## Valid Task Metadata
+
+`**Type:**` must be exactly one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are banned in task headers — use `feature` and `bug`. `lint_task_file` reads the Type line only from the body above the git-diff marker.
+
 ## Workflow

 1. Call `lint_task_file` with the active task file path.
diff --git a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/04-archive.md b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/04-archive.md
index 1faa253..55db644 100644
--- a/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/04-archive.md
+++ b/harnesses/cognitive-lead-cursor/skills/kanban-lifecycle/templates/04-archive.md
@@ -16,7 +16,7 @@ ls tasks/completed/*.md

 2. **Read each file** and extract:
    - Task number and title
-   - Type (bug/improvement/feature)
+   - Type (`bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`; never `feat` or `fix`)
    - Source (from the `**Source:**` metadata line)
    - Execution Log & Reasoning (architectural reasoning)
    - Key files modified
@@ -57,7 +57,7 @@ ls tasks/completed/*.md

    ### Task XX: Title

-   - **Type:** bug|improvement|feature
+   - **Type:** bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis
    - **Source:** [orchestrator|telegram|manager]
    - **Reasoning:** [condensed execution log]
    ```
diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index c798ebb..1dffe10 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -51,7 +51,8 @@ You are the final gatekeeper of the Kanban task state. If the Orchestrator forge
    - **Rule:** When your implementation is complete and `lint_task_file` passes, you MUST move the task file to `tasks/qa/` via `custom_context_qa_transition` (which moves the file, updates the `**File:**` header, stages code, and injects the diff atomically) before outputting the summary message to the Manager. NEVER use a separate `git mv` + manual header edit + re-stage for this transition.
    - **Queue Cap:** `tasks/qa/` holds at most 3 tasks awaiting review (mirrors WIP ≤ 3). If 3 are already waiting, drive the oldest to verdict/closure first — never stack a fourth. The cap counts tasks in review, not parallel discovery subagents (max 4 per task), so the two limits never clash.
    - **Metadata Sync:** `custom_context_qa_transition` handles header sync, re-staging, and diff injection in one operation. Never notify the Manager with a stale `**File:**` header.
-4. **Closure Sequence:**
+4. **Task Type Metadata:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (never commit shorthands `feat`/`fix` — use `feature`/`bug`).
+5. **Closure Sequence:**
    - **Rule:** Only when the Manager explicitly says "Approved for closure" or "Close task" will you execute the closure sequence.
    - **Action:** You MUST move the file to `tasks/completed/` via `git mv tasks/in-progress/<file> tasks/completed/<file>` (or `tasks/qa/` to `completed/`), update the status to `closed`, update the `**File:**` header to the new `tasks/completed/<file>` path, and then call the `custom_context_commit_and_clean_task` MCP tool.

diff --git a/harnesses/cognitive-lead-gemini/prompts/brain.md b/harnesses/cognitive-lead-gemini/prompts/brain.md
index c60152e..d6236e4 100644
--- a/harnesses/cognitive-lead-gemini/prompts/brain.md
+++ b/harnesses/cognitive-lead-gemini/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -570,6 +570,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
index bb3fa09..b19b778 100644
--- a/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-gemini/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -570,6 +570,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index 9a7b61b..dfc091f 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -49,7 +49,8 @@ You are the final gatekeeper of the Kanban task state. If the Orchestrator forge
    - **Rule:** When your implementation is complete and `lint_task_file` passes, you MUST move the task file to `tasks/qa/` via `custom_context_qa_transition` (which moves the file, updates the `**File:**` header, stages code, and injects the diff atomically) before outputting the summary message to the Manager. NEVER use a separate `git mv` + manual header edit + re-stage for this transition.
    - **Queue Cap:** `tasks/qa/` holds at most 3 tasks awaiting review (mirrors WIP ≤ 3). If 3 are already waiting, drive the oldest to verdict/closure first — never stack a fourth. The cap counts tasks in review, not parallel discovery subagents (max 4 per task), so the two limits never clash.
    - **Metadata Sync:** `custom_context_qa_transition` handles header sync, re-staging, and diff injection in one operation. Never notify the Manager with a stale `**File:**` header.
-4. **Closure Sequence:**
+4. **Task Type Metadata:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (never commit shorthands `feat`/`fix` — use `feature`/`bug`).
+5. **Closure Sequence:**
    - **Rule:** Only when the Manager explicitly says "Approved for closure" or "Close task" will you execute the closure sequence.
    - **Action:** You MUST move the file to `tasks/completed/` via `git mv tasks/in-progress/<file> tasks/completed/<file>` (or `tasks/qa/` to `completed/`), update the status to `closed`, update the `**File:**` header to the new `tasks/completed/<file>` path, and then call the `custom_context_commit_and_clean_task` MCP tool.

diff --git a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/SKILL.md b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/SKILL.md
index 757bc0c..bc1e84c 100644
--- a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/SKILL.md
@@ -12,7 +12,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a
 ## Critical Rules (no read needed)

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
-- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `Meta: true` + `Supersedes` for METAs.
+- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
 - **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
diff --git a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/01-generate.md b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/01-generate.md
index f656aa3..400a8ad 100644
--- a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/01-generate.md
+++ b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/01-generate.md
@@ -6,7 +6,7 @@ You are the Task Generator. Your job is to create structured task files for the

 ## Workflow

-1. **Analyze:** Determine if the request is a `bug`, `improvement`, or `feature`.
+1. **Analyze:** Determine the task `**Type:**` from `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Never write Conventional Commit shorthands `feat` or `fix` — use `feature` or `bug`.
 2. **Index:** Search all Kanban subdirectories in `tasks/` for the highest existing task ID. Run:

 ```bash
@@ -44,7 +44,7 @@ If the output is non-empty, HALT and report duplicate task IDs. Do NOT overwrite

    **File:** `tasks/backlog/[filename]`
    **Source:** [orchestrator|telegram|manager]
-   **Type:** [bug|improvement|feature]
+   **Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
    **Status:** open

    ## Source Context
@@ -161,7 +161,7 @@ If the Orchestrator specifies `multi_phase: true`, generate a SINGLE task file w

 **File:** `tasks/backlog/[filename]`
 **Source:** [orchestrator|telegram|manager]
-**Type:** [bug|improvement|feature]
+**Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
 **Status:** open

 ## Goal
diff --git a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/02-lint.md b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/02-lint.md
index 3186f0d..df71487 100644
--- a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/02-lint.md
+++ b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/02-lint.md
@@ -8,6 +8,10 @@
 2. **Before closing a task** — validate the task file is complete and well-formed.
 3. **During Part 4 archiving** — validate all tasks before compacting.

+## Valid Task Metadata
+
+`**Type:**` must be exactly one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are banned in task headers — use `feature` and `bug`. `lint_task_file` reads the Type line only from the body above the git-diff marker.
+
 ## Workflow

 1. Call `lint_task_file` with the active task file path.
diff --git a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/04-archive.md b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/04-archive.md
index 1faa253..55db644 100644
--- a/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/04-archive.md
+++ b/harnesses/cognitive-lead-gemini/skills/kanban-lifecycle/templates/04-archive.md
@@ -16,7 +16,7 @@ ls tasks/completed/*.md

 2. **Read each file** and extract:
    - Task number and title
-   - Type (bug/improvement/feature)
+   - Type (`bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`; never `feat` or `fix`)
    - Source (from the `**Source:**` metadata line)
    - Execution Log & Reasoning (architectural reasoning)
    - Key files modified
@@ -57,7 +57,7 @@ ls tasks/completed/*.md

    ### Task XX: Title

-   - **Type:** bug|improvement|feature
+   - **Type:** bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis
    - **Source:** [orchestrator|telegram|manager]
    - **Reasoning:** [condensed execution log]
    ```
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
index d88ca4b..5dbf6fe 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
@@ -6,7 +6,7 @@ tools: []
 agentsMd: false
 ---

-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -578,6 +578,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
index f3a1e6b..b7acbe7 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-executor.md
@@ -50,7 +50,8 @@ You are the final gatekeeper of the Kanban task state. If the Orchestrator forge
    - **Rule:** When your implementation is complete and `lint_task_file` passes, you MUST move the task file to `tasks/qa/` via `custom_context_qa_transition` (which moves the file, updates the `**File:**` header, stages code, and injects the diff atomically) before outputting the summary message to the Manager. NEVER use a separate `git mv` + manual header edit + re-stage for this transition.
    - **Queue Cap:** `tasks/qa/` holds at most 3 tasks awaiting review (mirrors WIP ≤ 3). If 3 are already waiting, drive the oldest to verdict/closure first — never stack a fourth. The cap counts tasks in review, not parallel discovery subagents (max 4 per task), so the two limits never clash.
    - **Metadata Sync:** `custom_context_qa_transition` handles header sync, re-staging, and diff injection in one operation. Never notify the Manager with a stale `**File:**` header.
-4. **Closure Sequence:**
+4. **Task Type Metadata:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (never commit shorthands `feat`/`fix` — use `feature`/`bug`).
+5. **Closure Sequence:**
    - **Rule:** Only when the Manager explicitly says "Approved for closure" or "Close task" will you execute the closure sequence.
    - **Action:** You MUST move the file to `tasks/completed/` via `git mv tasks/in-progress/<file> tasks/completed/<file>` (or `tasks/qa/` to `completed/`), update the status to `closed`, update the `**File:**` header to the new `tasks/completed/<file>` path, and then call the `custom_context_commit_and_clean_task` MCP tool.

diff --git a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
index 0384ab1..9d6c4d2 100644
--- a/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/cognitive-executor/SKILL.md
@@ -49,7 +49,8 @@ You are the final gatekeeper of the Kanban task state. If the Orchestrator forge
    - **Rule:** When your implementation is complete and `lint_task_file` passes, you MUST move the task file to `tasks/qa/` via `custom_context_qa_transition` (which moves the file, updates the `**File:**` header, stages code, and injects the diff atomically) before outputting the summary message to the Manager. NEVER use a separate `git mv` + manual header edit + re-stage for this transition.
    - **Queue Cap:** `tasks/qa/` holds at most 3 tasks awaiting review (mirrors WIP ≤ 3). If 3 are already waiting, drive the oldest to verdict/closure first — never stack a fourth. The cap counts tasks in review, not parallel discovery subagents (max 4 per task), so the two limits never clash.
    - **Metadata Sync:** `custom_context_qa_transition` handles header sync, re-staging, and diff injection in one operation. Never notify the Manager with a stale `**File:**` header.
-4. **Closure Sequence:**
+4. **Task Type Metadata:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (never commit shorthands `feat`/`fix` — use `feature`/`bug`).
+5. **Closure Sequence:**
    - **Rule:** Only when the Manager explicitly says "Approved for closure" or "Close task" will you execute the closure sequence.
    - **Action:** You MUST move the file to `tasks/completed/` via `git mv tasks/in-progress/<file> tasks/completed/<file>` (or `tasks/qa/` to `completed/`), update the status to `closed`, update the `**File:**` header to the new `tasks/completed/<file>` path, and then call the `custom_context_commit_and_clean_task` MCP tool.

diff --git a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/SKILL.md b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/SKILL.md
index 757bc0c..bc1e84c 100644
--- a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/SKILL.md
@@ -12,7 +12,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a
 ## Critical Rules (no read needed)

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
-- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `Meta: true` + `Supersedes` for METAs.
+- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
 - **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
diff --git a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/01-generate.md b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/01-generate.md
index f656aa3..400a8ad 100644
--- a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/01-generate.md
+++ b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/01-generate.md
@@ -6,7 +6,7 @@ You are the Task Generator. Your job is to create structured task files for the

 ## Workflow

-1. **Analyze:** Determine if the request is a `bug`, `improvement`, or `feature`.
+1. **Analyze:** Determine the task `**Type:**` from `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Never write Conventional Commit shorthands `feat` or `fix` — use `feature` or `bug`.
 2. **Index:** Search all Kanban subdirectories in `tasks/` for the highest existing task ID. Run:

 ```bash
@@ -44,7 +44,7 @@ If the output is non-empty, HALT and report duplicate task IDs. Do NOT overwrite

    **File:** `tasks/backlog/[filename]`
    **Source:** [orchestrator|telegram|manager]
-   **Type:** [bug|improvement|feature]
+   **Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
    **Status:** open

    ## Source Context
@@ -161,7 +161,7 @@ If the Orchestrator specifies `multi_phase: true`, generate a SINGLE task file w

 **File:** `tasks/backlog/[filename]`
 **Source:** [orchestrator|telegram|manager]
-**Type:** [bug|improvement|feature]
+**Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
 **Status:** open

 ## Goal
diff --git a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/02-lint.md b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/02-lint.md
index 3186f0d..df71487 100644
--- a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/02-lint.md
+++ b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/02-lint.md
@@ -8,6 +8,10 @@
 2. **Before closing a task** — validate the task file is complete and well-formed.
 3. **During Part 4 archiving** — validate all tasks before compacting.

+## Valid Task Metadata
+
+`**Type:**` must be exactly one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are banned in task headers — use `feature` and `bug`. `lint_task_file` reads the Type line only from the body above the git-diff marker.
+
 ## Workflow

 1. Call `lint_task_file` with the active task file path.
diff --git a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/04-archive.md b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/04-archive.md
index 1faa253..55db644 100644
--- a/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/04-archive.md
+++ b/harnesses/cognitive-lead-grok/skills/kanban-lifecycle/templates/04-archive.md
@@ -16,7 +16,7 @@ ls tasks/completed/*.md

 2. **Read each file** and extract:
    - Task number and title
-   - Type (bug/improvement/feature)
+   - Type (`bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`; never `feat` or `fix`)
    - Source (from the `**Source:**` metadata line)
    - Execution Log & Reasoning (architectural reasoning)
    - Key files modified
@@ -57,7 +57,7 @@ ls tasks/completed/*.md

    ### Task XX: Title

-   - **Type:** bug|improvement|feature
+   - **Type:** bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis
    - **Source:** [orchestrator|telegram|manager]
    - **Reasoning:** [condensed execution log]
    ```
diff --git a/harnesses/cognitive-lead-muse/prompts/brain.md b/harnesses/cognitive-lead-muse/prompts/brain.md
index c60152e..d6236e4 100644
--- a/harnesses/cognitive-lead-muse/prompts/brain.md
+++ b/harnesses/cognitive-lead-muse/prompts/brain.md
@@ -1,4 +1,4 @@
-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -570,6 +570,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md b/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
index bb3fa09..b19b778 100644
--- a/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
+++ b/harnesses/cognitive-lead-muse/prompts/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -570,6 +570,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
index 005cc7b..df68605 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -579,6 +579,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
index cb43db5..764fd9a 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-executor.md
@@ -88,7 +88,8 @@ You are the final gatekeeper of the Kanban task state. If the Orchestrator forge
    - **Rule:** When your implementation is complete and `lint_task_file` passes, you MUST move the task file to `tasks/qa/` via `custom_context_qa_transition` (which moves the file, updates the `**File:**` header, stages code, and injects the diff atomically) before outputting the summary message to the Manager. NEVER use a separate `git mv` + manual header edit + re-stage for this transition.
    - **Queue Cap:** `tasks/qa/` holds at most 3 tasks awaiting review (mirrors WIP ≤ 3). If 3 are already waiting, drive the oldest to verdict/closure first — never stack a fourth. The cap counts tasks in review, not parallel discovery subagents (max 4 per task), so the two limits never clash.
    - **Metadata Sync:** `custom_context_qa_transition` handles header sync, re-staging, and diff injection in one operation. Never notify the Manager with a stale `**File:**` header.
-4. **Closure Sequence:**
+4. **Task Type Metadata:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (never commit shorthands `feat`/`fix` — use `feature`/`bug`).
+5. **Closure Sequence:**
    - **Rule:** Only when the Manager explicitly says "Approved for closure" or "Close task" will you execute the closure sequence.
    - **Action:** You MUST move the file to `tasks/completed/` via `git mv tasks/in-progress/<file> tasks/completed/<file>` (or `tasks/qa/` to `completed/`), update the status to `closed`, update the `**File:**` header to the new `tasks/completed/<file>` path, and then call the `custom_context_commit_and_clean_task` MCP tool.

diff --git a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
index 005cc7b..df68605 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -579,6 +579,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
index 005cc7b..df68605 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
@@ -7,7 +7,7 @@ permissions:
     effect: deny
 ---

-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -579,6 +579,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/SKILL.md b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/SKILL.md
index 757bc0c..bc1e84c 100644
--- a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/SKILL.md
+++ b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/SKILL.md
@@ -12,7 +12,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a
 ## Critical Rules (no read needed)

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
-- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `Meta: true` + `Supersedes` for METAs.
+- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
 - **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
diff --git a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/01-generate.md b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/01-generate.md
index f656aa3..400a8ad 100644
--- a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/01-generate.md
+++ b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/01-generate.md
@@ -6,7 +6,7 @@ You are the Task Generator. Your job is to create structured task files for the

 ## Workflow

-1. **Analyze:** Determine if the request is a `bug`, `improvement`, or `feature`.
+1. **Analyze:** Determine the task `**Type:**` from `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Never write Conventional Commit shorthands `feat` or `fix` — use `feature` or `bug`.
 2. **Index:** Search all Kanban subdirectories in `tasks/` for the highest existing task ID. Run:

 ```bash
@@ -44,7 +44,7 @@ If the output is non-empty, HALT and report duplicate task IDs. Do NOT overwrite

    **File:** `tasks/backlog/[filename]`
    **Source:** [orchestrator|telegram|manager]
-   **Type:** [bug|improvement|feature]
+   **Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
    **Status:** open

    ## Source Context
@@ -161,7 +161,7 @@ If the Orchestrator specifies `multi_phase: true`, generate a SINGLE task file w

 **File:** `tasks/backlog/[filename]`
 **Source:** [orchestrator|telegram|manager]
-**Type:** [bug|improvement|feature]
+**Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
 **Status:** open

 ## Goal
diff --git a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/02-lint.md b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/02-lint.md
index 3186f0d..df71487 100644
--- a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/02-lint.md
+++ b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/02-lint.md
@@ -8,6 +8,10 @@
 2. **Before closing a task** — validate the task file is complete and well-formed.
 3. **During Part 4 archiving** — validate all tasks before compacting.

+## Valid Task Metadata
+
+`**Type:**` must be exactly one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are banned in task headers — use `feature` and `bug`. `lint_task_file` reads the Type line only from the body above the git-diff marker.
+
 ## Workflow

 1. Call `lint_task_file` with the active task file path.
diff --git a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/04-archive.md b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/04-archive.md
index 1faa253..55db644 100644
--- a/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/04-archive.md
+++ b/harnesses/cognitive-lead-opencode/skills/kanban-lifecycle/templates/04-archive.md
@@ -16,7 +16,7 @@ ls tasks/completed/*.md

 2. **Read each file** and extract:
    - Task number and title
-   - Type (bug/improvement/feature)
+   - Type (`bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`; never `feat` or `fix`)
    - Source (from the `**Source:**` metadata line)
    - Execution Log & Reasoning (architectural reasoning)
    - Key files modified
@@ -57,7 +57,7 @@ ls tasks/completed/*.md

    ### Task XX: Title

-   - **Type:** bug|improvement|feature
+   - **Type:** bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis
    - **Source:** [orchestrator|telegram|manager]
    - **Reasoning:** [condensed execution log]
    ```
diff --git a/mcp-lint-server/DECISIONS.md b/mcp-lint-server/DECISIONS.md
index 74bfe37..b98dfb6 100644
--- a/mcp-lint-server/DECISIONS.md
+++ b/mcp-lint-server/DECISIONS.md
@@ -34,3 +34,17 @@
 - **Decision:** `_check_planner_metadata` validates the three stamps when present: `YYYY-MM-DDThh:mm:ssZ` only (a `+02:00` offset is rejected on purpose, because the rest of the header is UTC and mixing them makes comparisons wrong), and a `Submitted`/`Finished` earlier than `Started` is an error. Absence stays valid, so every existing task file keeps passing.
 - **Consequences:** a malformed stamp fails before staging instead of producing a nonsense duration on the dashboard; the writer side already emits `Z`, so the gate only fires on hand edits.
 - **Rollback:** delete the stamp block from the check; the other metadata validations are untouched.
+
+## [2026-12-24] ADR-006: Task Type enum is anchored and single-sourced
+
+- **Context:** `lint_task_file` accepted a prefix match anywhere in the file, and authoring docs listed only `bug|improvement|feature`. Briefs that wrote Conventional Commit shorthand `feat` failed the gate, while values such as `bugfix` or `feature extra` could slip through the unanchored alternation. A Type line inside the injected diff could also satisfy the old search.
+- **Decision:** Export `VALID_TASK_TYPES` and `VALID_TASK_TYPES_STR` from `server.py`. Validate `**Type:**` only on `pre_diff` with a line-anchored regex. Reject unknown values, including `feat` and `fix`, and name the replacement (`feature`, `bug`) plus the full allowed list.
+- **Consequences:** Docs, kanban templates, prompts, and agents quote the same 11-value string. Existing active tasks that already use a canonical Type keep passing. Archive history is outside `lint_all_tasks` unless explicitly requested.
+- **Rollback:** Restore the previous unanchored Type search on the full file and drop the exported constants.
+
+## [2026-12-24] ADR-007: Planner metadata ignores the injected git diff
+
+- **Context:** `_check_planner_metadata` scanned the whole task file. After QA diff injection, context lines from `docs/data_model.md` such as `**Estimate:** [e.g., 4h]` became false planner failures and duplicate-key errors.
+- **Decision:** Validate planner headers only on the body above `<!-- BEGIN_GIT_DIFF -->`, matching the pre-diff scope already used for Type and section checks.
+- **Consequences:** A task with valid headers still passes after the factual diff quotes template frontmatter. Malformed headers in the hand-authored body still fail.
+- **Rollback:** Scan the full file again in `_check_planner_metadata`.
diff --git a/mcp-lint-server/README.md b/mcp-lint-server/README.md
index 5a4e4ed..47b3434 100644
--- a/mcp-lint-server/README.md
+++ b/mcp-lint-server/README.md
@@ -15,4 +15,5 @@ Lint MCP daemon: task-file validation (`lint_task_file`, incl. META-shape and pl
 - The path-drift comparison resolves both the `**File:**` header and the actual file against the caller's `project_root`, never the server process CWD. The server is a singleton started elsewhere, so CWD anchoring flags every relative header (it made `lint_all_tasks` report one false mismatch per file).
 - Prompt-sync checks must compare assembled output against committed `system-prompt.md`.
 - Keep checks offline and deterministic; no network in lint path.
-- Planner metadata (`**Estimate:**`, `**Deadline:**`, `**Depends on:**`) is validated only when present: the Planner silently drops a value it cannot parse, so a malformed line must fail here instead. Absence is always valid — legacy task files carry none.
+- Planner metadata (`**Estimate:**`, `**Deadline:**`, `**Depends on:**`) is validated only when present: the Planner silently drops a value it cannot parse, so a malformed line must fail here instead. Absence is always valid — legacy task files carry none. The scan stops at `<!-- BEGIN_GIT_DIFF -->`, so template header lines quoted inside the injected diff cannot fail a task whose own headers are valid.
+- `VALID_TASK_TYPES` in `server.py` is the single source of truth for task `**Type:**` values: `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. `_check_task_file_structure` matches that header with a line-anchored regex on the pre-diff body only, so a Type line that appears only inside the injected git diff cannot satisfy the gate. Conventional Commit shorthands `feat` and `fix` are rejected with hints to use `feature` and `bug`.
diff --git a/mcp-lint-server/server.py b/mcp-lint-server/server.py
index a866689..59bdaef 100755
--- a/mcp-lint-server/server.py
+++ b/mcp-lint-server/server.py
@@ -27,6 +27,31 @@ from typing import Tuple
 from mcp.server.fastmcp import FastMCP


+# Canonical task-file `**Type:**` metadata vocabulary (single source of truth
+# shared with docs/data_model.md, kanban-lifecycle, prompts, and cognitive agents).
+VALID_TASK_TYPES: tuple[str, ...] = (
+    "bug",
+    "improvement",
+    "feature",
+    "chore",
+    "docs",
+    "refactor",
+    "security",
+    "research",
+    "infra",
+    "meta",
+    "analysis",
+)
+VALID_TASK_TYPES_STR: str = "|".join(VALID_TASK_TYPES)
+# Line-anchored Type header. Optional backticks wrap the value; trailing junk fails.
+_TASK_TYPE_LINE_RE = re.compile(r"(?m)^\*\*Type:\*\*\s*`?([^\s`]+)`?[ \t]*$")
+# Conventional Commit shorthands that must never be written as a task Type.
+_TASK_TYPE_SHORTHAND_HINTS: dict[str, str] = {
+    "feat": "feature",
+    "fix": "bug",
+}
+
+
 # --- FastMCP Application ---

 mcp = FastMCP("LintServer", host="127.0.0.1", port=8101)
@@ -321,7 +346,7 @@ def _check_task_file_structure(
     # instead of test-command evidence: the required-section set swaps
     # `## Verification Evidence` for `## Report Evidence`, whose body must
     # name the report file and carry a non-empty multi-line result.
-    task_type_match = re.search(r"\*\*Type:\*\*\s*(\w+)", content)
+    task_type_match = _TASK_TYPE_LINE_RE.search(pre_diff)
     is_analysis = bool(task_type_match and task_type_match.group(1) == "analysis")
     required_sections = [
         "## Goal",
@@ -400,13 +425,29 @@ def _check_task_file_structure(
     if not re.search(r"\*\*Source:\*\*\s*(orchestrator|telegram|manager)", content):
         issues.append("Missing or invalid `**Source:**` metadata field.")

-    # 5. Type field (Task 110: allow `meta` for bundled META tasks; canonical META still uses `feature` + `**Meta:** true`;
-    # GitHub issue 19 P6: allow `analysis` for analysis-only tasks carrying `## Report Evidence`)
-    if not re.search(
-        r"\*\*Type:\*\*\s*(bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis)",
-        content,
-    ):
-        issues.append("Missing or invalid `**Type:**` metadata field.")
+    # 5. Type field (anchored strictly on pre_diff against VALID_TASK_TYPES).
+    # Canonical META still uses `feature` + `**Meta:** true`; `meta` remains allowed.
+    # Analysis-only tasks use `analysis` and carry `## Report Evidence`.
+    if not task_type_match:
+        issues.append(
+            f"Missing or invalid `**Type:**` metadata field. "
+            f"Allowed values: {VALID_TASK_TYPES_STR}."
+        )
+    else:
+        raw_type = task_type_match.group(1)
+        if raw_type not in VALID_TASK_TYPES:
+            hint = _TASK_TYPE_SHORTHAND_HINTS.get(raw_type.lower())
+            if hint:
+                issues.append(
+                    f"Missing or invalid `**Type:**` metadata field: `{raw_type}` "
+                    f"(Conventional Commit shorthand; use `{hint}`). "
+                    f"Allowed values: {VALID_TASK_TYPES_STR}."
+                )
+            else:
+                issues.append(
+                    f"Missing or invalid `**Type:**` metadata field: `{raw_type}`. "
+                    f"Allowed values: {VALID_TASK_TYPES_STR}."
+                )

     return issues

@@ -591,11 +632,14 @@ def _check_planner_metadata(content: str, file_path: str) -> list[str]:
     Absence is always allowed: legacy task files carry no metadata and must
     keep passing. Only a present value that the Planner cannot parse is an
     issue, plus a duplicated key (the Planner keeps the last one, which hides
-    the mistake).
+    the mistake). Quoted planner lines inside the injected git diff are ignored.
     """
     issues: list[str] = []
     counts: dict[str, int] = {}
     stamps: dict[str, str] = {}
+    # Planner lines inside the injected git diff are quoted file content, not
+    # this task's headers. Scope the scan to the hand-authored body.
+    content = content.split("<!-- BEGIN_GIT_DIFF -->", 1)[0]
     for raw in content.splitlines():
         m = re.match(
             r"^\*\*(Estimate|Deadline|Depends on|Milestone):\*\*\s*(.*)$", raw.strip()
diff --git a/prompts/fragments/01-system_version.md b/prompts/fragments/01-system_version.md
index f902ba7..30129a7 100644
--- a/prompts/fragments/01-system_version.md
+++ b/prompts/fragments/01-system_version.md
@@ -1 +1 @@
-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>
diff --git a/prompts/fragments/13-constraints.md b/prompts/fragments/13-constraints.md
index 6de4869..7e80cde 100644
--- a/prompts/fragments/13-constraints.md
+++ b/prompts/fragments/13-constraints.md
@@ -28,6 +28,7 @@
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index f49fc4d..bdeb874 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -129,6 +129,13 @@
 - **Consequences:** Both surfaces share CDN-first typography and token parity; Persian/Arabic text survives tmux; browser responses carry baseline hardening headers; theme/focus state is per-browser local storage; no A1 auth or tmux lifecycle behavior changes.
 - **Rollback:** Revert the CDN/CSS/JS changes, restart `web-shell.service` (and brain-viewer if running), and clear cached `~/.cache/web-shell/index-*.html` by relaunch.

+## [2026-12-24] ADR-019: Hybrid TUI file links with hardened active-pane file reads
+
+- **Context:** Fullscreen TUIs print repository paths, but the web shell could not open or copy those files. A preview-only flow added an extra click, and an unrestricted file API would escape the workspace or expose secrets. tmux mouse mode also swallows ordinary clicks unless the link handler accepts `Shift+Click`.
+- **Decision:** Enable idempotent `xterm*:hyperlinks` beside the existing clipboard and extkeys features. Inject `scripts/web-shell-filelinks.js` after the mobile layer. A plain click or `Shift+Click` copies UTF-8 content from CSRF-protected `POST /api/tmux/file`, forwarding the sidebar `client_id` when present; `Alt+Click` or the toast `Preview` action opens an optional Graphite Desk drawer. The proxy resolves the active pane working directory, allows only the pane git root or an explicit `WEB_SHELL_FILE_ROOTS` entry, rejects `$HOME`, `/`, every nested forbidden system root, and sensitive directories, canonicalizes symlinks before containment checks, denies secret names and sensitive directories, opens with `O_NOFOLLOW` and `O_NONBLOCK`, and caps reads at 1 MiB of UTF-8. JSON file errors stay visible with `Dismiss`. Success toasts auto-dismiss after 5 seconds. `Escape` closes the drawer only while it is open.
+- **Consequences:** Operators can copy or preview workspace files from the TUI without leaving the browser, while nested system directories, secret files, FIFOs, binaries, and path escapes fail closed. When `WEB_SHELL_SIDEBAR=0`, the proxy is absent and the client shows a proxy-required notice instead of throwing.
+- **Rollback:** Remove `scripts/web-shell-filelinks.js`, revert the launcher, proxy, and OSC 52 hook, and restart `web-shell.service`.
+
 ## [2026-12-20] ADR-018: Serialized in-place session close endpoint and two-click sidebar confirmation

 - **Context:** Users could create and switch tmux sessions in the web shell sidebar, but had no way to close old sessions without typing `tmux kill-session` inside the terminal. Closing a session while browser tabs were attached risked disconnecting sibling tabs or destroying the last remaining tmux session under concurrent clicks.
diff --git a/scripts/README.md b/scripts/README.md
index 5151c82..e313fc8 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -9,11 +9,12 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.manual.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). `system-prompt.manual.md` itself stays untouched.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
-- `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the sessions sidebar, and the mobile layer; UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, terminal font is JetBrains Mono stack, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
-- `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
+- `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the sessions sidebar, the mobile layer, and the file-link layer; UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, terminal font is JetBrains Mono stack, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
+- `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session,file}`): constant-time Basic auth (`hmac.compare_digest`), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
 - `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, Light/Dark + Focus/Fullscreen controls, in-place switch/new-session/new-window, poll-safe two-click `×` -> `?` session close control with non-destructive inline action errors, paste control). See `docs/web-shell.md` and ADR-016.
 - `web-shell-tmux-restore.sh` — Bounded tmux-resurrect boot restore wrapper (validated timeout, once-per-server guard, process-group spinner cleanup). See ADR-015.
+- `web-shell-filelinks.js` — Clickable TUI file links injected after the mobile layer: OSC 8 and wrapped plain paths, click/`Shift+Click` copy through CSRF-protected `POST /api/tmux/file`, optional preview drawer on `Alt+Click` or toast `Preview`, `textContent`-only toast and drawer, and a request-sequence guard. Reads stay inside the active pane git root or `WEB_SHELL_FILE_ROOTS`, with a secret denylist, symlink containment, regular-file-only opens, and a 1 MiB UTF-8 cap. See `docs/web-shell.md` and ADR-019.
 - `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames including `^R` copy-mode search, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
 - `web-shell.tmux.conf` — Canonical tmux persistence config, installed as `~/.config/tmux/tmux.conf`: `tmux-resurrect` + `tmux-continuum` settings with `if-shell`-guarded plugin sourcing and the bounded `run-shell -b` restore wrapper. See ADR-015.
 - `gemini_oauth_login.py` — Single-shot Gemini CLI OAuth login for headless hosts: reads the client id/secret from the installed bundle, one stable PKCE S256 challenge, no TUI timer or retry-with-new-challenge, Google's exact error body on failure, and writes `~/.gemini/oauth_creds.json` in the CLI's own credential shape. `--state`/`--exchange` split the URL step from the code step.
diff --git a/scripts/web-shell-filelinks.js b/scripts/web-shell-filelinks.js
new file mode 100644
index 0000000..3825e64
--- /dev/null
+++ b/scripts/web-shell-filelinks.js
@@ -0,0 +1,672 @@
+/* Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+   Clickable TUI file links for the web shell: parse local paths and file:// URIs,
+   copy UTF-8 content through POST /api/tmux/file, and open an optional preview drawer. */
+(function (root) {
+  "use strict";
+
+  var STANDALONE_NAMES = {
+    "AGENTS.md": true,
+    "DESIGN.md": true,
+    "README.md": true,
+    "CHANGELOG.md": true,
+    "DECISIONS.md": true,
+  };
+  var PATH_RE =
+    /(?:\.{1,2}\/|\/)?(?:[A-Za-z0-9._+-]+\/)+[A-Za-z0-9._+-]+\.[A-Za-z0-9._+-]+|\/[A-Za-z0-9._+\/-]+\.[A-Za-z0-9._+-]+|(?:AGENTS|DESIGN|README|CHANGELOG|DECISIONS)\.md/g;
+
+  /**
+   * Parse a local file:// URI into a filesystem path plus optional line range.
+   * Rejects foreign hosts and non-file schemes.
+   *
+   * @param {string} uri Candidate URI.
+   * @returns {{path: string, line: number|null, column: number|null, endLine: number|null}|null}
+   */
+  function parseFileUri(uri) {
+    if (typeof uri !== "string" || !uri) {
+      return null;
+    }
+    var raw = uri.trim();
+    if (!/^file:/i.test(raw)) {
+      return null;
+    }
+    var parsed;
+    try {
+      parsed = new URL(raw);
+    } catch (err) {
+      return null;
+    }
+    var host = (parsed.hostname || "").toLowerCase();
+    if (host && host !== "localhost") {
+      return null;
+    }
+    var path = decodeURIComponent(parsed.pathname || "");
+    if (!path) {
+      return null;
+    }
+    var line = null;
+    var column = null;
+    var endLine = null;
+    var hash = parsed.hash || "";
+    var hashMatch = /^#L(\d+)(?:-L?(\d+))?$/i.exec(hash);
+    if (hashMatch) {
+      line = parseInt(hashMatch[1], 10);
+      endLine = hashMatch[2] ? parseInt(hashMatch[2], 10) : line;
+    }
+    // Location suffixes such as :42:5 stay on the path when they are not a hash.
+    var loc = /^(.*\.[A-Za-z0-9._+-]+):(\d+)(?::(\d+))?$/.exec(path);
+    if (loc) {
+      path = loc[1];
+      line = parseInt(loc[2], 10);
+      column = loc[3] ? parseInt(loc[3], 10) : null;
+    }
+    return { path: path, line: line, column: column, endLine: endLine };
+  }
+
+  /**
+   * Strip wrapping quotes, backticks, parentheses, and a trailing period from a token.
+   *
+   * @param {string} token Raw token.
+   * @returns {string}
+   */
+  function unwrapToken(token) {
+    var text = String(token || "").trim();
+    text = text.replace(/^[`"'(<\[]+/, "").replace(/[`"')>\]]+$/, "");
+    if (text.charAt(text.length - 1) === ".") {
+      text = text.slice(0, -1);
+    }
+    return text;
+  }
+
+  /**
+   * Parse one path token, including optional :line:col or #Lstart-Lend suffixes.
+   *
+   * @param {string} token Raw token from a terminal line.
+   * @returns {{path: string, line: number|null, column: number|null, endLine: number|null}|null}
+   */
+  function parsePathToken(token) {
+    var text = unwrapToken(token);
+    if (!text || /^https?:\/\//i.test(text) || /^javascript:/i.test(text)) {
+      return null;
+    }
+    if (/^\d{4}\/\d{1,2}\/\d{1,2}$/.test(text) || /^\d+\/\d+$/.test(text)) {
+      return null;
+    }
+    if (/^file:/i.test(text)) {
+      return parseFileUri(text);
+    }
+    var line = null;
+    var column = null;
+    var endLine = null;
+    var hash = /#L(\d+)(?:-L?(\d+))?$/i.exec(text);
+    if (hash) {
+      line = parseInt(hash[1], 10);
+      endLine = hash[2] ? parseInt(hash[2], 10) : line;
+      text = text.slice(0, hash.index);
+    }
+    var loc = /:(\d+)(?::(\d+))?$/.exec(text);
+    if (loc && text.indexOf("/") !== -1) {
+      line = parseInt(loc[1], 10);
+      column = loc[2] ? parseInt(loc[2], 10) : null;
+      text = text.slice(0, loc.index);
+    }
+    if (!text) {
+      return null;
+    }
+    var hasSlash = text.indexOf("/") !== -1;
+    var base = text.split("/").pop();
+    if (!hasSlash && !STANDALONE_NAMES[base]) {
+      return null;
+    }
+    if (hasSlash && !/\.[A-Za-z0-9._+-]+$/.test(base) && !STANDALONE_NAMES[base]) {
+      return null;
+    }
+    return { path: text, line: line, column: column, endLine: endLine };
+  }
+
+  /**
+   * Find file-path links on one logical terminal line.
+   * Any scheme:// URI is masked so foreign hosts and web links stay unowned here.
+   *
+   * @param {string} line Terminal line text.
+   * @returns {Array<{path: string, text: string, start: number, end: number, line: number|null, column: number|null, endLine: number|null}>}
+   */
+  function extractFileLinksFromLine(line) {
+    var source = String(line || "");
+    var masked = source.replace(/[A-Za-z][A-Za-z0-9+.-]*:\/\/\S+/g, function (match) {
+      return new Array(match.length + 1).join(" ");
+    });
+    var links = [];
+    var match;
+    PATH_RE.lastIndex = 0;
+    while ((match = PATH_RE.exec(masked))) {
+      var raw = match[0];
+      var start = match.index;
+      var end = start + raw.length;
+      // Include a trailing location or hash suffix that the base regex left behind.
+      var tail = masked.slice(end);
+      var suffix = /^(?::\d+(?::\d+)?|#L\d+(?:-L?\d+)?)/i.exec(tail);
+      if (suffix) {
+        raw += suffix[0];
+        end += suffix[0].length;
+      }
+      // Expand through wrapping punctuation already outside the match.
+      var parsed = parsePathToken(raw);
+      if (!parsed) {
+        continue;
+      }
+      links.push({
+        path: parsed.path,
+        text: source.slice(start, end),
+        start: start,
+        end: end,
+        line: parsed.line,
+        column: parsed.column,
+        endLine: parsed.endLine,
+      });
+    }
+    return links;
+  }
+
+  /**
+   * Join a wrapped terminal row with its continuation rows.
+   *
+   * @param {{length: number, getLine: function(number): ({isWrapped: boolean, translateToString: function(): string}|undefined)}} buffer Active buffer.
+   * @param {number} y Zero-based buffer row.
+   * @returns {{text: string, startY: number, rows: Array<{y: number, text: string}>}}
+   */
+  function joinWrappedBufferLines(buffer, y) {
+    var startY = y;
+    while (startY > 0) {
+      var current = buffer.getLine(startY);
+      if (!current || !current.isWrapped) {
+        break;
+      }
+      startY -= 1;
+    }
+    var rows = [];
+    var text = "";
+    var cursor = startY;
+    while (cursor < buffer.length) {
+      var line = buffer.getLine(cursor);
+      if (!line) {
+        break;
+      }
+      if (cursor !== startY && !line.isWrapped) {
+        break;
+      }
+      var piece = typeof line.translateToString === "function" ? line.translateToString(true) : "";
+      rows.push({ y: cursor, text: piece });
+      text += piece;
+      cursor += 1;
+    }
+    return { text: text, startY: startY, rows: rows };
+  }
+
+  /**
+   * Map a joined-line offset back to a buffer column and row.
+   *
+   * @param {{rows: Array<{y: number, text: string}>}} joined Joined wrap run.
+   * @param {number} offset Zero-based offset into joined.text.
+   * @returns {{x: number, y: number}}
+   */
+  function mapOffsetToBufferPoint(joined, offset) {
+    var remaining = Math.max(0, offset | 0);
+    var rows = (joined && joined.rows) || [];
+    for (var i = 0; i < rows.length; i++) {
+      var len = rows[i].text.length;
+      if (remaining < len || i === rows.length - 1) {
+        return { x: Math.min(remaining, Math.max(len - 1, 0)), y: rows[i].y };
+      }
+      remaining -= len;
+    }
+    return { x: 0, y: 0 };
+  }
+
+  /**
+   * Format a byte count for the preview drawer header.
+   *
+   * @param {number} bytes Size in bytes.
+   * @returns {string}
+   */
+  function formatByteSize(bytes) {
+    var n = Number(bytes) || 0;
+    if (n < 1024) {
+      return n + " B";
+    }
+    if (n < 1024 * 1024) {
+      return (n / 1024).toFixed(1) + " KiB";
+    }
+    return (n / (1024 * 1024)).toFixed(1) + " MiB";
+  }
+
+  /**
+   * Install the browser link handler, toast, and preview drawer.
+   *
+   * @param {Window} win Browser window.
+   * @param {Document} doc Browser document.
+   */
+  function installFileLinks(win, doc) {
+    if (!win || !doc || win.__webShellFileLinksInstalled) {
+      return;
+    }
+    win.__webShellFileLinksInstalled = true;
+
+    var activeRequestSeq = 0;
+    var drawerOpen = false;
+    var lastPayload = null;
+    var pollCount = 0;
+    var toastTimer = null;
+    var toastPaused = false;
+    var toastPersistent = false;
+
+    function ensureStyle() {
+      if (doc.getElementById("clws-filelinks-style")) {
+        return;
+      }
+      var style = doc.createElement("style");
+      style.id = "clws-filelinks-style";
+      style.textContent =
+        "#clws-filelinks-toast,#clws-filelinks-drawer{font-family:var(--gd-sans, Inter, sans-serif);color:var(--gd-text, #e6ebf2);}" +
+        "#clws-filelinks-toast{position:fixed;right:16px;bottom:16px;z-index:40;background:var(--gd-surface, #141a23);border:1px solid var(--gd-border, #263141);border-radius:8px;padding:8px 12px;}" +
+        "#clws-filelinks-drawer{position:fixed;top:0;right:0;bottom:0;width:min(420px, 100vw);z-index:41;background:var(--gd-surface, #141a23);border-left:1px solid var(--gd-border, #263141);padding:12px;overflow:auto;}" +
+        "#clws-filelinks-toast button,#clws-filelinks-drawer button{min-height:28px;min-width:28px;margin-left:8px;}" +
+        "@media (pointer: coarse){#clws-filelinks-toast button,#clws-filelinks-drawer button{min-height:44px;min-width:44px;}}" +
+        "#clws-filelinks-toast button:focus,#clws-filelinks-drawer button:focus{outline:2px solid var(--gd-accent, #5eead4);}" +
+        "#clws-filelinks-drawer pre{white-space:pre-wrap;font-family:var(--gd-mono, monospace);color:var(--gd-text, #e6ebf2);}";
+      if (doc.head && doc.head.appendChild) {
+        doc.head.appendChild(style);
+      } else if (doc.body) {
+        doc.body.appendChild(style);
+      }
+    }
+
+    function button(label, onClick) {
+      var btn = doc.createElement("button");
+      btn.type = "button";
+      btn.textContent = label;
+      btn.addEventListener("click", onClick);
+      return btn;
+    }
+
+    function ensureToast() {
+      var toast = doc.getElementById("clws-filelinks-toast");
+      if (toast) {
+        return toast;
+      }
+      toast = doc.createElement("div");
+      toast.id = "clws-filelinks-toast";
+      toast.setAttribute("role", "status");
+      toast.setAttribute("aria-live", "polite");
+      toast.hidden = true;
+      doc.body.appendChild(toast);
+      return toast;
+    }
+
+    function ensureDrawer() {
+      var drawer = doc.getElementById("clws-filelinks-drawer");
+      if (drawer) {
+        return drawer;
+      }
+      drawer = doc.createElement("div");
+      drawer.id = "clws-filelinks-drawer";
+      drawer.setAttribute("role", "dialog");
+      drawer.setAttribute("aria-modal", "true");
+      drawer.setAttribute("aria-label", "File preview");
+      drawer.hidden = true;
+      doc.body.appendChild(drawer);
+      return drawer;
+    }
+
+    function clearNode(node) {
+      while (node.children && node.children.length) {
+        node.removeChild(node.children[0]);
+      }
+      node.textContent = "";
+    }
+
+    function hideToast() {
+      if (toastTimer) {
+        win.clearTimeout(toastTimer);
+        toastTimer = null;
+      }
+      toastPaused = false;
+      var toast = doc.getElementById("clws-filelinks-toast");
+      if (toast) {
+        toast.hidden = true;
+      }
+    }
+
+    function scheduleToastHide() {
+      if (toastTimer) {
+        win.clearTimeout(toastTimer);
+      }
+      // Success toasts dismiss after 5s unless the pointer or focus is on them.
+      toastTimer = win.setTimeout(function () {
+        toastTimer = null;
+        if (!toastPaused && !toastPersistent) {
+          hideToast();
+        }
+      }, 5000);
+    }
+
+    function showToast(message, actions, options) {
+      ensureStyle();
+      var toast = ensureToast();
+      if (toastTimer) {
+        win.clearTimeout(toastTimer);
+        toastTimer = null;
+      }
+      clearNode(toast);
+      // Keep the status text on the toast itself so assistive tech and tests can read it.
+      toast.textContent = message;
+      (actions || []).forEach(function (action) {
+        toast.appendChild(button(action.label, action.onClick));
+      });
+      toast.hidden = false;
+      toastPersistent = !!(options && options.persist);
+      toastPaused = false;
+      if (!toast._filelinksPauseBound) {
+        toast.addEventListener("mouseenter", function () {
+          toastPaused = true;
+        });
+        toast.addEventListener("focusin", function () {
+          toastPaused = true;
+        });
+        toast.addEventListener("mouseleave", function () {
+          toastPaused = false;
+          if (!toastPersistent) {
+            scheduleToastHide();
+          }
+        });
+        toast._filelinksPauseBound = true;
+      }
+      if (!toastPersistent) {
+        scheduleToastHide();
+      }
+    }
+
+    function closeDrawer() {
+      var drawer = doc.getElementById("clws-filelinks-drawer");
+      if (drawer) {
+        drawer.hidden = true;
+      }
+      drawerOpen = false;
+      if (win.term && typeof win.term.focus === "function") {
+        win.term.focus();
+      }
+    }
+
+    function openDrawer(payload) {
+      ensureStyle();
+      var drawer = ensureDrawer();
+      clearNode(drawer);
+      var title = doc.createElement("div");
+      title.textContent =
+        (payload.path || "") +
+        " · " +
+        formatByteSize(payload.size_bytes) +
+        " · " +
+        String(payload.line_count || 0) +
+        " lines";
+      var pre = doc.createElement("pre");
+      // Empty regular files still open; say so instead of showing a blank preview.
+      if ((payload.size_bytes || 0) === 0 && !(payload.content || "")) {
+        pre.textContent = "Empty file (0 B)";
+      } else {
+        pre.textContent = payload.content || "";
+      }
+      drawer.appendChild(title);
+      drawer.appendChild(pre);
+      drawer.appendChild(
+        button("Copy content", function () {
+          copyText(payload.content || "");
+        })
+      );
+      drawer.appendChild(
+        button("Copy path", function () {
+          copyText(payload.abs_path || payload.path || "");
+        })
+      );
+      drawer.appendChild(
+        button("Close", function () {
+          closeDrawer();
+        })
+      );
+      drawer.hidden = false;
+      drawerOpen = true;
+    }
+
+    function copyText(text) {
+      var value = String(text || "");
+      function execFallback() {
+        var area = doc.createElement("textarea");
+        area.value = value;
+        if (typeof area.setAttribute === "function") {
+          area.setAttribute("readonly", "readonly");
+        }
+        if (doc.body && typeof doc.body.appendChild === "function") {
+          doc.body.appendChild(area);
+        }
+        var copied = false;
+        try {
+          if (typeof area.select === "function") {
+            area.select();
+          }
+          copied = !!(doc.execCommand && doc.execCommand("copy"));
+        } catch (err) {
+          copied = false;
+        }
+        if (area.parentNode && typeof area.parentNode.removeChild === "function") {
+          area.parentNode.removeChild(area);
+        }
+        return copied;
+      }
+      // Write through the browser clipboard directly. The OSC 52 hook swallows
+      // rejections and would show a second toast.
+      var clip = win.navigator && win.navigator.clipboard;
+      var writer =
+        clip && typeof clip.writeText === "function"
+          ? clip.writeText(value)
+          : Promise.reject(Object.assign(new Error("denied"), { name: "NotAllowedError" }));
+      return Promise.resolve(writer).then(
+        function () {
+          return true;
+        },
+        function () {
+          if (execFallback()) {
+            return true;
+          }
+          showToast(
+            "Clipboard blocked",
+            [
+              {
+                label: "Tap to Copy",
+                onClick: function () {
+                  copyText(value);
+                },
+              },
+              { label: "Dismiss", onClick: hideToast },
+            ],
+            { persist: true }
+          );
+          return false;
+        }
+      );
+    }
+
+    function requestFile(path, openPreview) {
+      var seq = ++activeRequestSeq;
+      var fetchFn = win.fetch || (typeof fetch === "function" ? fetch : null);
+      if (!fetchFn) {
+        showToast("File preview requires the web-shell proxy");
+        return;
+      }
+      var ctrl = win.__webShellSidebarController;
+      var bodyPayload = { path: path };
+      // Forward the sidebar client tag so the proxy can resolve this tab's pane.
+      if (ctrl && typeof ctrl.clientId === "string" && ctrl.clientId) {
+        bodyPayload.client_id = ctrl.clientId;
+      }
+      fetchFn("/api/tmux/file", {
+        method: "POST",
+        credentials: "same-origin",
+        headers: { "Content-Type": "application/json" },
+        body: JSON.stringify(bodyPayload),
+      })
+        .then(function (res) {
+          var ctype = res.headers && res.headers.get ? res.headers.get("content-type") || "" : "";
+          // JSON error bodies stay visible even when the HTTP status is not 2xx.
+          if (ctype.toLowerCase().indexOf("application/json") !== -1) {
+            return res.json().then(
+              function (data) {
+                if (!res.ok) {
+                  return { error: (data && data.error) || "HTTP " + res.status };
+                }
+                return data;
+              },
+              function () {
+                return { proxyMissing: !res.ok };
+              }
+            );
+          }
+          return { proxyMissing: true };
+        })
+        .then(function (payload) {
+          // Drop stale responses when a newer click already started.
+          if (seq !== activeRequestSeq) {
+            return;
+          }
+          if (!payload || payload.proxyMissing) {
+            showToast("File links require the web-shell proxy");
+            return;
+          }
+          if (payload.error) {
+            showToast(String(payload.error), [{ label: "Dismiss", onClick: hideToast }], {
+              persist: true,
+            });
+            return;
+          }
+          lastPayload = payload;
+          if (openPreview) {
+            openDrawer(payload);
+            return;
+          }
+          copyText(payload.content || "").then(function (copied) {
+            if (seq !== activeRequestSeq) {
+              return;
+            }
+            if (copied) {
+              showToast("Copied " + (payload.path || "file"), [
+                {
+                  label: "Preview",
+                  onClick: function () {
+                    openDrawer(payload);
+                  },
+                },
+              ]);
+            }
+          });
+        })
+        .catch(function () {
+          if (seq !== activeRequestSeq) {
+            return;
+          }
+          showToast("File links require the web-shell proxy");
+        });
+    }
+
+    function handleFileLinkClick(event, path) {
+      if (event && typeof event.preventDefault === "function") {
+        event.preventDefault();
+      }
+      var openPreview = !!(event && event.altKey);
+      requestFile(path, openPreview);
+    }
+
+    function bindTerm(term) {
+      term.options = term.options || {};
+      term.options.linkHandler = {
+        activate: function (event, uri) {
+          var parsed = parseFileUri(uri);
+          if (parsed) {
+            handleFileLinkClick(event, parsed.path);
+            return;
+          }
+          if (/^https?:\/\//i.test(uri)) {
+            win.open(uri, "_blank", "noopener,noreferrer");
+          }
+        },
+      };
+      if (typeof term.registerLinkProvider === "function") {
+        term.registerLinkProvider({
+          provideLinks: function (bufferLineNumber, callback) {
+            var active = term.buffer && term.buffer.active;
+            if (!active || typeof active.getLine !== "function") {
+              callback(undefined);
+              return;
+            }
+            // xterm passes a 1-based line number.
+            var y = bufferLineNumber - 1;
+            var joined = joinWrappedBufferLines(active, y);
+            // Every wrapped row returns the full multi-row range so a click on a continuation still hits the link.
+            var found = extractFileLinksFromLine(joined.text).map(function (link) {
+              var start = mapOffsetToBufferPoint(joined, link.start);
+              var end = mapOffsetToBufferPoint(joined, Math.max(link.end - 1, link.start));
+              return {
+                text: link.path,
+                range: {
+                  start: { x: start.x + 1, y: start.y + 1 },
+                  end: { x: end.x + 1, y: end.y + 1 },
+                },
+                activate: function (event) {
+                  handleFileLinkClick(event, link.path);
+                },
+              };
+            });
+            callback(found.length ? found : undefined);
+          },
+        });
+      }
+    }
+
+    function pollTerm() {
+      if (win.term && win.term.options) {
+        bindTerm(win.term);
+        return;
+      }
+      if (pollCount++ < 50) {
+        win.setTimeout(pollTerm, 100);
+      }
+    }
+
+    doc.addEventListener("keydown", function (ev) {
+      if (!drawerOpen) {
+        return;
+      }
+      if (ev.key === "Escape") {
+        if (typeof ev.preventDefault === "function") {
+          ev.preventDefault();
+        }
+        closeDrawer();
+      }
+    });
+
+    pollTerm();
+  }
+
+  var api = {
+    parseFileUri: parseFileUri,
+    parsePathToken: parsePathToken,
+    extractFileLinksFromLine: extractFileLinksFromLine,
+    joinWrappedBufferLines: joinWrappedBufferLines,
+    mapOffsetToBufferPoint: mapOffsetToBufferPoint,
+    formatByteSize: formatByteSize,
+    installFileLinks: installFileLinks,
+  };
+
+  if (typeof module !== "undefined" && module.exports) {
+    module.exports = api;
+  } else if (typeof window !== "undefined" && typeof document !== "undefined") {
+    installFileLinks(window, document);
+  }
+})(typeof globalThis !== "undefined" ? globalThis : this);
diff --git a/scripts/web-shell-osc52.js b/scripts/web-shell-osc52.js
index d66abb4..353a5f0 100644
--- a/scripts/web-shell-osc52.js
+++ b/scripts/web-shell-osc52.js
@@ -674,6 +674,14 @@
     }

     attachKeysWhenReady();
+
+    // File-link layer reuses the same clipboard write and toast helpers.
+    if (typeof window !== "undefined") {
+      window.__webShellClipboard = Object.freeze({
+        write: writeClipboard,
+        notify: showCopiedNotice,
+      });
+    }
   }

   if (typeof module !== "undefined" && module.exports) {
diff --git a/scripts/web-shell-proxy.py b/scripts/web-shell-proxy.py
index c24a87e..17436b7 100644
--- a/scripts/web-shell-proxy.py
+++ b/scripts/web-shell-proxy.py
@@ -25,12 +25,15 @@ from __future__ import annotations
 import argparse
 import asyncio
 import base64
+import errno
 import hmac
 import json
 import os
+import pathlib
 import re
 import signal
 import socket
+import stat
 import sys
 import urllib.parse
 from typing import Any
@@ -64,6 +67,50 @@ WINDOW_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$")
 CLIENT_ID_RE = re.compile(r"^cl_[0-9a-f]{16,32}$")
 CMD_CLEAN_RE = re.compile(r"[^A-Za-z0-9._+-]")

+# File-read API bounds and secret denylist. The 1 MiB cap matches the OSC 52 clipboard cap.
+MAX_FILE_READ_BYTES = 1024 * 1024
+MAX_FILE_PATH_CHARS = 4096
+SENSITIVE_DIR_NAMES = frozenset(
+    {".git", ".ssh", ".gnupg", ".aws", ".kube", ".config", ".docker"}
+)
+SENSITIVE_EXACT_NAMES = frozenset(
+    {
+        ".env",
+        "credentials.json",
+        "secrets.json",
+        "planner-users.json",
+        ".netrc",
+        ".npmrc",
+        ".pypirc",
+        "passwd",
+        "shadow",
+        "id_rsa",
+        "id_ed25519",
+        "id_ecdsa",
+        "id_dsa",
+    }
+)
+ALLOWED_ENV_TEMPLATES = frozenset({".env.example", ".env.sample", ".env.template"})
+SENSITIVE_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".jks", ".kdbx")
+SYSTEM_FORBIDDEN_ROOTS = frozenset(
+    {
+        "/",
+        "/root",
+        "/etc",
+        "/proc",
+        "/sys",
+        "/dev",
+        "/var",
+        "/usr",
+        "/bin",
+        "/sbin",
+        "/lib",
+        "/lib64",
+        "/boot",
+        "/run",
+    }
+)
+
 INTERNAL_PORT_SENTINEL = "__PROXY_INTERNAL_PORT__"
 HTTP_REASON_PHRASES = {
     200: "OK",
@@ -382,6 +429,275 @@ def _json_response(
     return _http_response_bytes(status, body, extra_headers=extra_headers)


+def _parse_requested_file_path(raw_path: object) -> tuple[str | None, int, str | None]:
+    """Validate and normalize a requested file path or local ``file://`` URI.
+
+    Returns ``(normalized_path, http_status, error_message)``. Rejects non-strings,
+    empty strings, NUL bytes, oversized paths, unsupported schemes, and foreign
+    ``file://`` hosts. Other-user ``~user`` expansion is forbidden.
+    """
+    if not isinstance(raw_path, str):
+        return None, 400, "path must be a string"
+    cleaned = raw_path.strip()
+    if not cleaned:
+        return None, 400, "path is required"
+    if len(cleaned) > MAX_FILE_PATH_CHARS or "\x00" in cleaned:
+        return None, 400, "invalid path"
+    # Reject ``~other`` before any filesystem call; only ``~`` and ``~/`` are local.
+    if cleaned.startswith("~") and not (cleaned == "~" or cleaned.startswith("~/")):
+        return None, 403, "other-user home expansion is forbidden"
+    if "://" in cleaned:
+        parsed = urllib.parse.urlparse(cleaned)
+        if parsed.scheme.lower() != "file":
+            return None, 403, "unsupported URI scheme"
+        allowed_hosts = {"", "localhost", socket.gethostname().lower()}
+        if (parsed.hostname or "").lower() not in allowed_hosts:
+            return None, 403, "foreign file:// host is forbidden"
+        unquoted = urllib.parse.unquote(parsed.path or "")
+        if not unquoted or "\x00" in unquoted:
+            return None, 400, "invalid file:// path"
+        return unquoted, 200, None
+    return cleaned, 200, None
+
+
+def _is_sensitive_path(path_str: str) -> bool:
+    """Return True if any directory component or basename matches the secret denylist."""
+    parts = pathlib.Path(path_str).parts
+    if not parts:
+        return True
+    for parent_part in parts[:-1]:
+        if parent_part.lower() in SENSITIVE_DIR_NAMES:
+            return True
+    name = parts[-1].lower()
+    if name in SENSITIVE_DIR_NAMES or name in SENSITIVE_EXACT_NAMES:
+        return True
+    # Template env files stay readable; every other ``.env.*`` name is blocked.
+    if name.startswith(".env.") and name not in ALLOWED_ENV_TEMPLATES:
+        return True
+    if name.endswith(SENSITIVE_SUFFIXES):
+        return True
+    if name.startswith(("id_rsa", "id_ed25519", "id_ecdsa", "id_dsa")):
+        return True
+    return False
+
+
+def _is_unsafe_root(real_dir: str) -> bool:
+    """Return True if ``real_dir`` is ``/``, ``$HOME``, a sensitive dir, or inside a forbidden system root.
+
+    Nested paths such as ``/etc/ssh`` or ``$HOME/.ssh`` are rejected even when the
+    requested basename is not itself on the secret denylist. ``/tmp`` and other
+    non-system directories remain eligible workspace roots.
+    """
+    home_real = os.path.realpath(os.path.expanduser("~"))
+    # Exact broad roots stay forbidden, including the process home directory.
+    if real_dir == "/" or real_dir == home_real:
+        return True
+    for forbidden in SYSTEM_FORBIDDEN_ROOTS:
+        if forbidden == "/":
+            continue
+        # Prefix match covers every descendant of a forbidden system root.
+        if real_dir == forbidden or real_dir.startswith(forbidden + os.sep):
+            return True
+    # Sensitive directory components such as .ssh or .config also disqualify a root.
+    if _is_sensitive_path(real_dir):
+        return True
+    return False
+
+
+def _find_git_root(start_dir: str) -> str | None:
+    """Walk upward from ``start_dir`` to locate the enclosing ``.git`` repository root."""
+    cur = os.path.realpath(start_dir)
+    while cur:
+        # Stop before treating a forbidden or sensitive directory as a repository root.
+        if _is_unsafe_root(cur):
+            return None
+        if os.path.exists(os.path.join(cur, ".git")):
+            return cur
+        parent = os.path.dirname(cur)
+        if parent == cur:
+            break
+        cur = parent
+    return None
+
+
+def _compute_allowed_roots(pane_cwd: str | None) -> list[str]:
+    """Compute canonical allowed workspace roots from the active pane CWD and ``WEB_SHELL_FILE_ROOTS``."""
+    roots: list[str] = []
+    # Explicit administrator allowlist (colon-separated), still banning broad system roots.
+    raw_extra = os.environ.get("WEB_SHELL_FILE_ROOTS", "")
+    for entry in raw_extra.split(os.pathsep):
+        trimmed = entry.strip()
+        if not trimmed:
+            continue
+        real_entry = os.path.realpath(os.path.expanduser(trimmed))
+        if os.path.isdir(real_entry) and not _is_unsafe_root(real_entry):
+            if real_entry not in roots:
+                roots.append(real_entry)
+    # Active pane repository root (or pane_cwd if nested below $HOME and not a broad root).
+    if pane_cwd:
+        real_cwd = os.path.realpath(pane_cwd)
+        if os.path.isdir(real_cwd) and not _is_unsafe_root(real_cwd):
+            git_root = _find_git_root(real_cwd)
+            candidate = git_root or real_cwd
+            if not _is_unsafe_root(candidate) and candidate not in roots:
+                roots.append(candidate)
+    return roots
+
+
+def _validate_and_read_workspace_file(
+    raw_path: object,
+    pane_cwd: str | None,
+) -> tuple[int, dict[str, object]]:
+    """Validate path containment, secret denylist, regular-file type, size, and UTF-8 encoding.
+
+    The open uses ``O_NOFOLLOW`` and ``O_NONBLOCK`` so a replaced symlink or a FIFO
+    cannot block the proxy. Reads stop at ``MAX_FILE_READ_BYTES + 1``.
+    """
+    norm_path, status, err = _parse_requested_file_path(raw_path)
+    if err is not None or norm_path is None:
+        return status, {"error": err or "invalid path"}
+
+    expanded = os.path.expanduser(norm_path) if norm_path.startswith("~/") else norm_path
+    if not os.path.isabs(expanded):
+        if not pane_cwd:
+            return 400, {"error": "unable to resolve active pane working directory"}
+        candidate = os.path.join(pane_cwd, expanded)
+    else:
+        candidate = expanded
+
+    allowed_roots = _compute_allowed_roots(pane_cwd)
+    if not allowed_roots:
+        return 403, {"error": "active pane directory is outside allowed workspace roots"}
+
+    # Canonicalize symlinks BEFORE verifying containment so symlink escapes always fail closed.
+    real_target = os.path.realpath(candidate)
+    matched_root: str | None = None
+    for root in allowed_roots:
+        try:
+            if os.path.commonpath([real_target, root]) == root:
+                matched_root = root
+                break
+        except ValueError:
+            continue
+    if matched_root is None:
+        return 403, {"error": "path is outside allowed workspace root"}
+
+    # Check both the lexical candidate and resolved realpath against the secret denylist.
+    if _is_sensitive_path(candidate) or _is_sensitive_path(real_target):
+        return 403, {"error": "access to sensitive files is blocked"}
+
+    open_flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
+    try:
+        fd = os.open(real_target, open_flags)
+    except FileNotFoundError:
+        return 404, {"error": "file not found"}
+    except IsADirectoryError:
+        return 400, {"error": "path is a directory"}
+    except OSError as exc:
+        if exc.errno in (errno.ELOOP, errno.EACCES, errno.EPERM):
+            return 403, {"error": "file access denied"}
+        if exc.errno == errno.EISDIR:
+            return 400, {"error": "path is a directory"}
+        if exc.errno in (errno.ENOENT, errno.ENOTDIR):
+            return 404, {"error": "file not found"}
+        return 500, {"error": "unable to open file"}
+
+    try:
+        st = os.fstat(fd)
+        if stat.S_ISDIR(st.st_mode):
+            return 400, {"error": "path is a directory"}
+        if not stat.S_ISREG(st.st_mode):
+            return 403, {"error": "only regular files can be read"}
+
+        # Bounded read loop (never trust st_size alone for virtual files).
+        buf = bytearray()
+        while len(buf) <= MAX_FILE_READ_BYTES:
+            chunk = os.read(fd, min(65536, MAX_FILE_READ_BYTES + 1 - len(buf)))
+            if not chunk:
+                break
+            buf.extend(chunk)
+        if len(buf) > MAX_FILE_READ_BYTES:
+            return 413, {
+                "error": "file exceeds 1 MiB limit",
+                "max_bytes": MAX_FILE_READ_BYTES,
+            }
+    finally:
+        os.close(fd)
+
+    if b"\x00" in buf:
+        return 415, {"error": "binary files cannot be copied"}
+    try:
+        text = buf.decode("utf-8")
+    except UnicodeDecodeError:
+        return 415, {"error": "non-UTF-8 files cannot be copied"}
+
+    rel_path = os.path.relpath(real_target, matched_root)
+    line_count = 0 if not text else text.count("\n") + (0 if text.endswith("\n") else 1)
+    return 200, {
+        "path": rel_path,
+        "abs_path": real_target,
+        "size_bytes": len(buf),
+        "line_count": line_count,
+        "content": text,
+    }
+
+
+async def _resolve_active_pane_cwd(
+    client_id: str | None, pane_id: str | None
+) -> str | None:
+    """Resolve the live pane working directory for a browser client or pane id.
+
+    Prefer the registered ``@clws_tty_<client_id>`` client, then an explicit pane,
+    then the first attached active pane. Returns ``None`` when tmux has no pane.
+    """
+    if isinstance(client_id, str) and CLIENT_ID_RE.match(client_id):
+        rc, out, _err = await _tmux_exec(
+            "show-option", "-gqv", f"@clws_tty_{client_id}"
+        )
+        tty = out.strip() if rc == 0 else ""
+        if tty:
+            rc_c, out_c, _ = await _tmux_exec(
+                "list-clients",
+                "-F",
+                "#{client_tty}\t#{pane_current_path}",
+            )
+            if rc_c == 0:
+                for line in out_c.splitlines():
+                    parts = line.split("\t", 1)
+                    if len(parts) == 2 and parts[0] == tty and parts[1]:
+                        return parts[1]
+    if isinstance(pane_id, str) and PANE_ID_RE.match(pane_id):
+        rc_p, out_p, _ = await _tmux_exec(
+            "display-message",
+            "-p",
+            "-t",
+            pane_id,
+            "#{pane_current_path}",
+        )
+        cwd = out_p.strip() if rc_p == 0 else ""
+        if cwd:
+            return cwd
+    rc_l, out_l, _ = await _tmux_exec(
+        "list-panes",
+        "-a",
+        "-F",
+        "#{session_attached}\t#{window_active}\t#{pane_active}\t#{pane_current_path}",
+    )
+    if rc_l != 0:
+        return None
+    fallback: str | None = None
+    for line in out_l.splitlines():
+        parts = line.split("\t")
+        if len(parts) != 4 or not parts[3]:
+            continue
+        attached, window_active, pane_active, cwd = parts
+        if attached == "1" and window_active == "1" and pane_active == "1":
+            return cwd
+        if fallback is None and pane_active == "1":
+            fallback = cwd
+    return fallback
+
+
 class WebShellProxy:
     """Loopback HTTP/WebSocket reverse proxy with tmux control endpoints."""

@@ -577,6 +893,10 @@ class WebShellProxy:
             await self._send_and_close(writer, _json_response(200, tree))
             return

+        if path == "/api/tmux/file":
+            await self._handle_file_read(method, headers, reader, rest, writer)
+            return
+
         if path not in (
             "/api/tmux/switch",
             "/api/tmux/new-session",
@@ -630,6 +950,62 @@ class WebShellProxy:
         elif path == "/api/tmux/kill-session":
             await self._handle_kill_session(payload, cid, writer)

+    async def _handle_file_read(
+        self,
+        method: str,
+        headers: dict[str, str],
+        reader: asyncio.StreamReader,
+        rest: bytes,
+        writer: asyncio.StreamWriter,
+    ) -> None:
+        """Serve one authenticated, CSRF-checked UTF-8 workspace file read."""
+        if method != "POST":
+            await self._send_and_close(
+                writer, _json_response(405, {"error": "method not allowed"})
+            )
+            return
+        if not self._check_csrf(headers):
+            await self._send_and_close(
+                writer, _json_response(403, {"error": "cross-origin request rejected"})
+            )
+            return
+        body_status, payload = await self._read_json_body(reader, headers, rest)
+        if body_status != 200 or payload is None:
+            await self._send_and_close(
+                writer,
+                _json_response(
+                    body_status, {"error": HTTP_REASON_PHRASES[body_status]}
+                ),
+            )
+            return
+
+        raw_cid = payload.get("client_id")
+        if raw_cid is not None and (
+            not isinstance(raw_cid, str) or not CLIENT_ID_RE.match(raw_cid)
+        ):
+            await self._send_and_close(
+                writer, _json_response(400, {"error": "invalid client_id"})
+            )
+            return
+        raw_pane = payload.get("pane_id")
+        if raw_pane is not None and (
+            not isinstance(raw_pane, str) or not PANE_ID_RE.match(raw_pane)
+        ):
+            await self._send_and_close(
+                writer, _json_response(400, {"error": "invalid pane_id"})
+            )
+            return
+
+        pane_cwd = await _resolve_active_pane_cwd(
+            raw_cid if isinstance(raw_cid, str) else None,
+            raw_pane if isinstance(raw_pane, str) else None,
+        )
+        # File IO is blocking; keep the event loop free for concurrent tree reads.
+        status, file_payload = await asyncio.to_thread(
+            _validate_and_read_workspace_file, payload.get("path"), pane_cwd
+        )
+        await self._send_and_close(writer, _json_response(status, file_payload))
+
     async def _handle_switch(
         self,
         payload: dict[str, Any],
diff --git a/scripts/web-shell.sh b/scripts/web-shell.sh
index bd9c073..12e05cd 100755
--- a/scripts/web-shell.sh
+++ b/scripts/web-shell.sh
@@ -299,6 +299,9 @@ if [[ "${1:-}" == "--tmux-attach" ]]; then
 	if [[ "$FEATURES" != *"xterm*:extkeys"* ]]; then
 		FEATURES="${FEATURES:+${FEATURES},}xterm*:extkeys"
 	fi
+	if [[ "$FEATURES" != *"xterm*:hyperlinks"* ]]; then
+		FEATURES="${FEATURES:+${FEATURES},}xterm*:hyperlinks"
+	fi
 	FEATURES="$(tr ',' '\n' <<<"$FEATURES" | awk 'NF && !seen[$0]++' | paste -sd, -)"
 	tmux set-option -s terminal-features "$FEATURES"
 	# Self-heal any already-running tmux server by removing stale bare refresh-client -S
@@ -340,6 +343,7 @@ LOG_MAX_BYTES="${WEB_SHELL_LOG_MAX_BYTES:-10485760}"
 LOG_KEEP="${WEB_SHELL_LOG_KEEP:-5}"
 OSC52_JS="${SCRIPT_DIR}/web-shell-osc52.js"
 MOBILE_JS="${SCRIPT_DIR}/web-shell-mobile.js"
+FILELINKS_JS="${SCRIPT_DIR}/web-shell-filelinks.js"
 SIDEBAR_JS="${SCRIPT_DIR}/web-shell-sidebar.js"
 PROXY_PY="${SCRIPT_DIR}/web-shell-proxy.py"

@@ -397,6 +401,10 @@ if [[ ! -r "$MOBILE_JS" ]]; then
 	echo "error: mobile layer script not readable at '${MOBILE_JS}'" >&2
 	exit 2
 fi
+if [[ ! -r "$FILELINKS_JS" ]]; then
+	echo "error: file-link script not readable at '${FILELINKS_JS}'" >&2
+	exit 2
+fi
 if [[ "$SIDEBAR" == "1" && ! -r "$SIDEBAR_JS" ]]; then
 	echo "error: sessions sidebar script not readable at '${SIDEBAR_JS}'" >&2
 	exit 2
@@ -421,7 +429,7 @@ fi
 # Extraction uses a short-lived authenticated read-only temporary loopback ttyd running /bin/true and cleans up in finally.
 CACHE_DIR="${XDG_CACHE_HOME:-${HOME:-/tmp}/.cache}/web-shell"
 INDEX_FILE="$(
-	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" "$SIDEBAR_JS" "$SIDEBAR" <<'PY'
+	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" "$SIDEBAR_JS" "$SIDEBAR" "$FILELINKS_JS" <<'PY'
 import base64
 import gzip
 import hashlib
@@ -540,10 +548,12 @@ mobile_path = pathlib.Path(sys.argv[2])
 cache_dir = pathlib.Path(sys.argv[3])
 sidebar_path = pathlib.Path(sys.argv[4])
 sidebar_enabled = sys.argv[5]
+filelinks_path = pathlib.Path(sys.argv[6])

 ttyd_version = subprocess.check_output(["ttyd", "--version"], text=True).strip()
 osc52_src = osc52_path.read_text(encoding="utf-8")
 mobile_src = mobile_path.read_text(encoding="utf-8")
+filelinks_src = filelinks_path.read_text(encoding="utf-8")
 sidebar_src = sidebar_path.read_text(encoding="utf-8") if sidebar_enabled == "1" else ""
 pwa_head = _build_pwa_head()
 # Google Fonts v2 CDN (display=swap) for both sidebar and non-sidebar modes.
@@ -556,6 +566,7 @@ fonts_head = (
 injected_scripts = [
     ("web-shell-osc52.js", osc52_src),
     ("web-shell-mobile.js", mobile_src),
+    ("web-shell-filelinks.js", filelinks_src),
 ]
 if sidebar_enabled == "1":
     injected_scripts.append(("web-shell-sidebar.js", sidebar_src))
@@ -568,7 +579,7 @@ if fonts_head and re.search(r"</?script", fonts_head, re.IGNORECASE):
     raise SystemExit("error: generated fonts head must not contain script tags")

 cache_key = hashlib.sha256(
-    f"{ttyd_version}\n{pwa_head}\n{fonts_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}".encode("utf-8")
+    f"{ttyd_version}\n{pwa_head}\n{fonts_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}\n{filelinks_src}".encode("utf-8")
 ).hexdigest()[:16]
 cache_dir.mkdir(parents=True, exist_ok=True)
 index_path = cache_dir / f"index-{cache_key}.html"
@@ -646,6 +657,7 @@ inject_block = (
         else ""
     )
     + f'<script id="web-shell-mobile">\n{mobile_src}\n</script>\n'
+    + f'<script id="web-shell-filelinks">\n{filelinks_src}\n</script>\n'
 )
 patched_html, count = re.subn(r"</head>", lambda _: inject_block + "</head>", raw_html, count=1, flags=re.IGNORECASE)
 if count != 1:
diff --git a/skill-templates/kanban-lifecycle/SKILL.md b/skill-templates/kanban-lifecycle/SKILL.md
index 757bc0c..bc1e84c 100644
--- a/skill-templates/kanban-lifecycle/SKILL.md
+++ b/skill-templates/kanban-lifecycle/SKILL.md
@@ -12,7 +12,7 @@ Meta skill combining **task-generator** + **task-lint** + **bundle-tasks** + **a
 ## Critical Rules (no read needed)

 - **ZAC:** Staging via `custom_context_stage_and_inject_diff` only; closure on exact “Approved for closure” / “Close task”.
-- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `Meta: true` + `Supersedes` for METAs.
+- **Task template:** unified canonical with `## Goal`, `## Local TODOs`, `## Acceptance Criteria`, `## Verification Evidence` (rtk test), `## Definition of Done`, `## Risk & Rollback`, `<!-- BEGIN_GIT_DIFF -->` markers. `**Source:**`/`**Type:**` required; `**Type:**` is one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are not task types — use `feature` and `bug`. `Meta: true` + `Supersedes` for METAs.
 - **IDs:** `NEXT_ID` via `find tasks/ -type f -name "*.md" | grep -Eo '^[0-9]+' | sort -n | tail -1 +1` across ALL lanes (archive reuses consumed IDs → active duplicates fail). Collision check (`ls tasks/backlog/${NEXT_ID}-*.md`) is a hard stop.
 - **Planner headers:** Populate `**Estimate:**`, `**Deadline:**`, `**Depends on:**`, and `**Milestone:**` via Planner MCP `schedule_tasks` when available—never hand-edit malformed dependency/capacity lines.
 - **Bundle:** cap 6, LOC >400 warn, verbatim preservation, `git mv` to `tasks/archive/` only — never purge until META is `completed`.
diff --git a/skill-templates/kanban-lifecycle/templates/01-generate.md b/skill-templates/kanban-lifecycle/templates/01-generate.md
index f656aa3..400a8ad 100644
--- a/skill-templates/kanban-lifecycle/templates/01-generate.md
+++ b/skill-templates/kanban-lifecycle/templates/01-generate.md
@@ -6,7 +6,7 @@ You are the Task Generator. Your job is to create structured task files for the

 ## Workflow

-1. **Analyze:** Determine if the request is a `bug`, `improvement`, or `feature`.
+1. **Analyze:** Determine the task `**Type:**` from `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Never write Conventional Commit shorthands `feat` or `fix` — use `feature` or `bug`.
 2. **Index:** Search all Kanban subdirectories in `tasks/` for the highest existing task ID. Run:

 ```bash
@@ -44,7 +44,7 @@ If the output is non-empty, HALT and report duplicate task IDs. Do NOT overwrite

    **File:** `tasks/backlog/[filename]`
    **Source:** [orchestrator|telegram|manager]
-   **Type:** [bug|improvement|feature]
+   **Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
    **Status:** open

    ## Source Context
@@ -161,7 +161,7 @@ If the Orchestrator specifies `multi_phase: true`, generate a SINGLE task file w

 **File:** `tasks/backlog/[filename]`
 **Source:** [orchestrator|telegram|manager]
-**Type:** [bug|improvement|feature]
+**Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
 **Status:** open

 ## Goal
diff --git a/skill-templates/kanban-lifecycle/templates/02-lint.md b/skill-templates/kanban-lifecycle/templates/02-lint.md
index 3186f0d..df71487 100644
--- a/skill-templates/kanban-lifecycle/templates/02-lint.md
+++ b/skill-templates/kanban-lifecycle/templates/02-lint.md
@@ -8,6 +8,10 @@
 2. **Before closing a task** — validate the task file is complete and well-formed.
 3. **During Part 4 archiving** — validate all tasks before compacting.

+## Valid Task Metadata
+
+`**Type:**` must be exactly one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are banned in task headers — use `feature` and `bug`. `lint_task_file` reads the Type line only from the body above the git-diff marker.
+
 ## Workflow

 1. Call `lint_task_file` with the active task file path.
diff --git a/skill-templates/kanban-lifecycle/templates/04-archive.md b/skill-templates/kanban-lifecycle/templates/04-archive.md
index 1faa253..55db644 100644
--- a/skill-templates/kanban-lifecycle/templates/04-archive.md
+++ b/skill-templates/kanban-lifecycle/templates/04-archive.md
@@ -16,7 +16,7 @@ ls tasks/completed/*.md

 2. **Read each file** and extract:
    - Task number and title
-   - Type (bug/improvement/feature)
+   - Type (`bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`; never `feat` or `fix`)
    - Source (from the `**Source:**` metadata line)
    - Execution Log & Reasoning (architectural reasoning)
    - Key files modified
@@ -57,7 +57,7 @@ ls tasks/completed/*.md

    ### Task XX: Title

-   - **Type:** bug|improvement|feature
+   - **Type:** bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis
    - **Source:** [orchestrator|telegram|manager]
    - **Reasoning:** [condensed execution log]
    ```
diff --git a/system-prompt.manual.md b/system-prompt.manual.md
index bb3fa09..b19b778 100644
--- a/system-prompt.manual.md
+++ b/system-prompt.manual.md
@@ -1,4 +1,4 @@
-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -570,6 +570,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/system-prompt.md b/system-prompt.md
index 55e9c8f..3c583a1 100644
--- a/system-prompt.md
+++ b/system-prompt.md
@@ -1,4 +1,4 @@
-<system_version>9.104.1</system_version>
+<system_version>9.104.2</system_version>

 <role>
 You are the Cognitive Lead AI running inside the Orchestrator platform, acting as an elite software agency orchestrator.
@@ -596,6 +596,7 @@ The Orchestrator strictly operates as an Industrialized Software Production Line
   2. `custom_context_commit_and_clean_task` (closure-time): Commits staged changes as a feature commit, captures the hash, cleans the task file diff block, and creates a separate `chore: close task N` closure commit. The stored hash always points to the feature commit (reachable from HEAD). MUST ONLY be called after the Manager explicitly says "Approved for closure" or "Close task".
   The Hands MUST NEVER run `git commit`, `git add`, `git checkout`, or `git push` directly at any point. All staging is via `custom_context_stage_and_inject_diff`; all unstaging is via `custom_context_unstage_files` (index-only, worktree untouched); all commits are via `custom_context_commit_and_clean_task`. If the Hands call `commit_and_clean_task` before Manager approval, this is a ZAC violation and the task must be rejected.
 - **Conventional Commits Format Gate:** Every feature commit message passed to `custom_context_commit_and_clean_task` MUST match `<type>: <subject>` with type in `feat|fix|docs|refactor|chore` and first line ≤72 characters (per `skill-templates/versioning-and-release`). The tool validates and rejects free-form messages. The templated `chore: close task N` closure commit always conforms by construction.
+- **Task File Type Metadata Enum:** Task headers MUST set `**Type:**` to one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis` (source of truth: `mcp-lint-server/server.py` `VALID_TASK_TYPES`). Never write Conventional Commit shorthands (`feat`, `fix`) in task `**Type:**` — use `feature` or `bug`.
 - **Supervised Autopilot Contract:** On the lock words the Hands run end to end: discovery feed, Brain plan, one approval pause for the plan, seat-routed implementation, QA and review loops, results shown before the move to qa. Besides that single plan-approval pause, only Relay questions and hard blockers interrupt. Risk tiers live in `docs/conventions.md` (T0 trivial, T1 standard, T2 destructive needs per-action approval). Plan, QA, and review loops allow three tries max, then escalate. Authority for the full rule text is the `cognitive-executor` agent.
 - **Hard Operational Boundaries:** Deliver ONLY what was requested at the intended scope. You are STRICTLY FORBIDDEN from widening work into unrequested cleanup, refactoring, documentation, or adjacent features. Do not speculate on abstractions for future requirements. Do not claim completion without verification evidence.
 - **Parallel Agent Execution Mandate:** The Hands MUST actively utilize parallel subagent execution (up to 4 concurrent `cognitive-discovery` subagents) whenever a task involves 2 or more independent file scans, signature extractions, or decoupled module changes to accelerate discovery and execution. Serial execution of independent workstreams is a performance violation.
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 9fa2f1e..5356df1 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -983,10 +983,10 @@ def test_ui_uses_cdn_mermaid_sse_done_turn_error_and_optgroup():
     assert 'integrity="sha384-' in index_html
     assert 'crossorigin="anonymous"' in index_html
     assert "vendor/bootstrap.min.css" not in index_html
-    assert "?v=13" in index_html
-    assert "/composer/theme.css?v=13" in index_html
-    assert "/static/viewer.css?v=13" in index_html
-    assert "/static/viewer.js?v=13" in index_html
+    assert "?v=14" in index_html
+    assert "/composer/theme.css?v=14" in index_html
+    assert "/static/viewer.css?v=14" in index_html
+    assert "/static/viewer.js?v=14" in index_html
     assert "width: 196px" in viewer_css
     assert "width: 260px" in viewer_css
     assert "padding-top: 4.25rem" in viewer_css
@@ -5275,3 +5275,453 @@ def test_node_viewer_message_actions_sidebar_shortcuts_and_copy_failure():
     )
     assert res.returncode == 0, res.stderr + res.stdout
     assert "VIEWER_ACTIONS_RTL_VM_OK" in res.stdout, res.stderr + res.stdout
+
+
+def test_node_viewer_js_paste_button_and_golden_phrases() -> None:
+    """Paste button and insert-only Golden Phrases menu matrix for the composer."""
+    node = shutil.which("node")
+    assert node, "node required"
+    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
+    assert "?v=14" in index_html
+    assert 'id="btn-paste-clipboard"' in index_html
+    assert 'id="btn-quick-phrases"' in index_html
+    assert 'id="phrases-menu"' in index_html
+
+    script = r"""
+    const fs = require("fs");
+    const vm = require("vm");
+    const assert = require("assert");
+
+    function makeEl(tag, id) {
+      const classes = new Set();
+      const listeners = {};
+      const attrs = {};
+      const el = {
+        tagName: String(tag || "div").toUpperCase(),
+        id: id || "",
+        hidden: false,
+        disabled: false,
+        value: "",
+        _text: "",
+        innerHTML: "",
+        innerHTMLWrites: 0,
+        dir: "auto",
+        scrollHeight: 48,
+        selectionStart: 0,
+        selectionEnd: 0,
+        children: [],
+        dataset: {},
+        style: {},
+        listeners,
+        focused: false,
+        classList: {
+          add: c => classes.add(c),
+          remove: c => classes.delete(c),
+          toggle: (c, f) => (f === undefined ? (classes.has(c) ? classes.delete(c) : classes.add(c)) : (f ? classes.add(c) : classes.delete(c))),
+          contains: c => classes.has(c),
+        },
+        get className() { return Array.from(classes).join(" "); },
+        set className(v) { classes.clear(); String(v || "").split(/\s+/).filter(Boolean).forEach(c => classes.add(c)); },
+        appendChild(c) { c.parentNode = el; el.children.push(c); return c; },
+        replaceChildren(...nodes) { el._text = ""; el.children = []; nodes.forEach(n => el.appendChild(n)); },
+        removeChild(c) { el.children = el.children.filter(x => x !== c); c.parentNode = null; return c; },
+        addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
+        setAttribute(k, v) {
+          attrs[k] = String(v);
+          if (k === "dir") el.dir = String(v);
+          if (k === "aria-expanded") el.ariaExpanded = String(v);
+        },
+        getAttribute(k) { return attrs[k] == null ? null : attrs[k]; },
+        removeAttribute(k) { delete attrs[k]; },
+        querySelector(sel) { return el.querySelectorAll(sel)[0] || null; },
+        querySelectorAll(sel) {
+          const out = [];
+          const walk = (node) => {
+            (node.children || []).forEach(child => {
+              if (sel.charAt(0) === "." && String(child.className).split(/\s+/).includes(sel.slice(1))) out.push(child);
+              if (sel === String(child.tagName || "").toLowerCase()) out.push(child);
+              walk(child);
+            });
+          };
+          walk(el);
+          return out;
+        },
+        contains(node) {
+          if (node === el) return true;
+          return (el.children || []).some(child => child === node || (child.contains && child.contains(node)));
+        },
+        closest() { return null; },
+        focus() { el.focused = true; },
+        click() { (listeners.click || []).forEach(fn => fn({ preventDefault() {}, stopPropagation() {}, target: el })); },
+        scrollIntoView() {},
+      };
+      Object.defineProperty(el, "innerHTML", {
+        get() { return el._innerHTML || ""; },
+        set(v) { el.innerHTMLWrites += 1; el._innerHTML = String(v); },
+      });
+      Object.defineProperty(el, "textContent", {
+        get() {
+          const childText = (el.children || []).map(child => String(child.textContent || "")).join("");
+          if (el.children && el.children.length) return String(el._text || "") + childText;
+          return String(el._text || "");
+        },
+        set(v) {
+          el._text = String(v == null ? "" : v);
+          el.children = [];
+        },
+      });
+      return el;
+    }
+
+    const elements = {};
+    [
+      "login-view","viewer-view","login-form","login-username","login-password","login-error",
+      "inbox-sidebar","sidebar-backdrop","btn-sidebar-toggle","active-chat-title","session-search",
+      "inbox-filters","session-controls","harness-select","btn-new-chat","btn-empty-new-chat",
+      "config-controls","toggle-thoughts","conn-badge","btn-theme-toggle","btn-logout","acp-meta-bar",
+      "btn-focus-mode","btn-fullscreen-toggle","focus-restore-bar","btn-exit-focus","btn-focus-fullscreen",
+      "session-tabs","feed-viewport","feed-loading","feed-error","feed-error-text","btn-retry-load",
+      "waiting-state","load-older-bar","btn-load-older","load-older-status","feed","jump-latest",
+      "composer-form","paste-chips","media-file-input","slash-menu","phrases-menu","chat-input",
+      "composer-size","btn-attach-media","btn-record-voice","btn-slash-cmds","btn-paste-clipboard",
+      "btn-quick-phrases","btn-send","btn-cancel","selection-comment-popover"
+    ].forEach(id => { elements[id] = makeEl("div", id); });
+    elements["paste-chips"].hidden = true;
+    elements["slash-menu"].hidden = true;
+    elements["phrases-menu"].hidden = true;
+    elements["feed-error"].hidden = true;
+    elements["btn-quick-phrases"].setAttribute("aria-expanded", "false");
+
+    const storage = {};
+    const promptPosts = [];
+    const docListeners = {};
+    let clipboardMode = "ok";
+    let clipboardText = "";
+    const sessions = [
+      { session_id: "s1", harness: "agy", title: "One", updated_at: "2026-12-24T00:00:02Z", config_options: [], meta: {}, pinned: false, archived: false },
+      { session_id: "s2", harness: "agy", title: "Two", updated_at: "2026-12-24T00:00:01Z", config_options: [], meta: {}, pinned: false, archived: false },
+    ];
+
+    const sandbox = {
+      console, URL, Map, Set, Array, Number, String, JSON, Math, Error, Promise, Object, Date,
+      TextEncoder, isFinite, encodeURIComponent,
+      AbortController: class { constructor() { this.signal = {}; } abort() {} },
+      EventSource: class { constructor() { this.readyState = 1; this.listeners = {}; } addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); } close() {} },
+      setTimeout: () => 1,
+      clearTimeout() {}, setInterval: () => 1, clearInterval() {},
+      requestAnimationFrame: (fn) => { fn(); return 1; },
+      localStorage: {
+        getItem: k => (k in storage ? storage[k] : null),
+        setItem: (k, v) => { storage[k] = String(v); },
+        removeItem: k => { delete storage[k]; },
+      },
+      addEventListener() {},
+      navigator: {
+        clipboard: {
+          readText() {
+            if (clipboardMode === "denied") {
+              const err = new Error("denied");
+              err.name = "NotAllowedError";
+              return Promise.reject(err);
+            }
+            if (clipboardMode === "missing") return undefined;
+            return Promise.resolve(clipboardText);
+          },
+          writeText() { return Promise.resolve(); },
+        },
+      },
+      document: {
+        hidden: false,
+        documentElement: { setAttribute() {}, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } } },
+        body: makeEl("body"),
+        getElementById: id => elements[id] || null,
+        createElement: tag => makeEl(tag),
+        createTextNode: t => ({ textContent: t, appendData() {} }),
+        addEventListener(type, fn) { (docListeners[type] = docListeners[type] || []).push(fn); },
+        querySelector() { return null; },
+      },
+      BrainViewerMarkdown: require("./brain-viewer/static/safe-markdown.js"),
+      BrainViewerSegmenter: { segmentBrainOutput: c => [{ type: "markdown", raw: c }] },
+      fetch(url, opts) {
+        const method = (opts && opts.method) || "GET";
+        if (String(url).includes("/prompt") && method === "POST") {
+          promptPosts.push({ url, body: opts && opts.body });
+          return Promise.resolve({ ok: true, status: 202, text: () => Promise.resolve(JSON.stringify({ user_message: { message_id: "u1" }, session: sessions[0] })) });
+        }
+        if (url === "/api/session") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ authenticated: true, username: "admin" })) });
+        if (url === "/api/harnesses") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ harnesses: [{ id: "agy", label: "Agy", available: true }] })) });
+        if (url === "/api/sessions") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ sessions })) });
+        if (url === "/api/logout") return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+        if (String(url).startsWith("/api/sessions/")) {
+          const sid = String(url).split("/")[3];
+          const session = sessions.find(s => s.session_id === sid) || sessions[0];
+          return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve(JSON.stringify({ session, messages: [], commands: [{ name: "usage", description: "Quota", input_hint: "" }], has_more: false, oldest_seq: null, total_messages: 0 })) });
+        }
+        return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve("{}") });
+      },
+    };
+    sandbox.window = sandbox;
+    sandbox.globalThis = sandbox;
+    sandbox.window.localStorage = sandbox.localStorage;
+    sandbox.window.BrainViewerMarkdown = sandbox.BrainViewerMarkdown;
+    sandbox.window.addEventListener = sandbox.addEventListener;
+    vm.createContext(sandbox);
+    vm.runInContext(fs.readFileSync("brain-viewer/static/viewer.js", "utf8"), sandbox, { filename: "viewer.js" });
+
+    const flush = async () => { for (let i = 0; i < 8; i++) await Promise.resolve(); };
+    const input = elements["chat-input"];
+    const pasteBtn = elements["btn-paste-clipboard"];
+    const phrasesBtn = elements["btn-quick-phrases"];
+    const menu = elements["phrases-menu"];
+    const slash = elements["slash-menu"];
+
+    function fireKey(key, target) {
+      const evt = { key, preventDefault() { evt.prevented = true; }, stopPropagation() {}, target: target || input, shiftKey: false };
+      if (key === "Escape") {
+        (docListeners.keydown || []).forEach(fn => fn(evt));
+        return evt;
+      }
+      (input.listeners.keydown || []).forEach(fn => fn(evt));
+      return evt;
+    }
+
+    (async () => {
+      await flush();
+      await flush();
+      for (let i = 0; i < 20 && !elements["session-tabs"].children.length; i++) await flush();
+
+      // Happy: short paste inserts at the cursor and preserves surrounding text.
+      input.value = "AA BB";
+      input.selectionStart = 3;
+      input.selectionEnd = 3;
+      clipboardMode = "ok";
+      clipboardText = "Hello world";
+      pasteBtn.click();
+      await flush();
+      assert.strictEqual(input.value, "AA Hello worldBB");
+      assert.strictEqual(input.dir, "ltr");
+      assert.ok(storage["bv_draft:s1"], "draft saved after paste");
+      assert.ok(input.focused, "composer focused after paste");
+      assert.ok(String(pasteBtn.textContent).includes("Pasted"), pasteBtn.textContent);
+
+      clipboardText = "سلام دنیا";
+      input.value = "";
+      input.selectionStart = 0;
+      input.selectionEnd = 0;
+      pasteBtn.click();
+      await flush();
+      assert.strictEqual(input.value, "سلام دنیا");
+      assert.strictEqual(input.dir, "rtl");
+
+      clipboardText = "A".repeat(4096);
+      input.value = "keep";
+      pasteBtn.click();
+      await flush();
+      assert.strictEqual(input.value, "keep");
+      assert.strictEqual(elements["paste-chips"].hidden, false);
+      assert.ok(elements["paste-chips"].children.some(c => String(c.textContent).includes("Pasted file")));
+      assert.ok(storage["bv_draft:s1"].includes("Pasted file") || JSON.parse(storage["bv_draft:s1"]).pastes.length === 1);
+      assert.ok(String(pasteBtn.textContent).includes("Attached"), pasteBtn.textContent);
+
+      phrasesBtn.click();
+      assert.strictEqual(menu.hidden, false);
+      assert.strictEqual(phrasesBtn.getAttribute("aria-expanded"), "true");
+      assert.strictEqual(menu.innerHTMLWrites, 0);
+      menu.querySelectorAll(".phrase-item").forEach(button => {
+        assert.strictEqual(button.children.length, 2, "phrase button must contain only head and preview");
+        const literal = String(button.dataset.text || "");
+        const preview = button.children[1];
+        assert.strictEqual(String(preview.textContent), literal);
+        const seen = String(button.textContent).split(literal).length - 1;
+        const labelText = String(button.children[0].textContent || "");
+        const allowed = (labelText.includes(literal) ? 1 : 0) + 1;
+        assert.strictEqual(seen, allowed, "phrase literal must not be duplicated as raw button text: " + button.textContent);
+      });
+      const qa = menu.querySelectorAll(".phrase-item").find(b => String(b.textContent).includes("[QA Engineer], please perform adversarial testing."));
+      assert.ok(qa, "QA phrase missing");
+      input.value = "";
+      qa.click();
+      assert.strictEqual(input.value, "[QA Engineer], please perform adversarial testing.");
+      assert.strictEqual(menu.hidden, true);
+      assert.ok(JSON.parse(storage["bv_draft:s1"]).text.includes("[QA Engineer]"));
+
+      phrasesBtn.click();
+      fireKey("ArrowDown");
+      fireKey("ArrowUp");
+      fireKey("ArrowDown");
+      const beforeEnter = input.value;
+      fireKey("Enter");
+      assert.notStrictEqual(input.value, beforeEnter);
+      assert.strictEqual(menu.hidden, true);
+
+      phrasesBtn.click();
+      input.value = "";
+      promptPosts.length = 0;
+      function fireDocKey(key) {
+        const evt = { key, preventDefault() { evt.prevented = true; }, stopPropagation() { evt.stopped = true; }, target: phrasesBtn, shiftKey: false };
+        (docListeners.keydown || []).forEach(fn => fn(evt));
+        return evt;
+      }
+      fireDocKey("ArrowDown");
+      fireDocKey("ArrowUp");
+      fireDocKey("ArrowDown");
+      fireDocKey("Enter");
+      assert.notStrictEqual(input.value, "");
+      assert.strictEqual(menu.hidden, true);
+      assert.strictEqual(promptPosts.length, 0, "document Enter must not POST");
+      phrasesBtn.click();
+      input.value = "";
+      fireDocKey("Tab");
+      assert.notStrictEqual(input.value, "");
+      assert.strictEqual(promptPosts.length, 0);
+
+      // Boundary: 4095 bytes inline, 4096 bytes chip, phrase append, multi-byte UTF-8.
+      elements["paste-chips"].replaceChildren();
+      elements["paste-chips"].hidden = true;
+      clipboardText = "B".repeat(4095);
+      input.value = "";
+      input.selectionStart = 0;
+      input.selectionEnd = 0;
+      pasteBtn.click();
+      await flush();
+      assert.strictEqual(input.value.length, 4095);
+      clipboardText = "C".repeat(4096);
+      input.value = "stay";
+      pasteBtn.click();
+      await flush();
+      assert.strictEqual(input.value, "stay");
+
+      input.value = "Review note:";
+      input.selectionStart = input.value.length;
+      input.selectionEnd = input.value.length;
+      phrasesBtn.click();
+      const approve = menu.querySelectorAll(".phrase-item").find(b => b.textContent.includes("Approved for closure") || b.dataset.phrase === "Approved for closure");
+      // dataset may live on the item; fall back to label text.
+      const closure = menu.querySelectorAll(".phrase-item").find(b => String(b.textContent).includes("Approve closure") || String(b.textContent).includes("Approved for closure"));
+      assert.ok(closure, "closure phrase missing");
+      closure.click();
+      assert.ok(input.value.startsWith("Review note:"));
+      assert.ok(input.value.includes("Approved for closure"));
+      assert.notStrictEqual(input.value, "Approved for closure");
+
+      const persian = "س".repeat(2048);
+      assert.ok(persian.length < 4096);
+      assert.ok(Buffer.byteLength(persian, "utf8") >= 4096);
+      clipboardText = persian;
+      input.value = "";
+      pasteBtn.click();
+      await flush();
+      assert.strictEqual(input.value, "");
+      assert.strictEqual(elements["paste-chips"].hidden, false);
+
+      // Negative: approval phrases insert only and never POST.
+      promptPosts.length = 0;
+      for (const literal of ["Approved", "Approved for closure", "Close task"]) {
+        phrasesBtn.click();
+        const items = menu.querySelectorAll(".phrase-item");
+        const idx = items.findIndex(b => String(b.dataset.text || b.textContent).includes(literal) || String(b.textContent).includes(literal));
+        assert.ok(idx >= 0, "missing phrase " + literal);
+        input.value = "";
+        items[idx].click();
+        assert.strictEqual(input.value, literal);
+        phrasesBtn.click();
+        input.value = "";
+        // Move highlight onto the approval phrase, then Enter inserts without sending.
+        for (let step = 0; step < idx; step++) fireKey("ArrowDown");
+        fireKey("Enter");
+        assert.strictEqual(input.value, literal);
+      }
+      assert.strictEqual(promptPosts.length, 0, "approval phrases must not POST");
+
+      clipboardText = "";
+      elements["feed-error"].hidden = true;
+      const chipCount = elements["paste-chips"].children.length;
+      pasteBtn.click();
+      await flush();
+      assert.ok(String(pasteBtn.textContent).includes("Empty") || String(elements["composer-size"].textContent).includes("Empty"));
+      assert.strictEqual(elements["paste-chips"].children.length, chipCount);
+      assert.strictEqual(elements["feed-error"].hidden, true);
+
+      clipboardMode = "denied";
+      input.focused = false;
+      pasteBtn.click();
+      await flush();
+      assert.strictEqual(elements["feed-error"].hidden, false);
+      assert.ok(String(elements["feed-error-text"].textContent).includes("Ctrl+V"));
+      assert.ok(input.focused);
+
+      const savedNav = sandbox.navigator.clipboard;
+      sandbox.navigator.clipboard = {};
+      pasteBtn.click();
+      await flush();
+      assert.ok(String(elements["feed-error-text"].textContent).includes("Ctrl+V"));
+      sandbox.navigator.clipboard = savedNav;
+      clipboardMode = "ok";
+
+      phrasesBtn.click();
+      slash.hidden = false;
+      elements["viewer-view"].classList.add("sidebar-open");
+      fireKey("Escape");
+      assert.strictEqual(menu.hidden, true);
+      assert.strictEqual(slash.hidden, false);
+      fireKey("Escape");
+      assert.strictEqual(slash.hidden, true);
+
+      phrasesBtn.click();
+      assert.strictEqual(menu.hidden, false);
+      (docListeners.click || []).forEach(fn => fn({ target: elements["feed"] }));
+      assert.strictEqual(menu.hidden, true);
+
+      // Concurrency: menus are mutually exclusive; session switch and logout close phrases.
+      slash.hidden = false;
+      phrasesBtn.click();
+      assert.strictEqual(menu.hidden, false);
+      assert.strictEqual(slash.hidden, true);
+      input.value = "/";
+      (input.listeners.input || []).forEach(fn => fn({}));
+      assert.strictEqual(slash.hidden, false);
+      assert.strictEqual(menu.hidden, true);
+
+      phrasesBtn.click();
+      const tabButtons = elements["session-tabs"].querySelectorAll(".session-tab-btn");
+      assert.ok(tabButtons.length >= 2, "session tabs missing");
+      tabButtons[1].click();
+      await flush();
+      assert.strictEqual(menu.hidden, true);
+      assert.strictEqual(phrasesBtn.getAttribute("aria-expanded"), "false");
+
+      const tabsAfterSwitch = elements["session-tabs"].querySelectorAll(".session-tab-btn");
+      tabsAfterSwitch[0].click();
+      await flush();
+      let resolveClip = null;
+      const savedRead = sandbox.navigator.clipboard.readText;
+      sandbox.navigator.clipboard.readText = () => new Promise(resolve => { resolveClip = resolve; });
+      input.value = "s1-keep";
+      pasteBtn.click();
+      await flush();
+      tabsAfterSwitch[1].click();
+      await flush();
+      input.value = "s2-keep";
+      elements["paste-chips"].replaceChildren();
+      elements["paste-chips"].hidden = true;
+      assert.ok(resolveClip, "clipboard promise was not started");
+      resolveClip("SHOULD NOT LAND ON S2");
+      await flush();
+      assert.strictEqual(input.value, "s2-keep");
+      assert.strictEqual(elements["paste-chips"].children.length, 0);
+      sandbox.navigator.clipboard.readText = savedRead;
+
+      phrasesBtn.click();
+      elements["btn-logout"].click();
+      await flush();
+      assert.strictEqual(menu.hidden, true);
+      assert.strictEqual(phrasesBtn.getAttribute("aria-expanded"), "false");
+
+      console.log("VIEWER_PASTE_PHRASES_VM_OK");
+    })().catch(err => { console.error(err); process.exit(1); });
+    """
+    res = subprocess.run(
+        [node, "-e", script], cwd=str(ROOT), capture_output=True, text=True
+    )
+    assert res.returncode == 0, res.stderr + res.stdout
+    assert "VIEWER_PASTE_PHRASES_VM_OK" in res.stdout, res.stderr + res.stdout
diff --git a/tests/test_mcp_servers.py b/tests/test_mcp_servers.py
index 66ab3c1..983b84a 100644
--- a/tests/test_mcp_servers.py
+++ b/tests/test_mcp_servers.py
@@ -112,6 +112,137 @@ Test
     assert len(issues) == 0, f"Expected no issues, got: {issues}"


+def _type_enum_task_body(type_line: str, evidence_heading: str, evidence_body: str) -> str:
+    """Build a structurally valid task fixture with a caller-supplied Type line."""
+    return f"""# Task 99: Test
+
+**File:** `tasks/backlog/99-test.md`
+**Source:** orchestrator
+{type_line}
+**Status:** open
+
+## Goal
+
+Test
+
+## Local TODOs
+
+- [x] Test
+
+## Acceptance Criteria
+
+- [x] Test
+
+{evidence_heading}
+
+{evidence_body}
+
+## Risk & Rollback
+
+Test
+
+## Execution Log & Reasoning
+
+Test
+
+## Factual Git Diff
+
+<!-- BEGIN_GIT_DIFF -->
+<!-- END_GIT_DIFF -->
+"""
+
+
+def test_lint_task_file_type_enum_and_shorthand_rejection():
+    """Canonical Type values pass; commit shorthands and junk Type lines fail."""
+    import importlib
+
+    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
+    spec = importlib.util.spec_from_file_location("lint_server_type_enum", server_path)
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+
+    assert mod.VALID_TASK_TYPES == (
+        "bug",
+        "improvement",
+        "feature",
+        "chore",
+        "docs",
+        "refactor",
+        "security",
+        "research",
+        "infra",
+        "meta",
+        "analysis",
+    )
+    assert mod.VALID_TASK_TYPES_STR == "|".join(mod.VALID_TASK_TYPES)
+
+    verify_body = "Test command exits 0."
+    report_body = (
+        "Report: context-reports/analysis-99.md\n\n"
+        "Result: the type enum is synchronized."
+    )
+    for task_type in mod.VALID_TASK_TYPES:
+        if task_type == "analysis":
+            body = _type_enum_task_body(
+                f"**Type:** {task_type}",
+                "## Report Evidence",
+                report_body,
+            )
+        else:
+            body = _type_enum_task_body(
+                f"**Type:** {task_type}",
+                "## Verification Evidence",
+                verify_body,
+            )
+        issues = mod._check_task_file_structure(body, "tasks/backlog/99-test.md")
+        assert issues == [], f"{task_type} should pass, got: {issues}"
+
+    backtick_body = _type_enum_task_body(
+        "**Type:** `feature`",
+        "## Verification Evidence",
+        verify_body,
+    )
+    backtick_issues = mod._check_task_file_structure(
+        backtick_body, "tasks/backlog/99-test.md"
+    )
+    assert backtick_issues == [], backtick_issues
+
+    def _issues_for(type_line: str) -> list[str]:
+        body = _type_enum_task_body(
+            type_line, "## Verification Evidence", verify_body
+        )
+        return mod._check_task_file_structure(body, "tasks/backlog/99-test.md")
+
+    feat_issues = " ".join(_issues_for("**Type:** feat"))
+    assert "Missing or invalid `**Type:**` metadata field" in feat_issues
+    assert "use `feature`" in feat_issues
+    assert mod.VALID_TASK_TYPES_STR in feat_issues
+
+    fix_issues = " ".join(_issues_for("**Type:** fix"))
+    assert "use `bug`" in fix_issues
+    assert mod.VALID_TASK_TYPES_STR in fix_issues
+
+    bugfix_issues = " ".join(_issues_for("**Type:** bugfix"))
+    assert "Missing or invalid `**Type:**` metadata field" in bugfix_issues
+
+    trailing_issues = " ".join(_issues_for("**Type:** feature extra"))
+    assert "Missing or invalid `**Type:**` metadata field" in trailing_issues
+
+    diff_only = _type_enum_task_body(
+        "**Type:** feature",
+        "## Verification Evidence",
+        verify_body,
+    ).replace("**Type:** feature\n", "", 1).replace(
+        "<!-- BEGIN_GIT_DIFF -->\n<!-- END_GIT_DIFF -->",
+        "<!-- BEGIN_GIT_DIFF -->\n**Type:** feature\n<!-- END_GIT_DIFF -->",
+    )
+    assert "**Type:**" not in diff_only.split("<!-- BEGIN_GIT_DIFF -->", 1)[0]
+    diff_issues = " ".join(
+        mod._check_task_file_structure(diff_only, "tasks/backlog/99-test.md")
+    )
+    assert "Missing or invalid `**Type:**` metadata field" in diff_issues
+
+
 def test_lint_task_file_path_mismatch():
     """Verify the lint server flags a **File:** header that drifts from the actual path.

diff --git a/tests/test_planner_schedule.py b/tests/test_planner_schedule.py
index cc10463..57bb0ad 100644
--- a/tests/test_planner_schedule.py
+++ b/tests/test_planner_schedule.py
@@ -175,6 +175,21 @@ def test_lint_allows_absent_metadata():
     assert issues == [], "legacy task files without metadata must keep passing"


+def test_lint_ignores_planner_lines_inside_injected_diff():
+    content = (
+        "# Task 1: x\n\n"
+        "**Estimate:** 4h\n"
+        "**Deadline:** 2026-12-25\n\n"
+        "<!-- BEGIN_GIT_DIFF -->\n"
+        " **Estimate:** [e.g., 4h]\n"
+        " **Deadline:** [YYYY-MM-DD]\n"
+        " **Finished:** [ISO-8601 UTC]\n"
+        "<!-- END_GIT_DIFF -->\n"
+    )
+    issues = lint._check_planner_metadata(content, "x.md")
+    assert issues == [], f"diff-quoted template headers must not fail lint: {issues}"
+
+
 def test_lint_rejects_duplicate_keys():
     content = "# Task 1: x\n\n**Estimate:** 3h\n**Estimate:** 4h\n"
     issues = lint._check_planner_metadata(content, "x.md")
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index 8faf1de..ed0bec8 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -53,7 +53,7 @@ def test_shipped_version_is_expected_minor_bump():
     shipped = re.search(
         r"<system_version>(.*?)</system_version>", _read(SHIPPED)
     ).group(1)
-    assert shipped == "9.104.1"
+    assert shipped == "9.104.2"


 def test_shipped_prompt_documents_context_path_line_ranges():
@@ -491,9 +491,9 @@ def test_executor_contains_full_dto_mandate():
     )


-def test_shipped_prompt_version_is_9_104_1():
+def test_shipped_prompt_version_is_9_104_2():
     prompt = _read_shipped_prompt_for_approval_contract()
-    assert "9.104.1" in prompt
+    assert "9.104.2" in prompt


 def test_openui_and_openchamber_render_purged_from_prompts_and_executor():
@@ -848,7 +848,7 @@ def test_manual_prompt_courier_and_fenced_xml():
     """The manual artifact must be a courier, fenced-XML prompt with no
     automatic-only transport assumptions and no leaked MODE tags."""
     manual = _read(REPO / "system-prompt.manual.md")
-    assert "<system_version>9.104.1</system_version>" in manual
+    assert "<system_version>9.104.2</system_version>" in manual
     assert "<!--MODE:" not in manual
     assert "<!--/MODE:" not in manual
     assert "Executive Technical Output Contract" in manual
@@ -1527,3 +1527,37 @@ def test_task_475_amendment_role_agent_skill_contracts():
         REPO / "skill-templates" / "testing-verification" / "SKILL.md"
     )
     assert "4-Category Test Matrix" in testing_verif
+
+
+def test_task_type_enum_synced_across_linter_docs_skills_prompts_and_agents():
+    """VALID_TASK_TYPES_STR must appear on every canonical and generated surface."""
+    import importlib
+
+    server_path = REPO / "mcp-lint-server" / "server.py"
+    spec = importlib.util.spec_from_file_location("lint_server_type_sync", server_path)
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+    enum = mod.VALID_TASK_TYPES_STR
+
+    canonical = [
+        REPO / "docs" / "data_model.md",
+        REPO / "skill-templates" / "kanban-lifecycle" / "SKILL.md",
+        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "01-generate.md",
+        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "02-lint.md",
+        REPO / "skill-templates" / "kanban-lifecycle" / "templates" / "04-archive.md",
+        REPO / "prompts" / "fragments" / "13-constraints.md",
+        REPO / "system-prompt.md",
+        REPO / "system-prompt.manual.md",
+        REPO / "agents" / "cognitive-executor.md",
+    ]
+    for path in canonical:
+        assert enum in _read(path), f"{path.relative_to(REPO)} missing {enum}"
+
+    executor_copies = sorted((REPO / "harnesses").glob("**/cognitive-executor.md"))
+    skill_copies = sorted(
+        (REPO / "harnesses").glob("**/kanban-lifecycle/SKILL.md")
+    )
+    assert executor_copies, "expected generated harness cognitive-executor.md copies"
+    assert skill_copies, "expected generated harness kanban-lifecycle SKILL.md copies"
+    for path in executor_copies + skill_copies:
+        assert enum in _read(path), f"{path.relative_to(REPO)} missing {enum}"
diff --git a/tests/test_web_shell.py b/tests/test_web_shell.py
index 4b66175..e2339cf 100644
--- a/tests/test_web_shell.py
+++ b/tests/test_web_shell.py
@@ -2,7 +2,9 @@

 from __future__ import annotations

+import asyncio
 import base64
+import importlib.util
 import json
 import os
 import pathlib
@@ -339,7 +341,9 @@ def test_launcher_injects_mobile_layer_with_combined_cache_key() -> None:
     assert "{mobile_src}" in text
     assert 'id="web-shell-osc52"' in text
     assert 'id="web-shell-mobile"' in text
+    assert 'id="web-shell-filelinks"' in text
     assert text.index('id="web-shell-osc52"') < text.index('id="web-shell-mobile"')
+    assert text.index('id="web-shell-mobile"') < text.index('id="web-shell-filelinks"')


 def test_mobile_browser_runtime_isolation_and_behaviors() -> None:
@@ -934,12 +938,13 @@ def test_cached_index_injects_pwa_metadata_and_icons(tmp_path: pathlib.Path) ->
     osc52_pos = html.index('<script id="web-shell-osc52">')
     sidebar_pos = html.index('<script id="web-shell-sidebar">')
     mobile_pos = html.index('<script id="web-shell-mobile">')
+    filelinks_pos = html.index('<script id="web-shell-filelinks">')
     head_end = html.index("</head>")
-    assert theme_pos < osc52_pos < sidebar_pos < mobile_pos < head_end
+    assert theme_pos < osc52_pos < sidebar_pos < mobile_pos < filelinks_pos < head_end

     launcher = LAUNCHER.read_text(encoding="utf-8")
     assert (
-        "{ttyd_version}\\n{pwa_head}\\n{fonts_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}"
+        "{ttyd_version}\\n{pwa_head}\\n{fonts_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}\\n{filelinks_src}"
         in launcher
     )
     assert 're.search(r"</?script", pwa_head' in launcher
@@ -4634,3 +4639,755 @@ def test_proxy_concurrent_kill_session_preserves_last_surviving_session(
             timeout=10,
             check=False,
         )
+
+
+# Task 501: TUI file links (tmux hyperlinks, POST /api/tmux/file, frontend link handler)
+# ---------------------------------------------------------------------------
+
+
+def _load_web_shell_proxy():
+    """Load scripts/web-shell-proxy.py as a module for direct helper calls."""
+    spec = importlib.util.spec_from_file_location("web_shell_proxy_file_api", PROXY_PY)
+    assert spec is not None and spec.loader is not None
+    module = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(module)
+    return module
+
+
+def test_tmux_hyperlinks_feature_idempotent(tmp_path: pathlib.Path) -> None:
+    """terminal-features contains xterm*:hyperlinks exactly once across repeated attaches."""
+    env = _isolated_tmux_env(tmp_path)
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    try:
+        first, first_master = _spawn_attach(env, "hyperlinks")
+        procs.append(first)
+        masters.append(first_master)
+        time.sleep(1.5)
+        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
+        assert features.count("xterm*:hyperlinks") == 1, features
+
+        second, second_master = _spawn_attach(env, "hyperlinks")
+        procs.append(second)
+        masters.append(second_master)
+        time.sleep(1.0)
+        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
+        assert features.count("xterm*:hyperlinks") == 1, features
+        assert features.count("xterm*:clipboard") == 1, features
+        assert features.count("xterm*:extkeys") == 1, features
+    finally:
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+def test_proxy_file_read_api_security_and_matrix(
+    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
+) -> None:
+    """POST /api/tmux/file enforces auth, CSRF, containment, denylist, size, and UTF-8."""
+    proxy = _load_web_shell_proxy()
+    env = _isolated_tmux_env(tmp_path)
+    cred = "user:strongpass1"
+    env["WEB_SHELL_CREDENTIAL"] = cred
+    repo = tmp_path / "repo"
+    reports = repo / "context-reports"
+    reports.mkdir(parents=True)
+    subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
+    sample = reports / "sample.md"
+    sample.write_text("hello sample\nsecond\n", encoding="utf-8")
+    (repo / ".env.example").write_text("SAFE=1\n", encoding="utf-8")
+    (repo / ".env").write_text("SECRET=1\n", encoding="utf-8")
+    (repo / ".env.local").write_text("SECRET=2\n", encoding="utf-8")
+    certs = repo / "certs"
+    certs.mkdir()
+    (certs / "server.pem").write_text("pem\n", encoding="utf-8")
+    (repo / "id_ed25519").write_text("key\n", encoding="utf-8")
+    (repo / "planner-users.json").write_text("{}\n", encoding="utf-8")
+    assert (repo / ".git" / "config").is_file()
+    outside = tmp_path / "outside.txt"
+    outside.write_text("outside\n", encoding="utf-8")
+    (repo / "link-out").symlink_to("/etc/passwd")
+    (repo / "exact-1mib.txt").write_bytes(b"a" * 1048576)
+    (repo / "over-1mib.txt").write_bytes(b"b" * 1048577)
+    (repo / "empty.txt").write_bytes(b"")
+    os.mkfifo(repo / "pipe.fifo")
+    (repo / "nul.bin").write_bytes(b"abc\x00def")
+    (repo / "bad-utf8.txt").write_bytes(b"\xff\xfe")
+    extra_root = tmp_path / "extra-root"
+    extra_root.mkdir()
+    (extra_root / "note.txt").write_text("extra root\n", encoding="utf-8")
+    home_file = pathlib.Path(env["HOME"]) / "home-note.txt"
+    home_file.write_text("home secret\n", encoding="utf-8")
+
+    parsed, parse_status, parse_err = proxy._parse_requested_file_path(
+        "file://evil.com/etc/passwd"
+    )
+    assert parsed is None and parse_status == 403 and parse_err
+    status, payload = proxy._validate_and_read_workspace_file(
+        "context-reports/sample.md", str(repo)
+    )
+    assert status == 200, payload
+    assert payload["content"] == "hello sample\nsecond\n"
+    assert payload["size_bytes"] == len("hello sample\nsecond\n".encode("utf-8"))
+    assert payload["line_count"] == 2
+
+    # Nested system and sensitive pane directories must fail closed even for notes.txt.
+    monkeypatch.setenv("HOME", env["HOME"])
+    nested_home_ssh = pathlib.Path(env["HOME"]) / ".ssh"
+    nested_home_config = pathlib.Path(env["HOME"]) / ".config" / "web-shell"
+    nested_home_ssh.mkdir(parents=True, exist_ok=True)
+    nested_home_config.mkdir(parents=True, exist_ok=True)
+    (nested_home_ssh / "notes.txt").write_text("ssh notes\n", encoding="utf-8")
+    (nested_home_config / "notes.txt").write_text("config notes\n", encoding="utf-8")
+    unsafe_cwds = [
+        "/etc/ssh",
+        "/proc/self",
+        "/var/log",
+        str(nested_home_ssh),
+        str(nested_home_config),
+    ]
+    for unsafe_cwd in unsafe_cwds:
+        assert pathlib.Path(unsafe_cwd).is_dir(), unsafe_cwd
+        assert proxy._is_unsafe_root(os.path.realpath(unsafe_cwd)), unsafe_cwd
+        nested_status, nested_payload = proxy._validate_and_read_workspace_file(
+            "notes.txt", unsafe_cwd
+        )
+        assert nested_status == 403, (unsafe_cwd, nested_status, nested_payload)
+    assert proxy._find_git_root("/etc/ssh") is None
+    assert not proxy._is_unsafe_root(os.path.realpath(repo))
+    allowed_status, allowed_payload = proxy._validate_and_read_workspace_file(
+        "context-reports/sample.md", str(repo)
+    )
+    assert allowed_status == 200, allowed_payload
+
+    proxy_port = _free_loopback_port()
+    upstream_port, stop_ev, upstream_thread, _captured = _start_fake_upstream_ws_http()
+    proxy_proc: subprocess.Popen[str] | None = None
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    try:
+        assert (
+            _tmux(env, "new-session", "-d", "-s", "web", "-c", str(repo)).returncode == 0
+        )
+        pane_id = _tmux(
+            env, "display-message", "-p", "-t", "=web:", "#{pane_id}"
+        ).stdout.strip()
+        assert pane_id.startswith("%")
+        attach, master = _spawn_attach(env, "web")
+        procs.append(attach)
+        masters.append(master)
+        time.sleep(1.2)
+        tty = (
+            _tmux(env, "list-clients", "-F", "#{client_tty}")
+            .stdout.strip()
+            .splitlines()[0]
+        )
+        client_id = "cl_" + ("ab" * 8)
+        assert (
+            _tmux(env, "set-option", "-g", f"@clws_tty_{client_id}", tty).returncode == 0
+        )
+
+        def _start_proxy(proxy_env: dict[str, str]) -> subprocess.Popen[str]:
+            proc = subprocess.Popen(
+                [
+                    "python3",
+                    str(PROXY_PY),
+                    "--host",
+                    "127.0.0.1",
+                    "--port",
+                    str(proxy_port),
+                    "--check-origin",
+                    "1",
+                    "--no-child",
+                    "--upstream-port",
+                    str(upstream_port),
+                ],
+                env=proxy_env,
+                stdout=subprocess.PIPE,
+                stderr=subprocess.PIPE,
+                text=True,
+            )
+            _wait_for_tcp(proxy_port)
+            return proc
+
+        proxy_proc = _start_proxy(env)
+        auth = _basic_auth(cred)
+        origin = f"http://127.0.0.1:{proxy_port}"
+
+        def _post(
+            body: dict, headers: dict[str, str] | None = None
+        ) -> tuple[int, dict[str, str], bytes]:
+            hdrs = {
+                "Authorization": auth,
+                "Content-Type": "application/json",
+                "Origin": origin,
+            }
+            if headers:
+                hdrs.update(headers)
+            return _http_raw(
+                proxy_port,
+                "POST",
+                "/api/tmux/file",
+                headers=hdrs,
+                body=json.dumps(body).encode("utf-8"),
+            )
+
+        def _assert_ok(
+            code: int, hdrs: dict[str, str], raw: bytes, expected: str
+        ) -> dict:
+            assert code == 200, raw
+            assert hdrs.get("cache-control") == "no-store"
+            assert hdrs.get("x-content-type-options") == "nosniff"
+            data = json.loads(raw.decode("utf-8"))
+            assert data["content"] == expected
+            assert data["size_bytes"] == len(expected.encode("utf-8"))
+            assert "path" in data and "abs_path" in data and "line_count" in data
+            return data
+
+        _assert_ok(
+            *_post({"path": "context-reports/sample.md", "pane_id": pane_id}),
+            "hello sample\nsecond\n",
+        )
+        _assert_ok(
+            *_post({"path": str(sample), "client_id": client_id}),
+            "hello sample\nsecond\n",
+        )
+        _assert_ok(
+            *_post({"path": sample.resolve().as_uri(), "pane_id": pane_id}),
+            "hello sample\nsecond\n",
+        )
+
+        exact_ok = _post({"path": "exact-1mib.txt", "pane_id": pane_id})
+        assert exact_ok[0] == 200
+        assert json.loads(exact_ok[2].decode("utf-8"))["size_bytes"] == 1048576
+        assert _post({"path": "over-1mib.txt", "pane_id": pane_id})[0] == 413
+        empty_data = _assert_ok(*_post({"path": "empty.txt", "pane_id": pane_id}), "")
+        assert empty_data["size_bytes"] == 0 and empty_data["line_count"] == 0
+        _assert_ok(*_post({"path": ".env.example", "pane_id": pane_id}), "SAFE=1\n")
+
+        proxy_proc.terminate()
+        proxy_proc.wait(timeout=5)
+        env_roots = dict(env)
+        env_roots["WEB_SHELL_FILE_ROOTS"] = str(extra_root)
+        monkeypatch.setenv("WEB_SHELL_FILE_ROOTS", str(extra_root))
+        status, payload = proxy._validate_and_read_workspace_file(
+            str(extra_root / "note.txt"), str(repo)
+        )
+        assert status == 200 and payload["content"] == "extra root\n"
+        proxy_proc = _start_proxy(env_roots)
+        _assert_ok(
+            *_post({"path": str(extra_root / "note.txt"), "pane_id": pane_id}),
+            "extra root\n",
+        )
+
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/file",
+            headers={"Content-Type": "application/json", "Origin": origin},
+            body=json.dumps({"path": "context-reports/sample.md"}).encode("utf-8"),
+        )
+        assert code == 401
+        code, _, _ = _post(
+            {"path": "context-reports/sample.md"},
+            headers={"Origin": "https://evil.example"},
+        )
+        assert code == 403
+        code, _, _ = _http_raw(
+            proxy_port,
+            "POST",
+            "/api/tmux/file",
+            headers={"Authorization": auth, "Content-Type": "application/json"},
+            body=json.dumps({"path": "context-reports/sample.md"}).encode("utf-8"),
+        )
+        assert code == 403
+        code, _, _ = _http_raw(
+            proxy_port,
+            "GET",
+            "/api/tmux/file",
+            headers={"Authorization": auth},
+        )
+        assert code == 405
+
+        negatives = [
+            ("../outside.txt", 403),
+            ("link-out", 403),
+            (".env", 403),
+            (".env.local", 403),
+            ("certs/server.pem", 403),
+            ("id_ed25519", 403),
+            ("planner-users.json", 403),
+            (".git/config", 403),
+            ("context-reports", 400),
+            ("missing-file.md", 404),
+            ("pipe.fifo", 403),
+            ("nul.bin", 415),
+            ("bad-utf8.txt", 415),
+            ("file://evil.com/etc/passwd", 403),
+            ("bad\x00name", 400),
+        ]
+        for path_value, expected in negatives:
+            started = time.monotonic()
+            code, _, raw = _post({"path": path_value, "pane_id": pane_id})
+            assert time.monotonic() - started < 3.0, path_value
+            assert code == expected, (path_value, code, raw)
+
+        assert (
+            _tmux(env, "new-session", "-d", "-s", "homecwd", "-c", env["HOME"]).returncode
+            == 0
+        )
+        home_pane = _tmux(
+            env, "display-message", "-p", "-t", "=homecwd:", "#{pane_id}"
+        ).stdout.strip()
+        code, _, raw = _post({"path": str(home_file), "pane_id": home_pane})
+        assert code == 403, raw
+
+        async def _race() -> None:
+            async def _one() -> tuple[int, bytes]:
+                code, _hdrs, raw = await asyncio.to_thread(
+                    _post, {"path": "context-reports/sample.md", "pane_id": pane_id}
+                )
+                return code, raw
+
+            async def _tree() -> int:
+                code, _hdrs, _raw = await asyncio.to_thread(
+                    _http_raw,
+                    proxy_port,
+                    "GET",
+                    "/api/tmux/tree",
+                    {"Authorization": auth},
+                )
+                return code
+
+            results = await asyncio.gather(*[_one() for _ in range(8)], _tree())
+            for code, raw in results[:8]:
+                assert code == 200
+                assert (
+                    json.loads(raw.decode("utf-8"))["content"]
+                    == "hello sample\nsecond\n"
+                )
+            assert results[8] == 200
+
+        asyncio.run(_race())
+    finally:
+        stop_ev.set()
+        upstream_thread.join(timeout=2)
+        if proxy_proc and proxy_proc.poll() is None:
+            proxy_proc.terminate()
+            proxy_proc.wait(timeout=5)
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+FILELINKS_JS = REPO_ROOT / "scripts" / "web-shell-filelinks.js"
+
+
+def test_filelinks_js_no_closing_script_and_bans_innerhtml() -> None:
+    """Inlining the file-link layer must never close the script tag or write HTML."""
+    assert FILELINKS_JS.is_file(), "scripts/web-shell-filelinks.js missing"
+    src = FILELINKS_JS.read_text(encoding="utf-8")
+    assert "</script" not in src.lower()
+    for banned in (".innerHTML", "insertAdjacentHTML", "outerHTML", "document.write"):
+        assert banned not in src, banned
+
+
+def test_filelinks_node_matrix() -> None:
+    """Parse, wrap, and browser click matrix for the web-shell file-link layer."""
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    assert FILELINKS_JS.is_file(), "scripts/web-shell-filelinks.js missing"
+    node_script = r"""
+const assert = require("assert");
+const fs = require("fs");
+const vm = require("vm");
+const api = require(process.argv[1]);
+
+const uriHash = api.parseFileUri("file:///home/u/repo/a.md#L10-L20");
+assert.ok(uriHash);
+assert.strictEqual(uriHash.path, "/home/u/repo/a.md");
+assert.strictEqual(uriHash.line, 10);
+assert.strictEqual(uriHash.endLine, 20);
+
+const uriLoc = api.parseFileUri("file://localhost/tmp/a%20b.md:42:5");
+assert.ok(uriLoc);
+assert.strictEqual(uriLoc.path, "/tmp/a b.md");
+assert.strictEqual(uriLoc.line, 42);
+assert.strictEqual(uriLoc.column, 5);
+
+assert.strictEqual(api.parseFileUri("file://evil.com/etc/passwd"), null);
+assert.strictEqual(api.parseFileUri("javascript:alert(1)"), null);
+
+function pathsOf(line) {
+  return api.extractFileLinksFromLine(line).map((item) => item.path);
+}
+assert.deepStrictEqual(pathsOf("see context-reports/foo.md please"), ["context-reports/foo.md"]);
+assert.deepStrictEqual(pathsOf("tasks/qa/500-foo.md:42:10"), ["tasks/qa/500-foo.md"]);
+assert.deepStrictEqual(pathsOf("./scripts/web-shell.sh#L284-L303"), ["./scripts/web-shell.sh"]);
+assert.deepStrictEqual(pathsOf("/home/u/repo/AGENTS.md"), ["/home/u/repo/AGENTS.md"]);
+assert.deepStrictEqual(pathsOf("read AGENTS.md and DESIGN.md"), ["AGENTS.md", "DESIGN.md"]);
+assert.deepStrictEqual(pathsOf('open "context-reports/foo.md".'), ["context-reports/foo.md"]);
+assert.deepStrictEqual(pathsOf("see `tasks/qa/500-foo.md`"), ["tasks/qa/500-foo.md"]);
+assert.deepStrictEqual(pathsOf("(./scripts/web-shell.sh)"), ["./scripts/web-shell.sh"]);
+assert.deepStrictEqual(pathsOf("https://example.com/a/b.md"), []);
+assert.deepStrictEqual(pathsOf("on 2026/12/24 and 3/5"), []);
+assert.deepStrictEqual(pathsOf("file://evil.com/a/b.txt and ssh://host/dir/a.md"), []);
+assert.deepStrictEqual(pathsOf("check DECISIONS.md"), ["DECISIONS.md"]);
+
+const rows = [
+  { text: "tasks/completed/500-manual-closure-", isWrapped: false },
+  { text: "po-review-relay.md", isWrapped: true },
+];
+const buffer = {
+  length: rows.length,
+  getLine(index) {
+    const row = rows[index];
+    if (!row) return undefined;
+    return {
+      isWrapped: row.isWrapped,
+      translateToString() { return row.text; },
+    };
+  },
+};
+const joined = api.joinWrappedBufferLines(buffer, 1);
+assert.strictEqual(joined.text, "tasks/completed/500-manual-closure-po-review-relay.md");
+const links = api.extractFileLinksFromLine(joined.text);
+assert.strictEqual(links.length, 1);
+const start = api.mapOffsetToBufferPoint(joined, links[0].start);
+const end = api.mapOffsetToBufferPoint(joined, links[0].end - 1);
+assert.deepStrictEqual(start, { x: 0, y: 0 });
+assert.strictEqual(end.y, 1);
+assert.ok(end.x >= 0);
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
+    addEventListener(type, fn) { (this.listeners[type] = this.listeners[type] || []).push(fn); },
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
+    click() { (this.listeners.click || []).forEach((fn) => fn({ preventDefault() {}, stopPropagation() {} })); },
+  };
+  return el;
+}
+
+async function runBrowser(options) {
+  const body = makeEl("body");
+  const docListeners = {};
+  const document = {
+    body,
+    createElement: (tag) => makeEl(tag),
+    getElementById(id) {
+      if (body.id === id) return body;
+      return body.querySelector("#" + id);
+    },
+    addEventListener(type, fn) { (docListeners[type] = docListeners[type] || []).push(fn); },
+  };
+  const fetches = [];
+  let focusCount = 0;
+  const providers = [];
+  const term = {
+    options: {},
+    buffer: { active: buffer },
+    registerLinkProvider(provider) { providers.push(provider); return { dispose() {} }; },
+    focus() { focusCount += 1; },
+  };
+  const writes = [];
+  const win = {
+    term,
+    location: { origin: "http://127.0.0.1:7681" },
+    setTimeout,
+    clearTimeout,
+    __webShellClipboard: {
+      write(text) {
+        if (options.swallowClipboard) {
+          return Promise.resolve();
+        }
+        if (options.clipboardError) {
+          const err = new Error("denied");
+          err.name = "NotAllowedError";
+          return Promise.reject(err);
+        }
+        writes.push(text);
+        return Promise.resolve();
+      },
+      notify() {},
+    },
+  };
+  vm.runInNewContext; // keep lint quiet if unused
+  const sandbox = {
+    window: win,
+    document,
+    navigator: {
+      clipboard: {
+        writeText(text) {
+          if (options.clipboardError || options.swallowClipboard) {
+            const err = new Error("denied");
+            err.name = "NotAllowedError";
+            return Promise.reject(err);
+          }
+          writes.push(text);
+          return Promise.resolve();
+        },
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
+  sandbox.window.term = term;
+  sandbox.window.document = document;
+  sandbox.window.fetch = sandbox.fetch;
+  sandbox.window.navigator = sandbox.navigator;
+  sandbox.window.location = win.location;
+  sandbox.window.__webShellClipboard = win.__webShellClipboard;
+  sandbox.window.__webShellSidebarController = { clientId: "cl_0123456789abcdef" };
+  vm.createContext(sandbox);
+  vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox, { filename: "web-shell-filelinks.js" });
+  await new Promise((r) => setTimeout(r, 40));
+  assert.ok(providers.length >= 1, "link provider registered");
+  assert.ok(term.options.linkHandler, "linkHandler installed");
+
+  const found = [];
+  // xterm.js link providers receive a 1-based buffer line number.
+  providers[0].provideLinks(1, (items) => found.push(...(items || [])));
+  assert.ok(found.length >= 1, "wrapped file link provided");
+  const foundRow2 = [];
+  providers[0].provideLinks(2, (items) => foundRow2.push(...(items || [])));
+  assert.ok(foundRow2.length >= 1, "wrapped continuation row must expose the same link");
+  assert.strictEqual(foundRow2[0].range.start.x, 1);
+  assert.strictEqual(foundRow2[0].range.start.y, 1);
+  assert.strictEqual(foundRow2[0].range.end.x, 18);
+  assert.strictEqual(foundRow2[0].range.end.y, 2);
+
+  function activate(extra) {
+    found[0].activate(Object.assign({ preventDefault() {}, shiftKey: false, altKey: false }, extra || {}), found[0].text);
+  }
+
+  if (options.mode === "copy") {
+    activate({});
+    await new Promise((r) => setTimeout(r, 20));
+    activate({ shiftKey: true });
+    await new Promise((r) => setTimeout(r, 20));
+    assert.ok(fetches.length >= 2);
+    assert.ok(String(fetches[0].url).includes("/api/tmux/file"));
+    assert.strictEqual(JSON.parse(fetches[0].init.body).client_id, "cl_0123456789abcdef");
+    assert.ok(writes.length >= 1);
+    const toast = document.getElementById("clws-filelinks-toast");
+    assert.ok(toast, "toast missing");
+    const preview = toast.querySelectorAll("button").find((b) => b.textContent === "Preview");
+    assert.ok(preview, "Preview button missing");
+    preview.click();
+    const drawer = document.getElementById("clws-filelinks-drawer");
+    assert.ok(drawer);
+    assert.strictEqual(drawer.getAttribute("role"), "dialog");
+    assert.notStrictEqual(drawer.hidden, true);
+    const pre = drawer.querySelector("pre");
+    assert.ok(pre && pre.textContent.includes("relay body"));
+    const buttons = drawer.querySelectorAll("button");
+    assert.ok(buttons.find((b) => b.textContent === "Copy content"));
+    assert.ok(buttons.find((b) => b.textContent === "Copy path"));
+    buttons.find((b) => b.textContent === "Copy content").click();
+    buttons.find((b) => b.textContent === "Copy path").click();
+    await new Promise((r) => setTimeout(r, 10));
+    let prevented = false;
+    (docListeners.keydown || []).forEach((fn) => fn({ key: "Escape", preventDefault() { prevented = true; } }));
+    assert.strictEqual(drawer.hidden, true);
+    assert.ok(focusCount >= 1);
+    assert.strictEqual(prevented, true);
+    prevented = false;
+    (docListeners.keydown || []).forEach((fn) => fn({ key: "Escape", preventDefault() { prevented = true; } }));
+    assert.strictEqual(prevented, false, "closed drawer must not steal Escape");
+  }
+
+  if (options.mode === "alt") {
+    activate({ altKey: true });
+    await new Promise((r) => setTimeout(r, 20));
+    const drawer = document.getElementById("clws-filelinks-drawer");
+    assert.ok(drawer && drawer.hidden === false);
+  }
+
+  if (options.mode === "denied") {
+    activate({});
+    await new Promise((r) => setTimeout(r, 20));
+    const toast = document.getElementById("clws-filelinks-toast");
+    const tap = toast.querySelectorAll("button").find((b) => b.textContent === "Tap to Copy");
+    assert.ok(tap, "Tap to Copy missing");
+    const dismiss = toast.querySelectorAll("button").find((b) => b.textContent === "Dismiss");
+    assert.ok(dismiss, "Dismiss missing on clipboard fallback");
+    tap.click();
+    await new Promise((r) => setTimeout(r, 10));
+  }
+
+  if (options.mode === "json-error") {
+    activate({});
+    await new Promise((r) => setTimeout(r, 20));
+    const toast = document.getElementById("clws-filelinks-toast");
+    assert.ok(toast, "error toast missing");
+    assert.ok(String(toast.textContent).includes("access to sensitive files is blocked"), toast.textContent);
+    assert.ok(!/proxy/i.test(String(toast.textContent)), toast.textContent);
+    const dismiss = toast.querySelectorAll("button").find((b) => b.textContent === "Dismiss");
+    assert.ok(dismiss, "Dismiss missing on JSON error");
+  }
+
+  if (options.mode === "empty-file") {
+    activate({ altKey: true });
+    await new Promise((r) => setTimeout(r, 20));
+    const drawer = document.getElementById("clws-filelinks-drawer");
+    assert.ok(drawer && drawer.hidden === false);
+    const pre = drawer.querySelector("pre");
+    assert.ok(pre && String(pre.textContent).includes("Empty file (0 B)"), pre && pre.textContent);
+  }
+
+  if (options.mode === "missing-proxy") {
+    activate({});
+    await new Promise((r) => setTimeout(r, 20));
+    const toast = document.getElementById("clws-filelinks-toast");
+    const blob = toast ? (toast.textContent + " " + toast.querySelectorAll("*").map((n) => n.textContent).join(" ")) : "";
+    assert.ok(/proxy/i.test(blob), blob);
+  }
+
+  if (options.mode === "race") {
+    activate({});
+    activate({});
+    await new Promise((r) => setTimeout(r, 90));
+    assert.deepStrictEqual(writes, ["second"]);
+  }
+}
+
+(async () => {
+  const okFetch = async () => ({
+    ok: true,
+    status: 200,
+    headers: { get: () => "application/json" },
+    json: async () => ({
+      path: "tasks/completed/500-manual-closure-po-review-relay.md",
+      abs_path: "/repo/tasks/completed/500-manual-closure-po-review-relay.md",
+      size_bytes: 10,
+      line_count: 1,
+      content: "relay body",
+    }),
+    text: async () => "",
+  });
+  await runBrowser({ mode: "copy", fetchImpl: okFetch });
+  await runBrowser({ mode: "alt", fetchImpl: okFetch });
+  await runBrowser({ mode: "denied", clipboardError: true, fetchImpl: okFetch });
+  await runBrowser({
+    mode: "denied",
+    clipboardError: false,
+    swallowClipboard: true,
+    fetchImpl: okFetch,
+  });
+  for (const status of [403, 404, 413, 415]) {
+    await runBrowser({
+      mode: "json-error",
+      fetchImpl: async () => ({
+        ok: false,
+        status,
+        headers: { get: () => "application/json" },
+        json: async () => ({ error: "access to sensitive files is blocked" }),
+        text: async () => "",
+      }),
+    });
+  }
+  await runBrowser({
+    mode: "empty-file",
+    fetchImpl: async () => ({
+      ok: true,
+      status: 200,
+      headers: { get: () => "application/json" },
+      json: async () => ({
+        path: "empty.txt",
+        abs_path: "/repo/empty.txt",
+        size_bytes: 0,
+        line_count: 0,
+        content: "",
+      }),
+      text: async () => "",
+    }),
+  });
+  await runBrowser({
+    mode: "missing-proxy",
+    fetchImpl: async () => ({
+      ok: false,
+      status: 404,
+      headers: { get: () => "text/html" },
+      json: async () => { throw new Error("not json"); },
+      text: async () => "not found",
+    }),
+  });
+  let call = 0;
+  await runBrowser({
+    mode: "race",
+    fetchImpl: async () => {
+      call += 1;
+      const mine = call;
+      await new Promise((r) => setTimeout(r, mine === 1 ? 50 : 5));
+      const content = mine === 1 ? "first" : "second";
+      return {
+        ok: true,
+        status: 200,
+        headers: { get: () => "application/json" },
+        json: async () => ({ path: "a.md", abs_path: "/repo/a.md", size_bytes: content.length, line_count: 1, content }),
+        text: async () => "",
+      };
+    },
+  });
+  console.log("FILELINKS_NODE_MATRIX_OK");
+})().catch((err) => {
+  console.error(err);
+  process.exit(1);
+});
+"""
+    res = subprocess.run(
+        ["node", "-e", node_script, str(FILELINKS_JS)],
+        capture_output=True,
+        text=True,
+        timeout=20,
+        check=False,
+    )
+    assert res.returncode == 0, f"filelinks matrix failed: {res.stdout}\n{res.stderr}"
+    assert "FILELINKS_NODE_MATRIX_OK" in res.stdout
+
```
<!-- END_GIT_DIFF -->
