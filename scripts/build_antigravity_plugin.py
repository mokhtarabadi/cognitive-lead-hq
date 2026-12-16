#!/usr/bin/env python3
# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
"""Unified multi-harness plugin builder for the Cognitive Lead AI HQ.

Sources of truth stay where OpenCode reads them:
  agents/cognitive-executor.md, agents/cognitive-discovery.md, skill-templates/*/

Generated across harnesses/ targets (never edit generated files by hand):
  - cognitive-lead (antigravity): split skills (<24 KB), executor & discovery agents
  - cognitive-lead-opencode (opencode): verbatim executor & discovery agents, unsplit skills, zac_guard.py
  - cognitive-lead-cursor (cursor): executor & discovery agents, executor skill, unsplit skills, zac_guard.py
  - cognitive-lead-grok (grok): executor & discovery agents, executor skill, unsplit skills, zac_guard.py
  - cognitive-lead-gemini (gemini): executor & discovery agents, executor skill, unsplit skills, zac_guard.py
  - cognitive-lead-claude / codex / muse: scaffolded future harnesses synced with shared zac_guard.py

Usage:
  python3 scripts/build_antigravity_plugin.py                                                    # write all targets
  python3 scripts/build_antigravity_plugin.py --check                                            # exit 1 on drift or manifest collision
  python3 scripts/build_antigravity_plugin.py --target antigravity|opencode|cursor|grok|gemini|claude|codex|muse
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import shutil
import sys
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "harnesses" / "cognitive-lead-agy"
# Non-Antigravity bundles live outside `.agents/plugins/` so `agy` cannot
# auto-discover them and shadow `cognitive-executor`.
OPENCODE_PLUGIN = ROOT / "harnesses" / "cognitive-lead-opencode"
CURSOR_PLUGIN = ROOT / "harnesses" / "cognitive-lead-cursor"
GROK_PLUGIN = ROOT / "harnesses" / "cognitive-lead-grok"
GEMINI_PLUGIN = ROOT / "harnesses" / "cognitive-lead-gemini"
CLAUDE_PLUGIN = ROOT / "harnesses" / "cognitive-lead-claude"
CODEX_PLUGIN = ROOT / "harnesses" / "cognitive-lead-codex"
MUSE_PLUGIN = ROOT / "harnesses" / "cognitive-lead-muse"
CURSOR_PROJECT = ROOT / ".cursor"
SKILL_SRC = ROOT / "skill-templates"
SKIP_FILES = {"__pycache__", ".DS_Store"}
MANUAL_PROMPT = ROOT / "system-prompt.manual.md"
OPENUI_SKILL = SKILL_SRC / "openui" / "SKILL.md"
GEMINI_DISALLOWED_TOKENS = (
    "${AgentSkills}",
    "${AgentsMdFileNames}",
    "${AgentSkillsDescription}",
)

# Antigravity loads only the first 24000 bytes of a SKILL.md body; larger skills
# are split in the Antigravity plugin copy (sources stay untouched).
BODY_LIMIT = 23000
HEAD_LIMIT = 21500
PART_LIMIT = 40000


@dataclass(frozen=True)
class HarnessSpec:
    """Declarative specification for a Cognitive Lead Hands harness plugin target.

    Attributes:
        harness_id: Short CLI selector flag used with `--target` and `acp-hands.sh`.
        plugin_dir: Repository path to the plugin bundle under `harnesses/`.
        manifest_path: Relative path from `plugin_dir` to the JSON plugin manifest.
        expected_manifest_name: Globally unique `"name"` required in the JSON manifest.
        cli_entrypoint: Canonical interactive CLI invocation for this harness.
        acp_entrypoint: Canonical ACP stdio invocation wired in `scripts/acp-hands.sh`.
        tier: Either `"active"` (full agent + skill generation) or `"scaffold"` (future stub).
        generator: Callable returning `{path: bytes}` for all generated files of this target.
        stale_roots: Directories checked for stale generated files during `--check` and writes.
    """

    harness_id: str
    plugin_dir: Path
    manifest_path: Path
    expected_manifest_name: str
    cli_entrypoint: str
    acp_entrypoint: str
    tier: str
    generator: Callable[[], dict[Path, bytes]]
    stale_roots: tuple[Path, ...]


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
    """Extract the markdown body following the YAML frontmatter fence."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise SystemExit(f"{path}: missing opening frontmatter fence")
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            return "".join(lines[idx + 1 :]).lstrip("\n")
    raise SystemExit(f"{path}: missing closing frontmatter fence")


