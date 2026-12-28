# Task 527: Fix relay double delivery and long turn keepalive

**File:** `tasks/completed/527-fix-relay-double-delivery-and-long-turn-keepalive.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-28T05:17:59Z
**Submitted:** 2026-12-28T05:04:15Z
**Started:** 2026-12-28T04:54:27Z
**Estimate:** 1.0h

## Goal

Eliminate live Brain ACP Chat Relay hangs and double-delivery by making Bearer `POST /api/sessions/{sid}/relay/export` default to inbox-only (`deliver_tmux=False`), making `/relay/export` idempotent per `(session_id, message_id)` without double-counting `auto_hotfix_rounds`, adding a 15-second periodic `GET /turns/{turn_id}` poll during continuous SSE streaming in `mcp-brain-bridge/relay_v2.py`, and wrapping the FastMCP `brain_turn` tool in an async keepalive heartbeat while keeping synchronous `server.brain_turn` intact.

## Manager's Notes

Approved relay blueprint. Bearer export must not paste a second Hands pointer while `brain_turn` is still waiting. Cookie export stays on tmux delivery. Repeat export of the same assistant message reuses the existing handoff. Long relay turns need a stream poll and an MCP keepalive so a silent wait cannot outlive the client idle window.

## Local TODOs

- [x] File and claim completed; inspect export, handoff store, relay wait, and FastMCP Context semantics
- [x] Add six RED-first regression tests and confirm they fail for the missing behavior
- [x] Make Bearer export inbox-only and idempotent per session and message
- [x] Add the 15-second streaming turn poll and async `brain_turn` keepalive
- [x] Run the targeted 85-test suite and sync living docs

## Acceptance Criteria

- [x] Bearer `POST /api/sessions/{sid}/relay/export` defaults `deliver_tmux=False`, writes the `0600` inbox handoff file, returns `delivery_mode="inbox"`, `tmux_delivered=False`, and performs zero tmux subprocess calls; non-boolean `deliver_tmux` returns HTTP `400`.
- [x] Cookie (browser UI) `POST /api/sessions/{sid}/relay/export` defaults `deliver_tmux=True` and delivers to tmux as before.
- [x] Repeat `POST /api/sessions/{sid}/relay/export` on the same `(session_id, message_id)` with an existing inbox file on disk reuses the existing `handoff_id` (`reused=True`), creates zero duplicate `hoff_*.xml` files, and does not double-increment `auto_hotfix_rounds`.
- [x] `RelayV2Client.export_handoff` sends `deliver_tmux=False`, and `RelayV2Client.wait_for_turn` re-polls `GET /turns/{turn_id}` every `SSE_STREAM_POLL_INTERVAL_S` (`15.0s`) even during continuous `chunk`/`thought` SSE frames without `ping` and invokes optional `on_progress`.
- [x] FastMCP exposes async `brain_turn` (with `ctx` hidden from client `inputSchema`) running `asyncio.to_thread` plus a 15-second fail-soft keepalive heartbeat that cleans up unconditionally in `finally:`, while synchronous `server.brain_turn` retains its exact signature and behavior.
- [x] All 6 new RED-first regression tests and the full targeted 85-test suite pass with exit code `0`, `py_compile` exits `0`, and living docs (`brain-viewer/{README,DECISIONS}.md`, `mcp-brain-bridge/{README,DECISIONS}.md`, `CHANGELOG.md`) are updated.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_relay_v2.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py
- **Expected result:** RED first on the six new tests, then GREEN with 85 passed and exit code 0
- **Actual result:** RED filter exited 1 with 6 failed and 28 deselected. Raw `--tb=short` rerun confirmed Bearer default `assert 'tmux' == 'inbox'`, cookie default `KeyError: 'reused'`, reuse minted a second handoff id, both wait tests raised `TypeError` for missing `on_progress`, and the registered tool `is_async` was False. After implementation, the first GREEN run exited 1 because the auto-loop test re-exported one hotfix message and expected a fourth `409`; that test now appends distinct hotfix messages. Final GREEN after living-doc updates: `85 passed, 1 warning in 26.08s`.
- **Exit code:** RED `1`; `py_compile` `0`; final GREEN `0`
- **QA Round 1 hotfix RED:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_relay_v2.py -k "sends_deliver_tmux_false or async_keepalive_preserves_sync"` exited `1`. Raw rerun failed `assert tool.description == bridge.brain_turn.__doc__` because the MCP tool advertised the wrapper docstring. The progress test passed once the wait invoked the fail-soft callback.
- **QA Round 1 hotfix compile:** `python3 -m py_compile mcp-brain-bridge/server.py tests/test_brain_relay_v2.py` exited `0`
- **QA Round 1 hotfix GREEN:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_relay_v2.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py` exited `0` with `85 passed, 1 warning in 21.00s`
- **RED command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py -k "bearer_defaults_inbox_only or cookie_defaults_to_tmux or reuses_existing_handoff or repolls_during_continuous_chunk or sends_deliver_tmux_false or async_keepalive_preserves_sync"`
- **Compile command:** `python3 -m py_compile brain-viewer/store.py brain-viewer/server.py mcp-brain-bridge/relay_v2.py mcp-brain-bridge/server.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py` exited `0`
- **Stack-skill skip:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `brain-viewer/pyproject.toml, mcp-brain-bridge/pyproject.toml`; matched stack skills list empty; reason phrase `Starlette and FastMCP Python services have no exact stack skill (neither python-fastapi nor flask-python applies)`. Gate used was the targeted `rtk test` suite plus `lint_task_file`.
- **Closure gate check:** `AGENTS.md` and `docs/conventions.md` name no mandatory full-suite closure test command. `docs/conventions.md` line 94 still requires PO closure approval. No suite command was invented.
- **Closure targeted suite:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_relay_v2.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_viewer.py` exited `0` with `85 passed, 1 warning in 22.26s`.
- **Closure stack-skill skip:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `brain-viewer/pyproject.toml, mcp-brain-bridge/pyproject.toml`; matched stack skills list empty; reason phrase `Closure-only turn on Starlette and FastMCP Python services with no matching stack skill`.
- **Closure approval grep:** `grep -n "Approved for closure"` returned 3 lines. Line 84 is the closure audit. Lines 120 and 137 are pre-existing matches inside the injected factual diff.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A Bearer inbox-only default could hide a delivery failure, or a reused handoff could skip a needed tmux paste when the caller explicitly asks for delivery.
- **Rollback plan:** Revert `brain-viewer/server.py`, `brain-viewer/store.py`, `mcp-brain-bridge/relay_v2.py`, `mcp-brain-bridge/server.py`, the new tests, and the living-doc updates. No database schema migration is required.

---

## Execution Log & Reasoning

- Step 1 already completed before this continuation: both backlog files were filed and linted on 2026-12-27. `schedule_tasks` left the recorded estimates unchanged. On 2026-12-28 quota was `0/10`, and `claim_next` moved this task to `tasks/in-progress/`. The File header still pointed at backlog, so only that header was corrected. The follow-up dedup task stayed in `tasks/backlog/` and was not claimed.
- Step 2 confirmed live contracts before the remaining edits. `get_turn` returns `(data, err)` and the terminal status lives at `data["turn"]["status"]`. Live terminal values are `done`, `cancelled`, and `error`. `InboxFileDelivery.deliver` replaces an existing inbox file. `SafeTmuxPointerDelivery` skips tmux when `hands_target.driver` is not `tmux`. Synchronous `brain_turn` returns `dict[str, Any]`.
- FastMCP inspection on 2026-12-28 exited 0. `Context.report_progress(progress, total=None, message=None)` returns immediately when `progressToken` is absent. `Context.info(message, **extra)` calls `log("info", message, **extra)`, and `log` emits `send_log_message`. The keepalive helper therefore uses `ctx.info` when no progress token is present.
- Assumption A1: the approved wait case that says `completed` means the live terminal status `done`.
- Assumption A2: XML samples that return `str` or read a flat `status` field were adapted to the live dict return and `get_turn` tuple.
- Assumption A3: idempotent reuse means repeating one hotfix message no longer increments `auto_hotfix_rounds`. The existing auto-loop test now appends a distinct hotfix message for each counted export and still asserts the fourth fresh export returns `409`.
- `brain-viewer/store.py` added `find_relay_handoff_for_message`, using the same lock and `dict(row)` conversion as `get_relay_handoff`.
- `brain-viewer/server.py` `export_relay` validates optional boolean `deliver_tmux`, defaults Bearer callers to inbox-only, runs provenance before reuse, and reuses the newest non-failed handoff when its inbox file still exists. Fresh responses include `reused: false`. Inbox-only fresh delivery passes `hands_target={"driver":"inbox"}`.
- `mcp-brain-bridge/relay_v2.py` added `SSE_STREAM_POLL_INTERVAL_S = 15.0`, posts `deliver_tmux=False`, re-polls during continuous non-terminal SSE frames, and treats `on_progress` as fail-soft. `run_relay_turn` forwards that callback into `wait_for_turn`.
- `mcp-brain-bridge/server.py` keeps undecorated synchronous `brain_turn`, moves the body to `_brain_turn_impl`, and registers async `_brain_turn_mcp` as tool `brain_turn`. The wrapper runs the turn in `asyncio.to_thread`, emits a 15-second keepalive, and cancels that task in `finally`. `ctx` is keyword-only and absent from the tool schema.
- Living docs: `brain-viewer` ADR-027 and `mcp-brain-bridge` ADR-024. CHANGELOG Unreleased `### Fixed` received one Parse-Then-Append entry. `.opencode/cognitive-mode.json` was left unstaged.
- QA Round 1 Hotfix: V1 was a dead-code oracle. The export/progress test now keeps the first turn poll `running`, yields one `ping`, and asserts the failing `on_progress` callback ran at least once. V2 restored the public `brain_turn` docstring on the FastMCP tool via `description=brain_turn.__doc__`. V3 changed the keepalive fallback guard from `hasattr(ctx, "log")` to `hasattr(ctx, "info")`, and the keepalive test now covers `meta=None` info calls, a present `progressToken` progress calls, and an info-only context with no `log` method. No living-doc change was required because these fixes restore the already documented contracts.
- QA Round 2: `brain_turn` recovered from `tasks/.sessions/3e3b5aaa-8c66-47f2-ae79-94bdba4b5bc0_2baf907e/brain_outputs/turn_324b39c213bf_1f31509bbb6a45ada575151176457310.json` returned `VERDICT: QA_PASSED`. Round 1 findings V1, V2, and V3 were verified closed. Ack of `hoff_042c07a717b3` was `ack_ok` with diff hash `b068de48520654c23e47cbde39fae528`. Relay protocol chains Code Reviewer next.
- Closure audit: QA Round 2: VERDICT: QA_PASSED (findings V1, V2, V3 verified closed). Code Review: PO_REVIEW_PENDING (zero [BLOCKER] or [SHOULD FIX] findings; technical approval granted). Manager Closure Approval: "Approved for closure" received in Brain ACP Chat at 2026-12-28T05:15:57Z (2026-12-28T06:15:57+01:00).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `945fcbd4d8e5a6e8e1c0fbd400a591fe698c8eae`
<!-- END_GIT_DIFF -->
