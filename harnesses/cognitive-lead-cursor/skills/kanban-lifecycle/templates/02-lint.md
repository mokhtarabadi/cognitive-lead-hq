## Part 2: Task Lint Skill (from `task-lint`)

# Task Lint Skill

## When to Run

1. **After Part 1 creates a new task file** — validate structure before handing to Orchestrator.
2. **Before closing a task** — validate the task file is complete and well-formed.
3. **During Part 4 archiving** — validate all tasks before compacting.

## Valid Task Metadata

`**Type:**` must be exactly one of `bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis`. Conventional Commit shorthands `feat` and `fix` are banned in task headers — use `feature` and `bug`. `lint_task_file` reads the Type line only from the body above the git-diff marker.

## Workflow

1. Call `lint_task_file` with the active task file path.
2. If issues found, report them and HALT.
3. If clean, proceed.

## For Markdown files (non-task)

1. Call `lint_markdown` with the file path.
2. Report issues.

---
