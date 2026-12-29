# Architectural Decisions: docs

## [2026-12-29] ADR-038: Align `docs/zed-acp.md` live versions and 4-harness ACP refresh

- **Context:** `docs/zed-acp.md` had a missing-space typo on line 125 and listed older installed versions for OpenCode (`v2.4.5`) and Antigravity (`1.6.1`).
- **Decision:** Fix the spacing typo and update OpenCode to `v2.6.7` and Antigravity to `1.6.5` in `docs/zed-acp.md` alongside the guarded refresh of the 4 idle `acp-*` daemons.
- **Consequences:** Operator ACP docs match the installed CLI versions without altering the active `brain-viewer.service` host.
- **Rollback:** Revert the three line updates in `docs/zed-acp.md`.

## [2026-12-29] ADR-037: Document Grok `2.0.31` Brain ACP exclusion and MCP permission parity

- **Context:** Stale docs still claimed `grok` injects `--agent`, cited `1.0.116` / `2.0.15`, and described Brain viewer Grok ACP as launchable. The live identity probe showed no-`--agent` ACP boots Hands identity.
- **Decision:** Align `docs/web-shell.md`, `docs/grok.md`, `docs/zed-acp.md`, the Grok harness README, and `LLM.txt` with interactive `grok-brain`, fail-closed `brain-viewer` exclusion, the 23-ID deny list, and the two `tool = "mcp"` rules.
- **Consequences:** Docs no longer advertise a Grok Brain ACP path that cannot select `cognitive-brain`.
- **Rollback:** Restore the previous doc paragraphs and version strings.

## [2026-12-29] ADR-036: Grok `2.0.31` launch contract, ZAC shell-tool hardening, and `web.tool_timeout_sec` live sync

- **Context:** The read-only Grok launch-blocker triage found `grok 2.0.31 [unified]` rejects `--agent` across interactive `grok`/`grok-hands`, `grok agent stdio`, `grok-brain`, and `brain-viewer`; `zac_guard_grok.py` and `zac_guard.json` missed `run_terminal_command` and `run_terminal_cmd` (allowing `git push`/`git commit` under those tool names); `harnesses/cognitive-lead-grok/plugin.json` reported `25+1 skills` instead of `27+1 skills`; and live `~/.grok/config.toml` had `mcp_servers.web.tool_timeout_sec = 60` instead of `960`.
- **Decision:** Fix `grok()`/`grok-hands` (drop `--agent`, deduplicate `--always-approve`, pass `agent`/`agent-host`/`leader` through), add `run_terminal_command` and `run_terminal_cmd` to `zac_guard_grok.py` and `zac_guard.json`, update `plugin.json` to `27+1 skills`, update `docs/grok.md` and `LLM.txt` §7.15/§10 to match, and apply Manager-approved T2 sync of `shell-aliases.sh`, `zac_guard.{json,_grok.py}`, and `web.tool_timeout_sec = 960` in `~/.grok/config.toml` (with `0600` backup `config.toml.bak-task536`). Defer `grok-brain`/`brain-viewer` (`F2`), `[compat.cursor]` isolation (`F4`), `agent-host` startup (`F6`), and `disallowed-tools.txt` (`F7`) to follow-up work.
- **Consequences:** Grok Hands launch contract and ZAC coverage match `grok 2.0.31 [unified]` with zero daemon restarts and zero secrets printed.
- **Rollback:** Revert the repo doc/hook/launcher edits and restore `~/.grok/config.toml` from `~/.grok/config.toml.bak-task536`.

## [2026-12-29] ADR-035: OpenCode config/template/LLM.txt parity for `planner_*`, `external_directory`, and brain 1800000ms timeout

- **Context:** The OpenCode self-audit found `opencode.json` (repo) lacked `planner_*: allow`, `opencode.json.template` lacked the `external_directory` object present in the repo config, `cognitive-lead-opencode/plugin.json` still said "25 HQ skills" despite 27 skill templates, and `LLM.txt` pinned brain execution at 1500000ms while the template used 1800000ms. Global `opencode.json` also had telegram `codemode=None`.
- **Decision:** Add `planner_*: allow` to repo `opencode.json` and LLM.txt §7; add the matching `external_directory` object to the template; correct plugin.json to "27 HQ skills"; update LLM.txt brain execution timeout to 1800000ms and the §10 checklist wording; sync global `opencode.json` telegram codemode=true, planner_*=allow, brain execution>=1800000 via T2 surgical merge with backup; sync `mcp-brain-bridge/DECISIONS.md`.
- **Consequences:** Repo, template, and LLM.txt agree on permissions and timeouts; regression tests in `tests/test_setup_smoke.py` pin the parity. No OpenCode or systemd daemon is restarted.
- **Rollback:** Revert the repo/template/LLM.txt edits and restore `~/.config/opencode/opencode.json` from `opencode.json.bak-task535`.

## [2026-12-29] ADR-034: Sync Antigravity docs to `1.6.5`, template parity, and `~/.gemini/GEMINI.md` coexistence

- **Context:** The `agy-hands` self-audit found stale `agy` version references (`1.5.28`/`1.6.1`) in `docs/antigravity.md`, missing `usageIndicators`/`rm`/`git` regex rules in `LLM.txt` §7.11 compared with `harnesses/cognitive-lead-agy/settings.json.template`, missing `cognitive-brain.md` and 27-skill notes in `harnesses/cognitive-lead-agy/README.md`, and undocumented coexistence of `~/.gemini/GEMINI.md` surfaced as `<RULE[user_global]>` inside Antigravity sessions.
- **Decision:** Update `docs/antigravity.md` to `agy 1.6.5` (recording the 2026-12-29 live `--output-format json` single-turn probe truthfully while preserving the `1.5.30` `stream-json` `init`-event note), document `~/.gemini/GEMINI.md` coexistence without altering `~/.gemini/GEMINI.md`, replace `LLM.txt` §7.11 JSON verbatim with `settings.json.template`, update `LLM.txt` §7.15/§10 wording for the ZAC-safe `agy()` wrapper and regex rules, and document all 3 agents and 27 skills in `harnesses/cognitive-lead-agy/README.md`.
- **Consequences:** Antigravity operator docs match live `1.6.5` and repo templates, and Gemini CLI remains untouched.
- **Rollback:** Restore prior wording in `docs/antigravity.md`, `LLM.txt`, and `harnesses/cognitive-lead-agy/README.md`, and drop this ADR.

