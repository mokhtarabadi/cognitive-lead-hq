# Task 470: Shell allow parity for Antigravity and Grok

**File:** `tasks/completed/470-shell-allow-parity-agy-grok.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-12T20:48:53Z
**Submitted:** 2026-12-12T20:27:09Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Stop ordinary shell prompts on Antigravity the same way Grok allows every bash command, and keep that contract in the checked-in templates plus the live global configs.

## Manager's Notes

The Manager asked to apply the Antigravity shell allow the same way as the Grok bash allow, then sync the change globally through a new task. Git add, checkout, commit, and push stay denied. `rm -rf` stays an ask on Antigravity. Do not replace the rest of the live settings files.

## Local TODOs

- [x] Add `command(*)` to the Antigravity settings template and the live CLI settings file
- [x] Add the Grok bash `*` allow to the checked-in template so it matches the live config
- [x] Update the harness docs and the regression tests
- [x] Verify the templates and the live files

## Acceptance Criteria

- [x] Antigravity allow list contains `command(*)` in the template and in `~/.gemini/antigravity-cli/settings.json`
- [x] Antigravity still denies `command(git add)`, `command(git checkout)`, `command(git commit)`, and `command(git push)`, and still asks for `command(rm -rf)`
- [x] Grok template and live `~/.grok/config.toml` allow `bash` pattern `*` and still deny the four Git write patterns
- [x] `docs/antigravity.md` and `docs/grok.md` describe the catch-all shell allow

## Verification Evidence

- **Test command:** rtk test uv run --with pytest pytest tests/test_antigravity_zac_guard.py::test_antigravity_autonomy_template_and_telegram_timeout tests/test_grok_gemini_adapters.py::test_grok_and_gemini_autonomy_templates_and_timeouts -q
- **Expected result:** both tests pass, and the live Antigravity and Grok configs contain the new allow rules without dropping the Git denies
- **Actual result:** Red run after the new asserts and before the rule text: `2 failed in 0.18s`, exit code 1. Green run after the regex and variant rules: `2 passed in 0.06s`, exit code 0. `python3 -m json.tool` on the Antigravity template and the live settings file exited 0. Live Antigravity settings keep `agentMode: auto`, 8 trusted workspaces, `command(*)` in allow, the four Git prefix denies, the git regex deny, `command(rm -rf)`, `command(rm)`, and the `rm` regex in ask. Live Grok config keeps the MCP servers, the bash `*` allow, the four `git …*` denies, the four `*git *…*` denies, and the `*rm *` ask. `systemctl --user is-active acp-agy.service` printed `active` after restart. `acp-grok` was not restarted.
- **Exit code:** 0

> Verification runner rule: `uv run --with pytest pytest tests/test_antigravity_zac_guard.py::test_antigravity_autonomy_template_and_telegram_timeout tests/test_grok_gemini_adapters.py::test_grok_and_gemini_autonomy_templates_and_timeouts -q` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** `command(*)` auto-approves shell commands that Auto mode would still have asked about. A deny or ask rule still wins, so the four Git writes stay blocked and `rm -rf` still asks. Commands the shell cannot analyze may still prompt.
- **Rollback plan:** Remove `command(*)` from the Antigravity allow lists and remove the bash `*` allow from the Grok template and live config. Restart `acp-agy` so the previous settings load again.

---

## Execution Log & Reasoning

Official Antigravity precedence is deny, then ask, then allow. `command(*)` therefore grants every shell command that is not already denied or asked. The four Git write commands stay denied, and `command(rm -rf)` stays an ask. The same shape on Grok is a bash `*` allow under the existing Git deny rules.

The live Antigravity file is outside the repo. Only `command(*)` was inserted into its allow list. Model, trusted workspaces, and the rest of the permissions stayed. The Grok live config already had the bash `*` allow from the previous session. The checked-in template now has the same rule, so a later merge does not drop it. The whole Grok config was not copied over the live file, because that file also holds the seven MCP servers.

`acp-agy` must be restarted before the running child reads the new allow list. `acp-grok` was left running because this session is that process. The new Grok rule is already in the live config and applies to the next session.

Changed files: Antigravity settings template, Grok config template, both harness docs, ADR-021, the two regression tests, and the changelog. The live Antigravity settings file is not in git.

Autopilot locked by Manager order until `PO_REVIEW_PENDING`. Mode file is `automatic`. The Hands chains QA and then Code Reviewer. Closure stays with the Manager.

QA returned `QA_REJECTED` and a hotfix that rewrites ask and deny rules to `command(rm -rf*)` and `command(git add*)`. That shape is not in the Antigravity command grammar. The fetched permissions page says `command` matches a prefix word by word, and the documented forms are `command(prefix)`, `command(regex:pattern)`, and `command(*)`. The page's own example uses `command(rm -rf)` with no star. `command(git add)` therefore already covers `git add .`, and `command(rm -rf)` already covers `rm -rf /tmp/x`. Deny still beats allow, so `command(*)` does not override those rules. The star suffix was not applied. Source: https://antigravity.google/docs/cli/permissions fetched 2026-12-12.

The second QA rejection accepted that prefix dispute and asked for documented regex rules plus Grok variant globs. Those rules are now in the Antigravity template and the live settings file, and in the Grok template and the live `~/.grok/config.toml`. The regex `.*\bgit(\s+-[^\s]+(\s+[^\s]+)?)*\s+(add|checkout|commit|push)\b.*` matches `git add .`, `git -C /tmp push`, `git -c user.email=a@b.c commit`, `env git push`, and `/usr/bin/git push`, and does not match `git status`. The `rm` regex matches `rm -fr /tmp/x`. Grok deny beats ask beats allow, so `*git *push*` and `*rm *` win over bash `*`. The live Antigravity file was edited with the native editor. Model, trusted workspaces, and MCP entries were left in place. `acp-agy` was restarted and is active. `acp-grok` was not restarted.

Stack scan: project root `/home/mohammad/cognitive-lead-hq`. No product-app marker matched this change. Matched skill: `testing-verification`. Reason: docs-only skip — permission templates, harness docs, and regression tests. The task file is already in `tasks/qa/`, so the re-stage uses `stage_and_inject_diff` and does not call `qa_transition`.

Third QA turn returned `QA_PASSED`. The Code Reviewer then returned `PO_REVIEW_PENDING`. Technical approval is recorded. No commit and no move to `tasks/completed/`. Closure waits for the Manager phrase `Approved for closure`.

Manager accept quote: `Approved for closure`.

Closure checks before the move: `test -f tasks/qa/470-shell-allow-parity-agy-grok.md` exit 0, status grep matched `open`, `QA_PASSED` and `PO_REVIEW_PENDING` matched, and `git diff --cached --name-only` listed the templates, docs, changelog, tests, and this task file. `.opencode/cognitive-mode.json` was absent from the index. Stack scan: root `/home/mohammad/cognitive-lead-hq`. Markers: permission templates and docs. Matched skill: `kanban-lifecycle`. Reason: docs-only skip for closure.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `87f578ec2344ebcea2e7565062df18168843c827`
<!-- END_GIT_DIFF -->
