# Brain Bridge Runbook

One MCP server (`mcp-brain-bridge/`, tool `brain_turn`) replaces the
retired persona engine. The Hands calls it for every Brain turn
(QA, review, brainstorm, questions).

## How it works

1. **Hands builds the user prompt from machine state** — e.g.
   `QA engineer please make the adversarial testing` plus the
   attached task file contents. The prompt MUST open with a one-line
   mode statement because the Brain cannot know which emission shape is
   live: `MODE: AUTOMATIC (autopilot locked) — emit bare unfenced XML
only; no copy-paste relay instructions` for a bridge turn, `MODE: MANUAL
(external Brain courier) — emit fenced XML for the Manager` for a courier turn
   (a four-backtick ````xml wrapper when the body carries its
   own fenced code). The `MODE: MANUAL (supervised approvals)` and
   `MODE: AUTOMATIC (autopilot locked)` prompt banners describe approval
   posture; they do not enable the bridge. The code-backed switch in
   `.opencode/cognitive-mode.json` (`COGNITIVE_MODE` override) decides the
   topology: `manual` returns `MODE_LOCKED_MANUAL` with no provider call,
   `automatic` keeps the LiteLLM bridge path, and `relay` routes
   `brain_turn` through the loopback brain-viewer API v2. External courier
   sessions use `system-prompt.manual.md`; bridge sessions use `system-prompt.md`.
2. **The bridge loads the system prompt** from the global install
   (`~/.config/opencode/system-prompt.md`, override via
   `BRAIN_SYSTEM_PROMPT`) and sends system + history + new prompt
   to the LLM over the OpenAI Responses API through LiteLLM. LiteLLM owns
   the HTTP client, timeout, and provider-error translation; the bridge
   pins `num_retries=0`, so a failed turn is reported to the caller and
   never retried here. The bridge keeps prompt shaping, the wire
   passthrough, and the response/triage logic.
