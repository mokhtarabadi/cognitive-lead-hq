"""Behavioral hybrid tests: fail if hybrid/ comment/ caps revert."""

from pathlib import Path
import importlib.util
import sys


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def test_comment_extractor_gated_by_extension(tmp_path: Path):
    import unittest.mock as _mock

    sys.path.insert(0, "mcp-context-server")
    if "pathspec" not in sys.modules:
        sys.modules["pathspec"] = _mock.MagicMock()
        sys.modules["pathspec"].PathSpec = _mock.MagicMock()
    _spec = importlib.util.spec_from_file_location(
        "graph", Path("mcp-context-server/graph.py")
    )
    GraphMod = importlib.util.module_from_spec(_spec)  # type: ignore[arg-type]
    assert _spec and _spec.loader
    _spec.loader.exec_module(GraphMod)  # type: ignore[union-attr]
    py_path = tmp_path / "a.py"
    py_path.write_text("# hello comment\nx = 1\n", encoding="utf-8")
    syms = GraphMod._extract_graph_symbols(py_path)
    assert any(t[0].strip() == "hello comment" and t[1] == "comment" for t in syms)
    b = tmp_path / "b.md"
    b.write_text("# Heading not comment\n", encoding="utf-8")
    syms2 = GraphMod._extract_graph_symbols(b)
    assert not any(
        len(t) > 2 and "Heading" in t[0] and t[1] == "comment" for t in syms2
    )


def test_vector_max_chunks_cap_exists():
    """Vector must cap at 2000 chunks with stderr log."""
    vtext = _read(Path("mcp-context-server/vector.py"))
    assert "_MAX_CHUNKS_TOTAL = 2000" in vtext
    assert "vector sidecar capped" in vtext
    assert "Sibling docs:" in vtext


def test_server_hybrid_uses_cached_model_and_30_cap():
    """Hybrid must cache model, rank top 30 (not 200), and avoid zero-hit arbitrary node sampling (ADR-017)."""
    stext = _read(Path("mcp-context-server/server.py"))
    assert "_VEC_MODEL = None" in stext
    assert "_get_vec_model" in stext
    assert "cand_nodes = [n for _, n in scored[:30]]" in stext
    assert "scored[:200]" not in stext
    assert 'data.get("nodes", [])[:30]' not in stext


def test_server_hybrid_import_and_logging():
    """Must try absolute then relative import and log on failure, not silent pass."""
    stext = _read(Path("mcp-context-server/server.py"))
    assert "from vector import rrf_fuse" in stext
    assert "from .vector import rrf_fuse" in stext
    assert "hybrid vector re-rank unavailable" in stext
    assert "file=sys.stderr" in stext


def test_vector_rrf_fuse_is_behavioral():
    """RRF fuse must actually reorder by rank, not tautology."""
    spec = importlib.util.spec_from_file_location(
        "vector_hybrid", Path("mcp-context-server/vector.py")
    )
    m = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    assert spec and spec.loader
    spec.loader.exec_module(m)  # type: ignore[union-attr]
    lex = [("a", 1.0), ("b", 0.9)]
    vec = [("b", 0.95), ("c", 0.8)]
    fused = m.rrf_fuse(lex, vec, k=60)
    assert fused[0] == "b"
    assert "c" in fused


def _load_context_modules():
    """Import mcp-context-server graph and server modules for behavioral tests."""
    srv_dir = str(Path("mcp-context-server").resolve())
    if srv_dir not in sys.path:
        sys.path.insert(0, srv_dir)
    import graph as G  # type: ignore[import-not-found]
    import server as S  # type: ignore[import-not-found]

    return G, S


def test_query_graph_code_symbols_outrank_comment_nodes(tmp_path: Path):
    """Real code symbols must seed ahead of verbose comments/docstrings on matching tokens."""
    G, S = _load_context_modules()
    (tmp_path / "engine.py").write_text(
        "# build_graph query_graph ast tree-sitter signatures explain_node god_nodes\n"
        "# build_graph query_graph ast tree-sitter signatures explain_node god_nodes\n"
        "# build_graph query_graph ast tree-sitter signatures explain_node god_nodes\n"
        "def build_graph():\n    pass\n\n"
        "def query_graph():\n    pass\n\n"
        "def explain_node():\n    pass\n\n"
        "def god_nodes():\n    pass\n",
        encoding="utf-8",
    )
    data = G._build_graph_data(tmp_path, tmp_path)
    env = {"nodes": data["nodes"], "links": data["links"], "graph": data["meta"]}
    out = S._render_query_graph_result(
        env,
        tmp_path,
        "in-memory",
        "build_graph query_graph ast tree-sitter signatures",
    )
    seeds_line = next(line for line in out.splitlines() if line.startswith("Seeds: "))
    assert "build_graph" in seeds_line or "query_graph" in seeds_line, seeds_line
    assert "ast tree-sitter signatures explain_node" not in seeds_line, seeds_line
    assert "- build_graph [code]" in out
    assert "- query_graph [code]" in out