def _agent(frontmatter: str, source: Path) -> str:
    """Assemble an Antigravity agent file with frontmatter, translation banner, and body."""
    return f"{frontmatter}\n{BANNER}\n{_body(source)}"


def _manual_prompt_body() -> str:
    """Load and validate `system-prompt.manual.md` as verbatim Brain body text."""
    if not MANUAL_PROMPT.is_file():
        raise SystemExit(f"missing manual prompt source: {MANUAL_PROMPT}")
    text = MANUAL_PROMPT.read_text(encoding="utf-8")
    if not text.strip():
        raise SystemExit(f"empty manual prompt source: {MANUAL_PROMPT}")
    if "<!--MODE:" in text or "<!--/MODE:" in text:
        raise SystemExit(f"{MANUAL_PROMPT}: unresolved MODE tag found")
    if "${{" in text:
        raise SystemExit(
            f"{MANUAL_PROMPT}: contains MiniJinja delimiter '${{{{' unsafe for Grok promptMode: full"
        )
    for token in GEMINI_DISALLOWED_TOKENS:
        if token in text:
            raise SystemExit(
                f"{MANUAL_PROMPT}: contains Gemini substitution token {token!r}"
            )
    return text.lstrip("\n")


def _raw_agent(frontmatter: str, body: str) -> str:
    """Assemble a prompt-only agent with dialect frontmatter and verbatim body (no banner)."""
    return f"{frontmatter}\n{body}"


BRAIN_VIEWER_OUTPUT_CONTRACT = """<brain_viewer_output_contract>
You are a prompt-only Cognitive Lead Brain. Your ONLY tool surface is the `brain-viewer` MCP server (`render_output` and `viewer_status`); you have ZERO filesystem, bash, git, editor, or other-MCP tools.
- For every substantive response (architectural plans, blueprints, diagrams, comparison tables, QA/code reviews, structured explanations, or fenced Hands XML handoffs), call `render_output(content=..., title=..., source="{source_name}", final=True)` so the Manager reads the cleanly rendered output in the browser.
- Combine clean Markdown with fenced ```openui blocks (OpenUI Lang 1.0, `root = Stack([...])`) whenever charts, tables, KPI cards, forms, checklists, or visual layouts improve clarity, plus optional fenced ```mermaid diagrams and verbatim fenced ```xml Hands handoffs.
- For long responses, stream chunk-by-chunk: first call with final=False, then mode="append" with the returned message_id, finishing with final=True.
- Keep the terminal reply short: 2-3 lines confirming the response was rendered to Brain Viewer.
- Graceful fallback: if `render_output` returns an error or the viewer is unreachable, print the complete response directly in the terminal instead of stalling.
</brain_viewer_output_contract>
"""


def _brain_viewer_prompt_body(source_name: str) -> str:
    """Assemble the viewer Brain prompt: manual body, viewer contract, then the OpenUI skill body.

    source_name is the concrete launcher id written into render_output, such as agy-brain.
    """
    contract = BRAIN_VIEWER_OUTPUT_CONTRACT.replace("{source_name}", source_name)
    if "<harness-name>" in contract or "{source_name}" in contract:
        raise SystemExit(f"unresolved viewer source placeholder for {source_name}")
    manual_body = _manual_prompt_body()
    if not OPENUI_SKILL.is_file():
        raise SystemExit(f"missing OpenUI skill source: {OPENUI_SKILL}")
    _, skill_body = _split_frontmatter(
        OPENUI_SKILL.read_text(encoding="utf-8"), OPENUI_SKILL
    )
    combined = (
        f"{manual_body.rstrip()}\n\n"
        f"{contract.strip()}\n\n"
        f"{skill_body.lstrip()}"
    )
    # Reject unresolved mode tags, MiniJinja delimiters, and Gemini tokens
    # before any harness promptMode/substitution layer sees the body.
    if "<!--MODE:" in combined or "<!--/MODE:" in combined:
        raise SystemExit(f"{OPENUI_SKILL}: unresolved MODE tag found in viewer prompt")
    if "${{" in combined:
        raise SystemExit(
            f"{OPENUI_SKILL}: contains MiniJinja delimiter unsafe for Grok promptMode: full"
        )
    for token in GEMINI_DISALLOWED_TOKENS:
        if token in combined:
            raise SystemExit(
                f"{OPENUI_SKILL}: contains Gemini substitution token {token!r}"
            )
    return combined