3. **Output comes back raw.** Triage no longer mutates persisted raw
   provider text. When it contains a structured block
   (`<hands_implementation_task>`, `<hands_discovery_task>`,
   `<hands_combined_task>`, `<failure_report>`, `<hotfix>`), the bridge returns
   `XML_EXTRACTED` with the block; otherwise `REPORT` with the text.
   Bare unfenced XML extracts first (automatic mode); when none exists,
   allowlisted blocks inside explicit ```xml fences extract (manual
   copy-paste mode). Other fences stay documentation-only. A fenced body
   that carries its own fenced code samples cannot nest, so the body is
   rescanned from its opener (bounded by the next opener) for the block's
   closing tag — that rescue keeps a manual-mode answer from costing a
   re-emit. A genuinely truncated block is still rejected as
   `XML_STRICT_REJECT_FENCE_FALLBACK` / `..._UNCLOSED_TAIL`, never repaired.
4. **Questions relay to the Manager.** A `QUESTION` verdict pauses
   the Hands until the Manager answers.

## Pre-send budget guard

Before any provider call the bridge estimates input as chars divided by
four, adds the live reserved output cap, and trims oldest history, then
diffs and context, then bundle. Persistent over-budget returns a
`BRAIN_BUDGET_OVER` REPORT hint with the numbers and skips the provider,
so an oversize turn never becomes a hard provider 400. Window and margin
are env-tunable (`BRAIN_CONTEXT_WINDOW_TOKENS`, `BRAIN_BUDGET_MARGIN_TOKENS`;
defaults 1048576 and 8192) — no hardcoded numbers in the send path.

## Session-first chat history

The LLM is stateless, so the bridge keeps a JSONL transcript per
**session** under `BRAIN_SESSIONS_ROOT`
(default `~/.config/opencode/brain-sessions`), capped at the last
40 messages. Pass `session_id` (e.g. `sess-1`) alongside `task_id` and
every call loads the full session conversation first, then appends both
new turns. When `session_id` is omitted, the bridge automatically
detects ambient `OPENCODE_SESSION_ID` from the process environment (set
by OpenCode V2 for every session) — explicit `session_id` always wins,
and a blank/unset variable means no ambient binding. One session thread
spans every task in the work session or sprint — planning,
implementation, QA, and review all share the same context. A bare
`task_id` with neither explicit nor ambient session id falls back to the
task-keyed transcript for backward compatibility.

The transcript is replayed on every later turn, so a stored turn
must stay small. The user turn is therefore stored in compact form:
the caller's own prompt plus one `[stored-attachment kind=… path=…
shown_chars=… total_chars=… part=a/b]` marker line per attachment,
never the attachment bodies. Persisting the bodies made each turn
re-pay the previous turn's attachments — a single QA turn stored a
64,547-char user turn and every turn after it inherited that cost.
The wire prompt is unaffected: the full content is re-derived from
disk each turn (task file, diff, `context_paths`, bundle), so the
Brain sees the same evidence while storage stays flat.

The transcript file is append-only: every turn ever written stays on
disk. Only the load VIEW is compacted in memory — one deterministic
digest record plus the newest records — so a task keeps its full
history while the send path stays bounded. The earlier lossy rewrite
(which replaced the file with the digest) was removed. This matches
the industry pattern: OpenCode and other agentic clients all persist the
full transcript and compact only what they send; OpenCode keeps full
session history in SQLite.

## File pulls (Hands native tools)

The Brain cannot read the Hands' disk — it only sees what a `brain_turn`
call carries. The Hands close that gap with their own native OpenCode
tools (`read`, `grep`, `glob`): the Brain quotes needed paths and the
Hands pull the content into the next turn as fed-context. The bridge
exposes exactly one tool, `brain_turn`; the former server-side helpers
(`get_context_bundle`, `read_file`, `grep_files`) were removed. The
five-file context bundle still auto-attaches on every turn (unless the
caller passes `include_bundle=false`): `agents/cognitive-executor.md`,
`docs/conventions.md`, `docs/architecture.md`, `docs/data_model.md`,
`DESIGN.md` in one labeled section. Missing files become `[missing:
path]` lines (never raise, per the Absent-File Policy). Each file caps
at 60,000 chars with a `[truncated]` marker.

Budget-aware assembly: Hands grep first to locate, then pull only the
ranges that fit the remaining budget. The bundle caps (60,000/file)
plus the 1,000,000-char input budget keep every call measurable.
History is never truncated to fit — the shipped thread is already
bounded at load (last 40 messages).

Export mapping: the main entry is implemented as `brain_turn` in
`mcp-brain-bridge/server.py` and exposed to operators as
`default.brain_brain_turn`. Internal ledger checkpointing stays a private
helper and is not a public tool.

## Environment

These variables are read from the server's self-loaded `.env` (search
order `<server-dir>/.env` → `<server-dir>/../.env` → `<cwd>/.env`; for the
global install that is **`~/.config/opencode/.env`**, for repo runs the
repo-root `.env`). Real process env wins; blank counts as unset. See
`docs/services.md` §Credentials.

| Variable                        | Default                                                                                                                                              |
| ------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| `BRAIN_API_BASE`                | _(Manager-owned endpoint, e.g. local proxy URL)_                                                                                                     |
| `BRAIN_API_KEY`                 | _(Manager-owned, never committed)_                                                                                                                   |
| `BRAIN_MODEL`                   | `gpt-6-astra`                                                                                                                                        |
| `BRAIN_REASONING_EFFORT`        | `medium`                                                                                                                                             |
| `BRAIN_MAX_TOKENS`              | `32768`                                                                                                                                              |
| `BRAIN_SYSTEM_PROMPT`           | `~/.config/opencode/system-prompt.md`                                                                                                                |
| `BRAIN_SESSIONS_ROOT`           | `~/.config/opencode/brain-sessions`                                                                                                                  |
| `OPENCODE_SESSION_ID`           | _(ambient, set by OpenCode V2)_ — auto-binds the turn to the active session when `session_id` is omitted; explicit `session_id` always wins          |
| `COGNITIVE_MODE`                | unset — falls back to `<project_root>/.opencode/cognitive-mode.json`; `manual`, `automatic`, or `relay` override the file; invalid values and malformed config fail safe to `manual` |
| `BRAIN_VIEWER_URL`              | `http://127.0.0.1:8110` — relay mode only; loopback hosts only |
| `BRAIN_VIEWER_TOKEN`            | unset — relay Bearer token; overrides the token file when set |
| `BRAIN_VIEWER_TOKEN_FILE`       | `~/.config/opencode/brain-viewer-relay.token` — must be a non-symlink `0600` file |
| `BRAIN_RELAY_TIMEOUT_S`         | `900` — relay wait bound; timeout does not cancel the live Brain turn |
| `BRAIN_RELAY_MAX_PROMPT_CHARS`  | `400000` — relay prompt cap after the user prompt |
| `DECISION_MODEL`                | _(falls back to `BRAIN_MODEL` default)_                                                                                                              |
| `DECISION_TEMPERATURE`          | `1.0`                                                                                                                                                |
| `BRAIN_RISK_ROUTING_ENABLED`    | `true` (routing ON; set a falsy value to disable)                                                                                                    |
| `BRAIN_MODEL_LOW`               | `deepseek/deepseek-v4.1-flash` for `T0` turns; **unset** = built-in default, **blank** = `BRAIN_MODEL`                                               |
| `BRAIN_MODEL_HIGH`              | `openai/gpt-5.6-luna` for `T1`/`T2` turns; **unset** = built-in default, **blank** = `BRAIN_MODEL`                                                   |
| `BRAIN_STAGE_TIERS`             | `plan:T2,review:T2,sprint:T2,implement:T0,qa:T0,closure:T0,planner:T0`                                                                               |
| `BRAIN_TASK_ATTACH_CAP`         | `60000` — task-file attachment chars; blank/unset = default                                                                                          |
| `BRAIN_TASK_DIFF_CAP`           | `200000` — changed-hunks chars; blank/unset = default                                                                                                |
| `BRAIN_OUTPUT_INLINE_MAX`       | `50000` — inline cap in the `brain_turn` result; oversized payloads return a pointer to `output_address` instead of full text; blank/unset = default |
| `BRAIN_CTX_PER_FILE_CAP`        | `150000` — per `context_paths` file; blank/unset = default                                                                                           |
| `BRAIN_CTX_TOTAL_CAP`           | `400000` — all `context_paths` per turn; blank/unset = default                                                                                       |
| `BRAIN_INPUT_BUDGET`            | `1000000` — input budget ceiling (system + prompt + history), chars                                                                                  |
| `BRAIN_MODEL_WINDOW_CHARS`      | `200000` — utilization monitor only, never a send cap                                                                                                |
| `BRAIN_CONTEXT_WINDOW_TOKENS`   | `1048576` — provider window for the pre-send guard; blank/unset = default                                                                            |
| `BRAIN_BUDGET_MARGIN_TOKENS`    | `8192` — safety margin for the pre-send guard; blank/unset = default                                                                                 |
| `BRAIN_SEND_STORE`              | off — when on, sends `store: false` (F1; probed OK on the live gateway 2026-10-21)                                                                   |
| `BRAIN_SEND_INCLUDE_ENCRYPTED`  | off — when on, sends `include: ["reasoning.encrypted_content"]` (F1/F2; probed OK)                                                                   |
| `BRAIN_SEND_CACHE_KEY`          | off — when on, sends a stable `prompt_cache_key` derived from the system-prompt hash (F4; probed OK)                                                 |
| `BRAIN_SEND_TRUNCATION`         | off — when on, sends `truncation: "auto"` (F3; probed OK)                                                                                            |
| `BRAIN_SEND_CONTEXT_MANAGEMENT` | off — when on, sends `context_management: [{type: compaction, compact_threshold}]` (F3; probed OK, record-only)                                      |
| `BRAIN_USE_INSTRUCTIONS`        | off — when on, the system prompt moves to top-level `instructions` instead of a `role: system` input item (F10; probed OK)                           |
| `BRAIN_CHARS_PER_TOKEN`         | unset — explicit chars-per-token override for the pre-send estimate; otherwise calibrated from observed `usage.input_tokens`, else `4.0` (F3)        |
| `BRAIN_COMPACTION_THRESHOLD`    | `100000` — token threshold for `context_management` compaction (F3)                                                                                  |
| `BRAIN_HTTP_READ_TIMEOUT`       | `600` code default; deployed `960` — provider read timeout for one LiteLLM call                                                                      |
| `BRAIN_OVERALL_DEADLINE_S`      | retired — the bridge does not retry, so no outer deadline exists                                                                                     |

