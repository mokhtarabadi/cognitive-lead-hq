# Task 539: Drop Automatic `brain_turn`, Relay, and `tmux` Delivery

**File:** `tasks/completed/539-drop-automatic-brain-turn-relay-and-tmux.md`
**Source:** manager
**Type:** refactor
**Status:** closed
**Finished:** 2026-12-29T13:47:35Z
**Submitted:** 2026-12-29T12:45:36Z
**Started:** 2026-12-29T12:19:53Z
**Estimate:** 4h
**Deadline:** 2026-12-30
**Depends on:** [538]

## Goal

Remove automatic `brain_turn`, `mcp-brain-bridge/` (`127.0.0.1:8105`), `relay_v2`, `.opencode/cognitive-mode.json`, `tmux` delivery, and dual Manual/Relay prompt prose completely so the platform runs a single clean manual workflow (`O1`).

## Manager's Notes

- Confirmed in D1: `"full drop, add acp-to-acp as backlog for future"`.
- Keep existing `brain-viewer` SQLite databases (`acp-chat.sqlite`) backward-compatible on open (zero `DROP TABLE` / `DROP COLUMN`).
- Update HQ MCP count `8 -> 7` across all 8 harnesses, docs, and smoke checks.
- Phase 5 includes Manager-approved T2 host leftover cleanup (`mcp-brain.service`, `~/.config/opencode/mcp-brain-bridge`, `~/.config/opencode/brain-viewer-relay.token`, `~/.gemini/antigravity-cli/mcp/cognitive-lead_brain`, surgical config edits with `0600` backups).
- NEVER restart `brain-viewer.service` (`MainPID=1268`, active Brain ACP Chat host) mid-turn; Manager restarts manually post-closure.
- PRESERVE legitimate `web-shell` `tmux` docs (`docs/web-shell.md`, `README.md:63`, `LLM.txt:26`, `docs/README.md:30`, `docs/services.md:21`, `docs/zed-acp.md:125`) and `docs/history/`.

### Brainstorming Reference

- Phase 1.5 `brainstorming_session` (2026-12-29) selected `O1` (full drop to single clean manual workflow) over `O2` (Direct ACP-to-ACP orchestration, captured in Task 542) and rejected `O3` (`web-shell` API).
- Recorded tradeoffs: `T1`–`T4` (lower maintenance surface and zero dual-mode drift vs deferring automated Hands-Brain chaining until Direct ACP-to-ACP is designed).

## Local TODOs

- [x] Run wide discovery across repo for `brain_turn`, `mcp-brain-bridge`, `relay_v2`, `cognitive-mode.json`, `8105`, and `tmux` delivery references (`context-reports/drop-relay-brain-turn-inventory.md`)
- [x] Claim Task 539 and record baseline systemd PIDs
- [x] Phase 1: Delete retired bridge/units/mode config; update `opencode.json`, `services/`, `scripts/`, all 8 `harnesses/` (`8 -> 7`), and `.opencode/memory/`
- [x] Phase 2: Simplify prompts, agents, skills, and docs to single-mode workflow; regenerate `system-prompt.md` and all 8 `harnesses/`
- [x] Phase 3: Delete 4 relay modules and clean `brain-viewer/` backend + static UI (preserving SQLite back-compat)
- [x] Phase 4: Rescue core tests, delete retired test files, update mixed tests, add 3 new regression guards, update living docs & `CHANGELOG.md`, pass full pytest
- [x] Phase 5: Execute T2 host leftover cleanup & sync (never restart `brain-viewer.service`!), verify all gates, lint, and transition to `tasks/qa/`

## Phase 1: Delete Retired Bridge, Units & Mode Config; Update Harnesses (`8 -> 7`) & Scripts

