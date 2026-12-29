# Task 533: Restore standalone cursor-agent PATH and Cursor ACP identity

**File:** `tasks/qa/533-restore-cursor-agent-path-and-acp.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-29T08:17:25Z
**Estimate:** 2h
**Deadline:** 2026-12-29
**Started:** 2026-12-29T08:11:17Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Restore `~/.local/bin/cursor-agent` to the real Cursor CLI, make Cursor ACP fail closed when PATH resolves to Grok, and stop docs/plugin metadata from treating a Grok-shadowed `cursor-agent` as Cursor.

## Manager's Notes

- Manager ordered: task the Cursor-facing audit blocking fix and handle it.
- Live evidence: `~/.local/bin/cursor-agent` pointed at `/home/mohammad/.grok/bin/agent-host`. `cursor-agent --help` printed Grok Build TUI. The real Cursor CLI `2026.12.04-3564be9` remained under `~/.local/share/cursor-agent/` and listed all 8 MCP servers `ready`.
- `acp-cursor.service` child `cursor-agent acp` was running `/home/mohammad/.grok/downloads/agent-host-2.0.25-linux-x86_64`.
- Do not restart `acp-grok.service` or the current Grok Hands session.
- Restart `acp-cursor.service` after the PATH restore so the daemon picks up the real Cursor CLI.
- Leave planner archive blockers, stale graph rebuild, and the prompt-lint DECISIONS warning out of this task.

## Local TODOs

- [x] Add failing tests for Cursor CLI identity and Grok-shadowed `cursor-agent`
- [x] Restore `~/.local/bin/cursor-agent` to the installed Cursor CLI
- [x] Harden `scripts/acp-hands.sh` and `scripts/smoke_test_setup.py` to reject a Grok binary named `cursor-agent`
- [x] Update `docs/cursor.md`, `LLM.txt`, living folder docs, and Cursor plugin description
- [x] Restart `acp-cursor.service` and verify Cursor `--version`, `mcp list`, and ACP child identity
- [x] Record verification evidence and transition to QA
- [x] Add QA Rejection #2 regression tests for pre-exec realpath, empty/whitespace version, case-insensitive markers, and cursor) arm invocation
- [x] Harden wrapper and smoke identity checks, re-sync the installed wrapper, and restart only `acp-cursor.service`

## Acceptance Criteria

- [x] `~/.local/bin/cursor-agent --version` reports a Cursor CLI version, not Grok Build TUI
- [x] `~/.local/bin/cursor-agent mcp list` reports all 8 HQ MCP servers `ready`
- [x] After restart, `acp-cursor.service` child executable is the Cursor CLI, not a Grok `agent-host` binary
- [x] `scripts/acp-hands.sh serve cursor` fails closed when `cursor-agent` resolves to Grok
- [x] Smoke/setup tests cover the Grok-shadowed `cursor-agent` case
- [x] `docs/cursor.md` and `LLM.txt` warn that unified Grok installs must not overwrite `cursor-agent`
- [x] Cursor plugin description names 8 MCP servers and 27+1 skills

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py tests/test_zed_acp.py tests/test_cursor_zac_guard.py -q
- **Expected result:** Identity, ACP wrapper, and smoke tests pass with exit code 0
- **Actual result:** QA Rejection #2 GREEN: 54 passed in 19.00s. RED run of the seven new tests failed 4 and passed 3 before the hardened guard landed (`test_check_host_clis_rejects_grok_symlink_without_executing_version`, `test_check_repo_configs_requires_cursor_identity_guard_invoked_in_cursor_arm`, `test_wrapper_serve_cursor_rejects_nonzero_empty_and_whitespace_version`, `test_wrapper_serve_cursor_rejects_uppercase_grok_unified_and_stderr_identity`). `bash -n scripts/acp-hands.sh` exited 0. `python3 scripts/check_docs_sync.py` printed `docs-sync: OK`. Installed wrapper `~/.config/opencode/scripts/acp-hands.sh` matched the repo copy by `cmp -s` and `bash -n` exited 0. After restart, `acp-cursor.service` was active on MainPID 2305560 with child cmdline `/home/mohammad/.local/bin/cursor-agent .../versions/2026.12.04-3564be9/index.js acp`. Live `~/.local/bin/cursor-agent --version` printed `2026.12.04-3564be9` and realpath resolved to `/home/mohammad/.local/share/cursor-agent/versions/2026.12.04-3564be9/cursor-agent`. `mcp list` reported context, memory, lint, brain, web, telegram, planner, and browser `ready`. `acp-grok.service` stayed active on MainPID 1994710 before and after the Cursor restart. Stack-skill gate skip: repo root `/home/mohammad/cognitive-lead-hq`, markers scanned `build.gradle.kts`, `pyproject.toml`, `package.json`, `vite.config.*`, `nuxt.config.*`, `nest-cli.json`, `prisma/schema.prisma`; matched skills none; reason: HQ platform Bash/Python scripts with no application stack blueprint.
- **Exit code:** 0

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Restoring the PATH symlink or restarting `acp-cursor.service` can break Cursor Hands if the real CLI path is wrong. A Grok upgrade can overwrite the symlink again.
- **Rollback plan:** Relink `~/.local/bin/cursor-agent` to the previous target, restart `acp-cursor.service`, and revert the repo identity-guard changes.

---

## Execution Log & Reasoning

Assumption A1: `~/.local/share/cursor-agent/versions/2026.12.04-3564be9/cursor-agent` is the standalone Cursor CLI to restore, because that version directory is the only remaining Cursor install and `--version` prints `2026.12.04-3564be9`.
Assumption A2: Identity fails closed on a resolved `agent-host` or `/.grok/` path, or on `--version` text containing Grok or `[unified]`, because the live Grok shadow printed `grok 2.0.31 ... [unified]` while the Cursor CLI printed a date-hash version.
Assumption A3: Dry-run still identity-checks a present `cursor-agent`, because smoke wrappers use `CL_DRY_RUN=1` and a presence-only dry-run would hide the Grok shadow.
Assumption A4: systemd must load the updated wrapper from `~/.config/opencode/scripts/acp-hands.sh`, because `acp-cursor.service` ExecStart uses that installed copy rather than the repo checkout.

TDD: new tests failed first for missing fail-closed behavior, missing docs warning, missing smoke identity row, and stale plugin counts. Implementation added `_cl_require_standalone_cursor_cli` in `scripts/acp-hands.sh` and `_cursor_agent_identity` in `scripts/smoke_test_setup.py`. Restored the host symlink, copied the wrapper into the OpenCode scripts directory, and restarted only `acp-cursor.service`. Did not restart `acp-grok.service` or the current Grok Hands session.

Living docs: `scripts/README.md`, `scripts/DECISIONS.md` ADR-028, `docs/README.md`, `docs/DECISIONS.md` ADR-033, `docs/cursor.md`, `LLM.txt` §7.12, `tests/README.md`, `tests/DECISIONS.md` ADR-023, `harnesses/cognitive-lead-cursor/README.md`, Cursor `plugin.json`, and `CHANGELOG.md` Unreleased Fixed.

QA Rejection #2 hotfix: added four wrapper tests and three smoke tests, then hardened `_cl_require_standalone_cursor_cli` and `_cursor_agent_identity`. Assumption A5: resolved-path checks must run before `--version`, because a Grok symlink can print a Cursor-like version if executed. Assumption A6: identity matching is case-insensitive and includes stderr banners, because Grok can print `GROK`, `[UNIFIED]`, or a banner only on stderr. Assumption A7: `repo.acp_hands_cursor_identity` must see an uncommented call in the `cursor)` arm, because a defined-but-unused helper would not fail closed. RED failed 4 of 7 new tests for those gaps. GREEN recorded 54 passed. Copied the hardened wrapper to `~/.config/opencode/scripts/acp-hands.sh`, restarted only `acp-cursor.service`, and left `acp-grok.service` on MainPID 1994710. Living docs now name the pre-exec realpath check, closed-stdin stderr-plus-stdout capture, case-insensitive matching, and the expanded negative tests. Binding fallback skip recorded: no application stack skill. Did not create a new task, did not restart `acp-grok.service`, and did not commit.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index db4d1fc..4223cf8 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -19,6 +19,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- Restored standalone Cursor CLI identity for Cursor Hands and Cursor ACP: `scripts/acp-hands.sh serve cursor` and `scripts/smoke_test_setup.py` now fail closed when PATH `cursor-agent` is a Grok binary, `docs/cursor.md` and `LLM.txt` warn that a unified Grok install must not overwrite `~/.local/bin/cursor-agent`, and the Cursor plugin description names 8 MCP servers and 27+1 skills (Task 533).
+- Hardened that Cursor identity check: resolved path is inspected before `--version`, stdin is closed, stderr is captured with stdout, Grok/`[unified]` matching is case-insensitive, whitespace-only version output is rejected, and `repo.acp_hands_cursor_identity` requires the guard to be invoked in the `cursor)` arm (Task 533).
 - Synced HQ governance docs after a no-task audit: `AGENTS.md` now names `prompt-refactor`, tree-report tools, the full Context-Map contract, and the current in-repo platform exception list; `docs/README.md`, `docs/living-folder-docs-roadmap.md`, `docs/zed-acp.md`, and `.opencode/skills/sop-maintenance/SKILL.md` drop stale Automatic, milestone-27, `06-personas.md`, Google AI Studio, and SOP-only claims. Restored git-default `.opencode/cognitive-mode.json` to `manual` after the Manager confirmed that contract; HQ relay stays on `COGNITIVE_MODE=relay`.
 - Forward Relay `RULE VIOLATION WARNING` halts through `brain_turn`, gate Hands T2 global sync on explicit Manager approval, copy Cursor and Claude brain prompts in the U5 upgrade step, and bump the shipped prompt to `10.0.2`.
 - Codified Relay `execute_handoff` continuation and bumped the shipped prompt to `10.0.1`, isolated `mcp-lint-server` pytest loading from `sys.modules["server"]`, documented the canonical closure command `pytest tests/` in `docs/conventions.md`, and synced Web Shell mobile auto-font comments and docs to 14px portrait and 15px landscape.
diff --git a/LLM.txt b/LLM.txt
index 0de3b6a..156f793 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -816,7 +816,7 @@ OpenCode's three plugins (`smart-compact`, `opencode-goal-plugin`, `opencode-tod

 ## 7.12. Cursor / Grok Build Global Install (Optional — Third Hands)

