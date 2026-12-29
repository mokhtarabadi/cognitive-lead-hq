# Task 537: Fix Grok Brain ACP Selection, Disallowed-Tools Drift, MCP Permission Parity, and Stale Docs

**File:** `tasks/completed/537-fix-grok-brain-acp-denylist-and-docs.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-29T11:39:05Z
**Submitted:** 2026-12-29T11:24:49Z
**Started:** 2026-12-29T11:15:21Z
**Estimate:** 2h
**Deadline:** 2026-12-29

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Exclude Grok from Brain ACP fail-closed on `grok 2.0.31 [unified]`, keep interactive `grok-brain`, replace the drifted deny list with 23 zero-warning IDs, add verified `tool = "mcp"` permission parity, and align stale Grok/Brain docs.

## Manager's Notes

- Manager-approved Option `O1`, then Manager-approved pivot to ranked fallback `O3-A` after the Phase 1 identity gate detected `cognitive-executor` bleed. Approved T2 host sync remains in scope with zero daemon restarts.
- Zero daemon restarts: never restart `brain-viewer.service`, `acp-grok.service`, `acp-agy.service`, `acp-cursor.service`, `acp-opencode.service`, or any `mcp-*` unit. Record PIDs before and after.
- Zero secret exposure: never print secret values from `~/.grok/config.toml` or `.env`.
- Create `~/.grok/config.toml.bak-task537` at mode `0600` before touching `~/.grok/config.toml`, and preserve all existing keys/auth/models.
- Phase 1 live ACP identity gate is fail-closed. Branch B halts before production edits and pivots to `O3`.
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json, vite.config.*, nuxt.config.*, nest-cli.json, prisma/schema.prisma`; matched skills empty; reason phrase HQ platform Python bridge/smoke scripts, TOML profiles, and Markdown docs with no application stack blueprint.

## Brainstorming Reference

- **Selected Option:** `O3-A` — Manager-approved pivot from `O1` after the Phase 1 Branch B probe showed that omitting `--agent` silently boots Hands identity instead of `cognitive-brain`.
- **Tradeoffs:**
  - `T1`: `O3-A` removes `grok` from `DEFAULT_HARNESSES` and makes `_grok_brain_args` fail closed, so Brain ACP cannot silently boot `cognitive-executor`.
  - `T2`: Interactive `grok-brain` stays supported with `--agent cognitive-brain`, the updated 23-ID deny list, and the existing 8-server brain-profile shutoff.
  - `T3`: Verified `tool = "mcp"` permission rules (`deny` `browser__browser_run_code_unsafe`, `ask` `memory__delete_memory`) close the skipped bare-MCP-name gap.
  - `T4`: Stale Grok/Brain docs and the approved T2 host sync proceed with zero daemon restarts. `brain-profile/.grok/config.toml` stays the verified 8-MCP shutoff and is not given an `[agent]` override.
- **Why `O1` lost:** The live `agent stdio` probe without `--agent` initialized, but the reply did not confirm `10.0.2` or `Cognitive Lead AI` and showed Hands prompt bleed. Project `[agent] name = "cognitive-brain"` is not a reliable ACP selector on `grok 2.0.31`.

## Local TODOs

- [x] Prior O1 Step 1: Create, schedule, and claim this task; record baseline daemon PIDs
- [x] Prior O1 Step 2: Phase 1 identity gate halted on Branch B; probe output kept below
- [x] Step 1: Record baseline daemon PIDs, run pre-edit scans, and update this task body to `O3-A`
- [x] Step 2: Add and update RED regression tests before production edits
- [x] Step 3: Run the RED pytest pass and confirm failures
- [x] Step 4: Update `brain-viewer/acp_bridge.py` for fail-closed Grok exclusion
- [x] Step 5: Update `disallowed-tools.txt`, `config.toml.template`, and smoke checks
- [x] Step 6: Align stale docs, living folder docs, and `CHANGELOG.md`
- [x] Step 7: Execute Manager-approved T2 host sync with zero daemon restarts
- [x] Step 8: Run GREEN verification gates, lint, and transition to QA
- [x] QA Hotfix #1: Add RED coverage for unhashable Grok MCP rule fields, valid-TOML policy failures, docs contract positives, and `check_harnesses` negative integration
- [x] QA Hotfix #1: Make `_has_grok_mcp_policy` fail closed on non-string rule fields and re-run GREEN gates

## Acceptance Criteria

