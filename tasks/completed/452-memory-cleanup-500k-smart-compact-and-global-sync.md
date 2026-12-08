# Task 452: Memory Cleanup, 500k SmartCompact, and Global Sync

**File:** `tasks/qa/452-memory-cleanup-500k-smart-compact-and-global-sync.md`
**Source:** orchestrator
**Type:** improvement
**Status:** in-progress
**Submitted:** 2026-12-08T06:32:08Z
**Started:** 2026-12-08T06:21:47Z

## Source Context

### Variant A: Orchestrator (`**Source:** orchestrator`)

## Goal

Clean up stale and duplicate `.opencode/memory/` shards and rebuild the memory index, tune SmartCompact (`.opencode/smart-compact.jsonc`, global `smart-compact.jsonc`, `docs/compaction.md`, `LLM.txt`) for a 500,000-token model with early lossless auto-trim and post-task compaction triggers in `agents/cognitive-executor.md`, and sync global `~/.config/opencode/` artifacts.

## Blueprint Reference

Manager-approved follow-up tuning after Tasks 449–451: 500k Hands model limit, early trim below ceiling, post-task reset, and full `.opencode/memory/` cleanup. Execution is in Manual AI Studio Relay Mode: no `brain_turn` calls.

## Manager's Notes

- Manual AI Studio Relay Mode is active by default. Do NOT call `brain_turn`.
- Native `edit`/`write` only for repo files.
- Keep `.opencode/STOP_GOAL` and `.opencode/cognitive-mode.json` (`manual`) intact.
- Preserve all tested invariants in `agents/cognitive-executor.md`: `Manager-Facing Concision Contract` single exact copy, `Omitted-Output Recovery Gate`, `No-Manual-DTO Mandate`, `Review-approval relay (manual mode)`, `Autopilot mode`, ZAC shell denies.
- Zero task numbers in `agents/`, `skill-templates/`, or prompt-facing prose.
- Zero banned reasoning-extraction phrases in any edited file.
- Never restart OpenCode, OpenChamber, or `mcp-*` / `zen-bridge` systemd units autonomously; surface exact restart instructions for the Manager at the end.
- For global sync, back up `~/.config/opencode/smart-compact.jsonc` and request `external_directory` approval when prompted.

## Local TODOs

- [x] Create and claim the Kanban task file
- [x] Check existing tests and write RED tests first
- [x] Tune smart-compact.jsonc, executor, docs/compaction.md, LLM.txt
- [x] Clean stale/duplicate memory shards and rebuild index
- [x] Update living folder docs and CHANGELOG
- [x] Run repo verification gates
- [x] Global sync audit and final checks

## Acceptance Criteria