## [2026-12-29] ADR-033: Standalone `cursor-agent` identity on unified Grok hosts

- **Context:** `docs/cursor.md` told unified hosts to invoke Cursor via `cursor-agent`, but a Grok install can overwrite that PATH name with `agent-host`. Cursor ACP then starts Grok instead of the Cursor CLI.
- **Decision:** Document that a unified Grok install must not overwrite `~/.local/bin/cursor-agent`, keep that symlink on the standalone Cursor CLI, and fail `acp-hands.sh serve cursor` closed when the binary is Grok.
- **Consequences:** Cursor Hands and Cursor ACP stay on the Cursor CLI. Grok Hands stay on `grok` / `agent`.
- **Rollback:** Restore the previous `docs/cursor.md` surface note and drop the overwrite warning.

## [2026-12-28] ADR-032: Docs audit sync for living-folder paths and mode wording

- **Context:** A governance audit found stale living-folder path names, a milestone index that stopped at 27, architecture copy that still named Automatic Mode, and Zed pairing copy that named Google AI Studio plus a git-default manual switch.
- **Decision:** Point living-folder Gate 4 at `prompts/fragments/06-personas-catalog.md`, list milestone summaries through 29, describe Manual and Relay as the live topologies, and pair Zed with Brain ACP Chat while keeping the git-default `manual` contract in the runbook.
- **Consequences:** Bound docs match the current fragment path, history index, and dual-mode topology. The Manager then restored git-default `manual` in `.opencode/cognitive-mode.json`; HQ relay stays on `COGNITIVE_MODE=relay`.
- **Rollback:** Restore the previous `docs/README.md`, `docs/living-folder-docs-roadmap.md`, `docs/zed-acp.md`, `.opencode/cognitive-mode.json`, and this ADR.

## [2026-12-28] ADR-031: Gated T2 deploy commands in Edit Tool Discipline

- **Context:** Edit Tool Discipline required native tools for every file write and kept shell read-only. That rule also blocked documented Path B deploy commands during a Manager-approved global upgrade.
- **Decision:** Repository source and document edits still use native file tools. During an explicitly Manager-approved T2 global upgrade, documented deploy commands may run on approved global runtime directories while live configs and secrets stay preserved.
- **Consequences:** Unapproved host writes remain forbidden. An approved Path B upgrade can copy runtime files without treating that deploy as a repository source edit.
- **Rollback:** Remove the T2 deploy sentence from `docs/conventions.md` and this ADR.

## [2026-12-27] ADR-030: Voice-dictated Step 0.7 normalization before translation

- **Context:** `conventions.md` already required raw-input validation and English translation, but voice-dictated mixed-language input still lacked an explicit backtracking and technical-token restoration rule.
- **Decision:** Keep the clarification wording `in simple English, no matter which language the input used`. After the Non-English Translation rule, require Step 0.7 normalization before translation: strip spoken fillers, hesitations, and false starts; resolve mid-sentence backtracking; restore phonetically transcribed technical tokens to canonical English spelling in backticks. Standalone English approval literals bypass `prompt-refactor` unmodified.
- **Consequences:** Hands and QA share one bound-spec rule for voice and mixed-language input. Approval literals stay English and unmodified.
- **Rollback:** Remove the Step 0.7 paragraph from `conventions.md` and this ADR.

<!-- provenance: tasks/in-progress/510-prompt-and-executor-upgrades-v9-105-0.md -->

## [2026-12-25] ADR-029: Release `v9.104.2` and Milestone 28 Archive

- **Context:** Thirty-three completed tasks (`471`–`503`) accumulated in `tasks/completed/`, `CHANGELOG.md` held unreleased entries through prompt version `9.104.2`, and `.opencode/memory/` held 42 shards with obsolete duplicates.
- **Decision:** Compact tasks `471`–`503` into `docs/history/milestone-28-summary.md` and move them via `git mv` to `tasks/archive/`, consolidate `.opencode/memory/` from 42 shards to 31, roll `CHANGELOG.md` `[Unreleased]` into `## [9.104.2] - 2026-12-25`, keep `system-prompt.md` unchanged at `9.104.2`, and generate `/tmp/cognitive-lead-push-release.sh` for manual Manager execution. The same release also folds a dual-entry `LLM.txt` (Fresh Install Path A and an 8-step Global Upgrade Workflow) and a `README.md` cleanup, and restores `workflows/global-install-upgrade` as the standing invariant checklist whose executable commands live in `LLM.txt`.
- **Consequences:** `tasks/completed/` is empty, the memory index lists 31 shards, agents can choose Fresh Install or Global Upgrade from `LLM.txt`, and ZAC push/tag boundaries remain intact.
- **Rollback:** Move archived tasks back from `tasks/archive/` to `tasks/completed/`, remove `docs/history/milestone-28-summary.md` and `/tmp/cognitive-lead-push-release.sh`, and restore prior `CHANGELOG.md`, `LLM.txt`, `README.md`, and `.opencode/memory/` from git.

## [2026-10-06] ADR-001: Initial Slice Baseline

- **Context:** Baseline documentation initialized via init-folder-docs.
- **Decision:** Adopting Living Folder Docs standard for this component.
- **Consequences:** All future structural or contract changes must be recorded here.
- **Rollback:** N/A (baseline adoption).

## [2026-10-21] ADR-002: Telegram Message Formatting Contract Lives in `docs/`

