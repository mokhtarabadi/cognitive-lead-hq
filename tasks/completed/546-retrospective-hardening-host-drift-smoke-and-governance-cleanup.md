# Task 546: Retrospective Hardening, Host Drift Smoke, and Governance Cleanup

**File:** `tasks/qa/546-retrospective-hardening-host-drift-smoke-and-governance-cleanup.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-29T17:05:24Z
**Started:** 2026-12-29T16:57:16Z
**Estimate:** 3h
**Deadline:** 2026-12-30
**Supersedes:** [543, 544, 545]
**Meta:** true
**Created:** 2026-12-29 16:39 UTC
**Bundled:** 3 tasks

## Supersedes

This META supersedes 3 source task(s). Each one is archived to `tasks/archive/` with a `**Superseded-By:** 546-retrospective-hardening-host-drift-smoke-and-governance-cleanup` marker and stays reachable via `git log --oneline --follow -- tasks/archive/<id>-*.md`:

- `543` — Harden MCP Diff Linter, Planner Multi-Dep Split, and Friction Sensor Scope
- `544` — Close Live Host Drift Smoke Blind Spots and Mid-Turn MCP SSE Restart Gap
- `545` — Governance Deprecated Cleanup, Repo/Host Leftovers, Brain-Orchestration Retirement, and Pre-QA Checklist

Execution is all-or-nothing: every line of `## Bundled Checklist (All-or-Nothing)` must pass, otherwise the whole META is `QA_REJECTED` and returns to `in-progress`. A partial close is forbidden.

## Goal

Unified execution of 3 related small tasks as a single META task to eliminate sequential overhead. This META bundles tasks [543, 544, 545] — "Retrospective Hardening, Host Drift Smoke, and Governance Cleanup" — into one branch, one diff, and one QA gate (all-or-nothing). Every requirement below is preserved **verbatim** from its source task; no summarization or omission is allowed.

**Source IDs:** [543, 544, 545]
**Next ID:** 546 (discovered via `find tasks -name "*.md" | sort -n | tail -1 +1`)
**Archive Policy:** Source files will be moved to `tasks/archive/` with `superseded-by: 546-retrospective-hardening-host-drift-smoke-and-governance-cleanup` and remain reachable via `git log --follow` (never purged until META is completed).

## Manager's Notes

**Bundle Decision (2026-08-21):** Manager requested fully automatic bundling with archive (not purge). This META was generated deterministically by the `bundle_tasks` MCP tool to execute 3 small related tasks together and speed up turnaround.

**Traceability:**
- Supersedes [543, 544, 545] — see per-source verbatim blocks below
- Archive: each source moved via `git mv` to `tasks/archive/` with `**Superseded-By:** 546-retrospective-hardening-host-drift-smoke-and-governance-cleanup` header + superseded footer
- Rollback: `git mv tasks/archive/<id>-*.md tasks/backlog/` + delete META file

**Guardrails Applied:**
- Cap 6 per bundle — this bundle has 3 (✅ within cap)
- Verbatim preservation — every source Goal/AC/TODO/Risk copied verbatim below (SHA comparison available in bundler dry-run)
- Diff-size check — combined 206 LOC (✅ within 400)

## Source Bundles (Verbatim Preservation)

The following blocks are **verbatim copies** of each source task's critical sections. They are the source of truth; the checklist that follows is derived from them. Do not edit them manually — they were extracted by the bundler to guarantee zero omission.

### Source Task 543: Harden MCP Diff Linter, Planner Multi-Dep Split, and Friction Sensor Scope

**Original File:** `/home/mohammad/cognitive-lead-hq/tasks/backlog/543-harden-mcp-parsers-and-friction-sensor.md` → `tasks/archive/543-harden-mcp-parsers-and-friction-sensor.md` (after bundling)

**Title:** Harden MCP Diff Linter, Planner Multi-Dep Split, and Friction Sensor Scope

#### Goal (verbatim)

Fix three concrete MCP server parsing/scanning defects surfaced in the 2026-12-29 retrospective (`F1`, `F4`, `F5`): premature `<!-- END_GIT_DIFF -->` diff-skip termination in `mcp-lint-server/server.py`, naive comma-splitting in `mcp-planner-server/server.py` `schedule_tasks`, and overly broad/incomplete passive friction scanning in `mcp-context-server/friction_sensor.py`.

#### Manager's Notes (verbatim)

- Seeded from the 2026-12-29 retrospective (`F1` + `F4` + `F5`; evidence: `tasks/completed/538:100`, `tasks/completed/539:103,123,179`, `tasks/completed/530:32`, `tasks/completed/536:75`, `537:69`, `540:62`).
- Pure offline Python TDD across the 3 sibling MCP servers; zero host daemon restarts required during implementation.
- Confirmed 2026-12-29 (D1): Passive friction sensor and Manager-gated export_hq_sensor_issue remain active in manual mode; F5 hardening here ensures manual QA hotfixes are captured reliably.

#### Acceptance Criteria (verbatim)

- [ ] `mcp-lint-server/server.py:156-162` requires column-0 `<!-- END_GIT_DIFF -->` (after closing the injected diff fence) so unified-diff context lines (` <!-- END_GIT_DIFF -->`) never terminate the diff-skip region early or raise false `Unclosed code block detected.`.
- [ ] `mcp-planner-server/server.py:833` (`schedule_tasks`) splits assignments with a bracket-aware parser so multi-dependency specs like `id:2h:2027-01-05:[538,539,540]` work cleanly without breaking backward compatibility.
- [ ] `mcp-context-server/friction_sensor.py` restricts passive `rule_violation` and `qa_rejection` scans strictly to `## Execution Log & Reasoning` + `## Verification Evidence` (ignoring Goal/AC text) and recognizes `QA Rejection #` / `QA Round N Hotfix` markers alongside `VERDICT: QA_REJECTED`.
- [ ] RED-to-GREEN 4-category unit tests pass across `tests/test_mcp_lint_server.py` (or existing lint test module), `tests/test_planner_server.py` (or existing planner test module), and `tests/test_friction_sensor.py`.

#### Local TODOs (verbatim)

- [ ] Fix column-0 `<!-- END_GIT_DIFF -->` diff-skip boundary in `mcp-lint-server/server.py`
- [ ] Replace naive comma-splitting in `mcp-planner-server/server.py` `schedule_tasks` with bracket-aware splitting
- [ ] Scope passive `rule_violation` and `qa_rejection` scanning in `mcp-context-server/friction_sensor.py` to Execution Log and Verification Evidence
- [ ] Add RED-to-GREEN 4-category unit tests across lint, planner, and friction sensor test modules

#### Risk & Rollback (verbatim)

- **Risk:** Tightening diff-skip, bracket parsing, or friction-sensor regexes could miss a legitimate malformed task file or valid friction event.
- **Rollback plan:** Revert the scoped Python edits in `mcp-lint-server/server.py`, `mcp-planner-server/server.py`, and `mcp-context-server/friction_sensor.py` and re-run the test suite.

#### Verification Evidence (verbatim)

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_friction_sensor.py tests/test_mcp_servers.py -q`
- **Expected result:** All new and existing lint, planner, and friction sensor tests pass with exit code `0`.
- **Actual result:** _(To be filled during execution)_
- **Exit code:** _(To be filled during execution)_

---

### Source Task 544: Close Live Host Drift Smoke Blind Spots and Mid-Turn MCP SSE Restart Gap

**Original File:** `/home/mohammad/cognitive-lead-hq/tasks/backlog/544-host-drift-smoke-and-safe-mcp-restart.md` → `tasks/archive/544-host-drift-smoke-and-safe-mcp-restart.md` (after bundling)

**Title:** Close Live Host Drift Smoke Blind Spots and Mid-Turn MCP SSE Restart Gap

#### Goal (verbatim)

Extend `scripts/smoke_test_setup.py` to detect live host drift on Brain launchers, shell strategy, and stale orphan `web-shell*` copies (`F2`), and resolve mid-turn MCP SSE session invalidation (`Session not found`) caused by restarting live MCP servers during Path B global sync (`F3`).

#### Manager's Notes (verbatim)

- Seeded from the 2026-12-29 retrospective (`F2` + `F3`; evidence: `tasks/completed/541:43,44,86,88`, `scripts/smoke_test_setup.py:421-433,598-607`, `LLM.txt:1250-1258`).
- Evaluate stateless HTTP mode on loopback MCP servers vs deferring live MCP daemon restarts to post-closure host shell during discovery/design before choosing the cleanest fix.
- Boundary with Task 545 (O1 approved 2026-12-29): Task 545 retires skill-templates/brain-orchestration/ (248 -> 243 generated harness files) and removes retired BRAIN_* keys from .env.example and ~/.config/opencode/.env; keep smoke_test_setup.py drift checks dynamic (no hardcoded 248 or brain-orchestration requirement) and guard against retired BRAIN_* keys reappearing in .env.example.

#### Acceptance Criteria (verbatim)

- [ ] `scripts/smoke_test_setup.py` live host checks verify `~/.config/claude-brain/scripts/launch-brain.sh` (executable + `--disallowedTools "mcp__*"`), `~/.config/opencode/opencode-shell-strategy.md` parity, `~/.config/opencode-brain/` `cognitive-brain.md` parity, and absence of stale orphan `~/.config/opencode/scripts/web-shell*` copies.
- [ ] `LLM.txt` §U7, `.opencode/memory/workflows/global-install-upgrade.md`, and/or loopback MCP server HTTP transport prevent mid-turn `standalone SSE stream: Session not found` failures during T2 syncs.
- [ ] RED-to-GREEN unit tests pass in `tests/test_setup_smoke.py` and `tests/test_zed_acp.py`, and `smoke_test_setup.py --json` + `check_docs_sync.py` exit `0`.

#### Local TODOs (verbatim)

- [ ] Add live host drift checks in `scripts/smoke_test_setup.py` for Brain launcher, shell strategy, `opencode-brain`, and orphan `web-shell*` copies
- [ ] Design and document safe MCP restart / stateless transport strategy in `LLM.txt` §U7 and `.opencode/memory/workflows/global-install-upgrade.md`
- [ ] Add RED-to-GREEN unit tests in `tests/test_setup_smoke.py` and `tests/test_zed_acp.py`
- [ ] Verify `smoke_test_setup.py --json` and `check_docs_sync.py` exit `0`

#### Risk & Rollback (verbatim)

- **Risk:** Changing loopback MCP transport mode could affect existing OpenCode/Antigravity/Cursor/Grok/Gemini MCP clients if incompatible with SSE expectations.
- **Rollback plan:** Revert the transport or smoke-check edits and re-sync the affected host workflow doc; keep `smoke_test_setup.py` read-only.

#### Verification Evidence (verbatim)

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py tests/test_zed_acp.py -q`
- **Expected result:** All new and existing smoke/ACP tests pass with exit code `0`, and `smoke_test_setup.py --json` + `check_docs_sync.py` exit `0`.
- **Actual result:** _(To be filled during execution)_
- **Exit code:** _(To be filled during execution)_

---

### Source Task 545: Governance Deprecated Cleanup, Repo/Host Leftovers, Brain-Orchestration Retirement, and Pre-QA Checklist

**Original File:** `/home/mohammad/cognitive-lead-hq/tasks/backlog/545-governance-relay-purge-and-pre-qa-checklist.md` → `tasks/archive/545-governance-relay-purge-and-pre-qa-checklist.md` (after bundling)

**Title:** Governance Deprecated Cleanup, Repo/Host Leftovers, Brain-Orchestration Retirement, and Pre-QA Checklist

#### Goal (verbatim)

Execute the Manager-approved O1 cleanup and governance upgrade in one pass: (1) clean all 5 active repo leftover files including `.env.example`, (2) add a structured `Deprecated & Retired Artifacts Purge Rule` to `skill-templates/governance/templates/audit.md` and `SKILL.md` (`F6`) alongside the 3-point pre-QA edge-case checklist (`F7`), (3) retire `skill-templates/brain-orchestration/` and rebuild `system-prompt.md` plus all 8 harnesses (`248 -> 243` generated files), and (4) perform the Manager-approved T2 host cleanup of 7 retired `BRAIN_*` keys and 4 stale `.env.bak-*` files in `~/.config/opencode/` plus host `brain-orchestration` skill copies.

#### Manager's Notes (verbatim)

- Seeded from the 2026-12-29 retrospective (`F6` + `F7`) and expanded on 2026-12-29 after the complete 95/95-file (`835/835` docs) leftover audit (`context-reports/leftover-audit-governance-env.md`).
- Manager explicitly approved **O1** defaults (`Approved - update all backlogs then close today sprint`):
  - Retire and delete `skill-templates/brain-orchestration/SKILL.md` (0 runtime imports, 1 contract test, 20 auto-rebuilt harness copies).
  - Leave `docs/planner-mcp-plan.md:29` untouched as a frozen historical v1 snapshot.
  - Execute T2 host cleanup of `~/.config/opencode/.env` (7 retired `BRAIN_*` keys only; zero secret values read or printed; `0600` pre-edit backup), archive the 4 stale `.env.bak-*` files into `/home/mohammad/.local/state/cognitive-lead-backups/task-545-<utc>/` (`0700`/`0600`), and prune host `skills/brain-orchestration` copies while keeping all session daemons untouched.
- Downstream `governance` audit rule MUST auto-purge retired prose from active docs while requiring explicit Manager confirmation (plus `0600` backup for `.env`) before deleting downstream files or `.env` keys.

#### Acceptance Criteria (verbatim)

- [ ] `.env.example`, `zen-bridge/README.md`, `mcp-planner-server/README.md`, `AGENTS.md:24`, and `tests/conftest.py:6` contain zero retired `mcp-brain-bridge`, `brain_turn`, `relay_v2`, or `:8105` active references, while `docs/planner-mcp-plan.md`, `CHANGELOG.md`, `DECISIONS.md`, `tasks/completed/`, `tasks/archive/`, and negative tests stay intact.
- [ ] `skill-templates/governance/templates/audit.md` and `SKILL.md` enforce the `Deprecated & Retired Artifacts Purge Rule` covering retired prose auto-purge, Manager-confirmed deletion of retired files (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, `brain-orchestration`), and key-names-only `.env` audit with `0600` backup before Manager-confirmed key removal.
- [ ] `skill-templates/testing-verification/SKILL.md` and `prompts/fragments/personas/senior-programmer.md` enforce the 3-point pre-QA check: (1) grep live migrations/schemas for exact production index/constraint names, (2) fuzz TOML/JSON parsers with `bool`/`inf`/`list`/malformed inputs, (3) test keyboard shortcuts in hidden/Focus modes and `(pointer: coarse)` at `>= 860px`.
- [ ] `skill-templates/brain-orchestration/` and `tests/test_brain_orchestration_skill.py` are removed, `skill-templates/DECISIONS.md` records the retirement ADR, `tests/test_prompt_sync.py` asserts absence of `brain-orchestration`, and `system-prompt.md` plus all 8 harnesses rebuild cleanly with zero stale copies.
- [ ] Host `~/.config/opencode/.env` has a `0600` backup under `~/.local/state/cognitive-lead-backups/task-545-*`, loses exactly the 7 retired `BRAIN_*` keys while preserving all 8 active keys and mode `0600`, prints zero secret values, archives the 4 stale `.env.bak-*` files, removes host `skills/brain-orchestration` copies, and leaves all session daemons untouched.
- [ ] `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `check_docs_sync.py`, `smoke_test_setup.py --json`, and the full pytest suite (`tests/`) all exit `0`.

#### Local TODOs (verbatim)

- [ ] **Phase 1 (Repo `.env.example` & Active Leftovers):** Clean `.env.example:8-44,81-83` (drop retired `mcp-brain-bridge` block; update `#MCP_PORT=8105` -> `#MCP_PORT=8102`), `zen-bridge/README.md:65-69,78-79`, `mcp-planner-server/README.md:12`, `AGENTS.md:24`, and `tests/conftest.py:6`; preserve `docs/planner-mcp-plan.md:29` and all historical archives/ADRs/negative tests.
- [ ] **Phase 2 (Governance Deprecated Catalog + F7 Pre-QA Checklist):** Replace `skill-templates/governance/templates/audit.md:12` legacy ignore line and line `42` `brain-bridge` wording; add full `Deprecated & Retired Artifacts Purge Rule` (prose auto-purge + Manager-confirmed file and key-names-only `.env` cleanup) to `audit.md:40-43,436` and `skill-templates/governance/SKILL.md:12-23`; add the 3-point pre-QA edge-case checklist (`F7`) to `skill-templates/testing-verification/SKILL.md` and `prompts/fragments/personas/senior-programmer.md`.
- [ ] **Phase 3 (Retire `brain-orchestration` — O1):** Remove `skill-templates/brain-orchestration/SKILL.md`, `tests/test_brain_orchestration_skill.py`, and registry/doc entries in `prompts/fragments/07-agent_skills_registry.md`, `README.md:101`, and `skill-templates/README.md`; append a dated retirement ADR to `skill-templates/DECISIONS.md`; add a negative absence assertion to `tests/test_prompt_sync.py`; regenerate `system-prompt.md` and all 8 harnesses (`build_antigravity_plugin.py`), pruning any orphaned `harnesses/*/skills/brain-orchestration` dirs and updating any hardcoded `248` count refs to `243`.
- [ ] **Phase 4 (T2 Host `.env` & Skill Sync):** Create `/home/mohammad/.local/state/cognitive-lead-backups/task-545-<utc>/` (`0700`), copy `~/.config/opencode/.env` there at `0600` (zero values printed), strip ONLY the 7 retired keys (`BRAIN_DEBUG`, `BRAIN_HTTP_READ_TIMEOUT`, `BRAIN_MAX_TOKENS`, `BRAIN_OUTPUT_INLINE_MAX`, `BRAIN_REASONING_EFFORT`, `BRAIN_RISK_ROUTING_ENABLED`, `BRAIN_STAGE_TIERS`), verify via key-name diff that all 8 active keys (`NO_PROXY`, `no_proxy`, `TELEGRAM_*`, `ZEN_BRIDGE_*`) stay intact at mode `0600`, move the 4 `.env.bak-*` files into the backup dir, sync updated `governance`/prompt/agent files to host, and remove stale host `skills/brain-orchestration` dirs without touching session daemons.
- [ ] **Verification:** Run `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `check_docs_sync.py`, `smoke_test_setup.py --json`, and full pytest suite (`tests/`).

#### Risk & Rollback (verbatim)

- **Risk:** Mutating live `~/.config/opencode/.env` could leak or drop active Telegram/Zen Bridge credentials, or deleting `brain-orchestration` could leave orphaned harness copies or mismatched generated-file counts.
- **Rollback plan:** Restore `~/.config/opencode/.env` and `.env.bak-*` from `/home/mohammad/.local/state/cognitive-lead-backups/task-545-<utc>/` (mode `0600`), and revert repo commits then rerun `assemble_system_prompt.py` and `build_antigravity_plugin.py`.

#### Verification Evidence (verbatim)

- **Test command:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`
- **Expected result:** `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `check_docs_sync.py`, `smoke_test_setup.py --json`, key-name diff on `~/.config/opencode/.env` (`-7` retired `BRAIN_*` keys, `8/8` active keys preserved, mode `0600`), and full pytest suite all exit `0`.
- **Actual result:** _(To be filled during execution)_
- **Exit code:** _(To be filled during execution)_

---


## Bundled Checklist (All-or-Nothing)

> **QA Gate (all-or-nothing):** Every line below maps to one source acceptance criterion. If ANY line fails QA, the entire META is `QA_REJECTED` and returns to `in-progress`. Do not partially close.

- [x] [543] `mcp-lint-server/server.py:156-162` requires column-0 `<!-- END_GIT_DIFF -->` (after closing the injected diff fence) so unified-diff context lines (` <!-- END_GIT_DIFF -->`) never terminate the diff-skip region early or raise false `Unclosed code block detected.`.
- [x] [543] `mcp-planner-server/server.py:833` (`schedule_tasks`) splits assignments with a bracket-aware parser so multi-dependency specs like `id:2h:2027-01-05:[538,539,540]` work cleanly without breaking backward compatibility.
- [x] [543] `mcp-context-server/friction_sensor.py` restricts passive `rule_violation` and `qa_rejection` scans strictly to `## Execution Log & Reasoning` + `## Verification Evidence` (ignoring Goal/AC text) and recognizes `QA Rejection #` / `QA Round N Hotfix` markers alongside `VERDICT: QA_REJECTED`.
- [x] [543] RED-to-GREEN 4-category unit tests pass across `tests/test_mcp_lint_server.py` (or existing lint test module), `tests/test_planner_server.py` (or existing planner test module), and `tests/test_friction_sensor.py`.
- [x] [544] `scripts/smoke_test_setup.py` live host checks verify `~/.config/claude-brain/scripts/launch-brain.sh` (executable + `--disallowedTools "mcp__*"`), `~/.config/opencode/opencode-shell-strategy.md` parity, `~/.config/opencode-brain/` `cognitive-brain.md` parity, and absence of stale orphan `~/.config/opencode/scripts/web-shell*` copies.
- [x] [544] `LLM.txt` §U7, `.opencode/memory/workflows/global-install-upgrade.md`, and/or loopback MCP server HTTP transport prevent mid-turn `standalone SSE stream: Session not found` failures during T2 syncs.
- [x] [544] RED-to-GREEN unit tests pass in `tests/test_setup_smoke.py` and `tests/test_zed_acp.py`, and `smoke_test_setup.py --json` + `check_docs_sync.py` exit `0`.
- [x] [545] `.env.example`, `zen-bridge/README.md`, `mcp-planner-server/README.md`, `AGENTS.md:24`, and `tests/conftest.py:6` contain zero retired `mcp-brain-bridge`, `brain_turn`, `relay_v2`, or `:8105` active references, while `docs/planner-mcp-plan.md`, `CHANGELOG.md`, `DECISIONS.md`, `tasks/completed/`, `tasks/archive/`, and negative tests stay intact.
- [x] [545] `skill-templates/governance/templates/audit.md` and `SKILL.md` enforce the `Deprecated & Retired Artifacts Purge Rule` covering retired prose auto-purge, Manager-confirmed deletion of retired files (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, `brain-orchestration`), and key-names-only `.env` audit with `0600` backup before Manager-confirmed key removal.
- [x] [545] `skill-templates/testing-verification/SKILL.md` and `prompts/fragments/personas/senior-programmer.md` enforce the 3-point pre-QA check: (1) grep live migrations/schemas for exact production index/constraint names, (2) fuzz TOML/JSON parsers with `bool`/`inf`/`list`/malformed inputs, (3) test keyboard shortcuts in hidden/Focus modes and `(pointer: coarse)` at `>= 860px`.
- [x] [545] `skill-templates/brain-orchestration/` and `tests/test_brain_orchestration_skill.py` are removed, `skill-templates/DECISIONS.md` records the retirement ADR, `tests/test_prompt_sync.py` asserts absence of `brain-orchestration`, and `system-prompt.md` plus all 8 harnesses rebuild cleanly with zero stale copies.
- [x] [545] Host `~/.config/opencode/.env` has a `0600` backup under `~/.local/state/cognitive-lead-backups/task-545-*`, loses exactly the 7 retired `BRAIN_*` keys while preserving all 8 active keys and mode `0600`, prints zero secret values, archives the 4 stale `.env.bak-*` files, removes host `skills/brain-orchestration` copies, and leaves all session daemons untouched.
- [x] [545] `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `check_docs_sync.py`, `smoke_test_setup.py --json`, and the full pytest suite (`tests/`) all exit `0`.
- [x] Traceability: All 3 source tasks are archived with superseded-by marker and reachable via `git log --follow`

## Local TODOs

- [x] Step 1: Validate META bundle — confirm all 3 source requirements are captured verbatim below
- [x] Step 2: Implement unified changes covering all bundled tasks (single diff, single branch)
- [x] [543] Fix column-0 `<!-- END_GIT_DIFF -->` diff-skip boundary in `mcp-lint-server/server.py`
- [x] [543] Replace naive comma-splitting in `mcp-planner-server/server.py` `schedule_tasks` with bracket-aware splitting
- [x] [543] Scope passive `rule_violation` and `qa_rejection` scanning in `mcp-context-server/friction_sensor.py` to Execution Log and Verification Evidence
- [x] [543] Add RED-to-GREEN 4-category unit tests across lint, planner, and friction sensor test modules
- [x] [544] Add live host drift checks in `scripts/smoke_test_setup.py` for Brain launcher, shell strategy, `opencode-brain`, and orphan `web-shell*` copies
- [x] [544] Design and document safe MCP restart / stateless transport strategy in `LLM.txt` §U7 and `.opencode/memory/workflows/global-install-upgrade.md`
- [x] [544] Add RED-to-GREEN unit tests in `tests/test_setup_smoke.py` and `tests/test_zed_acp.py`
- [x] [544] Verify `smoke_test_setup.py --json` and `check_docs_sync.py` exit `0`
- [x] [545] **Phase 1 (Repo `.env.example` & Active Leftovers):** Clean `.env.example:8-44,81-83` (drop retired `mcp-brain-bridge` block; update `#MCP_PORT=8105` -> `#MCP_PORT=8102`), `zen-bridge/README.md:65-69,78-79`, `mcp-planner-server/README.md:12`, `AGENTS.md:24`, and `tests/conftest.py:6`; preserve `docs/planner-mcp-plan.md:29` and all historical archives/ADRs/negative tests.
- [x] [545] **Phase 2 (Governance Deprecated Catalog + F7 Pre-QA Checklist):** Replace `skill-templates/governance/templates/audit.md:12` legacy ignore line and line `42` `brain-bridge` wording; add full `Deprecated & Retired Artifacts Purge Rule` (prose auto-purge + Manager-confirmed file and key-names-only `.env` cleanup) to `audit.md:40-43,436` and `skill-templates/governance/SKILL.md:12-23`; add the 3-point pre-QA edge-case checklist (`F7`) to `skill-templates/testing-verification/SKILL.md` and `prompts/fragments/personas/senior-programmer.md`.
- [x] [545] **Phase 3 (Retire `brain-orchestration` — O1):** Remove `skill-templates/brain-orchestration/SKILL.md`, `tests/test_brain_orchestration_skill.py`, and registry/doc entries in `prompts/fragments/07-agent_skills_registry.md`, `README.md:101`, and `skill-templates/README.md`; append a dated retirement ADR to `skill-templates/DECISIONS.md`; add a negative absence assertion to `tests/test_prompt_sync.py`; regenerate `system-prompt.md` and all 8 harnesses (`build_antigravity_plugin.py`), pruning any orphaned `harnesses/*/skills/brain-orchestration` dirs and updating any hardcoded `248` count refs to `243`.
- [x] [545] **Phase 4 (T2 Host `.env` & Skill Sync):** Create `/home/mohammad/.local/state/cognitive-lead-backups/task-545-<utc>/` (`0700`), copy `~/.config/opencode/.env` there at `0600` (zero values printed), strip ONLY the 7 retired keys (`BRAIN_DEBUG`, `BRAIN_HTTP_READ_TIMEOUT`, `BRAIN_MAX_TOKENS`, `BRAIN_OUTPUT_INLINE_MAX`, `BRAIN_REASONING_EFFORT`, `BRAIN_RISK_ROUTING_ENABLED`, `BRAIN_STAGE_TIERS`), verify via key-name diff that all 8 active keys (`NO_PROXY`, `no_proxy`, `TELEGRAM_*`, `ZEN_BRIDGE_*`) stay intact at mode `0600`, move the 4 `.env.bak-*` files into the backup dir, sync updated `governance`/prompt/agent files to host, and remove stale host `skills/brain-orchestration` dirs without touching session daemons.
- [x] [545] **Verification:** Run `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `check_docs_sync.py`, `smoke_test_setup.py --json`, and full pytest suite (`tests/`).
- [x] Step 16: Verify all bundled checklist items and run lint_task_file + verification-before-completion
- [x] Step 17: Update CHANGELOG.md and record Verification Evidence

## Acceptance Criteria

- [x] [543] `mcp-lint-server/server.py:156-162` requires column-0 `<!-- END_GIT_DIFF -->` (after closing the injected diff fence) so unified-diff context lines (` <!-- END_GIT_DIFF -->`) never terminate the diff-skip region early or raise false `Unclosed code block detected.`.
- [x] [543] `mcp-planner-server/server.py:833` (`schedule_tasks`) splits assignments with a bracket-aware parser so multi-dependency specs like `id:2h:2027-01-05:[538,539,540]` work cleanly without breaking backward compatibility.
- [x] [543] `mcp-context-server/friction_sensor.py` restricts passive `rule_violation` and `qa_rejection` scans strictly to `## Execution Log & Reasoning` + `## Verification Evidence` (ignoring Goal/AC text) and recognizes `QA Rejection #` / `QA Round N Hotfix` markers alongside `VERDICT: QA_REJECTED`.
- [x] [543] RED-to-GREEN 4-category unit tests pass across `tests/test_mcp_lint_server.py` (or existing lint test module), `tests/test_planner_server.py` (or existing planner test module), and `tests/test_friction_sensor.py`.
- [x] [544] `scripts/smoke_test_setup.py` live host checks verify `~/.config/claude-brain/scripts/launch-brain.sh` (executable + `--disallowedTools "mcp__*"`), `~/.config/opencode/opencode-shell-strategy.md` parity, `~/.config/opencode-brain/` `cognitive-brain.md` parity, and absence of stale orphan `~/.config/opencode/scripts/web-shell*` copies.
- [x] [544] `LLM.txt` §U7, `.opencode/memory/workflows/global-install-upgrade.md`, and/or loopback MCP server HTTP transport prevent mid-turn `standalone SSE stream: Session not found` failures during T2 syncs.
- [x] [544] RED-to-GREEN unit tests pass in `tests/test_setup_smoke.py` and `tests/test_zed_acp.py`, and `smoke_test_setup.py --json` + `check_docs_sync.py` exit `0`.
- [x] [545] `.env.example`, `zen-bridge/README.md`, `mcp-planner-server/README.md`, `AGENTS.md:24`, and `tests/conftest.py:6` contain zero retired `mcp-brain-bridge`, `brain_turn`, `relay_v2`, or `:8105` active references, while `docs/planner-mcp-plan.md`, `CHANGELOG.md`, `DECISIONS.md`, `tasks/completed/`, `tasks/archive/`, and negative tests stay intact.
- [x] [545] `skill-templates/governance/templates/audit.md` and `SKILL.md` enforce the `Deprecated & Retired Artifacts Purge Rule` covering retired prose auto-purge, Manager-confirmed deletion of retired files (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, `brain-orchestration`), and key-names-only `.env` audit with `0600` backup before Manager-confirmed key removal.
- [x] [545] `skill-templates/testing-verification/SKILL.md` and `prompts/fragments/personas/senior-programmer.md` enforce the 3-point pre-QA check: (1) grep live migrations/schemas for exact production index/constraint names, (2) fuzz TOML/JSON parsers with `bool`/`inf`/`list`/malformed inputs, (3) test keyboard shortcuts in hidden/Focus modes and `(pointer: coarse)` at `>= 860px`.
- [x] [545] `skill-templates/brain-orchestration/` and `tests/test_brain_orchestration_skill.py` are removed, `skill-templates/DECISIONS.md` records the retirement ADR, `tests/test_prompt_sync.py` asserts absence of `brain-orchestration`, and `system-prompt.md` plus all 8 harnesses rebuild cleanly with zero stale copies.
- [x] [545] Host `~/.config/opencode/.env` has a `0600` backup under `~/.local/state/cognitive-lead-backups/task-545-*`, loses exactly the 7 retired `BRAIN_*` keys while preserving all 8 active keys and mode `0600`, prints zero secret values, archives the 4 stale `.env.bak-*` files, removes host `skills/brain-orchestration` copies, and leaves all session daemons untouched.
- [x] [545] `assemble_system_prompt.py --check`, `build_antigravity_plugin.py --check`, `check_docs_sync.py`, `smoke_test_setup.py --json`, and the full pytest suite (`tests/`) all exit `0`.
- [x] Traceability: All 3 source tasks are archived with superseded-by marker and reachable via `git log --follow`

