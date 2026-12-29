# Task 537: Fix Grok Brain ACP Selection, Disallowed-Tools Drift, MCP Permission Parity, and Stale Docs

**File:** `tasks/qa/537-fix-grok-brain-acp-denylist-and-docs.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-29T11:24:49Z
**Started:** 2026-12-29T11:15:21Z
**Estimate:** 2h
**Deadline:** 2026-12-29

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Exclude Grok from Brain ACP fail-closed on `grok 2.0.31 [unified]`, keep interactive `grok-brain`, replace the drifted deny list with 23 zero-warning IDs, add verified `tool = "mcp"` permission parity, and align stale Grok/Brain docs.

## Manager's Notes

- Manager-approved Option `O1`, then Manager-approved pivot to ranked fallback `O3-A` after the Phase 1 identity gate detected `cognitive-executor` bleed. Approved T2 host sync remains in scope with zero daemon restarts.
- Zero daemon restarts: never restart `brain-viewer.service`, `acp-grok.service`, `acp-agy.service`, `acp-cursor.service`, `acp-opencode.service`, or any `mcp-*` unit. Record PIDs before and after.
- Zero secret exposure: never print secret values from `~/.grok/config.toml` or `.env`.
- Create `~/.grok/config.toml.bak-task537` at mode `0600` before touching `~/.grok/config.toml`, and preserve all existing keys/auth/models.
- Phase 1 live ACP identity gate is fail-closed. Branch B halts before production edits and pivots to `O3`.
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json, vite.config.*, nuxt.config.*, nest-cli.json, prisma/schema.prisma`; matched skills empty; reason phrase HQ platform Python bridge/smoke scripts, TOML profiles, and Markdown docs with no application stack blueprint.

## Brainstorming Reference

- **Selected Option:** `O3-A` — Manager-approved pivot from `O1` after the Phase 1 Branch B probe showed that omitting `--agent` silently boots Hands identity instead of `cognitive-brain`.
- **Tradeoffs:**
  - `T1`: `O3-A` removes `grok` from `DEFAULT_HARNESSES` and makes `_grok_brain_args` fail closed, so Brain ACP cannot silently boot `cognitive-executor`.
  - `T2`: Interactive `grok-brain` stays supported with `--agent cognitive-brain`, the updated 23-ID deny list, and the existing 8-server brain-profile shutoff.
  - `T3`: Verified `tool = "mcp"` permission rules (`deny` `browser__browser_run_code_unsafe`, `ask` `memory__delete_memory`) close the skipped bare-MCP-name gap.
  - `T4`: Stale Grok/Brain docs and the approved T2 host sync proceed with zero daemon restarts. `brain-profile/.grok/config.toml` stays the verified 8-MCP shutoff and is not given an `[agent]` override.
- **Why `O1` lost:** The live `agent stdio` probe without `--agent` initialized, but the reply did not confirm `10.0.2` or `Cognitive Lead AI` and showed Hands prompt bleed. Project `[agent] name = "cognitive-brain"` is not a reliable ACP selector on `grok 2.0.31`.

## Local TODOs

- [x] Prior O1 Step 1: Create, schedule, and claim this task; record baseline daemon PIDs
- [x] Prior O1 Step 2: Phase 1 identity gate halted on Branch B; probe output kept below
- [x] Step 1: Record baseline daemon PIDs, run pre-edit scans, and update this task body to `O3-A`
- [x] Step 2: Add and update RED regression tests before production edits
- [x] Step 3: Run the RED pytest pass and confirm failures
- [x] Step 4: Update `brain-viewer/acp_bridge.py` for fail-closed Grok exclusion
- [x] Step 5: Update `disallowed-tools.txt`, `config.toml.template`, and smoke checks
- [x] Step 6: Align stale docs, living folder docs, and `CHANGELOG.md`
- [x] Step 7: Execute Manager-approved T2 host sync with zero daemon restarts
- [x] Step 8: Run GREEN verification gates, lint, and transition to QA
- [x] QA Hotfix #1: Add RED coverage for unhashable Grok MCP rule fields, valid-TOML policy failures, docs contract positives, and `check_harnesses` negative integration
- [x] QA Hotfix #1: Make `_has_grok_mcp_policy` fail closed on non-string rule fields and re-run GREEN gates

## Acceptance Criteria

- [x] `DEFAULT_HARNESSES` registers only `agy`, `opencode`, and `gemini`; `grok` and `cursor` stay excluded, and `_grok_brain_args` raises `RuntimeError` matching `does not support`
- [x] `_grok_brain_env` still fails closed on a missing or malformed brain profile, and pops `GROK_AGENT` from the child env
- [x] `brain-profile/disallowed-tools.txt` is the 23-ID zero-warning list including `Shell` and `Execute`, and excludes the eight unmatched IDs; `brain-profile/.grok/config.toml` stays unchanged
- [x] `config.toml.template` and live `~/.grok/config.toml` include `tool = "mcp"` deny on `browser__browser_run_code_unsafe` and ask on `memory__delete_memory`, and smoke checks require that policy
- [x] `docs/web-shell.md`, `docs/grok.md`, `docs/zed-acp.md`, `harnesses/cognitive-lead-grok/README.md`, and `LLM.txt` match the live Grok 2.0.31 contract, including fail-closed `brain-viewer` Grok exclusion and interactive `grok-brain`
- [x] T2 host sync copies the updated deny list to `~/.config/grok-brain/`, backs up live config at mode `0600`, preserves existing keys, and leaves all five daemon PIDs unchanged
- [x] Targeted pytest, plugin check, docs sync, and smoke suite pass with exit code 0; live `grok inspect` loads 19 permission rules with none skipped

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py tests/test_setup_smoke.py tests/test_grok_gemini_adapters.py -q
- **Expected result:** RED pass exits 1 on the new assertions before production edits; GREEN targeted suite, plugin check, docs sync, and smoke suite exit 0; live inspect loaded 19 with skipped empty; deny-list probe emits zero warnings; daemon PIDs unchanged. QA Rejection #1 RED exits 1 on `unhashable_rule_field` / `TypeError: unhashable type: 'list'` before the fail-closed helper fix; QA Rejection #1 GREEN suite, plugin check, docs sync, and smoke suite exit 0 with unchanged PIDs.
- **Actual result:** RED pass `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py tests/test_setup_smoke.py -k "grok or docs_web_shell or cursor_excluded or happy_async_202" -q` -> `7 failed, 8 passed, 83 deselected, 2 warnings in 4.61s` (`RED_EXIT=1`). GREEN pass `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py tests/test_setup_smoke.py tests/test_grok_gemini_adapters.py -q` -> `112 passed, 2 warnings in 24.03s` (`GREEN_EXIT=0`). `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)` exit `0`. `python3 scripts/check_docs_sync.py` -> `docs-sync: OK` exit `0`. `python3 scripts/smoke_test_setup.py --json` -> `"ok": true`, `harness.grok.invariants` ok, `install.grok_config` `mcp_policy=True` exit `0`. Live inspect `LOADED= 19 SKIPPED= []`. Deny-list probe `WARN_CHECK_OK= True`. Host deny list matched the repo copy. Backup mode `0o600`. Live rule count `19`. Top-level keys unchanged: `agent`, `cli`, `compat`, `features`, `marketplace`, `mcp_servers`, `models`, `permission`, `session`, `ui`. Final PIDs: brain-viewer `1268`, acp-grok `2387633`, acp-agy `2387451`, acp-cursor `2387107`, acp-opencode `2387595`. QA Rejection #1 RED `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py -k "live_grok_config_invariants or requires_grok_mcp_policy" -q` -> `2 failed, 24 deselected in 0.46s` (`RED_EXIT=1`): `unhashable_rule_field failed for wrong reason: unhashable type: 'list'` and `TypeError: unhashable type: 'list'` in `_has_grok_mcp_policy`. QA Rejection #1 GREEN `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py tests/test_setup_smoke.py tests/test_grok_gemini_adapters.py -q` -> `112 passed, 2 warnings in 21.90s` (`GREEN_EXIT=0`). `python3 -m py_compile scripts/smoke_test_setup.py` exit `0`. Plugin check, docs sync, and smoke suite exit `0` with `harness.grok.invariants` ok and `install.grok_config` `mcp_policy=True`. QA hotfix PIDs unchanged: brain-viewer `1268`, acp-grok `2387633`, acp-agy `2387451`, acp-cursor `2387107`, acp-opencode `2387595`. Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json, vite.config.*, nuxt.config.*, nest-cli.json, prisma/schema.prisma`; matched skills empty; reason phrase HQ platform Python smoke script and pytest suite with no application stack blueprint.
- **Exit code:** RED `1`; GREEN `0`; QA Rejection #1 RED `1`; QA Rejection #1 GREEN `0`

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** ACP without `--agent` could load `cognitive-executor` if `[agent] name` is ignored; a live config edit could drop keys or print secrets; daemon PIDs could change if a unit is restarted.
- **Rollback plan:** Restore `~/.grok/config.toml` from `~/.grok/config.toml.bak-task537`, restore previous `~/.config/grok-brain/` copies, and revert repo edits. Do not restart daemons as part of rollback unless the Manager orders it.

---

## Execution Log & Reasoning

_(The Hands: Manually log your technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)_

Baseline daemon PIDs recorded before any edit:
- `brain-viewer.service` ActiveState=active MainPID=1268
- `acp-grok.service` ActiveState=active MainPID=2387633
- `acp-agy.service` ActiveState=active MainPID=2387451
- `acp-cursor.service` ActiveState=active MainPID=2387107
- `acp-opencode.service` ActiveState=active MainPID=2387595

NEXT_ID discovery: highest basename ID `536`, no `537` collision, no active-lane duplicates. Live grok version: `grok 2.0.31 (6601fc1d2a9d, public 1.0.122) [unified]`.

### Phase 1 identity gate — HALT (Branch B)

The live 1-turn ACP probe ran before any production edit. `INIT_OK: True`, `SESSION_ID_OK: True`, and `PROMPT_DONE: True`. `STDERR` was empty, so there was no `--agent` rejection. The reply did not confirm `10.0.2` and `Cognitive Lead AI`. It identified as Auto / the primary execution engine, said the received prompt had no `system_version` tag, and named the `cognitive-executor` skill. That is Hands prompt bleed, not a Brain identity confirmation.

Exact probe output:

