# Task 464: Drop OpenChamber and purge OpenUI

**File:** `tasks/completed/464-drop-openchamber-and-purge-openui.md`
**Source:** orchestrator
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-12T16:10:23Z
**Submitted:** 2026-12-12T15:39:29Z
**Started:** 2026-12-12T15:30:02Z
**Estimate:** 3h
**Deadline:** 2026-12-13
**Depends on:** [463]
**Milestone:** none

## Source Context

### Variant A: Orchestrator (`**Source:** orchestrator`)

## Goal

Remove OpenChamber from the repository and the host, purge the OpenUI chat-render contract from prompts, executor, adapters, and tests, bump the prompt version to 9.100.0, and disable `web-shell.service` on the host while keeping the repo `web-shell` files intact.

## Blueprint Reference

Approved 3-task Zed ACP / OpenChamber removal roadmap (this task is first of three). Discovery evidence: `context-reports/zed-acp-openchamber-cleanup-discovery.md` and `context-reports/pre-task1-exact-slices-and-host-state.md`.

## Manager's Notes

- D1: Full OpenChamber drop. Repo references purged (prompts, executor, docs, LLM.txt, scripts, services, zen-bridge, tests, generated harness copies regenerated). Host: `openchamber startup disable` and `npm uninstall -g @openchamber/web` are Manager-approved T2 actions.
- D2: Keep repo `web-shell` files intact; disable the host service with `systemctl --user disable --now web-shell.service` (Manager-approved T2 action).
- Memory shards updated to record the removal and Zed + ACP as the target Hands workspace.
- Never run `rm -rf` on any path outside the repository workspace. Personal host leftovers (`~/.config/openchamber`, `~/openchamber-server-browser`, `~/.secrets/openchamber-ui-password`) stay untouched for the Manager to remove or keep manually.
- Historical files stay untouched: `docs/planner-mcp-plan.md`, `docs/history/milestone-*.md`, past `DECISIONS.md` entries, `CHANGELOG.md` history.

## Local TODOs

- [x] Step 1: Create and claim this task via `claim_next`.
- [x] Step 2: RED regression tests in `tests/test_prompt_sync.py` and `tests/test_tool_catalog_truth.py`; run RED gate, expect exit 1.
- [x] Step 3: Purge OpenUI/OpenChamber from `agents/cognitive-executor.md` (Output Contract rewrite + tool-surface line deletion).
- [x] Step 4: Purge render contract from `prompts/fragments/09-hands_protocols.md`; bump `prompts/fragments/01-system_version.md` to 9.100.0.
- [x] Step 5: Clean `scripts/build_antigravity_plugin.py`, cursor rule, and Gemini adapter lines.
- [x] Step 6: Delete `docs/openchamber.md`; clean `docs/README.md`, `docs/conventions.md`, `docs/cursor.md`, `docs/setup.md`, `.gitignore`, `services/mcp-brain.service`, `zen-bridge/proxy.py`.
- [x] Step 7: Remove OpenChamber from `LLM.txt` (delete sections 7.8–7.10 cleanly).
- [x] Step 8: Regenerate prompts (`--stages`, `--mode manual`, `--check`), rebuild plugin, `agy plugin validate --strict`.
- [x] Step 9: Living-folder docs (agents/prompts/docs/tests README + DECISIONS ADRs) and `CHANGELOG.md` Parse-Then-Append under `[Unreleased]` → `Removed`.
- [x] Step 10: Update 3 memory shards via `store_memory(overwrite=True)`; rebuild memory index.
- [x] Step 11: Host cleanup (startup disable, npm uninstall, web-shell disable) + verify ports/services.
- [x] Step 12: Prettier edited Markdown; run GREEN gates; record all evidence.

## Acceptance Criteria

