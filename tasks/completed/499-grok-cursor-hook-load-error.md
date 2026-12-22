# Task 499: Grok reports a Cursor hook load error while cursor_hook_entries is off

**File:** `tasks/completed/499-grok-cursor-hook-load-error.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-22T21:31:53Z
**Submitted:** 2026-12-22T21:29:20Z
**Started:** 2026-12-22T21:25:23Z

## Goal

Stop `grok inspect` from reporting a false hook load error for `~/.cursor/hooks.json`, and document the required `[compat.cursor] hooks = false` pairing with `[features] cursor_hook_entries` off. The Cursor hook file stays installed for the Cursor CLI, and the live Grok ZAC guard stays the `PreToolUse` hook `~/.grok/hooks/zac_guard_grok.py`.

## Manager's Notes

- Issue: https://github.com/mokhtarabadi/cognitive-lead-hq/issues/39
- Grok scans `~/.cursor/hooks.json` by default (`[compat.cursor] hooks` defaults to true) and records the skipped `beforeShellExecution` entry as a load error while `[features] cursor_hook_entries` is off.
- Do NOT enable `cursor_hook_entries`. Do NOT remove `~/.cursor/hooks.json`; the Cursor CLI needs it.
- The repo template must carry `[compat.cursor] hooks = false` so a fresh install does not reproduce the banner.

## Local TODOs

- [x] Add `[compat.cursor] hooks = false` with an explanatory comment to `harnesses/cognitive-lead-grok/config.toml.template`
- [x] Pair the setting with `cursor_hook_entries` off in `docs/grok.md`, the Grok harness `README.md`, and `rules/grok-hands.md`
- [x] Record the decision in `docs/DECISIONS.md`
- [x] Extend `tests/test_grok_gemini_adapters.py` to assert the TOML value and the documented pairing
- [x] Update `CHANGELOG.md` and verify the targeted suites

## Acceptance Criteria

- [x] `harnesses/cognitive-lead-grok/config.toml.template` parses as TOML and contains `compat.cursor.hooks = false`
- [x] `docs/grok.md` states that `[compat.cursor] hooks = false` is the required pair with `[features] cursor_hook_entries` off, and that `~/.cursor/hooks.json` stays for the Cursor CLI
- [x] `harnesses/cognitive-lead-grok/README.md` and `harnesses/cognitive-lead-grok/rules/grok-hands.md` name the same pairing
- [x] `tests/test_grok_gemini_adapters.py` fails if the template setting or the documented pairing is removed
- [x] `CHANGELOG.md` has a Parse-Then-Append entry under `[Unreleased]`

## Verification Evidence

- **Test command:** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_grok_gemini_adapters.py tests/test_cursor_zac_guard.py -q`
- **Expected result:** all tests pass, exit 0
- **Actual result:** `29 passed in 1.11s`; `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)` exit 0; `python3 scripts/check_docs_sync.py` -> `docs-sync: OK` exit 0; live `grok inspect --json` -> `hookLoadErrors: null`, one `zac_guard_grok.py` hook loaded
- **Exit code:** 0

> The system `python3` has no `pytest`, so the exact command uses the repo's `mcp-brain-bridge/.venv` interpreter (pytest 9.2.0). One initial raw run failed with `No module named pytest` and is not counted as verification.

> Verification runner rule: the first verification run MUST use the `rtk test` prefix; a raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true:

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Disabling Cursor hook scanning could hide a hook the Cursor CLI relies on. The setting is scoped to the Grok binary only; `~/.cursor/hooks.json` stays untouched, and `zac_guard_grok.py` plus the `[permission]` deny rules remain the live Grok guard.
- **Rollback plan:** Remove `[compat.cursor] hooks = false` from the template and host config, restore the previous doc sentences, and regenerate the tests.

## Execution Log & Reasoning

**Changes**

- `harnesses/cognitive-lead-grok/config.toml.template`: added `[compat.cursor] hooks = false` with a comment that `~/.cursor/hooks.json` stays for the Cursor CLI and `~/.grok/hooks/zac_guard_grok.py` is the live Grok guard. `[features] cursor_hook_entries` stays off.
- `harnesses/cognitive-lead-grok/rules/grok-hands.md`, `harnesses/cognitive-lead-grok/README.md`, `docs/grok.md`: document the pairing, plus a "Cursor hook scan" row in the Grok capability table.
- `docs/DECISIONS.md`: appended ADR-028 with context, decision, consequences, and rollback.
- `tests/test_grok_gemini_adapters.py`: asserts `compat.cursor.hooks is False` in the parsed template and that the rules delta and Grok doc carry the exact pairing text.
- `CHANGELOG.md`: entry under `[Unreleased]` `### Fixed`.

**Assumptions**

- A1: Used `mcp-brain-bridge/.venv/bin/python` for pytest because the system `python3` has no pytest installed.
- A2: Did not modify the host `~/.grok/config.toml`; it already carries the same `[compat.cursor] hooks = false` workaround, so the repo fix is the template plus docs.
- A3: No stack skill matches a harness TOML/Markdown change; the verification gate is the targeted Python suites plus the plugin build check and docs-sync check.
- A4: `scripts/format-guard.sh` runs `uvx ruff format` on every `.py` edit, so `tests/test_grok_gemini_adapters.py` also carries pre-existing formatting normalization beside the two new assertions; no test logic was removed or weakened (the suite still passes at 29 tests).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `d8e7ae894dc3b7ddf0f000cac1040cf442cdc680`
<!-- END_GIT_DIFF -->
