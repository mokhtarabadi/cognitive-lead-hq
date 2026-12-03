# Sibling Docs: mcp-brain-bridge/README.md | Decisions: mcp-brain-bridge/DECISIONS.md
"""Default-off JEV shadow routing adapter (offline, advisory only).

This module is a shadow-evaluation helper. It never performs network calls,
never reads secrets, never imports the live resolver, and never changes the
model a turn actually uses. The pure tier-to-model resolver in ``server.py``
remains the single authority for live routing.

Design contract (Manager-approved plan, task 447):

- Disabled by default. ``BRAIN_JEV_SHADOW_ENABLED`` unset or blank means off,
  matching the project-wide blank-means-unset convention.
- When disabled, ``resolve_with_jev_shadow`` returns the deterministic model
  unchanged with ``agreement=True`` and ``reason="disabled"``.
- A blank deterministic model is returned as an empty string and never raises,
  so callers cannot crash on an empty resolver result.
- Stdlib only. No network client or secret env name appears here by contract,
  enforced by ``tests/test_jev_adapter.py``.

A live OpenRouter-backed adapter is intentionally out of scope. Any future
live wiring needs its own task, its own provider proof, and a Manager
restart, and must keep this pure fallback intact.
"""

from __future__ import annotations

import os
from typing import Optional

#: Env flag that turns shadow evaluation on. Unset or blank means off.
_SHADOW_FLAG = "BRAIN_JEV_SHADOW_ENABLED"

#: Falsy tokens for the shadow flag; anything else truthy enables it.
_FALSY = frozenset({"", "0", "false", "no", "off"})


def jev_shadow_enabled() -> bool:
    """Return True only when ``BRAIN_JEV_SHADOW_ENABLED`` is truthy.

    Blank or unset follows the project blank-means-unset convention and
    returns False, so the shadow path stays inert without an explicit opt-in.
    """
    raw = os.environ.get(_SHADOW_FLAG)
    if raw is None:
        return False
    return raw.strip().lower() not in _FALSY


def resolve_with_jev_shadow(
    deterministic_model: Optional[str],
    stage: Optional[str],
    risk_tier: Optional[str],
) -> dict:
    """Return shadow routing metadata without ever changing live routing.

    Args:
        deterministic_model: The model the pure resolver already selected.
        stage: The turn stage, carried for shadow comparison only.
        risk_tier: The effective risk tier, carried for shadow comparison only.

    Returns:
        A dict with keys:
            - ``model``: the deterministic model, always returned unchanged.
            - ``shadow_model``: always ``None`` in this offline adapter.
            - ``agreement``: ``True`` unless a future shadow model differs.
            - ``reason``: ``"disabled"`` or ``"no-deterministic-model"``.

    The deterministic model is never mutated, so live routing is unaffected
    whether the shadow flag is on or off.
    """
    model = (deterministic_model or "").strip()
    # ``stage`` and ``risk_tier`` are parity carriers only: the offline adapter
    # never routes on them, but the signature matches the live resolver inputs
    # so a future live adapter can compare like-for-like without a rewrite.
    if not jev_shadow_enabled():
        return {
            "model": model,
            "shadow_model": None,
            "agreement": True,
            "reason": "disabled",
        }
    if not model:
        return {
            "model": model,
            "shadow_model": None,
            "agreement": True,
            "reason": "no-deterministic-model",
        }
    # Offline adapter: no shadow model is computed, so the deterministic
    # model stands and agreement is trivially true.
    return {
        "model": model,
        "shadow_model": None,
        "agreement": True,
        "reason": "shadow-noop",
    }