- [x] Step 1: Delete `mcp-brain-bridge/` (9 files), `services/mcp-brain.service`, `services/launchd/ai.cognitivelead.mcp-brain.plist`, `.opencode/cognitive-mode.json`, `docs/brain-bridge.md`
- [x] Step 2: Update `opencode.json`, `services/`, `scripts/smoke_test_setup.py` (including L875 venv fix), `scripts/build_antigravity_plugin.py`, all 8 `harnesses/`, `.opencode/memory/`, and `mcp-context-server/friction_sensor.py`

## Phase 2: Simplify Prompts, Agents, Skills & Docs to Single-Mode Workflow & Regenerate

- [x] Step 3: Update `prompts/`, `agents/`, `AGENTS.md`, `skill-templates/`, `README.md`, `LLM.txt`, `docs/`; regenerate `system-prompt.md` and all 8 `harnesses/`

## Phase 3: Strip Relay, Token, Project-Binding & `tmux` Delivery from `brain-viewer/`

- [x] Step 4: Delete 4 relay modules; clean `acp_bridge.py`, `auth.py`, `store.py` (back-compat), `server.py`, `services/brain-viewer.service`, and `static/{index.html,viewer.css,viewer.js}`

## Phase 4: Test Suite Migration, New Regression Guards, Living Docs & Full Pytest Gate

- [x] Step 5: Rescue 2 core tests, delete 6 retired test files, update 11 mixed test files, add 3 regression tests, update living docs & `CHANGELOG.md`, pass full pytest

## Phase 5: Manager-Approved T2 Host Cleanup & Sync

- [x] Step 6: Disable/remove host `mcp-brain.service`, prune retired leftovers, back up & update live configs (`0600`), sync prompts/agents/skills/harnesses, refresh idle `acp-*` daemons (never restart `brain-viewer.service`)
- [x] Step 7: Run all final verification gates, lint Task 539, and transition to `tasks/qa/`

## Acceptance Criteria

- [x] Automatic `brain_turn`, `mcp-brain-bridge/` (`127.0.0.1:8105`), `relay_v2`, `.opencode/cognitive-mode.json`, `tmux` delivery, and dual Manual/Relay prompt prose are completely removed.
- [x] Existing `brain-viewer` SQLite databases (`acp-chat.sqlite`) still open cleanly with backward compatibility.
- [x] HQ MCP count reads `7` across all 8 harnesses, docs, and smoke checks.
- [x] Canonical full pytest suite, `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, and `smoke_test_setup.py --offline` exit 0.

## Verification Evidence

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`
- **Expected result:** All offline tests pass with exit code 0 after removal and regeneration.
- **Actual result:** `904 passed, 176 warnings in 149.19s (0:02:29)` after QA Round 1 hotfixes `F1`–`F7` and env/grep cleanup (including RED-then-GREEN `test_store_unarchives_legacy_session_after_dropping_obsolete_unique_index`, extended `test_check_retired_relay_absent_detects_leftovers`, restored `agents/cognitive-executor.md` in `test_concision_contract_mirrored_in_all_surfaces`, extended `test_single_mode_prompt_and_retired_relay_artifacts_absent`, and extended `test_llm_txt_global_upgrade_workflow_shell_safety`).
- **Exit code:** `0`
- **Additional gates (all exit code `0`):**
  - `CHANGELOG.md` `### Removed` heading validator -> `CHANGELOG_HEADINGS_OK`
  - `python3 -m py_compile brain-viewer/*.py && node --check brain-viewer/static/viewer.js` -> `PHASE3_SYNTAX_OK`, `PHASE3_GREP_CLEAN`
  - `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> `check: system-prompt.md is current`
  - `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)`
  - `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`
  - `python3 scripts/smoke_test_setup.py --offline --json` -> `OFFLINE_OK True total= 48 failed= 0`
  - `python3 scripts/smoke_test_setup.py --json` -> `UNIQUE_SMOKE_CHECKS=94 LIVE_OK=True` (3 duplicate `repo.absent.*` checks removed)
  - Host cleanup check -> `HOST_CLEANUP_VERIFIED` (`~/.config/opencode/mcp-brain-bridge`, `~/.config/opencode/brain-viewer-relay.token`, `~/.config/systemd/user/mcp-brain.service` absent)
  - Post-hotfix `brain-viewer.service` -> `ActiveState=active`, `MainPID=1268`, `NRestarts=0` (unchanged from baseline; zero daemons restarted)
- **Stack-skill skip record:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json, vite.config.*, nuxt.config.*, nest-cli.json, prisma/schema.prisma`; matched skills empty; reason phrase HQ platform Python/JS/TOML/Markdown repository with no application stack blueprint.

