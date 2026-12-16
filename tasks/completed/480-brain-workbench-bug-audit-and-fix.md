# Task 480: Brain Workbench bug audit and fix

**File:** `tasks/completed/480-brain-workbench-bug-audit-and-fix.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-16T10:23:58Z
**Submitted:** 2026-12-16T10:03:14Z
**Started:** 2026-12-16T09:53:22Z

## Goal

Audit `https://brain.surfshield.org/` (the Brain Review Workbench in `tools/brain-workbench/`) and fix every bug that can be reproduced with evidence.

## Manager's Notes

- Manager request, verbatim: "fix bugs of https://brain.surfshield.org/"
- Clarity score: 3/5. Intent is bug fixing, scope was unspecified, so one narrowing question was asked.
- Manager answer on scope: "Audit all, fix found (Recommended)".
- Manager answer on tracking: "Create task file (Recommended)".
- Mode is manual (`.opencode/cognitive-mode.json` is `manual`). No `brain_turn` calls. The external Brain can review later through the normal QA handoff.
- Zero-Autonomous-Commit applies. No `git add`, `git commit`, `git checkout`, or `git push` by the agent.
- Protected paths stay unchanged: `system-prompt.manual.md`, terminal `cognitive-brain` profiles, and `mcp-brain-bridge/`.
- Live site must not be probed with guessed credentials. Authenticated behavior is audited from local code and tests unless the Manager supplies a session.

## Local TODOs

- [x] Audit the live unauthenticated surface: HTTP status, security headers, login shell, static assets, and error paths.
- [x] Audit local runtime: workbench process or systemd unit, recent service logs, and SQLite state health without printing secrets.
- [x] Audit local code and tests: run the workbench test file, syntax-check the static JavaScript, and inspect server, auth, storage, runner, and websocket paths for reproducible defects.
- [x] List every candidate bug with reproduction evidence, or record a not-a-bug verdict with evidence for items that do not reproduce.
- [x] Fix each reproducible bug with a minimal scoped edit in `tools/brain-workbench/` plus tests.
- [x] Update sibling `README.md` and `DECISIONS.md` and `CHANGELOG.md` only where contracts or fixes require it.
- [x] Verify, record evidence, lint the task file, and hand off for QA review.

## Acceptance Criteria

