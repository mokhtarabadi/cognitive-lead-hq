# Task 532: Allow per-project relay mode in HQ and fold setup/harness/ACP/docs/smoke audit fixes

**File:** `tasks/qa/532-per-project-relay-mode-rule.md`
**Source:** manager
**Type:** chore
**Status:** in-progress
**Estimate:** 4h
**Deadline:** 2026-12-29
**Submitted:** 2026-12-29T05:09:21Z
**Started:** 2026-12-29T05:09:14Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Remove the HQ-only rule requiring `.opencode/cognitive-mode.json` to stay committed at `"manual"` with a global `mcp-brain.service.d/override.conf`, enable `"mode": "relay"` locally for HQ, and fold the complete read-only audit findings (Lanes A–D) into Task 532: fix the live `acp-grok.service` crash-loop, harden Brain ACP isolation and systemd units, fix multi-project bridge attachment labels and capability catalog, sync all 8 harnesses and docs, add `scripts/smoke_test_setup.py` + `tests/test_setup_smoke.py`, and execute the Manager-approved T2 global sync (without restarting session-hosting daemons).

## Manager's Notes

- Manager approved Phase 1.5 brainstorming selection `O1` (fold audit fixes into Task 532, chosen over `O2`/`O3` under tradeoffs `T1`–`T3`).
- Manager already removed global `Environment="COGNITIVE_MODE=manual"` from `~/.config/systemd/user/mcp-brain.service.d/override.conf` and restarted `mcp-brain.service`.
- Manager explicitly requested updating `dumble/AGENTS.md` (tracked outside this repo; no task file created for `dumble`).
- Manager explicitly approved T2 global sync and safe restart of `acp-grok.service` only.

## Phase 1: Live Fix, Brain ACP Isolation, Systemd Units & Bridge

- [x] Fix `scripts/acp-hands.sh` `grok)` case (remove `--agent cognitive-executor`) and update tests (`B-F0`)
- [x] Keep `cursor` excluded from `brain-viewer/acp_bridge.py` `DEFAULT_HARNESSES` with explicit comment + test (`B-F1`)
- [x] Add fail-closed `_agy_brain_env` guard to `brain-viewer/acp_bridge.py` + test (`B-F2`)
- [x] Remove hardcoded NVM Node version path from `services/brain-viewer.service` (`B-F3`)
- [x] Add `WorkingDirectory=%h/.config/opencode/mcp-brain-bridge` to `services/mcp-brain.service` (`B-F4`)
- [x] Resolve multi-project attachment labels against explicit `project_root` in `mcp-brain-bridge/server.py` + test (`B-F5`)
- [x] Add `browser_`, 11 planner tools, and `sprint`/`planner`/`brainstorm` stages to `mcp-brain-bridge/capability.py` (`B-F6`)
- [x] Document `system_prompt_path` and `risk_tier` as ignored legacy kwargs in `mcp-brain-bridge/server.py` (`B-F7`)

## Phase 2: Harness Configs, Skill Sources, Generator & Shell Aliases

- [x] Update `web`/`blowsh` timeouts to `960s`/`960000ms` across `agy`, `grok`, `gemini`, and `opencode` (`A-F2`)
- [x] Upgrade `harnesses/cognitive-lead-opencode/opencode.json.template` to V2 `mcp.servers` schema (`A-F3`)
- [x] Add `[features] cursor_hook_entries = false` to `harnesses/cognitive-lead-grok/config.toml.template` (`A-F4`)
- [x] Update stale `Manual or Automatic` wording in `agy`, `cursor`, `gemini` rules (`A-F5`)
- [x] Remove forbidden `~/.gemini/skills/` references from `GEMINI.md` and `build_antigravity_plugin.py` (`A-F6`)
- [x] Add `--disallowedTools "mcp__*"` to `CLAUDE_LAUNCH_BRAIN_SH` (`A-F7`)
- [x] Allow symlinked `~/.gemini/extensions/cognitive-lead-gemini` in `scripts/shell-aliases.sh` `gemini-brain()` (`A-F8`)
- [x] Update harness READMEs and `build_antigravity_plugin.py` docstring (`25` -> `27`, `8109 browser`, paths) (`A-F9`)
- [x] Update `skill-templates/code-search/SKILL.md` (`C-F4`) and `skill-templates/brain-orchestration/SKILL.md` (`C-F9`)
- [x] Regenerate and validate all 8 harnesses (`build_antigravity_plugin.py`, `--check`, `agy plugin validate --strict`)

## Phase 3: Docs & Living Folder Docs Sync

- [x] Update `LLM.txt` relay-mode cutover (`A-F1`/`C-F1`) and U3 web-shell checklist (`A-F10`)
- [x] Update `docs/zed-acp.md`, `brain-viewer/README.md` (`C-F2`), `docs/conventions.md` (`C-F3`), `README.md` (`19 tools`, `C-F5`), `docs/services.md` (`C-F7`), `docs/setup.md` (`C-F8`), `agents/README.md`, `services/README.md`, `tests/README.md` (`C-F10`)
- [x] Append dated ADRs to `scripts/DECISIONS.md`, `services/DECISIONS.md`, `mcp-brain-bridge/DECISIONS.md`, and `brain-viewer/DECISIONS.md`

## Phase 4: Unified Smoke Suite & Coverage

- [x] Create `scripts/smoke_test_setup.py` (stdlib-only, injectable runners, `--offline`, `--with-pytest`, `--json`)
- [x] Create `tests/test_setup_smoke.py` (`D-G3`, `D-G4`, `D-G6`)
- [x] Extend `scripts/check_docs_sync.py` `TEXT_SUFFIXES` with `.sh` and `.service` (`D-G5`)
- [x] Document `smoke_test_setup.py` in `scripts/README.md` and `tests/test_setup_smoke.py` in `tests/README.md`

## Phase 5: Manager-Approved T2 Safe Global Sync & Live Verification

- [x] Sync `scripts/`, systemd user units, `mcp-brain-bridge/{server,capability}.py`, `agy plugin install`, OpenCode/Cursor/Grok/Gemini global installs (without `~/.gemini/skills/` or touching `override.conf`/secrets)
- [x] Restart `acp-grok.service` only (`ActiveState=active`, `SubState=running`, `NRestarts=0`)
- [x] Run live `python3 scripts/smoke_test_setup.py` (`85/85 passed`, exit `0`)

## QA Hotfix Round 1

- [x] V1: Restrict `_agy_brain_env` zero-tool verification to YAML frontmatter (`_extract_yaml_frontmatter`) + spoofing negative test
- [x] V2: Harden `scripts/smoke_test_setup.py` (`try/except` in `check_harnesses`, `sub == "running"` in `check_systemd_units`, symlink-first + comment-aware `check_relay_hygiene`, `os.X_OK` check, `check_brain_viewer_unit_path`)
- [x] V3: Resolve `node` and `gemini` under `services/brain-viewer.service`'s stripped PATH via non-version-pinned symlinks `~/.local/bin/{node,gemini}` (verified all 5 binaries resolve under `env -i PATH=...`)
- [x] V4: Finish omitted doc updates in `LLM.txt`, `docs/setup.md`, `docs/brain-bridge.md`, `docs/antigravity.md`, and `docs/cursor.md`
- [x] V5: Add negative/boundary tests in `tests/test_brain_capability.py`, `tests/test_brain_diff_attach.py`, and `tests/test_setup_smoke.py`

## Local TODOs

- [x] Audit `skill-templates/governance/templates/audit.md` and sibling home projects' `AGENTS.md` files
- [x] Reopen Task 532 to `tasks/in-progress/` and load policy memories
- [x] Complete Phases 1–5
- [x] Update `CHANGELOG.md` via Parse-Then-Append
- [x] Record full `pytest` verification evidence and finalize QA transition

## Acceptance Criteria

- [x] `AGENTS.md` allows each project to select `"manual"` or `"relay"` in its own `.opencode/cognitive-mode.json` without requiring a global `override.conf`
- [x] `.opencode/cognitive-mode.json` is set to `"mode": "relay"`
- [x] `tests/test_prompt_sync.py` accepts `"manual"` or `"relay"` as valid committed values
- [x] Live `acp-grok.service` crash-loop is fixed (`ActiveState=active`, `SubState=running`, `NRestarts=0`, zero `--agent` errors)
- [x] Brain ACP isolation (`_agy_brain_env`, `cursor` exclusion) and systemd units (`WorkingDirectory`, no NVM pin) pass tests
- [x] Multi-project bridge labels resolve against explicit `project_root` and `capability.py` includes `browser_`, planner tools, and missing stages
- [x] All 8 harnesses regenerated and validated (`248` files, `--check` and `agy plugin validate --strict` green)
- [x] `python3 scripts/smoke_test_setup.py` passes live (`85/85`, exit `0`)
- [x] Full pytest suite (`tests/` + `mcp-lint-server/tests/`) passes with exit code `0`

## Verification Evidence

- **Test command:** `python3 scripts/smoke_test_setup.py`
- **Expected result:** All offline and live host checks pass with exit code `0`
- **Actual result:** `Summary: 90/90 passed` (all 15 systemd units `ActiveState=active SubState=running NRestarts=0 Result=success`, all 9 loopback ports listening, relay token `0o600`, all 5 `unit_path.brain_viewer.*` checks passing under stripped systemd `PATH`, all 5 active CLIs & ACP dry-runs green, `check_docs_sync.py`, `build_antigravity_plugin.py --check`, `assemble_system_prompt.py --check`, `bash -n`)
- **Exit code:** `0`

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/ mcp-lint-server/tests/ -q`
- **Expected result:** All tests pass with exit code `0`
- **Actual result:** `1041 passed, 175 warnings in 250.91s (0:04:10)` (fresh full run after all QA Hotfix Round 1 edits V1–V5)
- **Exit code:** `0`

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Switching HQ's committed `.opencode/cognitive-mode.json` to `"relay"` enables `brain_turn` relay calls whenever `COGNITIVE_MODE` is unset globally; host sync updated `mcp-brain-bridge` and systemd unit files on disk without restarting session-hosting daemons.
- **Rollback plan:** Revert Task 532 files in git, re-run `scripts/build_antigravity_plugin.py`, and re-sync host units/scripts if rollback is desired.

---

## Execution Log & Reasoning

- Loaded required memories: `architecture/cross-harness-brain-mcp-audit-2026-12-21`, `opencode_config/opencode-v2-policy`, `workflows/codemode-policy`, `workflows/global-install-upgrade`.
- Scheduled Task 532 via Planner MCP (`4h`, `2026-12-29`).
- Fixed `acp-grok.service` crash-loop (12,118 restarts) by removing `--agent cognitive-executor` from `scripts/acp-hands.sh` `grok)` arm; restarted ONLY `acp-grok.service` after global sync and verified `ActiveState=active SubState=running NRestarts=0 Result=success`.
- Note for Manager after Task 532 closure: `mcp-brain.service` and `brain-viewer.service` unit/code files were synced to disk but intentionally NOT restarted mid-turn. Restart them from the host shell after closure to pick up `WorkingDirectory=`, the dynamic Node PATH, `server.py` multi-project label fix, and `capability.py` updates.
- Caught and fixed two real issues found by our new `scripts/smoke_test_setup.py` on its first run: (1) `GEMINI.md` negation phrase matched naive substring check, updated check to verify `Extension \`skills/\` only` and absence of `Extension skills +`; (2) `services/windows/mcp-singleton-template.xml` declares `UTF-16` on a UTF-8 file for Windows `schtasks` compatibility, normalized during ElementTree parse without breaking the template header.
- Verified `skill-templates/governance/templates/audit.md` line 12 already ignores `.opencode/cognitive-mode.json` as deliberate agent tooling.
- Updated `dumble/AGENTS.md` directly per Manager request (no task file created for `dumble`).
- Unstaged stale pre-reopen `tasks/qa/532-per-project-relay-mode-rule.md` index entry via `unstage_files`.
- QA Hotfix Round 1 (`hoff_4e22b8a5cd31`) proof for V3 stripped PATH: before symlinks, `env -i HOME="$HOME" PATH="$HOME/.local/bin:$HOME/.opencode/bin:/usr/local/bin:/usr/bin:/bin"` reported `gemini=MISSING`, `node=MISSING`; after creating non-version-pinned symlinks `~/.local/bin/{node,gemini}` pointing to the installed NVM binaries, all 5 resolved (`opencode`, `agy`, `grok`, `gemini`, `node`).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/cognitive-mode.json b/.opencode/cognitive-mode.json
index e13d187..efcbfc8 100644
--- a/.opencode/cognitive-mode.json
+++ b/.opencode/cognitive-mode.json
@@ -1,4 +1,4 @@
 {
-  "mode": "manual",
-  "reason": "Manual courier mode is the git default; set mode to relay or COGNITIVE_MODE=relay to enable brain_turn. Legacy automatic fails closed to manual."
+  "mode": "relay",
+  "reason": "Per-project relay mode enabled for cognitive-lead-hq; COGNITIVE_MODE overrides if set. Legacy automatic fails closed to manual."
 }
diff --git a/AGENTS.md b/AGENTS.md
index 7244586..7c23222 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -140,7 +140,7 @@ At the start of every task, you MUST call `search_memory` or `list_namespaces` t
 ## 🛑 BRAIN BRIDGE

 - Multi-project root resolution: always pass `project_root` (or set `BRAIN_PROJECT_ROOT` per project launch) when more than one project is active; a bridge log line about falling back to the install dir is a defect report, not a warning to ignore.
-- The code-backed switch in `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` overrides) returns a `MODE_LOCKED_MANUAL` REPORT and disables `brain_turn` while `manual` is active. Set the config to `relay` (`COGNITIVE_MODE=relay`) to enable the bridge. Legacy `automatic` fails closed to `manual`. HQ keeps the committed `.opencode/cognitive-mode.json` at `"manual"` and uses `COGNITIVE_MODE=relay` in `mcp-brain.service.d/override.conf` when relay cutover is required.
+- The code-backed switch in `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` overrides) returns a `MODE_LOCKED_MANUAL` REPORT and disables `brain_turn` while `manual` is active. Set the config to `relay` (`COGNITIVE_MODE=relay`) to enable the bridge. Legacy `automatic` fails closed to `manual`. Each project selects `manual` or `relay` in its own `.opencode/cognitive-mode.json` (leave `COGNITIVE_MODE` unset globally unless overriding all projects).

 ## 🛑 MANDATORY END-OF-TASK SEQUENCE

diff --git a/CHANGELOG.md b/CHANGELOG.md
index c58c192..db4d1fc 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -12,6 +12,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- Enabled per-project relay mode for `cognitive-lead-hq` and folded the full setup/harness/ACP/docs/smoke-test audit fixes: removed the `AGENTS.md` manual-only `override.conf` rule, set `.opencode/cognitive-mode.json` to `"mode": "relay"`, updated `test_cognitive_mode_config_is_manual_by_default`, fixed the live `acp-grok.service` crash-loop by dropping `--agent` from `scripts/acp-hands.sh` (verified `ActiveState=active`, `NRestarts=0` after 12,118 restarts), added fail-closed `_agy_brain_env` and explicit `cursor` exclusion test in `brain-viewer/acp_bridge.py`, fixed `services/brain-viewer.service` NVM pin and `services/mcp-brain.service` `WorkingDirectory`, resolved multi-project attachment labels against explicit `project_root` in `mcp-brain-bridge/server.py`, updated `capability.py` (`browser_`, 11 planner tools, 3 missing stages), fixed `web`/`blowsh` 960s timeouts across harnesses, upgraded OpenCode template to V2 `mcp.servers`, added `[features] cursor_hook_entries = false` to Grok template, added `--disallowedTools "mcp__*"` to Claude Brain launcher, fixed symlinked Gemini extension lookup in `scripts/shell-aliases.sh`, removed stale `automatic` and `~/.gemini/skills/` references, regenerated all 8 harnesses, synced `LLM.txt`/docs/`DECISIONS.md`, extended `scripts/check_docs_sync.py` to scan `.sh`/`.service`, added `scripts/smoke_test_setup.py` + `tests/test_setup_smoke.py`, and executed Manager-approved T2 global sync (Task 532).
 - Strictly separated Manual Mode from Relay Mode in `agents/cognitive-executor.md` and `agents/README.md`: inbox handoff pointers (`tasks/.relay/inbox/*.xml`) apply only when Relay Mode is explicitly enabled via `.opencode/cognitive-mode.json` (`"mode": "relay"`) or `COGNITIVE_MODE=relay`, and never override `manual` mode. Regenerated all 8 harness bundles, synced global installs, switched global `mcp-brain.service` override and all local projects (`apex`, `hesab-ketab`, alongside existing `manual` HQ, `dumble`, and `vpn-split-exit`) to `manual`, and cleaned stale `.relay/inbox/*.xml` runtime artifacts (Task 531).
 - Summarized large generated diffs on Brain QA and Relay attach in `mcp-brain-bridge`: lockfiles, generated `harnesses/` copies, and `R098`-`R100` `tasks/archive/` renames now attach as compact `--name-status` / `--stat` lines with 16-hex raw section digests, while hand-authored code, doc, and test hunks stay verbatim and the on-disk Factual Git Diff is unchanged. `BRAIN_DIFF_SUMMARIZE_GENERATED=0` restores the raw attach (Task 525).
 - Deduplicated unchanged QA-to-review relay payloads in `mcp-brain-bridge`: after `QA_PASSED` in the same Brain session, a Code Reviewer turn sends compact hash-match references for an unchanged diff, task file, and `context_paths`, while the real 32-hex `diff_hash` still reaches `/relay/ack`. Full re-attach happens on a diff or file edit, session or ACP switch, compaction or usage drop, prior truncation, rejected QA, corrupt state, or `force_attach` / `BRAIN_RELAY_FORCE_ATTACH` (Task 528).
diff --git a/LLM.txt b/LLM.txt
index cda6d06..0de3b6a 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -167,8 +167,8 @@ cp -r /tmp/cognitive-lead-hq/mcp-planner-server/static/. \
    ~/.config/opencode/mcp-planner-server/static/
 chmod +x ~/.config/opencode/mcp-planner-server/server.py

-# zen-bridge: the gateway sidecar the Brain calls as its provider. Source only —
-# it is stdlib-only, so the venv has nothing to install (built in §7.5).
+# zen-bridge: optional loopback gateway sidecar (retired from brain_turn relay path).
+# Built with uv sync --frozen below/in §7.5.
 cp /tmp/cognitive-lead-hq/zen-bridge/{proxy.py,pyproject.toml,uv.lock,README.md,DECISIONS.md} \
    ~/.config/opencode/zen-bridge/
 chmod +x ~/.config/opencode/zen-bridge/proxy.py
@@ -420,13 +420,13 @@ The `cli.json` `plugins` entry enables the todolist TUI sidebar strip.

 **Important:** Replace `$HOME` with the actual absolute path resolved in Step 3 (e.g., `/home/alice` or `/Users/alice`). This is critical — MCP servers will NOT work with relative paths or `~` in the global config because OpenCode may be invoked from any working directory.

-**Launch form + credentials:** no session spawns servers anymore — the 8 MCP singletons plus the `zen-bridge` gateway sidecar run as supervised services on `127.0.0.1:8101-8109` and `:8081` (started in Step 7.5, full map in `docs/services.md`), and the config above only points at them via `type: "remote"`. The old per-session stdio storm (and its `mcp connect failed: Request timed out` failures, ~200/day before the 2026-09-29 singleton fix) is gone by construction. The Brain timeout ladder is `ZEN_BRIDGE_UPSTREAM_TIMEOUT=900s` ≤ `BRAIN_HTTP_READ_TIMEOUT=960s` ≤ the MCP client execution timeout (`1500000ms`). The bridge does not retry, so there is no outer deadline to keep above them. Keep `BRAIN_REASONING_EFFORT=medium` for normal Brain turns; use `xhigh` only when deeper reasoning is required. Credentials (`BRAIN_*`, `TELEGRAM_*`) are **not** in the OpenCode config: each server self-loads `.env` at import, in order `<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env`, never overriding real process env. For the global install that effective file is **`~/.config/opencode/.env`** (seeded in Step 5, `chmod 600`); for servers run straight from the repo it is the repo-root `.env`. The systemd/launchd/Windows units therefore need **no** `EnvironmentFile=` for these keys. Telegram prerequisites (clone + `uv sync` + `.env` + allowed-root dirs) are still installed per §7.6 — only the launch moved into the `mcp-telegram` service.
+**Launch form + credentials:** no session spawns servers anymore — the 8 MCP singletons run as supervised services on `127.0.0.1:8101-8103, 8105-8109` (plus `brain-viewer` on `:8110` and optional `zen-bridge` on `:8081`, started in Step 7.5, full map in `docs/services.md`), and the config above only points at them via `type: "remote"`. The old per-session stdio storm is gone by construction. Relay turns use `BRAIN_VIEWER_URL` (`http://127.0.0.1:8110`), `BRAIN_VIEWER_TOKEN_FILE` (`~/.config/opencode/brain-viewer-relay.token`, mode `0600`), and `BRAIN_RELAY_TIMEOUT_S=900` (keep client execution timeout above it, e.g. `1800000ms`). Credentials (`BRAIN_*`, `TELEGRAM_*`) are **not** in the OpenCode config: each server self-loads `.env` at import, in order `<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env`, never overriding real process env. For the global install that effective file is **`~/.config/opencode/.env`** (seeded in Step 5, `chmod 600`); for servers run straight from the repo it is the repo-root `.env`. Telegram prerequisites (clone + `uv sync` + `.env` + allowed-root dirs) are still installed per §7.6 — only the launch moved into the `mcp-telegram` service.

 **QA/review run through the bridge:** the Hands calls `brain_turn` with the instruction + task file (see the Bridge section in `agents/cognitive-executor.md`); history continues under the active session thread (ambient `OPENCODE_SESSION_ID` auto-detection). No per-persona commands or learning stores.

 > **Project vs Global `opencode.json` (full V2, 2026-10-01):** The **repo's** `opencode.json` (committed) carries **no `mcp` section at all** — all 8 MCP servers live in the **global** `~/.config/opencode/opencode.json` (created here) under `mcp.servers` as `type: "remote"` loopback URLs (identical for every user — no per-machine paths). New installations and `global-install-upgrade` (Step 5 in `.opencode/memory/workflows/global-install-upgrade.md`) must keep this split — `diff` of repo vs global `opencode.json` will always differ (repo has no `mcp`, global has 8 remote entries) by design; verify global shows 8 `127.0.0.1:810*/mcp` URLs (8101 lint, 8102 context, 8103 memory, 8105 brain, 8106 telegram, 8107 blowsh, 8108 planner, 8109 browser — there is no 8104 entry, the decision server was retired).