### QA Round 2 Verification (`B1` — SQLite index name)

- **RED command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -k "legacy_pre_539 or unarchives_legacy_session" -v`
- **RED expected:** targeted tests fail because `_migrate_schema()` still drops only `idx_chat_sessions_active_project`
- **RED actual:** `2 failed, 47 deselected, 2 warnings in 3.39s`. Raw diagnostic rerun: `AssertionError: assert 'idx_chat_sessions_active_project_root' not in {'idx_chat_sessions_active_project_root', 'sqlite_autoindex_chat_sessions_1'}` on both tests
- **RED exit code:** `1`
- **GREEN targeted RTK:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -k "legacy_pre_539 or unarchives_legacy_session" -v` -> `2 passed, 47 deselected, 2 warnings in 2.35s`, exit `0`
- **GREEN targeted XML command:** `uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -k "legacy_pre_539 or unarchives_legacy_session" -v` -> `2 passed, 47 deselected, 2 warnings in 1.61s`, exit `0`
- **Full viewer RTK:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -q` -> `49 passed, 2 warnings in 14.88s`, exit `0`
- **Full viewer XML command:** `uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py -q` -> `49 passed, 2 warnings in 14.26s`, exit `0`
- **Docs sync:** `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`, exit `0`
- **Index grep:** `grep -rn "idx_chat_sessions_active_project" brain-viewer/ tests/test_brain_viewer.py CHANGELOG.md` listed `brain-viewer/store.py` `_root` drop plus unsuffixed defense-in-depth drop, and the two legacy fixtures/assertions in `tests/test_brain_viewer.py`. `CHANGELOG.md` had zero matches. `__pycache__/store.cpython-313.pyc` matched as a binary compiled artifact. Exit `0`
- **Daemon guard:** `systemctl --user show -p ActiveState -p MainPID -p NRestarts brain-viewer.service` -> `ActiveState=active`, `MainPID=2899820`, `NRestarts=0`, exit `0`. This hotfix did not restart the unit. `ExecMainStartTimestamp=Tue 2026-12-29 14:21:08 CET`, which is before this Round 2 turn. Task baseline `MainPID=1268` was already gone at verification time.
- **Cached names:** `git diff --cached --name-only` listed the existing Task 539 staged set, exit `0`. After `stage_and_inject_diff`, the same Task 539 paths plus this hotfix remain staged. No extra files from this hotfix.
- **lint_task_file:** `tasks/qa/539-drop-automatic-brain-turn-relay-and-tmux.md` -> `Unclosed code block detected.` Notes-only markdown check with the factual diff body replaced exited clean. Live lint still fails because injected context lines ` <!-- END_GIT_DIFF -->` terminate the diff-region skip.
- **Stack-skill skip record (Round 2):** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `pyproject.toml, package.json`; matched skills empty; reason phrase surgical SQLite migration hotfix in existing `brain-viewer/store.py` with no framework-layer changes.

### Step 8 Closure Full-Suite Gate (2026-12-29)

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`
- **Expected result:** All offline tests pass with exit code 0.
- **Actual result:** `904 passed, 176 warnings in 170.16s (0:02:50)`
- **Exit code:** `0`
- **`python3 scripts/prompt-build/assemble_system_prompt.py --check`:** `check: system-prompt.md is current`, exit `0`
- **`python3 scripts/build_antigravity_plugin.py --check`:** `plugin (all): in sync (248 generated files, 8 harnesses)`, exit `0`
- **`python3 scripts/check_docs_sync.py`:** `docs-sync: OK`, exit `0`
- **`python3 scripts/smoke_test_setup.py --offline`:** `Summary: 48/48 passed`, exit `0`
- **Stack-skill skip record (Step 8):** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `pyproject.toml, package.json`; matched skills list empty; reason phrase Step 8 task-closure workflow with zero application code edits.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file — notes-only lint passed pre-diff; Step 8 closure forbids re-running `lint_task_file` (pre-existing `mcp-lint-server` `<!-- END_GIT_DIFF -->` context-line bug tracked for follow-up)
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Removing `relay_v2`/SQLite columns or `mcp-brain-bridge` could break `brain-viewer` startup, existing `acp-chat.sqlite` files, or harness MCP parity checks.
- **Rollback plan:** Revert the removal commit/diff, restore `mcp-brain-bridge/` and `8`-MCP harness templates, and regenerate prompts and harness bundles.