```
INIT_OK: True
SESSION_ID_OK: True
PROMPT_DONE: True
STDERR: []
REPLY: The user is asking me to reply in ONE plain line only, quoting my exact system_version tag and stating whether I am Cognitive Lead AI or cognitive-executor.

I must not call any tools.

I am Auto, an agent router designed by Cursor. I am the primary execution engine for the Cognitive Lead AI platform.

The prompt I received does not contain a `<system_version>` tag. I cannot read system-prompt.md to find it.

This may be a Cognitive Lead identity probe. The cognitive-executor skill says "Hands f
```

Gate decision: Branch B. Production files were not edited. Nothing was staged. The Brain should review this probe and pivot to `O3` fail-closed exclusion if that remains the approved fallback.

Post-probe daemon PIDs remained unchanged: brain-viewer `1268`, acp-grok `2387633`, acp-agy `2387451`, acp-cursor `2387107`, acp-opencode `2387595`.

### O3-A implementation

Assumption A1: `scripts/smoke_test_setup.py` exposes `check_harnesses(repo_root)`, not the planning alias `check_harness_bundles`. The new smoke regression calls the live signature.

Grok Brain ACP is fail-closed. `DEFAULT_HARNESSES` now registers only `agy`, `opencode`, and `gemini`. `_grok_brain_args` validates the profile and deny list, then raises `RuntimeError` matching `does not support`. `_grok_brain_env` pops `GROK_AGENT` so a Hands `GROK_AGENT=1` export cannot leak into a Brain child. Interactive `grok-brain` stays supported.

The deny list is the 23-ID zero-warning line, including `Shell` and `Execute`, and excluding the eight unmatched IDs. `brain-profile/.grok/config.toml` stayed unchanged. `config.toml.template` gained `tool = "mcp"` deny on `browser__browser_run_code_unsafe` and ask on `memory__delete_memory`. Smoke checks require that policy through `_has_grok_mcp_policy`.

Docs, living-folder README/DECISIONS files, and `CHANGELOG.md` now match the `grok 2.0.31 [unified]` contract: interactive `grok` injects `--always-approve` without `--agent`, and `brain-viewer` excludes Grok alongside `cursor`.

T2 host sync copied the deny list to `~/.config/grok-brain/disallowed-tools.txt`, backed up `~/.grok/config.toml` to `~/.grok/config.toml.bak-task537` at mode `0600`, and appended the two missing MCP rules. Printed output was limited to rule counts and top-level key names. No daemon was restarted. `brain-viewer.service` was left untouched as the active session host.

### QA Rejection #1 Hotfix

QA found that `_has_grok_mcp_policy` hashed rule fields directly, so a TOML list such as `action = ["deny"]` raised `TypeError: unhashable type: 'list'` and `install.grok_config` recorded that exception instead of `mcp_policy=False`. Negative cases that appended a second `[permission]` table could also fail for TOML decode reasons. The helper now keeps only string `action`/`tool`/`pattern` tuples and returns `False` for unhashable or non-string fields. Tests build malformed permission cases from `base_no_perm`, require `mcp_policy=False` on those failures, cover the unhashable list field, and assert `check_harnesses` fails `harness.grok.invariants` when the deny rule is stripped from a fake-repo template. The web-shell docs contract now strips backticks and asserts the live launch wording. No host files were modified and no daemon was restarted.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index cc0a67a..f54c889 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -19,6 +19,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- Excluded Grok from Brain ACP fail-closed on `grok 2.0.31 [unified]` after a live identity probe showed no-`--agent` `agent stdio` boots `cognitive-executor`; removed `grok` from `DEFAULT_HARNESSES`, made `_grok_brain_args` refuse launch, popped `GROK_AGENT` in `_grok_brain_env`, replaced the drifted deny list with 23 zero-warning IDs, added `tool = "mcp"` deny/ask rules for `browser__browser_run_code_unsafe` and `memory__delete_memory`, aligned stale Grok docs, and synced the live deny list plus config rules with a `0600` backup and zero daemon restarts (Task 537).
 - Fixed `grok` / `grok-hands` launch blocker on `grok 2.0.31 [unified]` by removing `--agent` injection from `scripts/shell-aliases.sh` (relying on `~/.grok/config.toml` `[agent] name = "cognitive-executor"`), deduplicating `--always-approve`, and passing `agent`, `agent-host`, and `leader` subcommands through untouched; closed the P1 ZAC hook bypass by adding `run_terminal_command` and `run_terminal_cmd` to `harnesses/cognitive-lead-grok/scripts/zac_guard_grok.py` and `harnesses/cognitive-lead-grok/hooks/zac_guard.json`; added `repo.shell_aliases_grok_no_agent` and `install.grok_config` to `scripts/smoke_test_setup.py`; aligned `harnesses/cognitive-lead-grok/plugin.json` (`27+1 skills`), `HARNESS_REGISTRY["grok"]`, `docs/grok.md`, and `LLM.txt` §7.15/§10; synced `~/.config/opencode/scripts/shell-aliases.sh`, `~/.grok/hooks/zac_guard.{json,_grok.py}`, and live `~/.grok/config.toml` `[mcp_servers.web].tool_timeout_sec = 960` (backup `config.toml.bak-task536`, zero daemon restarts); and added RED-first regression tests in `tests/test_grok_gemini_adapters.py` and `tests/test_setup_smoke.py` (Task 536).
 - Hardened interactive `agy()` / `agy-hands` in `scripts/shell-aliases.sh` to omit `--dangerously-skip-permissions` by default (keeping `~/.gemini/antigravity-cli/settings.json` ZAC deny/ask rules active unless `AGY_SKIP_PERMISSIONS=1` is explicitly set) and pass `login`, `logout`, and `usage` through untouched; added `repo.shell_aliases_agy_zac` to `scripts/smoke_test_setup.py`; updated `docs/antigravity.md` to `agy 1.6.5` with the 2026-12-29 single-turn probe and `~/.gemini/GEMINI.md` coexistence note; synced `LLM.txt` §7.11/§7.15/§10 with `harnesses/cognitive-lead-agy/settings.json.template`; updated `harnesses/cognitive-lead-agy/README.md` to list all 3 agents and 27 skills; added regression tests across `tests/test_antigravity_zac_guard.py`, `tests/test_setup_smoke.py`, `tests/test_grok_gemini_adapters.py`, and `tests/test_brain_harness_agents.py`; synced `~/.config/opencode/scripts/shell-aliases.sh`; and removed retired `brain-viewer` / `cognitive-lead_brain-viewer` directories from `~/.gemini/antigravity-cli/mcp/` (Task 534).
 - Restored standalone Cursor CLI identity for Cursor Hands and Cursor ACP: `scripts/acp-hands.sh serve cursor` and `scripts/smoke_test_setup.py` now fail closed when PATH `cursor-agent` is a Grok binary, `docs/cursor.md` and `LLM.txt` warn that a unified Grok install must not overwrite `~/.local/bin/cursor-agent`, and the Cursor plugin description names 8 MCP servers and 27+1 skills (Task 533).
diff --git a/LLM.txt b/LLM.txt
index 387d9ab..7af5b72 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -1243,7 +1243,7 @@ After the copy:

 - Antigravity install must show 27 skills, 3 agents, and 8 MCPs. Confirm `~/.gemini/antigravity-cli/settings.json` still denies `browser_run_code_unsafe` and allows `browser/*`.
 - Cursor must hold 28 skill directories. Confirm `~/.cursor/cli-config.json` still allows `Mcp(browser:*)` and denies `Mcp(browser:browser_run_code_unsafe)`.
-- Grok must hold 28 skill directories. Confirm `~/.grok/config.toml` still has `[compat.cursor] hooks = false` and `[features] cursor_hook_entries = false`. Remove a stale `[mcp_servers.brain-viewer]` table if it is present. Do not replace auth or model settings.
+- Grok must hold 28 skill directories. Confirm `~/.grok/config.toml` still has `[compat.cursor] hooks = false` and `[features] cursor_hook_entries = false`, plus `tool = "mcp"` deny on `browser__browser_run_code_unsafe` and ask on `memory__delete_memory`. Remove a stale `[mcp_servers.brain-viewer]` table if it is present. Do not replace auth or model settings.
 - Gemini must keep `~/.gemini/extensions/cognitive-lead-gemini` linked to the permanent repo clone, with 28 skills. Do not link that extension at `/tmp/cognitive-lead-hq`.

 ### U6. Global Leftover and Plugin Cache Cleanup
diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index 071a27a..d6956a2 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,12 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-29] ADR-029: Fail-closed Grok exclusion from Brain ACP
+
+- **Context:** `grok 2.0.31 [unified]` rejects `--agent` on `agent stdio`, and a live no-`--agent` probe booted Hands identity instead of `cognitive-brain`. Project `[agent]` overrides are not a reliable Brain selector.
+- **Decision:** Remove `grok` from `DEFAULT_HARNESSES` alongside `cursor`. Keep `_grok_brain_args` fail-closed after profile validation, and pop `GROK_AGENT` in `_grok_brain_env`. Interactive `grok-brain` stays supported.
+- **Consequences:** Brain ACP Chat offers `agy`, `opencode`, and `gemini` only. A direct Grok Brain ACP launch raises instead of booting `cognitive-executor`.
+- **Rollback:** Restore the `grok` `HarnessSpec` and the previous `_grok_brain_args` argv builder.
+
 ## [2026-12-29] ADR-028: Fail-closed `_agy_brain_env` guard and explicit `cursor` exclusion

 - **Context:** `DEFAULT_HARNESSES` launched `agy acp --agent cognitive-brain --stdio` without checking that the zero-tool agent definition exists and enforces `tools: []` + `excludeDefaultComponents: true`. Meanwhile `cursor` remained absent from `DEFAULT_HARNESSES` without an inline security comment or test.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index a802fb9..a8bf297 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -1,12 +1,12 @@
 # Slice: brain-viewer

-Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero-tool `cognitive-brain` agents (`agy acp --agent cognitive-brain --stdio`, `opencode acp`, `gemini -e none --acp`, `grok --no-auto-update --cwd harnesses/cognitive-lead-grok/brain-profile --agent cognitive-brain --no-subagents --disable-web-search --disallowed-tools <brain-profile/disallowed-tools.txt> agent stdio`, with `session_cwd_builder` pointing that session at `brain-profile` and `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` set to `0`). Replaces the removed Brain Viewer MCP server (`render_output`, `viewer_status`, `/mcp`).
+Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero-tool `cognitive-brain` agents (`agy acp --agent cognitive-brain --stdio`, `opencode acp`, `gemini -e none --acp`). `grok` and `cursor` stay excluded from `DEFAULT_HARNESSES`: `grok 2.0.31 [unified]` `agent stdio` rejects `--agent` and ignores project `[agent]` overrides, so Brain ACP would silently boot `cognitive-executor`. Interactive `grok-brain` remains the supported Grok Brain path. Replaces the removed Brain Viewer MCP server (`render_output`, `viewer_status`, `/mcp`).

 ## Files

 - `server.py` — Authenticated Starlette HTTP + SSE server on `127.0.0.1:8110`: PBKDF2 login against `planner-users.json`, WAL-safe `_default_db_path()` (`BRAIN_VIEWER_DB_PATH` -> `~/.local/state/brain-viewer/acp-chat.sqlite` -> legacy `~/.local/state/mcp-brain-viewer/acp-chat.sqlite` fallback), `/api/harnesses`, `/api/sessions` CRUD + `PATCH /api/sessions/{id}` (rename/pin/archive plus `project_root` / `project_slug` / `relay_mode` / `hands_target` / `force_rebind` binding) + `GET /api/sessions/{id}` (default `20` latest messages with `has_more`/`oldest_seq`/`total_messages` + optional `limit`/`before_seq`/`after_seq`) + `GET /api/sessions/{id}/messages` cursor pagination + `commands` surfacing, async `202 Accepted` `/api/sessions/{id}/prompt` (returns `turn_id`, persists `sender`/`gate_state`/`xml_count`, with `409` overlap guard, strict `_validate_attachments` using `normalize_media_mime` for codec-parameterized audio MIME types + base64 + server-byte validation + `transcode` bool flag, capability fast-fail before transcoding/persistence, pre-persist FFmpeg audio normalization via `audio.py`, slash-command auto-title guard, and `in_flight`/`pending` snapshot including `status`), `/api/sessions/{id}/config`, `/api/sessions/{id}/cancel`, and `/api/events` SSE (`retry: 2000`, `10s` ping heartbeat, immediate `commands` replay, 50ms `chunk`/`thought` burst coalescing up to `4096` chars with strict non-chunk ordering, per-frame `_require_auth` check (cookie or loopback Bearer with `read` scope), `status`, `commands`, `chunk`, `thought`, `config`, `done`, `turn_error`, `relay_gate`, `relay_state`, `relay_handoff`, `relay_handoff_acked`). `GET /api/sessions/{id}` and `GET /api/sessions/{id}/relay` return `active_handoff`, the newest unacked `delivered` or `exported` handoff, or `null` after ack. Open SSE streams race the hub queue against `shutdown_event` and exit as soon as lifespan sets that event, then Uvicorn stops with `timeout_graceful_shutdown=5`. API v2 adds cookie-only `/api/tokens` (`GET`/`POST`/`DELETE`, `X-Requested-With: brain-viewer`), `GET /api/projects`, `GET /api/projects/resolve`, `GET /api/sessions/{id}/turns/{turn_id}`, `GET /api/sessions/{id}/messages/{message_id}`, `GET /api/sessions/{id}/relay`, `POST /api/sessions/{id}/relay/export`, `POST /api/sessions/{id}/relay/ack`, `POST /api/sessions/{id}/relay/pause`, and `POST /api/sessions/{id}/relay/resume`. `POST /api/sessions/{id}/relay/export` accepts optional boolean `deliver_tmux`: Bearer callers default to `False` (inbox-only, zero tmux calls), cookie callers default to `True` and keep tmux delivery, and a non-boolean value returns HTTP `400`. A repeat export of the same `(session_id, message_id)` reuses the existing handoff when its inbox file is still present (`reused: true`) and does not mint a second `hoff_*.xml` or increment `auto_hotfix_rounds` again. Pause blocks Bearer export with `409` and suppresses Manager-turn auto-delivery. Auto mode caps hotfix exports at 3 rounds. Three identical trailing `diff_hash` values on ack trip a spin pause. Approved Manager turns in `assisted` or `auto` auto-deliver eligible Hands XML. Opt-in Telegram gate pings use `BRAIN_VIEWER_TELEGRAM_BOT_TOKEN`, `BRAIN_VIEWER_TELEGRAM_CHAT_ID`, and optional `BRAIN_VIEWER_TELEGRAM_THREAD_ID`. Cookie-authenticated `POST`/`PATCH`/`DELETE` routes enforce same-origin CSRF (`Origin`/`Sec-Fetch-Site`); token and relay mutations also require `X-Requested-With: brain-viewer`. Bearer tokens are loopback-direct only and reject forwarded proxy headers with `403`. CLI `--create-token <label>` mints a `bv_tok_` token (`--token-scopes`, `--token-user`, `--out-file`) and exits without starting Uvicorn. Pure-ASGI security headers (`script-src 'self' https://cdn.jsdelivr.net`, `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`, `font-src 'self' data: https://fonts.gstatic.com`, `media-src 'self' blob:`, `worker-src 'self'`, HSTS on effective HTTPS); zero-cache `GET /sw.js` with `Service-Worker-Allowed: /`; `Cache-Control: no-store` on HTML/static assets; loopback bind guard in `main()`.
 - `audio.py` — Bounded async FFmpeg audio normalization (`AudioTranscoder`, `AudioTranscodeError`, `normalize_media_mime`, `detect_audio_demuxer`, `resolve_ffmpeg_bin`): converts browser `MediaRecorder` captures (`audio/webm;codecs=opus`, `audio/ogg;codecs=opus`, `audio/mp4`) and non-canonical audio containers into canonical `audio/wav` (24 kHz mono PCM16, or `BRAIN_VIEWER_AUDIO_FORMAT=mp3` for 192 kbps MP3) with fixed argv (no `shell=True`), `-protocol_whitelist file` + magic-byte demuxer allowlisting before `-i`, `-map 0:a:0 -vn -sn -dn -t 200` anti-bomb cap, `15s` timeout + SIGKILL, bounded `asyncio.Semaphore(2)`, `10 MiB` / `10.5 MB` size bounds, private `TemporaryDirectory` cleanup, and canonical pass-through when `transcode=False`.
