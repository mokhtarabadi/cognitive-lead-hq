---
tags: [architecture, mcp, code-search, ast, graph]
---

# Code Search AST and Knowledge Graph Runtime (`mcp-context-server`, :8102)

`mcp-context-server` exposes 16 MCP tools on `http://127.0.0.1:8102/mcp` combining deterministic schema-3 AST/regex knowledge graphs (`graph.py`, `signatures.py`, lazy tree-sitter grammars for Python, JS/TS incl. `.mts`/`.cts`, Go, Java, Rust, Kotlin) with hybrid semantic reranking in `server.py` (`fastembed` `BAAI/bge-small-en-v1.5` 384-d + `vector.rrf_fuse(k=60)` over top-30 lexical candidates). Chroma helpers remain optional in `vector.py`.

- **Non-comment seed priority:** `_comment_node_ids(data)` identifies display-only comment nodes via explicit `kind == "comment"` plus legacy schema-3 fallback (`contains[INFERRED]` only). `_rank_graph_nodes` weights real `sym:` (6) > `file:` (4) > `sec:` (2) > `comment` (1), pinning exact non-comment matches ahead of exact comment matches and RRF-only hits. Exact printed comment IDs still win over 1-token filename overlap; comment-only queries fall back cleanly.
- **Discovery order:** load `code-search`, check `graph_stats` (`STALE`/`truncated`), build/query the graph (`bfs`/`dfs`/`explain_node`/`shortest_path`/`god_nodes`), extract AST signatures, and slice only narrowed `#Lstart-end` ranges.