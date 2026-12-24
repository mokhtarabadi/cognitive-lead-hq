# Task 501: Web shell file links and brain viewer composer

**File:** `tasks/completed/501-web-shell-file-links-and-brain-viewer-composer.md`
**Source:** manager
**Type:** feature
**Status:** closed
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

### Closure gate evidence

- **Closure gate check:** `AGENTS.md` and `docs/conventions.md` name no additional full-suite closure test command. The named Task 501 suites were re-run after the last code edit (`mcp-lint-server/server.py` at `2026-12-24 14:58:40 +0100`) and after the final `CHANGELOG.md` edit.
- **Canonical full-suite command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_mcp_servers.py tests/test_session_lifecycle.py tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_brain_harness_agents.py tests/test_tool_catalog_truth.py tests/test_zed_acp.py -q`
- **Expected result:** all listed suites pass
- **Actual result:** `286 passed, 22 warnings in 40.73s`
- **Exit code:** `0`
- **Planner schedule command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_planner_schedule.py -q`
- **Expected result:** planner lint tests pass
- **Actual result:** `25 passed in 2.29s`
- **Exit code:** `0`
- **Web and viewer command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py tests/test_brain_viewer.py -q`
- **Expected result:** both suites stay green
- **Actual result:** `151 passed, 1 warning in 87.50s`
- **Exit code:** `0`
- **Freshness command:** `python3 -m py_compile mcp-lint-server/server.py && python3 scripts/prompt-build/assemble_system_prompt.py --check && python3 scripts/build_antigravity_plugin.py --check && agy plugin validate --strict harnesses/cognitive-lead-agy && python3 scripts/check_docs_sync.py`
- **Expected result:** prompt check current, plugin in sync, validation passed, docs-sync OK
- **Actual result:** `check: full prompt, manual prompt and 8 stage artifacts are current`; `plugin (all): in sync (248 generated files, 8 harnesses)`; `Validation passed`; `docs-sync: OK`
- **Exit code:** `0`
- **Staged scope:** `git diff --staged --name-only` listed only Task 501 files. No foreign staged path required `custom_context_unstage_files`.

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
- External Brain QA (Round 2, Phases 1-5): VERDICT: QA_PASSED
- External Brain Code Review: APPROVED -> PO_REVIEW_PENDING (0 blockers, 0 should-fix, 2 non-blocking nits)
- Manager Closure Approval: Approved for closure (2026-12-24T14:11:28Z, standalone Hands-chat literal verified)
- Closure gate: `AGENTS.md` and `docs/conventions.md` require no extra full-suite command. Named Task 501 suites were re-run after the last code edit and exited 0. Staged paths were Task 501 only.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `3543672a5a5f34cbaaeba1b4288d010fc819cf70`
<!-- END_GIT_DIFF -->
