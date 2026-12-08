#!/usr/bin/env python3
# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
"""Build the generated parts of the Antigravity plugin from the OpenCode sources.

Sources of truth stay where OpenCode reads them:
  agents/cognitive-executor.md, agents/cognitive-discovery.md, skill-templates/*/

Generated into .agents/plugins/cognitive-lead/ (never edit these by hand):
  agents/cognitive-executor.md   Antigravity frontmatter + platform banner + verbatim body
  agents/cognitive-discovery.md  Antigravity frontmatter + platform banner + verbatim body
  skills/<name>/...              verbatim copy of each skill-templates/<name>/ directory

Hand-written plugin files (plugin.json, mcp_config.json, hooks.json, rules/,
scripts/zac_guard.py, README.md) are never touched.

Usage:
  python3 scripts/build_antigravity_plugin.py          # write
  python3 scripts/build_antigravity_plugin.py --check  # exit 1 on drift
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / ".agents" / "plugins" / "cognitive-lead"
SKILL_SRC = ROOT / "skill-templates"
SKIP_FILES = {"__pycache__", ".DS_Store"}
# Antigravity loads only the first 24000 bytes of a SKILL.md body; larger skills
# are split in the plugin copy (sources stay untouched).
BODY_LIMIT = 23000
HEAD_LIMIT = 21500
PART_LIMIT = 40000

EXECUTOR_FRONTMATTER = """---
name: cognitive-executor
description: Hands for the Cognitive Lead AI HQ. Executes XML task blocks from the Brain, runs the Kanban lifecycle and verification, and follows the zero-autonomous-commit rules.
inheritMcp: true
inheritCustomizations: true
mainAgent: true
subagent: false
model: inherit
commandExecutionPolicy: sandbox
---
"""

DISCOVERY_FRONTMATTER = """---
name: cognitive-discovery
description: Read-only context gatherer for the Cognitive Lead AI HQ. Use for file scans, signature extraction, graph questions, and compiling context reports. It never edits files.
tools:
  - read_file
  - search_web
