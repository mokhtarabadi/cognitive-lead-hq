# Task 533: Restore standalone cursor-agent PATH and Cursor ACP identity

**File:** `tasks/completed/533-restore-cursor-agent-path-and-acp.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-29T08:47:42Z
**Submitted:** 2026-12-29T08:17:25Z
**Estimate:** 2h
**Deadline:** 2026-12-29
**Started:** 2026-12-29T08:11:17Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Restore `~/.local/bin/cursor-agent` to the real Cursor CLI, make Cursor ACP fail closed when PATH resolves to Grok, and stop docs/plugin metadata from treating a Grok-shadowed `cursor-agent` as Cursor.

## Manager's Notes

- Manager ordered: task the Cursor-facing audit blocking fix and handle it.
- Live evidence: `~/.local/bin/cursor-agent` pointed at `/home/mohammad/.grok/bin/agent-host`. `cursor-agent --help` printed Grok Build TUI. The real Cursor CLI `2026.12.04-3564be9` remained under `~/.local/share/cursor-agent/` and listed all 8 MCP servers `ready`.
- `acp-cursor.service` child `cursor-agent acp` was running `/home/mohammad/.grok/downloads/agent-host-2.0.25-linux-x86_64`.
- Do not restart `acp-grok.service` or the current Grok Hands session.
- Restart `acp-cursor.service` after the PATH restore so the daemon picks up the real Cursor CLI.
- Leave planner archive blockers, stale graph rebuild, and the prompt-lint DECISIONS warning out of this task.

## Local TODOs

- [x] Add failing tests for Cursor CLI identity and Grok-shadowed `cursor-agent`
- [x] Restore `~/.local/bin/cursor-agent` to the installed Cursor CLI
- [x] Harden `scripts/acp-hands.sh` and `scripts/smoke_test_setup.py` to reject a Grok binary named `cursor-agent`
- [x] Update `docs/cursor.md`, `LLM.txt`, living folder docs, and Cursor plugin description
- [x] Restart `acp-cursor.service` and verify Cursor `--version`, `mcp list`, and ACP child identity
- [x] Record verification evidence and transition to QA
- [x] Add QA Rejection #2 regression tests for pre-exec realpath, empty/whitespace version, case-insensitive markers, and cursor) arm invocation
- [x] Harden wrapper and smoke identity checks, re-sync the installed wrapper, and restart only `acp-cursor.service`

## Acceptance Criteria

- [x] `~/.local/bin/cursor-agent --version` reports a Cursor CLI version, not Grok Build TUI
- [x] `~/.local/bin/cursor-agent mcp list` reports all 8 HQ MCP servers `ready`
- [x] After restart, `acp-cursor.service` child executable is the Cursor CLI, not a Grok `agent-host` binary
- [x] `scripts/acp-hands.sh serve cursor` fails closed when `cursor-agent` resolves to Grok
- [x] Smoke/setup tests cover the Grok-shadowed `cursor-agent` case
- [x] `docs/cursor.md` and `LLM.txt` warn that unified Grok installs must not overwrite `cursor-agent`
- [x] Cursor plugin description names 8 MCP servers and 27+1 skills

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q
- **Expected result:** Canonical full-suite closure gate `pytest tests/` passes with exit code 0
- **Actual result:** Closure full suite: 1050 passed, 176 warnings in 200.80s. Prior QA Rejection #2 GREEN scoped suite: rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py tests/test_zed_acp.py tests/test_cursor_zac_guard.py -q recorded 54 passed in 19.00s. RED run of the seven new tests failed 4 and passed 3 before the hardened guard landed (`test_check_host_clis_rejects_grok_symlink_without_executing_version`, `test_check_repo_configs_requires_cursor_identity_guard_invoked_in_cursor_arm`, `test_wrapper_serve_cursor_rejects_nonzero_empty_and_whitespace_version`, `test_wrapper_serve_cursor_rejects_uppercase_grok_unified_and_stderr_identity`). `bash -n scripts/acp-hands.sh` exited 0. `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`. Installed wrapper `~/.config/opencode/scripts/acp-hands.sh` matched the repo copy by `cmp -s` and `bash -n` exited 0. After restart, `acp-cursor.service` was active on MainPID 2305560 with child cmdline `/home/mohammad/.local/bin/cursor-agent .../versions/2026.12.04-3564be9/index.js acp`. Live `~/.local/bin/cursor-agent --version` printed `2026.12.04-3564be9` and realpath resolved to `/home/mohammad/.local/share/cursor-agent/versions/2026.12.04-3564be9/cursor-agent`. `mcp list` reported context, memory, lint, brain, web, telegram, planner, and browser `ready`. `acp-grok.service` stayed active on MainPID 1994710 before and after the Cursor restart. Stack-skill gate skip: repo root `/home/mohammad/cognitive-lead-hq`, markers scanned `build.gradle.kts`, `pyproject.toml`, `package.json`, `vite.config.*`, `nuxt.config.*`, `nest-cli.json`, `prisma/schema.prisma`; matched skills none; reason: HQ platform closure task with no application stack blueprint.
- **Exit code:** 0

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Restoring the PATH symlink or restarting `acp-cursor.service` can break Cursor Hands if the real CLI path is wrong. A Grok upgrade can overwrite the symlink again.
- **Rollback plan:** Relink `~/.local/bin/cursor-agent` to the previous target, restart `acp-cursor.service`, and revert the repo identity-guard changes.

---

## Execution Log & Reasoning

Assumption A1: `~/.local/share/cursor-agent/versions/2026.12.04-3564be9/cursor-agent` is the standalone Cursor CLI to restore, because that version directory is the only remaining Cursor install and `--version` prints `2026.12.04-3564be9`.
Assumption A2: Identity fails closed on a resolved `agent-host` or `/.grok/` path, or on `--version` text containing Grok or `[unified]`, because the live Grok shadow printed `grok 2.0.31 ... [unified]` while the Cursor CLI printed a date-hash version.
Assumption A3: Dry-run still identity-checks a present `cursor-agent`, because smoke wrappers use `CL_DRY_RUN=1` and a presence-only dry-run would hide the Grok shadow.
Assumption A4: systemd must load the updated wrapper from `~/.config/opencode/scripts/acp-hands.sh`, because `acp-cursor.service` ExecStart uses that installed copy rather than the repo checkout.

TDD: new tests failed first for missing fail-closed behavior, missing docs warning, missing smoke identity row, and stale plugin counts. Implementation added `_cl_require_standalone_cursor_cli` in `scripts/acp-hands.sh` and `_cursor_agent_identity` in `scripts/smoke_test_setup.py`. Restored the host symlink, copied the wrapper into the OpenCode scripts directory, and restarted only `acp-cursor.service`. Did not restart `acp-grok.service` or the current Grok Hands session.

Living docs: `scripts/README.md`, `scripts/DECISIONS.md` ADR-028, `docs/README.md`, `docs/DECISIONS.md` ADR-033, `docs/cursor.md`, `LLM.txt` §7.12, `tests/README.md`, `tests/DECISIONS.md` ADR-023, `harnesses/cognitive-lead-cursor/README.md`, Cursor `plugin.json`, and `CHANGELOG.md` Unreleased Fixed.

QA Rejection #2 hotfix: added four wrapper tests and three smoke tests, then hardened `_cl_require_standalone_cursor_cli` and `_cursor_agent_identity`. Assumption A5: resolved-path checks must run before `--version`, because a Grok symlink can print a Cursor-like version if executed. Assumption A6: identity matching is case-insensitive and includes stderr banners, because Grok can print `GROK`, `[UNIFIED]`, or a banner only on stderr. Assumption A7: `repo.acp_hands_cursor_identity` must see an uncommented call in the `cursor)` arm, because a defined-but-unused helper would not fail closed. RED failed 4 of 7 new tests for those gaps. GREEN recorded 54 passed. Copied the hardened wrapper to `~/.config/opencode/scripts/acp-hands.sh`, restarted only `acp-cursor.service`, and left `acp-grok.service` on MainPID 1994710. Living docs now name the pre-exec realpath check, closed-stdin stderr-plus-stdout capture, case-insensitive matching, and the expanded negative tests. Binding fallback skip recorded: no application stack skill. Did not create a new task, did not restart `acp-grok.service`, and did not commit.

QA verdict: `QA_PASSED` (54 passed in 19.00s after QA Rejection #2 hotfix resolved F1-F4).
Code Review verdict: `APPROVED` / `PO_REVIEW_PENDING` (0 blockers, 0 should-fix, 0 nits).
Manager closure approval: `Approved for closure` at `2026-12-29T08:41:06Z`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `23a86fa1e2bab53e368c1c65f4d2891b89ff6060`
<!-- END_GIT_DIFF -->
