# Task 531: Enforce Global Manual Mode and Full Manual/Relay Separation

**File:** `tasks/completed/531-full-manual-mode-and-relay-separation.md`
**Source:** manager
**Type:** chore
**Status:** closed
**Finished:** 2026-12-28T14:27:17Z
**Submitted:** 2026-12-28T14:13:41Z

## Goal

Enforce `manual` cognitive mode globally and across all local projects, strictly separate Manual Mode from Relay Mode so inbox pointers never override `manual`, clean stale relay artifacts, sync global harness/MCP installs, and restart `mcp-brain.service`.

## Manager's Notes

Manager requested directly (without Brain):
- Full change of cognitive mode to `manual` for all projects and globally.
- Ensure Manual Mode and Relay Mode are fully separated from each other.
- Restart services if needed, follow workflows, upgrade/sync all things, and clean up stale relay artifacts across HQ and other projects.
- Full audit and verification before reporting completion.

## Local TODOs

- [x] Audit cognitive-mode configs, systemd overrides, `.relay/inbox/` artifacts, and HQ mode-separation docs/code
- [x] Create Kanban task file in `tasks/in-progress/`
- [x] Update `agents/cognitive-executor.md` and `agents/README.md` to enforce strict Manual vs Relay separation (no inbox-pointer override of `manual`)
- [x] Regenerate multi-harness bundles (`build_antigravity_plugin.py`), verify `--check` and `agy plugin validate --strict`
- [x] Sync global harnesses, `mcp-brain-bridge` docs, and set global `~/.config/systemd/user/mcp-brain.service.d/override.conf` to `COGNITIVE_MODE=manual`
- [x] Restart `mcp-brain.service` and confirm `COGNITIVE_MODE=manual` and `MODE_LOCKED_MANUAL` live response from `brain_turn`
- [x] Switch `apex/.opencode/cognitive-mode.json` to `manual`, update `vpn-split-exit` (`.gitignore` + `AGENTS.md`) and `hesab-ketab` (`AGENTS.md` + `.opencode/cognitive-mode.json`)
- [x] Clean stale `.xml` files in `tasks/.relay/inbox/` across `cognitive-lead-hq`, `apex`, `dumble`, and `vpn-split-exit`
- [x] Update `CHANGELOG.md` and run verification tests

## Acceptance Criteria

- [x] Global `mcp-brain.service` runs with `COGNITIVE_MODE=manual` and `brain_turn` returns `MODE_LOCKED_MANUAL`.
- [x] Every project with `.opencode/cognitive-mode.json` (`cognitive-lead-hq`, `apex`, `dumble`, `vpn-split-exit`, `hesab-ketab`) is set to `"manual"`.
- [x] `agents/cognitive-executor.md` and `agents/README.md` strictly separate Manual Mode from Relay Mode (no inbox pointer silently overrides `manual`).
- [x] Stale `.relay/inbox/*.xml` files are cleaned up across all four projects, and `vpn-split-exit/.gitignore` ignores `tasks/.relay/`.
- [x] Generated harnesses match sources (`build_antigravity_plugin.py --check` exit 0, `agy plugin validate --strict` exit 0) and global installs are synced.
- [x] Relevant pytest verification passes with `rtk test ...` exit code 0.

## Verification Evidence

- **Test command:** `rtk test /home/mohammad/cognitive-lead-hq/mcp-brain-bridge/.venv/bin/python -m pytest tests/test_prompt_sync.py tests/test_brain_preflight.py tests/test_brain_relay_v2.py -q`
- **Expected result:** All prompt-sync, preflight, and relay tests pass, exit code 0.
- **Actual result:** `167 passed, 1 warning in 10.09s`; `build_antigravity_plugin.py --check` in sync (248 generated files, 8 harnesses); `agy plugin validate --strict` passed; banned-phrase grep returned zero hits; `preflight.resolve_cognitive_mode` returned `('manual', 'config:.opencode/cognitive-mode.json')` for all 5 projects; `systemctl --user show mcp-brain.service` returned `ActiveState=active`, `SubState=running`, `NRestarts=0`, `Environment=MCP_TRANSPORT=streamable-http COGNITIVE_MODE=manual`.
- **Exit code:** 0

## Definition of Done

- [x] All Acceptance Criteria checked
- [x] `CHANGELOG.md` updated (Parse-Then-Append)
- [x] `## Execution Log & Reasoning` populated with audit findings and actions
- [x] `lint_task_file` passes
- [x] `custom_context_qa_transition` run (no autonomous `git commit`)

## Risk & Rollback

- **Risk:** Low-medium (affects global `mcp-brain.service` env override and sibling repo configs). `dumble` has active unrelated changes from another task, so only its stale `.relay/inbox/*.xml` files are cleaned (zero edits to `dumble` tracked files).
- **Rollback:** Restore `Environment="COGNITIVE_MODE=relay"` in `~/.config/systemd/user/mcp-brain.service.d/override.conf`, run `systemctl --user daemon-reload && systemctl --user restart mcp-brain.service`, and revert git changes in HQ/`apex`/`vpn-split-exit`/`hesab-ketab`.

## Execution Log & Reasoning

- Audit findings:
  1. `~/.config/systemd/user/mcp-brain.service.d/override.conf` forced `Environment="COGNITIVE_MODE=relay"` globally, overriding every project's `.opencode/cognitive-mode.json`.
  2. `apex/.opencode/cognitive-mode.json` was set to `{"mode": "relay"}`. `cognitive-lead-hq`, `dumble`, and `vpn-split-exit` were already `manual`. `hesab-ketab` had no `.opencode/cognitive-mode.json`.
  3. `agents/cognitive-executor.md` (lines 64, 432, 751) and `agents/README.md` (line 23) stated that a validated `tasks/.relay/inbox/<handoff_id>.xml` pointer authorizes Relay Mode even when `.opencode/cognitive-mode.json` defaults to `manual` and `COGNITIVE_MODE` is unset.
  4. `vpn-split-exit/AGENTS.md` still mentioned "Automatic mode" and `vpn-split-exit/.gitignore` lacked `tasks/.relay/`. `hesab-ketab/AGENTS.md` assumed unconditional `brain_turn` chaining.
  5. Stale `.relay/inbox/*.xml` counts: HQ=68, `apex`=8, `dumble`=2, `vpn-split-exit`=3.
  6. Global drift: `~/.config/opencode/mcp-brain-bridge/{README.md,DECISIONS.md}` lagged behind HQ. All systemd unit files matched HQ. `build_antigravity_plugin.py --check` was in sync (248 generated files, 8 harnesses).
- Closure: Manager replied `Approved for closure` at `2026-12-28T15:26:42+01:00` (`2026-12-28T14:26:42+00:00`). Task moved to `tasks/completed/` and closed.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `1567926f76101681f7b8c3e2f6ab6e0f94030293`
<!-- END_GIT_DIFF -->