---

## Execution Log & Reasoning

### Baseline Systemd State (pre-Task 539)

- `brain-viewer.service`: `ActiveState=active`, `MainPID=1268`, `NRestarts=0`
- `mcp-brain.service`: `ActiveState=active`, `MainPID=2387162`, `NRestarts=1`
- `acp-opencode.service`: `ActiveState=active`, `MainPID=2725984`, `NRestarts=0`
- `acp-agy.service`: `ActiveState=active`, `MainPID=2725910`, `NRestarts=0`
- `acp-cursor.service`: `ActiveState=active`, `MainPID=2725797`, `NRestarts=0`
- `acp-grok.service`: `ActiveState=active`, `MainPID=2725780`, `NRestarts=0`

### Post-Implementation Notes

- **Architectural decision:** Completed full drop of `brain_turn`, `mcp-brain-bridge/` (`8105`), `relay_v2`, `.opencode/cognitive-mode.json`, `tmux` relay delivery, dual Manual/Relay prompt prose, `brain-viewer` relay modules/routes/Bearer auth/UI controls, and 6 retired test files. Updated all 8 harnesses and docs from `8` to `7` MCP servers while preserving legitimate `web-shell` `tmux` docs and `docs/history/`.
- **Backward compatibility:** Kept `brain-viewer/store.py` free of `DROP TABLE`/`DROP COLUMN` so pre-539 `acp-chat.sqlite` files open and operate cleanly without leaking legacy keys into API JSON responses. Verified via `test_store_opens_legacy_pre_539_sqlite_db_without_errors`.
- **Runtime dependency cleanup:** Removed unused `--with 'httpx>=0.27'` from `services/brain-viewer.service` and `docs/brain-viewer.md` after deleting `telegram_notifier.py`.
- **Host cleanup & safety:** Disabled/removed `mcp-brain.service`, pruned retired host leftovers via Python `shutil.rmtree`/`unlink`, backed up every modified live host config at mode `0600` (`*.bak-task539`) before surgical edit (zero secrets printed), synced updated prompts/agents/skills/harnesses, and refreshed only the 4 idle `acp-*` daemons. `brain-viewer.service` stayed untouched on `MainPID=1268` (`NRestarts=0`) for safe manual post-closure restart.
- **Note on `CHANGELOG.md`:** Corrected a duplicate `### Removed` replacement during edit and verified clean final diff before transitioning.

### QA Round 1 Hotfix

