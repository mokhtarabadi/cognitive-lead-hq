# Task 461: Antigravity Hands Audit and Multi-Account CLI Documentation

**File:** `tasks/qa/461-antigravity-hands-audit-and-multi-account-docs.md`
**Source:** manager
**Type:** improvement
**Status:** in-progress
**Submitted:** 2026-12-10T08:50:34Z
**Started:** 2026-12-10T08:40:03Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Audit and align the project's Antigravity (`agy`) Hands integration so every plugin component, script, permission, and doc matches the live `agy` CLI (`v1.5.28`), and document the best `agy` CLI multi-account management tool (`fikrilal/agy-auth` vs alternatives) in the project documentation.

## Manager's Notes

- Original request (Persian, voice-dictated) requested:
  1. Define a task in this project, understand the repo nature, research Antigravity (`agy`) thoroughly, and audit/edit the project so Antigravity Hands is 100% aligned, professional, and works smoothly.
  2. Ignore OpenCode (`opencode-antigravity-auth`); evaluate the `agy` CLI multi-account tools from the provided research (`fikrilal/agy-auth`, `zcop/agy-cli-manager`, `ZhangNy301/agy-switch`, `lbjlaq/Antigravity-Manager`), pick the best one, read its docs, learn it, and add its documentation to our project so the Manager can add additional accounts to Antigravity CLI anytime.
  3. Run via Auto-Brain (`COGNITIVE_MODE=automatic` / Autopilot) and track via Goal/steps.
- Assumptions:
  - A1: `agy` multi-account documentation belongs in `docs/antigravity.md` (or a linked section) without violating the rule against unofficial OAuth bridges for OpenCode.
  - A2: Audit scope covers `.agents/plugins/cognitive-lead/`, `scripts/build_antigravity_plugin.py`, `docs/antigravity.md`, and local `~/.gemini/antigravity-cli/settings.json` / installed plugin state.

<!-- These sections are unconditional per lint contract — DO NOT move back inside variants -->

## Local TODOs

- [x] Build Context-Map (tree, graph, manifest) and inspect `scripts/build_antigravity_plugin.py`, `.agents/plugins/cognitive-lead/`, `docs/antigravity.md`, and `agy` CLI (`v1.5.28`)
- [x] Research and verify `fikrilal/agy-auth` (and compare with `zcop/agy-cli-manager` / `ZhangNy301/agy-switch`) from upstream docs
- [x] Run Brain planning turn (`brain_turn`) and present plan for Manager approval
- [x] Apply approved audit fixes to Antigravity plugin/build/docs and add `agy` multi-account CLI documentation
- [x] Run validation (`build_antigravity_plugin.py --check`, `agy plugin validate --strict`, `lint_task_file`, `lint_markdown`) and chain QA/Review via `brain_turn`

## Acceptance Criteria

- [x] Antigravity plugin (`.agents/plugins/cognitive-lead/`), build script (`scripts/build_antigravity_plugin.py`), and `docs/antigravity.md` are audited and aligned with live `agy` CLI (`v1.5.28`)
- [x] `python3 scripts/build_antigravity_plugin.py --check` and `agy plugin validate --strict .agents/plugins/cognitive-lead` pass with exit code 0
- [x] Best `agy` CLI multi-account tool is selected, verified from its upstream docs, and documented clearly in `docs/antigravity.md` with step-by-step account addition, switching, quota checking, and caveats
- [x] `CHANGELOG.md` updated via Parse-Then-Append and `lint_task_file` passes

## Verification Evidence

- **Test command:** `rtk test python3 scripts/build_antigravity_plugin.py --check && agy plugin validate --strict .agents/plugins/cognitive-lead`
- **Expected result:** Both commands exit 0 with no validation errors or drift
- **Actual result:** `plugin (all): in sync (175 generated files)` and `Validating cognitive-lead (.agents/plugins/cognitive-lead/plugin.json): skills 25 · agents 2 · rules 1 · hooks 1 · mcpServers 7 · sidecars 0 — ✔ Validation passed`; `lint_markdown` on `docs/antigravity.md` passed; `npx prettier --check docs/antigravity.md CHANGELOG.md` passed (`All matched files use Prettier code style!`).
- **Exit code:** `0`
- **Stack Gate Skip Record:**
  - **Repo root:** `/home/mohammad/cognitive-lead-hq`
  - **Marker scan list:** `build.gradle.kts` (absent), `pyproject.toml` (absent), `package.json` (absent)
  - **Matched skills list:** `[]`
  - **Reason phrase:** `documentation-only change with no stack marker`

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Modifying `scripts/build_antigravity_plugin.py` or `.agents/plugins/cognitive-lead/` could break strict plugin validation or drift from `agents/*.md` sources.
- **Rollback plan:** Revert modified files via `git checkout -- <files>` (by Manager) or re-run `python3 scripts/build_antigravity_plugin.py` from clean `agents/*.md` and `skill-templates/*/`.

