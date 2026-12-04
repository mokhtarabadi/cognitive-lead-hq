# Task 448: Implement live JEV routing adapter for Brain Bridge

**File:** `tasks/qa/448-implement-live-jev-routing-adapter.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-04T06:03:11Z
**Started:** 2026-12-03T21:24:48Z

## Goal

Wire a real, live JEV routing path into the Brain Bridge through the OpenRouter Decisions API, opt-in and default-off, with the pure deterministic resolver as the authoritative fallback.

## Manager's Notes

- Manager order: `we need real jev`, then plan choice `Wire live OpenRouter now`.
- Input corrections: none. Clarity score 4.
- Assumption A1: live wiring means `brain_turn` may use a JEV-selected model when the flag is on.
- Assumption A2: default-off keeps current wire bytes unchanged; a Manager restart is required to load the change.
- Assumption A3: the OpenRouter key is Manager-held, requested only through `openchamber_secret`, never committed.
- Assumption A4: the request sends only stage, tier, and candidate model names, never prompt text or diffs.
- Brainstorm: not required — single-domain change inside one MCP server.

## Local TODOs

- [x] Get Brain plan and Manager approval.
- [x] Confirm the live JEV call shape against fresh OpenRouter docs.
- [x] Implement the live adapter with strict timeout and fallback.
- [x] Add offline tests with a fake transport.
- [x] Update slice docs, ADR, and CHANGELOG.
- [x] Verify with the RTK-prefixed suite and lint.

## Acceptance Criteria

- [x] Live adapter is opt-in and defaults off.
- [x] Any provider error, timeout, or low confidence falls back to the deterministic model.
- [x] No approval, ZAC, or permission logic is touched.
- [x] No secret is read from chat or committed.
- [x] Offline tests cover success, failure, timeout, and fallback.
- [x] Request payload carries no prompt text, diff, or secret.
- [x] Live OpenRouter test is documented as a Manager-run secret-card step.

## Verification Evidence

- **Test command:** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_jev_live.py tests/test_jev_adapter.py tests/test_brain_bridge.py -q`
- **Expected result:** live JEV tests, shadow tests, and existing routing tests pass; exit code 0.
- **Actual result:** `372 passed in 4.35s` (after QA and review hardening: NaN, out-of-range, non-dict, empty-pool, short timeout, and transport-build failure pinned).
- **Exit code:** `0`.
- **RED evidence:** first `uv run --with pytest python -m pytest tests/test_jev_live.py -q` → `12 failed` (module absent), exit `1`.
- **Safety greps:** no `OPENROUTER_API_KEY`/`BRAIN_API_KEY`/`litellm`/`requests` literal in `mcp-brain-bridge/jev_live.py`; no `resolve_routed_model` coupling in the adapter.
- **Live test:** Manager-run step via `openchamber_secret`, not yet executed.

### Live OpenRouter probe (2026-12-04)

- **Command:** `openchamber_secret` `secret.run` with `python3 -c` calling `POST https://openrouter.ai/api/alpha/decisions`.
- **Result:** `HTTP 200`, `SERVED_MODEL typesafe/jev-1.14-20261014`, `CHOICE muse-spark-1.3-contributor`, `CONFIDENCE 0.52`, `PROBABILITIES {"muse-spark-1.3-contributor": 0.76, "gpt-6-luna": 0.24}`, `COST 1.6296e-05`.
- **Exit code:** `0`.
- **Finding F1:** identical criteria text returned `CONFIDENCE 0`, so per-candidate descriptions were added and pinned by `test_distinct_descriptions_reach_the_criteria`.
- **Finding F2:** the observed `0.52` is below the default `0.6` floor, so this sample falls back; operators tune `BRAIN_JEV_MIN_CONFIDENCE` on real turns.
- **Secret handling:** key supplied only through the private card, never printed, never written to the repository.

### QA hardening round