inheritMcp: true
inheritCustomizations: true
mainAgent: false
subagent: true
model: inherit
commandExecutionPolicy: "off"
---
"""

BANNER = """> **Antigravity platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
> The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs. Wherever the contract names an OpenCode tool, use the Antigravity equivalent:
>
> - Code Mode `execute` with `tools.<server>.<tool>`: call `call_mcp_tool` with `ServerName` `cognitive-lead_<server>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`), the bare `ToolName`, and `project_root` in `Arguments`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
> - `todowrite` / `todoread` and the todolist plugin: the native `update_steps` checklist.
> - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): native `/goal` for the Manager and `update_steps` for steps. The Kanban task file stays the source of truth.
> - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: native `/compact`; you cannot run slash commands, so rely on the task file and ask the Manager once if needed.
> - `question` tool: `ask_question`. `subagent` with `explore` / `general`: `invoke_subagent` with `self`; `cognitive-discovery` is the read-only agent.
> - `openchamber_render` / OpenUI output sections: not available; answer in plain Markdown.
> - OpenCode permission layer and git deny list: the Antigravity `permissions` rules in `settings.json` plus the plugin `zac-guard` PreToolUse hook.
> - Skills in `.opencode/skills/`: the plugin ships every skill; load the matching one by name.
"""


def _body(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise SystemExit(f"{path}: missing opening frontmatter fence")
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            return "".join(lines[idx + 1 :]).lstrip("\n")
    raise SystemExit(f"{path}: missing closing frontmatter fence")


def _agent(frontmatter: str, source: Path) -> str:
    return f"{frontmatter}\n{BANNER}\n{_body(source)}"


def _split_frontmatter(text: str, path: Path) -> tuple[str, str]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise SystemExit(f"{path}: missing opening frontmatter fence")
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            return "".join(lines[: idx + 1]), "".join(lines[idx + 1 :])
    raise SystemExit(f"{path}: missing closing frontmatter fence")


def _sections(body: str) -> list[str]:
    """Split at top-level `## ` headings, ignoring headings inside code fences."""
    sections: list[str] = []
    current: list[str] = []
    in_fence = False
    for line in body.splitlines(keepends=True):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if not in_fence and line.startswith("## ") and current:
            sections.append("".join(current))
            current = []
        current.append(line)
    if current:
        sections.append("".join(current))
    return sections


def _pack(sections: list[str], limit: int) -> list[str]:
    """Greedy-pack sections into chunks under `limit` bytes; split oversized sections by line."""
    chunks: list[str] = []
    current = ""
    pieces: list[str] = []
    for section in sections:
        if len(section.encode("utf-8")) <= limit:
            pieces.append(section)
            continue
        acc = ""
        for line in section.splitlines(keepends=True):
            if len((acc + line).encode("utf-8")) > limit and acc:
                pieces.append(acc)
                acc = ""
            acc += line
        if acc:
            pieces.append(acc)
    for piece in pieces:
        if current and len((current + piece).encode("utf-8")) > limit:
            chunks.append(current)
            current = ""
        current += piece
    if current:
        chunks.append(current)
    return chunks


def split_skill(src: Path) -> dict[str, bytes]:
    """Return {relative path inside the skill: bytes} for an oversized SKILL.md."""
    frontmatter, body = _split_frontmatter(src.read_text(encoding="utf-8"), src)
    head_chunks = _pack(_sections(body), HEAD_LIMIT)
    if not head_chunks:
        raise SystemExit(f"{src}: empty skill body")
    head = head_chunks[0]
    rest = "".join(head_chunks[1:])
    parts = _pack(_sections(rest), PART_LIMIT)
    links = "\n".join(
        f"- `references/continued-{i}.md`" for i in range(1, len(parts) + 1)
    )
    pointer = (
        "\n\n## Continued in references\n\n"
        "This skill is split to fit Antigravity's skill size limit. Read these files in order "
        "before acting on the sections they hold:\n\n" + links + "\n"
    )
    files = {"SKILL.md": (frontmatter + head.rstrip("\n") + pointer).encode("utf-8")}
    for i, part in enumerate(parts, start=1):
        files[f"references/continued-{i}.md"] = part.encode("utf-8")
    return files


def expected_files() -> dict[Path, bytes]:
    out: dict[Path, bytes] = {}
    out[PLUGIN / "agents" / "cognitive-executor.md"] = _agent(
        EXECUTOR_FRONTMATTER, ROOT / "agents" / "cognitive-executor.md"
    ).encode("utf-8")
    out[PLUGIN / "agents" / "cognitive-discovery.md"] = _agent(
        DISCOVERY_FRONTMATTER, ROOT / "agents" / "cognitive-discovery.md"
    ).encode("utf-8")
    for skill_dir in sorted(p for p in SKILL_SRC.iterdir() if p.is_dir()):
        if not (skill_dir / "SKILL.md").is_file():
            continue
        skill_md = skill_dir / "SKILL.md"
        _, skill_body = _split_frontmatter(skill_md.read_text(encoding="utf-8"), skill_md)
        oversized = len(skill_body.encode("utf-8")) > BODY_LIMIT
        if oversized:
            for rel_in_skill, data in split_skill(skill_md).items():
                out[PLUGIN / "skills" / skill_dir.name / rel_in_skill] = data
        for src in sorted(skill_dir.rglob("*")):
            if not src.is_file() or any(part in SKIP_FILES for part in src.parts):
                continue
            if oversized and src == skill_md:
                continue
            rel = src.relative_to(SKILL_SRC)
            out[PLUGIN / "skills" / rel] = src.read_bytes()
    return out


def stale_files(expected: dict[Path, bytes]) -> list[Path]:
    skills = PLUGIN / "skills"
    if not skills.is_dir():
        return []
    return sorted(p for p in skills.rglob("*") if p.is_file() and p not in expected)


def main(argv: list[str]) -> int:
    check = "--check" in argv
    expected = expected_files()
    drift: list[str] = []
    for path, data in expected.items():
        if not path.is_file() or path.read_bytes() != data:
            drift.append(f"DRIFT {path.relative_to(ROOT)}")
    stale = stale_files(expected)
    drift.extend(f"STALE {p.relative_to(ROOT)}" for p in stale)

    if check:
        for line in drift:
            print(line)
        print("antigravity plugin: " + ("DRIFT" if drift else "in sync") + f" ({len(expected)} generated files)")
        return 1 if drift else 0

    for path, data in expected.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.is_file() or path.read_bytes() != data:
            path.write_bytes(data)
    for path in stale:
        path.unlink()
    for directory in sorted((p for p in (PLUGIN / "skills").rglob("*") if p.is_dir()), reverse=True):
        if not any(directory.iterdir()):
            shutil.rmtree(directory)
    print(f"antigravity plugin: wrote {len(expected)} generated files, removed {len(stale)} stale")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
