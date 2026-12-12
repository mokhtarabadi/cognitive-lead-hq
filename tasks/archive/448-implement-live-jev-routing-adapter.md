# Task 448: Implement live JEV routing adapter for Brain Bridge

**File:** `tasks/completed/448-implement-live-jev-routing-adapter.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-04T06:55:40Z
**Submitted:** 2026-12-04T06:03:11Z
**Started:** 2026-12-03T21:24:48Z

## Goal

Wire a real, live JEV routing path into the Brain Bridge through the OpenRouter Decisions API, opt-in and default-off, with the pure deterministic resolver as the authoritative fallback.

## Manager's Notes

- Manager order: `we need real jev`, then plan choice `Wire live OpenRouter now`.
- Input corrections: none. Clarity score 4.
- Assumption A1: live wiring means `brain_turn` may use a JEV-selected model when the flag is on.
- Assumption A2: default-off keeps current wire bytes unchanged; a Manager restart is required to load the change.
- Assumption A3: the OpenRouter key is Manager-held, requested only through `openchamber_secret`, never committed.
- Assumption A4: the request sends only stage, tier, and candidate model names, never prompt text or diffs.
- Brainstorm: not required — single-domain change inside one MCP server.

## Local TODOs

- [x] Get Brain plan and Manager approval.
- [x] Confirm the live JEV call shape against fresh OpenRouter docs.
- [x] Implement the live adapter with strict timeout and fallback.
- [x] Add offline tests with a fake transport.
- [x] Update slice docs, ADR, and CHANGELOG.
- [x] Verify with the RTK-prefixed suite and lint.

## Acceptance Criteria

- [x] Live adapter is opt-in and defaults off.
- [x] Any provider error, timeout, or low confidence falls back to the deterministic model.
- [x] No approval, ZAC, or permission logic is touched.
- [x] No secret is read from chat or committed.
- [x] Offline tests cover success, failure, timeout, and fallback.
- [x] Request payload carries no prompt text, diff, or secret.
- [x] Live OpenRouter test is documented as a Manager-run secret-card step.

## Verification Evidence

- **Test command:** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_jev_live.py tests/test_jev_adapter.py tests/test_brain_bridge.py -q`
- **Expected result:** live JEV tests, shadow tests, and existing routing tests pass; exit code 0.
- **Actual result:** `372 passed in 4.35s` (after QA and review hardening: NaN, out-of-range, non-dict, empty-pool, short timeout, and transport-build failure pinned).
- **Exit code:** `0`.
- **RED evidence:** first `uv run --with pytest python -m pytest tests/test_jev_live.py -q` → `12 failed` (module absent), exit `1`.
- **Safety greps:** no `OPENROUTER_API_KEY`/`BRAIN_API_KEY`/`litellm`/`requests` literal in `mcp-brain-bridge/jev_live.py`; no `resolve_routed_model` coupling in the adapter.
- **Live test:** Manager-run step via `openchamber_secret`, not yet executed.

### Live OpenRouter probe (2026-12-04)

- **Command:** `openchamber_secret` `secret.run` with `python3 -c` calling `POST https://openrouter.ai/api/alpha/decisions`.
- **Result:** `HTTP 200`, `SERVED_MODEL typesafe/jev-1.14-20261014`, `CHOICE muse-spark-1.3-contributor`, `CONFIDENCE 0.52`, `PROBABILITIES {"muse-spark-1.3-contributor": 0.76, "gpt-6-luna": 0.24}`, `COST 1.6296e-05`.
- **Exit code:** `0`.
- **Finding F1:** identical criteria text returned `CONFIDENCE 0`, so per-candidate descriptions were added and pinned by `test_distinct_descriptions_reach_the_criteria`.
- **Finding F2:** the observed `0.52` is below the default `0.6` floor, so this sample falls back; operators tune `BRAIN_JEV_MIN_CONFIDENCE` on real turns.
- **Secret handling:** key supplied only through the private card, never printed, never written to the repository.

### QA hardening round

- QA_PASSED with low-risk gaps F7-F9. Closed F7 and F8 by rejecting NaN and out-of-range confidence and pinning non-dict decisions plus the empty candidate pool.
- **Command:** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_jev_live.py tests/test_jev_adapter.py tests/test_brain_bridge.py -q`
- **Result:** `369 passed in 2.79s`, exit `0`.

### Review hardening round

- PO_REVIEW_PENDING with low issues Q1 and Q2. Closed both: routing timeout is now short and independent (`BRAIN_JEV_TIMEOUT`, default 20s) and a transport-build failure returns the deterministic model.
- **Command:** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_jev_live.py tests/test_jev_adapter.py tests/test_brain_bridge.py -q`
- **Result:** `372 passed in 4.35s`, exit `0`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** live routing could add latency, cost, cache loss, or an unsafe model switch.
- **Mitigation:** opt-in flag, strict timeout, single attempt, deterministic fallback, no permission changes.
- **Rollback plan:** unset the flag and delete the adapter plus its tests; the pure resolver path is unchanged.

---

## Execution Log & Reasoning

Manager approval quote (verbatim): "approved for closure". The file was in `tasks/qa/` with `PO_REVIEW_PENDING` recorded at approval time.

_(The Hands: Manually log your technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `344191adb98fbef124311a6b09da4df227567616`
<!-- END_GIT_DIFF -->