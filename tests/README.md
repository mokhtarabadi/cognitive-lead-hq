# Slice: tests

## Duties

Offline-only verification suite for the HQ platform: bundling, prompt sync, skill registry, `brain-viewer` core API/UI/SQLite compatibility, MCP server contracts, and setup smoke checks.

## Files

- `test_bundle_tasks.py` — META bundling, verbatim preservation, auto-archive moves.
- `test_prompt_sync.py` — Assembled prompt equals committed `system-prompt.md` (single-mode workflow, `rtk` mandate included), plus `test_single_mode_prompt_and_retired_relay_artifacts_absent`.
- `test_versioning_skill_portability.py` — Rejects harness literals in the portable release core and preserves the optional profile.
- `test_executor_recovery_gate.py` — Pins mandatory recovery for omitted, truncated, and Brain-pointered output.
- `test_brain_orchestration_skill.py` — Pins Brain participants, seats, stages, gates, single supervised workflow, and portable authority wording.
- `test_brain_viewer.py` — Core `brain-viewer` API/UI/auth/SSE tests, `test_brain_viewer_service_unit_and_docs_cover_all_third_party_imports`, cookie-authenticated `test_sse_events_exits_promptly_and_unsubscribes_on_shutdown_event`, `test_store_opens_legacy_pre_539_sqlite_db_without_errors`, `test_retired_relay_routes_return_404`, `?v=21` hidden-login `::before` CSS guard, and Grok exclusion from `DEFAULT_HARNESSES`.
- `test_stage_prompts.py` — Single-prompt assembler freshness and prompt-surface stage literals (retired `preflight` gate removed).
- `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
- `test_friction_sensor.py` — Offline friction recording, digest aggregation, Manager-gated export, and fail-soft QA/commit hooks. `_load_context_server()` appends the context-server venv site-packages when `pathspec` is missing from the active test venv.
- `fixtures/` — Shared fixtures for deterministic comparisons (plus `test_setup_smoke.py` covering unit files, all 8 harnesses, `check_retired_relay_absent`, `repo.shell_aliases_agy_zac`, Grok-shadowed `cursor-agent` identity, `install.grok_hooks`, and `test_antigravity_zac_guard.py`).
- `conftest.py` — Appends an ABI-matched `mcp-context-server/.venv` site-packages directory only when `pathspec` is absent.
- `test_hybrid_graph.py` — Hybrid graph behavior plus unique-module `importlib` loads, so `sys.modules["server"]` never collides with `brain-viewer/server.py`.
- `test_setup_smoke.py` (Task 535 additions) — `test_shell_aliases_oc_hands_supports_dry_run_and_passes_args_under_set_u`, `test_opencode_plugin_manifest_and_config_parity`, and `test_llm_txt_opencode_permissions_parity` pin the OpenCode launcher dry-run/argument parity, plugin manifest/config/template parity, and LLM.txt OpenCode 7-MCP permission parity.
- `test_grok_gemini_adapters.py` & `test_setup_smoke.py` (Task 536 additions) — pin the Grok `2.0.31` no-`--agent` launcher, ZAC shell-tool deny coverage, manifest/registry counts, and live config smoke invariants.
- `test_brain_harness_agents.py` & `test_setup_smoke.py` — pin the 23-ID deny list, live Grok docs contract, and `tool = "mcp"` smoke policy.
- `test_setup_smoke.py` — `test_check_host_clis_validates_live_grok_hooks_and_stale_scripts_copy` pins `install.grok_hooks` validation for `run_terminal_command`/`run_terminal_cmd` across `hooks/` and any legacy `scripts/` copy.

## Canonical collecting runner

Full `tests/` collection uses this command, identical to `AGENTS.md`:

`rtk test uv run --offline --project mcp-context-server --with pytest --with agent-client-protocol==0.12.1 python -m pytest tests/ -q`

Retired with the automatic/relay paths: `test_brain_bridge.py`, `test_brain_responses_alignment.py`, `test_jev_adapter.py`, `test_jev_live.py`, `test_session_lifecycle.py`, `test_loop_guard.py`, `litellm_double.py`, `test_brain_capability.py`, `test_brain_diff_attach.py`, `test_brain_preflight.py`, `test_brain_relay_v2.py`, `test_raw_output_recovery.py`, and `test_brain_viewer_relay_delivery.py`.

## Test isolation & fixture re-anchoring

Offline tests must own every path they write. Use the pytest `tmp_path` fixture for scratch files instead of a repo-root fixed path. Planner tests point `PLANNER_USERS_CONFIG` at a non-existent temp path for open local mode. Prompt-structure fixtures re-anchor to contract strings verified present in HEAD. See `DECISIONS.md` ADR-006.

## Key Risks & Invariants

- Offline only: live LLM HTTP paths are never touched in tests.
- Prompt-sync tests are blocking gates; a drifted `system-prompt.md` must fail.
- Single-mode absence guard fails if retired relay files or prompt tokens return.
- The retired OpenChamber render surface is pinned by absence.
- Golden files are versioned truth; update them only with the behavior change that justifies the diff.
- The zen-bridge suite replaces the upstream with a fake response object, so it never spends gateway quota.
- Cursor ACP and setup-smoke tests fail closed when PATH `cursor-agent` reports a Grok identity.