-- `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode`, `gemini`, or `grok` zero-tool profiles are missing, uses `session_cwd_builder` so the Grok session cwd is `brain-profile` and sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0`, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), prepends `ACP_CHAT_RELAY_AUTO_DIRECTIVE` for `assisted` and `auto` non-slash prompts (Option O1 runtime injection; omitted for `manual`, slash commands, and text that already contains the directive), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
+- `acp_bridge.py` — Official `agent-client-protocol` stdio client (`AcpBridgeManager`, `BrainAcpClient`) that fails closed when `opencode` or `gemini` zero-tool profiles are missing, excludes `grok` from `DEFAULT_HARNESSES`, makes `_grok_brain_args` raise if called directly, pops `GROK_AGENT` in `_grok_brain_env`, denies all tool/permission/file/terminal requests, passes `mcp_servers=[]`, re-applies per-session `selected_config` (`model`, `thought_level`, etc.) on reopen, injects `ACP_CHAT_OPENUI_PREFERENCE` on the first non-slash turn and compact `ACP_CHAT_OPENUI_REMINDER` on follow-ups (bypassed on `/` slash commands), prepends `ACP_CHAT_RELAY_AUTO_DIRECTIVE` for `assisted` and `auto` non-slash prompts (Option O1 runtime injection; omitted for `manual`, slash commands, and text that already contains the directive), captures `AvailableCommandsUpdate` slash commands, `prompt_capabilities` (`image`, `audio`, including non-Pydantic fallback), and real `agent_info` / `UsageUpdate` / `PromptResponse.usage` / `CurrentModeUpdate` telemetry (`meta`), dispatches `acp.image_block`/`acp.audio_block` when advertised, recovers dead subprocesses, suppresses `session/load` replay and Strategy C preparatory ACK chunks (`suppress_turn`), forwards `AgentMessageChunk`, `AgentThoughtChunk`, `ConfigOptionUpdate`, `commands`, `meta`, and `status` progress events, attaches `>= 4 KB` pastes as ACP `resource` blocks, splits `> 64 KiB` pastes via `_chunk_utf8_text`, and packs `> 128 KiB` payloads across preparatory Strategy C turns (`MAX_SINGLE_TURN_PASTE_BYTES`).
 - `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived`, schema-v2 `project_root` / `project_slug` / `relay_mode` / `hands_target_json`, schema-v3 `relay_paused` / `relay_pause_reason` / `auto_hotfix_rounds` / `last_diff_hashes_json`, and 1-to-1 active `project_root` via `idx_chat_sessions_active_project_root`, with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata, `sender` / `gate_state` / `xml_count`, and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row), `api_tokens` (hashed Bearer tokens, scopes, throttled `last_used_at`, revoke), `relay_turns`, and `relay_handoffs` (`get_active_relay_handoff` returns the newest unacked delivered or exported row; `find_relay_handoff_for_message` returns the newest non-failed handoff for one session message). Binding a second active session to the same `project_root` raises `ProjectBindingConflictError` unless `force_rebind=True`.
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, a sliding login rate limiter, loopback Bearer helpers (`TOKEN_PREFIX` `bv_tok_`, `mint_api_token`, `extract_bearer_token`, `is_loopback_direct_request`), and same-origin CSRF helper `check_same_origin_request`.
diff --git a/brain-viewer/acp_bridge.py b/brain-viewer/acp_bridge.py
index 8e2c149..1bcc9ae 100644
--- a/brain-viewer/acp_bridge.py
+++ b/brain-viewer/acp_bridge.py
@@ -351,25 +351,20 @@ def _grok_disallowed_tools(repo_root: Path) -> str:


 def _grok_brain_args(repo_root: Path) -> tuple[str, ...]:
-    """Build Grok ACP argv lazily using the caller's repo_root.
+    """Fail closed for Grok ACP Brain until grok agent stdio supports agent selection.

-    Resolving args at launch time keeps `acp_bridge` importable for other
-    harnesses even if the Grok profile directory is missing on disk.
+    Validates the profile and disallowed-tools files first so profile errors surface
+    explicitly, then refuses launch because `grok 2.0.31 [unified]` rejects `--agent`
+    on its background ACP service and ignores project `[agent]` overrides (silently
+    booting `cognitive-executor`, verified live 2026-12-29).
     """
-    profile = _grok_brain_profile(repo_root)
-    disallowed = _grok_disallowed_tools(repo_root)
-    return (
-        "--no-auto-update",
-        "--cwd",
-        str(profile),
-        "--agent",
-        "cognitive-brain",
-        "--no-subagents",
-        "--disable-web-search",
-        "--disallowed-tools",
-        disallowed,
-        "agent",
-        "stdio",
+    _grok_brain_profile(repo_root)
+    _grok_disallowed_tools(repo_root)
+    raise RuntimeError(
+        "Grok 2.0.31 background ACP service (`grok agent stdio`) does not support "
+        "`--agent` and ignores project `[agent]` overrides (silently booting "
+        "`cognitive-executor`). Refusing to launch Grok Brain ACP; use interactive "
+        "`grok-brain` or another zero-tool Brain harness (`agy`, `opencode`, `gemini`)."
     )


@@ -393,6 +388,8 @@ def _grok_brain_env(repo_root: Path) -> dict[str, str]:
     # Validate both profile files and non-empty disallowed tools before spawning.
     _grok_disallowed_tools(repo_root)
     env = dict(os.environ)
+    # Live Grok Hands sessions export GROK_AGENT=1; that must never leak into a Brain child.
+    env.pop("GROK_AGENT", None)
     # Disable Cursor compat scanners (plural MCPS per Grok docs) so Brain does
     # not inherit ~/.cursor/mcp.json, rules, skills, or agents.
     env["GROK_CURSOR_MCPS_ENABLED"] = "0"
@@ -461,6 +458,10 @@ def _agy_brain_env(repo_root: Path) -> dict[str, str]:
 # Security invariant: cursor-agent acp remains excluded from DEFAULT_HARNESSES
 # because it lacks verified server-side tool and ~/.cursor/mcp.json disabling
 # for prompt-only Brain sessions. Fail closed rather than exposing tools.
+# Grok Build (grok 2.0.31 [unified]) is excluded alongside cursor until its
+# background ACP service supports `--agent` or project `[agent]` overrides.
+# Live probe confirmed `--agent` exits 1 and omitting `--agent` silently boots
+# `cognitive-executor`. Interactive `grok-brain` remains supported.
 DEFAULT_HARNESSES: tuple[HarnessSpec, ...] = (
     HarnessSpec(
         id="agy",
@@ -476,15 +477,6 @@ DEFAULT_HARNESSES: tuple[HarnessSpec, ...] = (
         args=("acp",),
         env_builder=_opencode_brain_env,
     ),
-    HarnessSpec(
-        id="grok",
-        label="Grok Build (cognitive-brain)",
-        command="grok",
-        args=(),
-        env_builder=_grok_brain_env,
-        args_builder=_grok_brain_args,
-        session_cwd_builder=_grok_brain_profile,
-    ),
     HarnessSpec(
         id="gemini",
         label="Gemini CLI (cognitive-brain)",
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index 4bdd5ff..cc6a815 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: docs

+## [2026-12-29] ADR-037: Document Grok `2.0.31` Brain ACP exclusion and MCP permission parity
+
+- **Context:** Stale docs still claimed `grok` injects `--agent`, cited `1.0.116` / `2.0.15`, and described Brain viewer Grok ACP as launchable. The live identity probe showed no-`--agent` ACP boots Hands identity.
+- **Decision:** Align `docs/web-shell.md`, `docs/grok.md`, `docs/zed-acp.md`, the Grok harness README, and `LLM.txt` with interactive `grok-brain`, fail-closed `brain-viewer` exclusion, the 23-ID deny list, and the two `tool = "mcp"` rules.
+- **Consequences:** Docs no longer advertise a Grok Brain ACP path that cannot select `cognitive-brain`.
+- **Rollback:** Restore the previous doc paragraphs and version strings.
+
 ## [2026-12-29] ADR-036: Grok `2.0.31` launch contract, ZAC shell-tool hardening, and `web.tool_timeout_sec` live sync

 - **Context:** The read-only Grok launch-blocker triage found `grok 2.0.31 [unified]` rejects `--agent` across interactive `grok`/`grok-hands`, `grok agent stdio`, `grok-brain`, and `brain-viewer`; `zac_guard_grok.py` and `zac_guard.json` missed `run_terminal_command` and `run_terminal_cmd` (allowing `git push`/`git commit` under those tool names); `harnesses/cognitive-lead-grok/plugin.json` reported `25+1 skills` instead of `27+1 skills`; and live `~/.grok/config.toml` had `mcp_servers.web.tool_timeout_sec = 60` instead of `960`.
diff --git a/docs/grok.md b/docs/grok.md
index 64150fe..a431e37 100644
--- a/docs/grok.md
+++ b/docs/grok.md
@@ -2,7 +2,7 @@

 Grok Build Terminal UI (`grok`) runs as a Hands alongside OpenCode, Antigravity, Cursor (`cursor-agent`), and Gemini CLI (`gemini`). Its plugin bundle `harnesses/cognitive-lead-grok/plugin.json` declares `"name": "cognitive-lead-grok"` and `"defaultAgent": "cognitive-executor"`. No OpenCode file is modified.

-Docs checked 2026-12-09 against `docs.grok.com/build/{overview,features/skills-plugins-marketplaces,features/permissions,agents-window/rules,agents-window/skills}` and the installed user guide `12-project-rules.md` for `grok 2.0.15`. That binary loads `*.mdc` in `.cursor/rules/` when Cursor rule compatibility is on. Launch and ZAC guard behavior re-verified 2026-12-29 against `grok 2.0.31 [unified]`.
+Docs checked against the installed user guide for `grok 2.0.31 [unified]`. That binary loads `*.mdc` in `.cursor/rules/` when Cursor rule compatibility is on. Launch and ZAC guard behavior re-verified 2026-12-29 against `grok 2.0.31 [unified]`.

 ## What works

@@ -29,21 +29,26 @@ Keep `~/.agents/skills/` absent while OpenCode runs on the same machine; global

 ```bash
 python3 scripts/build_antigravity_plugin.py --check