-If Cursor (`agent` CLI or Desktop/IDE, unified under Grok Build) is installed, install the generated adapter globally into `~/.cursor/` so `agent` works as a Hands in any project using the same 8 singleton MCP daemons. Never create `~/.agents/skills/` (OpenCode requires `~/.config/opencode/skills/` as the sole global root); Cursor global skills live in `~/.cursor/skills/`.
+If Cursor (`agent` CLI or Desktop/IDE, unified under Grok Build) is installed, install the generated adapter globally into `~/.cursor/` so `agent` works as a Hands in any project using the same 8 singleton MCP daemons. Never create `~/.agents/skills/` (OpenCode requires `~/.config/opencode/skills/` as the sole global root); Cursor global skills live in `~/.cursor/skills/`. A unified Grok install must not overwrite `~/.local/bin/cursor-agent`; keep that symlink on the standalone Cursor CLI under `~/.local/share/cursor-agent/`. `scripts/acp-hands.sh serve cursor` fails closed when PATH `cursor-agent` is a Grok binary.

 ```bash
 python3 /tmp/cognitive-lead-hq/scripts/build_antigravity_plugin.py --check
diff --git a/docs/DECISIONS.md b/docs/DECISIONS.md
index 96800cf..f43e2de 100644
--- a/docs/DECISIONS.md
+++ b/docs/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: docs

+## [2026-12-29] ADR-033: Standalone `cursor-agent` identity on unified Grok hosts
+
+- **Context:** `docs/cursor.md` told unified hosts to invoke Cursor via `cursor-agent`, but a Grok install can overwrite that PATH name with `agent-host`. Cursor ACP then starts Grok instead of the Cursor CLI.
+- **Decision:** Document that a unified Grok install must not overwrite `~/.local/bin/cursor-agent`, keep that symlink on the standalone Cursor CLI, and fail `acp-hands.sh serve cursor` closed when the binary is Grok.
+- **Consequences:** Cursor Hands and Cursor ACP stay on the Cursor CLI. Grok Hands stay on `grok` / `agent`.
+- **Rollback:** Restore the previous `docs/cursor.md` surface note and drop the overwrite warning.
+
 ## [2026-12-28] ADR-032: Docs audit sync for living-folder paths and mode wording

 - **Context:** A governance audit found stale living-folder path names, a milestone index that stopped at 27, architecture copy that still named Automatic Mode, and Zed pairing copy that named Google AI Studio plus a git-default manual switch.
diff --git a/docs/README.md b/docs/README.md
index e285d85..a0aae0f 100644
--- a/docs/README.md
+++ b/docs/README.md
@@ -12,7 +12,7 @@ Human-readable spec hub for conventions, architecture-adjacent guides, service t
 - `brain-viewer.md` — Brain ACP Chat (`brain-viewer/`) operator guide (auth, `httpx` launch flag, graceful SSE stop, CDN-first fonts, Auto-RTL prose, voice recording + FFmpeg, Focus/Fullscreen, inline commenting).
 - `code-server.md` — Browser IDE (`code-server`) setup, `systemd --user` unit, SSH/Cloudflare tunnel, and side-by-side Hands workflow.
 - `antigravity.md` — Antigravity as a Hands: plugin contents, native replacements for OpenCode plugins, install steps.
-- `cursor.md` — Cursor / Grok Build as a Hands: plugin bundle, `~/.cursor/` global setup, permissions, `grok` migration path.
+- `cursor.md` — Cursor / Grok Build as a Hands: plugin bundle, `~/.cursor/` global setup, permissions, standalone `cursor-agent` identity, `grok` migration path.
 - `grok.md` — Grok Build Terminal UI (`grok`) as a Hands: `~/.grok/` config, `PreToolUse` ZAC hook, plain-Markdown rules, launcher wrapper.
 - `gemini-cli.md` — Gemini CLI (`gemini`) as a Hands: extension manifest, `BeforeTool` ZAC hook, Policy Engine TOML, launcher wrapper.
 - `brain-bridge.md` — Brain Bridge protocol reference for QA/review turns and the environment table.
diff --git a/docs/cursor.md b/docs/cursor.md
index 3061d4c..b161257 100644
--- a/docs/cursor.md
+++ b/docs/cursor.md
@@ -15,7 +15,7 @@ Docs checked 2026-12-08: `cursor.com/docs/{plugins,subagents,cli/mcp,cli/using,m
 | Protocol and tool-name mapping        | Always-on rule `cursor-hands.mdc`                                                                                                                                                                                                                                                                      | Loaded from `~/.cursor/rules/`, not a project `.cursor/rules/`          |
 | Root rules                            | `AGENTS.md` is read natively                                                                                                                                                                                                                                                                           | Already active                                                          |

-Important surface note: On unified hosts where `~/.local/bin/agent` is symlinked to `~/.grok/bin/agent`, invoke Cursor explicitly via `cursor-agent` (the persistent ACP unit `services/acp-cursor.service` runs `cursor-agent acp` via `scripts/acp-hands.sh serve cursor`). The Cursor plugin manifest `harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json` uses the unique name `"cognitive-lead-cursor"` and ships both `agents/cognitive-executor.md` and `agents/cognitive-discovery.md` alongside `skills/cognitive-executor/SKILL.md`. Keep the Cognitive Executor contract active via `cursor-hands.mdc` (`alwaysApply: true`), `AGENTS.md`, `agents/cognitive-executor.md`, or by attaching `/cognitive-executor` as a Custom Mode (`Alt+Enter`). Also keep `~/.agents/skills/` absent so OpenCode keeps its single writable global skill root (`~/.config/opencode/skills/`); global Cursor skills live in `~/.cursor/skills/`.
+Important surface note: On unified hosts where `~/.local/bin/agent` is symlinked to `~/.grok/bin/agent`, invoke Cursor explicitly via `cursor-agent` (the persistent ACP unit `services/acp-cursor.service` runs `cursor-agent acp` via `scripts/acp-hands.sh serve cursor`). A unified Grok install must not overwrite `~/.local/bin/cursor-agent`. That name must keep resolving to the standalone Cursor CLI under `~/.local/share/cursor-agent/`. `scripts/acp-hands.sh serve cursor` fails closed when `cursor-agent --version` reports Grok or the resolved path is a Grok `agent-host` binary. The Cursor plugin manifest `harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json` uses the unique name `"cognitive-lead-cursor"` and ships both `agents/cognitive-executor.md` and `agents/cognitive-discovery.md` alongside `skills/cognitive-executor/SKILL.md`. Keep the Cognitive Executor contract active via `cursor-hands.mdc` (`alwaysApply: true`), `AGENTS.md`, `agents/cognitive-executor.md`, or by attaching `/cognitive-executor` as a Custom Mode (`Alt+Enter`). Also keep `~/.agents/skills/` absent so OpenCode keeps its single writable global skill root (`~/.config/opencode/skills/`); global Cursor skills live in `~/.cursor/skills/`.

 ## OpenCode plugins versus native Cursor features

diff --git a/harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json b/harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json
index cdb4c52..aab2ed0 100644
--- a/harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json
+++ b/harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json
@@ -1,7 +1,7 @@
 {
   "name": "cognitive-lead-cursor",
   "version": "0.1.0",
-  "description": "Runs Cursor CLI (cursor-agent and cursor-agent acp) as a Hands for the Cognitive Lead AI HQ: 7 MCP servers, cognitive-executor and cognitive-discovery agents, 25+1 skills, ZAC hook, and rules.",
+  "description": "Runs Cursor CLI (cursor-agent and cursor-agent acp) as a Hands for the Cognitive Lead AI HQ: 8 MCP servers, cognitive-executor and cognitive-discovery agents, 27+1 skills, ZAC hook, and rules.",
   "author": {
     "name": "Mohammad Mokhtarabadi"
   },
diff --git a/harnesses/cognitive-lead-cursor/README.md b/harnesses/cognitive-lead-cursor/README.md
index cb3dcbf..ce6699a 100644
--- a/harnesses/cognitive-lead-cursor/README.md
+++ b/harnesses/cognitive-lead-cursor/README.md
@@ -17,7 +17,7 @@ Runs Cursor (`agent` CLI and Desktop/IDE) as a Hands for the Cognitive Lead AI H
 agent --plugin-dir /home/mohammad/cognitive-lead-hq/harnesses/cognitive-lead-cursor --approve-mcps
 ```

-Or install globally into `~/.cursor/` (`mcp.json`, `hooks.json`, `hooks/`, `skills/`, `cli-config.json` permissions) as documented in `docs/cursor.md` and `LLM.txt` §7.12 so bare `agent` works in any project.
+Or install globally into `~/.cursor/` (`mcp.json`, `hooks.json`, `hooks/`, `skills/`, `cli-config.json` permissions) as documented in `docs/cursor.md` and `LLM.txt` §7.12 so bare `agent` works in any project. Keep `~/.local/bin/cursor-agent` on the standalone Cursor CLI; a unified Grok install must not overwrite that name.

 ## Not ported on purpose

diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 8e8fa4d..49e8ac8 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: scripts

+## [2026-12-29] ADR-028: Cursor ACP serve fails closed when `cursor-agent` is Grok
+
+- **Context:** A unified Grok install can retarget `~/.local/bin/cursor-agent` at `agent-host`. `acp-hands.sh serve cursor` previously required only that the name existed, so Cursor ACP could start the Grok binary.
+- **Decision:** Require a standalone Cursor CLI identity check before `cursor-agent acp`. Reject a resolved `agent-host` or `/.grok/` path before invoking `--version`, close stdin, capture stderr with stdout, reject empty or whitespace-only version output, and match Grok or `[unified]` case-insensitively. Keep the same check on dry-run when the binary is present. Teach `smoke_test_setup.py` to emit `cli.cursor-agent.identity` without executing a Grok-shadowed binary, and to require that `_cl_require_standalone_cursor_cli` is actually invoked in the `cursor)` arm.
+- **Consequences:** Cursor ACP and setup smoke fail closed on a Grok-shadowed `cursor-agent`, including uppercase banners, stderr-only identity, and a defined-but-uninvoked guard. Daily Grok use stays on `grok` / `agent`.
+- **Rollback:** Remove `_cl_require_standalone_cursor_cli` and the smoke identity check, restoring the presence-only `cursor-agent` requirement.
+
 ## [2026-12-29] ADR-027: Drop `--agent` from `acp-hands.sh` Grok daemon serve command and accept symlinked Gemini extension

 - **Context:** `acp-grok.service` entered a crash-loop (exit status 1, 11,923 restarts) because Grok's background ACP service rejects `--agent`. Additionally, `gemini-brain()` in `shell-aliases.sh` rejected symlinked `~/.gemini/extensions/cognitive-lead-gemini` installs (`! -L`), `build_antigravity_plugin.py` omitted `--disallowedTools "mcp__*"` in Claude's Brain launcher, and the repo lacked a unified offline+live setup smoke runner.
diff --git a/scripts/README.md b/scripts/README.md
index ed17c89..089a924 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -7,7 +7,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 ## Files

 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan (scans `.md`, `.json`, `.py`, `.toml`, `.txt`, `.js`, `.sh`, `.service`).
-- `smoke_test_setup.py` — Unified offline + live setup smoke test suite (`--offline`, `--with-pytest`, `--json`) covering repo mode config, all 8 harness bundles, systemd/launchd/Windows units, live systemd crash-loop detection, loopback ports, relay token hygiene, active CLIs, and ACP dry-run wrappers.
+- `smoke_test_setup.py` — Unified offline + live setup smoke test suite (`--offline`, `--with-pytest`, `--json`) covering repo mode config, all 8 harness bundles, systemd/launchd/Windows units, live systemd crash-loop detection, loopback ports, relay token hygiene, active CLIs, Cursor CLI identity (rejects a Grok-shadowed `cursor-agent` on realpath before `--version`, case-insensitively, and requires the identity guard to be invoked in the `cursor)` arm), and ACP dry-run wrappers.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). Harness prompt copies are written as `prompts/system-prompt.md`.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
 - `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the RTL font-sync and reading drawer (`web-shell-rtl.js`), the sessions sidebar, the mobile layer, the file-link layer, the notification layer, and the two-tier auto-reconnect engine (`web-shell-reconnect.js`); UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, default renderer is `dom`, the terminal font stack is JetBrains Mono plus Vazirmatn after `web-shell-rtl.js` restores the ttyd-truncated `fontFamily`, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md` and ADR-026.
@@ -26,7 +26,7 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
 - `format-guard.sh` — OpenCode formatter guard: dispatches Markdown/code formatting (prettier, ruff, shfmt) on `write`/`edit`/`patch` while skipping byte-sensitive artifacts (fragments, shared partials, assembled prompts, task files with injected diffs).
 - `acp_daemon.py` — Persistent ACP v1 Unix-socket multiplexer (stdlib-only): owns one long-lived agent child per name in its own POSIX session (`start_new_session=True`, `os.killpg` teardown) behind a `0600` socket in a `0700` runtime dir, caches `initialize`, buffers offline session updates for replay on `session/load`, and queues agent permission requests while detached. Subcommands: `serve <name> -- <cmd...>`, `attach <name>`, `status [name] [--json]` (5 default targets: `opencode`, `agy`, `grok`, `cursor`, `gemini`), `stop <name>`. Closes client writers before `server.wait_closed()` and returns `0` on intentional stops (`SIGTERM`, `SIGINT`, `_acpmux/stop`) while returning `1` on unexpected child crashes. Runtime dir from `ACP_DAEMON_RUNTIME_DIR`, else `$XDG_RUNTIME_DIR/cognitive-lead-acp/`, else `~/.local/state/cognitive-lead-acp/`.
-- `acp-hands.sh` — PATH-safe ACP launcher for Zed `agent_servers` and systemd: attach mode bridges Zed stdio to the daemon socket; `serve` mode starts the daemon with the per-CLI child command (`opencode acp`, `agy acp --agent cognitive-executor` without skip-permissions by default, `grok --no-auto-update agent --always-approve stdio`, `cursor-agent acp`, `gemini --acp --approval-mode auto_edit`, plus scaffolded `claude-agent-acp`, `codex-acp`, `muse-code-acp`). `CL_DRY_RUN=1` prints the resolved command. `zed/settings.json.template` (repo root) carries the canonical 5-harness Zed registration.
+- `acp-hands.sh` — PATH-safe ACP launcher for Zed `agent_servers` and systemd: attach mode bridges Zed stdio to the daemon socket; `serve` mode starts the daemon with the per-CLI child command (`opencode acp`, `agy acp --agent cognitive-executor` without skip-permissions by default, `grok --no-auto-update agent --always-approve stdio`, `cursor-agent acp` after a standalone Cursor CLI identity check, `gemini --acp --approval-mode auto_edit`, plus scaffolded `claude-agent-acp`, `codex-acp`, `muse-code-acp`). `serve cursor` fails closed when `cursor-agent` resolves to Grok. The check inspects the resolved path before invoking `--version`, closes stdin, captures stderr with stdout, and matches Grok or `[unified]` case-insensitively. `CL_DRY_RUN=1` prints the resolved command, and a present Grok-shadowed `cursor-agent` still fails that dry-run. `zed/settings.json.template` (repo root) carries the canonical 5-harness Zed registration.

 ## Key Risks & Invariants

@@ -37,4 +37,5 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - Auto-format exclusions live in two places: `.prettierignore`, which prettier reads, and the `case` arm in `scripts/format-guard.sh`. Both directions are pinned by `test_format_guard_matches_prettierignore` and `test_prettierignore_covers_guard_arms`, so editing one without the other is a red test. The exclusion is defense in depth: these files are Prettier-stable today, and the guard keeps them that way rather than repairing them.
 - ACP daemon socket security: runtime dir is `0700` and daemon sockets are `0600` (bound under a restrictive umask); the daemon binds loopback Unix sockets only, never TCP, and holds zero secrets.
 - ACP stdout purity: attach mode and Zed-facing wrapper stdout carry NDJSON JSON-RPC only — the wrapper writes nothing to stdout on any error path (invalid targets fail on stderr), and the daemon drops non-JSON child stdout lines to stderr instead of forwarding them.
+- Cursor ACP identity: `serve cursor` requires the standalone Cursor CLI. A PATH `cursor-agent` whose resolved path is a Grok `agent-host` binary or a `/.grok/` path is rejected before `--version` runs. `--version` runs with stdin closed and stderr captured with stdout; empty or whitespace-only output, a non-zero exit, or a case-insensitive Grok/`[unified]` banner fails closed with empty stdout.
 - ACP offline invariants: a client disconnect never kills the child agent or in-flight prompts; offline session notifications buffer in a bounded FIFO (16 MiB default, `ACP_DAEMON_MAX_BUFFER_BYTES`) and replay on `session/load`; agent permission requests raised while detached queue for the next client and are never auto-approved; `status` control RPCs never evict the active client; desktop-only `fs`/`terminal` client capabilities are stripped from `initialize` so server-side CLIs use native local tools.
diff --git a/scripts/acp-hands.sh b/scripts/acp-hands.sh
index a756857..0b1f8e2 100755
--- a/scripts/acp-hands.sh
+++ b/scripts/acp-hands.sh
@@ -59,6 +59,56 @@ _cl_require_binary() {
 	fi
 }

+# Fail closed when PATH `cursor-agent` is the unified Grok binary.
+# Dry-run still identity-checks a present binary so smoke wrappers cannot hide a Grok shadow.
+# Checks resolved path BEFORE invoking the binary so a Grok symlink is never executed.
+_cl_require_standalone_cursor_cli() {
+	local resolved=""
+	local real=""
+	local real_lower=""
+	local ver=""
+	local ver_lower=""
+	if ! command -v cursor-agent >/dev/null 2>&1; then
+		if [[ "${CL_DRY_RUN:-0}" == "1" ]]; then
+			return 0
+		fi
+		_cl_require_binary "cursor-agent" "install Cursor CLI (cursor-agent) in PATH"
+		return $?
+	fi
+	resolved="$(command -v cursor-agent)"
+	if ! real="$(readlink -f "$resolved")"; then
+		printf 'ERROR: cannot resolve cursor-agent path (%s)\n' "$resolved" >&2
+		return 2
+	fi
+	# Normalize path case portably (Linux Bash + macOS Bash 3.2) before rejecting Grok paths.
+	real_lower="$(printf '%s' "$real" | tr '[:upper:]' '[:lower:]')"
+	case "$real_lower" in
+	*agent-host* | */.grok/*)
+		printf 'ERROR: cursor-agent resolves to Grok (%s); restore the standalone Cursor CLI\n' "$real" >&2
+		return 2
+		;;
+	esac
+	# Close stdin and capture stderr with stdout so interactive TUIs cannot hang or hide banners on stderr.
+	if ! ver="$("$resolved" --version </dev/null 2>&1)"; then
+		printf 'ERROR: cursor-agent --version failed; refusing to treat it as the Cursor CLI\n' >&2
+		return 2
+	fi
+	# Reject empty or whitespace-only output to match smoke_test_setup.py strip() semantics.
+	if [[ -z "${ver//[[:space:]]/}" ]]; then
+		printf 'ERROR: cursor-agent --version returned empty output\n' >&2
+		return 2
+	fi
+	# Normalize output case before rejecting Grok or [unified] identity markers.
+	ver_lower="$(printf '%s' "$ver" | tr '[:upper:]' '[:lower:]')"
+	case "$ver_lower" in
+	*grok* | *"[unified]"*)
+		printf 'ERROR: cursor-agent reports Grok identity (%s); restore the standalone Cursor CLI\n' "$ver" >&2
+		return 2
+		;;
+	esac
+	return 0
+}
+
 _cl_serve_target() {
 	local target="${1:-}"
 	local -a child_cmd=()
@@ -82,8 +132,9 @@ _cl_serve_target() {
 		child_cmd=(grok --no-auto-update agent --always-approve stdio)
 		;;
 	cursor)
-		# Require standalone cursor-agent binary because ~/.local/bin/agent is symlinked to grok on unified hosts.
-		_cl_require_binary "cursor-agent" "install Cursor CLI (cursor-agent) in PATH"
+		# Require standalone cursor-agent because ~/.local/bin/agent and a Grok install
+		# can both shadow this name. Presence alone is not enough.
+		_cl_require_standalone_cursor_cli
 		child_cmd=(cursor-agent acp)
 		;;
 	gemini)
diff --git a/scripts/smoke_test_setup.py b/scripts/smoke_test_setup.py
index bfcfab3..00e42a2 100755
--- a/scripts/smoke_test_setup.py
+++ b/scripts/smoke_test_setup.py
@@ -113,6 +113,31 @@ def _parse_kv(output: str) -> dict[str, str]:
     return parsed


+def _cursor_agent_path_error(binary_path: str) -> str | None:
+    """Return an error string if binary_path resolves to a Grok binary, else None."""
+    # Normalize separators and case before checking Grok installation markers.
+    real = os.path.realpath(binary_path).replace("\\", "/")
+    real_lower = real.lower()
+    if "agent-host" in real_lower or "/.grok/" in real_lower:
+        return f"Grok-shadowed cursor-agent path: {real}"
+    return None
+
+
+def _cursor_agent_identity(binary_path: str, version_text: str) -> tuple[bool, str]:
+    """Return whether a resolved cursor-agent path and --version text are the Cursor CLI."""
+    # Fail closed on resolved path before inspecting --version text.
+    path_error = _cursor_agent_path_error(binary_path)
+    if path_error is not None:
+        return False, path_error
+    stripped = version_text.strip()
+    if not stripped:
+        return False, "cursor-agent --version returned empty output"
+    lowered = stripped.lower()
+    if "grok" in lowered or "[unified]" in lowered:
+        return False, f"Grok-shadowed cursor-agent: {stripped}"
+    return True, stripped
+
+
 def check_repo_configs(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
     """Validate `.opencode/cognitive-mode.json` and `scripts/acp-hands.sh` Grok rule."""
     results: list[CheckResult] = []
@@ -154,6 +179,28 @@ def check_repo_configs(repo_root: Path = REPO_ROOT) -> list[CheckResult]:
             )
     except Exception as exc:
         results.append(CheckResult("repo.acp_hands_grok", False, str(exc)))
+
+    try:
+        text = acp_sh.read_text(encoding="utf-8")
+        # Require both function definition and an uncommented invocation inside the cursor) case arm.
+        has_def = "_cl_require_standalone_cursor_cli()" in text
+        cursor_arm = re.search(r"(?ms)^\s*cursor\)\s*(.*?)^\s*;;", text)
+        called_in_cursor_arm = bool(
+            cursor_arm
+            and re.search(r"(?m)^\s*_cl_require_standalone_cursor_cli\b", cursor_arm.group(1))
+        )
+        ok = has_def and called_in_cursor_arm
+        results.append(
+            CheckResult(
+                "repo.acp_hands_cursor_identity",
+                ok,
+                "standalone Cursor CLI identity guard active in cursor) arm"
+                if ok
+                else "cursor identity guard missing or not invoked in cursor) arm",
+            )
+        )
+    except Exception as exc:
+        results.append(CheckResult("repo.acp_hands_cursor_identity", False, str(exc)))
     return results


@@ -484,7 +531,7 @@ def check_host_clis_and_installs(
     which_fn: WhichFn = shutil.which,
     run_cmd: RunCmdFn = _default_run_cmd,
 ) -> list[CheckResult]:
-    """Verify active CLI binaries, global skill hygiene, and ACP dry-run wrappers."""
+    """Verify active CLI binaries, Cursor CLI identity, global skill hygiene, and ACP dry-run wrappers."""
     home_dir = home or Path.home()
     results: list[CheckResult] = []
     # Include standard user bin paths in PATH for non-login shells.
@@ -505,6 +552,24 @@ def check_host_clis_and_installs(
             None,
         )
         results.append(CheckResult(f"cli.{binary}", bool(found), found or "not found in PATH"))
+        if target == "cursor" and found:
+            # Reject Grok-shadowed symlinks on realpath before invoking --version.
+            path_error = _cursor_agent_path_error(found)
+            if path_error is not None:
+                ident_ok, ident_detail = False, path_error
+            else:
+                ver_proc = run_cmd([found, "--version"], cwd=repo_root, env=env)
+                version_text = f"{ver_proc.stdout or ''}{ver_proc.stderr or ''}"
+                if ver_proc.returncode != 0:
+                    ident_ok, ident_detail = False, (
+                        version_text.strip()
+                        or f"cursor-agent --version exit={ver_proc.returncode}"
+                    )
+                else:
+                    ident_ok, ident_detail = _cursor_agent_identity(found, version_text)
+            results.append(
+                CheckResult("cli.cursor-agent.identity", ident_ok, ident_detail)
+            )
         dry_env = dict(env)
         dry_env["CL_DRY_RUN"] = "1"
         proc = run_cmd(["bash", "scripts/acp-hands.sh", "serve", target], cwd=repo_root, env=dry_env)
diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 14e7d0e..a9f40f8 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: tests

+## [2026-12-29] ADR-023: Pin Cursor CLI identity against a Grok-shadowed `cursor-agent`
+
+- **Context:** Setup smoke and ACP wrapper tests treated any PATH `cursor-agent` as Cursor. A Grok overwrite of that name still passed presence checks.
+- **Decision:** Add regression tests that fail `acp-hands.sh serve cursor` and `check_host_clis_and_installs` when `cursor-agent` resolves to Grok or `--version` reports Grok, accept a standalone Cursor CLI version, pin the install-doc overwrite warning plus current Cursor plugin MCP and skill counts, and cover the hardened negative cases: no `--version` execution of a Grok symlink, non-zero/empty/whitespace version output, case-insensitive `GROK`/`[UNIFIED]` and stderr-only banners, missing-binary dry-run versus live serve, and a `cursor)` arm that must invoke the identity guard.
+- **Consequences:** A restored presence-only Cursor ACP launch, a Grok symlink that still gets executed, a case-sensitive identity miss, a defined-but-uninvoked guard, a missing overwrite warning, or stale plugin counts fail the suite.
+- **Rollback:** Remove the new identity tests and restore the previous plugin-count assertions.
+
 ## [2026-12-28] ADR-022: Canonical collecting pytest runner, ABI conftest fallback, and hybrid-graph module isolation

 - **Context:** Full-suite pytest collided on `sys.modules["server"]` after `brain-viewer` tests, `tests/test_hybrid_graph.py` could leave a `MagicMock` `pathspec`, and `mcp-brain-bridge/.venv` could not collect context-server modules that import `pathspec`. The default-mode test also read the unstaged local `.opencode/cognitive-mode.json`.
diff --git a/tests/README.md b/tests/README.md
index 271de05..c2aabc8 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -21,7 +21,7 @@ Offline-only verification suite for the HQ platform: Brain Bridge relay and fail
 - `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
 - `test_friction_sensor.py` — Offline friction recording, digest aggregation, Manager-gated export, and fail-soft QA/commit/relay hooks. `_load_context_server()` appends the context-server venv site-packages when `pathspec` is missing from the active test venv.
 - `test_prompt_sync.py` — Also pins inbox-pointer Relay Mode authorization and zero-copy-paste QA/review chaining in the executor and generated harness copies.
