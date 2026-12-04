# Sibling Docs: mcp-brain-bridge/README.md | Decisions: mcp-brain-bridge/DECISIONS.md
"""Opt-in live JEV routing adapter (transport-injected, default-off).

This module turns a JEV ``Choice`` decision into a model name. It is pure:
it performs no network I/O, reads no secrets, and never raises. The caller
owns the transport and the credentials, which keeps the secret surface in
``server.py`` where the provider key already lives.

Safety contract (Manager-approved plan, task 448):

- Disabled by default. ``BRAIN_JEV_LIVE_ENABLED`` unset or blank means off,
  matching the project blank-means-unset convention.
- Any failure path (no transport, transport error, timeout, low confidence,
  unknown choice) returns the deterministic model unchanged, so live routing
  degrades to the pure resolver in ``server.py``.
- The request payload carries only the stage, the risk tier, and candidate
  model names. It never carries prompt text, diffs, or credentials.

A live OpenRouter call is made by the caller-supplied transport. The default
deployment keeps the flag off, so wire bytes are unchanged until an operator
opts in and restarts the singleton.
"""

from __future__ import annotations

import os
from typing import Callable, Optional

#: Env flag that turns live JEV routing on. Unset or blank means off.
_LIVE_FLAG = "BRAIN_JEV_LIVE_ENABLED"

#: Env key holding the minimum confidence accepted from JEV.
_CONFIDENCE_KEY = "BRAIN_JEV_MIN_CONFIDENCE"

#: Default confidence floor when the operator sets nothing.
_DEFAULT_CONFIDENCE = 0.6

#: Falsy tokens for the live flag; anything else truthy enables it.
_FALSY = frozenset({"", "0", "false", "no", "off"})

#: Transport signature: takes a payload dict, returns a decision dict.
Transport = Callable[[dict], dict]


def jev_live_enabled() -> bool:
    """Return True only when ``BRAIN_JEV_LIVE_ENABLED`` is truthy.

    Blank or unset follows the project blank-means-unset convention and
    returns False, so live routing stays inert without an explicit opt-in.
    """
    raw = os.environ.get(_LIVE_FLAG)
    if raw is None:
        return False
    return raw.strip().lower() not in _FALSY


def jev_timeout() -> float:
    """Return the live JEV call timeout in seconds.

    Deliberately short and independent of ``BRAIN_HTTP_READ_TIMEOUT``: a
    routing decision must never add minutes of latency. Unset, blank, or
    malformed values fall back to 20 seconds.
    """
    raw = os.environ.get("BRAIN_JEV_TIMEOUT", "").strip()
    if not raw:
        return 20.0
    try:
        value = float(raw)
    except ValueError:
        return 20.0
    if value <= 0.0:
        return 20.0
    return value


def _min_confidence() -> float:
    """Return the accepted confidence floor, defaulting to 0.6."""
    raw = os.environ.get(_CONFIDENCE_KEY, "").strip()
    if not raw:
        return _DEFAULT_CONFIDENCE
    try:
        value = float(raw)
    except ValueError:
        return _DEFAULT_CONFIDENCE
    if value < 0.0 or value > 1.0:
        return _DEFAULT_CONFIDENCE
    return value


def build_state(
    stage: Optional[str], risk_tier: Optional[str], candidates: list
) -> list:
    """Build the bounded JEV state from routing metadata only.

    The state deliberately excludes task text and diffs so the provider never
    receives repository content. Only the stage label, the tier label, and the
    candidate model names travel.
    """
    return [
        "Routing metadata for a model choice.",
        f"stage: {stage or 'none'}",
        f"risk tier: {risk_tier or 'none'}",
        "candidate models: " + ", ".join(candidates),
    ]


def build_payload(
    stage: Optional[str],
    risk_tier: Optional[str],
    candidates: list,
    descriptions: Optional[dict] = None,
) -> dict:
    """Build the JEV Decisions request payload for one routing choice.

    ``criteria`` is an object keyed by option, as the Decisions API requires;
    a list here is rejected with HTTP 400. Distinct per-option descriptions
    give the decision model real signal: identical text yields a flat
    distribution and a confidence of 0.
    """
    text = descriptions or {}
    return {
        "state": build_state(stage, risk_tier, candidates),
        "questions": {
            "route": {
                "type": "choice",
                "instructions": "Which candidate model should handle this turn?",
                "criteria": {
                    name: text.get(name) or "Candidate model for this turn."
                    for name in candidates
                },
            }
        },
    }


def _extract(decision: dict) -> tuple:
    """Return ``(choice, confidence)`` from a Decisions response.

    Accepts both the nested ``answers.route`` envelope the API returns and a
    flat ``{"choice", "confidence"}`` mapping used by tests.
    """
    node = decision
    answers = decision.get("answers")
    if isinstance(answers, dict) and isinstance(answers.get("route"), dict):
        node = answers["route"]
    return node.get("choice", ""), node.get("confidence", 0.0)


def _fallback(model: str, reason: str, confidence: Optional[float] = None) -> dict:
    """Return the deterministic model with an explanatory reason."""
    return {
        "model": model,
        "agreement": True,
        "reason": reason,
        "confidence": confidence,
    }


def resolve_with_jev_live(
    deterministic_model: Optional[str],
    candidates: Optional[list],
    stage: Optional[str],
    risk_tier: Optional[str],
    transport: Optional[Transport] = None,
    descriptions: Optional[dict] = None,
) -> dict:
    """Return the JEV-selected model, or the deterministic model on any doubt.

    Args:
        deterministic_model: The model the pure resolver already selected.
        candidates: Allowed model names for this turn.
        stage: The turn stage, sent as routing metadata only.
        risk_tier: The effective risk tier, sent as routing metadata only.
        transport: Callable taking the payload dict and returning a decision
            dict, either the nested ``answers.route`` envelope or a flat
            ``{"choice", "confidence"}`` mapping. When None, no live call is
            attempted and the deterministic model stands.
        descriptions: Optional per-candidate text for the choice criteria.
            Distinct descriptions give the model signal; identical text
            produces a flat distribution and zero confidence.

    Returns:
        A dict with ``model``, ``agreement``, ``reason``, and ``confidence``.
        ``model`` is the deterministic model on every fallback path, so live
        routing can never be changed by a failed or doubtful decision.
    """
    model = (deterministic_model or "").strip()
    if not jev_live_enabled():
        return _fallback(model, "disabled")

    pool = [str(name).strip() for name in (candidates or []) if str(name).strip()]
    if not pool:
        return _fallback(model, "no-candidates")
    if transport is None:
        return _fallback(model, "no-transport")

    payload = build_payload(stage, risk_tier, pool, descriptions)
    try:
        decision = transport(payload)
    except Exception:
        return _fallback(model, "error")
    if not isinstance(decision, dict):
        return _fallback(model, "error")

    raw_choice, raw_confidence = _extract(decision)
    choice = str(raw_choice).strip()
    if choice not in pool:
        return _fallback(model, "invalid-choice")

    try:
        confidence = float(raw_confidence)
    except (TypeError, ValueError):
        return _fallback(model, "error")
    # Reject NaN and out-of-range values instead of trusting a malformed answer.
    if confidence != confidence or confidence < 0.0 or confidence > 1.0:
        return _fallback(model, "error")
    if confidence < _min_confidence():
        return _fallback(model, "low-confidence", confidence)

    return {
        "model": choice,
        "agreement": choice == model,
        "reason": "jev",
        "confidence": confidence,
    }
