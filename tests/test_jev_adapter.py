"""Tests for the default-off JEV shadow adapter.

The adapter is offline and advisory only. These tests pin the safety contract:
disabled by default, deterministic fallback, no live routing authority.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_ADAPTER_PATH = (
    Path(__file__).resolve().parents[1] / "mcp-brain-bridge" / "jev_adapter.py"
)


def _load_adapter():
    """Load the adapter module without importing the MCP server package."""
    spec = importlib.util.spec_from_file_location(
        "jev_adapter_under_test", _ADAPTER_PATH
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_jev_shadow_disabled_by_default(monkeypatch):
    """Unset flag must leave shadow routing disabled."""
    monkeypatch.delenv("BRAIN_JEV_SHADOW_ENABLED", raising=False)
    adapter = _load_adapter()
    assert adapter.jev_shadow_enabled() is False


def test_jev_shadow_blank_flag_is_disabled(monkeypatch):
    """Blank flag follows the project blank-means-unset convention and stays off."""
    monkeypatch.setenv("BRAIN_JEV_SHADOW_ENABLED", "   ")
    adapter = _load_adapter()
    assert adapter.jev_shadow_enabled() is False


def test_jev_shadow_enabled_with_truthy_flag(monkeypatch):
    """Truthy flag enables shadow evaluation only."""
    monkeypatch.setenv("BRAIN_JEV_SHADOW_ENABLED", " true ")
    adapter = _load_adapter()
    assert adapter.jev_shadow_enabled() is True


def test_shadow_disabled_returns_deterministic_model_and_agreement(monkeypatch):
    """Disabled shadow never changes the deterministic model and reports agreement."""
    monkeypatch.delenv("BRAIN_JEV_SHADOW_ENABLED", raising=False)
    adapter = _load_adapter()
    result = adapter.resolve_with_jev_shadow("high-m", "plan", "T2")
    assert result == {
        "model": "high-m",
        "shadow_model": None,
        "agreement": True,
        "reason": "disabled",
    }


def test_shadow_blank_deterministic_model_is_safe(monkeypatch):
    """Blank deterministic model returns empty string and never crashes."""
    monkeypatch.setenv("BRAIN_JEV_SHADOW_ENABLED", "1")
    adapter = _load_adapter()
    result = adapter.resolve_with_jev_shadow("  ", None, None)
    assert result["model"] == ""
    assert result["shadow_model"] is None
    assert result["agreement"] is True
    assert result["reason"] == "no-deterministic-model"


def test_shadow_enabled_valid_model_is_noop(monkeypatch):
    """Enabled shadow with a valid model keeps the model and reports noop."""
    monkeypatch.setenv("BRAIN_JEV_SHADOW_ENABLED", "yes")
    adapter = _load_adapter()
    result = adapter.resolve_with_jev_shadow("high-m", "plan", "T2")
    assert result == {
        "model": "high-m",
        "shadow_model": None,
        "agreement": True,
        "reason": "shadow-noop",
    }


def test_shadow_falsy_variants_are_disabled(monkeypatch):
    """Each falsy token leaves shadow disabled."""
    adapter = _load_adapter()
    for value in ("0", "false", "no", "off", "  "):
        monkeypatch.setenv("BRAIN_JEV_SHADOW_ENABLED", value)
        assert adapter.jev_shadow_enabled() is False


def test_shadow_has_no_network_or_secret_surface():
    """Adapter source must not reference network clients or secret env names."""
    source = _ADAPTER_PATH.read_text(encoding="utf-8")
    for banned in ("litellm", "httpx", "OPENROUTER", "BRAIN_API_KEY", "requests"):
        assert banned not in source


def test_shadow_does_not_touch_live_resolver():
    """Adapter must not import or call the live routed-model resolver."""
    source = _ADAPTER_PATH.read_text(encoding="utf-8")
    assert "resolve_routed_model" not in source
    assert "brain_turn" not in source
