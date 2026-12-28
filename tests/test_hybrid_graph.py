"""Behavioral hybrid tests: fail if hybrid/ comment/ caps revert."""

from pathlib import Path
import importlib.util
import sys

import pytest

# Absolute anchors keep this suite independent of the process working directory.
REPO_ROOT = Path(__file__).resolve().parent.parent
CONTEXT_SERVER_DIR = REPO_ROOT / "mcp-context-server"
_CONTEXT_MODULES_CACHE: tuple[object, object] | None = None


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def test_comment_extractor_gated_by_extension(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch | None = None
):
    """Comment symbols stay extension-gated and never leak a MagicMock pathspec.

    Args:
        tmp_path: Scratch directory for the sample ``.py`` and ``.md`` files.
        monkeypatch: Pytest patcher. When omitted, a temporary pathspec stub is
            restored with try/finally so a direct caller cannot leak the mock.
    """
    import unittest.mock as _mock

    srv_dir = str(CONTEXT_SERVER_DIR.resolve())
    # Append, never insert at 0, so sibling server modules already on sys.path win.
    if srv_dir not in sys.path:
        sys.path.append(srv_dir)

    installed_mock = False
    saved_pathspec = sys.modules.get("pathspec")
    # Stub pathspec only when this interpreter cannot import the real package.
    if importlib.util.find_spec("pathspec") is None:
        mock_pathspec = _mock.MagicMock()
        mock_pathspec.PathSpec = _mock.MagicMock()
        if monkeypatch is not None:
            monkeypatch.setitem(sys.modules, "pathspec", mock_pathspec)
        else:
            sys.modules["pathspec"] = mock_pathspec
            installed_mock = True
    try:
        # Unique module name: never register this load as bare ``graph``.
        _spec = importlib.util.spec_from_file_location(
            "hybrid_graph_comment_extractor", CONTEXT_SERVER_DIR / "graph.py"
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
    finally:
        if installed_mock:
            if saved_pathspec is None:
                sys.modules.pop("pathspec", None)
            else:
                sys.modules["pathspec"] = saved_pathspec


def test_vector_max_chunks_cap_exists():
    """Vector must cap at 2000 chunks with stderr log."""
    vtext = _read(CONTEXT_SERVER_DIR / "vector.py")
    assert "_MAX_CHUNKS_TOTAL = 2000" in vtext
    assert "vector sidecar capped" in vtext
    assert "Sibling docs:" in vtext


def test_server_hybrid_uses_cached_model_and_30_cap():
    """Hybrid must cache model, rank top 30 (not 200), and avoid zero-hit arbitrary node sampling (ADR-017)."""
    stext = _read(CONTEXT_SERVER_DIR / "server.py")
    assert "_VEC_MODEL = None" in stext
    assert "_get_vec_model" in stext
    assert "cand_nodes = [n for _, n in scored[:30]]" in stext
    assert "scored[:200]" not in stext
    assert 'data.get("nodes", [])[:30]' not in stext


def test_server_hybrid_import_and_logging():
    """Must try absolute then relative import and log on failure, not silent pass."""
    stext = _read(CONTEXT_SERVER_DIR / "server.py")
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
    """Load mcp-context-server graph and server under unique names without touching sys.modules['server'].

    Appends ``mcp-context-server`` to the tail of ``sys.path`` so internal
    sibling imports (``fsutil``, ``graph``, ``gitops``, lazy ``vector``) resolve
    without shadowing ``brain-viewer`` or ``mcp-brain-bridge`` at index 0, and
    loads both modules via ``importlib.util.spec_from_file_location`` under
    unique names so ``sys.modules['server']`` never collides across suites.
    """
    global _CONTEXT_MODULES_CACHE
    if _CONTEXT_MODULES_CACHE is not None:
        return _CONTEXT_MODULES_CACHE

    srv_dir = str(CONTEXT_SERVER_DIR.resolve())
    if srv_dir not in sys.path:
        sys.path.append(srv_dir)

    graph_spec = importlib.util.spec_from_file_location(
        "hybrid_graph_context_graph", CONTEXT_SERVER_DIR / "graph.py"
    )
    assert graph_spec and graph_spec.loader
    graph_mod = importlib.util.module_from_spec(graph_spec)
    graph_spec.loader.exec_module(graph_mod)

    server_spec = importlib.util.spec_from_file_location(
        "hybrid_graph_context_server", CONTEXT_SERVER_DIR / "server.py"
    )
    assert server_spec and server_spec.loader
    server_mod = importlib.util.module_from_spec(server_spec)
    server_spec.loader.exec_module(server_mod)

    _CONTEXT_MODULES_CACHE = (graph_mod, server_mod)
    return _CONTEXT_MODULES_CACHE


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


def test_load_context_modules_ignores_foreign_sys_modules_server(monkeypatch):
    """Foreign sys.modules['server'] (e.g. brain-viewer) must never collide with hybrid-graph loading."""
    import types

    foreign = types.ModuleType("server")
    foreign.__file__ = "/fake/brain-viewer/server.py"
    monkeypatch.setitem(sys.modules, "server", foreign)
    # Drop any cached real modules so this test reloads against the foreign server.
    monkeypatch.setattr(
        sys.modules[__name__], "_CONTEXT_MODULES_CACHE", None
    )

    G, S = _load_context_modules()

    assert Path(S.__file__).resolve() == (
        Path(__file__).resolve().parent.parent / "mcp-context-server" / "server.py"
    ).resolve()
    assert hasattr(S, "_render_query_graph_result")
    assert hasattr(S, "_get_vec_model")
    assert hasattr(G, "_build_graph_data")
    # Loading context modules must leave the foreign sys.modules['server'] untouched.
    assert sys.modules["server"] is foreign


def test_comment_extractor_preserves_real_pathspec_for_gitignore_filter(
    tmp_path: Path, monkeypatch
):
    """Running comment-extractor tests must never replace real pathspec with a MagicMock."""
    import unittest.mock as _mock

    # Remove cached pathspec if already imported so we reproduce fresh collection order.
    saved_pathspec = sys.modules.pop("pathspec", None)
    try:
        # Step 2 keeps the comment-extractor signature at one argument so RED
        # fails on a leaked MagicMock rather than a TypeError.
        test_comment_extractor_gated_by_extension(tmp_path)
        assert not isinstance(sys.modules.get("pathspec"), _mock.MagicMock)
        import pathspec  # noqa: PLC0415

        spec = pathspec.PathSpec.from_lines("gitignore", ["*.log"])
        assert spec.match_file("keep.py") is False
        assert spec.match_file("debug.log") is True
    finally:
        if saved_pathspec is not None and isinstance(
            sys.modules.get("pathspec"), _mock.MagicMock
        ):
            sys.modules["pathspec"] = saved_pathspec


def test_conftest_abi_pathspec_fallback_appends_matching_venv_only(
    tmp_path: Path, monkeypatch
):
    """tests/conftest.py must append only an ABI-matching context-server site-packages when pathspec is absent."""
    conftest_path = Path(__file__).resolve().parent / "conftest.py"
    assert conftest_path.is_file(), "tests/conftest.py must exist"
    spec = importlib.util.spec_from_file_location("hq_tests_conftest_check", conftest_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    abi = f"python{sys.version_info.major}.{sys.version_info.minor}"
    matching = tmp_path / "mcp-context-server" / ".venv" / "lib" / abi / "site-packages"
    wrong_abi = tmp_path / "mcp-context-server" / ".venv" / "lib" / "python3.99" / "site-packages"
    matching.mkdir(parents=True)
    wrong_abi.mkdir(parents=True)

    fake_path = ["/already/here"]
    monkeypatch.setattr(mod.sys, "path", fake_path)
    monkeypatch.setattr(mod.importlib.util, "find_spec", lambda name: None)

    added = mod._ensure_pathspec_available(repo_root=tmp_path)
    assert added == matching
    assert fake_path == ["/already/here", str(matching)]
    assert str(wrong_abi) not in fake_path

    # When pathspec is already importable, conftest fallback must be a no-op.
    fake_path_present = ["/already/here"]
    monkeypatch.setattr(mod.sys, "path", fake_path_present)
    monkeypatch.setattr(mod.importlib.util, "find_spec", lambda name: object())
    assert mod._ensure_pathspec_available(repo_root=tmp_path) is None
    assert fake_path_present == ["/already/here"]