## Relay mode

Set `mode` to `relay` in the project cognitive-mode file, or set `COGNITIVE_MODE=relay`. The bridge then calls brain-viewer on loopback instead of LiteLLM. Mint the token with `uv run python brain-viewer/server.py --create-token brain-bridge-v2 --token-scopes read,chat,relay --out-file ~/.config/opencode/brain-viewer-relay.token` and keep that file mode `0600`. Discovery and hotfix XML may export from a Hands turn. Implementation and closure XML export only directly after the Manager approval turn in Brain ACP Chat. A later Hands prompt does not unlock that gate. After a deploy, sync the updated bridge into the `mcp-brain.service` install and restart that unit only when the Manager orders the cutover. When a follow-up `brain_turn` prompt echoes `Handoff-ID: <handoff_id>` on its first line, `relay_v2.py` posts `POST /api/sessions/{sid}/relay/ack` with the staged SHA-256 `diff_hash` and halts with `RELAY_PAUSED` on spin detection. Paused or capped export `409` responses map to `RELAY_PAUSED`, while unapproved exports map to `RELAY_APPROVAL_REQUIRED`.

The deployed Brain uses `http://127.0.0.1:8081/go/resp` with
`responses`, `muse-spark-1.3-contributor` as the default and T0 model,
`gpt-6-luna` for T1/T2, and `BRAIN_REASONING_EFFORT=max`. Stage routing is
`qa:T2,plan:T0,review:T2,sprint:T0,brainstorm:T2,implement:T0,closure:T0,planner:T0`;
unlisted stages fall back to the default model. The `zen-bridge` hop imposes
its own upstream silence timeout, so the binding ordering is
`ZEN_BRIDGE_UPSTREAM_TIMEOUT` (900s) ≤ `BRAIN_HTTP_READ_TIMEOUT` (960s) ≤
the MCP client's execution timeout (1500000ms). The read timeout is the
in-flight hard stop for a single turn; there is no outer deadline because
the bridge never retries. A proxy
timeout below a real turn's duration surfaces here as
`RemoteProtocolError: Server disconnected without sending a response`.