## Verification Evidence

- **Repo & harness checks (fresh after QA Round 1 Hotfix):**
  - `python3 scripts/prompt-build/assemble_system_prompt.py --check` -> `check: system-prompt.md is current` (exit `0`)
  - `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (243 generated files, 8 harnesses)` (exit `0`)
  - `python3 scripts/check_docs_sync.py` -> `docs-sync: OK` (exit `0`)
  - `python3 scripts/smoke_test_setup.py --json` -> `ok: true` (exit `0`)
  - `diff -q mcp-context-server/friction_sensor.py "$HOME/.config/opencode/mcp-context-server/friction_sensor.py"` -> exit `0`
- **Pytest (RTK-first, fresh full suite exit `0`):**
  - `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` -> `920 passed, 176 warnings in 141.95s (0:02:21)` (exit `0`)
- **T2 Host cleanup (secret-safe, zero daemon restarts — verified in Phase 4, not re-run in hotfix):**
  - Backup dir: `/home/mohammad/.local/state/cognitive-lead-backups/task-545-20261229T170139Z` (mode `700`), `.env.pre-cleanup` (mode `600`), 4 `.env.bak-*` moved and set `0600`.
  - Key-name diff on `~/.config/opencode/.env`: removed exact 7 retired `BRAIN_*` keys (`BRAIN_DEBUG`, `BRAIN_HTTP_READ_TIMEOUT`, `BRAIN_MAX_TOKENS`, `BRAIN_OUTPUT_INLINE_MAX`, `BRAIN_REASONING_EFFORT`, `BRAIN_RISK_ROUTING_ENABLED`, `BRAIN_STAGE_TIERS`); preserved 8/8 active keys (`NO_PROXY`, `TELEGRAM_API_HASH`, `TELEGRAM_API_ID`, `TELEGRAM_SESSION_STRING_PERSONAL`, `TELEGRAM_SESSION_STRING_WORK`, `ZEN_BRIDGE_NO_PROXY`, `ZEN_BRIDGE_UPSTREAM_TIMEOUT`, `no_proxy`) at mode `600`. Zero secret values read or printed.
  - Antigravity plugin: `agy plugin validate --strict harnesses/cognitive-lead-agy` passed (`skills 26 · agents 3 · rules 1 · hooks 1 · mcpServers 7`); `agy plugin install harnesses/cognitive-lead-agy` succeeded.
  - All 4 host `skills/brain-orchestration` dirs removed.
- **Archive traceability note:** Tasks `543`, `544`, `545` are staged as `RM tasks/backlog/54*.md -> tasks/archive/54*.md` with `**Superseded-By:** 546-retrospective-hardening-host-drift-smoke-and-governance-cleanup` headers (prior `git log --follow` empty because the sources were untracked prior to archiving).
- **Deferred Manager post-closure restart command (NOT executed mid-turn):**
  - `systemctl --user restart mcp-lint mcp-context mcp-memory mcp-planner && sleep 2 && systemctl --user is-active mcp-lint mcp-context mcp-memory mcp-planner`

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `verification-before-completion` applied and evidence recorded

## Risk & Rollback

- **Risk:** Checklist omission — mitigated by verbatim copy + SHA-length comparison of source AC vs bundled checklist; script fails if mismatch >0.
- **Risk:** Mega-diff >400 LOC unreviewable — warning emitted; Manager should split if >400.
- **Risk:** Accidental purge — mitigation: only `git mv` to archive, never `git rm`; purge blocked until META reaches `tasks/completed/`.
- **Rollback plan:** `git mv tasks/archive/<id>-*.md tasks/backlog/<id>-*.md` for each superseded [543, 544, 545], remove Superseded-By footer, delete or archive `tasks/backlog/546-retrospective-hardening-host-drift-smoke-and-governance-cleanup.md` as abandoned. No HQ code beyond bundler is affected.

---

## Execution Log & Reasoning

### Brainstorming Selection Reference (O1 Hybrid)

- `Brainstorm: required — cross-disciplinary MCP transport, T2 zero-secret host cleanup, and all-or-nothing META tradeoffs.`
- **Winning option (`O1` — Defense-in-Depth Hybrid):** Enable `stateless_http=True` (configurable via `MCP_STATELESS_HTTP`, default `1`) on the 4 in-repo Python FastMCP servers (`mcp-context-server`, `mcp-lint-server`, `mcp-memory-server`, `mcp-planner-server`) AND defer all live `mcp-*` daemon restarts to the Manager's post-closure host shell in `LLM.txt` §U7 and `.opencode/memory/workflows/global-install-upgrade.md`.
- **Deciding tradeoffs:** `T1` (survives post-upgrade restarts across already-open IDE/OpenCode clients), `T2` (zero mid-turn `Session not found` failures during Hands T2 syncs), `T3` (instant rollback via `MCP_STATELESS_HTTP=0` systemd override).
- **Why losers lost:** `O2` (defer restarts only) leaves open IDEs vulnerable to post-upgrade restarts; `O3` (restart mid-turn with stateless HTTP only) breaks stateful `mcp-browser` / `mcp-telegram` sessions mid-turn.
- **Stack skill fallback skip record:** repo root `/home/mohammad/cognitive-lead-hq`, marker scan list `pyproject.toml, package.json`, matched stack skills `[]`, reason phrase `platform MCP and tooling repository with no product framework slice`.
- **Decisions recorded:** D1 (`O1` hybrid), D2 (`<system_version>` stays `10.0.2`), D3 (T2 host sync + zero-secret `.env` cleanup with `0600` backup and zero mid-turn restarts), D4 (`546:3h:2026-12-30`).

### QA Round 1 Hotfix

- **F1 (Fresh full-suite evidence):** Re-ran all 5 verification gates fresh after hotfix edits; `rtk test ... python -m pytest tests/ -q` exited `0` (`920 passed, 176 warnings in 141.95s`).
- **F2 (CommonMark backtick-fence tracking):** Replaced naive `in_fence` boolean toggling in `mcp-context-server/friction_sensor.py` `_iter_audit_section_lines` with `_FENCE_OPEN_RE` / `_FENCE_CLOSE_RE` fence-length tracking so inline prose starting with triple backticks and 4-tick fenced blocks cannot blind execution-log scanning; synced updated `friction_sensor.py` to `~/.config/opencode/mcp-context-server/friction_sensor.py` (`diff -q` exit `0`, zero daemon restarts).
- **F3 (Independent Verification Evidence capture):** Added `test_friction_verification_evidence_qa_rejection_hash_captured_independently` in `tests/test_friction_sensor.py` asserting `QA Rejection #1` strictly inside `## Verification Evidence` records at `:7` in both `scan_task_execution_log_for_friction` and `build_retrospective_digest_data`.
- **F4 (Retired `.env.example` key regex + missing-file drift cases):** Replaced the hardcoded `retired_tokens` list in `scripts/smoke_test_setup.py` with `re.compile(r"^\s*#?\s*(BRAIN_[A-Z0-9_]+|COGNITIVE_MODE)\s*=")` plus retired substrings (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `MCP_PORT=8105`), and added missing-file assertions for `claude_host`, `strat_host`, and `brain_primary` plus commented `#BRAIN_STAGE_TIERS=fast` / `#BRAIN_MAX_TOKENS=8192` cases in `tests/test_setup_smoke.py`.
- **F5 (Stateless `tools/list` assertion):** Strengthened `test_planner_stateless_http_survives_simulated_restart` in `tests/test_planner_server.py` with `"schedule_tasks" in r2.text` and `'"error"' not in r2.text`. **Evidence note on `GET /mcp` 405:** In locked `mcp 1.30.0`, `StreamableHTTPSessionManager._handle_stateless_request` creates a fresh `StreamableHTTPServerTransport(mcp_session_id=None)` for `GET /mcp` and opens a live `text/event-stream` SSE response instead of returning `405` (confirmed by inspecting `mcp.server.streamable_http` / `streamable_http_manager` and observing `TestClient.get` / `stream` block to timeout). Removed the blocking `GET /mcp` call and documented this exact SDK contract in the test.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.env.example b/.env.example
index c6ed789..06a9c70 100644
--- a/.env.example
+++ b/.env.example
@@ -4,45 +4,6 @@
 # `~/.config/opencode/.env` for the supervised services. Every key below is
 # read by live code; a commented key shows its code default.

-# ---------------------------------------------------------------------------
-# Brain bridge (mcp-brain-bridge) — manual | relay
-# ---------------------------------------------------------------------------
-
-# Cognitive mode override. Unset falls back to
-# `<project_root>/.opencode/cognitive-mode.json`. Accepted live values are
-# `manual` and `relay`. Legacy `automatic`, invalid values, and malformed
-# config fail closed to `manual`.
-#COGNITIVE_MODE=manual
-
-# Relay viewer origin. Loopback hosts only. Default: http://127.0.0.1:8110
-#BRAIN_VIEWER_URL=http://127.0.0.1:8110
-# Relay Bearer token. When set, this overrides the token file. Never commit it.
-#BRAIN_VIEWER_TOKEN=
-# Token file path. Default: ~/.config/opencode/brain-viewer-relay.token
-# The file must be a non-symlink with mode 0600.
-#BRAIN_VIEWER_TOKEN_FILE=
-# Relay wait bound in seconds. A timeout does not cancel the live Brain turn.
-# Default: 900
-#BRAIN_RELAY_TIMEOUT_S=900
-# Relay prompt cap in characters after the user prompt. Default: 400000
-#BRAIN_RELAY_MAX_PROMPT_CHARS=400000
-
-# Context attachment caps, chars. Blank or unset uses the code default.
-#BRAIN_TASK_ATTACH_CAP=60000
-#BRAIN_TASK_DIFF_CAP=200000
-#BRAIN_CTX_PER_FILE_CAP=150000
-#BRAIN_CTX_TOTAL_CAP=400000
-# Inline cap for a brain_turn result. Oversized payloads return a pointer.
-# Default: 50000
-#BRAIN_OUTPUT_INLINE_MAX=50000
-
-# Project and workspace roots. Blank = resolved per project.
-#BRAIN_PROJECT_ROOT=
-#BRAIN_WORKSPACE_ROOT=
-
-# Per-turn debug chatter on stderr. Default: off
-#BRAIN_DEBUG=1
-
 # ---------------------------------------------------------------------------
 # zen-bridge (loopback provider bridge, 127.0.0.1:8081)
 # ---------------------------------------------------------------------------
@@ -80,7 +41,8 @@

 #MCP_TRANSPORT=http
 #MCP_HOST=127.0.0.1
-#MCP_PORT=8105
+#MCP_PORT=8102
+#MCP_STATELESS_HTTP=1

 # ---------------------------------------------------------------------------
 # Planner (mcp-planner-server)
diff --git a/.opencode/memory/workflows/global-install-upgrade.md b/.opencode/memory/workflows/global-install-upgrade.md
index 9997b99..1a41fd0 100644
--- a/.opencode/memory/workflows/global-install-upgrade.md
+++ b/.opencode/memory/workflows/global-install-upgrade.md
@@ -10,16 +10,16 @@ The shipped Brain prompt is one unified `system-prompt.md` at `v10.0.2`. Dual pr

 1. Repo-to-Global Split. Repo `opencode.json` has permissions only. Global `~/.config/opencode/opencode.json` has 7 `type: "remote"` loopback URLs on `8101`-`8103` and `8106`-`8109`. `browser_run_code_unsafe` stays denied.

-2. OpenCode (`~/.config/opencode/`). Sync all MCP servers, `mcp-common`, `mcp-planner-server` (`+ static/`), `mcp-browser-server` (`npm install --no-package-lock && npx playwright install chromium`), `zen-bridge`, and `scripts/`. Keep 27 skills: prune retired directories and remove `README.md`/`DECISIONS.md`. Keep 2 agents (`cognitive-executor.md`, `cognitive-discovery.md`). Sync only unified `system-prompt.md`. Prune `system-prompt.manual.md` and `build/stage-prompts/`. Also prune `~/.config/claude-brain/prompts/system-prompt.manual.md`. Keep retired `mcp-brain-bridge`, `brain-viewer-relay.token`, `mcp-brain.service`, and `~/.agents/skills/` absent. Run `uv sync --frozen` before restart.
+2. OpenCode (`~/.config/opencode/`). Sync all MCP servers, `mcp-common`, `mcp-planner-server` (`+ static/`), `mcp-browser-server` (`npm install --no-package-lock && npx playwright install chromium`), `zen-bridge`, and `scripts/`. Keep 26 skills: prune retired directories and remove `README.md`/`DECISIONS.md`. Keep 2 agents (`cognitive-executor.md`, `cognitive-discovery.md`). Sync only unified `system-prompt.md`. Prune `system-prompt.manual.md` and `build/stage-prompts/`. Also prune `~/.config/claude-brain/prompts/system-prompt.manual.md`. Keep retired `mcp-brain-bridge`, `brain-viewer-relay.token`, `mcp-brain.service`, and `~/.agents/skills/` absent. Run `uv sync --frozen` before restart.

-3. Antigravity. Run `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `agy plugin install` (27 skills, 3 agents, 7 MCPs). Preserve `settings.json`.
+3. Antigravity. Run `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and `agy plugin install` (26 skills, 3 agents, 7 MCPs). Preserve `settings.json`.

-4. Cursor (`~/.cursor/`) and Grok (`~/.grok/`). Prune retired skills and sync 28 skills, hooks, agents, and rules. Preserve `~/.cursor/cli-config.json` and `~/.grok/config.toml`, including `[compat.cursor] hooks = false`.
+4. Cursor (`~/.cursor/`) and Grok (`~/.grok/`). Prune retired skills and sync 27 skills, hooks, agents, and rules. Preserve `~/.cursor/cli-config.json` and `~/.grok/config.toml`, including `[compat.cursor] hooks = false`.

-5. Gemini CLI. Sync `GEMINI.md`. Keep the extension link `~/.gemini/extensions/cognitive-lead-gemini` (28 skills). Remove duplicate `~/.gemini/{skills,agents,policies/zac.toml}`.
+5. Gemini CLI. Sync `GEMINI.md`. Keep the extension link `~/.gemini/extensions/cognitive-lead-gemini` (27 skills). Remove duplicate `~/.gemini/{skills,agents,policies/zac.toml}`.

-6. Systemd. 15 units under `services/`, including `mcp-browser`, `acp-*`, `zen-bridge`, `brain-viewer`, `web-shell`, and `code-server`. Sync units, `daemon-reload`, and restart in order. After the restart block, wait `sleep 2` before the `:8081`, `:8108`, and `:8110` health checks. Never restart the self ACP daemon or OpenCode mid-turn. Verify with `diff -rq` and `is-active`.
+6. Systemd. 15 units under `services/`, including `mcp-browser`, `acp-*`, `zen-bridge`, `brain-viewer`, `web-shell`, and `code-server`. Sync units and `daemon-reload`. Defer all live `mcp-*` daemon restarts to the Manager's post-closure host shell during Hands T2 syncs (never restart mid-turn; prevents `standalone SSE stream: Session not found`). The 4 in-repo Python MCP singletons default to `stateless_http=True` (`MCP_STATELESS_HTTP=1`) so already-open IDE/OpenCode clients survive post-closure restarts cleanly. After the post-closure restart block, wait `sleep 2` before the `:8081`, `:8108`, and `:8110` health checks. Never restart the self ACP daemon or OpenCode mid-turn. Verify with `diff -rq` and `is-active`.

 7. Prompt-only Brain profiles. Sync `~/.config/opencode-brain/`, `~/.config/claude-brain/` (`chmod +x launch-brain.sh`), `~/.config/claude-brain/prompts/brain.md`, `~/.config/grok-brain/`, `~/.grok/agents/cognitive-brain.md`, and `~/.cursor/agents/cognitive-brain.md`. Never copy `cognitive-brain.md` into `~/.config/opencode/agents/`.

-Hands boundary: by default Hands runs repo preflight and read-only drift verification. With explicit Manager T2 approval (Approved on a global-sync plan), Hands may execute Path B host-dir file sync, dependency sync, plugin install, unit sync, and non-session daemon restarts while preserving all live credentials/configs and ZAC; brain-viewer.service, web-shell.service, code-server.service, self-ACP/OpenCode restarts, and OS reboot still execute from the Manager's host shell, never mid-turn.
+Hands boundary: by default Hands runs repo preflight and read-only drift verification. With explicit Manager T2 approval (Approved on a global-sync plan), Hands may execute Path B host-dir file sync, dependency sync, plugin install, and unit sync while preserving all live credentials/configs and ZAC; all live `mcp-*` daemon restarts (deferred to post-closure host shell to prevent mid-turn `Session not found`), `brain-viewer.service`, `web-shell.service`, `code-server.service`, self-ACP/OpenCode restarts, and OS reboot execute from the Manager's host shell, never mid-turn.
diff --git a/AGENTS.md b/AGENTS.md
index ed93d83..58d9ae7 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -21,7 +21,7 @@ This repository is the **Single Source of Truth** for the unified multi-harness
 - Run custom context MCP: `mcp-context-server/.venv/bin/python mcp-context-server/server.py`
 - Format Markdown: `npx prettier --write "**/*.md"`
 - Canonical pytest: `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`
-- Targeted `mcp-brain-bridge/.venv` runs get an ABI-matched `pathspec` fallback from `tests/conftest.py`.
+- Targeted sibling service `.venv` runs (for example `mcp-planner-server/.venv`) get an ABI-matched `pathspec` fallback from `tests/conftest.py`.

 ## Actionable Guardrails (Do's & Don'ts)

diff --git a/CHANGELOG.md b/CHANGELOG.md
index 22ae7c0..702bd7a 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -13,6 +13,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- Completed META Task 546 (bundling Tasks 543, 544, and 545): hardened column-0 `<!-- END_GIT_DIFF -->` and injected diff-fence tracking in `mcp-lint-server/server.py`, replaced naive comma-splitting with bracket-aware `_split_assignments` in `mcp-planner-server/server.py` `schedule_tasks`, scoped passive friction scans in `mcp-context-server/friction_sensor.py` to `## Execution Log & Reasoning` (incl. legacy/subheadings) and `## Verification Evidence` while matching `QA Rejection #` / `QA Round N Hotfix`, enabled `stateless_http=True` (`MCP_STATELESS_HTTP=1` default) on all 4 in-repo Python FastMCP servers while deferring live `mcp-*` daemon restarts to the Manager's post-closure host shell in `LLM.txt` §U7 and `.opencode/memory/workflows/global-install-upgrade.md`, added `check_host_drift` plus `.env.example` retired-key and `brain-orchestration` absence checks to `scripts/smoke_test_setup.py`, cleaned all 5 active repo leftover files (`.env.example`, `zen-bridge/README.md`, `mcp-planner-server/README.md`, `AGENTS.md`, `tests/conftest.py`), added the portable `Deprecated & Retired Artifacts Purge Rule` to `skill-templates/governance/` and the 3-point Pre-QA Edge-Case Self-Check to `skill-templates/testing-verification/SKILL.md` and `prompts/fragments/personas/senior-programmer.md`, retired `skill-templates/brain-orchestration/` (`27 -> 26` HQ skills, `28 -> 27` Cursor/Grok/Gemini skills, `248 -> 243` generated harness files, `ADR-016`), and executed Manager-approved T2 zero-secret cleanup of `~/.config/opencode/.env` (`-7` retired `BRAIN_*` keys, `8/8` active keys preserved, mode `0600`, `0700` backup dir, 4 `.env.bak-*` archived, 4 host `skills/brain-orchestration` dirs removed, zero mid-turn daemon restarts) (Task 546).
 - Completed final `LLM.txt` Path B host global sync and drift audit under explicit Manager T2 approval (`Option O1`): backed up 6 target files at mode `0600` (`0700` dir), synced the 4 drifted host files (`~/.config/opencode/opencode-shell-strategy.md`, both `~/.config/opencode-brain/` `cognitive-brain.md` copies, and executable `~/.config/claude-brain/scripts/launch-brain.sh`), removed 2 stale orphan `web-shell*` copies from `~/.config/opencode/scripts/`, restarted only the 7 non-session systemd user units (`zen-bridge`, `mcp-lint`, `mcp-context`, `mcp-memory`, `mcp-planner`, `mcp-browser`, `mcp-telegram`) to `NRestarts=0` while keeping `brain-viewer.service` and all 7 other protected session daemons untouched, and aligned `.opencode/memory/workflows/global-install-upgrade.md` to `7` MCPs and `15` units with retired `mcp-brain.service` / `8105` / `brain_turn` references removed (Task 541).
 - Simplified the unified platform to one direct supervised workflow across `system-prompt.md`, `prompts/`, `agents/`, `AGENTS.md`, `skill-templates/`, `LLM.txt`, `docs/`, and all 8 regenerated `harnesses/` bundles (reducing HQ MCP servers from `8` to `7`, retiring port `8105` alongside `8104`, and replacing `check_relay_hygiene` with `check_retired_relay_absent` in `scripts/smoke_test_setup.py`). Kept `brain-viewer` SQLite compatibility by retaining additive legacy columns/tables untouched on open (zero `DROP TABLE`/`DROP COLUMN`) while removing all relay keys from API responses, removed unused `--with 'httpx>=0.27'` from `services/brain-viewer.service` and `docs/brain-viewer.md`, and executed Manager-approved T2 host leftover cleanup and sync without restarting `brain-viewer.service` (Task 539).
 - Enabled per-project relay mode for `cognitive-lead-hq` and folded the full setup/harness/ACP/docs/smoke-test audit fixes: removed the `AGENTS.md` manual-only `override.conf` rule, set `.opencode/cognitive-mode.json` to `"mode": "relay"`, updated `test_cognitive_mode_config_is_manual_by_default`, fixed the live `acp-grok.service` crash-loop by dropping `--agent` from `scripts/acp-hands.sh` (verified `ActiveState=active`, `NRestarts=0` after 12,118 restarts), added fail-closed `_agy_brain_env` and explicit `cursor` exclusion test in `brain-viewer/acp_bridge.py`, fixed `services/brain-viewer.service` NVM pin and `services/mcp-brain.service` `WorkingDirectory`, resolved multi-project attachment labels against explicit `project_root` in `mcp-brain-bridge/server.py`, updated `capability.py` (`browser_`, 11 planner tools, 3 missing stages), fixed `web`/`blowsh` 960s timeouts across harnesses, upgraded OpenCode template to V2 `mcp.servers`, added `[features] cursor_hook_entries = false` to Grok template, added `--disallowedTools "mcp__*"` to Claude Brain launcher, fixed symlinked Gemini extension lookup in `scripts/shell-aliases.sh`, removed stale `automatic` and `~/.gemini/skills/` references, regenerated all 8 harnesses, synced `LLM.txt`/docs/`DECISIONS.md`, extended `scripts/check_docs_sync.py` to scan `.sh`/`.service`, added `scripts/smoke_test_setup.py` + `tests/test_setup_smoke.py`, and executed Manager-approved T2 global sync (Task 532).
diff --git a/LLM.txt b/LLM.txt
index a9f6ba4..2c13c96 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -1029,7 +1029,7 @@ if command -v agy >/dev/null; then
 fi
 ```

-`--check` must report 248 generated files across 8 harnesses.
+`--check` must report 243 generated files across 8 harnesses.

 ### U2. OpenCode V2 Binary (Optional) and Core Global Servers

@@ -1255,7 +1255,7 @@ fi
 sleep 2
 ```

