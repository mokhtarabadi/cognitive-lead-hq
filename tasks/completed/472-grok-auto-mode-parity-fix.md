# Task 472: Grok auto-mode parity fix for all Hands

**File:** `tasks/completed/472-grok-auto-mode-parity-fix.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-13T13:14:25Z
**Submitted:** 2026-12-13T12:45:00Z
**Started:** 2026-12-13T12:44:35Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Make the Grok Hands behave like the other Hands on auto-approval in both Zed ACP and terminal TUI surfaces, and keep repo templates, live global config, and docs in sync.

## Manager's Notes

- Grok must run in auto mode like Antigravity auto-allowed and OpenCode `--auto`; all Hands must have the same behavior.
- Manager approved both-surface diagnosis, the simple fix without a pre-created task file, and then asked for this task record plus temporary automatic mode with Brain QA and review.

## Local TODOs

- [x] Diagnose launch flags, live copies, and configs for all three Hands
- [x] Probe live ACP permission behavior for bash, write, and MCP tools
- [x] Sync live grok config and fix the repo template, test, and docs
- [x] Restart the grok ACP daemon and rerun parity probes
- [x] Sync global installs and verify generated plugin state
- [x] Verify functionality through Brain QA and code review

## Acceptance Criteria

- [x] Live `~/.grok/config.toml` loads with 0 skipped permission rules and includes the `edit` allow rule
- [x] Repo grok template contains no invalid `tool = "write"` rule and the regression test asserts its absence
- [x] Parity write probes show zero permission requests for grok fresh, Antigravity, OpenCode, and grok via the daemon
- [x] Adapter regression tests pass with exit code 0 through the recorded `rtk test` command
- [x] Global sync verified: grok plugin build check in sync, live config merged, daemon restarted
- [x] `docs/grok.md` matches the corrected template behavior

## Verification Evidence

- **Test command:** rtk test uv run --with pytest python -m pytest tests/test_grok_gemini_adapters.py -q
- **Expected result:** all adapter tests pass with exit code 0
- **Actual result:** 9 passed in 0.45s (an earlier attempt with system python failed only because pytest was not installed, so the rerun used `uv run --with pytest`)
- **Exit code:** 0
- **Config probe:** `grok inspect` reports Permissions source `/home/mohammad/.grok/config.toml` with 15 loaded and 0 skipped rules
- **Parity probes:** identical temp-file write prompts over ACP stdio produced 0 `session/request_permission` requests and created the file on grok fresh, `agy acp --agent cognitive-executor`, `opencode acp`, and grok through `acp-hands.sh grok` (daemon attach created the file with 0 requests; its prompt-result wait timed out amid buffered replay while another session was in flight)
- **Global sync:** `python3 scripts/build_antigravity_plugin.py --check --target grok` reports in sync with 43 generated files, and `~/.grok/agents/cognitive-executor.md` matches the repo plugin copy

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Removing the `write` rule could reintroduce edit prompts if a future grok version expects it, and the staged test file already carried unrelated formatting changes in the worktree before this fix.
- **Rollback plan:** Restore the removed rule block in the template and live config from git history, rerun `grok inspect` and the adapter tests, then restart `acp-grok`.

---

## Execution Log & Reasoning

- Diagnosis: the grok daemon command already carried `--always-approve` (`scripts/acp-hands.sh:64`), the terminal alias injects the same flag, and `[ui] permission_mode = "always-approve"` is the correct TUI value per grok 1.0.106 binary strings, so launch flags were not the gap.
- Trap avoided: a live probe with `--permission-mode auto` added emitted one edit permission request, while plain `--always-approve` emitted zero for bash, write, and MCP tool calls, so the literal auto flag was not adopted.
- Defect 1: live `~/.grok/config.toml` was missing the template `edit` allow rule (drift), fixed by merging the rule into the live config.
- Defect 2: both live config (after the first sync) and the repo template carried `tool = "write"`, which `grok inspect` reports as an unknown variant that gets skipped; expected variants include `edit`, `read`, `bash`, and `mcp`. The invalid rule was removed from the live config and from `.agents/plugins/cognitive-lead-grok/config.toml.template`, keeping the valid `edit` allow.
- Test corrected: `tests/test_grok_gemini_adapters.py` now asserts the `write` rule is absent with an explanatory comment and keeps the `edit` allow assertion.
- Docs corrected: `docs/grok.md` now describes the single `edit` allow rule and records the verified unknown-variant behavior.
- Service: `acp-grok` was restarted after each live config change; final status shows the daemon running with a fresh grok child on the unchanged `--always-approve stdio` command.
- Assumption A1: the large formatting diff already present in the test file predates this fix (the file was already modified in the worktree), so it is staged as-is and flagged here for QA and review instead of being reverted.
- Known separate gap: grok `ask_user_question` calls fail in Zed with Method not found in the journal, which stalls questions rather than tool approvals and needs its own follow-up if the Manager wants it fixed.
- Brain QA verdict: `QA_PASSED` with no blocking findings (one non-blocking note to rerun the daemon probe alone for clean proof).
- Brain review verdict: `PO_REVIEW_PENDING` — technically approved with no code fixes; low-severity notes only (pre-existing test formatting churn, daemon probe timeout during concurrency). Closure awaits the Manager approval word.
- Manager decision at the closure relay: Keep in QA. The task stays in `tasks/qa/` unclosed, and temporary automatic mode was reverted to manual.
- Amendment (Manager reported grok ACP still asks for shell approvals): a fresh-process battery proved the `*rm *` ask glob fired on `rm -f <file>` and even on `echo confirm done` (substring `rm ` inside "confirm"), while `echo` and `git status` never asked. Earlier probes missed it because they used commands without that substring, and `--always-approve` does not override an explicit ask rule.
- Amendment fix (Manager chose ask-only-`rm -rf`, mirroring Antigravity): the single `*rm *` ask rule was replaced in the live config and the template with token patterns `rm -rf *`, `* rm -rf *`, and `*/rm -rf *`; the regression test now asserts the old glob is absent and the three token patterns are present; `docs/grok.md` and the changelog record the verified behavior. Re-verification, re-staging, and Brain re-checks follow in this amendment round.
- Amendment verification: `grok inspect` reports 17 loaded and 0 skipped rules, adapter tests pass 9 of 9 through the recorded `rtk test` command, `acp-grok` restarted on the new config, and a fresh-process battery of five separate shell calls (`echo`, `rm -f`, `echo confirm done`, `rm -rf` on a temp dir, `git status`) produced exactly 1 permission request for the `rm -rf` call and none for the other four.
- Amendment Brain QA verdict: `QA_PASSED` (notes only: `rm -fr`, `rm -R`, and long-flag forms bypass the token list; plain `rm -f` auto-allows per Manager choice; no automated glob-match test for grok semantics, live proof only).
- Amendment Brain review verdict: `PO_REVIEW_PENDING` — technically approved with no code fixes required. Closure awaits the Manager approval word at this relay.
- Manager decision at the amendment closure relay: Keep in QA. The task stays in `tasks/qa/` unclosed, and temporary automatic mode was reverted to manual.
- Manager closure approval (2026-12-13): "Approved for closure." Closure sequence authorized after the Zed-side research fold.
- Zed-side research (2026-12-13, blowsh deep search, folded at Manager request): the shell approval asks were grok-side (the proven `*rm *` ask glob), not Zed-side. Two genuine Zed edges remain. Edge 1: if Zed launches grok directly with the terminal capability advertised, grok delegates shell execution to the client via ACP `terminal/create` (reproduced in probes: internal permission interaction auto-resolved under yolo, then `terminal/create` sent to the client), and Zed hosts that execution with its own shell policy that `terminal.shell` does not control (zed discussion 61465, feature request with no per-agent override yet). Edge 2: grok `ask_user_question` over ACP gets stuck in Zed because Zed does not implement the `_x.ai/ask_user_question` extension (zed issue 58484, closed as not planned; same Method not found errors appear in this host journal).
- Zed-side workaround verdict: the supported local pattern is already in place and should stay — Zed must launch grok through the `acp-hands.sh grok` daemon wrapper (custom `agent_servers` entry, never the direct registry `grok agent stdio`), because the daemon strips `fs` and `terminal` client capabilities on cold initialize so grok runs shell locally under `--always-approve`. This matches the ACP v2 RFD direction that removes the top-level terminal execution capability from client capabilities. If a daemon child was ever initialized unstripped, restart `acp-grok` so the next cold initialize is sanitized.
- Recommended follow-up for Edge 2 (not implemented in this round): add a grok agent rule for ACP sessions — never call `ask_user_question` over ACP; ask in prose and end the turn, or decide and log the assumption per the Hands autonomy protocol. Optional later hardening: teach the daemon session-affinity routing for agent-to-client requests (`terminal/create`, `fs/*`, permission requests) so responses never cross attaches. Grok permission docs corroborate the mode split used here: `auto` is a classifier that may still prompt for dangerous calls, while `always-approve` auto-approves tool calls with deny rules and hooks still applying.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `404f8896cbf24964fcb08d76e793e2700d21373b`
<!-- END_GIT_DIFF -->