-- `fixtures/` — Shared fixtures for deterministic comparisons (plus `test_setup_smoke.py` covering unit files, all 8 harnesses, and `smoke_test_setup.py`).
+- `fixtures/` — Shared fixtures for deterministic comparisons (plus `test_setup_smoke.py` covering unit files, all 8 harnesses, `smoke_test_setup.py`, Grok-shadowed `cursor-agent` identity, realpath-before-`--version`, empty/whitespace version output, and a `cursor)` arm that must invoke the identity guard).
 - `conftest.py` — Appends an ABI-matched `mcp-context-server/.venv` site-packages directory only when `pathspec` is absent, so targeted `mcp-brain-bridge/.venv` collection succeeds without shadowing the active interpreter.
 - `test_hybrid_graph.py` — Hybrid graph behavior plus unique-module `importlib` loads, so `sys.modules["server"]` never collides with `brain-viewer/server.py` and comment-extractor runs never leak a `MagicMock` `pathspec`.

@@ -46,3 +46,4 @@ Offline tests must own every path they write. Use the pytest `tmp_path` fixture
 - The retired OpenChamber render surface is pinned by absence: prompt-sync and tool-catalog tests fail if any `openchamber_*` tool name or the old render contract returns to a live prompt, agent, or docs surface.
 - Golden files are versioned truth; update them only with the behavior change that justifies the diff.
 - The zen-bridge suite replaces the upstream with a fake response object, so it never spends gateway quota.
