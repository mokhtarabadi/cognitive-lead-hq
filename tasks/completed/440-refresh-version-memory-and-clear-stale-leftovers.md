# Task 440: Refresh version memory and clear stale install leftovers

**File:** `tasks/completed/440-refresh-version-memory-and-clear-stale-leftovers.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-11-29T20:32:42Z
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

**Review gate.** The Code Reviewer turn returned `technical_verdict=APPROVED` with `status=PO_REVIEW_PENDING`, reviewing the diff-scoped Context-Map (four files). Findings were non-blocking: F1 the shard lost its trailing newline, F2 a blank line inside the `### Changed` list, F3 a question about whether the qa lane keeps `Status: in-progress`. F1 and F2 are cosmetic and will be folded into the next touch of those files; F3 is answered by the closure sequence, which rewrites the status to `closed` before the commit.

**Manager decision.** The PO relay question was answered with the exact literal `Approved for closure`, so the closure path applies: move this file to `tasks/completed/`, set `Status: closed`, update the `**File:**` header, then commit through `custom_context_commit_and_clean_task`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `c874fb355c6e3481cb02c0113503f0ebaade9df6`
<!-- END_GIT_DIFF -->
