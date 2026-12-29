# Slice: tests

## Duties

Offline-only verification suite for the HQ platform: Brain Bridge relay and fail-closed mode locks, capability/preflight, diff attach, bundling, prompt sync, skill registry, and MCP server contracts.

## Files

- `test_raw_output_recovery.py` — Raw-before-triage persistence, truthful counts, deterministic helper, oversized pointer shaping, and partial-block non-executability.
- `test_brain_capability.py` / `test_brain_preflight.py` — Capability manifest, request preflight gates, retired `automatic` fail-closed resolution, and unset-mode default to `manual`.
- `test_brain_diff_attach.py` — Diff attachment on QA/reviewer turns.
- `test_bundle_tasks.py` — META bundling, verbatim preservation, auto-archive moves.
- `test_prompt_sync.py` — Assembled prompt equals committed `system-prompt.md` (rtk mandate included).
- `test_versioning_skill_portability.py` — Rejects harness literals in the portable release core and preserves the optional profile.
- `test_executor_recovery_gate.py` — Pins mandatory recovery for omitted, truncated, and Brain-pointered output.
- `test_brain_orchestration_skill.py` — Pins Brain participants, seats, stages, gates, and portable authority wording.
- `test_brain_relay_v2.py` — Clean-room relay client: loopback guards, export provenance, `RELAY_PAUSED` split, `Handoff-ID:` ack spin guard, no-provider import proof, and concurrent `brain_turn` isolation.
- `test_brain_viewer.py` — Includes fail-closed closure classification for negated tool mentions, `fail closed` scans, adversarial clause-break bypasses, a Node matrix for relay gate reason, delivery badge, auto-loop styling, and login workspace a11y, plus the Hands Working lamp lifecycle, ISO elapsed parsing, ack session isolation, the `?v=21` hidden-login `::before` CSS guard, closure provenance after a blocked `HANDS_CLOSURE`, and Grok exclusion from `DEFAULT_HARNESSES` with fail-closed `_grok_brain_args`.
- `test_brain_viewer_relay_delivery.py` — Safe tmux pointer delivery, pause/spin guards, Telegram gates, AST launch-dependency parity, prompt SSE shutdown, `cogntive:agent` pane acceptance, approved auto-delivery of implementation XML that only negates the closure tool, warning-log plus SSE `reason` coverage for provenance blocks and delivery errors, `active_handoff` hydration, `relay_handoff_acked` SSE, relay-directive gating, cross-session handoff isolation, and closure auto-delivery after a prior blocked `HANDS_CLOSURE`.
- `test_stage_prompts.py` — Preflight stage gate, single-prompt assembler freshness, and prompt-surface stage literals. Generated stage-artifact contracts are retired with the unified prompt.
- `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
- `test_friction_sensor.py` — Offline friction recording, digest aggregation, Manager-gated export, and fail-soft QA/commit/relay hooks. `_load_context_server()` appends the context-server venv site-packages when `pathspec` is missing from the active test venv.
- `test_prompt_sync.py` — Also pins inbox-pointer Relay Mode authorization and zero-copy-paste QA/review chaining in the executor and generated harness copies.
- `fixtures/` — Shared fixtures for deterministic comparisons (plus `test_setup_smoke.py` covering unit files, all 8 harnesses, `smoke_test_setup.py`, `repo.shell_aliases_agy_zac`, Grok-shadowed `cursor-agent` identity, realpath-before-`--version`, empty/whitespace version output, and a `cursor)` arm that must invoke the identity guard, and `test_antigravity_zac_guard.py` covering ZAC hook rules, `agy()` ZAC-safe default/opt-in and `login|logout|usage` passthrough, `LLM.txt` §7.11 JSON parity, and `harnesses/cognitive-lead-agy/README.md`).
- `conftest.py` — Appends an ABI-matched `mcp-context-server/.venv` site-packages directory only when `pathspec` is absent, so targeted `mcp-brain-bridge/.venv` collection succeeds without shadowing the active interpreter.
- `test_hybrid_graph.py` — Hybrid graph behavior plus unique-module `importlib` loads, so `sys.modules["server"]` never collides with `brain-viewer/server.py` and comment-extractor runs never leak a `MagicMock` `pathspec`.

- `test_setup_smoke.py` (Task 535 additions) — `test_shell_aliases_oc_hands_supports_dry_run_and_passes_args_under_set_u`, `test_opencode_plugin_manifest_and_config_parity`, and `test_llm_txt_opencode_permissions_and_brain_timeout_parity` pin the OpenCode launcher dry-run/argument parity, plugin manifest/config/template parity, and LLM.txt OpenCode permission/timeout parity.
- `test_grok_gemini_adapters.py` & `test_setup_smoke.py` (Task 536 additions) — `test_shell_aliases_grok_omits_agent_dedups_always_approve_and_passes_daemon_subcmds`, `test_grok_zac_guard_blocks_run_terminal_command_and_run_terminal_cmd`, `test_grok_plugin_manifest_and_registry_match_live_contract`, `test_check_repo_configs_validates_grok_shell_alias_no_agent_and_passthrough`, and `test_check_host_clis_validates_live_grok_config_invariants` pin the Grok `2.0.31` no-`--agent` launcher, ZAC shell-tool deny coverage, manifest/registry counts, and live config smoke invariants.
- `test_brain_harness_agents.py` & `test_setup_smoke.py` — `test_grok_brain_profile_disables_all_template_mcp_servers`, `test_grok_docs_web_shell_and_zed_acp_match_live_contract`, and `test_check_harness_invariants_requires_grok_mcp_policy` pin the 23-ID deny list, live Grok docs contract, and `tool = "mcp"` smoke policy.
- `test_setup_smoke.py` — `test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy` pins `install.grok_hooks` validation for `run_terminal_command`/`run_terminal_cmd` across `hooks/` and any legacy `scripts/` copy.

## Canonical collecting runner

Full `tests/` collection uses this command, identical to `AGENTS.md`:

`rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`

Retired with the automatic provider path: `test_brain_bridge.py`, `test_brain_responses_alignment.py`, `test_jev_adapter.py`, `test_jev_live.py`, `test_session_lifecycle.py`, `test_loop_guard.py`, and `litellm_double.py`.

## Test isolation & fixture re-anchoring

Offline tests must own every path they write. Use the pytest `tmp_path` fixture for scratch files instead of a repo-root fixed path (a shared `.tmp-validate-check.json` caused an in-suite-only race). Planner tests point `PLANNER_USERS_CONFIG` at a non-existent temp path for open local mode; deleting the env var falls back to the real home auth config and returns 401. Prompt-structure fixtures re-anchor to contract strings verified present in HEAD; when the assembled prompt's validation_phase blocks change, update the splitter's regex/count together with the byte-identity gate. See `DECISIONS.md` ADR-006.

## Key Risks & Invariants

- Offline only: live LLM HTTP paths are never touched in tests.
- Prompt-sync tests are blocking gates; a drifted `system-prompt.md` must fail.
- Prompt-sync also pins same-turn brainstorm Blueprint continuity, voice-normalization portability, always-English executor copies, and the bounded semantic emoji policy.
- Prompt-sync and the LLM.txt suite pin `manual | relay` wording, the `10.0.2` install citation, relay cutover checks, the 19-tool registry, and the single-governed HQ slug guard.
- The retired OpenChamber render surface is pinned by absence: prompt-sync and tool-catalog tests fail if any `openchamber_*` tool name or the old render contract returns to a live prompt, agent, or docs surface.
- Golden files are versioned truth; update them only with the behavior change that justifies the diff.
- The zen-bridge suite replaces the upstream with a fake response object, so it never spends gateway quota.
- Cursor ACP and setup-smoke tests fail closed when PATH `cursor-agent` reports a Grok identity, including resolved Grok paths that must not be executed, case-insensitive markers, stderr-only banners, and whitespace-only `--version` output.
