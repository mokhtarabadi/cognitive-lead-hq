"""Tests for the opt-in live JEV routing adapter.

The adapter is transport-injected so tests never touch the network. These
tests pin the safety contract: default-off, deterministic fallback on any
failure, and no secret or prompt content in the request payload.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_LIVE_PATH = Path(__file__).resolve().parents[1] / "mcp-brain-bridge" / "jev_live.py"


class _FakeTransport:
    """Records the payload it receives and returns a canned decision."""

    def __init__(self, response):
        self.response = response
        self.payload = None

    def __call__(self, payload):
        self.payload = payload
        return self.response


def _load_live():
    spec = importlib.util.spec_from_file_location("jev_live_under_test", _LIVE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_live_disabled_by_default(monkeypatch):
    monkeypatch.delenv("BRAIN_JEV_LIVE_ENABLED", raising=False)
    live = _load_live()
    assert live.jev_live_enabled() is False


def test_live_blank_flag_is_disabled(monkeypatch):
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "   ")
    live = _load_live()
    assert live.jev_live_enabled() is False


def test_live_enabled_with_truthy_flag(monkeypatch):
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "yes")
    live = _load_live()
    assert live.jev_live_enabled() is True


def test_disabled_never_calls_transport(monkeypatch):
    monkeypatch.delenv("BRAIN_JEV_LIVE_ENABLED", raising=False)
    live = _load_live()
    transport = _FakeTransport({"choice": "low-m", "confidence": 0.9})
    result = live.resolve_with_jev_live(
        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
    )
    assert transport.payload is None
    assert result["model"] == "high-m"
    assert result["reason"] == "disabled"


def test_enabled_success_uses_jev_choice(monkeypatch):
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    transport = _FakeTransport({"choice": "low-m", "confidence": 0.95})
    result = live.resolve_with_jev_live(
        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
    )
    assert result["model"] == "low-m"
    assert result["agreement"] is False
    assert result["reason"] == "jev"
    assert transport.payload["questions"]["route"]["type"] == "choice"


def test_payload_carries_no_prompt_or_secret(monkeypatch):
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    transport = _FakeTransport({"choice": "low-m", "confidence": 0.9})
    live.resolve_with_jev_live(
        "high-m", ["low-m", "high-m"], "qa", "T0", transport=transport
    )
    blob = str(transport.payload)
    assert "OPENROUTER" not in blob
    assert "API_KEY" not in blob
    assert "prompt" not in blob
    assert "diff" not in blob


def test_low_confidence_falls_back(monkeypatch):
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    transport = _FakeTransport({"choice": "low-m", "confidence": 0.2})
    result = live.resolve_with_jev_live(
        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
    )
    assert result["model"] == "high-m"
    assert result["reason"] == "low-confidence"


def test_transport_error_falls_back(monkeypatch):
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()

    def boom(_payload):
        raise RuntimeError("provider down")

    result = live.resolve_with_jev_live(
        "high-m", ["low-m", "high-m"], "plan", "T2", transport=boom
    )
    assert result["model"] == "high-m"
    assert result["reason"] == "error"


def test_unknown_choice_falls_back(monkeypatch):
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    transport = _FakeTransport({"choice": "not-a-model", "confidence": 0.99})
    result = live.resolve_with_jev_live(
        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
    )
    assert result["model"] == "high-m"
    assert result["reason"] == "invalid-choice"


def test_blank_deterministic_model_is_safe(monkeypatch):
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    transport = _FakeTransport({"choice": "low-m", "confidence": 0.9})
    result = live.resolve_with_jev_live(
        "  ", ["low-m"], None, None, transport=transport
    )
    assert result["model"] == "low-m"
    assert result["reason"] == "jev"


def test_source_has_no_secret_or_network_client():
    source = _LIVE_PATH.read_text(encoding="utf-8")
    for banned in ("OPENROUTER_API_KEY", "BRAIN_API_KEY", "litellm", "requests"):
        assert banned not in source


def test_source_does_not_touch_live_resolver():
    source = _LIVE_PATH.read_text(encoding="utf-8")
    assert "resolve_routed_model" not in source


def test_criteria_is_an_object_keyed_by_option(monkeypatch):
    """The Decisions API rejects a list criteria with HTTP 400."""
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    transport = _FakeTransport({"choice": "low-m", "confidence": 0.9})
    live.resolve_with_jev_live(
        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
    )
    criteria = transport.payload["questions"]["route"]["criteria"]
    assert isinstance(criteria, dict)
    assert set(criteria) == {"low-m", "high-m"}


def test_nested_answers_envelope_is_parsed(monkeypatch):
    """The live API nests the answer under answers.route."""
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    transport = _FakeTransport(
        {
            "answers": {
                "route": {
                    "type": "choice",
                    "choice": "low-m",
                    "confidence": 0.88,
                    "probabilities": {"low-m": 0.88, "high-m": 0.12},
                }
            },
            "model": "typesafe/jev-1.14-20261014",
            "usage": {"cost": 0.00002},
        }
    )
    result = live.resolve_with_jev_live(
        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
    )
    assert result["model"] == "low-m"
    assert result["reason"] == "jev"
    assert result["confidence"] == 0.88


def test_distinct_descriptions_reach_the_criteria(monkeypatch):
    """Identical criteria text yields zero confidence, so roles must differ."""
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    transport = _FakeTransport({"choice": "low-m", "confidence": 0.7})
    live.resolve_with_jev_live(
        "high-m",
        ["low-m", "high-m"],
        "plan",
        "T2",
        transport=transport,
        descriptions={
            "low-m": "Lower-cost, faster model for routine turns.",
            "high-m": "Stronger, higher-capability model for hard turns.",
        },
    )
    criteria = transport.payload["questions"]["route"]["criteria"]
    assert criteria["low-m"] != criteria["high-m"]


def test_non_dict_decision_falls_back(monkeypatch):
    """A non-mapping decision is treated as a provider error."""
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    result = live.resolve_with_jev_live(
        "high-m", ["low-m", "high-m"], "plan", "T2", transport=lambda _p: "oops"
    )
    assert result["model"] == "high-m"
    assert result["reason"] == "error"


def test_empty_candidate_pool_falls_back(monkeypatch):
    """No candidates means no live call and the deterministic model stands."""
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    transport = _FakeTransport({"choice": "low-m", "confidence": 0.9})
    result = live.resolve_with_jev_live("high-m", [], "plan", "T2", transport=transport)
    assert transport.payload is None
    assert result["model"] == "high-m"
    assert result["reason"] == "no-candidates"


def test_nan_confidence_falls_back(monkeypatch):
    """NaN confidence is rejected rather than compared."""
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    transport = _FakeTransport({"choice": "low-m", "confidence": float("nan")})
    result = live.resolve_with_jev_live(
        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
    )
    assert result["model"] == "high-m"
    assert result["reason"] == "error"


def test_out_of_range_confidence_falls_back(monkeypatch):
    """Confidence above 1 is malformed and falls back."""
    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    live = _load_live()
    transport = _FakeTransport({"choice": "low-m", "confidence": 1.5})
    result = live.resolve_with_jev_live(
        "high-m", ["low-m", "high-m"], "plan", "T2", transport=transport
    )
    assert result["model"] == "high-m"
    assert result["reason"] == "error"


def test_timeout_defaults_and_is_bounded(monkeypatch):
    """Routing timeout is short, independent, and never raises."""
    monkeypatch.delenv("BRAIN_JEV_TIMEOUT", raising=False)
    live = _load_live()
    assert live.jev_timeout() == 20.0
    monkeypatch.setenv("BRAIN_JEV_TIMEOUT", " 5 ")
    assert live.jev_timeout() == 5.0
    for bad in ("abc", "0", "-3"):
        monkeypatch.setenv("BRAIN_JEV_TIMEOUT", bad)
        assert live.jev_timeout() == 20.0


def _raise_bad_config():
    """Stand-in transport builder that fails like a malformed config."""
    raise RuntimeError("bad config")


def test_apply_path_survives_transport_build_failure(monkeypatch):
    """A malformed JEV config must never break the turn."""
    sys.path.insert(0, str(_LIVE_PATH.parent))
    import server as bridge

    monkeypatch.setenv("BRAIN_JEV_LIVE_ENABLED", "1")
    monkeypatch.setattr(bridge, "_jev_transport", _raise_bad_config)
    assert bridge._apply_live_jev_routing("high-m", ["low-m"], "plan", "T2") == "high-m"


def test_apply_path_disabled_returns_model(monkeypatch):
    """Default-off leaves the deterministic model untouched."""
    sys.path.insert(0, str(_LIVE_PATH.parent))
    import server as bridge

    monkeypatch.delenv("BRAIN_JEV_LIVE_ENABLED", raising=False)
    assert bridge._apply_live_jev_routing("high-m", ["low-m"], "plan", "T2") == "high-m"