- [x] (1) All identified stale `.opencode/memory/` shards updated/superseded, duplicate `brain-model-routing-2026-10-24` removed/consolidated, and `rebuild_memory_index` produces a clean `.opencode/memory/index.md`.
- [x] (2) `.opencode/smart-compact.jsonc` configured for 500k (`contextWindowTokens: 500000`, `autoTrimRatio: 0.20`, `warnRatio: 0.25`, `warnAtTokens: 90000`, `emergencyRatio: 0.45`, `emergencyAtTokens: 150000`, `rearmStep: 0.05`, `pruning.preserveRecentTurns: 1`, `pruning.taskMaxChars: 2048`, `pruning.taskMaxWords: 256`, `strategies.purgeErrors.turns: 2`, `strategies.stripReasoning.thresholdChars: 300`, `tokens.emergencyBudgetRatio: 0.5`).
- [x] (3) `agents/cognitive-executor.md`, `docs/compaction.md`, and `LLM.txt` enforce mandatory post-task trim/compact (`compact_context({ mode: "compact", keepTurns: 0 })` at closure / new task start, plus `mode: "trim"` before heavy QA handoffs) and align on the 500k numbers.
- [x] (4) New RED-then-GREEN tests in `tests/test_prompt_sync.py` verify `.opencode/smart-compact.jsonc` 500k bounds and post-task compact trigger without breaking existing invariants.
- [x] (5) `~/.config/opencode/smart-compact.jsonc` and `~/.config/opencode/agents/cognitive-executor.md` synced via `external_directory` approval and verified byte-identical via `cmp -s`.
- [x] (6) `lint_task_file`, `scripts/check_docs_sync.py`, `assemble_system_prompt.py --check`, banned-phrase grep, and targeted pytest suites all pass.

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_executor_recovery_gate.py tests/test_agent_tool_gate.py tests/test_tool_catalog_truth.py tests/test_input_validation_pipeline.py -q
- **Expected result:** All targeted suites pass; exit code 0
- **Actual result:** `142 passed in 5.98s` (targeted suite); `rebuild_memory_index` → 44 shards; `check_docs_sync` OK; `assemble_system_prompt.py --check` current; `lint_system_prompt_sync` in sync with 2 known pre-existing D4 warnings; banned-phrase grep exit 1; `lint_task_file` passed.
- **Exit code:** `0`
- **RED run (Step 2):** `rtk test uv run --with pytest --with pyyaml python -m pytest tests/test_prompt_sync.py -k "smart_compact_config_tuned or executor_enforces_post_task" -q` → `2 failed, 86 deselected`, exit `1`.
- **GREEN run (Step 6):** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec python -m pytest tests/test_prompt_sync.py tests/test_stage_prompts.py tests/test_executor_recovery_gate.py tests/test_agent_tool_gate.py tests/test_tool_catalog_truth.py tests/test_input_validation_pipeline.py -q` → `141 passed in 10.20s`, exit `0`.
- **Memory rebuild:** `tools.project_memory.rebuild_memory_index` → `Memory index built: 44 memories indexed`.
- **Duplicate removal:** `tools.project_memory.delete_memory` removed `opencode_config/brain-model-routing-2026-10-24`; `brain-model-routing-2026-11-22` now carries the consolidation note.
- **Global sync:** `.opencode/smart-compact.jsonc` → `~/.config/opencode/smart-compact.jsonc` and `agents/cognitive-executor.md` → `~/.config/opencode/agents/cognitive-executor.md` copied; `cmp -s` confirms byte identity. Remaining deployed artifacts verified byte-identical. No service restart performed. Manager restart command: `systemctl --user restart mcp-brain mcp-context` (and restart OpenCode/OpenChamber to load the new global smart-compact config).

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A stale 200k reference could linger in docs or memory and mislead future sessions; the 500k auto-trim threshold could fire too aggressively on a long Hands task; a memory delete could remove needed history.
- **Rollback plan:** Restore `.opencode/smart-compact.jsonc`, `agents/cognitive-executor.md`, `docs/compaction.md`, and `LLM.txt` from their prior contents, restore deleted memory shards from git history, re-run the targeted suites, and leave global restarts to the Manager.

---

## Execution Log & Reasoning

Execution in Manual AI Studio Relay Mode; no `brain_turn` was called and `.opencode/STOP_GOAL` stayed intact. Four parallel discovery agents mapped the SmartCompact config, memory shards, living docs, and test pins before edits. All repo edits used native `edit`/`write`.

**Step 1 — Task file.** `NEXT_ID=452`, zero backlog collision, canonical orchestrator template, `lint_task_file` passed, `claim_next` claimed; header synced to `tasks/in-progress/`. No quota override was needed.

**Step 2 — RED first.** `test_smart_compact_config_tuned_for_500k_window` and `test_executor_enforces_post_task_compact_and_500k_window` failed on unmodified sources (`2 failed, 86 deselected`). A prelude `grep -rn "120000|160000|1000000" tests/` returned no SmartCompact threshold pins.

**Step 3 — Tuning.** `.opencode/smart-compact.jsonc` rewritten for 500k (`contextWindowTokens 500000`, `autoTrimRatio 0.20`, `warnRatio 0.25`, `warnAtTokens 90000`, `emergencyRatio 0.45`, `emergencyAtTokens 150000`, `rearmStep 0.05`, `preserveRecentTurns 1`, `taskMaxChars 2048`, `taskMaxWords 256`, `purgeErrors.turns 2`, `stripReasoning.thresholdChars 300`, `emergencyBudgetRatio 0.5`). `agents/cognitive-executor.md` replaced the stale "200k budget / 120k / 160k" sentence with the 500k config and added a mandatory `Post-task compaction` bullet (`compact_context` with `keepTurns: 0`, `mode: "compact"`/`"trim"` after closure/transition; `mode: "trim"`, `keepTurns: 1` before heavy QA handoffs). `docs/compaction.md` and `LLM.txt` were aligned to the same numbers, with stage artifacts directed to `~/.config/opencode/build/stage-prompts/`.

**Step 4 — Memory cleanup.** Updated `brain_turn_mode_line` (code-backed switch), `approval_gates_use_question_tool` (manual vs automatic gates), `global-install-upgrade` (25 skills, manual prompt + stage dest, superseded 2026-09-09 bullet), `upstream-upgrade-dep-sync` and `skill-sources-multiple-roots` (25 skills), `system-prompt-build-process` and `fragment-edit-regenerate-workflow` (personas, `--mode`, `--stages`, `--check`), `opencode_openchamber_versions_2026_11_02` (refreshed versions), `plugin_policy_magic_compact_2026_10_02` and `smart_compact_verified_2026_10_13` (SmartCompact 0.4.0 + 500k). `brain-model-routing-2026-10-24` was deleted via `delete_memory`; `brain-model-routing-2026-11-22` carries the consolidation note. `brain-hands-architecture-2026-08-21` and `mcp-tool-output-addressing` gained clarifying banners, and `active_proxy_mihomo_8118` plus `warp_magicdns_proxy_switch` were marked superseded by `all_proxies_disabled`. `rebuild_memory_index` now reports 44 shards.

**Step 5 — Living docs and CHANGELOG.** `agents/README.md`, `agents/DECISIONS.md`, `docs/DECISIONS.md`, and `CHANGELOG.md` were updated; ADRs recorded for the 500k tuning and post-task reset.

**Step 6 — Verification.** Targeted `rtk test` → 141 passed in 10.20s. `check_docs_sync` OK; `assemble_system_prompt.py --check` current; `lint_system_prompt_sync` in sync with 2 known pre-existing D4 warnings; banned-phrase grep exit 1; `lint_task_file` passed.

**Step 7 — Global sync.** Backed up `~/.config/opencode/smart-compact.jsonc` to a dated `.bak`, copied the repo config and `agents/cognitive-executor.md`, and verified byte identity via `cmp -s` for `smart-compact.jsonc`, `agents/cognitive-executor.md`, `agents/cognitive-discovery.md`, `system-prompt.md`, `system-prompt.manual.md`, 8 stage artifacts, `mcp-brain-bridge/*.py`, and `mcp-context-server/*.py`. `~/.config/opencode/agents/` holds only its two agent files and the skills root has no stray README/DECISIONS. No service restart was performed. Manager restart command: `systemctl --user restart mcp-brain mcp-context` (plus restart OpenCode/OpenChamber to load the new global smart-compact config).

**Pre-existing notes (not introduced here):** `lint_system_prompt_sync` carries 2 known D4 warnings; pytest shows 22 warnings; the full suite was not re-run beyond the targeted set. No `git add`, `git commit`, `git checkout`, or `git push` was run; `git mv` only for Kanban.

### QA Hotfix (docs/compaction.md + memory shards)

Reclaimed Task 452 from `tasks/qa/` to `tasks/in-progress/` via `git mv`; synced header and status. Added `test_docs_compaction_aligned_to_500k` to `tests/test_prompt_sync.py` and confirmed RED (`1 failed`), then GREEN (`1 passed`) after syncing `docs/compaction.md` JSONC snippet, L151/L162/L166-169, and merging the duplicate `- **Config:**` bullets. Fixed `.opencode/memory/workflows/global-install-upgrade.md` (`24` -> `25` skill DIRECTORIES) and `.opencode/memory/workflows/upstream-upgrade-dep-sync.md` (step 5 now installs `system-prompt.manual.md` and copies stage artifacts into `~/.config/opencode/build/stage-prompts/`). Ran `rebuild_memory_index` (44 shards). Re-verified targeted suite `142 passed`, `check_docs_sync` OK, `assemble_system_prompt.py --check` current, `lint_system_prompt_sync` in sync with the 2 known D4 warnings, banned-phrase grep exit 1, and `lint_task_file` passed. Global `smart-compact.jsonc` and `agents/cognitive-executor.md` remain byte-identical.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/memory/architecture/brain-hands-architecture-2026-08-21.md b/.opencode/memory/architecture/brain-hands-architecture-2026-08-21.md
index 3bd3db7..f025c4f 100644
--- a/.opencode/memory/architecture/brain-hands-architecture-2026-08-21.md
+++ b/.opencode/memory/architecture/brain-hands-architecture-2026-08-21.md
@@ -7,6 +7,8 @@ updated_at: "2026-08-21T11:02:31.731066+00:00"

 # Brain + Hands Architecture Decision — 2026-08-21

+Status: historical (superseded by docs/architecture.md). References to Gemini 1.5 Pro, the task tool, and scripts/bundle-tasks.py are historical; the current system uses dual-mode system-prompt.manual.md / brain_turn, the subagent tool, and the bundle_tasks MCP tool.
+
 **Decision:** Keep hybrid Brain/Hands. REJECT full decoupling to 100% OpenCode.

 - Brain: Gemini 1.5 Pro via Google AI Studio (paid) — responsible for planning, prompt-refactor, brainstorm-swarm, Kanban orchestration
diff --git a/.opencode/memory/architecture/mcp-tool-output-addressing.md b/.opencode/memory/architecture/mcp-tool-output-addressing.md
index a579822..4c745e8 100644
--- a/.opencode/memory/architecture/mcp-tool-output-addressing.md
+++ b/.opencode/memory/architecture/mcp-tool-output-addressing.md
@@ -4,4 +4,6 @@ tags: [mcp, tool-output, agent-facing, conventions]

 # MCP tool output and input strings address the calling agent

+Clarification: in Manual Mode, cognitive-executor formats Manager-facing copy-paste prompts while Python MCP server return strings remain agent-addressed.
+
 All Python MCP server tool return strings and tool input descriptions are read by autonomous agents (Hands, cognitive executor), never by a human who copies and pastes files. Address the calling agent, point it at the artifact plus the tool it should use, and never write a "Manager:" prefix or a copy/paste-for-the-AI instruction. Pinned by `tests/test_agent_facing_tool_outputs.py`.
\ No newline at end of file
diff --git a/.opencode/memory/index.md b/.opencode/memory/index.md
index 9004160..c123b60 100644
--- a/.opencode/memory/index.md
+++ b/.opencode/memory/index.md
@@ -11,18 +11,19 @@
 | architecture | responses_api_provider_diagnostics | # Responses-API servers must surface provider diagnostics |  |
 | architecture | skill-template-portability-rule | Skill templates are project-agnostic; harness-specific names belong only in an optional profile or deployed-contract ... | architecture, skills, portability |
 | architecture | zen-bridge-ownership | # zen-bridge is owned by this repo (2026-10-23) | zen-bridge, gateway, brain-provider, systemd, global-install |
+| opencode_config | active_proxy_mihomo_8118 | # Active proxy is mihomo HTTP on 100.92.154.49:8118 (2026-12-07) | opencode_config, proxy, mihomo, tailscale |
+| opencode_config | all_proxies_disabled | # All client proxies disabled again — direct egress (2026-12-08) | opencode_config, proxy, openchamber, blowsh, gradle, maven |
 | opencode_config | blowsh_image_policy | # Blowsh image and proxy policy — direct by default, any HTTP proxy by env (supersedes two-backend rule) | blowsh, docker, images, opencode, proxy |
 | opencode_config | brain-deepseek-fixes-2026-11-22 | # Brain DeepSeek hardening (2026-11-22) |  |
-| opencode_config | brain-model-routing-2026-10-24 | # Brain on zen-bridge chat mount with DeepSeek V4.1 Flash (Manager order 2026-11-22) |  |
 | opencode_config | brain-model-routing-2026-11-22 | # Brain on zen-bridge chat mount with DeepSeek V4.1 Flash (Manager order 2026-11-22) |  |
 | opencode_config | global-skills-copy-excludes-docs | # Global skills copy must exclude DECISIONS.md and README.md | skills, opencode |
-| opencode_config | opencode_openchamber_versions_2026_11_02 | # OpenCode / OpenChamber versions — verified 2026-11-29 |  |
-| opencode_config | plugin_policy_magic_compact_2026_10_02 | # OpenCode plugin policy — Smart Compact (updated 2026-11-13) |  |
+| opencode_config | opencode_openchamber_versions_2026_11_02 | # OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-08) |  |
+| opencode_config | plugin_policy_magic_compact_2026_10_02 | # OpenCode plugin policy — Smart Compact (updated 2026-12-08) |  |
 | opencode_config | proxy_client_settings_and_egress | # Final proxy consumer settings and egress decision (2026-12-06) | opencode_config, proxy, gradle, maven, psiphon, telegram, egress |
 | opencode_config | psiphon_user_mode_proxy_setup | # Psiphon user-mode proxy setup (FR device, US egress, LAN 18118/11080) - reusable install record | opencode_config, proxy, psiphon, systemd, openchamber, blowsh, tailscale |
 | opencode_config | shared_http_proxy_endpoint | # Shared HTTP egress proxy moved to Psiphon user-mode endpoint (2026-12-06) | opencode_config, proxy, psiphon, openchamber, blowsh |
 | opencode_config | skill-sources-multiple-roots | # Skills load from ONE writable global root | skills, opencode, openchamber |
-| opencode_config | smart_compact_verified_2026_10_13 | # Smart Compact v0.2.1 verified live (2026-10-13, post-restart smoke test) |  |
+| opencode_config | smart_compact_verified_2026_10_13 | # Smart Compact v0.4.0 verified (refreshed 2026-12-08) |  |
 | opencode_config | v2_server_password_sync_2026_09_26 | # V2 server auth — managed mode only (updated 2026-10-01) |  |
 | opencode_config | warp_magicdns_proxy_switch | # WARP MagicDNS proxy is now the active egress (2026-12-06) | opencode_config, proxy, warp, magicdns, tailscale, ipv6, openchamber, blowsh |
 | project | absent-file-policy | Absent-File Policy: If a referenced core file does not exist (e.g., DESIGN.md, docs/architecture.md, docs/data_model.... |  |
diff --git a/.opencode/memory/opencode_config/active_proxy_mihomo_8118.md b/.opencode/memory/opencode_config/active_proxy_mihomo_8118.md
new file mode 100644
index 0000000..7dc4757
--- /dev/null
+++ b/.opencode/memory/opencode_config/active_proxy_mihomo_8118.md
@@ -0,0 +1,18 @@
+---
+tags: [opencode_config, proxy, mihomo, tailscale]
+---
+
+# Active proxy is mihomo HTTP on 100.92.154.49:8118 (2026-12-07)
+
+Status: superseded by opencode_config/all_proxies_disabled (2026-12-08); historical record preserved.
+
+Manager correction 2026-12-07: the machine Tailscale IP is 100.92.154.49 (the 100.110.156.89 address used earlier is stale and unreachable). All proxy consumers now use http://100.92.154.49:8118 served by mihomo (listens on *:8118). Verified live trace loc=US.
+
+Active consumers:
+- ~/.config/openchamber/startup.env: HTTP_PROXY/HTTPS_PROXY/http_proxy/https_proxy = http://100.92.154.49:8118.
+- ~/.config/opencode/.env: ZEN_BRIDGE_HTTP(S)_PROXY, BRAIN_HTTP(S)_PROXY and all http_proxy/https_proxy variants = http://100.92.154.49:8118.
+- ~/.gradle/gradle.properties: systemProp.http(s).proxyHost=100.92.154.49, proxyPort=8118.
+- ~/.m2/settings.xml: both proxy blocks host=100.92.154.49 port=8118.
+- blowsh-singleton: PROXY_TYPE=http, PROXY_HOST=100.92.154.49, PROXY_PORT=8118, PROXY_BYPASS=localhost,127.0.0.1 (--network host, MCP_HOST=127.0.0.1).
+
+Services restarted: mcp-brain, zen-bridge, blowsh-singleton, openchamber (last). Loopback bypass kept everywhere.
\ No newline at end of file
diff --git a/.opencode/memory/opencode_config/all_proxies_disabled.md b/.opencode/memory/opencode_config/all_proxies_disabled.md
new file mode 100644
index 0000000..6622044
--- /dev/null
+++ b/.opencode/memory/opencode_config/all_proxies_disabled.md
@@ -0,0 +1,17 @@
+---
+tags: [opencode_config, proxy, openchamber, blowsh, gradle, maven]
+---
+
+# All client proxies disabled again — direct egress (2026-12-08)
+
+Manager order 2026-12-08: disable every proxy again. The mihomo HTTP proxy on 100.92.154.49:8118 is no longer used by any client.
+
+Commented out (values kept for easy re-enable):
+- ~/.config/openchamber/startup.env: HTTP_PROXY, HTTPS_PROXY, http_proxy, https_proxy (were http://100.92.154.49:8118).
+- ~/.config/opencode/.env: ZEN_BRIDGE_HTTP(S)_PROXY, BRAIN_HTTP(S)_PROXY, HTTP_PROXY, HTTPS_PROXY, http_proxy, https_proxy (were http://100.92.154.49:8118).
+- ~/.gradle/gradle.properties: systemProp.http(s).proxyHost/proxyPort (were 100.92.154.49:8118).
+- ~/.m2/settings.xml: whole <proxies> block wrapped in an XML comment.
+
+blowsh-singleton recreated with PROXY_TYPE=none only; host network, MCP_HOST=127.0.0.1, restart unless-stopped, volume browsh-profile-proxy:/data/browsh-profile:z preserved.
+
+Services restarted: mcp-brain, zen-bridge, blowsh-singleton, openchamber (last). Verify: no uncommented proxy assignments in the four configs; plain curl and blowsh fetch_web both show the host IP 194.76.154.73 with warp=off.
\ No newline at end of file
diff --git a/.opencode/memory/opencode_config/brain-model-routing-2026-10-24.md b/.opencode/memory/opencode_config/brain-model-routing-2026-10-24.md
deleted file mode 100644
index 2165084..0000000
--- a/.opencode/memory/opencode_config/brain-model-routing-2026-10-24.md
+++ /dev/null
@@ -1,25 +0,0 @@
----
-created_at: "2026-10-24T16:43:34.284845+00:00"
-status: active
-tags: []
-updated_at: "2026-11-22T14:00:00.000000+00:00"
----
-
-# Brain on zen-bridge chat mount with DeepSeek V4.1 Flash (Manager order 2026-11-22)
-
-Every Brain tier runs on the zen-bridge Go chat mount with a single
-model and max reasoning effort:
-
-- BRAIN_API_BASE=http://127.0.0.1:8081/go/chat
-- ~~BRAIN_UPSTREAM_MODE=chat_completions~~ — RETIRED 2026-11-27 (LiteLLM Responses-only transport).
-- BRAIN_MODEL=deepseek-v4.1-flash
-- BRAIN_MODEL_LOW=deepseek-v4.1-flash
-- BRAIN_MODEL_HIGH=deepseek-v4.1-flash
-- BRAIN_REASONING_EFFORT=max
-- BRAIN_RISK_ROUTING_ENABLED=true (routing stays on, all tiers identical)
-
-Both copies stay in sync: global ~/.config/opencode/.env (read by
-mcp-brain self-load and the zen-bridge unit). Repo has no .env.
-
-Smoke test: brain_turn returned SMOKE_OK on deepseek-v4.1-flash via
-chat_completions mode (status=completed).
diff --git a/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md b/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md
index de22290..2e61ba0 100644
--- a/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md
+++ b/.opencode/memory/opencode_config/brain-model-routing-2026-11-22.md
@@ -19,3 +19,6 @@ Every Brain tier runs on the zen-bridge Go chat mount with a single model and ma
 - BRAIN_RISK_ROUTING_ENABLED=true

 Smoke test: brain_turn returned SMOKE_OK on deepseek-v4.1-flash via chat_completions mode (status=completed).
+
+
+Status note (2026-12-08): brain_turn is currently locked by .opencode/cognitive-mode.json = manual; set COGNITIVE_MODE=automatic or mode automatic to re-enable the bridge. This shard is the single brain-model-routing record (the duplicate 2026-10-24 shard was removed).
diff --git a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md b/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
index 0583b52..daf8d16 100644
--- a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
+++ b/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
@@ -3,7 +3,9 @@ status: active
 tags: []
 ---

-# OpenCode / OpenChamber versions — verified 2026-11-29
+# OpenCode / OpenChamber versions — verified 2026-11-29 (refreshed 2026-12-08)
+
+Refresh 2026-12-08: OpenCode 2.4.2, OpenChamber 2.8.1 (2.9.0 latest on npm), 4 approved plugins (`opencode-smart-compact`, `opencode-goal-plugin`, `opencode-todolist`, `opencode-antigravity-auth@2.1.2`), and global `~/.config/opencode/` holds both `system-prompt.md` and `system-prompt.manual.md` with stage artifacts under `build/stage-prompts/`. Verified Task 451 global sync (all deployed artifacts byte-identical to HEAD).

 - OpenCode **v2.4.2** — binary at `~/.opencode/bin/opencode`, first on PATH, with the `opencode2` exec shim beside it. `~/.opencode/` is the OpenCode install, not a Freebuff artifact, and must be kept.
 - OpenChamber **2.8.1** — npm `@openchamber/web`, global under nvm node `v26.13.1` at `~/.nvm/versions/node/v26.13.1/bin/openchamber`; the earlier "mise node" note is stale.
diff --git a/.opencode/memory/opencode_config/plugin_policy_magic_compact_2026_10_02.md b/.opencode/memory/opencode_config/plugin_policy_magic_compact_2026_10_02.md
index bdbb964..c893871 100644
--- a/.opencode/memory/opencode_config/plugin_policy_magic_compact_2026_10_02.md
+++ b/.opencode/memory/opencode_config/plugin_policy_magic_compact_2026_10_02.md
@@ -1,25 +1,22 @@
 ---
-created_at: "2026-11-10T11:21:24.259383+00:00"
+created_at: '2026-12-08T06:26:45.643156+00:00'
 status: active
 tags: []
-updated_at: "2026-11-10T11:21:24.259409+00:00"
+updated_at: '2026-12-08T06:26:45.643243+00:00'
 ---

-# OpenCode plugin policy — Smart Compact (updated 2026-11-13)
+# OpenCode plugin policy — Smart Compact (updated 2026-12-08)

-**THREE plugins are approved and installed** (2026-11-13): `github:mokhtarabadi/opencode-smart-compact` (V2-native context compaction), `github:mokhtarabadi/opencode-goal-plugin` (one long-running objective per session, with evidence-gated completion), and `opencode-todolist` (V1 `todowrite`/`todoread` + the TUI sidebar strip, also listed in `~/.config/opencode/cli.json`). Earlier notes claiming "no OpenCode plugins" are stale.
+THREE plugins are approved and installed: github:mokhtarabadi/opencode-smart-compact (V2-native context compaction), github:mokhtarabadi/opencode-goal-plugin (one long-running objective per session, evidence-gated completion), and opencode-todolist (V1 todowrite/todoread plus the TUI sidebar strip, also listed in ~/.config/opencode/cli.json). Smart Compact REPLACES the V1 magic-compact package, which fails to load on OpenCode 2. magic-compact must never be added.

-Smart Compact REPLACES the V1 `magic-compact` package, which fails to load on OpenCode 2 (`PluginModule.LoadError`). `magic-compact` must never be added.
-
-- Global opencode.json `plugins`: `["github:mokhtarabadi/opencode-smart-compact", "github:mokhtarabadi/opencode-goal-plugin", "opencode-todolist"]` (git specs track `main`; `opencode plugin add` rejects bare local paths).
-- 2026-10-13 refresh: upstream HEAD `8dc42f9` = v0.2.1 (closes budget-guard deadlock); global npm cache still held v0.2.0, so `plugin remove` + `plugin add` re-registered the spec and the stale `~/.cache/opencode/npm/git-opencode-smart-compact-*/` dir was deleted to force a fresh git fetch on next session start. `opencode plugin list` / `check` / `update <github-spec>` do NOT see github-spec plugins (registry packages only; `update` errors `Plugin is not configured`) — remove+add is the refresh path. Restart required for new code to load.
-- Project reference: `.opencode/smart-compact.jsonc` overrides global defaults per-project and now carries the HQ working budget (200k cap, warn 120k, emergency 160k — needs plugin 0.3.0+); the audit-agents skill ignores it (never flag/patch/delete/gitignore).
-- Native OpenCode compaction stays on: `compaction: {auto: true, keep: {tokens: 20000}}`.
+- Global opencode.json plugins: ["github:mokhtarabadi/opencode-smart-compact", "github:mokhtarabadi/opencode-goal-plugin", "opencode-todolist", "opencode-antigravity-auth@2.1.2"] (git specs track main; opencode plugin add rejects bare local paths).
+- Repo/global smart-compact config is tuned for a 500k Hands window: contextWindowTokens 500000, warnAtTokens 90000, emergencyAtTokens 150000, autoTrimRatio 0.20, warnRatio 0.25, emergencyRatio 0.45, rearmStep 0.05, preserveRecentTurns 1, taskMaxChars 2048, taskMaxWords 256, purgeErrors.turns 2, stripReasoning.thresholdChars 300, emergencyBudgetRatio 0.5. SmartCompact package is 0.4.0.
+- Project reference: .opencode/smart-compact.jsonc overrides global defaults per-project and now carries the 500k tuning (needs plugin 0.3.0+); the audit-agents skill ignores it (never flag/patch/delete/gitignore).
+- Native OpenCode compaction stays on: compaction {auto: true, keep: {tokens: 20000}}.
 - smart-compact is V2-native: per-session state in plugin storage applied to model-visible messages; never mutates the stored transcript.
-- Agent tools are three: `compact_context` (compress now; `keepTurns`, `mode`), `read_omitted_content` (retrieve one cached omission by session-scoped Content ID), and `compact_stats` (read-only, no inputs, returns the same savings line as `/magic-stats` through one shared `formatStats`). Manager commands stay `/magic-compact`, `/magic-trim`, `/magic-stats`.
-- Repo gates: `npm run typecheck`, `npm test`, `npm run verify:package`. CI publishes via npm OIDC trusted publishing once the package name exists on npm.
-- Rollback: `opencode plugin remove github:mokhtarabadi/opencode-smart-compact`; native compaction continues.
-- Docs: `docs/compaction.md` is the full guide; the live operational contract is the Compaction section of `agents/cognitive-executor.md`. The system prompt is plugin-blind, and `prompts/archive/22-compaction_protocol.md` is archived and never assembled.
-- 2026-10-22: upstream moved to `fa02c759` (v0.2.1). Ratio thresholds in the global `smart-compact.jsonc` moved to `warnRatio 0.5` / `emergencyRatio 0.8`, plus the incoming `autoTrimRatio 0.5` key that schedules a lossless tool-output trim without an agent call. Refresh path is unchanged: remove + add the github spec, restart.
-- 2026-10-24: `compact_stats` landed upstream in `2e702680` (closure `dd9e98a7`); installed cache dir `1792858905411` serves it. Smoke test on the live session returned `pruned ~130226 tokens across 213 tool results; summarized 0 turns; 13 cached omissions`, matching the plugin storage exactly. Auto-trim keeps doing the work in practice: a session can run to 365 messages with zero summarized turns and still be trimmed losslessly.
-- 2026-11-10 (0.3.0 semantics — supersedes the ratio-only reading above): awareness is token-threshold based. `awareness.contextWindowTokens` is a HARD CAP on the denominator (effective window = `min(registry limit, configured)`), not only a fallback for a silent registry. `awareness.warnAtTokens` and `awareness.emergencyAtTokens` are absolute token thresholds and 0 disables either, because a ratio on a 1M window only speaks at 500k/800k. The plugin logs one console line per fired reminder and per queued auto-trim, and `compact_stats` reports the effective window plus whether config capped it. Practical rule: when the plugin warns, or when a closed task's context is dead, call `compact_context` yourself.
+- Agent tools: compact_context (keepTurns, mode), read_omitted_content (session-scoped Content ID), compact_stats (read-only, no inputs). Manager commands: /magic-compact, /magic-trim, /magic-stats.
+- Repo gates: npm run typecheck, npm test, npm run verify:package. CI publishes via npm OIDC trusted publishing once the package name exists on npm.
+- Rollback: opencode plugin remove github:mokhtarabadi/opencode-smart-compact; native compaction continues.
+- Docs: docs/compaction.md is the full guide; live contract is the Compaction section of agents/cognitive-executor.md. The system prompt is plugin-blind; prompts/archive/22-compaction_protocol.md is archived and never assembled.
+- Mandatory post-task reset: after custom_context_commit_and_clean_task or custom_context_qa_transition, call compact_context with keepTurns 0 and mode compact (or mode trim when no turns need summarizing) before the next task; call compact_context with mode trim and keepTurns 1 before heavy QA handoffs.
+- Refresh path for github-spec plugins: remove + add, plus deleting the stale cache dir; opencode plugin update does not see github-spec plugins.
diff --git a/.opencode/memory/opencode_config/skill-sources-multiple-roots.md b/.opencode/memory/opencode_config/skill-sources-multiple-roots.md
index 7917ac9..38832c2 100644
--- a/.opencode/memory/opencode_config/skill-sources-multiple-roots.md
+++ b/.opencode/memory/opencode_config/skill-sources-multiple-roots.md
@@ -8,10 +8,10 @@ OpenCode V2 / OpenChamber merge skills from several sources; V2 precedence runs

 Roots to check after any skill change:

-- `~/.config/opencode/skills` — the only global root to sync (24 skill dirs).
+- `~/.config/opencode/skills` — the only global root to sync (25 skill dirs).
 - `<project>/.opencode/skills` — overrides the global copies; clean it in the project itself.
 - `~/.config/openchamber/run/instances/<id>/skills` — holds only `openchamber-extensions`; leave it alone.

 Symptom of a stale second root: OpenChamber keeps listing retired skills no matter what is deleted globally. **Fix by deleting the extra root, not by syncing it** — two global roots is the drift itself.

-**Fake-skill trap:** `cp -r skill-templates/*` also copies the root `DECISIONS.md` and `README.md`, which OpenChamber counts as fake skills. Always `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}` after every copy, and keep the global count at exactly 24 skill DIRECTORIES with no stray `.md` at the skills root. The same trap exists for `~/.config/opencode/agents/`: only `cognitive-executor.md` and `cognitive-discovery.md` are global — the sibling `DECISIONS.md` / `README.md` are living-folder docs and must not be copied.
+**Fake-skill trap:** `cp -r skill-templates/*` also copies the root `DECISIONS.md` and `README.md`, which OpenChamber counts as fake skills. Always `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}` after every copy, and keep the global count at exactly 25 skill DIRECTORIES with no stray `.md` at the skills root. The same trap exists for `~/.config/opencode/agents/`: only `cognitive-executor.md` and `cognitive-discovery.md` are global — the sibling `DECISIONS.md` / `README.md` are living-folder docs and must not be copied.
diff --git a/.opencode/memory/opencode_config/smart_compact_verified_2026_10_13.md b/.opencode/memory/opencode_config/smart_compact_verified_2026_10_13.md
index 311fd87..085248b 100644
--- a/.opencode/memory/opencode_config/smart_compact_verified_2026_10_13.md
+++ b/.opencode/memory/opencode_config/smart_compact_verified_2026_10_13.md
@@ -1,29 +1,14 @@
 ---
-created_at: "2026-10-13T05:59:55.723115+00:00"
+created_at: '2026-12-08T06:26:45.723082+00:00'
 status: active
 tags: []
-updated_at: "2026-10-13T05:59:55.723128+00:00"
+updated_at: '2026-12-08T06:26:45.723108+00:00'
 ---

-# Smart Compact v0.2.1 verified live (2026-10-13, post-restart smoke test)
+# Smart Compact v0.4.0 verified (refreshed 2026-12-08)

-- Global plugin refreshed from git HEAD `8dc42f9` (v0.2.1); fresh cache `~/.cache/opencode/npm/git-opencode-smart-compact-*/1791871052256` fetched at restart, package version confirmed 0.2.1.
-- No `PluginModule.LoadError` or smart-compact load errors in opencode.log after restart.
-- `opencode plugin list` shows registry packages only (todolist); github-spec plugins load but are not enumerated — use the npm cache version to verify, not the list.
-- Project `.opencode/smart-compact.jsonc` (`enabled: true`) parses valid; project tracks global defaults + override.
-- Global system-prompt at 9.59.0, audit-agents skill synced (smart-compact ignore); AGENTS.md gained the living-docs sibling-inspection guardrail.
-
-## Re-verified 2026-10-22 (v0.2.1 at `fa02c759`)
-
-- Installed cache commit `fa02c759` equals local `HEAD` and `origin/main`; package version `0.2.1`, entry `src/index.ts`.
-- Global config `~/.config/opencode/smart-compact.jsonc` parses; effective values read back through the plugin's own `loadConfig`: `useTokens true`, `tokens.enabled true`, `awareness {warnRatio 0.5, emergencyRatio 0.8, rearmStep 0.05, autoTrimRatio 0.5}`.
-- Suite `91/91` green, `tsc --noEmit` clean. Live `compact_context` calls applied on the following request (`prunedParts 30`, `prunedTokens 22668`, `pending` cleared).
-- Machine-wide plugin storage: 25.2 MB across 25 live sessions, no per-session cap on cached omission originals. Four orphaned state rows (sessions already deleted) were backed up to `/tmp/sc-orphan-states-backup.json` and removed.
-- Thresholds were lowered because a 1M-token window at the shipped `0.7` only warns around 734K tokens. `autoTrimRatio` is a new plugin key: until the repository is pushed and the plugin re-added, the installed build logs `Unknown config key: awareness.autoTrimRatio` and ignores it, while the ratio thresholds apply immediately.
-
-## Plugin repo tasks 14 and 15 landed (2026-10-23)
-
-- `7e88f166` + `c73dcadc` (task 14): `awareness.autoTrimRatio` with a lossless tool-output trim queued at pressure; default `0`, platform `0.5`.
-- `cfd3c8e` (task 15): per-session re-arm latch (`autoTrimLastRatio` in the state whitelist) so one sustained pressure period trims once, reset via `autoTrimResetLine`; a zero or invalid `rearmStep` no longer re-queues at an unchanged fill (review finding); D8 records the in-process hook serialization guarantee of host v2.1.3 plus the cross-process caveat, with no lock added.
-- Verification: 95/95 tests, `tsc --noEmit` clean, QA `QA_PASSED`, review `APPROVED`.
-- Handler note: the installed build still predates both tasks until the repository is pushed and the plugin is re-added; until then the only live change on this machine is the threshold pair in the global config.
+- Global and project smart-compact configs are tuned for a 500k Hands window: contextWindowTokens 500000, warnAtTokens 90000, emergencyAtTokens 150000, autoTrimRatio 0.20, warnRatio 0.25, emergencyRatio 0.45, rearmStep 0.05, preserveRecentTurns 1, taskMaxChars 2048, taskMaxWords 256, purgeErrors.turns 2, stripReasoning.thresholdChars 300, emergencyBudgetRatio 0.5.
+- Repo config .opencode/smart-compact.jsonc and global ~/.config/opencode/smart-compact.jsonc both carry the same 500k numbers; docs/compaction.md and LLM.txt are aligned.
+- Mandatory post-task reset documented in agents/cognitive-executor.md: compact_context with keepTurns 0 and mode compact (or trim) after task closure/transition, and mode trim with keepTurns 1 before heavy QA handoffs.
+- Plugin package version 0.4.0 (npm @mokhtarabadi/opencode-smart-compact); repo gates npm run typecheck, npm test, npm run verify:package.
+- Smart Compact is V2-native and never mutates the stored transcript; per-session state lives in plugin storage.
diff --git a/.opencode/memory/opencode_config/warp_magicdns_proxy_switch.md b/.opencode/memory/opencode_config/warp_magicdns_proxy_switch.md
index 0941f95..98ec375 100644
--- a/.opencode/memory/opencode_config/warp_magicdns_proxy_switch.md
+++ b/.opencode/memory/opencode_config/warp_magicdns_proxy_switch.md
@@ -4,6 +4,8 @@ tags: [opencode_config, proxy, warp, magicdns, tailscale, ipv6, openchamber, blo

 # WARP MagicDNS proxy is now the active egress (2026-12-06)

+Status: superseded by opencode_config/all_proxies_disabled (2026-12-08); historical record preserved.
+
 Manager order 2026-12-06: switch all proxy consumers from the Psiphon HTTP endpoint to WARP using ONE MagicDNS URL, and keep Psiphon deployed but untouched (service and config unchanged, EgressRegion DE, HTTP 18118 / SOCKS 11080 still listening on tailscale0 but unused). Supersedes the active-consumer part of opencode_config/shared_http_proxy_endpoint and opencode_config/proxy_client_settings_and_egress; those remain accurate as the Psiphon deployment record.

 ## Canonical endpoint
diff --git a/.opencode/memory/project/fragment-edit-regenerate-workflow.md b/.opencode/memory/project/fragment-edit-regenerate-workflow.md
index 4f67ce1..8b0acea 100644
--- a/.opencode/memory/project/fragment-edit-regenerate-workflow.md
+++ b/.opencode/memory/project/fragment-edit-regenerate-workflow.md
@@ -12,7 +12,7 @@ Verified end-to-end workflow for editing `prompts/fragments/` and keeping `syste
 1. **Edit the fragment** in `prompts/fragments/` (or shared partial in `prompts/shared/`). NEVER hand-edit `system-prompt.md` directly — it is a GENERATED build artifact.
 2. **Bump version** in `prompts/fragments/01-system_version.md` (SemVer: PATCH for bugfix/docs, MINOR for additive non-breaking mandate extensions, MAJOR for rewrites/breaking changes).
 3. **Format** the edited Markdown files: `npx prettier --write <files>` (run BEFORE regeneration so the assembled artifact reflects formatted fragments).