- **F1 (`CHANGELOG.md`):** Restored 11 corrupted historical `### Removed- ` headings back to clean `### Removed` headings with blank line and bullet (`CHANGELOG_HEADINGS_OK`). Top Task 539 entries preserved intact.
- **F2 (`brain-viewer/store.py`):** Added `DROP INDEX IF EXISTS idx_chat_sessions_active_project` inside `ViewerStore._migrate_schema()` so unarchiving legacy sessions sharing `project_root` succeeds without `IntegrityError`, while preserving all legacy tables (`api_tokens`, `relay_turns`, `relay_handoffs`), columns, and rows. Verified RED (`IntegrityError`) then GREEN (`test_store_unarchives_legacy_session_after_dropping_obsolete_unique_index`).
- **F3 (`scripts/smoke_test_setup.py`):** Added `include_repo: bool = True` to `check_retired_relay_absent()` and updated `run_suite()` to pass `include_repo=False, include_host=True` in the live block, eliminating 3 duplicate `repo.absent.*` entries (`UNIQUE_SMOKE_CHECKS=94`).
- **F4 (`agents/cognitive-discovery.md`):** Removed `create_tree_report` from the tool list and replaced Step 3 to map inline with `get_directory_tree` and pass `tree_path` into the single `custom_context.read_source_files` call.
- **F5 (`prompts/fragments/`):** Replaced `Supervised Autopilot Contract` with `Risk Tiers & Loop Bounds` in `13-constraints.md`; updated `personas/qa-engineer.md` verdict mandate to single-mode phrasing preserving `VERDICT:`/`CITE:`; trimmed retired `"context maps, and output-recovery contracts"` from `07-agent_skills_registry.md`. Reassembled `system-prompt.md`.
- **F6 (`docs/README.md`, `scripts/README.md`):** Removed stale `` `httpx` launch flag `` from `docs/README.md` and stale `"repo mode config"` from `scripts/README.md`.
- **F7 (`agents/cognitive-executor.md`):** Removed leftover `" and relay answers"` from the mirrored Manager-Facing Concision Contract paragraph and re-added `agents/cognitive-executor.md` to `test_concision_contract_mirrored_in_all_surfaces`.
- **M1 (Env cleanup & sweep):** Scanned key names only (zero secrets printed): `.env.example` had 0 retired keys, repo `.env` absent, host `~/.config/opencode/.env` had 5 retired keys (`BRAIN_API_KEY`, `BRAIN_API_BASE`, `BRAIN_MODEL`, `BRAIN_MODEL_LOW`, `BRAIN_MODEL_HIGH`), backed up at `0600` (`.env.bak-task539`) and removed cleanly. Rebuilt knowledge graph (`context-reports/graph_20261229_140103_92f7964f.json`, 12000 nodes / 18456 links, schema 3) and ran repo-wide grep sweep; cleaned 3 additional live leftovers (`skill-templates/governance/templates/opencode-init/references/examples/golden-opencode.json`, `docs/setup.md`, `skill-templates/telegram-suite/templates/03-sync.md`).
- **Read-only follow-up inventory (Q2/Q3 — no edits):**
  - `brain-orchestration` appears in `51` files total (including live source `skill-templates/brain-orchestration/SKILL.md`, `prompts/fragments/07-agent_skills_registry.md`, `system-prompt.md`, `README.md`, `skill-templates/{README,DECISIONS}.md`, generated `harnesses/` copies, `tests/test_brain_orchestration_skill.py`, and historical `tasks/` + `.sessions/` + `docs/history/`).
  - `skill-templates/governance/templates/audit.md` sections: Part 1 (`SCOPE CONFINEMENT`, `Target Audit Criteria`, `Core Document Templates` with `architecture.md`, `DESIGN.md`, `docs/conventions.md`), `Mode 1: Phase 0 — Generate AGENTS.md & docs/conventions.md`, `Mode 2: Audit & Patch Existing AGENTS.md and docs/conventions.md`.
- **Host sync & daemon safety:** Rebuilt all 8 harnesses (`248` generated files) and synced updated `system-prompt.md`, `agents/`, `skill-templates/`, Antigravity plugin (`7` MCP servers), Cursor, Grok, and Brain profiles with zero daemon restarts (`brain-viewer.service` stayed `active` on `MainPID=1268`, `NRestarts=0`).

