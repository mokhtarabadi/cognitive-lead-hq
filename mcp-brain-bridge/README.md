# Slice: mcp-brain-bridge

## Duties

Brain Bridge MCP daemon: single-tool (`brain_turn`) path for planning, QA, and review turns. Modes are `manual` and `relay`. Legacy `automatic` fails closed to `manual`. The slice also keeps request preflight, capability preflight, raw-output persistence, and the deterministic `parse_brain_output.py` helper.

## Files

- `server.py` — MCP daemon entrypoint exposing `brain_turn` (only automation path). Public parameters include the optional trailing `force_attach` flag. Synchronous `server.brain_turn` remains a plain function. FastMCP registers an async `brain_turn` wrapper that runs the turn in `asyncio.to_thread` and emits a fail-soft keepalive every `MCP_KEEPALIVE_INTERVAL_S` (`15.0`) while the call is in flight. `ctx` stays hidden from the tool input schema. `relay` dispatches to `relay_v2.py`; every other resolved mode returns `MODE_LOCKED_MANUAL`.
- `parse_brain_output.py` — Shared deterministic Hands helper for inspecting and validating one persisted artifact without executing its XML.
- `capability.py` — Capability preflight mapping required tools to AVAILABLE/UNAVAILABLE. Surviving tests still import this module.
- `preflight.py` — Request validation (project_root must hold `tasks/`, memory binding) and cognitive-mode resolution (`manual`, `relay`; retired `automatic` fails closed to `manual`).
- `relay_v2.py` — Clean-room `brain_turn` v2 client. When mode is `relay`, it talks only to the loopback brain-viewer API v2 and returns executable Hands XML only after provenance-gated `/relay/export`.
- Per-turn artifacts: each persisted turn writes `tasks/.sessions/<session>/brain_outputs/<resp>_<uuid>.json` (`xml_blocks` + full raw output); the result's `output_address` points at it for truncated-tail recovery. An artifact whose serialized JSON exceeds the 5 MB session byte cap is skipped before temp-file creation and yields `output_address = None` while the turn continues. Retention is capped at 50 files / 5 MB per session, oldest-first. Artifact writes and retention pruning are serialized within the bridge process (RLock); abandoned `.tmp-` files are removed before each new write.
- `pyproject.toml` / `uv.lock` — Runtime deps and lockfile (`mcp[cli]>=1.0,<2.0`, `httpx>=0.27`).
- `context-reports/` — Generated context output (do not hand-read; feed via MCP).
- `context_paths` line slices: `brain_turn(context_paths=[...])` accepts
  a trailing `#Lstart-end` (inclusive 1-based lines) or `#Lstart-` (tail
  to EOF); out-of-range ends clamp, empty selections and malformed
  `#L` fragments on supported paths render as explicit `[unavailable: …]`
  labels. Unlisted-suffix files sniff as text only when valid UTF-8
  without NUL or disallowed Unicode control characters (tab, LF, CR,
  form feed allowed); anything else renders `[unavailable: …]`.

Retired with the automatic provider path: `jev_adapter.py`, `jev_live.py`, `loop_guard.py`, and `session_ledger.py`.

## Key Risks & Invariants

- Single-tool invariant: no second tool or slash-command path may bypass `brain_turn`.
- Helpers (`capability`, `preflight`) stay stdlib-only and importable without MCP runtime so tests stay offline.
- `relay` is the only mode that opens a network call, and that call is loopback-only.
- Raw Brain output is persisted before oversized pointer shaping. Hands recover the full text from `output_address`.
- `parse_brain_output.py` stays intact and reuses `extract_xml_blocks` plus `validate_hands_xml_blocks` from `server.py`.

## Relay Mode (brain_turn v2)

`mode: "relay"` in `<project>/.opencode/cognitive-mode.json`, or `COGNITIVE_MODE=relay`, routes `brain_turn` through `relay_v2.py`. `manual` still locks the bridge. Legacy `automatic` fails closed to `manual`. Invalid mode values still fail closed to `manual`.