- **Context:** The Telegram MCP's real formatting behavior (HTML preserved, Markdown fences consumed, 4096-char limit, lost ZWNJ, no `topic_id` on `send_message`) was proven empirically on 2026-10-21 and handed over as a document. It had no home in the repo, so every agent that sends a Telegram message re-derives it or ignores it.
- **Decision:** The contract is stored verbatim as `docs/telegram-message-formatting.md` (server-side facts plus a binding authoring-rules table). The agent-facing rulebook is a skill, `skill-templates/telegram-message-format/SKILL.md`, so the Hands can load it on demand; the doc stays the reference the skill points at.
- **Consequences:** Every Telegram send from a skill or a direct MCP call must load the skill and obey the 9 authoring rules. The two Telegram skills and the Hands skill matrix now name it explicitly.
- **Rollback:** Delete the skill and the doc, and remove the registry line, the skill-matrix row, and the skill references from the two Telegram skills.

## [2026-10-27] ADR-003: Setup Docs Stay Runtime-Neutral

- **Context:** `docs/telegram-setup.md` labeled callback mode "for Claude Code", listed only external MCP clients, and gave a `claude mcp add` command; `docs/brain-bridge.md` presented one vendor trio as the industry pattern. Operating docs must describe this platform first.
- **Decision:** Callback mode is labeled for agentic clients; client lists name OpenCode first with others as compatible examples; the vendor trio became "OpenCode and other agentic clients".
- **Consequences:** Setup docs no longer route the reader to another runtime. External-client interop facts are kept, not deleted.
- **Rollback:** Restore the prior wording from git history.

## [2026-10-28] ADR-004: Server Browser Runbook Lives in `docs/openchamber.md`

- **Context:** Enabling agent-driven browsing took a full debug session (display-only tabs, missing Chrome, snap-stub trap, sandbox SIGTRAP, squashfs leftovers, self-matching `pkill`). None of it was written down, so the next installer would repeat every step.
- **Decision:** The complete runbook is `docs/openchamber.md` §10 (install, headless-shell over apt-chromium, `--no-sandbox` wrapper, `config.json`, daily use, troubleshooting, snap removal); `LLM.txt` carries a §7.10 pointer plus a verification-checklist line.
- **Consequences:** Future browser setups follow one doc instead of rediscovery.
- **Rollback:** Delete §10, §7.10, and the checklist line.

## [2026-11-18] ADR-005: WARP proxy lives inside Docker, not on the host

- **Context:** The host proxy on port 7890 is unreachable from every bridge container because the host firewall drops container-to-host connections on all tested ports. A live container-to-container test on the same bridge returned `BRIDGE_OK`. The VPS IP is not clean enough for the web research workload, so a clean exit is required.
- **Decision:** Run `ghcr.io/mon-ius/docker-warp-socks:v8` on a dedicated `warp-net` bridge and connect blowsh with `PROXY_TYPE=http` to `warp-socks:9091`. HTTP mode is required because the Node-side axios has no SOCKS agent. Loopback stays in `PROXY_BYPASS` to protect the Browsh control channel. The full procedure is `docs/blowsh-warp-proxy.md`.
- **Consequences:** Browser renders and axios egress both use the Cloudflare WARP exit IP. The shared WARP IP may still be blocked by some sites, and the no-proxy setup remains the documented rollback.
- **Rollback:** Recreate blowsh with `PROXY_TYPE=none`, remove `warp-socks`, and delete the guide.

## [2026-11-20] ADR-006: Direct egress replaces WARP and Psiphon

- **Context:** The operator asked to move blowsh off WARP to a Psiphon Docker proxy with a US exit. During deployment every `fetch_web` failed with `FetchError: Browsh did not start in HTTP mode within timeout`. Live measurement showed Browsh's control endpoint answering HTTP 200 in 0.9–2 s while the manager's hardcoded 800 ms health probe timed out every time. Raising `BROWSH_STARTUP_TIMEOUT_MS` to 300 s did not help, and the same failure reproduced with proxying fully off. The proxy was incidental; the defect was in the blowsh source.
- **Decision:** Fix the source in `blowsh-mcp` (`BROWSH_HEALTH_PROBE_TIMEOUT_MS`, default 5000 ms; no profile quarantine on a pure probe timeout) and retire both proxy containers. `blowsh-singleton` runs with `PROXY_TYPE=none` on the default bridge using the locally built fixed image. `docs/blowsh-direct-egress.md` is the current guide; `docs/blowsh-warp-proxy.md` is retired history.
- **Consequences:** A real `fetch_web` render succeeds in about 10 s with no proxy. Exit traffic now uses the VPS IP, which may be blocked by some sites; the proxy knobs remain available if a clean exit is needed again. The deployed image is local until the source fix is pushed to the GitHub image repo and the remote `:latest` picks it up.
- **Rollback:** Recreate blowsh with `PROXY_TYPE=http` and a proxy endpoint; the previous procedure stays in git history and in the retired guide.

## [2026-11-20] ADR-007: Two optional proxy backends replace the one-way retirement

- **Context:** after the blowsh health-probe source fix, direct egress was made the default and both proxy containers were removed. The operator then restored Psiphon for a live render and finally required both proxy types to exist as properly Dockerized, optional backends that the user may enable for blowsh.
- **Decision:** keep two repo-owned build contexts. `warp-proxy/` wraps the pinned upstream image and bakes `NET_PORT=9091`; `psiphon-proxy/` builds `ubuntu:22.04` with `psiphon-tunnel-core` and a baked `EgressRegion=US` config. Neither proxy is mandatory. `docs/blowsh-proxy-options.md` is the comparison; each mode has its own deployment guide; direct remains the default. Blowsh selects a backend only through `PROXY_*` variables.
- **Alternatives considered:** (a) mandatory Psiphon — rejected, the operator wants a choice; (b) keep only WARP — rejected, both types are required; (c) keep only direct — rejected, some sites block the VPS IP; (d) share one Dockerfile for both backends — rejected, the binaries and configs are unrelated.
- **Consequences:** switching modes means recreating blowsh with different `PROXY_HOST`/`PROXY_PORT`; no data migration or profile reset. Both proxies must stay unpublished on a bridge. The live deployment currently uses Psiphon with the fixed blowsh image.