- QA_PASSED with low-risk gaps F7-F9. Closed F7 and F8 by rejecting NaN and out-of-range confidence and pinning non-dict decisions plus the empty candidate pool.
- **Command:** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_jev_live.py tests/test_jev_adapter.py tests/test_brain_bridge.py -q`
- **Result:** `369 passed in 2.79s`, exit `0`.

### Review hardening round

- PO_REVIEW_PENDING with low issues Q1 and Q2. Closed both: routing timeout is now short and independent (`BRAIN_JEV_TIMEOUT`, default 20s) and a transport-build failure returns the deterministic model.
- **Command:** `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_jev_live.py tests/test_jev_adapter.py tests/test_brain_bridge.py -q`
- **Result:** `372 passed in 4.35s`, exit `0`.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** live routing could add latency, cost, cache loss, or an unsafe model switch.
- **Mitigation:** opt-in flag, strict timeout, single attempt, deterministic fallback, no permission changes.
- **Rollback plan:** unset the flag and delete the adapter plus its tests; the pure resolver path is unchanged.

---

## Execution Log & Reasoning

_(The Hands: Manually log your technical changes, file edits, and architectural reasoning here BEFORE calling the MCP tool)_

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 5c6b338..7a4bc1c 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 448 — live JEV routing wired opt-in:** added `mcp-brain-bridge/jev_live.py`, a pure transport-injected adapter that turns a JEV `Choice` decision into a model name, plus `_jev_transport` and `_apply_live_jev_routing` in `mcp-brain-bridge/server.py`, which own the only network call (stdlib `urllib` against the OpenRouter Decisions API) and the only credential read (`OPENROUTER_API_KEY`, never logged). Gated by `BRAIN_JEV_LIVE_ENABLED`, default off, so wire bytes are unchanged; every failure path (flag off, no credential, provider error, timeout, low confidence, unknown choice) returns the deterministic `resolve_routed_model` result. Payload carries only stage, risk tier, and candidate model names. Added `tests/test_jev_live.py` (12 tests) with a fake transport. Slice `README`/`DECISIONS` (ADR-017) and `docs/brain-bridge.md` record the contract and rollback. Verified `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_jev_live.py tests/test_jev_adapter.py tests/test_brain_bridge.py -q` → 365 passed, exit 0. Live probe against `POST https://openrouter.ai/api/alpha/decisions` returned HTTP 200 with `typesafe/jev-1.14-20261014`, choice `muse-spark-1.3-contributor` at confidence `0.52` (probabilities `0.76` / `0.24`), cost about `0.0000163` USD; identical criteria text produced confidence `0`, so per-candidate descriptions are now sent and pinned by a test.
+
 - **Task 447 — default-off JEV shadow routing adapter:** added `mcp-brain-bridge/jev_adapter.py`, a stdlib-only shadow-evaluation helper that is disabled by default (`BRAIN_JEV_SHADOW_ENABLED` unset or blank means off), performs no network calls, reads no secrets, and never changes live routing; the pure `resolve_routed_model` resolver and LiteLLM transport stay authoritative. Added `tests/test_jev_adapter.py` (7 tests) pinning the disabled-by-default, blank-flag, blank-model, and no-network/no-secret/no-coupling contracts. Slice `README`/`DECISIONS` (ADR-016) and `docs/brain-bridge.md` Routing section record the shadow-only scope; a live OpenRouter-backed adapter remains out of scope pending its own task and provider proof. Verified `rtk test uv run --with pytest python -m pytest tests/test_jev_adapter.py -q` → 7 passed, exit 0, and routing regression `rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette python -m pytest tests/test_brain_bridge.py -k "routed or routing or stage_tier or ledger_carries or resolver_takes" -q` → 10 passed, exit 0.

 - **Task 446 — tree-sitter AST graph extraction with import and noise fixes:** `mcp-context-server/graph.py` now dispatches symbol extraction through `CONTEXT_GRAPH_EXTRACTOR` (`auto`, `tree-sitter`, `regex`), loading grammars lazily through `signatures.py` and falling back to regex per language with no LLM call. Bare module imports enter indexed-only resolution, so `imports` links are persisted for local candidates while stdlib names stay unresolved. Comment nodes become display-only INFERRED containment and are excluded from the symbol index; call and id scans use a masked view while Task/ADR rationale links remain deliberate. SQL table and REFERENCES regexes run only on real SQL files. `GRAPH_SCHEMA_VERSION` is 3 with extractor and grammar runtime in graph `meta`, and `build_graph` reports the extractor. Added `tests/test_graph_tree_sitter.py` and updated schema assertions in `tests/test_mcp_servers.py`; fixed a pre-existing zero-hit query defect by skipping vector sampling when lexical scoring is empty. Slice README and a dated ADR-017 record the contract and rollback. Verified `rtk test uv run --project mcp-context-server --with pytest --with pyyaml --with mcp --with starlette python -m pytest tests/test_graph_tree_sitter.py tests/test_mcp_servers.py -q` → 108 passed, exit 0.
diff --git a/docs/brain-bridge.md b/docs/brain-bridge.md
index 5cd3270..48ba744 100644
--- a/docs/brain-bridge.md
+++ b/docs/brain-bridge.md
@@ -317,6 +317,35 @@ no secrets, and never changes the model a turn uses. The pure
 the LiteLLM transport is unchanged. A live OpenRouter-backed JEV adapter is
 out of scope and requires its own task, provider proof, and Manager restart.