`BRAIN_INPUT_BUDGET` defaults to 1,000,000 chars (~217k input tokens at
the measured ~4.6 chars/token) — room for full context and diff reports
plus the whole session thread. Set `BRAIN_INPUT_BUDGET` to a smaller
positive integer to restore a tighter ceiling.

### Transport, proxy, and error ownership

- **No retries, by design.** `num_retries=0` is pinned on every call. A failed
  turn returns a `PROVIDER_ERROR` report and the decision to try again belongs
  to whoever invoked `brain_turn`. There is no retry counter, no backoff, and
  no rate-limit-code classifier in this bridge.
- **The read timeout is the only in-flight bound** (`BRAIN_HTTP_READ_TIMEOUT`).
  A turn either finishes or fails within it.
- **Proxy resolution is sticky and additive-only.** `BRAIN_HTTPS_PROXY` /
  `BRAIN_HTTP_PROXY` are resolved first, then mirrored onto the standard
  `http_proxy`/`https_proxy` names (both cases) because LiteLLM reads them
  through `trust_env`. A blank or whitespace-only standard value counts as
  unset and is filled; a truthy host-wide value is never overwritten. The
  mirror is a once-per-turn process-env mutation, not a per-request context.
- **Loopback is always exempt.** `127.0.0.1`, `localhost`, and `::1` are
  appended to `no_proxy`/`NO_PROXY` when missing and never removed, so the
  Brain → zen-bridge hop stays direct.