## [2026-11-22] ADR-008: Psiphon EgressRegion switched to DE for blowsh

- **Context:** the operator asked for a German exit IP for blowsh and clarified the earlier ambiguous "GB node" wording as `EgressRegion=DE`, skipping GB. The baked config used `EgressRegion=US`. `EgressRegion` is a preference, not a guarantee, so the exit had to be traced live.
- **Decision:** set `EgressRegion: "DE"` in `psiphon-proxy/psiphon.config`, build `psiphon-proxy:de`, run `psiphon-socks` on the `warp-net` bridge, and recreate `blowsh-singleton` with all prior environment preserved plus `PROXY_TYPE=http`, `PROXY_HOST=psiphon-socks`, `PROXY_PORT=8082`, `PROXY_BYPASS=localhost,127.0.0.1`.
- **Alternatives considered:** (a) keep US — rejected, a DE IP was requested; (b) GB — explicitly skipped; (c) WARP or direct — rejected, neither offers a controllable country exit.
- **Consequences:** the shared, rotating exit country remains a preference and must be re-traced after any change. Verified 2026-11-22: `ip=172.105.78.25`, `loc=DE`, `colo=FRA`, `warp=off` from both the proxy container and blowsh's own `fetch_web`. The sibling `psiphon-proxy/ADR-002` records the build-context decision.
- **Rollback:** restore `EgressRegion=US`, rebuild `psiphon-proxy:us`, recreate the proxy and blowsh with the same `PROXY_*` variables.
- **Rollback:** remove either build context and its container and recreate blowsh in direct mode.

## [2026-11-27] ADR-009: WARP and Psiphon build contexts removed; blowsh proxy support is env-only

- **Context:** the Manager directed removal of the `warp-proxy/` and `psiphon-proxy/` projects and every reference to them. blowsh must keep proxy support, but it must not depend on a named container backend this repo builds and owns.
- **Decision:** delete both build contexts and their guides (`docs/blowsh-warp-proxy.md`, `docs/blowsh-psiphon-proxy.md`); `docs/blowsh-proxy-options.md` now documents direct egress plus any operator-supplied HTTP proxy selected through `PROXY_TYPE`, `PROXY_HOST`, `PROXY_PORT`, and `PROXY_BYPASS`. Direct remains the default. ADR-005, ADR-007, and ADR-008 stay in this file as history and are superseded by this entry.
- **Alternatives considered:** (a) keep both contexts as optional — rejected, the Manager required their removal; (b) keep only one — rejected, the request covered both; (c) drop proxy support entirely — rejected, blowsh still needs an opt-in proxy path.
- **Consequences:** no backend image is maintained here. An operator who needs a specific exit operates their own proxy and points blowsh at it; the deployment must share a Docker network with blowsh, publish no host ports, and keep `PROXY_BYPASS=localhost,127.0.0.1`.
- **Rollback:** restore either directory from git history at the commit preceding this ADR and rebuild the image; the `PROXY_*` contract is unchanged.

<!-- provenance: tasks/in-progress/451-prompt-composer-docs-and-global-sync.md -->

## [2026-12-07] ADR-010: Dual-mode documentation and version reconciliation

- **Context:** The docs still described Automatic Mode as the default and the Brain Bridge as the only path, while the code-backed `.opencode/cognitive-mode.json` switch defaults to Manual Mode and the bridge returns `MODE_LOCKED_MANUAL` when locked. Compaction prose mixed a 200k budget with a 1M window, and the OpenChamber version table lagged the verified install.
- **Decision:** Document both topologies across `AGENTS.md`, `architecture.md`, and `brain-bridge.md`, name the manual artifact and the lock diagnostic, add `COGNITIVE_MODE` to the environment table, state the configured compaction numbers without a second budget, and update the version table to the verified `2.4.2` / `2.8.1` pair with `2.9.0` noted as latest. The exact Automatic Mode notification sentence stays in `AGENTS.md`.
- **Consequences:** The docs no longer contradict the enforced switch or the installed versions. Manual readers get the courier path and `system-prompt.manual.md`; automatic readers keep the bridge contract.
- **Rollback:** Restore the prior topology, environment, compaction, and version prose; re-run the prompt-sync suite.

<!-- provenance: tasks/in-progress/452-memory-cleanup-500k-smart-compact-and-global-sync.md -->

## [2026-12-08] ADR-011: 500k SmartCompact tuning and post-task reset

- **Context:** The Hands model is capped at 500k tokens, but the repo config used a 1M denominator with 200k/120k/160k lines that never fired early enough, and finished-task payloads lingered between tasks.
- **Decision:** Tune `.opencode/smart-compact.jsonc` to 500k (`autoTrimRatio 0.20`, `warnAtTokens 90000`, `emergencyAtTokens 150000`, `preserveRecentTurns 1`, `taskMaxChars 2048`, `taskMaxWords 256`, `purgeErrors.turns 2`, `stripReasoning.thresholdChars 300`, `emergencyBudgetRatio 0.5`), and document the same numbers in `docs/compaction.md` and `LLM.txt`. Add the mandatory post-task `compact_context` reset to the executor's Manual Mode Protocol.
- **Consequences:** Bulky tool output trims early without losing originals, and each task starts with a clean context. Memory shards and living docs are aligned to the same numbers.
- **Rollback:** Restore the prior 1M/200k config and executor wording, then re-run the prompt-sync suite.

## [2026-12-08] ADR-013: 200k SmartCompact tuning (supersedes ADR-011 operating numbers)

