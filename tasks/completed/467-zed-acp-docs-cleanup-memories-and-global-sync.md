# Task 467: Zed ACP Docs Cleanup Memories And Global Sync

**File:** `tasks/completed/467-zed-acp-docs-cleanup-memories-and-global-sync.md`
**Source:** orchestrator
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-12T17:44:36Z
**Submitted:** 2026-12-12T17:32:02Z
**Started:** 2026-12-12T17:26:20Z
**Estimate:** 3h
**Deadline:** 2026-12-13
**Depends on:** [466]
**Milestone:** none

## Source Context

### Variant A: Orchestrator (`**Source:** orchestrator`)

## Goal

Promote Zed Editor over SSH Remote with persistent ACP daemons to the first-class Hands workspace in documentation, clean the six Manager-approved stale memory shards plus remaining OpenChamber references (D3), and execute the full Manager-authorized global installation sync across OpenCode, Antigravity, Cursor, Grok Build, Gemini CLI, systemd user units, and Zed settings — restarting `mcp-planner` on the fixed carry and enabling the three `acp-*.service` daemons.

## Blueprint Reference

Manager decisions D2/D3 from the discovery report `context-reports/zed-acp-rd-planner-cleanup-discovery.md` and the approved three-task wave: the previous task shipped the daemons repo-side; this task makes them the documented first-class workspace (`docs/zed-acp.md`, `LLM.txt` section 7.8, services/setup/conventions alignment with retired `mcp-decision` references removed), deletes the six doubly-stale memory shards, and lands the global sync plus service activation the earlier tasks deferred.

## Manager's Notes

- First-class `docs/zed-acp.md` runbook: disconnect-survival guarantees, three-CLI switchable matrix with ZAC defense layers, global install and remote Zed setup, daily Manual-Mode workflow with the external Brain, troubleshooting and rollback.
- `README.md`, `LLM.txt`, `docs/services.md`, `docs/setup.md`, `docs/conventions.md` updates: Zed ACP sections, retired `mcp-decision` rows corrected (kept only as a port-numbering note), verification checklist gains ACP existence and active-unit checks.
- D3 memory cleanup (Manager-approved): delete `v2_server_password_sync_2026_09_26`, `brain-hands-architecture-2026-08-21`, `active_proxy_mihomo_8118`, `warp_magicdns_proxy_switch`, `shared_http_proxy_endpoint`, `proxy_client_settings_and_egress`; patch OpenChamber references in `upstream-upgrade-dep-sync`, `all_proxies_disabled`, `global-install-upgrade`; store `workflows/zed-acp-workspace`; rebuild the index.
- Full global sync is Manager-authorized as a bash-phase action: OpenCode prompts/artifacts/agents/skills/MCP/ACP scripts, Antigravity plugin install, Cursor/Grok/Gemini adapters, `~/.config/zed/settings.json` merge from the template, `acp-{opencode,agy,grok}.service` install + enable, `mcp-planner.service` restart onto the fixed server.
- TDD order: the docs-sync RED test lands and fails before `docs/zed-acp.md` exists, then the full suite goes GREEN.

## Local TODOs

- [x] Step 1: Create and claim this task file via `claim_next`, verify the `**File:**` header points at `tasks/in-progress/`.
- [x] Step 2: Append the RED docs/LLM sync test to `tests/test_zed_acp.py` and confirm it fails before the runbook exists.
- [x] Step 3: Create `docs/zed-acp.md` (first-class Zed + SSH Remote + persistent ACP runbook).
- [x] Step 4: Update `scripts/README.md`, `docs/README.md`, `docs/services.md`, `docs/setup.md`, `docs/conventions.md`, `docs/DECISIONS.md`, `README.md`, and `LLM.txt`.
- [x] Step 5: Execute D3 memory cleanup (6 deletes, 3 patches, store `workflows/zed-acp-workspace`, rebuild index).
- [x] Step 6: Update `CHANGELOG.md` via Parse-Then-Append.
- [x] Step 7: Run the global sync, service activation, GREEN gates, and live verification; record evidence.
- [x] Step 8: Finalization — check Acceptance Criteria and Definition of Done boxes, write Execution Log, `lint_task_file`, QA transition with injected diff, handoff.

## Acceptance Criteria