Every cap above follows the blank-means-unset rule: an unset **or blank**
variable applies the documented default, and a real non-empty value wins.
A malformed or non-positive value raises a configuration error instead of
being silently clamped.

## Attachment rendering (direct, no allocator)

Attachments enter whole — no allocator, no chunking, no part markers.
Each attachment is rendered directly against its own configured cap
(task/diff per-attachment caps, `context_paths` per-file plus one shared
total cap), with an inline `[...truncated ...]` note when a cap cuts.
The configured caps above bound a single attachment; the 1M input budget
bounds the whole turn, so stacked attachments can never overflow the
window. Conversation history is always attached in full (bounded at load
to the last 40 messages) and is never cut to fit.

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
(e.g. `mcp-brain-bridge/server.py#L3010-3060`). Starts below 1 clamp to
line 1 and ends beyond EOF clamp to the final line. A selection starting
past EOF or with start greater than end renders as an explicit
`[unavailable: … — empty range]` label. A malformed trailing `#L`
fragment on a supported readable path
(e.g. `code.py#Lbad`) renders as an unavailable label with the
`bad range` reason; the same fragment on an unsupported extension flows
through to the existing unsupported-extension label, and a literal `#`
elsewhere in a filename is never treated as a range.

## Response payload: two truncation counters (both normally zero)

The result dict keeps the attachment/history loss fields for schema
stability — with direct rendering and no history dropping, both are
always empty:

- `history_turns_dropped` — always `0`: history is never cut to fit.
  `truncated_count` remains as the back-compat alias. Both are `0` on a
  capability-blocked turn.
- `attachments_truncated` — always `[]`: cap cuts are noted inline in
  the block, never as resume tokens.
- `attachment_parts` — always `[]`: no chunking, no resume metadata.
- `attachment_budget_chars` / `attachment_chars_used` /
  `attachment_chars_remaining` — used-char accounting for the turn.

A capability-blocked turn returns the same field set (with `status:
"REPORT"`), so callers never face two incompatible schemas.

## Request shape and provider diagnostics

The base request body is `model`, `input`, `reasoning.effort`,
`max_output_tokens` (plus `temperature` when explicitly set, which still
deletes `reasoning`). Every newer Responses parameter is opt-in behind
the `BRAIN_SEND_*` / `BRAIN_USE_INSTRUCTIONS` switches above, each
defaulting to off so default wire bytes are unchanged. All six were
probed `HTTP 200` against the live gateway (`127.0.0.1:8081/go/resp`)
on 2026-10-21 before being wired.

Reasoning continuity: assistant transcript records now carry `phase`,
`response_id`, and `provider_items` (non-message output items such as
reasoning blocks with encrypted content); the next turn replays them
after their message item. Old text-only transcripts replay exactly as
before. Reasoning effort is validated against the official vocabulary
(`none/minimal/low/medium/high/xhigh/max`); the truncation-recovery
ladder runs `max→xhigh→high→medium→low→minimal→minimal` and never
raises effort. A malformed `BRAIN_MAX_TOKENS` fails loud.

`debug.provider` on every turn now carries `response_model`,
`response_id`, `service_tier`, `usage.input_tokens_details.cached_tokens`,
and `error_code` / `error_type` alongside the previous fields, plus
`requested_model` for the substitution check (mismatch warns on
stderr, never fails). Billing/spend/quota 429 codes
(`credit_balance_exhausted`, `organization_spend_limit_exceeded`,
`project_spend_limit_exceeded`, `organization_usage_limit_exceeded`,
`insufficient_quota`, `billing_hard_limit_exceeded`) are terminal with
an actionable hint and are not retried. A fatal 4xx or transport
failure returns a structured `REPORT` carrying `debug.provider`
instead of raising a raw exception.

## Routing