- **Context:** The active Hands window is ~200k tokens. ADR-011 tuned Smart Compact for a 500k Hands window (90k/150k reminders). That denominator overshoots a 200k window when the registry omits a limit, so awareness fired too late.
- **Decision:** Retune repo and global `smart-compact.jsonc` proportionally to `contextWindowTokens` 200000, `warnAtTokens` 36000, `emergencyAtTokens` 60000; keep `autoTrimRatio` 0.20, `warnRatio` 0.25, `emergencyRatio` 0.45, and other pruning/strategy fields. Document the same numbers in `docs/compaction.md`, `LLM.txt`, and `agents/cognitive-executor.md`. ADR-011 remains historical for the 500k task; live operating numbers are 200k.
- **Consequences:** Pressure lines and lossless auto-trim match the 200k working window. Re-tune if the primary Hands model changes again.
- **Rollback:** Restore ADR-011 numbers in both JSONC files and docs, then re-run the smart-compact tests in `tests/test_prompt_sync.py`.

## [2026-12-08] ADR-014: Antigravity Hands adapter as an additive plugin

- **Context:** The platform was built for OpenCode and OpenChamber. The Manager wants Antigravity as a second Hands without touching the working OpenCode setup, and later Cursor and Grok Build.
- **Decision:** Ship `.agents/plugins/cognitive-lead/` (manifest, MCP config for the seven daemons, executor and discovery agents, a PreToolUse ZAC hook, and a tool-mapping rule). Do not port Smart Compact, the Goal plugin, or todolist: Antigravity has native `/compact`, `/goal`, and `update_steps`. Do not use unofficial OAuth bridge plugins (Antigravity terms forbid third-party use of its OAuth tokens).
- **Consequences:** OpenCode files are unchanged. The executor protocol still lives in `agents/cognitive-executor.md`; the Antigravity agent defers to it and only maps tool names. The Goal plugin's executed-evidence gate has no native twin, so Antigravity relies on the task file's Verification Evidence.
- **Rollback:** Delete `.agents/plugins/cognitive-lead/` and `docs/antigravity.md`, then revert the docs index and this entry.

## [2026-12-08] ADR-015: Cursor and Grok-ready Hands adapter plugin

- **Context:** Cursor and Grok Build are unified (`agent` CLI already installed on the workstation). The Manager wants the same Hands portability added for Cursor without modifying OpenCode or breaking Antigravity's strict plugin validation.
- **Decision:** Keep `.agents/plugins/cognitive-lead/` pure for Antigravity (zero multi-tool validation warnings) and add a sibling Cursor plugin at `harnesses/cognitive-lead-cursor/` (`.cursor-plugin/plugin.json`, `mcp.json` using `url`, `hooks/hooks.json` with `beforeShellExecution`, `cursor-hands.mdc`, `cognitive-discovery` subagent, `cognitive-executor` skill/Custom Mode, and 25 unsplit skills) generated from the same `scripts/build_antigravity_plugin.py` script (`--target all|antigravity|cursor`), plus `.cursor/` repo discovery files and a global `~/.cursor/` setup. Share `check_git_command` in `zac_guard.py` across Antigravity and `zac_guard_cursor.py`. Install Cursor global skills into `~/.cursor/skills/` (never `~/.agents/skills/`) so OpenCode/OpenChamber keeps its single writable global skill root. Use Cursor's built-in `/compact`, `/goal` (`CreateGoal`), and `TodoWrite` instead of porting the three OpenCode plugins.
- **Consequences:** All three harnesses (`opencode`, `agy`, `agent`) share one OpenCode source of truth (`agents/*.md`, `skill-templates/*/`) and the same 7 loopback MCP daemons. Global `~/.cursor/cli-config.json` uses colon `Mcp(server:tool)` patterns so `agent` runs without `--yolo`/`--force`.
- **Rollback:** Delete `harnesses/cognitive-lead-cursor/`, `.cursor/`, `docs/cursor.md`, and `tests/test_cursor_zac_guard.py`; remove `~/.cursor/{mcp.json,hooks.json,hooks,skills,agents,rules}` and restore `~/.cursor/cli-config.json.bak-20261208`; revert the doc/builder additions.

## [2026-12-08] ADR-016: Grok Build TUI, Gemini CLI adapters, and five-harness bash launchers

- **Context:** After adding Antigravity and Cursor adapters, the Manager requested full parity across all five Hands CLIs (`opencode`, `agy`, `agent`/`cursor-agent`, `grok`, `gemini`) plus default bash launchers that apply default agent and auto-approve permissions while preserving subcommand routing and OpenCode's untouched setup.
- **Decision:** Extend `scripts/build_antigravity_plugin.py` (`--target all|antigravity|cursor|grok|gemini`) to generate `harnesses/cognitive-lead-grok/` and `harnesses/cognitive-lead-gemini/` from the same OpenCode sources (`agents/*.md`, `skill-templates/*/`). Share `check_git_command` in `zac_guard.py` across `zac_guard_grok.py` (`PreToolUse`, exit 2 on deny) and `zac_guard_gemini.py` (`BeforeTool`, JSON `deny` + exit 0 per Gemini CLI spec), backed by `[permission]` rules in `~/.grok/config.toml` and `policies/zac.toml` (`priority = 999`) for Gemini Policy Engine. Ship `scripts/shell-aliases.sh` (sourced from `~/.bash_aliases`) using bash wrapper functions that pass subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched and inject default Hands flags (`--agent cognitive-executor --dangerously-skip-permissions` for `agy`, `--force --approve-mcps --trust` for `agent`/`cursor-agent`, `--always-approve` for `grok`, `--approval-mode=yolo --skip-trust` for `gemini`) plus `-hands` aliases. Keep `~/.agents/skills/` absent so OpenCode/OpenChamber retains its sole global skill root (`~/.config/opencode/skills/`).
- **Consequences:** All five harnesses share one source of truth (`agents/*.md`, `skill-templates/*/`) and one ZAC parser, with zero collision between Antigravity (`~/.gemini/config/`, `~/.gemini/antigravity-cli/`) and Gemini CLI (`~/.gemini/settings.json`, `~/.gemini/extensions/`, `~/.gemini/policies/`, `~/.gemini/skills/`).
- **Rollback:** Delete `harnesses/cognitive-lead-{grok,gemini}/`, `scripts/shell-aliases.sh`, `docs/{grok,gemini-cli}.md`, `tests/test_grok_gemini_adapters.py`, and remove `~/.grok/`, `~/.gemini/{settings.json,GEMINI.md,policies,skills,agents,extensions}`, and `~/.bash_aliases`.