---

## Execution Log & Reasoning

- **Brainstorm:** `not required — single-domain Antigravity CLI alignment and documentation task, reversible via git`
- **Plan Verdict:** Software Architect + Senior Programmer approved plan (`brain_turn` under session `1b1db43f-f3c1-4a70-a61f-cfa4a2eaec69`), Manager approved (`(Recommended) Approved`), Senior Programmer emitted `<hands_implementation_task>`.
- **Audit & Changes:**
  - Audited `.agents/plugins/cognitive-lead/{plugin.json,mcp_config.json,hooks.json,scripts/zac_guard.py,rules/antigravity-hands.md}` and `scripts/build_antigravity_plugin.py` (L151-450) against live `agy 1.5.28`. Confirmed zero drift in plugin manifests, hooks (`PreToolUse` `ask`/`deny`), and build script (`SKIP_FILES = {"__pycache__", ".DS_Store"}`, `175` generated files, `25` skills).
  - Removed workspace `__pycache__` under `.agents/plugins/cognitive-lead/scripts/__pycache__/` and `scripts/__pycache__/` (`.gitignore` already ignores `__pycache__/`).
  - Updated `docs/antigravity.md`: refreshed verification date to `2026-12-10` for `agy 1.5.28`, added `Auth, Usage, and Validation (agy 1.5.28)` covering `agy login` (`--no-browser`, `--status`), `agy logout`, `agy usage`, `usageIndicators` (`["context", "quota", "reset"]`), `agentMode: "auto"`, and manual `~/.gemini/antigravity-cli/settings.json` guidance (never edited by Hands).
  - Added `## Multi-account CLI with agy-auth` to `docs/antigravity.md`: documented `@fikrilal/agy-auth` (noting unscoped `agy-auth` is unrelated), install/login/add/list/switch/rotate/usage/path/status commands, OS keyring + `~/.gemini/antigravity-cli/antigravity-oauth-token` + AES-256-GCM snapshots in `~/.config/agy-auth/` + separate `encryption.key` backup, restart & unofficial/terms caveats, and `zcop/agy-cli-manager` as an optional log-tailing complement.
  - Updated `CHANGELOG.md` under `## [Unreleased]` -> `### Added` via Parse-Then-Append.
  - **Stale Memory Note:** `tooling/antigravity-cli-account-blocked` in `.opencode/memory/` still references `agy 1.5.26`; left unmodified pending Manager confirmation if a memory update is desired.
  - **Manual Home Settings Note:** `~/.gemini/antigravity-cli/settings.json` currently lacks `"agentMode": "auto"` and `"usageIndicators": ["context", "quota", "reset"]`; left untouched per workspace boundary for manual Manager edit.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index d4f6556..734f6db 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -12,6 +12,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 461 — Antigravity Hands audit (`agy 1.5.28`) and `agy-auth` multi-account CLI docs (2026-12-10):** audited `.agents/plugins/cognitive-lead/` and `scripts/build_antigravity_plugin.py` against live `agy 1.5.28` (`175` generated files, `25` skills, strict validation clean), cleared plugin `scripts/__pycache__/`, updated `docs/antigravity.md` for `agy 1.5.28` (`agy login`, `agy logout`, `agy usage`, `usageIndicators`, manual `~/.gemini/antigravity-cli/settings.json` guidance), and documented `@fikrilal/agy-auth` multi-account CLI setup, switching, rotation, storage/`encryption.key` backup, restart/terms caveats, and `zcop/agy-cli-manager` as an optional log-tailing complement.
