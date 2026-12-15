# Task 476: Global sync, LLM.txt completion, and memory cleanup

**File:** `tasks/completed/476-global-sync-llm-txt-and-memory-cleanup.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-15T08:55:09Z
**Submitted:** 2026-12-15T06:14:51Z
**Started:** 2026-12-15T05:55:02Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Complete `LLM.txt` for all five Hands harnesses and seven MCP servers, refresh and prune stale `.opencode/memory/` shards, sync all global homes and `systemd --user` units with zero drift, and verify all runtime and test gates.

## Manager's Notes

Keep protected user configs untouched (`~/.config/opencode/opencode.json`, `~/.config/opencode/.env`, `.venv/`, `planner-users.json`, `~/.gemini/antigravity-cli/settings.json`, `~/.cursor/cli-config.json`, `~/.grok/config.toml`, `~/.gemini/settings.json`). Keep `~/.agents/skills/` and `~/.gemini/{skills,agents,policies}` absent per ADR-023. Check `/proc/self/cgroup` before restarting `acp-*` units so the current session is not killed mid-turn.

## Local TODOs

- [x] Create `tasks/backlog/476-global-sync-llm-txt-and-memory-cleanup.md` and claim via `claim_next`
- [x] Update `LLM.txt` (refresh chain, Gemini permanent clone link, skill counts, 5-daemon ACP/MCP coverage, V2 permissions, Cursor `cli-config.json`, §9 version alignment) and pass targeted tests
- [x] Read, refresh, and (with Manager Safety Gate approval) clean `.opencode/memory/` shards and rebuild index
- [x] Rebuild repo artifacts and sync all global homes (`~/.config/opencode/`, Antigravity, Cursor, Grok, Gemini) with `uv sync --frozen`
- [x] Sync `systemd --user` units, `daemon-reload`, restart all 6 MCP units and non-self `acp-*` units
- [x] Run final verification gates, update `CHANGELOG.md`, lint, and transition to `tasks/qa/`
- [x] Reopen amendment: add TDD audit-parity test in `tests/test_zed_acp.py`
- [x] Reopen amendment: align `README.md` with single-source multi-harness, dual-mode, 26-skill, 5-daemon, and install-vs-upgrade truth
- [x] Reopen amendment: align `AGENTS.md` overview, atomic `custom_context_qa_transition`, and upgrade/install split (`< 32 KiB`)
- [x] Reopen amendment: fix `docs/` and `services/README.md` parity drift
- [x] Reopen amendment: polish `workflows/global-install-upgrade` boundary note, rebuild index, and run full verification

## Acceptance Criteria

- [x] `LLM.txt` documents all 5 ACP daemons, all 7 MCP servers, exact skill counts (`26` HQ / `27` in Cursor/Grok/Gemini), permanent-clone Gemini link, and `opencode.json` / `cli-config.permissions.json` parity
- [x] `.opencode/memory/` shards are refreshed (`workflows/global-install-upgrade`, `workflows/upstream-upgrade-dep-sync`, `opencode_config/global-skills-copy-excludes-docs`, `opencode_config/all_proxies_disabled`, `quirks/code_search_skill_sync_pattern`), Safety-Gate-confirmed deletions applied, and `.opencode/memory/index.md` rebuilt
- [x] Global homes (`~/.config/opencode/`, Antigravity, Cursor, Grok, Gemini) and `systemd --user` units match repo sources with zero drift (`diff -rq` clean) and protected user configs preserved
- [x] All 6 MCP units (`mcp-lint`, `mcp-context`, `mcp-memory`, `mcp-brain`, `mcp-planner`, `mcp-telegram`) and non-self `acp-*` units are `active` after restart
- [x] `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy`, `check_docs_sync.py`, and full `rtk test` suite exit 0
- [x] `README.md`, `AGENTS.md`, `docs/`, `services/README.md`, and `workflows/global-install-upgrade` pass `test_final_repo_audit_single_source_and_lifecycle_docs` with `AGENTS.md < 32768` bytes

## Verification Evidence

- **Test command:** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/test_zed_acp.py tests/test_grok_gemini_adapters.py tests/test_cursor_zac_guard.py tests/test_antigravity_zac_guard.py -q --tb=line`
- **Expected result:** harness/LLM.txt/Zed ACP tests exit 0
- **Actual result:** 51 passed in 4.32s
- **Exit code:** 0

