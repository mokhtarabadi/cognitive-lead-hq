# Task 475: Hands autonomy, default agent, and Antigravity plugin isolation

**File:** `tasks/completed/475-hands-autonomy-and-plugin-isolation.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-15T05:39:27Z
**Submitted:** 2026-12-14T18:55:34Z
**Started:** 2026-12-14T18:47:50Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Make the five Hands autonomous for ordinary edits and shell, pin `cognitive-executor` wherever a CLI can select an agent, and stop Antigravity from loading the other harness bundles as workspace plugins.

## Manager's Notes

The work is already in the working tree. This task records it and carries the factual diff. Do not revert `agentMode: auto` or the `read_file(*)`, `write_file(*)`, and `command(*)` grants. Do not run `git add`, `git commit`, `git checkout`, or `git push` outside the context MCP staging tool.

## Local TODOs

- [x] Replace invalid bare Antigravity permission names with `action(target)` grants
- [x] Move OpenCode Git denies from `permission.bash` to `permission.shell`
- [x] Inject `--agent cognitive-executor` on Grok and Antigravity ACP and shell wrappers
- [x] Move the seven non-Antigravity bundles from `.agents/plugins/` to `harnesses/`
- [x] Point the generator, living docs, and tests at `harnesses/`
- [x] Inject the working-tree diff with `stage_and_inject_diff`
- [x] Update living docs so the bash wrappers match `scripts/shell-aliases.sh`
- [x] Audit global install drift and copy only files that differ
- [x] Probe the Antigravity executor for write and shell tools
- [x] Move the Antigravity bundle to `harnesses/cognitive-lead-agy/` and install it only globally
- [x] Remove empty `.agents/` and `.cursor/` directories and the duplicate `sop-maintenance` skill
- [x] Stop emitting a project `.cursor/` agent and rule copy
- [x] Remove the duplicate Gemini skill, agent, and policy copies
- [x] Fix the 2 JS/TS registration failures in `tests/test_439_meta_contract.py` (`mcp-context-server/graph.py` ADR-022)
- [x] Apply A1–A3 prompt/agent upgrades (`agents/cognitive-{executor,discovery}.md`, `prompts/fragments/{08-agentic_reasoning,13-constraints}.md`)
- [x] Apply A4 7-seat persona upgrades (`prompts/fragments/personas/{software-architect,ui-ux-designer,qa-engineer,code-reviewer}.md`)
- [x] Audit and enhance `governance` and `code-search` skills for multi-harness portability and regenerate all 8 harnesses
- [x] Bump `<system_version>` to `9.102.0`, rebuild prompts/stages/harnesses, and verify full test suite passes exit code 0
- [x] QA hotfix: skip JS/TS `//` and `/* ... */` comments in `_extract_graph_symbols_ast` (`mcp-context-server/graph.py`) with `test_439_ast_ignores_commented_js_registrations`
- [x] QA hotfix: fix `grok()` subcommand detection after leading global flags in `scripts/shell-aliases.sh` with extended `test_shell_aliases_syntax_and_subcommand_passthrough`
- [x] QA hotfix: align `AGENTS.md`, `docs/conventions.md`, `LLM.txt`, `harnesses/cognitive-lead-gemini/README.md`, `scripts/build_antigravity_plugin.py`, `scripts/README.md`, and `skill-templates/README.md` with ADR-023
- [x] Reopen Task 475 amendment: add TDD red-first contract test in `tests/test_prompt_sync.py`
- [x] Reopen Task 475 amendment: upgrade all 7 persona fragments in `prompts/fragments/personas/`
- [x] Reopen Task 475 amendment: upgrade `agents/cognitive-executor.md` and `agents/cognitive-discovery.md`
- [x] Reopen Task 475 amendment: upgrade 4 core workflow skills in `skill-templates/` and inspect `prompts/stage-manifest.json` doc drift
- [x] Reopen Task 475 amendment: regenerate prompts, stage prompts, and 8 harnesses, sync global homes, and run full-suite verification