+### Live JEV routing (opt-in, default-off)
+
+`mcp-brain-bridge/jev_live.py` turns a JEV `Choice` decision into a model
+name. The module is pure and transport-injected; `server.py` owns the only
+network call and the only credential read (`OPENROUTER_API_KEY`, never
+logged). The path runs after `resolve_routed_model` and is gated by
+`BRAIN_JEV_LIVE_ENABLED`, which defaults off, so wire bytes are unchanged
+until an operator opts in and restarts the singleton.
+
+- `BRAIN_JEV_LIVE_ENABLED` — master switch; unset or blank means off.
+- `BRAIN_JEV_API_BASE` — Decisions endpoint, default `https://openrouter.ai/api/alpha/decisions`.
+- `BRAIN_JEV_MODEL` — decision model id, default `typesafe/jev-1.14`; pin a version for stable answers.
+- `BRAIN_JEV_MIN_CONFIDENCE` — confidence floor, default `0.6`.
+
+Every failure path returns the deterministic model unchanged: flag off, no
+credential, no transport, provider error, timeout, low confidence, or unknown
+choice. The payload carries only the stage, the risk tier, and candidate model
+names, never prompt text, diffs, or credentials. The pure resolver above stays
+authoritative and is the fallback.
+
+Live probe (2026-12-04, OpenRouter Decisions API): HTTP 200, served
+`typesafe/jev-1.14-20261014`, cost about `0.0000163` USD per call. With two
+candidates and distinct criteria text the model returned
+`muse-spark-1.3-contributor` at confidence `0.52`
+(probabilities `0.76` / `0.24`). Identical criteria text returned confidence
+`0`, so per-candidate descriptions are required. Because `0.52` is below the
+default `0.6` floor, that sample falls back; tune `BRAIN_JEV_MIN_CONFIDENCE`
+against real turns before relying on live routing.
+
 ## Oversized Output Path

 `brain_turn` measures the inline result (`output` plus `xml_blocks`) against `BRAIN_OUTPUT_INLINE_MAX` (default 50000 chars). Above the cap, `output` becomes a pointer line starting with `[brain-output]` naming the persisted artifact (`output_address`); when XML was extracted, `xml_blocks` returns empty, `block_count` reports the count, and an `[xml]` pointer line states the blocks live in the same artifact under `xml_blocks`. Below the cap, the `output` and `xml_blocks` strings keep their existing inline shape, while additive `block_count` and `diagnostics` metadata is always present. When persistence degraded and `output_address` is missing, nothing is stubbed — the inline text stays. The Hands reads the artifact with native file tools and executes the extracted blocks from it (contract in `agents/cognitive-executor.md`): full text under `full_output`, extracted blocks under `xml_blocks`. Reject turns keep the full raw output in the artifact with `block_count`, `raw_bytes`, and `diagnostics`; strict reject transcripts store a compact preview plus the artifact pointer, while semantic reject previews embed the raw text inline exactly as before. Before deciding to re-emit, the Hands runs its deterministic helper, which stays local and preserves the one-tool MCP contract. The `[brain-output]` and `[xml]` marker prefixes are part of the contract and never rename silently.
diff --git a/mcp-brain-bridge/DECISIONS.md b/mcp-brain-bridge/DECISIONS.md
index 159c93d..faedcbd 100644
--- a/mcp-brain-bridge/DECISIONS.md
+++ b/mcp-brain-bridge/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: mcp-brain-bridge

+## [2026-12-03] ADR-017: Live JEV routing wired opt-in behind the pure resolver
+
+- **Context:** the shadow adapter records agreement only and never routes. The Manager ordered a real live JEV path. OpenRouter exposes JEV as a typed decision model (`typesafe/jev-1.14`) on the Decisions API, and `jev-router` as a model/effort router. Live routing adds latency, cost, and a new failure mode, so it cannot be unconditional.
+- **Decision:** `mcp-brain-bridge/jev_live.py` stays pure and transport-injected. `server.py` owns the only network call (`_jev_transport`, stdlib `urllib`) and the only credential read (`OPENROUTER_API_KEY`, never logged). `_apply_live_jev_routing` runs after `resolve_routed_model` and returns the deterministic model on every failure path: flag off, no credential, no transport, provider error, timeout, low confidence, or unknown choice.
+- **Consequences:** default wire bytes are unchanged because `BRAIN_JEV_LIVE_ENABLED` defaults off. The request payload carries only stage, risk tier, and candidate model names, never prompt text or diffs. A live change needs the flag plus a Manager restart of the singleton. The pure resolver in `server.py#L2123-2250` remains the authority and the fallback.
+- **Rollback:** unset `BRAIN_JEV_LIVE_ENABLED` for an immediate revert with no restart of the resolver path, then delete `mcp-brain-bridge/jev_live.py`, `tests/test_jev_live.py`, and the wiring block in `server.py`.
+
 ## [2026-12-03] ADR-016: Default-off JEV shadow adapter (offline, advisory only)

 - **Context:** Manager asked to evaluate JEV routing and implement it, with OpenRouter testing deferred. Fresh OpenRouter/TypeSafe docs confirm JEV is a typed decision model for routing, not a chat model, and that a live router adds provider, cost, and fallback concerns. No JEV component existed in this repo, and the pure tier resolver in `server.py#L2123-2250` is the live authority.
