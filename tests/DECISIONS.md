# Architectural Decisions: tests

## [2026-12-29] ADR-028: Pin `install.grok_hooks` live hook and legacy `scripts/` drift checks

- **Context:** Nothing tested `scripts/smoke_test_setup.py` for malformed or incomplete `~/.grok/hooks/zac_guard.json`, non-executable or stale `~/.grok/hooks/zac_guard_grok.py`, or stale legacy `~/.grok/scripts/zac_guard_grok.py` copies.
- **Decision:** Add `test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy` in `tests/test_setup_smoke.py` covering all 8 deterministic cases across `hooks/` and optional legacy `scripts/`.
- **Consequences:** Any regression that weakens `install.grok_hooks` or skips legacy `scripts/` shadow detection fails the test suite.
- **Rollback:** Remove `test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy` from `tests/test_setup_smoke.py`.

## [2026-12-29] ADR-027: Pin Grok Brain ACP exclusion, 23-ID deny list, docs contract, and MCP smoke policy

- **Context:** Brain viewer tests still expected `grok` in `DEFAULT_HARNESSES`, the deny list still named unmatched tool IDs, and smoke checks did not require `tool = "mcp"` safety rules.
- **Decision:** Update Brain harness assertions so `grok` and `cursor` are excluded, require fail-closed `_grok_brain_args`, pin the 23-ID deny list and live docs contract, and require both MCP policy rules in smoke fixtures.
- **Consequences:** A regression that re-adds Grok Brain ACP, restores dead deny IDs, or drops the MCP rules fails the suite.
- **Rollback:** Restore the previous Grok Brain ACP assertions and remove the new docs and smoke tests.

## [2026-12-29] ADR-026: Pin Grok `2.0.31` no-`--agent` launcher, ZAC tool coverage, manifest/registry, and live config smoke

- **Context:** `grok()` injected `--agent cognitive-executor`, `zac_guard_grok.py` and `zac_guard.json` missed `run_terminal_command`/`run_terminal_cmd`, `plugin.json` reported `25+1 skills`, `HARNESS_REGISTRY["grok"]` still advertised `--agent`, and `smoke_test_setup.py` did not check `grok()` or live `~/.grok/config.toml` `web.tool_timeout_sec`.
- **Decision:** Update `test_shell_aliases_syntax_and_subcommand_passthrough` and add regression tests in `tests/test_grok_gemini_adapters.py` (`test_shell_aliases_grok_omits_agent_dedups_always_approve_and_passes_daemon_subcmds`, `test_grok_zac_guard_blocks_run_terminal_command_and_run_terminal_cmd`, `test_grok_plugin_manifest_and_registry_match_live_contract`) and `tests/test_setup_smoke.py` (`test_check_repo_configs_validates_grok_shell_alias_no_agent_and_passthrough`, `test_check_host_clis_validates_live_grok_config_invariants`).
- **Consequences:** Regressions in Grok `--agent` injection, `agent-host`/`leader` passthrough, ZAC `run_terminal_command`/`run_terminal_cmd` denies, `plugin.json` skill counts, or live config timeout drift fail the suite.
- **Rollback:** Remove the added tests and restore the prior assertions in `tests/test_grok_gemini_adapters.py`.

## [2026-12-29] ADR-025: Pin OpenCode launcher, plugin manifest, config/template, and LLM.txt parity

- **Context:** `oc-hands` was a raw alias so `CL_DRY_RUN=1` launched the TUI; `plugin.json` said "25 HQ skills" despite 27 templates; repo `opencode.json` lacked `planner_*: allow`; the template lacked `external_directory`; and LLM.txt pinned brain execution at 1500000ms. These drifts were silent without regression coverage.
- **Decision:** Add three tests to `tests/test_setup_smoke.py`: `test_shell_aliases_oc_hands_supports_dry_run_and_passes_args_under_set_u`, `test_opencode_plugin_manifest_and_config_parity`, and `test_llm_txt_opencode_permissions_and_brain_timeout_parity`. They pin the function form, 27-skill wording, repo/template permission and external_directory parity, 8 codemode-true servers, and 1800000ms brain execution in both LLM.txt JSON block and checklist.
- **Consequences:** A regression in any of these surfaces fails the suite. No OpenCode or systemd daemon is restarted.
- **Rollback:** Remove the three tests and revert the related repo edits.

