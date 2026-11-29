# Task 438: stage_and_inject_diff injects trailing whitespace

**File:** `tasks/archive/438-stage-diff-trailing-whitespace.md`
**Source:** manager
**Type:** bug
**Status:** superseded
**Superseded-By:** `439-custom-context-tool-contract-hardening`
**Superseded-At:** `2026-11-29 06:58 UTC`

## Goal

Guarantee that `stage_and_inject_diff` injects a whitespace-clean factual diff and leaves both staged and unstaged trees passing `git diff --check`, without any manual `git add` or breach of ZAC.

## Manager's Notes

- Derived from GitHub issue `mokhtarabadi/cognitive-lead-hq#34` (OPEN, author mokhtarabadi, created 2026-11-28, no labels, no comments).
- Full issue text is preserved verbatim below.
- Adjacent surface: `qa_transition` uses the same injection pattern (`mcp-context-server/server.py:1401`, `:1408-1419`) and likely shares the defect. Assess it in scope; do not silently widen beyond diff injection hygiene.
- `skip_add` semantics must remain intact (ADR-008, `mcp-context-server/DECISIONS.md:73-78`).
- Living folder docs rule applies: update `mcp-context-server/README.md` and append a dated ADR to `DECISIONS.md`.
- Transcription note: the issue's reproduction block contains a line consisting of `+` followed by one literal trailing space. It is written below as `+␠` (␠ = symbol for space) because the task-file linter rejects trailing whitespace. This is the only change to the verbatim issue text.

## Source Issue (verbatim)

````markdown
# `stage_and_inject_diff` injects trailing whitespace and leaves staged diff unclean

## Summary
`custom_context.stage_and_inject_diff` stages files, then injects a factual diff into the task file, but generated `Factual Git Diff` lines can contain trailing whitespace. This breaks `git diff --check` and `git diff --cached --check`, and a subsequent re-stage can reintroduce it.

## Reproduction
1. Stage task + code with `custom_context_stage_and_inject_diff`.
2. Run `git diff --check` or `git diff --cached --check`.
Actual examples from a `tasks/*.md` file:
```text
tasks/qa/example.md:214: trailing whitespace.
+␠
...
Exit code: 2
```
3. Edit the task file to remove trailing whitespace.
4. Re-stage; injection can add whitespace again; cached check still fails.

## Expected
- Injected diff contains no trailing whitespace.
- Staged and unstaged trees are `git diff --check` clean.
- No `git add` needed manually; ZAC stays intact.

## Evidence
- `custom_context_stage_and_inject_diff` inserted `+ ` blank lines in `Factual Git Diff`.
- Worktree had no `grep -n ' $'` hits while `git diff --cached --check` still failed.
- `lint_task_file` passed despite `git diff --cached --check` failing.
- Project rule requires `git diff --check` exit 0.

## Root cause hypothesis
Diff renderer emits added blank lines with a space; injection happens after staging; no final whitespace trim + restage.

## Proposed fix
1. Strip trailing whitespace from every injected line, especially `+` blank lines.
2. Trim generated diff separately; don't mutate original code blobs.
3. Stage after injection or expose `restage_after_inject`.
4. Run internal `git diff --check` + `git diff --cached --check` before return.
5. If task-file mutation occurs, ensure index matches final worktree.
6. Keep `skip_add` semantics.

## Tests
- No `+ ` trailing-space lines.
- No ` ` blank lines.
- `git diff --check` + `git diff --cached --check` clean.
- `lint_task_file` still passes.
- `Factual Git Diff` block remains valid Markdown.
- No non-task files staged.
- No `git add` bypass.

## Rollback
Skip auto-trim; manual cleanup still possible. No data change.
````

## Relevant Code Context