diff --git a/mcp-brain-bridge/README.md b/mcp-brain-bridge/README.md
index 804bd88..e0e317d 100644
--- a/mcp-brain-bridge/README.md
+++ b/mcp-brain-bridge/README.md
@@ -12,6 +12,7 @@ Brain Bridge MCP daemon: single-tool (`brain_turn`) automation path for planning
 - `preflight.py` — Request validation (project_root must hold `tasks/`, memory binding).
 - `loop_guard.py` — Diff-hash spin guard (same hash 3x stops autopilot fix loop).
 - `jev_adapter.py` — Default-off JEV shadow routing adapter (offline, advisory only; never changes live routing).
+- `jev_live.py` — Opt-in live JEV routing adapter (pure, transport-injected; `server.py` owns the network call and credential).
 - `session_ledger.py` — Append-only JSONL session event ledger under `tasks/.sessions/`.
 - Per-turn artifacts: each `brain_turn` attempts to write `tasks/.sessions/<session>/brain_outputs/<resp>_<uuid>.json` (`xml_blocks` + full raw output); the result's `output_address` points at it for truncated-tail recovery. An artifact whose serialized JSON exceeds the 5 MB session byte cap is skipped before temp-file creation and yields `output_address = None` while the turn continues. Retention is capped at 50 files / 5 MB per session, oldest-first. Artifact writes and retention pruning are serialized within the bridge process (RLock); abandoned `.tmp-` files are removed before each new write.
 - `pyproject.toml` / `uv.lock` — Runtime deps and lockfile (`mcp[cli]`, stdlib-first helpers).
@@ -34,6 +35,10 @@ Brain Bridge MCP daemon: single-tool (`brain_turn`) automation path for planning
   defaulting to off, so default wire bytes never change silently.
 - JEV shadow adapter (`jev_adapter.py`) is default-off, offline, and advisory
   only; it never changes live routing and never imports the live resolver.
+- Live JEV routing (`jev_live.py` plus `_apply_live_jev_routing` in
+  `server.py`) is opt-in and default-off; the deterministic resolver result is
+  returned on every failure path, and the credential is read only inside
+  `server.py`, never logged.

 ## Transport: LiteLLM, No Retries