## [2026-12-29] ADR-023: Pin Cursor CLI identity against a Grok-shadowed `cursor-agent`

- **Context:** Setup smoke and ACP wrapper tests treated any PATH `cursor-agent` as Cursor. A Grok overwrite of that name still passed presence checks.
- **Decision:** Add regression tests that fail `acp-hands.sh serve cursor` and `check_host_clis_and_installs` when `cursor-agent` resolves to Grok or `--version` reports Grok, accept a standalone Cursor CLI version, pin the install-doc overwrite warning plus current Cursor plugin MCP and skill counts, and cover the hardened negative cases: no `--version` execution of a Grok symlink, non-zero/empty/whitespace version output, case-insensitive `GROK`/`[UNIFIED]` and stderr-only banners, missing-binary dry-run versus live serve, and a `cursor)` arm that must invoke the identity guard.
- **Consequences:** A restored presence-only Cursor ACP launch, a Grok symlink that still gets executed, a case-sensitive identity miss, a defined-but-uninvoked guard, a missing overwrite warning, or stale plugin counts fail the suite.
- **Rollback:** Remove the new identity tests and restore the previous plugin-count assertions.

## [2026-12-28] ADR-022: Canonical collecting pytest runner, ABI conftest fallback, and hybrid-graph module isolation

- **Context:** Full-suite pytest collided on `sys.modules["server"]` after `brain-viewer` tests, `tests/test_hybrid_graph.py` could leave a `MagicMock` `pathspec`, and `mcp-brain-bridge/.venv` could not collect context-server modules that import `pathspec`. The default-mode test also read the unstaged local `.opencode/cognitive-mode.json`.
- **Decision:** Load hybrid graph modules under unique `importlib` names, stub `pathspec` only when it is absent and restore it afterward, append an ABI-matched context-server site-packages directory from `tests/conftest.py`, pin one canonical `uv run` pytest command in `AGENTS.md` and `tests/README.md`, and make the default-mode test read `git show :.opencode/cognitive-mode.json`.
- **Consequences:** The canonical suite fails on a staged or committed `"relay"` default, while an unstaged local relay override no longer fails collection. Foreign `server` modules and missing `pathspec` no longer break hybrid-graph or context-server collection.
- **Rollback:** Remove `tests/conftest.py`, restore the previous hybrid-graph imports and worktree mode read, and drop the canonical runner lines.

<!-- provenance: tasks/in-progress/522-fix-pytest-interpreter-parity-and-hybrid-graph-isolation.md -->

## [2026-12-27] ADR-021: Pin CWD-safe assembly, unified prompt loading, and upgrade prune checks

- **Context:** Assembler `--check` failed outside the repo, the ACP bridge still named the retired manual prompt, and `LLM.txt` still described retired Brain API credentials and incomplete upgrade prune checks.
- **Decision:** Add regression tests that run assembler `--check` from a foreign CWD, require `brain-viewer/acp_bridge.py` to load `system-prompt.md`, and require `LLM.txt` to prune the Claude manual twin, wait after restarts, and verify LiteLLM absence.
- **Consequences:** A CWD-relative assembler default, a restored manual-prompt fallback, or a missing upgrade prune check fails the suite.
- **Rollback:** Remove the new assertions and restore the previous assembler and bridge defaults.

## [2026-12-27] ADR-020: Pin the unified prompt and retired dual-mode artifacts

- **Context:** Prompt, harness, and LLM.txt tests still required the manual twin, stage manifest, stage artifacts, and the `9.106.0` install citation.
- **Decision:** Align surviving tests to `system-prompt.md` at `10.0.0`, `manual | relay`, the single-URL Prompt Composer, and absence of retired prompt artifacts. Keep relay chaining, human-gate idle, rtk, OpenUI, and fail-closed `automatic` coverage.
- **Consequences:** A restored manual prompt, stage artifact, or dual-mode composer selector fails the suite.
- **Rollback:** Restore the previous dual-prompt assertions and version pins.

## [2026-12-27] ADR-019: Pin no-provider bridge import and fail-closed automatic retirement