- `mcp-context-server/server.py:1010-1015` — `stage_and_inject_diff(task_file_path, modified_files=[], project_root=None, skip_add=False)`.
- `mcp-context-server/server.py:1037-1093` — `files_to_stage = modified_files + [task_file_path]`; `skip_add=True` leaves the index untouched; default path calls `git add -- <files>` at `:1078-1083` and warns about pre-existing staged hunks.
- `mcp-context-server/server.py:1095-1106` — staged diff extracted with `git diff --staged -- . :!tasks/`, then wrapped verbatim into `diff_block = "\n```diff\n{diff_text}\n```\n"`. No whitespace normalization occurs here.
- `mcp-context-server/server.py:1112-1129` — greedy regex replaces the whole `BEGIN_GIT_DIFF`/`END_GIT_DIFF` region **after** staging. The injected task-file change is therefore not staged, so index and worktree diverge.
- `mcp-context-server/server.py:1141-1142` — broad exception handler returns an error string; no `git diff --check` gate exists.
- `mcp-context-server/server.py:1401`, `:1408-1419` — `qa_transition` repeats the same staged-diff extraction and post-move injection pattern; same whitespace and index-sync exposure.
- `mcp-context-server/DECISIONS.md:73-78` (ADR-008) — `skip_add` contract: when true, the tool must never touch the index and only extract + inject. Any restage logic must respect this.
- `mcp-context-server/README.md:19`, `:31-32` — ZAC enforcement point and staging index-safety invariants.
- `docs/conventions.md:170-173` — native edit-tool discipline; MCP staging is the only allowed index writer.
- Test surface: `tests/test_mcp_servers.py:1117` `test_stage_and_inject_diff_with_ignored_context_reports`, `:3414` `test_stage_skip_add_preserves_index`, `:3444` `test_stage_warns_on_preexisting_staged`, `:3473` `test_stage_default_no_warning_clean`.

## Local TODOs

- [ ] Normalize trailing whitespace on every injected diff line (including bare `+ ` lines) without mutating original source blobs.
- [ ] Decide and implement index/worktree synchronization after injection, preserving `skip_add=True` semantics exactly.
- [ ] Add internal `git diff --check` and `git diff --cached --check` validation before returning a success message.
- [ ] Assess and patch the same injection pattern in `qa_transition` if it reproduces.
- [ ] Add regression tests for clean checks, valid Markdown block, no foreign files staged, and no `git add` bypass.
- [ ] Update `mcp-context-server/README.md` and append a dated ADR to `DECISIONS.md`.
- [ ] Verify with `rtk test pytest ...` and record evidence.

## Acceptance Criteria

- [ ] Injected `Factual Git Diff` contains no trailing whitespace, including no `+ ` blank lines.
- [ ] `git diff --check` and `git diff --cached --check` both exit 0 after a normal call.
- [ ] `lint_task_file` still passes on the injected task file and the diff block remains valid Markdown.
- [ ] No non-task files are staged; ZAC is preserved (no agent-run `git add`).
- [ ] `skip_add=True` still leaves the index untouched and never restages.
- [ ] Original code blobs are not altered by the whitespace trim.
- [ ] `qa_transition` injection is either fixed or explicitly documented as out of scope with evidence.

## Verification Evidence

- **Test command:** rtk test pytest tests/test_mcp_servers.py -q
- **Expected result:** all targeted MCP server staging tests pass, exit code 0.
- **Actual result:** _(The Hands fill this during execution)_
- **Exit code:** _(The Hands fill this during execution)_

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

> Additional gate: `git diff --check` and `git diff --cached --check` must both exit 0 on the worktree after staging; record both commands and exit codes here during execution.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Restaging after injection can overwrite parallel-session hunk surgery; the `skip_add=True` path and pre-staged warning must remain authoritative. Trimming the diff text could hide meaningful whitespace changes in source code if applied to code blobs instead of the rendered diff.
- **Rollback plan:** Disable the auto-trim and internal checks, restore the original injection block, keep manual cleanup possible. No data change; restore `README.md`/`DECISIONS.md` text.

---

> **Superseded:** This task was bundled into META task `439-custom-context-tool-contract-hardening` and archived on 2026-11-29 06:58 UTC. See `tasks/backlog/439-custom-context-tool-contract-hardening.md` (or its Kanban successor) for the unified execution. History preserved via `git log --follow -- tasks/archive/438-stage-diff-trailing-whitespace.md`.

## Execution Log & Reasoning

_(The Hands: Manually log your technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->
