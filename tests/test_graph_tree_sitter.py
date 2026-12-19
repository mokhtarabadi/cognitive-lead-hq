# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""RED-first tests for AST graph extraction, bare imports, and noise filters."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mcp-context-server"))

import graph as G


def _build(repo: Path, **caps):
    options = {"max_files": 20, "max_docs": 10, "max_nodes": 4000}
    options.update(caps)
    return G._build_graph_data(repo, repo, **options)


def test_t1_bare_sibling_resolves():
    rels = {"mcp-context-server/server.py", "mcp-context-server/fsutil.py"}
    assert (
        G._resolve_import_to_rel("fsutil", "mcp-context-server/server.py", rels)
        == "mcp-context-server/fsutil.py"
    )


def test_t2_from_bundle_resolves():
    rels = {"mcp-context-server/server.py", "mcp-context-server/bundle.py"}
    assert (
        G._resolve_import_to_rel("bundle", "mcp-context-server/server.py", rels)
        == "mcp-context-server/bundle.py"
    )


def test_t3_stdlib_unresolved():
    rels = {"mcp-context-server/server.py", "mcp-context-server/fsutil.py"}
    assert G._resolve_import_to_rel("os", "mcp-context-server/server.py", rels) is None


def test_t4_relative_still_resolves():
    rels = {"mcp-context-server/server.py", "mcp-context-server/graph.py"}
    assert (
        G._resolve_import_to_rel(".graph", "mcp-context-server/server.py", rels)
        == "mcp-context-server/graph.py"
    )


def test_t5_full_build_persists_imports_link():
    data = G._build_graph_data(
        ROOT,
        ROOT / "mcp-context-server",
        max_files=20,
        max_docs=2,
        max_nodes=4000,
    )
    assert any(edge["relation"] == "imports" for edge in data["links"]), (
        "no imports link"
    )


def test_t6_comment_no_extracted_edge(tmp_path):
    (tmp_path / "hub.py").write_text("def hub():\n    return 1\n", encoding="utf-8")
    (tmp_path / "sample.py").write_text(
        "# Task 999 and a commented hub() call\n"
        '"""Task 999 docstring hub()"""\n'
        "value = 1\n",
        encoding="utf-8",
    )
    archive = tmp_path / "tasks" / "archive"
    archive.mkdir(parents=True)
    (archive / "999-demo.md").write_text("# Task 999\n", encoding="utf-8")
    data = _build(tmp_path)
    # Task/ADR rationale links are a deliberate feature, so they are allowed here.
    # Comment text must not mint code reference edges or extracted evidence.
    assert not any(
        edge["relation"] == "references" and edge["source"] == "file:sample.py"
        for edge in data["links"]
    )
    comment_ids = {n["id"] for n in data["nodes"] if n.get("kind") == "comment"}
    assert not any(
        edge["target"] in comment_ids
        and edge["confidence"] == "EXTRACTED"
        and edge["relation"] == "contains"
        for edge in data["links"]
    )


def test_t7_sql_string_no_table(tmp_path):
    note = tmp_path / "note.py"
    note.write_text(
        'note = "CREATE TABLE users; REFERENCES users(id)"\n', encoding="utf-8"
    )
    tables, refs = G._extract_sql_symbols(note)
    assert tables == []
    assert refs == []
    data = _build(tmp_path)
    assert not any(node.get("kind") in ("table", "view") for node in data["nodes"])
    assert not any(edge["target"].startswith("sqlref:") for edge in data["links"])


def test_t8_real_sql_still_extracts(tmp_path):
    (tmp_path / "schema.sql").write_text(
        "CREATE TABLE users (id INT);\n"
        "CREATE TABLE orders (id INT, uid INT REFERENCES users(id));\n",
        encoding="utf-8",
    )
    data = _build(tmp_path)
    assert any(
        node.get("kind") == "table" and node["label"] == "users"
        for node in data["nodes"]
    )
    assert any(
        edge["relation"] == "references" and edge["target"] != "sqlref:users"
        for edge in data["links"]
    )


def test_t9_python_symbols_have_lines(tmp_path, monkeypatch):
    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "auto")
    (tmp_path / "big.py").write_text(
        "".join(f"# filler line {i}\n" for i in range(2100))
        + "def deep_symbol():\n    return 1\n",
        encoding="utf-8",
    )
    data = _build(tmp_path)
    node = next(n for n in data["nodes"] if n["label"] == "deep_symbol")
    assert node["source_location"] == "L2101"