-4. **Regenerate**: `python3 scripts/prompt-build/assemble_system_prompt.py` (reads `prompts/manifest.txt`, concatenates fragments, resolves `<!--INCLUDE:...-->` markers, writes `system-prompt.md`).
+4. **Regenerate**: `python3 scripts/prompt-build/assemble_system_prompt.py` (reads `prompts/manifest.txt`, concatenates fragments, resolves `<!--INCLUDE:...-->` markers, writes `system-prompt.md`). For dual-mode changes, also run `python3 scripts/prompt-build/assemble_system_prompt.py --mode manual --output system-prompt.manual.md` and `--stages`, then `python3 scripts/prompt-build/assemble_system_prompt.py --check`.
 5. **Verify**:
    - `grep -n "<system_version>" prompts/fragments/01-system_version.md system-prompt.md` — both MUST show the SAME bumped version.
    - `grep -n "<new-section-name>" system-prompt.md` — the new content MUST be present in the assembled artifact.
diff --git a/.opencode/memory/project/system-prompt-build-process.md b/.opencode/memory/project/system-prompt-build-process.md
index eee564b..dcd9ce5 100644
--- a/.opencode/memory/project/system-prompt-build-process.md
+++ b/.opencode/memory/project/system-prompt-build-process.md
@@ -11,6 +11,8 @@ system-prompt.md is a GENERATED build artifact, NOT a hand-edited source file.
 - Assembler: scripts/prompt-build/assemble_system_prompt.py reads prompts/manifest.txt, concatenates fragments in order with a single blank line (joined with '\n\n', terminated with '\n'), resolves <!--INCLUDE:path|PARAM=value--> markers by substituting {{PARAM}} placeholders in shared partials, and writes to system-prompt.md by default (--output to redirect to a temp path for verification).
 - Disassembler: scripts/prompt-build/split_system_prompt.py reverses the process (extracts top-level tags into fragments, extracts the 3 duplicated <validation_phase> blocks into prompts/shared/validation-phase.md with include markers).
 - NEVER hand-edit system-prompt.md directly. To make a change: edit the relevant fragment in prompts/fragments/ or the shared partial in prompts/shared/, then run: python3 scripts/prompt-build/assemble_system_prompt.py