- **Context:** The automatic provider suite, session-ledger suite, spin-guard suite, and JEV suites described a transport the bridge no longer runs. Surviving coverage still has to prove import without that provider, fail-closed `automatic`, relay dispatch, and concurrent `brain_turn` isolation.
- **Decision:** Retire the provider-only test files and the shared provider double. Keep assembler freshness tests. Add `test_cognitive_mode_retires_automatic_and_defaults_to_manual` and `test_brain_bridge_server_runs_without_litellm_and_fails_closed_for_automatic`. Align raw-output recovery to persist through helper calls instead of a provider turn.
- **Consequences:** The offline suite fails if the provider dependency returns, if `automatic` unlocks the bridge, or if raw-output recovery again depends on a provider turn.
- **Rollback:** Restore the retired test files and the previous provider-turn assertions.

<!-- provenance: tasks/in-progress/518-retire-legacy-litellm-brain-runtime.md -->

## [2026-10-06] ADR-001: Initial Slice Baseline

- **Context:** Baseline documentation initialized via init-folder-docs.
- **Decision:** Adopting Living Folder Docs standard for this component.
- **Consequences:** All future structural or contract changes must be recorded here.
- **Rollback:** N/A (baseline adoption).

## [2026-10-21] ADR-002: Pin the plugin lanes, not just the compaction protocol

- **Context:** The prompt-sync suite pinned the compaction literals but no goal or todolist literal, so the two lanes that never fired were also the two lanes nothing guarded. A lane that can silently disappear from the assembled prompt is exactly the failure this task set out to remove.
- **Decision:** `test_shipped_prompt_is_plugin_blind` fails on any tool name, plugin name, state path, or channel tag leaking into the assembled artifact, and `test_executor_owns_all_three_plugin_lanes` pins the full lane surface (signatures, caps, stop-marker path, corrected line references) in the context executor; the obsolete compaction-protocol presence test is removed.
- **Consequences:** A regression that drops a lane trigger or restores a stale citation fails the blocking gate instead of shipping silently.
- **Rollback:** Remove the two test functions; no production code depends on them.

## [2026-11-13] ADR-003: The zen-bridge slice gets its own suite, offline

- **Context:** The zen-bridge slice is the live path for every brain turn, yet it had no tests at all. The gap was already on record in the archived migration task, and the 2026-11-13 hardening work added four behaviours (an explicit failure contract, a bounded body read, terminal-event detection and a structured request log) that a reviewer cannot check by reading alone.
- **Decision:** Add `test_zen_proxy.py` as a slice-local suite. It loads `zen-bridge/proxy.py` by path (never by import of the installed copy) and replaces the upstream with a fake response object, so no case spends gateway quota or touches the live gateway. Every case is named after the defect it prevents, so a regression names itself.
- **Consequences:** The failure contract, the body cap, the chunked decoder, the truncated-stream rule, the fail-loud environment parsing, the credential-free log line and the allowlist merge rules are now regression-guarded. The slice can no longer be changed without a test that runs offline in under ten seconds.
- **Rollback:** Delete `tests/test_zen_proxy.py` and the two lines in `tests/README.md`; no production code depends on the suite.

## [2026-11-18] ADR-004: Pin the OpenUI validity gate on both prompt surfaces

- **Context:** A malformed `openui-lang` `Table` program shipped to `openchamber_render` and was rejected because one cell was an array instead of a plain value. The agent contract had no signature table and no pre-render self-check, and the Brain prompt had no mirror.
- **Decision:** Add `test_openui_validity_gate_in_executor_and_fragment` to `test_prompt_sync.py`, asserting the signature, plain-cell, named-argument, and diagnostic rules in both `agents/cognitive-executor.md` and `prompts/fragments/09-hands_protocols.md`. Update the two version pins to `9.90.0`.
- **Consequences:** Removing either copy of the contract breaks the shipped-prompt gate, so prompt and agent drift cannot pass silently.
- **Rollback:** Delete the test function and restore the version pins; no runtime code depends on them.

## [2026-11-22] ADR-005: Pin the render call envelope on both prompt surfaces

- **Context:** A real `openchamber_render` call was rejected with `parameters: Expected object`. The existing test pinned the `openui-lang` program gate only, so the envelope defect had no regression guard.
- **Decision:** Add `test_render_call_envelope_in_executor_and_fragment`, asserting the `action`/`parameters` object shape, the object-not-string rule, one-payload rule, and rebuild-on-error directive in both `agents/cognitive-executor.md` and `prompts/fragments/09-hands_protocols.md`. Update both version pins to 9.90.1.
- **Consequences:** Removing either copy of the envelope contract breaks the shipped-prompt gate, the same as the program gate.
- **Rollback:** Delete the test function and restore the version pins; no runtime code depends on them.

