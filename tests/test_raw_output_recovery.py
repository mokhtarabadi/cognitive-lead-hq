# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Raw-output preservation and deterministic Hands recovery tests."""

import json
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BRIDGE_DIR = ROOT / "mcp-brain-bridge"
sys.path.insert(0, str(BRIDGE_DIR))
import server as bridge

HELPER = BRIDGE_DIR / "parse_brain_output.py"


def _persist_raw(tmp_path, raw, xml_blocks=None, diagnostics=None):
    """Persist one raw reply through the surviving artifact helper."""
    (tmp_path / "tasks").mkdir(parents=True, exist_ok=True)
    blocks = list(xml_blocks or [])
    address = bridge.persist_brain_turn_output(
        project_root=tmp_path,
        session_key="raw-session",
        task_id="424",
        response_id="raw-resp",
        xml_blocks=blocks,
        full_output=raw,
        truncated=False,
        clock=time.gmtime,
        block_count=len(blocks),
        raw_bytes=len(raw.encode("utf-8")),
        diagnostics=diagnostics
        or {
            "code": None,
            "withheld_chars": 0,
            "raw_bytes": len(raw.encode("utf-8")),
            "raw_persisted": True,
        },
    )
    return {
        "output_address": address,
        "block_count": len(blocks),
        "xml_blocks": blocks,
        "output": raw,
        "diagnostics": diagnostics
        or {
            "code": None,
            "raw_persisted": True,
        },
    }


def _artifact(tmp_path, result):
    return json.loads((tmp_path / result["output_address"]).read_text(encoding="utf-8"))


def _helper(path):
    proc = subprocess.run(
        [sys.executable, str(HELPER), str(path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    return proc, json.loads(proc.stdout)


def _truncated_raw():
    return "````xml\n<hands_implementation_task>\n" + ("x" * 3000)


def test_strict_reject_preserves_raw_bytes(tmp_path):
    """A strict reject must never destroy the provider's complete raw text."""
    raw = _truncated_raw()
    with pytest.raises(ValueError):
        bridge.extract_xml_blocks(raw)
    result = _persist_raw(
        tmp_path,
        raw,
        diagnostics={
            "code": bridge.STRICT_XML_FENCE_FALLBACK_CODE,
            "withheld_chars": len(raw),
            "raw_bytes": len(raw.encode("utf-8")),
            "raw_persisted": True,
        },
    )
    artifact = _artifact(tmp_path, result)
    assert artifact["full_output"] == raw
    assert artifact["diagnostics"]["code"] == bridge.STRICT_XML_FENCE_FALLBACK_CODE


def test_semantic_reject_preserves_raw(tmp_path):
    """A contract-incomplete block remains visible in the raw artifact."""
    raw = (
        "<hands_implementation_task><validation_phase>x</validation_phase>"
        "</hands_implementation_task>"
    )
    blocks = bridge.extract_xml_blocks(raw)
    assert blocks
    assert bridge.validate_hands_xml_blocks(blocks)
    result = _persist_raw(tmp_path, raw, xml_blocks=blocks)
    artifact = _artifact(tmp_path, result)
    assert artifact["full_output"] == raw


def test_block_count_is_truthful(tmp_path):
    """Block count is a number of blocks, never the JSON byte length."""
    raw = "<hotfix>a</hotfix>\n<hotfix>b</hotfix>"
    blocks = bridge.extract_xml_blocks(raw)
    result = _persist_raw(tmp_path, raw, xml_blocks=blocks)
    artifact = _artifact(tmp_path, result)
    assert result["block_count"] == 2
    assert artifact["block_count"] == 2
    assert artifact["byte_counts"]["xml_blocks"] != 2


def test_diagnostics_fields_present(tmp_path):
    """Reject artifacts expose code, raw size, and persistence truth."""
    raw = _truncated_raw()
    result = _persist_raw(
        tmp_path,
        raw,
        diagnostics={
            "code": bridge.STRICT_XML_FENCE_FALLBACK_CODE,
            "withheld_chars": len(raw),
            "raw_bytes": len(raw.encode("utf-8")),
            "raw_persisted": True,
        },
    )
    artifact = _artifact(tmp_path, result)
    assert artifact["diagnostics"]["code"] == bridge.STRICT_XML_FENCE_FALLBACK_CODE
    assert artifact["raw_bytes"] == len(raw.encode("utf-8"))
    assert isinstance(result["diagnostics"], dict)
    assert result["diagnostics"]["raw_persisted"] is True


def test_oversized_persisted_output_is_shaped(tmp_path, monkeypatch):
    """Oversized inline output becomes a pointer to the persisted artifact."""
    raw = "y" * 40
    monkeypatch.setenv("BRAIN_OUTPUT_INLINE_MAX", "10")
    result = _persist_raw(tmp_path, raw)
    bridge._shape_oversized_result(result)
    assert result["output"].startswith("[brain-output]")
    assert result["output_address"]
    artifact = _artifact(tmp_path, result)
    assert artifact["full_output"] == raw


def test_old_artifact_without_new_keys_reads(tmp_path):
    """Legacy artifacts remain readable by the deterministic helper."""
    path = tmp_path / "legacy.json"
    path.write_text(
        json.dumps(
            {
                "xml_blocks": ["<hotfix>legacy</hotfix>"],
                "full_output": "<hotfix>legacy</hotfix>",
            }
        ),
        encoding="utf-8",
    )
    proc, report = _helper(path)
    assert proc.returncode == 0
    assert report["block_count"] == 1
    assert report["executable"] is True


@pytest.mark.parametrize(
    "raw",
    [
        "````xml\n<hands_implementation_task><validation_phase>a</validation_phase>"
        "<context_phase>b</context_phase><execution_phase>```python\nprint(1)\n```"
        "</execution_phase><bash_phase>c</bash_phase><documentation_phase>d</documentation_phase>"
        "<summary_phase>e</summary_phase></hands_implementation_task>\n````",
        "```xml\n<hands_implementation_task><validation_phase>a</validation_phase>"
        "<context_phase>b</context_phase><execution_phase>```python\nprint(1)\n```"
        "</execution_phase><bash_phase>c</bash_phase><documentation_phase>d</documentation_phase>"
        "<summary_phase>e</summary_phase></hands_implementation_task>\n```",
    ],
)
def test_nested_fence_corpus_no_divergence(tmp_path, raw):
    """The helper and bridge must agree on every supported fence shape."""
    path = tmp_path / "fenced.json"
    path.write_text(
        json.dumps({"full_output": raw, "xml_blocks": []}), encoding="utf-8"
    )
    proc, report = _helper(path)
    assert proc.returncode == 0
    assert report["blocks"] == bridge.extract_xml_blocks(raw)


def test_truncated_block_not_executable_by_helper(tmp_path):
    """A genuinely partial block is visible but never executable."""
    path = tmp_path / "partial.json"
    path.write_text(json.dumps({"full_output": _truncated_raw()}), encoding="utf-8")
    proc, report = _helper(path)
    assert proc.returncode == 0
    assert report["executable"] is False
    assert report["validation_problems"]
