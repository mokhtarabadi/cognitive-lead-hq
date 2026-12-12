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
  python3 scripts/build_antigravity_plugin.py                            # write all targets
  python3 scripts/build_antigravity_plugin.py --check                    # exit 1 on drift
  python3 scripts/build_antigravity_plugin.py --target antigravity|cursor|grok|gemini
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / ".agents" / "plugins" / "cognitive-lead"
CURSOR_PLUGIN = ROOT / ".agents" / "plugins" / "cognitive-lead-cursor"
GROK_PLUGIN = ROOT / ".agents" / "plugins" / "cognitive-lead-grok"
GEMINI_PLUGIN = ROOT / ".agents" / "plugins" / "cognitive-lead-gemini"
CURSOR_PROJECT = ROOT / ".cursor"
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
tools:
  - read_file
  - write_file
  - edit_file
  - run_command
  - search_web
  - invoke_subagent
  - manage_subagents
  - define_subagent
  - send_message
  - manage_task
  - schedule
  - ask_question
  - update_steps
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


CURSOR_DISCOVERY_FRONTMATTER = """---
name: cognitive-discovery
description: Read-only context gatherer for the Cognitive Lead AI HQ. Proactively use for file scans, signature extraction, graph questions, and compiling context reports. It never edits files.
model: inherit
readonly: true
---
"""

CURSOR_EXECUTOR_SKILL_FRONTMATTER = """---
name: cognitive-executor
description: Hands for the Cognitive Lead AI HQ. Use when executing XML task blocks from the Brain, running the Kanban lifecycle, or following HQ zero-autonomous-commit rules.
icon: terminal
color: cyan
---
"""

CURSOR_BANNER = """> **Cursor / Grok Build platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
> The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs. Wherever the contract names an OpenCode tool, use the Cursor equivalent:
>
> - Code Mode `execute` with `tools.<server>.<tool>`: call the configured MCP server tools directly (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; in Grok TUI namespaced as `<server>__<tool>`) with `project_root`. `custom_context_x` is server `context`, tool `x`; `project_memory_x` is `memory`; `blowsh_x` is `web`.
> - `todowrite` / `todoread` and the todolist plugin: built-in `TodoWrite`.
> - Goal plugin (`goal_set`, `goal_evidence`, `goal_complete`): built-in `/goal` (`CreateGoal`). Keep Verification Evidence and QA checks in the Kanban task file.
> - Smart Compact (`compact_context`, `/magic-*`) and compaction sections: built-in `/compact` and native auto-compact; rely on the active task file for durable state.
> - `question` tool: built-in ask-questions tool. `subagent` with `explore` / `general` / `cognitive-discovery`: built-in `Task` subagent (`cognitive-discovery`, `explore`, `generalPurpose`).
> - OpenCode permission layer and git deny list: `~/.cursor/cli-config.json` `permissions` plus the `zac_guard_cursor.py` `beforeShellExecution` hook.
> - Skills in `.opencode/skills/`: installed under `~/.cursor/skills/` (or plugin `skills/`) and `.cursor/skills/`.
"""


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
        _, skill_body = _split_frontmatter(
            skill_md.read_text(encoding="utf-8"), skill_md
        )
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


def expected_cursor_files() -> dict[Path, bytes]:
    out: dict[Path, bytes] = {}
    discovery_bytes = (
        f"{CURSOR_DISCOVERY_FRONTMATTER}\n{CURSOR_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-discovery.md')}"
    ).encode("utf-8")
    out[CURSOR_PLUGIN / "agents" / "cognitive-discovery.md"] = discovery_bytes
    out[CURSOR_PROJECT / "agents" / "cognitive-discovery.md"] = discovery_bytes

    out[CURSOR_PLUGIN / "skills" / "cognitive-executor" / "SKILL.md"] = (
        f"{CURSOR_EXECUTOR_SKILL_FRONTMATTER}\n{CURSOR_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-executor.md')}"
    ).encode("utf-8")

    for skill_dir in sorted(p for p in SKILL_SRC.iterdir() if p.is_dir()):
        if not (skill_dir / "SKILL.md").is_file():
            continue
        for src in sorted(skill_dir.rglob("*")):
            if not src.is_file() or any(part in SKIP_FILES for part in src.parts):
                continue
            rel = src.relative_to(SKILL_SRC)
            out[CURSOR_PLUGIN / "skills" / rel] = src.read_bytes()

    shared_guard = PLUGIN / "scripts" / "zac_guard.py"
    if shared_guard.is_file():
        out[CURSOR_PLUGIN / "scripts" / "zac_guard.py"] = shared_guard.read_bytes()

    cursor_rule = CURSOR_PLUGIN / "rules" / "cursor-hands.mdc"
    if cursor_rule.is_file():
        out[CURSOR_PROJECT / "rules" / "cursor-hands.mdc"] = cursor_rule.read_bytes()

    return out


