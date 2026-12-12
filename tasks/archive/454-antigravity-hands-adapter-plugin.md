# Task 454: Antigravity Hands adapter plugin

**File:** `tasks/completed/454-antigravity-hands-adapter-plugin.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-08T21:07:12Z
**Submitted:** 2026-12-08T20:42:09Z

## Source Context

## Goal

Let Antigravity (`agy` CLI, App, IDE) run as a Hands for the Cognitive Lead HQ platform through a purely additive, installable Antigravity plugin, without changing any file OpenCode loads today (`opencode.json`, `agents/*.md`, `.opencode/*`, global OpenCode config).

## Manager's Notes

- Original request (Persian), translated: add Antigravity as a Hands; read the latest Antigravity docs; do not touch the working OpenCode setup; long term the project should install and work in OpenCode, Antigravity, Grok Build and Cursor, but Antigravity is the only new target for now.
- The three OpenCode plugins (Smart Compact, Goal plugin, todolist) must be replaced by Antigravity-native features where those exist, and nothing OpenCode-side may be removed.
- Unofficial OAuth bridge plugins (`opencode-antigravity-auth` and proxies) are out of scope: they conflict with the Antigravity terms of service (clause on third-party use of OAuth tokens).

## Local TODOs

- [x] Read AGENTS.md, architecture, executor agent, OpenCode config, plugin policy memory
- [x] Read latest Antigravity docs: MCP, plugins, build-plugins, hooks, rules, subagents
- [x] Add plugin `.agents/plugins/cognitive-lead/` (manifest, MCP config, hooks, agents, rule, README)
- [x] Add `docs/antigravity.md`, update `docs/README.md`, `docs/DECISIONS.md`, `CHANGELOG.md`
- [x] Validate with `agy plugin validate --strict` and run the hook guard against sample payloads
- [x] Confirm no OpenCode-facing file changed (`git status`)

## Acceptance Criteria

- [x] `agy plugin validate --strict .agents/plugins/cognitive-lead` passes
- [x] The plugin bundles MCP definitions for ports 8101, 8102, 8103, 8105, 8106, 8107, 8108 with no secrets
- [x] A PreToolUse hook denies `git add`, `git commit`, `git checkout`, `git push` and allows `git mv`
- [x] The Antigravity rule maps Smart Compact, Goal plugin and todolist to native `/compact`, `/goal` and `update_steps`
- [x] No OpenCode-facing file is modified

## Verification Evidence

- **Test command:** rtk test agy plugin validate --strict .agents/plugins/cognitive-lead
- **Expected result:** validation succeeds with no errors
- **Actual result:** `rtk test uv run --with pytest pytest tests/test_antigravity_zac_guard.py -q` -> `14 passed in 0.07s` (RED first: 3 failed before fix, GREEN: 14 passed after fix). `python3 scripts/build_antigravity_plugin.py --check` -> `in sync (50 generated files)`. `agy plugin validate --strict .agents/plugins/cognitive-lead` -> `Validation passed` (25 skills, 2 agents, 1 rule, 7 MCP servers, 1 hook). `agy plugin install .agents/plugins/cognitive-lead` -> installed globally to `~/.gemini/config/plugins/cognitive-lead`. Global hook path check from `~/.gemini/config/plugins/cognitive-lead` (`python3 ./scripts/zac_guard.py`): `/usr/bin/git add .` -> `deny`, `git mv a b` -> `allow`. `python3 scripts/check_docs_sync.py` -> `docs-sync: OK`. Live restarted `agy --agent cognitive-executor` checks (without `--dangerously-skip-permissions`): `cognitive-lead_memory`, `cognitive-lead_context`, `cognitive-lead_lint`, `cognitive-lead_planner`, and `cognitive-discovery` subagent all succeeded; live `git add -n .` was blocked by `zac-guard`. Zero OpenCode-facing files modified in `git diff --name-only HEAD`.
- **Exit code:** 0

> Verification runner rule: `agy plugin validate --strict .agents/plugins/cognitive-lead` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Antigravity discovers the plugin in this repo only; hook paths or tool names could be wrong and hang a session. The Antigravity `tools` allowlist is documented to hang on misspelled names.
- **Rollback plan:** Delete `.agents/plugins/cognitive-lead/` and `docs/antigravity.md`, revert the docs index, ADR and CHANGELOG lines. OpenCode is unaffected.

---

## Execution Log & Reasoning

- Added `.agents/plugins/cognitive-lead/` (`plugin.json`, `mcp_config.json`, `hooks.json`, `scripts/zac_guard.py`, `rules/antigravity-hands.md`, `README.md`, plus generated `agents/{cognitive-executor,cognitive-discovery}.md` and 25 `skills/*/`).
- Added `scripts/build_antigravity_plugin.py` to generate the plugin's agents (verbatim OpenCode bodies + Antigravity frontmatter + platform banner) and skills (auto-splitting >23 KB `SKILL.md` files into `references/continued-*.md` to fit Antigravity's 24 KB body limit) without touching any OpenCode source.
- Configured default non-critical permissions in `~/.gemini/antigravity-cli/settings.json` (`allow` for non-destructive `cognitive-lead_*` MCP tools and `/tmp`, `ask` for `delete_memory` and `rm -rf`, `deny` for `git add/checkout/commit/push`) so Antigravity does not require `--dangerously-skip-permissions`.
- Updated `docs/antigravity.md`, `docs/README.md`, `docs/DECISIONS.md` (ADR-014), `scripts/README.md`, `README.md`, `LLM.txt` (§1 refresh chain, §7.11 Antigravity Global Install, §10 Verification Checklist), `CHANGELOG.md`, and memory shards (`workflows/global-install-upgrade`, `tooling/antigravity-cli-account-blocked`).
- Verified end-to-end: `build_antigravity_plugin.py --check`, `agy plugin validate --strict`, global `agy plugin install`, `check_docs_sync.py`, Prettier formatting, live MCP calls, live `zac-guard` hook denial, live `cognitive-discovery` subagent delegation, and headless execution without `--dangerously-skip-permissions`. Zero OpenCode-facing files were modified.
- QA hotfix applied: replaced `zac_guard.py` regex with path-aware binary matching plus `shlex` value-flag tokenizing (fixing absolute path, `--flag=val`, and non-string `CommandLine` bypass/crash), guarded `split_skill` against empty skill bodies, added 14 regression tests in `tests/test_antigravity_zac_guard.py` (RED 3 failed -> GREEN 14 passed), reinstalled globally, and proved `./scripts/zac_guard.py` resolves and runs from `~/.gemini/config/plugins/cognitive-lead`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `595ea28f3eb10f839dc865dfa8e1d9e7174fa234`
<!-- END_GIT_DIFF -->