-**Telegram is optional but auto-configured:** the entry above points at `~/.config/opencode/mcp-telegram-server` (installed in the opencode config dir per global-install-upgrade, absolute path required) with three allowed roots (`/tmp/telegram-mcp` for temp state + `~/.config/opencode/mcp-telegram-server/downloads` for exported media + `$HOME` so home files upload). If you cloned elsewhere, update the venv-python path, the `main.py` path and the trailing roots — keep them inside `$HOME` or `/tmp` and ensure `telegram_download_media` can write there. The server is installed in Step 7.6 even before you have API credentials; it stays idle (no `TELEGRAM_SESSION_STRING`) until you finish 7.6. For Docker blowsh no host binary is needed — pull the auto-built `ghcr.io/mokhtarabadi/blowsh-mcp:latest` per Step 7.6 and run it with direct egress by default; when a proxy is needed, set the generic `PROXY_TYPE` / `PROXY_HOST` / `PROXY_PORT` / `PROXY_BYPASS` variables to any HTTP proxy you operate.
+**Telegram is optional and runs as streamable HTTP (`127.0.0.1:8106/mcp`):** the `mcp-telegram` systemd service runs from `~/.config/opencode/mcp-telegram-server` with three allowed roots (`/tmp/telegram-mcp` for temp state + `~/.config/opencode/mcp-telegram-server/downloads` for exported media + `$HOME` so home files upload). The server is installed in Step 7.6 even before you have API credentials; it stays idle (no `TELEGRAM_SESSION_STRING`) until you finish 7.6. For Docker blowsh no host binary is needed — pull the auto-built `ghcr.io/mokhtarabadi/blowsh-mcp:latest` per Step 7.6 and run it with direct egress by default; when a proxy is needed, set the generic `PROXY_TYPE` / `PROXY_HOST` / `PROXY_PORT` / `PROXY_BYPASS` variables to any HTTP proxy you operate.

 ---

@@ -475,9 +475,8 @@ for s in lint context memory brain telegram planner browser; do
   systemctl --user enable --now mcp-$s
 done

-# zen-bridge: the Brain's provider hop. Build its venv with uv (no deps) and
-# start it BEFORE the brain, so the first brain_turn does not race the port.
-cd ~/.config/opencode/zen-bridge && uv venv .venv
+# zen-bridge: optional loopback gateway sidecar. Sync its venv with uv before starting.
+cd ~/.config/opencode/zen-bridge && uv sync --frozen
 systemctl --user enable --now zen-bridge
 curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8081/health   # 200

@@ -1003,17 +1002,13 @@ After completing all steps, verify:
 - [ ] (optional) Bash launchers: `~/.bash_aliases` sources `scripts/shell-aliases.sh`. Interactive `agy` and `agy acp` inject `--agent cognitive-executor`. Interactive `grok` and `grok agent` inject `--agent cognitive-executor`. `oc-hands` is `opencode` (`default_agent` is `cognitive-executor`). Other subcommands pass through. Prompt-only Brain launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) resolve under `CL_DRY_RUN=1` with `cognitive-brain` selected and no auto-approve flags; `~/.config/opencode/agents/` keeps only the two Hands agents while `~/.config/opencode-brain/` holds the isolated Brain profile (`default_agent` set to `cognitive-brain`).
 - [ ] `/tmp/cognitive-lead-hq` no longer exists
 - [ ] `docker pull ghcr.io/mokhtarabadi/blowsh-mcp:latest` succeeds (or `docker` not installed → blowsh stays disabled, document it); `blowsh-singleton` runs and returns a Cloudflare trace through `fetch_web` (direct exit unless you configured a proxy; see `docs/blowsh-proxy-options.md`)
-- [ ] `~/.config/opencode/mcp-telegram-server/main.py` exists if telegram enabled (`ls $HOME/.config/opencode/mcp-telegram-server/main.py`); otherwise server stays `enabled:false` and no crash
+- [ ] `~/.config/opencode/mcp-telegram-server/main.py` exists if telegram enabled (`ls $HOME/.config/opencode/mcp-telegram-server/main.py`); otherwise server stays `disabled: true` and no crash
 - [ ] Telegram smoke check (only if `TELEGRAM_SESSION_STRING` set): `telegram_get_messages` or `list_accounts` returns without `No Telegram session configured`
 - [ ] `.env` is seeded (repo-root `.env` for CLI runs and `~/.config/opencode/.env` for the singleton services; `chmod 600`) — verify `grep -c BRAIN_VIEWER_URL .env ~/.config/opencode/.env`
 - [ ] `docs/telegram-setup.md` exists and is linked from `README.md` and this file
-- [ ] Start each local MCP server to verify it launches without errors (direct venv form):
+- [ ] Verify all supervised systemd user units are active (do NOT launch background `&` duplicates):
   ```bash
-  ~/.config/opencode/mcp-context-server/.venv/bin/python ~/.config/opencode/mcp-context-server/server.py &
-  ~/.config/opencode/mcp-memory-server/.venv/bin/python ~/.config/opencode/mcp-memory-server/server.py &
-  ~/.config/opencode/mcp-lint-server/.venv/bin/python ~/.config/opencode/mcp-lint-server/server.py &
-  ~/.config/opencode/mcp-brain-bridge/.venv/bin/python ~/.config/opencode/mcp-brain-bridge/server.py &
-  ~/.config/opencode/mcp-planner-server/.venv/bin/python ~/.config/opencode/mcp-planner-server/server.py &
+  systemctl --user is-active mcp-context mcp-memory mcp-lint mcp-brain mcp-planner mcp-browser brain-viewer
   ```

 ---
@@ -1152,7 +1147,7 @@ fi

 If the live container already uses proxy env, recreate it with those same `PROXY_*` values instead of `PROXY_TYPE=none`.

-`brain-viewer` and `web-shell` execute from the permanent checkout. Preserve `~/.local/state/brain-viewer/acp-chat.sqlite` and `~/.config/brain-viewer/env`. If `brain-viewer/.venv` exists, run `uv sync --frozen` there. Confirm these files are present in the permanent clone: `scripts/web-shell.sh`, `scripts/web-shell-proxy.py`, `scripts/web-shell-osc52.js`, `scripts/web-shell-mobile.js`, `scripts/web-shell-sidebar.js`, `scripts/web-shell-filelinks.js`, `scripts/web-shell-notify.js`, and `scripts/web-shell-reconnect.js`. Preserve `~/.config/web-shell/env` and `~/.config/opencode/brain-viewer-relay.token` (`0600`).
+`brain-viewer` and `web-shell` execute from the permanent checkout. Preserve `~/.local/state/brain-viewer/acp-chat.sqlite` and `~/.config/brain-viewer/env`. If `brain-viewer/.venv` exists, run `uv sync --frozen` there. Confirm these files are present in the permanent clone: `scripts/web-shell.sh`, `scripts/web-shell-proxy.py`, `scripts/web-shell-osc52.js`, `scripts/web-shell-mobile.js`, `scripts/web-shell-sidebar.js`, `scripts/web-shell-filelinks.js`, `scripts/web-shell-notify.js`, `scripts/web-shell-reconnect.js`, `scripts/web-shell-rtl.js`, `scripts/web-shell-tmux-restore.sh`, and `scripts/web-shell.tmux.conf`. Preserve `~/.config/web-shell/env` and `~/.config/opencode/brain-viewer-relay.token` (`0600`).

 ### U4. Zero-Leftover Skills, Agents, and Prompts

@@ -1286,7 +1281,7 @@ Wait two seconds after the restart block so U8 health checks do not race unit st

 Copying a unit file must not replace `~/.config/systemd/user/*.service.d/override.conf`.

-Relay-mode cutover: inspect `mcp-brain.service.d/override.conf` because `COGNITIVE_MODE` wins over `.opencode/cognitive-mode.json`. Keep `cognitive-lead-hq/.opencode/cognitive-mode.json` at `"manual"` and set `COGNITIVE_MODE=relay` in that override for HQ, or set `"mode": "relay"` in a downstream project's `.opencode/cognitive-mode.json`. Mint `~/.config/opencode/brain-viewer-relay.token` (`0600`) if it is missing.
+Relay-mode cutover: inspect `mcp-brain.service.d/override.conf` because `COGNITIVE_MODE` wins over `.opencode/cognitive-mode.json`. Each project selects `"manual"` or `"relay"` in its own `.opencode/cognitive-mode.json` (leave `COGNITIVE_MODE` unset globally unless overriding all projects). Mint `~/.config/opencode/brain-viewer-relay.token` (`0600`) if it is missing.

 Restart non-self `acp-*` daemons only. Do not restart the ACP daemon that is executing this upgrade, and do not restart the OpenCode editor mid-turn. After the file sync, ask the Manager to restart OpenCode and the self ACP daemon, then hard-reload web UIs with `Ctrl+Shift+R`.

diff --git a/README.md b/README.md
index 7fed2a1..8005cfa 100644
--- a/README.md
+++ b/README.md
@@ -79,7 +79,7 @@ cognitive-lead-hq/
 ├── mcp-brain-bridge/       # Brain turn MCP server (:8105)
 ├── mcp-browser-server/     # Local headless Chromium UI/a11y QA MCP (:8109)
 ├── mcp-common/             # Shared stdlib .env & configuration utilities
-├── mcp-context-server/     # AST/tree-sitter graph, hybrid fastembed+RRF, 16 tools (:8102)
+├── mcp-context-server/     # AST/tree-sitter graph, hybrid fastembed+RRF, 19 tools (:8102)
 ├── mcp-lint-server/        # Task file & Markdown linting MCP (:8101)
 ├── mcp-memory-server/      # Persistent project memory shards MCP (:8103)
 ├── mcp-planner-server/     # Kanban capacity & QA-budget MCP + dashboard (:8108)
diff --git a/agents/README.md b/agents/README.md
index 5bb03d5..75c7036 100644
--- a/agents/README.md
+++ b/agents/README.md
@@ -16,9 +16,9 @@ Defines the two OpenCode agent personas for the Cognitive Lead HQ: primary execu
 - Plan approval surface: an approval question is only valid after the full plan body is visible in the same turn, and the question payload repeats it. A bare "Approve the plan?" ask is a protocol bug.
 - Brain results cross into the transcript whole: `status`, `output`, `xml_blocks` and diagnostic/`truncated` fields are never sliced, field-shaped or summarized on return. Size is managed before the call (`compact_context`, leaner prompt, `include_bundle=false`), never after.
 - Discovery-fed grounding: a retry without verbatim code or `context_paths` predicts its own second `missing_context` — prose-only fed-context is a protocol violation.
-- Context-Paths manifest invariant (Automatic Mode only): every discovery report ends with a machine-readable `### Context Manifest` (`Tree:` line followed by `Context-Paths:` with `#Lstart-end` slices) that the executor feeds directly into `brain_turn(context_paths=[...])`. The tree report is persisted at depth 3 or deeper, capped at 400 entries, and its path is the first line of the manifest. Turn classes (A/B/C) determine map depth: Class A (plan/implementation) requires full graph+tree+manifest, Class B (review/verdict) requires diff-scoped manifest, Class C (control) is exempt. In Manual Mode no manifest is emitted: discovery compiles one self-contained `context-reports/*.md` file via `read_source_files` and returns only that path line.
+- Context-Paths manifest invariant (Relay Mode only): every discovery report ends with a machine-readable `### Context Manifest` (`Tree:` line followed by `Context-Paths:` with `#Lstart-end` slices) that the executor feeds directly into `brain_turn(context_paths=[...])`. The tree report is persisted at depth 3 or deeper, capped at 400 entries, and its path is the first line of the manifest. Turn classes (A/B/C) determine map depth: Class A (plan/implementation) requires full graph+tree+manifest, Class B (review/verdict) requires diff-scoped manifest, Class C (control) is exempt. In Manual Mode no manifest is emitted: discovery compiles one self-contained `context-reports/*.md` file via `read_source_files` and returns only that path line.
 - Code Mode execution standard: all MCP servers run under `codemode: true`; every tool call routes through `execute` as `tools.<server>.<tool>` with `project_root` on each call, and `brain_turn` results return whole.
-- Manager-facing output contract: plain, technical English Markdown (flat bullets/tables for 3+ parallel items); OpenChamber and OpenUI are retired.
+- Manager-facing output contract: plain, technical English Markdown (flat bullets/tables for 3+ parallel items); OpenChamber is retired (OpenUI remains an active skill and renderer).
 - Always-English hard gate: the executor thinks, logs, and replies only in simple technical English, never mirrors non-English input, and loads `prompt-refactor` first for non-English, mixed-language, voice-dictated, or raw informal direct messages. Standalone English approval literals bypass that gate unmodified. This contract ships in every generated harness executor copy.
 - Relay protocol: in `relay` mode the executor reads provenance-locked inbox pointers under `tasks/.relay/inbox/`, prepends `Handoff-ID:` on follow-up `brain_turn` calls, and stops on `RELAY_PAUSED`, `RELAY_APPROVAL_REQUIRED`, or `HUMAN_GATE_REQUIRED`. A Relay rule-violation halt does not execute the violating step. It forwards the exact warning through `brain_turn(include_diff=False, context_paths=[])` and then follows `hands_action`. Manual Mode and Relay Mode are strictly separated: inbox pointers apply only when `.opencode/cognitive-mode.json` is `relay` or `COGNITIVE_MODE=relay`, and never override `manual`. After QA transition in `relay` mode, Hands chains QA and Code Review through `brain_turn` without asking the Manager to copy-paste, and falls back to Manual Mode only when `brain_turn` returns `MODE_LOCKED_MANUAL`. Agent prose names Brain ACP Chat and never couples to the viewer package name.
 - Relay human-gate idle: on a Relay human gate, Hands prints one idle status line and waits for the next Brain ACP Chat inbox pointer. It does not call the shell `question` tool or relay a terminal approval. The legacy review-approval question-tool section stays scoped away from relay mode.
diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index 587f452..071a27a 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,12 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-29] ADR-028: Fail-closed `_agy_brain_env` guard and explicit `cursor` exclusion
+
+- **Context:** `DEFAULT_HARNESSES` launched `agy acp --agent cognitive-brain --stdio` without checking that the zero-tool agent definition exists and enforces `tools: []` + `excludeDefaultComponents: true`. Meanwhile `cursor` remained absent from `DEFAULT_HARNESSES` without an inline security comment or test.
+- **Decision:** Add `_agy_brain_env` as `env_builder` on the `agy` `HarnessSpec` (fails closed when missing or non-zero-tool). Keep `cursor-agent acp` excluded from `DEFAULT_HARNESSES` until server-side tool disabling exists, documented inline and pinned by unit tests.
+- **Consequences:** `agy` Brain sessions cannot silently boot with tools enabled, and `cursor` exclusion is explicit and regression-tested.
+- **Rollback:** Remove `_agy_brain_env` from `HarnessSpec(id="agy", ...)` and drop the corresponding tests in `tests/test_brain_viewer.py`.
+
 ## [2026-12-28] ADR-027: Bearer inbox-only relay export and idempotent handoff reuse

 - **Context:** Bearer `/relay/export` always delivered through the session Hands target, so a waiting `brain_turn` could paste a second Hands pointer. A retry of the same assistant message also minted a new `hoff_*.xml` and incremented `auto_hotfix_rounds` again.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index 5f81533..a802fb9 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -22,7 +22,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - **Zero-tool Brain:** `BrainAcpClient.request_permission` always returns `DeniedOutcome(outcome="cancelled")`, `read_text_file` / `write_text_file` / `create_terminal` raise `method_not_found`, and `new_session` passes `mcp_servers=[]`.
 - **Auth fails closed:** Missing `planner-users.json` or `auth_enabled: false` rejects every login, and disabling a user revokes live cookies, Bearer tokens whose `created_by` is inactive, and SSE streams immediately. Cookie mutations require same-origin CSRF. Loopback Bearer tokens fail closed on forwarded proxy headers, missing scopes, and revocation. Implementation and closure XML export fail closed without the exact Manager approval literals.
 - **Relay inbox isolation:** `tasks/.relay/` is gitignored. Inbox writes refuse symlink path components, stay under the bound `project_root`, and never auto-execute Hands XML from the chat UI. tmux delivery pastes only the one-line inbox pointer after pane verification, and degrades to `inbox_fallback` instead of typing raw XML. Provenance-blocked auto-delivery logs `relay auto-delivery blocked` and publishes `relay_gate` with a `reason`. A delivery exception logs `relay auto-delivery failed` and publishes `relay_gate` with the delivery error as both the gate label suffix and `reason`. Logs never include secrets, tokens, cookies, or raw XML.
-- **No MCP surface:** `/mcp` returns `404`. Automated Brain turns exist only via `brain_turn` when `COGNITIVE_MODE=automatic`.
+- **No MCP surface:** `/mcp` returns `404`. Automated Brain turns exist only via `brain_turn` when Relay Mode is enabled (`.opencode/cognitive-mode.json` `"mode": "relay"` or `COGNITIVE_MODE=relay`). Legacy `automatic` fails closed to `manual`.
 - **Launch dependencies and stop budget:** `uv run` and `services/brain-viewer.service` must pass `--with 'httpx>=0.27'` because `telegram_notifier.py` imports `httpx`. The user unit sets `TimeoutStopSec=10` so systemd waits for the graceful SSE stop instead of the default stop timeout.

 ## UI Notes
diff --git a/brain-viewer/acp_bridge.py b/brain-viewer/acp_bridge.py
index 2171d45..8e2c149 100644
--- a/brain-viewer/acp_bridge.py
+++ b/brain-viewer/acp_bridge.py
@@ -5,6 +5,7 @@ from __future__ import annotations

 import asyncio
 import os
+import re
 import shutil
 from contextlib import AsyncExitStack
 from dataclasses import dataclass, field
@@ -401,12 +402,72 @@ def _grok_brain_env(repo_root: Path) -> dict[str, str]:
     return env


