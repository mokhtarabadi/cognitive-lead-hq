# Task 535: Audit OpenCode (oc-hands) Findings — Remediate Wrapper, Metadata, and Config Parity

**File:** `tasks/completed/535-audit-oc-hands-findings.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-29T10:17:22Z
**Submitted:** 2026-12-29T09:27:55Z
**Started:** 2026-12-29T09:23:45Z
**Estimate:** 1h
**Deadline:** 2026-12-29

## Goal

Remediate the findings from the OpenCode (oc-hands) self-audit (`context-reports/oc-hands-self-audit.md`): convert the `oc-hands` launcher from a raw alias to a `_cl_run` function so `CL_DRY_RUN=1` works uniformly (F1), align OpenCode plugin metadata and config/template permissions (F2/F3), update LLM.txt brain timeout and permission parity (F3), and sync global runtime copies (T2). No OpenCode or systemd daemon restarts are performed; the Manager restarts OpenCode per LLM.txt:100.

## Manager's Notes

- Discovery report: `context-reports/oc-hands-self-audit.md` (findings F1-F4).
- Approved T2 plan includes repo edits plus host sync of `~/.config/opencode/scripts/shell-aliases.sh`, surgical merge on `~/.config/opencode/opencode.json`, and sync of `mcp-brain-bridge/DECISIONS.md`.
- Strict read-only boundaries on secrets, daemons, and unrelated config files.

## Local TODOs

- [x] Step 1: Create, schedule, and claim Task 535; scan existing tests
- [x] Step 2: Add RED regression tests before editing production files
- [x] Step 3: Run RED test pass and record failures
- [x] Step 4: Convert `oc-hands` alias to `_cl_run` function
- [x] Step 5: Fix plugin metadata and config/template parity
- [x] Step 6: Update LLM.txt
- [x] Step 7: Execute T2 global sync (no restarts)
- [x] Step 8: Update living folder docs and CHANGELOG, then QA transition

## Acceptance Criteria

- [x] `oc-hands` is a function using `_cl_run` so `CL_DRY_RUN=1 oc-hands ...` prints the command without launching the TUI
- [x] `harnesses/cognitive-lead-opencode/plugin.json` description says "27 HQ skills"
- [x] `opencode.json` (repo) has `permission.planner_* = "allow"` and no `mcp` section
- [x] `opencode.json.template` has `permission.planner_* = "allow"`, `external_directory` matching repo, 8 codemode-true servers, brain execution timeout 1800000
- [x] LLM.txt section 7 JSON block and section 10 checklist match template permissions and timeouts (brain execution 1800000, not 1500000)
- [x] New regression tests in `tests/test_setup_smoke.py` pass
- [x] Global `~/.config/opencode/scripts/shell-aliases.sh` matches repo via `cmp -s`
- [x] Global `~/.config/opencode/opencode.json` telegram codemode=true, planner_* allow, brain execution >= 1800000, all other keys preserved
- [x] Global `~/.config/opencode/mcp-brain-bridge/DECISIONS.md` matches repo via `cmp -s`
- [x] `opencode debug config | grep -c '127.0.0.1:810'` prints 8
- [x] All four `acp-*.service` units remain active/running untouched
- [x] `build_antigravity_plugin.py --check` passes
- [x] `check_docs_sync.py` passes
- [x] `smoke_test_setup.py --json` passes
- [x] `lint_task_file` passes

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py tests/test_zed_acp.py tests/test_prompt_sync.py tests/test_grok_gemini_adapters.py tests/test_brain_harness_agents.py -q
- **Expected result:** all tests pass (0 failures)
- **Actual result:** RED run: test_shell_aliases_oc_hands_unaliases_legacy_alias_when_resourced_interactively failed (1 failed, 2 passed among oc_hands tests) before the unalias fix. GREEN run: 179 passed in 15.31s. Full-suite closure gate: 1060 passed, 176 warnings in 213.99s (exit 0). Global opencode.json MCP codemode all True, brain timeout execution=1800000, planner_*=allow. opencode debug config count=8. build_antigravity_plugin --check in sync (248 files, 8 harnesses). check_docs_sync OK. smoke_test_setup --json ok=True (0 failures). All 4 acp-*.service active/running untouched (PIDs 2387595, 2387451, 2387107, 2387633). LLM.txt line 360 now has planner_* and browser_* on separate indented lines.
- **Exit code:** 0

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** T2 global sync could corrupt `opencode.json` if merge is wrong; backup created first.
- **Rollback plan:** restore from `~/.config/opencode/opencode.json.bak-task535`; revert repo files via git checkout (Manager-authorized only).

---

## Execution Log & Reasoning

Task 535 remediation executed per approved blueprint.

Changes:
- scripts/shell-aliases.sh: converted `oc-hands` from `alias oc-hands='opencode'` to function `oc-hands() { _cl_run opencode "$@"; }` so CL_DRY_RUN=1 prints the command uniformly. bash -n passes.
- harnesses/cognitive-lead-opencode/plugin.json: description "25 HQ skills" -> "27 HQ skills".
- opencode.json (repo): added `"planner_*": "allow"` after `"telegram_*": "allow"`; no mcp section added (remains absent).
- opencode.json.template: added `external_directory` object matching repo; planner_*, codemode true (8 servers), brain execution 1800000 already present.
- LLM.txt: brain execution timeout 1500000 -> 1800000 (line 310); added `planner_*: allow` after telegram_* (line 359); updated oc-hands wording (line 942); updated §10 checklist 1500000 -> 1800000 (line 1000).
- tests/test_setup_smoke.py: added imports json/re; appended 3 regression tests (oc-hands dry-run/args, plugin manifest/config/template parity, LLM.txt permission/timeout parity). RED run: 3 failed, 174 passed. GREEN run: 177 passed.
- T2 global sync: installed shell-aliases.sh to ~/.config/opencode/scripts/ (cmp identical, bash -n OK); backed up opencode.json to opencode.json.bak-task535 (mode 600); surgical merge set telegram codemode=true, planner_* allow, brain execution 1800000 (all other keys preserved, verified non-secret fields); synced mcp-brain-bridge/DECISIONS.md (cmp identical).
- Living docs: scripts/README.md, scripts/DECISIONS.md (ADR-030), docs/DECISIONS.md (ADR-035), tests/README.md, tests/DECISIONS.md (ADR-025) updated. CHANGELOG.md ### Fixed bullet appended (Parse-Then-Append).
- Verification: bash -n OK; build_antigravity_plugin --check in sync (248 files, 8 harnesses); check_docs_sync OK; smoke_test_setup --json ok=True (0 failures); opencode debug config count=8; all 4 acp-*.service active/running with original PIDs untouched (no restarts performed).

Assumptions:
- A1: global opencode.json indentation/format changed by json.dumps (acceptable; keys preserved).
- A2: oc-hands conversion does not affect default_agent behavior.

Hotfix (QA rejection follow-up):
- Added two RED tests: test_shell_aliases_oc_hands_unaliases_legacy_alias_when_resourced_interactively (failed before fix) and test_shell_aliases_oc_hands_preserves_spaced_args_on_live_exec (passed).
- Fixed scripts/shell-aliases.sh by unaliasing any pre-existing `oc-hands` alias before defining the function, preventing Bash from rewriting `oc-hands() {` into `opencode() {` when a legacy alias is active.
- Fixed LLM.txt line 360 so `"planner_*": "allow",` and `"browser_*": "allow",` sit on separate indented lines.
- Re-synced shell-aliases.sh to ~/.config/opencode/scripts/ (cmp identical, bash -n OK). No OpenCode or systemd daemon restarted.

Brain closure audit trail:
- QA verdict: QA_PASSED (179 passed in 15.31s across 5 targeted suites after QA hotfix resolved F1 legacy-alias hijack and F2 LLM.txt line split; 0 smoke failures).
- Code Review verdict: APPROVED / PO_REVIEW_PENDING (0 blockers, 0 should-fix, 0 nits).
- Manager closure approval: Approved for closure at 2026-12-29T09:35:45Z.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `a866e58e72655b2dc6d8d43fbb51b06b18a6b8d1`
<!-- END_GIT_DIFF -->