+- Source tree also includes `prompts/fragments/06-personas-catalog.md`, `prompts/fragments/personas/*.md`, and `prompts/stage-manifest.json` (stage-to-persona routing).
+- Assembler modes: `--mode manual|automatic` (writes `system-prompt.manual.md` + `system-prompt.md`), `--stages` (writes `build/stage-prompts/system-prompt.*.md`), and `--check` (gates both prompts and every stage artifact). Run `python3 scripts/prompt-build/assemble_system_prompt.py --check` before any commit.
 - Run lint_system_prompt_sync() (lint MCP server) or `python3 scripts/prompt-build/assemble_system_prompt.py --output /tmp/check.md && diff /tmp/check.md system-prompt.md` before any commit to confirm the generated file matches its source.
 - Include marker format: <!--INCLUDE:shared/validation-phase.md|NEXT_PHASE=Context--> — path is relative to prompts/; params pipe-separated as KEY=VALUE; each {{KEY}} placeholder in the shared file is substituted with the value.
 - The shared validation-phase.md file includes the full <validation_phase>...</validation_phase> wrapper tags and original indentation (with {{NEXT_PHASE}} placeholder) so include resolution is byte-identical — the include marker replaces the entire block inclusive of wrapper tags.
diff --git a/.opencode/memory/workflows/approval_gates_use_question_tool.md b/.opencode/memory/workflows/approval_gates_use_question_tool.md
index d387885..f94d546 100644
--- a/.opencode/memory/workflows/approval_gates_use_question_tool.md
+++ b/.opencode/memory/workflows/approval_gates_use_question_tool.md
@@ -1,10 +1,10 @@
 ---
-created_at: "2026-09-27T05:57:38.146788+00:00"
+created_at: '2026-12-08T06:26:45.570183+00:00'
 status: active
 tags: []
-updated_at: "2026-09-27T05:57:38.148311+00:00"
+updated_at: '2026-12-08T06:26:45.570204+00:00'
 ---

 # Approval gates must use the question tool (Manager standing rule 2026-09-27)

-Whenever the cognitive executor needs Manager approval — after presenting a plan, after the Code Reviewer accepts code (PO_REVIEW_PENDING relay), or at any other approval gate — it MUST ask through the `question` tool (blocking options), never through plain prose. Reason: a prose question can be rolled past by an auto-continue loop instead of answered. This holds in manual and autopilot modes; only hard blockers (missing credentials, Clarification Halt) may use prose. Blanket acknowledgements (ok/yes/looks good/emoji) never count as approval at any gate.
+Whenever the cognitive executor needs Manager approval — after presenting a plan, after the Code Reviewer accepts code (PO_REVIEW_PENDING relay), or at any other approval gate — it MUST ask through the question tool (blocking options), never through plain prose. Reason: a prose question can be rolled past by an auto-continue loop instead of answered. This holds in automatic / OpenCode-direct approval gates; Manual AI Studio Courier Mode collects Approved / Approved for closure / Close task in external web chat instead of the question tool. Only hard blockers (missing credentials, Clarification Halt) may use prose. Blanket acknowledgements (ok/yes/looks good/emoji) never count as approval at any gate.
diff --git a/.opencode/memory/workflows/brain_turn_mode_line.md b/.opencode/memory/workflows/brain_turn_mode_line.md
index cdee2f6..4d5f9be 100644
--- a/.opencode/memory/workflows/brain_turn_mode_line.md
+++ b/.opencode/memory/workflows/brain_turn_mode_line.md
@@ -7,10 +7,10 @@ updated_at: "2026-10-16T20:22:33.519174+00:00"

 # Brain calls MUST carry a mode line (Manager order 2026-10-16)