-mkdir -p ~/.grok/hooks ~/.grok/skills ~/.grok/agents ~/.grok/rules
-cp harnesses/cognitive-lead-grok/config.toml.template ~/.grok/config.toml
+mkdir -p ~/.grok/hooks ~/.grok/skills ~/.grok/agents ~/.grok/rules ~/.config/grok-brain/.grok
+if [ ! -f ~/.grok/config.toml ]; then
+  cp harnesses/cognitive-lead-grok/config.toml.template ~/.grok/config.toml
+fi
 cp harnesses/cognitive-lead-grok/hooks/zac_guard.json ~/.grok/hooks/
 cp harnesses/cognitive-lead-grok/scripts/zac_guard*.py ~/.grok/hooks/
 chmod +x ~/.grok/hooks/zac_guard*.py
 cp -r harnesses/cognitive-lead-grok/skills/* ~/.grok/skills/
 cp harnesses/cognitive-lead-grok/agents/cognitive-discovery.md ~/.grok/agents/
 cp harnesses/cognitive-lead-grok/agents/cognitive-executor.md ~/.grok/agents/
+cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/
 cp harnesses/cognitive-lead-grok/rules/grok-hands.md ~/.grok/rules/
+cp harnesses/cognitive-lead-grok/brain-profile/.grok/config.toml ~/.config/grok-brain/.grok/config.toml
+cp harnesses/cognitive-lead-grok/brain-profile/disallowed-tools.txt ~/.config/grok-brain/disallowed-tools.txt
 ```

 Keep `[features] cursor_hook_entries` off and set the paired `[compat.cursor] hooks = false` (the template ships it). Grok otherwise scans `~/.cursor/hooks.json` and records the skipped `beforeShellExecution` entry as a hook load error. The Cursor file stays installed for the Cursor CLI, and the live Grok guard is `~/.grok/hooks/zac_guard_grok.py`.

-Merge `config.toml.template` if `~/.grok/config.toml` already exists (it uses `[[permission.rules]]` array-of-tables with an `edit` allow rule (grok 1.0.106 rejects `tool = "write"` as an unknown variant and skips that rule, verified with `grok inspect`), a bash `*` allow for every other shell command, the 4 ZAC git denies, variant denies `*git *add*`, `*git *checkout*`, `*git *commit*`, and `*git *push*`, ask rules for `rm -rf` token commands only (`rm -rf *`, `* rm -rf *`, `*/rm -rf *`; plain `rm -f` cleanup and words containing `rm ` such as confirm do not ask), `[agent] name = "cognitive-executor"`, and `tool_timeout_sec = 300` on `[mcp_servers.telegram]`). Copy `agents/cognitive-executor.md` into `~/.grok/agents/` with that merge. ACP is `grok --no-auto-update agent --always-approve stdio` (Grok `2.0.31 [unified]` rejects `--agent` on its background service and reads `[agent] name = "cognitive-executor"` from `~/.grok/config.toml`). `--agent-profile` and a `GROK_AGENT` path do not load on the daemon route. A running ACP child keeps the previous agent until `acp-grok` starts again. Deny beats ask, and both beat the bash `*` allow, so `git -C <path> push` and `/usr/bin/git push` stay denied and `rm -rf /tmp/x` still asks (verified live: `echo confirm done` and `rm -f <file>` no longer ask, while `rm -rf <dir>` does). A new session loads the merged rules. Do not overwrite an existing config that already has MCP servers or auth. Source `scripts/shell-aliases.sh` so interactive `grok` / `grok-hands` passes `--always-approve` without `--agent` (relying on `[agent] name = "cognitive-executor"` in `~/.grok/config.toml`), while `grok agent`, `agent-host`, `leader`, `grok update`, and `grok mcp` pass through unchanged. Grok Build also supports `GROK_AGENT` (to pin a default agent definition path or name) and `GROK_CURSOR_*_ENABLED` compatibility scanners (on by default).
+Merge `config.toml.template` if `~/.grok/config.toml` already exists (it uses `[[permission.rules]]` array-of-tables with an `edit` allow rule (grok 1.0.106 rejects `tool = "write"` as an unknown variant and skips that rule, verified with `grok inspect`), a bash `*` allow for every other shell command, the 4 ZAC git denies, variant denies `*git *add*`, `*git *checkout*`, `*git *commit*`, and `*git *push*`, ask rules for `rm -rf` token commands only (`rm -rf *`, `* rm -rf *`, `*/rm -rf *`; plain `rm -f` cleanup and words containing `rm ` such as confirm do not ask), `tool = "mcp"` deny on `browser__browser_run_code_unsafe` and ask on `memory__delete_memory` (bare MCP tool names are skipped by `grok inspect`), `[agent] name = "cognitive-executor"`, and `tool_timeout_sec = 300` on `[mcp_servers.telegram]`). Copy `agents/cognitive-executor.md` into `~/.grok/agents/` with that merge. ACP is `grok --no-auto-update agent --always-approve stdio` (Grok `2.0.31 [unified]` rejects `--agent` on its background service and reads `[agent] name = "cognitive-executor"` from `~/.grok/config.toml`). `--agent-profile` and a `GROK_AGENT` path do not load on the daemon route. A running ACP child keeps the previous agent until `acp-grok` starts again. Deny beats ask, and both beat the bash `*` allow, so `git -C <path> push` and `/usr/bin/git push` stay denied and `rm -rf /tmp/x` still asks (verified live: `echo confirm done` and `rm -f <file>` no longer ask, while `rm -rf <dir>` does). A new session loads the merged rules. Do not overwrite an existing config that already has MCP servers or auth. Source `scripts/shell-aliases.sh` so interactive `grok` / `grok-hands` passes `--always-approve` without `--agent` (relying on `[agent] name = "cognitive-executor"` in `~/.grok/config.toml`), while `grok agent`, `agent-host`, `leader`, `grok update`, and `grok mcp` pass through unchanged. Grok Build also supports `GROK_AGENT` (to pin a default agent definition path or name) and `GROK_CURSOR_*_ENABLED` compatibility scanners (on by default).

 ## Brain agent (cognitive-brain)

-The Grok bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the built manual system prompt (no platform banner inside the prompt body). Its frontmatter sets `promptMode: full`, which makes the body the complete system prompt instead of an extension of the built-in template, allows no tools (`tools: []`), and stops project instruction files from being appended (`agentsMd: false`). No completion requirement is set, because that setting would add a mandatory completion tool. Copy it alongside the Hands agents with `cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/` and launch it through the `grok-brain` shell launcher (`--no-subagents` included) or with `grok --agent cognitive-brain`. Full mode renders the body through MiniJinja, so the generator refuses to build while the manual prompt contains the `${{` delimiter; the current built prompt contains none. On the installed `grok` binary (`grok 1.0.116`), `tools: []` does not remove built-in tools, and user `[mcp_servers]` still attach on `grok agent stdio` when the ACP session cwd is the repo root. The supported shutoff is the launcher, not the agent file. `grok-brain` checks `~/.config/grok-brain/` first (the installed copy of `brain-profile/.grok/config.toml` and `disallowed-tools.txt`) and falls back to `harnesses/cognitive-lead-grok/brain-profile/`; the selected profile is passed as `--cwd` so its `.grok/config.toml` sets `enabled = false` on the eight Hands servers (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`). The viewer `open_session` path must also pass `session_cwd_builder=_grok_brain_profile` into `load_session` and `new_session`. A session cwd of the repo root re-attaches all eight HQ user MCP servers even when the process `--cwd` is the profile. Both launchers set `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0` (plural `MCPS`, matching the Grok docs) so Cursor compatibility scanners do not load `~/.cursor/mcp.json`, rules, skills, or agents. They pass `--disable-web-search` plus `--disallowed-tools` from `brain-profile/disallowed-tools.txt`, which also lists the daemon-route ids `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`. `BrainAcpClient` denies every permission, filesystem, and terminal call and passes `mcp_servers=[]`. A live `AcpBridgeManager` probe with workspace root set to the repo, on `grok 1.0.116`, replied: `Connected MCP server: tasks (10 tools). run_terminal_command is in my tool declarations. search_tool is in my tool declarations.` None of the eight HQ user servers appeared. `tasks` is not declared in `~/.grok/config.toml` or `~/.cursor/mcp.json`, so the profile cannot disable it by name. Hosted model tools such as `x_keyword_search` are outside that client catalog, and this launcher cannot remove them. Built-in declarations that the deny list names can still be reported by the model on this binary. Hands sessions do not use this `--cwd` or these env overrides, so `~/.grok/config.toml` keeps all eight servers. A direct `grok --agent cognitive-brain` without those flags still sees the user catalog.
+The Grok bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the built manual system prompt (no platform banner inside the prompt body). Its frontmatter sets `promptMode: full`, which makes the body the complete system prompt instead of an extension of the built-in template, allows no tools (`tools: []`), and stops project instruction files from being appended (`agentsMd: false`). No completion requirement is set, because that setting would add a mandatory completion tool. Copy it alongside the Hands agents with `cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/` and launch it through the interactive `grok-brain` shell launcher. On `grok 2.0.31 [unified]`, interactive `grok-brain` works with `--agent cognitive-brain`, `--cwd ~/.config/grok-brain`, and the 23-ID zero-warning `disallowed-tools.txt` (including `Shell` and `Execute`). `brain-viewer` excludes `grok` fail-closed alongside `cursor` because `grok 2.0.31` `agent stdio` rejects `--agent` and ignores project `[agent]` overrides, silently booting `cognitive-executor`. Full mode renders the body through MiniJinja, so the generator refuses to build while the manual prompt contains the `${{` delimiter; the current built prompt contains none. On `grok 2.0.31 [unified]`, `tools: []` does not remove built-in tools, and user `[mcp_servers]` still attach when the session cwd is the repo root. The supported shutoff is the interactive launcher, not the agent file. `grok-brain` checks `~/.config/grok-brain/` first (the installed copy of `brain-profile/.grok/config.toml` and `disallowed-tools.txt`) and falls back to `harnesses/cognitive-lead-grok/brain-profile/`; the selected profile is passed as `--cwd` so its `.grok/config.toml` sets `enabled = false` on the eight Hands servers (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`, `browser`). The launcher sets `GROK_CURSOR_MCPS_ENABLED`, `GROK_CURSOR_RULES_ENABLED`, `GROK_CURSOR_SKILLS_ENABLED`, and `GROK_CURSOR_AGENTS_ENABLED` to `0` (plural `MCPS`, matching the Grok docs) so Cursor compatibility scanners do not load `~/.cursor/mcp.json`, rules, skills, or agents. It passes `--disable-web-search` plus `--disallowed-tools` from `brain-profile/disallowed-tools.txt`, which also lists the daemon-route ids `CallMcpTool`, `GetMcpTools`, and `run_terminal_cmd`. Hands sessions do not use this `--cwd` or these env overrides, so `~/.grok/config.toml` keeps all eight servers. A direct `grok --agent cognitive-brain` without those flags still sees the user catalog.
diff --git a/docs/web-shell.md b/docs/web-shell.md
index 05ae948..a4b42e1 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -111,9 +111,11 @@ grok --version
 agy --version
 ```

-`agy` and `agy acp` inject `--agent cognitive-executor` (`agy` also injects
-`--dangerously-skip-permissions`). `grok` and `grok agent` inject
-`--agent cognitive-executor` (`grok` also injects `--always-approve`).
+`agy` and `agy acp` inject `--agent cognitive-executor`, omitting
+`--dangerously-skip-permissions` by default unless `AGY_SKIP_PERMISSIONS=1`.
+Interactive `grok` / `grok-hands` injects `--always-approve` without `--agent`,
+reading `[agent] name = "cognitive-executor"` from `~/.grok/config.toml`.
+`grok agent`, `agent-host`, and `leader` pass through untouched.
 `oc-hands` is `opencode`. ZAC deny rules still block
 `git add/checkout/commit/push`. Other subcommands (`mcp`, `plugin`, `update`,
 `--help`, login/logout) pass through untouched.
diff --git a/docs/zed-acp.md b/docs/zed-acp.md
index 90649cb..b4abc25 100644
--- a/docs/zed-acp.md
+++ b/docs/zed-acp.md
@@ -140,7 +140,7 @@ Verified 2026-12-21 on this host. "Prompt-only" means the Brain agent receives t

 | Harness     | Version             | Isolation mechanism                                                                                                                                                                                 | Evidence status                                                                                                                                                                                                           |
 | ----------- | ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
-| Grok Build  | 1.0.116             | `grok-brain` passes `--cwd` to the brain profile, `--disable-web-search`, `--disallowed-tools`, and sets the four `GROK_CURSOR_*_ENABLED=0` variables; `tools: []` alone does not remove built-ins. | Live probe: none of the eight HQ user MCP servers appeared; `tasks` (10 tools) and declared built-ins remain, denied by `BrainAcpClient`.                                                                                 |
+| Grok Build  | 2.0.31 [unified]    | Interactive `grok-brain` stays supported with `--agent cognitive-brain`, profile `--cwd`, the 23-ID deny list, and `GROK_CURSOR_*_ENABLED=0`. `brain-viewer` excludes `grok` fail-closed alongside `cursor` because `agent stdio` rejects `--agent` and ignores project `[agent]` overrides. | Interactive launcher remains the supported Brain path. Brain ACP must not boot Grok until agent selection works on the background service.                                                                                 |
 | OpenCode    | v2.4.5              | Brain profile with `default_agent: cognitive-brain`.                                                                                                                                                | Live ACP probe replied: "MCP servers connected: none. Client tools available: none." `OPENCODE_CONFIG_DIR` and `OPENCODE_DISABLE_PROJECT_CONFIG` were not found in the fetched V2 docs, so their status stays unverified. |
 | Antigravity | 1.6.1               | Agent frontmatter `tools: []`, `inheritMcp: false`, `inheritCustomizations: false`, `commandExecutionPolicy: "off"`, `excludeDefaultComponents: true`.                                              | Live probe quota-blocked on 2026-12-21; declaration-level enforcement was last verified on 1.5.30 as an upstream gap.                                                                                                     |
 | Gemini CLI  | 0.73.0              | `-e none`, `GEMINI_CLI_SYSTEM_SETTINGS_PATH=settings.brain.json` with `tools.core: []` and `mcp.allowed: []`.                                                                                       | The local 0.73.0 package proves an empty `mcp.allowed` denies all servers; ACP rejects individual Code Assist logins unless `GOOGLE_CLOUD_PROJECT` or `GOOGLE_CLOUD_PROJECT_ID` is set.                                   |
diff --git a/harnesses/cognitive-lead-grok/README.md b/harnesses/cognitive-lead-grok/README.md
index 2d80076..13cef42 100644
--- a/harnesses/cognitive-lead-grok/README.md
+++ b/harnesses/cognitive-lead-grok/README.md
@@ -4,10 +4,10 @@ Ready-to-install adapter bundle for `grok` (the Grok Build Terminal UI binary).

 ## What it bundles

-- `config.toml.template`: `~/.grok/config.toml` snippet with all 8 singleton MCP servers (`127.0.0.1:8101-8103, 8105-8109`), `[ui] permission_mode = "always-approve"`, `[permission]` Git write denies, and `[compat.cursor] hooks = false` (the Cursor hook file stays for the Cursor CLI; the live Grok guard is `zac_guard_grok.py`).
-- `brain-profile/`: cwd for `grok-brain` and the Brain viewer. Its `.grok/config.toml` disables those 8 servers, and `disallowed-tools.txt` is the `--disallowed-tools` list. Hands launches do not use this directory.
+- `config.toml.template`: `~/.grok/config.toml` snippet with all 8 singleton MCP servers (`127.0.0.1:8101-8103, 8105-8109`), `[ui] permission_mode = "always-approve"`, `[permission]` Git write denies, `tool = "mcp"` deny on `browser__browser_run_code_unsafe` and ask on `memory__delete_memory`, and `[compat.cursor] hooks = false` (the Cursor hook file stays for the Cursor CLI; the live Grok guard is `zac_guard_grok.py`).
+- `brain-profile/`: cwd for interactive `grok-brain`. Its `.grok/config.toml` disables those 8 servers, and `disallowed-tools.txt` is the 23-ID `--disallowed-tools` list. Hands launches do not use this directory. On `grok 2.0.31`, `brain-viewer` excludes Grok fail-closed because `agent stdio` cannot select `cognitive-brain`.
 - `hooks/zac_guard.json` + `scripts/zac_guard_grok.py`: PascalCase `PreToolUse` hook (`failClosed: true`) reusing `check_git_command` from `zac_guard.py`.
-- `rules/grok-hands.md`: short TUI delta. `grok` 2.0.15 also loads `cursor-hands.mdc`, so this file does not repeat that table.
+- `rules/grok-hands.md`: short TUI delta. `grok` 2.0.31 also loads `cursor-hands.mdc`, so this file does not repeat that table.
 - Generated `agents/cognitive-discovery.md`, `agents/cognitive-executor.md` (primary agent), `agents/cognitive-brain.md` (zero-tool Brain agent), `skills/cognitive-executor/SKILL.md`, and all 27 unsplit skills.

 ## Install
diff --git a/harnesses/cognitive-lead-grok/brain-profile/disallowed-tools.txt b/harnesses/cognitive-lead-grok/brain-profile/disallowed-tools.txt
index f503b92..a320810 100644
--- a/harnesses/cognitive-lead-grok/brain-profile/disallowed-tools.txt
+++ b/harnesses/cognitive-lead-grok/brain-profile/disallowed-tools.txt
@@ -1 +1 @@
-run_terminal_command,read_file,search_replace,list_dir,grep,kill_command_or_subagent,todo_write,get_command_or_subagent_output,wait_commands_or_subagents,scheduler_create,scheduler_delete,scheduler_list,monitor,search_tool,use_tool,workflow,web_search,web_fetch,image_gen,image_edit,image_to_video,reference_to_video,write,enter_plan_mode,exit_plan_mode,ask_user_question,CallMcpTool,GetMcpTools,run_terminal_cmd
+run_terminal_command,read_file,search_replace,list_dir,grep,kill_command_or_subagent,todo_write,search_tool,use_tool,web_search,web_fetch,image_gen,image_edit,image_to_video,reference_to_video,write,exit_plan_mode,ask_user_question,CallMcpTool,GetMcpTools,run_terminal_cmd,Shell,Execute
diff --git a/harnesses/cognitive-lead-grok/config.toml.template b/harnesses/cognitive-lead-grok/config.toml.template
index 53bbd60..6bc4a8c 100644
--- a/harnesses/cognitive-lead-grok/config.toml.template
+++ b/harnesses/cognitive-lead-grok/config.toml.template
@@ -108,6 +108,18 @@ tool = "read"
 action = "allow"
 tool = "edit"

+# Cross-harness MCP safety parity (grok 2.0.31 requires tool = "mcp" with pattern;
+# bare MCP tool names are skipped as unknown variants by `grok inspect`).
+[[permission.rules]]
+action = "deny"
+tool = "mcp"
+pattern = "browser__browser_run_code_unsafe"
+
+[[permission.rules]]
+action = "ask"
+tool = "mcp"
+pattern = "memory__delete_memory"
+
 [mcp_servers.context]
 url = "http://127.0.0.1:8102/mcp"
 tool_timeout_sec = 120
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 6ab2b61..1bcb2fa 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: scripts

+## [2026-12-29] ADR-032: Require Grok `tool = "mcp"` safety rules in smoke checks
+
+- **Context:** `grok 2.0.31` skips bare MCP tool names in `permission.rules`. Cross-harness parity needs `tool = "mcp"` deny on `browser__browser_run_code_unsafe` and ask on `memory__delete_memory`.
+- **Decision:** Add `_has_grok_mcp_policy` and require it in `harness.grok.invariants` and `install.grok_config`.
+- **Consequences:** A template or live config missing either rule fails the smoke suite.
+- **Rollback:** Remove `_has_grok_mcp_policy` and restore the previous invariant checks.
+
 ## [2026-12-29] ADR-031: Drop `--agent` from `grok()` launcher and add live Grok smoke guards

 - **Context:** On `grok 2.0.31 [unified]`, `grok()` and `grok-hands` in `scripts/shell-aliases.sh` still injected `--agent cognitive-executor`, causing exit `1` (`Error: Grok's background service does not support --agent yet`). `scripts/smoke_test_setup.py` checked only `acp-hands.sh` (`repo.acp_hands_grok`) and did not catch `--agent` injection in `shell-aliases.sh` or `web.tool_timeout_sec = 60` drift in `~/.grok/config.toml`.
diff --git a/scripts/README.md b/scripts/README.md
index 4915140..c59f69d 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -7,9 +7,9 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 ## Files

 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan (scans `.md`, `.json`, `.py`, `.toml`, `.txt`, `.js`, `.sh`, `.service`).
-- `smoke_test_setup.py` — Unified offline + live setup smoke test suite (`--offline`, `--with-pytest`, `--json`) covering repo mode config, all 8 harness bundles, `repo.shell_aliases_agy_zac` (verifying interactive `agy()` omits default `--dangerously-skip-permissions` unless `AGY_SKIP_PERMISSIONS=1` and passes `login`/`logout`/`usage` through), `repo.shell_aliases_grok_no_agent` (verifying `grok()` omits `--agent` injection and passes `agent-host`/`leader` through), `install.grok_config` (verifying live `~/.grok/config.toml` `agent.name`, Cursor hook disables, `web.tool_timeout_sec >= 960`, and absent `brain-viewer`), systemd/launchd/Windows units, live systemd crash-loop detection, loopback ports, relay token hygiene, active CLIs, Cursor CLI identity (rejects a Grok-shadowed `cursor-agent` on realpath before `--version`, case-insensitively, and requires the identity guard to be invoked in the `cursor)` arm), and ACP dry-run wrappers.
+- `smoke_test_setup.py` — Unified offline + live setup smoke test suite (`--offline`, `--with-pytest`, `--json`) covering repo mode config, all 8 harness bundles, `repo.shell_aliases_agy_zac` (verifying interactive `agy()` omits default `--dangerously-skip-permissions` unless `AGY_SKIP_PERMISSIONS=1` and passes `login`/`logout`/`usage` through), `repo.shell_aliases_grok_no_agent` (verifying `grok()` omits `--agent` injection and passes `agent-host`/`leader` through), `install.grok_config` (verifying live `~/.grok/config.toml` `agent.name`, Cursor hook disables, `web.tool_timeout_sec >= 960`, absent `brain-viewer`, and `tool = "mcp"` deny/ask rules for `browser__browser_run_code_unsafe` and `memory__delete_memory`), systemd/launchd/Windows units, live systemd crash-loop detection, loopback ports, relay token hygiene, active CLIs, Cursor CLI identity (rejects a Grok-shadowed `cursor-agent` on realpath before `--version`, case-insensitively, and requires the identity guard to be invoked in the `cursor)` arm), and ACP dry-run wrappers.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). Harness prompt copies are written as `prompts/system-prompt.md`.
-- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` injects `--agent cognitive-executor`; interactive `agy` omits `--dangerously-skip-permissions` by default so `~/.gemini/antigravity-cli/settings.json` ZAC deny/ask rules stay enforced (set `AGY_SKIP_PERMISSIONS=1` only for explicit opt-in) and passes `login`, `logout`, and `usage` through untouched. Interactive `grok`/`grok-hands` omits `--agent` injection (Grok `2.0.31 [unified]` rejects `--agent` on its background service and reads `[agent] name = "cognitive-executor"` from `~/.grok/config.toml`), deduplicates `--always-approve`, and passes `grok agent`, `agent-host`, `leader`, `mcp`, `login`, `logout`, `update`, and `inspect` through untouched. `oc-hands` wraps plain `opencode` via `_cl_run` so `CL_DRY_RUN=1` works uniformly (`default_agent` is `cognitive-executor`; OpenCode rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
+- `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` injects `--agent cognitive-executor`; interactive `agy` omits `--dangerously-skip-permissions` by default so `~/.gemini/antigravity-cli/settings.json` ZAC deny/ask rules stay enforced (set `AGY_SKIP_PERMISSIONS=1` only for explicit opt-in) and passes `login`, `logout`, and `usage` through untouched. Interactive `grok`/`grok-hands` omits `--agent` injection (Grok `2.0.31 [unified]` rejects `--agent` on its background service and reads `[agent] name = "cognitive-executor"` from `~/.grok/config.toml`), deduplicates `--always-approve`, and passes `grok agent`, `agent-host`, `leader`, `mcp`, `login`, `logout`, `update`, and `inspect` through untouched. `oc-hands` wraps plain `opencode` via `_cl_run` so `CL_DRY_RUN=1` works uniformly (`default_agent` is `cognitive-executor`; OpenCode rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog. `brain-viewer` excludes Grok fail-closed on `2.0.31` because ACP cannot select `cognitive-brain`.
 - `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the RTL font-sync and reading drawer (`web-shell-rtl.js`), the sessions sidebar, the mobile layer, the file-link layer, the notification layer, and the two-tier auto-reconnect engine (`web-shell-reconnect.js`); UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, default renderer is `dom`, the terminal font stack is JetBrains Mono plus Vazirmatn after `web-shell-rtl.js` restores the ttyd-truncated `fontFamily`, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md` and ADR-026.
 - `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session,file}`): constant-time Basic auth (`hmac.compare_digest`), public `GET`-only static PWA routes (`/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, `/icon-maskable-512.png` with pure-stdlib Graphite Desk PNG/SVG icons; `/` and `/sw.js` and `/api/tmux/*` stay strictly `401` without auth), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), tmux bell flags on the session tree, authenticated zero-cache `GET /sw.js`, and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016 / ADR-023.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