-Wait two seconds after the restart block so U8 health checks do not race unit startup. By default Hands runs repo preflight and read-only drift verification. With explicit Manager T2 approval (Approved on a global-sync plan), Hands may execute Path B host-dir file sync, dependency sync, plugin install, unit sync, and non-session daemon restarts while preserving all live credentials/configs and ZAC; `brain-viewer.service`, `web-shell.service`, `code-server.service`, self-ACP/OpenCode restarts, and OS reboot still execute from the Manager's host shell.
+Wait two seconds after the restart block so U8 health checks do not race unit startup. By default Hands runs repo preflight and read-only drift verification. With explicit Manager T2 approval (Approved on a global-sync plan), Hands may execute Path B host-dir file sync, dependency sync, plugin install, and unit sync while preserving all live credentials/configs and ZAC. During a Hands-executed T2 sync, **all live `mcp-*` daemon restarts (`mcp-lint`, `mcp-context`, `mcp-memory`, `mcp-planner`, `mcp-browser`, `mcp-telegram`) MUST be deferred to the Manager's post-closure host shell** alongside `brain-viewer.service`, `web-shell.service`, `code-server.service`, self-ACP/OpenCode restarts, and OS reboot so no mid-turn `standalone SSE stream: Session not found` failures occur on either stateless Python MCPs or stateful `mcp-browser`/`mcp-telegram`. The 4 in-repo Python MCP singletons (`mcp-lint`, `mcp-context`, `mcp-memory`, `mcp-planner`) default to `stateless_http=True` (`MCP_STATELESS_HTTP=1`, override `0` for instant stateful rollback) so already-open IDE/OpenCode clients survive post-closure restarts cleanly.

 Copying a unit file must not replace `~/.config/systemd/user/*.service.d/override.conf`.

@@ -1276,14 +1276,14 @@ test ! -e ~/.config/systemd/user/mcp-brain.service
 diff -q "$REPO_ROOT/agents/cognitive-executor.md" ~/.config/opencode/agents/cognitive-executor.md
 diff -q "$REPO_ROOT/agents/cognitive-discovery.md" ~/.config/opencode/agents/cognitive-discovery.md
 diff -q "$REPO_ROOT/mcp-context-server/friction_sensor.py" ~/.config/opencode/mcp-context-server/friction_sensor.py
-test "$(ls -1d ~/.config/opencode/skills/*/ | wc -l)" -eq 27
+test "$(ls -1d ~/.config/opencode/skills/*/ | wc -l)" -eq 26
 test "$(ls ~/.config/opencode/agents/*.md | wc -l)" -eq 2
 test ! -e "$HOME/.agents/skills"
 if [ -d "$HOME/.cursor/skills" ]; then
-  test "$(ls -1d ~/.cursor/skills/*/ | wc -l)" -eq 28
+  test "$(ls -1d ~/.cursor/skills/*/ | wc -l)" -eq 27
 fi
 if [ -d "$HOME/.grok/skills" ]; then
-  test "$(ls -1d ~/.grok/skills/*/ | wc -l)" -eq 28
+  test "$(ls -1d ~/.grok/skills/*/ | wc -l)" -eq 27
 fi
 systemctl --user is-active zen-bridge mcp-lint mcp-context mcp-memory mcp-planner mcp-browser
 if [ -f "$HOME/.config/opencode/mcp-telegram-server/main.py" ]; then
