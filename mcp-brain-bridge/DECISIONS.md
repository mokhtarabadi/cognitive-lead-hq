# Architectural Decisions: mcp-brain-bridge

## [2026-12-29] ADR-027: Multi-project attachment labels, updated capability catalog, and legacy kwarg documentation

- **Context:** `_build_task_attach`, `build_diff_attach`, `_task_candidate`, and `_diff_candidate` computed relative labels against `_workspace_root()` instead of the caller's explicit `project_root`, collapsing external project paths to bare filenames. `capability.py` also omitted `browser_`, planner tools, and `sprint`/`planner`/`brainstorm` stages.
- **Decision:** Resolve relative labels against `(Path(project_root) if project_root else _workspace_root()).resolve()`, register `browser_`, all 11 planner tools, and the three missing stages in `capability.py`, and document `system_prompt_path` and `risk_tier` as ignored legacy kwargs without removing caller compatibility.
- **Consequences:** External projects preserve `tasks/qa/...` labels in Brain attachments, capability preflight matches the live MCP fleet, and legacy test callers stay compatible.
- **Rollback:** Restore `_workspace_root()` label computation and revert `capability.py` additions.

## [2026-12-28] ADR-026: Pure generated-diff summarization on Brain QA and Relay attach

- **Context:** Large release diffs attached full lockfile, generated `harnesses/` copies, and archive-rename hunks to QA and review turns. Those payloads approached the 400k relay cap and truncated hand-authored hunks that the Brain still had to judge.
- **Decision:** Add a pure stdlib `summarize_generated_diff` parser in `server.py` and call it from `build_diff_attach` and `_diff_candidate` before cap and fence guards. Summarize only lockfile basenames, paths entirely under `harnesses/`, and `R098`-`R100` renames into `tasks/archive/`. Keep every other hunk verbatim. Embed a 16-hex SHA-256 of each summarized raw section so `diff_hash` and QA-to-review dedup stay sensitive to a one-character generated edit. Leave the on-disk Factual Git Diff unchanged. Honor `BRAIN_DIFF_SUMMARIZE_GENERATED=0` as a raw-attach opt-out.
- **Consequences:** Generated bloat no longer crowds hand-authored hunks out of the 400k attach. A changed summarized section still changes the relay hash. Direct archive edits, low-similarity renames, and moves out of `harnesses/` stay verbatim.
- **Rollback:** Remove the summarizer helpers and the two call sites, and restore the previous verbatim attach path.

<!-- provenance: tasks/in-progress/525-summarize-large-generated-diffs-in-relay-qa-attach.md -->

## [2026-12-28] ADR-025: Hash-gated QA-to-Review relay payload deduplication

- **Context:** Chaining `QA_PASSED` into a Code Reviewer turn in the same Brain ACP Chat session re-uploaded the same staged diff, task file, and `context_paths`, even when nothing had changed.
- **Decision:** Keep hash-only per-session reuse state in `tasks/.sessions/relay-payload-state.json` (`0600`, symlink-refusing, atomic replace). On a review turn after `QA_PASSED`, replace unchanged attachments with compact hash-match references. Re-attach the full payload when the diff or an attached file changes, the Brain session or ACP session switches, a compaction boundary or usage drop occurs, the prior diff was truncated, `force_attach` or `BRAIN_RELAY_FORCE_ATTACH` is set, or the saved state is missing or corrupt. Always keep the real 32-hex `diff_hash` for `/relay/ack`.
- **Consequences:** An unchanged QA-to-review chain sends a smaller prompt without hiding a changed diff. A stale or unsafe state file fails closed to a full upload and does not fail the turn.
- **Rollback:** Remove the dedup helpers and state file, restore unconditional attachment in `compose_relay_prompt`, and drop the optional `force_attach` parameter.

<!-- provenance: tasks/in-progress/528-dedup-unchanged-qa-to-review-relay-payloads.md -->

## [2026-12-28] ADR-024: Streaming turn poll and async brain_turn keepalive

- **Context:** A continuous SSE chunk stream could finish a Brain turn without a `ping` or `done` frame, so `wait_for_turn` kept reading until the idle window expired. A long synchronous MCP `brain_turn` could also sit silent past the client idle timeout. Bearer export that also pasted a tmux pointer doubled Hands delivery while the caller was still waiting.
- **Decision:** Re-poll `GET /turns/{turn_id}` every `SSE_STREAM_POLL_INTERVAL_S` (`15.0`) during non-terminal SSE frames, and post `deliver_tmux=False` from `RelayV2Client.export_handoff`. Keep synchronous `server.brain_turn` unchanged. Register an async FastMCP `brain_turn` wrapper that runs the turn in `asyncio.to_thread` and emits a 15-second fail-soft keepalive, cancelling that task in `finally`.
- **Consequences:** A finished turn is observed during a chunk-only stream. MCP clients receive progress or log keepalives without a second tool. Sync unit tests still call `server.brain_turn` directly.
- **Rollback:** Restore the previous wait loop, export payload, and decorated synchronous `brain_turn`.

<!-- provenance: tasks/in-progress/527-fix-relay-double-delivery-and-long-turn-keepalive.md -->

## [2026-12-27] ADR-023: Retire legacy LiteLLM automatic Brain transport and lock bridge to manual | relay

- **Context:** The surviving runtime is Brain ACP Chat Relay. Keeping the automatic provider transport, JEV routing, JSONL transcripts, and LiteLLM dependency left a second `brain_turn` path after relay cutover.
- **Decision:** Lock `COGNITIVE_MODES` to `manual` and `relay`. Legacy `automatic` fails closed to `manual` with source `deprecated:automatic->manual`. `brain_turn` dispatches only `relay` to `relay_v2.py` and otherwise returns `MODE_LOCKED_MANUAL`. Remove the automatic provider modules and the LiteLLM dependency. Keep `parse_brain_output.py` and `capability.py`.
- **Consequences:** The bridge imports with `mcp` and `httpx` only. Manual, unset, invalid, and retired automatic switches return `MODE_LOCKED_MANUAL` with relay guidance. Prompt-lane assembler tests stay until the later prompt-retirement work.
- **Rollback:** Restore the deleted automatic-path modules, the LiteLLM dependency, and the previous tri-mode resolver.

