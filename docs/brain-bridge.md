# Brain Bridge Runbook

One MCP server (`mcp-brain-bridge/`, tool `brain_turn`) is the only
automation path for Brain turns (QA, review, brainstorm, questions).

## How it works

1. **Hands builds the user prompt from machine state** — e.g.
   `QA engineer please make the adversarial testing` plus the
   attached task file contents. The prompt MUST open with a one-line
   mode statement because the Brain cannot know which emission shape is
   live: `MODE: AUTOMATIC (autopilot locked) — emit bare unfenced XML
only; no copy-paste relay instructions` for a relay turn, `MODE: MANUAL
(external Brain courier) — emit fenced XML for the Manager` for a courier turn
   (a four-backtick ````xml wrapper when the body carries its
   own fenced code). The `MODE: MANUAL (supervised approvals)` and
   `MODE: AUTOMATIC (autopilot locked)` prompt banners describe approval
   posture; they do not enable the bridge. The code-backed switch in
   `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` override) decides the
   topology: `manual` returns `MODE_LOCKED_MANUAL` with no relay call,
   legacy `automatic` fails closed to `manual`, and `relay` routes
   `brain_turn` through the loopback brain-viewer API v2. External courier
   sessions use `system-prompt.manual.md`.
2. **The bridge resolves mode before any transport.** `relay` dispatches
   to `relay_v2.py` against loopback Brain ACP Chat. `manual`, unset
   mode, invalid values, malformed config, and retired `automatic` all
   return `MODE_LOCKED_MANUAL`. The bridge does not load a provider
   system prompt and does not keep a JSONL conversation transcript.
3. **Output comes back raw.** Relay turns persist the raw Brain reply
   before oversized pointer shaping. When the reply contains a structured
   block (`<hands_implementation_task>`, `<hands_discovery_task>`,
   `<hands_combined_task>`, `<failure_report>`, `<hotfix>`), executable XML
   is returned only after provenance-gated export; otherwise the result
   is `REPORT`. `parse_brain_output.py` re-parses a persisted artifact
   and never executes it. A genuinely truncated block is still rejected
   as `XML_STRICT_REJECT_FENCE_FALLBACK` / `..._UNCLOSED_TAIL`, never
   repaired.
4. **Questions relay to the Manager.** A `QUESTION` verdict pauses
   the Hands until the Manager answers. Human-gate, paused, and
   approval-required relay results tell Hands to idle and not open a
   shell question tool.

## Mode lock

`preflight.resolve_cognitive_mode` resolves the code-backed switch before
any transport: `COGNITIVE_MODE` wins, then
`<project_root>/.opencode/cognitive-mode.json`, then fail-closed
`("manual", "default:manual")`. Surviving modes are `manual` and `relay`.
Legacy `automatic` fails closed to `manual` with source
`deprecated:automatic->manual`. Invalid env values and malformed config
fail closed to `manual`. A locked result returns `status: REPORT`,
`diagnostics.code = MODE_LOCKED_MANUAL`, `model: manual-locked`, and
guidance that names `relay`.

## File pulls (Hands native tools)

The Brain cannot read the Hands' disk — it only sees what a `brain_turn`
call carries. The Hands close that gap with their own native tools
(`read`, `grep`, `glob`): the Brain quotes needed paths and the Hands
pull the content into the next turn as fed-context. The bridge exposes
exactly one tool, `brain_turn`. Relay composition attaches, in order,
the Factual Git Diff, requested `context_paths`, and the task working
file when `include_bundle` is true. The retired five-file context bundle
is not attached.

Export mapping: the main entry is implemented as `brain_turn` in
`mcp-brain-bridge/server.py` and exposed to operators as
`default.brain_brain_turn`.

## Environment

These variables are read from the server's self-loaded `.env` (search
order `<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env`; for the
global install that is **`~/.config/opencode/.env`**, for repo runs the
repo-root `.env`). Real process env wins; blank counts as unset. See
`docs/services.md` §Credentials.

