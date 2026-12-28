# Task 525: Summarize large generated diffs in relay QA attach

**File:** `tasks/completed/525-summarize-large-generated-diffs-in-relay-qa-attach.md`
**Source:** manager
**Type:** refactor
**Status:** closed
**Finished:** 2026-12-28T07:03:52Z
**Submitted:** 2026-12-28T06:54:24Z
**Started:** 2026-12-28T06:51:59Z
**Estimate:** 1.0h

## Goal

Update `mcp-brain-bridge/server.py` `build_diff_attach` and `_failsafe_qa_attach` to auto-summarize lockfiles (`uv.lock`), generated `harnesses/` copies, and rename-only (`R098`/`R099`) `tasks/archive/` moves as compact `--name-status` / `--stat` summaries while keeping hand-authored code, doc, and test hunks verbatim, preventing 400k relay truncation on large tasks.

## Manager's Notes

Evidence citations: Tasks `518`, `519`, and `520` compact QA pack workarounds.

Large release tasks attached full raw diffs for `uv.lock`, generated harness files, and archive renames. Those payloads approached the 400k relay cap and forced compact QA packs. Summaries must not drop hand-authored hunks.

## Local TODOs

- [x] Inspect `build_diff_attach` and `_failsafe_qa_attach` in `mcp-brain-bridge/server.py`
- [x] Add RED-first tests for lockfile, generated harness, and rename-only archive diffs
- [x] Summarize those generated or rename-only paths as `--name-status` / `--stat` lines
- [x] Keep hand-authored code, doc, and test hunks verbatim
- [x] Run the brain-bridge diff-attach regression suite and record evidence

## Acceptance Criteria

- [x] RED-first tests prove large lockfile, harness, and archive diffs stay well below the 400k cap
- [x] `uv.lock`, generated `harnesses/` copies, and rename-only `tasks/archive/` moves attach as compact summaries
- [x] Hand-authored code, doc, and test hunks remain verbatim
- [x] Existing QA and review diff-attach tests show zero regressions

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_diff_attach.py
- **Expected result:** RED first, then GREEN with summarized generated diffs and intact hand-authored hunks
- **Actual result:** RED filter failed 4 tests before `server.py` changed. After the summarizer landed, the same filter passed 4, the backlog diff-attach suite passed 23, and the post-doc bridge plus prompt-sync suite passed 214.
- **Exit code:** RED `1`, then GREEN and regression `0`
- RED command: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_diff_attach.py tests/test_brain_relay_v2.py -k "summarize_generated_diff or well_below_400k or relay_compose_summarizes_large_generated_diff"` exited 1 with `4 failed, 44 deselected`. Raw diagnostic rerun exited 1 for the same 4 failures: missing summary header, raw large attach length 200489, `summarize_generated_diff` absent, and relay prompt truncated near the 400k cap.
- Syntax command: `python3 -m py_compile mcp-brain-bridge/server.py tests/test_brain_diff_attach.py tests/test_brain_relay_v2.py` exited 0.
- GREEN command: same RED filter after implementation exited 0 with `4 passed, 44 deselected in 2.34s`.
- Backlog command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_diff_attach.py` exited 0 with `23 passed in 1.94s`.
- Relay plus attach command: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_diff_attach.py tests/test_brain_relay_v2.py` exited 0 with `48 passed, 2 warnings in 8.75s`.
- Full suite command: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_diff_attach.py tests/test_brain_relay_v2.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_preflight.py tests/test_raw_output_recovery.py tests/test_prompt_sync.py` exited 0 with `214 passed, 2 warnings in 22.50s`.
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`, marker scan list `mcp-brain-bridge/pyproject.toml`, matched stack skills list empty, reason phrase `FastMCP Python bridge service has no matching stack skill`.
- Closure full-suite command: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` exited 0 with `1009 passed, 176 warnings in 180.27s`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Over-summarizing could hide a hand-authored hunk, or under-summarizing could still truncate the relay payload.
- **Rollback plan:** Revert the diff-attach summarizer and the new bridge tests.

---

## Execution Log & Reasoning

- Claimed the backlog item with planner `claim_next`. Status became `in-progress` and Started was stamped `2026-12-28T06:51:59Z`. The File header stayed on the backlog path, so only that header was corrected to the in-progress path.
- Assumption A1: live Relay attach uses `_diff_candidate`, while direct QA attach and `_failsafe_qa_attach` use `build_diff_attach`. Both call sites now run `summarize_generated_diff` after extraction and before cap or fence handling.
- Assumption A2: the on-disk Factual Git Diff stays verbatim. Summaries exist only on the Brain attach path, and each summarized section carries a 16-hex raw SHA-256 so an equal-delta lockfile edit still changes `diff_hash`.
- RED tests were appended before production edits and failed for missing summarization. The parser summarizes lockfile basenames, paths entirely under `harnesses/`, and `R098`-`R100` renames into `tasks/archive/`. Hand-authored hunks, direct archive edits, low-similarity renames, and moves out of `harnesses/` stay verbatim.
- `BRAIN_DIFF_SUMMARIZE_GENERATED=0` restores the raw attach. README, ADR-026, and the Unreleased Changed changelog entry record the attach contract.
- No service restart, no `.opencode/cognitive-mode.json` edit, and no unrelated backlog file change.
- QA Round 1: VERDICT: QA_PASSED (2026-12-28T06:55:41Z) — zero defects across 214 passing tests.
- Code Review: PO_REVIEW_PENDING (2026-12-28T06:56:50Z) — technical approval granted with zero blockers and zero should-fix items.
- Manager Closure Approval: Approved for closure (2026-12-28T06:58:55Z) in Brain ACP Chat.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `c2e5917f1270af801cc9ed0860bf0e23989bb194`
<!-- END_GIT_DIFF -->
