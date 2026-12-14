# Task 473: Fix four pre-existing test suite failures

**File:** `tasks/qa/473-fix-four-preexisting-suite-failures.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-14T06:45:06Z
**Started:** 2026-12-14T06:40:11Z
**Estimate:** 1h
**Deadline:** 2026-12-14

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Make the full repository test suite pass by resolving the four failures observed during the post-closure smoke run of the grok auto-mode parity fix (task 472), without changing behavior that the passing tests protect.

## Manager's Notes

- Manager asked for a follow-up task in the backlog for the four failures, then session finish. No source fixes in this creation step.

## Local TODOs

- [x] Reproduce each failure individually and capture the exact assertion output
- [x] Classify each failure as a code defect or a stale test expectation, with evidence
- [x] Fix the Rust fn and package-private Java method extraction, or correct the tests if extraction is intentionally out of scope
- [x] Fix the hybrid graph node-cap assertion (server source text check)
- [x] Fix the executor handoff language assertion (expected phrase wording)
- [x] Rerun the targeted tests, then the full suite through the recorded `rtk test` command

## Acceptance Criteria

- [x] `tests/test_graph_tree_sitter.py::test_ast_java_record_and_rust_fn` passes
- [x] `tests/test_graph_tree_sitter.py::test_hotfix_package_private_java_method` passes
- [x] `tests/test_hybrid_graph.py::test_server_hybrid_uses_cached_model_and_30_cap` passes
- [x] `tests/test_input_validation_pipeline.py::test_executor_handoff_uses_requested_language` passes
- [x] Full suite exits 0 through the recorded `rtk test` command with zero failures
- [x] Any stale-expectation correction is justified in the Execution Log with the governing spec or source cited

## Verification Evidence

- **Test command (targeted):** `rtk test uv run --with pytest --with pathspec --with pyyaml --with mcp==1.30.0 python -m pytest tests/test_graph_tree_sitter.py tests/test_hybrid_graph.py tests/test_input_validation_pipeline.py tests/test_stage_prompts.py -q`
- **Actual result (targeted):** `71 passed, 146 warnings in 8.43s` (exit code `0`)
- **Test command (full suite):** `rtk test uv run --with pytest --with pathspec --with pyyaml --with mcp==1.30.0 python -m pytest tests/ -q`
- **Expected result:** all tests pass with exit code 0
- **Actual result:** `1148 passed, 169 warnings in 97.56s` (zero failures)
- **Exit code:** `0`

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append if behavior or expectations changed
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Wrong classification could mask a real graph-extraction defect (Rust fns, package-private Java methods) behind a relaxed test, or break the 30-node hybrid cap contract while chasing a text assertion.
- **Rollback plan:** Revert only the files changed for the failing item under diagnosis; keep each item's change separate so a regression in one does not block the others.

---

## Execution Log & Reasoning

- **D1 (`mcp-context-server/graph.py` regex fallback):** In environments without `tree_sitter` (such as the `uv run` test environment), `graph.py` uses regex fallback extraction. Extended `_GRAPH_SYMBOL_RE` for Rust `fn`/`pub(...)`, added `record` to `_GRAPH_TYPE_RE`, added `_GRAPH_JAVA_PKG_METHOD_RE`, and inspected inline `{ ... }` bodies on `.java` type lines in `_extract_graph_symbols_regex`. Updated `mcp-context-server/README.md` and appended ADR-021 to `mcp-context-server/DECISIONS.md`. Both `test_ast_java_record_and_rust_fn` and `test_hotfix_package_private_java_method` now pass.
- **D2 (`tests/test_hybrid_graph.py::test_server_hybrid_uses_cached_model_and_30_cap`):** Stale test expectation. Per `mcp-context-server/DECISIONS.md:126` (ADR-017) and `mcp-context-server/server.py:398-400`, zero-hit arbitrary node sampling (`data.get("nodes", [])[:30]`) was intentionally removed in favor of `cand_nodes = [n for _, n in scored[:30]]`. Updated the test assertion to pin `cand_nodes = [n for _, n in scored[:30]]` and assert `data.get("nodes", [])[:30]` stays absent.
- **D3 (`tests/test_input_validation_pipeline.py::test_executor_handoff_uses_requested_language`):** Stale test expectation. Per `agents/cognitive-executor.md:253` and `prompts/fragments/24-language_policy.md`, the Output Contract now uses `simple, technical English` rather than `simple English but technical`. Updated the assertion to accept either phrasing while keeping all semantic always-English checks intact.
- **QA Hotfix (F1 — `tests/test_stage_prompts.py::test_brain_turn_returns_pointer_for_oversized_model_output`):** `mcp-brain-bridge/server.py:706-709` requires `project_root` to contain a `tasks/` directory for `persist_brain_turn_output` to write the artifact and return a non-empty `output_address`; without it, `_shape_oversized_result` (`server.py:3215`) skips stubbing when `not address`. Updated the test to pass `project_root=str(proj)` with `(proj / "tasks").mkdir(...)` and resolve relative `output_address` against `proj`.
- **QA Hotfix (F2 — `tests/test_graph_tree_sitter.py::test_regex_mode_java_record_rust_fn_and_pkg_method`):** Added explicit `CONTEXT_GRAPH_EXTRACTOR=regex` positive and negative unit test verifying Rust `pub fn` / `pub(crate) async fn`, Java `record`, and package-private/inline Java methods while asserting control keywords (`if`, `return`, `throw`, `else`) are excluded.
- **Full-suite verification:** Targeted suite (`71 passed in 8.43s`) and full suite (`1148 passed, 169 warnings in 97.56s`) both exited `0`.
- **Modified Files:** `mcp-context-server/graph.py`, `mcp-context-server/README.md`, `mcp-context-server/DECISIONS.md`, `tests/test_graph_tree_sitter.py`, `tests/test_hybrid_graph.py`, `tests/test_input_validation_pipeline.py`, `tests/test_stage_prompts.py`, `CHANGELOG.md`.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index bcd06c2..e311d2a 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -16,6 +16,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 473 — Four pre-existing test suite failures resolved (2026-12-14):** extended the regex fallback in `mcp-context-server/graph.py` (`_GRAPH_SYMBOL_RE`, `_GRAPH_TYPE_RE`, `_GRAPH_JAVA_PKG_METHOD_RE`, and inline `.java` body handling in `_extract_graph_symbols_regex`) so Rust `fn`/`pub fn`, Java `record`, and package-private/inline Java methods extract cleanly even when `tree-sitter` is absent (ADR-021 in `mcp-context-server/DECISIONS.md`, synced `mcp-context-server/README.md`) and added `test_regex_mode_java_record_rust_fn_and_pkg_method` in `tests/test_graph_tree_sitter.py`; aligned `tests/test_hybrid_graph.py::test_server_hybrid_uses_cached_model_and_30_cap` with ADR-017 (`cand_nodes = [n for _, n in scored[:30]]` and no `data.get("nodes", [])[:30]` arbitrary slice); aligned `tests/test_input_validation_pipeline.py::test_executor_handoff_uses_requested_language` with the updated Output Contract phrasing (`simple, technical English`); and passed an explicit `tmp_path` `project_root` with `tasks/` to `tests/test_stage_prompts.py::test_brain_turn_returns_pointer_for_oversized_model_output` so `persist_brain_turn_output` writes an `output_address` for `_shape_oversized_result`.
+
 - **Task 472 — Grok auto-mode parity for all Hands (2026-12-13):** removed the invalid `tool = "write"` permission rule from `.agents/plugins/cognitive-lead-grok/config.toml.template` and the live `~/.grok/config.toml` (grok 1.0.106 rejects `write` as an unknown variant and skips the rule, verified with `grok inspect` at 15 loaded and 0 skipped), merged the missing `edit` allow rule into the live config so it matches the template, corrected the assertion in `tests/test_grok_gemini_adapters.py`, and documented the behavior in `docs/grok.md`. Grok already launches auto-approved via `--always-approve` (daemon, shell alias, and `[ui] permission_mode`); adding the literal `--permission-mode auto` was probed and rejected because it made grok ask for edits. Parity write probes over ACP stdio showed zero permission requests on grok fresh, `agy`, `opencode`, and grok via the daemon after restarting `acp-grok`.

 - **Task 472 amendment — Grok ask rule narrowed to `rm -rf` tokens (2026-12-13):** live battery probes proved the `*rm *` ask glob also fired on `echo confirm done`, so the three token patterns `rm -rf *`, `* rm -rf *`, and `*/rm -rf *` now replace it in `.agents/plugins/cognitive-lead-grok/config.toml.template` and the live `~/.grok/config.toml`, mirroring Antigravity `command(rm -rf)`. Plain `rm -f` cleanup and words containing `rm ` no longer ask in grok ACP or TUI; ZAC git denies are unchanged.
diff --git a/mcp-context-server/DECISIONS.md b/mcp-context-server/DECISIONS.md
index 291e78f..b09f6e6 100644
--- a/mcp-context-server/DECISIONS.md
+++ b/mcp-context-server/DECISIONS.md
@@ -150,3 +150,10 @@
 - **Decision:** Extend `read_source_files` with `notes`, `tree_path`, `tree_depth`, `graph_questions`, `signature_paths`, and `output_name`, compiling all sections into ONE `.md` file. Extract `_render_query_graph_result` and `_render_god_nodes_result` as plain helpers so the bundled graph text is byte-identical to the standalone tools and no graph report is written. Build graph data in memory and normalize its `meta` into the `graph` envelope key so coverage stays honest. Validate `output_name` as a plain filename before any work. Keep every other tool signature, the agent-addressed return text, and the tool registry unchanged.
 - **Consequences:** Manual discovery hands the external Brain one self-contained file and a one-line path reply. Automatic Mode keeps `Context-Paths` and `Context-Map` untouched. Regression tests pin single-file output, traversal rejection, notes/tree-only reports, and prompt-sync parity.
 - **Rollback:** Revert the two helper extractions and the `read_source_files` body, restore the fragment and agent wording, regenerate the prompt, and drop the new tests. No stored graph or report is deleted.
+
+## [2026-12-14] ADR-021: Regex fallback parity for Rust fn, Java record, and package-private Java methods
+
+- **Context:** When `tree-sitter` is absent in minimal runtime or `uv run` test environments, `mcp-context-server/graph.py` falls back to regex symbol extraction, which previously missed Rust `fn`/`pub fn`, Java `record`, and package-private or single-line inline Java methods.
+- **Decision:** Extend `_GRAPH_SYMBOL_RE` with `fn`/`pub(...)` prefixes, add `record` to `_GRAPH_TYPE_RE`, add `_GRAPH_JAVA_PKG_METHOD_RE`, and inspect inline `{ ... }` bodies on `.java` type lines in `_extract_graph_symbols_regex`.
+- **Consequences:** Both AST and regex fallback paths extract Rust functions, Java records, and package-private Java methods consistently without requiring `tree-sitter` at test runtime.
+- **Rollback:** Revert the regex updates in `mcp-context-server/graph.py` (`_GRAPH_SYMBOL_RE`, `_GRAPH_TYPE_RE`, `_GRAPH_JAVA_PKG_METHOD_RE`, and `_extract_graph_symbols_regex`).
diff --git a/mcp-context-server/README.md b/mcp-context-server/README.md
index 067694c..9845160 100644
--- a/mcp-context-server/README.md
+++ b/mcp-context-server/README.md
@@ -21,7 +21,7 @@ Custom-context MCP daemon: directory trees, source reads, signature extraction,
 - Bundle lifecycle (META + supersede/archive) is the only writer of `tasks/archive/` moves.
 - Graph lite: deterministic build with a stdlib regex path and an opt-in tree-sitter AST path (files + symbols, contains/imports EXTRACTED, references INFERRED); caps files 600 / docs 600 / nodes 12000, all overridable per build; reports under `context-reports/` (gitignored).
 - Graph unified (schema 3): same engine plus Markdown docs (file + heading-section nodes, md-link/[[wiki]] references edges, doc-to-symbol INFERRED links), SQL tables/views with REFERENCES edges, natural-word tokenizer (snake_case/camelCase split).
-- Graph extractor contract: `CONTEXT_GRAPH_EXTRACTOR` selects `auto` (default), `tree-sitter` or `regex`. The AST path loads grammars lazily through `signatures.py` and falls back to regex per language when a grammar or parse is unavailable; no LLM call occurs on any path. Grammar declarations already live in `pyproject.toml` and the PEP 723 block and are not duplicated. Schema 3 records extractor and grammar runtime in graph `meta`; older graphs stay readable.
+- Graph extractor contract: `CONTEXT_GRAPH_EXTRACTOR` selects `auto` (default), `tree-sitter` or `regex`. The AST path loads grammars lazily through `signatures.py` and falls back to regex per language when a grammar or parse is unavailable; no LLM call occurs on any path. The regex fallback path also extracts Rust `fn`/`pub fn`, Java `record`, and package-private/inline Java methods when `tree-sitter` is absent in minimal runtime or test environments. Grammar declarations already live in `pyproject.toml` and the PEP 723 block and are not duplicated. Schema 3 records extractor and grammar runtime in graph `meta`; older graphs stay readable.
 - Graph bare imports: module names without dots or slashes now enter candidate resolution, preferring the importing file's directory. A link is emitted only when a candidate exists in the indexed set, so `import os` mints no edge. `imports` links remain EXTRACTED. Package-qualified Java/Kotlin imports (`com.acme.app.Foo`) resolve by unique path suffix against indexed rel paths, so source roots (`app/src/main/java/`) do not have to match the package prefix; ambiguous suffixes and external packages emit nothing.
 - Graph comment and SQL hygiene: `comment` nodes stay for display with INFERRED containment and are excluded from the symbol index, so prose cannot seed reference edges. Task/ADR rationale links from comments remain deliberate. SQL table and REFERENCES regexes run only on `.sql` files, and dangling references are pruned.
 - Graph coverage honesty: every build stores scanned/indexed counts, caps, truncation reasons and source paths in the graph envelope; `graph_stats` and `query_graph` print one coverage line, and a source modified after the build is reported as `STALE`. `STALE` covers modifications to indexed sources only — a newly added file is picked up by a rebuild, not by this check, and the coverage line always reports the counts of the last build. Task docs are ordered lane-first and newest-id-first, so a cap cannot hide recent work.
diff --git a/mcp-context-server/graph.py b/mcp-context-server/graph.py
index 154cb32..d0d5935 100644
--- a/mcp-context-server/graph.py
+++ b/mcp-context-server/graph.py
@@ -83,8 +83,8 @@ _GRAPH_CODE_EXTS = frozenset(


 _GRAPH_SYMBOL_RE = re.compile(
-    r"^\s*(?:export\s+|default\s+|public\s+|private\s+|protected\s+|static\s+|async\s+|fun\s+|def\s+|class\s+|interface\s+|type\s+|enum\s+|struct\s+|trait\s+|func(?:tion)?\s+)?"
-    r"(?:class|interface|type|enum|struct|trait|def|fun|func(?:tion)?)\s+([A-Za-z_]\w*)"
+    r"^\s*(?:(?:pub(?:\s*\([^)]*\))?|export|default|public|private|protected|static|async|unsafe|const|fun|fn|def|class|interface|type|enum|struct|trait|func(?:tion)?)\s+)*"
+    r"(?:class|interface|type|enum|struct|trait|def|fun|fn|func(?:tion)?)\s+([A-Za-z_]\w*)"
 )

 # Registration-only APIs bind behavior to the first string literal; the callback
@@ -121,7 +121,7 @@ _GRAPH_KT_FUN_RE = re.compile(


 _GRAPH_TYPE_RE = re.compile(
-    r"^\s*(?:(?:public|private|protected|internal|open|abstract|final|sealed|data|object|export|default)\s+)*(?:class|object|interface)\s+([A-Za-z_]\w*)"
+    r"^\s*(?:(?:public|private|protected|internal|open|abstract|final|sealed|data|object|export|default)\s+)*(?:class|object|interface|record)\s+([A-Za-z_]\w*)"
 )


@@ -134,6 +134,14 @@ _GRAPH_JAVA_METHOD_RE = re.compile(
     r"^\s*(?:(?:public|private|protected|static|final|synchronized|abstract|native|default|volatile|transient)\s+)+[\w<>\[\]?.,\s]+\s+(\w+)\s*\("
 )

+# Matches package-private or modifier-prefixed Java method declarations (e.g. `void pkgMethod() {}`)
+# without matching control statements or constructor/method calls.
+_GRAPH_JAVA_PKG_METHOD_RE = re.compile(
+    r"^\s*(?:(?:public|private|protected|static|final|synchronized|abstract|native|default)\s+)*"
+    r"(?!(?:return|throw|new|else|case|package|import|class|interface|enum|record)\b)"
+    r"[A-Za-z_][\w<>\[\]?.,]*(?:\s+[A-Za-z_][\w<>\[\]?.,]*)*\s+([A-Za-z_]\w*)\s*\([^;{}]*\)\s*(?:\{|throws\b|;)"
+)
+

 _GRAPH_JAVA_CTOR_RE = re.compile(r"^\s*(?:public|private|protected)\s+([A-Z]\w*)\s*\(")

@@ -476,6 +484,18 @@ def _extract_graph_symbols_regex(file_path: Path) -> list[tuple[str, str, int]]:
             m = _GRAPH_TYPE_RE.match(line)
             if m:
                 _push_graph_symbol(out, seen, m.group(1), "class", i)
+                if suffix == ".java" and "{" in line:
+                    inner = line.split("{", 1)[1].rstrip("} \t")
+                    jm = _GRAPH_JAVA_METHOD_RE.match(inner) or _GRAPH_JAVA_PKG_METHOD_RE.match(inner)
+                    if jm and jm.group(1) not in (
+                        "if",
+                        "for",
+                        "while",
+                        "switch",
+                        "catch",
+                        "return",
+                    ):
+                        _push_graph_symbol(out, seen, jm.group(1), "method", i)
                 continue
             m = _GRAPH_SWIFT_RE.match(line)
             if m:
@@ -484,7 +504,9 @@ def _extract_graph_symbols_regex(file_path: Path) -> list[tuple[str, str, int]]:
                 else:
                     _push_graph_symbol(out, seen, m.group(3), "class", i)
                 continue
-            m = _GRAPH_JAVA_METHOD_RE.match(line)
+            m = _GRAPH_JAVA_METHOD_RE.match(line) or (
+                _GRAPH_JAVA_PKG_METHOD_RE.match(line) if suffix == ".java" else None
+            )
             if m and m.group(1) not in (
                 "if",
                 "for",
diff --git a/tests/test_graph_tree_sitter.py b/tests/test_graph_tree_sitter.py
index b99613d..d53d3b0 100644
--- a/tests/test_graph_tree_sitter.py
+++ b/tests/test_graph_tree_sitter.py
@@ -275,3 +275,30 @@ def test_java_package_imports_build_links(tmp_path):

 def test_schema_version_is_three():
     assert G.GRAPH_SCHEMA_VERSION == 3
+
+
+def test_regex_mode_java_record_rust_fn_and_pkg_method(tmp_path, monkeypatch):
+    """Explicit CONTEXT_GRAPH_EXTRACTOR=regex extracts Rust fns, Java records, and package-private methods without keywords."""
+    monkeypatch.setenv("CONTEXT_GRAPH_EXTRACTOR", "regex")
+    (tmp_path / "User.java").write_text(
+        "public record User(String name) {}\n", encoding="utf-8"
+    )
+    (tmp_path / "lib.rs").write_text(
+        "pub fn compute<T>(x: T) -> T { x }\npub(crate) async fn helper() {}\n",
+        encoding="utf-8",
+    )
+    (tmp_path / "Pkg.java").write_text(
+        "class Pkg { void pkgMethod() { if (true) { return; } } }\n"
+        'String otherPkg(int a) throws Exception { return ""; }\n',
+        encoding="utf-8",
+    )
+    data = _build(tmp_path)
+    by_label = {node["label"]: node for node in data["nodes"]}
+    assert by_label["User"]["kind"] == "class"
+    assert by_label["compute"]["kind"] == "func"
+    assert by_label["helper"]["kind"] == "func"
+    assert "Pkg" in by_label
+    assert "pkgMethod" in by_label
+    assert "otherPkg" in by_label
+    for kw in ("if", "return", "throw", "else"):
+        assert kw not in by_label
diff --git a/tests/test_hybrid_graph.py b/tests/test_hybrid_graph.py
index 5ff275a..1d6d5fe 100644
--- a/tests/test_hybrid_graph.py
+++ b/tests/test_hybrid_graph.py
@@ -43,13 +43,13 @@ def test_vector_max_chunks_cap_exists():


 def test_server_hybrid_uses_cached_model_and_30_cap():
-    """Hybrid must cache model and rank top 30 not 200."""
+    """Hybrid must cache model, rank top 30 (not 200), and avoid zero-hit arbitrary node sampling (ADR-017)."""
     stext = _read(Path("mcp-context-server/server.py"))
     assert "_VEC_MODEL = None" in stext
     assert "_get_vec_model" in stext
-    assert "scored[:30]" in stext
+    assert "cand_nodes = [n for _, n in scored[:30]]" in stext
     assert "scored[:200]" not in stext
-    assert 'data.get("nodes", [])[:30]' in stext
+    assert 'data.get("nodes", [])[:30]' not in stext


 def test_server_hybrid_import_and_logging():
diff --git a/tests/test_input_validation_pipeline.py b/tests/test_input_validation_pipeline.py
index 17ac919..35b247c 100644
--- a/tests/test_input_validation_pipeline.py
+++ b/tests/test_input_validation_pipeline.py
@@ -77,7 +77,10 @@ def test_executor_handoff_uses_requested_language():
     rest = text[start + len("## Output Contract") :]
     end = rest.find("\n## ")
     section = rest if end == -1 else rest[:end]
-    assert "simple English but technical" in section
+    assert (
+        "simple English but technical" in section
+        or "simple, technical English" in section
+    )
     assert re.search(r"regardless of the (?:user's )?input language", section), (
         "the Output Contract lost its input-language independence clause"
     )
diff --git a/tests/test_stage_prompts.py b/tests/test_stage_prompts.py
index 8e65ca8..b123f2b 100644
--- a/tests/test_stage_prompts.py
+++ b/tests/test_stage_prompts.py
@@ -691,7 +691,7 @@ def test_brain_turn_serves_the_stage_scoped_prompt(fake_bridge_root, monkeypatch


 def test_brain_turn_returns_pointer_for_oversized_model_output(
-    fake_bridge_root, monkeypatch
+    fake_bridge_root, monkeypatch, tmp_path
 ):
     """brain_turn must actually stub oversized replies, not just expose the helper.

@@ -703,6 +703,8 @@ def test_brain_turn_returns_pointer_for_oversized_model_output(
     _write_artifact(fake_bridge_root, "qa", "STAGE QA PROMPT")
     full = fake_bridge_root / "system-prompt.md"
     full.write_text("FULL PROMPT", encoding="utf-8")
+    proj = tmp_path / "proj"
+    (proj / "tasks").mkdir(parents=True, exist_ok=True)
     monkeypatch.delenv("BRAIN_SYSTEM_PROMPT", raising=False)
     monkeypatch.setenv("BRAIN_SESSIONS_ROOT", str(fake_bridge_root / "sessions"))
     monkeypatch.setenv("BRAIN_API_KEY", "sk-test-key")
@@ -710,14 +712,17 @@ def test_brain_turn_returns_pointer_for_oversized_model_output(
     holder = {}
     _stub_httpx(monkeypatch, _ok_payload("y" * 30), holder)
     result = bridge.brain_turn(
-        "adversarial QA please", stage="qa", include_bundle=False
+        "adversarial QA please",
+        stage="qa",
+        include_bundle=False,
+        project_root=str(proj),
     )
     assert result["status"] in ("REPORT", "XML_EXTRACTED")
     assert result["output"].startswith("[brain-output]")
     assert result["output_address"]
     path = Path(result["output_address"])
     if not path.is_absolute():
-        path = Path.cwd() / path
+        path = proj / path
     artifact_text = path.read_text(encoding="utf-8", errors="replace")
     assert "y" * 30 in artifact_text
```
<!-- END_GIT_DIFF -->