| Variable                        | Default                                                                                                                                              |
| ------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| `COGNITIVE_MODE`                | unset — falls back to `<project_root>/.opencode/cognitive-mode.json`; `manual`, retired `automatic`, or `relay` may be written; `automatic`, invalid values, and malformed config fail closed to `manual` |
| `BRAIN_VIEWER_URL`              | `http://127.0.0.1:8110` — relay mode only; loopback hosts only |
| `BRAIN_VIEWER_TOKEN`            | unset — relay Bearer token; overrides the token file when set |
| `BRAIN_VIEWER_TOKEN_FILE`       | `~/.config/opencode/brain-viewer-relay.token` — must be a non-symlink `0600` file |
| `BRAIN_RELAY_TIMEOUT_S`         | `900` — relay wait bound; timeout does not cancel the live Brain turn |
| `BRAIN_RELAY_MAX_PROMPT_CHARS`  | `400000` — relay prompt cap after the user prompt |
| `OPENCODE_SESSION_ID`           | _(ambient)_ — relay may bind the turn when `session_id` is omitted; explicit `session_id` always wins |
| `BRAIN_TASK_ATTACH_CAP`         | `60000` — task-file attachment chars; blank/unset = default                                                                                          |
| `BRAIN_TASK_DIFF_CAP`           | `200000` — changed-hunks chars; blank/unset = default                                                                                                |
| `BRAIN_OUTPUT_INLINE_MAX`       | `50000` — inline cap in the `brain_turn` result; oversized payloads return a pointer to `output_address` instead of full text; blank/unset = default |
| `BRAIN_CTX_PER_FILE_CAP`        | `150000` — per `context_paths` file; blank/unset = default                                                                                           |
| `BRAIN_CTX_TOTAL_CAP`           | `400000` — all `context_paths` per turn; blank/unset = default                                                                                       |

## Relay mode

Set `mode` to `relay` in the project cognitive-mode file, or set `COGNITIVE_MODE=relay`. The bridge then calls brain-viewer on loopback. Legacy `automatic` does not open a provider path. Mint the token with `uv run python brain-viewer/server.py --create-token brain-bridge-v2 --token-scopes read,chat,relay --out-file ~/.config/opencode/brain-viewer-relay.token` and keep that file mode `0600`. Discovery and hotfix XML may export from a Hands turn. Implementation and closure XML export only directly after the Manager approval turn in Brain ACP Chat. A later Hands prompt does not unlock that gate. After a deploy, sync the updated bridge into the `mcp-brain.service` install and restart that unit only when the Manager orders the cutover. When a follow-up `brain_turn` prompt echoes `Handoff-ID: <handoff_id>` on its first line, `relay_v2.py` posts `POST /api/sessions/{sid}/relay/ack` with the staged SHA-256 `diff_hash` and halts with `RELAY_PAUSED` on spin detection. Paused or capped export `409` responses map to `RELAY_PAUSED`, while unapproved exports map to `RELAY_APPROVAL_REQUIRED`.

The owned HTTP client sets `trust_env=False`, so ambient proxies cannot
intercept loopback traffic. `BRAIN_RELAY_TIMEOUT_S` is the wait bound;
a timeout returns `RELAY_TIMEOUT` and does not cancel the live Brain turn.

Every cap above follows the blank-means-unset rule: an unset **or blank**
variable applies the documented default, and a real non-empty value wins.
A malformed or non-positive value raises a configuration error instead of
being silently clamped.

## Attachment rendering (direct, no allocator)

Attachments enter whole — no allocator, no chunking, no part markers.
Each attachment is rendered directly against its own configured cap
(task/diff per-attachment caps, `context_paths` per-file plus one shared
total cap), with an inline `[...truncated ...]` note when a cap cuts.

Task file and diff blocks keep their stable labels:

