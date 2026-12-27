---
tags: [release, prompts, changelog, zac]
---

# Release workflow for cognitive-lead-hq

Supersedes: release/stage-prompts-regenerate-every-release.

## Skills and SemVer

Before every release, load `versioning-and-release`, `project-memory`, `testing-verification`, and `kanban-lifecycle`.

- PATCH: bug fixes, docs sync, formatting, metadata-only changes.
- MINOR: new skills, new workflow capabilities, non-breaking architectural upgrades.
- MAJOR: breaking workflow changes or full system prompt protocol rewrites.

## Archive-on-Release

Every release must compact all files in `tasks/completed/` into `docs/history/milestone-<N>-summary.md` and `git mv` them to `tasks/archive/`, updating each `**File:**` header, via `kanban-lifecycle` `templates/04-archive.md`. Never cut a release while completed tasks pile up.

## CHANGELOG

- Keep a Changelog format.
- Parse-Then-Append: zero duplicate version headers and zero duplicate category headings.
- `## [Unreleased]` MUST be empty after release.
- If prompt fragments did not change, the changelog entry MUST explicitly state `system-prompt.md version unchanged`.

## Prompt and harness regeneration

Whenever prompt fragments change:

1. Bump `prompts/fragments/01-system_version.md`.
2. Run `python3 scripts/prompt-build/assemble_system_prompt.py`, then `python3 scripts/prompt-build/assemble_system_prompt.py --check`.
3. Run `python3 scripts/build_antigravity_plugin.py`, `--check`, and `agy plugin validate --strict harnesses/cognitive-lead-agy`.

Only the unified `system-prompt.md` and all 8 harness bundles (`248` files) must stay in sync. `--mode manual`, `--stages`, the retired manual twin, and the eight retired stage artifacts are no longer part of the release set.

## Verification gates before QA staging

- `lint_task_file`
- `lint_markdown`
- `lint_system_prompt_sync`
- `assemble_system_prompt.py --check`
- `build_antigravity_plugin.py --check`
- `py_compile`
- `bash -n /tmp/cognitive-lead-push-release.sh`
- `scripts/check_docs_sync.py`
- full `rtk test` pytest suite

## ZAC and push script

Hands NEVER runs `git add`, `git commit`, `git tag`, `git push`, or `gh release create`.

On every release, Hands generates executable `/tmp/cognitive-lead-push-release.sh` for manual Manager execution after closure. The script uses `set -euo pipefail`, no `2>/dev/null` error masking, a clean-tree check, `gh auth status`, idempotent annotated tag + push + `gh release create --generate-notes`, and remote tag plus release URL verification.