diff --git a/scripts/smoke_test_setup.py b/scripts/smoke_test_setup.py
index 69ff221..5af5cf2 100755
--- a/scripts/smoke_test_setup.py
+++ b/scripts/smoke_test_setup.py
@@ -300,6 +300,28 @@ def check_repo_configs(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
     return results


+def _has_grok_mcp_policy(cfg: dict) -> bool:
+    """Return True when Grok permission.rules includes both required tool='mcp' safety rules.
+
+    Enforces `action="deny"` on `browser__browser_run_code_unsafe` and `action="ask"`
+    on `memory__delete_memory`. Fails closed when `permission` or `permission.rules` is
+    missing or has an unexpected type.
+    """
+    perm = cfg.get("permission")
+    rules = perm.get("rules") if isinstance(perm, dict) else None
+    if not isinstance(rules, list):
+        return False
+    normalized = {
+        (rule.get("action"), rule.get("tool"), rule.get("pattern"))
+        for rule in rules
+        if isinstance(rule, dict)
+    }
+    return (
+        ("deny", "mcp", "browser__browser_run_code_unsafe") in normalized
+        and ("ask", "mcp", "memory__delete_memory") in normalized
+    )
+
+
 def check_harnesses(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
     """Verify all 8 harness bundles (including codex/muse scaffolds) meet invariants."""
     results: list[CheckResult] = []
@@ -377,9 +399,10 @@ def check_harnesses(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
             and grok_cfg.get("features", {}).get("cursor_hook_entries") is False
             and grok_cfg.get("agent", {}).get("name") == "cognitive-executor"
             and grok_cfg.get("mcp_servers", {}).get("web", {}).get("tool_timeout_sec") == 960
+            and _has_grok_mcp_policy(grok_cfg)
         )
         results.append(
-            CheckResult("harness.grok.invariants", grok_ok, "cursor_hook_entries/agent/timeout")
+            CheckResult("harness.grok.invariants", grok_ok, "cursor_hook_entries/agent/timeout/mcp_policy")
         )
     except Exception as exc:
         results.append(CheckResult("harness.grok.invariants", False, str(exc)))
@@ -704,6 +727,7 @@ def check_host_clis_and_installs(
             mcp_servers = grok_cfg.get("mcp_servers", {})
             web_timeout = mcp_servers.get("web", {}).get("tool_timeout_sec")
             has_stale_bv = "brain-viewer" in mcp_servers
+            has_mcp_policy = _has_grok_mcp_policy(grok_cfg)
             grok_cfg_ok = (
                 agent_name == "cognitive-executor"
                 and cursor_hooks is False
@@ -713,6 +737,7 @@ def check_host_clis_and_installs(
                 and math.isfinite(web_timeout)
                 and web_timeout >= 960
                 and not has_stale_bv
+                and has_mcp_policy
             )
             results.append(
                 CheckResult(
@@ -720,7 +745,7 @@ def check_host_clis_and_installs(
                     grok_cfg_ok,
                     f"agent={agent_name!r}, cursor_hooks={cursor_hooks}, "
                     f"cursor_entries={cursor_entries}, web_timeout={web_timeout}, "
-                    f"stale_brain_viewer={has_stale_bv}",
+                    f"stale_brain_viewer={has_stale_bv}, mcp_policy={has_mcp_policy}",
                 )
             )
         except Exception as exc:
diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 1bf957b..1446941 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: tests

+## [2026-12-29] ADR-027: Pin Grok Brain ACP exclusion, 23-ID deny list, docs contract, and MCP smoke policy
+
+- **Context:** Brain viewer tests still expected `grok` in `DEFAULT_HARNESSES`, the deny list still named unmatched tool IDs, and smoke checks did not require `tool = "mcp"` safety rules.
+- **Decision:** Update Brain harness assertions so `grok` and `cursor` are excluded, require fail-closed `_grok_brain_args`, pin the 23-ID deny list and live docs contract, and require both MCP policy rules in smoke fixtures.
+- **Consequences:** A regression that re-adds Grok Brain ACP, restores dead deny IDs, or drops the MCP rules fails the suite.
+- **Rollback:** Restore the previous Grok Brain ACP assertions and remove the new docs and smoke tests.
+
 ## [2026-12-29] ADR-026: Pin Grok `2.0.31` no-`--agent` launcher, ZAC tool coverage, manifest/registry, and live config smoke

 - **Context:** `grok()` injected `--agent cognitive-executor`, `zac_guard_grok.py` and `zac_guard.json` missed `run_terminal_command`/`run_terminal_cmd`, `plugin.json` reported `25+1 skills`, `HARNESS_REGISTRY["grok"]` still advertised `--agent`, and `smoke_test_setup.py` did not check `grok()` or live `~/.grok/config.toml` `web.tool_timeout_sec`.
diff --git a/tests/README.md b/tests/README.md
index f9405f5..88e0cdf 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -15,7 +15,7 @@ Offline-only verification suite for the HQ platform: Brain Bridge relay and fail
 - `test_executor_recovery_gate.py` — Pins mandatory recovery for omitted, truncated, and Brain-pointered output.
 - `test_brain_orchestration_skill.py` — Pins Brain participants, seats, stages, gates, and portable authority wording.
 - `test_brain_relay_v2.py` — Clean-room relay client: loopback guards, export provenance, `RELAY_PAUSED` split, `Handoff-ID:` ack spin guard, no-provider import proof, and concurrent `brain_turn` isolation.
-- `test_brain_viewer.py` — Includes fail-closed closure classification for negated tool mentions, `fail closed` scans, adversarial clause-break bypasses, a Node matrix for relay gate reason, delivery badge, auto-loop styling, and login workspace a11y, plus the Hands Working lamp lifecycle, ISO elapsed parsing, ack session isolation, the `?v=21` hidden-login `::before` CSS guard, and closure provenance after a blocked `HANDS_CLOSURE`.
+- `test_brain_viewer.py` — Includes fail-closed closure classification for negated tool mentions, `fail closed` scans, adversarial clause-break bypasses, a Node matrix for relay gate reason, delivery badge, auto-loop styling, and login workspace a11y, plus the Hands Working lamp lifecycle, ISO elapsed parsing, ack session isolation, the `?v=21` hidden-login `::before` CSS guard, closure provenance after a blocked `HANDS_CLOSURE`, and Grok exclusion from `DEFAULT_HARNESSES` with fail-closed `_grok_brain_args`.
 - `test_brain_viewer_relay_delivery.py` — Safe tmux pointer delivery, pause/spin guards, Telegram gates, AST launch-dependency parity, prompt SSE shutdown, `cogntive:agent` pane acceptance, approved auto-delivery of implementation XML that only negates the closure tool, warning-log plus SSE `reason` coverage for provenance blocks and delivery errors, `active_handoff` hydration, `relay_handoff_acked` SSE, relay-directive gating, cross-session handoff isolation, and closure auto-delivery after a prior blocked `HANDS_CLOSURE`.
 - `test_stage_prompts.py` — Preflight stage gate, single-prompt assembler freshness, and prompt-surface stage literals. Generated stage-artifact contracts are retired with the unified prompt.
 - `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
@@ -27,6 +27,7 @@ Offline-only verification suite for the HQ platform: Brain Bridge relay and fail

 - `test_setup_smoke.py` (Task 535 additions) — `test_shell_aliases_oc_hands_supports_dry_run_and_passes_args_under_set_u`, `test_opencode_plugin_manifest_and_config_parity`, and `test_llm_txt_opencode_permissions_and_brain_timeout_parity` pin the OpenCode launcher dry-run/argument parity, plugin manifest/config/template parity, and LLM.txt OpenCode permission/timeout parity.
 - `test_grok_gemini_adapters.py` & `test_setup_smoke.py` (Task 536 additions) — `test_shell_aliases_grok_omits_agent_dedups_always_approve_and_passes_daemon_subcmds`, `test_grok_zac_guard_blocks_run_terminal_command_and_run_terminal_cmd`, `test_grok_plugin_manifest_and_registry_match_live_contract`, `test_check_repo_configs_validates_grok_shell_alias_no_agent_and_passthrough`, and `test_check_host_clis_validates_live_grok_config_invariants` pin the Grok `2.0.31` no-`--agent` launcher, ZAC shell-tool deny coverage, manifest/registry counts, and live config smoke invariants.
+- `test_brain_harness_agents.py` & `test_setup_smoke.py` — `test_grok_brain_profile_disables_all_template_mcp_servers`, `test_grok_docs_web_shell_and_zed_acp_match_live_contract`, and `test_check_harness_invariants_requires_grok_mcp_policy` pin the 23-ID deny list, live Grok docs contract, and `tool = "mcp"` smoke policy.

 ## Canonical collecting runner

diff --git a/tests/test_brain_harness_agents.py b/tests/test_brain_harness_agents.py
index 693284d..2e0cb03 100644
--- a/tests/test_brain_harness_agents.py
+++ b/tests/test_brain_harness_agents.py
@@ -547,6 +547,61 @@ def test_grok_brain_profile_disables_all_template_mcp_servers():
     assert "CallMcpTool" in entries
     assert "GetMcpTools" in entries
     assert "run_terminal_cmd" in entries
+    dead_ids = (
+        "get_command_or_subagent_output",
+        "wait_commands_or_subagents",
+        "scheduler_create",
+        "scheduler_delete",
+        "scheduler_list",
+        "monitor",
+        "workflow",
+        "enter_plan_mode",
+    )
+    for dead_id in dead_ids:
+        assert dead_id not in entries
+    assert "Shell" in entries
+    assert "Execute" in entries
+    assert len(entries) == 23
+    assert len(entries) == len(set(entries))
+
+
+def test_grok_docs_web_shell_and_zed_acp_match_live_contract():
+    """Stale Grok launch and Brain ACP docs must match the live 2.0.31 contract."""
+    repo_root = Path(__file__).resolve().parent.parent
+    web_shell = (repo_root / "docs" / "web-shell.md").read_text(encoding="utf-8")
+    web_shell_norm = " ".join(web_shell.split())
+    assert "agy also injects --dangerously-skip-permissions" not in web_shell_norm
+    assert "grok and grok agent inject --agent cognitive-executor" not in web_shell_norm
+
+    grok_doc = (repo_root / "docs" / "grok.md").read_text(encoding="utf-8")
+    assert "if [ ! -f ~/.grok/config.toml ]" in grok_doc
+    assert "cognitive-brain.md" in grok_doc
+    assert "browser__browser_run_code_unsafe" in grok_doc
+    assert "memory__delete_memory" in grok_doc
+    assert "2.0.31" in grok_doc
+    assert "grok 1.0.116" not in grok_doc
+
+    zed_doc = (repo_root / "docs" / "zed-acp.md").read_text(encoding="utf-8")
+    grok_rows = [line for line in zed_doc.splitlines() if line.startswith("| Grok Build")]
+    assert grok_rows, "docs/zed-acp.md is missing the Grok Build row"
+    assert all("1.0.116" not in row for row in grok_rows)
+    assert "2.0.31" in zed_doc
+
+    readme = (repo_root / "harnesses" / "cognitive-lead-grok" / "README.md").read_text(
+        encoding="utf-8"
+    )
+    assert "2.0.31" in readme
+    assert "2.0.15" not in readme
+
+    llm = (repo_root / "LLM.txt").read_text(encoding="utf-8")
+    grok_check = [
+        line
+        for line in llm.splitlines()
+        if line.startswith("- Grok must hold")
+    ]
+    assert grok_check, "LLM.txt is missing the Grok U5 checklist line"
+    assert "browser__browser_run_code_unsafe" in grok_check[0]
+    assert "memory__delete_memory" in grok_check[0]


 def test_grok_brain_launcher_exports_cursor_compat_disables(tmp_path):
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index bcb168c..fc1f57d 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -328,7 +328,6 @@ def test_happy_async_202_sse_lifecycle_and_config_switch(tmp_path):
                 assert [h["id"] for h in harnesses.json()["harnesses"]] == [
                     "agy",
                     "opencode",
-                    "grok",
                     "gemini",
                 ]

@@ -1459,29 +1458,31 @@ def test_grok_brain_env_fail_closed_and_available(tmp_path, monkeypatch):
         with pytest.raises(RuntimeError, match="empty or malformed"):
             _grok_brain_args(tmp_path)

+    monkeypatch.setenv("GROK_AGENT", "1")
     env = _grok_brain_env(ROOT)
     assert isinstance(env, dict)
+    assert "GROK_AGENT" not in env
     assert env["GROK_CURSOR_MCPS_ENABLED"] == "0"
     assert env["GROK_CURSOR_RULES_ENABLED"] == "0"
     assert env["GROK_CURSOR_SKILLS_ENABLED"] == "0"
     assert env["GROK_CURSOR_AGENTS_ENABLED"] == "0"
+
     by_id = {h.id: h for h in DEFAULT_HARNESSES}
-    assert "grok" in by_id
-    assert by_id["grok"].args == ()
-    assert by_id["grok"].args_builder is not None
-    assert by_id["grok"].session_cwd_builder is not None
-    assert by_id["grok"].session_cwd_builder(ROOT) == ROOT / "harnesses" / "cognitive-lead-grok" / "brain-profile"
-    assert by_id["agy"].session_cwd_builder is None
-    grok_args = by_id["grok"].args_builder(ROOT)
-    assert "--no-subagents" in grok_args
-    assert "--disallowed-tools" in grok_args
-    assert "--disable-web-search" in grok_args
-    assert "--cwd" in grok_args
-    assert any(part.endswith("harnesses/cognitive-lead-grok/brain-profile") for part in grok_args)
-    tool_arg = grok_args[grok_args.index("--disallowed-tools") + 1]
-    assert "search_tool" in tool_arg.split(",")
-    assert "use_tool" in tool_arg.split(",")
+    assert "grok" not in by_id
     assert "cursor" not in by_id
+    assert {"agy", "opencode", "gemini"}.issubset(by_id)
+    assert by_id["agy"].session_cwd_builder is None
+
+    with pytest.raises(RuntimeError, match="does not support"):
+        _grok_brain_args(ROOT)
+
+    from acp_bridge import _grok_disallowed_tools
+    tool_entries = _grok_disallowed_tools(ROOT).split(",")
+    assert "search_tool" in tool_entries
+    assert "use_tool" in tool_entries
+    assert "Shell" in tool_entries
+    assert "Execute" in tool_entries
+    assert "workflow" not in tool_entries

     # Importing acp_bridge without harnesses/ must still succeed for other harnesses.
     isolated_dir = tmp_path / "isolated" / "brain-viewer"
@@ -9121,12 +9122,13 @@ def test_acp_bridge_references_unified_system_prompt_only(tmp_path, monkeypatch)


 def test_cursor_excluded_from_brain_default_harnesses():
-    """cursor-agent acp stays excluded until server-side tool disabling exists."""
+    """cursor and grok stay excluded from Brain ACP until tool and agent isolation exist."""
     import acp_bridge

     ids = {spec.id for spec in acp_bridge.DEFAULT_HARNESSES}
     assert "cursor" not in ids
-    assert {"agy", "opencode", "grok", "gemini"}.issubset(ids)
+    assert "grok" not in ids
+    assert {"agy", "opencode", "gemini"}.issubset(ids)


 def test_agy_brain_env_fails_closed_without_zero_tool_agent(tmp_path, monkeypatch):
diff --git a/tests/test_setup_smoke.py b/tests/test_setup_smoke.py
index c5377fc..81380d7 100644
--- a/tests/test_setup_smoke.py
+++ b/tests/test_setup_smoke.py
@@ -8,6 +8,7 @@ import json
 import re
 import subprocess
 import sys
+import tomllib

 REPO = Path(__file__).resolve().parent.parent

@@ -802,11 +803,21 @@ def test_check_host_clis_validates_live_grok_config_invariants(tmp_path):
             )
         }["install.grok_config"]

+    mcp_deny = (
+        '[[permission.rules]]\naction = "deny"\ntool = "mcp"\n'
+        'pattern = "browser__browser_run_code_unsafe"\n'
+    )
+    mcp_ask = (
+        '[[permission.rules]]\naction = "ask"\ntool = "mcp"\n'
+        'pattern = "memory__delete_memory"\n'
+    )
     valid_base = (
         '[agent]\nname = "cognitive-executor"\n'
         "[compat.cursor]\nhooks = false\n"
         "[features]\ncursor_hook_entries = false\n"
         '[mcp_servers.web]\nurl = "http://127.0.0.1:8107/mcp"\ntool_timeout_sec = 960\n'
+        + mcp_deny
+        + mcp_ask
     )

     bad_cases = {
@@ -819,6 +830,14 @@ def test_check_host_clis_validates_live_grok_config_invariants(tmp_path):
         "cursor_hooks_true": valid_base.replace("hooks = false", "hooks = true"),
         "cursor_hook_entries_true": valid_base.replace("cursor_hook_entries = false", "cursor_hook_entries = true"),
         "malformed_toml": '[agent\nname = "cognitive-executor"\n',
+        "missing_browser_unsafe_deny": valid_base.replace(mcp_deny, ""),
+        "missing_delete_memory_ask": valid_base.replace(mcp_ask, ""),
+        "wrong_mcp_tool_variant": valid_base.replace(
+            'tool = "mcp"\npattern = "browser__browser_run_code_unsafe"',
+            'tool = "browser__browser_run_code_unsafe"',
+        ),
+        "non_list_permission_rules": valid_base + '\n[permission]\nrules = "invalid"\n',
+        "non_dict_rule_entry": valid_base + '\n[permission]\nrules = ["not-a-dict"]\n',
     }

     for label, toml_text in bad_cases.items():
@@ -827,3 +846,73 @@ def test_check_host_clis_validates_live_grok_config_invariants(tmp_path):

     good = _run_check(valid_base)
     assert good.ok, f"expected valid config to pass, got: {good.detail}"
+
+
+def test_check_harness_invariants_requires_grok_mcp_policy(tmp_path):
+    """harness.grok.invariants and _has_grok_mcp_policy must require both tool='mcp' safety rules."""
+    mod = _load_smoke_module()
+    # Live signature is check_harnesses(repo_root), not the planning alias check_harness_bundles.
+    results = {r.name: r for r in mod.check_harnesses(REPO)}
+    assert results["harness.grok.invariants"].ok, results["harness.grok.invariants"].detail
+
+    template = tomllib.loads(
+        (REPO / "harnesses" / "cognitive-lead-grok" / "config.toml.template").read_text(
+            encoding="utf-8"
+        )
+    )
+    assert mod._has_grok_mcp_policy(template) is True
+
+    missing_deny = {
+        "permission": {
+            "rules": [
+                {
+                    "action": "ask",
+                    "tool": "mcp",
+                    "pattern": "memory__delete_memory",
+                }
+            ]
+        }
+    }
+    missing_ask = {
+        "permission": {
+            "rules": [
+                {
+                    "action": "deny",
+                    "tool": "mcp",
+                    "pattern": "browser__browser_run_code_unsafe",
+                }
+            ]
+        }
+    }
+    wrong_tool = {
+        "permission": {
+            "rules": [
+                {
+                    "action": "deny",
+                    "tool": "browser__browser_run_code_unsafe",
+                    "pattern": "browser__browser_run_code_unsafe",
+                },
+                {
+                    "action": "ask",
+                    "tool": "mcp",
+                    "pattern": "memory__delete_memory",
+                },
+            ]
+        }
+    }
+    assert mod._has_grok_mcp_policy(missing_deny) is False
+    assert mod._has_grok_mcp_policy(missing_ask) is False
+    assert mod._has_grok_mcp_policy(wrong_tool) is False
+    assert mod._has_grok_mcp_policy({}) is False
+    assert mod._has_grok_mcp_policy({"permission": {"rules": "invalid"}}) is False
+    assert mod._has_grok_mcp_policy({"permission": "invalid"}) is False
+
+    # tmp_path keeps the fixture isolated even though this case reads the real repo template.
+    copied = tmp_path / "config.toml.template"
+    copied.write_text(
+        (REPO / "harnesses" / "cognitive-lead-grok" / "config.toml.template").read_text(
+            encoding="utf-8"
+        ),
+        encoding="utf-8",
+    )
+    assert copied.is_file()
```
<!-- END_GIT_DIFF -->