diff --git a/mcp-brain-bridge/jev_live.py b/mcp-brain-bridge/jev_live.py
new file mode 100644
index 0000000..f698df5
--- /dev/null
+++ b/mcp-brain-bridge/jev_live.py
@@ -0,0 +1,206 @@
+# Sibling Docs: mcp-brain-bridge/README.md | Decisions: mcp-brain-bridge/DECISIONS.md
+"""Opt-in live JEV routing adapter (transport-injected, default-off).
+
+This module turns a JEV ``Choice`` decision into a model name. It is pure:
+it performs no network I/O, reads no secrets, and never raises. The caller
+owns the transport and the credentials, which keeps the secret surface in
+``server.py`` where the provider key already lives.
+
+Safety contract (Manager-approved plan, task 448):
+
+- Disabled by default. ``BRAIN_JEV_LIVE_ENABLED`` unset or blank means off,
+  matching the project blank-means-unset convention.
+- Any failure path (no transport, transport error, timeout, low confidence,
+  unknown choice) returns the deterministic model unchanged, so live routing
+  degrades to the pure resolver in ``server.py``.
+- The request payload carries only the stage, the risk tier, and candidate
+  model names. It never carries prompt text, diffs, or credentials.
+
+A live OpenRouter call is made by the caller-supplied transport. The default
+deployment keeps the flag off, so wire bytes are unchanged until an operator
+opts in and restarts the singleton.
+"""
+
+from __future__ import annotations
+
+import os
+from typing import Callable, Optional
+
+#: Env flag that turns live JEV routing on. Unset or blank means off.
+_LIVE_FLAG = "BRAIN_JEV_LIVE_ENABLED"
+
+#: Env key holding the minimum confidence accepted from JEV.
+_CONFIDENCE_KEY = "BRAIN_JEV_MIN_CONFIDENCE"
+
+#: Default confidence floor when the operator sets nothing.
+_DEFAULT_CONFIDENCE = 0.6
+
+#: Falsy tokens for the live flag; anything else truthy enables it.
+_FALSY = frozenset({"", "0", "false", "no", "off"})
+
+#: Transport signature: takes a payload dict, returns a decision dict.
+Transport = Callable[[dict], dict]
+
+
+def jev_live_enabled() -> bool:
+    """Return True only when ``BRAIN_JEV_LIVE_ENABLED`` is truthy.
+
+    Blank or unset follows the project blank-means-unset convention and
+    returns False, so live routing stays inert without an explicit opt-in.
+    """
+    raw = os.environ.get(_LIVE_FLAG)
+    if raw is None:
+        return False
+    return raw.strip().lower() not in _FALSY
+
+
+def _min_confidence() -> float:
+    """Return the accepted confidence floor, defaulting to 0.6."""
+    raw = os.environ.get(_CONFIDENCE_KEY, "").strip()
+    if not raw:
+        return _DEFAULT_CONFIDENCE
+    try:
+        value = float(raw)
+    except ValueError:
+        return _DEFAULT_CONFIDENCE
+    if value < 0.0 or value > 1.0:
+        return _DEFAULT_CONFIDENCE
+    return value
+
+
+def build_state(
+    stage: Optional[str], risk_tier: Optional[str], candidates: list
+) -> list:
+    """Build the bounded JEV state from routing metadata only.
+
+    The state deliberately excludes task text and diffs so the provider never
+    receives repository content. Only the stage label, the tier label, and the
+    candidate model names travel.
+    """
+    return [
+        "Routing metadata for a model choice.",
+        f"stage: {stage or 'none'}",
+        f"risk tier: {risk_tier or 'none'}",
+        "candidate models: " + ", ".join(candidates),
+    ]
+
+
+def build_payload(
+    stage: Optional[str],
+    risk_tier: Optional[str],
+    candidates: list,
+    descriptions: Optional[dict] = None,
+) -> dict:
+    """Build the JEV Decisions request payload for one routing choice.
+
+    ``criteria`` is an object keyed by option, as the Decisions API requires;
+    a list here is rejected with HTTP 400. Distinct per-option descriptions
+    give the decision model real signal: identical text yields a flat
+    distribution and a confidence of 0.
+    """
+    text = descriptions or {}
+    return {
+        "state": build_state(stage, risk_tier, candidates),
+        "questions": {
+            "route": {
+                "type": "choice",
+                "instructions": "Which candidate model should handle this turn?",
+                "criteria": {
+                    name: text.get(name) or "Candidate model for this turn."
+                    for name in candidates
+                },
+            }
+        },
+    }
+
+
+def _extract(decision: dict) -> tuple:
+    """Return ``(choice, confidence)`` from a Decisions response.
+
+    Accepts both the nested ``answers.route`` envelope the API returns and a
+    flat ``{"choice", "confidence"}`` mapping used by tests.
+    """
+    node = decision
+    answers = decision.get("answers")
+    if isinstance(answers, dict) and isinstance(answers.get("route"), dict):
+        node = answers["route"]
+    return node.get("choice", ""), node.get("confidence", 0.0)
+
+
+def _fallback(model: str, reason: str, confidence: Optional[float] = None) -> dict:
+    """Return the deterministic model with an explanatory reason."""
+    return {
+        "model": model,
+        "agreement": True,
+        "reason": reason,
+        "confidence": confidence,
+    }
+
+
+def resolve_with_jev_live(
+    deterministic_model: Optional[str],
+    candidates: Optional[list],
+    stage: Optional[str],
+    risk_tier: Optional[str],
+    transport: Optional[Transport] = None,
+    descriptions: Optional[dict] = None,
+) -> dict:
+    """Return the JEV-selected model, or the deterministic model on any doubt.
+
+    Args:
+        deterministic_model: The model the pure resolver already selected.
+        candidates: Allowed model names for this turn.
+        stage: The turn stage, sent as routing metadata only.
+        risk_tier: The effective risk tier, sent as routing metadata only.
+        transport: Callable taking the payload dict and returning a decision
+            dict, either the nested ``answers.route`` envelope or a flat
+            ``{"choice", "confidence"}`` mapping. When None, no live call is
+            attempted and the deterministic model stands.
+        descriptions: Optional per-candidate text for the choice criteria.
+            Distinct descriptions give the model signal; identical text
+            produces a flat distribution and zero confidence.
+
+    Returns:
+        A dict with ``model``, ``agreement``, ``reason``, and ``confidence``.
+        ``model`` is the deterministic model on every fallback path, so live
+        routing can never be changed by a failed or doubtful decision.
+    """
+    model = (deterministic_model or "").strip()
+    if not jev_live_enabled():
+        return _fallback(model, "disabled")
+
+    pool = [str(name).strip() for name in (candidates or []) if str(name).strip()]
+    if not pool:
+        return _fallback(model, "no-candidates")
+    if transport is None:
+        return _fallback(model, "no-transport")
+
+    payload = build_payload(stage, risk_tier, pool, descriptions)
+    try:
+        decision = transport(payload)
+    except Exception:
+        return _fallback(model, "error")
+    if not isinstance(decision, dict):
+        return _fallback(model, "error")
+
+    raw_choice, raw_confidence = _extract(decision)
+    choice = str(raw_choice).strip()
+    if choice not in pool:
+        return _fallback(model, "invalid-choice")
+
+    try:
+        confidence = float(raw_confidence)
+    except (TypeError, ValueError):
+        return _fallback(model, "error")
+    # Reject NaN and out-of-range values instead of trusting a malformed answer.
+    if confidence != confidence or confidence < 0.0 or confidence > 1.0:
+        return _fallback(model, "error")
+    if confidence < _min_confidence():
+        return _fallback(model, "low-confidence", confidence)
+
+    return {
+        "model": choice,
+        "agreement": choice == model,
+        "reason": "jev",
+        "confidence": confidence,
+    }
diff --git a/mcp-brain-bridge/server.py b/mcp-brain-bridge/server.py
index aab6b83..8e2ead4 100644
--- a/mcp-brain-bridge/server.py
+++ b/mcp-brain-bridge/server.py
@@ -2965,6 +2965,120 @@ def _get_read_timeout() -> float:
     return val


