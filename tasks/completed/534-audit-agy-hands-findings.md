# Task 534: Audit agy-hands Findings — Remediate Wrapper, Docs, and Cache Drift

**File:** `tasks/completed/534-audit-agy-hands-findings.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-29T09:04:12Z
**Submitted:** 2026-12-29T08:55:05Z
**Started:** 2026-12-29T08:52:36Z
**Estimate:** 2h
**Deadline:** 2026-12-29

## Source Context

## Goal

Remediate the concrete defects and drift surfaced by the read-only `agy-hands` self-audit across CLI wrappers, `docs/antigravity.md`, `LLM.txt`, plugin docs, and stale global MCP cache directories.

## Manager's Notes

Read-only self-audit executed inside `agy-hands` (`agy 1.6.5`, manual mode, `/home/mohammad/cognitive-lead-hq`) across domains D1–D8. All 8 HQ MCP daemons, `acp-agy.service`, `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, repo-vs-host plugin parity, `check_docs_sync.py`, `smoke_test_setup.py --json`, and 51 targeted pytest tests passed cleanly.

Prioritized findings to remediate:

- **F1 (High — D5):** `scripts/shell-aliases.sh:49-53` unconditionally injects `--dangerously-skip-permissions` in the interactive `agy()` / `agy-hands` wrapper for non-ACP runs, bypassing `~/.gemini/antigravity-cli/settings.json` deny/ask rules even though `docs/antigravity.md:44,57` states the flag is no longer needed and warns against skipping Git denies. (`scripts/acp-hands.sh:119-125` already omits the flag by default.)
- **F2 (Medium — D7):** `docs/antigravity.md:5,61,138` cites stale `agy` versions (`1.5.28` and `1.6.1`) while live `agy --version` is `1.6.5`. Re-run the `cognitive-brain` declaration audit on `1.6.5` if quota permits and update the doc notes.
- **F3 (Medium — D7):** `LLM.txt:775-810` (§7.11 `settings.json` example) omits `"usageIndicators"`, the `command(rm)` / `command(regex:.*\\brm\\b.*)` `ask` entries, and the `command(regex:.*\\bgit(\\s+-[^\\s]+(\\s+[^\\s]+)?)*\\s+(add|checkout|commit|push)\\b.*)` `deny` entry present in `harnesses/cognitive-lead-agy/settings.json.template:1-39` and live `~/.gemini/antigravity-cli/settings.json`.
- **F4 (Medium — D3):** Two retired legacy cache directories (`brain-viewer` and `cognitive-lead_brain-viewer`, dated Dec 16) remain under `~/.gemini/antigravity-cli/mcp/`.
- **F5 (Low — D8):** The live `agy-hands` session injects both Antigravity's `rules/antigravity-hands.md` and Gemini CLI's `<RULE[user_global]>` (`write_todos`, `mcp_<server>_<tool>`), adding minor cross-harness instruction noise.
- **F6 (Low — D1/D7):** `$PATH` contains `/home/mohammad/.local/bin` 4 times (`which -a agy` prints 4 identical hits), and `harnesses/cognitive-lead-agy/README.md` omits `agents/cognitive-brain.md` (3 agents total) and the 27 bundled skills (10 split into `references/continued-1.md`).

Full audit report and narrowed source slices are compiled at `context-reports/agy-hands-self-audit.md`.

## Local TODOs

- [x] Review `F1` (`scripts/shell-aliases.sh:49-53`) and drop unconditional `--dangerously-skip-permissions` from interactive `agy()` / `agy-hands` (opt-in only via `AGY_SKIP_PERMISSIONS=1`; `login|logout|usage` pass through).
- [x] Update `docs/antigravity.md:5,61,138` to reflect `agy 1.6.5` and record the 2026-12-29 live `--output-format json` probe result.
- [x] Sync `LLM.txt:775-810` (§7.11 `settings.json` snippet), §7.15, and §10 with `harnesses/cognitive-lead-agy/settings.json.template`.
- [x] Remove retired `~/.gemini/antigravity-cli/mcp/{brain-viewer,cognitive-lead_brain-viewer}` cache directories on the host (preserving `cando-*` and all 8 `cognitive-lead_*` dirs).
- [x] Document `~/.gemini/GEMINI.md` coexistence inside `docs/antigravity.md` (`F5`) without editing `~/.gemini/GEMINI.md` (Gemini CLI stays functional).
- [x] Update `harnesses/cognitive-lead-agy/README.md` to list `agents/cognitive-brain.md` (3 agents) and the 27 bundled skills (`F6`).
- [x] Re-run `build_antigravity_plugin.py --check`, `check_docs_sync.py`, `smoke_test_setup.py --json`, and targeted pytest suite.

