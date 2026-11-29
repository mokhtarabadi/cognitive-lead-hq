# Task 437: extract_signatures rejects path alias

**File:** `tasks/archive/437-extract-signatures-path-alias.md`
**Source:** manager
**Type:** bug
**Status:** superseded
**Superseded-By:** `439-custom-context-tool-contract-hardening`
**Superseded-At:** `2026-11-29 06:58 UTC`

## Goal

Accept `path` as a backward-compatible alias for `extract_signatures`' `file_path`, reject conflicting aliases clearly, and make `max_chars` truncation explicit and truthful.

## Manager's Notes

- Derived from GitHub issue `mokhtarabadi/cognitive-lead-hq#33` (OPEN, author mokhtarabadi, created 2026-11-28, no labels, no comments).
- Full issue text is preserved verbatim below.
- `code-search` skill has two copies that must stay in sync (memory `quirks/code_search_skill_sync_pattern`): `skill-templates/code-search/SKILL.md` (source of truth) and `~/.config/opencode/skills/code-search/SKILL.md` (deployed copy).
- Memory `quirks/extract_signatures_file_write_fix` records a prior fix: this tool must keep writing its report under `context-reports/` and returning the report path. Do not regress that contract while changing argument handling.
- Living folder docs rule applies: `mcp-context-server/README.md` and `DECISIONS.md` must be updated.

## Source Issue (verbatim)

````markdown
# `extract_signatures` rejects `path` although code-search docs call it `path`

## Summary
`custom_context.extract_signatures` accepts `file_path`, but the code-search skill says "One file or directory" and does not consistently show `file_path`. Passing `path` fails schema validation, causing agents to guess.

## Reproduction
```js
await tools.custom_context.extract_signatures({ path: "cloud/jobs/aiEngagement.js", project_root: "/repo" });
```
Actual error:
```text
Invalid arguments for tool "custom_context_extract_signatures":
- file_path: Missing key
Arguments provided: { path, project_root, max_chars }
```

## Expected
- `file_path` remains canonical.
- `path` accepted as a backward-compatible alias.
- `max_chars` documented.
- Clear error if both `path` and `file_path` conflict.
- `max_chars` must cap output and report truncation.

## Evidence
- `search` returns signature: `extract_signatures({ file_path: string, project_root?, max_chars? })`.
- Calling `path` returned `file_path: Missing key`.
- Retrying with `file_path` worked.
- Code-search skill section says `custom_context_extract_signatures` on a file or directory and uses `path/to`, not exact arg name.

## Root cause hypothesis
Tool schema uses `file_path`, docs/skill examples use `path`, no alias. `max_chars` output cap isn't described precisely in docs.

## Proposed fix
1. Accept `path` alias.
2. Reject `path` + `file_path` both with clear message.
3. Document `max_chars` semantics and `truncated`.
4. Return `truncated: true`, `original_chars`, `returned_chars`.
5. Align `code-search` skill and tool description.

## Tests
- `file_path` works.
- `path` works.
- Both conflict errors.
- `max_chars=1`, `max_chars=0`, `max_chars` huge.
- Directory recursion still capped 200 files.
- Markdown/HTML/JSON explicit no signatures.
- Output `truncated` truthful.

## Rollback
Keep `file_path`; update docs. No data change.
````

## Relevant Code Context

- `mcp-context-server/server.py:884-887` — `@_project_tool` decorator and signature `extract_signatures(file_path: str, project_root: str | None = None, max_chars: int = 12000)`. A `path` argument is rejected by schema validation before entry.
- `mcp-context-server/server.py:899-916` — path resolution against `workspace_root`, escape rejection, existence check; directory targets are collected and sliced to `[:200]` at `:914`.
- `mcp-context-server/server.py:942-966` — inline result assembly, report write, truncation clamp `cap = max(2000, min(int(max_chars), 60000))`, and a plain-text truncation marker `... (inline cap N chars; full text in the report)`. There is no `truncated`, `original_chars`, or `returned_chars` field in the return string. Note the clamp means `max_chars=0` or `1` silently becomes 2000, which conflicts with the issue's cap-truthfulness expectation.
- `mcp-context-server/signatures.py:180` — `_extract_via_regex(..., max_matches: int = 200)`, the shared 200-match cap from ADR-014 (`DECISIONS.md:10-15`).
- `mcp-context-server/README.md:11` — describes `signatures.py` as tree-sitter extraction with regex fallback.
- `skill-templates/code-search/SKILL.md:32` — describes `custom_context_extract_signatures` as accepting "one file or a directory" and uses `path/to` prose without naming `file_path`; global copy must be updated too.
- Memory `quirks/extract_signatures_file_write_fix` — report-writing behavior is a previously fixed contract and must be preserved.
- Test surface: `tests/test_mcp_servers.py:2985` `test_extract_signatures_inline_and_directory`, `:2635` `test_process_source_file_too_large_attaches_signatures`; `tests/test_tool_catalog_truth.py` pins tool names.

## Local TODOs

- [ ] Add optional `path: str | None = None` while keeping `file_path` canonical; return a clear error if both are supplied, and require at least one.
- [ ] Preserve path confinement, directory 200-file cap, report write, and return-path behavior unchanged.
- [ ] Make truncation explicit in the return text with `truncated`, `original_chars`, and `returned_chars`; decide and document `max_chars=0` / `1` clamping semantics.
- [ ] Update the tool docstring, both copies of the code-search skill, and `mcp-context-server/README.md`; append a dated ADR to `DECISIONS.md`.
- [ ] Add tests for `file_path`, `path`, conflict, small/zero/large `max_chars`, directory cap, unsupported formats, and truthful truncation.
- [ ] Verify with `rtk test pytest ...` and record evidence.

## Acceptance Criteria

- [ ] `file_path` continues to work exactly as before, including directory input and report path return.
- [ ] `path` works as an alias with identical behavior.
- [ ] Supplying both `path` and `file_path` returns a clear conflict error.
- [ ] `max_chars` clamping semantics are documented and truncation reports are truthful (`truncated`, `original_chars`, `returned_chars`).
- [ ] Directory recursion remains capped at 200 files; Markdown/HTML/JSON still report no structural signatures.
- [ ] Both skill copies and the slice README/DECISIONS document the actual argument contract.

## Verification Evidence

- **Test command:** rtk test pytest tests/test_mcp_servers.py tests/test_tool_catalog_truth.py -q
- **Expected result:** all targeted MCP server and tool-catalog tests pass, exit code 0.
- **Actual result:** _(The Hands fill this during execution)_
- **Exit code:** _(The Hands fill this during execution)_

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** An added optional argument changes the exposed signature and may affect catalog-truth tests. Truncation metadata in the return string may break callers that parse the success line. The 2000-char clamp could still contradict a requested smaller cap.
- **Rollback plan:** Revert to `file_path`-only signature and original truncation text, restore skill docs, remove new tests. No data change; existing reports remain valid.

---

> **Superseded:** This task was bundled into META task `439-custom-context-tool-contract-hardening` and archived on 2026-11-29 06:58 UTC. See `tasks/backlog/439-custom-context-tool-contract-hardening.md` (or its Kanban successor) for the unified execution. History preserved via `git log --follow -- tasks/archive/437-extract-signatures-path-alias.md`.

## Execution Log & Reasoning

_(The Hands: Manually log your technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->

_(Git diff will be automatically injected here by the MCP tool. Do not edit this block manually)_

<!-- END_GIT_DIFF -->