def test_regex_mode_python_parity(tmp_path, monkeypatch):
    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "regex")
    (tmp_path / "big.py").write_text(
        "".join(f"# filler line {i}\n" for i in range(2100))
        + "def deep_symbol():\n    return 1\n",
        encoding="utf-8",
    )
    data = _build(tmp_path)
    node = next(n for n in data["nodes"] if n["label"] == "deep_symbol")
    assert node["source_location"] == "L2101"


def test_ast_java_record_and_rust_fn(tmp_path, monkeypatch):
    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "auto")
    (tmp_path / "User.java").write_text(
        "public record User(String name) {}\n", encoding="utf-8"
    )
    (tmp_path / "lib.rs").write_text(
        "pub fn compute<T>(x: T) -> T { x }\n", encoding="utf-8"
    )
    data = _build(tmp_path)
    labels = {node["label"] for node in data["nodes"]}
    assert "User" in labels, "Java record not extracted"
    assert "compute" in labels, "Rust pub fn not extracted"


def test_hotfix_js_trailing_comment_no_ref(tmp_path):
    (tmp_path / "hub.js").write_text("function hub() { return 1; }\n", encoding="utf-8")
    (tmp_path / "sample.js").write_text(
        "const x = 1; // hub()\nconst y = 2;\n", encoding="utf-8"
    )
    data = _build(tmp_path)
    assert not any(
        edge["relation"] == "references" and edge["source"] == "file:sample.js"
        for edge in data["links"]
    )


def test_hotfix_python_hash_in_string_preserves_call(tmp_path):
    (tmp_path / "hub.py").write_text("def hub():\n    return 1\n", encoding="utf-8")
    (tmp_path / "caller.py").write_text('s = "a # b"\nhub()\n', encoding="utf-8")
    data = _build(tmp_path)
    assert any(
        edge["relation"] == "references" and edge["source"] == "file:caller.py"
        for edge in data["links"]
    )


def test_hotfix_package_private_java_method(tmp_path, monkeypatch):
    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "auto")
    (tmp_path / "Pkg.java").write_text(
        "class Pkg { void pkgMethod() {} }\n", encoding="utf-8"
    )
    data = _build(tmp_path)
    assert "pkgMethod" in {node["label"] for node in data["nodes"]}


def test_hotfix_anonymous_default_stays_file_level(tmp_path, monkeypatch):
    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "auto")
    (tmp_path / "anon.js").write_text("export default () => {}\n", encoding="utf-8")
    data = _build(tmp_path)
    assert "file:anon.js" in {node["id"] for node in data["nodes"]}
    assert "default" not in {node["label"] for node in data["nodes"]}


def test_hotfix_invalid_extractor_fallback(tmp_path, monkeypatch):
    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "banana")
    (tmp_path / "a.py").write_text("def foo():\n    return 1\n", encoding="utf-8")
    data = _build(tmp_path)
    assert "foo" in {node["label"] for node in data["nodes"]}


def test_hotfix_inline_block_no_ref(tmp_path):
    (tmp_path / "hub.js").write_text("function hub() { return 1; }\n", encoding="utf-8")
    (tmp_path / "sample.js").write_text(
        "const x = 1; /* hub() */ const y = 2;\n", encoding="utf-8"
    )
    data = _build(tmp_path)
    assert not any(
        edge["relation"] == "references" and edge["source"] == "file:sample.js"
        for edge in data["links"]
    )


def test_hotfix_inline_html_comment_no_ref(tmp_path):
    (tmp_path / "hub.js").write_text("function hub() { return 1; }\n", encoding="utf-8")
    (tmp_path / "page.html").write_text(
        "<p>x</p><!-- hub() --><p>y</p>\n", encoding="utf-8"
    )
    data = _build(tmp_path)
    assert not any(
        edge["relation"] == "references" and edge["source"] == "file:page.html"
        for edge in data["links"]
    )


def test_java_package_import_resolves_via_suffix():
    rels = {
        "app/src/main/java/com/acme/app/Foo.java",
        "app/src/main/java/com/acme/app/Bar.java",
    }
    index = G._build_import_suffix_index(rels)
    resolved = G._resolve_import_to_rel(
        "com.acme.app.Foo", "app/src/main/java/com/acme/app/Bar.java", rels, index
    )
    assert resolved == "app/src/main/java/com/acme/app/Foo.java"