- [x] RED run fails on the new docs-sync test before `docs/zed-acp.md` exists; GREEN run passes the full `test_zed_acp.py` suite afterwards.
- [x] `docs/zed-acp.md` documents all three daemons, the wrapper, the disconnect issue reference, and the corrected grok flag order; `LLM.txt` carries the Zed ACP install section and checklist bullets; `docs/services.md` lists the ACP units and no longer instructs restarting the retired decisions server.
- [x] The six approved stale shards are deleted, the three active shards are patched (OpenChamber references removed, Zed ACP install row added), `workflows/zed-acp-workspace` is stored, and the rebuilt index shows the new state with zero stale rows for the deleted keys.
- [x] Global sync lands: ACP scripts and units installed under `~/.config/`, Zed `agent_servers` merged into `~/.config/zed/settings.json`, fixed Planner server synced, and `~/.agents/skills/` remains absent (single skill root).
- [x] Live gates pass: all nine user services report `active`, `acp-hands.sh status` shows all three daemons `RUNNING`, and the live Planner exposes `sprint_stats` (not `_week_range`).
- [x] Docs-sync tooling passes (`check_docs_sync.py` OK, prompt assembly and Antigravity plugin checks clean, strict plugin validation passes) and edited Markdown is Prettier-clean.
- [x] No task numbers leak into prompt-facing prose outside the changelog entry and this task file.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_zed_acp.py -q
- **Expected result:** RED run before the runbook records the new test failing with exit 1; GREEN runs exit 0, docs-sync prints OK, and live gates show nine active services with `sprint_stats` exposed.
- **Actual result (RED):** `1 failed, 4 passed in 3.52s` exit 1 — only the new docs-sync test failed (runbook missing), the four existing ACP tests passed.
- **Actual result (GREEN suites):** `140 passed in 5.23s` across `test_zed_acp.py`, `test_prompt_sync.py`, `test_tool_catalog_truth.py`, `test_antigravity_zac_guard.py`, `test_cursor_zac_guard.py`, `test_grok_gemini_adapters.py`; Planner suite `128 passed, 1 warning in 52.74s`; both through `rtk test`, exit 0.
- **Actual result (docs/tooling checks):** prompt assembly `--check` exit 0 ("full prompt, manual prompt and 8 stage artifacts are current"); Antigravity plugin build `--check` exit 0 (175 files in sync); `agy plugin validate --strict` exit 0 (25 skills, 2 agents, 1 rule, 1 hook, 7 MCP); `check_docs_sync.py` prints `docs-sync: OK` exit 0; Prettier reports all 12 edited Markdown files unchanged exit 0.
- **Actual result (memory D3):** all six `delete_memory` calls succeeded; three shard patches applied; `store_memory workflows/zed-acp-workspace` succeeded; `rebuild_memory_index` reports 40 memories indexed (45 before: 6 deleted, 1 stored, net 40).
- **Actual result (global sync + activation):** OpenCode prompts/stage artifacts/agents/skills/shell-strategy/fixed Planner server/ACP scripts copied (`cmp` identical for Planner + daemon); Antigravity plugin reinstalled (25 skills, 2 agents, 7 MCP, 1 hook); Cursor/Grok/Gemini adapters copied; `~/.config/zed/settings.json` merged (exactly the three Hands `agent_servers`, existing keys preserved); three `acp-*.service` units copied, `daemon-reload` ok, `mcp-planner` restarted, `acp-{opencode,agy,grok}` enabled (default.target.wants symlinks created).
- **Actual result (live gates):** `systemctl --user is-active` for all nine units prints `active` x9 exit 0; global `acp-hands.sh status` shows all three daemons `RUNNING` with child PIDs; fresh MCP `tools/list` on `127.0.0.1:8108` returns exactly 11 tools with `sprint_stats` present and `_week_range` absent, and a live `sprint_stats` call returns real week stats (2026-W50, 460 total tasks); `[ ! -e ~/.agents/skills ]` prints `single_skill_root_ok`; `git diff --check` exit 0. Untracked `.openchamber/` leftover removed inside the workspace.
- **Exit code:** RED 1 (expected), GREEN 0 across every gate.

> Verification runner rule: the underlying command above is run first through the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation summary phase, the Hands MUST check every Acceptance Criteria and Definition of Done box genuinely satisfied by the recorded Verification Evidence — do NOT defer box-checking to a closure task.

## Risk & Rollback

- **Risk:** Global sync overwrites live config copies; a bad merge into `~/.config/zed/settings.json` could break Zed agents; enabling three new daemons adds three long-lived children; deleting memory shards is irreversible without git history (acceptable: shards are tracked in this repo).
- **Rollback plan:** Repo-side edits revert like any docs change; memory deletions restore via `git checkout` of the shard files plus index rebuild (before closure commit) or `git revert` after; globally, disable the `acp-*.service` units, restore `~/.config/zed/settings.json` agent entries to direct stdio commands, and re-sync prior copies from the repo state before this task.
- **Risk:** Service restart windows briefly drop the Planner/Acp endpoints; all activations are user units with `Restart=always`, and live gates verify recovery before handoff.

---

## Execution Log & Reasoning