+
 - **Task 458 — multi-harness adapter fixes (Antigravity executor tools, logo, agentMode, Gemini trust cleanup) and full verification (2026-12-09):** fixed the Antigravity `cognitive-executor` agent tool-surface regression when switched via `/agents` by adding the explicit built-in `tools:` allowlist (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_subagents`, `define_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`) and removing undocumented `inheritMcp`/`inheritCustomizations` in `scripts/build_antigravity_plugin.py` (resolving Task 456 `Y3`); added `.agents/plugins/cognitive-lead/assets/logo.svg` and `"logo": "assets/logo.svg"` in `plugin.json` (`Y4`) so `agy plugin validate --strict` passes with zero warnings; removed unsupported `"trust": true` keys from `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`Y2`); persisted `"agentMode": "auto"` in `~/.gemini/antigravity-cli/settings.json` to clear the unconfigured-default notice; updated `docs/antigravity.md` and `docs/grok.md` from fresh upstream docs; and added regression tests in `tests/test_antigravity_zac_guard.py` and `tests/test_grok_gemini_adapters.py`. Rebuilt all targets (`175` generated files in sync), reinstalled `~/.gemini/config/plugins/cognitive-lead`, and verified: `38 passed`, `docs-sync: OK`, Prettier clean, `gemini mcp list` clean, `grok inspect --json` active (`hooks: 1`, `mcpServers: 7`), live `agy --agent cognitive-executor -p` confirming all five core tools (`run_command`, `edit_file`, `write_file`, `call_mcp_tool`, `update_steps`), `~/.agents/skills/` absent, OpenCode untouched (25 skills), and Task 457's staged files untouched.

 - **Task 457 — browser web shell via ttyd plus tmux (2026-12-09):** installed `ttyd 1.7.7` (static binary, `~/.local/bin`, no sudo needed), added `scripts/web-shell.sh` (localhost-only bind, basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, hash-cached `ttyd -I` index injecting the OSC 52 bridge; `--tmux-attach` child wires `allow-passthrough`/`set-clipboard`/`xterm*:clipboard` before attach), `services/web-shell.service` (loopback singleton, `EnvironmentFile=%h/.config/web-shell/env`, `KillMode=process`), `scripts/web-shell-osc52.js` (write-only OSC 52 parser + browser shim), and `tests/test_web_shell.py` (24 regression tests). Verified end-to-end: 401 unauthenticated, 200 with credentials, real WS handshake spawns the tmux session and typed commands round-trip through the pty, live service prints both `agy`/`grok` versions. `docs/web-shell.md` covers service install, cloudflared fronting, OSC 52 copy/paste, and security notes; `services/` + `scripts/` READMEs and ADRs (003/007) synced.
diff --git a/docs/antigravity.md b/docs/antigravity.md
index 7c666e1..9847ab2 100644
--- a/docs/antigravity.md
+++ b/docs/antigravity.md
@@ -2,7 +2,7 @@

 Antigravity (`agy` CLI, App, IDE) can run as a Hands for this platform. The integration is the plugin `.agents/plugins/cognitive-lead/`. It is additive: no OpenCode file changes (`opencode.json`, `agents/*.md`, `.opencode/*`, global OpenCode config).

-Docs checked 2026-12-09: `antigravity.google/docs/{mcp,plugins,build-plugins,hooks,rules,subagents,cli/using,cli/modes}.md`.
+Docs checked 2026-12-09 (updated and verified against `agy 1.5.28` on 2026-12-10): `antigravity.google/docs/{mcp,plugins,build-plugins,hooks,rules,subagents,cli/using,cli/modes}.md`.

 ## What works

@@ -43,12 +43,27 @@ Start the MCP daemons first (see `services.md`).

 ### Global permissions (no `--dangerously-skip-permissions` needed)

-Add `"agentMode": "auto"` (to persist Auto mode and suppress the unconfigured-default notice introduced in `v1.5.7+`) and the default permission rules to `~/.gemini/antigravity-cli/settings.json` (see `LLM.txt` §7.11):
+Add `"agentMode": "auto"` (to persist Auto mode and suppress the unconfigured-default notice introduced in `v1.5.7+`), `"usageIndicators"` (`v1.5.28+` opt-in status-line indicators), and the default permission rules to `~/.gemini/antigravity-cli/settings.json` (see `LLM.txt` §7.11):
+
+```json
+{
+  "agentMode": "auto",
+  "usageIndicators": ["context", "quota", "reset"]
+}
+```
+
+The file at `~/.gemini/antigravity-cli/settings.json` lives outside the repository workspace and is edited manually by the Manager, never by Hands.

 - **Allow:** all non-destructive `cognitive-lead_*` MCP tools (`context/*`, `lint/*`, `brain/*`, `web/*`, `telegram/*`, `planner/*`, and `memory/{list_namespaces,search_memory,read_memory,store_memory,rebuild_memory_index}`), plus `read_file(/tmp)` and `write_file(/tmp)`.
 - **Ask:** `mcp(cognitive-lead_memory/delete_memory)` and `command(rm -rf)`.
 - **Deny:** `command(git add)`, `command(git checkout)`, `command(git commit)`, `command(git push)` (defense in depth alongside `zac-guard`).

