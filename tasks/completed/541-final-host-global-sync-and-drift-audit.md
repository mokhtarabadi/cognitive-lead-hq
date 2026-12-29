# Task 541: Final Host Global Sync and Drift Audit

**File:** `tasks/completed/541-final-host-global-sync-and-drift-audit.md`
**Source:** manager
**Type:** chore
**Status:** closed
**Finished:** 2026-12-29T14:42:10Z
**Submitted:** 2026-12-29T14:35:34Z
**Started:** 2026-12-29T14:33:11Z
**Estimate:** 1h
**Deadline:** 2027-01-01
**Depends on:** [540]

## Goal

Execute final `LLM.txt` Path B host global sync and full drift audit after Tasks 538–540 complete, retiring `mcp-brain.service` cleanly, syncing all 7 MCPs/scripts/prompts/8 harnesses, and verifying zero repo-vs-host drift.

## Manager's Notes

- Explicit T2 host approval is required before mutating live host configs or systemd units.
- Back up live user configs at mode `0600` before editing; print zero secret values.
- Keep ZAC deny/ask rules and hooks intact across all harnesses.
- Never restart session-hosting `brain-viewer.service` mid-turn (Manager restarts manually post-closure).

## Local TODOs

- [x] Confirm explicit Manager T2 approval before host sync
- [x] Back up live user configs at `0600`
- [x] Retire `mcp-brain.service` cleanly and sync all 7 MCPs, scripts, prompts, and 8 harnesses
- [x] Run full drift audit (`smoke_test_setup.py --json`, `check_docs_sync.py`, `build_antigravity_plugin.py --check`)

## Acceptance Criteria

- [x] `mcp-brain.service` is stopped, disabled, and removed cleanly from active host configuration.
- [x] All 7 MCP servers, scripts, prompts, and 8 harness global installs match repository sources with zero drift.
- [x] ZAC rules/hooks stay enforced across all harnesses and zero secrets are printed.
- [x] `brain-viewer.service` is not restarted mid-turn; Manager receives manual restart note if needed.
- [x] `smoke_test_setup.py --json`, `check_docs_sync.py`, and `build_antigravity_plugin.py --check` exit 0.

## Verification Evidence