## Acceptance Criteria

- [x] Interactive `agy()` / `agy-hands` in `scripts/shell-aliases.sh` does not silently bypass `settings.json` ZAC deny/ask rules unless explicitly opted in (`AGY_SKIP_PERMISSIONS=1`).
- [x] `docs/antigravity.md` reflects verified `agy 1.6.5` status and `LLM.txt` §7.11 matches `harnesses/cognitive-lead-agy/settings.json.template`.
- [x] Retired `brain-viewer` / `cognitive-lead_brain-viewer` MCP cache directories are removed from `~/.gemini/antigravity-cli/mcp/` (with live 8 HQ MCP servers unaffected).
- [x] `harnesses/cognitive-lead-agy/README.md` accurately documents all 3 agents and 27 skills.
- [x] `python3 scripts/build_antigravity_plugin.py --check`, `python3 scripts/check_docs_sync.py`, `python3 scripts/smoke_test_setup.py --json`, and targeted pytest tests all exit 0.

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py tests/test_zed_acp.py tests/test_antigravity_zac_guard.py tests/test_grok_gemini_adapters.py tests/test_brain_harness_agents.py -q
- **Expected result:** RED fails before edits on all 7 intended assertions; GREEN passes all 85 tests with exit code 0; `build_antigravity_plugin.py --check`, `check_docs_sync.py`, and `smoke_test_setup.py --json` exit 0.
- **Actual result:**
  - **RED run (before production edits):** `7 failed, 78 passed in 13.68s` (exit 1) — `test_check_repo_configs_validates_agy_shell_alias_zac_and_passthrough`, `test_shell_aliases_agy_omits_skip_permissions_by_default_and_supports_opt_in`, `test_shell_aliases_agy_passes_login_logout_usage_through`, `test_llm_txt_antigravity_settings_matches_template_json`, `test_antigravity_readme_documents_three_agents_and_27_skills`, `test_shell_aliases_syntax_and_subcommand_passthrough`, `test_prompt_only_brain_launchers_do_not_carry_the_headless_permission_flag`.
  - **GREEN run (after edits):** `85 passed in 15.21s` (exit 0).
  - **Syntax & T2 host sync:** `bash -n scripts/shell-aliases.sh` (`OK`), `install -m 0755 scripts/shell-aliases.sh ~/.config/opencode/scripts/shell-aliases.sh && cmp -s ... && bash -n ...` (`shell-aliases sync PARITY_OK`, exit 0).
  - **Retired cache cleanup:** Removed `/home/mohammad/.gemini/antigravity-cli/mcp/brain-viewer` and `/home/mohammad/.gemini/antigravity-cli/mcp/cognitive-lead_brain-viewer`; `remaining cognitive-lead_* count: 8` (exit 0).
  - **Untouched ACP daemons:** `acp-agy.service` (`active`/`running`, PID `1259`), `acp-cursor.service` (`active`/`running`, PID `2305560`), `acp-grok.service` (`active`/`running`, PID `1994710`).
  - **Plugin & docs-sync:** `python3 scripts/build_antigravity_plugin.py --check` (`plugin (all): in sync (248 generated files, 8 harnesses)`, exit 0); `python3 scripts/check_docs_sync.py` (`docs-sync: OK`, exit 0).
  - **Smoke suite:** `python3 scripts/smoke_test_setup.py --json` (`ok= True total= 93 failed= 0`, `repo.shell_aliases_agy_zac: ok=True`, exit 0).
  - **Brain probe (`agy 1.6.5`):** `agy --agent cognitive-brain --disable-slash-commands --output-format json --print='Reply with OK only.'` -> exit `0`, `status: "SUCCESS"`, `response: "OK\n"`, `num_turns: 1`.
  - **Pre-staging index check:** `git diff --cached --name-only` -> empty (exit 0).
  - **Full-suite closure gate:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` -> `1055 passed, 176 warnings in 181.52s (0:03:01)` (exit 0).
  - **Binding Fallback skip record:** repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json, vite.config.*, nuxt.config.*, nest-cli.json, prisma/schema.prisma`; matched stack skills list empty; reason phrase HQ platform Bash/Python maintenance scripts and documentation with no application stack blueprint.