- Created this task file in the backlog with the canonical template, then claimed it through the Planner (`claim_next`). The claim moved the file and stamped Started, but left the `**File:**` header pointing at the backlog lane, so the header was corrected to the in-progress path before any other work.
- Read the sibling living docs and every Step 4 anchor before editing (`docs/README.md`, `docs/services.md` port map/credentials/restart/install sections, `docs/setup.md` restart line, `docs/conventions.md` multi-harness lead, `README.md` agents section, `LLM.txt` section 7.11 boundary and section 10 checklist, `docs/DECISIONS.md` ADR-018 tail).
- TDD: appended `test_zed_acp_docs_and_llm_txt_sync` verbatim to `tests/test_zed_acp.py`. RED failed exactly that test (1 failed, 4 passed, exit 1) before the runbook existed; no assertion was weakened afterwards.
- Created `docs/zed-acp.md` verbatim from the approved runbook (disconnect guarantees, three-CLI matrix with ZAC layers, global install, remote Zed settings, daily Manual-Mode workflow, troubleshooting/rollback).
- Step 4 edits: fixed the grok flag order in `scripts/README.md` to match the live-proven wrapper command; added the `zed-acp.md` row to `docs/README.md`; in `docs/services.md` marked the 8104 row retired, replaced the credentials server list, removed the retired unit from both restart lines and the install loop, and added the Persistent ACP Daemons subsection after the port map; in `docs/setup.md` removed the retired unit from the restart line and added the runbook pointer; in `docs/conventions.md` extended the multi-harness lead sentence with Zed over ACP; appended ADR-019 to `docs/DECISIONS.md`; added the Zed subsection to `README.md` above the Antigravity section; inserted `LLM.txt` section 7.8 with exact install commands before section 7.11 and two ACP bullets in the section 10 checklist.
- Memory D3 (Manager-approved deletions, safety gate satisfied by the explicit approval in the task): deleted the six stale shards through `delete_memory`, all confirmed; patched `upstream-upgrade-dep-sync` (OpenChamber binary + restart references removed), `all_proxies_disabled` (openchamber tag removed), and `global-install-upgrade` (Zed ACP install-locations row added); stored `workflows/zed-acp-workspace`; rebuilt the index (40 memories: 45 before, minus 6 deleted, plus 1 stored).
- Changelog: one Added entry under Unreleased via Parse-Then-Append (Added section already existed), no duplicate headers.
- Global sync (Manager-authorized): removed the untracked in-repo `.openchamber/` leftover; synced OpenCode prompts, stage artifacts, both agents, skills (stray root docs removed), shell-strategy doc, the fixed Planner server, and both ACP scripts (`cmp` identical); reinstalled the Antigravity plugin (25 skills, 2 agents, 7 MCP, 1 hook); copied Cursor/Grok/Gemini adapters (Gemini skills tree was already the same files via extension link, cp reported same-file notices and exited 0 under the authorized `|| true`); merged `agent_servers` into `~/.config/zed/settings.json` from the template with `$HOME` substituted, preserving existing keys — exactly the three Hands entries result; copied the three `acp-*.service` units, `daemon-reload`, restarted `mcp-planner`, enabled the three ACP daemons.
- Verification (fresh, this session): prompt assembly, plugin build `--check`, strict plugin validation, and `check_docs_sync.py` all exit 0; GREEN suites 140 passed (zed/prompt/catalog/ZAC/adapter files) and 128 passed (Planner) through `rtk test`; Prettier clean on all edited Markdown; live gates: nine `active` services, three ACP daemons `RUNNING` with child PIDs, single global skill root confirmed, `git diff --check` clean.
- Assumption A1: the live `sprint_stats` gate was verified through a fresh MCP `tools/list` + `tools/call` probe on `127.0.0.1:8108` instead of the session Code Mode catalog, which still showed the pre-restart schema (spurious `_week_range`, no `sprint_stats`) cached from session start. The fresh probe returns exactly 11 tools with `sprint_stats` present and callable (real 2026-W50 stats) and `_week_range` absent — stronger evidence than the cached catalog, and the catalog refreshes on the next session start.
- Assumption A2: adapter sync created target directories (`~/.cursor/hooks`, skills/agents/rules, `~/.grok` equivalents, Gemini extension skills) before copying where they did not yet exist; no existing file outside the authorized sync set was touched.
- Scope held: repository edits stayed inside this repo except the explicitly Manager-authorized global sync and service activation above; no hand-run `git add`/`commit`/`push` — staging happens only through the QA transition tool that follows this log.
- Closure (2026-12-12): Manager approved closure with exact literal "Approved for closure" after Code Reviewer PO_REVIEW_PENDING; moved to tasks/completed/ and committed atomically via custom_context_commit_and_clean_task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `7d612abb1ac43c2f68b427730268f9dc938cb85a`
<!-- END_GIT_DIFF -->