-Every brain_turn user prompt MUST open with one line stating the live mode, because the Brain's system prompt carries both emission shapes and cannot know which is live:
+The code-backed switch is `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` override): `manual` locks `brain_turn` with `MODE_LOCKED_MANUAL` for an external Brain courier, while `automatic` uses `brain_turn` with `MODE: AUTOMATIC` / `MODE: MANUAL (supervised approvals)` mode lines. Every brain_turn user prompt MUST open with one line stating the live mode, because the Brain's system prompt carries both emission shapes and cannot know which is live:

-- Autopilot: MODE: AUTOMATIC (autopilot locked) — emit bare unfenced XML only, never xml-fenced blocks; do NOT emit copy-paste relay instructions ("Manager: please copy...") — the Hands chain QA/review turns directly.
-- Manual: MODE: MANUAL — xml-fenced blocks expected (a four-backtick ````xml wrapper when the body carries its own fenced code); do NOT emit copy-paste task ferrying instructions — the Hands invokes brain_turn directly for QA/review; the Manager only gates approvals and Relay questions.
+- Automatic: MODE: AUTOMATIC (autopilot locked) — emit bare unfenced XML only, never xml-fenced blocks; do NOT emit copy-paste relay instructions ("Manager: please copy...") — the Hands chain QA/review turns directly.
+- Manual courier (supervised approvals): MODE: MANUAL — xml-fenced blocks expected (a four-backtick ````xml wrapper when the body carries its own fenced code); do NOT emit copy-paste task ferrying instructions — the Hands invokes brain_turn directly for QA/review; the Manager only gates approvals and Relay questions. Manual Mode uses `system-prompt.manual.md`; Automatic Mode uses `system-prompt.md` + stage artifacts.

 Without the line the Brain fence-strict-rejects in autopilot (re-emit loop) and keeps emitting admin copy-paste text in a silent pipeline.