## [2026-11-23] ADR-006: Re-anchor stale fixtures, isolate shared paths, keep the guard floor

- **Context:** After the task-419 prompt reword and a prompt-lane regeneration, 17 tests failed: three stale prose/structure fixtures in `test_mcp_servers.py`, five planner tests whose fixture deleted `PLANNER_USERS_CONFIG` (falling back to the real home auth config → 401 instead of 400/404/200/500), and a shared-path race in `test_skill_registry.py` (`.tmp-validate-check.json`, green alone, red in-suite).
- **Decision:** (1) Re-anchor the executor guard to the ZAC deny-resource surface and the drift-guard mutation to a phrase verified present in HEAD; change the splitter's stale VP regex/count (`2-space indent`, `== 3`) to the real column-0, five-block structure so the byte-identity round trip is lossless — no shipped prompt edits. (2) Fix planner auth isolation at the test fixture: point `PLANNER_USERS_CONFIG` at a non-existent temp path so `_load_user_config` falls back to open local mode (fail-open on missing config — the documented no-auth behavior, not a security guard). The server's 401 is correct RFC 9110 behavior; no production change. (3) Fix the skill-registry race by per-test `tmp_path` isolation, not retry/sleep masking. (4) No test deleted to reach green; guard floor held at 960 test functions and 4 pre-existing skip/xfails.
- **Consequences:** A future prompt regeneration that changes the VP block count or indentation requires a matching splitter update; the byte-identity gate catches any mismatch. Auth-enabled planner deployments still require real credentials; only the offline tests run open mode.
- **Rollback:** Revert the three test files (`test_mcp_servers.py`, `test_planner_409_regression.py`, `test_skill_registry.py`) plus `scripts/prompt-build/split_system_prompt.py`; no runtime auth or server code was changed.

<!-- provenance: tasks/in-progress/422-regenerate-stage-prompts-every-release.md -->

## [2026-11-24] ADR-007: Pin stage freshness and release ordering offline

- **Context:** Existing stage tests skipped missing artifacts and checked content shape, not freshness. A stale stage set could therefore pass while overriding the current full prompt.
- **Decision:** Add hermetic tests that generate into temporary directories, mutate one artifact, and require the freshness gate to fail. Pin runtime fallback, fresh-artifact serving, explicit override priority, and release-script ordering.
- **Consequences:** A clean clone needs no prebuilt `build/` tree to prove the gate. Stale full prompts, stale stage prompts, and deploy-before-check regressions all fail offline.
- **Rollback:** Remove the added tests and helpers; no production behavior depends on the tests.

<!-- provenance: tasks/in-progress/424-raw-first-brain-output.md -->

## [2026-11-24] ADR-008: Pin raw Brain output and deterministic recovery

- **Context:** A strict reject destroyed the raw provider answer before persistence, and no regression test proved artifact equality or Hands fallback safety.
- **Decision:** Add a hermetic recovery suite covering raw equality on strict and semantic reject, truthful block counts, diagnostics, compact transcript pointers, legacy artifacts, fence-corpus parity, and non-executable partial XML.
- **Consequences:** Future triage changes cannot silently replace raw output or weaken the executability gate; the helper and bridge share one parser contract.
- **Rollback:** Remove the recovery suite and helper; no production behavior depends on the tests.

## [2026-12-12] ADR-009: Pin OpenChamber/OpenUI removal by absence tests

- **Context:** The OpenChamber removal deletes the render contract, the executor tool line, and `docs/openchamber.md`. Without pinning tests, a later prompt edit could silently reintroduce the retired tools or the old version string.
- **Decision:** Rewrite the render-contract tests as absence tests over executor, fragment 09, and both shipped prompts; add the five `openchamber_*` names to the phantom-token catalog so every live Markdown surface is scanned; assert `docs/openchamber.md` stays deleted; bump pinned version expectations to 9.100.0.
- **Consequences:** RED failed on exactly the seven intended assertions before production edits and went GREEN after the purge and regeneration. Any future reintroduction fails offline in `tests/test_prompt_sync.py` or `tests/test_tool_catalog_truth.py`.
- **Rollback:** Restore the prior positive contract tests and version pins, drop the phantom tokens, and restore the deleted doc.

