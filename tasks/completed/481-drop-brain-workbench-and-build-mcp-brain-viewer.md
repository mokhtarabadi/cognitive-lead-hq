# Task 481: Drop Brain Workbench and build mcp-brain-viewer

**File:** `tasks/completed/481-drop-brain-workbench-and-build-mcp-brain-viewer.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-16T12:46:42Z
**Submitted:** 2026-12-16T11:59:09Z
**Started:** 2026-12-16T11:42:04Z
**Estimate:** 8h
**Deadline:** 2026-12-20

## Goal

Remove the Brain Review Workbench (Tasks 478-480) locally and globally, then ship `mcp-brain-viewer`: a single-process loopback Streamable HTTP MCP server on `127.0.0.1:8110/mcp` plus a bare live web viewer, wired so every terminal `*-brain` agent can render output only through `brain-viewer`.

## Manager's Notes

- Approved plan: external Brain implementation XML (Option O1) delivered in the Manager tmux capture and pasted to the Hands for execution.
- Decisions: D1 reuse port 8110; D2 reuse `planner-users.json`; D3 wire `agy-brain`, `grok-brain`, `oc-brain`, plus `gemini-brain` and `claude-brain` where MCP isolation verifies cleanly (skip cleanly with documented limitation otherwise).
- Mode is manual (`.opencode/cognitive-mode.json`). No `brain_turn` calls.
- Zero-Autonomous-Commit applies. No `git add`, `git commit`, `git checkout`, or `git push` by the agent.
- Protected paths stay byte-identical: `system-prompt.manual.md`, `system-prompt.md`, `mcp-brain-bridge/`, `services/mcp-brain.service`, `tools/prompt-composer/`, completed task files 478/479/480.
- Host teardown (Step 4) and viewer deploy (Step 12) are explicitly authorized for the exact named workbench/viewer paths only.

## Brainstorming Selection Reference

- Selected: **O1** — Task479-style SSE + `Last-Event-ID` catch-up + poll fallback; T2 single-process singleton reusing `127.0.0.1:8110` with loopback-only `/mcp`; T3 unified `render_output` one-shot + chunked append + `viewer_status`; T4 verified per-harness MCP isolation.
- Rejected: **O2** dual-daemon IPC (two processes, split auth/state); **O3** keeping workbench debt (runner spawning and UI profiles stay).

## Local TODOs

### Phase 1: Drop Tasks 478-480 (Local + Global Teardown)

- [x] Step 2: Salvage vetted helpers into `mcp-brain-viewer/` (clock.py, auth.py + `is_user_active`, static/safe-markdown.js, static/segmenter.js).
- [x] Step 3: Delete workbench-only files and surgical hooks; Phase 1 gate green.
- [x] Step 4: Global host teardown of exact workbench paths; verify unit and state gone.

### Phase 2: Build mcp-brain-viewer Singleton Server and Bare Live Web Viewer

- [x] Step 5: RED tests `tests/test_brain_viewer.py` written first and confirmed failing.
- [x] Step 6: Implement `store.py` and `hub.py`.
- [x] Step 7: Implement `server.py` (FastMCP tools, guarded `/mcp`, auth, SSE catch-up).
- [x] Step 8: Build static viewer UI (index.html, viewer.css, viewer.js).
- [x] Step 9: Docs, systemd unit, Phase 2 GREEN gate.

### Phase 3: Wire brain-viewer-Only MCP Access and OpenUI Prompt Contract into *-brain Harnesses

- [x] Step 10: Verify exact per-harness MCP isolation syntax from repo files.
- [x] Step 11: Add `BRAIN_VIEWER_OUTPUT_CONTRACT`, wire brain-viewer-only profiles, regenerate harnesses, isolation tests.
- [x] Step 12: Deploy `mcp-brain-viewer.service`, sync global `*-brain` profiles, live smoke tests recorded.

## Acceptance Criteria

- [x] No workbench artifacts remain in repo (`tools/brain-workbench/`, `docs/brain-workbench.md`, `tests/test_brain_workbench.py`, generated `cognitive-brain-ui` / `brain-ui-profile` files gone) or on host (user unit disabled and removed, state directory removed, global UI agent files removed).
- [x] `mcp-brain-viewer` serves loopback `/mcp` tools `render_output` and `viewer_status`; any proxy-forwarding header or non-loopback peer gets `403`.
- [x] Viewer web UI authenticates against `planner-users.json`, streams via SSE with `Last-Event-ID` catch-up plus poll fallback, and renders Markdown/OpenUI/Mermaid/XML cards XSS-safely with zero CDN and zero inline script/handlers.
- [x] Every wired `*-brain` profile allows ONLY `brain-viewer` MCP tools, keeps filesystem/bash/other MCP tools disabled, and carries the `<brain_viewer_output_contract>` + OpenUI skill body; `system-prompt.md` and `system-prompt.manual.md` stay byte-identical with zero contract markers.
- [x] Protected paths stay byte-identical (empty diff): both system prompts, `mcp-brain-bridge/`, `services/mcp-brain.service`, `tools/prompt-composer/`, completed task files 478/479/480.
- [x] Live service is active on `127.0.0.1:8110`; public `/` serves the viewer login shell with HSTS and strict CSP; public `/mcp` returns 403; local `/api/health` returns 200 and unauthenticated `/api/messages` returns 401.
- [x] `lint_task_file` passes and the task reaches `tasks/qa/` through `custom_context_qa_transition` with a factual diff and no commit.

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with mcp==1.30.0 --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/test_brain_viewer.py tests/test_prompt_sync.py tests/test_brain_bridge.py -q
- **Expected result:** Exit code 0, all tests pass. Full suite, assembler/builder checks, `node --check`, protected-path diff, and live smoke results are recorded in the Execution Log during execution.
- **Actual result:** Targeted suite `457 passed, 1 warning in 23.37s` (viewer + prompt-sync + bridge); harness-agents-inclusive run `468 passed`; Phase 2 viewer file `19 passed`. Full suite `1184 passed, 169 warnings in 126.20s`. Assembler `--check` (automatic and manual), builder `--check` (`238 generated files, 8 harnesses`), and `agy plugin validate --strict` all exit 0. `node --check` passes on viewer.js, safe-markdown.js, segmenter.js. Protected-path diff is empty. Phase 1 gate earlier: builder `--check` (236 files), agy validate, targeted `435 passed`.
- **Exit code:** 0
- QA Round 1 RED: `timeout 40 rtk test uv run ... pytest` on the new tests exited 124 because `test_sse_emits_named_ping_and_closes_on_revocation` waited on SSE comments. The raw rerun without the ping test exited 1: websocket `/api/ws` returned HTTP 403, `viewer.js` lacked `addEventListener("ping"`, and generated prompts still contained `<harness-name>`.
- QA Round 1 GREEN: `rtk test uv run --with pytest --with mcp==1.30.0 --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py tests/test_prompt_sync.py tests/test_brain_bridge.py -q` exited 0 (`471 passed, 1 warning in 33.59s`). Full suite `rtk test uv run --with pytest --with mcp==1.30.0 --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/ -q` exited 0 (`1187 passed, 169 warnings in 133.91s`). `assemble_system_prompt.py --check` automatic and manual, `build_antigravity_plugin.py --check` (238 files), `agy plugin validate --strict`, and three `node --check` calls exited 0. Protected-path `git diff --name-only` was empty. After restart, `systemctl --user is-active mcp-brain-viewer.service` is `active`. `curl -sSI https://brain.surfshield.org/` is HTTP/2 200 with HSTS and strict CSP. Public `POST /mcp` is 403. `curl -sS http://127.0.0.1:8110/api/health` is `{"ok":true}`.
- Live smokes: `curl -sSI https://brain.surfshield.org/` -> HTTP/2 200 with HSTS, strict CSP, `X-Frame-Options: DENY`; body contains `login-view` and zero `workbench` markers. `POST https://brain.surfshield.org/mcp` -> 403. Local MCP initialize -> 200 with session id, `notifications/initialized` -> 202, `tools/call viewer_status` -> formats `[markdown, openui, mermaid, xml]`. `GET http://127.0.0.1:8110/api/health` -> `{"ok":true}`; unauthenticated `/api/messages` -> 401. Service `mcp-brain-viewer.service` is active; `mcp-brain.service` and `mcp-planner.service` stayed active throughout.
- Stack skip: root `/home/mohammad/cognitive-lead-hq`. Marker scan: `mcp-brain-viewer/` is Starlette + FastMCP + zero-CDN vanilla JS, no app `pyproject.toml`, no `package.json`. Matched stack skills: none. Reason: starlette-fastmcp-and-zero-cdn-vanilla-js-no-matching-stack-skill.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Deleting the workbench removes the live UI until the viewer deploys on the same port; harness rewiring could break a `*-brain` launcher if a profile schema guess is wrong. Mitigation: Step 10 verifies exact syntax from repo files before any edit, and the contract keeps a terminal-print fallback when the viewer is unreachable.
- **Rollback plan:** Restore deleted workbench files from git history with native edits/checkout-free restore via the Manager, reinstall `brain-workbench.service`, and restart it. Viewer service rollback is disabling `mcp-brain-viewer.service` and removing its unit/state paths.

---

## Execution Log & Reasoning

- Autopilot locked for the QA saga. Cognitive mode stays manual. Brain turns go through the `agy-brain` command line on conversation `7c38d2dd-656b-4301-8aa2-7248438f9710`. Closure still needs the exact approval phrase.
- QA Round 2 verdict is `QA_PASSED`. Code Reviewer verdict is `PO_REVIEW_PENDING`. Manager accept quote: "Approved for closure, paste it to brain get xml".
- Closure: QA_PASSED (Round 2), Code Reviewer APPROVED (PO_REVIEW_PENDING), and Manager issued "Approved for closure". Moving task to tasks/completed/ and committing via custom_context_commit_and_clean_task.
- QA Round 1 verdict was `QA_REJECTED` (F1-F6 reproduced). RED: the new ping stream hung until timeout 124, and `test_mcp_guard_closes_stray_websocket_cleanly`, `test_static_shell_contract`, `test_wired_brain_profiles_carry_contract_and_viewer_only` failed before the production edit. The exact-limit assertion was moved onto its own store so it does not displace the existing oversize-append oracle. GREEN follows in Verification Evidence.
- Fix: named `event: ping` on connect and heartbeat, session re-check before replay, heartbeat, and live push, WebSocket close 1008, viewer timer cleanup plus `window.renderOpenUIHtml` fallback, concrete `source` names, and `brain-viewer.md` formatter exclusions. ADR-002 records the SSE contract.
- Validation: manual mode confirmed; XML instructions cross-checked against `AGENTS.md` guardrails (native edits, ZAC, living folder docs, protected prompt/bridge paths). No rule violation found. Host teardown/deploy steps are explicitly authorized by the Manager for exact named paths only.
- Next action: schedule and claim via Planner, then Phase 1.
- Phase 1: salvaged clock/auth/safe-markdown/segmenter into `mcp-brain-viewer/` (diffs limited to sibling headers, JS `BrainViewer*` exports, and `UserStore.is_user_active`); removed builder UI generation (`WORKBENCH_OPENUI_CONTRACT`, `_workbench_prompt_body`, UI frontmatters/configs, stale root), deleted `tools/brain-workbench/`, `docs/brain-workbench.md`, `tests/test_brain_workbench.py`, and all generated `cognitive-brain-ui`/`brain-ui-profile` files; cleaned `.prettierignore` + `format-guard.sh` symmetrically and scripts/README, scripts/DECISIONS (ADR-012/013 removed), root README roadmap item. Host teardown ran the exact authorized commands: workbench unit disabled and removed, `~/.local/state/brain-workbench` deleted, global Grok/Gemini UI agent files deleted; kept `mcp-brain`/`mcp-planner` units verified active.
- Phase 2: RED first (`17 failed, 2 passed` — the two passes were the already-ported Node renderer tests). Implemented store (WAL ring, monotonic seq, 512 KiB ceiling, append preserves `created_seq`), hub (bounded queues), and server (FastMCP `render_output`/`viewer_status` behind the loopback+proxy-header guard mounted planner-style at root, PBKDF2 login with rate limit and immediate revocation, SSE subscribe-before-replay with `Last-Event-ID`, pure-ASGI security headers with effective-HTTPS HSTS). Static viewer: zero-inline shell, `--gd-*` tokens, 35s zombie watchdog, capped backoff, dual-error poll fallback, `online`/`visibilitychange` reconnect. Six first-run failures were diagnosed and fixed (planner-style mount after a prefix-strip 404, one-run session-manager lifespan across test clients, literal append oracle, cookie `SameSite` casing).
- Phase 3: verified syntax from repo files before editing (OpenCode remote MCP shape per `docs/services.md`, Grok `<server>__<tool>` naming per `docs/grok.md`, Gemini `httpUrl`/`trust` per extension manifest, agy `tools` built-ins-only per `docs/antigravity.md`). Added `BRAIN_VIEWER_OUTPUT_CONTRACT` + `_brain_viewer_prompt_body()` to the builder (manual + contract + OpenUI skill, MODE/MiniJinja/Gemini-token validated); wired oc (remote MCP config + deny-all with `brain_viewer_*` allows), agy (`mcpServers` list-of-objects `brain-viewer` entry — shape proven by `agy plugin validate --strict` after two validator-driven corrections — plus plugin `mcp_config.json` entry), grok (`[mcp_servers.brain-viewer]` in template, `brain-viewer__*` tools allowlist, global registration via `grok mcp add -t http` exit 0), gemini (`mcpServers` httpUrl + `tools.core: []` + `tools.mcp` allowlist, `prompts/brain-viewer.md` generation, `gemini-brain()` pointed at it), claude (`--allowedTools "mcp__brain-viewer__*"` + strict http MCP config in `launch-brain.sh`, `prompts/brain-viewer.md` generation). Limitation recorded: the `claude` binary is absent on this host, so claude-brain flag isolation is config-verified only (mirrors the previous launcher flag family) and not live-probed. Regenerated 238 files; updated `tests/test_brain_harness_agents.py` intentional-change assertions (viewer bodies, dialect fields, claude flags) and added contract/no-UI-file isolation tests.
- Deploy: installed `mcp-brain-viewer.service` (enabled, active), synced global `~/.config/opencode-brain` profile files, `~/.grok/agents/cognitive-brain.md`, and the agy global plugin copies; the Gemini extension path is a symlink to the regenerated repo harness. Live smokes recorded under Verification Evidence.
- Assumption A1: `mcp_config.json` in the agy harness is hand-maintained (the builder does not generate it), so the brain-viewer entry was edited directly there and in the global plugin copy.
- Assumption A2: Grok `tools` allowlist entries use the documented `<server>__<tool>` names (`brain-viewer__render_output`, `brain-viewer__viewer_status`); global registration succeeded via `grok mcp add`, but no interactive grok-brain model probe was run.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `70ad6bc999efffd7738d3804b8cc6fc057df08e3`
<!-- END_GIT_DIFF -->