Risk-aware model routing is ON by default. The effective tier comes from
the turn `stage` unless an explicit `risk_tier` (`T0`/`T1`/`T2` per
`docs/conventions.md`) is passed to `brain_turn`, which always wins.
Stage defaults: `plan`, `review` and `sprint` → `T2` (high model), `implement`,
`qa`, `closure` and `planner` → `T0` (low model); a missing stage maps to no tier
and falls back to `BRAIN_MODEL`, while an unknown stage is rejected by the
request preflight (`plan`, `implement`, `qa`, `review`, `sprint`, `planner`, `closure`, `brainstorm` are the
allowed values). `T1` also routes to the high
model. Override the mapping with `BRAIN_STAGE_TIERS` (comma-separated
`stage:Tier` pairs merged onto the built-in default; unusable pairs are
ignored). Set `BRAIN_RISK_ROUTING_ENABLED` to a falsy value to disable
routing entirely — every turn then uses `BRAIN_MODEL`. Missing or invalid
tiers fail safe to `BRAIN_MODEL`. For the per-tier models the unset and
blank cases differ on purpose: leaving `BRAIN_MODEL_LOW`/`BRAIN_MODEL_HIGH`
unset applies their built-in defaults, while setting a key to a blank value
falls back to `BRAIN_MODEL`, so clearing an override never silently selects
the built-in routed model. Effort
and token behavior never change under routing. Each context-ledger row
records the selected `model` and the effective `risk_tier` (metadata only
— never prompt text, diffs, or keys).

### JEV shadow routing (default-off, offline only)

`mcp-brain-bridge/jev_adapter.py` is a shadow-evaluation helper for JEV
routing research. It is disabled by default, performs no network calls, reads
no secrets, and never changes the model a turn uses. The pure
`resolve_routed_model` resolver above remains the single live authority, and
the LiteLLM transport is unchanged. A live OpenRouter-backed JEV adapter is
out of scope and requires its own task, provider proof, and Manager restart.

### Live JEV routing (opt-in, default-off)

`mcp-brain-bridge/jev_live.py` turns a JEV `Choice` decision into a model
name. The module is pure and transport-injected; `server.py` owns the only
network call and the only credential read (`OPENROUTER_API_KEY`, never
logged). The path runs after `resolve_routed_model` and is gated by
`BRAIN_JEV_LIVE_ENABLED`, which defaults off, so wire bytes are unchanged
until an operator opts in and restarts the singleton.

- `BRAIN_JEV_LIVE_ENABLED` — master switch; unset or blank means off.
- `BRAIN_JEV_API_BASE` — Decisions endpoint, default `https://openrouter.ai/api/alpha/decisions`.
- `BRAIN_JEV_MODEL` — decision model id, default `typesafe/jev-1.14`; pin a version for stable answers.
- `BRAIN_JEV_MIN_CONFIDENCE` — confidence floor, default `0.6`.
- `BRAIN_JEV_TIMEOUT` — call timeout in seconds, default `20`; deliberately short and independent of `BRAIN_HTTP_READ_TIMEOUT`.

Every failure path returns the deterministic model unchanged: flag off, no
credential, no transport, provider error, timeout, low confidence, or unknown
choice. The payload carries only the stage, the risk tier, and candidate model
names, never prompt text, diffs, or credentials. The pure resolver above stays
authoritative and is the fallback.

Live probe (2026-12-04, OpenRouter Decisions API): HTTP 200, served
`typesafe/jev-1.14-20261014`, cost about `0.0000163` USD per call. With two
candidates and distinct criteria text the model returned
`muse-spark-1.3-contributor` at confidence `0.52`
(probabilities `0.76` / `0.24`). Identical criteria text returned confidence
`0`, so per-candidate descriptions are required. Because `0.52` is below the
default `0.6` floor, that sample falls back; tune `BRAIN_JEV_MIN_CONFIDENCE`
against real turns before relying on live routing.

## Oversized Output Path