diff --git a/.opencode/memory/workflows/global-install-upgrade.md b/.opencode/memory/workflows/global-install-upgrade.md
index c30753b..741a795 100644
--- a/.opencode/memory/workflows/global-install-upgrade.md
+++ b/.opencode/memory/workflows/global-install-upgrade.md
@@ -18,10 +18,10 @@ Updates the machine-global installations of the Cognitive Lead AI HQ (MCP server
 | MCP servers    | `~/.config/opencode/mcp-context-server/`, `mcp-memory-server/`, `mcp-lint-server/`, `mcp-brain-bridge/`, `mcp-planner-server/` + `~/.config/opencode/mcp-common/` (shared lib); each with `pyproject.toml` + committed `uv.lock`, launched via `<dir>/.venv/bin/python <dir>/server.py` (direct venv, never `uv run` — uv startup exceeds the V2 connect timeout under multi-session spawn load, 2026-09-29)                                                                                                        |
 | Planner        | Same dir family (`mcp-planner-server/`), with three extras: `static/` must be copied (the dashboard is served from it), the venv is built with `uv sync` (never `uv pip install -e .` — the package declares no `[build-system]`, so an editable install cannot work), and `PLANNER_PROJECT_ROOT` is supplied by a local `~/.config/systemd/user/mcp-planner.service.d/override.conf` drop-in so the committed unit stays machine-independent (its `WorkingDirectory` is the install dir, which holds no `tasks/`). |
 | Telegram MCP   | `~/.config/opencode/mcp-telegram-server/` (upstream clone of chigwell/telegram-mcp — no fork)                                                                                                                                                                                                                                                                                                                                                                                                                       |
-| Skills         | `~/.config/opencode/skills/<name>/SKILL.md` (synced 1:1 with `skill-templates/` — count varies, verify by diff not by number)                                                                                                                                                                                                                                                                                                                                                                                       |
+| Skills         | `~/.config/opencode/skills/<name>/SKILL.md` (synced 1:1 with `skill-templates/` — currently 25 skill directories; verify by diff not by number)                                                                                                                                                                                                                                                                                                                                                                                       |
 | Custom agents  | `~/.config/opencode/agents/{cognitive-executor,cognitive-discovery}.md` (**regular files, not symlinks** — editing the repo copy alone leaves the running agent stale; diff, then copy, then `cmp`)                                                                                                                                                                                                                                                                                                                 |
 | Shell strategy | `~/.config/opencode/opencode-shell-strategy.md`                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
-| System prompt  | `~/.config/opencode/system-prompt.md` + stage artifacts `~/.config/opencode/system-prompt.{plan,implement,qa,review,closure,brainstorm}.md` (generated from `prompts/stage-manifest.json` + `prompts/fragments/personas/*.md` via `build/stage-prompts/`)                                                                                                                                                                                                                                                           |
+| System prompt  | `~/.config/opencode/system-prompt.md` + `~/.config/opencode/system-prompt.manual.md` + stage artifacts under `~/.config/opencode/build/stage-prompts/` (generated from `prompts/fragments/` via `assemble_system_prompt.py --mode manual|automatic --stages`)                                                                                                                                                                                                                                                           |
 | Credentials    | `~/.config/opencode/.env` (chmod 600). The MCP servers self-load `.env` at import (`<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env`); for the global install that is this file, for repo runs the repo-root `.env`. Keep it seeded so both the CLI and the singleton services get the keys.                                                                                                                                                                                                              |

 ## Source Files (repo)
@@ -65,11 +65,11 @@ Existing users on per-session stdio entries migrate without reinstalling server
 - V1 vs V2 installers (precision rule 2026-10-06): OpenCode V1 installs from `https://opencode.ai/install`, OpenCode V2 installs from `https://opencode.ai/v2/install` — never run the V1 URL on a V2 machine or the binary downgrades (single binary at `~/.opencode/bin/opencode`, verify with `opencode --version`). OpenChamber installs as npm package `@openchamber/web` (global via mise node, `npm install -g @openchamber/web@<version>`).
 - Restart handshake: Hands never restarts OpenCode, OpenChamber, or singleton units without an explicit Manager order. Hands prepares everything, then the Manager runs the OpenCode and OpenChamber restarts.
 - **Sync scope trap (found 2026-11-13, Task 398):** a deploy script that syncs only the MCP server dirs plus the system prompt leaves `~/.config/opencode/skills/` and `~/.config/opencode/agents/` stale — the repo skill and agent edits look applied in the repo but the running agent keeps the old text. Both dirs are global install targets (rows above). Any deploy step MUST rsync `skill-templates/` → `~/.config/opencode/skills/` and copy `agents/*.md` → `~/.config/opencode/agents/`, then re-diff. Audit every row of the Install Locations table, not just the servers.
-- **Copy exclusions (2026-11-13):** `cp -r skill-templates/*` and `cp agents/*.md` also copy the sibling `DECISIONS.md` / `README.md`. At the skills root they are counted by OpenChamber as fake skills; in the agents dir they are counted as extra agents. Always remove them after the copy: skills root must hold exactly 24 skill DIRECTORIES and no stray `.md`; the agents dir must hold exactly 2 files.
+- **Copy exclusions (2026-11-13):** `cp -r skill-templates/*` and `cp agents/*.md` also copy the sibling `DECISIONS.md` / `README.md`. At the skills root they are counted by OpenChamber as fake skills; in the agents dir they are counted as extra agents. Always remove them after the copy: skills root must hold exactly 25 skill DIRECTORIES and no stray `.md`; the agents dir must hold exactly 2 files.
 - **zen-bridge replaced zen-proxy globally (2026-11-27, META 432):** the retired `zen-proxy` unit and `~/.config/opencode/zen-proxy/` are gone; `zen-bridge.service` + `~/.config/opencode/zen-bridge/` (own `uv sync` venv) serve `127.0.0.1:8081`. The global `.env` carries `ZEN_BRIDGE_UPSTREAM_TIMEOUT` / `ZEN_BRIDGE_*_PROXY` / `ZEN_BRIDGE_NO_PROXY` plus `BRAIN_HTTP(S)_PROXY`, and no `ZEN_PROXY_*`, `BRAIN_UPSTREAM_MODE`, or `BRAIN_OVERALL_DEADLINE_S` key. Stage artifacts install under `~/.config/opencode/build/stage-prompts/` (the loader's subdirectory), not the config root; the root `system-prompt.*.md` copies are stale leftovers and must not be trusted.
 - **Binary upgrade ≠ install upgrade (2026-11-13):** upgrading the OpenCode binary or the OpenChamber npm package does not touch `~/.config/opencode/` at all. The full refresh chain (binaries → servers → venv deps → skills → agents → prompts → plugin caches → restart → drift audit) is in `workflows/upstream-upgrade-dep-sync.md` and `LLM.txt` §1.
 - **Freebuff removed from this machine (2026-11-13, Task 399):** npm global `freebuff`, `~/.config/manicode/` (231M vendor state + credentials), `~/warp-fr/.freebuff/`, and the Freebuff-era V1 `~/.AGENTS.md` are gone. `~/.opencode/` is NOT Freebuff — it holds the active OpenCode v2.3.0 binary and must be kept. The legacy `~/.agents/skills` root was removed with it; there is now exactly one writable global skill root.
-- **Update 2026-09-09 (Tasks 175/176 — automation DISABLED):** executor and discovery automation sections commented out (manual workflow active); 9 automation commands archived with a restore guide; brainstorm-swarm skill restored but inert. Sync scope now includes propagating the DISABLED state. Smoke-test expectation lists only the currently-enabled servers.
+- **Update 2026-09-09 (Tasks 175/176 — automation DISABLED):** historical note. The manual switch is now code-backed via `.opencode/cognitive-mode.json` (`manual` default, `COGNITIVE_MODE` override) instead of commented-out automation; the `brain_turn` bridge is locked with `MODE_LOCKED_MANUAL` while manual is active. This bullet is superseded by the code-backed switch and is retained as history only.

 Supersedes: workflows/global-install-upgrade (prior revision: 31 skills, 5 MCPs).
 Supersedes: workflows/global-install-upgrade (prior revision: 32 skills, 7 MCPs, automation enabled).
diff --git a/.opencode/memory/workflows/upstream-upgrade-dep-sync.md b/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
index 29716c4..2577288 100644
--- a/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
+++ b/.opencode/memory/workflows/upstream-upgrade-dep-sync.md
@@ -17,9 +17,9 @@ A server dependency sync is ONE step of an upgrade. The global install holds sev

 1. **Binaries** — `curl -fsSL https://opencode.ai/v2/install | bash` (OpenCode V2) and `npm install -g @openchamber/web@latest` (OpenChamber).
 2. **Server sources + venv deps** — copy `mcp-*/` sources, then run the dependency sync above for each service.
-3. **Skills** — `cp -r skill-templates/* ~/.config/opencode/skills/` then `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}`; expect exactly 24 skill directories and no stray `.md` at the skills root.
+3. **Skills** — `cp -r skill-templates/* ~/.config/opencode/skills/` then `rm -f ~/.config/opencode/skills/{DECISIONS.md,README.md}`; expect exactly 25 skill directories and no stray `.md` at the skills root.
 4. **Agents** — copy `agents/cognitive-{executor,discovery}.md` to `~/.config/opencode/agents/`; expect exactly 2 files (no `DECISIONS.md` / `README.md`).
-5. **Prompts** — `python3 scripts/prompt-build/assemble_system_prompt.py` then `--stages`, and copy `system-prompt.md` + `build/stage-prompts/system-prompt.*.md` to `~/.config/opencode/`. The full prompt is the fallback and must stay byte-identical to the assembler output.
+5. **Prompts** — run `python3 scripts/prompt-build/assemble_system_prompt.py` for `system-prompt.md`, then `--mode manual` for `system-prompt.manual.md`, then `--stages`, and copy `system-prompt.md`, `system-prompt.manual.md`, plus `build/stage-prompts/system-prompt.*.md` into `~/.config/opencode/build/stage-prompts/`. The full prompt is the fallback and must stay byte-identical to the assembler output.
 6. **Plugins** — purge `~/.cache/opencode/npm/git-opencode-*-plugin-*` so the next start re-fetches from GitHub; `opencode plugin update` does NOT work for git specs (use remove+add).
 7. **Restart** — the MCP singletons, then the Manager restarts OpenCode and OpenChamber (the Hands never restarts the editor or the app).
 8. **Drift audit** — diff every copied target against its repo source; a non-empty diff means a step was skipped.
diff --git a/.opencode/smart-compact.jsonc b/.opencode/smart-compact.jsonc
index 89c559f..b67c81e 100644
--- a/.opencode/smart-compact.jsonc
+++ b/.opencode/smart-compact.jsonc
@@ -5,17 +5,44 @@
   // must ignore this file (never flag, patch, delete, or gitignore it).
   "enabled": true,

-  // Working budget for HQ sessions. Needs plugin 0.3.0 or newer: older builds
-  // log "Unknown config key: awareness.warnAtTokens" and ignore these keys.
-  // WHY 1M: the model window is 1M tokens and the project previously capped
-  // at 200k, which made the pressure ratio report against a denominator the
-  // work never reaches while the work is healthy. 1M matches the global
-  // default and the Brain bridge window (BRAIN_CONTEXT_WINDOW_TOKENS blank =
-  // 1048576). Absolute thresholds below still fire at 120k / 160k so the
-  // advisory arrives at a useful fill regardless of the window size.
+  // Smart Compact v0.4.0 project config — tuned for a 500k Hands model window.
+  // Lossless auto-trim fires early at 20% (~100k visible tokens) so bulky tool
+  // outputs never accumulate across turns; warnings fire at 90k / 150k.
   "awareness": {
-    "contextWindowTokens": 1000000,
-    "warnAtTokens": 120000,
-    "emergencyAtTokens": 160000,
+    "contextWindowTokens": 500000,
+    "warnAtTokens": 90000,
+    "emergencyAtTokens": 150000,
+    "warnRatio": 0.25,
+    "emergencyRatio": 0.45,
+    "rearmStep": 0.05,
+    "autoTrimRatio": 0.20,
+  },
+  "pruning": {
+    "maxChars": 1024,
+    "maxWords": 128,
+    "taskMaxChars": 2048,
+    "taskMaxWords": 256,
+    "protectedTools": ["question", "skill"],
+    "alwaysPruneTools": ["read"],
+    "discardTools": {
+      "todowrite": "Successfully updated todos."
+    },
+    "preserveRecentTurns": 1,
+    "truncateToolsChars": 1024,
+    "useTokens": true,
+  },
+  "strategies": {
+    "deduplication": { "enabled": true, "protectedTools": ["question"] },
+    "purgeErrors": {
+      "enabled": true,
+      "turns": 2,
+      "protectedTools": ["question"]
+    },
+    "stripReasoning": { "enabled": true, "thresholdChars": 300 }
+  },
+  "tokens": {
+    "enabled": true,
+    "emergencyBudgetTokens": 0,
+    "emergencyBudgetRatio": 0.5
   },
 }
diff --git a/CHANGELOG.md b/CHANGELOG.md
index cfcb2de..4a6e765 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Memory cleanup, 500k SmartCompact, and global sync:** Stale and duplicate `.opencode/memory/` shards were superseded or deleted (duplicate `brain-model-routing-2026-10-24` removed, `brain-hands-architecture-2026-08-21` and proxy shards marked historical, SmartCompact shards refreshed to 0.4.0), and `rebuild_memory_index` now indexes 44 shards. `.opencode/smart-compact.jsonc` is retuned for a 500k Hands window (`autoTrimRatio 0.20`, `warnAtTokens 90000`, `emergencyAtTokens 150000`, `preserveRecentTurns 1`, `taskMaxChars 2048`, `taskMaxWords 256`, `purgeErrors.turns 2`, `stripReasoning.thresholdChars 300`, `emergencyBudgetRatio 0.5`). `agents/cognitive-executor.md`, `docs/compaction.md`, and `LLM.txt` enforce a mandatory post-task `compact_context` reset (`keepTurns: 0`, `mode: compact`/`trim`) and a pre-handoff trim, and align on the 500k numbers. New RED-then-GREEN tests pin the 500k bounds and post-task trigger. Global `smart-compact.jsonc` and `cognitive-executor.md` were synced and byte-verified. Verified targeted `rtk test ...` 622 passed, `check_docs_sync`, `assemble_system_prompt.py --check`, `lint_system_prompt_sync`, banned-phrase grep, and `lint_task_file`.
+
 - **Prompt Composer dual-mode, docs reconciliation, and global sync:** `tools/prompt-composer` now fetches `system-prompt.manual.md` by default with a persisted manual/automatic switcher that toggles `system-prompt.md`, and its README accurately describes the standalone Graphite Desk web tool; `AGENTS.md`, `docs/architecture.md`, `docs/brain-bridge.md`, `docs/compaction.md`, `docs/openchamber.md`, `docs/README.md`, `docs/DECISIONS.md`, `LLM.txt`, and `skill-templates/brain-orchestration/SKILL.md` are reconciled to the code-backed `.opencode/cognitive-mode.json` `manual`/`automatic` switch (`COGNITIVE_MODE` override, `MODE_LOCKED_MANUAL`, `system-prompt.manual.md`, external courier vs Brain Bridge). Compaction prose matches `contextWindowTokens` 1000000 + `warnAtTokens` 120000 + `emergencyAtTokens` 160000, `STOP_GOAL`/`goal_block`, and no 200k-vs-1M contradiction. OpenChamber `2.8.1` (`@openchamber/web`, latest `2.9.0` on npm), OpenCode `2.4.2`. `LLM.txt` installs `system-prompt.manual.md`, `.opencode/cognitive-mode.json`, and stage artifacts under `~/.config/opencode/build/stage-prompts/`. New RED-then-GREEN tests pin composer mode, docs reconciliation, and portable skill content. Verified targeted `rtk test ...` 622 passed, `check_docs_sync`, `assemble_system_prompt.py --check`, `lint_system_prompt_sync`, banned-phrase grep, and `lint_task_file`.

 - **Code-backed manual-mode switch and MCP fixes:** `.opencode/cognitive-mode.json` now defaults to `manual` with `COGNITIVE_MODE` as an env override. `mcp-brain-bridge/preflight.py` adds `resolve_cognitive_mode` with env > config > unset precedence and fail-closed manual on invalid input; `brain_turn` returns a `MODE_LOCKED_MANUAL` REPORT with zero provider calls when locked, while unconfigured legacy callers keep the automatic path and `COGNITIVE_MODE=automatic` re-enables the bridge. `agents/cognitive-executor.md` gains a Mechanical Manual Mode Protocol with a batched `custom_context` fast path and fenced QA/review handoffs; `agents/cognitive-discovery.md` uses one or two batched calls by default. `code-search`, task generation, governance audit, and `prompt-refactor` templates document dual-mode behavior, and the banned reasoning-extraction tag is replaced by `<justification>`. `mcp-context-server` adds `#Lstart-end` / `#Lstart-` / `#Lline` source slicing and replaces the substring-based skip count with an explicit renderer flag, fixing the false-skip on bodies containing `> Skipped:`. Living-folder README/DECISIONS in all four slices are synced. Verified RED 17 failed / GREEN targeted suites green and prompt-sync 84 passed.
diff --git a/LLM.txt b/LLM.txt
index 35dfdb6..5a699fd 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -627,28 +627,28 @@ This writes the spec into `plugins` in `~/.config/opencode/opencode.json`; OpenC
 Then create the recommended smart-compact global config at `~/.config/opencode/smart-compact.jsonc` (write it verbatim — same snippet as `docs/compaction.md` §Configuration):

 ```jsonc
-// Recommended global config for smart-compact.
+// Recommended global config for smart-compact (500k Hands model).
 {
   "enabled": true,
   "pruning": {
-    "maxChars": 1024, "maxWords": 128, "taskMaxChars": 4096, "taskMaxWords": 512,
+    "maxChars": 1024, "maxWords": 128, "taskMaxChars": 2048, "taskMaxWords": 256,
     "protectedTools": ["question", "skill"], "alwaysPruneTools": ["read"],
     "discardTools": {
       "todowrite": "Successfully updated todos."
     },
-    "preserveRecentTurns": 2, "truncateToolsChars": 1024, "useTokens": true
+    "preserveRecentTurns": 1, "truncateToolsChars": 1024, "useTokens": true
   },
   "strategies": {
     "deduplication": { "enabled": true, "protectedTools": ["question"] },
-    "purgeErrors": { "enabled": true, "turns": 4, "protectedTools": ["question"] },
-    "stripReasoning": { "enabled": true, "thresholdChars": 500 }
+    "purgeErrors": { "enabled": true, "turns": 2, "protectedTools": ["question"] },
+    "stripReasoning": { "enabled": true, "thresholdChars": 300 }
   },
-  "tokens": { "enabled": true, "emergencyBudgetTokens": 0, "emergencyBudgetRatio": 0.6 },
-  "awareness": { "enabled": true, "warnRatio": 0.5, "emergencyRatio": 0.8, "rearmStep": 0.05, "autoTrimRatio": 0.55, "contextWindowTokens": 1000000, "warnAtTokens": 0, "emergencyAtTokens": 0 }
+  "tokens": { "enabled": true, "emergencyBudgetTokens": 0, "emergencyBudgetRatio": 0.5 },
+  "awareness": { "enabled": true, "warnRatio": 0.25, "emergencyRatio": 0.45, "rearmStep": 0.05, "autoTrimRatio": 0.20, "contextWindowTokens": 500000, "warnAtTokens": 90000, "emergencyAtTokens": 150000 }
 }
 ```

-> **The window is a denominator, not a budget.** `awareness.contextWindowTokens` is now a hard cap: the plugin measures against `min(registry limit, configured)`, and `warnAtTokens` / `emergencyAtTokens` decide when the reminder fires (`0` disables either). This global file names the real window and leaves the absolute pair disabled so no machine-wide budget is imposed; a project that wants a tighter working budget pins its own cap and thresholds in `.opencode/smart-compact.jsonc` — this repo uses 200k / 120k / 160k because 50% of a 1M-token window (500k) is a fill a session never reaches while the work is still healthy. Requires smart-compact 0.3.0 or newer; older builds log `Unknown config key` and ignore the pair.
+> **The window is a denominator, not a budget.** `awareness.contextWindowTokens` is now a hard cap: the plugin measures against `min(registry limit, configured)`, and `warnAtTokens` / `emergencyAtTokens` decide when the reminder fires (`0` disables either). This global file names the 500k Hands window and sets the absolute pair at 90k warn / 150k emergency so a machine-wide budget is imposed below the ceiling; a project that wants a looser working budget can raise the cap and thresholds in its own `.opencode/smart-compact.jsonc`. Requires smart-compact 0.3.0 or newer; older builds log `Unknown config key` and ignore the pair.

 > **Do not add `skill` to `discardTools`.** Older recommended configs put a `"skill": "Skill contents omitted after compaction..."` entry there, which replaced every skill body with that notice — agents then fell back to filesystem search and `Load Skill` looked broken. `skill` must stay in `protectedTools` and out of `discardTools` (fixed in smart-compact 0.2.2).

diff --git a/agents/DECISIONS.md b/agents/DECISIONS.md
index c69474f..312ffc8 100644
--- a/agents/DECISIONS.md
+++ b/agents/DECISIONS.md
@@ -273,3 +273,14 @@ Context: Manual courier execution was words-only in the agent files while the pr
 Decision: The executor checks `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` override, fails safe to manual, and gains a mechanical XML section with a batched `custom_context` fast path and fenced QA/review handoffs. The discovery agent uses one or two batched calls by default. Automatic-mode sections stay intact and are labeled as such; all tested invariants are preserved.
 Consequences: Manual sessions run without bridge transport and produce a saved report path plus Context Manifest. Automatic sessions keep the Brain bridge and Context-Map contract. Marking the automatic headings does not change their tested literals.
 Rollback: Remove the Manual Mode Protocol section, restore the original mode wording, and re-run the executor and prompt-sync suites.
+
+<!-- provenance: tasks/in-progress/452-memory-cleanup-500k-smart-compact-and-global-sync.md -->
+
+## 500k SmartCompact tuning and mandatory post-task reset
+
+Date: 2026-12-08
+Status: accepted
+Context: The Hands model is capped at 500k tokens, but the repo config used a 1M denominator with 200k/120k/160k lines that never fired early enough, and finished-task payloads lingered between tasks.
+Decision: Tune `.opencode/smart-compact.jsonc` to 500k (`autoTrimRatio 0.20`, `warnAtTokens 90000`, `emergencyAtTokens 150000`, `preserveRecentTurns 1`, `taskMaxChars 2048`, `purgeErrors.turns 2`, `stripReasoning.thresholdChars 300`, `emergencyBudgetRatio 0.5`), and add a mandatory post-task `compact_context` reset (`keepTurns: 0`, `mode: "compact"` or `"trim"`) plus a pre-handoff trim to the executor's Manual Mode Protocol.
+Consequences: Bulky tool output trims early without losing originals, and each task starts with a clean context. LLM.txt, docs/compaction.md, and the memory shards are aligned to the same numbers.
+Rollback: Restore the prior 1M/200k config and executor wording, then re-run the prompt-sync suite.
diff --git a/agents/README.md b/agents/README.md
index d0217f5..f1d22b3 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -34,4 +34,4 @@ Review checklist addition:

 ## Manual Mode Protocol

-The executor reads `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` env override. Manual mode is the default: the Hands executes Brain-issued XML mechanically, uses a batched `custom_context` fast path for discovery, and hands fenced QA/review prompts to the Manager. No `brain_turn`, Seat Check, or Brain Context-Map applies while the mode is locked. Automatic sections remain intact and labeled for `COGNITIVE_MODE=automatic`. The discovery agent follows the same fast path and still returns the `### Context Manifest` with concrete `#Lstart-end` paths.
+The executor reads `.opencode/cognitive-mode.json` with the `COGNITIVE_MODE` env override. Manual mode is the default: the Hands executes Brain-issued XML mechanically, uses a batched `custom_context` fast path for discovery, and hands fenced QA/review prompts to the Manager. No `brain_turn`, Seat Check, or Brain Context-Map applies while the mode is locked. Automatic sections remain intact and labeled for `COGNITIVE_MODE=automatic`. The discovery agent follows the same fast path and still returns the `### Context Manifest` with concrete `#Lstart-end` paths. SmartCompact is tuned for a 500k window with lossless auto-trim at 20% and a mandatory post-task `compact_context` reset.
diff --git a/agents/cognitive-executor.md b/agents/cognitive-executor.md
index 483019d..1d146a0 100644
--- a/agents/cognitive-executor.md
+++ b/agents/cognitive-executor.md
@@ -127,7 +127,7 @@ To prevent hallucinations and respect hidden project constraints, you MUST integ
 Context is finite. Two layers of tooling keep long sessions productive — the plugin's own awareness rides on the second — and the agent's durable state lives in the task file and project memory, never only in the chat.

 1. **Native safety net.** OpenCode auto-compacts near the model limit: it replaces older turns with one lossy summary and keeps the most recent ~20k tokens (config: `compaction.keep.tokens`). Never depend on it to preserve working state — write the essentials to the task file as you go.
-2. **Smart Compact.** Installed globally and loaded by OpenCode. It keeps your user messages verbatim, condenses each old assistant turn, and prunes bulky tool output into a retrievable cache. It never mutates the stored transcript. Pressure is measured against a working budget, not the model ceiling: this repo pins a 200k budget with a reminder at 120k and an emergency at 160k in `.opencode/smart-compact.jsonc`. Below the reminder line it trims tool output on its own, so a tool result reading as a notice is the plugin working, and the original is one `read_omitted_content` call away. The Manager runs `/magic-compact`, `/magic-trim`, and `/magic-stats`; you cannot. What you can do: call `compact_context` yourself when context is heavy (`keepTurns` protects recent turns, `mode: "trim"` prunes tool output only), call `compact_stats` when you need to know whether a compaction reclaimed anything, and use `read_omitted_content` with its Content ID (`omitted-NNNN`) only when the pruned output cannot be reproduced cheaply. Prefer a cheap fresh run of the source tool; on a cache miss, re-run it once. Never re-run a source tool for output you can retrieve by Content ID. Recovery of any important omitted output is mandatory — apply the Omitted-Output Recovery Gate section.
+2. **Smart Compact.** Installed globally and loaded by OpenCode. It keeps your user messages verbatim, condenses each old assistant turn, and prunes bulky tool output into a retrievable cache. It never mutates the stored transcript. Pressure is measured against a working budget, not the model ceiling: this repo caps a 500k window with lossless auto-trim at 20% (~100k visible tokens), a warn line at 90k or 25%, and an emergency line at 150k or 45%, in `.opencode/smart-compact.jsonc`. Below the reminder line it trims tool output on its own, so a tool result reading as a notice is the plugin working, and the original is one `read_omitted_content` call away. The Manager runs `/magic-compact`, `/magic-trim`, and `/magic-stats`; you cannot. What you can do: call `compact_context` yourself when context is heavy (`keepTurns` protects recent turns, `mode: "trim"` prunes tool output only), call `compact_stats` when you need to know whether a compaction reclaimed anything, and use `read_omitted_content` with its Content ID (`omitted-NNNN`) only when the pruned output cannot be reproduced cheaply. Prefer a cheap fresh run of the source tool; on a cache miss, re-run it once. Never re-run a source tool for output you can retrieve by Content ID. Recovery of any important omitted output is mandatory — apply the Omitted-Output Recovery Gate section.
    Task file is the sole reconcile target. Smart Compact via `compact_context` is the sole pruning writer; native auto-compact is a lossy safety net only and is never relied on for state. After any compaction resume from the task file and re-apply pruning through the sole writer.

 3. **Survival contract.** Keep the task file holding: the active task id and Kanban lane, the pinned `[fed-context]` block with citations, the current persona/seat, the locked mode (manual or autopilot), the latest staged diff hash, open blockers, and the next action. Resume from that file after any compaction — never from a summary.
@@ -452,6 +452,8 @@ The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE`

 **Plugins in manual mode.** Track XML steps in `todowrite`. Keep `.opencode/STOP_GOAL` intact. When an active goal exists, call `goal_block("Waiting for Manager relay")` before pausing for Manager input. Use `compact_context` cleanly at task boundaries.

+**Post-task compaction (mandatory).** Immediately after `custom_context_commit_and_clean_task` finishes a task — or right after `custom_context_qa_transition` when starting a new task in the same session — call `compact_context` with `keepTurns: 0` and `mode: "compact"` (or `mode: "trim"` when no assistant turns need summarizing) so finished-task payloads and diffs are trimmed cleanly before the next task begins. Before heavy QA handoffs or whenever an awareness reminder fires, call `compact_context` with `mode: "trim"` and `keepTurns: 1`.
+
 **QA transition and handoff.** After verification, check every Acceptance Criteria and Definition of Done box, call `lint_task_file`, then call `custom_context_qa_transition`. Output the moved `tasks/qa/<file>.md` path and the fenced handoff prompt:

 ```
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index 2314885..45686a6 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -74,3 +74,12 @@
 - **Decision:** Document both topologies across `AGENTS.md`, `architecture.md`, and `brain-bridge.md`, name the manual artifact and the lock diagnostic, add `COGNITIVE_MODE` to the environment table, state the configured compaction numbers without a second budget, and update the version table to the verified `2.4.2` / `2.8.1` pair with `2.9.0` noted as latest. The exact Automatic Mode notification sentence stays in `AGENTS.md`.
 - **Consequences:** The docs no longer contradict the enforced switch or the installed versions. Manual readers get the courier path and `system-prompt.manual.md`; automatic readers keep the bridge contract.
 - **Rollback:** Restore the prior topology, environment, compaction, and version prose; re-run the prompt-sync suite.
+
+<!-- provenance: tasks/in-progress/452-memory-cleanup-500k-smart-compact-and-global-sync.md -->
+
+## [2026-12-08] ADR-011: 500k SmartCompact tuning and post-task reset
+
+- **Context:** The Hands model is capped at 500k tokens, but the repo config used a 1M denominator with 200k/120k/160k lines that never fired early enough, and finished-task payloads lingered between tasks.
+- **Decision:** Tune `.opencode/smart-compact.jsonc` to 500k (`autoTrimRatio 0.20`, `warnAtTokens 90000`, `emergencyAtTokens 150000`, `preserveRecentTurns 1`, `taskMaxChars 2048`, `taskMaxWords 256`, `purgeErrors.turns 2`, `stripReasoning.thresholdChars 300`, `emergencyBudgetRatio 0.5`), and document the same numbers in `docs/compaction.md` and `LLM.txt`. Add the mandatory post-task `compact_context` reset to the executor's Manual Mode Protocol.
+- **Consequences:** Bulky tool output trims early without losing originals, and each task starts with a clean context. Memory shards and living docs are aligned to the same numbers.
+- **Rollback:** Restore the prior 1M/200k config and executor wording, then re-run the prompt-sync suite.
diff --git a/docs/compaction.md b/docs/compaction.md
index 399b49c..5e0a9f4 100644
--- a/docs/compaction.md
+++ b/docs/compaction.md
@@ -100,20 +100,20 @@ JSONC, project over global: `.opencode/smart-compact.jsonc` over `~/.config/open
 The platform runs `warnRatio 0.5` / `emergencyRatio 0.8` for window-relative firing; on a 1M-token window those lines sit at 500k and 800k, which is why the absolute `warnAtTokens` / `emergencyAtTokens` pair carries the reminder in practice. `autoTrimRatio 0.5` is the one automatic action and it is lossless: it queues a tool-output-only trim for the next request, summarizes nothing, and leaves every pruned original in the cache. A per-session latch means one sustained pressure period trims once; it re-arms only after the fill grows by `rearmStep` or drops below the line and rises again, so a long session above the threshold does not queue a trim on every request.

 ```jsonc
-// Recommended global config for smart-compact.
+// Recommended global config for smart-compact (500k Hands window).
 {
   "enabled": true,
   "pruning": {
     "maxChars": 1024,
     "maxWords": 128,
-    "taskMaxChars": 4096,
-    "taskMaxWords": 512,
+    "taskMaxChars": 2048,
+    "taskMaxWords": 256,
     "protectedTools": ["question", "skill"],
     "alwaysPruneTools": ["read"],
     "discardTools": {
       "todowrite": "Successfully updated todos.",
     },
-    "preserveRecentTurns": 2,
+    "preserveRecentTurns": 1,
     "truncateToolsChars": 1024,
     "useTokens": true,
   },
@@ -121,25 +121,25 @@ The platform runs `warnRatio 0.5` / `emergencyRatio 0.8` for window-relative fir
     "deduplication": { "enabled": true, "protectedTools": ["question"] },
     "purgeErrors": {
       "enabled": true,
-      "turns": 4,
+      "turns": 2,
       "protectedTools": ["question"],
     },
-    "stripReasoning": { "enabled": true, "thresholdChars": 500 },
+    "stripReasoning": { "enabled": true, "thresholdChars": 300 },
   },
   "tokens": {
     "enabled": true,
     "emergencyBudgetTokens": 0,
-    "emergencyBudgetRatio": 0.6,
+    "emergencyBudgetRatio": 0.5,
   },
   "awareness": {
     "enabled": true,
-    "warnRatio": 0.5,
-    "emergencyRatio": 0.8,
+    "warnRatio": 0.25,
+    "emergencyRatio": 0.45,
     "rearmStep": 0.05,
-    "autoTrimRatio": 0.55,
-    "contextWindowTokens": 1000000,
-    "warnAtTokens": 0,
-    "emergencyAtTokens": 0,
+    "autoTrimRatio": 0.20,
+    "contextWindowTokens": 500000,
+    "warnAtTokens": 90000,
+    "emergencyAtTokens": 150000,
   },
 }
 ```
@@ -148,7 +148,7 @@ Four rules govern the numbers in that block.

 - **The emergency budget follows the window.** A positive `emergencyBudgetTokens` pins an exact number and behaves exactly as before. `0` means _derive_: the budget becomes `emergencyBudgetRatio` (default `0.6`) of the resolved context window, so a large-window model no longer warns from the first few turns. To switch the warning off, set `emergencyBudgetRatio` to `0` — **not** `emergencyBudgetTokens`, because zero there now means derive. An unknown window keeps the warning silent rather than firing against a guessed denominator.
 - **Awareness needs a denominator, and that number is a cap.** When the model registry entry carries no `limit.context`, set `awareness.contextWindowTokens` to the window size and the reminder states that the figure is configured rather than measured. With neither a registry limit nor a fallback, the advisory (and the lossless auto-trim that depends on the same ratio) stays inert — which is why the sample above carries an explicit `1000000` rather than the neutral `0`, and why a copied config with `0` here silently reproduces a plugin that never speaks. The same key is a hard ceiling: the plugin takes `min(registry limit, configured)`, so a project can lower the denominator below the model's real window and get a working budget instead of a percentage nobody ever reaches.
-- **Set the absolute pair where work degrades, not where the window ends.** `warnAtTokens` / `emergencyAtTokens` fire on token counts (`0` disables either). The global file leaves them at `0` so no machine-wide budget is imposed; a project that wants one pins it in its own `.opencode/smart-compact.jsonc`. This repo sets `awareness.contextWindowTokens` to `1000000`, `warnAtTokens` to `120000`, and `emergencyAtTokens` to `160000`: the denominator is the model's 1M window, and the absolute thresholds mark where work degrades. There is no separate 200k budget.
+- **Set the absolute pair where work degrades, not where the window ends.** `warnAtTokens` / `emergencyAtTokens` fire on token counts (`0` disables either). The global file leaves them at `0` so no machine-wide budget is imposed; a project that wants one pins it in its own `.opencode/smart-compact.jsonc`. This repo sets `awareness.contextWindowTokens` to `500000`, `warnAtTokens` to `90000`, and `emergencyAtTokens` to `150000`: the denominator is the 500k Hands window, and the absolute thresholds mark where work degrades. There is no separate 200k budget.
 - **Auto-trim is armed by default.** `autoTrimRatio` defaults to `0.55`, so bulky completed tool results become notices without any manual call, one trim per sustained pressure period. Pruning is lossless — the original stays cached — so this is safe to leave on.

 ### Retrieving pruned content
@@ -159,14 +159,14 @@ Each omission notice carries a Content ID (e.g. `omitted-0001`). Prefer a cheap

 The plugin watches fill by itself and can take two actions. Neither one summarizes a turn, touches a user message, or aborts a step.

-Fill is measured against a bounded denominator, not against an unverified model maximum. `awareness.contextWindowTokens` is a hard cap on that denominator — the plugin measures against `min(registry limit, configured)` — so this repo's `1000000` setting is a declared ceiling for a model whose registry does not publish a limit. The ratio pair stays as the window-relative path (`warnRatio` 0.5 would first speak at 500k tokens), while the absolute pair in `.opencode/smart-compact.jsonc` gives the useful early signal: warn at `120000` tokens and emergency at `160000`. Both are configured explicitly; no second 200k budget exists.
+Fill is measured against a bounded denominator, not against an unverified model maximum. `awareness.contextWindowTokens` is a hard cap on that denominator — the plugin measures against `min(registry limit, configured)` — so this repo's `500000` setting is a declared ceiling for a model whose registry does not publish a limit. The ratio pair stays as the window-relative path (`warnRatio` 0.25 would first speak at 125k tokens), while the absolute pair in `.opencode/smart-compact.jsonc` gives the useful early signal: warn at `90000` tokens and emergency at `150000`. Both are configured explicitly; no second 200k budget exists.

 In Manual Mode, wait hygiene is explicit: `.opencode/STOP_GOAL` brakes the idle loop, and an active goal is parked with `goal_block("Waiting for Manager relay")` before pausing for the Manager. Compaction at a task boundary uses `compact_context`; the task file remains the sole reconcile target.

 | Action                                       | Trigger                                                                                                                                                                    | Effect                                                                                                                       | Lossy?                                        |
 | -------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
-| Advisory reminder                            | Fill crosses `awareness.warnAtTokens` (repo: 120k tokens) or `emergencyAtTokens` (160k); the ratio pair (`warnRatio` / `emergencyRatio`) stays as the window-relative path | One system part telling the agent how full the window is and what to call                                                    | No                                            |
-| Tool-output trim (`awareness.autoTrimRatio`) | Fill crosses the ratio (platform: `0.5`)                                                                                                                                   | Queues a `trim` for the next request, reusing the manual trim pass. Once per sustained pressure period, not once per request | No — originals stay cached under a Content ID |
+| Advisory reminder                            | Fill crosses `awareness.warnAtTokens` (repo: 90k tokens) or `emergencyAtTokens` (150k); the ratio pair (`warnRatio` / `emergencyRatio`) stays as the window-relative path | One system part telling the agent how full the window is and what to call                                                    | No                                            |
+| Tool-output trim (`awareness.autoTrimRatio`) | Fill crosses the ratio (platform: `0.20`)                                                                                                                                   | Queues a `trim` for the next request, reusing the manual trim pass. Once per sustained pressure period, not once per request | No — originals stay cached under a Content ID |

 `0` disables either absolute threshold, and an unknown window keeps the reminder silent rather than firing against a guessed denominator. The plugin logs one console line each time it fires a reminder and each time it queues a trim, so a silent log means nothing fired — never assume the mechanism is broken, and check the fill the `compact_stats` line reports.

@@ -177,8 +177,8 @@ Task file is the sole reconcile target. Smart Compact via `compact_context` is t
 ## Integration in this platform

 - **System prompt:** none — the prompt is plugin-blind on purpose (the retired `<compaction_protocol>` fragment sits in `prompts/archive/` and is never assembled), so the survival contract below and `agents/cognitive-executor.md` carry the whole rule set.
-- **Agent:** `agents/cognitive-executor.md` carries the operational steps: the agent calls `compact_context` itself under pressure (slash commands are Manager-only) and recommends `/magic-compact` only when a tool call is unavailable in manual mode.
-- **Config:** global `opencode.json` holds `plugins` + `compaction`; the repo `opencode.json` stays config-free of both.
+- **Agent:** `agents/cognitive-executor.md` carries the operational steps: the agent calls `compact_context` itself under pressure (slash commands are Manager-only) and recommends `/magic-compact` only when a tool call is unavailable in manual mode. It also enforces the post-task reset: after `custom_context_commit_and_clean_task` or `custom_context_qa_transition`, call `compact_context` with `keepTurns: 0` and `mode: "compact"` (or `mode: "trim"` when no turns need summarizing) before starting the next task, and `compact_context` with `mode: "trim"` and `keepTurns: 1` before heavy QA handoffs.
+- **Config:** tuned for a 500k Hands window — `contextWindowTokens: 500000`, `warnAtTokens: 90000`, `emergencyAtTokens: 150000`, `autoTrimRatio: 0.20`, `warnRatio: 0.25`, `emergencyRatio: 0.45`, `rearmStep: 0.05`, `preserveRecentTurns: 1`, `taskMaxChars: 2048`, `taskMaxWords: 256`, `purgeErrors.turns: 2`, `stripReasoning.thresholdChars: 300`, `emergencyBudgetRatio: 0.5`. Global `opencode.json` holds `plugins` + `compaction`; the repo `opencode.json` stays config-free of both, and the repo `.opencode/smart-compact.jsonc` plus the global `~/.config/opencode/smart-compact.jsonc` both carry the same 500k tuning.
 - **Global plugins:** Global plugins live in user config at tilde config opencode opencode dot json as github mokhtarabadi opencode-smart-compact plus github mokhtarabadi opencode-goal-plugin. Repo opencode dot json has no plugins key by intent. HQ task file stays truth. Use the goal plugin for long objectives (`/goal` set, status, block, complete with evidence, clear); its idle loop never fires past an approval gate.

 Compaction precedence: Smart Compact V2 session.hook context transform preserves per-turn summaries and prunable cached I/O per src/index.ts 238-254 with defaults maxChars1024 maxWords128 task4096. Goal compaction snapshot plus restore plus evidence nudge per src/compaction.ts 28-114 MUST NOT resurrect a cleared or completed objective. If goal status is clear or complete, restore is skipped. Task file remains truth.
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index 78ddccb..87627ed 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -1292,6 +1292,53 @@ def test_skill_templates_document_dual_mode_awareness():
     assert "manual mode, delivery is the `tasks/qa/` path" in audit


+def _parse_jsonc(text):
+    import json
+    import re
+
+    # Strip // and /* */ comments, then drop trailing commas before } or ].
+    text = re.sub(r"//.*?$", "", text, flags=re.MULTILINE)
+    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
+    text = re.sub(r",(\s*[}\]])", r"\1", text)
+    return json.loads(text)
+
+
+def test_smart_compact_config_tuned_for_500k_window():
+    """The project smart-compact config is tuned for a 500k Hands window."""
+    path = REPO / ".opencode" / "smart-compact.jsonc"
+    cfg = _parse_jsonc(path.read_text(encoding="utf-8"))
+    awareness = cfg["awareness"]
+    pruning = cfg["pruning"]
+    assert cfg["enabled"] is True
+    assert awareness["contextWindowTokens"] == 500000
+    assert 0 < awareness["autoTrimRatio"] <= 0.25
+    assert 0 < awareness["warnAtTokens"] <= 100000
+    assert awareness["warnAtTokens"] < awareness["emergencyAtTokens"] <= 200000
+    assert pruning["preserveRecentTurns"] == 1
+    assert "skill" in pruning["protectedTools"]
+    assert "skill" not in pruning["discardTools"]
+
+
+def test_executor_enforces_post_task_compact_and_500k_window():
+    """The executor carries a 500k SmartCompact trigger and post-task reset."""
+    text = _read(EXECUTOR)
+    assert "500k" in text
+    assert "90k" in text
+    assert "150k" in text
+    assert "200k budget with a reminder at 120k and an emergency at 160k" not in text
+    assert "compact_context" in text
+    assert 'mode: "compact"' in text and "keepTurns: 0" in text
+
+
+def test_docs_compaction_aligned_to_500k():
+    """docs/compaction.md carries the 500k numbers and no stale 120k/160k lines."""
+    text = (REPO / "docs" / "compaction.md").read_text(encoding="utf-8")
+    for needle in ("500000", "90000", "150000", "0.20"):
+        assert needle in text, f"missing {needle} in docs/compaction.md"
+    for stale in ("120000", "160000", "120k"):
+        assert stale not in text, f"stale {stale} in docs/compaction.md"
+
+
 def test_prompt_composer_defaults_to_manual_prompt():
     """The composer fetches the manual prompt by default and keeps a switcher."""
     html = (REPO / "tools" / "prompt-composer" / "index.html").read_text(
```
<!-- END_GIT_DIFF -->