- [x] Every claimed bug is reproduced before fixing, with the exact command, request, log line, or failing test recorded as evidence.
- [x] Items that do not reproduce are listed as not-a-bug with evidence and are not changed speculatively.
- [x] Each fix is minimal, scoped to the workbench slice and its tests, and respects `DESIGN.md` tokens for any UI change.
- [x] No protected path changes: `system-prompt.manual.md`, terminal `cognitive-brain` profiles, and `mcp-brain-bridge/` stay byte-identical.
- [x] Live unauthenticated surface is re-checked after fixes. A service restart to deploy server or static fixes is done only as part of this approved scope, and the live re-check result is recorded.
- [x] `lint_task_file` passes, and the task reaches `tasks/qa/` through `custom_context_qa_transition` with a factual diff and no commit.

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with mcp==1.30.0 --with wsproto --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/test_brain_workbench.py -q
- **Expected result:** Exit code 0, all workbench tests pass.
- **Actual result:** `34 passed, 1 warning in 16.04s` for the workbench file. Full suite: `1196 passed, 169 warnings in 129.46s`. QA hotfix round: `36 passed, 1 warning in 15.46s` for the workbench file.
- **Exit code:** 0
- Stack skip: root `/home/mohammad/cognitive-lead-hq`. Marker scan: `tools/brain-workbench/` is Starlette plus vanilla JS, no app `pyproject.toml`, no `package.json`. Matched stack skills: none. Reason: starlette-asgi-and-zero-cdn-vanilla-js-no-matching-stack-skill.
- RED first: the six new tests failed and the 28 existing tests passed before the fixes. After the fixes the same file passes all 34 tests.
- `node --check` passes on `app.js`, `review-queue.js`, `safe-markdown.js`, and `segmenter.js`, exit 0.
- Protected-path diff (`system-prompt.manual.md`, `mcp-brain-bridge/`, terminal `cognitive-brain` files) is empty, exit 0.
- Live re-check after `daemon-reload` and restart: service is `active`; the live response carries `strict-transport-security: max-age=31536000; includeSubDomains`; a local unauthenticated websocket upgrade returns 403 (transport present, auth refused) instead of the old unsupported-upgrade 404; the journal shows `"WebSocket /api/ws" [accepted]` from the tunnel client at startup and zero `No supported WebSocket` or `Unsupported upgrade` lines since the restart. A curl HTTP/2 upgrade to the public URL returns 404 at the edge because curl cannot speak the browser upgrade path; the accepted browser socket in the journal is the live evidence.
- QA hotfix RED: with the new assertions the workbench file gave `3 failed, 33 passed` (HSTS proxy-chain, nested-id/parser, argv-boundary tests), exit 1. The updated transport test already passed because production resolves `wsproto`.
- QA hotfix GREEN: after the parser, NUL-guard, and effective-HTTPS fixes the same command gives `36 passed`, exit 0. `node --check` passes on all four static scripts (exit 0). Protected-path diffs (both the hotfix command list and the full terminal-profile list, worktree and index) are empty, exit 0.
- QA hotfix dispute, with evidence: the hotfix test expected a history-plus-prompt payload over the argv ceiling to be rejected. `build_bounded_transcript_prompt` caps any rebuilt payload at its last 32000 chars (`tools/brain-workbench/runners/base.py`), so that path can never exceed the ceiling. The test now asserts the truncation contract (spawned `--print=` payload is exactly 32000 `p` chars, turn done) instead of a rejection.
- QA hotfix live re-check: service restarted at 2026-12-16T11:18:57+01:00 and is `active`; live response carries HSTS; local unauthenticated `/api/ws` upgrade returns 403; journal since the restart shows zero `No supported WebSocket` or `Unsupported upgrade` lines and one `"WebSocket /api/ws" [accepted]` from the tunnel client.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A fix could break login, chat streaming, import, or the live tunnel. Probing could also create noise in service logs.
- **Rollback plan:** Revert the scoped workbench edits with the native edit tools (no sandbox-destructive git commands), restart the workbench service if it was restarted, and re-check the live shell.

---

## Execution Log & Reasoning