<!-- provenance: tasks/in-progress/518-retire-legacy-litellm-brain-runtime.md -->

## [2026-12-27] ADR-022: Relay hands_action and human-gate idle footer

- **Context:** Relay turns returned a human-gate report without telling Hands to stop. Callers could still open a shell approval prompt, and the answer would not count as a Brain ACP Chat Manager turn.
- **Decision:** `run_relay_turn` sets `relay["hands_action"]` to `execute_handoff`, `idle_wait_for_brain_chat`, or `idle`. Paused, approval-required, and export-failed outputs append an idle footer. `HUMAN_GATE_REQUIRED` keeps the raw Brain reply and appends an idle notice that does not use withheld-XML wording.
- **Consequences:** Relay callers can idle on a gate without a second terminal approval path. Existing plan-gate assertions stay valid because the raw plan text remains in `output`.
- **Rollback:** Remove `hands_action` and the idle footer sentences from `relay_v2.py`.

<!-- provenance: tasks/in-progress/517-relay-human-gate-idle-and-closure-provenance.md -->

## [2026-12-27] ADR-021: Fail-soft passive relay friction capture

- **Context:** Relay pauses, timeouts, and ack warnings were visible only in the turn report, so a later retrospective could not reconstruct them from a durable project log.
- **Decision:** Add `_record_passive_relay_friction` in `relay_v2.py`. It writes one redacted JSONL event to `tasks/.sessions/friction-sensors.jsonl` for ack warnings, spin or pause acks, `RELAY_TIMEOUT`, and paused export. The helper refuses symlink paths, uses `O_NOFOLLOW` and mode `0600`, and swallows every exception so a sensor failure never breaks a relay turn.
- **Consequences:** Relay friction becomes digestible later without coupling the bridge to the context-server module or changing relay status codes.
- **Rollback:** Remove `_record_passive_relay_friction` and its four call sites. Relay behavior otherwise stays unchanged.

<!-- provenance: tasks/in-progress/512-passive-friction-sensor-and-hq-exporter.md -->

## [2026-12-27] ADR-020: Relay pause classification and Handoff-ID ack spin guard

- **Context:** Relay export `409` responses always mapped to `RELAY_APPROVAL_REQUIRED`, so a paused session looked like a missing Manager approval. Follow-up Hands turns also had no client hook for `/relay/ack`, so the viewer spin guard never saw the staged diff hash.
- **Decision:** Split export `409` handling: `relay_paused: true` or a `relay is paused` detail returns `RELAY_PAUSED`; other `409` responses stay `RELAY_APPROVAL_REQUIRED`. Extract `Handoff-ID:` only from the raw caller prompt, post `/relay/ack` before `/prompt`, attach a 32-hex SHA-256 `diff_hash` when `include_diff` yields a non-empty diff, halt on spin or pause without submitting the prompt, and fail soft on ack `404` or transport errors with token redaction.
- **Consequences:** Paused sessions surface a resume instruction instead of approval wording. Quoted handoff lines inside task bodies cannot fire an ack. The live viewer and `server.py` stay unchanged.
- **Rollback:** Remove `extract_handoff_id`, `ack_handoff`, the `diff_hash` prompt metadata, and the `RELAY_PAUSED` export split, then restore the previous approval-only `409` mapping.

<!-- provenance: tasks/in-progress/511-tri-mode-relay-executor-skills-and-llm-txt-sync.md -->

## [2026-12-27] ADR-019: Clean-Room brain_turn v2 Relay Mode over Brain Viewer API v2

- **Context:** automatic `brain_turn` still spoke LiteLLM and a legacy JSONL transcript, while Brain ACP Chat already exposes loopback API v2, SSE, and provenance-gated inbox export. A relay client had to reuse that live chat without importing LiteLLM, JEV, or the old transcript path, and without changing the viewer gate.
- **Decision:** add cognitive mode `relay` beside `manual` and `automatic`. `mcp-brain-bridge/relay_v2.py` is a clean-room client: loopback-only URL, `0600` non-symlink token, injectable HTTP client and clocks, SSE at `/api/events?session_id=...` with authoritative turn polling, and executable `xml_blocks` only after `POST /relay/export` returns HTTP 200. Path 2 keeps `brain-viewer/relay.py` provenance unchanged: discovery and hotfix XML may export from a Hands turn; implementation and closure XML export only directly after the Manager approval turn, and a later Hands prompt stays `RELAY_APPROVAL_REQUIRED`.
- **Consequences:** `manual` still returns `MODE_LOCKED_MANUAL`. `automatic` keeps the LiteLLM path. Relay turns persist raw output under the project session artifacts and never write `transcript.jsonl`. Operators must mint a `read,chat,relay` token and point `BRAIN_VIEWER_URL` at loopback before enabling `relay`. The deployed `mcp-brain.service` copy is not restarted by this change.
- **Rollback:** remove `relay_v2.py`, restore `COGNITIVE_MODES` to `manual` and `automatic`, drop the relay dispatch in `server.py`, and delete the relay tests and docs. Viewer provenance needs no rollback because it was not modified.

## [2026-12-03] ADR-017: Live JEV routing wired opt-in behind the pure resolver

