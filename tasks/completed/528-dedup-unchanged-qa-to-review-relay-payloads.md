# Task 528: Dedup unchanged QA to review relay payloads

**File:** `tasks/completed/528-dedup-unchanged-qa-to-review-relay-payloads.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-28T06:32:57Z
**Submitted:** 2026-12-28T06:10:29Z
**Started:** 2026-12-28T06:06:20Z
**Estimate:** 0.75h

## Goal

Prevent redundant re-upload of unchanged staged diffs and attached task payloads in `mcp-brain-bridge/relay_v2.py` (`compose_relay_prompt`) when chaining `QA_PASSED` directly into `[Code Reviewer]` within the same Brain ACP Chat session; re-attach immediately whenever the diff hash changes after any edit, the Brain session switches, a compaction boundary occurs, or an explicit force-attach flag is set.

## Manager's Notes

Queued follow-up. Leave this task in backlog until the relay hang fix is closed. Do not claim it with that fix.

## Local TODOs

- [x] Inspect `compose_relay_prompt` attachment and diff-hash handling
- [x] Add RED-first tests for unchanged QA-to-review payload reuse
- [x] Send a compact hash-match reference when the staged diff and attachments are unchanged
- [x] Re-attach on diff change, session switch, compaction, or an explicit force-attach flag
- [x] Run the relay prompt suite and record evidence

## Acceptance Criteria

- [x] An unchanged `QA_PASSED` to Code Reviewer chain in the same session sends a compact hash-match reference instead of re-uploading the identical diff and attachments
- [x] Any file or diff edit, Brain session switch, compaction boundary, or explicit force-attach flag re-attaches the full payload
- [x] Existing relay prompt composition tests show zero regressions

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_relay_v2.py tests/test_brain_diff_attach.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_preflight.py tests/test_raw_output_recovery.py tests/test_prompt_sync.py`
- **Expected result:** RED first, then GREEN with unchanged payload reuse and full re-attach on invalidation
- **Actual result:** RED filter `6 failed, 16 deselected in 1.93s`. Raw diagnostic: missing `relay-payload-state.json`, missing `payload_dedup`, and unexpected `force_attach`. After implementation, targeted GREEN `6 passed, 16 deselected in 1.54s`. Pre-doc suite `102 passed, 2 warnings in 13.24s`. Post-doc suite with `tests/test_prompt_sync.py`: `208 passed, 2 warnings in 14.76s`. `python3 -m py_compile mcp-brain-bridge/relay_v2.py mcp-brain-bridge/server.py tests/test_brain_relay_v2.py` exited 0.
- **QA Round 1 hotfix RED command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_relay_v2.py -k "truncation_isolated_per_slot or vanished_diff_acp_reset"`
- **QA Round 1 hotfix RED result:** `2 failed, 22 deselected in 2.46s`. Raw diagnostic: shared-path diff truncation recorded as true, and vanished diff still applied dedup.
- **QA Round 1 hotfix syntax command:** `python3 -m py_compile mcp-brain-bridge/relay_v2.py mcp-brain-bridge/server.py tests/test_brain_relay_v2.py`
- **QA Round 1 hotfix GREEN command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_relay_v2.py -k "truncation_isolated_per_slot or vanished_diff_acp_reset"`
- **QA Round 1 hotfix GREEN result:** `2 passed, 22 deselected in 0.75s`.
- **QA Round 1 hotfix suite command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest -q tests/test_brain_relay_v2.py tests/test_brain_diff_attach.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_preflight.py tests/test_raw_output_recovery.py tests/test_prompt_sync.py`
- **QA Round 1 hotfix suite result:** `210 passed, 2 warnings in 15.29s`. Syntax check exited 0 after the hotfix.
- **Exit code:** RED `1`, then GREEN `0`
- **Closure gate check:** `AGENTS.md` names the canonical pytest command. `docs/conventions.md` names no separate full-suite closure command. The closure handoff ordered the canonical full suite.
- **Full-suite closure command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`
- **Full-suite closure result:** `1005 passed, 176 warnings in 209.05s`
- **Full-suite closure exit code:** `0`
- **Stack-skill skip:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `mcp-brain-bridge/pyproject.toml`; matched stack skills list empty; reason phrase `FastMCP Python bridge service has no matching stack skill`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A stale hash match could hide a changed diff from the reviewer.
- **Rollback plan:** Revert the relay prompt dedup change and its tests. Full payload attach remains the fallback.

---

## Execution Log & Reasoning

- Claimed the task with `claim_next`. The live planner set `**Status:**` to `in-progress` and stamped `**Started:**`, but left `**File:**` on the backlog path. Corrected only that header.
- Assumption A1: `_sha256_short` uses the existing 32-hex `diff_hash` width so `/relay/ack` and the compact references share one digest.
- Assumption A2: payload state is keyed by Brain `session_id`. A session switch therefore loads no prior snapshot and falls back to a full upload with `applied` false. An ACP switch stays on the same session and reports `acp_session_switched`.
- RED tests were appended to `tests/test_brain_relay_v2.py` before production edits. The first RED run failed only because the helper always passed `force_attach`. The helper now passes that keyword only when the force case needs it, and the recorded RED run then failed for the missing state file, missing `payload_dedup`, and missing `force_attach`.
- `mcp-brain-bridge/relay_v2.py` now stores hash-only reuse state at `tasks/.sessions/relay-payload-state.json`, refuses symlink components, writes mode `0600` through an atomic replace, and deduplicates only a Code Reviewer turn after `QA_PASSED` in the same session. `diff_hash` is still computed from the full explicit diff. `compose_relay_prompt` runs only after `resolve_project` succeeds and the session is not busy. Existing unbound and busy tests did not assert `prompt_meta`.
- `mcp-brain-bridge/server.py` threads optional `force_attach=False` through `_brain_turn_impl`, `brain_turn`, and `_brain_turn_mcp`. `ctx` stays hidden and the tool description remains `brain_turn.__doc__`.
- Living docs: `mcp-brain-bridge/README.md` records the reuse rule and invalidation triggers. `mcp-brain-bridge/DECISIONS.md` prepends ADR-025. `CHANGELOG.md` gained one Unreleased Changed entry.
- GREEN evidence is recorded above. QA transition follows lint.
- QA Round 1 hotfix: V1 records truncation by `(slot, path)` and treats a dropped attachment as truncated. V2 skips unavailable stubs from hashing and dedup, including inline notices that arrive in `open_line` with an empty body. V3 persists `qa_passed` only for a QA-eligible stage. V4 unlinks a temp state file when the atomic replace fails. Review also fails closed when the prior diff vanishes, or when the current Brain or ACP identity clears.
- Assumption A3: live `_path_candidates` stores an unavailable notice in `open_line` and leaves `text` empty. Compose copies that notice into the attachment body so the required review prompt still shows `[unavailable:` and the stub is never hashed.
- QA Round 1 RED: `2 failed`, exit `1`. Targeted GREEN: `2 passed`, exit `0`. Full relay and sync suite after the final docstring sync: `210 passed`, exit `0`. `lint_task_file` passed.
- QA Round 2: VERDICT: QA_PASSED (2026-12-28T06:22:33Z) — Round 1 findings V1-V4 verified closed across 210 passing tests.
- Code Review: PO_REVIEW_PENDING (2026-12-28T06:25:50Z) — technical approval granted with zero blockers and zero should-fix items.
- Manager Closure Approval: Approved for closure (2026-12-28T06:27:46Z) in Brain ACP Chat.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `9eb2edd9341fa9490b2c37a3b4480e2a9b005f21`
<!-- END_GIT_DIFF -->