- **Exit code:** 0

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Removing `--dangerously-skip-permissions` from interactive `agy()` / `agy-hands` may surface approval prompts for any command not covered by `settings.json` `permissions.allow`. Deleting global MCP cache dirs removes local cached schemas (recreated automatically if a server still existed, which `brain-viewer` no longer does).
- **Rollback plan:** Restore `scripts/shell-aliases.sh`, `docs/antigravity.md`, `LLM.txt`, and `harnesses/cognitive-lead-agy/README.md` via version control; re-sync `~/.config/opencode/scripts/shell-aliases.sh` if modified.

---

## Execution Log & Reasoning

Scheduled (`2h`, deadline `2026-12-29`) and claimed via Planner MCP (`schedule_tasks` + `claim_next`). Followed TDD RED-first order: updated two outdated default-bypass assertions in `tests/test_grok_gemini_adapters.py` and `tests/test_brain_harness_agents.py`, added four regression tests in `tests/test_antigravity_zac_guard.py` and `repo.shell_aliases_agy_zac` unit tests in `tests/test_setup_smoke.py`, verified all 7 failed RED, then implemented the approved changes.

- Hardened `scripts/shell-aliases.sh` (`agy()` and header comment) so interactive `agy` / `agy-hands` omits `--dangerously-skip-permissions` by default (relying on `~/.gemini/antigravity-cli/settings.json` allow/ask/deny rules), allows explicit per-session opt-in only via `AGY_SKIP_PERMISSIONS=1` without duplicating the flag or leaking it into `agy acp` / `agy-brain`, works cleanly under `set -u`, and passes `login`, `logout`, and `usage` through untouched.
- Added `repo.shell_aliases_agy_zac` in `scripts/smoke_test_setup.py` checking both gated opt-in (comment-proof) and `login|logout|usage` passthrough.
- Updated `docs/antigravity.md` to `agy 1.6.5`, recorded the 2026-12-29 live `--output-format json` probe (`status: "SUCCESS"`, `response: "OK\n"`, `num_turns: 1`, noting JSON output omits the `stream-json` `init` tool catalog), and documented `~/.gemini/GEMINI.md` coexistence without modifying `~/.gemini/GEMINI.md`.
- Synced `LLM.txt` §7.11 JSON block verbatim to `harnesses/cognitive-lead-agy/settings.json.template` and updated §7.15 and §10 wording for the ZAC-safe `agy()` wrapper and regex rules.
- Updated `harnesses/cognitive-lead-agy/README.md` to document all 3 agents (adding `agents/cognitive-brain.md`) and 27 bundled skills (10 split into `references/continued-1.md`).
- Executed Manager-approved T2 host sync (`install -m 0755 scripts/shell-aliases.sh ~/.config/opencode/scripts/shell-aliases.sh`, verified `PARITY_OK`) and removed only the two retired cache directories (`~/.gemini/antigravity-cli/mcp/brain-viewer` and `cognitive-lead_brain-viewer`), preserving all 8 live `cognitive-lead_*` dirs and leaving `acp-agy.service`, `acp-cursor.service`, and `acp-grok.service` untouched.
- Updated living folder docs (`scripts/README.md`, `scripts/DECISIONS.md` ADR-029, `docs/DECISIONS.md` ADR-034, `tests/README.md`, `tests/DECISIONS.md` ADR-024) and appended a `### Fixed` entry to `CHANGELOG.md`.
- Note on probe flag order: `agy --agent cognitive-brain --print --disable-slash-commands ...` failed with exit 2 because `--print` consumed `--disable-slash-commands` as its argument; re-ran cleanly with `--print='Reply with OK only.'`.
- Note on approved scope non-goals: `~/.gemini/GEMINI.md`, `~/.gemini/antigravity-cli/settings.json`, `~/.bashrc`, `~/.profile`, and `$PATH` deduplication were intentionally left untouched.

### Closure Audit Trail

- **QA verdict:** `QA_PASSED` (85 passed in 15.21s across 5 targeted suites, 93/93 smoke checks, zero defects).
- **Code Review verdict:** `APPROVED` / `PO_REVIEW_PENDING` (0 blockers, 0 should-fix, 0 nits).
- **Manager closure approval:** `Approved for closure` at `2026-12-29T08:59:55Z`.
- **Full-suite closure gate:** `1055 passed, 176 warnings in 181.52s (0:03:01)` (exit 0).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `f40beafd9b48fb2fcae0facf1eb45b0284a095c5`
<!-- END_GIT_DIFF -->