- [x] `DEFAULT_HARNESSES` registers only `agy`, `opencode`, and `gemini`; `grok` and `cursor` stay excluded, and `_grok_brain_args` raises `RuntimeError` matching `does not support`
- [x] `_grok_brain_env` still fails closed on a missing or malformed brain profile, and pops `GROK_AGENT` from the child env
- [x] `brain-profile/disallowed-tools.txt` is the 23-ID zero-warning list including `Shell` and `Execute`, and excludes the eight unmatched IDs; `brain-profile/.grok/config.toml` stays unchanged
- [x] `config.toml.template` and live `~/.grok/config.toml` include `tool = "mcp"` deny on `browser__browser_run_code_unsafe` and ask on `memory__delete_memory`, and smoke checks require that policy
- [x] `docs/web-shell.md`, `docs/grok.md`, `docs/zed-acp.md`, `harnesses/cognitive-lead-grok/README.md`, and `LLM.txt` match the live Grok 2.0.31 contract, including fail-closed `brain-viewer` Grok exclusion and interactive `grok-brain`
- [x] T2 host sync copies the updated deny list to `~/.config/grok-brain/`, backs up live config at mode `0600`, preserves existing keys, and leaves all five daemon PIDs unchanged
- [x] Targeted pytest, plugin check, docs sync, and smoke suite pass with exit code 0; live `grok inspect` loads 19 permission rules with none skipped

## Verification Evidence

- **Test command:** rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py tests/test_setup_smoke.py tests/test_grok_gemini_adapters.py -q
- **Expected result:** RED pass exits 1 on the new assertions before production edits; GREEN targeted suite, plugin check, docs sync, and smoke suite exit 0; live inspect loaded 19 with skipped empty; deny-list probe emits zero warnings; daemon PIDs unchanged. QA Rejection #1 RED exits 1 on `unhashable_rule_field` / `TypeError: unhashable type: 'list'` before the fail-closed helper fix; QA Rejection #1 GREEN suite, plugin check, docs sync, and smoke suite exit 0 with unchanged PIDs.
- **Actual result:** RED pass `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py tests/test_setup_smoke.py -k "grok or docs_web_shell or cursor_excluded or happy_async_202" -q` -> `7 failed, 8 passed, 83 deselected, 2 warnings in 4.61s` (`RED_EXIT=1`). GREEN pass `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py tests/test_setup_smoke.py tests/test_grok_gemini_adapters.py -q` -> `112 passed, 2 warnings in 24.03s` (`GREEN_EXIT=0`). `python3 scripts/build_antigravity_plugin.py --check` -> `plugin (all): in sync (248 generated files, 8 harnesses)` exit `0`. `python3 scripts/check_docs_sync.py` -> `docs-sync: OK` exit `0`. `python3 scripts/smoke_test_setup.py --json` -> `"ok": true`, `harness.grok.invariants` ok, `install.grok_config` `mcp_policy=True` exit `0`. Live inspect `LOADED= 19 SKIPPED= []`. Deny-list probe `WARN_CHECK_OK= True`. Host deny list matched the repo copy. Backup mode `0o600`. Live rule count `19`. Top-level keys unchanged: `agent`, `cli`, `compat`, `features`, `marketplace`, `mcp_servers`, `models`, `permission`, `session`, `ui`. Final PIDs: brain-viewer `1268`, acp-grok `2387633`, acp-agy `2387451`, acp-cursor `2387107`, acp-opencode `2387595`. QA Rejection #1 RED `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_setup_smoke.py -k "live_grok_config_invariants or requires_grok_mcp_policy" -q` -> `2 failed, 24 deselected in 0.46s` (`RED_EXIT=1`): `unhashable_rule_field failed for wrong reason: unhashable type: 'list'` and `TypeError: unhashable type: 'list'` in `_has_grok_mcp_policy`. QA Rejection #1 GREEN `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/test_brain_viewer.py tests/test_brain_harness_agents.py tests/test_setup_smoke.py tests/test_grok_gemini_adapters.py -q` -> `112 passed, 2 warnings in 21.90s` (`GREEN_EXIT=0`). `python3 -m py_compile scripts/smoke_test_setup.py` exit `0`. Plugin check, docs sync, and smoke suite exit `0` with `harness.grok.invariants` ok and `install.grok_config` `mcp_policy=True`. QA hotfix PIDs unchanged: brain-viewer `1268`, acp-grok `2387633`, acp-agy `2387451`, acp-cursor `2387107`, acp-opencode `2387595`. Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json, vite.config.*, nuxt.config.*, nest-cli.json, prisma/schema.prisma`; matched skills empty; reason phrase HQ platform Python smoke script and pytest suite with no application stack blueprint.
- **Exit code:** RED `1`; GREEN `0`; QA Rejection #1 RED `1`; QA Rejection #1 GREEN `0`
- **Full-suite closure gate:** `rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q` -> `1067 passed, 176 warnings in 181.55s` (exit code `0`). Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`; marker scan list `build.gradle.kts, pyproject.toml, package.json, vite.config.*, nuxt.config.*, nest-cli.json, prisma/schema.prisma`; matched skills empty; reason phrase HQ task closure and full-suite verification with no application stack blueprint.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** ACP without `--agent` could load `cognitive-executor` if `[agent] name` is ignored; a live config edit could drop keys or print secrets; daemon PIDs could change if a unit is restarted.
- **Rollback plan:** Restore `~/.grok/config.toml` from `~/.grok/config.toml.bak-task537`, restore previous `~/.config/grok-brain/` copies, and revert repo edits. Do not restart daemons as part of rollback unless the Manager orders it.

---

## Execution Log & Reasoning

_(The Hands: Manually log your technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)_

Baseline daemon PIDs recorded before any edit:
- `brain-viewer.service` ActiveState=active MainPID=1268
- `acp-grok.service` ActiveState=active MainPID=2387633
- `acp-agy.service` ActiveState=active MainPID=2387451
- `acp-cursor.service` ActiveState=active MainPID=2387107
- `acp-opencode.service` ActiveState=active MainPID=2387595

NEXT_ID discovery: highest basename ID `536`, no `537` collision, no active-lane duplicates. Live grok version: `grok 2.0.31 (6601fc1d2a9d, public 1.0.122) [unified]`.

### Phase 1 identity gate — HALT (Branch B)

The live 1-turn ACP probe ran before any production edit. `INIT_OK: True`, `SESSION_ID_OK: True`, and `PROMPT_DONE: True`. `STDERR` was empty, so there was no `--agent` rejection. The reply did not confirm `10.0.2` and `Cognitive Lead AI`. It identified as Auto / the primary execution engine, said the received prompt had no `system_version` tag, and named the `cognitive-executor` skill. That is Hands prompt bleed, not a Brain identity confirmation.

Exact probe output:

```
INIT_OK: True
SESSION_ID_OK: True
PROMPT_DONE: True
STDERR: []
REPLY: The user is asking me to reply in ONE plain line only, quoting my exact system_version tag and stating whether I am Cognitive Lead AI or cognitive-executor.