GROK_DISCOVERY_FRONTMATTER = """---
name: cognitive-discovery
description: Read-only context gatherer for the Cognitive Lead AI HQ. Proactively use for file scans, signature extraction, graph questions, and compiling context reports. It never edits files.
model: inherit
readonly: true
---
"""

GROK_EXECUTOR_SKILL_FRONTMATTER = """---
name: cognitive-executor
description: Hands for the Cognitive Lead AI HQ in Grok Build Terminal UI. Use when executing XML task blocks, running Kanban lifecycle, or following ZAC rules.
---
"""

GROK_EXECUTOR_AGENT_FRONTMATTER = """---
name: cognitive-executor
description: Primary Hands agent for the Cognitive Lead AI HQ. Grok ACP loads this by name because the daemon route ignores --agent-profile and a GROK_AGENT path.
model: inherit
---
"""

GROK_BANNER = """> **Grok Build TUI (`grok`) platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
> The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs:
>
> - MCP calls: call `<server>__<tool>` (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`) with `project_root`.
> - `todowrite`/`todoread`: built-in `TodoWrite`. Goal plugin: built-in `/goal` (`CreateGoal`). Smart Compact: built-in `/compact`.
> - `subagent`: built-in subagents (`cognitive-discovery`, `explore`, `general-purpose`).
> - ZAC deny list: `~/.grok/hooks/zac_guard.json` (`PreToolUse` -> `zac_guard_grok.py`) + `[permission]` rules in `~/.grok/config.toml`.
> - Skills: `~/.grok/skills/` and `.grok/skills/` (keep `~/.agents/skills/` absent while OpenCode runs on the same machine).
"""

GEMINI_DISCOVERY_FRONTMATTER = """---
name: cognitive-discovery
description: Read-only context gatherer for the Cognitive Lead AI HQ. Proactively use for file scans, signature extraction, graph questions, and compiling context reports. It never edits files.
kind: local
model: inherit
tools:
  - read_file
  - grep_search
  - glob
  - list_directory
  - mcp_context_*
  - mcp_memory_*
---
"""

GEMINI_EXECUTOR_SKILL_FRONTMATTER = """---
name: cognitive-executor
description: Hands for the Cognitive Lead AI HQ in Gemini CLI. Use when executing XML task blocks, running Kanban lifecycle, or following ZAC rules.
---
"""

GEMINI_BANNER = """> **Gemini CLI (`gemini`) platform layer (generated; edit the OpenCode source, then run `scripts/build_antigravity_plugin.py`).**
> The contract below is the OpenCode agent, ported verbatim so no protocol rule is lost. Only the tooling differs:
>
> - MCP calls: call the registered MCP tools (`context`, `memory`, `lint`, `brain`, `web`, `telegram`, `planner`; matched as `mcp_<server>_<tool>`) with `project_root`.
> - `todowrite`/`todoread`: built-in `write_todos` (`Ctrl+T`). Smart Compact: built-in `/compress`. Goal tracking: Kanban task file + `write_todos`.
> - `subagent`: built-in `@cognitive-discovery`, `@codebase_investigator`, `@generalist`.
> - ZAC deny list: `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml`.
> - Skills: extension `skills/` + `~/.gemini/skills/` (keep `~/.agents/skills/` absent while OpenCode runs on the same machine).
"""


def _copy_unsplit_skills(target_plugin: Path, out: dict[Path, bytes]) -> None:
    for skill_dir in sorted(p for p in SKILL_SRC.iterdir() if p.is_dir()):
        if not (skill_dir / "SKILL.md").is_file():
            continue
        for src in sorted(skill_dir.rglob("*")):
            if not src.is_file() or any(part in SKIP_FILES for part in src.parts):
                continue
            rel = src.relative_to(SKILL_SRC)
            out[target_plugin / "skills" / rel] = src.read_bytes()