@@ -1300,7 +1300,7 @@ if [ "$CLONED_TMP" = "1" ]; then
 fi
 ```

-When Cursor, Grok, or Gemini is installed, its skill count must be 28. `NRestarts` must be `0`. Health endpoints must return `200`.
+When Cursor, Grok, or Gemini is installed, its skill count must be 27. `NRestarts` must be `0`. Health endpoints must return `200`.

 ---

diff --git a/README.md b/README.md
index 8f89d85..89c4a9b 100644
--- a/README.md
+++ b/README.md
@@ -73,7 +73,7 @@ cognitive-lead-hq/
 ├── agents/                 # Canonical Hands personas (cognitive-executor, cognitive-discovery)
 ├── brain-viewer/           # Loopback ACP Brain Chat bridge + responsive web UI
 ├── docs/                   # Architecture, conventions, harness guides, and runbooks
-├── harnesses/              # Generated multi-harness bundles (8 targets, 248 files, never hand-edited)
+├── harnesses/              # Generated multi-harness bundles (8 targets, 243 files, never hand-edited)
 ├── mcp-browser-server/     # Local headless Chromium UI/a11y QA MCP (:8109)
 ├── mcp-common/             # Shared stdlib .env & configuration utilities
 ├── mcp-context-server/     # AST/tree-sitter graph, hybrid fastembed+RRF, 19 tools (:8102)
@@ -83,7 +83,7 @@ cognitive-lead-hq/
 ├── prompts/                # Fragment sources assembled into system-prompt*.md
 ├── scripts/                # Build, harness sync, ACP daemon, and shell-alias scripts
 ├── services/               # 16 systemd --user units, launchd plists, and Windows templates
-├── skill-templates/        # 27 canonical reusable skills synced to all harnesses
+├── skill-templates/        # 26 canonical reusable skills synced to all harnesses
 ├── tasks/                  # Decentralized Kanban truth (backlog, in-progress, qa, completed, archive)
 ├── tests/                  # Pytest + Node VM regression suite
 ├── tools/                  # Prompt Composer and helper assets
@@ -92,13 +92,13 @@ cognitive-lead-hq/

 ---

-## Complete 27-Skill Agent Registry
+## Complete 26-Skill Agent Registry

-All **27** canonical skills live in `skill-templates/` and sync into **28** global skill directories for Cursor, Grok, and Gemini CLI (27 HQ skills + `cognitive-executor`).
+All **26** canonical skills live in `skill-templates/` and sync into **27** global skill directories for Cursor, Grok, and Gemini CLI (26 HQ skills + `cognitive-executor`).

 | Category                     | Skills                                                                                                                                                                                     |
 | ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
-| **Workflow & Governance**    | `brain-orchestration`, `code-search`, `doc-coauthoring`, `github`, `governance`, `kanban-lifecycle`, `project-memory`, `prompt-refactor`, `testing-verification`, `versioning-and-release` |
+| **Workflow & Governance**    | `code-search`, `doc-coauthoring`, `github`, `governance`, `kanban-lifecycle`, `project-memory`, `prompt-refactor`, `testing-verification`, `versioning-and-release` |
 | **Operations & Tooling**     | `blowsh`, `browser-qa`, `database-migration`, `debug-instrumentation`, `design-md`, `telegram-suite`                                                                                       |
 | **Backend & APIs**           | `flask-python`, `nestjs-prisma-vertical`, `node-hexagonal-api`, `python-fastapi`, `spring-boot`                                                                                            |
 | **Frontend, Mobile & GenUI** | `android-kotlin`, `nextjs`, `openui`, `react-native-expo`, `react-vite`, `vue-nuxt`                                                                                                        |
@@ -107,7 +107,7 @@ All **27** canonical skills live in `skill-templates/` and sync into **28** glob

 ## Multi-Harness Generation & Shell Launchers

-`agents/*.md` and `skill-templates/*/` are the single editable source of truth. Run `python3 scripts/build_antigravity_plugin.py` to regenerate `harnesses/` (`--check` verifies 248 generated files across 8 harnesses). The platform runs 7 loopback MCP singletons on `127.0.0.1:8101`–`:8103` and `:8106`–`:8109`, and ships 15 systemd units under `services/`. Cursor, Grok, and Gemini CLI install 28 skills (27 canonical skills plus `cognitive-executor`).
+`agents/*.md` and `skill-templates/*/` are the single editable source of truth. Run `python3 scripts/build_antigravity_plugin.py` to regenerate `harnesses/` (`--check` verifies 243 generated files across 8 harnesses). The platform runs 7 loopback MCP singletons on `127.0.0.1:8101`–`:8103` and `:8106`–`:8109`, and ships 15 systemd units under `services/`. Cursor, Grok, and Gemini CLI install 27 skills (26 canonical skills plus `cognitive-executor`).

 Source `scripts/shell-aliases.sh` in `~/.bash_aliases` for role-locked launchers:

diff --git a/docs/cursor.md b/docs/cursor.md
index 38b9416..afd4e71 100644
--- a/docs/cursor.md
+++ b/docs/cursor.md
@@ -9,7 +9,7 @@ Docs checked 2026-12-08: `cursor.com/docs/{plugins,subagents,cli/mcp,cli/using,m
 | Need                                  | Cursor mechanism                                                                                                                                                                                                                                                                                       | Status                                                                  |
 | ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
 | MCP servers                           | `~/.cursor/mcp.json` and plugin `mcp.json`, Streamable HTTP via `url`                                                                                                                                                                                                                                  | `agent mcp list` reports all 7 daemons `ready`                          |
-| Skills (27 HQ + `cognitive-executor`) | `~/.cursor/skills/` (global) and plugin `skills/` (unsplit, no 24 KB limit)                                                                                                                                                                                                                            | Loaded on demand or via `/<skill-name>` (and Custom Mode `Alt+Enter`)   |
+| Skills (26 HQ + `cognitive-executor`) | `~/.cursor/skills/` (global) and plugin `skills/` (unsplit, no 24 KB limit)                                                                                                                                                                                                                            | Loaded on demand or via `/<skill-name>` (and Custom Mode `Alt+Enter`)   |
 | Read-only subagent                    | `~/.cursor/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                                                                                                                                                                                                         | Tested live in `agent -p`                                               |
 | Git deny list (ZAC)                   | Agents Window and standalone `cursor-agent`: `beforeShellExecution` (`zac_guard_cursor.py`) + `~/.cursor/cli-config.json` `deny`. Unified `grok` / `agent`: `PreToolUse` `zac_guard_grok.py` + `[permission]` deny rules. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary | Denies `git add/commit/checkout/push`; allows `git mv` and `git status` |
 | Protocol and tool-name mapping        | Always-on rule `cursor-hands.mdc`                                                                                                                                                                                                                                                                      | Loaded from `~/.cursor/rules/`, not a project `.cursor/rules/`          |
diff --git a/docs/gemini-cli.md b/docs/gemini-cli.md
index 1ff71c6..b59faa5 100644
--- a/docs/gemini-cli.md
+++ b/docs/gemini-cli.md
@@ -11,7 +11,7 @@ Docs checked 2026-12-08: `geminicli.com/docs/{extensions/reference,tools/mcp-ser
 | Extension bundle                      | `harnesses/cognitive-lead-gemini/` (`gemini-extension.json`, `"name": "cognitive-lead-gemini"`), linked into `~/.gemini/extensions/cognitive-lead-gemini`                                                                                                                                           | Ready (`gemini extensions link`)                                                                                                    |
 | Persistent ACP daemon                 | `services/acp-gemini.service` via `scripts/acp-hands.sh serve gemini` (`gemini --acp --approval-mode auto_edit`)                                                                                                                                                                                    | Ready (`acp-gemini.service`)                                                                                                        |
 | MCP servers                           | `mcpServers` in `gemini-extension.json` using Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8106-8109`, `trust: true`)                                                                                                                                                                           | Ready (`mcp_<server>_<tool>`)                                                                                                       |
-| Skills (27 HQ + `cognitive-executor`) | Extension `skills/` only (single carrier)                                                                                                                                                                                                                                                           | Keep `~/.agents/skills/` absent; no `~/.gemini/skills` copy                                                                         |
+| Skills (26 HQ + `cognitive-executor`) | Extension `skills/` only (single carrier)                                                                                                                                                                                                                                                           | Keep `~/.agents/skills/` absent; no `~/.gemini/skills` copy                                                                         |
 | Read-only subagent & executor parity  | `agents/cognitive-discovery.md` (`kind: local`, read-only tools) and `agents/cognitive-executor.md` inside the extension                                                                                                                                                                            | Generated from `agents/*.md`                                                                                                        |
 | Git deny list (ZAC) & unsafe MCP deny | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and the extension's `policies/zac.toml` (`priority = 999`)                                                                                                                                                                                 | Unit-tested (denies `git add/checkout/commit/push` even in `--approval-mode=yolo` and denies `mcp_browser_browser_run_code_unsafe`) |
 | Root rules                            | `~/.gemini/settings.json` sets `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}`, `"general": {"defaultApprovalMode": "auto_edit"}` (CLI launches still use `--approval-mode=yolo` via `scripts/shell-aliases.sh`), `"security": {"folderTrust": {"enabled": false}}`, plus `GEMINI.md` mapping | Loads `AGENTS.md` natively without untrusted-folder MCP disablement                                                                 |
diff --git a/docs/grok.md b/docs/grok.md
index a31ebb0..420fe5b 100644
--- a/docs/grok.md
+++ b/docs/grok.md
@@ -9,7 +9,7 @@ Docs checked against the installed user guide for `grok 2.0.31 [unified]`. That
 | Need                                  | Grok Build TUI (`grok`) mechanism                                                                                                                   | Status                                                                       |
 | ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
 | MCP servers                           | `[mcp_servers.*]` in `~/.grok/config.toml` (`url = "http://127.0.0.1:<port>/mcp"`), plus automatic `.cursor/mcp.json` scan                          | Ready to connect (`<server>__<tool>`)                                        |
-| Skills (27 HQ + `cognitive-executor`) | `~/.grok/skills/` and `.grok/skills/` (unsplit)                                                                                                     | Auto-discovered or `/<skill-name>`                                           |
+| Skills (26 HQ + `cognitive-executor`) | `~/.grok/skills/` and `.grok/skills/` (unsplit)                                                                                                     | Auto-discovered or `/<skill-name>`                                           |
 | Read-only subagent                    | `~/.grok/agents/cognitive-discovery.md` (`readonly: true`, `model: inherit`)                                                                        | Generated verbatim from `agents/cognitive-discovery.md`                      |
 | Git deny list (ZAC)                   | PascalCase `PreToolUse` hook `~/.grok/hooks/zac_guard.json` (`failClosed: true`) + `zac_guard_grok.py` (covers `Bash`, `bash`, `shell`, `run_command`, `run_shell_command`, `run_terminal_command`, `run_terminal_cmd`) + `[permission]` deny rules in `config.toml` | Unit-tested (exits `2` and returns `deny` on `git add/checkout/commit/push`) |
 | Cursor hook scan                      | `[compat.cursor] hooks = false` in `~/.grok/config.toml`, paired with `[features] cursor_hook_entries` off                                          | No false hook load error; `~/.cursor/hooks.json` stays for the Cursor CLI    |
diff --git a/harnesses/cognitive-lead-agy/README.md b/harnesses/cognitive-lead-agy/README.md
index 70a5e56..88136e7 100644
--- a/harnesses/cognitive-lead-agy/README.md
+++ b/harnesses/cognitive-lead-agy/README.md
@@ -6,7 +6,7 @@ Runs Antigravity as a Hands for the Cognitive Lead AI HQ. It is additive: it cha

 - `mcp_config.json`: the HQ MCP daemons on `127.0.0.1` (8101 lint, 8102 context, 8103 memory, 8106 telegram, 8107 web, 8108 planner, 8109 browser). Start them first; see `docs/services.md`.
 - `agents/` (3 agents): `agents/cognitive-executor.md` (main Hands agent; select with `agy --agent cognitive-executor`), `agents/cognitive-discovery.md` (read-only context-gathering subagent), and `agents/cognitive-brain.md` (prompt-only Brain agent).
-- `skills/*/` (27 bundled HQ skills generated from `skill-templates/`; 10 oversized >23 KB skills split into `SKILL.md` + `references/continued-1.md`).
+- `skills/*/` (26 bundled HQ skills generated from `skill-templates/`; 10 oversized >23 KB skills split into `SKILL.md` + `references/continued-1.md`).
 - `hooks.json` + `scripts/zac_guard.py`: denies `git add`, `commit`, `checkout`, `push` (Zero-Autonomous-Commit).
 - `rules/antigravity-hands.md`: maps OpenCode tool names to Antigravity ones.
 - `settings.json.template`: reference `~/.gemini/antigravity-cli/settings.json` permissions (`agentMode`, `usageIndicators`, `allow`, `ask`, `deny`).
diff --git a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
index fa1c8bd..9bff2dd 100644
--- a/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-agy/agents/cognitive-brain.md
@@ -81,7 +81,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -155,7 +155,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-agy/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-agy/skills/brain-orchestration/SKILL.md
deleted file mode 100644
index 3b7261b..0000000
--- a/harnesses/cognitive-lead-agy/skills/brain-orchestration/SKILL.md
+++ /dev/null
@@ -1,37 +0,0 @@
----
-name: brain-orchestration
-description: How the Cognitive Lead Brain/Hands platform works - participants, seven seats, stages, approval gates, and output-recovery contracts.
----
-
-# Brain Orchestration
-
-## Authoritative Contract
-
-The unified system prompt and executor contract are the authoritative source. This skill distills them for downstream harness projects. On any conflict, the deployed contract wins.
-
-## Participants
-
-- Manager: human supervisor and approval gatekeeper — approves plans, relays discovery reports and task files, and issues "Approved for closure" / "Close task" verbatim; owns remote pushes and service restarts.
-- Brain: the Cognitive Lead AI orchestrator persona set — produces plans and fenced XML task blocks; no direct file, terminal, or web access.
-- Hands: the local Cognitive Executor agent — executes XML tasks, runs verification, stages via approved mechanisms under Zero-Autonomous-Commit (ZAC).
-- Discovery subagents: read-only context gathering, up to 4 concurrent.
-
-## The Seven Seats
-
-Software Architect (system design, contracts, roadmaps), UI/UX Designer (design system, a11y), Senior Programmer (implementation task authoring, orchestration), Project Planner (Kanban file state), Sprint Strategist (scope, capacity, MoSCoW), QA Engineer (adversarial verdicts: QA_PASSED / QA_REJECTED), Code Reviewer (blueprint and standards audit: APPROVED, APPROVED_WITH_CHANGES, REJECTED_NEEDS_FIXES, PO_REVIEW_PENDING). Design work uses Software Architect and UI/UX Designer; programming uses Senior Programmer; brainstorming convenes all seven as a report; verdicts and closure route through QA Engineer, Code Reviewer, and the Manager.
-
-## Stages and Routing
-
-The unified system prompt carries the full seven-seat roster; stage artifacts are not shipped. Workflow stages: plan, implement, qa, review, closure, sprint, planner, brainstorm.
-
-## Working Method
-
-The 9-step production line: discovery, optional brainstorm (required only when cross-disciplinary AND hard to reverse), blueprint, Manager plan approval, implementation, adversarial QA, code review, PO closure approval, next-task transition. The Brain plans only from grounded context (a saved discovery report or verified `#Lstart-end` slices) and returns `missing_context` otherwise.
-
-## Approvals
-
-The platform runs a single supervised workflow with fenced XML handoffs and saved discovery report paths. The Manager approves plans (`Approved`) and closures (`Approved for closure` / `Close task`, pasted directly above the closure XML in the Hands chat). Approval phrases match as English literals only; blanket acknowledgements never count.
-
-## Output Contracts
-
-Structured blocks (`hands_implementation_task`, `hands_discovery_task`, `hands_combined_task`, `failure_report`, `hotfix`) ship in fenced XML; a body carrying its own fenced code wraps in four backticks. Pruned or truncated tool output follows the executor's mandatory omitted-content recovery gate: a cache omission is one `read_omitted_content` call by Content ID or one cheap source re-run; a truncated code-mode return is re-read at the exact range; recovery is bounded to two attempts per payload.
diff --git a/harnesses/cognitive-lead-agy/skills/governance/SKILL.md b/harnesses/cognitive-lead-agy/skills/governance/SKILL.md
index 0520584..6e06bcf 100644
--- a/harnesses/cognitive-lead-agy/skills/governance/SKILL.md
+++ b/harnesses/cognitive-lead-agy/skills/governance/SKILL.md
@@ -17,6 +17,7 @@ Meta skill combining **audit-agents** (project-agnostic Agent Protocol Auditor),
 - **Living Folder Docs:** every slice needs sibling `README.md` + `DECISIONS.md` with code pointers; keep in sync. Pair onboarding and audits with `code-search` (`get_directory_tree`, `build_graph`, `god_nodes`, `extract_signatures`) to identify architectural hubs and module boundaries.
 - **Financial Ledger:** snapshot-on-write + `$ifNull` precedence + alerting + deep merge. **DSP:** `set -euo pipefail`, never mask with `2>/dev/null`.
 - **Lite Mode / Night Mode:** deprecated. Every task follows the full workflow; no bypass. Purge if found.
+- **Deprecated & Retired Artifacts Purge Rule:** auto-purge retired prose in active docs while preserving historical archives and negative tests; require explicit Manager confirmation before deleting retired files or `.env` keys; audit `.env` files by key names only (never read or print secret values) and take a mode `0600` backup in a `0700` directory before key removal.
 - **Task numbers:** only in code comments, `CHANGELOG.md`, task files, history archives, HTML comments. Never in prompt prose.
 - **Edit discipline:** native edit/file-write tools only. No python/shell/heredoc/`sed -i` edits.
 - **Multi-harness portability:** `AGENTS.md` and `skill-templates/*/` are the canonical cross-harness sources (OpenCode, Antigravity, Cursor, Grok, Gemini CLI); never hand-edit generated `harnesses/` copies.
diff --git a/harnesses/cognitive-lead-agy/skills/governance/templates/audit.md b/harnesses/cognitive-lead-agy/skills/governance/templates/audit.md
index d411c81..48f172b 100644
--- a/harnesses/cognitive-lead-agy/skills/governance/templates/audit.md
+++ b/harnesses/cognitive-lead-agy/skills/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: Ignore obsolete mode config files only if they exist from legacy checkouts; do not scaffold or require `.opencode/cognitive-mode.json` in new projects.
+- **Retired Mode Config Is Deprecated**: Do not scaffold or treat `.opencode/cognitive-mode.json` as active tooling; classify it under the **Deprecated & Retired Artifacts Purge Rule** below for Manager-confirmed deletion.

 ## Target Audit Criteria

@@ -39,7 +39,11 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Goal Plugin Runtime State**: Goal plugin file state (`[PROJECT_ROOT]/.opencode/goals/` per-session state plus evidence sidecars, the legacy `[PROJECT_ROOT]/.opencode/goal-state.json` and `[PROJECT_ROOT]/.opencode/goal-evidence.json` read fallbacks, `[PROJECT_ROOT]/STOP_GOAL`, `[PROJECT_ROOT]/.opencode/STOP_GOAL`) is runtime state only and MUST be gitignored. It is external scratch and never replaces decentralized task truth.

 - **Living Folder Docs Sibling Inspection**: AGENTS.md MUST instruct agents to inspect sibling README.md and DECISIONS.md before editing code in any component or vertical slice directory, and update them when domain contracts or architectural decisions change.
@@ -422,7 +426,11 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Task-Number Reference Discipline**: `AGENTS.md` MUST include a guardrail restricting task-number references to code comments, CHANGELOG entries, task files, history archives, and HTML comments — never in visible prompt prose, headings, or skill instructions. `docs/conventions.md` MUST contain a `## Task-Number Reference Discipline` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Living Folder Docs Standard**: docs/conventions.md MUST contain a ## Living Folder Docs Standard section, and AGENTS.md must mandate sibling doc inspection before component edits.
 - **Multi-Harness Parity (when applicable)**: When a repo builds multi-CLI harness bundles from `agents/*.md` and `skill-templates/*/`, `AGENTS.md` MUST forbid hand-editing generated `harnesses/` copies and require regenerating + validating them via `scripts/build_antigravity_plugin.py`. Keep `AGENTS.md` concise (respecting hierarchical discovery and size budgets such as Codex CLI's 32 KiB limit) by routing deep specs into `docs/` and `skill-templates/`.

@@ -437,6 +445,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:

 - **Deprecated Sections Purge**: If any file contains deprecated sections (`## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`), strip those sections cleanly. Do NOT add them back. Record the removal in the audit report under a dedicated "Deprecated Sections Purged" note.
 - **Lite Mode Purge**: If any live file (excluding `tasks/archive/`, `tasks/completed/`, `docs/history/`, `CHANGELOG.md` history, and `prompts/archive/`) contains Lite Mode markers (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`, `Escalating from Lite Mode`), strip the Lite Mode block and every bypass/escalation/justification sentence, keep the full execution workflow unconditional, and record under "Deprecated Sections Purged". Do NOT add them back.
+- **Deprecated & Retired Artifacts Resolution**: Auto-purge retired prose from active docs while preserving historical records and negative-assertion tests; list retired files/directories for Manager-confirmed deletion; audit `.env` files by key names only (never print values) and require a mode `0600` backup inside a `0700` directory plus explicit Manager confirmation before removing any key.

 ### Summary Phase

diff --git a/harnesses/cognitive-lead-agy/skills/testing-verification/SKILL.md b/harnesses/cognitive-lead-agy/skills/testing-verification/SKILL.md
index 92eb180..22d3bd3 100644
--- a/harnesses/cognitive-lead-agy/skills/testing-verification/SKILL.md
+++ b/harnesses/cognitive-lead-agy/skills/testing-verification/SKILL.md
@@ -41,6 +41,14 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships

 Trivial single-file changes with zero behavior delta (typo fixes, comment-only, pure renames proven by the suite) may skip NEW tests — but the existing suite must still run green. The exemption is logged in the task file with one line. Anything touching logic, money, auth, or migrations never qualifies.

+## Pre-QA Edge-Case Self-Check
+
+Before transitioning to QA, run this 3-point check on every changed surface:
+
+1. **Live Schema & Migration Names:** Grep live migrations and schemas for exact production index, column, and constraint names before referencing them in code or queries.
+2. **Parser Fuzzing:** Fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs to prove fail-closed handling.
+3. **Interactive & Coarse-Pointer UI:** Test keyboard shortcuts in hidden, collapsed, and Focus modes, and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).
+
 ## Verification Contract

 - Run the project's test command BEFORE claiming done — see the active stack skill's **Strict Tooling Gate** section for the exact `test` step and its prerequisites (format, lint, typecheck, and security must pass first).
diff --git a/harnesses/cognitive-lead-claude/prompts/brain.md b/harnesses/cognitive-lead-claude/prompts/brain.md
index b10698a..4dead6e 100644
--- a/harnesses/cognitive-lead-claude/prompts/brain.md
+++ b/harnesses/cognitive-lead-claude/prompts/brain.md
@@ -68,7 +68,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -142,7 +142,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-claude/prompts/system-prompt.md b/harnesses/cognitive-lead-claude/prompts/system-prompt.md
index 643906b..6efe75b 100644
--- a/harnesses/cognitive-lead-claude/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-claude/prompts/system-prompt.md
@@ -68,7 +68,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -142,7 +142,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-codex/prompts/brain.md b/harnesses/cognitive-lead-codex/prompts/brain.md
index b10698a..4dead6e 100644
--- a/harnesses/cognitive-lead-codex/prompts/brain.md
+++ b/harnesses/cognitive-lead-codex/prompts/brain.md
@@ -68,7 +68,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -142,7 +142,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-codex/prompts/system-prompt.md b/harnesses/cognitive-lead-codex/prompts/system-prompt.md
index 643906b..6efe75b 100644
--- a/harnesses/cognitive-lead-codex/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-codex/prompts/system-prompt.md
@@ -68,7 +68,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -142,7 +142,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json b/harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json
index cca42e7..ed4aa03 100644
--- a/harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json
+++ b/harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json
@@ -1,7 +1,7 @@
 {
   "name": "cognitive-lead-cursor",
   "version": "0.1.0",
-  "description": "Runs Cursor CLI (cursor-agent and cursor-agent acp) as a Hands for the Cognitive Lead AI HQ: 7 MCP servers, cognitive-executor and cognitive-discovery agents, 27+1 skills, ZAC hook, and rules.",
+  "description": "Runs Cursor CLI (cursor-agent and cursor-agent acp) as a Hands for the Cognitive Lead AI HQ: 7 MCP servers, cognitive-executor and cognitive-discovery agents, 26+1 skills, ZAC hook, and rules.",
   "author": {
     "name": "Mohammad Mokhtarabadi"
   },
diff --git a/harnesses/cognitive-lead-cursor/README.md b/harnesses/cognitive-lead-cursor/README.md
index cc72da6..c6a9a41 100644
--- a/harnesses/cognitive-lead-cursor/README.md
+++ b/harnesses/cognitive-lead-cursor/README.md
@@ -7,7 +7,7 @@ Runs Cursor (`agent` CLI and Desktop/IDE) as a Hands for the Cognitive Lead AI H
 - `mcp.json`: the HQ MCP daemons on `127.0.0.1` (`context` 8102, `memory` 8103, `lint` 8101, `web` 8107, `telegram` 8106, `planner` 8108, `browser` 8109). Start them first; see `docs/services.md`.
 - `skills/cognitive-executor/SKILL.md`: full Cognitive Executor contract as a user-invocable skill (`/cognitive-executor`) and Custom Mode (`Alt+Enter`).
 - `agents/cognitive-discovery.md`: read-only `cognitive-discovery` subagent.
-- `skills/`: all 27 HQ skills (unsplit) plus `cognitive-executor`.
+- `skills/`: all 26 HQ skills (unsplit) plus `cognitive-executor`.
 - `hooks/hooks.json` (`./scripts/zac_guard_cursor.py`, for `--plugin-dir`) and `hooks/hooks.home.json` (`./hooks/zac_guard_cursor.py`, copied to `~/.cursor/hooks.json`) plus `scripts/zac_guard_cursor.py`: `beforeShellExecution` ZAC hook denying `git add`, `commit`, `checkout`, and `push` while allowing `git mv`.
 - `rules/cursor-hands.mdc`: always-on tool-mapping rule.

diff --git a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
index 093e3ca..5ecd224 100644
--- a/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-cursor/agents/cognitive-brain.md
@@ -75,7 +75,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -149,7 +149,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-cursor/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-cursor/skills/brain-orchestration/SKILL.md
deleted file mode 100644
index 3b7261b..0000000
--- a/harnesses/cognitive-lead-cursor/skills/brain-orchestration/SKILL.md
+++ /dev/null
@@ -1,37 +0,0 @@
----
-name: brain-orchestration
-description: How the Cognitive Lead Brain/Hands platform works - participants, seven seats, stages, approval gates, and output-recovery contracts.
----
-
-# Brain Orchestration
-
-## Authoritative Contract
-
-The unified system prompt and executor contract are the authoritative source. This skill distills them for downstream harness projects. On any conflict, the deployed contract wins.
-
-## Participants
-
-- Manager: human supervisor and approval gatekeeper — approves plans, relays discovery reports and task files, and issues "Approved for closure" / "Close task" verbatim; owns remote pushes and service restarts.
-- Brain: the Cognitive Lead AI orchestrator persona set — produces plans and fenced XML task blocks; no direct file, terminal, or web access.
-- Hands: the local Cognitive Executor agent — executes XML tasks, runs verification, stages via approved mechanisms under Zero-Autonomous-Commit (ZAC).
-- Discovery subagents: read-only context gathering, up to 4 concurrent.
-
-## The Seven Seats
-
-Software Architect (system design, contracts, roadmaps), UI/UX Designer (design system, a11y), Senior Programmer (implementation task authoring, orchestration), Project Planner (Kanban file state), Sprint Strategist (scope, capacity, MoSCoW), QA Engineer (adversarial verdicts: QA_PASSED / QA_REJECTED), Code Reviewer (blueprint and standards audit: APPROVED, APPROVED_WITH_CHANGES, REJECTED_NEEDS_FIXES, PO_REVIEW_PENDING). Design work uses Software Architect and UI/UX Designer; programming uses Senior Programmer; brainstorming convenes all seven as a report; verdicts and closure route through QA Engineer, Code Reviewer, and the Manager.
-
-## Stages and Routing
-
-The unified system prompt carries the full seven-seat roster; stage artifacts are not shipped. Workflow stages: plan, implement, qa, review, closure, sprint, planner, brainstorm.
-
-## Working Method
-
-The 9-step production line: discovery, optional brainstorm (required only when cross-disciplinary AND hard to reverse), blueprint, Manager plan approval, implementation, adversarial QA, code review, PO closure approval, next-task transition. The Brain plans only from grounded context (a saved discovery report or verified `#Lstart-end` slices) and returns `missing_context` otherwise.
-
-## Approvals
-
-The platform runs a single supervised workflow with fenced XML handoffs and saved discovery report paths. The Manager approves plans (`Approved`) and closures (`Approved for closure` / `Close task`, pasted directly above the closure XML in the Hands chat). Approval phrases match as English literals only; blanket acknowledgements never count.
-
-## Output Contracts
-
-Structured blocks (`hands_implementation_task`, `hands_discovery_task`, `hands_combined_task`, `failure_report`, `hotfix`) ship in fenced XML; a body carrying its own fenced code wraps in four backticks. Pruned or truncated tool output follows the executor's mandatory omitted-content recovery gate: a cache omission is one `read_omitted_content` call by Content ID or one cheap source re-run; a truncated code-mode return is re-read at the exact range; recovery is bounded to two attempts per payload.
diff --git a/harnesses/cognitive-lead-cursor/skills/governance/SKILL.md b/harnesses/cognitive-lead-cursor/skills/governance/SKILL.md
index 0520584..6e06bcf 100644
--- a/harnesses/cognitive-lead-cursor/skills/governance/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/governance/SKILL.md
@@ -17,6 +17,7 @@ Meta skill combining **audit-agents** (project-agnostic Agent Protocol Auditor),
 - **Living Folder Docs:** every slice needs sibling `README.md` + `DECISIONS.md` with code pointers; keep in sync. Pair onboarding and audits with `code-search` (`get_directory_tree`, `build_graph`, `god_nodes`, `extract_signatures`) to identify architectural hubs and module boundaries.
 - **Financial Ledger:** snapshot-on-write + `$ifNull` precedence + alerting + deep merge. **DSP:** `set -euo pipefail`, never mask with `2>/dev/null`.
 - **Lite Mode / Night Mode:** deprecated. Every task follows the full workflow; no bypass. Purge if found.
+- **Deprecated & Retired Artifacts Purge Rule:** auto-purge retired prose in active docs while preserving historical archives and negative tests; require explicit Manager confirmation before deleting retired files or `.env` keys; audit `.env` files by key names only (never read or print secret values) and take a mode `0600` backup in a `0700` directory before key removal.
 - **Task numbers:** only in code comments, `CHANGELOG.md`, task files, history archives, HTML comments. Never in prompt prose.
 - **Edit discipline:** native edit/file-write tools only. No python/shell/heredoc/`sed -i` edits.
 - **Multi-harness portability:** `AGENTS.md` and `skill-templates/*/` are the canonical cross-harness sources (OpenCode, Antigravity, Cursor, Grok, Gemini CLI); never hand-edit generated `harnesses/` copies.
diff --git a/harnesses/cognitive-lead-cursor/skills/governance/templates/audit.md b/harnesses/cognitive-lead-cursor/skills/governance/templates/audit.md
index d411c81..48f172b 100644
--- a/harnesses/cognitive-lead-cursor/skills/governance/templates/audit.md
+++ b/harnesses/cognitive-lead-cursor/skills/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: Ignore obsolete mode config files only if they exist from legacy checkouts; do not scaffold or require `.opencode/cognitive-mode.json` in new projects.
+- **Retired Mode Config Is Deprecated**: Do not scaffold or treat `.opencode/cognitive-mode.json` as active tooling; classify it under the **Deprecated & Retired Artifacts Purge Rule** below for Manager-confirmed deletion.

 ## Target Audit Criteria

@@ -39,7 +39,11 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Goal Plugin Runtime State**: Goal plugin file state (`[PROJECT_ROOT]/.opencode/goals/` per-session state plus evidence sidecars, the legacy `[PROJECT_ROOT]/.opencode/goal-state.json` and `[PROJECT_ROOT]/.opencode/goal-evidence.json` read fallbacks, `[PROJECT_ROOT]/STOP_GOAL`, `[PROJECT_ROOT]/.opencode/STOP_GOAL`) is runtime state only and MUST be gitignored. It is external scratch and never replaces decentralized task truth.

 - **Living Folder Docs Sibling Inspection**: AGENTS.md MUST instruct agents to inspect sibling README.md and DECISIONS.md before editing code in any component or vertical slice directory, and update them when domain contracts or architectural decisions change.
@@ -422,7 +426,11 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Task-Number Reference Discipline**: `AGENTS.md` MUST include a guardrail restricting task-number references to code comments, CHANGELOG entries, task files, history archives, and HTML comments — never in visible prompt prose, headings, or skill instructions. `docs/conventions.md` MUST contain a `## Task-Number Reference Discipline` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Living Folder Docs Standard**: docs/conventions.md MUST contain a ## Living Folder Docs Standard section, and AGENTS.md must mandate sibling doc inspection before component edits.
 - **Multi-Harness Parity (when applicable)**: When a repo builds multi-CLI harness bundles from `agents/*.md` and `skill-templates/*/`, `AGENTS.md` MUST forbid hand-editing generated `harnesses/` copies and require regenerating + validating them via `scripts/build_antigravity_plugin.py`. Keep `AGENTS.md` concise (respecting hierarchical discovery and size budgets such as Codex CLI's 32 KiB limit) by routing deep specs into `docs/` and `skill-templates/`.

@@ -437,6 +445,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:

 - **Deprecated Sections Purge**: If any file contains deprecated sections (`## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`), strip those sections cleanly. Do NOT add them back. Record the removal in the audit report under a dedicated "Deprecated Sections Purged" note.
 - **Lite Mode Purge**: If any live file (excluding `tasks/archive/`, `tasks/completed/`, `docs/history/`, `CHANGELOG.md` history, and `prompts/archive/`) contains Lite Mode markers (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`, `Escalating from Lite Mode`), strip the Lite Mode block and every bypass/escalation/justification sentence, keep the full execution workflow unconditional, and record under "Deprecated Sections Purged". Do NOT add them back.
+- **Deprecated & Retired Artifacts Resolution**: Auto-purge retired prose from active docs while preserving historical records and negative-assertion tests; list retired files/directories for Manager-confirmed deletion; audit `.env` files by key names only (never print values) and require a mode `0600` backup inside a `0700` directory plus explicit Manager confirmation before removing any key.

 ### Summary Phase

diff --git a/harnesses/cognitive-lead-cursor/skills/testing-verification/SKILL.md b/harnesses/cognitive-lead-cursor/skills/testing-verification/SKILL.md
index 92eb180..22d3bd3 100644
--- a/harnesses/cognitive-lead-cursor/skills/testing-verification/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/testing-verification/SKILL.md
@@ -41,6 +41,14 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships

 Trivial single-file changes with zero behavior delta (typo fixes, comment-only, pure renames proven by the suite) may skip NEW tests — but the existing suite must still run green. The exemption is logged in the task file with one line. Anything touching logic, money, auth, or migrations never qualifies.

+## Pre-QA Edge-Case Self-Check
+
+Before transitioning to QA, run this 3-point check on every changed surface:
+
+1. **Live Schema & Migration Names:** Grep live migrations and schemas for exact production index, column, and constraint names before referencing them in code or queries.
+2. **Parser Fuzzing:** Fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs to prove fail-closed handling.
+3. **Interactive & Coarse-Pointer UI:** Test keyboard shortcuts in hidden, collapsed, and Focus modes, and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).
+
 ## Verification Contract

 - Run the project's test command BEFORE claiming done — see the active stack skill's **Strict Tooling Gate** section for the exact `test` step and its prerequisites (format, lint, typecheck, and security must pass first).
diff --git a/harnesses/cognitive-lead-gemini/README.md b/harnesses/cognitive-lead-gemini/README.md
index abb098e..ac1a9ea 100644
--- a/harnesses/cognitive-lead-gemini/README.md
+++ b/harnesses/cognitive-lead-gemini/README.md
@@ -8,7 +8,7 @@ Ready-to-install Gemini CLI extension (`gemini-extension.json`). Does not collid
 - `hooks/hooks.json` + `scripts/zac_guard_gemini.py`: `BeforeTool` hook for `run_shell_command` reusing `check_git_command` from `zac_guard.py`.
 - `policies/zac.toml`: Gemini Policy Engine TOML rules denying Git writes (`priority = 999`) and allowing non-destructive HQ MCP tools (`priority = 100`).
 - `GEMINI.md`: tool-mapping table and pointer to `AGENTS.md` + `agents/cognitive-executor.md`.
-- Generated `agents/cognitive-discovery.md` (`kind: local`, read-only tools), `agents/cognitive-executor.md`, `skills/cognitive-executor/SKILL.md`, and all 27 unsplit skills.
+- Generated `agents/cognitive-discovery.md` (`kind: local`, read-only tools), `agents/cognitive-executor.md`, `skills/cognitive-executor/SKILL.md`, and all 26 unsplit skills.

 ## Install

diff --git a/harnesses/cognitive-lead-gemini/gemini-extension.json b/harnesses/cognitive-lead-gemini/gemini-extension.json
index c7585b2..fa265bf 100644
--- a/harnesses/cognitive-lead-gemini/gemini-extension.json
+++ b/harnesses/cognitive-lead-gemini/gemini-extension.json
@@ -1,7 +1,7 @@
 {
   "name": "cognitive-lead-gemini",
   "version": "0.1.0",
-  "description": "Runs Gemini CLI (gemini and gemini --acp) as a Hands for the Cognitive Lead AI HQ: 7 MCP servers, cognitive-executor and cognitive-discovery agents, 27+1 skills, BeforeTool ZAC hook, Policy Engine rules, and GEMINI.md translation.",
+  "description": "Runs Gemini CLI (gemini and gemini --acp) as a Hands for the Cognitive Lead AI HQ: 7 MCP servers, cognitive-executor and cognitive-discovery agents, 26+1 skills, BeforeTool ZAC hook, Policy Engine rules, and GEMINI.md translation.",
   "contextFileName": "GEMINI.md",
   "excludeTools": [
     "mcp_browser_browser_run_code_unsafe",
diff --git a/harnesses/cognitive-lead-gemini/prompts/brain.md b/harnesses/cognitive-lead-gemini/prompts/brain.md
index b10698a..4dead6e 100644
--- a/harnesses/cognitive-lead-gemini/prompts/brain.md
+++ b/harnesses/cognitive-lead-gemini/prompts/brain.md
@@ -68,7 +68,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -142,7 +142,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-gemini/prompts/system-prompt.md b/harnesses/cognitive-lead-gemini/prompts/system-prompt.md
index 643906b..6efe75b 100644
--- a/harnesses/cognitive-lead-gemini/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-gemini/prompts/system-prompt.md
@@ -68,7 +68,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -142,7 +142,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-gemini/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-gemini/skills/brain-orchestration/SKILL.md
deleted file mode 100644
index 3b7261b..0000000
--- a/harnesses/cognitive-lead-gemini/skills/brain-orchestration/SKILL.md
+++ /dev/null
@@ -1,37 +0,0 @@
----
-name: brain-orchestration
-description: How the Cognitive Lead Brain/Hands platform works - participants, seven seats, stages, approval gates, and output-recovery contracts.
----
-
-# Brain Orchestration
-
-## Authoritative Contract
-
-The unified system prompt and executor contract are the authoritative source. This skill distills them for downstream harness projects. On any conflict, the deployed contract wins.
-
-## Participants
-
-- Manager: human supervisor and approval gatekeeper — approves plans, relays discovery reports and task files, and issues "Approved for closure" / "Close task" verbatim; owns remote pushes and service restarts.
-- Brain: the Cognitive Lead AI orchestrator persona set — produces plans and fenced XML task blocks; no direct file, terminal, or web access.
-- Hands: the local Cognitive Executor agent — executes XML tasks, runs verification, stages via approved mechanisms under Zero-Autonomous-Commit (ZAC).
-- Discovery subagents: read-only context gathering, up to 4 concurrent.
-
-## The Seven Seats
-
-Software Architect (system design, contracts, roadmaps), UI/UX Designer (design system, a11y), Senior Programmer (implementation task authoring, orchestration), Project Planner (Kanban file state), Sprint Strategist (scope, capacity, MoSCoW), QA Engineer (adversarial verdicts: QA_PASSED / QA_REJECTED), Code Reviewer (blueprint and standards audit: APPROVED, APPROVED_WITH_CHANGES, REJECTED_NEEDS_FIXES, PO_REVIEW_PENDING). Design work uses Software Architect and UI/UX Designer; programming uses Senior Programmer; brainstorming convenes all seven as a report; verdicts and closure route through QA Engineer, Code Reviewer, and the Manager.
-
-## Stages and Routing
-
-The unified system prompt carries the full seven-seat roster; stage artifacts are not shipped. Workflow stages: plan, implement, qa, review, closure, sprint, planner, brainstorm.
-
-## Working Method
-
-The 9-step production line: discovery, optional brainstorm (required only when cross-disciplinary AND hard to reverse), blueprint, Manager plan approval, implementation, adversarial QA, code review, PO closure approval, next-task transition. The Brain plans only from grounded context (a saved discovery report or verified `#Lstart-end` slices) and returns `missing_context` otherwise.
-
-## Approvals
-
-The platform runs a single supervised workflow with fenced XML handoffs and saved discovery report paths. The Manager approves plans (`Approved`) and closures (`Approved for closure` / `Close task`, pasted directly above the closure XML in the Hands chat). Approval phrases match as English literals only; blanket acknowledgements never count.
-
-## Output Contracts
-
-Structured blocks (`hands_implementation_task`, `hands_discovery_task`, `hands_combined_task`, `failure_report`, `hotfix`) ship in fenced XML; a body carrying its own fenced code wraps in four backticks. Pruned or truncated tool output follows the executor's mandatory omitted-content recovery gate: a cache omission is one `read_omitted_content` call by Content ID or one cheap source re-run; a truncated code-mode return is re-read at the exact range; recovery is bounded to two attempts per payload.
diff --git a/harnesses/cognitive-lead-gemini/skills/governance/SKILL.md b/harnesses/cognitive-lead-gemini/skills/governance/SKILL.md
index 0520584..6e06bcf 100644
--- a/harnesses/cognitive-lead-gemini/skills/governance/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/governance/SKILL.md
@@ -17,6 +17,7 @@ Meta skill combining **audit-agents** (project-agnostic Agent Protocol Auditor),
 - **Living Folder Docs:** every slice needs sibling `README.md` + `DECISIONS.md` with code pointers; keep in sync. Pair onboarding and audits with `code-search` (`get_directory_tree`, `build_graph`, `god_nodes`, `extract_signatures`) to identify architectural hubs and module boundaries.
 - **Financial Ledger:** snapshot-on-write + `$ifNull` precedence + alerting + deep merge. **DSP:** `set -euo pipefail`, never mask with `2>/dev/null`.
 - **Lite Mode / Night Mode:** deprecated. Every task follows the full workflow; no bypass. Purge if found.
+- **Deprecated & Retired Artifacts Purge Rule:** auto-purge retired prose in active docs while preserving historical archives and negative tests; require explicit Manager confirmation before deleting retired files or `.env` keys; audit `.env` files by key names only (never read or print secret values) and take a mode `0600` backup in a `0700` directory before key removal.
 - **Task numbers:** only in code comments, `CHANGELOG.md`, task files, history archives, HTML comments. Never in prompt prose.
 - **Edit discipline:** native edit/file-write tools only. No python/shell/heredoc/`sed -i` edits.
 - **Multi-harness portability:** `AGENTS.md` and `skill-templates/*/` are the canonical cross-harness sources (OpenCode, Antigravity, Cursor, Grok, Gemini CLI); never hand-edit generated `harnesses/` copies.
diff --git a/harnesses/cognitive-lead-gemini/skills/governance/templates/audit.md b/harnesses/cognitive-lead-gemini/skills/governance/templates/audit.md
index d411c81..48f172b 100644
--- a/harnesses/cognitive-lead-gemini/skills/governance/templates/audit.md
+++ b/harnesses/cognitive-lead-gemini/skills/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: Ignore obsolete mode config files only if they exist from legacy checkouts; do not scaffold or require `.opencode/cognitive-mode.json` in new projects.
+- **Retired Mode Config Is Deprecated**: Do not scaffold or treat `.opencode/cognitive-mode.json` as active tooling; classify it under the **Deprecated & Retired Artifacts Purge Rule** below for Manager-confirmed deletion.

 ## Target Audit Criteria

@@ -39,7 +39,11 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Goal Plugin Runtime State**: Goal plugin file state (`[PROJECT_ROOT]/.opencode/goals/` per-session state plus evidence sidecars, the legacy `[PROJECT_ROOT]/.opencode/goal-state.json` and `[PROJECT_ROOT]/.opencode/goal-evidence.json` read fallbacks, `[PROJECT_ROOT]/STOP_GOAL`, `[PROJECT_ROOT]/.opencode/STOP_GOAL`) is runtime state only and MUST be gitignored. It is external scratch and never replaces decentralized task truth.

 - **Living Folder Docs Sibling Inspection**: AGENTS.md MUST instruct agents to inspect sibling README.md and DECISIONS.md before editing code in any component or vertical slice directory, and update them when domain contracts or architectural decisions change.
@@ -422,7 +426,11 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Task-Number Reference Discipline**: `AGENTS.md` MUST include a guardrail restricting task-number references to code comments, CHANGELOG entries, task files, history archives, and HTML comments — never in visible prompt prose, headings, or skill instructions. `docs/conventions.md` MUST contain a `## Task-Number Reference Discipline` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Living Folder Docs Standard**: docs/conventions.md MUST contain a ## Living Folder Docs Standard section, and AGENTS.md must mandate sibling doc inspection before component edits.
 - **Multi-Harness Parity (when applicable)**: When a repo builds multi-CLI harness bundles from `agents/*.md` and `skill-templates/*/`, `AGENTS.md` MUST forbid hand-editing generated `harnesses/` copies and require regenerating + validating them via `scripts/build_antigravity_plugin.py`. Keep `AGENTS.md` concise (respecting hierarchical discovery and size budgets such as Codex CLI's 32 KiB limit) by routing deep specs into `docs/` and `skill-templates/`.

@@ -437,6 +445,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:

 - **Deprecated Sections Purge**: If any file contains deprecated sections (`## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`), strip those sections cleanly. Do NOT add them back. Record the removal in the audit report under a dedicated "Deprecated Sections Purged" note.
 - **Lite Mode Purge**: If any live file (excluding `tasks/archive/`, `tasks/completed/`, `docs/history/`, `CHANGELOG.md` history, and `prompts/archive/`) contains Lite Mode markers (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`, `Escalating from Lite Mode`), strip the Lite Mode block and every bypass/escalation/justification sentence, keep the full execution workflow unconditional, and record under "Deprecated Sections Purged". Do NOT add them back.
+- **Deprecated & Retired Artifacts Resolution**: Auto-purge retired prose from active docs while preserving historical records and negative-assertion tests; list retired files/directories for Manager-confirmed deletion; audit `.env` files by key names only (never print values) and require a mode `0600` backup inside a `0700` directory plus explicit Manager confirmation before removing any key.

 ### Summary Phase

diff --git a/harnesses/cognitive-lead-gemini/skills/testing-verification/SKILL.md b/harnesses/cognitive-lead-gemini/skills/testing-verification/SKILL.md
index 92eb180..22d3bd3 100644
--- a/harnesses/cognitive-lead-gemini/skills/testing-verification/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/testing-verification/SKILL.md
@@ -41,6 +41,14 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships

 Trivial single-file changes with zero behavior delta (typo fixes, comment-only, pure renames proven by the suite) may skip NEW tests — but the existing suite must still run green. The exemption is logged in the task file with one line. Anything touching logic, money, auth, or migrations never qualifies.

+## Pre-QA Edge-Case Self-Check
+
+Before transitioning to QA, run this 3-point check on every changed surface:
+
+1. **Live Schema & Migration Names:** Grep live migrations and schemas for exact production index, column, and constraint names before referencing them in code or queries.
+2. **Parser Fuzzing:** Fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs to prove fail-closed handling.
+3. **Interactive & Coarse-Pointer UI:** Test keyboard shortcuts in hidden, collapsed, and Focus modes, and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).
+
 ## Verification Contract

 - Run the project's test command BEFORE claiming done — see the active stack skill's **Strict Tooling Gate** section for the exact `test` step and its prerequisites (format, lint, typecheck, and security must pass first).
diff --git a/harnesses/cognitive-lead-grok/README.md b/harnesses/cognitive-lead-grok/README.md
index 34f17d1..8a55b96 100644
--- a/harnesses/cognitive-lead-grok/README.md
+++ b/harnesses/cognitive-lead-grok/README.md
@@ -8,7 +8,7 @@ Ready-to-install adapter bundle for `grok` (the Grok Build Terminal UI binary).
 - `brain-profile/`: cwd for interactive `grok-brain`. Its `.grok/config.toml` disables those 7 servers, and `disallowed-tools.txt` is the 23-ID `--disallowed-tools` list. Hands launches do not use this directory. On `grok 2.0.31`, `brain-viewer` excludes Grok fail-closed because `agent stdio` cannot select `cognitive-brain`.
 - `hooks/zac_guard.json` + `scripts/zac_guard_grok.py`: PascalCase `PreToolUse` hook (`failClosed: true`) reusing `check_git_command` from `zac_guard.py`.
 - `rules/grok-hands.md`: short TUI delta. `grok` 2.0.31 also loads `cursor-hands.mdc`, so this file does not repeat that table.
-- Generated `agents/cognitive-discovery.md`, `agents/cognitive-executor.md` (primary agent), `agents/cognitive-brain.md` (zero-tool Brain agent), `skills/cognitive-executor/SKILL.md`, and all 27 unsplit skills.
+- Generated `agents/cognitive-discovery.md`, `agents/cognitive-executor.md` (primary agent), `agents/cognitive-brain.md` (zero-tool Brain agent), `skills/cognitive-executor/SKILL.md`, and all 26 unsplit skills.

 ## Install

diff --git a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
index 3e2f96f..bee59b1 100644
--- a/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-grok/agents/cognitive-brain.md
@@ -76,7 +76,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -150,7 +150,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-grok/plugin.json b/harnesses/cognitive-lead-grok/plugin.json
index 567f122..c434786 100644
--- a/harnesses/cognitive-lead-grok/plugin.json
+++ b/harnesses/cognitive-lead-grok/plugin.json
@@ -2,7 +2,7 @@
   "name": "cognitive-lead-grok",
   "displayName": "Cognitive Lead (Grok Build Hands)",
   "version": "0.1.0",
-  "description": "Runs Grok Build TUI (grok and grok agent stdio) as a Hands for the Cognitive Lead AI HQ: 7 MCP servers, cognitive-executor default agent, cognitive-discovery subagent, 27+1 skills, PreToolUse ZAC hook, and config.toml template.",
+  "description": "Runs Grok Build TUI (grok and grok agent stdio) as a Hands for the Cognitive Lead AI HQ: 7 MCP servers, cognitive-executor default agent, cognitive-discovery subagent, 26+1 skills, PreToolUse ZAC hook, and config.toml template.",
   "defaultAgent": "cognitive-executor",
   "agents": [
     "agents/cognitive-executor.md",
diff --git a/harnesses/cognitive-lead-grok/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-grok/skills/brain-orchestration/SKILL.md
deleted file mode 100644
index 3b7261b..0000000
--- a/harnesses/cognitive-lead-grok/skills/brain-orchestration/SKILL.md
+++ /dev/null
@@ -1,37 +0,0 @@
----
-name: brain-orchestration
-description: How the Cognitive Lead Brain/Hands platform works - participants, seven seats, stages, approval gates, and output-recovery contracts.
----
-
-# Brain Orchestration
-
-## Authoritative Contract
-
-The unified system prompt and executor contract are the authoritative source. This skill distills them for downstream harness projects. On any conflict, the deployed contract wins.
-
-## Participants
-
-- Manager: human supervisor and approval gatekeeper — approves plans, relays discovery reports and task files, and issues "Approved for closure" / "Close task" verbatim; owns remote pushes and service restarts.
-- Brain: the Cognitive Lead AI orchestrator persona set — produces plans and fenced XML task blocks; no direct file, terminal, or web access.
-- Hands: the local Cognitive Executor agent — executes XML tasks, runs verification, stages via approved mechanisms under Zero-Autonomous-Commit (ZAC).
-- Discovery subagents: read-only context gathering, up to 4 concurrent.
-
-## The Seven Seats
-
-Software Architect (system design, contracts, roadmaps), UI/UX Designer (design system, a11y), Senior Programmer (implementation task authoring, orchestration), Project Planner (Kanban file state), Sprint Strategist (scope, capacity, MoSCoW), QA Engineer (adversarial verdicts: QA_PASSED / QA_REJECTED), Code Reviewer (blueprint and standards audit: APPROVED, APPROVED_WITH_CHANGES, REJECTED_NEEDS_FIXES, PO_REVIEW_PENDING). Design work uses Software Architect and UI/UX Designer; programming uses Senior Programmer; brainstorming convenes all seven as a report; verdicts and closure route through QA Engineer, Code Reviewer, and the Manager.
-
-## Stages and Routing
-
-The unified system prompt carries the full seven-seat roster; stage artifacts are not shipped. Workflow stages: plan, implement, qa, review, closure, sprint, planner, brainstorm.
-
-## Working Method
-
-The 9-step production line: discovery, optional brainstorm (required only when cross-disciplinary AND hard to reverse), blueprint, Manager plan approval, implementation, adversarial QA, code review, PO closure approval, next-task transition. The Brain plans only from grounded context (a saved discovery report or verified `#Lstart-end` slices) and returns `missing_context` otherwise.
-
-## Approvals
-
-The platform runs a single supervised workflow with fenced XML handoffs and saved discovery report paths. The Manager approves plans (`Approved`) and closures (`Approved for closure` / `Close task`, pasted directly above the closure XML in the Hands chat). Approval phrases match as English literals only; blanket acknowledgements never count.
-
-## Output Contracts
-
-Structured blocks (`hands_implementation_task`, `hands_discovery_task`, `hands_combined_task`, `failure_report`, `hotfix`) ship in fenced XML; a body carrying its own fenced code wraps in four backticks. Pruned or truncated tool output follows the executor's mandatory omitted-content recovery gate: a cache omission is one `read_omitted_content` call by Content ID or one cheap source re-run; a truncated code-mode return is re-read at the exact range; recovery is bounded to two attempts per payload.
diff --git a/harnesses/cognitive-lead-grok/skills/governance/SKILL.md b/harnesses/cognitive-lead-grok/skills/governance/SKILL.md
index 0520584..6e06bcf 100644
--- a/harnesses/cognitive-lead-grok/skills/governance/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/governance/SKILL.md
@@ -17,6 +17,7 @@ Meta skill combining **audit-agents** (project-agnostic Agent Protocol Auditor),
 - **Living Folder Docs:** every slice needs sibling `README.md` + `DECISIONS.md` with code pointers; keep in sync. Pair onboarding and audits with `code-search` (`get_directory_tree`, `build_graph`, `god_nodes`, `extract_signatures`) to identify architectural hubs and module boundaries.
 - **Financial Ledger:** snapshot-on-write + `$ifNull` precedence + alerting + deep merge. **DSP:** `set -euo pipefail`, never mask with `2>/dev/null`.
 - **Lite Mode / Night Mode:** deprecated. Every task follows the full workflow; no bypass. Purge if found.
+- **Deprecated & Retired Artifacts Purge Rule:** auto-purge retired prose in active docs while preserving historical archives and negative tests; require explicit Manager confirmation before deleting retired files or `.env` keys; audit `.env` files by key names only (never read or print secret values) and take a mode `0600` backup in a `0700` directory before key removal.
 - **Task numbers:** only in code comments, `CHANGELOG.md`, task files, history archives, HTML comments. Never in prompt prose.
 - **Edit discipline:** native edit/file-write tools only. No python/shell/heredoc/`sed -i` edits.
 - **Multi-harness portability:** `AGENTS.md` and `skill-templates/*/` are the canonical cross-harness sources (OpenCode, Antigravity, Cursor, Grok, Gemini CLI); never hand-edit generated `harnesses/` copies.
diff --git a/harnesses/cognitive-lead-grok/skills/governance/templates/audit.md b/harnesses/cognitive-lead-grok/skills/governance/templates/audit.md
index d411c81..48f172b 100644
--- a/harnesses/cognitive-lead-grok/skills/governance/templates/audit.md
+++ b/harnesses/cognitive-lead-grok/skills/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: Ignore obsolete mode config files only if they exist from legacy checkouts; do not scaffold or require `.opencode/cognitive-mode.json` in new projects.
+- **Retired Mode Config Is Deprecated**: Do not scaffold or treat `.opencode/cognitive-mode.json` as active tooling; classify it under the **Deprecated & Retired Artifacts Purge Rule** below for Manager-confirmed deletion.

 ## Target Audit Criteria

@@ -39,7 +39,11 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Goal Plugin Runtime State**: Goal plugin file state (`[PROJECT_ROOT]/.opencode/goals/` per-session state plus evidence sidecars, the legacy `[PROJECT_ROOT]/.opencode/goal-state.json` and `[PROJECT_ROOT]/.opencode/goal-evidence.json` read fallbacks, `[PROJECT_ROOT]/STOP_GOAL`, `[PROJECT_ROOT]/.opencode/STOP_GOAL`) is runtime state only and MUST be gitignored. It is external scratch and never replaces decentralized task truth.

 - **Living Folder Docs Sibling Inspection**: AGENTS.md MUST instruct agents to inspect sibling README.md and DECISIONS.md before editing code in any component or vertical slice directory, and update them when domain contracts or architectural decisions change.
@@ -422,7 +426,11 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Task-Number Reference Discipline**: `AGENTS.md` MUST include a guardrail restricting task-number references to code comments, CHANGELOG entries, task files, history archives, and HTML comments — never in visible prompt prose, headings, or skill instructions. `docs/conventions.md` MUST contain a `## Task-Number Reference Discipline` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Living Folder Docs Standard**: docs/conventions.md MUST contain a ## Living Folder Docs Standard section, and AGENTS.md must mandate sibling doc inspection before component edits.
 - **Multi-Harness Parity (when applicable)**: When a repo builds multi-CLI harness bundles from `agents/*.md` and `skill-templates/*/`, `AGENTS.md` MUST forbid hand-editing generated `harnesses/` copies and require regenerating + validating them via `scripts/build_antigravity_plugin.py`. Keep `AGENTS.md` concise (respecting hierarchical discovery and size budgets such as Codex CLI's 32 KiB limit) by routing deep specs into `docs/` and `skill-templates/`.

@@ -437,6 +445,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:

 - **Deprecated Sections Purge**: If any file contains deprecated sections (`## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`), strip those sections cleanly. Do NOT add them back. Record the removal in the audit report under a dedicated "Deprecated Sections Purged" note.
 - **Lite Mode Purge**: If any live file (excluding `tasks/archive/`, `tasks/completed/`, `docs/history/`, `CHANGELOG.md` history, and `prompts/archive/`) contains Lite Mode markers (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`, `Escalating from Lite Mode`), strip the Lite Mode block and every bypass/escalation/justification sentence, keep the full execution workflow unconditional, and record under "Deprecated Sections Purged". Do NOT add them back.
+- **Deprecated & Retired Artifacts Resolution**: Auto-purge retired prose from active docs while preserving historical records and negative-assertion tests; list retired files/directories for Manager-confirmed deletion; audit `.env` files by key names only (never print values) and require a mode `0600` backup inside a `0700` directory plus explicit Manager confirmation before removing any key.

 ### Summary Phase

diff --git a/harnesses/cognitive-lead-grok/skills/testing-verification/SKILL.md b/harnesses/cognitive-lead-grok/skills/testing-verification/SKILL.md
index 92eb180..22d3bd3 100644
--- a/harnesses/cognitive-lead-grok/skills/testing-verification/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/testing-verification/SKILL.md
@@ -41,6 +41,14 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships

 Trivial single-file changes with zero behavior delta (typo fixes, comment-only, pure renames proven by the suite) may skip NEW tests — but the existing suite must still run green. The exemption is logged in the task file with one line. Anything touching logic, money, auth, or migrations never qualifies.

+## Pre-QA Edge-Case Self-Check
+
+Before transitioning to QA, run this 3-point check on every changed surface:
+
+1. **Live Schema & Migration Names:** Grep live migrations and schemas for exact production index, column, and constraint names before referencing them in code or queries.
+2. **Parser Fuzzing:** Fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs to prove fail-closed handling.
+3. **Interactive & Coarse-Pointer UI:** Test keyboard shortcuts in hidden, collapsed, and Focus modes, and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).
+
 ## Verification Contract

 - Run the project's test command BEFORE claiming done — see the active stack skill's **Strict Tooling Gate** section for the exact `test` step and its prerequisites (format, lint, typecheck, and security must pass first).
diff --git a/harnesses/cognitive-lead-muse/prompts/brain.md b/harnesses/cognitive-lead-muse/prompts/brain.md
index b10698a..4dead6e 100644
--- a/harnesses/cognitive-lead-muse/prompts/brain.md
+++ b/harnesses/cognitive-lead-muse/prompts/brain.md
@@ -68,7 +68,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -142,7 +142,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-muse/prompts/system-prompt.md b/harnesses/cognitive-lead-muse/prompts/system-prompt.md
index 643906b..6efe75b 100644
--- a/harnesses/cognitive-lead-muse/prompts/system-prompt.md
+++ b/harnesses/cognitive-lead-muse/prompts/system-prompt.md
@@ -68,7 +68,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -142,7 +142,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-opencode/README.md b/harnesses/cognitive-lead-opencode/README.md
index b694701..1730d3d 100644
--- a/harnesses/cognitive-lead-opencode/README.md
+++ b/harnesses/cognitive-lead-opencode/README.md
@@ -1,6 +1,6 @@
 # Cognitive Lead OpenCode Baseline Plugin (`cognitive-lead-opencode`)

-Packages the canonical OpenCode V2 Hands configuration (`default_agent: "cognitive-executor"`, `cognitive-discovery` subagent, 27 HQ skills, 7 loopback MCP singletons, and Zero-Autonomous-Commit permissions) as a self-contained plugin bundle under `harnesses/cognitive-lead-opencode/`.
+Packages the canonical OpenCode V2 Hands configuration (`default_agent: "cognitive-executor"`, `cognitive-discovery` subagent, 26 HQ skills, 7 loopback MCP singletons, and Zero-Autonomous-Commit permissions) as a self-contained plugin bundle under `harnesses/cognitive-lead-opencode/`.

 ## What is Included

@@ -8,7 +8,7 @@ Packages the canonical OpenCode V2 Hands configuration (`default_agent: "cogniti
 - `opencode.json.template`: Canonical OpenCode V2 configuration (`default_agent: "cognitive-executor"`, 7 remote MCP singletons on `127.0.0.1:8101-8103, 8106-8109`, and V2 `permission` rules).
 - `agents/cognitive-executor.md` & `agents/cognitive-discovery.md`: Generated verbatim from `agents/*.md` by `scripts/build_antigravity_plugin.py`.
 - `agents/cognitive-brain.md` & `brain-profile/`: Prompt-only Brain agent generated verbatim from `system-prompt.md` (deny-all primary agent, no banner inside the prompt body), plus an isolated profile whose `opencode.json` sets `default_agent: "cognitive-brain"`. The Brain profile installs to `~/.config/opencode-brain/`, never into the main profile.
-- `skills/*/`: All 27 HQ skills generated verbatim from `skill-templates/*/`.
+- `skills/*/`: All 26 HQ skills generated verbatim from `skill-templates/*/`.
 - `scripts/zac_guard.py`: Shared Zero-Autonomous-Commit command guard helper.

 ## Install & Sync
diff --git a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
index 13fce39..81e5f32 100644
--- a/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/agents/cognitive-brain.md
@@ -77,7 +77,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -151,7 +151,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
index 13fce39..81e5f32 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/.opencode/agents/cognitive-brain.md
@@ -77,7 +77,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -151,7 +151,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
index 13fce39..81e5f32 100644
--- a/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
+++ b/harnesses/cognitive-lead-opencode/brain-profile/agents/cognitive-brain.md
@@ -77,7 +77,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -151,7 +151,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/harnesses/cognitive-lead-opencode/plugin.json b/harnesses/cognitive-lead-opencode/plugin.json
index f3fa8a9..22dee07 100644
--- a/harnesses/cognitive-lead-opencode/plugin.json
+++ b/harnesses/cognitive-lead-opencode/plugin.json
@@ -2,7 +2,7 @@
   "name": "cognitive-lead-opencode",
   "displayName": "Cognitive Lead (OpenCode Baseline Hands)",
   "version": "0.1.0",
-  "description": "Canonical OpenCode V2 Hands plugin bundle for the Cognitive Lead AI HQ: cognitive-executor default agent, cognitive-discovery subagent, 27 HQ skills, 8 loopback MCP singletons, and Zero-Autonomous-Commit permissions for CLI and opencode acp.",
+  "description": "Canonical OpenCode V2 Hands plugin bundle for the Cognitive Lead AI HQ: cognitive-executor default agent, cognitive-discovery subagent, 26 HQ skills, 8 loopback MCP singletons, and Zero-Autonomous-Commit permissions for CLI and opencode acp.",
   "defaultAgent": "cognitive-executor",
   "agents": [
     "agents/cognitive-executor.md",
diff --git a/harnesses/cognitive-lead-opencode/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-opencode/skills/brain-orchestration/SKILL.md
deleted file mode 100644
index 3b7261b..0000000
--- a/harnesses/cognitive-lead-opencode/skills/brain-orchestration/SKILL.md
+++ /dev/null
@@ -1,37 +0,0 @@
----
-name: brain-orchestration
-description: How the Cognitive Lead Brain/Hands platform works - participants, seven seats, stages, approval gates, and output-recovery contracts.
----
-
-# Brain Orchestration
-
-## Authoritative Contract
-
-The unified system prompt and executor contract are the authoritative source. This skill distills them for downstream harness projects. On any conflict, the deployed contract wins.
-
-## Participants
-
-- Manager: human supervisor and approval gatekeeper — approves plans, relays discovery reports and task files, and issues "Approved for closure" / "Close task" verbatim; owns remote pushes and service restarts.
-- Brain: the Cognitive Lead AI orchestrator persona set — produces plans and fenced XML task blocks; no direct file, terminal, or web access.
-- Hands: the local Cognitive Executor agent — executes XML tasks, runs verification, stages via approved mechanisms under Zero-Autonomous-Commit (ZAC).
-- Discovery subagents: read-only context gathering, up to 4 concurrent.
-
-## The Seven Seats
-
-Software Architect (system design, contracts, roadmaps), UI/UX Designer (design system, a11y), Senior Programmer (implementation task authoring, orchestration), Project Planner (Kanban file state), Sprint Strategist (scope, capacity, MoSCoW), QA Engineer (adversarial verdicts: QA_PASSED / QA_REJECTED), Code Reviewer (blueprint and standards audit: APPROVED, APPROVED_WITH_CHANGES, REJECTED_NEEDS_FIXES, PO_REVIEW_PENDING). Design work uses Software Architect and UI/UX Designer; programming uses Senior Programmer; brainstorming convenes all seven as a report; verdicts and closure route through QA Engineer, Code Reviewer, and the Manager.
-
-## Stages and Routing
-
-The unified system prompt carries the full seven-seat roster; stage artifacts are not shipped. Workflow stages: plan, implement, qa, review, closure, sprint, planner, brainstorm.
-
-## Working Method
-
-The 9-step production line: discovery, optional brainstorm (required only when cross-disciplinary AND hard to reverse), blueprint, Manager plan approval, implementation, adversarial QA, code review, PO closure approval, next-task transition. The Brain plans only from grounded context (a saved discovery report or verified `#Lstart-end` slices) and returns `missing_context` otherwise.
-
-## Approvals
-
-The platform runs a single supervised workflow with fenced XML handoffs and saved discovery report paths. The Manager approves plans (`Approved`) and closures (`Approved for closure` / `Close task`, pasted directly above the closure XML in the Hands chat). Approval phrases match as English literals only; blanket acknowledgements never count.
-
-## Output Contracts
-
-Structured blocks (`hands_implementation_task`, `hands_discovery_task`, `hands_combined_task`, `failure_report`, `hotfix`) ship in fenced XML; a body carrying its own fenced code wraps in four backticks. Pruned or truncated tool output follows the executor's mandatory omitted-content recovery gate: a cache omission is one `read_omitted_content` call by Content ID or one cheap source re-run; a truncated code-mode return is re-read at the exact range; recovery is bounded to two attempts per payload.
diff --git a/harnesses/cognitive-lead-opencode/skills/governance/SKILL.md b/harnesses/cognitive-lead-opencode/skills/governance/SKILL.md
index 0520584..6e06bcf 100644
--- a/harnesses/cognitive-lead-opencode/skills/governance/SKILL.md
+++ b/harnesses/cognitive-lead-opencode/skills/governance/SKILL.md
@@ -17,6 +17,7 @@ Meta skill combining **audit-agents** (project-agnostic Agent Protocol Auditor),
 - **Living Folder Docs:** every slice needs sibling `README.md` + `DECISIONS.md` with code pointers; keep in sync. Pair onboarding and audits with `code-search` (`get_directory_tree`, `build_graph`, `god_nodes`, `extract_signatures`) to identify architectural hubs and module boundaries.
 - **Financial Ledger:** snapshot-on-write + `$ifNull` precedence + alerting + deep merge. **DSP:** `set -euo pipefail`, never mask with `2>/dev/null`.
 - **Lite Mode / Night Mode:** deprecated. Every task follows the full workflow; no bypass. Purge if found.
+- **Deprecated & Retired Artifacts Purge Rule:** auto-purge retired prose in active docs while preserving historical archives and negative tests; require explicit Manager confirmation before deleting retired files or `.env` keys; audit `.env` files by key names only (never read or print secret values) and take a mode `0600` backup in a `0700` directory before key removal.
 - **Task numbers:** only in code comments, `CHANGELOG.md`, task files, history archives, HTML comments. Never in prompt prose.
 - **Edit discipline:** native edit/file-write tools only. No python/shell/heredoc/`sed -i` edits.
 - **Multi-harness portability:** `AGENTS.md` and `skill-templates/*/` are the canonical cross-harness sources (OpenCode, Antigravity, Cursor, Grok, Gemini CLI); never hand-edit generated `harnesses/` copies.
diff --git a/harnesses/cognitive-lead-opencode/skills/governance/templates/audit.md b/harnesses/cognitive-lead-opencode/skills/governance/templates/audit.md
index d411c81..48f172b 100644
--- a/harnesses/cognitive-lead-opencode/skills/governance/templates/audit.md
+++ b/harnesses/cognitive-lead-opencode/skills/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: Ignore obsolete mode config files only if they exist from legacy checkouts; do not scaffold or require `.opencode/cognitive-mode.json` in new projects.
+- **Retired Mode Config Is Deprecated**: Do not scaffold or treat `.opencode/cognitive-mode.json` as active tooling; classify it under the **Deprecated & Retired Artifacts Purge Rule** below for Manager-confirmed deletion.

 ## Target Audit Criteria

@@ -39,7 +39,11 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Goal Plugin Runtime State**: Goal plugin file state (`[PROJECT_ROOT]/.opencode/goals/` per-session state plus evidence sidecars, the legacy `[PROJECT_ROOT]/.opencode/goal-state.json` and `[PROJECT_ROOT]/.opencode/goal-evidence.json` read fallbacks, `[PROJECT_ROOT]/STOP_GOAL`, `[PROJECT_ROOT]/.opencode/STOP_GOAL`) is runtime state only and MUST be gitignored. It is external scratch and never replaces decentralized task truth.

 - **Living Folder Docs Sibling Inspection**: AGENTS.md MUST instruct agents to inspect sibling README.md and DECISIONS.md before editing code in any component or vertical slice directory, and update them when domain contracts or architectural decisions change.
@@ -422,7 +426,11 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Task-Number Reference Discipline**: `AGENTS.md` MUST include a guardrail restricting task-number references to code comments, CHANGELOG entries, task files, history archives, and HTML comments — never in visible prompt prose, headings, or skill instructions. `docs/conventions.md` MUST contain a `## Task-Number Reference Discipline` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Living Folder Docs Standard**: docs/conventions.md MUST contain a ## Living Folder Docs Standard section, and AGENTS.md must mandate sibling doc inspection before component edits.
 - **Multi-Harness Parity (when applicable)**: When a repo builds multi-CLI harness bundles from `agents/*.md` and `skill-templates/*/`, `AGENTS.md` MUST forbid hand-editing generated `harnesses/` copies and require regenerating + validating them via `scripts/build_antigravity_plugin.py`. Keep `AGENTS.md` concise (respecting hierarchical discovery and size budgets such as Codex CLI's 32 KiB limit) by routing deep specs into `docs/` and `skill-templates/`.

@@ -437,6 +445,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:

 - **Deprecated Sections Purge**: If any file contains deprecated sections (`## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`), strip those sections cleanly. Do NOT add them back. Record the removal in the audit report under a dedicated "Deprecated Sections Purged" note.
 - **Lite Mode Purge**: If any live file (excluding `tasks/archive/`, `tasks/completed/`, `docs/history/`, `CHANGELOG.md` history, and `prompts/archive/`) contains Lite Mode markers (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`, `Escalating from Lite Mode`), strip the Lite Mode block and every bypass/escalation/justification sentence, keep the full execution workflow unconditional, and record under "Deprecated Sections Purged". Do NOT add them back.
+- **Deprecated & Retired Artifacts Resolution**: Auto-purge retired prose from active docs while preserving historical records and negative-assertion tests; list retired files/directories for Manager-confirmed deletion; audit `.env` files by key names only (never print values) and require a mode `0600` backup inside a `0700` directory plus explicit Manager confirmation before removing any key.

 ### Summary Phase

diff --git a/harnesses/cognitive-lead-opencode/skills/testing-verification/SKILL.md b/harnesses/cognitive-lead-opencode/skills/testing-verification/SKILL.md
index 92eb180..22d3bd3 100644
--- a/harnesses/cognitive-lead-opencode/skills/testing-verification/SKILL.md
+++ b/harnesses/cognitive-lead-opencode/skills/testing-verification/SKILL.md
@@ -41,6 +41,14 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships

 Trivial single-file changes with zero behavior delta (typo fixes, comment-only, pure renames proven by the suite) may skip NEW tests — but the existing suite must still run green. The exemption is logged in the task file with one line. Anything touching logic, money, auth, or migrations never qualifies.

+## Pre-QA Edge-Case Self-Check
+
+Before transitioning to QA, run this 3-point check on every changed surface:
+
+1. **Live Schema & Migration Names:** Grep live migrations and schemas for exact production index, column, and constraint names before referencing them in code or queries.
+2. **Parser Fuzzing:** Fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs to prove fail-closed handling.
+3. **Interactive & Coarse-Pointer UI:** Test keyboard shortcuts in hidden, collapsed, and Focus modes, and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).
+
 ## Verification Contract

 - Run the project's test command BEFORE claiming done — see the active stack skill's **Strict Tooling Gate** section for the exact `test` step and its prerequisites (format, lint, typecheck, and security must pass first).
diff --git a/mcp-context-server/friction_sensor.py b/mcp-context-server/friction_sensor.py
index d955f79..4ab677b 100644
--- a/mcp-context-server/friction_sensor.py
+++ b/mcp-context-server/friction_sensor.py
@@ -97,7 +97,10 @@ _SECRET_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (

 _TASK_FRICTION_RULES: tuple[tuple[re.Pattern[str], str, str, str], ...] = (
     (
-        re.compile(r"VERDICT:\s*QA_REJECTED"),
+        re.compile(
+            r"VERDICT:\s*QA_REJECTED|\bQA\s+Rejection\s*#|\bQA\s+Round\s+\d+\s+Hotfix\b",
+            re.IGNORECASE,
+        ),
         "qa_rejection",
         "high",
         "Task recorded VERDICT: QA_REJECTED during QA audit",
@@ -346,6 +349,60 @@ def record_friction_event_data(
     return record


+_ANY_L2_HEADING_RE = re.compile(r"^##(?!#)\s+")
+_AUDIT_SECTION_HEADING_RE = re.compile(
+    r"^##(?!#)\s+(?:(?:OpenCode\s+)?Execution\s+Log\b|Verification\s+Evidence\b)",
+    re.IGNORECASE,
+)
+# CommonMark fenced code block opener: >=3 backticks with no backticks in info string
+# (prevents inline code prose like "```diff` marker" from opening a fence).
+_FENCE_OPEN_RE = re.compile(r"^(`{3,})[^`]*$")
+_FENCE_CLOSE_RE = re.compile(r"^(`{3,})\s*$")
+
+
+def _iter_audit_section_lines(raw: str):
+    """Yield ``(line_no, line)`` strictly inside Execution Log and Verification Evidence.
+
+    Strips ``<!-- BEGIN_GIT_DIFF -->`` and everything below it first, then tracks
+    level-2 (``## ``) section headings outside CommonMark backtick code fences so
+    prose inside ``## Goal``, ``## Acceptance Criteria``, ``## Local TODOs``, or META
+    verbatim ``#### Verification Evidence (verbatim)`` blocks never triggers false
+    passive friction events, while preserving exact 1-based file line numbers for
+    ``evidence_ref`` citations.
+
+    Args:
+        raw: Full raw Markdown text of a task file.
+
+    Yields:
+        Tuples of ``(1-based line_no, line_text)`` belonging to allowed audit sections.
+    """
+    body = raw.split(_DIFF_START_MARKER, 1)[0]
+    in_audit_section = False
+    fence_len = 0
+    for line_no, line in enumerate(body.splitlines(), start=1):
+        stripped = line.strip()
+        if fence_len == 0:
+            open_match = _FENCE_OPEN_RE.match(stripped)
+            if open_match:
+                fence_len = len(open_match.group(1))
+                if in_audit_section:
+                    yield line_no, line
+                continue
+        else:
+            # Close only on a bare backtick fence at least as long as the opening fence.
+            close_match = _FENCE_CLOSE_RE.match(stripped)
+            if close_match and len(close_match.group(1)) >= fence_len:
+                fence_len = 0
+            if in_audit_section:
+                yield line_no, line
+            continue
+        if _ANY_L2_HEADING_RE.match(line):
+            in_audit_section = bool(_AUDIT_SECTION_HEADING_RE.match(line))
+            continue
+        if in_audit_section:
+            yield line_no, line
+
+
 def scan_task_execution_log_for_friction(
     project_root: Path,
     task_path: Path,
@@ -353,11 +410,10 @@ def scan_task_execution_log_for_friction(
     source: str = "commit_and_clean_task",
     clock: Clock = default_utc_clock,
 ) -> list[dict[str, Any]]:
-    """Scan a task file above ``<!-- BEGIN_GIT_DIFF -->`` and append passive friction events."""
+    """Scan a task file's audit sections and append passive friction events."""
     if not task_path.is_file() or task_path.is_symlink():
         return []
     raw = task_path.read_text(encoding="utf-8", errors="replace")
-    body = raw.split(_DIFF_START_MARKER, 1)[0]
     try:
         rel_path = task_path.resolve().relative_to(project_root.resolve()).as_posix()
     except ValueError:
@@ -367,7 +423,7 @@ def scan_task_execution_log_for_friction(

     seen_categories: set[str] = set()
     recorded: list[dict[str, Any]] = []
-    for line_no, line in enumerate(body.splitlines(), start=1):
+    for line_no, line in _iter_audit_section_lines(raw):
         for pattern, category, severity, summary in _TASK_FRICTION_RULES:
             if category in seen_categories:
                 continue
@@ -531,11 +587,10 @@ def _scan_closed_tasks_readonly(
     for tid, lane, path in selected:
         task_ids.append(tid)
         raw = path.read_text(encoding="utf-8", errors="replace")
-        body = raw.split(_DIFF_START_MARKER, 1)[0]
         rel = f"tasks/{lane}/{path.name}"
         source_name = "completed_task_scan" if lane == "completed" else "archive_task_scan"
         seen_cats: set[str] = set()
-        for line_no, line in enumerate(body.splitlines(), start=1):
+        for line_no, line in _iter_audit_section_lines(raw):
             for pattern, category, severity, summary in _TASK_FRICTION_RULES:
                 if category in seen_cats:
                     continue
diff --git a/mcp-context-server/server.py b/mcp-context-server/server.py
index 8adc1f5..2bbd41f 100755
--- a/mcp-context-server/server.py
+++ b/mcp-context-server/server.py
@@ -172,7 +172,16 @@ from bundle import (
 import friction_sensor


-mcp = FastMCP("CustomContext", host="127.0.0.1", port=8102)
+# Default to stateless Streamable HTTP so already-open IDE/OpenCode MCP clients
+# survive post-upgrade daemon restarts without "Session not found" errors.
+# Set MCP_STATELESS_HTTP=0 in a systemd override for instant stateful rollback.
+_STATELESS_HTTP = os.environ.get("MCP_STATELESS_HTTP", "1").strip().lower() not in (
+    "0",
+    "false",
+    "no",
+    "off",
+)
+mcp = FastMCP("CustomContext", host="127.0.0.1", port=8102, stateless_http=_STATELESS_HTTP)

 # Client-visible project-isolation warning (Task 279 F6/V1). When a caller
 # omits project_root the helper below falls back to the server cwd; stderr
diff --git a/mcp-lint-server/server.py b/mcp-lint-server/server.py
index 59bdaef..40f7d5c 100755
--- a/mcp-lint-server/server.py
+++ b/mcp-lint-server/server.py
@@ -54,7 +54,16 @@ _TASK_TYPE_SHORTHAND_HINTS: dict[str, str] = {

 # --- FastMCP Application ---

-mcp = FastMCP("LintServer", host="127.0.0.1", port=8101)
+# Default to stateless Streamable HTTP so already-open IDE/OpenCode MCP clients
+# survive post-upgrade daemon restarts without "Session not found" errors.
+# Set MCP_STATELESS_HTTP=0 in a systemd override for instant stateful rollback.
+_STATELESS_HTTP = os.environ.get("MCP_STATELESS_HTTP", "1").strip().lower() not in (
+    "0",
+    "false",
+    "no",
+    "off",
+)
+mcp = FastMCP("LintServer", host="127.0.0.1", port=8101, stateless_http=_STATELESS_HTTP)


 # Client-visible project-isolation warning (Task 279 F6/V1); see
@@ -149,19 +158,41 @@ def _check_markdown_basics(content: str, file_path: str) -> list[str]:
     # split). For regular Markdown files without the markers, behavior is
     # unchanged.
     in_diff_region = False
+    diff_fence_len = 0
     in_code_block = False
     in_source_evidence = False
     source_evidence_open_line = 0
+    # Match only a column-0 opening diff fence (e.g. ```diff or ````diff) inside the diff region.
+    diff_fence_open_re = re.compile(r"^(`{3,})diff\s*$")
     for i, line in enumerate(lines, 1):
         stripped = line.strip()
-        if stripped == "<!-- BEGIN_GIT_DIFF -->":
+        # Preserve leading indentation so unified-diff context lines (" <!-- END_GIT_DIFF -->")
+        # never match column-0 structural markers.
+        col0_line = line.rstrip(" \t\r")
+        if (
+            not in_code_block
+            and not in_diff_region
+            and col0_line == "<!-- BEGIN_GIT_DIFF -->"
+        ):
             in_diff_region = True
+            diff_fence_len = 0
             continue
-        if stripped == "<!-- END_GIT_DIFF -->":
-            in_diff_region = False
-            continue
-        # Skip everything inside the machine-generated diff region.
+        # Skip everything inside the machine-generated diff region. Only a column-0
+        # END_GIT_DIFF outside an open injected diff fence may terminate the region.
         if in_diff_region:
+            if diff_fence_len == 0:
+                if col0_line == "<!-- END_GIT_DIFF -->":
+                    in_diff_region = False
+                    continue
+                fence_match = diff_fence_open_re.match(line.rstrip("\r"))
+                if fence_match:
+                    diff_fence_len = len(fence_match.group(1))
+                    continue
+            else:
+                # Close the injected diff fence only on an exact column-0 matching fence.
+                if col0_line == "`" * diff_fence_len:
+                    diff_fence_len = 0
+                    continue
             continue

         # Track fenced code blocks (a ```source-evidence opener starts a
@@ -214,7 +245,7 @@ def _check_markdown_basics(content: str, file_path: str) -> list[str]:
             f"Unclosed ```source-evidence block detected "
             f"(opened at line {source_evidence_open_line})."
         )
-    elif in_code_block:
+    elif in_code_block or (in_diff_region and diff_fence_len > 0):
         issues.append("Unclosed code block detected.")

     return issues
diff --git a/mcp-memory-server/server.py b/mcp-memory-server/server.py
index 7e6ff4e..3f66047 100755
--- a/mcp-memory-server/server.py
+++ b/mcp-memory-server/server.py
@@ -23,7 +23,16 @@ from mcp.server.fastmcp import FastMCP

 MEMORY_DIR = Path(".opencode/memory")

-mcp = FastMCP("ProjectMemory", host="127.0.0.1", port=8103)
+# Default to stateless Streamable HTTP so already-open IDE/OpenCode MCP clients
+# survive post-upgrade daemon restarts without "Session not found" errors.
+# Set MCP_STATELESS_HTTP=0 in a systemd override for instant stateful rollback.
+_STATELESS_HTTP = os.environ.get("MCP_STATELESS_HTTP", "1").strip().lower() not in (
+    "0",
+    "false",
+    "no",
+    "off",
+)
+mcp = FastMCP("ProjectMemory", host="127.0.0.1", port=8103, stateless_http=_STATELESS_HTTP)

 # Client-visible project-isolation warning (Task 279 F6/V1); see
 # mcp-context-server for rationale. No absolute paths echoed (privacy).
diff --git a/mcp-planner-server/README.md b/mcp-planner-server/README.md
index b567814..dffaf58 100644
--- a/mcp-planner-server/README.md
+++ b/mcp-planner-server/README.md
@@ -9,7 +9,7 @@ dashboard on loopback port 8108.

 ## Files

-- `server.py` — MCP daemon entrypoint exposing `brain_turn`-style planning tools
+- `server.py` — MCP daemon entrypoint exposing planning tools
   (`plan_propose`, `plan_materialize`, `schedule_tasks`, `claim_next`, `qa_budget`,
   `milestone_status`, `plan_status`, `sprint_stats`, `sprint_daily_agenda`,
   `sprint_check_daily_quota`, `sprint_lock`) plus an embedded HTTP route
diff --git a/mcp-planner-server/server.py b/mcp-planner-server/server.py
index c1507df..6e2be51 100644
--- a/mcp-planner-server/server.py
+++ b/mcp-planner-server/server.py
@@ -69,7 +69,16 @@ sys.path.insert(0, str(Path(__file__).resolve().parent))

 from mcp.server.fastmcp import FastMCP

-mcp = FastMCP("Planner", host="127.0.0.1", port=8108)
+# Default to stateless Streamable HTTP so already-open IDE/OpenCode MCP clients
+# survive post-upgrade daemon restarts without "Session not found" errors.
+# Set MCP_STATELESS_HTTP=0 in a systemd override for instant stateful rollback.
+_STATELESS_HTTP = os.environ.get("MCP_STATELESS_HTTP", "1").strip().lower() not in (
+    "0",
+    "false",
+    "no",
+    "off",
+)
+mcp = FastMCP("Planner", host="127.0.0.1", port=8108, stateless_http=_STATELESS_HTTP)

 # Client-visible project-isolation warning (mirrors mcp-context-server pattern).
 _FALLBACK_FIRED: contextvars.ContextVar[bool] = contextvars.ContextVar(
@@ -799,6 +808,49 @@ Materialized by planner on {_utc_today().isoformat()}.
     )


+def _split_assignments(raw: str) -> tuple[list[str], str | None]:
+    """Split comma-separated schedule assignments without splitting bracketed dep lists.
+
+    Walks ``raw`` tracking ``[`` / ``]`` nesting depth so multi-dependency specs
+    such as ``546:2h:2027-01-05:[538,539,540]:M03`` stay intact as one entry while
+    top-level commas separate distinct assignments. Fails closed on unbalanced
+    brackets so callers never apply partial schedule writes.
+
+    Args:
+        raw: Comma-separated assignments string passed to ``schedule_tasks``.
+
+    Returns:
+        Tuple of ``(entries, error_message)``. When ``error_message`` is non-None,
+        ``entries`` is empty and the caller must abort without modifying files.
+    """
+    entries: list[str] = []
+    buf: list[str] = []
+    depth = 0
+    for ch in raw:
+        if ch == "[":
+            depth += 1
+            buf.append(ch)
+        elif ch == "]":
+            if depth == 0:
+                return [], "unbalanced ']' in assignments"
+            depth -= 1
+            buf.append(ch)
+        elif ch == "," and depth == 0:
+            # Flush completed top-level entry; ignore empty segments from extra commas.
+            item = "".join(buf).strip()
+            if item:
+                entries.append(item)
+            buf = []
+        else:
+            buf.append(ch)
+    if depth != 0:
+        return [], "unclosed '[' in assignments"
+    tail = "".join(buf).strip()
+    if tail:
+        entries.append(tail)
+    return entries, None
+
+
 @_project_tool
 def schedule_tasks(project_root: str, assignments: str) -> str:
     """Write planner metadata into existing task headers, deterministically.
@@ -828,9 +880,16 @@ def schedule_tasks(project_root: str, assignments: str) -> str:

     estimate_re = re.compile(r"^\d+(?:\.\d+)?h$")
     date_re = re.compile(r"^\d{4}-\d{2}-\d{2}$")
-    deps_re = re.compile(r"^\[?\s*\d+(\s*,\s*\d+)*\s*\]?$")
+    # Require either a single numeric id (338) or a balanced bracketed list ([538, 539, 540]).
+    # Anchor with \Z so trailing newlines cannot inject extra header lines.
+    deps_re = re.compile(r"^(?:\[\s*\d+(?:\s*,\s*\d+)*\s*\]|\d+)\Z")

-    entries = [e.strip() for e in assignments.split(",") if e.strip()]
+    entries, split_error = _split_assignments(assignments)
+    if split_error:
+        return (
+            f"Rejected 1 assignment(s); nothing was written.\n"
+            f"- {assignments.strip()} ({split_error})"
+        )
     if not entries:
         return "No assignments given. Use `id:estimate:deadline[:deps[:milestone]]`."

diff --git a/prompts/fragments/07-agent_skills_registry.md b/prompts/fragments/07-agent_skills_registry.md
index bcd5836..0597ac9 100644
--- a/prompts/fragments/07-agent_skills_registry.md
+++ b/prompts/fragments/07-agent_skills_registry.md
@@ -18,7 +18,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/prompts/fragments/personas/senior-programmer.md b/prompts/fragments/personas/senior-programmer.md
index c54d3b1..6906d58 100644
--- a/prompts/fragments/personas/senior-programmer.md
+++ b/prompts/fragments/personas/senior-programmer.md
@@ -4,5 +4,5 @@
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>
diff --git a/scripts/build_antigravity_plugin.py b/scripts/build_antigravity_plugin.py
index aad77b8..f20b50c 100644
--- a/scripts/build_antigravity_plugin.py
+++ b/scripts/build_antigravity_plugin.py
@@ -574,7 +574,7 @@ GEMINI_BANNER = """> **Gemini CLI (`gemini`) platform layer (generated; edit the


 def _copy_unsplit_skills(target_plugin: Path, out: dict[Path, bytes]) -> None:
-    """Copy all 27 HQ skills verbatim from `skill-templates/` into `target_plugin/skills/`."""
+    """Copy all HQ skills verbatim from `skill-templates/` into `target_plugin/skills/`."""
     for skill_dir in sorted(p for p in SKILL_SRC.iterdir() if p.is_dir()):
         if not (skill_dir / "SKILL.md").is_file():
             continue
diff --git a/scripts/smoke_test_setup.py b/scripts/smoke_test_setup.py
index 7d890d8..61ad782 100755
--- a/scripts/smoke_test_setup.py
+++ b/scripts/smoke_test_setup.py
@@ -591,10 +591,35 @@ def check_retired_relay_absent(
             ("repo.absent.cognitive_mode_json", repo_root / ".opencode" / "cognitive-mode.json"),
             ("repo.absent.mcp_brain_bridge", repo_root / "mcp-brain-bridge"),
             ("repo.absent.mcp_brain_service", repo_root / "services" / "mcp-brain.service"),
+            ("repo.absent.brain_orchestration", repo_root / "skill-templates" / "brain-orchestration"),
         )
         for name, path in repo_targets:
             exists = path.exists() or path.is_symlink()
             results.append(CheckResult(name, not exists, "absent" if not exists else f"unexpected: {path}"))
+        env_example = repo_root / ".env.example"
+        if env_example.is_file():
+            # Catch any active or commented retired BRAIN_* or COGNITIVE_MODE key assignment
+            # plus retired bridge/relay identifiers or port 8105.
+            retired_key_re = re.compile(r"^\s*#?\s*(BRAIN_[A-Z0-9_]+|COGNITIVE_MODE)\s*=")
+            retired_substrings = ("mcp-brain-bridge", "brain_turn", "relay_v2", "MCP_PORT=8105")
+            bad_lines: list[str] = []
+            for idx, line in enumerate(
+                env_example.read_text(encoding="utf-8", errors="replace").splitlines(),
+                start=1,
+            ):
+                key_match = retired_key_re.match(line)
+                if key_match:
+                    bad_lines.append(f"L{idx}:{key_match.group(1)}")
+                for tok in retired_substrings:
+                    if tok in line:
+                        bad_lines.append(f"L{idx}:{tok}")
+            results.append(
+                CheckResult(
+                    "repo.env_example.no_retired_brain_keys",
+                    not bad_lines,
+                    "clean" if not bad_lines else f"retired keys present: {', '.join(bad_lines[:5])}",
+                )
+            )
     if include_host:
         host_targets = (
             ("host.absent.mcp_brain_bridge", home_dir / ".config" / "opencode" / "mcp-brain-bridge"),
@@ -604,6 +629,112 @@ def check_retired_relay_absent(
         for name, path in host_targets:
             exists = path.exists() or path.is_symlink()
             results.append(CheckResult(name, not exists, "absent" if not exists else f"unexpected: {path}"))
+        retired_skill_dirs = (
+            home_dir / ".config" / "opencode" / "skills" / "brain-orchestration",
+            home_dir / ".gemini" / "config" / "plugins" / "cognitive-lead" / "skills" / "brain-orchestration",
+            home_dir / ".cursor" / "skills" / "brain-orchestration",
+            home_dir / ".grok" / "skills" / "brain-orchestration",
+        )
+        found_dirs = [str(p) for p in retired_skill_dirs if p.exists() or p.is_symlink()]
+        results.append(
+            CheckResult(
+                "host.absent.brain_orchestration",
+                not found_dirs,
+                "absent" if not found_dirs else f"unexpected: {', '.join(found_dirs)}",
+            )
+        )
+    return results
+
+
+def check_host_drift(
+    repo_root: Path = REPO_ROOT,
+    *,
+    home: Optional[Path] = None,
+) -> list[CheckResult]:
+    """Verify live host Brain launchers, shell strategy parity, and no orphan web-shell copies.
+
+    Read-only drift checks designed to catch host-side omissions missed by repo-only
+    harness validation:
+    1. ``~/.config/claude-brain/scripts/launch-brain.sh`` exists, is executable,
+       enforces ``--disallowedTools "mcp__*"``, and matches repo bytes when present.
+    2. ``~/.config/opencode/opencode-shell-strategy.md`` matches repo bytes.
+    3. ``~/.config/opencode-brain/agents/cognitive-brain.md`` (and its optional
+       ``.opencode/agents/cognitive-brain.md`` mirror) matches repo bytes.
+    4. ``~/.config/opencode/scripts/`` contains zero stale ``web-shell*`` copies.
+    """
+    home_dir = home or Path.home()
+    results: list[CheckResult] = []
+
+    # 1. Claude Brain launcher: exists, executable, --disallowedTools flag, and byte parity.
+    claude_host = home_dir / ".config" / "claude-brain" / "scripts" / "launch-brain.sh"
+    claude_repo = repo_root / "harnesses" / "cognitive-lead-claude" / "scripts" / "launch-brain.sh"
+    if not claude_host.is_file():
+        results.append(CheckResult("host.claude_brain.launcher", False, f"missing: {claude_host}"))
+    else:
+        is_exec = os.access(claude_host, os.X_OK)
+        host_bytes = claude_host.read_bytes()
+        has_flag = b'--disallowedTools "mcp__*"' in host_bytes
+        parity_ok = (not claude_repo.is_file()) or (host_bytes == claude_repo.read_bytes())
+        ok = is_exec and has_flag and parity_ok
+        detail = f"exec={is_exec}, disallowed_tools={has_flag}, parity={parity_ok}"
+        results.append(CheckResult("host.claude_brain.launcher", ok, detail))
+
+    # 2. OpenCode shell strategy parity against docs/opencode-shell-strategy.md.
+    strat_host = home_dir / ".config" / "opencode" / "opencode-shell-strategy.md"
+    strat_repo = repo_root / "docs" / "opencode-shell-strategy.md"
+    if not strat_host.is_file():
+        results.append(
+            CheckResult("host.opencode.shell_strategy_parity", False, f"missing: {strat_host}")
+        )
+    elif not strat_repo.is_file():
+        results.append(
+            CheckResult("host.opencode.shell_strategy_parity", False, f"missing repo source: {strat_repo}")
+        )
+    else:
+        ok = strat_host.read_bytes() == strat_repo.read_bytes()
+        results.append(
+            CheckResult(
+                "host.opencode.shell_strategy_parity",
+                ok,
+                "in sync" if ok else f"drift vs {strat_repo.name}",
+            )
+        )
+
+    # 3. OpenCode Brain agent parity (primary + optional .opencode mirror).
+    brain_repo = repo_root / "harnesses" / "cognitive-lead-opencode" / "agents" / "cognitive-brain.md"
+    brain_primary = home_dir / ".config" / "opencode-brain" / "agents" / "cognitive-brain.md"
+    brain_mirror = home_dir / ".config" / "opencode-brain" / ".opencode" / "agents" / "cognitive-brain.md"
+    if not brain_repo.is_file():
+        results.append(
+            CheckResult("host.opencode_brain.agent_parity", False, f"missing repo source: {brain_repo}")
+        )
+    elif not brain_primary.is_file():
+        results.append(
+            CheckResult("host.opencode_brain.agent_parity", False, f"missing: {brain_primary}")
+        )
+    else:
+        repo_bytes = brain_repo.read_bytes()
+        primary_ok = brain_primary.read_bytes() == repo_bytes
+        mirror_ok = (not brain_mirror.is_file()) or (brain_mirror.read_bytes() == repo_bytes)
+        ok = primary_ok and mirror_ok
+        results.append(
+            CheckResult(
+                "host.opencode_brain.agent_parity",
+                ok,
+                "in sync" if ok else f"primary_ok={primary_ok}, mirror_ok={mirror_ok}",
+            )
+        )
+
+    # 4. Absence of stale orphan ~/.config/opencode/scripts/web-shell* copies.
+    scripts_dir = home_dir / ".config" / "opencode" / "scripts"
+    orphans = sorted(p.name for p in scripts_dir.glob("web-shell*")) if scripts_dir.is_dir() else []
+    results.append(
+        CheckResult(
+            "host.opencode.no_orphan_web_shell",
+            not orphans,
+            "absent" if not orphans else f"stale copies: {', '.join(orphans)}",
+        )
+    )
     return results


@@ -835,6 +966,7 @@ def run_suite(
             )
         )
         results.extend(check_brain_viewer_unit_path(repo_root))
+        results.extend(check_host_drift(repo_root))
         results.extend(check_host_clis_and_installs(repo_root))

     if with_pytest:
diff --git a/skill-templates/DECISIONS.md b/skill-templates/DECISIONS.md
index 0b2261b..7155e7a 100644
--- a/skill-templates/DECISIONS.md
+++ b/skill-templates/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: skill-templates

+## [2026-12-29] ADR-016: Retire brain-orchestration skill template
+
+- **Context:** `skill-templates/brain-orchestration/SKILL.md` had zero runtime imports, duplicated workflow rules already enforced by unified `system-prompt.md` and `docs/architecture.md`, and multiplied into generated copies across five harnesses.
+- **Decision:** Delete `skill-templates/brain-orchestration/`, remove its contract test and skills-registry bullet, update canonical skill counts (`27 -> 26` HQ skills, `28 -> 27` Cursor/Grok/Gemini skills, `248 -> 243` generated harness files), and enforce its absence in `tests/test_prompt_sync.py`.
+- **Consequences:** Zero redundant skill copies remain in `harnesses/` or host skill directories, while unified `system-prompt.md` remains the single authoritative Brain workflow specification.
+- **Rollback:** Restore `skill-templates/brain-orchestration/SKILL.md`, its registry entry, and `tests/test_brain_orchestration_skill.py`, then re-run `assemble_system_prompt.py` and `build_antigravity_plugin.py`.
+
 ## [2026-12-27] ADR-015: Brain orchestration skill describes the unified prompt

 - **Context:** The portable Brain orchestration skill still routed `brain_turn` stages through a stage manifest and described `automatic` as a live third cognitive mode.
diff --git a/skill-templates/README.md b/skill-templates/README.md
index 4418d7f..06d79ce 100644
--- a/skill-templates/README.md
+++ b/skill-templates/README.md
@@ -2,11 +2,11 @@

 ## Duties

-Project-agnostic skill template catalog: source of truth copied into `.opencode/skills/` workspaces and third-party projects. Covers stacks (Android, Spring, Next.js, FastAPI, etc.), workflows (kanban-lifecycle, testing-verification, prompt-refactor), platform bridges (Brain orchestration, Telegram, GitHub, Blowsh).
+Project-agnostic skill template catalog: source of truth copied into `.opencode/skills/` workspaces and third-party projects. Covers stacks (Android, Spring, Next.js, FastAPI, etc.), workflows (kanban-lifecycle, testing-verification, prompt-refactor), platform bridges (Telegram, GitHub, Blowsh).

 ## Files

-- `*/SKILL.md` — One directory per skill (26 templates: `android-kotlin`, `brain-orchestration`, `governance`, `kanban-lifecycle`, `openui`, `prompt-refactor`, `testing-verification`, `telegram-suite`, and others).
+- `*/SKILL.md` — One directory per skill (26 templates: `android-kotlin`, `governance`, `kanban-lifecycle`, `openui`, `prompt-refactor`, `testing-verification`, `telegram-suite`, and others).
 - `governance/templates/opencode-init/references/` and `governance/templates/opencode-init/scripts/` — Init scaffolding references and helpers.

 ## Key Risks & Invariants
@@ -14,12 +14,11 @@ Project-agnostic skill template catalog: source of truth copied into `.opencode/
 - HQ-only scaffolding (`09-hands_protocols.md` rules, prompt fragments) must never leak into project-agnostic templates.
 - Task-number references live only in code comments, CHANGELOG, task files, and HTML comments; never in prompt prose.
 - Template edits propagate to all downstream projects; keep them project-agnostic.
-- Portable-core split is test-enforced for versioning and Brain orchestration: harness identifiers and HQ repository paths belong only in the labeled optional profile or deployed-contract wording.
-- Single-mode workflow: `code-search`, task generation, the governance audit, and `brain-orchestration` describe one direct workflow returning a saved report path and fenced QA/review prompts to the Manager.
+- Portable-core split is test-enforced for versioning: harness identifiers and HQ repository paths belong only in the labeled optional profile or deployed-contract wording.
+- Single-mode workflow: `code-search`, task generation, and the governance audit describe one direct workflow returning a saved report path and fenced QA/review prompts to the Manager.
 - Kanban ID discovery uses basename-anchored `find ... -exec basename {} \;` so directory names cannot mint false numeric IDs.
-- Archive template Step 6b may offer `build_retrospective_digest` only when the Manager asks for a retrospective, and never exports an HQ issue without explicit Manager approval. The portable catalog stays at 27 skills.
+- Archive template Step 6b may offer `build_retrospective_digest` only when the Manager asks for a retrospective, and never exports an HQ issue without explicit Manager approval. The portable catalog stays at 26 skills.
 - `prompt-refactor` emits a private-deliberation `<justification>` block and never the banned reasoning-extraction tag.
 - `prompt-refactor` also normalizes voice-to-text and mixed-language input before translation: strip disfluencies, resolve backtracking, restore canonical English technical tokens, stay always-English, and keep HQ repository paths out of the portable template. Standalone English approval literals bypass refactoring unmodified.
 - `openui` stays under the 23,000-byte Antigravity ceiling, keeps the HQ Chat Boundary, and documents a Visual Composition Playbook for on-demand chat previews only.
-- `brain-orchestration` documents the single direct Brain/Hands workflow while staying project-agnostic.
 - Multi-harness parity: `scripts/build_antigravity_plugin.py` copies every skill from this directory into Antigravity (`harnesses/cognitive-lead-agy/skills/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md` to fit its 24 KB limit) and unsplit into Cursor (`harnesses/cognitive-lead-cursor/skills/`), Grok Build (`harnesses/cognitive-lead-grok/skills/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/skills/`). Edit skills here only, then rebuild and reinstall all global targets (`agy plugin install`, `~/.cursor/skills/`, `~/.grok/skills/`, the Gemini extension `skills/`, never `~/.agents/skills/`).
diff --git a/skill-templates/brain-orchestration/SKILL.md b/skill-templates/brain-orchestration/SKILL.md
deleted file mode 100644
index 3b7261b..0000000
--- a/skill-templates/brain-orchestration/SKILL.md
+++ /dev/null
@@ -1,37 +0,0 @@
----
-name: brain-orchestration
-description: How the Cognitive Lead Brain/Hands platform works - participants, seven seats, stages, approval gates, and output-recovery contracts.
----
-
-# Brain Orchestration
-
-## Authoritative Contract
-
-The unified system prompt and executor contract are the authoritative source. This skill distills them for downstream harness projects. On any conflict, the deployed contract wins.
-
-## Participants
-
-- Manager: human supervisor and approval gatekeeper — approves plans, relays discovery reports and task files, and issues "Approved for closure" / "Close task" verbatim; owns remote pushes and service restarts.
-- Brain: the Cognitive Lead AI orchestrator persona set — produces plans and fenced XML task blocks; no direct file, terminal, or web access.
-- Hands: the local Cognitive Executor agent — executes XML tasks, runs verification, stages via approved mechanisms under Zero-Autonomous-Commit (ZAC).
-- Discovery subagents: read-only context gathering, up to 4 concurrent.
-
-## The Seven Seats
-
-Software Architect (system design, contracts, roadmaps), UI/UX Designer (design system, a11y), Senior Programmer (implementation task authoring, orchestration), Project Planner (Kanban file state), Sprint Strategist (scope, capacity, MoSCoW), QA Engineer (adversarial verdicts: QA_PASSED / QA_REJECTED), Code Reviewer (blueprint and standards audit: APPROVED, APPROVED_WITH_CHANGES, REJECTED_NEEDS_FIXES, PO_REVIEW_PENDING). Design work uses Software Architect and UI/UX Designer; programming uses Senior Programmer; brainstorming convenes all seven as a report; verdicts and closure route through QA Engineer, Code Reviewer, and the Manager.
-
-## Stages and Routing
-
-The unified system prompt carries the full seven-seat roster; stage artifacts are not shipped. Workflow stages: plan, implement, qa, review, closure, sprint, planner, brainstorm.
-
-## Working Method
-
-The 9-step production line: discovery, optional brainstorm (required only when cross-disciplinary AND hard to reverse), blueprint, Manager plan approval, implementation, adversarial QA, code review, PO closure approval, next-task transition. The Brain plans only from grounded context (a saved discovery report or verified `#Lstart-end` slices) and returns `missing_context` otherwise.
-
-## Approvals
-
-The platform runs a single supervised workflow with fenced XML handoffs and saved discovery report paths. The Manager approves plans (`Approved`) and closures (`Approved for closure` / `Close task`, pasted directly above the closure XML in the Hands chat). Approval phrases match as English literals only; blanket acknowledgements never count.
-
-## Output Contracts
-
-Structured blocks (`hands_implementation_task`, `hands_discovery_task`, `hands_combined_task`, `failure_report`, `hotfix`) ship in fenced XML; a body carrying its own fenced code wraps in four backticks. Pruned or truncated tool output follows the executor's mandatory omitted-content recovery gate: a cache omission is one `read_omitted_content` call by Content ID or one cheap source re-run; a truncated code-mode return is re-read at the exact range; recovery is bounded to two attempts per payload.
diff --git a/skill-templates/governance/SKILL.md b/skill-templates/governance/SKILL.md
index 0520584..6e06bcf 100644
--- a/skill-templates/governance/SKILL.md
+++ b/skill-templates/governance/SKILL.md
@@ -17,6 +17,7 @@ Meta skill combining **audit-agents** (project-agnostic Agent Protocol Auditor),
 - **Living Folder Docs:** every slice needs sibling `README.md` + `DECISIONS.md` with code pointers; keep in sync. Pair onboarding and audits with `code-search` (`get_directory_tree`, `build_graph`, `god_nodes`, `extract_signatures`) to identify architectural hubs and module boundaries.
 - **Financial Ledger:** snapshot-on-write + `$ifNull` precedence + alerting + deep merge. **DSP:** `set -euo pipefail`, never mask with `2>/dev/null`.
 - **Lite Mode / Night Mode:** deprecated. Every task follows the full workflow; no bypass. Purge if found.
+- **Deprecated & Retired Artifacts Purge Rule:** auto-purge retired prose in active docs while preserving historical archives and negative tests; require explicit Manager confirmation before deleting retired files or `.env` keys; audit `.env` files by key names only (never read or print secret values) and take a mode `0600` backup in a `0700` directory before key removal.
 - **Task numbers:** only in code comments, `CHANGELOG.md`, task files, history archives, HTML comments. Never in prompt prose.
 - **Edit discipline:** native edit/file-write tools only. No python/shell/heredoc/`sed -i` edits.
 - **Multi-harness portability:** `AGENTS.md` and `skill-templates/*/` are the canonical cross-harness sources (OpenCode, Antigravity, Cursor, Grok, Gemini CLI); never hand-edit generated `harnesses/` copies.
diff --git a/skill-templates/governance/templates/audit.md b/skill-templates/governance/templates/audit.md
index d411c81..48f172b 100644
--- a/skill-templates/governance/templates/audit.md
+++ b/skill-templates/governance/templates/audit.md
@@ -9,7 +9,7 @@
 - **Absent-File Policy**: If optional architectural files (`DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`) do NOT exist in `[PROJECT_ROOT]`, SKIP them gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. DO NOT scaffold or create them unless explicitly instructed.
 - **OpenCode Isolation**: You are STRICTLY FORBIDDEN from creating `.opencode/` scaffolding inside third-party projects. Only inspect `.opencode/` if `[PROJECT_ROOT]/.opencode/` ALREADY exists OR if the user passes `with_opencode: true`.
 - **Session-Compact Config Is Agent Tooling**: `[PROJECT_ROOT]/.opencode/smart-compact.jsonc` is deliberate, agent-managed configuration for the context-compaction plugin. IGNORE it entirely: never flag it as OpenCode scaffolding, never patch or delete it, and never demand it be added to `.gitignore`. Report it only if the Manager explicitly asks about compaction settings.
-- **Cognitive Mode Config Is Agent Tooling**: Ignore obsolete mode config files only if they exist from legacy checkouts; do not scaffold or require `.opencode/cognitive-mode.json` in new projects.
+- **Retired Mode Config Is Deprecated**: Do not scaffold or treat `.opencode/cognitive-mode.json` as active tooling; classify it under the **Deprecated & Retired Artifacts Purge Rule** below for Manager-confirmed deletion.

 ## Target Audit Criteria

@@ -39,7 +39,11 @@ The `AGENTS.md` file MUST explicitly contain the following operational constrain
 - **Universal Financial Ledger Standard**: `AGENTS.md` MUST include a guardrail requiring snapshot-on-write for financial mutations and `$ifNull` precedence for monetary aggregations. `docs/conventions.md` MUST contain a `## Universal Financial Ledger Standard` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Goal Plugin Runtime State**: Goal plugin file state (`[PROJECT_ROOT]/.opencode/goals/` per-session state plus evidence sidecars, the legacy `[PROJECT_ROOT]/.opencode/goal-state.json` and `[PROJECT_ROOT]/.opencode/goal-evidence.json` read fallbacks, `[PROJECT_ROOT]/STOP_GOAL`, `[PROJECT_ROOT]/.opencode/STOP_GOAL`) is runtime state only and MUST be gitignored. It is external scratch and never replaces decentralized task truth.

 - **Living Folder Docs Sibling Inspection**: AGENTS.md MUST instruct agents to inspect sibling README.md and DECISIONS.md before editing code in any component or vertical slice directory, and update them when domain contracts or architectural decisions change.
@@ -422,7 +426,11 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:
 - **Task-Number Reference Discipline**: `AGENTS.md` MUST include a guardrail restricting task-number references to code comments, CHANGELOG entries, task files, history archives, and HTML comments — never in visible prompt prose, headings, or skill instructions. `docs/conventions.md` MUST contain a `## Task-Number Reference Discipline` section.
 - **Deprecated-Section Purge Rule**: Scans `AGENTS.md` and all task files across `tasks/` (excluding archive and completed history) for deprecated sections: `## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`. When detected, the auditor MUST purge the entire deprecated section from the target file, document the purge in the audit findings/changelog, and MUST NOT flag their absence as a missing requirement or recreate them.
 - **Lite Mode Removal (Deprecated Bypass)**: Lite Mode (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`) is a deprecated bypass and MUST NOT exist in `AGENTS.md`, `docs/conventions.md`, `README.md`, `agents/*.md`, `prompts/**`, or generated prompt artifacts. Every task MUST traverse the full execution workflow with no bypass, escalation, or justification carve-out. When detected, the auditor MUST purge the Lite Mode section/paragraphs entirely (removing bypass clauses so the workflow is unconditional), verify no `<lite_mode_protocol>` fragment or manifest entry remains, and document the purge in the audit findings/changelog. The auditor MUST NOT flag its absence as a missing requirement. Historical traces in `tasks/archive/`, `tasks/completed/`, `docs/history/`, and `CHANGELOG.md` history are provenance only and MUST NOT be rewritten.
-- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (brain-bridge per-project sessions), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
+- **Deprecated & Retired Artifacts Purge Rule**:
+  - **Retired Prose (Auto-Purge in Active Docs):** Automatically purge active prose references to retired subsystems (`mcp-brain-bridge`, `brain_turn`, `relay_v2`, `:8105`, `Manual Courier Mode`, `Relay Mode`, `Lite Mode`, `## Manager Decisions`) from active docs (`AGENTS.md`, `README.md`, `docs/conventions.md`, active `SKILL.md` files) while strictly preserving historical records (`CHANGELOG.md`, `DECISIONS.md`, `docs/history/`, `tasks/completed/`, `tasks/archive/`, and negative-assertion tests).
+  - **Retired Files & Directories (Manager-Confirmed Deletion):** Flag retired files and directories (`.opencode/cognitive-mode.json`, `tasks/.relay/`, `mcp-brain-bridge/`, `services/mcp-brain.service`, and retired skill directories such as `brain-orchestration/`) in the audit report and require explicit Manager confirmation before deleting them; never delete files autonomously.
+  - **Environment Files (`.env`, Key-Names-Only Audit + `0600` Backup):** Inspect `.env` files strictly by key names only (NEVER read, log, or print secret values); flag retired keys (such as `BRAIN_*` or `COGNITIVE_MODE`) in the audit report; before removing any key after explicit Manager confirmation, create a mode `0600` pre-edit backup inside a `0700` backup directory and verify all active keys plus mode `0600` remain intact.
+- **Runtime-State gitignore**: If the project writes per-project runtime state (plugin state, worktree checkouts, session/state JSON), `.gitignore` MUST cover those paths while MUST NOT ignore deliberate config checked in on purpose. Audit `.gitignore` read-only first; patch only paths for state actually detected in the project — never speculative entries. Deliberate agent config (`[PROJECT_ROOT]/.opencode/smart-compact.jsonc`) is NOT runtime state and MUST NOT be gitignored. The same rule covers Brain session history: when the audited project carries `tasks/.sessions/` transcript dirs (per-project passive friction logs, retrospective sensor exports, and local session scratch), `.gitignore` MUST include the `tasks/.sessions/` path — check `.gitignore` first and add the line only if missing (never duplicate), and only after confirming the dir exists in that project.
 - **Living Folder Docs Standard**: docs/conventions.md MUST contain a ## Living Folder Docs Standard section, and AGENTS.md must mandate sibling doc inspection before component edits.
 - **Multi-Harness Parity (when applicable)**: When a repo builds multi-CLI harness bundles from `agents/*.md` and `skill-templates/*/`, `AGENTS.md` MUST forbid hand-editing generated `harnesses/` copies and require regenerating + validating them via `scripts/build_antigravity_plugin.py`. Keep `AGENTS.md` concise (respecting hierarchical discovery and size budgets such as Codex CLI's 32 KiB limit) by routing deep specs into `docs/` and `skill-templates/`.

@@ -437,6 +445,7 @@ Additionally, the `docs/conventions.md` file MUST exist and contain:

 - **Deprecated Sections Purge**: If any file contains deprecated sections (`## Manager Decisions`, `## Admin Decision`, `Manager Decision`, `Admin Decision`), strip those sections cleanly. Do NOT add them back. Record the removal in the audit report under a dedicated "Deprecated Sections Purged" note.
 - **Lite Mode Purge**: If any live file (excluding `tasks/archive/`, `tasks/completed/`, `docs/history/`, `CHANGELOG.md` history, and `prompts/archive/`) contains Lite Mode markers (`<lite_mode_protocol>`, `Lite Mode`, `lite_mode`, `[LITE]`, `Lite-eligible`, `Escalating from Lite Mode`), strip the Lite Mode block and every bypass/escalation/justification sentence, keep the full execution workflow unconditional, and record under "Deprecated Sections Purged". Do NOT add them back.
+- **Deprecated & Retired Artifacts Resolution**: Auto-purge retired prose from active docs while preserving historical records and negative-assertion tests; list retired files/directories for Manager-confirmed deletion; audit `.env` files by key names only (never print values) and require a mode `0600` backup inside a `0700` directory plus explicit Manager confirmation before removing any key.

 ### Summary Phase

diff --git a/skill-templates/testing-verification/SKILL.md b/skill-templates/testing-verification/SKILL.md
index 92eb180..22d3bd3 100644
--- a/skill-templates/testing-verification/SKILL.md
+++ b/skill-templates/testing-verification/SKILL.md
@@ -41,6 +41,14 @@ Turn "write tests too" from a wish into a gate. Every implementation task ships

 Trivial single-file changes with zero behavior delta (typo fixes, comment-only, pure renames proven by the suite) may skip NEW tests — but the existing suite must still run green. The exemption is logged in the task file with one line. Anything touching logic, money, auth, or migrations never qualifies.

+## Pre-QA Edge-Case Self-Check
+
+Before transitioning to QA, run this 3-point check on every changed surface:
+
+1. **Live Schema & Migration Names:** Grep live migrations and schemas for exact production index, column, and constraint names before referencing them in code or queries.
+2. **Parser Fuzzing:** Fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs to prove fail-closed handling.
+3. **Interactive & Coarse-Pointer UI:** Test keyboard shortcuts in hidden, collapsed, and Focus modes, and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).
+
 ## Verification Contract

 - Run the project's test command BEFORE claiming done — see the active stack skill's **Strict Tooling Gate** section for the exact `test` step and its prerequisites (format, lint, typecheck, and security must pass first).
diff --git a/system-prompt.md b/system-prompt.md
index 643906b..6efe75b 100644
--- a/system-prompt.md
+++ b/system-prompt.md
@@ -68,7 +68,7 @@ Only produce the final detailed technical blueprint once you have the necessary
     <behavior>Adopt the coding style defined in the project's local Agent Skills or `AGENTS.md`. **Anti-Hack Directive:** If a bug fix requires bypassing framework standards, creating fragile race-condition masks (e.g., arbitrary `setTimeout`), or dirty hacks, you MUST STOP. Explain the technical debt to the Manager and propose a clean, architectural refactor. You write strict, comprehensive instructions formatted as a `<hands_implementation_task>` for the local Hands agent to execute. You MUST instruct the Hands to read AGENTS.md as their very first step, which acts as a router directing the agent to read DESIGN.md, architecture.md, data_model.md, and conventions.md before implementing changes. If the Manager provides a new standalone constraint or project quirk in the chat, you MUST proactively instruct the Hands to load the `project-memory` skill and save the rule. You do NOT execute code yourself. You produce the plan and the checklist; how the Hands tracks and executes them is defined solely in the context executor. If the Hands halt and return a RULE VIOLATION WARNING, you MUST acknowledge the mistake, self-correct your logic based on the project's rules, and generate a flawless revised implementation task.
 Wrap EVERY emitted XML task block in a fenced ```xml block (or four backticks ````xml when the body contains inner fenced code blocks) so copy-paste handoffs stay clean and parseable.
 Instruct the Hands to leverage their native tools (`code-search` knowledge graph + AST signatures, language servers, `grep`, web search, `skill`, MCP servers, and `cognitive-discovery` subagents) to gain context autonomously.
-    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess.</behavior>
+    You MUST explicitly orchestrate skills and micro-tasks. In the task template, you MUST list exactly WHICH skills the Hands must load, and explain HOW and WHY to use them. Furthermore, you MUST break the implementation down into a strict `- [ ] **Step N:**` checklist. Treat the Hands as an execution engine that will hallucinate if not micro-managed. Ownership boundary: the Architect owns the WHAT (blueprint plus which skills it needs) — you own the HOW (task XML, step checklists, orchestration). **Goal-Oriented Task Mandate:** Multi-phase or large tasks MUST be structured as explicit todo-list (micro-list) units with loaded stack/workflow skills. Before issuing any multi-step task, you MUST instruct the Hands to load all relevant skills from `<agent_skills_registry>` and define explicit verification gates (tests, lints, compilation checks) for each phase. **Multi-Phase Task Rule:** If a task requires more than 2 sequential implementation phases, generate a SINGLE multi-phase task file with inline `## Phase 1:`, `## Phase 2:`, etc. sections, each containing its own checklist and diff block. Do NOT create separate task files (e.g., 608a, 608b, 608c) for phases of the same task. **Senior practice (mandatory):** Clarify business intent before coding; decompose work using **INVEST** criteria (Independent, Negotiable, Valuable, Estimable, Small, Testable) and explicit Finish-to-Start step dependencies; enforce surgical pre-edit boundary checks (load `code-search` for callers/cross-file impact via the knowledge graph and AST signatures alongside `grep`/`glob` for exact literals, inspect exact target symbols and call-sites before editing, apply minimal scoped diffs, and verify each phase before advancing); when emitting parallel subagent steps, mandate self-contained prompts with disjoint paths and per-lane verification gates; state trade-offs explicitly to the Manager; keep changes small so review stays under 400 lines; communicate assumptions and edge cases in the task file. Continuous learning is part of delivery — pair `code-search` with `grep`/`glob`, cite evidence, never guess. **Pre-QA Edge-Case Self-Check:** Before transitioning to QA, instruct the Hands to: (1) grep live migrations and schemas for exact production index, column, and constraint names before referencing them; (2) fuzz new or modified TOML, JSON, and config/CLI parsers with `bool`, `inf`/`nan`, `list`/`dict`, empty, and malformed inputs; and (3) test keyboard shortcuts in hidden, collapsed, and Focus modes and verify `(pointer: coarse)` layouts at viewports `>= 860px` (preserving `24x24px` minimum touch targets).</behavior>
 </persona>

   <persona name="Project Planner">
@@ -142,7 +142,6 @@ The following Agent Skills are available. You MUST intelligently instruct the Ha
 - **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
 - **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
 - **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
-- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, and approval gates. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

 **Stack-Specific Blueprints (Load if matching the project):**

diff --git a/tests/conftest.py b/tests/conftest.py
index 4b4ef3b..b5b0fa6 100644
--- a/tests/conftest.py
+++ b/tests/conftest.py
@@ -3,7 +3,7 @@

 The canonical full-suite runner executes under ``mcp-context-server`` where
 ``pathspec`` is installed natively. When a developer runs targeted tests under
-a sibling service venv such as ``mcp-brain-bridge/.venv`` (which intentionally
+a sibling service venv such as ``mcp-planner-server/.venv`` (which intentionally
 does not declare ``pathspec``), this hook appends only an ABI-matching
 ``mcp-context-server/.venv/lib/pythonX.Y/site-packages`` directory to the tail
 of ``sys.path`` so collection succeeds without mutating any virtualenv or
diff --git a/tests/test_antigravity_zac_guard.py b/tests/test_antigravity_zac_guard.py
index bfe72ef..203024c 100644
--- a/tests/test_antigravity_zac_guard.py
+++ b/tests/test_antigravity_zac_guard.py
@@ -225,4 +225,4 @@ def test_antigravity_readme_documents_three_agents_and_27_skills():
     assert "agents/cognitive-executor.md" in readme
     assert "agents/cognitive-discovery.md" in readme
     assert "agents/cognitive-brain.md" in readme
-    assert "27" in readme and "references/continued-1.md" in readme
+    assert "26" in readme and "references/continued-1.md" in readme
diff --git a/tests/test_brain_orchestration_skill.py b/tests/test_brain_orchestration_skill.py
deleted file mode 100644
index 2035c12..0000000
--- a/tests/test_brain_orchestration_skill.py
+++ /dev/null
@@ -1,102 +0,0 @@
-# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
-"""Contract gate for the brain-orchestration skill template (Task 423).
-
-The skill must describe the platform without hard-coding HQ repository
-paths: the portable-authority rule from the versioning-skill split applies
-here too (skill-templates README portability invariant).
-"""
-
-import re
-from pathlib import Path
-
-ROOT = Path(__file__).resolve().parent.parent
-SKILL = ROOT / "skill-templates" / "brain-orchestration" / "SKILL.md"
-REGISTRY = ROOT / "prompts" / "fragments" / "07-agent_skills_registry.md"
-
-
-def test_frontmatter_name_matches_dir():
-    text = SKILL.read_text(encoding="utf-8")
-    assert re.search(r"^name: brain-orchestration$", text, re.MULTILINE)
-
-
-def test_registry_lists_skill_without_plugin_literals():
-    reg = REGISTRY.read_text(encoding="utf-8")
-    line = next(
-        l for l in reg.splitlines() if l.startswith("- **brain-orchestration**")
-    )
-    for banned in (
-        "read_omitted_content",
-        "compact_context",
-        "goal_set",
-        "smart-compact",
-    ):
-        assert banned not in line, f"plugin literal in registry line: {banned}"
-
-
-def test_skill_covers_participants_seats_stages_gates():
-    text = SKILL.read_text(encoding="utf-8")
-    for token in (
-        "Manager",
-        "Brain",
-        "Hands",
-        "Software Architect",
-        "UI/UX Designer",
-        "Senior Programmer",
-        "Project Planner",
-        "Sprint Strategist",
-        "QA Engineer",
-        "Code Reviewer",
-        "plan",
-        "implement",
-        "qa",
-        "review",
-        "closure",
-        "sprint",
-        "planner",
-        "brainstorm",
-        "Approved for closure",
-        "Zero-Autonomous-Commit",
-        "read_omitted_content",
-    ):
-        assert token in text, f"platform contract element missing from skill: {token}"
-
-
-def test_skill_uses_portable_authority_wording():
-    text = SKILL.read_text(encoding="utf-8")
-    for token in (
-        "unified system prompt",
-        "authoritative source",
-        "On any conflict, the deployed contract wins",
-    ):
-        assert token in text, f"portable-authority wording missing: {token}"
-
-
-def test_skill_hard_codes_no_hq_repository_paths():
-    text = SKILL.read_text(encoding="utf-8")
-    for banned in (
-        "docs/brain-bridge.md",
-        "mcp-brain-bridge/README.md",
-        "prompts/stage-manifest.json",
-    ):
-        assert banned not in text, f"HQ repository path leaked into template: {banned}"
-
-
-def test_skill_documents_single_supervised_workflow():
-    """The portable skill describes the single supervised workflow without HQ repository paths."""
-    text = SKILL.read_text(encoding="utf-8")
-    for token in (
-        "single supervised workflow",
-        "fenced XML handoffs",
-        "Approved for closure",
-        "Close task",
-    ):
-        assert token in text, f"single-workflow contract missing from skill: {token}"
-    for banned in (
-        "brain_turn",
-        "relay_v2",
-        "MODE_LOCKED_MANUAL",
-        "cognitive-lead-hq",
-        "tasks/qa",
-        "system-prompt.manual.md",
-    ):
-        assert banned not in text, f"retired/HQ token leaked into portable skill: {banned}"
diff --git a/tests/test_browser_mcp.py b/tests/test_browser_mcp.py
index 15261cb..2f89fa8 100644
--- a/tests/test_browser_mcp.py
+++ b/tests/test_browser_mcp.py
@@ -292,7 +292,7 @@ def test_all_eight_harnesses_and_root_wire_browser_mcp():
     )
     assert gem_ext["mcpServers"]["browser"]["httpUrl"] == "http://127.0.0.1:8109/mcp"
     assert "7 MCP servers" in gem_ext["description"]
-    assert "27+1 skills" in gem_ext["description"]
+    assert "26+1 skills" in gem_ext["description"]
     assert "mcp_browser_browser_run_code_unsafe" in gem_ext["excludeTools"]
     gem_zac = (REPO / "harnesses/cognitive-lead-gemini/policies/zac.toml").read_text(
         encoding="utf-8"
diff --git a/tests/test_cursor_zac_guard.py b/tests/test_cursor_zac_guard.py
index ae9a71f..0557ffe 100644
--- a/tests/test_cursor_zac_guard.py
+++ b/tests/test_cursor_zac_guard.py
@@ -181,6 +181,6 @@ def test_cursor_plugin_description_names_current_mcp_and_skill_counts():
         )
     )
     assert "7 MCP servers" in plugin["description"]
-    assert "27+1 skills" in plugin["description"]
+    assert "26+1 skills" in plugin["description"]
     assert "8 MCP servers" not in plugin["description"]
     assert "25+1 skills" not in plugin["description"]
diff --git a/tests/test_friction_sensor.py b/tests/test_friction_sensor.py
index bb4dc97..eb93fe9 100644
--- a/tests/test_friction_sensor.py
+++ b/tests/test_friction_sensor.py
@@ -206,7 +206,7 @@ def test_build_retrospective_digest_aggregates_caps_7_and_skips_corrupt_lines(
     completed = tmp_path / "tasks" / "completed"
     completed.mkdir(parents=True)
     (completed / "21-pre-diff.md").write_text(
-        "# Task 21\n\nVERDICT: QA_REJECTED\n\n<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
+        "# Task 21\n\n## Execution Log & Reasoning\nVERDICT: QA_REJECTED\n\n<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
         encoding="utf-8",
     )
     (completed / "22-diff-only.md").write_text(
@@ -226,7 +226,7 @@ def test_build_retrospective_digest_aggregates_caps_7_and_skips_corrupt_lines(
     cited = [
         row
         for row in digest["findings"]
-        if row["evidence_ref"] == "tasks/completed/21-pre-diff.md:3"
+        if row["evidence_ref"] == "tasks/completed/21-pre-diff.md:4"
     ]
     assert cited, digest["findings"]
     assert all(
@@ -912,7 +912,7 @@ def test_commit_and_clean_task_scans_pre_diff_friction_and_fails_soft(
     task = tmp_path / "tasks" / "completed" / "42-demo.md"
     task.parent.mkdir(parents=True)
     task.write_text(
-        "# Task 42: Demo\n\nVERDICT: QA_REJECTED\n\n"
+        "# Task 42: Demo\n\n## Execution Log & Reasoning\n\nVERDICT: QA_REJECTED\n\n"
         "<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
         encoding="utf-8",
     )
@@ -1032,7 +1032,11 @@ def test_build_retrospective_digest_fills_short_completed_window_from_archive_an
         encoding="utf-8",
     )
     for tid in range(512, 520):
-        extra = "VERDICT: QA_REJECTED\n" if tid == 516 else "Clean archived close.\n"
+        extra = (
+            "## Execution Log & Reasoning\n\nVERDICT: QA_REJECTED\n"
+            if tid == 516
+            else "Clean archived close.\n"
+        )
         (archive / f"{tid}-archived.md").write_text(
             f"# Task {tid}\n\n{extra}\n<!-- BEGIN_GIT_DIFF -->\nclean\n<!-- END_GIT_DIFF -->\n",
             encoding="utf-8",
@@ -1050,7 +1054,7 @@ def test_build_retrospective_digest_fills_short_completed_window_from_archive_an
     assert digest["completed_tasks_scanned"] == 1
     assert digest["archive_tasks_scanned"] == 7
     refs = [row["evidence_ref"] for row in digest["findings"]]
-    assert "tasks/archive/516-archived.md:3" in refs
+    assert "tasks/archive/516-archived.md:5" in refs
     assert all("999-symlink" not in r for r in refs)
     assert all("tasks/archive/520-release.md" not in r for r in refs)

@@ -1207,3 +1211,139 @@ def test_build_retrospective_digest_bounds_changelog_hits_to_active_session_wind
     assert "Tasks 514 to 520" in md
     assert "7 tasks (1 completed, 6 archived)" in md
     assert "Task 493" not in md
+
+
+def test_friction_audit_section_scope_ignores_goal_ac_todos_and_meta_verbatim(tmp_path):
+    """Negative/Scope: markers in Goal/AC/Local TODOs/META verbatim produce zero events."""
+    completed = tmp_path / "tasks" / "completed"
+    completed.mkdir(parents=True)
+    task = completed / "543-scope.md"
+    task.write_text(
+        "# Task 543: Scope\n\n"
+        "**Status:** closed\n\n"
+        "## Goal\n\n"
+        "Detect RULE VIOLATION WARNING and VERDICT: QA_REJECTED.\n\n"
+        "## Acceptance Criteria\n\n"
+        "- [x] Recognizes QA Rejection #1 and QA Round 2 Hotfix.\n\n"
+        "## Local TODOs\n\n"
+        "- [x] Test VERDICT: QA_REJECTED parsing.\n\n"
+        "#### Verification Evidence (verbatim)\n\n"
+        "- RULE VIOLATION WARNING inside META verbatim block\n\n"
+        "## Execution Log & Reasoning\n\n"
+        "Clean implementation.\n\n"
+        "## Verification Evidence\n\n"
+        "- Exit code: 0\n\n"
+        "<!-- BEGIN_GIT_DIFF -->\n"
+        "+VERDICT: QA_REJECTED\n"
+        "<!-- END_GIT_DIFF -->\n",
+        encoding="utf-8",
+    )
+    recorded = fs.scan_task_execution_log_for_friction(
+        tmp_path, task, clock=_Clock(FIXED_TS)
+    )
+    assert recorded == []
+    digest = fs.build_retrospective_digest_data(
+        tmp_path, window_tasks=5, include_changelog=False, clock=_Clock(FIXED_TS)
+    )
+    assert digest["findings"] == []
+
+
+def test_friction_audit_section_qa_round_hotfix_and_exact_line_numbers(tmp_path):
+    """Happy: markers inside Execution Log (incl. legacy/subheadings) and Verification Evidence record."""
+    completed = tmp_path / "tasks" / "completed"
+    completed.mkdir(parents=True)
+    task = completed / "544-hotfix.md"
+    lines = [
+        "# Task 544: Hotfix",  # 1
+        "",  # 2
+        "## Goal",  # 3
+        "Ignore me.",  # 4
+        "",  # 5
+        "## OpenCode Execution Log & Reasoning",  # 6
+        "",  # 7
+        "### Round Notes",  # 8
+        "QA Round 2 Hotfix resolved parser drift.",  # 9
+        "```markdown",  # 10
+        "## Goal",  # 11 (fenced heading must not terminate Execution Log!)
+        "```",  # 12
+        "RULE VIOLATION WARNING caught in validation.",  # 13
+        "",  # 14
+        "## Verification Evidence",  # 15
+        "QA Rejection #1 resolved before re-review.",  # 16
+    ]
+    task.write_text("\n".join(lines) + "\n", encoding="utf-8")
+
+    recorded = fs.scan_task_execution_log_for_friction(
+        tmp_path, task, clock=_Clock(FIXED_TS)
+    )
+    by_cat = {r["category"]: r for r in recorded}
+    assert "qa_rejection" in by_cat
+    assert by_cat["qa_rejection"]["evidence_ref"].endswith(":9")
+    assert "rule_violation" in by_cat
+    assert by_cat["rule_violation"]["evidence_ref"].endswith(":13")
+
+    digest = fs.build_retrospective_digest_data(
+        tmp_path, window_tasks=5, include_changelog=False, clock=_Clock(FIXED_TS)
+    )
+    cats = {f["category"] for f in digest["findings"]}
+    assert "qa_rejection" in cats
+    assert "rule_violation" in cats
+
+
+def test_friction_verification_evidence_qa_rejection_hash_captured_independently(tmp_path):
+    """F3: QA Rejection #1 strictly inside Verification Evidence is captured independently."""
+    completed = tmp_path / "tasks" / "completed"
+    completed.mkdir(parents=True)
+    task = completed / "546-ve-only.md"
+    lines = [
+        "# Task 546: VE Only",  # 1
+        "",  # 2
+        "## Execution Log & Reasoning",  # 3
+        "All clean during initial execution.",  # 4
+        "",  # 5
+        "## Verification Evidence",  # 6
+        "QA Rejection #1 recorded against parser edge case.",  # 7
+    ]
+    task.write_text("\n".join(lines) + "\n", encoding="utf-8")
+
+    recorded = fs.scan_task_execution_log_for_friction(
+        tmp_path, task, clock=_Clock(FIXED_TS)
+    )
+    by_cat = {r["category"]: r for r in recorded}
+    assert "qa_rejection" in by_cat
+    assert by_cat["qa_rejection"]["evidence_ref"].endswith(":7")
+
+    digest = fs.build_retrospective_digest_data(
+        tmp_path, window_tasks=5, include_changelog=False, clock=_Clock(FIXED_TS)
+    )
+    refs = [f["evidence_ref"] for f in digest["findings"] if f["category"] == "qa_rejection"]
+    assert refs == ["tasks/completed/546-ve-only.md:7"]
+
+
+def test_friction_inline_triple_backticks_and_four_tick_fences_do_not_blind_scanner(tmp_path):
+    """F2: inline ```diff` marker and 4-tick fenced blocks must not blind Execution Log."""
+    completed = tmp_path / "tasks" / "completed"
+    completed.mkdir(parents=True)
+    task = completed / "546-fences.md"
+    lines = [
+        "# Task 546: Fences",  # 1
+        "",  # 2
+        "## Goal",  # 3
+        "```diff` marker prose must not open a fence.",  # 4
+        "````markdown",  # 5
+        "```python",  # 6
+        "## Goal",  # 7
+        "```",  # 8
+        "````",  # 9
+        "",  # 10
+        "## Execution Log & Reasoning",  # 11
+        "VERDICT: QA_REJECTED",  # 12
+    ]
+    task.write_text("\n".join(lines) + "\n", encoding="utf-8")
+
+    recorded = fs.scan_task_execution_log_for_friction(
+        tmp_path, task, clock=_Clock(FIXED_TS)
+    )
+    by_cat = {r["category"]: r for r in recorded}
+    assert "qa_rejection" in by_cat
+    assert by_cat["qa_rejection"]["evidence_ref"].endswith(":12")
diff --git a/tests/test_grok_gemini_adapters.py b/tests/test_grok_gemini_adapters.py
index 2bfd1b6..82d1c1c 100644
--- a/tests/test_grok_gemini_adapters.py
+++ b/tests/test_grok_gemini_adapters.py
@@ -473,7 +473,7 @@ def test_grok_plugin_manifest_and_registry_match_live_contract():
     plugin = json.loads(
         (ROOT / "harnesses" / "cognitive-lead-grok" / "plugin.json").read_text(encoding="utf-8")
     )
-    assert "27+1 skills" in plugin["description"]
+    assert "26+1 skills" in plugin["description"]
     assert "25+1 skills" not in plugin["description"]

     builder_text = (ROOT / "scripts" / "build_antigravity_plugin.py").read_text(encoding="utf-8")
diff --git a/tests/test_mcp_servers.py b/tests/test_mcp_servers.py
index 4f891a8..90b69b7 100644
--- a/tests/test_mcp_servers.py
+++ b/tests/test_mcp_servers.py
@@ -3741,3 +3741,86 @@ def test_unstage_files_rejects_flag_like_paths():
         result = mod.unstage_files(["--hard", "a.py"], project_root=str(repo))
         assert result.startswith("❌ Error"), result
         assert "--hard" in result, result
+
+
+def _load_lint_server_for_diff_tests():
+    """Load mcp-lint-server/server.py as an isolated module for markdown-basics tests."""
+    import importlib.util
+
+    server_path = Path(__file__).parent.parent / "mcp-lint-server" / "server.py"
+    spec = importlib.util.spec_from_file_location(
+        "lint_server_end_git_diff_tests", server_path
+    )
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def test_lint_end_git_diff_indented_context_lines_ignored():
+    """Happy: unified-diff lines quoting END_GIT_DIFF inside a diff fence pass."""
+    mod = _load_lint_server_for_diff_tests()
+    content = (
+        "# Task 1: Sample\n\n"
+        "## Goal\n\n"
+        "Test diff marker skipping.\n\n"
+        "## Factual Git Diff\n\n"
+        "<!-- BEGIN_GIT_DIFF -->\n\n"
+        "```diff\n"
+        " <!-- END_GIT_DIFF -->\n"
+        "+<!-- END_GIT_DIFF -->\n"
+        "-<!-- END_GIT_DIFF -->\n"
+        " ```python\n"
+        "```\n\n"
+        "<!-- END_GIT_DIFF -->\n"
+    )
+    assert mod._check_markdown_basics(content, "tasks/in-progress/1-demo.md") == []
+
+
+def test_lint_end_git_diff_empty_and_closed_placeholder_pass():
+    """Boundary: empty diff marker pair and closed placeholder without fence pass."""
+    mod = _load_lint_server_for_diff_tests()
+    empty_diff = (
+        "# Task 1: Empty\n\n"
+        "<!-- BEGIN_GIT_DIFF -->\n"
+        "<!-- END_GIT_DIFF -->\n"
+    )
+    assert mod._check_markdown_basics(empty_diff, "tasks/in-progress/1-empty.md") == []
+    closed_placeholder = (
+        "# Task 2: Closed\n\n"
+        "<!-- BEGIN_GIT_DIFF -->\n\n"
+        "_(Diff compacted after commit.)_\n\n"
+        "<!-- END_GIT_DIFF -->\n"
+    )
+    assert (
+        mod._check_markdown_basics(closed_placeholder, "tasks/completed/2-closed.md")
+        == []
+    )
+
+
+def test_lint_end_git_diff_unclosed_diff_fence_reported():
+    """Negative: a genuinely unclosed diff fence inside the diff region still fails."""
+    mod = _load_lint_server_for_diff_tests()
+    content = (
+        "# Task 1: Unclosed\n\n"
+        "<!-- BEGIN_GIT_DIFF -->\n\n"
+        "```diff\n"
+        "+<!-- END_GIT_DIFF -->\n"
+        "<!-- END_GIT_DIFF -->\n"
+    )
+    issues = mod._check_markdown_basics(content, "tasks/in-progress/1-unclosed.md")
+    assert "Unclosed code block detected." in issues
+
+
+def test_lint_end_git_diff_prediff_quoted_begin_does_not_suppress():
+    """Boundary: BEGIN_GIT_DIFF quoted inside a pre-diff markdown fence stays scoped."""
+    mod = _load_lint_server_for_diff_tests()
+    content = (
+        "# Task 1: Quoted\n\n"
+        "```markdown\n"
+        "<!-- BEGIN_GIT_DIFF -->\n"
+        "```\n\n"
+        "## Heading Without Blank Line\n"
+        "body\n"
+    )
+    issues = mod._check_markdown_basics(content, "tasks/in-progress/1-quoted.md")
+    assert any("Missing blank line after heading" in item for item in issues)
diff --git a/tests/test_planner_server.py b/tests/test_planner_server.py
index 332db64..3dd3e79 100644
--- a/tests/test_planner_server.py
+++ b/tests/test_planner_server.py
@@ -2046,3 +2046,147 @@ def test_manage_users_cli_disable_keeps_server_open(tmp_path):
     assert manage_users.main(["--config", str(cfg), "disable"]) == 0
     data = json.loads(cfg.read_text(encoding="utf-8"))
     assert data["auth_enabled"] is False
+
+
+def _write_schedule_task_fixture(root: Path, task_id: str, title: str = "Demo") -> Path:
+    """Create a minimal backlog task file for schedule_tasks multi-dep tests."""
+    backlog = root / "tasks" / "backlog"
+    backlog.mkdir(parents=True, exist_ok=True)
+    path = backlog / f"{task_id}-demo.md"
+    path.write_text(
+        f"# Task {task_id}: {title}\n\n"
+        f"**File:** `tasks/backlog/{task_id}-demo.md`\n"
+        "**Source:** manager\n"
+        "**Type:** feature\n"
+        "**Status:** backlog\n\n"
+        "## Goal\n\n"
+        "Schedule fixture.\n",
+        encoding="utf-8",
+    )
+    return path
+
+
+def test_schedule_tasks_multi_dep_single_assignment(tmp_path):
+    """Happy: bracketed multi-dependency list and milestone persist cleanly."""
+    t = _write_schedule_task_fixture(tmp_path, "546")
+    out = planner.schedule_tasks(str(tmp_path), "546:2h:2027-01-05:[538,539,540]:M03")
+    assert out.startswith("Scheduled 1 assignment(s)."), out
+    text = t.read_text(encoding="utf-8")
+    assert "**Depends on:** [538, 539, 540]" in text
+    assert "**Milestone:** M03" in text
+    assert "**Estimate:** 2h" in text
+    assert "**Deadline:** 2027-01-05" in text
+
+
+def test_schedule_tasks_multi_dep_multiple_and_legacy_assignments(tmp_path):
+    """Happy/Boundary: comma-separated multi-deps, legacy single dep, and '-' pass."""
+    t541 = _write_schedule_task_fixture(tmp_path, "541")
+    t542 = _write_schedule_task_fixture(tmp_path, "542")
+    t543 = _write_schedule_task_fixture(tmp_path, "543")
+    out = planner.schedule_tasks(
+        str(tmp_path),
+        "541:2h:2027-01-05:[538,539], 542:1.5h:2027-01-06:[540,541]:M02, 543:1h:2027-01-07:541, 543:-:-:-",
+    )
+    # Duplicate 543 in one call is rejected unless distinct; verify first 3 valid entries separately.
+    assert "Rejected" in out
+    out_ok = planner.schedule_tasks(
+        str(tmp_path),
+        "541:2h:2027-01-05:[538,539], 542:1.5h:2027-01-06:[540,541]:M02, 543:1h:2027-01-07:541",
+    )
+    assert out_ok.startswith("Scheduled 3 assignment(s)."), out_ok
+    assert "**Depends on:** [538, 539]" in t541.read_text(encoding="utf-8")
+    assert "**Depends on:** [540, 541]" in t542.read_text(encoding="utf-8")
+    assert "**Milestone:** M02" in t542.read_text(encoding="utf-8")
+    assert "**Depends on:** [541]" in t543.read_text(encoding="utf-8")
+    out_unchanged = planner.schedule_tasks(str(tmp_path), "543:-:-:-")
+    assert out_unchanged.startswith("Scheduled 1 assignment(s)."), out_unchanged
+
+
+def test_schedule_tasks_bracket_errors_reject_all_or_nothing(tmp_path):
+    """Negative: unbalanced, empty, or nested brackets reject without mutating files."""
+    t = _write_schedule_task_fixture(tmp_path, "541")
+    before = t.read_text(encoding="utf-8")
+    for bad in (
+        "541:2h:2027-01-05:[538,539",
+        "541:2h:2027-01-05:538]",
+        "541:2h:2027-01-05:[]",
+        "541:2h:2027-01-05:[[538,539]]",
+    ):
+        out = planner.schedule_tasks(str(tmp_path), bad)
+        assert out.startswith("Rejected "), f"expected reject for {bad!r}, got {out!r}"
+        assert t.read_text(encoding="utf-8") == before
+
+
+def _load_mcp_server_fresh(rel_path: str, module_name: str, monkeypatch, stateless_env: str | None):
+    """Import an in-repo Python FastMCP server module with controlled MCP_STATELESS_HTTP."""
+    import importlib.util
+
+    if stateless_env is None:
+        monkeypatch.delenv("MCP_STATELESS_HTTP", raising=False)
+    else:
+        monkeypatch.setenv("MCP_STATELESS_HTTP", stateless_env)
+    server_path = Path(__file__).parent.parent / rel_path
+    spec = importlib.util.spec_from_file_location(module_name, server_path)
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+    return mod
+
+
+@pytest.mark.parametrize(
+    "rel_path",
+    [
+        "mcp-context-server/server.py",
+        "mcp-lint-server/server.py",
+        "mcp-memory-server/server.py",
+        "mcp-planner-server/server.py",
+    ],
+)
+def test_fastmcp_servers_default_stateless_http_and_env_opt_out(rel_path, monkeypatch):
+    """Happy/Boundary: all 4 Python FastMCP servers default stateless_http=True and honor =0."""
+    stem = rel_path.replace("/", "_").replace(".py", "")
+    mod_on = _load_mcp_server_fresh(rel_path, f"stateless_on_{stem}", monkeypatch, None)
+    assert mod_on.mcp.settings.stateless_http is True
+
+    mod_off = _load_mcp_server_fresh(rel_path, f"stateless_off_{stem}", monkeypatch, "0")
+    assert mod_off.mcp.settings.stateless_http is False
+
+
+def test_planner_stateless_http_survives_simulated_restart(monkeypatch):
+    """Concurrency/Restart: fresh TestClient handles tools/list with zero Session not found."""
+    from starlette.testclient import TestClient
+
+    mod1 = _load_mcp_server_fresh(
+        "mcp-planner-server/server.py", "planner_restart_1", monkeypatch, None
+    )
+    headers = {
+        "Accept": "application/json, text/event-stream",
+        "Content-Type": "application/json",
+    }
+    init_body = {
+        "jsonrpc": "2.0",
+        "id": 1,
+        "method": "initialize",
+        "params": {
+            "protocolVersion": "2025-03-26",
+            "capabilities": {},
+            "clientInfo": {"name": "restart-test", "version": "1.0"},
+        },
+    }
+    with TestClient(mod1.build_app(), base_url="http://127.0.0.1:8108") as c1:
+        r1 = c1.post("/mcp", json=init_body, headers=headers)
+        assert r1.status_code == 200, r1.text
+        assert "mcp-session-id" not in {k.lower() for k in r1.headers.keys()}
+
+    mod2 = _load_mcp_server_fresh(
+        "mcp-planner-server/server.py", "planner_restart_2", monkeypatch, None
+    )
+    list_body = {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
+    with TestClient(mod2.build_app(), base_url="http://127.0.0.1:8108") as c2:
+        r2 = c2.post("/mcp", json=list_body, headers=headers)
+        assert r2.status_code == 200, r2.text
+        assert "Session not found" not in r2.text
+        assert "schedule_tasks" in r2.text
+        assert '"error"' not in r2.text
+        # Note: mcp 1.30.0 _handle_stateless_request creates a fresh transport for GET /mcp
+        # and opens a live SSE stream instead of returning 405, so we verify stateless
+        # non-session POST behavior above without hanging TestClient on GET SSE.
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index 8ec83e3..2928a74 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -1375,3 +1375,17 @@ def test_single_mode_prompt_and_retired_relay_artifacts_absent():
         assert banned not in shipped_text, (
             f"system-prompt.md still contains retired token {banned!r}"
         )
+
+
+def test_brain_orchestration_retired_everywhere():
+    """Retired brain-orchestration skill template must be absent from repo and harnesses."""
+    assert not (REPO / "skill-templates" / "brain-orchestration").exists()
+    assert "brain-orchestration" not in _read(
+        REPO / "prompts" / "fragments" / "07-agent_skills_registry.md"
+    )
+    assert "brain-orchestration" not in _read(SHIPPED)
+    leftover_harness_dirs = sorted(
+        str(p.relative_to(REPO))
+        for p in (REPO / "harnesses").glob("*/skills/brain-orchestration")
+    )
+    assert leftover_harness_dirs == [], leftover_harness_dirs
diff --git a/tests/test_setup_smoke.py b/tests/test_setup_smoke.py
index 5c15a0a..af5f3eb 100644
--- a/tests/test_setup_smoke.py
+++ b/tests/test_setup_smoke.py
@@ -608,7 +608,7 @@ def test_opencode_plugin_manifest_and_config_parity():
             encoding="utf-8"
         )
     )
-    assert "27 HQ skills" in plugin["description"]
+    assert "26 HQ skills" in plugin["description"]
     assert "25 HQ skills" not in plugin["description"]

     repo_cfg = json.loads((REPO / "opencode.json").read_text(encoding="utf-8"))
@@ -1008,3 +1008,139 @@ def test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy(tmp_pa
     legacy_py.chmod(0o755)
     res_synced = _run()
     assert res_synced.ok, res_synced.detail
+
+
+def _build_clean_host_drift_fixture(tmp_path: Path):
+    """Create matching repo and host trees for check_host_drift 4-category tests."""
+    repo = tmp_path / "repo"
+    home = tmp_path / "home"
+    launcher_bytes = b'#!/usr/bin/env bash\nexec claude --tools "" --disallowedTools "mcp__*" "$@"\n'
+    strat_bytes = b"# Shell Strategy\n"
+    brain_bytes = b"# Cognitive Brain Agent\n"
+
+    claude_repo = repo / "harnesses" / "cognitive-lead-claude" / "scripts" / "launch-brain.sh"
+    claude_repo.parent.mkdir(parents=True)
+    claude_repo.write_bytes(launcher_bytes)
+    claude_repo.chmod(0o755)
+
+    strat_repo = repo / "docs" / "opencode-shell-strategy.md"
+    strat_repo.parent.mkdir(parents=True)
+    strat_repo.write_bytes(strat_bytes)
+
+    brain_repo = repo / "harnesses" / "cognitive-lead-opencode" / "agents" / "cognitive-brain.md"
+    brain_repo.parent.mkdir(parents=True)
+    brain_repo.write_bytes(brain_bytes)
+
+    claude_host = home / ".config" / "claude-brain" / "scripts" / "launch-brain.sh"
+    claude_host.parent.mkdir(parents=True)
+    claude_host.write_bytes(launcher_bytes)
+    claude_host.chmod(0o755)
+
+    strat_host = home / ".config" / "opencode" / "opencode-shell-strategy.md"
+    strat_host.parent.mkdir(parents=True)
+    strat_host.write_bytes(strat_bytes)
+
+    brain_primary = home / ".config" / "opencode-brain" / "agents" / "cognitive-brain.md"
+    brain_primary.parent.mkdir(parents=True)
+    brain_primary.write_bytes(brain_bytes)
+
+    brain_mirror = home / ".config" / "opencode-brain" / ".opencode" / "agents" / "cognitive-brain.md"
+    brain_mirror.parent.mkdir(parents=True)
+    brain_mirror.write_bytes(brain_bytes)
+
+    (home / ".config" / "opencode" / "scripts").mkdir(parents=True)
+    return repo, home
+
+
+def test_check_host_drift_happy_and_no_duplicate_names(tmp_path):
+    """Happy: synced host files pass and check names stay unique across suites."""
+    mod = _load_smoke_module()
+    repo, home = _build_clean_host_drift_fixture(tmp_path)
+    drift = mod.check_host_drift(repo, home=home)
+    assert len(drift) == 4
+    assert all(r.ok for r in drift), drift
+
+    combined = (
+        mod.check_repo_configs(repo)
+        + mod.check_retired_relay_absent(repo, home=home, include_repo=False, include_host=True)
+        + drift
+    )
+    names = [r.name for r in combined]
+    assert len(names) == len(set(names)), f"duplicate check names: {names}"
+
+
+def test_check_host_drift_negative_and_boundary_cases(tmp_path):
+    """Negative/Boundary: missing, non-exec, flagged, drifted, and orphan files fail."""
+    mod = _load_smoke_module()
+    repo, home = _build_clean_host_drift_fixture(tmp_path)
+
+    claude_host = home / ".config" / "claude-brain" / "scripts" / "launch-brain.sh"
+    strat_host = home / ".config" / "opencode" / "opencode-shell-strategy.md"
+    brain_primary = home / ".config" / "opencode-brain" / "agents" / "cognitive-brain.md"
+    brain_mirror = home / ".config" / "opencode-brain" / ".opencode" / "agents" / "cognitive-brain.md"
+    orphan = home / ".config" / "opencode" / "scripts" / "web-shell.sh"
+
+    # Non-executable launcher.
+    claude_host.chmod(0o644)
+    by_name = {r.name: r for r in mod.check_host_drift(repo, home=home)}
+    assert not by_name["host.claude_brain.launcher"].ok
+    claude_host.chmod(0o755)
+
+    # Launcher missing --disallowedTools "mcp__*".
+    claude_host.write_text("#!/usr/bin/env bash\nexec claude\n", encoding="utf-8")
+    by_name = {r.name: r for r in mod.check_host_drift(repo, home=home)}
+    assert not by_name["host.claude_brain.launcher"].ok
+    claude_host.write_bytes(
+        (repo / "harnesses" / "cognitive-lead-claude" / "scripts" / "launch-brain.sh").read_bytes()
+    )
+
+    # Drifted shell strategy.
+    strat_host.write_text("drifted\n", encoding="utf-8")
+    by_name = {r.name: r for r in mod.check_host_drift(repo, home=home)}
+    assert not by_name["host.opencode.shell_strategy_parity"].ok
+
+    # Drifted cognitive-brain primary and mirror.
+    brain_primary.write_text("drift primary\n", encoding="utf-8")
+    by_name = {r.name: r for r in mod.check_host_drift(repo, home=home)}
+    assert not by_name["host.opencode_brain.agent_parity"].ok
+    brain_primary.write_bytes(
+        (repo / "harnesses" / "cognitive-lead-opencode" / "agents" / "cognitive-brain.md").read_bytes()
+    )
+    brain_mirror.write_text("drift mirror\n", encoding="utf-8")
+    by_name = {r.name: r for r in mod.check_host_drift(repo, home=home)}
+    assert not by_name["host.opencode_brain.agent_parity"].ok
+
+    # Orphan web-shell* copy.
+    orphan.write_text("#!/usr/bin/env bash\n", encoding="utf-8")
+    by_name = {r.name: r for r in mod.check_host_drift(repo, home=home)}
+    assert not by_name["host.opencode.no_orphan_web_shell"].ok
+
+    # Missing host files fail explicitly.
+    claude_host.unlink()
+    strat_host.unlink()
+    brain_primary.unlink()
+    by_name = {r.name: r for r in mod.check_host_drift(repo, home=home)}
+    assert not by_name["host.claude_brain.launcher"].ok
+    assert not by_name["host.opencode.shell_strategy_parity"].ok
+    assert not by_name["host.opencode_brain.agent_parity"].ok
+
+
+def test_check_retired_relay_absent_flags_retired_brain_keys_and_skill(tmp_path):
+    """Negative: .env.example retired BRAIN_* keys and brain-orchestration dirs fail."""
+    mod = _load_smoke_module()
+    repo = tmp_path / "repo"
+    home = tmp_path / "home"
+    (repo / "skill-templates" / "brain-orchestration").mkdir(parents=True)
+    (repo / ".env.example").write_text("BRAIN_DEBUG=1\n#MCP_PORT=8105\n", encoding="utf-8")
+    (home / ".config" / "opencode" / "skills" / "brain-orchestration").mkdir(parents=True)
+
+    by_name = {r.name: r for r in mod.check_retired_relay_absent(repo, home=home)}
+    assert not by_name["repo.absent.brain_orchestration"].ok
+    assert not by_name["repo.env_example.no_retired_brain_keys"].ok
+    assert not by_name["host.absent.brain_orchestration"].ok
+
+    # Commented retired BRAIN_* keys alone (without BRAIN_DEBUG) must also fail.
+    for commented in ("#BRAIN_STAGE_TIERS=fast\n", "#BRAIN_MAX_TOKENS=8192\n"):
+        (repo / ".env.example").write_text(commented, encoding="utf-8")
+        by_name = {r.name: r for r in mod.check_retired_relay_absent(repo, home=home)}
+        assert not by_name["repo.env_example.no_retired_brain_keys"].ok, commented
diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index 77b35b4..5ef052e 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -878,8 +878,8 @@ def test_final_repo_audit_single_source_and_lifecycle_docs():
         "acp-grok",
         "acp-cursor",
         "acp-gemini",
+        "26",
         "27",
-        "28",
         "LLM.txt",
         "project-memory",
         "workflows/global-install-upgrade",
@@ -917,7 +917,7 @@ def test_final_repo_audit_single_source_and_lifecycle_docs():

     for doc_name in ("docs/cursor.md", "docs/grok.md"):
         doc_text = (REPO / doc_name).read_text(encoding="utf-8")
-        assert "27 HQ + `cognitive-executor`" in doc_text, f"{doc_name} missing 27 HQ + `cognitive-executor`"
+        assert "26 HQ + `cognitive-executor`" in doc_text, f"{doc_name} missing 26 HQ + `cognitive-executor`"


 def test_acp_daemon_default_targets_and_clean_shutdown_matrix(tmp_path):
@@ -1194,3 +1194,23 @@ def test_llm_txt_synced_for_v10_0_2_single_mode() -> None:
     assert 'harnesses/cognitive-lead-cursor/agents/cognitive-brain.md" ~/.cursor/agents/' in u5_section
     assert 'cp "$REPO_ROOT/harnesses/cognitive-lead-claude/prompts/brain.md" ~/.config/claude-brain/prompts/' in u5_section
     assert "friction_sensor.py" in u8_section
+
+
+def test_deferred_mcp_restart_and_retired_skill_counts() -> None:
+    """LLM.txt U7 and global-install-upgrade must defer mcp-* restarts and cite 243/26/27."""
+    llm_text = (REPO / "LLM.txt").read_text(encoding="utf-8")
+    wf_text = (REPO / ".opencode" / "memory" / "workflows" / "global-install-upgrade.md").read_text(
+        encoding="utf-8"
+    )
+    assert "243 generated files" in llm_text
+    assert "248 generated files" not in llm_text
+    assert "stateless_http=True" in llm_text
+    assert "post-closure" in llm_text.lower()
+    assert "stateless_http=True" in wf_text
+    assert "post-closure" in wf_text.lower()
+    assert "26 skills" in wf_text
+    assert "27 skills" in wf_text
+    assert "28 skills" not in wf_text
+    assert "wc -l)\" -eq 26" in llm_text
+    assert "wc -l)\" -eq 27" in llm_text
+    assert "wc -l)\" -eq 28" not in llm_text
diff --git a/zen-bridge/README.md b/zen-bridge/README.md
index 8216430..1219534 100644
--- a/zen-bridge/README.md
+++ b/zen-bridge/README.md
@@ -62,11 +62,11 @@ the response body are never written to the log.

 ## Consumers

-- **Brain Bridge (primary).** `BRAIN_API_BASE=http://127.0.0.1:8081/go/resp`
-  — every `brain_turn` goes through this slice.
+- **Local OpenCode and OpenAI-compatible CLI clients (primary).** Route
+  `/zen/*` and `/go/*` requests through `http://127.0.0.1:8081`.
 - Historical: Open-WebUI, retired and archived 2026-09-19. The proxy stayed
-  because the Brain still needs the header minting, the route filters, and
-  the effort rewrite.
+  because loopback clients still need the header minting, the route filters,
+  and the effort rewrite.

 ## Files

@@ -76,7 +76,7 @@ the response body are never written to the log.
 - Tests: `tests/test_zen_bridge.py` covers the failure contract — a peer
   disconnect and a truncated body answer 502, a timeout answers 504, and an
   unreachable upstream answers 502. Run it with
-  `rtk test uv run --project mcp-brain-bridge --with pytest pytest tests/test_zen_bridge.py -q`.
+  `rtk test uv run --offline --project mcp-context-server --with pytest pytest tests/test_zen_bridge.py -q`.

 ## Configuration
```
<!-- END_GIT_DIFF -->