````text
[task-file:200: tasks/qa/200-x.md]
```markdown
...working content (Factual Git Diff stripped)...
````

[changed-hunks:200: tasks/qa/200-x.md]

```diff
...verbatim hunks...
```

````

Context paths render as `[path-injected: <path>]` followed by content.
A trailing `#Lstart-end` requests inclusive 1-based lines `start`–`end`;
`#Lstart-` requests the tail from `start` through end-of-file
(e.g. `mcp-brain-bridge/server.py#L1-40`). Starts below 1 clamp to
line 1 and ends beyond EOF clamp to the final line. A selection starting
past EOF or with start greater than end renders as an explicit
`[unavailable: … — empty range]` label. A malformed trailing `#L`
fragment on a supported readable path
(e.g. `code.py#Lbad`) renders as an unavailable label with the
`bad range` reason; the same fragment on an unsupported extension flows
through to the existing unsupported-extension label, and a literal `#`
elsewhere in a filename is never treated as a range.

## Response payload

A locked manual result keeps a stable field set:

- `history_turns_dropped` — always `0`
- `truncated_count` — back-compat alias, always `0`
- `attachments_truncated` — always `[]` on the lock path
- `attachment_parts` — always `[]`
- `mode` — `manual`
- `model` — `manual-locked`

Relay results carry `mode: relay` and the relay metadata produced by
`relay_v2.py`. Oversized payloads still use the pointer contract below.

## Oversized Output Path

`brain_turn` measures the inline result (`output` plus `xml_blocks`) against `BRAIN_OUTPUT_INLINE_MAX` (default 50000 chars). Above the cap, `output` becomes a pointer line starting with `[brain-output]` naming the persisted artifact (`output_address`); when XML was extracted, `xml_blocks` returns empty, `block_count` reports the count, and an `[xml]` pointer line states the blocks live in the same artifact under `xml_blocks`. Below the cap, the `output` and `xml_blocks` strings keep their existing inline shape, while additive `block_count` and `diagnostics` metadata is always present. When persistence degraded and `output_address` is missing, nothing is stubbed — the inline text stays. The Hands reads the artifact with native file tools and executes the extracted blocks from it (contract in `agents/cognitive-executor.md`): full text under `full_output`, extracted blocks under `xml_blocks`. Reject turns keep the full raw output in the artifact with `block_count`, `raw_bytes`, and `diagnostics`. Before deciding to re-emit, the Hands runs its deterministic helper, which stays local and preserves the one-tool MCP contract. The `[brain-output]` and `[xml]` marker prefixes are part of the contract and never rename silently.

Hands inspects a persisted artifact from the project root:

```bash
python3 mcp-brain-bridge/parse_brain_output.py <artifact-path>
```

## Stage Contract

Admitted stages: `plan`, `implement`, `qa`, `review`, `sprint`, `planner`, `closure`, `brainstorm` — declared as the same set in `mcp-brain-bridge/preflight.py` `ALLOWED_STAGES`, `prompts/stage-manifest.json`, and the stage-set constant in `tests/test_stage_prompts.py`. Manager-term aliases: "code review" is the `review` stage, "planning" is the `plan` stage, sprint scope work is the `sprint` stage, Kanban file-state work is the `planner` stage. The bridge no longer loads stage prompt artifacts. Unknown stages are still rejected by request preflight. Any `stage=...` literal inside prompt-facing Markdown must name an admitted stage (regression-tested).

## Verify

```bash
rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_relay_v2.py tests/test_brain_preflight.py tests/test_raw_output_recovery.py
```

A live relay turn needs a loopback brain-viewer, a `0600` token, and
`COGNITIVE_MODE=relay` or `"mode": "relay"`. Manual and retired
`automatic` return `MODE_LOCKED_MANUAL` without a relay call.

## Multi-Project Root Resolution

Multi-project rule: when more than one project is active, every `brain_turn` call MUST pass `project_root` for the project that turn belongs to, or launch that project with `BRAIN_PROJECT_ROOT` set to that project's absolute path. Resolution order: the `project_root` parameter wins, then `BRAIN_PROJECT_ROOT`, then `BRAIN_WORKSPACE_ROOT`, then the bridge install directory. Reaching the install-directory fallback is a defect signal, not a feature — the bridge is a singleton on port 8105 and its install directory is shared by every project.

Symptom of a broken launch: a persisted relay artifact for project A lands under project B's `tasks/.sessions` directory.

Audit trail: every brain_turn call should resolve to an explicit root; the bridge logs a fallback line only when resolution failed, so absence of that line is not proof that resolution was correct.
