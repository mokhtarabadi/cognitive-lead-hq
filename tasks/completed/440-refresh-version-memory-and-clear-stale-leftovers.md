# Task 440: Refresh version memory and clear stale install leftovers

**File:** `tasks/qa/440-refresh-version-memory-and-clear-stale-leftovers.md`
**Source:** manager
**Type:** improvement
**Status:** in-progress
**Submitted:** 2026-11-29T20:30:41Z
**Started:** 2026-11-29T20:28:03Z

## Goal

Bring the stored OpenCode / OpenChamber version memory in line with the machine, and remove the stale machine-local leftovers found during the global-install sync audit: eight unread root stage-prompt copies and three Windows-path pytest artifacts inside the Telegram MCP clone.

## Manager's Notes

- Manager directive: "fix them", covering the three leftovers reported after the global-install sync.
- Scope is the memory shard plus machine-local clutter. No MCP server code, no skill, no prompt fragment, and no system prompt changes.
- The Telegram transcript cache `~/.config/opencode/mcp-telegram-server/data/transcripts/transcripts.db` is live runtime state (`DEFAULT_CACHE_DIR = "data/transcripts"` in `telegram_mcp/transcription.py`), not junk, so it stays.
- Task file is required because the repository owns `.opencode/memory/`: tracked shards are repo content, and the no-task exemption covers machine-only syncs only.

## Local TODOs

- [x] Verify the live OpenCode, OpenChamber, plugin and `cli.json` state that the shard describes
- [x] Rewrite `opencode_config/opencode_openchamber_versions_2026_11_02` with the verified values and a supersession note
- [x] Delete the eight stale `system-prompt.<stage>.md` copies at the `~/.config/opencode/` root
- [x] Delete the three Windows-path pytest artifacts in the Telegram MCP clone, keeping the transcript cache
- [x] Re-verify the memory index row and the deletion results
- [x] Run the repo suite and record fresh evidence
- [x] Update `CHANGELOG.md` via Parse-Then-Append

## Acceptance Criteria

- [x] `opencode_config/opencode_openchamber_versions_2026_11_02` states OpenCode v2.4.2, OpenChamber 2.8.1 under nvm node v26.13.1, and the V2 `plugins` array shape
- [x] The memory index row carries the updated summary and the shard's supersession line
- [x] `~/.config/opencode/` root holds `system-prompt.md` only, with no `system-prompt.<stage>.md` copies
- [x] The Telegram MCP clone holds no `*pytest-of-mohammad*` artifacts, and `data/transcripts/transcripts.db` still exists
- [x] The Telegram service is still active with `NRestarts=0` after the deletions
- [x] The repo suite passes and the result is recorded in the Verification Evidence

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with mcp==1.30.0 --with pathspec --with pyyaml pytest tests/ -q
- **Expected result:** whole suite passes, exit code 0
- **Actual result:** 962 passed, 23 warnings in 78.64s
- **Exit code:** 0

> Verification runner rule: the first run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** a wrong deletion at the config root could drop the fallback system prompt, or a stale memory could keep misleading later sessions.
- **Rollback plan:** `system-prompt.md` and every stage artifact stay untouched; the memory shard's prior revision is quoted in its supersession line and recoverable from git history; the Telegram artifacts are disposable pytest output.

---

## Execution Log & Reasoning

**Context.** The task follows the global-install sync audit. That audit found the repo and the machine-global install identical across servers, `mcp-common`, `zen-bridge`, 25 skills, 2 agents, the shell strategy, `system-prompt.md` and all eight stage artifacts, with 7 remote MCP entries resolved, all six singletons active and the repo suite green. Only three leftovers remained, and the Manager ordered them fixed.

**1. Version memory refresh.** Before rewriting, the live state was verified rather than inherited: `opencode --version` and `~/.opencode/bin/opencode --version` both report v2.4.2; `openchamber --version` reports 2.8.1 from `~/.nvm/versions/node/v26.13.1/bin/openchamber`; `cli.json` carries `$schema` https://opencode.ai/v2/cli.json with `plugins: ["opencode-todolist"]`; and the global `opencode.json` keeps the three plugins under the V2 **`plugins`** array. The prior shard claimed OpenCode 2.3.2, OpenChamber 2.7.3, a mise-node install, and a `plugin` key — all four statements were stale. The rewrite went through `store_memory` with `overwrite=true` so the index regenerated atomically, and it carries an explicit supersession line naming the prior revision. Two additions prevent a repeat: the install-path rule now names the nvm location, and the shard states that stage artifacts live only under `build/stage-prompts/` with the config root holding `system-prompt.md` alone.

**2. Root stage-prompt leftovers.** The bridge resolves stage artifacts from `_DEFAULT_STAGE_ARTIFACT_DIR = "build/stage-prompts"` (`mcp-brain-bridge/server.py:1447-1450`) and falls back to `system-prompt.md` (`:1707-1708`, `:1746`); nothing reads `system-prompt.<stage>.md` at the config root. Eight such copies existed there (`plan`, `qa`, `review`, `closure`, `brainstorm`, `sprint`, `planner`, `implement`), all stale duplicates of the `build/stage-prompts/` artifacts. They were deleted; the root now holds `system-prompt.md` only, and all eight installed stage artifacts under `build/stage-prompts/` were left byte-identical to the repo.