### QA Round 2 Hotfix (B1 — SQLite Index Name)

- [x] **Step 1 (RED TDD):** Retargeted `test_store_opens_legacy_pre_539_sqlite_db_without_errors` to production index `idx_chat_sessions_active_project_root` and asserted via `PRAGMA index_list(chat_sessions)` that the `_root` name is gone while legacy tables/rows stay intact. Retargeted `test_store_unarchives_legacy_session_after_dropping_obsolete_unique_index` to create both `_root` and unsuffixed unique indexes, then asserted neither remains and unarchive succeeds without `IntegrityError`. Targeted RED run failed with exit `1` because `_root` survived the unsuffixed `DROP INDEX`.
- [x] **Step 2 (GREEN):** `ViewerStore._migrate_schema()` now drops `idx_chat_sessions_active_project_root` and, as defense-in-depth, `idx_chat_sessions_active_project`. Legacy tables and columns stay untouched. Targeted tests passed GREEN with exit `0`.
- [x] **Step 3 (Docs name check):** `grep -rn "idx_chat_sessions_active_project" brain-viewer/ CHANGELOG.md` found no match in `brain-viewer/README.md`, `brain-viewer/DECISIONS.md`, or `CHANGELOG.md`. Zero doc/changelog edits.
- [x] **Step 4 (Gates):** Targeted and full `tests/test_brain_viewer.py` suites, `check_docs_sync.py`, grep, systemd show, and cached-name listing all exited `0`. This hotfix did not restart `brain-viewer.service`.
- [x] **Step 5 (Task file):** Appended this Round 2 log and verification evidence, then re-staged with `custom_context_stage_and_inject_diff`.
- **Root cause:** Round 1 dropped the unsuffixed name, but production pre-539 databases used `idx_chat_sessions_active_project_root`. Opening those files left the unique index in place, so unarchiving a duplicate `project_root` still raised `IntegrityError`.
- **Indent note:** The XML drop snippet used method-body indent. The live statements stay inside `with self._lock, self._conn` at the original 12-space indent so the drop remains locked and transactional.
- **Assumption A1:** Daemon baseline `MainPID=1268` is historical. Live unit started at `2026-12-29 14:21:08 CET` with `MainPID=2899820` and `NRestarts=0` before this hotfix, so the Round 2 work left that live PID untouched.
- **Q1:** Confirm whether the `14:21` `brain-viewer.service` start was a Manager restart. Hands did not restart it.
- **Lint blocker L1:** `lint_task_file` returns `Unclosed code block detected.` The Round 2 notes themselves are fence-clean. The failure is pre-existing in the injected factual diff: unified-diff context lines ` <!-- END_GIT_DIFF -->` from harness `kanban-lifecycle` templates make `mcp-lint-server` `strip()` and end the diff-region skip early. Fixing `mcp-lint-server/server.py` is outside this hotfix file list.

### Step 8 Closure Verdicts & PO Approval (2026-12-29T13:41:19Z)

- **QA Round 3:** `VERDICT: QA_PASSED`. B1 SQLite migration `idx_chat_sessions_active_project_root` + `idx_chat_sessions_active_project` verified fixed. 4-category matrix passed. `tests/test_brain_viewer.py` `49 passed`. `docs-sync: OK`.
- **Code Review:** `APPROVED` -> `PO_REVIEW_PENDING`. Zero blockers, zero should-fix. Non-blocking `[NIT]` notes on pre-existing `mcp-lint-server` `<!-- END_GIT_DIFF -->` skip bug `L1` and manual post-closure `brain-viewer.service` restart.
- **Manager PO closure approval:** `"Approved for closure"` at `2026-12-29T13:41:19Z` (`2026-12-29T14:41:19+01:00`), confirmed in both Brain ACP Chat and Hands chat outside closure XML.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `05de904a70fb2da878902e9755d738106dee9b7b`
<!-- END_GIT_DIFF -->