- **Context:** the shadow adapter records agreement only and never routes. The Manager ordered a real live JEV path. OpenRouter exposes JEV as a typed decision model (`typesafe/jev-1.14`) on the Decisions API, and `jev-router` as a model/effort router. Live routing adds latency, cost, and a new failure mode, so it cannot be unconditional.
- **Decision:** `mcp-brain-bridge/jev_live.py` stays pure and transport-injected. `server.py` owns the only network call (`_jev_transport`, stdlib `urllib`) and the only credential read (`OPENROUTER_API_KEY`, never logged). `_apply_live_jev_routing` runs after `resolve_routed_model` and returns the deterministic model on every failure path: flag off, no credential, no transport, provider error, timeout, low confidence, or unknown choice.
- **Consequences:** default wire bytes are unchanged because `BRAIN_JEV_LIVE_ENABLED` defaults off. The request payload carries only stage, risk tier, and candidate model names, never prompt text or diffs. A live change needs the flag plus a Manager restart of the singleton. The pure resolver in `server.py#L2123-2250` remains the authority and the fallback.
- **Rollback:** unset `BRAIN_JEV_LIVE_ENABLED` for an immediate revert with no restart of the resolver path, then delete `mcp-brain-bridge/jev_live.py`, `tests/test_jev_live.py`, and the wiring block in `server.py`.

## [2026-12-03] ADR-016: Default-off JEV shadow adapter (offline, advisory only)

- **Context:** Manager asked to evaluate JEV routing and implement it, with OpenRouter testing deferred. Fresh OpenRouter/TypeSafe docs confirm JEV is a typed decision model for routing, not a chat model, and that a live router adds provider, cost, and fallback concerns. No JEV component existed in this repo, and the pure tier resolver in `server.py#L2123-2250` is the live authority.
- **Decision:** add an isolated, stdlib-only shadow adapter (`mcp-brain-bridge/jev_adapter.py`) that is disabled by default, performs no network calls, reads no secrets, and never changes live routing. The live resolver and LiteLLM transport stay untouched.
- **Consequences:** default wire bytes and live routing are unchanged. Shadow evaluation is inert until `BRAIN_JEV_SHADOW_ENABLED` is truthy, and even then it only reports agreement metadata. A live OpenRouter-backed adapter remains out of scope and needs its own task and provider proof.
- **Rollback:** delete `mcp-brain-bridge/jev_adapter.py` and `tests/test_jev_adapter.py` and revert the docs entries; no migration is involved.

## [2026-11-27] ADR-015: LiteLLM transport, no retries (supersedes ADR-004 and ADR-014)

- **Context:** the ADRs below describe a hand-written `httpx` transport with a retry ladder, an overall deadline, a terminal-429 classifier, and a Chat Completions protocol bridge. None of that code exists any more.
- **Decision:** every turn now goes through `_post_with_litellm` (`litellm.responses` with `model="openai/<id>"` and `api_base=BRAIN_API_BASE`). `BRAIN_UPSTREAM_MODE` and the Chat Completions converter are deleted; the bridge speaks the Responses API only. The bridge pins `num_retries=0`: a failed turn returns a `PROVIDER_ERROR` report and the caller decides whether to retry, so `BRAIN_LITELLM_RETRIES`, the terminal-429 classifier, and `BRAIN_OVERALL_DEADLINE_S` are retired. `BRAIN_HTTP_READ_TIMEOUT` is the only in-flight bound.
- **Alternatives considered:** keeping a legacy transport behind a flag — rejected, the Manager required one path and no retry policy in the Brain; keeping the terminal-429 classifier for a friendlier message — rejected, it exists only to shape retry advice the bridge no longer gives.
- **Consequences:** the timeout ordering collapses to `ZEN_BRIDGE_UPSTREAM_TIMEOUT` ≤ `BRAIN_HTTP_READ_TIMEOUT` ≤ MCP client timeout. Earlier timeout/retry ADRs stay as history. A provider outage now surfaces directly to the caller every time.
- **Rollback:** restore the previous `server.py` and `pyproject.toml` from git history; no data migration is involved.

## [2026-11-14] ADR-014: Chat Completions Ingress and Protocol Bridge

- **Context:** `mcp-brain-bridge` historically spoke only OpenAI Responses API (`/responses`), making chat-completions-only models (such as MiniMax Flash or custom OpenAI chat proxies) inaccessible without an external translation daemon.
- **Decision:** Introduce `BRAIN_UPSTREAM_MODE` (`responses` by default, `chat_completions` optional). Implement bidirectional mapping:
  - Request: `instructions` and `input` mapped to role-tagged `messages`, `max_output_tokens` to `max_tokens`, `reasoning.effort` to `reasoning_effort`, `tools` and `tool_choice` flattened/nested appropriately, and `parallel_tool_calls` gated by tool presence.
  - Response: status mapped from `finish_reason` (`stop`/`tool_calls` -> `completed`, `length`/`content_filter`/unknown -> `incomplete`), `error` payload mapped to `status: failed`, omitted usage counters remain omitted (preventing null-into-arithmetic leaks), tool calls and reasoning preserved in `output`.
  - Dispatch integration: upstream terminal failures raise `RuntimeError` before text parsing; incomplete answers prefix `[upstream incomplete: <reason>]` to preserve the cut note; `_record_brain_use` guards against null tokens in quota arithmetic.