def expected_grok_files() -> dict[Path, bytes]:
    out: dict[Path, bytes] = {}
    out[GROK_PLUGIN / "agents" / "cognitive-discovery.md"] = (
        f"{GROK_DISCOVERY_FRONTMATTER}\n{GROK_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-discovery.md')}"
    ).encode("utf-8")
    out[GROK_PLUGIN / "agents" / "cognitive-executor.md"] = (
        f"{GROK_EXECUTOR_AGENT_FRONTMATTER}\n{GROK_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-executor.md')}"
    ).encode("utf-8")
    out[GROK_PLUGIN / "skills" / "cognitive-executor" / "SKILL.md"] = (
        f"{GROK_EXECUTOR_SKILL_FRONTMATTER}\n{GROK_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-executor.md')}"
    ).encode("utf-8")
    _copy_unsplit_skills(GROK_PLUGIN, out)
    shared_guard = PLUGIN / "scripts" / "zac_guard.py"
    if shared_guard.is_file():
        out[GROK_PLUGIN / "scripts" / "zac_guard.py"] = shared_guard.read_bytes()
    return out


def expected_gemini_files() -> dict[Path, bytes]:
    out: dict[Path, bytes] = {}
    out[GEMINI_PLUGIN / "agents" / "cognitive-discovery.md"] = (
        f"{GEMINI_DISCOVERY_FRONTMATTER}\n{GEMINI_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-discovery.md')}"
    ).encode("utf-8")
    out[GEMINI_PLUGIN / "skills" / "cognitive-executor" / "SKILL.md"] = (
        f"{GEMINI_EXECUTOR_SKILL_FRONTMATTER}\n{GEMINI_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-executor.md')}"
    ).encode("utf-8")
    _copy_unsplit_skills(GEMINI_PLUGIN, out)
    shared_guard = PLUGIN / "scripts" / "zac_guard.py"
    if shared_guard.is_file():
        out[GEMINI_PLUGIN / "scripts" / "zac_guard.py"] = shared_guard.read_bytes()
    return out


def stale_files(expected: dict[Path, bytes], roots: list[Path]) -> list[Path]:
    found: list[Path] = []
    for root in roots:
        if not root.is_dir():
            continue
        found.extend(p for p in root.rglob("*") if p.is_file() and p not in expected)
    return sorted(found)


def _target_arg(argv: list[str]) -> str:
    for idx, arg in enumerate(argv):
        if arg == "--target" and idx + 1 < len(argv):
            return argv[idx + 1]
        if arg.startswith("--target="):
            return arg.split("=", 1)[1]
    return "all"


def main(argv: list[str]) -> int:
    check = "--check" in argv
    target = _target_arg(argv)
    if target not in {"all", "antigravity", "cursor", "grok", "gemini"}:
        raise SystemExit(f"unknown --target: {target}")

    expected: dict[Path, bytes] = {}
    stale_roots: list[Path] = []
    if target in {"all", "antigravity"}:
        expected.update(expected_files())
        stale_roots.append(PLUGIN / "skills")
    if target in {"all", "cursor"}:
        expected.update(expected_cursor_files())
        stale_roots.extend([CURSOR_PLUGIN / "skills", CURSOR_PLUGIN / "agents"])
    if target in {"all", "grok"}:
        expected.update(expected_grok_files())
        stale_roots.extend([GROK_PLUGIN / "skills", GROK_PLUGIN / "agents"])
    if target in {"all", "gemini"}:
        expected.update(expected_gemini_files())
        stale_roots.extend([GEMINI_PLUGIN / "skills", GEMINI_PLUGIN / "agents"])

    drift: list[str] = []
    for path, data in expected.items():
        if not path.is_file() or path.read_bytes() != data:
            drift.append(f"DRIFT {path.relative_to(ROOT)}")
    stale = stale_files(expected, stale_roots)
    drift.extend(f"STALE {p.relative_to(ROOT)}" for p in stale)

    if check:
        for line in drift:
            print(line)
        print(
            f"plugin ({target}): "
            + ("DRIFT" if drift else "in sync")
            + f" ({len(expected)} generated files)"
        )
        return 1 if drift else 0

    for path, data in expected.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.is_file() or path.read_bytes() != data:
            path.write_bytes(data)
    for path in stale:
        path.unlink()
    for root in stale_roots:
        if not root.is_dir():
            continue
        for directory in sorted(
            (p for p in root.rglob("*") if p.is_dir()), reverse=True
        ):
            if not any(directory.iterdir()):
                shutil.rmtree(directory)
    print(
        f"plugin ({target}): wrote {len(expected)} generated files, removed {len(stale)} stale"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