## Acceptance Criteria

- [x] `.agents/plugins/` contains no `plugin.json`. The Antigravity runtime is `~/.gemini/config/plugins/cognitive-lead/`
- [x] Antigravity allow list uses `read_file(*)`, `write_file(*)`, and `command(*)`, and `agentMode` stays `auto`
- [x] OpenCode repo, template, and the recorded shell map use `permission.shell` with the eight plain Git denies
- [x] Grok ACP command is `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio`
- [x] `agy plugin validate --strict harnesses/cognitive-lead-agy` passes
- [x] `python3 scripts/build_antigravity_plugin.py --check` reports the generated files in sync
- [x] `python3 scripts/check_docs_sync.py` exits 0
- [x] A fresh Antigravity ACP thread shows `write_file`, `edit_file`, and `run_command` after `acp-agy` restart

## Verification Evidence

- **Test command:** rtk test /home/mohammad/cognitive-lead-hq/mcp-brain-bridge/.venv/bin/pytest tests/test_zed_acp.py tests/test_grok_gemini_adapters.py tests/test_cursor_zac_guard.py tests/test_antigravity_zac_guard.py -q --tb=line
- **Expected result:** harness adapter tests pass
- **Actual result:** 51 passed in 4.77s
- **Exit code:** 0

- **Test command:** rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/ -q --tb=line
- **Expected result:** full suite exit 0
- **Actual result:** 1146 passed, 2 failed in `tests/test_439_meta_contract.py` (`test_439_cloud_registration_frameworks`, `test_439_parse_to_explain_round_trip`). Those assertions are a framework-name set and a graph node lookup. They do not reference `harnesses/` or `.agents/plugins/`.
- **Exit code:** 1

- **Other gates:** `python3 scripts/build_antigravity_plugin.py --check` printed `plugin (all): in sync (228 generated files, 8 harnesses)`. `agy plugin validate --strict .agents/plugins/cognitive-lead` printed `Validation passed`. `python3 scripts/check_docs_sync.py` printed `docs-sync: OK` and exited 0. A Grok ACP initialize probe with `--agent cognitive-executor` returned protocol version 1. `acp-agy.service` was restarted and reported `active`.

- **Test command:** `timeout 45 agy --agent cognitive-executor -p 'List only these tool names if they are in your tool set: write_file edit_file run_command. One name per line. No other text.'`
- **Expected result:** the three tool names, from the repo workspace, after the harness move
- **Actual result:** stdout was exactly `write_file`, `edit_file`, and `run_command`. Stderr was empty.
- **Exit code:** 0

- **Global drift audit:** compared agents, both system prompts, 8 stage prompts, shell strategy, `skill-templates/` against `~/.config/opencode/skills/`, MCP server trees, ACP scripts, systemd units, and Cursor, Grok, and Gemini adapters sourced from `harnesses/`. Result: 50 file checks OK, skill-directory drifts 0, cursor/grok/gemini skill trees OK, shell maps identical, `agentMode` is `auto`, and the three file and command grants are present. No file was copied. The extra `mcp(cando-analytics/*)` and `mcp(cando-logs/*)` allows were left in place.

- **Test command:** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/ -q --tb=line`
- **Expected result:** full suite exit 0
- **Actual result:** 1148 passed, 170 warnings in 109.82s (0 failed)
- **Exit code:** 0

- **Other gates (post-amendment):** `python3 scripts/prompt-build/assemble_system_prompt.py --check` (`check: full prompt, manual prompt and 8 stage artifacts are current`), `python3 scripts/build_antigravity_plugin.py --check` (`plugin (all): in sync (225 generated files, 8 harnesses)`), `agy plugin validate --strict harnesses/cognitive-lead-agy` (`Validation passed`), `python3 scripts/check_docs_sync.py` (`docs-sync: OK`).

- **Test command (QA hotfix, post-final-edit):** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/ -q --tb=line`
- **Expected result:** full suite exit 0 (including `test_439_ast_ignores_commented_js_registrations` and extended `test_shell_aliases_syntax_and_subcommand_passthrough`)
- **Actual result:** 1149 passed, 170 warnings in 100.18s (0:01:40)
- **Exit code:** 0