- **Known limitation (text flattening of tool calls):** `parse_responses_text` renders a `function_call` output item as `name(arguments)` plain text, because the Brain consumes a single text channel and a tool-call-only answer would otherwise reduce to an empty string. Consequence: the Brain cannot distinguish model prose from a tool invocation by structure, only by reading the text. Structured tool-call routing stays out of scope until a consumer needs it. Owner: mcp-brain-bridge. Review trigger: any consumer that must dispatch a tool call programmatically rather than read it.
- **Accepted, not scheduled:** the text flattening above is the deliberate contract for this task. A structured tool-call channel for the Brain is a separate concern with its own consumer, so it does NOT belong in this task's scope. Owner: mcp-brain-bridge. Review trigger: any consumer that must dispatch a tool call programmatically rather than read it.
- **Backlog follow-up recorded:** structured `function_call` routing for the Brain output channel is filed as a future task candidate, not as a defect against this bridge. Until then, `parse_responses_text` remains the single text channel and a tool-call-only answer is read as text.
- **Field drop is logged, not silent:** `_convert_responses_to_chat_completions_body` emits one warning per Responses-only field it cannot carry (`store`, `previous_response_id`, `metadata`, `include`, `truncation`, `service_tier`, `text`). `previous_response_id` is the dangerous one — dropping it silently restarts a multi-turn chain without history.
- **Tool-call history survives the crossing (both directions):** a Responses `function_call` input item carries no `role` key, so it is emitted as a chat-completions `assistant` message whose `content` is `null` and whose `tool_calls` holds one entry; the paired `function_call_output` item becomes a `role="tool"` message carrying the originating `call_id`. Arguments always travel as a JSON string, never as a dict. Dropping either item severs a multi-turn tool chain.
- **Monthly counter persistence key is `last_usage`, and it is per-turn:** `_record_brain_use` rewrites the monthly counter file on every turn and stores the reported token counters under `last_usage`, not `usage`, because the file holds only the most recent turn and a bare `usage` key would read as a monthly sum. The returned dict carries the same counters at the top level plus `count`, `cap`, `warn_at`, `warn`, and `model`. Counters the upstream omitted are absent from both the return value and the persisted key, never `None`, because this dict feeds quota and budget arithmetic where `None` raises or voids the total. Consequence: operators must not read the monthly counter file as a token total; it is a turn counter with the latest turn's usage attached.
- **Incomplete is not a failure:** only an unrecognised upstream `status` aborts the turn. `status=incomplete` is annotated with `[upstream incomplete: <reason>]` and returned, because a truncated plan is cheaper to read than a re-run call.
- **Consequences:** Brain Bridge can connect directly to OpenAI-compatible chat completion endpoints while preserving 100% backward compatibility when unset.
- **Rollback:** Unset `BRAIN_UPSTREAM_MODE` (defaults to `responses`) or revert the converter helpers.
- **[2026-11-15] ADR-014 addendum (task 403): structured `tool_calls` result channel.** `brain_turn` now returns an additive `tool_calls` list alongside `output`: one entry per `function_call` item in the normalized Responses-shaped output list, each with `call_id`, `name`, `arguments` (parsed dict, `{}` when the wire value is not a JSON object), `arguments_raw` (always the original string form), and `source` (`responses` or `chat_completions`). Both upstream modes share the single `extract_tool_calls` extractor over the already-normalized list, so the key set is identical by construction. The `parse_responses_text` text flattening (`name(arguments)`) is unchanged and remains the agent-consumption contract. Rollback: revert the extractor plus the three-line wiring hunk; the field defaults to `[]` and no consumer is required to read it.

## [2026-11-07] ADR-013: per-turn Brain-output persistence with address

- **Context:** truncated `brain_turn` payloads left the Hands no way to recover the tail — the inline result was the only copy, so a cut XML block or verdict forced a full re-emit turn.
- **Decision:** every turn attempts one JSON artifact (`tasks/.sessions/<session>/brain_outputs/<resp>_<uuid>.json`, temp+rename) with metadata, `xml_blocks`, and the full raw output; the result carries the repo-relative `output_address`. Retention (50 files / 5 MB per session, oldest-first, never the just-written file) is enforced at the same write point. If one serialized artifact alone exceeds the byte cap, reject it before temp-file creation; the existing caller degrades the `OSError` to `output_address = None` and keeps the turn successful. Addresses stay repo-relative; `.tmp-` files never count toward caps.
- **Consequences:** truncated tails are recoverable with native `read`/shell; prompt contract gains the `output_address` fallback sentence. Scratch dir is regenerable, never source of truth.
- **Follow-up fix (QA hotfix):** artifact writes and retention pruning are serialized with a process-local RLock so concurrent turns prune against fresh snapshots; abandoned `.tmp-*.json` files are removed at the start of each write (under the same lock) since a hard crash bypasses the write-failure cleanup. Pinned by byte-cap, concurrency, and stale-temp regression tests.
- **Rollback:** revert the helper + call site + fragment/executor sentences + pin tests; rebuild system-prompt.md; delete scratch dirs.

## [2026-11-06] ADR-012: unlisted-suffix sniffing + no-repeat on unavailable paths

- **Context:** a planning loop re-requested `.env.example#L75-100` three times. The suffix allowlist rejected it (`unsupported extension`, zero chars injected both times — proven in the context ledger), and the No-Hallucination contract had no rule for `[unavailable: ...]` labels, so contract-compliant re-requests looped until the Hands-side stop fired.
- **Decision:** (1) both attach paths (`build_paths_attach`, `_path_candidates`) sniff unlisted-suffix files: valid UTF-8 without NUL or disallowed Unicode control characters injects with a `sniffed text, unlisted extension` label (tab, LF, CR, form feed stay allowed); known binary suffixes stay rejected without sniffing. (2) The contract now states an `[unavailable: ...]` label means uninjectable — never re-request the same path. (3) Allowlist gains the skill-sweep text suffixes (sqm, properties, plist, xcconfig, strings, mod, sum, ini, cfg, conf, mdx, csv, rst, fish, ejs).
- **Consequences:** dotfiles/extensionless text inject on first ask; a genuinely unreadable path fails once instead of looping. Locks (`.lock`) and other unlisted names fall through to the same sniff gate, capped as before.
- **Rollback:** revert the sniff branches + suffix list + fragment sentence; rebuild system-prompt.md (9.72.0 → prior).

## [2026-10-06] ADR-001: Initial Slice Baseline

- **Context:** Baseline documentation initialized via init-folder-docs.
- **Decision:** Adopting Living Folder Docs standard for this component.
- **Consequences:** All future structural or contract changes must be recorded here.
- **Rollback:** N/A (baseline adoption).

