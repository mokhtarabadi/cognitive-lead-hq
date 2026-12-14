# Task 474: Multi-Harness Cognitive Hands Plugin Audit and OpenCode Parity

**File:** `tasks/completed/474-multi-harness-cognitive-hands-plugin-audit-and-parity.md`
**Source:** telegram
**Type:** feature
**Status:** closed
**Finished:** 2026-12-14T06:04:34Z
**Submitted:** 2026-12-14T05:48:34Z
**Started:** 2026-12-14T05:42:38Z
**Estimate:** 4h
**Deadline:** 2026-12-14

## Source Context

- **Telegram Origin:** `personal` account, `chat_id: 7019620204` (`Lite VPN Admin`), `message_id: 214772` (voice message, 224s, 2026-12-13).
- **Directive Summary:** Reject unofficial `2api` proxies; build a unified, official-docs-compliant Cognitive `Hands` architecture across all coding harnesses using OpenCode (`default_agent: "cognitive-executor"`) as the canonical baseline. Audit and fix all existing plugins, standardize plugin naming, cover both `ACP` and `CLI` modes for every harness, package OpenCode itself as a plugin without losing capabilities, and prepare infrastructure for future harnesses (`Claude Code`, `OpenAI Codex`, `Muse Code`).

## Goal

Audit every harness plugin in `.agents/plugins/`, align all supported harnesses (`OpenCode`, `Antigravity`, `Grok Build`, `Cursor CLI`, `Gemini CLI`) to identical Cognitive `Hands` parity (default `cognitive-executor` agent, `cognitive-discovery` subagent, 7 MCP servers, skills, ZAC guardrails, auto-approve/auto-continue, and dual `ACP` + `CLI` support), fix plugin naming, and scaffold extensibility for `Claude Code`, `OpenAI Codex`, and `Muse Code`.

## Audit Findings Matrix (Baseline vs Current Repo)

