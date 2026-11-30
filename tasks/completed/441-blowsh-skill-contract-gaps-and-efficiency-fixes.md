# Task 441: Blowsh skill contract gaps and efficiency fixes

**File:** `tasks/completed/441-blowsh-skill-contract-gaps-and-efficiency-fixes.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-11-30T10:33:02Z
**Submitted:** 2026-11-30T10:23:22Z
**Started:** 2026-11-30T10:17:04Z

## Goal

Upgrade the blowsh runtime to the latest image and fix the blowsh skill contract gaps and efficiency issues reported in GitHub issue 35.

## Manager's Notes

- GitHub issue: https://github.com/mokhtarabadi/cognitive-lead-hq/issues/35
- Scope: `skill-templates/blowsh/SKILL.md`, synced global copy `~/.config/opencode/skills/blowsh/SKILL.md`, CHANGELOG update, and blowsh singleton upgrade evidence. No blowsh-mcp server code changes in this repo.
- Autopilot approved by Manager ("Approve plan (Recommended)").

## Local TODOs

- [x] Pull latest blowsh image and recreate `blowsh-singleton` with preserved config
- [x] Verify blowsh MCP initialize/tools smoke check and record version evidence
- [x] Fix P1 contract gaps in blowsh skill (type enum, guard trailer HTML-only, error-action table)
- [x] Fix P2 efficiency guidance (deadline values, enrich cost, parallel rule, focus seed-skip warning)
- [x] Fix P3 structure/DX (TL;DR, HEAD probe exception, canonical examples, runtime naming sentence)
- [x] Sync global installed skill copy and update CHANGELOG
- [x] Run verification, lint task file, stage and transition to QA

## Acceptance Criteria

- [x] `type` enum and default listed literally in the blowsh skill
- [x] Rule 6 states that the guard trailer is HTML-only, with a compensating instruction
- [x] Error → action table present and reachable from each tool section
- [x] Concrete `deadline_ms` / `deadline_s` starting values, and the 900 s default called out as a ceiling
- [x] `enrich` cost noted
- [x] One parallel-fan-out rule, stated consistently in both places
- [x] `focus` seed-skip promoted from parenthetical to warning
- [x] TL;DR block at the top
- [x] Blowsh singleton upgraded to latest pulled image and version evidence recorded

## Verification Evidence

- **Test command:** rtk test npx prettier --check skill-templates/blowsh/SKILL.md CHANGELOG.md tasks/in-progress/441-blowsh-skill-contract-gaps-and-efficiency-fixes.md
- **Expected result:** Prettier check passes with exit code 0; task lint passes; blowsh initialize returns latest version
- **Actual result:** All matched files use Prettier code style! Blowsh MCP initialize returned `blowsh-mcp 2.10.0` on `sha256:09fed64ccfcff8b01d4bbaaee1b95f254f5da46e5afcc8c94a7804b2c4e2235b`.
- **Exit code:** 0

- **Test command:** rtk test uv run --with pytest --with mcp==1.30.0 --with pathspec --with pyyaml pytest tests/ -q
- **Expected result:** full suite passes, exit code 0
- **Actual result:** 962 passed, 23 warnings in 81.32s
- **Exit code:** 0

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

## Risk & Rollback

- **Risk:** Recreating the blowsh singleton briefly interrupts blowsh MCP availability; skill edits could introduce inaccurate guidance if not checked against issue evidence.
- **Rollback plan:** Recreate singleton with previous image digest; revert skill/CHANGELOG/task changes via git diff review before closure (ZAC: no commit by Hands).

---

## Execution Log & Reasoning

**Autopilot locked (Manager approved plan).**

### 1) Blowsh upgrade

- Pulled `ghcr.io/mokhtarabadi/blowsh-mcp:latest`; Docker reported newer image downloaded.
- Inspected running `blowsh-singleton` before recreation: image `sha256:77b26924e8ed...`, port `127.0.0.1:8107:8107`, volume `browsh-profile-proxy:/data/browsh-profile:z`, restart `unless-stopped`, bridge network, env preserved (MCP HTTP 8107, Browsh budgets, proxy `http://100.74.8.111:7890`, bypass localhost).
- Recreated singleton with same config on `ghcr.io/mokhtarabadi/blowsh-mcp:latest`.
- Post-upgrade evidence: container image `sha256:09fed64ccfcff8b01d4bbaaee1b95f254f5da46e5afcc8c94a7804b2c4e2235b`, repo digest `ghcr.io/mokhtarabadi/blowsh-mcp@sha256:09fed64ccfcff8b01d4bbaaee1b95f254f5da46e5afcc8c94a7804b2c4e2235b`. MCP initialize returned `{"serverInfo":{"name":"blowsh-mcp","version":"2.10.0"}}`.

### 2) Skill fixes (issue 35)

- Updated `skill-templates/blowsh/SKILL.md` with all requested acceptance criteria:
  - P1: literal `type` enum/default (`plain|html|markdown`, default `markdown`, `pdf` special case); Rule 6 states guard trailer is HTML-only and adds markdown/plain compensation; added Error → Action table and linked it from every tool section.
  - P2: concrete deadline starting values (quick fact 20-30s, normal search 45-60s, crawl 60-120s) and explicit 900s/900000ms ceiling; `enrich` cost noted (~3 extra renders, final confirmation pass only); one parallel fan-out rule stated consistently (max 2-3, prefer `query_variants`) in TL;DR, Rule 8, search, and deep-research loop; `focus` seed-skip promoted to warning.
  - P3: added TL;DR near top; relaxed content rule to allow status-only HEAD probe while forbidding page-content curl/wget; added canonical JSON call example per tool; added runtime naming sentence (`blowsh_*` direct vs `tools.blowsh.*` Code Mode).
- Synced global installed copy: `~/.config/opencode/skills/blowsh/SKILL.md`.

### 3) Docs

- Updated `CHANGELOG.md` via Parse-Then-Append under `## [Unreleased]` / `### Changed`.

### 4) Assumptions

- A1: "Latest version" interpreted as latest pulled `:latest` image; evidence recorded (v2.10.0, digest above). GitHub tags show v2.10.0 present.
- A2: Blowsh singleton recreation caused brief local interruption; service verified healthy after restart.

### 5) Review and closure

- Code Reviewer `brain_turn` (session `ses_dd40f2ccaffeKhewqhJbx455hM`, task 441, stage review, diff-scoped) returned `APPROVED` with `PO_REVIEW_PENDING`. Findings F1-F4 info, F5-F7 low/info; no blocking issues.
- Manager closure answer (exact): "Approved for closure". Closure gate satisfied; proceeding with closure sequence.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `91c052da77c80a3daa68b37ec78e67a21ac4ff52`
<!-- END_GIT_DIFF -->