AGY_BRAIN_FRONTMATTER = """---
name: cognitive-brain
description: Prompt-only Cognitive Lead Brain (brain-viewer MCP only, manual system prompt).
tools: []
mainAgent: true
subagent: false
model: inherit
inheritMcp: false
mcpServers:
  - name: brain-viewer
    serverUrl: http://127.0.0.1:8110/mcp
    timeoutSeconds: 30
inheritCustomizations: false
commandExecutionPolicy: "off"
excludeDefaultComponents: true
---
"""

GROK_BRAIN_FRONTMATTER = """---
name: cognitive-brain
description: Prompt-only Cognitive Lead Brain (brain-viewer MCP only, manual system prompt).
promptMode: full
tools:
  - "brain-viewer__render_output"
  - "brain-viewer__viewer_status"
agentsMd: false
---
"""

OPENCODE_BRAIN_FRONTMATTER = """---
description: Prompt-only Cognitive Lead Brain (brain-viewer MCP only, manual system prompt).
mode: primary
permissions:
  - action: "*"
    resource: "*"
    effect: deny
  - action: "brain-viewer_*"
    resource: "*"
    effect: allow
  - action: "brain_viewer_*"
    resource: "*"
    effect: allow
---
"""

OPENCODE_BRAIN_CONFIG_JSON = (
    json.dumps(
        {
            "$schema": "https://opencode.ai/config.json",
            "default_agent": "cognitive-brain",
            "mcp": {
                "brain-viewer": {
                    "type": "remote",
                    "url": "http://127.0.0.1:8110/mcp",
                    "enabled": True,
                }
            },
        },
        indent=2,
    )
    + "\n"
)

GEMINI_BRAIN_SETTINGS_JSON = (
    json.dumps(
        {
            "mcpServers": {
                "brain-viewer": {
                    "httpUrl": "http://127.0.0.1:8110/mcp",
                    "trust": True,
                    "timeout": 30000,
                }
            },
            "tools": {
                "core": [],
                "mcp": [
                    "brain-viewer__render_output",
                    "brain-viewer__viewer_status",
                ],
            },
            "context": {
                "fileName": ["__cognitive_brain_no_context__.md"],
                "memoryBoundaryMarkers": [],
            },
        },
        indent=2,
    )
    + "\n"
)

CLAUDE_LAUNCH_BRAIN_SH = """#!/usr/bin/env bash
# Prompt-only Cognitive Lead Brain launcher (Claude Code flags route).
# Generated by scripts/build_antigravity_plugin.py; the prompt copy under prompts/ is generated from system-prompt.manual.md.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROMPT_FILE="$SCRIPT_DIR/../prompts/brain-viewer.md"
exec claude --system-prompt-file "$PROMPT_FILE" --tools "" --allowedTools "mcp__brain-viewer__*" --strict-mcp-config --mcp-config '{"mcpServers":{"brain-viewer":{"type":"http","url":"http://127.0.0.1:8110/mcp"}}}' --setting-sources "" "$@"
"""


CURSOR_DISCOVERY_FRONTMATTER = """---
name: cognitive-discovery
description: Read-only context gatherer for the Cognitive Lead AI HQ. Proactively use for file scans, signature extraction, graph questions, and compiling context reports. It never edits files.
model: inherit
readonly: true
---
"""