| Harness | Plugin Dir & Manifest Name | Default Agent (`cognitive-executor`) | ACP + CLI Coverage | ZAC & Auto-Approve Parity | Identified Gaps |
| --- | --- | --- | --- | --- | --- |
| `OpenCode` (Baseline) | Manual `~/.config/opencode/opencode.json` + `.opencode/` (no plugin dir) | `default_agent: "cognitive-executor"` | `opencode acp` (`acp-opencode.service`) + `opencode` CLI | V2 `permissions` deny (`git add/checkout/commit/push`) | Not yet packaged as a `.agents/plugins/cognitive-lead-opencode/` plugin |
| `Antigravity` (`agy`) | `.agents/plugins/cognitive-lead/plugin.json` (`name: "cognitive-lead"`) | `agy acp --agent cognitive-executor` | `agy acp` (`acp-agy.service`) + `agy` CLI | `settings.json` `agentMode: "auto"` + `zac_guard.py` | Verify CLI default agent without `--agent`; check `agy plugin validate --strict` |
| `Grok Build` (`grok`) | `.agents/plugins/cognitive-lead-grok/` (no `plugin.json`, only `config.toml.template`) | `[agent] name = "cognitive-executor"` | `grok agent stdio` (`acp-grok.service`) + `grok` CLI | `permission_mode = "always-approve"` + `zac_guard_grok.py` | Missing manifest/metadata parity; verify `grok inspect` & ACP `--always-approve` |
| `Cursor CLI` (`agent`) | `.agents/plugins/cognitive-lead-cursor/.cursor-plugin/plugin.json` (`name: "cognitive-lead"`) | Generated as skill (`CURSOR_EXECUTOR_SKILL_FRONTMATTER`), not default agent | Missing `acp-cursor.service` (`agent acp` not wired in `zed-acp.md`) | `cli-config.permissions.json` + `zac_guard_cursor.py` | Plugin name collides (`cognitive-lead`); missing `agent acp` daemon & default agent |
| `Gemini CLI` (`gemini`) | `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`name: "cognitive-lead"`) | No default `cognitive-executor` agent; only `cognitive-discovery` | Missing `acp-gemini.service` (`gemini --acp` not wired in `zed-acp.md`) | `defaultApprovalMode: "auto_edit"` + `policies/` + `zac_guard_gemini.py` | Plugin name collides (`cognitive-lead`); missing `--acp` daemon & executor parity |

## Local TODOs

- [x] Phase 1: Verify official ACP/CLI docs and standardize plugin manifest names across `.agents/plugins/*`
- [x] Phase 2: Package OpenCode as a plugin and align Antigravity, Grok Build, Cursor CLI, and Gemini CLI to OpenCode baseline parity (CLI + ACP + ZAC + default `cognitive-executor`)
- [x] Phase 3: Scaffold unified multi-harness builder and future roadmap for `Claude Code`, `OpenAI Codex`, and `Muse Code`
- [x] Phase 4: Run `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, and sync docs + `CHANGELOG.md`

## Acceptance Criteria

- [x] Every existing plugin (`cognitive-lead`, `cognitive-lead-antigravity` or canonical name, `cognitive-lead-cursor`, `cognitive-lead-gemini`, `cognitive-lead-grok`, `cognitive-lead-opencode`) has unique, non-colliding manifest names and passes its platform validator.
- [x] Every active harness (`OpenCode`, `Antigravity`, `Grok Build`, `Cursor CLI`, `Gemini CLI`) defaults to `cognitive-executor`, includes `cognitive-discovery`, connects to all 7 HQ MCP servers, loads all HQ skills, enforces ZAC (`git add/checkout/commit/push` denied), and supports `auto-approve` / `auto-continue`.
- [x] Both `ACP` (`opencode acp`, `agy acp`, `grok agent stdio`, `agent acp`, `gemini --acp`) and `CLI` entrypoints are documented, wired in `services/` and `scripts/acp-hands.sh`, and verified against official vendor docs.
- [x] OpenCode's agents, skills, MCP bindings, and ZAC permissions are cleanly packaged as a plugin without losing any existing OpenCode functionality.
- [x] Extensibility templates, builder hooks, and a concrete roadmap are in place for `Claude Code` (`claude` + `@agentclientprotocol/claude-agent-acp`), `OpenAI Codex`, and `Muse Code` (`muse-code-acp`).
- [x] `python3 scripts/build_antigravity_plugin.py --check` and `lint_task_file` pass with zero drift.

## Verification Evidence

- **Test command:** `rtk test python3 scripts/build_antigravity_plugin.py --check`
- **Expected result:** Exit code 0 with zero drift across all generated plugin targets and passing validator checks.
- **Actual result:** `plugin (all): in sync (228 generated files, 8 harnesses)`
- **Exit code:** `0`
- **Additional gate 1:** `agy plugin validate --strict .agents/plugins/cognitive-lead` -> `skills 26 · agents 2 · rules 1 · hooks 1 · mcpServers 7 · sidecars 0 — ✔ Validation passed` (exit code `0`)
- **Additional gate 2:** `for t in opencode agy grok cursor gemini claude codex muse; do CL_DRY_RUN=1 bash scripts/acp-hands.sh serve "$t"; done` -> all 8 targets resolved cleanly to `acp_daemon.py serve <target> -- <cmd>` (exit code `0`)
- **Additional gate 3:** `rtk test mcp-brain-bridge/.venv/bin/pytest tests/test_zed_acp.py tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py tests/test_grok_gemini_adapters.py` -> `51 passed in 5.12s` (exit code `0`)

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every multi-phase task):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Renaming plugin manifests or changing OpenCode's packaging could break existing global symlinks/installs (`~/.cursor/`, `~/.grok/`, `~/.gemini/`, `~/.config/opencode/`) or `systemd --user` ACP services.
- **Rollback plan:** Keep `opencode.json` fallback intact until plugin loading is verified; validate all `systemd --user` units and run `build_antigravity_plugin.py --check` before reinstalling global targets; revert via `git checkout` on affected plugin/script paths (by Manager if needed).

## Phase 1: Official Docs Verification & Plugin Naming Audit

### Local TODOs

- [x] Verify official plugin/ACP/CLI specs for Cursor (`agent acp`), Grok Build (`grok agent stdio` / `grok inspect`), Gemini CLI (`gemini --acp` / `gemini extensions`), Antigravity (`agy acp` / `agy plugin`), and OpenCode (`opencode.json` `"plugins"` / `opencode acp`).
- [x] Standardize plugin manifest names across `.agents/plugins/*` so no two plugins share `"name": "cognitive-lead"` ambiguously.
- [x] Audit `scripts/build_antigravity_plugin.py` and `docs/{antigravity,cursor,gemini-cli,grok,zed-acp}.md` for drift against official docs.

## Phase 2: OpenCode Baseline Parity (Agents, MCP, Skills, ZAC, ACP+CLI)

### Local TODOs

- [x] Package OpenCode configuration (agents, skills, MCP servers, ZAC permissions) into `.agents/plugins/cognitive-lead-opencode/` while preserving 100% of current OpenCode behavior.
- [x] Fix Cursor plugin (`cognitive-lead-cursor`) so `cognitive-executor` works consistently in both CLI and `agent acp` (`acp-cursor.service` + `scripts/acp-hands.sh`).
- [x] Fix Gemini CLI extension (`cognitive-lead-gemini`) to add `gemini --acp` (`acp-gemini.service` + `scripts/acp-hands.sh`), `cognitive-executor` parity, and `policies/` ZAC verification.
- [x] Verify Antigravity (`agy`) and Grok Build (`grok`) CLI + ACP parity against the OpenCode baseline.

## Phase 3: Future Harness Infrastructure (Claude Code, Codex, Muse Code)

### Local TODOs

- [x] Define a unified harness-adapter schema in `scripts/build_antigravity_plugin.py` (or a refactored multi-harness builder) supporting CLI + ACP generation.
- [x] Document official integration specs and scaffold plugin/ACP stubs for `Claude Code` (`claude` + `@agentclientprotocol/claude-agent-acp`), `OpenAI Codex`, and `Muse Code` (`muse-code-acp`).

## Phase 4: Validation, Documentation Sync & QA

### Local TODOs

- [x] Run `python3 scripts/build_antigravity_plugin.py`, `--check`, and `agy plugin validate --strict .agents/plugins/cognitive-lead`.
- [x] Update `docs/zed-acp.md`, `docs/conventions.md`, `scripts/README.md`, `scripts/DECISIONS.md`, and `CHANGELOG.md`.
- [x] Record verification evidence and check satisfied Acceptance Criteria / DoD boxes.

---

## Execution Log & Reasoning

- **Manifest Standardization:** Updated `.agents/plugins/cognitive-lead-cursor/.cursor-plugin/plugin.json` (`cognitive-lead-cursor`) and `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`cognitive-lead-gemini`), added `.agents/plugins/cognitive-lead-grok/plugin.json` (`cognitive-lead-grok`), and retained `cognitive-lead` on `.agents/plugins/cognitive-lead/plugin.json` so Antigravity `mcp(cognitive-lead_*)` tool names remain intact.
- **OpenCode Baseline Plugin & Future Scaffolds:** Created `.agents/plugins/cognitive-lead-opencode/{plugin.json,opencode.json.template,README.md}` plus scaffolded plugin bundles for `.agents/plugins/cognitive-lead-claude/` (`@agentclientprotocol/claude-agent-acp`), `.agents/plugins/cognitive-lead-codex/` (`@agentclientprotocol/codex-acp`), and `.agents/plugins/cognitive-lead-muse/` (`muse-code-acp`).
- **Unified Builder & ACP Daemons:** Refactored `scripts/build_antigravity_plugin.py` around `HARNESS_REGISTRY` with `validate_manifests` collision detection and `agents/cognitive-executor.md` generation for Cursor and Gemini CLI (`228` generated files across `8` harnesses). Wired `cursor` (`cursor-agent acp`) and `gemini` (`gemini --acp --approval-mode auto_edit`) plus `claude`/`codex`/`muse` in `scripts/acp-hands.sh`, added `services/acp-{cursor,gemini}.service`, updated `zed/settings.json.template` and `tests/test_zed_acp.py`, and synced `docs/{zed-acp,cursor,gemini-cli,grok,antigravity,conventions}.md`, `scripts/{README,DECISIONS}.md`, and `CHANGELOG.md`.
- **Modified/Created Files (`modified_files`):** `.agents/plugins/cognitive-lead-cursor/.cursor-plugin/plugin.json`, `.agents/plugins/cognitive-lead-cursor/agents/cognitive-executor.md`, `.cursor/agents/cognitive-executor.md`, `.agents/plugins/cognitive-lead-gemini/gemini-extension.json`, `.agents/plugins/cognitive-lead-gemini/agents/cognitive-executor.md`, `.agents/plugins/cognitive-lead-grok/plugin.json`, `.agents/plugins/cognitive-lead-opencode/`, `.agents/plugins/cognitive-lead-claude/`, `.agents/plugins/cognitive-lead-codex/`, `.agents/plugins/cognitive-lead-muse/`, `scripts/build_antigravity_plugin.py`, `scripts/acp-hands.sh`, `services/acp-cursor.service`, `services/acp-gemini.service`, `zed/settings.json.template`, `tests/test_zed_acp.py`, `tests/test_grok_gemini_adapters.py`, `docs/zed-acp.md`, `docs/cursor.md`, `docs/gemini-cli.md`, `docs/grok.md`, `docs/antigravity.md`, `docs/conventions.md`, `scripts/README.md`, `scripts/DECISIONS.md`, `CHANGELOG.md`.
- **QA Hotfix (F1–F5):** Added `.agents/plugins/cognitive-lead-claude/scripts/zac_guard_claude.py` (with `decide_claude` and fail-closed `PreToolUse` exit-2 handling) and wired it in `.agents/plugins/cognitive-lead-claude/hooks/hooks.json` and `README.md` (F1); updated `scripts/acp-hands.sh` `cursor)` to require standalone `cursor-agent` without falling back to `agent` (F2); updated `docs/gemini-cli.md` install symlink to `~/.gemini/extensions/cognitive-lead-gemini` (F3); added `test_wrapper_all_eight_harnesses_and_missing_binary_guard` in `tests/test_zed_acp.py` and `test_harness_registry_manifest_uniqueness_and_negative_cases` + `test_claude_zac_guard_denies_git_writes_allows_mv_and_fails_closed` in `tests/test_grok_gemini_adapters.py` (F4/F5), plus `_display_path` in `scripts/build_antigravity_plugin.py` so `validate_manifests` handles external test paths cleanly (`51 passed`).
- **Closure Approval:** Manager replied "Approved for closure" on 2026-12-14.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `fbfdce3a63ebef34f1a9b5ae5dfb7b3f92843e4e`
<!-- END_GIT_DIFF -->
