# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Contract tests for the bundled custom-context tool hardening.

Loaded with unique module names because other test modules bind `server` to
different MCP servers through importlib.
"""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

_REPO = Path(__file__).parent.parent
sys.path.insert(0, str(_REPO / "mcp-context-server"))


def _load(name: str, rel: str):
    path = _REPO / rel
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GRAPH = _load("graph_439", "mcp-context-server/graph.py")
SERVER = _load("server_439", "mcp-context-server/server.py")


def _fixture_graph(tmp_path):
    """Build a throwaway graph so contract tests never depend on the repo graph."""
    (tmp_path / "analytics.py").write_text(
        "def compute_stats():\n    return 1\n\ndef compute_other():\n    return 2\n",
        encoding="utf-8",
    )
    (tmp_path / "notes.md").write_text("# Intro\n\nbody\n", encoding="utf-8")
    out = SERVER.build_graph(".", project_root=str(tmp_path))
    return Path(out.split("Graph: `", 1)[1].split("`", 1)[0])


def test_435_parse_cloud_define_job():
    out = []
    seen = set()
    text = "Parse.Cloud.define('foo', async () => {})\nParse.Cloud.job('bar', async () => {})"
    GRAPH._scan_js_like_symbols(text, 10, out, seen)
    names = [n for n, k, l in out]
    assert "foo" in names
    assert "bar" in names
    loc = {n: l for n, k, l in out}
    assert loc["foo"] == 10


def test_435_parse_cloud_dynamic_no_false():
    out = []
    seen = set()
    text = "Parse.Cloud.define(name, async () => {})"
    GRAPH._scan_js_like_symbols(text, 1, out, seen)
    assert out == []


def test_435_query_exact_first():
    """An exact label wins even when another node overlaps far more tokens."""
    server = _load("server_439_rank", "mcp-context-server/server.py")
    words = (
        "alpha bravo charlie delta echo foxtrot golf hotel india juliet "
        "kilo lima mike november oscar papa quebec romeo sierra tango"
    )
    nodes = [
        {"id": "sym:a.js#alpha", "label": "alpha", "source_file": "a.js"},
        {
            "id": "sym:b.js#many",
            "label": words.replace(" ", "_"),
            "source_file": "b.js",
        },
    ]
    ranked = server._rank_graph_nodes(nodes, "alpha")
    assert ranked[0][1]["label"] == "alpha"


def test_436_alias_id(tmp_path):
    gp = _fixture_graph(tmp_path)
    r = SERVER.explain_node(
        id="sym:analytics.py#compute_stats",
        graph_path=str(gp),
        project_root=str(tmp_path),
    )
    assert "Node:" in r


def test_436_alias_node_id(tmp_path):
    gp = _fixture_graph(tmp_path)
    r = SERVER.explain_node(
        node_id="sym:analytics.py#compute_stats",
        graph_path=str(gp),
        project_root=str(tmp_path),
    )
    assert "Node:" in r


def test_436_alias_label_still_works(tmp_path):
    gp = _fixture_graph(tmp_path)
    r = SERVER.explain_node(
        label="compute_stats", graph_path=str(gp), project_root=str(tmp_path)
    )
    assert "Node:" in r


def test_436_ambiguous_is_explicit(tmp_path):
    gp = _fixture_graph(tmp_path)
    r = SERVER.explain_node(
        label="compute", graph_path=str(gp), project_root=str(tmp_path)
    )
    assert "AMBIGUOUS" in r


def test_436_missing_is_stable(tmp_path):
    gp = _fixture_graph(tmp_path)
    r = SERVER.explain_node(
        label="no_such_node_xyz_439",
        graph_path=str(gp),
        project_root=str(tmp_path),
    )
    assert r.startswith("No node matching")


def test_436_conflict_is_deterministic(tmp_path):
    gp = _fixture_graph(tmp_path)
    r = SERVER.explain_node(
        label="compute_stats",
        id="sym:analytics.py#compute_other",
        graph_path=str(gp),
        project_root=str(tmp_path),
    )
    assert r.startswith("Error: conflicting")


def test_437_path_alias():
    a = SERVER.extract_signatures(
        file_path="mcp-context-server/signatures.py", project_root=str(_REPO)
    )
    b = SERVER.extract_signatures(
        path="mcp-context-server/signatures.py", project_root=str(_REPO)
    )
    assert "Success" in a and "Success" in b


def test_437_path_conflict():
    r = SERVER.extract_signatures(
        file_path="a.py", path="b.py", project_root=str(_REPO)
    )
    assert r.startswith("Error: conflicting")


def test_437_truncation_flags():
    r = SERVER.extract_signatures(
        file_path="mcp-context-server/server.py",
        project_root=str(_REPO),
        max_chars=2000,
    )
    assert "Truncated:" in r and "Original-Chars:" in r and "Returned-Chars:" in r


def test_438_no_trailing_whitespace_in_block():
    sample_diff = (
        "diff --git a/x.py b/x.py\n+++ b/x.py\n@@ -1 +1 @@\n+hello \n+ \n context \n"
    )
    cleaned = SERVER._clean_diff_for_injection(sample_diff)
    for ln in cleaned.splitlines():
        assert not ln.endswith(" ") and not ln.endswith("\t")
    assert "+hello" in cleaned


def test_439_cloud_registration_frameworks(tmp_path):
    """Top serverless/BaaS registration styles become named symbols."""
    source = tmp_path / "index.js"
    source.write_text(
        "export const api = onRequest(app);\n"
        "exports.date = functions.https.onRequest((req, res) => {});\n"
        "exports.handler = async (event) => {};\n"
        "export const list = query({});\n"
        "exports.util = require('x');\n",
        encoding="utf-8",
    )
    symbols = GRAPH._extract_graph_symbols(source)
    names = {name for name, kind, line in symbols}
    assert {"api", "date", "handler", "list"} <= names
    assert "util" not in names


def test_439_local_const_not_registration():
    out = []
    seen = set()
    GRAPH._scan_js_like_symbols("  const result = query(foo)", 1, out, seen)
    assert "result" not in {name for name, kind, line in out}


def test_439_parse_to_explain_round_trip(tmp_path):
    (tmp_path / "analytics.js").write_text(
        "Parse.Cloud.define('getStats', async (request) => {});\n", encoding="utf-8"
    )
    out = SERVER.build_graph(".", project_root=str(tmp_path))
    assert "✅ Success" in out
    graph_path = Path(out.split("Graph: `", 1)[1].split("`", 1)[0])
    r = SERVER.explain_node(
        id="sym:analytics.js#getStats",
        graph_path=str(graph_path),
        project_root=str(tmp_path),
    )
    assert "Node:" in r


def test_439_ast_ignores_commented_js_registrations(tmp_path):
    (tmp_path / "cloud.js").write_text(
        '// Parse.Cloud.define("commentOnly", async () => {});\n'
        "/*\n"
        ' * Parse.Cloud.job("blockCommentOnly", async () => {});\n'
        " */\n"
        'Parse.Cloud.define("realCloudFn", async () => {});\n',
        encoding="utf-8",
    )
    out = SERVER.build_graph(".", project_root=str(tmp_path))
    assert "✅ Success" in out
    graph_path = Path(out.split("Graph: `", 1)[1].split("`", 1)[0])
    data = json.loads(graph_path.read_text(encoding="utf-8"))
    labels = {n.get("label") for n in data.get("nodes", [])}
    assert "realCloudFn" in labels
    assert "commentOnly" not in labels
    assert "blockCommentOnly" not in labels


def test_439_max_chars_clamp_edges():
    small = SERVER.extract_signatures(
        file_path="mcp-context-server/server.py",
        project_root=str(_REPO),
        max_chars=1,
    )
    large = SERVER.extract_signatures(
        file_path="mcp-context-server/server.py",
        project_root=str(_REPO),
        max_chars=999999,
    )
    assert "Cap: 2000" in small
    assert "Cap: 60000" in large


def test_436_file_and_section_ids_resolve(tmp_path):
    """file: and sec: printed IDs must resolve through both aliases."""
    gp = _fixture_graph(tmp_path)
    data = json.loads(gp.read_text(encoding="utf-8"))
    sec = next(n["id"] for n in data["nodes"] if n["id"].startswith("sec:notes.md#"))
    for ident in ("file:analytics.py", sec):
        assert "Node:" in SERVER.explain_node(
            id=ident, graph_path=str(gp), project_root=str(tmp_path)
        )
        assert "Node:" in SERVER.explain_node(
            node_id=ident, graph_path=str(gp), project_root=str(tmp_path)
        )


def test_436_type_guard_rejects_non_string():
    """The round-1 type guard must reject a non-string identifier."""
    assert (
        SERVER.explain_node(id=123, project_root=str(_REPO))
        == "Error: id must be a string."
    )


def test_435_query_graph_exact_first_end_to_end(tmp_path):
    """query_graph must print the exact label ahead of a higher-overlap node."""
    gp = _fixture_graph(tmp_path)
    r = SERVER.query_graph(
        "compute_stats", graph_path=str(gp), project_root=str(tmp_path)
    )
    assert "compute_stats" in r
    if "compute_other" in r:
        assert r.index("compute_stats") < r.index("compute_other")


def test_437_returned_never_exceeds_cap():
    """Returned-Chars counts the capped body and must never exceed Cap."""
    r = SERVER.extract_signatures(
        file_path="mcp-context-server/server.py",
        project_root=str(_REPO),
        max_chars=2000,
    )
    returned = int(r.split("Returned-Chars: ", 1)[1].split(" ", 1)[0])
    assert returned <= 2000


def test_438_injection_block_is_whitespace_clean(tmp_path):
    """A live stage_and_inject_diff call must emit a whitespace-clean block."""
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(
        ["git", "config", "user.email", "t@example.com"], cwd=tmp_path, check=True
    )
    subprocess.run(["git", "config", "user.name", "t"], cwd=tmp_path, check=True)
    (tmp_path / "mod.py").write_text("def alpha():\n    return 1\n", encoding="utf-8")
    subprocess.run(["git", "add", "mod.py"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "init"], cwd=tmp_path, check=True)
    (tmp_path / "mod.py").write_text("def alpha():\n    return 2\n", encoding="utf-8")
    task = tmp_path / "tasks" / "in-progress" / "900-fixture.md"
    task.parent.mkdir(parents=True)
    task.write_text(
        "## Factual Git Diff\n\n<!-- BEGIN_GIT_DIFF -->\n<!-- END_GIT_DIFF -->\n",
        encoding="utf-8",
    )
    SERVER.stage_and_inject_diff(
        task_file_path=str(task),
        modified_files=["mod.py"],
        project_root=str(tmp_path),
    )
    text = task.read_text(encoding="utf-8")
    for ln in text.splitlines():
        assert not ln.endswith(" ") and not ln.endswith("\t")
    assert (
        subprocess.run(["git", "diff", "--cached", "--check"], cwd=tmp_path).returncode
        == 0
    )