<!-- provenance: tasks/in-progress/464-drop-openchamber-and-purge-openui.md -->

## [2026-12-24] ADR-010: Pin the split review-approval relay and manual Step 8 closure contract

- **Context:** The prompt-sync suite split the executor on `### Review-approval relay (manual mode)`. That heading labeled an automatic `brain_turn` relay as manual, so a rename without a new pin would let the courier deadlock return unnoticed.
- **Decision:** Retarget the existing envelope test to the automatic heading. Add prompt-sync tests that require the courier heading, resolved-mode wording, an outside-XML Hands-chat literal, relayed verdict logging, a full-suite gate that passes with exit code 0 before move, Capability Preflight and Manual Mode Protocol alignment, and manual Step 8 wording that emits closure XML after Brain-chat approval without requiring the Hands-chat literal first. Automatic Step 8 must stay free of manual courier paste rules, and the manual Code Reviewer persona must keep the Hands-chat paste reminder.
- **Consequences:** A regression that restores the old heading, the Hands-first Step 8 order, an in-XML literal, a scheduled-only suite gate, or a preflight contradiction fails `tests/test_prompt_sync.py`.
- **Rollback:** Remove the new tests and restore the previous heading split and version pins.

<!-- provenance: tasks/in-progress/500-manual-closure-po-review-relay.md -->

## [2026-12-27] ADR-011: Pin same-turn Blueprint, voice normalization, always-English executors, and bounded emoji

- **Context:** Prompt version, brainstorm continuity, voice normalization, executor language gates, emoji policy, and the OpenUI skill ceiling can drift independently of assembler byte identity.
- **Decision:** Pin shipped `<system_version>` `9.105.0`. Add prompt-sync contracts for same-turn Step 3 Blueprint continuity with the Discovery halt preserved, portable voice-normalization wording without HQ path or non-English script leaks, always-English executor copies plus approval-literal bypass, and the bounded semantic emoji policy that still rejects emoji-only replies. Require the OpenUI skill to keep `Visual Composition Playbook` and `HQ Chat Boundary` while remaining under 23,000 bytes.
- **Consequences:** A regression that restores the previous version pin, drops same-turn Blueprint wording, leaks HQ paths, mirrors non-English input, or restores the blanket emoji ban fails offline.
- **Rollback:** Restore the previous version pins and remove the new contract tests.

<!-- provenance: tasks/in-progress/510-prompt-and-executor-upgrades-v9-105-0.md -->

## [2026-12-27] ADR-012: Pin relay ack, pause split, tri-mode docs, and LLM.txt 9.105.0

- **Context:** Relay client tests did not cover handoff extraction, paused export `409` classification, or `/relay/ack` spin halt. Prompt-sync and the install runbook also still described dual mode and cited `9.104.2`.
- **Decision:** Add relay runtime tests for handoff-id bounds, `RELAY_PAUSED` versus `RELAY_APPROVAL_REQUIRED`, ack-before-prompt ordering, spin halt without prompt submit, and fail-soft redacted ack warnings. Add prompt-sync coverage for tri-mode agent, skill, and doc wording, plus an LLM.txt test for `9.105.0` and relay cutover tokens.
- **Consequences:** A regression that acks a task-body handoff line, mislabels a paused export, or leaves stale install wording fails offline.
- **Rollback:** Remove the new test functions and restore the previous dual-mode assertions.

<!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->

## [2026-12-27] ADR-013: Pin friction sensor, 19-tool registry, and 9.106.0 version contracts

- **Context:** The new sensor, digest, and export tools plus the version bump could drift from prompt fragments, executor copies, and the install runbook without a blocking offline gate.
- **Decision:** Add `tests/test_friction_sensor.py` for the 4-category sensor matrix and fail-soft hooks. Pin the CustomContext registry at 19 tools. Update live version assertions to `9.106.0`. Add a prompt-sync contract for friction logs, digest/export tools, workspace `--body-file`, and forbidden executor tokens. Keep the single-governed HQ slug scan outside fragment 21.
- **Consequences:** A regression that leaks the HQ slug into consumer modules, restores `/tmp` body files, or ships a stale version pin fails offline.
- **Rollback:** Remove the new sensor suite and contract assertions, then restore the previous version pins and 16-tool registry.