+def _extract_yaml_frontmatter(text: str) -> str:
+    """Return the leading YAML frontmatter block, or empty string if absent.
+
+    Restricting zero-tool verification to frontmatter prevents prompt-body text
+    or YAML comments from spoofing ``tools: []`` or ``excludeDefaultComponents: true``.
+    """
+    lines = text.splitlines()
+    if not lines or lines[0].strip() != "---":
+        return ""
+    for idx in range(1, len(lines)):
+        if lines[idx].strip() == "---":
+            return "\n".join(lines[1:idx])
+    return ""
+
+
+def _agy_brain_env(repo_root: Path) -> dict[str, str]:
+    """Verify a clean zero-tool Antigravity cognitive-brain agent exists; fail closed otherwise.
+
+    Checks the installed Antigravity plugin agent first, then the repo's
+    generated bundle, and requires both ``tools: []`` and
+    ``excludeDefaultComponents: true`` before spawning ``agy acp``.
+    """
+    candidates = (
+        Path.home()
+        / ".gemini"
+        / "config"
+        / "plugins"
+        / "cognitive-lead"
+        / "agents"
+        / "cognitive-brain.md",
+        repo_root / "harnesses" / "cognitive-lead-agy" / "agents" / "cognitive-brain.md",
+    )
+    chosen = next((p for p in candidates if p.is_file()), None)
+    if chosen is None:
+        raise RuntimeError(
+            "Zero-tool Antigravity cognitive-brain agent not found; "
+            "install harnesses/cognitive-lead-agy via `agy plugin install` before launching agy ACP."
+        )
+    text = chosen.read_text(encoding="utf-8")
+    frontmatter = _extract_yaml_frontmatter(text)
+    has_zero_tools = bool(
+        re.search(r"^\s*tools:\s*\[\s*\]\s*$", frontmatter, re.MULTILINE)
+    )
+    has_exclude_defaults = bool(
+        re.search(
+            r"^\s*excludeDefaultComponents:\s*true\s*$", frontmatter, re.MULTILINE
+        )
+    )
+    if not (has_zero_tools and has_exclude_defaults):
+        raise RuntimeError(
+            f"Antigravity agent at {chosen} is stale or not zero-tool; "
+            "regenerate and reinstall harnesses/cognitive-lead-agy."
+        )
+    return dict(os.environ)
+
+
+# Security invariant: cursor-agent acp remains excluded from DEFAULT_HARNESSES
+# because it lacks verified server-side tool and ~/.cursor/mcp.json disabling
+# for prompt-only Brain sessions. Fail closed rather than exposing tools.
 DEFAULT_HARNESSES: tuple[HarnessSpec, ...] = (
     HarnessSpec(
         id="agy",
         label="Antigravity (cognitive-brain)",
         command="agy",
         args=("acp", "--agent", "cognitive-brain", "--stdio"),
+        env_builder=_agy_brain_env,
     ),
     HarnessSpec(
         id="opencode",
diff --git a/docs/antigravity.md b/docs/antigravity.md
index b68c51e..3b53966 100644
--- a/docs/antigravity.md
+++ b/docs/antigravity.md
@@ -133,7 +133,7 @@ The goal is one repo that installs into OpenCode (`harnesses/cognitive-lead-open

 ## Brain agent (cognitive-brain)

-The Antigravity bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the built manual system prompt (no platform banner inside the prompt body). Its frontmatter selects it as the primary agent (`mainAgent: true`, `subagent: false`), allows no tools (`tools: []`), disables command execution (`commandExecutionPolicy: "off"`), drops MCP and customization inheritance (`inheritMcp: false`, `inheritCustomizations: false`), and removes the default Antigravity prompt sections and default tools (`excludeDefaultComponents: true`), so the manual prompt is the whole system prompt. Launch it through the `agy-brain` shell launcher or with `agy --agent cognitive-brain`; headless probes use `agy --agent cognitive-brain --print --disable-slash-commands --output-format json`.
+The Antigravity bundle ships a prompt-only Brain agent at `agents/cognitive-brain.md`, generated with its body copied verbatim from the unified `system-prompt.md` (no platform banner inside the prompt body). Its frontmatter selects it as the primary agent (`mainAgent: true`, `subagent: false`), allows no tools (`tools: []`), disables command execution (`commandExecutionPolicy: "off"`), drops MCP and customization inheritance (`inheritMcp: false`, `inheritCustomizations: false`), and removes the default Antigravity prompt sections and default tools (`excludeDefaultComponents: true`), so `system-prompt.md` is the whole system prompt. Launch it through the `agy-brain` shell launcher or with `agy --agent cognitive-brain`; headless probes use `agy --agent cognitive-brain --print --disable-slash-commands --output-format json`.

 Declaration audit (verified live on `agy` 1.5.30): the headless stream-json `init` event still declares the full built-in tool catalog, including task management and command execution, through both the workspace-agent route and the workspace-plugin route, even though the definition sets `tools: []`, `commandExecutionPolicy: "off"`, and `excludeDefaultComponents: true`. Upstream reports likewise show `disallowedTools` and `disabledTools` keys being ignored entirely. The generated definition therefore follows the documented contract and the model made zero tool calls during the live probe, but declaration-level zero-tool enforcement is an upstream gap on this version: re-inspect the `init` event after every `agy` upgrade instead of trusting the definition alone. As of 2026-12-21, `agy 1.6.1` is installed; a live re-audit was quota-blocked ("Individual quota reached", reset about 42h52m), so the 1.5.30 findings above remain the last verified evidence.

diff --git a/docs/brain-bridge.md b/docs/brain-bridge.md
index 4c4fc88..479b361 100644
--- a/docs/brain-bridge.md
+++ b/docs/brain-bridge.md
@@ -9,13 +9,11 @@ automation path for Brain turns (QA, review, brainstorm, questions).
    `QA engineer please make the adversarial testing` plus the
    attached task file contents. The prompt MUST open with a one-line
    mode statement because the Brain cannot know which emission shape is
-   live: `MODE: AUTOMATIC (autopilot locked) — emit bare unfenced XML
+   live: `MODE: RELAY (autopilot locked) — emit bare unfenced XML
 only; no copy-paste relay instructions` for a relay turn, `MODE: MANUAL
 (external Brain courier) — emit fenced XML for the Manager` for a courier turn
    (a four-backtick ````xml wrapper when the body carries its
-   own fenced code). The `MODE: MANUAL (supervised approvals)` and
-   `MODE: AUTOMATIC (autopilot locked)` prompt banners describe approval
-   posture; they do not enable the bridge. The code-backed switch in
+   own fenced code). Prompt banners describe approval posture; they do not enable the bridge. The code-backed switch in
    `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` override) decides the
    topology: `manual` returns `MODE_LOCKED_MANUAL` with no relay call,
    legacy `automatic` fails closed to `manual`, and `relay` routes
diff --git a/docs/conventions.md b/docs/conventions.md
index e248f1a..9522bf4 100644
--- a/docs/conventions.md
+++ b/docs/conventions.md
@@ -198,7 +198,7 @@ This repository serves OpenCode, Google Antigravity (`agy`), Cursor (`agent`), G

 - **Generated artifacts (edit ONE place, regenerate the others):** `agents/*.md` and `skill-templates/*/` are the sole editable sources for agent contracts and skills. Never edit generated files inside `harnesses/cognitive-lead*/{agents,skills}/` by hand. `scripts/build_antigravity_plugin.py` enforces globally unique manifest names (`cognitive-lead` for Antigravity, `cognitive-lead-{opencode,cursor,grok,gemini,claude,codex,muse}` for sibling harnesses) via `HARNESS_REGISTRY`. After editing any OpenCode agent or skill template, run `python3 scripts/build_antigravity_plugin.py`, verify `agy plugin validate --strict harnesses/cognitive-lead-agy` and `--check`, and reinstall globally (`agy plugin install`, `~/.cursor/`, `~/.grok/`, `~/.gemini/`) alongside the OpenCode global sync.
 - **Hand-written adapter files (check ALL harnesses on capability changes):** Whenever you add, rename, or remove an MCP server, tool name, permission rule, or hook behavior in `opencode.json` or `agents/*.md`, update the corresponding adapter files for Antigravity (`harnesses/cognitive-lead-agy/`, `~/.gemini/antigravity-cli/settings.json`, `docs/antigravity.md`), Cursor (`harnesses/cognitive-lead-cursor/`, `~/.cursor/`, `docs/cursor.md`), Grok Build (`harnesses/cognitive-lead-grok/`, `~/.grok/`, `docs/grok.md`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`, `~/.gemini/`, `docs/gemini-cli.md`), plus `scripts/shell-aliases.sh` if CLI flags change.
-- **Single-root & plugin boundaries:** Keep `~/.agents/skills/` absent (global skills live in `~/.config/opencode/skills/`, `~/.cursor/skills/`, `~/.grok/skills/`, and `~/.gemini/skills/`). OpenCode's three plugins (`smart-compact`, `opencode-goal-plugin`, `opencode-todolist`) map to native equivalents in Antigravity (`/compact`, `/goal`, `update_steps`), Cursor & Grok (`/compact`, `/goal` `CreateGoal`, `TodoWrite`), and Gemini CLI (`/compress`, Kanban task file, `write_todos`) — never remove OpenCode plugin wiring or inject harness-specific directives into `agents/*.md` or `opencode.json`.
+- **Single-root & plugin boundaries:** Keep `~/.agents/skills/` and `~/.gemini/skills/` absent (global skills live in `~/.config/opencode/skills/`, `~/.cursor/skills/`, `~/.grok/skills/`, and the Gemini extension link `~/.gemini/extensions/cognitive-lead-gemini/skills/`). OpenCode's three plugins (`smart-compact`, `opencode-goal-plugin`, `opencode-todolist`) map to native equivalents in Antigravity (`/compact`, `/goal`, `update_steps`), Cursor & Grok (`/compact`, `/goal` `CreateGoal`, `TodoWrite`), and Gemini CLI (`/compress`, Kanban task file, `write_todos`) — never remove OpenCode plugin wiring or inject harness-specific directives into `agents/*.md` or `opencode.json`.
 - **Lifecycle split:** `LLM.txt` owns initial machine installation; `project-memory` (`workflows/global-install-upgrade`, `workflows/upstream-upgrade-dep-sync`) governs ongoing upgrades.

 ### Agent Permission Schema V1 to V2
diff --git a/docs/cursor.md b/docs/cursor.md
index e3c40c9..3061d4c 100644
--- a/docs/cursor.md
+++ b/docs/cursor.md
@@ -86,3 +86,5 @@ const agent = await Agent.create({
 ```

 Verify the option placement against your installed SDK version before relying on it. Two known limits apply: the replacement prompt is gated per account and is not persisted on resume (pass it again), and rules, skills, and ambient user context still load next to the replaced system prompt. Because the bundle here is the CLI/IDE plugin, the SDK shape stays documented-only and no `cognitive-brain` file is generated into `harnesses/cognitive-lead-cursor/`.
+
+`cursor-agent acp` is Hands-only and remains explicitly excluded from Brain ACP Chat `DEFAULT_HARNESSES` (`brain-viewer/acp_bridge.py`) until Cursor supports verified server-side MCP and tool disabling for prompt-only Brain sessions.
diff --git a/docs/services.md b/docs/services.md
index a49b041..8261027 100644
--- a/docs/services.md
+++ b/docs/services.md
@@ -200,11 +200,14 @@ OpenCode connects via
 ```json
 {
   "mcp": {
-    "lint": {
-      "type": "remote",
-      "url": "http://127.0.0.1:8101/mcp",
-      "enabled": true,
-      "timeout": 15000
+    "servers": {
+      "lint": {
+        "type": "remote",
+        "url": "http://127.0.0.1:8101/mcp",
+        "disabled": false,
+        "codemode": true,
+        "timeout": { "catalog": 30000, "execution": 30000 }
+      }
     }
   }
 }
@@ -230,7 +233,7 @@ Unit files live in `services/`. Install:
 mkdir -p ~/.config/systemd/user
 cp services/mcp-*.service ~/.config/systemd/user/
 systemctl --user daemon-reload
-for s in lint context memory brain telegram planner; do
+for s in lint context memory brain telegram planner browser; do
   systemctl --user enable --now mcp-$s
 done
 ```
@@ -294,7 +297,7 @@ environment (see the Credentials section above).
 ## Verification

 ```bash
-opencode mcp list            # every configured server connected
+opencode debug config          # verify configured MCP servers on OpenCode V2 (opencode mcp list is unreliable on v2.1.4)
 ps aux | grep mcp- | grep -v grep   # exactly one process per server
 curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8108/   # planner dashboard: 200
 systemctl --user is-active mcp-browser                            # browser QA singleton: active (127.0.0.1:8109/mcp)
diff --git a/docs/setup.md b/docs/setup.md
index f4d9427..d549f88 100644
--- a/docs/setup.md
+++ b/docs/setup.md
@@ -4,7 +4,7 @@ This document covers installation and setup for all platform tools and dependenc

 ## Prerequisites

-- [Node.js](https://nodejs.org/) (v18+) and npm
+- [Node.js](https://nodejs.org/) (v20+ LTS) and npm
 - [OpenCode](https://opencode.ai) (latest version)
 - [uv](https://docs.astral.sh/uv/) (for Python-based MCP servers)
 - [GitHub CLI](https://cli.github.com/) (`gh`) — for GitHub operations
@@ -49,7 +49,7 @@ gh auth login

 ## MCP Servers

-The project uses five FastMCP Python servers, all running as supervised singletons (one process each, shared across sessions) on loopback HTTP (`MCP_TRANSPORT=streamable-http`, ports 8101–8105; telegram 8106, blowsh 8107 — see `docs/services.md`). `opencode.json` points at them via `type: "remote"` — no stdio entries remain.
+The project uses eight loopback HTTP MCP singletons (one process each, shared across sessions, `MCP_TRANSPORT=streamable-http`: `8101` lint, `8102` context, `8103` memory, `8105` brain, `8106` telegram, `8107` blowsh, `8108` planner, `8109` browser — see `docs/services.md`). `opencode.json` points at them via `type: "remote"` — no stdio entries remain.

 **Code Mode:** every server runs in Code Mode (default `codemode: true`) — all tool schemas stay out of the system prompt and every call routes through `execute`. Manager decision 2026-11-06. See `docs/services.md` for the rationale table.

@@ -58,7 +58,9 @@ The project uses five FastMCP Python servers, all running as supervised singleto
 | `mcp-context-server` | `.gitignore`-aware file reading, tree exploration                             | 8102 (`mcp-context.service`) |
 | `mcp-memory-server`  | Persistent project memory (namespaces + index)                                | 8103 (`mcp-memory.service`)  |
 | `mcp-lint-server`    | Task file linting and Markdown validation                                     | 8101 (`mcp-lint.service`)    |
-| `mcp-brain-bridge`   | Unified Brain bridge: `brain_turn` (system-prompt loader + LLM + XML extract) | 8105 (`mcp-brain.service`)   |
+| `mcp-brain-bridge`   | Unified Brain bridge: `brain_turn` (loopback Brain ACP Chat relay v2)         | 8105 (`mcp-brain.service`)   |
+| `mcp-planner-server` | Kanban capacity, claim transitions & QA-budget dashboard                      | 8108 (`mcp-planner.service`) |
+| `mcp-browser-server` | Local headless Chromium UI/a11y QA via Playwright MCP                         | 8109 (`mcp-browser.service`) |

 Each unit launches its server via the persistent venv interpreter (`<dir>/.venv/bin/python <dir>/server.py`, never `uv run` — `uv` startup exceeds the V2 connect timeout under multi-session spawn load, 2026-09-29 fix), with `MCP_TRANSPORT=streamable-http` plus `MCP_HOST`/`MCP_PORT` in the unit environment.

@@ -93,5 +95,5 @@ If you run OpenCode as a standalone daemon, give its unit `EnvironmentFile=%h/.c
 npx prettier --write "**/*.md"

 # Run tests (RTK-first: passing suites collapse to a verdict summary)
-rtk test uv run --with pytest --with 'mcp[cli]>=1.0,<2.0' --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/ -q
+rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/ mcp-lint-server/tests/ -q
 ```
diff --git a/docs/zed-acp.md b/docs/zed-acp.md
index 4be3325..90649cb 100644
--- a/docs/zed-acp.md
+++ b/docs/zed-acp.md
@@ -1,6 +1,6 @@
 # Zed Editor + Persistent ACP Daemons (First-Class Hands Workspace)

-Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace for this platform, paired with Brain ACP Chat. The git default remains `.opencode/cognitive-mode.json` `manual`; `COGNITIVE_MODE=relay` enables the bridge. All five active coding CLIs — OpenCode (`opencode`), Google Antigravity (`agy`), Grok Build (`grok`), Cursor (`cursor-agent`), and Gemini CLI (`gemini`) — run as switchable Agent Client Protocol (ACP v1) servers in Zed's Agent Panel while sharing the same `cognitive-executor` contract, the 8 loopback MCP singletons (`127.0.0.1:8101–8103, 8105–8109`), and Zero-Autonomous-Commit (ZAC) enforcement. Three additional harnesses (`Claude Code`, `OpenAI Codex`, and `Muse Code`) are scaffolded in `scripts/acp-hands.sh` and `harnesses/`.
+Zed (Desktop and Mobile over SSH Remote) is the primary Hands workspace for this platform, paired with Brain ACP Chat. Each project selects `manual` or `relay` in its own `.opencode/cognitive-mode.json`; `COGNITIVE_MODE` overrides if set. All five active coding CLIs — OpenCode (`opencode`), Google Antigravity (`agy`), Grok Build (`grok`), Cursor (`cursor-agent`), and Gemini CLI (`gemini`) — run as switchable Agent Client Protocol (ACP v1) servers in Zed's Agent Panel while sharing the same `cognitive-executor` contract, the 8 loopback MCP singletons (`127.0.0.1:8101–8103, 8105–8109`), and Zero-Autonomous-Commit (ZAC) enforcement. Three additional harnesses (`Claude Code`, `OpenAI Codex`, and `Muse Code`) are scaffolded in `scripts/acp-hands.sh` and `harnesses/`.

 ## 1. Why Persistent ACP Daemons Are Required (`zed-industries/zed#60213`)

@@ -33,7 +33,7 @@ Zed Editor (Desktop/Mobile)
 | --------------------- | ---------------------- | ------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
 | `OpenCode (Hands)`    | `acp-opencode.service` | `opencode acp`                                                                  | `default_agent: "cognitive-executor"` in repo, `harnesses/cognitive-lead-opencode/`, and global `opencode.json`; 8 remote MCP singletons (`127.0.0.1:8101-8103, 8105-8109`)                                                                          | OpenCode V2 `permissions` shell deny (`git add/checkout/commit/push`)                                                                                      |
 | `Antigravity (Hands)` | `acp-agy.service`      | `agy acp --agent cognitive-executor`                                            | Global plugin `~/.gemini/config/plugins/cognitive-lead/`, built from `harnesses/cognitive-lead-agy/`                                                                                                                                                 | `~/.gemini/antigravity-cli/settings.json` `permissions.deny` + plugin `zac_guard.py` `PreToolUse` hook (omits `--dangerously-skip-permissions` by default) |
-| `Grok Build (Hands)`  | `acp-grok.service`     | `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio` | `[agent] name = "cognitive-executor"` plus `~/.grok/agents/cognitive-executor.md`. The daemon route ignores `--agent-profile` and a `GROK_AGENT` path. Rules stay `~/.cursor/rules/cursor-hands.mdc`, `~/.grok/rules/grok-hands.md`, and `AGENTS.md` | `PreToolUse` hook `zac_guard_grok.py` (`failClosed: true`) + `[[permission.rules]]` in `~/.grok/config.toml`                                               |
+| `Grok Build (Hands)`  | `acp-grok.service`     | `grok --no-auto-update agent --always-approve stdio` | `[agent] name = "cognitive-executor"` plus `~/.grok/agents/cognitive-executor.md`. The daemon route ignores `--agent-profile` and a `GROK_AGENT` path. Rules stay `~/.cursor/rules/cursor-hands.mdc`, `~/.grok/rules/grok-hands.md`, and `AGENTS.md` | `PreToolUse` hook `zac_guard_grok.py` (`failClosed: true`) + `[[permission.rules]]` in `~/.grok/config.toml`                                               |
 | `Cursor (Hands)`      | `acp-cursor.service`   | `cursor-agent acp`                                                              | Generated `agents/cognitive-executor.md` + `cognitive-discovery.md` in `harnesses/cognitive-lead-cursor/` (`name: "cognitive-lead-cursor"`) and `~/.cursor/agents/`; `mcp.json`                                                                      | `~/.cursor/cli-config.json` `permissions.deny` + `beforeShellExecution` hook `zac_guard_cursor.py`                                                         |
 | `Gemini CLI (Hands)`  | `acp-gemini.service`   | `gemini --acp --approval-mode auto_edit`                                        | `harnesses/cognitive-lead-gemini/` (`name: "cognitive-lead-gemini"`) with `agents/cognitive-executor.md` + `cognitive-discovery.md`; `mcpServers`                                                                                                    | Extension `policies/zac.toml` (`priority = 999`) + `BeforeTool` hook `zac_guard_gemini.py` + `excludeTools`                                                |

@@ -132,7 +132,7 @@ Expected output shows `RUNNING` for `opencode`, `agy`, `grok`, `cursor`, and `ge
 | Thread shows dead after SSH drop (`zed#60213`) | Check `acp-status` in Zed's terminal (`in_flight=1` means the child is still working; `in_flight=0` means it finished). Run `workspace: reload` in Zed or check `tasks/qa/`. |
 | Inspect raw ACP wire traffic                   | In Zed run `dev: open acp logs`, or check daemon stderr with `journalctl --user -u acp-opencode -n 50 --no-pager`.                                                           |

-**Rollback:** Stop and disable the units (`systemctl --user disable --now acp-opencode acp-agy acp-grok acp-cursor acp-gemini`) and point `~/.config/zed/settings.json` directly at `opencode acp`, `agy acp --agent cognitive-executor`, or `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio`.
+**Rollback:** Stop and disable the units (`systemctl --user disable --now acp-opencode acp-agy acp-grok acp-cursor acp-gemini`) and point `~/.config/zed/settings.json` directly at `opencode acp`, `agy acp --agent cognitive-executor`, or `grok --no-auto-update agent --always-approve stdio`.

 ## 6. Prompt-Only Brain Isolation Matrix

diff --git a/harnesses/cognitive-lead-agy/README.md b/harnesses/cognitive-lead-agy/README.md
index abdb705..3a10227 100644
--- a/harnesses/cognitive-lead-agy/README.md
+++ b/harnesses/cognitive-lead-agy/README.md
@@ -4,7 +4,7 @@ Runs Antigravity as a Hands for the Cognitive Lead AI HQ. It is additive: it cha

 ## What it bundles

-- `mcp_config.json`: the HQ MCP daemons on `127.0.0.1` (8101 lint, 8102 context, 8103 memory, 8105 brain, 8106 telegram, 8107 web, 8108 planner). Start them first; see `docs/services.md`.
+- `mcp_config.json`: the HQ MCP daemons on `127.0.0.1` (8101 lint, 8102 context, 8103 memory, 8105 brain, 8106 telegram, 8107 web, 8108 planner, 8109 browser). Start them first; see `docs/services.md`.
 - `agents/cognitive-executor.md`: main agent. Select it with `agy --agent cognitive-executor`.
 - `agents/cognitive-discovery.md`: read-only subagent for context gathering.
 - `hooks.json` + `scripts/zac_guard.py`: denies `git add`, `commit`, `checkout`, `push` (Zero-Autonomous-Commit).
@@ -13,12 +13,12 @@ Runs Antigravity as a Hands for the Cognitive Lead AI HQ. It is additive: it cha
 ## Install

 ```bash
-agy plugin validate --strict .agents/plugins/cognitive-lead
-agy plugin install .agents/plugins/cognitive-lead
+agy plugin validate --strict harnesses/cognitive-lead-agy
+agy plugin install harnesses/cognitive-lead-agy
 agy plugin list
 ```

-Inside this repo the plugin is also found automatically under `.agents/plugins/`.
+Inside this repo the canonical plugin bundle lives under `harnesses/cognitive-lead-agy/`.

 ## Not ported on purpose

diff --git a/harnesses/cognitive-lead-agy/mcp_config.json b/harnesses/cognitive-lead-agy/mcp_config.json
index 5456365..e3ff221 100644
--- a/harnesses/cognitive-lead-agy/mcp_config.json
+++ b/harnesses/cognitive-lead-agy/mcp_config.json
@@ -18,7 +18,7 @@
     },
     "web": {
       "serverUrl": "http://127.0.0.1:8107/mcp",
-      "timeoutSeconds": 60
+      "timeoutSeconds": 960
     },
     "telegram": {
       "serverUrl": "http://127.0.0.1:8106/mcp",
diff --git a/harnesses/cognitive-lead-agy/rules/antigravity-hands.md b/harnesses/cognitive-lead-agy/rules/antigravity-hands.md
index 1daac68..3c513af 100644
--- a/harnesses/cognitive-lead-agy/rules/antigravity-hands.md
+++ b/harnesses/cognitive-lead-agy/rules/antigravity-hands.md
@@ -21,4 +21,4 @@ The HQ protocol is written for OpenCode. When running in Antigravity, keep every

 Never copy secrets from `~/.config/opencode/opencode.json` into any repository file. Bridge keys stay in the MCP server environment.

-The cognitive mode in `.opencode/cognitive-mode.json` still decides Manual or Automatic behaviour. In Manual Mode `brain_turn` returns `MODE_LOCKED_MANUAL`; that is expected, not a failure.
+The cognitive mode in `.opencode/cognitive-mode.json` still decides Manual or Relay (legacy automatic fails closed to manual) behaviour. In Manual Mode `brain_turn` returns `MODE_LOCKED_MANUAL`; that is expected, not a failure.
diff --git a/harnesses/cognitive-lead-agy/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-agy/skills/brain-orchestration/SKILL.md
index aa72aad..75adda3 100644
--- a/harnesses/cognitive-lead-agy/skills/brain-orchestration/SKILL.md
+++ b/harnesses/cognitive-lead-agy/skills/brain-orchestration/SKILL.md
@@ -32,7 +32,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 The platform selects one of two code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `relay` runs `brain_turn` through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Legacy `automatic` fails closed to `manual`. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

-Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.
+Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. In Relay Mode, human approval and closure gates pause idle and wait for Brain ACP Chat rather than invoking the shell `question` tool; in direct supervised mode, approval and closure questions ride the question tool and a required tool reported unavailable pauses with the relay block.

 ## Output Contracts

diff --git a/harnesses/cognitive-lead-agy/skills/code-search/SKILL.md b/harnesses/cognitive-lead-agy/skills/code-search/SKILL.md
index 42b96ba..411c0d5 100644
--- a/harnesses/cognitive-lead-agy/skills/code-search/SKILL.md
+++ b/harnesses/cognitive-lead-agy/skills/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In relay mode (legacy `automatic` fails closed to `manual`) you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -44,7 +44,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 - Every cited file path exists and the graph coverage line is not truncated, or the report states why it is.
 - Each claim that matters carries `file:line` from `explain_node` or a read.
 - At most 2–3 file bodies were read; the rest came from the graph or signatures.
-- The hand-off artifact exists (or the automatic-mode `context_paths` call returned).
+- The hand-off artifact exists (or the relay-mode `context_paths` call returned).

 ## Choosing the Right Tool

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/harnesses/cognitive-lead-claude/scripts/launch-brain.sh b/harnesses/cognitive-lead-claude/scripts/launch-brain.sh
index 42da303..7df5248 100755
--- a/harnesses/cognitive-lead-claude/scripts/launch-brain.sh
+++ b/harnesses/cognitive-lead-claude/scripts/launch-brain.sh
@@ -4,4 +4,4 @@
 set -euo pipefail
 SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
 PROMPT_FILE="$SCRIPT_DIR/../prompts/brain.md"
-exec claude --system-prompt-file "$PROMPT_FILE" --tools "" --strict-mcp-config --setting-sources "" "$@"
+exec claude --system-prompt-file "$PROMPT_FILE" --tools "" --disallowedTools "mcp__*" --strict-mcp-config --setting-sources "" "$@"
diff --git a/harnesses/cognitive-lead-cursor/README.md b/harnesses/cognitive-lead-cursor/README.md
index 5bc9783..cb3dcbf 100644
--- a/harnesses/cognitive-lead-cursor/README.md
+++ b/harnesses/cognitive-lead-cursor/README.md
@@ -4,10 +4,10 @@ Runs Cursor (`agent` CLI and Desktop/IDE) as a Hands for the Cognitive Lead AI H

 ## What it bundles

-- `mcp.json`: the HQ MCP daemons on `127.0.0.1` (`context` 8102, `memory` 8103, `lint` 8101, `brain` 8105, `web` 8107, `telegram` 8106, `planner` 8108). Start them first; see `docs/services.md`.
+- `mcp.json`: the HQ MCP daemons on `127.0.0.1` (`context` 8102, `memory` 8103, `lint` 8101, `brain` 8105, `web` 8107, `telegram` 8106, `planner` 8108, `browser` 8109). Start them first; see `docs/services.md`.
 - `skills/cognitive-executor/SKILL.md`: full Cognitive Executor contract as a user-invocable skill (`/cognitive-executor`) and Custom Mode (`Alt+Enter`).
 - `agents/cognitive-discovery.md`: read-only `cognitive-discovery` subagent.
-- `skills/`: all 25 HQ skills (unsplit).
+- `skills/`: all 27 HQ skills (unsplit) plus `cognitive-executor`.
 - `hooks/hooks.json` (`./scripts/zac_guard_cursor.py`, for `--plugin-dir`) and `hooks/hooks.home.json` (`./hooks/zac_guard_cursor.py`, copied to `~/.cursor/hooks.json`) plus `scripts/zac_guard_cursor.py`: `beforeShellExecution` ZAC hook denying `git add`, `commit`, `checkout`, and `push` while allowing `git mv`.
 - `rules/cursor-hands.mdc`: always-on tool-mapping rule.

diff --git a/harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc b/harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc
index f8c925b..f7340e7 100644
--- a/harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc
+++ b/harnesses/cognitive-lead-cursor/rules/cursor-hands.mdc
@@ -21,4 +21,4 @@ The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for

 Never copy secrets from `~/.config/opencode/opencode.json` into any repository file. Bridge keys stay in the MCP server environment.

-The cognitive mode in `.opencode/cognitive-mode.json` (plus `COGNITIVE_MODE` env override on `mcp-brain`) still decides Manual or Automatic behaviour. In Manual Mode `brain_turn` returns `MODE_LOCKED_MANUAL`; that is expected, not a failure.
+The cognitive mode in `.opencode/cognitive-mode.json` (plus `COGNITIVE_MODE` env override on `mcp-brain`) still decides Manual or Relay (legacy automatic fails closed to manual) behaviour. In Manual Mode `brain_turn` returns `MODE_LOCKED_MANUAL`; that is expected, not a failure.
diff --git a/harnesses/cognitive-lead-cursor/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-cursor/skills/brain-orchestration/SKILL.md
index aa72aad..75adda3 100644
--- a/harnesses/cognitive-lead-cursor/skills/brain-orchestration/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/brain-orchestration/SKILL.md
@@ -32,7 +32,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 The platform selects one of two code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `relay` runs `brain_turn` through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Legacy `automatic` fails closed to `manual`. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

-Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.
+Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. In Relay Mode, human approval and closure gates pause idle and wait for Brain ACP Chat rather than invoking the shell `question` tool; in direct supervised mode, approval and closure questions ride the question tool and a required tool reported unavailable pauses with the relay block.

 ## Output Contracts

diff --git a/harnesses/cognitive-lead-cursor/skills/code-search/SKILL.md b/harnesses/cognitive-lead-cursor/skills/code-search/SKILL.md
index 42b96ba..411c0d5 100644
--- a/harnesses/cognitive-lead-cursor/skills/code-search/SKILL.md
+++ b/harnesses/cognitive-lead-cursor/skills/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In relay mode (legacy `automatic` fails closed to `manual`) you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -44,7 +44,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 - Every cited file path exists and the graph coverage line is not truncated, or the report states why it is.
 - Each claim that matters carries `file:line` from `explain_node` or a read.
 - At most 2–3 file bodies were read; the rest came from the graph or signatures.
-- The hand-off artifact exists (or the automatic-mode `context_paths` call returned).
+- The hand-off artifact exists (or the relay-mode `context_paths` call returned).

 ## Choosing the Right Tool

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/harnesses/cognitive-lead-gemini/GEMINI.md b/harnesses/cognitive-lead-gemini/GEMINI.md
index 23dc64d..60b0143 100644
--- a/harnesses/cognitive-lead-gemini/GEMINI.md
+++ b/harnesses/cognitive-lead-gemini/GEMINI.md
@@ -12,8 +12,8 @@ The HQ protocol (`AGENTS.md` and `agents/cognitive-executor.md`) is written for
 | `question` tool                                                            | Ask the Manager directly in chat.                                                                                                                                   |
 | `subagent` with `explore` / `general` / `cognitive-discovery`              | Built-in `@cognitive-discovery` (read-only), `@codebase_investigator`, or `@generalist`.                                                                            |
 | OpenCode permission layer (git deny list)                                  | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.                                                                     |
-| Skills in `.opencode/skills/`                                              | Extension skills + `~/.gemini/skills/` (keep `~/.agents/skills/` absent while OpenCode runs on the same machine).                                                   |
+| Skills in `.opencode/skills/`                                              | Extension `skills/` only (keep `~/.gemini/skills/` and `~/.agents/skills/` absent to avoid duplicate skill conflicts).                                              |

 Never copy secrets from `~/.config/opencode/opencode.json` into any repository file. Bridge keys stay in the MCP server environment.

-The cognitive mode in `.opencode/cognitive-mode.json` (plus `COGNITIVE_MODE` env override on `mcp-brain`) still decides Manual or Automatic behaviour. In Manual Mode `brain_turn` returns `MODE_LOCKED_MANUAL`; that is expected, not a failure.
+The cognitive mode in `.opencode/cognitive-mode.json` (plus `COGNITIVE_MODE` env override on `mcp-brain`) still decides Manual or Relay (legacy automatic fails closed to manual) behaviour. In Manual Mode `brain_turn` returns `MODE_LOCKED_MANUAL`; that is expected, not a failure.
diff --git a/harnesses/cognitive-lead-gemini/README.md b/harnesses/cognitive-lead-gemini/README.md
index 3403b71..dada436 100644
--- a/harnesses/cognitive-lead-gemini/README.md
+++ b/harnesses/cognitive-lead-gemini/README.md
@@ -8,7 +8,7 @@ Ready-to-install Gemini CLI extension (`gemini-extension.json`). Does not collid
 - `hooks/hooks.json` + `scripts/zac_guard_gemini.py`: `BeforeTool` hook for `run_shell_command` reusing `check_git_command` from `zac_guard.py`.
 - `policies/zac.toml`: Gemini Policy Engine TOML rules denying Git writes (`priority = 999`) and allowing non-destructive HQ MCP tools (`priority = 100`).
 - `GEMINI.md`: tool-mapping table and pointer to `AGENTS.md` + `agents/cognitive-executor.md`.
-- Generated `agents/cognitive-discovery.md` (`kind: local`, read-only tools), `skills/cognitive-executor/SKILL.md`, and all 25 unsplit skills.
+- Generated `agents/cognitive-discovery.md` (`kind: local`, read-only tools), `agents/cognitive-executor.md`, `skills/cognitive-executor/SKILL.md`, and all 27 unsplit skills.

 ## Install

diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md b/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md
index e41a837..740a251 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md
@@ -19,7 +19,7 @@ tools:
 > - `todowrite`/`todoread`: built-in `write_todos` (`Ctrl+T`). Smart Compact: built-in `/compress`. Goal tracking: Kanban task file + `write_todos`.
 > - `subagent`: built-in `@cognitive-discovery`, `@codebase_investigator`, `@generalist`.
 > - ZAC deny list: `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.
-> - Skills: extension `skills/` + `~/.gemini/skills/` (keep `~/.agents/skills/` absent while OpenCode runs on the same machine).
+> - Skills: extension `skills/` only (keep `~/.gemini/skills/` and `~/.agents/skills/` absent to avoid duplicate skill conflicts).

 # Cognitive Discovery

diff --git a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
index 7f115a1..01a508a 100644
--- a/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
+++ b/harnesses/cognitive-lead-gemini/agents/cognitive-executor.md
@@ -12,7 +12,7 @@ model: inherit
 > - `todowrite`/`todoread`: built-in `write_todos` (`Ctrl+T`). Smart Compact: built-in `/compress`. Goal tracking: Kanban task file + `write_todos`.
 > - `subagent`: built-in `@cognitive-discovery`, `@codebase_investigator`, `@generalist`.
 > - ZAC deny list: `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.
-> - Skills: extension `skills/` + `~/.gemini/skills/` (keep `~/.agents/skills/` absent while OpenCode runs on the same machine).
+> - Skills: extension `skills/` only (keep `~/.gemini/skills/` and `~/.agents/skills/` absent to avoid duplicate skill conflicts).

 # Cognitive Executor Agent

diff --git a/harnesses/cognitive-lead-gemini/gemini-extension.json b/harnesses/cognitive-lead-gemini/gemini-extension.json
index 4f3a27b..13bbe9c 100644
--- a/harnesses/cognitive-lead-gemini/gemini-extension.json
+++ b/harnesses/cognitive-lead-gemini/gemini-extension.json
@@ -29,7 +29,7 @@
     },
     "web": {
       "httpUrl": "http://127.0.0.1:8107/mcp",
-      "timeout": 60000
+      "timeout": 960000
     },
     "telegram": {
       "httpUrl": "http://127.0.0.1:8106/mcp",
diff --git a/harnesses/cognitive-lead-gemini/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-gemini/skills/brain-orchestration/SKILL.md
index aa72aad..75adda3 100644
--- a/harnesses/cognitive-lead-gemini/skills/brain-orchestration/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/brain-orchestration/SKILL.md
@@ -32,7 +32,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 The platform selects one of two code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `relay` runs `brain_turn` through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Legacy `automatic` fails closed to `manual`. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

-Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.
+Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. In Relay Mode, human approval and closure gates pause idle and wait for Brain ACP Chat rather than invoking the shell `question` tool; in direct supervised mode, approval and closure questions ride the question tool and a required tool reported unavailable pauses with the relay block.

 ## Output Contracts

diff --git a/harnesses/cognitive-lead-gemini/skills/code-search/SKILL.md b/harnesses/cognitive-lead-gemini/skills/code-search/SKILL.md
index 42b96ba..411c0d5 100644
--- a/harnesses/cognitive-lead-gemini/skills/code-search/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In relay mode (legacy `automatic` fails closed to `manual`) you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -44,7 +44,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 - Every cited file path exists and the graph coverage line is not truncated, or the report states why it is.
 - Each claim that matters carries `file:line` from `explain_node` or a read.
 - At most 2–3 file bodies were read; the rest came from the graph or signatures.
-- The hand-off artifact exists (or the automatic-mode `context_paths` call returned).
+- The hand-off artifact exists (or the relay-mode `context_paths` call returned).

 ## Choosing the Right Tool

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
index d6dbba7..ec1afc8 100644
--- a/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
+++ b/harnesses/cognitive-lead-gemini/skills/cognitive-executor/SKILL.md
@@ -10,7 +10,7 @@ description: Hands for the Cognitive Lead AI HQ in Gemini CLI. Use when executin
 > - `todowrite`/`todoread`: built-in `write_todos` (`Ctrl+T`). Smart Compact: built-in `/compress`. Goal tracking: Kanban task file + `write_todos`.
 > - `subagent`: built-in `@cognitive-discovery`, `@codebase_investigator`, `@generalist`.
 > - ZAC deny list: `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.
-> - Skills: extension `skills/` + `~/.gemini/skills/` (keep `~/.agents/skills/` absent while OpenCode runs on the same machine).
+> - Skills: extension `skills/` only (keep `~/.gemini/skills/` and `~/.agents/skills/` absent to avoid duplicate skill conflicts).

 # Cognitive Executor Agent

diff --git a/harnesses/cognitive-lead-grok/README.md b/harnesses/cognitive-lead-grok/README.md
index f56195c..2d80076 100644
--- a/harnesses/cognitive-lead-grok/README.md
+++ b/harnesses/cognitive-lead-grok/README.md
@@ -8,7 +8,7 @@ Ready-to-install adapter bundle for `grok` (the Grok Build Terminal UI binary).
 - `brain-profile/`: cwd for `grok-brain` and the Brain viewer. Its `.grok/config.toml` disables those 8 servers, and `disallowed-tools.txt` is the `--disallowed-tools` list. Hands launches do not use this directory.
 - `hooks/zac_guard.json` + `scripts/zac_guard_grok.py`: PascalCase `PreToolUse` hook (`failClosed: true`) reusing `check_git_command` from `zac_guard.py`.
 - `rules/grok-hands.md`: short TUI delta. `grok` 2.0.15 also loads `cursor-hands.mdc`, so this file does not repeat that table.
-- Generated `agents/cognitive-discovery.md`, `agents/cognitive-executor.md` (primary agent), `skills/cognitive-executor/SKILL.md`, and all 25 unsplit skills.
+- Generated `agents/cognitive-discovery.md`, `agents/cognitive-executor.md` (primary agent), `agents/cognitive-brain.md` (zero-tool Brain agent), `skills/cognitive-executor/SKILL.md`, and all 27 unsplit skills.

 ## Install

@@ -20,7 +20,9 @@ chmod +x ~/.grok/hooks/zac_guard*.py
 cp -r harnesses/cognitive-lead-grok/skills/* ~/.grok/skills/
 cp harnesses/cognitive-lead-grok/agents/cognitive-discovery.md ~/.grok/agents/
 cp harnesses/cognitive-lead-grok/agents/cognitive-executor.md ~/.grok/agents/
+cp harnesses/cognitive-lead-grok/agents/cognitive-brain.md ~/.grok/agents/
 cp harnesses/cognitive-lead-grok/rules/grok-hands.md ~/.grok/rules/
+# Optional Brain profile: copy harnesses/cognitive-lead-grok/brain-profile/ for isolated grok-brain runs.
 ```

 Merge `config.toml.template` into `~/.grok/config.toml`, then run `grok --always-approve` (or use the `grok` wrapper in `scripts/shell-aliases.sh`). Keep `[features] cursor_hook_entries` off and the paired `[compat.cursor] hooks = false` set, so `grok inspect` does not report the Cursor-only hook as a load error.
diff --git a/harnesses/cognitive-lead-grok/config.toml.template b/harnesses/cognitive-lead-grok/config.toml.template
index f2fdb01..53bbd60 100644
--- a/harnesses/cognitive-lead-grok/config.toml.template
+++ b/harnesses/cognitive-lead-grok/config.toml.template
@@ -20,6 +20,9 @@ auto_compact_threshold_percent = 80
 [compat.cursor]
 hooks = false

+[features]
+cursor_hook_entries = false
+
 [[permission.rules]]
 action = "deny"
 tool = "bash"
@@ -123,7 +126,7 @@ tool_timeout_sec = 1800

 [mcp_servers.web]
 url = "http://127.0.0.1:8107/mcp"
-tool_timeout_sec = 60
+tool_timeout_sec = 960

 [mcp_servers.telegram]
 url = "http://127.0.0.1:8106/mcp"
diff --git a/harnesses/cognitive-lead-grok/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-grok/skills/brain-orchestration/SKILL.md
index aa72aad..75adda3 100644
--- a/harnesses/cognitive-lead-grok/skills/brain-orchestration/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/brain-orchestration/SKILL.md
@@ -32,7 +32,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 The platform selects one of two code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `relay` runs `brain_turn` through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Legacy `automatic` fails closed to `manual`. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

-Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.
+Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. In Relay Mode, human approval and closure gates pause idle and wait for Brain ACP Chat rather than invoking the shell `question` tool; in direct supervised mode, approval and closure questions ride the question tool and a required tool reported unavailable pauses with the relay block.

 ## Output Contracts

diff --git a/harnesses/cognitive-lead-grok/skills/code-search/SKILL.md b/harnesses/cognitive-lead-grok/skills/code-search/SKILL.md
index 42b96ba..411c0d5 100644
--- a/harnesses/cognitive-lead-grok/skills/code-search/SKILL.md
+++ b/harnesses/cognitive-lead-grok/skills/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In relay mode (legacy `automatic` fails closed to `manual`) you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -44,7 +44,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 - Every cited file path exists and the graph coverage line is not truncated, or the report states why it is.
 - Each claim that matters carries `file:line` from `explain_node` or a read.
 - At most 2–3 file bodies were read; the rest came from the graph or signatures.
-- The hand-off artifact exists (or the automatic-mode `context_paths` call returned).
+- The hand-off artifact exists (or the relay-mode `context_paths` call returned).

 ## Choosing the Right Tool

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/harnesses/cognitive-lead-opencode/README.md b/harnesses/cognitive-lead-opencode/README.md
index 5668fb4..a9d36b2 100644
--- a/harnesses/cognitive-lead-opencode/README.md
+++ b/harnesses/cognitive-lead-opencode/README.md
@@ -1,6 +1,6 @@
 # Cognitive Lead OpenCode Baseline Plugin (`cognitive-lead-opencode`)

-Packages the canonical OpenCode V2 Hands configuration (`default_agent: "cognitive-executor"`, `cognitive-discovery` subagent, 25 HQ skills, 8 loopback MCP singletons, and Zero-Autonomous-Commit permissions) as a self-contained plugin bundle under `harnesses/cognitive-lead-opencode/`.
+Packages the canonical OpenCode V2 Hands configuration (`default_agent: "cognitive-executor"`, `cognitive-discovery` subagent, 27 HQ skills, 8 loopback MCP singletons, and Zero-Autonomous-Commit permissions) as a self-contained plugin bundle under `harnesses/cognitive-lead-opencode/`.

 ## What is Included

@@ -8,7 +8,7 @@ Packages the canonical OpenCode V2 Hands configuration (`default_agent: "cogniti
 - `opencode.json.template`: Canonical OpenCode V2 configuration (`default_agent: "cognitive-executor"`, 8 remote MCP singletons on `127.0.0.1:8101-8103, 8105-8109`, and V2 `permission` rules).
 - `agents/cognitive-executor.md` & `agents/cognitive-discovery.md`: Generated verbatim from `agents/*.md` by `scripts/build_antigravity_plugin.py`.
 - `agents/cognitive-brain.md` & `brain-profile/`: Prompt-only Brain agent generated verbatim from `system-prompt.md` (deny-all primary agent, no banner inside the prompt body), plus an isolated profile whose `opencode.json` sets `default_agent: "cognitive-brain"`. The Brain profile installs to `~/.config/opencode-brain/`, never into the main profile.
-- `skills/*/`: All 25 HQ skills generated verbatim from `skill-templates/*/`.
+- `skills/*/`: All 27 HQ skills generated verbatim from `skill-templates/*/`.
 - `scripts/zac_guard.py`: Shared Zero-Autonomous-Commit command guard helper.

 ## Install & Sync
diff --git a/harnesses/cognitive-lead-opencode/opencode.json.template b/harnesses/cognitive-lead-opencode/opencode.json.template
index c43c7ab..88b1165 100644
--- a/harnesses/cognitive-lead-opencode/opencode.json.template
+++ b/harnesses/cognitive-lead-opencode/opencode.json.template
@@ -2,53 +2,63 @@
   "$schema": "https://opencode.ai/config.json",
   "default_agent": "cognitive-executor",
   "mcp": {
-    "context": {
-      "type": "remote",
-      "url": "http://127.0.0.1:8102/mcp",
-      "enabled": true,
-      "timeout": 120000
-    },
-    "memory": {
-      "type": "remote",
-      "url": "http://127.0.0.1:8103/mcp",
-      "enabled": true,
-      "timeout": 30000
-    },
-    "lint": {
-      "type": "remote",
-      "url": "http://127.0.0.1:8101/mcp",
-      "enabled": true,
-      "timeout": 30000
-    },
-    "brain": {
-      "type": "remote",
-      "url": "http://127.0.0.1:8105/mcp",
-      "enabled": true,
-      "timeout": 1800000
-    },
-    "web": {
-      "type": "remote",
-      "url": "http://127.0.0.1:8107/mcp",
-      "enabled": true,
-      "timeout": 60000
-    },
-    "telegram": {
-      "type": "remote",
-      "url": "http://127.0.0.1:8106/mcp",
-      "enabled": true,
-      "timeout": 300000
-    },
-    "planner": {
-      "type": "remote",
-      "url": "http://127.0.0.1:8108/mcp",
-      "enabled": true,
-      "timeout": 30000
-    },
-    "browser": {
-      "type": "remote",
-      "url": "http://127.0.0.1:8109/mcp",
-      "enabled": true,
-      "timeout": 60000
+    "servers": {
+      "custom_context": {
+        "type": "remote",
+        "url": "http://127.0.0.1:8102/mcp",
+        "disabled": false,
+        "codemode": true,
+        "timeout": { "catalog": 30000, "execution": 120000 }
+      },
+      "project_memory": {
+        "type": "remote",
+        "url": "http://127.0.0.1:8103/mcp",
+        "disabled": false,
+        "codemode": true,
+        "timeout": { "catalog": 30000, "execution": 30000 }
+      },
+      "lint": {
+        "type": "remote",
+        "url": "http://127.0.0.1:8101/mcp",
+        "disabled": false,
+        "codemode": true,
+        "timeout": { "catalog": 30000, "execution": 30000 }
+      },
+      "brain": {
+        "type": "remote",
+        "url": "http://127.0.0.1:8105/mcp",
+        "disabled": false,
+        "codemode": true,
+        "timeout": { "catalog": 30000, "execution": 1800000 }
+      },
+      "blowsh": {
+        "type": "remote",
+        "url": "http://127.0.0.1:8107/mcp",
+        "disabled": false,
+        "codemode": true,
+        "timeout": { "catalog": 30000, "execution": 960000 }
+      },
+      "telegram": {
+        "type": "remote",
+        "url": "http://127.0.0.1:8106/mcp",
+        "disabled": false,
+        "codemode": true,
+        "timeout": { "catalog": 30000, "execution": 300000 }
+      },
+      "planner": {
+        "type": "remote",
+        "url": "http://127.0.0.1:8108/mcp",
+        "disabled": false,
+        "codemode": true,
+        "timeout": { "catalog": 30000, "execution": 30000 }
+      },
+      "browser": {
+        "type": "remote",
+        "url": "http://127.0.0.1:8109/mcp",
+        "disabled": false,
+        "codemode": true,
+        "timeout": { "catalog": 30000, "execution": 60000 }
+      }
     }
   },
   "permission": {
diff --git a/harnesses/cognitive-lead-opencode/skills/brain-orchestration/SKILL.md b/harnesses/cognitive-lead-opencode/skills/brain-orchestration/SKILL.md
index aa72aad..75adda3 100644
--- a/harnesses/cognitive-lead-opencode/skills/brain-orchestration/SKILL.md
+++ b/harnesses/cognitive-lead-opencode/skills/brain-orchestration/SKILL.md
@@ -32,7 +32,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 The platform selects one of two code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `relay` runs `brain_turn` through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Legacy `automatic` fails closed to `manual`. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

-Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.
+Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. In Relay Mode, human approval and closure gates pause idle and wait for Brain ACP Chat rather than invoking the shell `question` tool; in direct supervised mode, approval and closure questions ride the question tool and a required tool reported unavailable pauses with the relay block.

 ## Output Contracts

diff --git a/harnesses/cognitive-lead-opencode/skills/code-search/SKILL.md b/harnesses/cognitive-lead-opencode/skills/code-search/SKILL.md
index 42b96ba..411c0d5 100644
--- a/harnesses/cognitive-lead-opencode/skills/code-search/SKILL.md
+++ b/harnesses/cognitive-lead-opencode/skills/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In relay mode (legacy `automatic` fails closed to `manual`) you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -44,7 +44,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 - Every cited file path exists and the graph coverage line is not truncated, or the report states why it is.
 - Each claim that matters carries `file:line` from `explain_node` or a read.
 - At most 2–3 file bodies were read; the rest came from the graph or signatures.
-- The hand-off artifact exists (or the automatic-mode `context_paths` call returned).
+- The hand-off artifact exists (or the relay-mode `context_paths` call returned).

 ## Choosing the Right Tool

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/mcp-brain-bridge/DECISIONS.md b/mcp-brain-bridge/DECISIONS.md
index 5cfb78e..f30d43b 100644
--- a/mcp-brain-bridge/DECISIONS.md
+++ b/mcp-brain-bridge/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: mcp-brain-bridge

+## [2026-12-29] ADR-027: Multi-project attachment labels, updated capability catalog, and legacy kwarg documentation
+
+- **Context:** `_build_task_attach`, `build_diff_attach`, `_task_candidate`, and `_diff_candidate` computed relative labels against `_workspace_root()` instead of the caller's explicit `project_root`, collapsing external project paths to bare filenames. `capability.py` also omitted `browser_`, planner tools, and `sprint`/`planner`/`brainstorm` stages.
+- **Decision:** Resolve relative labels against `(Path(project_root) if project_root else _workspace_root()).resolve()`, register `browser_`, all 11 planner tools, and the three missing stages in `capability.py`, and document `system_prompt_path` and `risk_tier` as ignored legacy kwargs without removing caller compatibility.
+- **Consequences:** External projects preserve `tasks/qa/...` labels in Brain attachments, capability preflight matches the live MCP fleet, and legacy test callers stay compatible.
+- **Rollback:** Restore `_workspace_root()` label computation and revert `capability.py` additions.
+
 ## [2026-12-28] ADR-026: Pure generated-diff summarization on Brain QA and Relay attach

 - **Context:** Large release diffs attached full lockfile, generated `harnesses/` copies, and archive-rename hunks to QA and review turns. Those payloads approached the 400k relay cap and truncated hand-authored hunks that the Brain still had to judge.
diff --git a/mcp-brain-bridge/capability.py b/mcp-brain-bridge/capability.py
index 0e00bfd..0a7f44a 100644
--- a/mcp-brain-bridge/capability.py
+++ b/mcp-brain-bridge/capability.py
@@ -62,6 +62,7 @@ AVAILABLE_FAMILIES = (
     "lint_",
     "blowsh_",
     "telegram_",
+    "browser_",
 )

 # Exact tool names outside those families: the bridge itself,
@@ -100,6 +101,17 @@ AVAILABLE_EXACT = frozenset(
         "execute",
         "webfetch",
         "websearch",
+        "plan_propose",
+        "plan_materialize",
+        "schedule_tasks",
+        "claim_next",
+        "plan_status",
+        "sprint_stats",
+        "qa_budget",
+        "milestone_status",
+        "sprint_lock",
+        "sprint_daily_agenda",
+        "sprint_check_daily_quota",
     }
 )

@@ -119,6 +131,9 @@ STAGE_REQUIRED_TOOLS: Mapping[str, tuple[str, ...]] = {
     "qa": ("lint_task_file",),
     "review": ("brain_turn",),
     "closure": ("custom_context_commit_and_clean_task",),
+    "sprint": ("sprint_daily_agenda",),
+    "planner": ("plan_status",),
+    "brainstorm": ("brain_turn",),
 }

 # The single approval rule (reconciles the contradictory handoff lines:
diff --git a/mcp-brain-bridge/server.py b/mcp-brain-bridge/server.py
index 6763fe4..aa799f8 100644
--- a/mcp-brain-bridge/server.py
+++ b/mcp-brain-bridge/server.py
@@ -974,8 +974,12 @@ def _build_task_attach(task_id: str, project_root: Optional[str] = None) -> str:
         if path is None:
             return ""
         text = path.read_text(encoding="utf-8", errors="replace")
+        # Resolve attachment labels against the caller's project_root first so
+        # multi-project relay turns preserve relative paths instead of falling
+        # back to bare filenames when project_root != _workspace_root().
+        base_root = (Path(project_root) if project_root else _workspace_root()).resolve()
         try:
-            rel = path.resolve().relative_to(_workspace_root().resolve()).as_posix()
+            rel = path.resolve().relative_to(base_root).as_posix()
         except (OSError, ValueError):
             rel = path.name
         cleaned, _omitted, _truncated = _strip_task_diff(text, rel)
@@ -1346,8 +1350,12 @@ def build_diff_attach(task_id: str, project_root: Optional[str] = None) -> str:
         # Summarize lockfiles, generated harnesses/ copies, and R098-R100 archive renames
         # before cap enforcement so generated bloat never truncates hand-authored hunks.
         diff = summarize_generated_diff(diff)
+        # Resolve attachment labels against the caller's project_root first so
+        # multi-project relay turns preserve relative paths instead of falling
+        # back to bare filenames when project_root != _workspace_root().
+        base_root = (Path(project_root) if project_root else _workspace_root()).resolve()
         try:
-            rel = path.resolve().relative_to(_workspace_root().resolve()).as_posix()
+            rel = path.resolve().relative_to(base_root).as_posix()
         except (OSError, ValueError):
             rel = path.name
         _cap = _task_diff_cap()
@@ -1879,8 +1887,12 @@ def _task_candidate(
         if path is None:
             return None
         text = path.read_text(encoding="utf-8", errors="replace")
+        # Resolve attachment labels against the caller's project_root first so
+        # multi-project relay turns preserve relative paths instead of falling
+        # back to bare filenames when project_root != _workspace_root().
+        base_root = (Path(project_root) if project_root else _workspace_root()).resolve()
         try:
-            rel = path.resolve().relative_to(_workspace_root().resolve()).as_posix()
+            rel = path.resolve().relative_to(base_root).as_posix()
         except (OSError, ValueError):
             rel = path.name
         cleaned, _omitted, _truncated = _strip_task_diff(text, rel)
@@ -1957,8 +1969,12 @@ def _diff_candidate(task_id: object, project_root: Optional[str] = None) -> dict
         # Apply the same generated-diff summarization on the live Relay v2 candidate path
         # so compose_relay_prompt stays well under the 400k prompt cap.
         diff = summarize_generated_diff(diff)
+        # Resolve attachment labels against the caller's project_root first so
+        # multi-project relay turns preserve relative paths instead of falling
+        # back to bare filenames when project_root != _workspace_root().
+        base_root = (Path(project_root) if project_root else _workspace_root()).resolve()
         try:
-            rel = path.resolve().relative_to(_workspace_root().resolve()).as_posix()
+            rel = path.resolve().relative_to(base_root).as_posix()
         except (OSError, ValueError):
             rel = path.name
         return {
@@ -2203,8 +2219,8 @@ def _brain_turn_impl(
             task attach and the diff attach (see ``include_bundle`` /
             ``include_diff``). Non-numeric input is rejected before
             anything runs. Omit for one-off turns with no memory.
-        system_prompt_path: Optional override; default is the global
-            install copy of system-prompt.md.
+        system_prompt_path: Ignored legacy kwarg kept for backward
+            compatibility with older callers and test fixtures.
         include_bundle: When True (default), prepend the small-file
             context bundle unless the prompt already carries its marker,
             plus the task file's working content (Goal/Notes/TODOs/AC/
@@ -2240,11 +2256,8 @@ def _brain_turn_impl(
             ``BRAIN_WORKSPACE_ROOT`` / cwd walk-up; exhaustion raises
             with ``project_root=`` as the remedy. One-off turns (no
             task_id, no session_id) need no root.
-        risk_tier: Optional explicit risk tier for model routing
-            (``T0``/``T1``/``T2`` per ``docs/conventions.md``). Only
-            takes effect when ``BRAIN_RISK_ROUTING_ENABLED`` is set;
-            missing or invalid values fail safe to the current model.
-            Default None (unrouted, today's behavior).
+        risk_tier: Ignored legacy kwarg kept for backward compatibility
+            (legacy risk routing is retired).
         session_id: Optional session key (e.g. "cando-828") — the
             PRIMARY history key (session-first). Pass it alongside
             ``task_id`` so one thread spans every task in the work
@@ -2384,8 +2397,8 @@ def brain_turn(
             task attach and the diff attach (see ``include_bundle`` /
             ``include_diff``). Non-numeric input is rejected before
             anything runs. Omit for one-off turns with no memory.
-        system_prompt_path: Optional override; default is the global
-            install copy of system-prompt.md.
+        system_prompt_path: Ignored legacy kwarg kept for backward
+            compatibility with older callers and test fixtures.
         include_bundle: When True (default), prepend the small-file
             context bundle unless the prompt already carries its marker,
             plus the task file's working content (Goal/Notes/TODOs/AC/
@@ -2421,11 +2434,8 @@ def brain_turn(
             ``BRAIN_WORKSPACE_ROOT`` / cwd walk-up; exhaustion raises
             with ``project_root=`` as the remedy. One-off turns (no
             task_id, no session_id) need no root.
-        risk_tier: Optional explicit risk tier for model routing
-            (``T0``/``T1``/``T2`` per ``docs/conventions.md``). Only
-            takes effect when ``BRAIN_RISK_ROUTING_ENABLED`` is set;
-            missing or invalid values fail safe to the current model.
-            Default None (unrouted, today's behavior).
+        risk_tier: Ignored legacy kwarg kept for backward compatibility
+            (legacy risk routing is retired).
         session_id: Optional session key (e.g. "cando-828") — the
             PRIMARY history key (session-first). Pass it alongside
             ``task_id`` so one thread spans every task in the work
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 5ee4ce4..8e8fa4d 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: scripts

+## [2026-12-29] ADR-027: Drop `--agent` from `acp-hands.sh` Grok daemon serve command and accept symlinked Gemini extension
+
+- **Context:** `acp-grok.service` entered a crash-loop (exit status 1, 11,923 restarts) because Grok's background ACP service rejects `--agent`. Additionally, `gemini-brain()` in `shell-aliases.sh` rejected symlinked `~/.gemini/extensions/cognitive-lead-gemini` installs (`! -L`), `build_antigravity_plugin.py` omitted `--disallowedTools "mcp__*"` in Claude's Brain launcher, and the repo lacked a unified offline+live setup smoke runner.
+- **Decision:** Launch Grok ACP with `grok --no-auto-update agent --always-approve stdio` (relying on `[agent] name = "cognitive-executor"` in `~/.grok/config.toml`), allow symlinked Gemini extension directories in `gemini-brain()`, add `--disallowedTools "mcp__*"` to `CLAUDE_LAUNCH_BRAIN_SH`, drop `~/.gemini/skills/` from `GEMINI_BANNER`, and add `scripts/smoke_test_setup.py`.
+- **Consequences:** `acp-grok.service` stops crash-looping, symlinked Gemini extension installs resolve cleanly, and offline/live setup drift is caught by one command.
+- **Rollback:** Restore `--agent cognitive-executor` in `scripts/acp-hands.sh`, `! -L` in `scripts/shell-aliases.sh`, and remove `scripts/smoke_test_setup.py`.
+
 ## [2026-12-28] ADR-026: Web Shell defaults to DOM renderer with dedicated RTL font-sync and BiDi reader

 - **Context:** Empirical spike evidence showed ttyd 1.7.7 truncates `-t fontFamily` at the first comma, `webgl` and `canvas` draw disconnected Persian and Arabic letters, and `dom` joins those letterforms. `document.fonts.ready` could resolve before any face loaded. `WEB_SHELL_SIDEBAR=0` had no font-sync refresh hook. `bicon` and `fribidi` were absent, and forcing RTL on `.xterm-rows` would break TUI cursor alignment.
diff --git a/scripts/README.md b/scripts/README.md
index 4b7c248..ed17c89 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -6,7 +6,8 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada

 ## Files

-- `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
+- `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan (scans `.md`, `.json`, `.py`, `.toml`, `.txt`, `.js`, `.sh`, `.service`).
+- `smoke_test_setup.py` — Unified offline + live setup smoke test suite (`--offline`, `--with-pytest`, `--json`) covering repo mode config, all 8 harness bundles, systemd/launchd/Windows units, live systemd crash-loop detection, loopback ports, relay token hygiene, active CLIs, and ACP dry-run wrappers.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). Harness prompt copies are written as `prompts/system-prompt.md`.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
 - `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the RTL font-sync and reading drawer (`web-shell-rtl.js`), the sessions sidebar, the mobile layer, the file-link layer, the notification layer, and the two-tier auto-reconnect engine (`web-shell-reconnect.js`); UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, default renderer is `dom`, the terminal font stack is JetBrains Mono plus Vazirmatn after `web-shell-rtl.js` restores the ttyd-truncated `fontFamily`, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md` and ADR-026.
@@ -25,7 +26,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
 - `format-guard.sh` — OpenCode formatter guard: dispatches Markdown/code formatting (prettier, ruff, shfmt) on `write`/`edit`/`patch` while skipping byte-sensitive artifacts (fragments, shared partials, assembled prompts, task files with injected diffs).
 - `acp_daemon.py` — Persistent ACP v1 Unix-socket multiplexer (stdlib-only): owns one long-lived agent child per name in its own POSIX session (`start_new_session=True`, `os.killpg` teardown) behind a `0600` socket in a `0700` runtime dir, caches `initialize`, buffers offline session updates for replay on `session/load`, and queues agent permission requests while detached. Subcommands: `serve <name> -- <cmd...>`, `attach <name>`, `status [name] [--json]` (5 default targets: `opencode`, `agy`, `grok`, `cursor`, `gemini`), `stop <name>`. Closes client writers before `server.wait_closed()` and returns `0` on intentional stops (`SIGTERM`, `SIGINT`, `_acpmux/stop`) while returning `1` on unexpected child crashes. Runtime dir from `ACP_DAEMON_RUNTIME_DIR`, else `$XDG_RUNTIME_DIR/cognitive-lead-acp/`, else `~/.local/state/cognitive-lead-acp/`.
-- `acp-hands.sh` — PATH-safe ACP launcher for Zed `agent_servers` and systemd: attach mode bridges Zed stdio to the daemon socket; `serve` mode starts the daemon with the per-CLI child command (`opencode acp`, `agy acp --agent cognitive-executor` without skip-permissions by default, `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio`, `cursor-agent acp`, `gemini --acp --approval-mode auto_edit`, plus scaffolded `claude-agent-acp`, `codex-acp`, `muse-code-acp`). `CL_DRY_RUN=1` prints the resolved command. `zed/settings.json.template` (repo root) carries the canonical 5-harness Zed registration.
+- `acp-hands.sh` — PATH-safe ACP launcher for Zed `agent_servers` and systemd: attach mode bridges Zed stdio to the daemon socket; `serve` mode starts the daemon with the per-CLI child command (`opencode acp`, `agy acp --agent cognitive-executor` without skip-permissions by default, `grok --no-auto-update agent --always-approve stdio`, `cursor-agent acp`, `gemini --acp --approval-mode auto_edit`, plus scaffolded `claude-agent-acp`, `codex-acp`, `muse-code-acp`). `CL_DRY_RUN=1` prints the resolved command. `zed/settings.json.template` (repo root) carries the canonical 5-harness Zed registration.

 ## Key Risks & Invariants

diff --git a/scripts/acp-hands.sh b/scripts/acp-hands.sh
index 322f56c..a756857 100755
--- a/scripts/acp-hands.sh
+++ b/scripts/acp-hands.sh
@@ -77,9 +77,9 @@ _cl_serve_target() {
 	grok)
 		# --no-auto-update is a global grok flag and must precede the agent subcommand;
 		# agent-level --always-approve must precede stdio. Keeps stdout JSON-RPC pure.
-		# --agent is a global flag and must precede the agent subcommand.
-		# [agent] name in ~/.grok/config.toml is the same default.
-		child_cmd=(grok --no-auto-update --agent cognitive-executor agent --always-approve stdio)
+		# Grok's background ACP service rejects --agent; rely on [agent] name = "cognitive-executor"
+		# in ~/.grok/config.toml instead.
+		child_cmd=(grok --no-auto-update agent --always-approve stdio)
 		;;
 	cursor)
 		# Require standalone cursor-agent binary because ~/.local/bin/agent is symlinked to grok on unified hosts.
diff --git a/scripts/build_antigravity_plugin.py b/scripts/build_antigravity_plugin.py
index 1660606..af46efd 100644
--- a/scripts/build_antigravity_plugin.py
+++ b/scripts/build_antigravity_plugin.py
@@ -274,7 +274,7 @@ CLAUDE_LAUNCH_BRAIN_SH = """#!/usr/bin/env bash
 set -euo pipefail
 SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
 PROMPT_FILE="$SCRIPT_DIR/../prompts/brain.md"
-exec claude --system-prompt-file "$PROMPT_FILE" --tools "" --strict-mcp-config --setting-sources "" "$@"
+exec claude --system-prompt-file "$PROMPT_FILE" --tools "" --disallowedTools "mcp__*" --strict-mcp-config --setting-sources "" "$@"
 """


@@ -569,12 +569,12 @@ GEMINI_BANNER = """> **Gemini CLI (`gemini`) platform layer (generated; edit the
 > - `todowrite`/`todoread`: built-in `write_todos` (`Ctrl+T`). Smart Compact: built-in `/compress`. Goal tracking: Kanban task file + `write_todos`.
 > - `subagent`: built-in `@cognitive-discovery`, `@codebase_investigator`, `@generalist`.
 > - ZAC deny list: `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.
-> - Skills: extension `skills/` + `~/.gemini/skills/` (keep `~/.agents/skills/` absent while OpenCode runs on the same machine).
+> - Skills: extension `skills/` only (keep `~/.gemini/skills/` and `~/.agents/skills/` absent to avoid duplicate skill conflicts).
 """


 def _copy_unsplit_skills(target_plugin: Path, out: dict[Path, bytes]) -> None:
-    """Copy all 25 HQ skills verbatim from `skill-templates/` into `target_plugin/skills/`."""
+    """Copy all 27 HQ skills verbatim from `skill-templates/` into `target_plugin/skills/`."""
     for skill_dir in sorted(p for p in SKILL_SRC.iterdir() if p.is_dir()):
         if not (skill_dir / "SKILL.md").is_file():
             continue
diff --git a/scripts/check_docs_sync.py b/scripts/check_docs_sync.py
index 75a548b..689bf98 100644
--- a/scripts/check_docs_sync.py
+++ b/scripts/check_docs_sync.py
@@ -32,7 +32,7 @@ SKIP_DIRS = {
     "context-reports",
 }
 SKIP_NAMES = {"index.md"}  # generated memory index mirrors references
-TEXT_SUFFIXES = {".md", ".json", ".py", ".toml", ".txt", ".js"}
+TEXT_SUFFIXES = {".md", ".json", ".py", ".toml", ".txt", ".js", ".sh", ".service"}


 def _deny_set(path: Path) -> set[str]:
diff --git a/scripts/shell-aliases.sh b/scripts/shell-aliases.sh
index 1bd8d52..7d35013 100755
--- a/scripts/shell-aliases.sh
+++ b/scripts/shell-aliases.sh
@@ -189,7 +189,7 @@ grok-brain() {

 gemini-brain() {
 	local gemini_dir=""
-	if [[ -d "$HOME/.gemini/extensions/cognitive-lead-gemini" && ! -L "$HOME/.gemini/extensions/cognitive-lead-gemini" ]]; then
+	if [[ -d "$HOME/.gemini/extensions/cognitive-lead-gemini" && -f "$HOME/.gemini/extensions/cognitive-lead-gemini/prompts/brain.md" ]]; then
 		gemini_dir="$HOME/.gemini/extensions/cognitive-lead-gemini"
 	else
 		gemini_dir="$_CL_REPO_ROOT/harnesses/cognitive-lead-gemini"
diff --git a/scripts/smoke_test_setup.py b/scripts/smoke_test_setup.py
new file mode 100755
index 0000000..bfcfab3
--- /dev/null
+++ b/scripts/smoke_test_setup.py
@@ -0,0 +1,623 @@
+#!/usr/bin/env python3
+# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+"""Unified offline + live setup smoke test suite for Cognitive Lead AI HQ.
+
+Stdlib-only. Uses injectable ``run_cmd``, ``probe_port``, and ``which_fn``
+callbacks so every live check (systemd crash-loop detection, TCP ports, CLI
+availability, relay token hygiene) is deterministically unit-testable offline.
+"""
+
+from __future__ import annotations
+
+import argparse
+from dataclasses import asdict, dataclass
+import json
+import os
+from pathlib import Path
+import plistlib
+import re
+import shutil
+import socket
+import stat
+import subprocess
+import sys
+import tomllib
+from typing import Callable, Optional
+import xml.etree.ElementTree as ET
+
+REPO_ROOT = Path(__file__).resolve().parent.parent
+
+ALL_HARNESSES: tuple[str, ...] = (
+    "agy",
+    "opencode",
+    "cursor",
+    "grok",
+    "gemini",
+    "claude",
+    "codex",
+    "muse",
+)
+ACTIVE_CLIS: tuple[tuple[str, str], ...] = (
+    ("opencode", "opencode"),
+    ("agy", "agy"),
+    ("cursor", "cursor-agent"),
+    ("grok", "grok"),
+    ("gemini", "gemini"),
+)
+SYSTEMD_UNITS: tuple[str, ...] = (
+    "brain-viewer",
+    "mcp-brain",
+    "mcp-context",
+    "mcp-lint",
+    "mcp-memory",
+    "mcp-planner",
+    "mcp-browser",
+    "acp-agy",
+    "acp-cursor",
+    "acp-gemini",
+    "acp-grok",
+    "acp-opencode",
+    "code-server",
+    "web-shell",
+    "zen-bridge",
+)
+LOOPBACK_PORTS: tuple[int, ...] = (8101, 8102, 8103, 8105, 8106, 8107, 8108, 8109, 8110)
+
+RunCmdFn = Callable[..., subprocess.CompletedProcess[str]]
+ProbePortFn = Callable[[str, int, float], bool]
+WhichFn = Callable[[str], Optional[str]]
+
+
+@dataclass(frozen=True)
+class CheckResult:
+    """Single smoke-test check outcome."""
+
+    name: str
+    ok: bool
+    detail: str
+
+
+def _default_run_cmd(
+    argv: list[str],
+    *,
+    cwd: Optional[Path] = None,
+    env: Optional[dict[str, str]] = None,
+) -> subprocess.CompletedProcess[str]:
+    """Execute a subprocess without shell interpolation."""
+    return subprocess.run(
+        argv,
+        cwd=str(cwd) if cwd else None,
+        env=env,
+        capture_output=True,
+        text=True,
+        check=False,
+    )
+
+
+def _default_probe_port(host: str, port: int, timeout: float = 2.0) -> bool:
+    """Return True when a loopback TCP port accepts a connection."""
+    try:
+        with socket.create_connection((host, port), timeout=timeout):
+            return True
+    except OSError:
+        return False
+
+
+def _parse_kv(output: str) -> dict[str, str]:
+    """Parse ``KEY=VALUE`` lines emitted by ``systemctl --user show``."""
+    parsed: dict[str, str] = {}
+    for line in output.splitlines():
+        if "=" in line:
+            k, v = line.split("=", 1)
+            parsed[k.strip()] = v.strip()
+    return parsed
+
+
+def check_repo_configs(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
+    """Validate `.opencode/cognitive-mode.json` and `scripts/acp-hands.sh` Grok rule."""
+    results: list[CheckResult] = []
+    mode_path = repo_root / ".opencode" / "cognitive-mode.json"
+    try:
+        data = json.loads(mode_path.read_text(encoding="utf-8"))
+        mode = data.get("mode")
+        ok = mode in {"manual", "relay"}
+        results.append(
+            CheckResult(
+                "repo.cognitive_mode",
+                ok,
+                f"mode={mode!r}" if ok else f"invalid mode={mode!r}",
+            )
+        )
+    except Exception as exc:
+        results.append(CheckResult("repo.cognitive_mode", False, str(exc)))
+
+    acp_sh = repo_root / "scripts" / "acp-hands.sh"
+    try:
+        text = acp_sh.read_text(encoding="utf-8")
+        # Extract the grok) case arm so we fail if --agent ever creeps back in.
+        m = re.search(r"^\s*grok\)(.*?)^\s*;;", text, flags=re.MULTILINE | re.DOTALL)
+        if not m:
+            results.append(CheckResult("repo.acp_hands_grok", False, "grok) arm missing"))
+        else:
+            arm = m.group(1)
+            # Ignore comment lines when scanning for the rejected --agent flag.
+            code_lines = "\n".join(
+                ln for ln in arm.splitlines() if not ln.lstrip().startswith("#")
+            )
+            ok = "--agent" not in code_lines
+            results.append(
+                CheckResult(
+                    "repo.acp_hands_grok",
+                    ok,
+                    "no --agent flag" if ok else "grok) arm passes --agent",
+                )
+            )
+    except Exception as exc:
+        results.append(CheckResult("repo.acp_hands_grok", False, str(exc)))
+    return results
+
+
+def check_harnesses(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
+    """Verify all 8 harness bundles (including codex/muse scaffolds) meet invariants."""
+    results: list[CheckResult] = []
+    harnesses_dir = repo_root / "harnesses"
+    for name in ALL_HARNESSES:
+        hdir = harnesses_dir / f"cognitive-lead-{name}"
+        exists = hdir.is_dir()
+        results.append(
+            CheckResult(
+                f"harness.{name}.dir",
+                exists,
+                str(hdir.relative_to(repo_root)) if exists else "missing directory",
+            )
+        )
+        if not exists:
+            continue
+        # Parse every JSON/TOML config file inside the bundle.
+        for jf in sorted(hdir.rglob("*.json")):
+            try:
+                json.loads(jf.read_text(encoding="utf-8"))
+            except Exception as exc:
+                results.append(CheckResult(f"harness.{name}.json", False, f"{jf}: {exc}"))
+        for tf in sorted(hdir.rglob("*.toml")):
+            try:
+                tomllib.loads(tf.read_text(encoding="utf-8"))
+            except Exception as exc:
+                results.append(CheckResult(f"harness.{name}.toml", False, f"{tf}: {exc}"))
+
+    # Antigravity web timeout + rule text.
+    try:
+        agy_mcp = json.loads(
+            (harnesses_dir / "cognitive-lead-agy" / "mcp_config.json").read_text(encoding="utf-8")
+        )
+        agy_web_t = agy_mcp.get("mcpServers", {}).get("web", {}).get("timeoutSeconds")
+        results.append(
+            CheckResult(
+                "harness.agy.web_timeout",
+                agy_web_t == 960,
+                f"timeoutSeconds={agy_web_t}",
+            )
+        )
+    except Exception as exc:
+        results.append(CheckResult("harness.agy.web_timeout", False, str(exc)))
+
+    # OpenCode V2 schema + blowsh timeout.
+    try:
+        oc_tpl = json.loads(
+            (harnesses_dir / "cognitive-lead-opencode" / "opencode.json.template").read_text(
+                encoding="utf-8"
+            )
+        )
+        oc_servers = oc_tpl.get("mcp", {}).get("servers", {})
+        oc_blowsh_t = oc_servers.get("blowsh", {}).get("timeout", {}).get("execution")
+        results.append(
+            CheckResult(
+                "harness.opencode.v2_schema",
+                isinstance(oc_servers, dict)
+                and "custom_context" in oc_servers
+                and oc_blowsh_t == 960000,
+                f"servers={len(oc_servers)}, blowsh.execution={oc_blowsh_t}",
+            )
+        )
+    except Exception as exc:
+        results.append(CheckResult("harness.opencode.v2_schema", False, str(exc)))
+
+    # Grok TOML invariants + web timeout.
+    try:
+        grok_cfg = tomllib.loads(
+            (harnesses_dir / "cognitive-lead-grok" / "config.toml.template").read_text(
+                encoding="utf-8"
+            )
+        )
+        grok_ok = (
+            grok_cfg.get("compat", {}).get("cursor", {}).get("hooks") is False
+            and grok_cfg.get("features", {}).get("cursor_hook_entries") is False
+            and grok_cfg.get("agent", {}).get("name") == "cognitive-executor"
+            and grok_cfg.get("mcp_servers", {}).get("web", {}).get("tool_timeout_sec") == 960
+        )
+        results.append(
+            CheckResult("harness.grok.invariants", grok_ok, "cursor_hook_entries/agent/timeout")
+        )
+    except Exception as exc:
+        results.append(CheckResult("harness.grok.invariants", False, str(exc)))
+
+    # Gemini extension timeout + no forbidden ~/.gemini/skills/ reference.
+    try:
+        gem_ext = json.loads(
+            (harnesses_dir / "cognitive-lead-gemini" / "gemini-extension.json").read_text(
+                encoding="utf-8"
+            )
+        )
+        gem_web_t = gem_ext.get("mcpServers", {}).get("web", {}).get("timeout")
+        gem_md = (harnesses_dir / "cognitive-lead-gemini" / "GEMINI.md").read_text(encoding="utf-8")
+        gem_md_ok = "Extension `skills/` only" in gem_md and "Extension skills +" not in gem_md
+        results.append(
+            CheckResult(
+                "harness.gemini.invariants",
+                gem_web_t == 960000 and gem_md_ok,
+                f"web.timeout={gem_web_t}, clean_gemini_md={gem_md_ok}",
+            )
+        )
+    except Exception as exc:
+        results.append(CheckResult("harness.gemini.invariants", False, str(exc)))
+
+    # Claude Brain launcher includes --disallowedTools "mcp__*".
+    try:
+        claude_sh = (
+            harnesses_dir / "cognitive-lead-claude" / "scripts" / "launch-brain.sh"
+        ).read_text(encoding="utf-8")
+        results.append(
+            CheckResult(
+                "harness.claude.disallowed_tools",
+                '--disallowedTools "mcp__*"' in claude_sh,
+                "present" if '--disallowedTools "mcp__*"' in claude_sh else "missing",
+            )
+        )
+    except Exception as exc:
+        results.append(CheckResult("harness.claude.disallowed_tools", False, str(exc)))
+
+    # Stale "Manual or Automatic" rule wording check across active rules.
+    for rel in (
+        "cognitive-lead-agy/rules/antigravity-hands.md",
+        "cognitive-lead-cursor/rules/cursor-hands.mdc",
+        "cognitive-lead-gemini/GEMINI.md",
+    ):
+        try:
+            txt = (harnesses_dir / rel).read_text(encoding="utf-8")
+            ok = "Manual or Automatic" not in txt
+            results.append(
+                CheckResult(
+                    f"harness.rule.{rel.split('/')[0]}",
+                    ok,
+                    "no stale Automatic wording" if ok else "found 'Manual or Automatic'",
+                )
+            )
+        except Exception as exc:
+            results.append(CheckResult(f"harness.rule.{rel.split('/')[0]}", False, str(exc)))
+    return results
+
+
+def check_service_units(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
+    """Validate systemd, launchd plist, and Windows XML service definitions."""
+    results: list[CheckResult] = []
+    services_dir = repo_root / "services"
+
+    for unit in sorted(services_dir.glob("*.service")):
+        text = unit.read_text(encoding="utf-8")
+        has_nvm_pin = ".nvm/versions/node/v" in text
+        results.append(
+            CheckResult(
+                f"unit.{unit.name}.no_nvm_pin",
+                not has_nvm_pin,
+                "ok" if not has_nvm_pin else "hardcoded .nvm/versions/node/v path",
+            )
+        )
+        # Ensure any explicit --host binds loopback only.
+        hosts = re.findall(r"--host(?:=|\s+)([A-Za-z0-9.:-]+)", text)
+        bad_hosts = [h for h in hosts if h not in {"127.0.0.1", "localhost", "::1"}]
+        if bad_hosts:
+            results.append(
+                CheckResult(f"unit.{unit.name}.loopback", False, f"non-loopback hosts={bad_hosts}")
+            )
+        if unit.name == "mcp-brain.service":
+            has_wd = bool(re.search(r"^WorkingDirectory=\S+", text, flags=re.MULTILINE))
+            results.append(
+                CheckResult("unit.mcp-brain.working_dir", has_wd, "present" if has_wd else "missing")
+            )
+
+    for plist_path in sorted((services_dir / "launchd").glob("*.plist")):
+        try:
+            with plist_path.open("rb") as fh:
+                plistlib.load(fh)
+            results.append(CheckResult(f"launchd.{plist_path.name}", True, "valid plist"))
+        except Exception as exc:
+            results.append(CheckResult(f"launchd.{plist_path.name}", False, str(exc)))
+
+    for xml_path in sorted((services_dir / "windows").glob("*.xml")):
+        try:
+            raw_xml = xml_path.read_text(encoding="utf-8")
+            # Git stores the template as UTF-8 while keeping encoding="UTF-16" for schtasks.
+            ET.fromstring(raw_xml.replace('encoding="UTF-16"', 'encoding="UTF-8"', 1))
+            results.append(CheckResult(f"windows.{xml_path.name}", True, "valid xml"))
+        except Exception as exc:
+            results.append(CheckResult(f"windows.{xml_path.name}", False, str(exc)))
+
+    return results
+
+
+def check_offline_scripts(
+    repo_root: Path = REPO_ROOT,
+    *,
+    run_cmd: RunCmdFn = _default_run_cmd,
+) -> list[CheckResult]:
+    """Run fast read-only repository check scripts."""
+    commands = [
+        ("script.check_docs_sync", [sys.executable, "scripts/check_docs_sync.py"]),
+        (
+            "script.build_antigravity_plugin_check",
+            [sys.executable, "scripts/build_antigravity_plugin.py", "--check"],
+        ),
+        (
+            "script.assemble_system_prompt_check",
+            [sys.executable, "scripts/prompt-build/assemble_system_prompt.py", "--check"],
+        ),
+        ("script.bash_n_acp_hands", ["bash", "-n", "scripts/acp-hands.sh"]),
+        ("script.bash_n_shell_aliases", ["bash", "-n", "scripts/shell-aliases.sh"]),
+    ]
+    results: list[CheckResult] = []
+    for name, argv in commands:
+        proc = run_cmd(argv, cwd=repo_root)
+        ok = proc.returncode == 0
+        detail = (proc.stdout or proc.stderr).strip().splitlines()
+        results.append(CheckResult(name, ok, detail[0] if detail else f"exit={proc.returncode}"))
+    return results
+
+
+def check_systemd_units(
+    units: tuple[str, ...] = SYSTEMD_UNITS,
+    *,
+    run_cmd: RunCmdFn = _default_run_cmd,
+) -> list[CheckResult]:
+    """Verify every systemd user unit is active/running without crash-looping."""
+    results: list[CheckResult] = []
+    bad_substates = {"auto-restart", "failed", "dead"}
+    for unit in units:
+        proc = run_cmd(
+            [
+                "systemctl",
+                "--user",
+                "show",
+                "-p",
+                "ActiveState,SubState,NRestarts,Result",
+                f"{unit}.service",
+            ]
+        )
+        if proc.returncode != 0:
+            results.append(
+                CheckResult(f"systemd.{unit}", False, proc.stderr.strip() or f"exit={proc.returncode}")
+            )
+            continue
+        kv = _parse_kv(proc.stdout)
+        active = kv.get("ActiveState", "")
+        sub = kv.get("SubState", "")
+        result = kv.get("Result", "")
+        restarts = kv.get("NRestarts", "0")
+        ok = active == "active" and sub == "running" and result in {"success", ""}
+        results.append(
+            CheckResult(
+                f"systemd.{unit}",
+                ok,
+                f"ActiveState={active} SubState={sub} NRestarts={restarts} Result={result}",
+            )
+        )
+    return results
+
+
+def check_loopback_ports(
+    ports: tuple[int, ...] = LOOPBACK_PORTS,
+    *,
+    probe_port: ProbePortFn = _default_probe_port,
+) -> list[CheckResult]:
+    """Check loopback TCP reachability for every HQ singleton HTTP service."""
+    results: list[CheckResult] = []
+    for port in ports:
+        ok = probe_port("127.0.0.1", port, 2.0)
+        results.append(CheckResult(f"port.127.0.0.1:{port}", ok, "listening" if ok else "unreachable"))
+    return results
+
+
+def check_relay_hygiene(
+    repo_root: Path = REPO_ROOT,
+    home: Optional[Path] = None,
+) -> list[CheckResult]:
+    """Verify relay token permissions and absence of conflicting manual override."""
+    home_dir = home or Path.home()
+    results: list[CheckResult] = []
+    token_path = home_dir / ".config" / "opencode" / "brain-viewer-relay.token"
+    if token_path.is_symlink():
+        results.append(CheckResult("relay.token", False, "token file must not be a symlink"))
+    elif not token_path.exists():
+        results.append(CheckResult("relay.token", False, f"missing: {token_path}"))
+    else:
+        mode = stat.S_IMODE(token_path.lstat().st_mode)
+        results.append(
+            CheckResult("relay.token", mode == 0o600, f"mode={oct(mode)}")
+        )
+
+    mode_path = repo_root / ".opencode" / "cognitive-mode.json"
+    override_path = home_dir / ".config" / "systemd" / "user" / "mcp-brain.service.d" / "override.conf"
+    if mode_path.is_file():
+        try:
+            cfg = json.loads(mode_path.read_text(encoding="utf-8"))
+        except Exception as exc:
+            results.append(CheckResult("relay.override_conflict", False, f"bad cognitive-mode.json: {exc}"))
+            return results
+        if cfg.get("mode") == "relay" and override_path.is_file():
+            ov_lines = [
+                ln.strip()
+                for ln in override_path.read_text(encoding="utf-8").splitlines()
+                if ln.strip() and not ln.strip().startswith(("#", ";"))
+            ]
+            conflict = next(
+                (ln for ln in ov_lines if re.search(r"COGNITIVE_MODE\s*=\s*(manual|automatic)\b", ln)),
+                None,
+            )
+            if conflict:
+                results.append(
+                    CheckResult(
+                        "relay.override_conflict",
+                        False,
+                        f"override.conf conflicts with relay mode: {conflict}",
+                    )
+                )
+            else:
+                results.append(CheckResult("relay.override_conflict", True, "no conflict"))
+        else:
+            results.append(CheckResult("relay.override_conflict", True, "ok"))
+    return results
+
+
+def check_host_clis_and_installs(
+    repo_root: Path = REPO_ROOT,
+    *,
+    home: Optional[Path] = None,
+    which_fn: WhichFn = shutil.which,
+    run_cmd: RunCmdFn = _default_run_cmd,
+) -> list[CheckResult]:
+    """Verify active CLI binaries, global skill hygiene, and ACP dry-run wrappers."""
+    home_dir = home or Path.home()
+    results: list[CheckResult] = []
+    # Include standard user bin paths in PATH for non-login shells.
+    extra_bins = [
+        str(home_dir / ".local" / "bin"),
+        str(home_dir / ".opencode" / "bin"),
+    ]
+    env = dict(os.environ)
+    env["PATH"] = ":".join(extra_bins + [env.get("PATH", "")])
+
+    for target, binary in ACTIVE_CLIS:
+        found = which_fn(binary) or next(
+            (
+                str(Path(b) / binary)
+                for b in extra_bins
+                if (Path(b) / binary).is_file() and os.access(Path(b) / binary, os.X_OK)
+            ),
+            None,
+        )
+        results.append(CheckResult(f"cli.{binary}", bool(found), found or "not found in PATH"))
+        dry_env = dict(env)
+        dry_env["CL_DRY_RUN"] = "1"
+        proc = run_cmd(["bash", "scripts/acp-hands.sh", "serve", target], cwd=repo_root, env=dry_env)
+        results.append(
+            CheckResult(
+                f"acp.dry_run.{target}",
+                proc.returncode == 0,
+                proc.stdout.strip() or proc.stderr.strip(),
+            )
+        )
+
+    gem_ext = home_dir / ".gemini" / "extensions" / "cognitive-lead-gemini"
+    gem_ok = gem_ext.exists() and (gem_ext / "prompts" / "brain.md").is_file()
+    results.append(
+        CheckResult(
+            "install.gemini_extension",
+            gem_ok,
+            str(gem_ext) if gem_ok else "missing extension or prompts/brain.md",
+        )
+    )
+    for forbidden in (home_dir / ".gemini" / "skills", home_dir / ".agents" / "skills"):
+        results.append(
+            CheckResult(
+                f"install.absent.{forbidden.parent.name}_{forbidden.name}",
+                not forbidden.exists(),
+                "absent" if not forbidden.exists() else f"unexpected dir: {forbidden}",
+            )
+        )
+    return results
+
+
+def check_brain_viewer_unit_path(
+    repo_root: Path = REPO_ROOT,
+    *,
+    home: Optional[Path] = None,
+    which_fn: Optional[Callable[[str, str], Optional[str]]] = None,
+) -> list[CheckResult]:
+    """Verify every Brain harness CLI and `node` resolves under `brain-viewer.service` PATH."""
+    home_dir = home or Path.home()
+    unit_path = repo_root / "services" / "brain-viewer.service"
+    try:
+        text = unit_path.read_text(encoding="utf-8")
+    except Exception as exc:
+        return [CheckResult("unit_path.brain_viewer", False, str(exc))]
+    m = re.search(r"^Environment=PATH=(.+)$", text, flags=re.MULTILINE)
+    if not m:
+        return [CheckResult("unit_path.brain_viewer", False, "missing Environment=PATH in brain-viewer.service")]
+    unit_env_path = m.group(1).strip().replace("%h", str(home_dir))
+    resolver = which_fn or (lambda cmd, path_val: shutil.which(cmd, path=path_val))
+    results: list[CheckResult] = []
+    for binary in ("opencode", "agy", "grok", "gemini", "node"):
+        resolved = resolver(binary, unit_env_path)
+        results.append(
+            CheckResult(
+                f"unit_path.brain_viewer.{binary}",
+                bool(resolved),
+                resolved or f"missing under PATH={unit_env_path}",
+            )
+        )
+    return results
+
+
+def run_suite(
+    *,
+    offline: bool = False,
+    with_pytest: bool = False,
+    repo_root: Path = REPO_ROOT,
+) -> list[CheckResult]:
+    """Run offline checks, plus optional live host checks and pytest."""
+    results: list[CheckResult] = []
+    results.extend(check_repo_configs(repo_root))
+    results.extend(check_harnesses(repo_root))
+    results.extend(check_service_units(repo_root))
+    results.extend(check_offline_scripts(repo_root))
+
+    if not offline:
+        results.extend(check_systemd_units())
+        results.extend(check_loopback_ports())
+        results.extend(check_relay_hygiene(repo_root))
+        results.extend(check_brain_viewer_unit_path(repo_root))
+        results.extend(check_host_clis_and_installs(repo_root))
+
+    if with_pytest:
+        py = repo_root / "mcp-brain-bridge" / ".venv" / "bin" / "python"
+        proc = _default_run_cmd(
+            [str(py), "-m", "pytest", "tests/", "mcp-lint-server/tests/", "-q"],
+            cwd=repo_root,
+        )
+        tail = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else f"exit={proc.returncode}"
+        results.append(CheckResult("pytest.full", proc.returncode == 0, tail))
+    return results
+
+
+def main(argv: Optional[list[str]] = None) -> int:
+    """CLI entrypoint for `scripts/smoke_test_setup.py`."""
+    parser = argparse.ArgumentParser(description="Cognitive Lead HQ setup smoke test suite")
+    parser.add_argument("--offline", action="store_true", help="Skip live systemd/port/CLI checks")
+    parser.add_argument("--with-pytest", action="store_true", help="Also run full pytest suites")
+    parser.add_argument("--json", action="store_true", help="Emit JSON results")
+    args = parser.parse_args(argv)
+
+    results = run_suite(offline=args.offline, with_pytest=args.with_pytest)
+    failed = [r for r in results if not r.ok]
+
+    if args.json:
+        print(json.dumps({"ok": not failed, "results": [asdict(r) for r in results]}, indent=2))
+    else:
+        for r in results:
+            badge = "PASS" if r.ok else "FAIL"
+            print(f"[{badge}] {r.name}: {r.detail}")
+        print(f"Summary: {len(results) - len(failed)}/{len(results)} passed")
+    return 0 if not failed else 1
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/services/DECISIONS.md b/services/DECISIONS.md
index eb52860..977291e 100644
--- a/services/DECISIONS.md
+++ b/services/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: services

+## [2026-12-29] ADR-006: Pin `WorkingDirectory` on `mcp-brain.service` and drop hardcoded NVM Node path in `brain-viewer.service`
+
+- **Context:** `services/mcp-brain.service` lacked `WorkingDirectory=`, causing `Path.cwd()` lookups to resolve against `%h`. `services/brain-viewer.service` pinned `%h/.nvm/versions/node/v26.13.1/bin`, breaking `node`-wrapped CLIs on NVM Node upgrades.
+- **Decision:** Set `WorkingDirectory=%h/.config/opencode/mcp-brain-bridge` on `mcp-brain.service` and strip the version-pinned NVM segment from `brain-viewer.service` `Environment=PATH`.
+- **Consequences:** Bridge `.env` and cwd lookups resolve deterministically, and `brain-viewer.service` survives Node upgrades.
+- **Rollback:** Remove `WorkingDirectory=` from `services/mcp-brain.service` and restore the NVM bin path in `services/brain-viewer.service`.
+
 ## [2026-10-06] ADR-001: Initial Slice Baseline

 - **Context:** Baseline documentation initialized via init-folder-docs.
diff --git a/services/README.md b/services/README.md
index 851c57d..dc24368 100644
--- a/services/README.md
+++ b/services/README.md
@@ -13,7 +13,7 @@ OS service singletons for MCP daemons: systemd units plus launchd plists and Win
 - `code-server.service` — Browser VS Code IDE on `127.0.0.1:8080` (optional): loopback `code-server` paired with the integrated right-side terminal for Hands launchers (`agy-hands`, `oc-hands`, `grok-hands`). See `docs/code-server.md`.
 - `mcp-telegram.service` — Telegram sync service unit.
 - `web-shell.service` — Browser web shell: `ttyd` + `tmux` on `127.0.0.1:7681` with an OSC 52 clipboard bridge. Credentials live in `~/.config/web-shell/env` (`EnvironmentFile`, mode 0600, zero secrets in the unit); `KillMode=process` keeps tmux sessions alive across restarts. See `docs/web-shell.md`.
-- `zen-bridge.service` — not an MCP daemon: the loopback gateway sidecar on `127.0.0.1:8081` that the Brain uses as its provider hop (`BRAIN_API_BASE`). Reads the single global `.env` and launches through the venv built by `uv`.
+- `zen-bridge.service` — not an MCP daemon: the optional loopback gateway sidecar on `127.0.0.1:8081` (retired from the Brain `brain_turn` path; Brain turns use loopback Brain ACP Chat relay). Reads the single global `.env` and launches through the venv built by `uv`.
 - `acp-opencode.service` / `acp-agy.service` / `acp-grok.service` / `acp-cursor.service` / `acp-gemini.service` — Persistent ACP daemons (not MCP): each keeps one CLI agent child alive behind a `0600` Unix socket under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` so Zed Remote SSH disconnects never kill sessions. `ExecStart` runs `%h/.config/opencode/scripts/acp-hands.sh serve <cli>` with `KillMode=mixed` and `TimeoutStopSec=15`; zero secrets in unit files. See `scripts/acp_daemon.py` and ADR-004/ADR-005.
 - `launchd/ai.cognitivelead.mcp-*.plist` — macOS launchd singletons mirroring the systemd units.
 - `windows/mcp-singleton-template.xml` — Windows singleton template.
diff --git a/services/brain-viewer.service b/services/brain-viewer.service
index ca0b429..390e77c 100644
--- a/services/brain-viewer.service
+++ b/services/brain-viewer.service
@@ -6,7 +6,7 @@ Wants=network-online.target
 [Service]
 Type=simple
 WorkingDirectory=%h/cognitive-lead-hq
-Environment=PATH=%h/.local/bin:%h/.opencode/bin:%h/.nvm/versions/node/v26.13.1/bin:/usr/local/bin:/usr/bin:/bin
+Environment=PATH=%h/.local/bin:%h/.opencode/bin:/usr/local/bin:/usr/bin:/bin
 ExecStart=%h/.local/bin/uv run --with 'agent-client-protocol>=0.6,<1.0' --with 'httpx>=0.27' --with 'starlette>=0.40' --with 'uvicorn>=0.30' python brain-viewer/server.py --host 127.0.0.1 --port 8110 --secure-cookies
 Restart=on-failure
 RestartSec=3
diff --git a/services/mcp-brain.service b/services/mcp-brain.service
index b37056b..116f52f 100644
--- a/services/mcp-brain.service
+++ b/services/mcp-brain.service
@@ -5,6 +5,7 @@ Wants=network-online.target

 [Service]
 Type=simple
+WorkingDirectory=%h/.config/opencode/mcp-brain-bridge
 ExecStart=%h/.config/opencode/mcp-brain-bridge/.venv/bin/python %h/.config/opencode/mcp-brain-bridge/server.py
 Environment=MCP_TRANSPORT=streamable-http
 # Credentials resolve via the bridge's own .env self-load
diff --git a/skill-templates/brain-orchestration/SKILL.md b/skill-templates/brain-orchestration/SKILL.md
index aa72aad..75adda3 100644
--- a/skill-templates/brain-orchestration/SKILL.md
+++ b/skill-templates/brain-orchestration/SKILL.md
@@ -32,7 +32,7 @@ The 9-step production line: discovery, optional brainstorm (required only when c

 The platform selects one of two code-backed cognitive modes from a project mode setting; an environment override wins. `manual` (default) is the external courier: fenced XML and a saved report path for the Manager to relay. `relay` runs `brain_turn` through the loopback Brain ACP Chat relay, which exports provenance-locked inbox pointers and records a `Handoff-ID:` ack plus diff-hash spin guard. Legacy `automatic` fails closed to `manual`. Cognitive mode is separate from chat delivery posture (`manual | assisted | auto`). `MODE_LOCKED_MANUAL` means `brain_turn` made no Brain call because `manual` is active. `RELAY_APPROVAL_REQUIRED` and `HUMAN_GATE_REQUIRED` mean executable XML was withheld pending Manager approval. `RELAY_PAUSED` means the relay session is paused and the Hands must stop. External courier mode and autopilot are independent axes.

-Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. Approval and closure questions ride the question tool; a required tool reported unavailable pauses with the relay block.
+Manual mode: supervised approvals, the Manager gates each handoff. Autopilot: one plan-approval pause, then chained turns; only Relay questions and hard blockers interrupt. Approval phrases match as English literals only; blanket acknowledgements never count. In Relay Mode, human approval and closure gates pause idle and wait for Brain ACP Chat rather than invoking the shell `question` tool; in direct supervised mode, approval and closure questions ride the question tool and a required tool reported unavailable pauses with the relay block.

 ## Output Contracts

diff --git a/skill-templates/code-search/SKILL.md b/skill-templates/code-search/SKILL.md
index 42b96ba..411c0d5 100644
--- a/skill-templates/code-search/SKILL.md
+++ b/skill-templates/code-search/SKILL.md
@@ -5,7 +5,7 @@ description: Mandatory workflow for exploring the codebase and gathering context

 # Code Search & Discovery Strategy

-You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In automatic or relay mode you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.
+You are the Executor. Your job is to extract codebase context so the Orchestrator can reason from it. Check `.opencode/cognitive-mode.json` first, with the `COGNITIVE_MODE` override; a missing or malformed config fails safe to manual. In relay mode (legacy `automatic` fails closed to `manual`) you feed the Brain directly through `brain_turn`; in manual mode you compile ONE self-contained report and hand only its path to the Manager. Never call `brain_turn` in manual mode.

 **CRITICAL GUARDRAIL:** You MUST NOT read, analyze, or process generated report files (`context-reports/*.md`) yourself. Inline tool output — graph query results, signature text, tree output — is yours to use; the files those tools write are hand-off artifacts only.

@@ -31,7 +31,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act

 5. **Extract signatures only for structural breadth.** `custom_context_extract_signatures({ file_path, project_root?, max_chars?, path? })` on a file or directory. `file_path` is canonical; `path` is a backward-compatible alias and two distinct values are a conflict error. The inline text is capped by `max_chars` (clamped to 2000..60000, default 12000) and the result reports `Truncated`, `Original-Chars`, `Returned-Chars` and `Cap`; the full text is always written under `context-reports/`.

-6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in automatic or relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.
+6. **Halt and hand over.** The report ends with the tree report path plus the `Context-Paths` manifest, and that manifest is what `brain_turn(context_paths=[...])` carries in relay mode. In manual mode, use ONE consolidated `custom_context.read_source_files` call (`notes`, `tree_path`, `graph_questions`, `signature_paths`, `paths`, optional `output_name`) to produce ONE single file under `context-reports/`. Do not create separate tree, graph, or signature report files and do not emit a `Context-Paths` manifest. Return ONLY ``Discovery report ready at `context-reports/<file>.md` — copy and send this file to the external Brain.`` Never call `brain_turn` in manual mode. Full reads via `custom_context_read_source_files` only after steps 2–5; native `read` bounded 2000 lines / 50 KiB, page with `offset`/`limit`.

 ## Parallel Discovery

@@ -44,7 +44,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 - Every cited file path exists and the graph coverage line is not truncated, or the report states why it is.
 - Each claim that matters carries `file:line` from `explain_node` or a read.
 - At most 2–3 file bodies were read; the rest came from the graph or signatures.
-- The hand-off artifact exists (or the automatic-mode `context_paths` call returned).
+- The hand-off artifact exists (or the relay-mode `context_paths` call returned).

 ## Choosing the Right Tool

@@ -88,7 +88,7 @@ The same MCP tools are reachable across harnesses; use whichever surface the act
 | No `imports` edges               | ambiguous suffix or external package   | check `explain_node` on the importer; native `grep` for the source |
 | `Ambiguous 'main'`               | duplicate symbol names                 | pass the printed ID (`sym:path#name`)                              |
 | Signature tool says none         | Markdown/HTML/JSON has no declarations | read the file or query its sections                                |
-| Tool returned only a report path | `read_source_files` works that way     | automatic or relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |
+| Tool returned only a report path | `read_source_files` works that way     | relay: feed `brain_turn(context_paths=[...])`; manual: return ONLY the single saved `context-reports/<file>.md` path to the Manager |

 ## Vertical Slicing Strategy

diff --git a/tests/README.md b/tests/README.md
index 1042945..271de05 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -21,7 +21,7 @@ Offline-only verification suite for the HQ platform: Brain Bridge relay and fail
 - `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
 - `test_friction_sensor.py` — Offline friction recording, digest aggregation, Manager-gated export, and fail-soft QA/commit/relay hooks. `_load_context_server()` appends the context-server venv site-packages when `pathspec` is missing from the active test venv.
 - `test_prompt_sync.py` — Also pins inbox-pointer Relay Mode authorization and zero-copy-paste QA/review chaining in the executor and generated harness copies.
-- `golden/` — Golden fixtures for deterministic comparisons.
+- `fixtures/` — Shared fixtures for deterministic comparisons (plus `test_setup_smoke.py` covering unit files, all 8 harnesses, and `smoke_test_setup.py`).
 - `conftest.py` — Appends an ABI-matched `mcp-context-server/.venv` site-packages directory only when `pathspec` is absent, so targeted `mcp-brain-bridge/.venv` collection succeeds without shadowing the active interpreter.
 - `test_hybrid_graph.py` — Hybrid graph behavior plus unique-module `importlib` loads, so `sys.modules["server"]` never collides with `brain-viewer/server.py` and comment-extractor runs never leak a `MagicMock` `pathspec`.

@@ -42,7 +42,7 @@ Offline tests must own every path they write. Use the pytest `tmp_path` fixture
 - Offline only: live LLM HTTP paths are never touched in tests.
 - Prompt-sync tests are blocking gates; a drifted `system-prompt.md` must fail.
 - Prompt-sync also pins same-turn brainstorm Blueprint continuity, voice-normalization portability, always-English executor copies, and the bounded semantic emoji policy.
-- Prompt-sync and the LLM.txt suite pin `manual | relay` wording, the `10.0.0` install citation, relay cutover checks, the 19-tool registry, and the single-governed HQ slug guard.
+- Prompt-sync and the LLM.txt suite pin `manual | relay` wording, the `10.0.2` install citation, relay cutover checks, the 19-tool registry, and the single-governed HQ slug guard.
 - The retired OpenChamber render surface is pinned by absence: prompt-sync and tool-catalog tests fail if any `openchamber_*` tool name or the old render contract returns to a live prompt, agent, or docs surface.
 - Golden files are versioned truth; update them only with the behavior change that justifies the diff.
 - The zen-bridge suite replaces the upstream with a fake response object, so it never spends gateway quota.
diff --git a/tests/test_brain_capability.py b/tests/test_brain_capability.py
index 04f5768..da4a6db 100644
--- a/tests/test_brain_capability.py
+++ b/tests/test_brain_capability.py
@@ -181,3 +181,36 @@ def test_stage_implied_missing_blocks_even_when_unlisted():
     )
     with pytest.raises(capability.CapabilityBlockedError):
         capability.gate(manifest, stage="qa")
+
+
+def test_browser_family_planner_tools_and_extended_stages_supported():
+    assert "browser_" in capability.AVAILABLE_FAMILIES
+    planner_tools = {
+        "plan_propose",
+        "plan_materialize",
+        "schedule_tasks",
+        "claim_next",
+        "plan_status",
+        "sprint_stats",
+        "qa_budget",
+        "milestone_status",
+        "sprint_lock",
+        "sprint_daily_agenda",
+        "sprint_check_daily_quota",
+    }
+    assert planner_tools.issubset(capability.AVAILABLE_EXACT)
+    manifest = capability.evaluate(
+        referenced=["browser_snapshot", *sorted(planner_tools)],
+        required=["browser_snapshot", "plan_status"],
+        stage="planner",
+    )
+    assert manifest["browser_snapshot"] == "AVAILABLE"
+    assert manifest["plan_status"] == "AVAILABLE"
+    assert capability.STAGE_REQUIRED_TOOLS["sprint"] == ("sprint_daily_agenda",)
+    assert capability.STAGE_REQUIRED_TOOLS["planner"] == ("plan_status",)
+    assert capability.STAGE_REQUIRED_TOOLS["brainstorm"] == ("brain_turn",)
+    blocked = capability.evaluate(
+        referenced=[], required=[], stage="sprint", unavailable={"sprint_daily_agenda"}
+    )
+    with pytest.raises(capability.CapabilityBlockedError):
+        capability.gate(blocked, stage="sprint")
diff --git a/tests/test_brain_diff_attach.py b/tests/test_brain_diff_attach.py
index 1f209c8..3146be5 100644
--- a/tests/test_brain_diff_attach.py
+++ b/tests/test_brain_diff_attach.py
@@ -465,3 +465,46 @@ def test_summarize_generated_diff_guards_non_rename_archive_embedded_diff_hash_s
     assert "[generated-diff-summary:" not in raw_attached
     assert 'version = "1.0.1"' in raw_attached

+
+def test_task_and_diff_candidates_resolve_rel_against_explicit_project_root(
+    monkeypatch, tmp_path
+):
+    """Multi-project relay labels keep tasks/qa/... instead of collapsing to basename."""
+    hq_root = tmp_path / "hq"
+    hq_root.mkdir()
+    ext_root = tmp_path / "external-project"
+    qa_dir = ext_root / "tasks" / "qa"
+    qa_dir.mkdir(parents=True)
+    task_file = qa_dir / "901-external-task.md"
+    diff_body = _git_section("src/app.py", added_lines=["VALUE = 1"])
+    task_file.write_text(_injected_task_text(diff_body), encoding="utf-8")
+
+    monkeypatch.setattr(bridge, "_workspace_root", lambda: hq_root)
+    monkeypatch.setattr(
+        bridge, "_resolve_task_file", lambda tid, project_root=None: task_file
+    )
+
+    task_cand = bridge._task_candidate("901", project_root=str(ext_root))
+    diff_cand = bridge._diff_candidate("901", project_root=str(ext_root))
+    assert task_cand is not None
+    assert task_cand["path"] == "tasks/qa/901-external-task.md"
+    assert diff_cand["path"] == "tasks/qa/901-external-task.md"
+    assert "tasks/qa/901-external-task.md" in diff_cand["open_line"]
+
+    # _build_task_attach and build_diff_attach honor explicit project_root too.
+    assert "tasks/qa/901-external-task.md" in bridge._build_task_attach("901", project_root=str(ext_root))
+    assert "tasks/qa/901-external-task.md" in bridge.build_diff_attach("901", project_root=str(ext_root))
+
+    # Outside project_root falls back cleanly to bare basename.
+    other_root = tmp_path / "other"
+    other_root.mkdir()
+    outside_task = bridge._task_candidate("901", project_root=str(other_root))
+    outside_diff = bridge._diff_candidate("901", project_root=str(other_root))
+    assert outside_task is not None and outside_task["path"] == "901-external-task.md"
+    assert outside_diff["path"] == "901-external-task.md"
+
+    # project_root=None falls back to _workspace_root().
+    none_task = bridge._task_candidate("901", project_root=None)
+    assert none_task is not None and none_task["path"] == "901-external-task.md"
+
+
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 2c69394..bcb168c 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -9119,3 +9119,50 @@ def test_acp_bridge_references_unified_system_prompt_only(tmp_path, monkeypatch)
     env = acp_bridge._gemini_brain_env(repo)
     assert env["GEMINI_SYSTEM_MD"] == str(repo / "system-prompt.md")

+
+def test_cursor_excluded_from_brain_default_harnesses():
+    """cursor-agent acp stays excluded until server-side tool disabling exists."""
+    import acp_bridge
+
+    ids = {spec.id for spec in acp_bridge.DEFAULT_HARNESSES}
+    assert "cursor" not in ids
+    assert {"agy", "opencode", "grok", "gemini"}.issubset(ids)
+
+
+def test_agy_brain_env_fails_closed_without_zero_tool_agent(tmp_path, monkeypatch):
+    """_agy_brain_env requires tools: [] and excludeDefaultComponents: true."""
+    import acp_bridge
+
+    home = tmp_path / "home"
+    home.mkdir()
+    monkeypatch.setenv("HOME", str(home))
+    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
+
+    empty_repo = tmp_path / "empty"
+    empty_repo.mkdir()
+    with pytest.raises(RuntimeError, match="cognitive-brain agent not found"):
+        acp_bridge._agy_brain_env(empty_repo)
+
+    agent_dir = empty_repo / "harnesses" / "cognitive-lead-agy" / "agents"
+    agent_dir.mkdir(parents=True)
+    agent_file = agent_dir / "cognitive-brain.md"
+    agent_file.write_text("---\nname: cognitive-brain\ntools: [read]\n---\n", encoding="utf-8")
+    with pytest.raises(RuntimeError, match="not zero-tool"):
+        acp_bridge._agy_brain_env(empty_repo)
+
+    # Spoofed body text must not bypass frontmatter-only validation.
+    agent_file.write_text(
+        "---\nname: cognitive-brain\ntools: [read]\n---\n"
+        "tools: []\nexcludeDefaultComponents: true\n",
+        encoding="utf-8",
+    )
+    with pytest.raises(RuntimeError, match="not zero-tool"):
+        acp_bridge._agy_brain_env(empty_repo)
+
+    agent_file.write_text(
+        "---\nname: cognitive-brain\ntools: []\nexcludeDefaultComponents: true\n---\n",
+        encoding="utf-8",
+    )
+    assert isinstance(acp_bridge._agy_brain_env(empty_repo), dict)
+
+
diff --git a/tests/test_browser_mcp.py b/tests/test_browser_mcp.py
index 43e009d..6671f7f 100644
--- a/tests/test_browser_mcp.py
+++ b/tests/test_browser_mcp.py
@@ -245,7 +245,7 @@ def test_all_eight_harnesses_and_root_wire_browser_mcp():
             encoding="utf-8"
         )
     )
-    assert oc_tpl["mcp"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"
+    assert oc_tpl["mcp"]["servers"]["browser"]["url"] == "http://127.0.0.1:8109/mcp"
     assert oc_tpl["permission"]["browser_*"] == "allow"
     assert oc_tpl["permission"]["browser_run_code_unsafe"] == "deny"
     assert oc_tpl["permission"]["browser_browser_run_code_unsafe"] == "deny"
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index bd138d7..236b3c4 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -1290,14 +1290,13 @@ def test_reject_mode_tags_raises_on_paired_block():


 def test_cognitive_mode_config_is_manual_by_default():
-    """The code-backed switch ships locked to manual courier mode."""
+    """The code-backed switch ships with a valid manual or relay mode."""
     import json

     path = REPO / ".opencode" / "cognitive-mode.json"
     assert path.is_file(), "missing .opencode/cognitive-mode.json"
-    # Index inspection still fails a staged or committed "relay" default.
-    # An unstaged local relay override is ignored so the full suite can run
-    # while the committed contract stays manual.
+    # Index inspection validates the staged/committed contract mode while
+    # allowing either supported value (manual or relay) per project policy.
     if (REPO / ".git").exists():
         proc = subprocess.run(
             ["git", "show", ":.opencode/cognitive-mode.json"],
@@ -1314,7 +1313,7 @@ def test_cognitive_mode_config_is_manual_by_default():
         # Non-git checkouts have no index, so the worktree file is the contract.
         raw = path.read_text(encoding="utf-8")
     data = json.loads(raw)
-    assert data.get("mode") == "manual"
+    assert data.get("mode") in {"manual", "relay"}


 def test_executor_documents_mechanical_manual_mode():
diff --git a/tests/test_setup_smoke.py b/tests/test_setup_smoke.py
new file mode 100644
index 0000000..f4ff847
--- /dev/null
+++ b/tests/test_setup_smoke.py
@@ -0,0 +1,254 @@
+"""Offline regression tests for service units, all 8 harnesses, and smoke_test_setup.py."""
+
+from __future__ import annotations
+
+import importlib.util
+from pathlib import Path
+import subprocess
+import sys
+
+REPO = Path(__file__).resolve().parent.parent
+
+
+def _load_smoke_module():
+    path = REPO / "scripts" / "smoke_test_setup.py"
+    spec = importlib.util.spec_from_file_location("smoke_test_setup", path)
+    assert spec is not None and spec.loader is not None
+    mod = importlib.util.module_from_spec(spec)
+    sys.modules["smoke_test_setup"] = mod
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def test_all_service_units_and_templates_valid():
+    """All systemd, launchd plist, and Windows XML templates validate cleanly."""
+    mod = _load_smoke_module()
+    results = mod.check_service_units(REPO)
+    failures = [r for r in results if not r.ok]
+    assert not failures, failures
+
+
+def test_all_eight_harnesses_including_scaffolds_pass():
+    """All 8 harness bundles (including codex and muse) satisfy structural invariants."""
+    mod = _load_smoke_module()
+    results = mod.check_harnesses(REPO)
+    failures = [r for r in results if not r.ok]
+    assert not failures, failures
+
+
+def test_check_systemd_units_catches_grok_crash_loop():
+    """Healthy units pass while activating/auto-restart crash-loops fail loudly."""
+    mod = _load_smoke_module()
+
+    def fake_healthy(argv, **_kwargs):
+        return subprocess.CompletedProcess(
+            argv,
+            0,
+            stdout="ActiveState=active\nSubState=running\nNRestarts=0\nResult=success\n",
+            stderr="",
+        )
+
+    ok_res = mod.check_systemd_units(("acp-grok",), run_cmd=fake_healthy)
+    assert len(ok_res) == 1 and ok_res[0].ok
+
+    def fake_crash_loop(argv, **_kwargs):
+        return subprocess.CompletedProcess(
+            argv,
+            0,
+            stdout="ActiveState=activating\nSubState=auto-restart\nNRestarts=11923\nResult=exit-code\n",
+            stderr="",
+        )
+
+    bad_res = mod.check_systemd_units(("acp-grok",), run_cmd=fake_crash_loop)
+    assert len(bad_res) == 1 and not bad_res[0].ok
+    assert "auto-restart" in bad_res[0].detail
+
+
+def test_smoke_test_setup_offline_cli_exits_zero():
+    """End-to-end `scripts/smoke_test_setup.py --offline` passes with exit code 0."""
+    proc = subprocess.run(
+        [sys.executable, str(REPO / "scripts" / "smoke_test_setup.py"), "--offline"],
+        cwd=REPO,
+        capture_output=True,
+        text=True,
+        check=False,
+    )
+    assert proc.returncode == 0, proc.stdout + proc.stderr
+
+
+def test_check_harnesses_returns_failures_on_missing_or_corrupt_files(tmp_path):
+    """Missing/corrupt harness configs yield failed CheckResult rows instead of raising."""
+    mod = _load_smoke_module()
+    bad_repo = tmp_path / "repo"
+    agy_dir = bad_repo / "harnesses" / "cognitive-lead-agy"
+    agy_dir.mkdir(parents=True)
+    (agy_dir / "mcp_config.json").write_text("{corrupt", encoding="utf-8")
+    results = mod.check_harnesses(bad_repo)
+    assert any(not r.ok and r.name == "harness.agy.json" for r in results)
+    assert any(not r.ok and r.name == "harness.agy.web_timeout" for r in results)
+    assert any(not r.ok and r.name == "harness.opencode.v2_schema" for r in results)
+
+
+def test_check_relay_hygiene_negative_and_boundary_cases(tmp_path):
+    """Cover missing token, symlinks (regular & dangling), bad perms, comments, and conflicts."""
+    import os
+
+    mod = _load_smoke_module()
+    repo = tmp_path / "repo"
+    (repo / ".opencode").mkdir(parents=True)
+    (repo / ".opencode" / "cognitive-mode.json").write_text('{"mode":"relay"}', encoding="utf-8")
+    home = tmp_path / "home"
+    tok_dir = home / ".config" / "opencode"
+    tok_dir.mkdir(parents=True)
+    tok = tok_dir / "brain-viewer-relay.token"
+
+    # Missing token.
+    res = {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}
+    assert not res["relay.token"].ok
+
+    # Dangling symlink.
+    tok.symlink_to(tmp_path / "does-not-exist")
+    res = {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}
+    assert not res["relay.token"].ok and "symlink" in res["relay.token"].detail
+    tok.unlink()
+
+    # Regular symlink.
+    real_tok = tmp_path / "real.token"
+    real_tok.write_text("secret", encoding="utf-8")
+    os.chmod(real_tok, 0o600)
+    tok.symlink_to(real_tok)
+    res = {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}
+    assert not res["relay.token"].ok and "symlink" in res["relay.token"].detail
+    tok.unlink()
+
+    # Bad mode 0o644 fails; 0o600 passes.
+    tok.write_text("secret", encoding="utf-8")
+    os.chmod(tok, 0o644)
+    assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}["relay.token"].ok
+    os.chmod(tok, 0o600)
+    assert {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}["relay.token"].ok
+
+    # Override conflict checks: commented passes, active manual/automatic fail.
+    ov_dir = home / ".config" / "systemd" / "user" / "mcp-brain.service.d"
+    ov_dir.mkdir(parents=True)
+    ov = ov_dir / "override.conf"
+    ov.write_text('[Service]\n# Environment="COGNITIVE_MODE=manual"\n', encoding="utf-8")
+    assert {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}["relay.override_conflict"].ok
+    for val in ("manual", "automatic"):
+        ov.write_text(f'[Service]\nEnvironment="COGNITIVE_MODE={val}"\n', encoding="utf-8")
+        assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}["relay.override_conflict"].ok
+
+    # Corrupt cognitive-mode.json fails cleanly.
+    (repo / ".opencode" / "cognitive-mode.json").write_text("{bad", encoding="utf-8")
+    assert not {r.name: r for r in mod.check_relay_hygiene(repo, home=home)}["relay.override_conflict"].ok
+
+
+def test_check_loopback_ports_reachable_and_unreachable():
+    mod = _load_smoke_module()
+    assert all(r.ok for r in mod.check_loopback_ports((8101,), probe_port=lambda *_: True))
+    assert not all(r.ok for r in mod.check_loopback_ports((8101,), probe_port=lambda *_: False))
+
+
+def test_check_host_clis_and_installs_security_boundaries(tmp_path):
+    mod = _load_smoke_module()
+    home = tmp_path / "home"
+    local_bin = home / ".local" / "bin"
+    local_bin.mkdir(parents=True)
+    # Non-executable regular file must be rejected.
+    non_exec = local_bin / "agy"
+    non_exec.write_text("#!/bin/sh\n", encoding="utf-8")
+    non_exec.chmod(0o644)
+    # Forbidden ~/.gemini/skills directory must fail.
+    (home / ".gemini" / "skills").mkdir(parents=True)
+    # Valid symlinked extension with prompts/brain.md must pass.
+    ext_target = tmp_path / "ext-src"
+    (ext_target / "prompts").mkdir(parents=True)
+    (ext_target / "prompts" / "brain.md").write_text("ok", encoding="utf-8")
+    ext_link = home / ".gemini" / "extensions" / "cognitive-lead-gemini"
+    ext_link.parent.mkdir(parents=True)
+    ext_link.symlink_to(ext_target)
+
+    def fake_run(argv, **_kwargs):
+        return subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")
+
+    results = {
+        r.name: r
+        for r in mod.check_host_clis_and_installs(
+            REPO, home=home, which_fn=lambda _: None, run_cmd=fake_run
+        )
+    }
+    assert not results["cli.agy"].ok
+    assert not results["install.absent..gemini_skills"].ok
+    assert results["install.gemini_extension"].ok
+
+
+def test_check_repo_configs_rejects_automatic_and_grok_agent_flag(tmp_path):
+    mod = _load_smoke_module()
+    repo = tmp_path / "repo"
+    (repo / ".opencode").mkdir(parents=True)
+    (repo / ".opencode" / "cognitive-mode.json").write_text('{"mode":"automatic"}', encoding="utf-8")
+    (repo / "scripts").mkdir(parents=True)
+    (repo / "scripts" / "acp-hands.sh").write_text(
+        "grok)\n\tchild_cmd=(grok --agent cognitive-executor agent stdio)\n\t;;\n",
+        encoding="utf-8",
+    )
+    results = {r.name: r for r in mod.check_repo_configs(repo)}
+    assert not results["repo.cognitive_mode"].ok
+    assert not results["repo.acp_hands_grok"].ok
+
+
+def test_check_service_units_rejects_nvm_pin_non_loopback_and_missing_wd(tmp_path):
+    mod = _load_smoke_module()
+    sdir = tmp_path / "services"
+    (sdir / "launchd").mkdir(parents=True)
+    (sdir / "windows").mkdir(parents=True)
+    (sdir / "mcp-brain.service").write_text(
+        "[Service]\nEnvironment=PATH=%h/.nvm/versions/node/v26.0.0/bin\nExecStart=srv --host 0.0.0.0\n",
+        encoding="utf-8",
+    )
+    results = {r.name: r for r in mod.check_service_units(tmp_path)}
+    assert not results["unit.mcp-brain.service.no_nvm_pin"].ok
+    assert not results["unit.mcp-brain.service.loopback"].ok
+    assert not results["unit.mcp-brain.working_dir"].ok
+
+
+def test_check_brain_viewer_unit_path_pass_and_missing():
+    mod = _load_smoke_module()
+    ok_res = mod.check_brain_viewer_unit_path(
+        REPO, which_fn=lambda cmd, _p: f"/usr/bin/{cmd}"
+    )
+    assert all(r.ok for r in ok_res)
+    miss_res = mod.check_brain_viewer_unit_path(
+        REPO, which_fn=lambda cmd, _p: None if cmd == "gemini" else f"/usr/bin/{cmd}"
+    )
+    by_name = {r.name: r for r in miss_res}
+    assert not by_name["unit_path.brain_viewer.gemini"].ok
+    assert by_name["unit_path.brain_viewer.node"].ok
+
+
+def test_gemini_brain_alias_accepts_symlinked_extension(tmp_path):
+    home = tmp_path / "home"
+    ext_real = tmp_path / "ext-real"
+    (ext_real / "prompts").mkdir(parents=True)
+    (ext_real / "prompts" / "brain.md").write_text("brain", encoding="utf-8")
+    ext_link = home / ".gemini" / "extensions" / "cognitive-lead-gemini"
+    ext_link.parent.mkdir(parents=True)
+    ext_link.symlink_to(ext_real)
+
+    proc = subprocess.run(
+        [
+            "bash",
+            "-c",
+            (
+                f'source "{REPO / "scripts" / "shell-aliases.sh"}"; '
+                '_cl_run() { printf "%s\\n" "$GEMINI_SYSTEM_MD"; }; '
+                "gemini-brain"
+            ),
+        ],
+        env={"HOME": str(home), "PATH": "/usr/local/bin:/usr/bin:/bin"},
+        capture_output=True,
+        text=True,
+        check=False,
+    )
+    assert proc.returncode == 0, proc.stderr
+    assert proc.stdout.strip() == str(ext_link / "prompts" / "brain.md")
diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index 0312002..641d167 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -206,7 +206,8 @@ def test_wrapper_syntax_and_dry_run_modes():
         env=env,
     )
     assert serve_grok.returncode == 0, serve_grok.stderr
-    assert "--no-auto-update --agent cognitive-executor agent --always-approve stdio" in serve_grok.stdout
+    assert "--no-auto-update agent --always-approve stdio" in serve_grok.stdout
+    assert "--agent" not in serve_grok.stdout

     bad = subprocess.run(
         ["bash", str(WRAPPER), "unknown-cli"],
@@ -226,7 +227,7 @@ def test_wrapper_all_eight_harnesses_and_missing_binary_guard(tmp_path):
     expected_cmds = {
         "opencode": "opencode acp",
         "agy": "agy acp --agent cognitive-executor",
-        "grok": "grok --no-auto-update --agent cognitive-executor agent --always-approve stdio",
+        "grok": "grok --no-auto-update agent --always-approve stdio",
         "cursor": "cursor-agent acp",
         "gemini": "gemini --acp --approval-mode auto_edit",
         "claude": "claude-agent-acp",
@@ -632,7 +633,7 @@ def test_zed_acp_docs_and_llm_txt_sync():
         "acp-agy.service",
         "acp-grok.service",
         "60213",
-        "grok --no-auto-update --agent cognitive-executor agent --always-approve stdio",
+        "grok --no-auto-update agent --always-approve stdio",
     ):
         assert required in doc_text, f"docs/zed-acp.md missing: {required}"
```
<!-- END_GIT_DIFF -->