+### Auth, Usage, and Validation (`agy 1.5.28`)
+
+- **Shell auth & quota:** `agy login` (`--no-browser`, `--status`), `agy logout`, and `agy usage` manage CLI OAuth credentials and inspect account quota directly from the shell.
+- **Hook enforcement:** `PreToolUse` hooks in `hooks.json` returning `ask` or `deny` prompt or deny as configured even on tools without static permission resources.
+- **Plugin hygiene:** `agy plugin validate --strict` warns on dot-prefixed paths or `__pycache__` directories under plugin folders; keep `scripts/__pycache__/` and `.agents/plugins/cognitive-lead/scripts/__pycache__/` clean before validating or bundling.
+
 ### Regenerating after OpenCode edits

 The plugin's `agents/*.md` and `skills/*/` are generated from `agents/*.md` and `skill-templates/*/` by `scripts/build_antigravity_plugin.py`. Oversized `SKILL.md` files (>23 KB) are split into `SKILL.md` + `references/continued-*.md` so every byte stays readable under Antigravity's 24 KB body limit. After editing any OpenCode agent or skill template, run:
@@ -58,9 +73,55 @@ python3 scripts/build_antigravity_plugin.py
 agy plugin install .agents/plugins/cognitive-lead
 ```

+## Multi-account CLI with `agy-auth`
+
+Official `agy` keeps one active account at a time. To manage multiple personal or work accounts for `agy` CLI and Antigravity Desktop, use `@fikrilal/agy-auth`:
+
+### Install
+
+```bash
+npm install -g @fikrilal/agy-auth
+agy-auth version
+```
+
+> Note: the unscoped npm package `agy-auth` is an unrelated project. Always install `@fikrilal/agy-auth`.
+
+### Add, list, switch, and rotate accounts
+
+```bash
+# Sign in a new account via Google OAuth (or save the currently signed-in account)
+agy-auth login --alias personal
+agy-auth add --alias personal
+
+# Add a second account and list stored accounts + quota
+agy-auth login --alias work
+agy-auth list
+agy-auth list --all --live
+
+# Switch by alias/query, toggle to previous, or switch CLI + Desktop with relaunch
+agy-auth switch work
+agy-auth switch -
+agy-auth switch work --target=all --relaunch --live
+
+# Auto-rotate to an account with remaining 5-hour quota, or compare quota groups
+agy-auth rotate
+agy-auth usage --all
+
+# Inspect storage paths and credential health
+agy-auth path
+agy-auth status
+```
+
+### Storage and caveats
+
+- **Storage:** Active credentials mirror to the OS keyring and `~/.gemini/antigravity-cli/antigravity-oauth-token`. Stored snapshots and backups are encrypted with AES-256-GCM under `~/.config/agy-auth/`. Back up `~/.config/agy-auth/encryption.key` separately; without it, encrypted snapshots cannot be recovered.
+- **Restart required:** Always restart running `agy` and Antigravity Desktop sessions after switching, because active sessions keep the previous credential and install ID in memory.
+- **Unofficial tool:** `agy-auth` is not affiliated with Google; review Google's terms and your organization's policies before using it with work or enterprise accounts.
+- **Optional complement:** `zcop/agy-cli-manager` can be paired alongside `agy-auth` when you need live log-tailing for mid-task quota failover.
+
 ## Out of scope

-Unofficial OAuth bridges (`opencode-antigravity-auth`, Antigravity proxies) are not used. Antigravity's terms forbid using its OAuth tokens in third-party software, and sharing or pooling entitlements across users.
+Unofficial OpenCode OAuth bridges (`opencode-antigravity-auth`, Antigravity API proxies) are not used. Antigravity's terms forbid using its OAuth tokens in third-party software, and sharing or pooling entitlements across users.

 ## Next targets
```
<!-- END_GIT_DIFF -->