- **Backup directory (`0700`):** `/home/mohammad/.local/state/cognitive-lead-backups/task-541-20261229T143316Z` (6 target files backed up at mode `0600`: `claude-brain-launch-brain.sh`, `opencode-brain-agents-cognitive-brain.md`, `opencode-brain-dot-opencode-cognitive-brain.md`, `opencode-shell-strategy.md`, `orphan-web-shell-proxy.py`, `orphan-web-shell-reconnect.js`).
- **Sync & orphan removal (`H1`–`H5`):** `diff -q` exit `0` for `opencode-shell-strategy.md`, both `cognitive-brain.md` copies under `~/.config/opencode-brain/`, and `launch-brain.sh` (`-x` verified); stale orphan copies `~/.config/opencode/scripts/web-shell-proxy.py` and `web-shell-reconnect.js` removed (`test ! -e` exit `0`).
- **Restarted non-session systemd units (all `active`, `NRestarts=0`):** `zen-bridge.service` (`MainPID=3072931`), `mcp-lint.service` (`MainPID=3072984`), `mcp-context.service` (`MainPID=3072977`), `mcp-memory.service` (`MainPID=3072981`), `mcp-planner.service` (`MainPID=3072979`), `mcp-browser.service` (`MainPID=3072941`), `mcp-telegram.service` (`MainPID=3072993`).
- **Protected session-hosting daemons (untouched; exact pre-restart `MainPID` and `NRestarts=0` preserved):** `brain-viewer.service` (`MainPID=2963355`), `web-shell.service` (`MainPID=1290`), `code-server.service` (`MainPID=1269`), `acp-agy.service` (`MainPID=2899201`), `acp-opencode.service` (`MainPID=2899202`), `acp-grok.service` (`MainPID=2899334`), `acp-gemini.service` (`MainPID=2899698`), `acp-cursor.service` (`MainPID=2899258`).
- **U8 drift, retired-artifact absence, skill/agent counts, and health endpoints:** `U8_AUDIT_PASS` (`27` OpenCode skills, `2` OpenCode agents, `28` Cursor skills, `28` Grok skills; all 9 retired/orphan paths absent; `8081=200`, `8108=200`, `8110=200`), exit `0`.
- **Host ZAC boolean checks (zero secrets printed):** `agy` (`browser_deny=True`, `browser_allow=True`), `cursor` (`browser_allow=True`, `browser_deny=True`), `grok` (`cursor_hooks_false=True`, `cursor_entries_false=True`, `browser_deny=True`, `memory_ask=True`, `stale_brain_viewer=False`).
- **Test command:** `rtk test python3 scripts/smoke_test_setup.py --json`
- **Expected result:** Zero failures and zero repo-vs-host drift across all 7 MCPs, harnesses, scripts, and prompts.
- **Actual result:** `ok: True`, `results: len=94 ok=94 fail=0` (`SMOKE_JSON_EXIT=0`).
- **Exit code:** `0`
- **Repo sync checks:** `python3 scripts/check_docs_sync.py` -> `docs-sync: OK` (exit `0`); `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)` (exit `0`); `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> `check: system-prompt.md is current` (exit `0`).
- **Targeted pytest suite:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_prompt_sync.py tests/test_zed_acp.py tests/test_setup_smoke.py -q` -> `129 passed in 15.12s`, exit `0`.
- **Strict Tooling Gate skip record:** repo root `/home/mohammad/cognitive-lead-hq`, marker scan list `pyproject.toml, package.json`, matched stack skills empty, reason phrase T2 host operational sync and Markdown memory/changelog chore with no application code changes.
- **Step 8 Closure full-suite test gate & sync checks (all exit `0`):**
  - `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` -> `905 passed, 176 warnings in 154.50s (0:02:34)`, exit `0`.
  - `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`, exit `0`.
  - `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)`, exit `0`.
  - `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> `check: system-prompt.md is current`, exit `0`.
  - `rtk test python3 scripts/smoke_test_setup.py --json` -> `ok=True total=94 passed=94 failed=0`, exit `0`.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Global sync overwrites live user settings, credentials, or breaks an active CLI/daemon session.
- **Rollback plan:** Restore modified host configs from the `0600` backups created before sync and re-enable any disabled unit if needed.

---

## Execution Log & Reasoning

- **Brainstorm:** not required — Task 541 follows the canonical `LLM.txt` Path B runbook with deterministic SHA-256 drift evidence (4 drifted host files, 2 orphan copies, 1 stale memory shard) and explicit T2 session-daemon exclusions.
- **Authorization:** Selected path `Option O1` under explicit Manager T2 `"Approved"` granted at `2026-12-29T14:31:47Z` (`2026-12-29T15:31:47+01:00`).
- **Pre-sync baseline:** `mcp-brain.service` already retired (`LoadState=not-found`), 16 retired paths already absent, all 15 systemd unit files and 7 MCP server dirs already byte-identical to repo `HEAD` (`3836e26`).
- **Actions executed:**
  1. Scheduled/claimed Task 541 via Planner MCP (`claim_next`).
  2. Created mode `0700` backup dir `/home/mohammad/.local/state/cognitive-lead-backups/task-541-20261229T143316Z` with mode `0600` backups of all 6 target host files.
  3. Synced `H1`–`H4` (`~/.config/opencode/opencode-shell-strategy.md`, both `~/.config/opencode-brain/` `cognitive-brain.md` copies, and executable `~/.config/claude-brain/scripts/launch-brain.sh`) and removed `H5` stale orphan copies (`~/.config/opencode/scripts/web-shell-proxy.py` and `web-shell-reconnect.js`).
  4. Updated `.opencode/memory/workflows/global-install-upgrade.md` (`R1`) to `7` MCPs (`8101`-`8103`, `8106`-`8109`), `15` systemd units, removed stale `mcp-brain.service` / `brain_turn` instructions (retaining the explicit "keep absent" note for retired artifacts), ran `rebuild_memory_index` (`28 memories indexed`; `index.md` unchanged), and updated `CHANGELOG.md` via Parse-Then-Append.
  5. Reloaded systemd user daemon and restarted ONLY the 7 non-session units (`zen-bridge`, `mcp-lint`, `mcp-context`, `mcp-memory`, `mcp-planner`, `mcp-browser`, `mcp-telegram`) to `active` / `NRestarts=0`. Verified all 8 protected session daemons kept their exact pre-restart `MainPID` and `NRestarts=0`.
  6. Verified `U8` drift/health checks, `smoke_test_setup.py --json` (`94/94`), `check_docs_sync.py`, `build_antigravity_plugin.py --check`, `assemble_system_prompt.py --check`, and targeted pytest (`129 passed in 15.12s`).
- **Manual Manager note:** `brain-viewer.service` (`MainPID=2963355`) was intentionally not restarted mid-turn. After closure, the Manager may run `systemctl --user restart brain-viewer.service` manually if desired.

### Step 8 Closure Verdicts & PO Approval (2026-12-29T14:38:04Z)

- **QA verdict:** `VERDICT: QA_PASSED` (4 drifted host files synced, 2 stale orphans removed after `0600` backup, 7 non-session units at `NRestarts=0`, 8 protected session daemons untouched, `94/94` smoke JSON, `129 passed` pytest, `docs-sync: OK`).
- **Final Code Review verdict:** `APPROVED` -> `PO_REVIEW_PENDING` (zero blockers, zero should-fix; non-blocking `[NIT]` post-closure `brain-viewer.service` restart reminder).
- **Manager PO closure approval:** `"Approved for closure"` at `2026-12-29T14:38:04Z` (`2026-12-29T15:38:04+01:00`), confirmed in both Brain ACP Chat and Hands chat outside closure XML.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `3c8462e43b80d6df5ea1d92d708b8ae64571d7de`
<!-- END_GIT_DIFF -->