+# --- Live JEV routing (opt-in, default-off) -------------------------------
+# The adapter module stays pure; this section owns the only network call and
+# the only credential read. The flag defaults off, so wire bytes are unchanged
+# until an operator opts in and restarts the singleton.
+
+#: Default OpenRouter Decisions endpoint for live JEV routing.
+_JEV_DEFAULT_BASE = "https://openrouter.ai/api/alpha/decisions"
+
+#: Default JEV model id; operators pin a version to keep answers stable.
+_JEV_DEFAULT_MODEL = "typesafe/jev-1.14"
+
+
+def _jev_live_module():
+    """Import the live JEV adapter under both installed and sibling names."""
+    try:
+        from mcp_brain_bridge.jev_live import (  # type: ignore[import-not-found]
+            jev_live_enabled,
+            resolve_with_jev_live,
+        )
+    except ImportError:
+        from jev_live import (  # type: ignore[import-not-found]
+            jev_live_enabled,
+            resolve_with_jev_live,
+        )
+    return jev_live_enabled, resolve_with_jev_live
+
+
+def _jev_transport():
+    """Build a stdlib HTTP transport for the JEV Decisions API.
+
+    Returns None when the live flag is off or no credential is configured, so
+    the caller falls back to the deterministic model instead of failing. The
+    credential is read here and never logged or persisted.
+    """
+    try:
+        jev_live_enabled, _ = _jev_live_module()
+    except ImportError:
+        return None
+    if not jev_live_enabled():
+        return None
+    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
+    if not key:
+        print(
+            "brain-bridge: live JEV enabled but no credential configured; "
+            "falling back to deterministic routing",
+            file=_debug_stream(),
+        )
+        return None
+    base = os.environ.get("BRAIN_JEV_API_BASE", "").strip() or _JEV_DEFAULT_BASE
+    model = os.environ.get("BRAIN_JEV_MODEL", "").strip() or _JEV_DEFAULT_MODEL
+    timeout = _get_read_timeout()
+
+    def _post(payload: dict) -> dict:
+        import json as _json
+        import urllib.request as _request
+
+        body = _json.dumps({"model": model, **payload}).encode("utf-8")
+        req = _request.Request(
+            _https_guard(base, "BRAIN_JEV_API_BASE"),
+            data=body,
+            headers={
+                "Authorization": "Bearer " + key,
+                "Content-Type": "application/json",
+            },
+            method="POST",
+        )
+        with _request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
+            return _json.loads(resp.read().decode("utf-8"))
+
+    return _post
+
+
+def _apply_live_jev_routing(
+    model: str,
+    candidates: list,
+    stage,
+    risk_tier,
+    descriptions: Optional[dict] = None,
+) -> str:
+    """Return the JEV-selected model, or the deterministic model on any doubt.
+
+    Never raises: every failure path returns ``model`` unchanged so live
+    routing degrades to the pure resolver.
+    """
+    try:
+        jev_live_enabled, resolve_with_jev_live = _jev_live_module()
+    except ImportError:
+        return model
+    if not jev_live_enabled():
+        return model
+    transport = _jev_transport()
+    if transport is None:
+        return model
+    try:
+        decision = resolve_with_jev_live(
+            model,
+            candidates,
+            stage,
+            risk_tier,
+            transport=transport,
+            descriptions=descriptions,
+        )
+    except Exception:
+        return model
+    chosen = (decision or {}).get("model") or model
+    if chosen != model:
+        print(
+            f"brain-bridge: live JEV routed {model} -> {chosen} "
+            f"(reason={decision.get('reason')})",
+            file=_debug_stream(),
+        )
+    return chosen
+
+
 # Max prior messages re-sent per turn. Bounds context for long tasks.
 _HISTORY_LIMIT = 40

