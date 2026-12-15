# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""Load workbench modules under ``brain_workbench.*``.

The directory name contains a hyphen, so it is not a regular import package.
Registering a synthetic package keeps names such as ``server`` and ``parser``
available for the brain bridge and the rest of the test suite.
"""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PKG = "brain_workbench"


def ensure_packages() -> None:
    """Register the synthetic package and its runners subpackage."""
    if PKG not in sys.modules:
        package = types.ModuleType(PKG)
        package.__path__ = [str(ROOT)]  # type: ignore[attr-defined]
        package.__package__ = PKG
        sys.modules[PKG] = package
    runners = f"{PKG}.runners"
    if runners not in sys.modules:
        package = types.ModuleType(runners)
        package.__path__ = [str(ROOT / "runners")]  # type: ignore[attr-defined]
        package.__package__ = runners
        sys.modules[runners] = package


def load(name: str):
    """Return ``brain_workbench.<name>`` loaded from this directory."""
    ensure_packages()
    full = f"{PKG}.{name}"
    existing = sys.modules.get(full)
    if existing is not None and getattr(existing, "__file__", None):
        return existing
    path = ROOT.joinpath(*name.split(".")).with_suffix(".py")
    spec = importlib.util.spec_from_file_location(full, path)
    if spec is None or spec.loader is None:
        raise ImportError(full)
    module = importlib.util.module_from_spec(spec)
    module.__package__ = full.rpartition(".")[0]
    sys.modules[full] = module
    spec.loader.exec_module(module)
    return module