def test_java_ambiguous_suffix_is_not_linked():
    rels = {"a/com/acme/Foo.java", "b/com/acme/Foo.java"}
    index = G._build_import_suffix_index(rels)
    resolved = G._resolve_import_to_rel("com.acme.Foo", "Main.java", rels, index)
    assert resolved is None


def test_java_external_import_is_not_linked():
    rels = {"app/src/main/java/com/acme/app/Foo.java"}
    index = G._build_import_suffix_index(rels)
    resolved = G._resolve_import_to_rel(
        "android.app.ProgressDialog",
        "app/src/main/java/com/acme/app/Foo.java",
        rels,
        index,
    )
    assert resolved is None


def test_java_package_imports_build_links(tmp_path):
    (tmp_path / "app" / "src" / "main" / "java" / "com" / "acme").mkdir(parents=True)
    base = tmp_path / "app" / "src" / "main" / "java" / "com" / "acme"
    (base / "Foo.java").write_text(
        "package com.acme;\npublic class Foo {}\n", encoding="utf-8"
    )
    (base / "Bar.java").write_text(
        "package com.acme;\nimport com.acme.Foo;\npublic class Bar { Foo f; }\n",
        encoding="utf-8",
    )
    data = _build(tmp_path)
    java_links = [
        edge
        for edge in data["links"]
        if edge["relation"] == "imports" and edge["source"].endswith("Bar.java")
    ]
    assert any(edge["target"].endswith("Foo.java") for edge in java_links)


def test_schema_version_is_three():
    assert G.GRAPH_SCHEMA_VERSION == 3


def test_regex_mode_java_record_rust_fn_and_pkg_method(tmp_path, monkeypatch):
    """Explicit CONTEXT_GRAPH_EXTRACTOR=regex extracts Rust fns, Java records, and package-private methods without keywords."""
    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "regex")
    (tmp_path / "User.java").write_text(
        "public record User(String name) {}\n", encoding="utf-8"
    )
    (tmp_path / "lib.rs").write_text(
        "pub fn compute<T>(x: T) -> T { x }\npub(crate) async fn helper() {}\n",
        encoding="utf-8",
    )
    (tmp_path / "Pkg.java").write_text(
        "class Pkg { void pkgMethod() { if (true) { return; } } }\n"
        'String otherPkg(int a) throws Exception { return ""; }\n',
        encoding="utf-8",
    )
    data = _build(tmp_path)
    by_label = {node["label"]: node for node in data["nodes"]}
    assert by_label["User"]["kind"] == "class"
    assert by_label["compute"]["kind"] == "func"
    assert by_label["helper"]["kind"] == "func"
    assert "Pkg" in by_label
    assert "pkgMethod" in by_label
    assert "otherPkg" in by_label
    for kw in ("if", "return", "throw", "else"):
        assert kw not in by_label


def test_ast_extractor_supports_mts_and_cts(tmp_path):
    """AST language map and extractor must support TypeScript .mts and .cts modules."""
    assert G._AST_LANG_IDS[".mts"] == "typescript"
    assert G._AST_LANG_IDS[".cts"] == "typescript"
    (tmp_path / "esm.mts").write_text(
        "export interface MtsConfig { host: string }\n"
        "export function loadMts(cfg: MtsConfig): string { return cfg.host }\n",
        encoding="utf-8",
    )
    (tmp_path / "cjs.cts").write_text(
        "export interface CtsConfig { port: number }\n"
        "export function loadCts(cfg: CtsConfig): number { return cfg.port }\n",
        encoding="utf-8",
    )
    data = _build(tmp_path)
    by_label = {node["label"]: node for node in data["nodes"]}
    assert "MtsConfig" in by_label
    assert "loadMts" in by_label
    assert "CtsConfig" in by_label
    assert "loadCts" in by_label
    if G._ast_language("typescript") is not None:
        mts_ast = G._extract_graph_symbols_ast(tmp_path / "esm.mts")
        cts_ast = G._extract_graph_symbols_ast(tmp_path / "cjs.cts")
        assert mts_ast is not None
        assert cts_ast is not None
        assert {"MtsConfig", "loadMts"} <= {name for name, _kind, _line in mts_ast}
        assert {"CtsConfig", "loadCts"} <= {name for name, _kind, _line in cts_ast}