<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->

## [2026-12-27] ADR-014: Pin brain-viewer launch-dependency parity and prompt SSE shutdown

- **Context:** The Brain ACP Chat user unit could omit a third-party import such as `httpx`, and open `/api/events` streams could ignore process shutdown until the ping timeout.
- **Decision:** Add offline tests in `tests/test_brain_viewer_relay_delivery.py` that AST-scan `brain-viewer/*.py` imports against the unit `ExecStart` and docs `uv run` flags, require `TimeoutStopSec=10` and `timeout_graceful_shutdown=5`, reject `2>/dev/null` in the operator guide, assert an open SSE stream finishes within 1.5s after `shutdown_event` with zero hub subscribers, and accept the live `cogntive:agent` tmux pane.
- **Consequences:** A missing launch dependency, a shutdown hang, or a refused Cursor Hands pane fails offline.
- **Rollback:** Remove the three regression tests and restore the previous unit, server, and docs launch lines.

<!-- provenance: tasks/in-progress/513-brain-viewer-httpx-unit-and-graceful-sse-shutdown.md -->

## [2026-12-27] ADR-015: Pin closure-negation bypasses and auto-delivery observability

- **Context:** Substring closure classification could treat a negated closure-tool reminder as closure XML, and blocked or failed auto-delivery left no warning log or SSE `reason`.
- **Decision:** Add `test_gate_classifier_closure_negation_and_adversarial_bypasses` for happy closure, negated implementation, and adversarial bypasses that must stay closure. Add assisted-mode relay tests that require auto-delivery of an approved implementation XML containing only a negated closure reminder, and that require `brain_viewer` warnings plus `relay_gate` `reason` fields when provenance blocks delivery or `deliver` raises.
- **Consequences:** A regression that restores substring closure matching, drops the approved negated-reminder delivery, or silences auto-delivery failure observability fails offline.
- **Rollback:** Remove the three regression tests and restore the previous classifier and server behavior.

<!-- provenance: tasks/in-progress/514-fix-closure-xml-classification-and-relay-observability.md -->

## [2026-12-27] ADR-018: Pin relay human-gate idle and blocked-closure provenance

- **Context:** Relay human gates could still be answered through the shell question tool, and a blocked closure XML hid the review that a later Manager approval needed.
- **Decision:** Add `test_executor_relay_mode_forbids_shell_question_tool_on_human_gates`, `test_relay_v2_human_gate_and_export_refusal_instruct_idle_without_shell_question`, `test_closure_provenance_allows_approval_after_blocked_closure_and_blocks_replays`, and `test_closure_autodelivers_after_prior_blocked_hands_closure`. The matrix covers idle metadata, raw gate text, approval after a blocked closure, replay denial, implementation and hotfix resets, and concurrent pure provenance checks.
- **Consequences:** A regression that restores shell approval on Relay gates, drops `hands_action`, or lets a blocked closure hide `PO_REVIEW_PENDING` fails offline.
- **Rollback:** Remove the four regression tests and restore the previous executor, relay client, and provenance behavior.

<!-- provenance: tasks/in-progress/517-relay-human-gate-idle-and-closure-provenance.md -->

## [2026-12-27] ADR-017: Pin Hands Working lamp, relay directive, ack SSE, and hidden login CSS

- **Context:** Session reads did not expose an active relay handoff, ack did not publish a completion event, assisted and auto prompts lacked a runtime relay directive, and the login CSS guard was not pinned offline. QA later found a `/relay` hydration race, ISO timestamp reset, fail-open ack `session_id`, and a display-only guard that left Bootstrap `::before` glyphs in the login snapshot.
- **Decision:** Add `test_active_handoff_hydrated_on_session_and_cleared_on_ack`, `test_ack_relay_publishes_relay_handoff_acked_sse_event`, `test_acp_bridge_relay_auto_directive_gating`, `test_active_handoff_isolated_across_concurrent_sessions`, `test_hands_working_lamp_lifecycle_and_show_login_cleanup`, and `test_static_assets_v21_and_hidden_login_a11y_css_guard`. The lamp test now rejects a `selectSession()` `/relay` fetch, accepts ISO-8601 elapsed time, ignores foreign or missing ack `session_id`, and settles `inbox_fallback`. The CSS test pins `[hidden] .bi::before` suppression. The hydration test asserts `created_at` is a positive integer.
- **Consequences:** A regression that drops lamp hydration, ack SSE, relay-directive gating, session isolation, login cleanup, timestamp parsing, ack session isolation, or the `?v=21` hidden icon guard fails offline.
- **Rollback:** Remove the six regression tests and restore the previous asset-version assertions.