+- Cursor ACP and setup-smoke tests fail closed when PATH `cursor-agent` reports a Grok identity, including resolved Grok paths that must not be executed, case-insensitive markers, stderr-only banners, and whitespace-only `--version` output.
diff --git a/tests/test_cursor_zac_guard.py b/tests/test_cursor_zac_guard.py
index 5ede230..261204b 100644
--- a/tests/test_cursor_zac_guard.py
+++ b/tests/test_cursor_zac_guard.py
@@ -170,3 +170,16 @@ def test_cursor_autonomy_permissions_template_and_opencode_external_dirs():
     frontmatter = executor_md.split("---", 2)[1]
     for d in expected_dirs:
         assert d in frontmatter, f"cognitive-executor.md missing external_directory allow for {d}"
+
+
+def test_cursor_plugin_description_names_current_mcp_and_skill_counts():
+    """Cursor plugin metadata must name 8 MCP servers and 27+1 skills."""
+    plugin = json.loads(
+        (ROOT / "harnesses/cognitive-lead-cursor/.cursor-plugin/plugin.json").read_text(
+            encoding="utf-8"
+        )
+    )
+    assert "8 MCP servers" in plugin["description"]
+    assert "27+1 skills" in plugin["description"]
+    assert "7 MCP servers" not in plugin["description"]
+    assert "25+1 skills" not in plugin["description"]
diff --git a/tests/test_setup_smoke.py b/tests/test_setup_smoke.py
index f4ff847..da70acd 100644
--- a/tests/test_setup_smoke.py
+++ b/tests/test_setup_smoke.py
@@ -182,6 +182,182 @@ def test_check_host_clis_and_installs_security_boundaries(tmp_path):
     assert results["install.gemini_extension"].ok


