# Slice: mcp-lint-server

## Duties

Lint MCP daemon: task-file validation (`lint_task_file`, incl. META-shape and planner-metadata gates), system-prompt sync checks (incl. unactionable-skill-verb gate), and Markdown/format gates run before staging and closure.

## Files

- `server.py` — Daemon entrypoint (lint and sync-check tools).
- `pyproject.toml` / `uv.lock` — Runtime deps and lockfile.

## Key Risks & Invariants

- Lint is a pre-stage gate; staging with a stale `**File:**` header must fail.
- The path-drift comparison resolves both the `**File:**` header and the actual file against the caller's `project_root`, never the server process CWD. The server is a singleton started elsewhere, so CWD anchoring flags every relative header (it made `lint_all_tasks` report one false mismatch per file).
- Prompt-sync checks must compare assembled output against committed `system-prompt.md`.
- Keep checks offline and deterministic; no network in lint path.
- `tests/test_deleted_skill_refs.py` loads `server.py` as `mcp_lint_server_under_test` and must not bind `sys.modules["server"]`, so repo-root pytest collection cannot shadow other services that also import `server`.
- Planner metadata (`**Estimate:**`, `**Deadline:**`, `**Depends on:**`) is validated only when present: the Planner silently drops a value it cannot parse, so a malformed line must fail here instead. Absence is always valid — legacy task files carry none. The scan stops at `<!-- BEGIN_GIT_DIFF -->`, so template header lines quoted inside the injected diff cannot fail a task whose own headers are valid.
- `VALID_TASK_TYPES` in `server.py` is the single source of truth for task `**Type:**` values: `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. `_check_task_file_structure` matches that header with a line-anchored regex on the pre-diff body only, so a Type line that appears only inside the injected git diff cannot satisfy the gate. Conventional Commit shorthands `feat` and `fix` are rejected with hints to use `feature` and `bug`.