## [2026-12-09] ADR-017: Unified CLI loads `.mdc` rules

- **Context:** `grok` 2.0.15 is the same binary as `agent`. It loads `*.mdc` from `.cursor/rules/` when Cursor rule compatibility is on. A full `grok-hands.md` copy, kept because older builds ignored `.mdc`, was loaded beside `cursor-hands.mdc`. `beforeShellExecution` in `~/.cursor/hooks.json` does not run on this binary. The live deny hook is `PreToolUse` `zac_guard_grok.py`.
- **Decision:** Keep `cursor-hands.mdc` as the shared Hands table, including both deny paths. Reduce `grok-hands.md` to the TUI delta. Do not enable `[features] cursor_hook_entries`.
- **Consequences:** One full Hands table is in the unified CLI prompt. Agents Window and standalone `cursor-agent` still use the Cursor hook. OpenCode files stay unchanged.
- **Rollback:** Restore the previous `grok-hands.md` table and the "ignores `.mdc`" sentences in `docs/grok.md` and `docs/cursor.md`.

## [2026-12-12] ADR-018: Drop OpenChamber; disable web-shell in favor of Zed + ACP

- **Context:** OpenChamber ran the web/mobile workspace on top of a managed OpenCode server (`docs/openchamber.md`, LLM.txt §7.8–7.10, the `openchamber.service` boot unit). The Manager approved removing it from repo and host and moving the Hands workspace to Zed with ACP agents; `web-shell.service` (ttyd + tmux) is likewise retired as a service while its repo scripts stay.
- **Decision:** Delete `docs/openchamber.md` and every active OpenChamber reference in `docs/setup.md`, `docs/conventions.md`, `docs/cursor.md`, `.gitignore`, `services/mcp-brain.service`, `zen-bridge/proxy.py`, and `LLM.txt`; on the host run `openchamber startup disable`, `npm uninstall -g @openchamber/web`, and `systemctl --user disable --now web-shell.service`. Historical records (past ADRs, milestone summaries, `docs/planner-mcp-plan.md`) keep their text.
- **Consequences:** No boot unit or npm package provides a chat UI anymore; the repo `web-shell` scripts remain for manual use. Personal leftovers outside the repo (`~/.config/openchamber`, `~/openchamber-server-browser`, `~/.secrets/openchamber-ui-password`) were left untouched for the Manager.
- **Rollback:** Restore the deleted docs/sections from git history, reinstall `@openchamber/web`, re-enable `openchamber startup` and `web-shell.service`.

<!-- provenance: tasks/in-progress/464-drop-openchamber-and-purge-openui.md -->

## [2026-12-12] ADR-019: Zed + SSH Remote + persistent ACP daemons are the first-class Hands workspace

- **Context:** Zed over SSH Remote disconnects kill per-connection ACP subprocesses (upstream `zed-industries/zed#60213`), and the docs still carried retired `mcp-decision` restart instructions plus no first-class Zed runbook. The persistent multiplexer daemon and wrapper now ship repo-side with live three-CLI disconnect/reattach proof.
- **Decision:** Promote Zed + SSH Remote + persistent ACP daemons (`docs/zed-acp.md`, `scripts/acp_daemon.py`, `scripts/acp-hands.sh`, `services/acp-{opencode,agy,grok}.service`, `zed/settings.json.template`) to the first-class Hands workspace alongside the External Brain in Manual Mode; record the install in `LLM.txt` §7.8 and clean the retired `mcp-decision` references from `docs/services.md` and `docs/setup.md` (port 8104 stays as a retired numbering note).
- **Consequences:** New setups follow one documented path from Zed settings to enabled daemons; stale restart commands that named a nonexistent unit are gone. The live planner now exposes `sprint_stats` after its restart onto the fixed server copy.
- **Rollback:** Remove the Zed ACP docs/sections and disable the `acp-*.service` units; restore the retired-unit mentions from git history.

## [2026-12-12] ADR-020: Five-harness full autonomy and adapter parity fixes

- **Context:** Non-interactive XML task execution across the five Hands harnesses (`opencode`, `agy`, `agent`, `grok`, `gemini`) surfaced five parity gaps: Antigravity lacked a checked-in `settings.json.template` and used a 30s Telegram timeout plus a stale `.agents/skills/` reference; Cursor lacked a checked-in `cli-config.permissions.json`; Grok Build used deprecated `rules = [...]` TOML syntax without `write`/`edit` allows and a 30s Telegram timeout; Gemini CLI needed `defaultApprovalMode: "auto_edit"` (matching the `settings.json` enum while `scripts/shell-aliases.sh` passes `--approval-mode=yolo`) and `folderTrust.enabled = false` (preventing untrusted-folder MCP disablement); and OpenCode prompted on HQ global config directories (`~/.config/{opencode,zed,systemd/user}`, `~/.cursor`, `~/.grok`, `~/.gemini`).
- **Decision:** Ship `.agents/plugins/cognitive-lead/settings.json.template` (`agentMode: "auto"`, `usageIndicators`, full tool/MCP allows, ZAC git denies), `harnesses/cognitive-lead-cursor/cli-config.permissions.json` (`approvalMode: "allowlist"`, `Write(**)`, `Shell(*)`, `Mcp(...)`, ZAC git denies), `[[permission.rules]]` with `write`/`edit` allows in `harnesses/cognitive-lead-grok/config.toml.template`, `defaultApprovalMode: "auto_edit"` + `folderTrust.enabled: false` in `harnesses/cognitive-lead-gemini/settings.json.template`, 300s Telegram MCP timeouts in Antigravity and Grok, and explicit `external_directory` allow rules for HQ global harness config areas in `opencode.json` and `agents/cognitive-executor.md`.
- **Consequences:** All five harnesses execute XML tasks 100% non-interactively while preserving ZAC git write denies and keeping `*` external directories gated as `ask`.
- **Rollback:** Revert the five template/config changes and restore the prior global harness settings backups.