<!-- provenance: tasks/in-progress/516-hands-working-lamp-relay-prose-and-login-a11y.md -->

## [2026-12-27] ADR-016: Pin relay chaining, viewer feedback, login a11y, and friction venv parity

- **Context:** Inbox-pointer Relay Mode chaining was undocumented, the chat UI ignored relay gate reasons and delivery targets, and the friction suite failed under the brain-bridge venv because `pathspec` lived only in the context-server venv.
- **Decision:** Add `test_executor_inbox_pointer_authorizes_relay_qa_review_chaining` and `test_node_viewer_js_relay_reason_delivery_badge_auto_and_login_a11y`. Teach `_load_context_server()` to append `mcp-context-server/.venv` site-packages when `pathspec` is missing.
- **Consequences:** A regression that restores copy-paste QA handoff, drops relay delivery feedback, or reintroduces the `pathspec` import failure fails offline.
- **Rollback:** Remove the two regression tests and restore the previous friction loader.

<!-- provenance: tasks/in-progress/515-full-auto-relay-chaining-ui-feedback-and-test-parity.md -->

## [2026-12-29] ADR-024: Pin `agy()` ZAC-safe default, passthrough, `LLM.txt` §7.11 parity, and Antigravity README

- **Context:** Nothing pinned `scripts/shell-aliases.sh` against unconditionally injecting `--dangerously-skip-permissions`, omitting `login|logout|usage` passthrough, or drifting `LLM.txt` §7.11 and `harnesses/cognitive-lead-agy/README.md` away from `settings.json.template` and the generated plugin contents.
- **Decision:** Add `agy()` dry-run regression tests (default ZAC-safe, explicit `--agent` under `set -u`, `AGY_SKIP_PERMISSIONS=1` opt-in without duplication, ACP/Brain non-inheritance, `login|logout|usage` passthrough), `LLM.txt` §7.11 JSON equality against `settings.json.template`, and `harnesses/cognitive-lead-agy/README.md` 3-agent/27-skill checks in `tests/test_antigravity_zac_guard.py`; add `repo.shell_aliases_agy_zac` unit tests in `tests/test_setup_smoke.py`; and update outdated default-bypass assertions in `tests/test_grok_gemini_adapters.py` and `tests/test_brain_harness_agents.py`.
- **Consequences:** All 7 assertions failed RED before production edits and pass GREEN afterward, preventing silent regression of interactive Antigravity ZAC enforcement or install-doc parity.
- **Rollback:** Revert the new/updated test assertions and drop this ADR.

## [2026-12-29] ADR-029: Retire Relay/Bridge Test Files and Add Legacy SQLite, 404, and Single-Mode Absence Guards

- **Context:** Retiring `mcp-brain-bridge`, `relay_v2`, `brain_turn`, and `brain-viewer` relay modules invalidated 6 standalone test files and relay/dual-mode assertions across 11 mixed test files.
- **Decision:** Rescue `test_brain_viewer_service_unit_and_docs_cover_all_third_party_imports` and cookie-authenticated `test_sse_events_exits_promptly_and_unsubscribes_on_shutdown_event` into `tests/test_brain_viewer.py`; delete the 6 retired test files (`test_brain_capability.py`, `test_brain_diff_attach.py`, `test_brain_preflight.py`, `test_brain_relay_v2.py`, `test_raw_output_recovery.py`, `test_brain_viewer_relay_delivery.py`); update the 11 mixed files to assert 7 MCPs and single-mode contracts; and add `test_store_opens_legacy_pre_539_sqlite_db_without_errors`, `test_retired_relay_routes_return_404`, and `test_single_mode_prompt_and_retired_relay_artifacts_absent`.
- **Consequences:** The suite verifies backward-compatibility on existing `acp-chat.sqlite` files, `404` on retired routes, and absence of retired relay files and prompt tokens.
- **Rollback:** Restore deleted test files and previous assertions from git history.