- **Other gates (QA hotfix, post-final-edit):** `python3 scripts/prompt-build/assemble_system_prompt.py --check` (`check: full prompt, manual prompt and 8 stage artifacts are current`, exit 0), `python3 scripts/build_antigravity_plugin.py --check` (`plugin (all): in sync (225 generated files, 8 harnesses)`, exit 0), `agy plugin validate --strict harnesses/cognitive-lead-agy` (`Validation passed`, exit 0), `python3 scripts/check_docs_sync.py` (`docs-sync: OK`, exit 0), `find .agents/plugins -name "plugin.json" | wc -l` (`0`).

- **Test command (Reopened amendment, post-final-edit):** `rtk test uv run --project mcp-context-server --with pytest python -m pytest tests/ -q --tb=line`
- **Expected result:** full suite exit 0 (including `test_task_475_amendment_role_agent_skill_contracts`)
- **Actual result:** 1150 passed, 170 warnings in 101.22s (0:01:41)
- **Exit code:** 0

- **Other gates (Reopened amendment, post-final-edit):** `python3 scripts/prompt-build/assemble_system_prompt.py --check` (`check: full prompt, manual prompt and 8 stage artifacts are current`, exit 0), `python3 scripts/build_antigravity_plugin.py --check` (`plugin (all): in sync (225 generated files, 8 harnesses)`, exit 0), `agy plugin validate --strict harnesses/cognitive-lead-agy` (`Validation passed`, exit 0), `python3 scripts/check_docs_sync.py` (`docs-sync: OK`, exit 0), `find .agents/plugins -name "plugin.json" | wc -l` (`0`), global home sync (`diff -rq` across Antigravity, OpenCode, Cursor, Grok: `ZERO_DRIFT`, exit 0).

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** A global install script that still copies from `.agents/plugins/cognitive-lead-*` will miss the bundles. Gemini's extension symlink must stay pointed at `harnesses/cognitive-lead-gemini`.
- **Rollback plan:** `git mv harnesses/cognitive-lead-* .agents/plugins/` and restore the path constants in `scripts/build_antigravity_plugin.py`. Do not restore bare Antigravity grant names.

---

## Execution Log & Reasoning

Antigravity 1.5.30 ignores a bare grant such as `write_file` and logs `invalid grant string`. The template and the live settings file now use `read_file(*)`, `write_file(*)`, and `command(*)`. `toolPermission` stays `request-review` so the Git denies still win. `agentMode` stays `auto`.

OpenCode 2.4.5 reads `permission.shell` and rejects `--agent`. The repo file, the OpenCode template, and the shell map use `permission.shell`. `oc-hands` is plain `opencode` because `default_agent` is already `cognitive-executor`.

`agy` auto-discovers every `.agents/plugins/*/` directory that has a root `plugin.json`. The Grok bundle also defines `name: cognitive-executor` and has no `tools:` allowlist, so it could replace the Antigravity executor and drop write and shell tools. Every harness bundle, including Antigravity, now lives under `harnesses/`. `.agents/plugins/` has no `plugin.json`.

Grok's global `--agent` flag is accepted before the `agent` subcommand. The ACP child is `grok --no-auto-update --agent cognitive-executor agent --always-approve stdio`. The shell wrappers inject the same agent name for interactive `agy`, `agy acp`, interactive `grok`, and `grok agent`. Cursor and Gemini have no agent-selection flag. Their installed agent file remains `cognitive-executor`.

`scripts/check_docs_sync.py` used to index `pattern.split()[1]` for every shell key. The catch-all `*` has no second token, so the gate crashed. It now records only plain `git <verb>` keys.