- **Test command (full suite, post-final-edit):** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/ -q --tb=line`
- **Expected result:** full suite exit 0
- **Actual result:** 1150 passed, 170 warnings in 96.07s (0:01:36)
- **Exit code:** 0

- **Other gates:** `python3 scripts/prompt-build/assemble_system_prompt.py --check` (`check: full prompt, manual prompt and 8 stage artifacts are current`, exit 0); `python3 scripts/build_antigravity_plugin.py --check` (`plugin (all): in sync (225 generated files, 8 harnesses)`, exit 0); `agy plugin validate --strict harnesses/cognitive-lead-agy` (`Validation passed`, exit 0); `python3 scripts/check_docs_sync.py` (`docs-sync: OK`, exit 0); `diff -rq` on `mcp-context-server/graph.py`, `system-prompt.md`, and `system-prompt.manual.md` exited 0 with zero diff; `systemctl --user is-active` returned `active` for all 11 units (`mcp-lint`, `mcp-context`, `mcp-memory`, `mcp-brain`, `mcp-planner`, `mcp-telegram`, `acp-agy`, `acp-cursor`, `acp-gemini`, `acp-grok`, `acp-opencode`); `~/.config/opencode/scripts/acp-hands.sh status` showed `opencode`, `agy`, `grok` `RUNNING`; `curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8108/` returned `200`.

- **Test command (Reopened final-audit amendment, post-final-edit):** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/ -q --tb=line`
- **Expected result:** full suite exit 0 (including `test_final_repo_audit_single_source_and_lifecycle_docs`)
- **Actual result:** 1151 passed, 170 warnings in 95.41s (0:01:35)
- **Exit code:** 0

- **Other gates (Reopened amendment):** `wc -c AGENTS.md` (`18858` bytes < `32768`); `python3 scripts/prompt-build/assemble_system_prompt.py --check` (exit 0); `python3 scripts/build_antigravity_plugin.py --check` (`in sync (225 generated files, 8 harnesses)`, exit 0); `agy plugin validate --strict harnesses/cognitive-lead-agy` (`Validation passed`, exit 0); `python3 scripts/check_docs_sync.py` (`docs-sync: OK`, exit 0).

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Restarting the `acp-*` unit that owns the current Hands process would send SIGTERM mid-turn; overwriting protected config files would drop API keys or user permissions.
- **Rollback plan:** Restore `LLM.txt` and `CHANGELOG.md` from git, restore any refreshed memory shards via `store_memory`, and re-run global sync from the previous commit.

---

## Execution Log & Reasoning

Created Task 476 in `tasks/backlog/` and claimed via `claim_next` into `tasks/in-progress/`. Updated `LLM.txt` to replace the broken `rsync ... 2>/dev/null || true` snippet with explicit per-directory sync + `uv sync --frozen`, fixed the Gemini permanent-clone link placeholder, corrected skill counts (`26` HQ / `27` Cursor, Grok, Gemini) and `~/.grok/agents/cognitive-{discovery,executor}.md`, expanded §7.8 and §10 from 3 to all 5 active ACP daemons (`acp-opencode`, `acp-agy`, `acp-grok`, `acp-cursor`, `acp-gemini`) plus `mcp-telegram`, synced §7 `opencode.json` V2 permissions and §7.12 Cursor `cli-config.json`, and updated §9 to `<system_version>` `9.102.0`.

Refreshed 5 stale `.opencode/memory/` shards (`workflows/global-install-upgrade`, `workflows/upstream-upgrade-dep-sync`, `opencode_config/global-skills-copy-excludes-docs`, `opencode_config/all_proxies_disabled`, `quirks/code_search_skill_sync_pattern`), obtained Manager Safety Gate confirmation (`Delete both obsolete shards`) via `ask_question` before calling `delete_memory` on `tooling/antigravity-cli-account-blocked` and `opencode_config/psiphon_user_mode_proxy_setup`, and rebuilt `.opencode/memory/index.md` (`38` memories).

Synced all global homes (`~/.config/opencode/`, Antigravity, Cursor, Grok, Gemini) with `uv sync --frozen` in each `.venv` server dir while preserving protected configs. Copied `services/{mcp,acp}-*.service` to `~/.config/systemd/user/`, ran `systemctl --user daemon-reload`, checked `/proc/self/cgroup` (tmux scope, not inside any `acp-*` cgroup), and restarted all 6 MCP units and all 5 `acp-*` daemons cleanly. Updated `CHANGELOG.md` under `[Unreleased]`.

**Reopened final-audit amendment (2026-12-15):** Added TDD test `test_final_repo_audit_single_source_and_lifecycle_docs` in `tests/test_zed_acp.py` (confirmed RED, 1 failed). Updated `README.md` (single-source multi-harness `harnesses/` overview, `manual` default vs `automatic` opt-in, 26/27 skill counts, 5 ACP daemons, `LLM.txt` initial install vs `project-memory` upgrade split), `AGENTS.md` (`18858` bytes < 32 KiB, atomic `custom_context_qa_transition`, lifecycle split), `docs/{conventions,architecture,data_model,gemini-cli,cursor,grok,zed-acp,services,setup}.md`, and `services/README.md` (5 ACP units, `DECISION_*` removal, `harnesses/` & `~/.cursor/rules/cursor-hands.mdc` fixes). Added the explicit `Role split:` line to `workflows/global-install-upgrade` and rebuilt `.opencode/memory/index.md` (`38` memories). All verification gates (`wc -c AGENTS.md`, `--check`, `validate --strict`, `check_docs_sync.py`, and `rtk test` full suite `1151 passed`) exited 0.

**Closure (2026-12-15):** Manager authorized `"Approved for closure"`; status set to `closed` and task moved to `tasks/completed/476-global-sync-llm-txt-and-memory-cleanup.md`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `36356eab7a6e1e1fe35fb5ed97f50abfcb9d04ea`
<!-- END_GIT_DIFF -->
