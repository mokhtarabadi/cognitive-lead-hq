# Sibling Docs: mcp-brain-viewer/README.md | Decisions: mcp-brain-viewer/DECISIONS.md
"""Loopback MCP brain viewer: renders prompt-only Brain output in a bare live web UI.

The package lives in a hyphenated directory (matching the other MCP
singletons), so signal code loads it through a registered package alias
instead of a plain ``import mcp_brain_viewer`` at script entry points.
"""