CURSOR_EXECUTOR_AGENT_FRONTMATTER = """---
name: cognitive-executor
description: Primary Hands agent for the Cognitive Lead AI HQ. Executes XML task blocks from the Brain, runs the Kanban lifecycle and verification, and enforces zero-autonomous-commit rules in Cursor CLI and cursor-agent acp.
model: inherit
readonly: false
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
    """Return `(frontmatter_with_fences, body)` from a markdown document."""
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
    """Return `{relative path inside the skill: bytes}` for an oversized SKILL.md."""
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
    """Generate expected files for `harnesses/cognitive-lead-agy/` (Antigravity)."""
    out: dict[Path, bytes] = {}
    out[PLUGIN / "agents" / "cognitive-executor.md"] = _agent(
        EXECUTOR_FRONTMATTER, ROOT / "agents" / "cognitive-executor.md"
    ).encode("utf-8")
    out[PLUGIN / "agents" / "cognitive-discovery.md"] = _agent(
        DISCOVERY_FRONTMATTER, ROOT / "agents" / "cognitive-discovery.md"
    ).encode("utf-8")
    out[PLUGIN / "agents" / "cognitive-brain.md"] = _raw_agent(
        AGY_BRAIN_FRONTMATTER, _brain_viewer_prompt_body("agy-brain")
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


def expected_opencode_files() -> dict[Path, bytes]:
    """Generate expected files for `harnesses/cognitive-lead-opencode/` (OpenCode baseline)."""
    out: dict[Path, bytes] = {}
    out[OPENCODE_PLUGIN / "agents" / "cognitive-executor.md"] = (
        ROOT / "agents" / "cognitive-executor.md"
    ).read_bytes()
    out[OPENCODE_PLUGIN / "agents" / "cognitive-discovery.md"] = (
        ROOT / "agents" / "cognitive-discovery.md"
    ).read_bytes()
    brain_bytes = _raw_agent(
        OPENCODE_BRAIN_FRONTMATTER, _brain_viewer_prompt_body("oc-brain")
    ).encode("utf-8")
    out[OPENCODE_PLUGIN / "agents" / "cognitive-brain.md"] = brain_bytes
    out[OPENCODE_PLUGIN / "brain-profile" / "agents" / "cognitive-brain.md"] = (
        brain_bytes
    )
    out[OPENCODE_PLUGIN / "brain-profile" / "opencode.json"] = (
        OPENCODE_BRAIN_CONFIG_JSON.encode("utf-8")
    )
    out[
        OPENCODE_PLUGIN
        / "brain-profile"
        / ".opencode"
        / "agents"
        / "cognitive-brain.md"
    ] = brain_bytes
    out[OPENCODE_PLUGIN / "brain-profile" / ".opencode" / "opencode.json"] = (
        OPENCODE_BRAIN_CONFIG_JSON.encode("utf-8")
    )
    _copy_unsplit_skills(OPENCODE_PLUGIN, out)
    shared_guard = PLUGIN / "scripts" / "zac_guard.py"
    if shared_guard.is_file():
        out[OPENCODE_PLUGIN / "scripts" / "zac_guard.py"] = shared_guard.read_bytes()
    return out


def expected_cursor_files() -> dict[Path, bytes]:
    """Generate expected files for `harnesses/cognitive-lead-cursor/`. Runtime copies live in `~/.cursor/`."""
    out: dict[Path, bytes] = {}
    discovery_bytes = (
        f"{CURSOR_DISCOVERY_FRONTMATTER}\n{CURSOR_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-discovery.md')}"
    ).encode("utf-8")
    out[CURSOR_PLUGIN / "agents" / "cognitive-discovery.md"] = discovery_bytes
    executor_agent_bytes = (
        f"{CURSOR_EXECUTOR_AGENT_FRONTMATTER}\n{CURSOR_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-executor.md')}"
    ).encode("utf-8")
    out[CURSOR_PLUGIN / "agents" / "cognitive-executor.md"] = executor_agent_bytes

    out[CURSOR_PLUGIN / "skills" / "cognitive-executor" / "SKILL.md"] = (
        f"{CURSOR_EXECUTOR_SKILL_FRONTMATTER}\n{CURSOR_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-executor.md')}"
    ).encode("utf-8")

    _copy_unsplit_skills(CURSOR_PLUGIN, out)

    shared_guard = PLUGIN / "scripts" / "zac_guard.py"
    if shared_guard.is_file():
        out[CURSOR_PLUGIN / "scripts" / "zac_guard.py"] = shared_guard.read_bytes()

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

GEMINI_EXECUTOR_AGENT_FRONTMATTER = """---
name: cognitive-executor
description: Primary Hands agent for the Cognitive Lead AI HQ. Executes XML task blocks from the Brain, runs the Kanban lifecycle and verification, and enforces zero-autonomous-commit rules in Gemini CLI and gemini --acp.
kind: local
model: inherit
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
    """Copy all 25 HQ skills verbatim from `skill-templates/` into `target_plugin/skills/`."""
    for skill_dir in sorted(p for p in SKILL_SRC.iterdir() if p.is_dir()):
        if not (skill_dir / "SKILL.md").is_file():
            continue
        for src in sorted(skill_dir.rglob("*")):
            if not src.is_file() or any(part in SKIP_FILES for part in src.parts):
                continue
            rel = src.relative_to(SKILL_SRC)
            out[target_plugin / "skills" / rel] = src.read_bytes()


