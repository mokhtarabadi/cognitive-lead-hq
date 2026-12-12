# Task 467: Zed ACP Docs Cleanup Memories And Global Sync

**File:** `tasks/qa/467-zed-acp-docs-cleanup-memories-and-global-sync.md`
**Source:** orchestrator
**Type:** improvement
**Status:** in-progress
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

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/memory/architecture/brain-hands-architecture-2026-08-21.md b/.opencode/memory/architecture/brain-hands-architecture-2026-08-21.md
deleted file mode 100644
index f025c4f..0000000
--- a/.opencode/memory/architecture/brain-hands-architecture-2026-08-21.md
+++ /dev/null
@@ -1,24 +0,0 @@
----
-created_at: "2026-08-21T11:02:31.731049+00:00"
-status: active
-tags: []
-updated_at: "2026-08-21T11:02:31.731066+00:00"
----
-
-# Brain + Hands Architecture Decision — 2026-08-21
-
-Status: historical (superseded by docs/architecture.md). References to Gemini 1.5 Pro, the task tool, and scripts/bundle-tasks.py are historical; the current system uses dual-mode system-prompt.manual.md / brain_turn, the subagent tool, and the bundle_tasks MCP tool.
-
-**Decision:** Keep hybrid Brain/Hands. REJECT full decoupling to 100% OpenCode.
-
-- Brain: Gemini 1.5 Pro via Google AI Studio (paid) — responsible for planning, prompt-refactor, brainstorm-swarm, Kanban orchestration
-- Hands: OpenCode with muse-spark-1.2-contributor-free — responsible for execution, QA sub-agents can run internally via `task` tool but planning stays on Brain
-- Rationale: Small free model degrades 20-40% on planning/review quality (context window, reasoning). Execution is fine on free model, orchestration is not.
-
-**Meta-Task Bundle Decision:**
-
-- APPROVED for full automatic implementation with Archive (not purge)
-- Cap 5-6 tasks per META, verbatim requirement preservation, single diff, single QA gate, all-or-nothing
-- Originals move via `git mv` to `tasks/archive/` with `superseded-by: META-NN` marker, history preserved via `git log --follow`
-- Implemented via `scripts/bundle-tasks.py` + task-generator skill extension (Task 110)
-- Related: Task 101 Loop Engine remains deferred
diff --git a/.opencode/memory/index.md b/.opencode/memory/index.md
index e5599d2..a6527a7 100644
--- a/.opencode/memory/index.md
+++ b/.opencode/memory/index.md
@@ -4,28 +4,22 @@

 | Namespace | Key | Summary | Tags |
 | :--- | :--- | :--- | :--- |
-| architecture | brain-hands-architecture-2026-08-21 | # Brain + Hands Architecture Decision — 2026-08-21 |  |
 | architecture | brain-raw-output-completeness | Brain raw output must be persisted before triage and remain available to Hands in full. | architecture, brain, output-contracts, reliability |
 | architecture | mcp-tool-output-addressing | # MCP tool output and input strings address the calling agent | mcp, tool-output, agent-facing, conventions |
 | architecture | responses_api_best_practice_audit_2026_10_21 | # Responses API best-practice audit (2026-10-21) — Brain Bridge |  |
 | architecture | responses_api_provider_diagnostics | # Responses-API servers must surface provider diagnostics |  |
 | architecture | skill-template-portability-rule | Skill templates are project-agnostic; harness-specific names belong only in an optional profile or deployed-contract ... | architecture, skills, portability |
 | architecture | zen-bridge-ownership | # zen-bridge is owned by this repo (2026-10-23) | zen-bridge, gateway, brain-provider, systemd, global-install |
-| opencode_config | active_proxy_mihomo_8118 | # Active proxy is mihomo HTTP on 100.92.154.49:8118 (2026-12-07) | opencode_config, proxy, mihomo, tailscale |
-| opencode_config | all_proxies_disabled | # All client proxies disabled again — direct egress (2026-12-08) | opencode_config, proxy, openchamber, blowsh, gradle, maven |
+| opencode_config | all_proxies_disabled | # All client proxies disabled again — direct egress (2026-12-08) | opencode_config, proxy, blowsh, gradle, maven |
 | opencode_config | blowsh_image_policy | # Blowsh image and proxy policy — direct by default, any HTTP proxy by env (supersedes two-backend rule) | blowsh, docker, images, opencode, proxy |
 | opencode_config | brain-deepseek-fixes-2026-11-22 | # Brain DeepSeek hardening (2026-11-22) |  |
 | opencode_config | brain-model-routing-2026-11-22 | # Brain on zen-bridge chat mount with DeepSeek V4.1 Flash (Manager order 2026-11-22) |  |
 | opencode_config | global-skills-copy-excludes-docs | # Global skills copy must exclude DECISIONS.md and README.md | skills, opencode |
 | opencode_config | opencode_openchamber_versions_2026_11_02 | # OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-12) |  |
 | opencode_config | plugin_policy_magic_compact_2026_10_02 | # OpenCode plugin policy — Smart Compact (updated 2026-12-08) |  |
-| opencode_config | proxy_client_settings_and_egress | # Final proxy consumer settings and egress decision (2026-12-06) | opencode_config, proxy, gradle, maven, psiphon, telegram, egress |
 | opencode_config | psiphon_user_mode_proxy_setup | # Psiphon user-mode proxy setup (FR device, US egress, LAN 18118/11080) - reusable install record | opencode_config, proxy, psiphon, systemd, openchamber, blowsh, tailscale |
-| opencode_config | shared_http_proxy_endpoint | # Shared HTTP egress proxy moved to Psiphon user-mode endpoint (2026-12-06) | opencode_config, proxy, psiphon, openchamber, blowsh |
 | opencode_config | skill-sources-multiple-roots | # Skills load from ONE writable global root | skills, opencode |
 | opencode_config | smart_compact_verified_2026_10_13 | # Smart Compact v0.4.0 verified (refreshed 2026-12-08) |  |