`brain_turn` measures the inline result (`output` plus `xml_blocks`) against `BRAIN_OUTPUT_INLINE_MAX` (default 50000 chars). Above the cap, `output` becomes a pointer line starting with `[brain-output]` naming the persisted artifact (`output_address`); when XML was extracted, `xml_blocks` returns empty, `block_count` reports the count, and an `[xml]` pointer line states the blocks live in the same artifact under `xml_blocks`. Below the cap, the `output` and `xml_blocks` strings keep their existing inline shape, while additive `block_count` and `diagnostics` metadata is always present. When persistence degraded and `output_address` is missing, nothing is stubbed — the inline text stays. The Hands reads the artifact with native file tools and executes the extracted blocks from it (contract in `agents/cognitive-executor.md`): full text under `full_output`, extracted blocks under `xml_blocks`. Reject turns keep the full raw output in the artifact with `block_count`, `raw_bytes`, and `diagnostics`; strict reject transcripts store a compact preview plus the artifact pointer, while semantic reject previews embed the raw text inline exactly as before. Before deciding to re-emit, the Hands runs its deterministic helper, which stays local and preserves the one-tool MCP contract. The `[brain-output]` and `[xml]` marker prefixes are part of the contract and never rename silently.

## Stage Contract

Admitted stages: `plan`, `implement`, `qa`, `review`, `sprint`, `planner`, `closure`, `brainstorm` — declared as the same set in `mcp-brain-bridge/preflight.py` `ALLOWED_STAGES`, `prompts/stage-manifest.json`, and the stage-set constant in `tests/test_stage_prompts.py`. Manager-term aliases: "code review" is the `review` stage, "planning" is the `plan` stage, sprint scope work is the `sprint` stage, Kanban file-state work is the `planner` stage. `sprint` routes T2 like plan/review; `planner` routes T0 like implement/qa/closure. Any `stage=...` literal inside prompt-facing Markdown must name an admitted stage (regression-tested).

## Prompt-cache split

Every turn computes a provider-neutral split descriptor alongside the
unchanged wire payload: the stable prefix (system prompt + bundle +
task attach) hashes to `static_prefix_sha256` (memoized per identical
static inputs — a repeat costs zero new static hashes), and everything
per-turn (user input, path/diff/failsafe appends,
fed context, shipped history) hashes to `dynamic_suffix_sha256`.
Only hashes and fixed labels travel — never prompt text, diffs, keys,
or history content. The descriptor is returned as `prompt_cache_split`
on the turn result and recorded on each context-ledger row, so repeated
turns with an identical static hash share maximal prefix bytes for any
provider-side caching. The split is logical, not a rewrite: fed context
still prepends on the wire exactly as before. Framing schema v2
length-prefixes labels as well as payloads, so NUL-bearing history
roles (caller-controlled transcript text) can never alias another
segment list's bytes; the failsafe attach hashes in its own slot,
never merged into the diff slot.


Autopilot mode (default OFF) runs the full state machine with zero
approvals. It decides from the task file and Brain context and records
the outcome. Every new Manager ruling is recorded in the task file.

## Verify

```bash
rtk test uv run --project mcp-brain-bridge --with pytest pytest tests/test_brain_bridge.py -q
````

Live calls need a valid `BRAIN_API_KEY` for the configured
`BRAIN_API_BASE`; without one the server returns `error` (HTTP 401
from the provider) instead of hanging.

## Multi-Project Root Resolution

Multi-project rule: when more than one project is active, every `brain_turn` call MUST pass `project_root` for the project that turn belongs to, or launch that project with `BRAIN_PROJECT_ROOT` set to that project's absolute path. Resolution order: the `project_root` parameter wins, then `BRAIN_PROJECT_ROOT`, then `BRAIN_WORKSPACE_ROOT`, then the bridge install directory. Reaching the install-directory fallback is a defect signal, not a feature — the bridge is a singleton on port 8105 and its install directory is shared by every project.

Symptom of a broken launch: a session transcript for project A lands under project B's tasks/.sessions directory.

Audit trail: every brain_turn call should resolve to an explicit root; the bridge logs a fallback line only when resolution failed, so absence of that line is not proof that resolution was correct.