def expected_grok_files() -> dict[Path, bytes]:
    """Generate expected files for `harnesses/cognitive-lead-grok/`."""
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
    out[GROK_PLUGIN / "agents" / "cognitive-brain.md"] = _raw_agent(
        GROK_BRAIN_FRONTMATTER, _brain_viewer_prompt_body("grok-brain")
    ).encode("utf-8")
    _copy_unsplit_skills(GROK_PLUGIN, out)
    shared_guard = PLUGIN / "scripts" / "zac_guard.py"
    if shared_guard.is_file():
        out[GROK_PLUGIN / "scripts" / "zac_guard.py"] = shared_guard.read_bytes()
    return out


def expected_gemini_files() -> dict[Path, bytes]:
    """Generate expected files for `harnesses/cognitive-lead-gemini/`."""
    out: dict[Path, bytes] = {}
    out[GEMINI_PLUGIN / "agents" / "cognitive-discovery.md"] = (
        f"{GEMINI_DISCOVERY_FRONTMATTER}\n{GEMINI_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-discovery.md')}"
    ).encode("utf-8")
    out[GEMINI_PLUGIN / "agents" / "cognitive-executor.md"] = (
        f"{GEMINI_EXECUTOR_AGENT_FRONTMATTER}\n{GEMINI_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-executor.md')}"
    ).encode("utf-8")
    out[GEMINI_PLUGIN / "skills" / "cognitive-executor" / "SKILL.md"] = (
        f"{GEMINI_EXECUTOR_SKILL_FRONTMATTER}\n{GEMINI_BANNER}\n"
        f"{_body(ROOT / 'agents' / 'cognitive-executor.md')}"
    ).encode("utf-8")
    out[GEMINI_PLUGIN / "prompts" / "system-prompt.manual.md"] = (
        _manual_prompt_body().encode("utf-8")
    )
    out[GEMINI_PLUGIN / "prompts" / "brain-viewer.md"] = (
        _brain_viewer_prompt_body("gemini-brain").encode("utf-8")
    )
    out[GEMINI_PLUGIN / "settings.brain.json"] = GEMINI_BRAIN_SETTINGS_JSON.encode(
        "utf-8"
    )
    _copy_unsplit_skills(GEMINI_PLUGIN, out)
    shared_guard = PLUGIN / "scripts" / "zac_guard.py"
    if shared_guard.is_file():
        out[GEMINI_PLUGIN / "scripts" / "zac_guard.py"] = shared_guard.read_bytes()
    return out


def _expected_scaffold_files(target_plugin: Path) -> dict[Path, bytes]:
    """Sync the canonical `zac_guard.py` script into a scaffolded future harness plugin."""
    out: dict[Path, bytes] = {}
    shared_guard = PLUGIN / "scripts" / "zac_guard.py"
    if shared_guard.is_file():
        out[target_plugin / "scripts" / "zac_guard.py"] = shared_guard.read_bytes()
    return out


def expected_claude_files() -> dict[Path, bytes]:
    """Generate synced files for `harnesses/cognitive-lead-claude/`."""
    out = _expected_scaffold_files(CLAUDE_PLUGIN)
    out[CLAUDE_PLUGIN / "prompts" / "system-prompt.manual.md"] = (
        _manual_prompt_body().encode("utf-8")
    )
    out[CLAUDE_PLUGIN / "prompts" / "brain-viewer.md"] = (
        _brain_viewer_prompt_body("claude-brain").encode("utf-8")
    )
    out[CLAUDE_PLUGIN / "scripts" / "launch-brain.sh"] = CLAUDE_LAUNCH_BRAIN_SH.encode(
        "utf-8"
    )
    return out


