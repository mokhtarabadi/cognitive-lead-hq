# Cognitive Lead AI HQ — Data Model

## Overview

This document defines the data schemas, file formats, and object relationships for the Cognitive Lead AI multi-agent system HQ.

## Kanban Task File Format

Task files are Markdown files stored in `tasks/{backlog,in-progress,qa,completed,archive}/`. Each file follows this structure:

### Frontmatter

```markdown
# Task [NN]: [Title]

**File:** `tasks/<lane>/<filename>.md`
**Source:** [orchestrator|telegram|manager]
**Type:** [bug|improvement|feature|chore|docs|refactor|security|research|infra|meta|analysis]
**Status:** [backlog|in-progress|qa|completed|closed|superseded]
**Estimate:** [e.g., 4h]
**Deadline:** [YYYY-MM-DD]
**Depends on:** [task IDs]
**Milestone:** [milestone name]
**Started:** [ISO-8601 UTC]
**Submitted:** [ISO-8601 UTC]
**Finished:** [ISO-8601 UTC]
```

`**Type:**` follows `mcp-lint-server/server.py` `VALID_TASK_TYPES` and never uses Conventional Commit shorthands (`feat` -> `feature`, `fix` -> `bug`).

### Body Sections

- `## Goal` — mandatory, one-line goal
- `## Manager's Notes` — specific notes/constraints
- `## Local TODOs` — checklist of steps
- `## Acceptance Criteria` — what must be true for done
- `## Verification Evidence` — test command, expected/actual result, exit code
- `## Definition of Done` — unconditional checklist
- `## Risk & Rollback` — risk assessment and rollback plan
- `## Execution Log & Reasoning` — technical changes and reasoning
- `## Factual Git Diff` — auto-injected by `custom_context_qa_transition` (or `custom_context_stage_and_inject_diff` for parallel hunk isolation)

## Session Data (Historical — Retired Bridge)

`tasks/.sessions/<session_id>/` transcripts, `brain_outputs/`, `session_ledger.jsonl`, and `prompt_cache_split` belonged to the retired `mcp-brain-bridge` (`brain_turn` / `relay_v2`) service and are no longer written. Active Brain ACP Chat sessions live in `~/.local/state/brain-viewer/acp-chat.sqlite`.

## Goal State (External Plugin)

Location: `.opencode/goals/<session-id>.json` + `.evidence.json` sidecar

- Per-session, not shared across sessions
- Scratch data only, never replaces Kanban state
- Evidence gate: every criterion needs one existing file + passing test

## Memory System

Location: `.opencode/memory/` (namespaced Markdown shards)
Index: `.opencode/memory/index.md` (auto-generated)

- Namespaces: architecture, project, quirks, workflows, telegram-sync, etc.
- Each shard: YAML frontmatter + content
- Auto-rebuilt after store/delete operations

## Context Reports

Location: `context-reports/`

- Tree reports: `tree_report_<timestamp>_<uuid>.md`
- Context reports: `context_report_<timestamp>_<uuid>.md`
- Discovery reports: various descriptive names