## [2026-10-12] ADR-002: Dual-mode XML extraction (bare + fenced fallback)

- **Context:** Manual copy-paste mode needs forced ```xml fences; automatic MCP mode needs bare XML. The strict fence reject forced a wasted re-emit turn.
- **Decision:** Bare unfenced blocks extract first; explicit ```xml fences extract second; other fences stay documentation-only; bare unclosed tails still strict-reject.
- **Consequences:** Both modes extract without re-emit; fence-fallback tests pin extraction.
- **Rollback:** Revert extract_xml_blocks fallback hunk and fence tests to strict-reject form.

## [2026-10-12] ADR-003: Pre-send token budget guard

- **Context:** A 943718-token output reservation plus ~106K input tokens exceeded the 1048576-token provider window as a hard 400 with no retry.
- **Decision:** Estimate input as chars divided by four, add live reserved output, compare against window minus margin; trim oldest history, then diffs and context, then bundle; persistent over-budget returns a BRAIN_BUDGET_OVER REPORT hint and skips the provider.
- **Consequences:** Oversize turns fail gracefully with numbers; 128K and 256K caps with xhigh keep working inside the window.
- **Rollback:** Revert the guard hunk plus hint helper plus eight tests.

## [2026-10-21] ADR-004: Responses API best-practice alignment

- **Context:** The 2026-10-21 audit found ten drifts from current official Responses practice in the single provider call site: no `store`, dropped reasoning items and `phase`, no `truncation`, no cache key, unread response `model`, retried billing 429s, raw-exception fatal 4xx, an effort ladder that could raise effort, silent token-cap fallback, and a role-form system prompt.
- **Decision:** Fix all ten behind per-parameter env switches defaulting to off (all six new wire parameters probed HTTP 200 against the live gateway first); validate effort against the official vocabulary; parse `error.code`/`error.type` with terminal billing codes; read `response.model`/`cached_tokens` into diagnostics; replay reasoning items and `phase` from version-tolerant transcripts; return structured REPORTs on fatal transport errors; fail loud on malformed numeric config.
- **Consequences:** Default wire bytes are unchanged until operators opt in; diagnostics expose model substitution and cache hits; transcripts stay backward compatible.
- **Rollback:** One-function revert of the request builder plus switch-off; diagnostics parser is pure and separately testable.

## [2026-10-22] ADR-005: Strip volatile `status` from replayed provider items

- **Context:** After switching `BRAIN_MODEL` to `gpt-6-luna`, every turn with replayed history failed 400 with `Unknown parameter: 'input[N].status'`. Upstream attaches `status` (e.g. `"completed"`) to reasoning output items; the bridge stored and replayed them verbatim (ADR-004/F2). `muse-spark-1.3-contributor` silently accepts the key, so this only surfaced on the stricter Luna endpoint.
- **Decision:** Sanitize replayed `provider_items` at send time (`_sanitize_replay_item` drops the `status` key, keeps `id`/`type`/`encrypted_content`/`summary`/`content` intact). Send-time, not capture-time, so transcripts already on disk are fixed without migration; capture stays verbatim for audit. Proven live: a real provider-issued reasoning blob replayed with `status` attached now returns `completed` instead of 400.
- **Consequences:** Strict providers accept history replays; lenient ones are unaffected (key was ignored anyway). Two regression tests pin the strip and the byte-identical fast path.
- **Rollback:** Revert the sanitizer call in `_build_request_body` plus the two tests; old transcripts keep working (they replayed verbatim before).

## [2026-10-22] ADR-006: Drop replayed items with over-long ids

- **Context:** After ADR-005, `gpt-6-luna` turns with history failed a new way: `Invalid 'input[N].id': string too long` (length 67, cap 64). The platform itself mints reasoning ids longer than its own input cap (`rs_` + 64 hex); Muse ignores it, Luna 400s. An OpenAI community thread ("input item ID exceeds 64 characters", Oct 2026) confirms the platform generates over-limit ids and that the supported recovery is to not replay the offending item.
- **Decision:** `_sanitize_replay_item` returns None for items whose string `id` exceeds 64 chars; the send loop skips them. The skip diagnostic records only the id length and the cap — never the id, type, or any other item field. Never truncate: the id is bound to `encrypted_content` and editing it breaks decryption. Dropping only loses encrypted-context continuity for that turn.
- **Consequences:** Strict providers accept history replays regardless of id length. The skip applies on the send path for every provider (lenient ones simply never needed it — they ignored the over-long id instead of 400ing). Three regression tests pin the drop, the at-cap pass-through, and the redacted diagnostic. The skip diagnostic records only the id length and the cap, never item fields.
- **Rollback:** Revert the length check plus the two tests; old transcripts keep working on lenient models.

## [2026-10-24] ADR-008: Fenced XML extraction rescues nested code fences