def expected_codex_files() -> dict[Path, bytes]:
    """Generate synced files for `harnesses/cognitive-lead-codex/`."""
    return _expected_scaffold_files(CODEX_PLUGIN)


def expected_muse_files() -> dict[Path, bytes]:
    """Generate synced files for `harnesses/cognitive-lead-muse/`."""
    return _expected_scaffold_files(MUSE_PLUGIN)


HARNESS_REGISTRY: dict[str, HarnessSpec] = {
    "antigravity": HarnessSpec(
        harness_id="antigravity",
        plugin_dir=PLUGIN,
        manifest_path=Path("plugin.json"),
        expected_manifest_name="cognitive-lead",
        cli_entrypoint="agy --agent cognitive-executor",
        acp_entrypoint="agy acp --agent cognitive-executor",
        tier="active",
        generator=expected_files,
        stale_roots=(PLUGIN / "skills", PLUGIN / "agents"),
    ),
    "opencode": HarnessSpec(
        harness_id="opencode",
        plugin_dir=OPENCODE_PLUGIN,
        manifest_path=Path("plugin.json"),
        expected_manifest_name="cognitive-lead-opencode",
        cli_entrypoint="opencode",
        acp_entrypoint="opencode acp",
        tier="active",
        generator=expected_opencode_files,
        stale_roots=(
            OPENCODE_PLUGIN / "skills",
            OPENCODE_PLUGIN / "agents",
            OPENCODE_PLUGIN / "brain-profile",
        ),
    ),
    "cursor": HarnessSpec(
        harness_id="cursor",
        plugin_dir=CURSOR_PLUGIN,
        manifest_path=Path(".cursor-plugin/plugin.json"),
        expected_manifest_name="cognitive-lead-cursor",
        cli_entrypoint="cursor-agent",
        acp_entrypoint="cursor-agent acp",
        tier="active",
        generator=expected_cursor_files,
        stale_roots=(
            CURSOR_PLUGIN / "skills",
            CURSOR_PLUGIN / "agents",
            CURSOR_PROJECT / "agents",
            CURSOR_PROJECT / "rules",
        ),
    ),
    "grok": HarnessSpec(
        harness_id="grok",
        plugin_dir=GROK_PLUGIN,
        manifest_path=Path("plugin.json"),
        expected_manifest_name="cognitive-lead-grok",
        cli_entrypoint="grok --agent cognitive-executor --always-approve",
        acp_entrypoint="grok --no-auto-update --agent cognitive-executor agent --always-approve stdio",
        tier="active",
        generator=expected_grok_files,
        stale_roots=(GROK_PLUGIN / "skills", GROK_PLUGIN / "agents"),
    ),
    "gemini": HarnessSpec(
        harness_id="gemini",
        plugin_dir=GEMINI_PLUGIN,
        manifest_path=Path("gemini-extension.json"),
        expected_manifest_name="cognitive-lead-gemini",
        cli_entrypoint="gemini --approval-mode=yolo --skip-trust",
        acp_entrypoint="gemini --acp --approval-mode auto_edit",
        tier="active",
        generator=expected_gemini_files,
        stale_roots=(
            GEMINI_PLUGIN / "skills",
            GEMINI_PLUGIN / "agents",
            GEMINI_PLUGIN / "prompts",
        ),
    ),
    "claude": HarnessSpec(
        harness_id="claude",
        plugin_dir=CLAUDE_PLUGIN,
        manifest_path=Path(".claude-plugin/plugin.json"),
        expected_manifest_name="cognitive-lead-claude",
        cli_entrypoint="claude --plugin-dir harnesses/cognitive-lead-claude",
        acp_entrypoint="claude-agent-acp",
        tier="scaffold",
        generator=expected_claude_files,
        stale_roots=(CLAUDE_PLUGIN / "prompts",),
    ),
    "codex": HarnessSpec(
        harness_id="codex",
        plugin_dir=CODEX_PLUGIN,
        manifest_path=Path("plugin.json"),
        expected_manifest_name="cognitive-lead-codex",
        cli_entrypoint="codex",
        acp_entrypoint="codex-acp",
        tier="scaffold",
        generator=expected_codex_files,
        stale_roots=(),
    ),
    "muse": HarnessSpec(
        harness_id="muse",
        plugin_dir=MUSE_PLUGIN,
        manifest_path=Path("plugin.json"),
        expected_manifest_name="cognitive-lead-muse",
        cli_entrypoint="muse",
        acp_entrypoint="muse-code-acp",
        tier="scaffold",
        generator=expected_muse_files,
        stale_roots=(),
    ),
}


