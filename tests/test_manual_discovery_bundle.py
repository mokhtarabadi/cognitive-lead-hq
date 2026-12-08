# Sibling Docs: mcp-context-server/README.md | Decisions: mcp-context-server/DECISIONS.md
"""Unit tests for single-file discovery bundling in mcp-context-server."""

import importlib.util
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "mcp-context-server"))

# Load by unique module name: other suites put a different `server.py` on
# sys.path, so a plain `import server` resolves to the wrong module in a
# full-suite run. Matches the import convention used by the other MCP tests.
_SERVER_PATH = REPO / "mcp-context-server" / "server.py"
_SPEC = importlib.util.spec_from_file_location(
    "manual_discovery_context_server", _SERVER_PATH
)
ctx_server = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(ctx_server)


def test_read_source_files_compiles_single_bundle_report(tmp_path):
    """notes, tree, graph, signatures, and source slices land in ONE file."""
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    mod = src_dir / "greeter.py"
    mod.write_text(
        "def hello(name: str) -> str:\n    return f'hi {name}'\n",
        encoding="utf-8",
    )

    result = ctx_server.read_source_files(
        paths=["src/greeter.py#L1-2"],
        tree_path=".",
        tree_depth=3,
        graph_questions=["hello"],
        signature_paths=["src"],
        notes="Next ID: 454\nScope: greeter module.",
        output_name="manual-discovery-bundle.md",
        project_root=str(tmp_path),
    )

    assert "Context report written to" in result
    report_path = tmp_path / "context-reports" / "manual-discovery-bundle.md"
    assert report_path.is_file()

    # Must NOT create extra tree_report_ or signatures_report_ files.
    created = sorted(p.name for p in (tmp_path / "context-reports").iterdir())
    assert created == ["manual-discovery-bundle.md"]

    body = report_path.read_text(encoding="utf-8")
    assert "## Discovery Notes" in body
    assert "Next ID: 454" in body
    assert "## Directory Tree" in body
    assert "greeter.py" in body
    assert "## Knowledge Graph Analysis" in body
    assert "### Graph Query: hello" in body
    assert "## Structural Signatures" in body
    assert "def hello" in body
    assert "## Source Files" in body
    assert "### `src/greeter.py#L1-2`" in body


def test_read_source_files_rejects_output_name_traversal(tmp_path):
    """output_name cannot escape context-reports/."""
    f = tmp_path / "a.py"
    f.write_text("x = 1\n", encoding="utf-8")

    for bad_name in (
        "../escape.md",
        "sub/file.md",
        "bad\\name.md",
        "space name.md",
        ".",
        ".md",
        "-leading.md",
    ):
        res = ctx_server.read_source_files(
            paths=["a.py"],
            output_name=bad_name,
            project_root=str(tmp_path),
        )
        assert res.startswith("Error:")


def test_read_source_files_blocks_tree_and_signature_traversal(tmp_path):
    """tree_path and signature_paths outside project_root are skipped safely."""
    outside = tmp_path.parent / "outside_dir"
    outside.mkdir(exist_ok=True)
    secret = outside / "secret.py"
    secret.write_text("def hidden(): pass\n", encoding="utf-8")

    (tmp_path / "ok.py").write_text("x = 1\n", encoding="utf-8")

    res = ctx_server.read_source_files(
        paths=["ok.py"],
        tree_path="../outside_dir",
        signature_paths=["../outside_dir/secret.py"],
        output_name="traversal-check.md",
        project_root=str(tmp_path),
    )
    assert "Context report written to" in res
    body = (tmp_path / "context-reports" / "traversal-check.md").read_text(
        encoding="utf-8"
    )
    assert "Path traversal detected" in body
    assert "def hidden" not in body


def test_read_source_files_works_without_paths_when_notes_or_tree_given(tmp_path):
    """Optional sections alone still compile a valid single report."""
    (tmp_path / "README.md").write_text("# Demo\n", encoding="utf-8")
    res = ctx_server.read_source_files(
        tree_path=".",
        notes="Tree-only check",
        output_name="tree-only.md",
        project_root=str(tmp_path),
    )
    assert "Context report written to" in res
    report = tmp_path / "context-reports" / "tree-only.md"
    assert report.is_file()
    text = report.read_text(encoding="utf-8")
    assert "## Discovery Notes" in text
    assert "## Directory Tree" in text
    assert "## Source Files" not in text