**3. Telegram clone artifacts.** Three files named literally like `\tmp\pytest-of-mohammad\pytest-N\...\feed.jsonl` were pytest output from a Windows-path run, untracked and unreferenced. They were deleted by name pattern. The sibling `data/` directory was deliberately kept: `telegram_mcp/transcription.py` sets `DEFAULT_CACHE_DIR = "data/transcripts"`, the unit's `WorkingDirectory` is the clone, and `TELEGRAM_TRANSCRIPT_CACHE_DIR` is unset, so `data/transcripts/transcripts.db` is the live transcript cache — runtime state, not clutter. `mcp-telegram.service` stayed `active` with `NRestarts=0` through the deletions.

**Assumption A1.** The task file count correction (nine → eight prompt copies, four → three artifacts) is a factual fix to my own earlier report wording, not a scope change; `system-prompt.md` and `data/` were never part of the intended deletions. Logged rather than left silently wrong.

**Verification.** `rtk test uv run --with pytest --with mcp==1.30.0 --with pathspec --with pyyaml pytest tests/ -q` exited 0 with 962 passed. The suite also covers the stage-prompt and memory-index contracts, so the shard rewrite and the root cleanup cannot silently break the install assumptions they encode.

**ZAC.** No `git add`, `git commit`, `git checkout` or `git push` ran. The only git operations were read-only (`status`, `diff`, `log`, `ls-files`) plus the Planner's `claim_next` move of this task into `tasks/in-progress/`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.opencode/memory/index.md b/.opencode/memory/index.md
index 7197741..41af39e 100644
--- a/.opencode/memory/index.md
+++ b/.opencode/memory/index.md
@@ -16,7 +16,7 @@
 | opencode_config | brain-model-routing-2026-10-24 | # Brain on zen-bridge chat mount with DeepSeek V4.1 Flash (Manager order 2026-11-22) |  |
 | opencode_config | brain-model-routing-2026-11-22 | # Brain on zen-bridge chat mount with DeepSeek V4.1 Flash (Manager order 2026-11-22) |  |
 | opencode_config | global-skills-copy-excludes-docs | # Global skills copy must exclude DECISIONS.md and README.md | skills, opencode |
-| opencode_config | opencode_openchamber_versions_2026_11_02 | # OpenCode / OpenChamber versions — verified 2026-11-22 |  |
+| opencode_config | opencode_openchamber_versions_2026_11_02 | # OpenCode / OpenChamber versions — verified 2026-11-29 |  |
 | opencode_config | plugin_policy_magic_compact_2026_10_02 | # OpenCode plugin policy — Smart Compact (updated 2026-11-13) |  |
 | opencode_config | shared_http_proxy_endpoint | Use http://100.74.8.111:7890 as the shared HTTP/HTTPS egress proxy for OpenChamber, blowsh, and zen-bridge. OpenChamb... |  |
 | opencode_config | skill-sources-multiple-roots | # Skills load from ONE writable global root | skills, opencode, openchamber |
diff --git a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md b/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
index 014c1ad..0583b52 100644
--- a/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
+++ b/.opencode/memory/opencode_config/opencode_openchamber_versions_2026_11_02.md
@@ -3,15 +3,16 @@ status: active
 tags: []
 ---

-# OpenCode / OpenChamber versions — verified 2026-11-22
+# OpenCode / OpenChamber versions — verified 2026-11-29

