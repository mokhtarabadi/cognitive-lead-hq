# Task 479: Brain Workbench ChatGPT UI and agy runner

**File:** `tasks/completed/479-brain-workbench-chatgpt-ui-and-agy-runner.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-16T09:10:13Z
**Submitted:** 2026-12-16T05:49:20Z
**Started:** 2026-12-16T05:41:30Z
**Estimate:** 8h
**Deadline:** 2026-12-22
**Depends on:** [478]

## Goal

Make the Brain Review Workbench closer to a chat client: session list on the left, transcript bubbles in the center, composer fixed at the bottom, titles from the first user message plus manual rename, and an `agy-brain` runner that can continue an idle saved agy conversation. A live agy TUI stays untouched.

## Phase 1: agy profile and SQLite migration

- [x] Step 1: next-id task file, schedule, and claim
- [x] Step 2: read-only agy and systemd probes
- [x] Step 3: emit `harnesses/cognitive-lead-agy/agents/cognitive-brain-ui.md`
- [x] Step 4: idempotent `title_custom` and `cli_agent` columns, auto-title, rename

## Phase 2: agy-brain runner and saved conversation import

- [x] Step 5: `agy_runner.py` with idle-only guard and stream-json parser
- [x] Step 6: server routes for rename, conversation list, and import

## Phase 3: ChatGPT-style zero-CDN UI

- [x] Step 7: three-zone shell, rename dialog, agy import dialog
- [x] Step 8: token-only CSS bubbles and composer dock
- [x] Step 9: sidebar, bubbles, rename, and import controller

## Phase 4: Tests, docs, and QA transition

- [x] Step 10: deterministic tests for generator, store, runner, and static shell
- [x] Step 11: living docs and changelog
- [x] Step 12: verification gate and `tasks/qa/` transition without a commit

## Local TODOs

- [x] Keep `system-prompt.manual.md`, terminal `cognitive-brain` profiles, and `mcp-brain-bridge/` unchanged
- [x] Do not resume live conversation `0ce5b037-7ad5-4b98-b496-8d7d59caa055`
- [x] Do not run a real agy turn against `1b76c6d4-82bc-47db-97f6-fb5c6e3db269` in tests

## Acceptance Criteria

- [x] The shell is a left session list, center transcript, and bottom composer, using `--gd-*` tokens only
- [x] The first user message names a "New session", and a later message does not replace a custom title
- [x] `agy-brain` is selectable beside `oc-brain` and `grok-brain`
- [x] Import continues only an idle saved agy conversation and uses agent `cognitive-brain` for that resume
- [x] An active or malformed conversation id is refused before `agy` is spawned
- [x] Protected prompt and terminal brain files stay byte-identical
- [x] The task reaches `tasks/qa/` with a factual diff and no commit

## Verification Evidence

- Stack skip: root `/home/mohammad/cognitive-lead-hq`. Marker scan: `tools/brain-workbench/` is Starlette plus vanilla JS, no `pyproject.toml` app, no `package.json`. Matched stack skills: none. Reason: starlette-asgi-and-zero-cdn-vanilla-js-no-matching-stack-skill.
- `python3 scripts/build_antigravity_plugin.py --check` exit 0. Output: `plugin (all): in sync (243 generated files, 8 harnesses)`.
- Protected `git diff` for `system-prompt.manual.md`, `mcp-brain-bridge/`, and the terminal `cognitive-brain` paths was empty, exit 0.
- `node --check` on `safe-markdown.js`, `segmenter.js`, `review-queue.js`, and `app.js` exit 0.
- `rtk test uv run --with pytest --with 'mcp[cli]>=1.0,<2.0' --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/ -q` exit 0. `1184 passed, 169 warnings in 115.65s`.

### UI polish evidence

- Stack skip unchanged: Starlette plus vanilla JS, no matching stack skill.
- `python3 scripts/build_antigravity_plugin.py --check` exit 0. Output: `plugin (all): in sync (243 generated files, 8 harnesses)`.
- Protected `git diff` for `system-prompt.manual.md`, `mcp-brain-bridge/`, and the four terminal `cognitive-brain.md` paths was empty, exit 0.
- `node --check` on `safe-markdown.js`, `segmenter.js`, `review-queue.js`, and `app.js` exit 0.
- `rtk test uv run --with pytest --with 'mcp[cli]>=1.0,<2.0' --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/ -q` exit 0. `1185 passed, 169 warnings in 110.42s`.

### History and socket evidence

- Stack skip unchanged: root `/home/mohammad/cognitive-lead-hq`. Marker scan: `tools/brain-workbench/` is Starlette plus vanilla JS, no `pyproject.toml` app, no `package.json`. Matched stack skills: none. Reason: starlette-asgi-and-zero-cdn-vanilla-js-no-matching-stack-skill.
- `python3 scripts/build_antigravity_plugin.py --check` exit 0. Output: `plugin (all): in sync (243 generated files, 8 harnesses)`.
- Protected `git diff` for `system-prompt.manual.md`, `mcp-brain-bridge/`, and the four terminal `cognitive-brain.md` paths was empty, exit 0.
- `node --check` on `safe-markdown.js`, `segmenter.js`, `review-queue.js`, and `app.js` exit 0.
- `rtk test uv run --with pytest --with 'mcp[cli]>=1.0,<2.0' --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/ -q` exit 0. `1188 passed, 169 warnings in 112.78s`.

### SIGILL lazy-render evidence

- Stack skip unchanged: root `/home/mohammad/cognitive-lead-hq`. Marker scan: `tools/brain-workbench/` is Starlette plus vanilla JS, no `pyproject.toml` app, no `package.json`. Matched stack skills: none. Reason: starlette-asgi-and-zero-cdn-vanilla-js-no-matching-stack-skill.
- `node --check` on `app.js`, `safe-markdown.js`, `segmenter.js`, and `review-queue.js` exit 0.
- `python3 scripts/build_antigravity_plugin.py --check` exit 0. Output: `plugin (all): in sync (243 generated files, 8 harnesses)`.
- Protected `git diff` for `system-prompt.manual.md`, `mcp-brain-bridge/`, and the four terminal `cognitive-brain.md` paths was empty, exit 0.
- `rtk test uv run --with pytest --with 'mcp[cli]>=1.0,<2.0' --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/ -q` exit 0. `1189 passed, 169 warnings in 108.63s`.

### QA hotfix evidence

- Fresh pane `web:review` returned `QA_REJECTED`. F1: two resumes left two subscribers. The new test failed first with `subscriber_count == 2`.
- After the replace-on-resume fix, `uv run --with pytest --with httpx --with 'mcp[cli]>=1.0,<2.0' pytest tests/test_brain_workbench.py::test_websocket_keeps_one_subscription -q` exit 0. `1 passed`.
- `node --check` on `app.js`, `safe-markdown.js`, `segmenter.js`, and `review-queue.js` exit 0.
- `rtk test uv run --with pytest --with 'mcp[cli]>=1.0,<2.0' --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/ -q` exit 0. `1190 passed, 169 warnings in 109.07s`.

## Definition of Done

- [x] `python3 scripts/build_antigravity_plugin.py --check` exits 0
- [x] Protected-path `git diff` is empty
- [x] `node --check` passes on the workbench scripts
- [x] `rtk test` full suite exits 0
- [x] `lint_task_file` passes and `custom_context_qa_transition` moved this file to `tasks/qa/`

## Risk & Rollback

Resume of a live TUI would steal the planning pane. The runner refuses ids in `WORKBENCH_AGY_DENY_CONVERSATIONS`, `AGY_CONVERSATION_ID`, and any id present in a running `agy` command line. Rollback is reverting this task's worktree files. The systemd unit and the existing SQLite file stay compatible through `ALTER TABLE`.

## Execution Log & Reasoning

Assumption A1: `agy conversations list` has no `--json` flag. The parser reads the aligned text table and also accepts a JSON array when one is supplied.

Assumption A2: `agy agents` currently lists `cognitive-brain` and `cognitive-executor` only, so a fresh workbench turn falls back to `cognitive-brain` until `cognitive-brain-ui` is installed for agy. Resumed chats always use `cognitive-brain`.

Assumption A3: The prompt is passed on stdin with `--print --output-format stream-json`, because `--help` has no prompt-file flag.

Probes: `agy --help` shows `--print`, `--output-format stream-json`, `--agent`, and `--conversation` (`--resume` alias). `agy conversations list` supports `--limit` and `--sort` and has no JSON flag. A sample row is `ID  SIZE  YYYY-MM-DD HH:MM  idle|active  TITLE`. `agy agents` lists `cognitive-brain` and `cognitive-executor` only. `systemctl --user cat brain-workbench.service` still binds `127.0.0.1:8110` with `PATH` including `%h/.local/bin` and `WORKBENCH_LOG`.

The chat shell uses `--gd-*` tokens. Auto-title runs once on an empty "New session". Import stores `cli_session_id` and `cli_agent=cognitive-brain`. The live pane id is refused by `is_conversation_active` before spawn. No real agy turn was started.

## UI Polish Postfix

Planner `qa_budget` reported the QA budget exhausted because this file is already in `tasks/qa/`. This polish stays on the same task. It does not open a new Kanban file and it does not move this one.

Assumption A4: The live agy conversation is `1b76c6d4-82bc-47db-97f6-fb5c6e3db269`. The earlier deny note for `0ce5b037-7ad5-4b98-b496-8d7d59caa055` is stale. No resume was attempted.

- [x] Step 1: QA budget check, Branch B postfix
- [x] Step 2: `DESIGN.md` chat surface, YAML colors unchanged
- [x] Step 3: session rows, bubbles, composer, and dialogs in `index.html`
- [x] Step 4: token-only rules in `workbench.css`
- [x] Step 5: bubble headers, Ctrl+Enter, and idle/active chips in `app.js`
- [x] Step 6: design test, README, ADR-006, changelog
- [x] Step 7: verification, lint, restage with `stage_and_inject_diff`, compact audit pack, no commit

## History And Socket Postfix

This file is still the only task in `tasks/qa/`, so the QA budget stays spent. History, the resume socket, quota, and model choice stay on this task. No new Kanban file. No lane move. No commit.

Assumption A5: None of `agy models`, `grok models`, `opencode models`, `agy usage --json`, grok `usage.json`, or `opencode session export` reported a numeric context window. The pane says so and shows token totals.

Assumption A6: The live agy conversation remains `1b76c6d4-82bc-47db-97f6-fb5c6e3db269`. History for that id, if opened, is a read-only SQLite read. This postfix did not spawn `agy --conversation` on it.

- [x] Step 1: read-only parsers for agy, grok, and OpenCode transcripts
- [x] Step 2: websocket resume that does not cancel on disconnect
- [x] Step 3: quota, model, and variant pane, including apply to every chat
- [x] Step 4: README, ADR-007, DESIGN quota sentence, changelog
- [x] Step 5: verification, lint, restage, restart `brain-workbench.service`, no commit

## SIGILL Lazy-Render Postfix

The Brain pane returned a postfix for the Chrome SIGILL crash. This stays on the same QA file. No new task. No commit. No agy resume.

Assumption A7: The crash is the browser tab, not the workbench process. The largest stored chat is 60 turns and about 90KB, and the client was painting every bubble and every OpenUI block on open.

- [x] Step 1: latest 12 turns, with a control for 12 earlier turns
- [x] Step 2: markdown over 4000 characters stays collapsed
- [x] Step 3: OpenUI and Mermaid render on expand
- [x] Step 4: token-only CSS for the placeholders
- [x] Step 5: regression test, verification, lint, restage, restart

## QA Hotfix: one socket, one subscription

QA_REJECTED on the fresh review pane. F1: `live_socket` appended a queue on every resume, so switching back to a streaming chat delivered the same chunk twice. N1, N2, and N3 stayed non-blocking and were not changed.

- [x] Step 1: regression test failed first with subscriber_count 2 after two resumes
- [x] Step 2: each resume drops the previous queue and does not cancel on close
- [x] Step 3: websocket test, full suite, lint, restage, restart, re-review

Fresh pane `web:review` returned `QA_PASSED`, then Code Reviewer `APPROVED` with `PO_REVIEW_PENDING`. Two non-blocking notes remain: guard a zero visible-turn window, and ignore Stop when no turn is active. Neither was changed.

Manager closure quote: `Approved for closure`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `289c2d969e62ad9971402294c053f0c8de99e24d`
<!-- END_GIT_DIFF -->