## [2026-12-12] ADR-021: Catch-all shell allow for Antigravity and Grok

- **Context:** Grok bash rules named only a few `git` commands, so every other shell command fell through to a prompt. Antigravity `auto` mode still asks for commands it treats as risky, and the checked-in allow list had `run_command` without the documented `command(*)` grant. Official Antigravity precedence is deny, then ask, then allow.
- **Decision:** Allow `command(*)` on Antigravity and `bash` pattern `*` on Grok. Keep the four Git write prefix denies and add a documented `command(regex:…)` deny for flag and absolute-path forms. Keep `command(rm -rf)`, and also ask on `command(rm)` plus a documented `rm` regex. On Grok, deny `*git *add*`, `*git *checkout*`, `*git *commit*`, and `*git *push*`, and ask on `*rm *`. Sync the templates and the live global configs without replacing model, workspace, credential, or MCP entries.
- **Consequences:** Ordinary shell commands are covered by an allow rule. Git add, checkout, commit, and push stay denied, including `git -C <path> push` and `/usr/bin/git push`. `rm`, `rm -rf`, and `rm -fr` still ask. A command the tool cannot analyze can still prompt. A running CLI process keeps the previous rules until that process starts again.
- **Rollback:** Remove `command(*)`, the regex and `command(rm)` rules, the bash `*` allow, the `*git *…*` denies, and the `*rm *` ask from the templates and the live configs, then restart the affected CLI process.

## [2026-12-12] ADR-022: Release `v9.101.0` and Milestone 27 Archive

- **Context:** Thirty-two completed tasks (`433`–`470`) accumulated in `tasks/completed/`, `prompts/fragments/01-system_version.md` stood at `9.101.0`, and `CHANGELOG.md` held unreleased entries covering dual-mode prompts, five-harness parity, Zed ACP daemons, and vendored OpenUI.
- **Decision:** Compact tasks `433`–`470` into `docs/history/milestone-27-summary.md` and move them via `git mv` to `tasks/archive/`, preserve the uncommitted Grok default Hands agent changes in the release diff, regenerate full/manual/8-stage prompt artifacts and all four multi-harness plugin targets (`180` files), roll `CHANGELOG.md` `[Unreleased]` into `## [9.101.0] - 2026-12-12`, and generate `/tmp/cognitive-lead-push-release.sh` for manual Manager execution.
- **Consequences:** `tasks/completed/` is empty, `system-prompt.md` + `system-prompt.manual.md` + `build/stage-prompts/` + all harness plugins are verified in sync, and ZAC push/tag boundaries remain intact.
- **Rollback:** Move archived tasks back from `tasks/archive/` to `tasks/completed/`, remove `docs/history/milestone-27-summary.md` and `/tmp/cognitive-lead-push-release.sh`, and restore prior `CHANGELOG.md`.

## [2026-12-14] ADR-023: Global Hands runtime, repo source of truth

- **Context:** This repository defines the Hands workflow. The CLIs also auto-load project folders (`.agents/plugins/`, `.cursor/agents/`, `.cursor/rules/`, and extra `~/.gemini/{skills,agents,policies}` copies). That second load shadowed `cognitive-executor` and duplicated Gemini skills.
- **Decision:** Author agents and skills only in `agents/*.md` and `skill-templates/`. Generate every harness under `harnesses/`. Install the runtime only into the global homes named in `docs/conventions.md`. Leave `.agents/plugins/` without a `plugin.json`. Do not emit a project `.cursor/` agent or rule copy. Gemini uses the extension link only.
- **Consequences:** Opening this repo does not install a second agent. `agy plugin install harnesses/cognitive-lead-agy` updates `~/.gemini/config/plugins/cognitive-lead/`. Cursor and Grok keep reading `~/.cursor/` and `~/.grok/`.
- **Rollback:** Move `harnesses/cognitive-lead-agy` back under `.agents/plugins/cognitive-lead`, restore the project `.cursor/` outputs in the builder, and reinstall the plugin from that path.

## [2026-12-16] ADR-024: Headless agy-brain turn is a documented CLI path

- **Context:** Manual mode cannot call MCP `brain_turn`. A non-interactive Brain turn still has to show its plan in the Brain Viewer, and headless `agy` auto-denies MCP unless the command passes a permission flag.
- **Decision:** `docs/antigravity.md` records the stream-json stdin command, the resume flag, and the headless-only `--dangerously-skip-permissions` exception. Interactive brain launchers stay free of that flag. Global `settings.json` stays untouched. Viewer cards stay Markdown because Mermaid renders as escaped source.
- **Consequences:** The same contract is generated into every harness executor copy from `agents/cognitive-executor.md`.
- **Rollback:** Remove the subsection and regenerate the harnesses.

## [2026-12-16] ADR-025: Third-party JavaScript loads from jsDelivr

- **Context:** The repo stored Bootstrap 5.3.3, jalaali-js 1.2.6, and Mermaid 12.4.1 as downloaded scripts. The Manager asked for external CDN URLs instead of downloaded JavaScript.
- **Decision:** Those three libraries load from version-pinned jsDelivr URLs with sha384 SRI. Stylesheets stay in each surface's `vendor/` directory. First-party scripts stay on the app origin. Brain ACP Chat `script-src` allows `'self'` and `https://cdn.jsdelivr.net` only, with no `unsafe-eval`.
- **Consequences:** The repo no longer stores those `.min.js` files. A CDN outage leaves Mermaid on the Copy fallback and leaves Bootstrap widgets unloaded. OpenUI preview stays the local `openui-preview.js`.
- **Rollback:** Restore the script files from git and point the script tags at those local paths.