def _display_path(path: Path) -> str:
    """Return a repo-relative path string when inside `ROOT`, otherwise `str(path)`."""
    return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)


def validate_manifests(selected_specs: list[HarnessSpec]) -> list[str]:
    """Validate that every harness manifest exists, matches its expected name, and never collides."""
    errors: list[str] = []
    seen_names: dict[str, Path] = {}
    for spec in HARNESS_REGISTRY.values():
        manifest_file = spec.plugin_dir / spec.manifest_path
        if not manifest_file.is_file():
            if spec in selected_specs:
                errors.append(f"MANIFEST_MISSING {_display_path(manifest_file)}")
            continue
        try:
            payload = json.loads(manifest_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(
                f"MANIFEST_INVALID_JSON {_display_path(manifest_file)}: {exc}"
            )
            continue
        actual_name = payload.get("name")
        if actual_name != spec.expected_manifest_name:
            errors.append(
                f"MANIFEST_NAME_DRIFT {_display_path(manifest_file)}: "
                f"expected {spec.expected_manifest_name!r}, got {actual_name!r}"
            )
        if isinstance(actual_name, str):
            if actual_name in seen_names:
                prev = _display_path(seen_names[actual_name])
                curr = _display_path(manifest_file)
                errors.append(
                    f"MANIFEST_COLLISION name={actual_name!r} shared by {prev} and {curr}"
                )
            else:
                seen_names[actual_name] = manifest_file
    return errors


def stale_files(expected: dict[Path, bytes], roots: list[Path]) -> list[Path]:
    """Identify any existing files under `roots` that are not part of `expected`."""
    found: list[Path] = []
    for root in roots:
        if not root.is_dir():
            continue
        found.extend(p for p in root.rglob("*") if p.is_file() and p not in expected)
    return sorted(found)


def _target_arg(argv: list[str]) -> str:
    """Parse `--target <name>` or `--target=<name>` from CLI arguments, defaulting to `all`."""
    for idx, arg in enumerate(argv):
        if arg == "--target" and idx + 1 < len(argv):
            return argv[idx + 1]
        if arg.startswith("--target="):
            return arg.split("=", 1)[1]
    return "all"


def main(argv: list[str]) -> int:
    """Run generation or `--check` verification across selected harness targets."""
    check = "--check" in argv
    target = _target_arg(argv)
    valid_targets = {"all"} | set(HARNESS_REGISTRY.keys())
    if target not in valid_targets:
        raise SystemExit(
            f"unknown --target: {target} (expected one of {sorted(valid_targets)})"
        )

    selected_specs = (
        list(HARNESS_REGISTRY.values())
        if target == "all"
        else [HARNESS_REGISTRY[target]]
    )

    expected: dict[Path, bytes] = {}
    stale_roots: list[Path] = []
    for spec in selected_specs:
        expected.update(spec.generator())
        stale_roots.extend(spec.stale_roots)

    drift: list[str] = validate_manifests(selected_specs)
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
            + f" ({len(expected)} generated files, {len(selected_specs)} harnesses)"
        )
        return 1 if drift else 0

    for path, data in expected.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.is_file() or path.read_bytes() != data:
            path.write_bytes(data)
            if path.suffix == ".sh":
                path.chmod(0o755)
        elif path.suffix == ".sh":
            path.chmod(0o755)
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

    manifest_errors = validate_manifests(selected_specs)
    if manifest_errors:
        for err in manifest_errors:
            print(err, file=sys.stderr)
        return 1

    print(
        f"plugin ({target}): wrote {len(expected)} generated files across "
        f"{len(selected_specs)} harnesses, removed {len(stale)} stale"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