Living docs now match the wrappers. `LLM.txt` §7.15, `README.md`, `scripts/README.md`, `docs/grok.md`, and `docs/web-shell.md` say interactive `agy` and `agy acp`, and interactive `grok` and `grok agent`, inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` because OpenCode 2.4.5 rejects `--agent`.

The Gemini extension symlink is `~/.gemini/extensions/cognitive-lead-gemini` → `harnesses/cognitive-lead-gemini`. `~/.bash_aliases` sources the repo `scripts/shell-aliases.sh`. The same script is also at `~/.config/opencode/scripts/shell-aliases.sh`.

A later drift audit, using the global-install workflow and the `harnesses/` paths, found no file drift. `~/.grok/config.toml`, `~/.cursor/cli-config.json`, `~/.gemini/settings.json`, and `~/.config/opencode/opencode.json` were not overwritten. No daemon was restarted for that audit because nothing was copied.

The full suite is not green. Two tests in `tests/test_439_meta_contract.py` still fail. They are recorded above and are outside the harness path change. The Definition of Done line for a fully green suite stays open.

The repo is the source of the workflow. Each CLI loads its agent from a global home, not from a folder inside this project. The Antigravity build output is now `harnesses/cognitive-lead-agy/`, matching `cognitive-lead-<harness>`. The plugin manifest name stays `cognitive-lead`, so `mcp(cognitive-lead_*)` grants do not change. `agy plugin install` still lands in `~/.gemini/config/plugins/cognitive-lead/`. Agents and skills are generated by `scripts/build_antigravity_plugin.py` from `agents/*.md` and `skill-templates/`. `--check` reported 225 generated files in sync. Empty `.agents/` and `.cursor/` directories were removed. The duplicate `.agents/skills/sop-maintenance/` copy was removed. The remaining copy is `.opencode/skills/sop-maintenance/`. `~/.gemini/skills`, `~/.gemini/agents`, and `~/.gemini/policies` stay absent because the Gemini extension is the only carrier. The rule is in `docs/conventions.md` and ADR-023. The final global sync installed `harnesses/cognitive-lead-agy` into `~/.gemini/config/plugins/cognitive-lead`, refreshed OpenCode, Cursor, and Grok homes from `harnesses/`, kept the Gemini extension link, and restarted the MCP and ACP units. All of those units reported `active`. Protected files were not overwritten: `~/.grok/config.toml`, `~/.cursor/cli-config.json`, `~/.gemini/settings.json`, and `~/.config/opencode/opencode.json`.

**Amendment (A1–A5 + multi-harness skill portability & global sync):** Fixed the 2 pre-existing `tests/test_439_meta_contract.py` failures in `mcp-context-server/graph.py` by extracting `_extract_js_registration_symbol` and running it in `_extract_graph_symbols_ast` for `javascript`/`typescript`/`tsx` (ADR-022 in `mcp-context-server/DECISIONS.md`), bringing the full suite to 1148 passed / 0 failed. Applied A1–A4 across `agents/cognitive-executor.md`, `agents/cognitive-discovery.md`, `prompts/fragments/{08-agentic_reasoning,13-constraints}.md`, and `prompts/fragments/personas/{software-architect,ui-ux-designer,qa-engineer,code-reviewer}.md`, plus multi-harness portability updates to `skill-templates/code-search/SKILL.md` and `skill-templates/governance/{SKILL.md,templates/audit.md}`. Ran live web research (via `search_web` after `blowsh` container calls hit `deadline.hit`) covering Anthropic/Claude Code context engineering & evaluator-optimizer isolation, OpenAI Codex CLI (`codex-rs/core/prompt.md`, `AGENTS.md` 32 KiB hierarchy), and agile 7-seat practices; folded **INVEST** + Finish-to-Start decomposition (`senior-programmer.md`), Finish-to-Start dependency tracking (`project-planner.md`), ~60% Must-Have capacity buffer (`sprint-strategist.md`), anti-invented-nit evaluator guard (`code-reviewer.md`), and `AGENTS.md` size-budget guidance (`governance/templates/audit.md`). Bumped `<system_version>` to `9.102.0` (`prompts/fragments/01-system_version.md`), updated `tests/test_prompt_sync.py` version assertions, and regenerated `system-prompt.md`, `system-prompt.manual.md`, all 8 stage prompts, and all 8 harness bundles (`225` generated files via `scripts/build_antigravity_plugin.py`, single-source with zero manual copy-paste). Documented single-source generation and drift checks in `README.md` and `LLM.txt`, and synced all global homes (`~/.gemini/config/plugins/cognitive-lead`, `~/.config/opencode/`, `~/.cursor/`, `~/.grok/`, and Gemini extension symlink) with `diff -rq` confirming zero drift. Post-final-edit targeted suite (`rtk test` across 8 prompt/adapter/graph test files): `171 passed in 8.11s`, exit code `0`.

**QA hotfix (2026-12-15):** Added TDD failing tests first (`test_439_ast_ignores_commented_js_registrations` in `tests/test_439_meta_contract.py` and 4 `grok agent` / `agy acp` probes in `tests/test_grok_gemini_adapters.py`; confirmed 2 failed in RED), then fixed `mcp-context-server/graph.py` (`_extract_graph_symbols_ast` skips `//` and `/* ... */` comments before `_extract_js_registration_symbol`) and `scripts/shell-aliases.sh` (`grok()` scans past global flags to detect `agent` without injecting `--always-approve`). Aligned `AGENTS.md`, `docs/conventions.md`, `LLM.txt`, `harnesses/cognitive-lead-gemini/README.md`, `scripts/build_antigravity_plugin.py`, `scripts/README.md`, and `skill-templates/README.md` with ADR-023 (`harnesses/` + Gemini extension-only layout, Cursor/Grok `cognitive-executor.md` global copy). Verified `build_antigravity_plugin.py --check`, `assemble_system_prompt.py --check`, `agy plugin validate --strict harnesses/cognitive-lead-agy`, `check_docs_sync.py`, zero `plugin.json` under `.agents/plugins/`, and global home sync (`diff -rq` clean, `~/.gemini/{skills,agents,policies/zac.toml}` absent).

Brainstorming Selection Reference: `Option O1` (`T1`, `T2`; `O2` rejected for `test_prompt_sync.py` regression risk; `O3` rejected to fix live executor/skill gaps).

**Reopened Task 475 amendment (2026-12-15):** Added TDD test `test_task_475_amendment_role_agent_skill_contracts` in `tests/test_prompt_sync.py` (confirmed RED, 1 failed). Upgraded all 7 persona fragments (`software-architect.md`, `ui-ux-designer.md`, `senior-programmer.md`, `project-planner.md`, `sprint-strategist.md`, `qa-engineer.md`, `code-reviewer.md`), `agents/cognitive-executor.md`, `agents/cognitive-discovery.md`, and 4 workflow skills (`prompt-refactor`, `testing-verification`, `code-search`, `kanban-lifecycle`). Reconciled the stale module docstring in `scripts/prompt-build/assemble_system_prompt.py` with `prompts/stage-manifest.json` and `_stage_persona_filenames` (each stage prompt carries only its declared stage seat(s) plus the full 7-seat catalog). Regenerated `system-prompt.md`, `system-prompt.manual.md`, 8 stage prompts, and all 8 harness bundles (`225` files), and synced global homes (`ZERO_DRIFT`, systemd service reloads left owner-gated for the Manager).

**Closure (2026-12-15):** Manager authorized `"Approved for closure"`; status set to `closed` and task moved to `tasks/completed/475-hands-autonomy-and-plugin-isolation.md`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `02e438079994862e29f908b28a619312c62e3625`
<!-- END_GIT_DIFF -->