-| opencode_config | v2_server_password_sync_2026_09_26 | # V2 server auth — managed mode only (updated 2026-10-01) |  |
-| opencode_config | warp_magicdns_proxy_switch | # WARP MagicDNS proxy is now the active egress (2026-12-06) | opencode_config, proxy, warp, magicdns, tailscale, ipv6, openchamber, blowsh |
 | project | absent-file-policy | Absent-File Policy: If a referenced core file does not exist (e.g., DESIGN.md, docs/architecture.md, docs/data_model.... |  |
 | project | fragment-edit-regenerate-workflow | # Fragment-Edit → Regenerate Workflow (Task 129, 2026-08-30) |  |
 | project | free-tier-bash-gate | # Free-tier bash gate (upstream OpenCode behavior, recorded 2026-10-17) |  |
@@ -49,3 +43,4 @@
 | workflows | rtk_first_verification | RTK-first verification rule (Manager order 2026-09-17, structurally wired): every test-suite verification run begins ... |  |
 | workflows | telegram-file-delivery | # Sending Task Files to Telegram — MANAGER PREFERENCE (updated 2026-08-10, overrides previous version) |  |
 | workflows | upstream-upgrade-dep-sync | # Upstream Upgrade Dependency Sync (Manager standing rule 2026-10-15, extended 2026-11-13) |  |
+| workflows | zed-acp-workspace | # Zed + SSH Remote + persistent ACP daemons are the first-class Hands workspace (2026-12-12) | workflows, zed, acp |
diff --git a/.opencode/memory/opencode_config/active_proxy_mihomo_8118.md b/.opencode/memory/opencode_config/active_proxy_mihomo_8118.md
deleted file mode 100644
index 7dc4757..0000000
--- a/.opencode/memory/opencode_config/active_proxy_mihomo_8118.md
+++ /dev/null
@@ -1,18 +0,0 @@
----
-tags: [opencode_config, proxy, mihomo, tailscale]
----
-
-# Active proxy is mihomo HTTP on 100.92.154.49:8118 (2026-12-07)
-
-Status: superseded by opencode_config/all_proxies_disabled (2026-12-08); historical record preserved.
-
-Manager correction 2026-12-07: the machine Tailscale IP is 100.92.154.49 (the 100.110.156.89 address used earlier is stale and unreachable). All proxy consumers now use http://100.92.154.49:8118 served by mihomo (listens on *:8118). Verified live trace loc=US.
-
-Active consumers:
-- ~/.config/openchamber/startup.env: HTTP_PROXY/HTTPS_PROXY/http_proxy/https_proxy = http://100.92.154.49:8118.
-- ~/.config/opencode/.env: ZEN_BRIDGE_HTTP(S)_PROXY, BRAIN_HTTP(S)_PROXY and all http_proxy/https_proxy variants = http://100.92.154.49:8118.
-- ~/.gradle/gradle.properties: systemProp.http(s).proxyHost=100.92.154.49, proxyPort=8118.
-- ~/.m2/settings.xml: both proxy blocks host=100.92.154.49 port=8118.
-- blowsh-singleton: PROXY_TYPE=http, PROXY_HOST=100.92.154.49, PROXY_PORT=8118, PROXY_BYPASS=localhost,127.0.0.1 (--network host, MCP_HOST=127.0.0.1).
-
-Services restarted: mcp-brain, zen-bridge, blowsh-singleton, openchamber (last). Loopback bypass kept everywhere.
\ No newline at end of file
diff --git a/.opencode/memory/opencode_config/all_proxies_disabled.md b/.opencode/memory/opencode_config/all_proxies_disabled.md
index 6622044..c8dde68 100644
--- a/.opencode/memory/opencode_config/all_proxies_disabled.md
+++ b/.opencode/memory/opencode_config/all_proxies_disabled.md
@@ -1,5 +1,5 @@
 ---
-tags: [opencode_config, proxy, openchamber, blowsh, gradle, maven]
+tags: [opencode_config, proxy, blowsh, gradle, maven]
 ---

 # All client proxies disabled again — direct egress (2026-12-08)
@@ -7,6 +7,7 @@ tags: [opencode_config, proxy, openchamber, blowsh, gradle, maven]
 Manager order 2026-12-08: disable every proxy again. The mihomo HTTP proxy on 100.92.154.49:8118 is no longer used by any client.

 Commented out (values kept for easy re-enable):
+
 - ~/.config/openchamber/startup.env: HTTP_PROXY, HTTPS_PROXY, http_proxy, https_proxy (were http://100.92.154.49:8118).
 - ~/.config/opencode/.env: ZEN_BRIDGE_HTTP(S)_PROXY, BRAIN_HTTP(S)_PROXY, HTTP_PROXY, HTTPS_PROXY, http_proxy, https_proxy (were http://100.92.154.49:8118).
 - ~/.gradle/gradle.properties: systemProp.http(s).proxyHost/proxyPort (were 100.92.154.49:8118).
@@ -14,4 +15,4 @@ Commented out (values kept for easy re-enable):

 blowsh-singleton recreated with PROXY_TYPE=none only; host network, MCP_HOST=127.0.0.1, restart unless-stopped, volume browsh-profile-proxy:/data/browsh-profile:z preserved.

-Services restarted: mcp-brain, zen-bridge, blowsh-singleton, openchamber (last). Verify: no uncommented proxy assignments in the four configs; plain curl and blowsh fetch_web both show the host IP 194.76.154.73 with warp=off.
\ No newline at end of file
+Services restarted: mcp-brain, zen-bridge, blowsh-singleton, openchamber (last). Verify: no uncommented proxy assignments in the four configs; plain curl and blowsh fetch_web both show the host IP 194.76.154.73 with warp=off.
diff --git a/.opencode/memory/opencode_config/proxy_client_settings_and_egress.md b/.opencode/memory/opencode_config/proxy_client_settings_and_egress.md
deleted file mode 100644
index 3437317..0000000
--- a/.opencode/memory/opencode_config/proxy_client_settings_and_egress.md
+++ /dev/null
@@ -1,32 +0,0 @@
----
-tags: [opencode_config, proxy, gradle, maven, psiphon, telegram, egress]
----
-
-# Final proxy consumer settings and egress decision (2026-12-06)
-
-Manager order 2026-12-06 (ad-hoc ops, no task file): use the fastest tested Psiphon egress region, explicitly excluding FR and GB; point global Gradle and Maven at the new proxy; restore the Telegram MCP timeout after a 30s download_media failure.
-
-## Egress decision
-Final EgressRegion in /home/mohammad/.config/psiphon/psiphon.config is DE, with DeviceRegion FR and ListenInterface tailscale0, HTTP 18118 / SOCKS 11080. Measured 25 MB speeds: DE 32.4, IT 30.3, CH 28.8, FR 26.9 (excluded), GB 18.2 (excluded), NL 18.2, CA 5.4, US 4.1, SG 3.5 Mbps. Speeds vary per Psiphon node; a later DE run measured 7.7 Mbps, so treat these as samples, not guarantees. EgressRegion is best-effort; verify with a Cloudflare trace. Contact: opencode_config/psiphon_user_mode_proxy_setup for the full unit/config and official binary link.
-
-## Global Gradle proxy (outside repo): /home/mohammad/.gradle/gradle.properties
-    systemProp.http.proxyHost=100.110.156.89
-    systemProp.http.proxyPort=18118
-    systemProp.https.proxyHost=100.110.156.89
-    systemProp.https.proxyPort=18118
-    systemProp.http.nonProxyHosts=localhost|127.0.0.1|::1
-    systemProp.https.nonProxyHosts=localhost|127.0.0.1|::1
-The commented SOCKS5 alternative lines use the same host and 18118 (HTTP endpoint, not SOCKS). Keep loopback in nonProxyHosts so local builds stay direct.
-
-## Global Maven proxy (outside repo): /home/mohammad/.m2/settings.xml
-Two <proxy> entries, id http-proxy and https-proxy, both active=true, host=100.110.156.89, port=18118, nonProxyHosts=localhost|127.0.0.1|::1. Protocol http and https respectively.
-
-## Telegram MCP timeout fix
-An 11 MB download_media from the personal account failed with "Request timed out" at 30s. The live ~/.config/opencode/opencode.json had mcp.servers.telegram.timeout = {catalog:30000, execution:30000}, a regression against archived task 0371-mcp-timeout-tuning which set 300000. Restored to {catalog:300000, execution:300000}. Repo LLM.txt had the stale 30000 in its prose (line 288) and JSON example (line 336); docs/telegram-setup.md:129,166 and LLM.txt:828 checklist already said 300000, so the repo is now consistent. OpenCode watches config files, so no service restart is required for the client timeout. A direct MCP HTTP call with a longer budget downloaded the 11 MB zip successfully, confirming the timeout was the only blocker.
-
-## Verification commands
-    grep -nE 'EgressRegion|LocalHttpProxyPort|LocalSocksProxyPort' ~/.config/psiphon/psiphon.config
-    curl -sS -x http://100.110.156.89:18118 https://www.cloudflare.com/cdn-cgi/trace | grep -E '^(ip|loc)='
-    grep -n 'proxyHost|proxyPort' ~/.gradle/gradle.properties
-    grep -n '<host>|<port>' ~/.m2/settings.xml
-    python3 -c 'import json;print(json.load(open("/home/mohammad/.config/opencode/opencode.json"))["mcp"]["servers"]["telegram"]["timeout"])'
diff --git a/.opencode/memory/opencode_config/shared_http_proxy_endpoint.md b/.opencode/memory/opencode_config/shared_http_proxy_endpoint.md
deleted file mode 100644
index fdb7bd4..0000000
--- a/.opencode/memory/opencode_config/shared_http_proxy_endpoint.md
+++ /dev/null
@@ -1,7 +0,0 @@
----
-tags: [opencode_config, proxy, psiphon, openchamber, blowsh]
----
-
-# Shared HTTP egress proxy moved to Psiphon user-mode endpoint (2026-12-06)
-
-Supersedes: opencode_config/shared_http_proxy_endpoint (100.74.8.111:7890). Manager order 2026-12-06: all proxy consumers use the locally deployed Psiphon HTTP proxy at http://100.110.156.89:18118 (HTTP only; SOCKS 11080 is not used by these consumers). OpenChamber reads it from ~/.config/openchamber/startup.env, zen-bridge and Brain from ~/.config/opencode/.env, and blowsh receives PROXY_TYPE=http with PROXY_HOST=100.110.156.89 and PROXY_PORT=18118. Keep loopback addresses in NO_PROXY/PROXY_BYPASS so local service traffic stays direct; do not add the proxy IP to the bypass list. blowsh runs with --network host because a bridge container cannot reach the tailscale-bound listener (SO_BINDTODEVICE); its MCP_HOST stays 127.0.0.1 so the MCP port is not exposed on the LAN.
\ No newline at end of file
diff --git a/.opencode/memory/opencode_config/v2_server_password_sync_2026_09_26.md b/.opencode/memory/opencode_config/v2_server_password_sync_2026_09_26.md
deleted file mode 100644
index d01c2e6..0000000
--- a/.opencode/memory/opencode_config/v2_server_password_sync_2026_09_26.md
+++ /dev/null
@@ -1,14 +0,0 @@
----
-created_at: "2026-09-26T06:49:52.094220+00:00"
-status: active
-tags: []
-updated_at: "2026-10-01T00:00:00.000000+00:00"
----
-
-# V2 server auth — managed mode only (updated 2026-10-01)
-
-OpenChamber now **manages its own OpenCode server** (managed mode). The old external-server setup is retired: no `opencode-server.service` unit, no `OPENCODE_HOST`, no `OPENCODE_SKIP_START`, so the V2 random-password / 401 sync problem no longer applies — OpenChamber and its managed server share one process tree and one credential automatically.
-
-If someone reintroduces external mode (`OPENCODE_HOST` + `OPENCODE_SKIP_START=true`), then: V2 `opencode serve` mints a random Basic-auth password every boot unless `OPENCODE_SERVER_PASSWORD` is set, and the mismatch shows as `OpenCode info endpoint responded with status 401` + `PushWatcher upstream_unavailable`. The fix in that case is one stable password in `~/.config/opencode/.server-password` (chmod 600), pinned on the server unit and mirrored into the client env.
-
-Retired with the external unit 2026-10-01 (docs cleanup).
diff --git a/.opencode/memory/opencode_config/warp_magicdns_proxy_switch.md b/.opencode/memory/opencode_config/warp_magicdns_proxy_switch.md
deleted file mode 100644
index 98ec375..0000000
--- a/.opencode/memory/opencode_config/warp_magicdns_proxy_switch.md
+++ /dev/null
@@ -1,29 +0,0 @@
----
-tags: [opencode_config, proxy, warp, magicdns, tailscale, ipv6, openchamber, blowsh]
----
-
-# WARP MagicDNS proxy is now the active egress (2026-12-06)
-
-Status: superseded by opencode_config/all_proxies_disabled (2026-12-08); historical record preserved.
-
-Manager order 2026-12-06: switch all proxy consumers from the Psiphon HTTP endpoint to WARP using ONE MagicDNS URL, and keep Psiphon deployed but untouched (service and config unchanged, EgressRegion DE, HTTP 18118 / SOCKS 11080 still listening on tailscale0 but unused). Supersedes the active-consumer part of opencode_config/shared_http_proxy_endpoint and opencode_config/proxy_client_settings_and_egress; those remain accurate as the Psiphon deployment record.
-
-## Canonical endpoint
-    http://warp-exit-mihomo.tail1b6fb6.ts.net:7890
-Use the hostname everywhere, never a literal IP: one variable holds one URL, and the client picks the address family per connection. Do not split into IPv4/IPv6 literals and do not add a dual-stack forwarder.
-
-## DNS reality verified on this client
-Tailscale DNS enabled; MagicDNS enabled tailnet-wide with suffix tail1b6fb6.ts.net. getaddrinfo returns only A=100.74.8.111; there is NO AAAA record here, so curl -6 to the proxy hostname fails. The WARP tunnel itself can still return IPv6 exit addresses: Cloudflare traces showed both ip=104.28.211.192 and ip=2a09:bac1:27e0:48::40e:5, all loc=FR, and blowsh fetch_web reported warp=on. So IPv6 egress works through the proxy even though the connection to the proxy is IPv4. If an AAAA appears later, no config change is needed.
-
-## Active consumers (all switched)
-- ~/.config/openchamber/startup.env: HTTP_PROXY/HTTPS_PROXY/http_proxy/https_proxy = http://warp-exit-mihomo.tail1b6fb6.ts.net:7890; NO_PROXY/no_proxy = 127.0.0.1,localhost,::1. Takes effect only after the Manager runs: systemctl --user restart openchamber.service.
-- ~/.config/opencode/.env: ZEN_BRIDGE_HTTP(S)_PROXY, BRAIN_HTTP(S)_PROXY, and all http_proxy/https_proxy variants point at the same URL; no_proxy/NO_PROXY = 127.0.0.1,localhost,::1; ZEN_BRIDGE_NO_PROXY = localhost,127.0.0.1,::1. Services restarted: mcp-brain.service and zen-bridge.service.
-- ~/.gradle/gradle.properties: systemProp.http.proxyHost and systemProp.https.proxyHost = warp-exit-mihomo.tail1b6fb6.ts.net, proxyPort 7890, nonProxyHosts localhost|127.0.0.1|::1. SOCKS alternative comment uses same host/7890.
-- ~/.m2/settings.xml: both proxy blocks host=warp-exit-mihomo.tail1b6fb6.ts.net port=7890, nonProxyHosts unchanged.
-- blowsh-singleton: PROXY_TYPE=http, PROXY_HOST=warp-exit-mihomo.tail1b6fb6.ts.net, PROXY_PORT=7890, PROXY_BYPASS=localhost,127.0.0.1. Recreated with --network host and MCP_HOST=127.0.0.1 (bridge cannot resolve/reach the MagicDNS proxy reliably); image ghcr.io/mokhtarabadi/blowsh-mcp:latest, restart unless-stopped, volume browsh-profile-proxy:/data/browsh-profile:z, all other env preserved.
-
-## Verification done
-Host curl -x the MagicDNS URL -> loc=FR; container Node request via the same proxy -> loc=FR; blowsh fetch_web -> warp=on loc=FR with axios/1.19.0; brain_turn smoke -> WARP_BRAIN_OK. Psiphon service still active and config unchanged (verify with systemctl --user is-active psiphon.service and grep EgressRegion).
-
-## Caveats
-The WARP exit country is not controlled here: traces returned FR. If a specific country is needed, that is a decision on the WARP exit side, not on these client configs. Keep loopback bypasses so local service traffic stays direct. No repo files changed for this switch.
\ No newline at end of file
diff --git a/.opencode/memory/workflows/global-install-upgrade.md b/.opencode/memory/workflows/global-install-upgrade.md
index 66b05c5..dad6b83 100644
--- a/.opencode/memory/workflows/global-install-upgrade.md
+++ b/.opencode/memory/workflows/global-install-upgrade.md
@@ -18,6 +18,7 @@ Updates the machine-global installations of the Cognitive Lead AI HQ (MCP server
 | MCP servers    | `~/.config/opencode/mcp-context-server/`, `mcp-memory-server/`, `mcp-lint-server/`, `mcp-brain-bridge/`, `mcp-planner-server/` + `~/.config/opencode/mcp-common/` (shared lib); each with `pyproject.toml` + committed `uv.lock`, launched via `<dir>/.venv/bin/python <dir>/server.py` (direct venv, never `uv run` — uv startup exceeds the V2 connect timeout under multi-session spawn load, 2026-09-29)                                                                                                        |
 | Planner        | Same dir family (`mcp-planner-server/`), with three extras: `static/` must be copied (the dashboard is served from it), the venv is built with `uv sync` (never `uv pip install -e .` — the package declares no `[build-system]`, so an editable install cannot work), and `PLANNER_PROJECT_ROOT` is supplied by a local `~/.config/systemd/user/mcp-planner.service.d/override.conf` drop-in so the committed unit stays machine-independent (its `WorkingDirectory` is the install dir, which holds no `tasks/`). |
 | Telegram MCP   | `~/.config/opencode/mcp-telegram-server/` (upstream clone of chigwell/telegram-mcp — no fork)                                                                                                                                                                                                                                                                                                                                                                                                                       |
+| Zed ACP        | `~/.config/opencode/scripts/{acp_daemon.py,acp-hands.sh}` + `~/.config/systemd/user/acp-{opencode,agy,grok}.service` + `~/.config/zed/settings.json` (from `zed/settings.json.template`; see `LLM.txt` §7.8 and `docs/zed-acp.md`)                                                                                                                                                                                                                                                                                  |
 | Skills         | `~/.config/opencode/skills/<name>/SKILL.md` (synced 1:1 with `skill-templates/` — currently 25 skill directories; verify by diff not by number)                                                                                                                                                                                                                                                                                                                                                                     |
 | Custom agents  | `~/.config/opencode/agents/{cognitive-executor,cognitive-discovery}.md` (**regular files, not symlinks** — editing the repo copy alone leaves the running agent stale; diff, then copy, then `cmp`)                                                                                                                                                                                                                                                                                                                 |
 | Shell strategy | `~/.config/opencode/opencode-shell-strategy.md`                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
diff --git a/.opencode/memory/workflows/upstream-upgrade-dep-sync.md b/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
index 2577288..4d6f602 100644
--- a/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
+++ b/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
@@ -15,13 +15,13 @@ Procedure: 1) `systemctl --user stop <service>` to halt the crash loop. 2) Diff

 A server dependency sync is ONE step of an upgrade. The global install holds several independent copies, and refreshing only the servers leaves the rest stale — that drift was found twice in a row (2026-11-13 twice: skills/agents stale, then system-prompt stale). Upgrade order:

-1. **Binaries** — `curl -fsSL https://opencode.ai/v2/install | bash` (OpenCode V2) and `npm install -g @openchamber/web@latest` (OpenChamber).
+1. **Binaries** — `curl -fsSL https://opencode.ai/v2/install | bash` (OpenCode V2).
 2. **Server sources + venv deps** — copy `mcp-*/` sources, then run the dependency sync above for each service.
 3. **Skills** — `cp -r skill-templates/* ~/.config/opencode/skills/` then `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}`; expect exactly 25 skill directories and no stray `.md` at the skills root.
 4. **Agents** — copy `agents/cognitive-{executor,discovery}.md` to `~/.config/opencode/agents/`; expect exactly 2 files (no `DECISIONS.md` / `README.md`).
 5. **Prompts** — run `python3 scripts/prompt-build/assemble_system_prompt.py` for `system-prompt.md`, then `--mode manual` for `system-prompt.manual.md`, then `--stages`, and copy `system-prompt.md`, `system-prompt.manual.md`, plus `build/stage-prompts/system-prompt.*.md` into `~/.config/opencode/build/stage-prompts/`. The full prompt is the fallback and must stay byte-identical to the assembler output.
 6. **Plugins** — purge `~/.cache/opencode/npm/git-opencode-*-plugin-*` so the next start re-fetches from GitHub; `opencode plugin update` does NOT work for git specs (use remove+add).
-7. **Restart** — the MCP singletons, then the Manager restarts OpenCode and OpenChamber (the Hands never restarts the editor or the app).
+7. **Restart** — the MCP singletons, then the Manager restarts OpenCode (the Hands never restarts the editor or the app).
 8. **Drift audit** — diff every copied target against its repo source; a non-empty diff means a step was skipped.

 **One global skill root.** The legacy `~/.agents/skills` root (Freebuff-era) was removed 2026-11-13. If it reappears, delete it rather than syncing it — see `opencode_config/skill-sources-multiple-roots.md`.
diff --git a/.opencode/memory/workflows/zed-acp-workspace.md b/.opencode/memory/workflows/zed-acp-workspace.md
new file mode 100644
index 0000000..75ef6b5
--- /dev/null
+++ b/.opencode/memory/workflows/zed-acp-workspace.md
@@ -0,0 +1,14 @@
+---
+tags: [workflows, zed, acp]
+---
+
+# Zed + SSH Remote + persistent ACP daemons are the first-class Hands workspace (2026-12-12)
+
+Zed Editor (Desktop/Mobile over SSH Remote) is the primary Hands workspace in Manual Mode, paired with the External Brain. All three CLIs run as switchable ACP v1 servers behind persistent daemons so SSH drops never kill in-flight work (upstream zed-industries/zed#60213).
+
+- Daemon: scripts/acp_daemon.py (stdlib-only Unix-socket multiplexer, 0600 sockets in $XDG_RUNTIME_DIR/cognitive-lead-acp/, cached initialize, bounded offline FIFO replay on session/load, offline permission queueing never auto-approves, fs/terminal client caps stripped).
+- Wrapper: scripts/acp-hands.sh (global ~/.config/opencode/scripts/); agy served WITHOUT --dangerously-skip-permissions so settings.json ZAC denies stay enforced; grok served as grok --no-auto-update agent --always-approve stdio (global flag position verified live).
+- Units: acp-{opencode,agy,grok}.service (systemd --user, Restart=always, zero secrets). Status: acp-status or acp-hands.sh status (non-evicting).
+- Zed config: ~/.config/zed/settings.json agent_servers from zed/settings.json.template (/ABSOLUTE_HOME substituted with $HOME at install).
+- Reconnect workflow: daemon keeps child running while offline; on reconnect run workspace: reload if Zed shows the #60213 disconnected banner, or load the previous session (session/load replays offline updates); check tasks/qa/ for staged results.
+- Runbook: docs/zed-acp.md; install section LLM.txt §7.8.
diff --git a/CHANGELOG.md b/CHANGELOG.md
index f613dd8..1f49b54 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -15,6 +15,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
 ### Added

 - **Task 466 — Persistent Zed ACP daemons and wrappers (2026-12-12):** added stdlib-only `scripts/acp_daemon.py` (persistent ACP v1 Unix-socket multiplexer: `0600` sockets in a `0700` runtime dir, cached `initialize`, bounded offline update buffering with replay on `session/load`, offline permission queueing with no auto-approval, desktop `fs`/`terminal` capability stripping, non-evicting `status` control RPCs), thin PATH-safe `scripts/acp-hands.sh` (Zed attach plus systemd serve; `agy` without `--dangerously-skip-permissions` by default to preserve ZAC denies, `grok` with `--always-approve --no-auto-update`), `services/acp-{opencode,agy,grok}.service` user units, canonical `zed/settings.json.template`, an `acp-status` shell helper, and `tests/test_zed_acp.py` regression coverage plus live 3-CLI disconnect/reattach verification. ADR-009 in `scripts/DECISIONS.md`, ADR-004 in `services/DECISIONS.md`.
+- **Task 467 — Zed ACP first-class docs, memory cleanup, and global sync (2026-12-12):** added `docs/zed-acp.md` runbook (disconnect guarantees, three-CLI matrix, install, daily workflow, rollback), `LLM.txt` §7.8 plus verification checklist bullets, `README.md` Zed subsection, `docs/services.md`/`docs/setup.md` retired-`mcp-decision` cleanup with ACP daemon subsection, `docs/conventions.md` multi-harness Zed mention, `docs/README.md` entry, scripts README grok-flag-order fix, and ADR-019; deleted six stale memory shards, patched three active shards, stored `workflows/zed-acp-workspace`, and rebuilt the memory index; executed the full global install sync (OpenCode, Antigravity, Cursor, Grok, Gemini, Zed settings, systemd units) with `mcp-planner` restarted onto the fixed server and `acp-{opencode,agy,grok}` enabled.

 - **Web shell mobile layer (2026-12-12):** added `scripts/web-shell-mobile.js` (coarse-pointer-only auto font 12px portrait / 14px landscape via `window.term.options.fontSize` plus `fit()`, 44px touch toolbar sending fixed ttyd INPUT frames for Esc, Tab, Ctrl-C, Ctrl-D, arrows, PgUp/PgDn and one-tap tmux Detach/Copy mode, `viewport-fit=cover`, feature-detected wake lock) and taught `scripts/web-shell.sh` to inject it after the OSC 52 bridge with both sources in the cache key and the closing-tag guard. The desktop fine-pointer page is unchanged. An optional separate `web-mobile` session on port 7682 is documented in `docs/web-shell.md` and not installed. ADR-008 in `scripts/DECISIONS.md`. Verified: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q` exits 0 with 29 passed, `bash -n` and `node --check` clean, and the ttyd INPUT frame format probed live against a throwaway loopback ttyd (binary and text frames round-trip after the JSON handshake).

diff --git a/LLM.txt b/LLM.txt
index 7964d19..e530f50 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -723,6 +723,23 @@ Native OpenCode compaction stays enabled as the automatic safety net (the `compa

 ---

+## 7.8. Zed Editor + Persistent ACP Daemons (First-Class Hands Workspace)
+
+Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace. Three `systemd --user` ACP daemons (`acp-opencode`, `acp-agy`, `acp-grok`) keep each CLI child alive behind `0600` Unix sockets under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` so SSH drops never kill in-flight work. Install the scripts and units, then generate remote `~/.config/zed/settings.json` from `zed/settings.json.template` with `$HOME` substituted for `/ABSOLUTE_HOME`:
+
+```bash
+mkdir -p ~/.config/opencode/scripts ~/.config/systemd/user ~/.config/zed
+cp scripts/acp_daemon.py scripts/acp-hands.sh ~/.config/opencode/scripts/
+chmod +x ~/.config/opencode/scripts/acp_daemon.py ~/.config/opencode/scripts/acp-hands.sh
+cp services/acp-opencode.service services/acp-agy.service services/acp-grok.service ~/.config/systemd/user/
+systemctl --user daemon-reload
+systemctl --user enable --now acp-opencode.service acp-agy.service acp-grok.service
+# ~/.config/zed/settings.json: merge zed/settings.json.template agent_servers with $HOME substituted for /ABSOLUTE_HOME
+~/.config/opencode/scripts/acp-hands.sh status
+```
+
+Zed Panel agents: `OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`. Verify all three daemons report `RUNNING`. Full runbook (disconnect guarantees, matrix, daily workflow, rollback): `docs/zed-acp.md`.
+
 ## 7.11. Antigravity Global Install (Optional — Second Hands)

 If Google Antigravity (`agy` CLI, App, or IDE) is installed on this machine, install the bundled `cognitive-lead` plugin globally so Antigravity can act as a Hands in any project using the same 7 singleton MCP daemons. No OpenCode file is modified.
@@ -930,6 +947,8 @@ After completing all steps, verify:
 - [ ] `~/.config/opencode/agents/` holds ONLY those two agent files (no `DECISIONS.md` / `README.md`)
 - [ ] `~/.config/opencode/opencode.json` exists with **absolute paths** (not `~` or relative paths) and 7 `mcp` entries (`custom_context`, `project_memory`, `lint`, `brain`, `blowsh`, `telegram`, `planner`) + `blowsh_*`/`telegram_*`/`brain_turn` permissions, no former browser entry
 - [ ] `~/.config/opencode/mcp-planner-server/` holds `server.py`, `uv.lock`, and `static/index.html`; `systemctl --user is-active mcp-planner` reports `active`; `curl http://127.0.0.1:8108/api/status` returns a non-zero task count for this repo
+- [ ] `~/.config/opencode/scripts/{acp_daemon.py,acp-hands.sh}` exist and are executable, and `~/.config/zed/settings.json` carries the three `agent_servers` entries (`OpenCode (Hands)`, `Antigravity (Hands)`, `Grok Build (Hands)`)
+- [ ] `systemctl --user is-active acp-opencode acp-agy acp-grok` reports `active` for all three and `~/.config/opencode/scripts/acp-hands.sh status` shows all three `RUNNING`
 - [ ] `~/.config/opencode/opencode.json` `plugins` carries `smart-compact` plus `opencode-goal-plugin` plus `opencode-todolist`, and `~/.config/opencode/cli.json` `plugins` carries `opencode-todolist` for the sidebar strip
 - [ ] `opencode plugin list` shows smart-compact, goal, and todolist entries (after restart)
 - [ ] `~/.config/opencode/opencode.json` all 7 `mcp` entries are `type: "remote"` loopback URLs (8101 lint, 8102 context execution 120000, 8103 memory, 8105 brain execution 1500000, 8106 telegram timeout 300000, 8107 blowsh timeout 960000, 8108 planner timeout 15000/30000) served by the supervised singletons — no stdio/`uv run` entries remain
diff --git a/README.md b/README.md
index ec77f4d..13e4bf1 100644
--- a/README.md
+++ b/README.md
@@ -472,6 +472,10 @@ opencode --agent cognitive-executor

 Three plugins: **`smart-compact`** (`@mokhtarabadi/opencode-smart-compact`) — lossless, V2-native context compaction, maintained in its own repo. Native OpenCode V2 compaction stays on as the automatic safety net (`compaction.auto` + `keep.tokens: 20000`); Smart Compact adds the high-fidelity layer: user messages stay verbatim, each old assistant turn becomes its own summary, and bulky tool I/O is pruned into a retrievable cache. It never mutates the stored transcript — it stores a per-session compaction state and applies it to the model-visible messages per request. At `awareness.autoTrimRatio` it also trims tool output on its own, losslessly, without summarizing a turn. Pressure is measured against a working budget rather than the model ceiling — `awareness.contextWindowTokens` is a hard cap on the denominator (`min(registry limit, configured)`), and the absolute `awareness.warnAtTokens` / `emergencyAtTokens` pair decides when the reminder actually fires, because a 1M-token window puts the ratio lines at 500k and 800k; this repo pins a 200k cap with warn at 36k and emergency at 60k in `.opencode/smart-compact.jsonc`, and the plugin logs a line whenever it fires. Commands: `/magic-compact [N]`, `/magic-trim [N]`, `/magic-stats`; the agent reads the same savings with the read-only `compact_stats` tool instead of asking for the command. Install with `opencode plugin add github:mokhtarabadi/opencode-smart-compact` (the Git spec, until it is published to npm); full guide in [`docs/compaction.md`](docs/compaction.md). Plus **`goal`** (`opencode-goal-plugin`, maintained in its own repo) — tracks one long-running objective per session in `.opencode/goals/<session-id>.json` with evidence in the matching `.evidence.json` sidecar (a legacy `.opencode/goal-state.json` stays a read fallback that migrates on first write, and the legacy `.opencode/goal-evidence.json` is read only until the session owns its own sidecar, and another session in the same project never sees or continues this goal): `/goal <objective>` to set, `/goal status` to check, `/goal block <reason>`, `/goal resume`, `/goal evidence <args>`, `/goal complete` (needs file citations plus tests that really pass — the plugin executes every recorded command and reads its real exit code; a test entry may carry an `env` map to pin the toolchain it needs, and a blocked completion quotes the failing reasons instead of a generic hint), `/goal clear` (Manager lane; agent lane is tools-only: `goal_set`, `goal_block`, `goal_evidence`, `goal_complete`, `goal_resume`, never write the state files directly). Every set starts a fresh empty evidence sidecar, so a new objective never inherits criteria from the goal before it. The agent creates the goal with `goal_set` when an objective is defined, blocks with `goal_block`, records proof with `goal_evidence` before closing, and resumes with `goal_resume` after a block or interruption. Install with `opencode plugin add github:mokhtarabadi/opencode-goal-plugin` (the Git spec, `opencode-goal-plugin` once published to npm). Plus **`todolist`** (`opencode-todolist`) — restores the V1 session todo tools (`todowrite`/`todoread`) removed in V2, with a live TUI sidebar strip. Install with `opencode plugin add opencode-todolist` and enable the strip via `plugins` in `~/.config/opencode/cli.json`.

+### Zed Editor + Persistent ACP Daemons (First-Class Hands Workspace)
+
+Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace: three persistent `systemd --user` ACP daemons (`acp-opencode`, `acp-agy`, `acp-grok`) keep each CLI child alive behind `0600` Unix sockets so SSH drops never kill in-flight work. Zed launches `scripts/acp-hands.sh` from remote `~/.config/zed/settings.json` (generated from `zed/settings.json.template`); full runbook in [`docs/zed-acp.md`](docs/zed-acp.md).
+
 ### Antigravity as a Hands (Global Plugin)

 Google Antigravity (`agy` CLI, App, IDE) can run as a second Hands without modifying any OpenCode file. The installable plugin at `.agents/plugins/cognitive-lead/` bundles all 7 singleton MCP servers, both custom agents (`cognitive-executor` and read-only `cognitive-discovery`, generated verbatim from `agents/*.md`), all 25 skills (auto-split to fit Antigravity's 24 KB skill limit), the `zac-guard` PreToolUse hook, and the `antigravity-hands` tool-translation rule. OpenCode's three plugins (`smart-compact`, `goal`, `todolist`) map to Antigravity's native `/compact`, `/goal`, and `update_steps`.
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index 7e1d2a8..ce4c609 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -127,3 +127,10 @@
 - **Rollback:** Restore the deleted docs/sections from git history, reinstall `@openchamber/web`, re-enable `openchamber startup` and `web-shell.service`.

 <!-- provenance: tasks/in-progress/464-drop-openchamber-and-purge-openui.md -->
+
+## [2026-12-12] ADR-019: Zed + SSH Remote + persistent ACP daemons are the first-class Hands workspace
+
+- **Context:** Zed over SSH Remote disconnects kill per-connection ACP subprocesses (upstream `zed-industries/zed#60213`), and the docs still carried retired `mcp-decision` restart instructions plus no first-class Zed runbook. The persistent multiplexer daemon and wrapper now ship repo-side with live three-CLI disconnect/reattach proof.
+- **Decision:** Promote Zed + SSH Remote + persistent ACP daemons (`docs/zed-acp.md`, `scripts/acp_daemon.py`, `scripts/acp-hands.sh`, `services/acp-{opencode,agy,grok}.service`, `zed/settings.json.template`) to the first-class Hands workspace alongside the External Brain in Manual Mode; record the install in `LLM.txt` §7.8 and clean the retired `mcp-decision` references from `docs/services.md` and `docs/setup.md` (port 8104 stays as a retired numbering note).
+- **Consequences:** New setups follow one documented path from Zed settings to enabled daemons; stale restart commands that named a nonexistent unit are gone. The live planner now exposes `sprint_stats` after its restart onto the fixed server copy.
+- **Rollback:** Remove the Zed ACP docs/sections and disable the `acp-*.service` units; restore the retired-unit mentions from git history.
diff --git a/docs/README.md b/docs/README.md
index 76ef860..fbf7507 100644
--- a/docs/README.md
+++ b/docs/README.md
@@ -18,6 +18,7 @@ Human-readable spec hub for conventions, architecture-adjacent guides, service t
 - `compaction.md` — Context compaction and smart-compact usage.
 - `opencode-shell-strategy.md` — Shell execution strategy.
 - `services.md` — Service topology for MCP daemons.
+- `zed-acp.md` — Zed Editor over SSH Remote + persistent ACP daemons (`acp-opencode`, `acp-agy`, `acp-grok`) as the first-class Hands workspace.
 - `setup.md` — Environment setup guide.
 - `telegram-setup.md` — Telegram sync setup.
 - `telegram-message-formatting.md` — Message formatting contract for the Telegram MCP (parse mode, length limit, ZWNJ, topic targeting).
diff --git a/docs/conventions.md b/docs/conventions.md
index 0d5bc16..fa379ef 100644
--- a/docs/conventions.md
+++ b/docs/conventions.md
@@ -173,7 +173,7 @@ File edits use ONLY native file-editing tools (edit for replacements, file-write

 ## Multi-Harness Synchronization (OpenCode ↔ Antigravity ↔ Cursor ↔ Grok ↔ Gemini CLI)

-This repository serves OpenCode, Google Antigravity (`agy`), Cursor (`agent`), Grok Build Terminal UI (`grok`), and Gemini CLI (`gemini`) from one source of truth:
+This repository serves OpenCode, Google Antigravity (`agy`), Cursor (`agent`), Grok Build Terminal UI (`grok`), Gemini CLI (`gemini`), and Zed Editor over ACP (`scripts/acp-hands.sh` + `zed/settings.json.template`) from one source of truth:

 - **Generated artifacts (edit ONE place, regenerate the others):** `agents/*.md` and `skill-templates/*/` are the sole editable sources for agent contracts and skills. Never edit generated files inside `.agents/plugins/cognitive-lead*/{agents,skills}/` or `.cursor/{agents,rules}/` by hand. After editing any OpenCode agent or skill template, run `python3 scripts/build_antigravity_plugin.py`, verify `agy plugin validate --strict .agents/plugins/cognitive-lead` and `--check`, and reinstall globally (`agy plugin install`, `~/.cursor/`, `~/.grok/`, `~/.gemini/`) alongside the OpenCode global sync.
 - **Hand-written adapter files (check ALL harnesses on capability changes):** Whenever you add, rename, or remove an MCP server, tool name, permission rule, or hook behavior in `opencode.json` or `agents/*.md`, update the corresponding adapter files for Antigravity (`.agents/plugins/cognitive-lead/`, `~/.gemini/antigravity-cli/settings.json`, `docs/antigravity.md`), Cursor (`.agents/plugins/cognitive-lead-cursor/`, `~/.cursor/`, `docs/cursor.md`), Grok Build (`.agents/plugins/cognitive-lead-grok/`, `~/.grok/`, `docs/grok.md`), and Gemini CLI (`.agents/plugins/cognitive-lead-gemini/`, `~/.gemini/`, `docs/gemini-cli.md`), plus `scripts/shell-aliases.sh` if CLI flags change.
diff --git a/docs/services.md b/docs/services.md
index 164fddd..b468862 100644
--- a/docs/services.md
+++ b/docs/services.md
@@ -4,18 +4,18 @@ One supervised instance of each MCP server, shared across all sessions and proje

 ## Port map (127.0.0.1 only)

-| Server     | Port | Unit / job                                                                                                 |
-| ---------- | ---- | ---------------------------------------------------------------------------------------------------------- |
-| lint       | 8101 | mcp-lint                                                                                                   |
-| context    | 8102 | mcp-context                                                                                                |
-| memory     | 8103 | mcp-memory                                                                                                 |
-| decisions  | 8104 | mcp-decision                                                                                               |
-| brain      | 8105 | mcp-brain                                                                                                  |
-| telegram   | 8106 | mcp-telegram                                                                                               |
-| blowsh     | 8107 | blowsh-singleton (Docker)                                                                                  |
-| planner    | 8108 | mcp-planner                                                                                                |
-| zen-bridge | 8081 | zen-bridge (not MCP — the Brain's provider hop)                                                            |
-| web-shell  | 7681 | web-shell (`ttyd` + `tmux` web shell, `EnvironmentFile=%h/.config/web-shell/env`; see `docs/web-shell.md`) |
+| Server              | Port | Unit / job                                                                                                 |
+| ------------------- | ---- | ---------------------------------------------------------------------------------------------------------- |
+| lint                | 8101 | mcp-lint                                                                                                   |
+| context             | 8102 | mcp-context                                                                                                |
+| memory              | 8103 | mcp-memory                                                                                                 |
+| decisions (retired) | 8104 | retired (no listener, kept for port numbering continuity)                                                  |
+| brain               | 8105 | mcp-brain                                                                                                  |
+| telegram            | 8106 | mcp-telegram                                                                                               |
+| blowsh              | 8107 | blowsh-singleton (Docker)                                                                                  |
+| planner             | 8108 | mcp-planner                                                                                                |
+| zen-bridge          | 8081 | zen-bridge (not MCP — the Brain's provider hop)                                                            |
+| web-shell           | 7681 | web-shell (`ttyd` + `tmux` web shell, `EnvironmentFile=%h/.config/web-shell/env`; see `docs/web-shell.md`) |

 `planner` is the capacity-aware, QA-gated planning layer over `tasks/`
 Markdown. It serves the MCP Streamable HTTP endpoint at `/mcp` and a
@@ -23,6 +23,10 @@ standalone dashboard at `/` (plus `/api/status`) on the same loopback
 port. It reads the project given by `PLANNER_PROJECT_ROOT`, falling back
 to the nearest ancestor of its working directory that holds `tasks/`.

+### Persistent ACP Daemons (Unix Sockets, not TCP)
+
+Three `systemd --user` units keep ACP agent children alive across Zed SSH drops: `acp-opencode.service`, `acp-agy.service`, and `acp-grok.service`. Each listens on a `0600` Unix socket under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` and is managed via `scripts/acp-hands.sh` (`serve`, attach, `status`, `stop`); see `docs/zed-acp.md`.
+
 ### Code Mode policy (v2 `mcp.servers.<name>.codemode`)

 Code Mode keeps a server's tool schemas out of the system prompt, but it
@@ -140,7 +144,7 @@ stays loopback-only with no auth at all.

 ## Credentials (`.env`) — how the servers read keys

-The Python servers (`context`, `memory`, `lint`, `decision`, `brain`) load
+The Python servers (`context`, `memory`, `lint`, `brain`, `planner`) load
 `.env` themselves at import via `mcp_common.env.load_env_files`. Search
 order, **first file holding a key wins**:

@@ -169,7 +173,7 @@ install -m 600 /path/to/repo/.env ~/.config/opencode/.env
 ```

 After changing any key, restart the affected unit
-(`systemctl --user restart mcp-brain mcp-decision mcp-telegram`).
+(`systemctl --user restart mcp-brain mcp-telegram`).

 > Note: this is separate from OpenCode's own `{env:VAR}` forwarding for a
 > managed/daemon server — that concerns variables you want the OpenCode
@@ -177,7 +181,7 @@ After changing any key, restart the affected unit

 ## How it works

-Each HQ Python server (lint, context, memory, decision, brain, planner) reads
+Each HQ Python server (lint, context, memory, brain, planner) reads
 `MCP_TRANSPORT` from the environment. Default is `streamable-http`
 (singleton default: all callers consume these servers as remote http
 singletons, so an unset variable must not silently drop into stdio while
@@ -224,7 +228,7 @@ Unit files live in `services/`. Install:
 mkdir -p ~/.config/systemd/user
 cp services/mcp-*.service ~/.config/systemd/user/
 systemctl --user daemon-reload
-for s in lint context memory decision brain telegram planner; do
+for s in lint context memory brain telegram planner; do
   systemctl --user enable --now mcp-$s
 done
 ```
diff --git a/docs/setup.md b/docs/setup.md
index c30cc2c..3c3acdf 100644
--- a/docs/setup.md
+++ b/docs/setup.md
@@ -79,9 +79,11 @@ repo runs it is the repo-root `.env`. So keep `BRAIN_*`/`DECISION_*`/
 ```bash
 # seed/refresh the global MCP credentials file
 install -m 600 .env ~/.config/opencode/.env
-systemctl --user restart mcp-brain mcp-decision mcp-telegram   # after key changes
+systemctl --user restart mcp-brain mcp-telegram   # after key changes
 ```

+For the first-class Zed Editor + SSH Remote + persistent ACP daemon workspace (`acp-opencode`, `acp-agy`, `acp-grok`), see [`docs/zed-acp.md`](zed-acp.md).
+
 If you run OpenCode as a standalone daemon, give its unit `EnvironmentFile=%h/.config/opencode/.env` and let the Manager restart it.

 ## Development Tools
diff --git a/docs/zed-acp.md b/docs/zed-acp.md
new file mode 100644
index 0000000..ed969ae
--- /dev/null
+++ b/docs/zed-acp.md
@@ -0,0 +1,113 @@
+# Zed Editor + Persistent ACP Daemons (First-Class Hands Workspace)
+
+Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace for this platform, paired with the External Brain in Google AI Studio (`MODE: manual` in `.opencode/cognitive-mode.json`). All three coding CLIs — OpenCode (`opencode`), Google Antigravity (`agy`), and Grok Build (`grok`) — run as switchable Agent Client Protocol (ACP v1) servers in Zed's Agent Panel while sharing the same `cognitive-executor` contract, the 7 loopback MCP singletons (`127.0.0.1:8101–8103, 8105–8108`), and Zero-Autonomous-Commit (ZAC) enforcement.
+
+## 1. Why Persistent ACP Daemons Are Required (`zed-industries/zed#60213`)
+
+In raw Zed Remote SSH, the remote server spawns each `agent_servers` entry as a direct stdio subprocess. When Wi-Fi drops, a laptop sleeps, or SSH reconnects, Zed replaces the remote server process and closes stdin on the ACP subprocess (`zed-industries/zed#60213`), killing any in-flight task mid-edit.
+
+To guarantee 100% disconnect survival across all three CLIs, this repository places a stdlib-only Python Unix-socket multiplexer (`scripts/acp_daemon.py`, wrapped by `scripts/acp-hands.sh`) behind three `systemd --user` services:
+
+```
+Zed Editor (Desktop/Mobile)
+  └── SSH Remote (~/.zed_server)
+        └── ~/.config/zed/settings.json (agent_servers)
+              └── ~/.config/opencode/scripts/acp-hands.sh <opencode|agy|grok>
+                    └── 0600 Unix Socket ($XDG_RUNTIME_DIR/cognitive-lead-acp/<name>.sock)
+                          └── systemd --user (acp-opencode | acp-agy | acp-grok)
+                                └── scripts/acp_daemon.py serve <name> -- <cli-cmd>
+                                      └── Long-lived CLI child + 7 Loopback MCP Singletons
+```
+
+### Disconnect-Survival Guarantees
+
+1. **Child stdin never closes on SSH drop:** When Zed disconnects, only the thin `attach` socket closes. The `systemd --user` daemon keeps the CLI child's stdin open and sends no `session/cancel`, so the active turn runs to completion on the server.
+2. **Cached `initialize` & desktop-capability stripping:** The daemon caches the child's first `initialize` response (and startup notifications such as Grok's MCP server list) and answers reconnecting Zed clients immediately from cache. Desktop-only `fs` and `terminal` client capabilities are stripped from forwarded `initialize` requests so the server-side CLI always uses its native server filesystem and shell tools.
+3. **Bounded offline FIFO replay (`session/load` / `session/resume`):** While no Zed client is attached, `session/update` notifications buffer per `sessionId` in a bounded FIFO (default 16 MiB, override `ACP_DAEMON_MAX_BUFFER_BYTES`) and replay automatically when Zed reloads or resumes the session.
+4. **Offline permission queueing (never auto-approves):** If a child emits `session/request_permission` while detached, the daemon queues it until Zed reconnects and completes `initialize`, preserving ZAC and human-in-the-loop safety.
+5. **Non-evicting status inspection:** Running `acp-status` or `~/.config/opencode/scripts/acp-hands.sh status` queries `_acpmux/status` over the socket without evicting an active Zed ACP session.
+
+## 2. Three Switchable ACP Hands Matrix
+
+| Zed Agent Panel Name  | `systemd --user` Unit  | Underlying Persistent Command                        | `cognitive-executor` & MCP Binding                                                                                                            | ZAC Defense Layer                                                                                                                                          |
+| --------------------- | ---------------------- | ---------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
+| `OpenCode (Hands)`    | `acp-opencode.service` | `opencode acp`                                       | `default_agent: "cognitive-executor"` in repo and global `opencode.json`; 7 remote MCP singletons                                             | OpenCode V2 `permissions` shell deny (`git add/checkout/commit/push`)                                                                                      |
+| `Antigravity (Hands)` | `acp-agy.service`      | `agy acp --agent cognitive-executor`                 | Explicit `--agent cognitive-executor` from `.agents/plugins/cognitive-lead/`                                                                  | `~/.gemini/antigravity-cli/settings.json` `permissions.deny` + plugin `zac_guard.py` `PreToolUse` hook (omits `--dangerously-skip-permissions` by default) |
+| `Grok Build (Hands)`  | `acp-grok.service`     | `grok --no-auto-update agent --always-approve stdio` | `.cursor/rules/cursor-hands.mdc` (`alwaysApply: true`) + `~/.grok/rules/grok-hands.md` + `AGENTS.md` + 7 MCP servers in `~/.grok/config.toml` | `PreToolUse` hook `zac_guard_grok.py` (`failClosed: true`) + `[[permission.rules]]` in `~/.grok/config.toml`                                               |
+
+## 3. Global Installation & Remote Zed Setup
+
+### 3.1. Install the ACP Scripts and `systemd --user` Units
+
+```bash
+mkdir -p ~/.config/opencode/scripts ~/.config/systemd/user
+cp scripts/acp_daemon.py scripts/acp-hands.sh ~/.config/opencode/scripts/
+chmod +x ~/.config/opencode/scripts/acp_daemon.py ~/.config/opencode/scripts/acp-hands.sh
+
+cp services/acp-opencode.service services/acp-agy.service services/acp-grok.service ~/.config/systemd/user/
+systemctl --user daemon-reload
+systemctl --user enable --now acp-opencode.service acp-agy.service acp-grok.service
+```
+
+### 3.2. Configure Remote `~/.config/zed/settings.json`
+
+Zed Remote SSH forwards your desktop settings to the remote host, where **remote `~/.config/zed/settings.json` overrides them**. Install the `agent_servers` block on the remote server from `zed/settings.json.template` (replacing `/ABSOLUTE_HOME` with your actual `$HOME`, e.g. `/home/mohammad`):
+
+```json
+{
+  "agent_servers": {
+    "OpenCode (Hands)": {
+      "type": "custom",
+      "command": "/home/mohammad/.config/opencode/scripts/acp-hands.sh",
+      "args": ["opencode"],
+      "env": {}
+    },
+    "Antigravity (Hands)": {
+      "type": "custom",
+      "command": "/home/mohammad/.config/opencode/scripts/acp-hands.sh",
+      "args": ["agy"],
+      "env": {}
+    },
+    "Grok Build (Hands)": {
+      "type": "custom",
+      "command": "/home/mohammad/.config/opencode/scripts/acp-hands.sh",
+      "args": ["grok"],
+      "env": {}
+    }
+  }
+}
+```
+
+### 3.3. Verify All Three Persistent Daemons
+
+```bash
+systemctl --user is-active acp-opencode acp-agy acp-grok
+~/.config/opencode/scripts/acp-hands.sh status
+```
+
+Expected output shows `RUNNING` for `opencode`, `agy`, and `grok` with their active child PIDs and `0600` socket paths.
+
+## 4. Daily Workflow: Zed + External Brain (Google AI Studio)
+
+1. **Open the project in Zed over SSH Remote:** Connect from Zed Desktop or Mobile to the remote server and open `/home/mohammad/cognitive-lead-hq` (or any target project).
+2. **Pick your Hands in Zed's Agent Panel:** Open the Agent Panel selector and choose `OpenCode (Hands)`, `Antigravity (Hands)`, or `Grok Build (Hands)`.
+3. **Run Manual Mode (`MODE: manual`) with AI Studio:**
+   - Load `system-prompt.manual.md` (or use the Prompt Composer web tool) in Google AI Studio.
+   - Paste fenced `<hands_discovery_task>` or `<hands_implementation_task>` blocks from AI Studio into the Zed Agent Panel.
+   - For discovery turns, the Hands compiles one `context-reports/<file>.md` bundle and replies with its path; open that file in Zed and send it to AI Studio.
+   - For implementation turns, review the changes in Zed's native Git diff viewer and pass `tasks/qa/<task>.md` back to AI Studio for `[QA Engineer]` and `[Code Reviewer]`.
+4. **Reconnecting after a network drop or closing your laptop:**
+   - While you are offline, the `acp-*.service` daemon keeps the CLI child running until the task finishes and stages its diff into `tasks/qa/`.
+   - When you reopen Zed and reconnect SSH: if the Agent Panel shows the upstream `#60213` disconnected banner (`Server exited` or `send failed`), run **`workspace: reload`** (`Cmd+Shift+P` / `Ctrl+Shift+P`) or open a new external agent thread and import/load the previous session from Thread History (`session/load` replays any offline updates).
+   - You can also run `acp-status` in Zed's integrated terminal or inspect `tasks/in-progress/` and `tasks/qa/` directly in Zed's file tree.
+5. **Integrated Terminal + `tmux` Complement:** For interactive TUI commands or watching live test logs alongside the Agent Panel, open Zed's integrated terminal (`Ctrl+\``) and run `tmux new -As hands`with`scripts/shell-aliases.sh` (`oc-hands`, `agy-hands`, `grok-hands`, `acp-status`).
+
+## 5. Troubleshooting & Rollback
+
+| Symptom                                        | Check & Fix                                                                                                                                                                  |
+| ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
+| Zed reports `cannot connect to ACP daemon`     | Run `systemctl --user status acp-opencode acp-agy acp-grok` and `acp-status`; start any stopped unit with `systemctl --user restart acp-<name>`.                             |
+| Thread shows dead after SSH drop (`zed#60213`) | Check `acp-status` in Zed's terminal (`in_flight=1` means the child is still working; `in_flight=0` means it finished). Run `workspace: reload` in Zed or check `tasks/qa/`. |
+| Inspect raw ACP wire traffic                   | In Zed run `dev: open acp logs`, or check daemon stderr with `journalctl --user -u acp-opencode -n 50 --no-pager`.                                                           |
+
+**Rollback:** Stop and disable the units (`systemctl --user disable --now acp-opencode acp-agy acp-grok`) and point `~/.config/zed/settings.json` directly at `opencode acp`, `agy acp --agent cognitive-executor`, or `grok --no-auto-update agent --always-approve stdio`.
diff --git a/scripts/README.md b/scripts/README.md
index c0afe9a..fbb40f8 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -17,7 +17,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
 - `format-guard.sh` — OpenCode formatter guard: dispatches Markdown/code formatting (prettier, ruff, shfmt) on `write`/`edit`/`patch` while skipping byte-sensitive artifacts (fragments, shared partials, assembled prompts, task files with injected diffs).
 - `acp_daemon.py` — Persistent ACP v1 Unix-socket multiplexer (stdlib-only): owns one long-lived agent child per name behind a `0600` socket in a `0700` runtime dir, caches `initialize`, buffers offline session updates for replay on `session/load`, and queues agent permission requests while detached. Subcommands: `serve <name> -- <cmd...>`, `attach <name>`, `status [name] [--json]`, `stop <name>`. Runtime dir from `ACP_DAEMON_RUNTIME_DIR`, else `$XDG_RUNTIME_DIR/cognitive-lead-acp/`, else `~/.local/state/cognitive-lead-acp/`.
-- `acp-hands.sh` — PATH-safe ACP launcher for Zed `agent_servers` and systemd: attach mode bridges Zed stdio to the daemon socket; `serve` mode starts the daemon with the per-CLI child command (`opencode acp`, `agy acp --agent cognitive-executor` without skip-permissions by default, `grok agent --always-approve --no-auto-update stdio`). `CL_DRY_RUN=1` prints the resolved command. `zed/settings.json.template` (repo root) carries the canonical Zed registration.
+- `acp-hands.sh` — PATH-safe ACP launcher for Zed `agent_servers` and systemd: attach mode bridges Zed stdio to the daemon socket; `serve` mode starts the daemon with the per-CLI child command (`opencode acp`, `agy acp --agent cognitive-executor` without skip-permissions by default, `grok --no-auto-update agent --always-approve stdio`). `CL_DRY_RUN=1` prints the resolved command. `zed/settings.json.template` (repo root) carries the canonical Zed registration.

 ## Key Risks & Invariants

diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index 1efa3ca..d224a52 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -571,3 +571,34 @@ def test_acp_daemon_queues_offline_permission_request_never_auto_approves(tmp_pa
             timeout=5,
         )
         daemon_proc.wait(timeout=5)
+
+
+def test_zed_acp_docs_and_llm_txt_sync():
+    """First-class Zed ACP runbook, LLM.txt section, and services doc must stay aligned."""
+    zed_doc = REPO / "docs" / "zed-acp.md"
+    assert zed_doc.is_file(), "docs/zed-acp.md missing"
+    doc_text = zed_doc.read_text(encoding="utf-8")
+    for required in (
+        "acp_daemon.py",
+        "acp-hands.sh",
+        "acp-opencode.service",
+        "acp-agy.service",
+        "acp-grok.service",
+        "60213",
+        "grok --no-auto-update agent --always-approve stdio",
+    ):
+        assert required in doc_text, f"docs/zed-acp.md missing: {required}"
+
+    llm_text = (REPO / "LLM.txt").read_text(encoding="utf-8")
+    for required in (
+        "acp-hands.sh",
+        "acp-opencode",
+        "acp-agy",
+        "acp-grok",
+        ".config/zed/settings.json",
+    ):
+        assert required in llm_text, f"LLM.txt missing Zed ACP reference: {required}"
+
+    services_text = (REPO / "docs" / "services.md").read_text(encoding="utf-8")
+    assert "acp-opencode.service" in services_text
+    assert "for s in lint context memory brain telegram planner" in services_text
```
<!-- END_GIT_DIFF -->