def test_query_graph_comment_fallback_when_no_code_symbol_matches(tmp_path: Path):
    """ADR-014 fallback: comment-only queries still return matching comment nodes."""
    G, S = _load_context_modules()
    (tmp_path / "notes.py").write_text(
        "# xylophone quorum fallback marker\n"
        "def unrelated_helper():\n    pass\n",
        encoding="utf-8",
    )
    data = G._build_graph_data(tmp_path, tmp_path)
    env = {"nodes": data["nodes"], "links": data["links"], "graph": data["meta"]}
    out = S._render_query_graph_result(
        env,
        tmp_path,
        "in-memory",
        "xylophone quorum fallback",
    )
    assert "xylophone quorum fallback marker" in out


def test_query_graph_legacy_schema3_comment_without_kind_field(tmp_path: Path):
    """Legacy schema-3 comment nodes lacking 'kind' (only INFERRED contains) rank below real symbols."""
    _G, S = _load_context_modules()
    env = {
        "graph": {"schema_version": 3},
        "nodes": [
            {
                "id": "file:mod.py",
                "label": "mod.py",
                "file_type": "code",
                "source_file": "mod.py",
            },
            {
                "id": "sym:mod.py#--- widget alpha beta gamma delta ---",
                "label": "--- widget alpha beta gamma delta ---",
                "file_type": "code",
                "source_file": "mod.py",
                "source_location": "L1",
            },
            {
                "id": "sym:mod.py#widget_alpha",
                "label": "widget_alpha",
                "file_type": "code",
                "source_file": "mod.py",
                "source_location": "L5",
            },
        ],
        "links": [
            {
                "source": "file:mod.py",
                "target": "sym:mod.py#--- widget alpha beta gamma delta ---",
                "relation": "contains",
                "confidence": "INFERRED",
                "source_file": "mod.py",
            },
            {
                "source": "file:mod.py",
                "target": "sym:mod.py#widget_alpha",
                "relation": "contains",
                "confidence": "EXTRACTED",
                "source_file": "mod.py",
            },
        ],
    }
    out = S._render_query_graph_result(
        env,
        tmp_path,
        "legacy.json",
        "widget alpha beta gamma",
    )
    seeds_line = next(line for line in out.splitlines() if line.startswith("Seeds: "))
    assert seeds_line.startswith("Seeds: widget_alpha"), seeds_line


def test_query_graph_exact_comment_id_outranks_filename_overlap(tmp_path: Path):
    """Exact printed comment IDs must win over 1-token filename overlap on file:<path>."""
    G, S = _load_context_modules()
    (tmp_path / "notes.py").write_text(
        "# xylophone quorum fallback marker\n"
        "def unrelated_helper():\n    pass\n",
        encoding="utf-8",
    )
    data = G._build_graph_data(tmp_path, tmp_path)
    env = {"nodes": data["nodes"], "links": data["links"], "graph": data["meta"]}
    cid = next(n["id"] for n in data["nodes"] if n.get("kind") == "comment")
    out = S._render_query_graph_result(env, tmp_path, "in-memory", cid)
    seeds_line = next(line for line in out.splitlines() if line.startswith("Seeds: "))
    assert seeds_line.startswith("Seeds: xylophone quorum fallback marker"), seeds_line


def test_query_graph_lexical_fallback_when_fastembed_unavailable(
    tmp_path: Path, monkeypatch
):
    """When fastembed raises, lexical-only ranking still keeps real symbols ahead of comments."""
    G, S = _load_context_modules()
    (tmp_path / "engine.py").write_text(
        "# build_graph query_graph ast tree-sitter signatures explain_node god_nodes\n"
        "# build_graph query_graph ast tree-sitter signatures explain_node god_nodes\n"
        "def build_graph():\n    pass\n\n"
        "def query_graph():\n    pass\n\n"
        "def explain_node():\n    pass\n\n"
        "def god_nodes():\n    pass\n",
        encoding="utf-8",
    )
    data = G._build_graph_data(tmp_path, tmp_path)
    env = {"nodes": data["nodes"], "links": data["links"], "graph": data["meta"]}

    def _boom():
        raise RuntimeError("fastembed disabled")

    monkeypatch.setattr(S, "_get_vec_model", _boom)
    out = S._render_query_graph_result(
        env,
        tmp_path,
        "in-memory",
        "build_graph query_graph ast tree-sitter signatures",
    )
    seeds_line = next(line for line in out.splitlines() if line.startswith("Seeds: "))
    assert "build_graph" in seeds_line or "query_graph" in seeds_line, seeds_line
    assert "ast tree-sitter signatures explain_node" not in seeds_line, seeds_line


def test_query_graph_zero_hit_returns_vocab_hints_after_partition(tmp_path: Path):
    """Zero-hit queries after comment/primary partitioning still emit the no-match contract."""
    G, S = _load_context_modules()
    (tmp_path / "engine.py").write_text(
        "def build_graph():\n    pass\n",
        encoding="utf-8",
    )
    data = G._build_graph_data(tmp_path, tmp_path)
    env = {"nodes": data["nodes"], "links": data["links"], "graph": data["meta"]}
    out = S._render_query_graph_result(env, tmp_path, "in-memory", "zzzzunmatchedtoken")
    assert out.startswith("No nodes matched 'zzzzunmatchedtoken'"), out
    assert "Try build_graph on a wider target." in out