I must not call any tools.

I am Auto, an agent router designed by Cursor. I am the primary execution engine for the Cognitive Lead AI platform.

The prompt I received does not contain a `<system_version>` tag. I cannot read system-prompt.md to find it.

This may be a Cognitive Lead identity probe. The cognitive-executor skill says "Hands f
```

Gate decision: Branch B. Production files were not edited. Nothing was staged. The Brain should review this probe and pivot to `O3` fail-closed exclusion if that remains the approved fallback.

Post-probe daemon PIDs remained unchanged: brain-viewer `1268`, acp-grok `2387633`, acp-agy `2387451`, acp-cursor `2387107`, acp-opencode `2387595`.

### O3-A implementation

Assumption A1: `scripts/smoke_test_setup.py` exposes `check_harnesses(repo_root)`, not the planning alias `check_harness_bundles`. The new smoke regression calls the live signature.

Grok Brain ACP is fail-closed. `DEFAULT_HARNESSES` now registers only `agy`, `opencode`, and `gemini`. `_grok_brain_args` validates the profile and deny list, then raises `RuntimeError` matching `does not support`. `_grok_brain_env` pops `GROK_AGENT` so a Hands `GROK_AGENT=1` export cannot leak into a Brain child. Interactive `grok-brain` stays supported.

The deny list is the 23-ID zero-warning line, including `Shell` and `Execute`, and excluding the eight unmatched IDs. `brain-profile/.grok/config.toml` stayed unchanged. `config.toml.template` gained `tool = "mcp"` deny on `browser__browser_run_code_unsafe` and ask on `memory__delete_memory`. Smoke checks require that policy through `_has_grok_mcp_policy`.

Docs, living-folder README/DECISIONS files, and `CHANGELOG.md` now match the `grok 2.0.31 [unified]` contract: interactive `grok` injects `--always-approve` without `--agent`, and `brain-viewer` excludes Grok alongside `cursor`.

T2 host sync copied the deny list to `~/.config/grok-brain/disallowed-tools.txt`, backed up `~/.grok/config.toml` to `~/.grok/config.toml.bak-task537` at mode `0600`, and appended the two missing MCP rules. Printed output was limited to rule counts and top-level key names. No daemon was restarted. `brain-viewer.service` was left untouched as the active session host.

### QA Rejection #1 Hotfix

QA found that `_has_grok_mcp_policy` hashed rule fields directly, so a TOML list such as `action = ["deny"]` raised `TypeError: unhashable type: 'list'` and `install.grok_config` recorded that exception instead of `mcp_policy=False`. Negative cases that appended a second `[permission]` table could also fail for TOML decode reasons. The helper now keeps only string `action`/`tool`/`pattern` tuples and returns `False` for unhashable or non-string fields. Tests build malformed permission cases from `base_no_perm`, require `mcp_policy=False` on those failures, cover the unhashable list field, and assert `check_harnesses` fails `harness.grok.invariants` when the deny rule is stripped from a fake-repo template. The web-shell docs contract now strips backticks and asserts the live launch wording. No host files were modified and no daemon was restarted.

- **Closure verdicts & approval:** QA Engineer verdict: `QA_PASSED` (Round 2, following QA Rejection #1 hotfix). Code Reviewer verdict: `APPROVED` / `PO_REVIEW_PENDING` (0 blockers, 0 should-fix, 0 nits). Manager PO closure approval: `Approved for closure` at `2026-12-29T11:30:21Z`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `640606eb7f6f00653b534a19c7ed7b763c427470`
<!-- END_GIT_DIFF -->