-- OpenCode **v2.3.2** (binary at `~/.opencode/bin/opencode`; `opencode2` is a thin `exec` shim next to it). This is the ACTIVE binary — `~/.opencode/` is the OpenCode install, not a Freebuff artifact, and must be kept.
-- OpenChamber **2.7.3** (npm `@openchamber/web`, global under mise node; binary reports 2.7.3).
-- Install-source rules: OpenCode V2 installs only from `https://opencode.ai/v2/install` (never the V1 URL on a V2 machine); OpenChamber installs as the npm package `@openchamber/web` via `npm install -g @openchamber/web@<version>` (not `openchamber update`, which does not exist as a package-level upgrade path — verify with `openchamber --version` after install).
-- Global `cli.json` uses the native V2 shape (`$schema` https://opencode.ai/v2/cli.json, `plugins: ["opencode-todolist"]` for the TUI sidebar strip). Global and project `opencode.json` use V2 keys only. No V1 dual keys remain.
-- **Plugin policy (updated 2026-11-13):** three plugins are installed and approved — `github:mokhtarabadi/opencode-smart-compact` (V2-native context compaction), `github:mokhtarabadi/opencode-goal-plugin` (one long-running objective per session), and `opencode-todolist` (V1 `todowrite`/`todoread` + sidebar strip). The earlier "no OpenCode plugins" note was stale after the goal plugin and todolist were adopted.
-- Git-spec plugins do NOT refresh via `opencode plugin update` (it errors "Plugin is not configured") — the refresh path is `plugin remove` + `plugin add`, plus deleting the stale `~/.cache/opencode/npm/git-opencode-<plugin>-*/` directory so the next start re-fetches from GitHub. Both plugin repos are pushed, so a cache purge + reinstall picks up the newest commit.
-- **A binary upgrade is not an install upgrade.** The OpenCode binary, the OpenChamber package, and the global install targets (`~/.config/opencode/` servers, skills, agents, prompts, plugins) are independent copies. Upgrading only the binary leaves the harness on old code — run the full chain in `.opencode/memory/workflows/global-install-upgrade.md` and `LLM.txt` §1 "Upgrading OpenCode / OpenChamber".
+- OpenCode **v2.4.2** — binary at `~/.opencode/bin/opencode`, first on PATH, with the `opencode2` exec shim beside it. `~/.opencode/` is the OpenCode install, not a Freebuff artifact, and must be kept.
+- OpenChamber **2.8.1** — npm `@openchamber/web`, global under nvm node `v26.13.1` at `~/.nvm/versions/node/v26.13.1/bin/openchamber`; the earlier "mise node" note is stale.
+- Install-source rules: OpenCode V2 installs only from `https://opencode.ai/v2/install` (never the V1 URL on a V2 machine, or the binary downgrades); OpenChamber installs as the npm package `@openchamber/web` via `npm install -g @openchamber/web@<version>` — no `openchamber update` package-level upgrade path exists. Verify with `opencode --version` and `openchamber --version`.
+- Global `cli.json` uses the native V2 shape (`$schema` https://opencode.ai/v2/cli.json, `plugins: ["opencode-todolist"]` for the TUI sidebar strip).
+- **Plugin policy:** three plugins are approved — `github:mokhtarabadi/opencode-smart-compact`, `github:mokhtarabadi/opencode-goal-plugin`, and `opencode-todolist`. They live in the global `opencode.json` **`plugins`** array (the V2 key; `plugin` is not valid), while `cli.json` carries only `opencode-todolist`. Cached copies sit under `~/.cache/opencode/npm/`.
+- Git-spec plugins do NOT refresh via `opencode plugin update` (it errors "Plugin is not configured") — the refresh path is `plugin remove` + `plugin add`, plus deleting the stale `~/.cache/opencode/npm/git-opencode-<plugin>-*/` directory so the next start re-fetches from GitHub.
+- **A binary upgrade is not an install upgrade.** The OpenCode binary, the OpenChamber package and the global install targets (`~/.config/opencode/` servers, skills, agents, prompts, plugins) are independent copies. Run the full chain in `.opencode/memory/workflows/global-install-upgrade.md` and `LLM.txt` §1 "Upgrading OpenCode / OpenChamber".
+- Stage artifacts live only under `~/.config/opencode/build/stage-prompts/`; the config root holds `system-prompt.md` alone. Older `system-prompt.<stage>.md` copies at the root were leftovers and have been removed.
 - The Manager restarts OpenCode and OpenChamber; the Hands prepares the install and says so.

-Supersedes: opencode_config/opencode_openchamber_versions_2026_11_02 (prior revision: verified 2026-11-13, OpenCode 2.3.0 / OpenChamber 2.7.1 — stale as of 2026-11-22).
+Supersedes: opencode_config/opencode_openchamber_versions_2026_11_02 (prior revision verified 2026-11-22: OpenCode 2.3.2 / OpenChamber 2.7.3, mise node, `plugin` key wording — stale as of 2026-11-29).
\ No newline at end of file
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 084ee91..b9386b5 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Changed

+- **Task 440 — version memory refresh and stale install-leftover cleanup:** the `opencode_config/opencode_openchamber_versions_2026_11_02` shard now records the verified machine state — OpenCode v2.4.2, OpenChamber 2.8.1 under nvm node v26.13.1, the V2 `plugins` array holding smart-compact, goal-plugin and todolist, and the `cli.json` strip entry — replacing the 2026-11-22 revision. Machine-local clutter found during the global-install sync audit was removed: eight unread `system-prompt.<stage>.md` leftovers at the `~/.config/opencode/` root, keeping root `system-prompt.md` and every `build/stage-prompts/` artifact, plus three Windows-path pytest artifacts inside the Telegram MCP clone; the clone's `data/transcripts` cache is live runtime state and was kept. No server, skill, prompt or runtime behaviour change; full suite `962 passed`.
+
 - **Chore: sync global-install memory and archived headers after release with no code change:** recorded the zen-bridge install target and the zen-proxy retirement in `global-install-upgrade.md`, and applied the `Superseded-By` pointers the bundler wrote to the six archived task headers. No code, test, or runtime behaviour change; full suite `940 passed`.

 ### Fixed
```
<!-- END_GIT_DIFF -->