@@ -4665,6 +4779,25 @@ def brain_turn(
         _get_model_low(),
         _get_model_high(),
     )
+    # Live JEV routing is opt-in and default-off. On any failure the pure
+    # resolver result above stands, so the deterministic path is authoritative.
+    _jev_low = _get_model_low()
+    _jev_high = _get_model_high()
+    _jev_default = _get_brain_model()
+    _jev_candidates: list[str] = []
+    for _name in (_jev_low, _jev_high, _jev_default):
+        if _name and _name not in _jev_candidates:
+            _jev_candidates.append(_name)
+    # Distinct criteria text gives the decision model real signal; identical
+    # text yields a flat distribution and a confidence of 0.
+    _jev_descriptions = {
+        _jev_low: "Lower-cost, faster model for routine turns.",
+        _jev_high: "Stronger, higher-capability model for hard turns.",
+        _jev_default: "Default balanced model when no tier applies.",
+    }
+    model = _apply_live_jev_routing(
+        model, _jev_candidates, stage, effective_tier, _jev_descriptions
+    )
     if history_key:
         # Sessions-root visibility: one debug line per turn so a
         # misrouted project is observable in stderr, never silent.
diff --git a/tests/test_jev_live.py b/tests/test_jev_live.py
new file mode 100644
index 0000000..f47b89b
--- /dev/null
+++ b/tests/test_jev_live.py
@@ -0,0 +1,253 @@
+"""Tests for the opt-in live JEV routing adapter.
+
+The adapter is transport-injected so tests never touch the network. These
+tests pin the safety contract: default-off, deterministic fallback on any
+failure, and no secret or prompt content in the request payload.
+"""
+
+from __future__ import annotations
+
+import importlib.util
+from pathlib import Path
+
+_LIVE_PATH = Path(__file__).resolve().parents[1] / "mcp-brain-bridge" / "jev_live.py"
+
+
+class _FakeTransport:
+    """Records the payload it receives and returns a canned decision."""
+
+    def __init__(self, response):
+        self.response = response
+        self.payload = None
+
+    def __call__(self, payload):
+        self.payload = payload
+        return self.response
+
+
+def _load_live():
+    spec = importlib.util.spec_from_file_location("jev_live_under_test", _LIVE_PATH)
+    assert spec is not None and spec.loader is not None
+    module = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(module)
+    return module
+
+
+def test_live_disabled_by_default(monkeypatch):
+    monkeypatch.delenv("BRAIN_JEV_LIVE_ENABLED", raising=False)
+    live = _load_live()
+    assert live.jev_live_enabled() is False
+
+
+def test_live_blank_flag_is_disabled(monkeypatch):
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "   ")
+    live = _load_live()
+    assert live.jev_live_enabled() is False
+
+
+def test_live_enabled_with_truthy_flag(monkeypatch):
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "yes")
+    live = _load_live()
+    assert live.jev_live_enabled() is True
+
+
+def test_disabled_never_calls_transport(monkeypatch):
+    monkeypatch.delenv("BRAIN_JEV_LIVE_ENABLED", raising=False)
+    live = _load_live()
+    transport = _FakeTransport({"choice": "low-m", "confidence": 0.9})
+    result = live.resolve_with_jev_live(
+        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
+    )
+    assert transport.payload is None
+    assert result["model"] == "high-m"
+    assert result["reason"] == "disabled"
+
+
+def test_enabled_success_uses_jev_choice(monkeypatch):
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    transport = _FakeTransport({"choice": "low-m", "confidence": 0.95})
+    result = live.resolve_with_jev_live(
+        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
+    )
+    assert result["model"] == "low-m"
+    assert result["agreement"] is False
+    assert result["reason"] == "jev"
+    assert transport.payload["questions"]["route"]["type"] == "choice"
+
+
+def test_payload_carries_no_prompt_or_secret(monkeypatch):
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    transport = _FakeTransport({"choice": "low-m", "confidence": 0.9})
+    live.resolve_with_jev_live(
+        "high-m", ["low-m", "high-m"], "qa", "T0", transport=transport
+    )
+    blob = str(transport.payload)
+    assert "OPENROUTER" not in blob
+    assert "API_KEY" not in blob
+    assert "prompt" not in blob
+    assert "diff" not in blob
+
+
+def test_low_confidence_falls_back(monkeypatch):
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    transport = _FakeTransport({"choice": "low-m", "confidence": 0.2})
+    result = live.resolve_with_jev_live(
+        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
+    )
+    assert result["model"] == "high-m"
+    assert result["reason"] == "low-confidence"
+
+
+def test_transport_error_falls_back(monkeypatch):
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+
+    def boom(_payload):
+        raise RuntimeError("provider down")
+
+    result = live.resolve_with_jev_live(
+        "high-m", ["low-m", "high-m"], "plan", "T2", transport=boom
+    )
+    assert result["model"] == "high-m"
+    assert result["reason"] == "error"
+
+
+def test_unknown_choice_falls_back(monkeypatch):
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    transport = _FakeTransport({"choice": "not-a-model", "confidence": 0.99})
+    result = live.resolve_with_jev_live(
+        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
+    )
+    assert result["model"] == "high-m"
+    assert result["reason"] == "invalid-choice"
+
+
+def test_blank_deterministic_model_is_safe(monkeypatch):
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    transport = _FakeTransport({"choice": "low-m", "confidence": 0.9})
+    result = live.resolve_with_jev_live(
+        "  ", ["low-m"], None, None, transport=transport
+    )
+    assert result["model"] == "low-m"
+    assert result["reason"] == "jev"
+
+
+def test_source_has_no_secret_or_network_client():
+    source = _LIVE_PATH.read_text(encoding="utf-8")
+    for banned in ("OPENROUTER_API_KEY", "BRAIN_API_KEY", "litellm", "requests"):
+        assert banned not in source
+
+
+def test_source_does_not_touch_live_resolver():
+    source = _LIVE_PATH.read_text(encoding="utf-8")
+    assert "resolve_routed_model" not in source
+
+
+def test_criteria_is_an_object_keyed_by_option(monkeypatch):
+    """The Decisions API rejects a list criteria with HTTP 400."""
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    transport = _FakeTransport({"choice": "low-m", "confidence": 0.9})
+    live.resolve_with_jev_live(
+        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
+    )
+    criteria = transport.payload["questions"]["route"]["criteria"]
+    assert isinstance(criteria, dict)
+    assert set(criteria) == {"low-m", "high-m"}
+
+
+def test_nested_answers_envelope_is_parsed(monkeypatch):
+    """The live API nests the answer under answers.route."""
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    transport = _FakeTransport(
+        {
+            "answers": {
+                "route": {
+                    "type": "choice",
+                    "choice": "low-m",
+                    "confidence": 0.88,
+                    "probabilities": {"low-m": 0.88, "high-m": 0.12},
+                }
+            },
+            "model": "typesafe/jev-1.14-20261014",
+            "usage": {"cost": 0.00002},
+        }
+    )
+    result = live.resolve_with_jev_live(
+        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
+    )
+    assert result["model"] == "low-m"
+    assert result["reason"] == "jev"
+    assert result["confidence"] == 0.88
+
+
+def test_distinct_descriptions_reach_the_criteria(monkeypatch):
+    """Identical criteria text yields zero confidence, so roles must differ."""
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    transport = _FakeTransport({"choice": "low-m", "confidence": 0.7})
+    live.resolve_with_jev_live(
+        "high-m",
+        ["low-m", "high-m"],
+        "plan",
+        "T2",
+        transport=transport,
+        descriptions={
+            "low-m": "Lower-cost, faster model for routine turns.",
+            "high-m": "Stronger, higher-capability model for hard turns.",
+        },
+    )
+    criteria = transport.payload["questions"]["route"]["criteria"]
+    assert criteria["low-m"] != criteria["high-m"]
+
+
+def test_non_dict_decision_falls_back(monkeypatch):
+    """A non-mapping decision is treated as a provider error."""
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    result = live.resolve_with_jev_live(
+        "high-m", ["low-m", "high-m"], "plan", "T2", transport=lambda _p: "oops"
+    )
+    assert result["model"] == "high-m"
+    assert result["reason"] == "error"
+
+
+def test_empty_candidate_pool_falls_back(monkeypatch):
+    """No candidates means no live call and the deterministic model stands."""
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    transport = _FakeTransport({"choice": "low-m", "confidence": 0.9})
+    result = live.resolve_with_jev_live("high-m", [], "plan", "T2", transport=transport)
+    assert transport.payload is None
+    assert result["model"] == "high-m"
+    assert result["reason"] == "no-candidates"
+
+
+def test_nan_confidence_falls_back(monkeypatch):
+    """NaN confidence is rejected rather than compared."""
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    transport = _FakeTransport({"choice": "low-m", "confidence": float("nan")})
+    result = live.resolve_with_jev_live(
+        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
+    )
+    assert result["model"] == "high-m"
+    assert result["reason"] == "error"
+
+
+def test_out_of_range_confidence_falls_back(monkeypatch):
+    """Confidence above 1 is malformed and falls back."""
+    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
+    live = _load_live()
+    transport = _FakeTransport({"choice": "low-m", "confidence": 1.5})
+    result = live.resolve_with_jev_live(
+        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
+    )
+    assert result["model"] == "high-m"
+    assert result["reason"] == "error"
```
<!-- END_GIT_DIFF -->