## [2026-12-16] ADR-026: ACP Brain Chat replaces Brain Viewer MCP and Projects

- **Context:** The Manager replaced the read-only `mcp-brain-viewer` MCP server (`render_output`, `viewer_status`, `/mcp`) and project feeds with an interactive, multi-tab ACP Brain chat on port `8110` and removed the executor's headless `render_output` pipe.
- **Decision:** Remove FastMCP and `/mcp` from `mcp-brain-viewer/server.py`, add `acp_bridge.py` (`agent-client-protocol`) spawning zero-tool `cognitive-brain` subprocesses (`agy`, `opencode`, `gemini`) with `mcp_servers=[]` and fail-closed `DeniedOutcome` permissions, dispatch turns asynchronously (`202 Accepted` + SSE `done`/`turn_error`), and convert `>= 4 KB` pastes into `Pasted file` chips + ACP `resource` blocks.
- **Consequences:** `cognitive-brain` profiles carry zero tools and zero MCP servers across all harnesses; `agents/cognitive-executor.md` stays manual by default (or `brain_turn` in automatic mode).
- **Rollback:** Restore `mcp-brain-viewer/` MCP server and `agents/cognitive-executor.md` headless section from git and regenerate harnesses.

## [2026-12-18] ADR-027: `brain-viewer` Rename, `code-server` + Hands Workflow Docs, and SEO `README.md`

- **Context:** After removing `/mcp` from BrainViewer and adding `code-server` + side-by-side Hands terminal workflows, the `mcp-brain-viewer/` name, `LLM.txt`, `docs/README.md`, `docs/services.md`, and root `README.md` needed to reflect the current architecture accurately without leaking local credentials.
- **Decision:** Rename `mcp-brain-viewer` -> `brain-viewer` and `services/mcp-brain-viewer.service` -> `services/brain-viewer.service` (with WAL-safe legacy DB fallback), add `services/code-server.service` and `docs/code-server.md` using `<your-generated-password>` placeholders, sync `LLM.txt` (including `§7.9` for `code-server` and `brain-viewer.service` in `§7.5`), update `docs/services.md`, `docs/brain-viewer.md`, and `docs/README.md`, and rewrite root `README.md` into a concise, SEO-focused landing page while preserving all test-asserted anchors and keeping active empty Kanban/runtime directories untouched.
- **Consequences:** Documentation, service units, and repository structure match the current Brain ACP Chat + `code-server`/Zed ACP workflows with zero real secrets and zero broken local links.
- **Rollback:** Revert `README.md`, `LLM.txt`, `docs/`, and `services/code-server.service` changes and restore `mcp-brain-viewer` names.

## [2026-12-22] ADR-028: Grok skips Cursor hook scanning

- **Context:** `grok inspect` reported one hook load error on every session because Grok scans `~/.cursor/hooks.json` by default (`[compat.cursor] hooks` defaults to true) while `[features] cursor_hook_entries` is off. The skipped `beforeShellExecution` entry is not a failure: the Cursor CLI owns that file, and the live Grok ZAC guard is the `PreToolUse` hook `~/.grok/hooks/zac_guard_grok.py`.
- **Decision:** Ship `[compat.cursor] hooks = false` in the Grok `config.toml.template` and document it as the required pair with `cursor_hook_entries` off in `docs/grok.md`, the Grok harness README, and `grok-hands.md`. Do not enable `cursor_hook_entries` and do not remove `~/.cursor/hooks.json`.
- **Consequences:** `grok inspect --json` returns `hookLoadErrors: null` while the Grok guard still loads. Grok no longer scans Cursor hook entries; the Cursor CLI keeps its own hook.
- **Rollback:** Remove the `[compat.cursor]` block from the template and host config, restore the previous one-line rule, and drop the new test assertions.

## [2026-12-27] ADR-029: Document tri-mode relay cutover in architecture, bridge docs, and LLM.txt

- **Context:** Architecture and install docs still described only manual and automatic modes. Relay ack, pause classification, token minting, and `COGNITIVE_MODE=relay` cutover were missing from the operator runbook, and `LLM.txt` still cited `9.104.2`.
- **Decision:** Document three operating modes in `docs/architecture.md`, append `Handoff-ID:` ack and `RELAY_PAUSED` mapping to `docs/brain-bridge.md`, and sync `LLM.txt` to `9.105.0` with relay token minting, override precedence, reconnect-script presence, and a `relay_v2.py` drift check. HQ committed cognitive mode stays `manual`.
- **Consequences:** Operators can enable relay without changing the HQ default lock. Path B bash blocks stay strict and free of masked failures.
- **Rollback:** Restore the dual-mode architecture text, remove the relay sentences and `LLM.txt` cutover notes, and return the version citation to the previous release.

<!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->

## [2026-12-29] ADR-039: Retire `docs/brain-bridge.md` and Align All Docs to Single-Mode 7-MCP Workflow

- **Context:** Retiring `mcp-brain-bridge`, `mcp-brain.service` (`8105`), `.opencode/cognitive-mode.json`, and `brain_turn` left dual-mode and `8 MCP` prose across root and `docs/` guides.
- **Decision:** Delete `docs/brain-bridge.md`, drop `--with 'httpx>=0.27'` from `docs/brain-viewer.md`, and update `README.md`, `LLM.txt`, `AGENTS.md`, and `docs/*.md` to describe the single direct supervised workflow and 7 loopback MCP servers (`8101`, `8102`, `8103`, `8106`, `8107`, `8108`, `8109`). Strictly preserve `docs/web-shell.md`, legitimate `web-shell` `tmux` references, and `docs/history/`.
- **Consequences:** Docs match the shipped 7-MCP runtime and unified `system-prompt.md` with zero retired `brain_turn`/`8105` claims.
- **Rollback:** Restore `docs/brain-bridge.md` and revert the doc alignment edits.