- `BRAIN_VIEWER_URL` defaults to `http://127.0.0.1:8110`. Only loopback hosts (`127.0.0.1`, `localhost`, `::1`) are accepted. Non-loopback URLs, embedded credentials, queries, and fragments fail closed as `RELAY_NON_LOOPBACK_URL`.
- Bearer token precedence is `BRAIN_VIEWER_TOKEN`, then `BRAIN_VIEWER_TOKEN_FILE`, then `~/.config/opencode/brain-viewer-relay.token`. The file must be a non-symlink with mode `0600`. Mint with `uv run python brain-viewer/server.py --create-token brain-bridge-v2 --token-scopes read,chat,relay --out-file <path>`.
- `BRAIN_RELAY_TIMEOUT_S` defaults to `900`. `BRAIN_RELAY_MAX_PROMPT_CHARS` defaults to `400000`. The owned HTTP client sets `trust_env=False` so ambient proxies cannot intercept loopback traffic.
- The client resolves the bound session, submits the prompt with `sender=hands`, waits on `GET /api/events?session_id=...`, and falls back to `GET /api/sessions/{sid}/turns/{turn_id}` after a fast turn, a post-subscribe race, or an SSE drop. Continuous `chunk` or `thought` frames also re-poll the turn every `SSE_STREAM_POLL_INTERVAL_S` (`15.0`) even when the stream never emits `ping`. `RelayV2Client.export_handoff` posts `deliver_tmux=False` so Bearer export stays inbox-only. Timeout returns `RELAY_TIMEOUT` and does not call `/cancel`.
- `/relay/export` provenance: `HANDS_DISCOVERY` and `HANDS_HOTFIX` may export from a `sender="hands"` turn. `HANDS_IMPLEMENTATION` and `HANDS_CLOSURE` export only when the assistant XML directly follows the Manager approval turn in Brain ACP Chat. A later `sender="hands"` prompt does not unlock that gate. Unapproved export withholds `xml_blocks`, returns `REPORT` with `RELAY_APPROVAL_REQUIRED`, and still persists the raw reply. Paused or capped export `409` responses return `RELAY_PAUSED` instead.
- `relay["hands_action"]` is `execute_handoff` when executable XML is returned, `idle_wait_for_brain_chat` when `gate_required` is true, and `idle` otherwise. Human-gate, paused, and export-refusal outputs end with an instruction to stop, go idle, and not invoke the shell question tool. Human-gate text keeps the raw Brain reply and does not add withheld-XML wording.
- Follow-up turns that echo `Handoff-ID: <handoff_id>` on the raw caller prompt post `/relay/ack` before `/prompt`. The ack carries the staged 32-hex `diff_hash` when `include_diff` produced a non-empty diff. A spin or pause ack returns `RELAY_PAUSED` and never submits the prompt. Ack `404` and transport errors stay fail-soft in `ack_warning`, with the Bearer token redacted.
- After a completed `QA_PASSED` turn, a Code Reviewer turn in the same Brain session may send compact hash-match references instead of re-uploading an unchanged diff, task file, and `context_paths`. The real 32-hex `diff_hash` is still computed from the full diff and still posted on `/relay/ack`. Hash-only reuse state lives at `tasks/.sessions/relay-payload-state.json` with mode `0600`, symlink refusal, and no raw diff or file bodies. The full payload is re-attached when the diff or an attached file changes, the Brain `session_id` or `acp_session_id` switches, a compaction marker or usage drop appears, the prior diff was truncated, the prior turn was not `QA_PASSED`, or `force_attach=True` / `BRAIN_RELAY_FORCE_ATTACH` is set. Corrupt or unreadable state falls back to a full upload and never fails the turn.
- `summarize_generated_diff` shortens Brain attach payloads in `build_diff_attach`, `_failsafe_qa_attach`, and `_diff_candidate`. Lockfiles (`uv.lock`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`), generated `harnesses/` copies, and `R098`-`R100` `tasks/archive/` renames attach as compact `--name-status` / `--stat` lines with 16-hex raw section digests. Hand-authored code, doc, and test hunks stay verbatim. `BRAIN_DIFF_SUMMARIZE_GENERATED=0` disables summarization. The raw Factual Git Diff on disk is unchanged.
- Passive relay friction is fail-soft. Ack warnings, relay pauses, relay timeouts, and paused export turns append one JSONL record to `tasks/.sessions/friction-sensors.jsonl` with mode `0600`, symlink refusal, and token redaction. A sensor write never fails a relay turn. The helper stays stdlib-only and does not import `mcp-context-server`.
- Post-deploy cutover: copy the updated bridge into the `mcp-brain.service` install, mint the `0600` token against the live brain-viewer database, and restart only when the Manager orders that cutover. This slice does not restart the unit.

## Stage Gate

`brain_turn(stage=...)` is still validated by `preflight.ALLOWED_STAGES`: `plan`, `implement`, `qa`, `review`, `sprint`, `planner`, `closure`, and `brainstorm`. An unknown stage string is rejected loudly (`PreflightError`). The bridge no longer loads stage prompt artifacts.

## Oversized Output Path

Results above BRAIN_OUTPUT_INLINE_MAX arrive as pointers: the output field begins with the brain-output marker naming the artifact path (output_address), extracted XML moves to the same artifact under xml_blocks with block_count and an xml pointer line inline, and the output/xml_blocks strings keep their existing inline shape below the cap. Additive block_count and diagnostics metadata is present on every result. When no artifact address exists, nothing is stubbed. Full text under full_output, extracted blocks under xml_blocks.

## Raw Output Before Triage

The bridge captures immutable Brain reply text before XML extraction, semantic validation, and hint or reject rewriting. The per-turn artifact persists that text under `full_output`; the inline result may instead carry a bounded preview plus `output_address`. Strict and semantic reject previews never replace the persisted raw text. Persistence remains best-effort: if the artifact cannot be written, `output_address` is `None`, `diagnostics.raw_persisted` is `false`, and the turn still returns its preview.

Artifacts add three fields without changing existing consumers:

- `block_count` (int): number of XML blocks retained for the turn; rejects retain zero.
- `raw_bytes` (int): UTF-8 byte length of the raw reply text.
- `diagnostics` (object):
  - `code`: strict reject code or `XML_SEMANTIC_REJECT`; `null` when no reject code applies.
  - `withheld_chars` (int): character-count gap between the raw text and the inline preview.
  - `raw_bytes` (int): UTF-8 byte length of the raw reply text.
  - `raw_persisted` (bool): whether the raw-text artifact write succeeded.

Hands inspects a persisted artifact with the shared deterministic helper from the project root:

```bash
python3 mcp-brain-bridge/parse_brain_output.py <artifact-path>
```

The helper re-parses `full_output`, applies the bridge's extraction and Hands semantic checks, and emits JSON containing `blocks`, `block_count`, `validation_problems`, and `executable`. It reports rather than executes content. Malformed, truncated, or contract-incomplete XML remains visible in the artifact but has `executable: false`; it is never repaired into an executable block. Legacy artifacts without the additive keys remain readable.

## Sprint and Planner Stages

sprint and planner are first-class stages alongside plan, implement, qa, review, closure, and brainstorm, present in the preflight enum and the routing manifest. Manager-term aliases (code review, planning) map to review and plan; the manifest description records the map. A regression test rejects any invalid stage literal in prompt-facing Markdown.

## Manual-Mode Lock

`preflight.resolve_cognitive_mode` resolves the code-backed switch before any transport: `COGNITIVE_MODE` wins, then `<project_root>/.opencode/cognitive-mode.json`, then fail-closed `("manual", "default:manual")`. Legacy `automatic` fails closed to `manual` with source `deprecated:automatic->manual`. Invalid env values and malformed config fail closed to `manual`. `brain_turn` calls the resolver immediately after request preflight. A locked result returns a standard REPORT with `diagnostics.code = MODE_LOCKED_MANUAL`, `model = manual-locked`, and guidance that names `relay`. Only `relay` dispatches a turn.

Multi-project root resolution: when more than one project is active, every brain_turn call MUST pass project_root for the project that turn belongs to, or launch that project with BRAIN_PROJECT_ROOT set to that project's absolute path. Resolution order: the project_root parameter wins, then BRAIN_PROJECT_ROOT, then BRAIN_WORKSPACE_ROOT, then the bridge install directory. Reaching the install-directory fallback is a defect signal, not a feature — the bridge is a singleton on port 8105 and its install directory is shared by every project.

Resolution contract: see docs/brain-bridge.md, section Multi-Project Root Resolution.