- **Context:** In manual mode the Hands tells the Brain "xml-fenced blocks expected" and the Brain complies: it wraps a `hands_implementation_task` in ` ```xml `. That body legitimately contains fenced code samples of its own (` ```python ` inside `<execution_phase>`). `_XML_FENCE_RE` cannot nest, so the body was closed at the first inner fence, `_extract_unclosed_tail` saw the truncated opener, and the turn was rejected as `XML_STRICT_REJECT_FENCE_FALLBACK`. The bridge then replaced the answer with the reject header plus the first 2000 chars, withholding the remaining ~25k chars, and the Hands had to re-prompt for a full re-emit — one wasted turn and ~10k output tokens per occurrence. Reproduced offline: a fenced block with one inner ` ```python ` yields zero blocks.
- **Decision:** Extraction walks line-anchored ` ```xml ` openers in document order (`_XML_FENCE_OPEN_RE`, anchored and info-string-checked so `quad` and non-xml fences stay out). For each opener it first tries the existing non-nesting fence body; when that body holds no complete allowlisted block, it scans forward from the opener — bounded by the next opener — for the block's closing tag. The rescue only runs where the old code raised, and a genuinely truncated block still finds nothing and still raises `XML_STRICT_REJECT_FENCE_FALLBACK`.
- **Consequences:** Nested fences no longer cost a turn, and multi-fence answers stay ordered and bounded per opener. The strict gate keeps its guarantee: input is still never repaired — an incomplete block is rejected, not closed. Trade-off: inside a fence whose body was truncated, a later allowlisted block before the next opener would also be extracted, which is acceptable because that path previously produced no output at all. Pinned by `test_extract_xml_fenced_hands_block_with_inner_code_fences`, `test_extract_rescued_fences_stay_ordered_and_bounded`, and `test_extract_truncated_xml_fence_still_rejects`.
- **Follow-up (same day), the mirror-image defect:** the bare-block scan ran on `_strip_fences` output, whose non-nesting strip mis-slices the same nested body. The leftover fragment reads as bare prose, so an operator-shaped literal parked in a documentation sample (`sample = "<hotfix>not real</hotfix>"` inside a ` ```python ` block) was returned as a live instruction while the real block was dropped — a false positive, worse than the false negative above. The bare scan now runs on `_mask_fenced_code`, a line-accurate CommonMark-style mask (opener with info string through the next bare run of the same character and length). `_strip_fences` is still called for its diagnostics only. Pinned by `test_extract_ignores_operator_tag_in_nested_fence_sample`.
- **Fence recognition is now line based, not regex:** `_xml_fence_segments` walks lines and closes a fence only on a bare run of the same character at least as long as the opener. That makes a four-backtick ````xml fence work as the canonical wrapper for a body carrying three-backtick samples, so the safe shape the prompts now recommend is actually extracted, and a three-backtick body that closes early is repaired by the rescue scan. The rescue and the fence-body pass both use `_extract_complete_blocks`, which anchors openers at line starts so a literal inside a code sample cannot win. Supersedes the old `test_extract_quad_xml_fence_stays_ignored` pin (quad fences with the `xml` info string now extract; a quad fence without it stays documentation).
- **Rollback:** Restore the single `_XML_FENCE_RE.finditer` loop in `extract_xml_blocks` and drop the three tests; fenced answers with inner code fences go back to costing a re-emit.

## [2026-10-22] ADR-007: Provider deadline tunable above the proxy hop

- **Context:** Big `xhigh`/`max` turns died as `provider overall deadline hit (500.0s) ... RemoteProtocolError: Server disconnected without sending a response`. Three stacked ceilings existed; the tightest won: zen-proxy `urlopen(timeout=300)`, bridge `_OVERALL_DEADLINE_S = 500`, httpx read timeout 600, MCP client 600s. A deep `gpt-6-luna` turn spends 14-19K reasoning tokens, i.e. 5-10 minutes.
- **Decision:** `_OVERALL_DEADLINE_S` becomes `BRAIN_OVERALL_DEADLINE_S` (default 900s, fail-loud on malformed), and the proxy hop becomes `ZEN_PROXY_UPSTREAM_TIMEOUT` (default 900s). Ordering contract: httpx read ≤ bridge overall ≤ MCP client execution, with the proxy at or below the bridge overall so its disconnects surface as retryable rather than as a deadline.
- **Consequences:** Long reasoning turns complete; a truly hung provider now surfaces later (bounded by the client timeout). The existing test that forced the deadline was updated to patch the new default constant.
- **Rollback:** Unset both env vars to restore code defaults, or set them to 500/300 explicitly for the old behavior.

## [2026-10-27] ADR-009: Server Prose Stays Runtime-Neutral

- **Context:** A code comment named a vendor trio as the transcript-persistence pattern, and the `brain_turn` docstring used `["question"]` as its `required_tools` example although no `tools.question` Code Mode path exists.
- **Decision:** The comment names OpenCode and other agentic clients; the example names `default.question`, the session tool that actually gates the turn.
- **Consequences:** Server prose no longer teaches tool names the catalog cannot resolve. Comment-only change; no wire behavior touched.
- **Rollback:** Restore the two lines from git history.

## [2026-11-05] ADR-010: missing_context narrowing rule + raised context-paths caps

- **Context:** a planning loop stalled for 3 turns re-requesting files the bridge had already delivered (truncated at the 60 KB/file cap with an explicit note). The `missing_context` contract only said STOP-and-list, giving the model no narrowing strategy, and the caps cut a ~181 KB report to 60 KB.
- **Decision:** (1) extend the No-Hallucination rule: when a truncation note is present, the file counts as partially present — verify visible scope first, never re-request a fully-present file, and narrow (smaller path, section, symbols) instead of repeating a whole-file request. (2) Raise `_CTX_PATHS_PER_FILE` 60k -> 150k and `_CTX_PATHS_TOTAL` 200k -> 400k. The narrowing contract is the real fix; caps only reduce how often truncation fires.
- **Consequences:** fewer truncation events on large reports; larger worst-case prompts on explicit `context_paths` turns (opt-in only). The exact-default pin test fails loudly on any silent cap drift.
- **Incidental finding during implementation:** `build_paths_attach` (the unit-tested helper) and `_path_candidates` (the live-turn path) contain parallel loops over the same logic. The range feature was wired into both through the shared `_split_line_range` / `_slice_text_lines` helpers so they cannot drift, but the duplication itself predates this task and is left for a dedicated dedup task.
- **Follow-up fix (QA round):** the prompt contract and this ADR now name the `#Lstart-end` / `#Lstart-` slice forms explicitly so the Brain actually uses them; `docs/brain-bridge.md` documents the same syntax in the attachment-rendering section.
- **Follow-up fix (QA round 2):** `_split_line_range` classifies a malformed trailing `#L` fragment on a supported readable path as `bad range` instead of falling through to resolution; a live-path regression test pins sliced content and labels through `_path_candidates`, plus malformed handling on both entry points. Literal-`#` filenames (e.g. `a#b.md`) still flow through untouched.
- **Rollback:** revert the fragment sentence + cap constants + pin test; rebuild system-prompt.md.

## [2026-11-06] ADR-011: server-rendered path context grounds plan turns, spoof-proof

- **Context:** plan turns warned `no fed-context block` even when file bodies arrived server-side via `context_paths`, and the sufficiency diagnostic read a combined prompt that excluded the rendered paths block — a false positive that pushed the Brain to re-request grounded context.
- **Decision:** the plan-turn diagnostic folds the rendered `paths` slot into the combined prompt, and `context_sufficiency_gaps()` takes an explicit `has_server_paths` flag from the caller instead of scanning user-visible text for a marker. A literal `[path-injected:` string typed by the user never counts — only server-rendered path context grounds.
- **Consequences:** sufficiency warnings fire only on truly ungrounded plan turns; a spoofed marker cannot suppress them. No status, payload, or cap behavior changes (stderr diagnostic only).
- **Follow-up fix (QA round):** the first cut scanned the combined prompt for `[path-injected:`, which user text could spoof; replaced with the caller-passed flag. Pinned by spoof-vs-rendered behavioral tests.
- **Rollback:** restore the fed-only combined prompt and drop the flag; the false positive returns.

## [2026-11-12] ADR-012: The bridge resolves the stage prompt from the shared manifest

- **Context:** every `brain_turn` shipped the full Brain prompt with all seven personas, so a QA turn carried the Sprint Strategist rules and a review turn carried the QA rules. The routing table has to live somewhere, and the assembler and the bridge both need it.
- **Decision:** `prompts/stage-manifest.json` is the single routing table, read by both the assembler and the bridge. `resolve_stage_prompt_path(stage)` is pure and side-effect free. `load_system_prompt` resolves explicit path → stage artifact → `BRAIN_SYSTEM_PROMPT` → full prompt. A known stage whose artifact is missing falls back to the full prompt with one stderr note and never returns an empty prompt. An unknown stage string stays a loud `PreflightError` from the preflight gate, because a silently downgraded typo runs unscoped instead of failing visible.
- **Consequences:** the manifest has one owner, so a stage cannot be declared in one place and resolved differently in the other. A partially installed global install degrades to today's behavior instead of failing. Measured: the QA prompt is 80140 bytes against a 95428-byte full prompt, and the QA artifact contains the QA Engineer block once and none of the other six seats.
- **Rollback:** drop the `stage` parameter from `load_system_prompt`, remove `brainstorm` from `preflight.ALLOWED_STAGES`, and delete the stage block from the manifest; the bridge then serves the full prompt for every turn.

## [2026-11-17] ADR-015: Responses parameter validation follows the official docs

- **Context:** an audit against the official OpenAI Responses API reference found two provable drifts after the task-329 alignment work. The reference sets `context_management.compaction.compact_threshold` `minimum: 1000`, but `_compaction_threshold` accepted any positive integer, so an override between 1 and 999 would be sent to the provider and rejected with a 400. Separately, `_build_request_body` adds `prompt_cache_key` and `context_management` behind `BRAIN_SEND_*` switches, but the chat-completions converter builds a fresh body from an explicit allowlist and dropped both fields without the warning that its own contract promises for every Responses-only field.
- **Decision:** `_compaction_threshold` now rejects values below 1000 with a readable error, keeping the default 100000 unchanged. `_CHAT_UNSUPPORTED_FIELDS` gains `prompt_cache_key` and `context_management` so chat-completions mode logs a warning when it drops them. Both changes are additive validation and logging; the default wire bytes are unchanged.
- **Consequences:** a misconfigured threshold now fails locally before any model call; the two cache fields can no longer vanish silently in chat-completions mode. Two tests in `tests/test_brain_responses_alignment.py` pin both behaviors (TDD red before the source change, green after).
- **Rollback:** restore the `val <= 0` guard and the original seven-field warning tuple; remove the two tests.

## 2026-11-22 — Chat-completions usage details pass through to Responses shape

**Context:** DeepSeek V4.1 Flash reports cache hits as top-level `prompt_cache_hit_tokens` and can report `reasoning_tokens` at top level; OpenAI nests them under `*_tokens_details`.

**Decision:** The converter folds nested details first, fills `cached_tokens` from `prompt_cache_hit_tokens` and `reasoning_tokens` from the top level only when absent, ignores non-dict detail payloads, and warns on dropped input item types.

**Consequences:** Budget math can see cache hits and reasoning spend. Non-int values pass through untouched.

**Rollback:** Revert the details block in `server.py`; usage reverts to prompt/completion/total only.

## 2026-11-23 — Multi-project root resolution is a documented contract

- **Context:** The singleton bridge fell back to its install dir while the Manager worked in a different project, so two projects shared one sessions root; the gap was procedural, not missing code.
- **Decision:** Three locked items — D1 no new resolver helper, because root resolution already supports the parameter and both env vars; D2 `BRAIN_PROJECT_ROOT` is never set in the shared global `~/.config/opencode/.env`, because a global value pins every project to one root and reproduces the same contamination mirrored; D3 the resolution order sentence in `docs/brain-bridge.md` is canonical and every other file mirrors it.
- **Consequences:** Cross-project leakage becomes a reviewable documentation defect with a named signal.
- **Rollback strategy:** Revert the doc edits; no runtime state is touched.

## 2026-11-23 — brain_turn oversized results are addressed, not inlined

- **Context:** OpenCode truncates tool results past roughly 2000 lines or 50KB, silently cutting large Brain payloads mid-document.
- **Decision:** Stub inline output and xml_blocks above BRAIN_OUTPUT_INLINE_MAX and point to the existing per-turn artifact; keep small results byte-identical; never stub when the artifact address is missing; the brain-output and xml marker prefixes are contract strings.
- **Consequences:** Big reports never lose their tail; callers must read output_address on stubbed turns; block_count becomes a new small inline field.
- **Rollback strategy:** Delete the cap constant, the reader, the shaper, its call site, and its tests; inline behavior returns byte-identical with no state left behind.

## 2026-11-23 — sprint and planner become first-class stages

- **Context:** Manager-stage audit vocabulary did not match the routing table: code review was never a stage value, and the sprint and planner seats had no dedicated artifact.
- **Decision:** Add sprint and planner to ALLOWED_STAGES, the routing manifest, and the stage tiers; document aliases (code review maps to review, planning maps to plan); regression-test every stage literal in prompt-facing Markdown against the admitted set.
- **Consequences:** Two persona-scoped artifacts join the six existing ones; stage drift becomes test-enforced instead of prose-enforced.
- **Rollback strategy:** Revert the enum line, the two manifest objects, the two tier lines, the added tests, and the docs sentences; no runtime state is touched.

<!-- provenance: tasks/in-progress/422-regenerate-stage-prompts-every-release.md -->

## [2026-11-24] ADR-016: Stale stage artifacts fall back instead of failing the turn

- **Context:** The loader accepted any existing stage artifact without checking its release version. A stale artifact silently replaced current rules for every stage-scoped turn.
- **Decision:** Compare the artifact version with the current source version. Skip a stale artifact with one stderr note and continue to the next candidate, ending at the full prompt. Explicit path and environment overrides remain ungated.
- **Consequences:** Stage scoping is preserved while artifacts are fresh, and a release omission degrades safely instead of breaking the only automation path. The running singleton needs a Manager restart to load the new loader.
- **Rollback:** Remove the version helpers and candidate-loop guard, then restart the singleton through the Manager-owned process.

## [2026-11-24] ADR-017: Deployed Qwen effort and timeout ladder

- **Context:** The deployed Bridge used `qwen3.8-flash` with `BRAIN_REASONING_EFFORT=max`, although the live Qwen Flash catalogue advertises `low`, `medium`, and `xhigh`. The MCP client allowed 600 seconds while Brain and Zen defaulted to 900 seconds, so the transport could cut off a legitimate turn before the server reported its own result.
- **Decision:** Keep Qwen on `/go/chat` with `chat_completions`, set effort to `medium`, and make the deployed ladder explicit: Zen upstream 900 seconds, Brain read 960 seconds, Brain overall 1200 seconds, MCP client execution 1500000 milliseconds. Code defaults remain unchanged.
- **Consequences:** Normal turns spend less time reasoning, and the client outlives every server-side timeout. The overall deadline is still checked between attempts, so the read timeout remains the in-flight hard stop. The repository `opencode.json` intentionally carries no MCP section; the global file owns the server timeout.
- **Rollback:** Restore the previous `.env` values and the global Brain execution timeout, then restart the affected services.

## [2026-11-24] ADR-010: Raw-before-triage persistence

- **Context:** Strict and semantic reject triage can replace a large provider answer with a bounded inline preview. Persisting that preview as the artifact's full text destroys the exact raw answer needed for inspection or a controlled re-emission, while ad hoc Hands-side parsers can disagree about whether malformed XML is executable.
- **Decision:** Capture immutable provider text before XML extraction, semantic validation, or hint rewriting, and persist it as `full_output`; this supersedes silent preview persistence. Keep the inline result and replay transcript compact, with the existing reject markers, statuses, and artifact pointer. Persist additive `block_count` (int), `raw_bytes` (int), and `diagnostics` (`code`, `withheld_chars`, `raw_bytes`, `raw_persisted`) fields without changing existing marker or status contracts. Extraction is advisory for recovery, not execution authority: Hands uses one shared deterministic helper, `python3 mcp-brain-bridge/parse_brain_output.py <artifact-path>`, to re-extract and validate the persisted raw text. Malformed, partial, or contract-incomplete XML remains visible but non-executable and is never repaired into an executable block.
- **Consequences:** Reject previews no longer replace raw evidence, diagnostics expose inline withholding and whether persistence succeeded, and legacy artifacts remain readable because the new keys are additive. Hands no longer improvises XML parsing across turns. The running singleton loads changed bridge behavior only after a Manager-owned restart; Hands does not restart services.
- **Rollback:** Revert the raw-before-triage capture, additive artifact metadata, and shared-helper wiring to the prior preview-persistence behavior. Keep existing artifacts readable, then have the Manager restart the singleton when the rollback is ready to take effect.

<!-- provenance: tasks/in-progress/450-dual-mode-code-switch-hands-and-mcp-fixes.md -->

## [2026-12-07] ADR-018: Code-backed manual-mode lock on brain_turn

- **Context:** Manual courier sessions were a words-only prompt state. Without an enforceable switch, a Hands agent in a manual session could still call `brain_turn`, and a malformed mode file could silently unlock automation.
- **Decision:** Add `COGNITIVE_MODES` and `resolve_cognitive_mode(project_root, env)` in `preflight.py` with env > config > `(None, "unset")` precedence and fail-closed manual on invalid inputs. `brain_turn` calls it right after request preflight and returns a standard REPORT with `diagnostics.code = MODE_LOCKED_MANUAL` and zero provider calls when the resolved mode is manual. The config is read only from an explicitly supplied `project_root`; ambient resolution and one-off turns stay on the legacy automatic path.
- **Consequences:** Manual mode is now enforceable in code, not just in prose. Unconfigured projects and older callers are unaffected; `COGNITIVE_MODE=automatic` is the documented re-enable switch. The running singleton loads the new guard only after a Manager-owned restart.
- **Rollback:** Remove the resolver and the early guard, restore the preflight import block, and delete `.opencode/cognitive-mode.json`; the bridge returns to the automatic-only path.