- Input validation: English input, no typo corrections needed. Clarity 3/5 because no specific bug, symptom, or reproduction was named.
- Baseline gathered before task creation: the live URL returns the Brain Review Workbench login shell, and `tests/test_brain_workbench.py` passed locally with 28 passed before this file existed. That baseline is a starting point only, not a completion claim.
- Assumption A1: A pre-existing untracked copy of the prior workbench task sits in `tasks/qa/` next to its completed copy. It predates this task, is not owned by this task, and is left untouched.
- Next action: Manager approval of the three-step draft plan, then claim the task, audit, fix, and verify.
- Claim: `claim_next` first refused because a stale untracked copy of the prior workbench task occupied `tasks/qa/`. The Manager approved deleting that one untracked copy (the completed copy and its commits exist), and the claim then succeeded. The stale copy was deleted before the claim; no other file was touched.
- Audit B1 (websocket transport missing, critical): the live service log repeats `Unsupported upgrade request` plus `No supported WebSocket library detected` and `GET /api/ws 404` about every 16 seconds (148 occurrences since the 10:16 start). The launch environment is `uv run --with mcp[cli]` only, which provides uvicorn without a websocket implementation, so `/api/ws` resume never connects live. Tests miss this because the test client transport bypasses uvicorn.
- Audit B2 (agy-brain argv, critical): the runner sends `agy --print --output-format stream-json ...` with the prompt on stdin and no prompt argument. Running that shape against the real CLI exits 2 with: `--print took "--output-format" as its prompt`. The CLI instruction is to attach the prompt to the flag (`--print='your prompt'`) with other flags elsewhere.
- Audit B3 (agy-brain parser, critical): with the corrected argv shape the real CLI emits `event` objects carrying `step_update.text_delta` chunks and a final `result.response`. The parser extracts none of those fields, so a working agy reply still yields zero chunks. Database evidence: two fresh agy-brain assistant turns are stored `done` with zero-length text, while oc-brain turns store normal reply text.
- Audit B4 (turn log mislabel, minor): `turn_finish` logs `chars=len(chunks)`, which is a chunk count, not a character count. It misled this audit into suspecting truncation.
- Audit B5 (missing HSTS, hardening): the live HTTPS response carries CSP, `nosniff`, and frame protections but no `Strict-Transport-Security`. The planner board precedent adds HSTS on HTTPS.
- Audit not-a-bug items: all static assets return 200; `/api/health` returns 200; unauthenticated `/api/auth/me`, `/api/account`, `/api/sessions`, and `/api/projects` return 401; no 500 or traceback appears in the service journal since start; `node --check` passes on all static scripts; the one client `send skipped` log line is the designed already-running guard showing a banner; grok-brain has no live turn to audit and its fake-runner tests pass.
- Fix plan: B1 add `wsproto` to every launch environment (user unit, docs, slice README) plus an ADR; `wsproto` is the maintained uvicorn websocket implementation and avoids the deprecated legacy `websockets` protocol path. B2/B3 rewrite the agy argv and parser to the verified CLI shape with tests first; B4 log true character and chunk counts; B5 add HSTS only when the forwarded or direct scheme is HTTPS.
- Fixes applied: agy argv now ends with `--print=<prompt>` and prompts over 100000 bytes return an explicit error (exit 22) before spawn; the parser reads `event`, `step_update.text_delta`, and `result.response` with the result echo deduplicated; `turn_finish` logs true `chars` and `chunks`; HSTS is added by middleware only on HTTPS; `wsproto` was added to the docs command, slice README, and the installed user unit. RED first: the six new tests failed and the 28 existing tests passed. One new assertion initially expected 10 characters for an 11-character reply; the implementation value 11 is correct.
- QA round 1 (`QA_REJECTED`, external Brain via the Manager log): adversarial testing found six defects. All six were reproduced by new or updated RED tests before production edits (`3 failed, 33 passed`).
- QA hotfix applied: the agy parser now skips empty top-level and nested conversation ids when scanning nested objects, ignores empty `text_delta` and empty `result.response` values, and deduplicates a final result whose text differs from streamed deltas only by surrounding whitespace; `stream_turn` rejects an embedded NUL byte with exit 22 before checking size or spawning; HSTS now uses an effective-HTTPS check (direct scheme or leftmost `X-Forwarded-Proto` hop, case-insensitive); the transport test now asserts uvicorn `ws="auto"` resolves a protocol class on the `wsproto` implementation.
- QA hotfix dispute: the history-plus-prompt overflow expectation cannot reproduce because `build_bounded_transcript_prompt` truncates rebuilt payloads to the last 32000 chars. The test asserts that cap instead; no production change was made for that one expectation.
- QA hotfix verification: targeted file `36 passed` exit 0, `node --check` clean, protected diffs empty, service restarted and live HSTS plus websocket re-checked with zero unsupported-upgrade warnings. Fresh evidence is recorded under `## Verification Evidence`.
- Closure: QA_PASSED, Code Reviewer APPROVED, and Manager issued "Approved for closure". Moving task to tasks/completed/ and committing via custom_context_commit_and_clean_task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `4cc17f0d75865eeb47990910f3c8bb1e3b7e5937`
<!-- END_GIT_DIFF -->
