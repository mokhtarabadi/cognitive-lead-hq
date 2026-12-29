# Task 546: Retrospective Hardening, Host Drift Smoke, and Governance Cleanup

**File:** `tasks/completed/546-retrospective-hardening-host-drift-smoke-and-governance-cleanup.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-29T17:38:15Z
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
- **Pytest (RTK-first, fresh closure-gate exit `0`):**
  - `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` -> `920 passed, 176 warnings in 155.02s (0:02:35)` (exit `0`)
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

### Brain Verdicts & Closure Approval

- `QA Round 1 Verdict:` `VERDICT: QA_REJECTED` (5 defects fixed in QA Round 1 Hotfix)
- `QA Round 2 Verdict:` `VERDICT: QA_PASSED`
- `Code Review Verdict:` `APPROVED` -> `PO_REVIEW_PENDING`
- `Manager Closure Approval:` `Approved for closure` (`2026-12-29T17:33:55Z`)

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `f9da58f8517a277b3b29474f4e6e0c6fce1b5865`
<!-- END_GIT_DIFF -->