+def test_check_host_clis_rejects_grok_shadowed_cursor_agent(tmp_path):
+    """Presence of cursor-agent is not enough when --version reports Grok."""
+    mod = _load_smoke_module()
+    home = tmp_path / "home"
+    local_bin = home / ".local" / "bin"
+    local_bin.mkdir(parents=True)
+    cursor_bin = local_bin / "cursor-agent"
+    cursor_bin.write_text("#!/bin/sh\n", encoding="utf-8")
+    cursor_bin.chmod(0o755)
+
+    def which_fn(name):
+        return str(cursor_bin) if name == "cursor-agent" else None
+
+    def fake_run(argv, **_kwargs):
+        if argv[-1] == "--version":
+            return subprocess.CompletedProcess(
+                argv, 0, stdout="grok 2.0.31 (deadbeef) [unified]\n", stderr=""
+            )
+        return subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")
+
+    results = {
+        r.name: r
+        for r in mod.check_host_clis_and_installs(
+            REPO, home=home, which_fn=which_fn, run_cmd=fake_run
+        )
+    }
+    assert results["cli.cursor-agent"].ok
+    assert "cli.cursor-agent.identity" in results
+    assert not results["cli.cursor-agent.identity"].ok
+    assert "Grok" in results["cli.cursor-agent.identity"].detail
+
+
+def test_check_host_clis_accepts_standalone_cursor_cli_identity(tmp_path):
+    """A Cursor CLI version string must pass the cursor-agent identity check."""
+    mod = _load_smoke_module()
+    home = tmp_path / "home"
+    local_bin = home / ".local" / "bin"
+    local_bin.mkdir(parents=True)
+    cursor_bin = local_bin / "cursor-agent"
+    cursor_bin.write_text("#!/bin/sh\n", encoding="utf-8")
+    cursor_bin.chmod(0o755)
+
+    def which_fn(name):
+        return str(cursor_bin) if name == "cursor-agent" else None
+
+    def fake_run(argv, **_kwargs):
+        if argv[-1] == "--version":
+            return subprocess.CompletedProcess(
+                argv, 0, stdout="2026.12.04-3564be9\n", stderr=""
+            )
+        return subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")
+
+    results = {
+        r.name: r
+        for r in mod.check_host_clis_and_installs(
+            REPO, home=home, which_fn=which_fn, run_cmd=fake_run
+        )
+    }
+    assert results["cli.cursor-agent.identity"].ok
+
+
+def test_check_host_clis_rejects_grok_symlink_without_executing_version(tmp_path):
+    """A cursor-agent symlink to Grok must fail closed on realpath before running --version."""
+    mod = _load_smoke_module()
+    home = tmp_path / "home"
+    grok_target = home / ".grok" / "bin" / "agent-host"
+    grok_target.parent.mkdir(parents=True)
+    grok_target.write_text("#!/bin/sh\n", encoding="utf-8")
+    grok_target.chmod(0o755)
+    local_bin = home / ".local" / "bin"
+    local_bin.mkdir(parents=True)
+    cursor_link = local_bin / "cursor-agent"
+    cursor_link.symlink_to(grok_target)
+
+    def which_fn(name):
+        return str(cursor_link) if name == "cursor-agent" else None
+
+    def fake_run(argv, **_kwargs):
+        if argv[-1] == "--version":
+            raise AssertionError("must not invoke --version on a Grok-shadowed symlink")
+        return subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")
+
+    results = {
+        r.name: r
+        for r in mod.check_host_clis_and_installs(
+            REPO, home=home, which_fn=which_fn, run_cmd=fake_run
+        )
+    }
+    assert results["cli.cursor-agent"].ok
+    assert not results["cli.cursor-agent.identity"].ok
+    assert "Grok-shadowed cursor-agent path" in results["cli.cursor-agent.identity"].detail
+
+
+def test_check_host_clis_rejects_nonzero_empty_whitespace_and_unified_only_version(tmp_path):
+    """Non-zero exit, empty/whitespace output, and stderr-only [UNIFIED] must fail identity."""
+    mod = _load_smoke_module()
+    home = tmp_path / "home"
+    local_bin = home / ".local" / "bin"
+    local_bin.mkdir(parents=True)
+    cursor_bin = local_bin / "cursor-agent"
+    cursor_bin.write_text("#!/bin/sh\n", encoding="utf-8")
+    cursor_bin.chmod(0o755)
+
+    def which_fn(name):
+        return str(cursor_bin) if name == "cursor-agent" else None
+
+    cases = [
+        (1, "", "version boom\n", "version boom"),
+        (0, "", "", "empty output"),
+        (0, "  \t\n", "", "empty output"),
+        (0, "", "agent 2.0 [UNIFIED]\n", "Grok-shadowed"),
+    ]
+    for rc, out, err, expected_detail in cases:
+        def fake_run(argv, _rc=rc, _out=out, _err=err, **_kwargs):
+            if argv[-1] == "--version":
+                return subprocess.CompletedProcess(argv, _rc, stdout=_out, stderr=_err)
+            return subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")
+
+        results = {
+            r.name: r
+            for r in mod.check_host_clis_and_installs(
+                REPO, home=home, which_fn=which_fn, run_cmd=fake_run
+            )
+        }
+        assert not results["cli.cursor-agent.identity"].ok
+        assert expected_detail in results["cli.cursor-agent.identity"].detail
+
+
+def test_check_repo_configs_requires_cursor_identity_guard_invoked_in_cursor_arm(tmp_path):
+    """repo.acp_hands_cursor_identity must fail if the guard is defined but not called in cursor)."""
+    mod = _load_smoke_module()
+    repo = tmp_path / "repo"
+    (repo / ".opencode").mkdir(parents=True)
+    (repo / "scripts").mkdir(parents=True)
+    (repo / ".opencode" / "cognitive-mode.json").write_text('{"mode": "manual"}\n', encoding="utf-8")
+
+    # Unused definition: cursor) arm still calls _cl_require_binary instead of the identity guard.
+    (repo / "scripts" / "acp-hands.sh").write_text(
+        "_cl_require_standalone_cursor_cli() {\n"
+        "  return 0\n"
+        "}\n"
+        "case \"$target\" in\n"
+        "grok)\n"
+        "  child_cmd=(grok --no-auto-update agent --always-approve stdio)\n"
+        "  ;;\n"
+        "cursor)\n"
+        "  # _cl_require_standalone_cursor_cli\n"
+        "  _cl_require_binary cursor-agent\n"
+        "  child_cmd=(cursor-agent acp)\n"
+        "  ;;\n"
+        "esac\n",
+        encoding="utf-8",
+    )
+    bad = {r.name: r for r in mod.check_repo_configs(repo)}
+    assert not bad["repo.acp_hands_cursor_identity"].ok
+
+    # Active invocation inside cursor) arm must pass.
+    (repo / "scripts" / "acp-hands.sh").write_text(
+        "_cl_require_standalone_cursor_cli() {\n"
+        "  return 0\n"
+        "}\n"
+        "case \"$target\" in\n"
+        "grok)\n"
+        "  child_cmd=(grok --no-auto-update agent --always-approve stdio)\n"
+        "  ;;\n"
+        "cursor)\n"
+        "  _cl_require_standalone_cursor_cli\n"
+        "  child_cmd=(cursor-agent acp)\n"
+        "  ;;\n"
+        "esac\n",
+        encoding="utf-8",
+    )
+    good = {r.name: r for r in mod.check_repo_configs(repo)}
+    assert good["repo.acp_hands_cursor_identity"].ok
+
+
 def test_check_repo_configs_rejects_automatic_and_grok_agent_flag(tmp_path):
     mod = _load_smoke_module()
     repo = tmp_path / "repo"
diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
index 641d167..775983d 100644
--- a/tests/test_zed_acp.py
+++ b/tests/test_zed_acp.py
@@ -260,6 +260,221 @@ def test_wrapper_all_eight_harnesses_and_missing_binary_guard(tmp_path):
     assert "ERROR: claude-agent-acp is not installed in PATH" in missing.stderr


+def _write_fake_cli(path: Path, version_line: str) -> None:
+    """Write an executable stub whose --version output is the identity oracle."""
+    path.write_text(
+        "#!/usr/bin/env bash\n"
+        'if [[ "${1:-}" == "--version" || "${1:-}" == "-v" ]]; then\n'
+        f"  printf '%s\\n' '{version_line}'\n"
+        "  exit 0\n"
+        "fi\n"
+        "exit 0\n",
+        encoding="utf-8",
+    )
+    path.chmod(0o755)
+
+
+def test_wrapper_serve_cursor_fails_closed_when_cursor_agent_is_grok(tmp_path):
+    """serve cursor must reject a PATH cursor-agent that reports a Grok identity."""
+    bindir = tmp_path / "bin"
+    bindir.mkdir()
+    _write_fake_cli(bindir / "cursor-agent", "grok 2.0.31 (deadbeef) [unified]")
+    env = {
+        "PATH": f"{bindir}:/usr/bin:/bin",
+        "HOME": str(tmp_path),
+        "CL_DRY_RUN": "0",
+    }
+    proc = subprocess.run(
+        ["bash", str(WRAPPER), "serve", "cursor"],
+        capture_output=True,
+        text=True,
+        env=env,
+    )
+    assert proc.returncode == 2
+    assert proc.stdout == ""
+    assert "Grok" in proc.stderr
+    assert "cursor-agent" in proc.stderr
+
+
+def test_wrapper_serve_cursor_dry_run_fails_closed_when_cursor_agent_is_grok(tmp_path):
+    """Dry-run must not hide a Grok binary named cursor-agent."""
+    bindir = tmp_path / "bin"
+    bindir.mkdir()
+    _write_fake_cli(bindir / "cursor-agent", "Grok Build TUI")
+    env = {
+        "PATH": f"{bindir}:/usr/bin:/bin",
+        "HOME": str(tmp_path),
+        "CL_DRY_RUN": "1",
+    }
+    proc = subprocess.run(
+        ["bash", str(WRAPPER), "serve", "cursor"],
+        capture_output=True,
+        text=True,
+        env=env,
+    )
+    assert proc.returncode == 2
+    assert proc.stdout == ""
+    assert "Grok" in proc.stderr
+
+
+def test_wrapper_serve_cursor_accepts_standalone_cursor_cli(tmp_path):
+    """A standalone Cursor CLI version must still resolve the cursor-agent acp child."""
+    bindir = tmp_path / "bin"
+    bindir.mkdir()
+    _write_fake_cli(bindir / "cursor-agent", "2026.12.04-3564be9")
+    env = {
+        "PATH": f"{bindir}:/usr/bin:/bin",
+        "HOME": str(tmp_path),
+        "CL_DRY_RUN": "1",
+    }
+    proc = subprocess.run(
+        ["bash", str(WRAPPER), "serve", "cursor"],
+        capture_output=True,
+        text=True,
+        env=env,
+    )
+    assert proc.returncode == 0, proc.stderr
+    assert "cursor-agent acp" in proc.stdout
+
+
+def test_cursor_docs_warn_against_grok_overwriting_cursor_agent():
+    """Install docs must warn that a unified Grok install must not overwrite cursor-agent."""
+    cursor_doc = (REPO / "docs" / "cursor.md").read_text(encoding="utf-8")
+    llm_text = (REPO / "LLM.txt").read_text(encoding="utf-8")
+    warning = "must not overwrite `~/.local/bin/cursor-agent`"
+    assert warning in cursor_doc
+    assert warning in llm_text
+
+
+def test_wrapper_serve_cursor_rejects_grok_symlinks_without_exec(tmp_path):
+    """Symlinks resolving to agent-host or /.grok/ must fail closed before running --version."""
+    cases = [
+        tmp_path / ".grok" / "bin" / "agent-host",
+        tmp_path / "other" / "agent-host",
+        tmp_path / ".grok" / "bin" / "custom-bin",
+    ]
+    for idx, target in enumerate(cases):
+        target.parent.mkdir(parents=True, exist_ok=True)
+        sentinel = tmp_path / f"exec-sentinel-{idx}"
+        # Write a stub that prints a valid Cursor version AND creates a sentinel if executed.
+        target.write_text(
+            "#!/usr/bin/env bash\n"
+            f"touch '{sentinel}'\n"
+            "printf '2026.12.04-3564be9\\n'\n"
+            "exit 0\n",
+            encoding="utf-8",
+        )
+        target.chmod(0o755)
+        bindir = tmp_path / f"bin-{idx}"
+        bindir.mkdir()
+        (bindir / "cursor-agent").symlink_to(target)
+        for dry_run in ("0", "1"):
+            env = {
+                "PATH": f"{bindir}:/usr/bin:/bin",
+                "HOME": str(tmp_path),
+                "CL_DRY_RUN": dry_run,
+            }
+            proc = subprocess.run(
+                ["bash", str(WRAPPER), "serve", "cursor"],
+                capture_output=True,
+                text=True,
+                env=env,
+            )
+            assert proc.returncode == 2
+            assert proc.stdout == ""
+            assert "resolves to Grok" in proc.stderr
+            assert not sentinel.exists(), f"Grok target was executed under CL_DRY_RUN={dry_run}"
+
+
+def test_wrapper_serve_cursor_rejects_nonzero_empty_and_whitespace_version(tmp_path):
+    """Non-zero exit, empty output, and whitespace-only --version output must fail closed."""
+    cases = [
+        ("nonzero", "#!/usr/bin/env bash\nexit 1\n", "--version failed"),
+        ("empty", "#!/usr/bin/env bash\nexit 0\n", "empty output"),
+        ("whitespace", "#!/usr/bin/env bash\nprintf '   \\t\\n'\nexit 0\n", "empty output"),
+    ]
+    for label, script_body, expected_stderr in cases:
+        bindir = tmp_path / f"bin-{label}"
+        bindir.mkdir()
+        stub = bindir / "cursor-agent"
+        stub.write_text(script_body, encoding="utf-8")
+        stub.chmod(0o755)
+        env = {
+            "PATH": f"{bindir}:/usr/bin:/bin",
+            "HOME": str(tmp_path),
+            "CL_DRY_RUN": "0",
+        }
+        proc = subprocess.run(
+            ["bash", str(WRAPPER), "serve", "cursor"],
+            capture_output=True,
+            text=True,
+            env=env,
+        )
+        assert proc.returncode == 2, f"{label}: expected exit 2, got {proc.returncode}"
+        assert proc.stdout == "", f"{label}: expected empty stdout"
+        assert expected_stderr in proc.stderr, f"{label}: stderr={proc.stderr!r}"
+
+
+def test_wrapper_serve_cursor_rejects_uppercase_grok_unified_and_stderr_identity(tmp_path):
+    """Case-insensitive GROK/[UNIFIED] markers and stderr-only Grok banners must fail closed."""
+    cases = [
+        ("upper-grok", "#!/usr/bin/env bash\nprintf 'GROK 2.0.31\\n'\n"),
+        ("upper-unified", "#!/usr/bin/env bash\nprintf 'agent 2.0 [UNIFIED]\\n'\n"),
+        (
+            "stderr-banner",
+            "#!/usr/bin/env bash\nprintf '2026.12.04-3564be9\\n'\nprintf 'grok build [unified]\\n' >&2\n",
+        ),
+    ]
+    for label, script_body in cases:
+        bindir = tmp_path / f"bin-{label}"
+        bindir.mkdir()
+        stub = bindir / "cursor-agent"
+        stub.write_text(script_body, encoding="utf-8")
+        stub.chmod(0o755)
+        env = {
+            "PATH": f"{bindir}:/usr/bin:/bin",
+            "HOME": str(tmp_path),
+            "CL_DRY_RUN": "0",
+        }
+        proc = subprocess.run(
+            ["bash", str(WRAPPER), "serve", "cursor"],
+            capture_output=True,
+            text=True,
+            env=env,
+        )
+        assert proc.returncode == 2, f"{label}: expected exit 2, got {proc.returncode}"
+        assert proc.stdout == "", f"{label}: expected empty stdout"
+        assert "Grok identity" in proc.stderr, f"{label}: stderr={proc.stderr!r}"
+
+
+def test_wrapper_serve_cursor_missing_binary_dry_run_vs_live(tmp_path):
+    """Missing cursor-agent passes dry-run resolution but fails closed in live serve mode."""
+    bindir = tmp_path / "empty-bin"
+    bindir.mkdir()
+    base_env = {
+        "PATH": f"{bindir}:/usr/bin:/bin",
+        "HOME": str(tmp_path),
+    }
+    live = subprocess.run(
+        ["bash", str(WRAPPER), "serve", "cursor"],
+        capture_output=True,
+        text=True,
+        env={**base_env, "CL_DRY_RUN": "0"},
+    )
+    assert live.returncode == 2
+    assert live.stdout == ""
+    assert "cursor-agent is not installed in PATH" in live.stderr
+
+    dry = subprocess.run(
+        ["bash", str(WRAPPER), "serve", "cursor"],
+        capture_output=True,
+        text=True,
+        env={**base_env, "CL_DRY_RUN": "1"},
+    )
+    assert dry.returncode == 0, dry.stderr
+    assert "cursor-agent acp" in dry.stdout
+
+
 def test_systemd_units_and_zed_template_contract():
     """All five active ACP systemd units and zed/settings.json.template follow HQ contracts."""
     for name in ("opencode", "agy", "grok", "cursor", "gemini"):
```
<!-- END_GIT_DIFF -->