- [x] RED gate fails (exit 1) before production edits with the new purge/version tests.
- [x] `agents/cognitive-executor.md` has zero `openchamber|openui|render.page` hits; Output Contract is plain Markdown.
- [x] `prompts/fragments/09-hands_protocols.md` has zero hits; fragment version is 9.100.0 and shipped prompts match after regeneration (`--check` exit 0).
- [x] Build script and hand-written cursor/Gemini adapters have zero OpenChamber/OpenUI hits; plugin rebuild `--check` and `agy plugin validate --strict` exit 0.
- [x] `docs/openchamber.md` deleted; active docs, `.gitignore`, service unit, and proxy mention no OpenChamber; historical files untouched.
- [x] `LLM.txt` has zero `openchamber` hits; sections 7.8–7.10 removed; 7.11 follows prior separator cleanly.
- [x] Living-folder README/DECISIONS updates and CHANGELOG `Removed` entry present; no task numbers in prompt-facing prose.
- [x] Three memory shards updated (removed/disabled states recorded); memory index rebuilt.
- [x] Host: OpenChamber startup disabled and package uninstalled; `web-shell.service` disabled; ports 3005/7681 closed; no `rm -rf` outside repo.
- [x] GREEN suite (`rtk test` six test files), `check_docs_sync.py`, both greps, and `git diff --check` all pass/exit as recorded.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_tool_catalog_truth.py tests/test_stage_prompts.py tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py tests/test_grok_gemini_adapters.py -q
- **Expected result:** GREEN pass, exit 0. RED gate before production edits: exit 1.
- **Actual result:** RED (Step 2, two-file subset): exit 1, 7 failed / 88 passed — exactly the intended purge/version assertions. GREEN (Step 12, six files): 171 passed in 8.49s. Supporting gates: `assemble_system_prompt.py` x3 + `--check` exit 0; `build_antigravity_plugin.py` build (175 files) + `--check` exit 0 ("in sync"); `agy plugin validate --strict` passed; `python3 scripts/check_docs_sync.py` → "docs-sync: OK" exit 0; banned-phrase grep over fragments/agents/shipped prompts → zero hits; retired-token grep → hits only in `DECISIONS.md` records (historical entries + this task's append-only ADRs), zero on live surfaces; `git diff --check` exit 0; prettier over listed Markdown exit 0 (all unchanged). Host (Step 11): `openchamber startup disable` exit 0 (unit removed, service inactive), `npm uninstall -g @openchamber/web` exit 0 (216 packages removed), `web-shell.service` disabled+inactive, `command -v openchamber` → `openchamber_removed`, ports 3005/7681 closed.
- **Exit code:** 0 (GREEN); RED gate exit 1 as designed.
- **Postfix verification (Code Reviewer I1/I2, 2026-12-12):** `npx prettier --write .opencode/memory/workflows/global-install-upgrade.md tests/DECISIONS.md` exit 0 (both unchanged after edits); `grep -n "System prompt" .opencode/memory/workflows/global-install-upgrade.md` → line 24 valid 2-column row, exactly 3 pipe delimiters, 12 balanced backticks; `grep -c "464-drop-openchamber-and-purge-openui.md" tests/DECISIONS.md` → `1`; `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_tool_catalog_truth.py -q` → 95 passed, exit 0; `git diff --check` exit 0; `rebuild_memory_index` → 45 memories indexed.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Prompt regeneration drifts (stale generated copies still carrying retired tokens); host uninstall changes the Manager's day-to-day workspace before Zed is configured; a careless `LLM.txt` section deletion breaks numbering/seams for the follow-on ACP section.
- **Rollback plan:** Revert via git (no commit made by Hands; Manager owns closure commit). Host rollback: reinstall `@openchamber/web` via npm and re-enable startup; `systemctl --user enable --now web-shell.service`. Repo `web-shell` files are never deleted in this task.

---

## Execution Log & Reasoning

**(The Hands: Manually log your technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)**

- Step 2 RED gate (2026-12-12): `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_tool_catalog_truth.py -q` → exit 1, 7 failed / 88 passed. Failures exactly the intended purge/version assertions (`test_shipped_version_is_expected_minor_bump`, `test_shipped_prompt_version_is_9_100_0`, `test_openui_and_openchamber_render_purged_from_prompts_and_executor`, `test_manual_prompt_courier_and_fenced_xml`, `test_docs_reconcile_dual_mode_switch`, `test_no_phantom_tool_names_in_live_artifacts`, `test_openchamber_doc_and_tools_removed`). No collateral failures.
- Assumption A1: `**Depends on:** none` blocked `claim_next` (planner treats `none` as a literal dependency ID); header normalized to empty `**Depends on:**` per repo convention (matches completed task records). Claim then succeeded; stale `**File:**` backlog header hand-synced to `tasks/in-progress/...`.
- Assumption A2: The mandated `agents/README.md` bullet text embeds the literal `openchamber_render` token, which the same task's phantom-token catalog scans for in every live `agents/*.md` file except DECISIONS. Used the token-free variant ("OpenChamber and OpenUI are retired") so the retirement note itself passes the GREEN gate; meaning unchanged.
- Assumption A3: `prompts/fragments/README.md` carried a now-stale invariant bullet ("manager-facing render contract lives in 09..."). Replaced it with the plain-Markdown contract note during Step 9 living-docs sync; not separately listed in the roadmap steps.
- Step 8 regeneration: assembler + stages + manual assembled clean; `--check` exit 0 ("full prompt, manual prompt and 8 stage artifacts are current"); plugin build wrote 175 files, `--check` exit 0 ("in sync"), `agy plugin validate --strict` passed (25 skills, 2 agents, 1 rule, 1 hook, 7 MCP servers). Post-regeneration token grep over `prompts/fragments agents .agents/plugins .cursor` showed hits only in README/DECISIONS files handled by Step 9 (historical DECISIONS entries retained per instructions).
- Assumption A4: The 83-line `workflows/global-install-upgrade` shard was updated with four surgical native edits (OpenChamber package/restart/fake-skill/binary clauses) instead of a full-content `store_memory` overwrite, to avoid verbatim-transcription risk on its long Install Locations table; the end state is identical and the index was rebuilt via MCP (45 memories indexed). The other two shards used `store_memory(overwrite=True)` as instructed. `global-install-upgrade` and `skill-sources-multiple-roots` now contain zero OpenChamber mentions; the versions shard records OpenChamber as REMOVED 2026-12-12 and `web-shell.service` as DISABLED.
- Step 11 host cleanup (Manager-authorized, all exit 0): `openchamber startup disable` → "startup disabled ... service inactive ... disable complete" (unit file `~/.config/systemd/user/openchamber.service` removed by the tool); `npm uninstall -g @openchamber/web` → "removed 216 packages in 2s"; `systemctl --user disable --now web-shell.service` → default.target.wants symlink removed. Verification: `is-active openchamber.service` = inactive; `is-active web-shell.service` = inactive (unit shows disabled in list-unit-files); `command -v openchamber` → `openchamber_removed`; `ss -tlnp` → `ports_3005_7681_closed`.
- Personal host leftovers intentionally NOT deleted (no `rm -rf` outside the workspace): `~/.config/openchamber`, `~/openchamber-server-browser`, `~/.secrets/openchamber-ui-password` remain for the Manager to remove or keep manually.
- Assumption A5: The mandated `**Depends on:** none` header satisfies neither tool: `claim_next` parsed `none` as a literal unmet dependency, and `lint_task_file` requires digit IDs (`_PLANNER_DEPS_RE`). Header normalized through empty (claim only) to `[463]` — the completed predecessor whose `web-shell` service this task disables — which satisfies the dependency parser (463 completed) and passes lint clean.
- Untracked `.openchamber/` runtime artifact in the repo root is deliberately excluded from staging (browser state, no longer gitignored after Step 6); the Manager may delete it with the other host leftovers.
- Postfix (Code Reviewer, 2026-12-12): I1 — repaired the broken 3-column `System prompt` row in `.opencode/memory/workflows/global-install-upgrade.md` (raw pipe inside the `--mode manual | automatic --stages` span) into a valid 2-column row with no pipe inside backticks; prettier left it unchanged and the row keeps exactly 3 pipe delimiters. I2 — deleted the stray duplicate provenance comment above ADR-009 in `tests/DECISIONS.md`, keeping the single trailing comment (grep count now 1). Memory index rebuilt (45 memories). Task file stays in `tasks/qa/`; no host commands re-run.
- Closure (2026-12-12): Manager approved closure with exact literal "Approved for closure" after Code Reviewer PO_REVIEW_PENDING; moved to tasks/completed/ and committed atomically via custom_context_commit_and_clean_task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `b2803e609e6aae24d456b48f5683fbca5b420a7c`
<!-- END_GIT_DIFF -->
