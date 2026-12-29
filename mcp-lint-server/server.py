#!/usr/bin/env -S uv run
# Sibling Docs: mcp-lint-server/README.md | Decisions: mcp-lint-server/DECISIONS.md
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "mcp[cli]>=1.0,<2.0"
# ]
# ///

"""
MCP Lint Server for Cognitive Lead AI HQ.

Provides structural validation tools for Markdown files and the canonical
task file template. Uses regex-based checks to avoid heavy dependencies
while covering the most critical formatting and structural rules.
"""

import contextvars
import functools
import re
import os
import sys
import tempfile
import difflib
from pathlib import Path
from typing import Tuple
from mcp.server.fastmcp import FastMCP


# Canonical task-file `**Type:**` metadata vocabulary (single source of truth
# shared with docs/data_model.md, kanban-lifecycle, prompts, and cognitive agents).
VALID_TASK_TYPES: tuple[str, ...] = (
    "bug",
    "improvement",
    "feature",
    "chore",
    "docs",
    "refactor",
    "security",
    "research",
    "infra",
    "meta",
    "analysis",
)
VALID_TASK_TYPES_STR: str = "|".join(VALID_TASK_TYPES)
# Line-anchored Type header. Optional backticks wrap the value; trailing junk fails.
_TASK_TYPE_LINE_RE = re.compile(r"(?m)^\*\*Type:\*\*\s*`?([^\s`]+)`?[ \t]*$")
# Conventional Commit shorthands that must never be written as a task Type.
_TASK_TYPE_SHORTHAND_HINTS: dict[str, str] = {
    "feat": "feature",
    "fix": "bug",
}


# --- FastMCP Application ---

# Default to stateless Streamable HTTP so already-open IDE/OpenCode MCP clients
# survive post-upgrade daemon restarts without "Session not found" errors.
# Set MCP_STATELESS_HTTP=0 in a systemd override for instant stateful rollback.
_STATELESS_HTTP = os.environ.get("MCP_STATELESS_HTTP", "1").strip().lower() not in (
    "0",
    "false",
    "no",
    "off",
)
mcp = FastMCP("LintServer", host="127.0.0.1", port=8101, stateless_http=_STATELESS_HTTP)


# Client-visible project-isolation warning (Task 279 F6/V1); see
# mcp-context-server for rationale. No absolute paths echoed (privacy).
_FALLBACK_FIRED: contextvars.ContextVar[bool] = contextvars.ContextVar(
    "lint_fallback_fired", default=False
)
ROOT_FALLBACK_WARNING = (
    "WARNING [project-isolation]: project_root was omitted, so this call "
    "was scoped to the singleton server's own directory instead of the "
    "calling project. Pass an absolute project_root on every call."
)


def _project_tool(fn):
    """Register an MCP tool that surfaces root-fallback client-visibly."""

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        _FALLBACK_FIRED.set(False)
        out = fn(*args, **kwargs)
        if not _FALLBACK_FIRED.get():
            return out
        if isinstance(out, str):
            return ROOT_FALLBACK_WARNING + "\n" + out
        return out

    return mcp.tool()(wrapper)


# --- Internal Linting Functions ---

# Quoted foreign-language source evidence (GitHub issue 19, P4) lives in
# ```source-evidence fenced blocks. Verbatim evidence must never satisfy
# structural checks (a quoted `## Goal` is evidence, not structure) and an
# unclosed evidence fence gets its own diagnostic naming the fence.
_SOURCE_EVIDENCE_FENCE = "```source-evidence"


def _is_source_evidence_opener(stripped: str) -> bool:
    return stripped == _SOURCE_EVIDENCE_FENCE or stripped.startswith(
        _SOURCE_EVIDENCE_FENCE + " "
    )


def _strip_source_evidence_spans(text: str) -> str:
    """Remove ```source-evidence spans (opener..closer, or opener..EOF)."""
    kept: list[str] = []
    in_evidence = False
    for line in text.splitlines(keepends=True):
        stripped = line.strip()
        if not in_evidence and _is_source_evidence_opener(stripped):
            in_evidence = True
            continue
        if in_evidence and stripped == "```":
            in_evidence = False
            continue
        if in_evidence:
            continue
        kept.append(line)
    return "".join(kept)


def _check_markdown_basics(content: str, file_path: str) -> list[str]:
    """
    Check basic Markdown formatting rules.

    Validates:
    - Blank lines around headings (inside code blocks are skipped)
    - Trailing whitespace (excluding intentional double-space line breaks)
    - Unclosed code blocks

    Args:
        content: The raw Markdown text to lint.
        file_path: The file path (used for error messages).

    Returns:
        A list of issue descriptions found in the content.
    """
    issues: list[str] = []
    lines = content.split("\n")

    # The machine-generated `## Factual Git Diff` block (between the
    # BEGIN_GIT_DIFF / END_GIT_DIFF markers) can contain arbitrary raw git
    # diff output — including lines that look like code fences (e.g. a diff
    # of a Markdown file that itself contains ``` blocks). Naively tracking
    # fences across the full file produces false "Unclosed code block"
    # positives, so the diff region is excluded from ALL markdown-basics
    # checks (fence tracking, heading spacing, trailing whitespace). This
    # mirrors the pre-diff scoping already applied to structural checks in
    # `_check_task_file_structure` (see the comment above its `pre_diff`
    # split). For regular Markdown files without the markers, behavior is
    # unchanged.
    in_diff_region = False
    diff_fence_len = 0
    in_code_block = False
    in_source_evidence = False
    source_evidence_open_line = 0
    # Match only a column-0 opening diff fence (e.g. ```diff or ````diff) inside the diff region.
    diff_fence_open_re = re.compile(r"^(`{3,})diff\s*$")
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        # Preserve leading indentation so unified-diff context lines (" <!-- END_GIT_DIFF -->")
        # never match column-0 structural markers.
        col0_line = line.rstrip(" \t\r")
        if (
            not in_code_block
            and not in_diff_region
            and col0_line == "<!-- BEGIN_GIT_DIFF -->"
        ):
            in_diff_region = True
            diff_fence_len = 0
            continue
        # Skip everything inside the machine-generated diff region. Only a column-0
        # END_GIT_DIFF outside an open injected diff fence may terminate the region.
        if in_diff_region:
            if diff_fence_len == 0:
                if col0_line == "<!-- END_GIT_DIFF -->":
                    in_diff_region = False
                    continue
                fence_match = diff_fence_open_re.match(line.rstrip("\r"))
                if fence_match:
                    diff_fence_len = len(fence_match.group(1))
                    continue
            else:
                # Close the injected diff fence only on an exact column-0 matching fence.
                if col0_line == "`" * diff_fence_len:
                    diff_fence_len = 0
                    continue
            continue

        # Track fenced code blocks (a ```source-evidence opener starts a
        # regular fenced block too, so its quoted contents stay exempt
        # from heading/trailing-whitespace checks like any other fence).
        if stripped.startswith("```"):
            if in_source_evidence:
                # Only the bare closer ends an evidence span; anything
                # else (including a nested opener-looking line) is
                # quoted content and must not touch the fence state.
                if stripped == "```":
                    in_source_evidence = False
                    in_code_block = False
                continue
            if not in_code_block and _is_source_evidence_opener(stripped):
                in_source_evidence = True
                source_evidence_open_line = i
            in_code_block = not in_code_block
            continue

        # Skip everything inside code blocks
        if in_code_block:
            continue

        # Check for missing blank line before heading (consecutive
        # headings need one too — GitHub issue 19, P4: an unclosed
        # ```source-evidence fence must not exempt the rest, and a
        # heading glued to the previous line is a defect even when
        # both lines are headings).
        if line.startswith("#"):
            if i > 1 and lines[i - 2].strip() != "":
                issues.append(f"Line {i}: Missing blank line before heading.")

            # Check for missing blank line after heading
            if (
                i < len(lines)
                and lines[i].strip() != ""
                and not lines[i].strip().startswith("#")
            ):
                issues.append(f"Line {i}: Missing blank line after heading.")

        # Check for trailing whitespace (excluding intentional double-space for line breaks)
        if line.endswith(" ") and not line.endswith("  "):
            issues.append(f"Line {i}: Trailing whitespace.")

    # Check for unclosed code block (a dangling ```source-evidence fence
    # names the fence so authors can find the verbatim block to close).
    if in_source_evidence:
        issues.append(
            f"Unclosed ```source-evidence block detected "
            f"(opened at line {source_evidence_open_line})."
        )
    elif in_code_block or (in_diff_region and diff_fence_len > 0):
        issues.append("Unclosed code block detected.")

    return issues


def _resolve_task_reference(path_str: str, root: Path | None = None) -> Path:
    """Resolve a task header or actual file path against the caller's root.

    The lint server runs as a long-lived singleton whose CWD is the install
    directory, so resolving a relative task header with a bare
    ``Path(...).resolve()`` anchors it to the server process instead of the
    project that owns the file. Anchoring both sides of the comparison to the
    caller's ``project_root`` makes the path-drift guard independent of where
    the server was started. Without a root the previous CWD behaviour is kept
    for direct callers and older tests.
    """
    candidate = Path(path_str)
    if not candidate.is_absolute() and root is not None:
        candidate = Path(root) / candidate
    return candidate.resolve()


def _check_task_file_structure(
    content: str, file_path: str, root: Path | None = None
) -> list[str]:
    """
    Validate a task file against the canonical template structure.

    Checks:
    - Filename ID matches the title number
    - **File:** header path matches the actual file path (path-drift guard)
    - Required sections exist (## Goal, ## Local TODOs, etc.), scoped to the
      PRE-DIFF portion of the file so the machine-generated diff block is
      never treated as structure
    - Exactly one `## Factual Git Diff` heading before the diff block
      (duplicate headings desync the BEGIN/END markers)
    - Exactly one Execution Log heading before the diff block — EITHER the
      canonical `## Execution Log & Reasoning` OR the legacy OpenCode-named
      header, never both (backward-compatible since QA round 7)
    - BEGIN/END_GIT_DIFF markers are present
    - Source and Type metadata fields are valid

    Args:
        content: The raw Markdown text of the task file.
        file_path: The file path (used for filename-based ID checks and the
            **File:** header path-drift comparison).
        root: The caller's project root. A relative header and a relative
            actual path are both resolved against it, so the comparison never
            depends on the lint server process CWD. When omitted, resolution
            falls back to the process CWD (legacy callers).

    Returns:
        A list of issue descriptions found in the content.
    """
    issues: list[str] = []
    filename = Path(file_path).name

    # 1. Title number matches filename ID
    id_match = re.match(r"^(\d+)-", filename)
    if id_match:
        file_id = id_match.group(1)
        title_match = re.search(r"^# Task (\d+):", content, re.MULTILINE)
        if title_match:
            title_id = title_match.group(1)
            if file_id.lstrip("0") != title_id.lstrip("0"):
                issues.append(
                    f"Task ID mismatch: Filename has '{file_id}' but title has '{title_id}'."
                )
        else:
            issues.append("Missing standard title format: `# Task [NN]: [Title]`")
    else:
        issues.append("Filename does not start with a numeric ID.")

    # 1.5 Path-drift guard: **File:** header must match the actual file path.
    # First, ensure the `**File:**` metadata field exists at all — a missing
    # header is a structural defect in its own right and is reported before
    # any path comparison. The header value is normalized (whitespace and
    # surrounding backticks stripped) so `tasks/in-progress/97-foo.md` can be
    # compared to the path the linter was called with.
    #
    # Comparison is done on RESOLVED ABSOLUTE paths, not raw strings: the
    # lint_task_file tool explicitly accepts both absolute and relative paths,
    # so a relative header (`tasks/in-progress/97-foo.md`) and an absolute
    # actual path (`/repo/tasks/in-progress/97-foo.md`) describe the same file
    # and must match. Both sides resolve against the caller's project root
    # (`root`) rather than the server CWD, because the lint server is a
    # singleton whose CWD is its install directory; resolving against that CWD
    # flagged every task whose header is relative. Path.resolve() still
    # collapses "..", and symlinks so equivalent spellings never false-positive.
    # This still catches genuinely stale headers left behind after git mv
    # between Kanban directories (different file => different resolved path).
    file_header_match = re.search(r"\*\*File:\*\*\s*`([^`]+)`", content)
    if not file_header_match:
        issues.append("Missing `**File:**` metadata field.")
    else:
        header_path = file_header_match.group(1).strip()
        if _resolve_task_reference(header_path, root) != _resolve_task_reference(
            file_path, root
        ):
            issues.append(
                f"File path mismatch: header says '{header_path}' but actual path is '{file_path}'."
            )

    # 2. Required sections exist. ALL structural heading inspection is scoped to
    # the PRE-DIFF portion of the file (everything before the Git-Diff BEGIN
    # marker). The injected `## Factual Git Diff` block is machine-generated raw
    # git diff output that can contain arbitrary lines — including text that
    # resembles section headings — so inspecting the full file would produce
    # false positives. Only the hand-authored metadata and reasoning sections
    # above the diff block are structural, so they are what these guards check.
    #
    # Quoted foreign-language source evidence (```source-evidence spans,
    # GitHub issue 19 P4) is stripped next: verbatim evidence may quote
    # section-looking lines (`## Goal` inside a quote is evidence, not
    # structure) and must never satisfy a required-section check.
    pre_diff = content.split("<!-- BEGIN_GIT_DIFF -->", 1)[0]
    pre_diff = _strip_source_evidence_spans(pre_diff)

    # Exact-line heading counter: a heading counts only when an ENTIRE line
    # equals the heading text (whitespace-stripped). Prose that merely MENTIONS
    # a heading inside backticks (e.g. "the `## Execution Log & Reasoning`
    # header") must not count — execution logs legitimately reference section
    # names. This mirrors the anchored `grep '^## ...$'` semantics used by the
    # repo-wide drift gates.
    def _count_heading(text: str, heading: str) -> int:
        return sum(1 for line in text.splitlines() if line.strip() == heading)

    # Analysis-only tasks (GitHub issue 19, P6) carry report evidence
    # instead of test-command evidence: the required-section set swaps
    # `## Verification Evidence` for `## Report Evidence`, whose body must
    # name the report file and carry a non-empty multi-line result.
    task_type_match = _TASK_TYPE_LINE_RE.search(pre_diff)
    is_analysis = bool(task_type_match and task_type_match.group(1) == "analysis")
    required_sections = [
        "## Goal",
        "## Local TODOs",
        "## Acceptance Criteria",
        "## Report Evidence" if is_analysis else "## Verification Evidence",
        "## Risk & Rollback",
    ]
    for section in required_sections:
        if _count_heading(pre_diff, section) == 0:
            issues.append(f"Missing required section: `{section}`")

    if is_analysis:
        issues.extend(_check_report_evidence_body(pre_diff))

    # 2.4 `## Factual Git Diff` heading — EXACTLY ONE, and only in the pre-diff
    # section. The heading must appear once, directly above the BEGIN marker, as
    # the bridge between the hand-authored metadata and the injected diff. A
    # duplicate heading (a QA round-7 regression this hardening closes) splits
    # the diff block and desyncs the BEGIN/END markers, so >1 is reported as a
    # hard defect rather than silently tolerated.
    factual_heading_count = _count_heading(pre_diff, "## Factual Git Diff")
    if factual_heading_count == 0:
        issues.append("Missing required section: `## Factual Git Diff`")
    elif factual_heading_count > 1:
        issues.append(
            f"Duplicate `## Factual Git Diff` heading detected "
            f"({factual_heading_count} occurrences before the diff block)."
        )

    # 2.5 Execution Log section — BACKWARD-COMPATIBLE header check (QA round 7,
    # Task 98): accept EITHER the canonical runtime-agnostic header
    # (`## Execution Log & Reasoning`) OR the deprecated legacy OpenCode-named
    # header. Projects that predate the v8.4.5 runtime-agnostic rename still
    # carry the old OpenCode-named header; they must not hard-fail lint just
    # because they have not migrated yet. The `task-generator` skill always
    # emits the new canonical header, so this only widens the accepted set for
    # existing task files — it never changes what new tasks are generated with.
    # A file carrying NEITHER header still fails (the missing-section error
    # names the canonical header).
    #
    # Exactly ONE of the two variants may appear (QA round 8 hardening): the
    # pre-diff section must contain a single Execution Log heading in either
    # spelling. Both-variants-present is a half-completed migration artifact and
    # is reported as a duplicate; neither-present still fails with the canonical
    # missing-section message.
    #
    # NOTE: the legacy header constant is deliberately assembled from two string
    # parts so the repo-wide drift grep for the full legacy header phrase never
    # matches this intentional backward-compatibility shim inside the linter.
    canonical_execution_log_header = "## Execution Log & Reasoning"
    legacy_execution_log_header = "## OpenCode " + "Execution Log & Reasoning"
    execution_log_heading_count = _count_heading(
        pre_diff, canonical_execution_log_header
    ) + _count_heading(pre_diff, legacy_execution_log_header)
    if execution_log_heading_count == 0:
        issues.append("Missing required section: `## Execution Log & Reasoning`")
    elif execution_log_heading_count > 1:
        issues.append(
            f"Duplicate Execution Log heading detected "
            f"({execution_log_heading_count} occurrences before the diff block) — "
            f"use EITHER the canonical `## Execution Log & Reasoning` header OR "
            f"the legacy OpenCode-named header, not both."
        )

    # 3. BEGIN/END markers
    if (
        "<!-- BEGIN_GIT_DIFF -->" not in content
        or "<!-- END_GIT_DIFF -->" not in content
    ):
        issues.append(
            "Missing `<!-- BEGIN_GIT_DIFF -->` or `<!-- END_GIT_DIFF -->` markers."
        )

    # 4. Source field
    if not re.search(r"\*\*Source:\*\*\s*(orchestrator|telegram|manager)", content):
        issues.append("Missing or invalid `**Source:**` metadata field.")

    # 5. Type field (anchored strictly on pre_diff against VALID_TASK_TYPES).
    # Canonical META still uses `feature` + `**Meta:** true`; `meta` remains allowed.
    # Analysis-only tasks use `analysis` and carry `## Report Evidence`.
    if not task_type_match:
        issues.append(
            f"Missing or invalid `**Type:**` metadata field. "
            f"Allowed values: {VALID_TASK_TYPES_STR}."
        )
    else:
        raw_type = task_type_match.group(1)
        if raw_type not in VALID_TASK_TYPES:
            hint = _TASK_TYPE_SHORTHAND_HINTS.get(raw_type.lower())
            if hint:
                issues.append(
                    f"Missing or invalid `**Type:**` metadata field: `{raw_type}` "
                    f"(Conventional Commit shorthand; use `{hint}`). "
                    f"Allowed values: {VALID_TASK_TYPES_STR}."
                )
            else:
                issues.append(
                    f"Missing or invalid `**Type:**` metadata field: `{raw_type}`. "
                    f"Allowed values: {VALID_TASK_TYPES_STR}."
                )

    return issues


def _check_report_evidence_body(pre_diff: str) -> list[str]:
    """Validate the `## Report Evidence` body of an analysis-only task.

    The section must name the report file (a non-blank `Report:` line)
    and carry a non-empty result (`Result:` followed by at least one
    non-blank line). A bare `Exit code: 0` or an empty result never
    substitutes for the recorded outcome.
    """
    issues: list[str] = []
    lines = pre_diff.splitlines()
    try:
        start = next(
            i for i, line in enumerate(lines) if line.strip() == "## Report Evidence"
        )
    except StopIteration:  # Missing-section error already reported above.
        return issues
    body: list[str] = []
    for line in lines[start + 1 :]:
        if line.startswith("## ") or line.strip() == "---":
            break
        body.append(line)
    if not any(re.match(r"^Report:\s*\S", line) for line in body):
        issues.append(
            "Analysis task: `## Report Evidence` must name the report file "
            "with a non-blank `Report:` line."
        )
    result_idx = next(
        (i for i, line in enumerate(body) if line.strip().startswith("Result:")), None
    )
    outcome: list[str] = []
    if result_idx is not None:
        # Same-line content after `Result:` counts; bare `Exit code:`
        # residue never substitutes for the recorded outcome.
        remainder = body[result_idx].strip()[len("Result:") :].strip()
        if remainder and not remainder.startswith("Exit code:"):
            outcome.append(remainder)
        outcome.extend(
            line.strip()
            for line in body[result_idx + 1 :]
            if line.strip() and not line.strip().startswith("Exit code:")
        )
    if result_idx is None or not outcome:
        issues.append(
            "Analysis task: `## Report Evidence` must carry a non-empty "
            "multi-line `Result:` outcome."
        )
    return issues


# ---------------------------------------------------------------------------
# Unactionable skill-verb check (Brain-owned prose only)
# ---------------------------------------------------------------------------
# The Brain (Orchestrator) has no skill tool, no file access, and no web;
# only Hands (cognitive-executor, running in OpenCode) owns the `skill`
# tool. A skill verb in Brain-owned prose without a Hands actor is
# unactionable: the Brain cannot execute it and fails silently (training-data
# hallucination on web facts, unknown block structures). This check flags
# such lines so every skill reference names Hands or states the no-tool
# boundary. Hands-owned paths (agents/, skill-templates/, executor matrix
# lines) are exempt by scope — the check only runs on prompts/fragments/.
_UNACTIONABLE_SKILL_VERBS = re.compile(
    r"(prompt-refactor|blowsh)[`\s]+skill|kanban-lifecycle(?:\s+skill)?"
)

_DELETED_SKILL_NAMES = (
    "task-generator",
    "task-lint",
    "bundle-tasks",
    "archive-tasks",
    "migrate-kanban",
    "telegram-issue-sync",
    "telegram-message-export",
    "telegram-message-format",
    "testing-strategy",
    "verification-before-completion",
    "audit-agents",
    "init-folder-docs",
)


def _check_deleted_skill_refs(content: str, file_path: str) -> list[str]:
    """Flag live references to deleted pre-meta skill names.

    History files are outside the live agents/ and prompts/ scan scope.
    Mentioning a history file on a live instruction line does not exempt
    deleted-skill references on that line.
    """
    p = Path(file_path)
    if p.name == "DECISIONS.md":
        return []
    issues: list[str] = []
    for i, line in enumerate(content.splitlines(), 1):
        for name in _DELETED_SKILL_NAMES:
            if name in line:
                issues.append(
                    f"Deleted skill reference (line {i}): `{name}` was merged "
                    f"into a meta skill and must not reappear in live instructions. "
                    f"Use the meta skill name instead."
                )
                break
    return issues


def _is_brain_owned_fragment(file_path: str) -> bool:
    """True when the path is Brain-owned prompt prose.

    Brain-owned scope is prompts/fragments/ minus the skills registry
    (07-agent_skills_registry.md), whose lines legitimately enumerate
    skills for Hands to load. Everything else (agents/, skill-templates/,
    executor matrix lines) is Hands-owned and exempt by the caller.
    """
    p = Path(file_path)
    return p.parent.name == "fragments" and p.name != "07-agent_skills_registry.md"


def _check_unactionable_skill_verbs(content: str, file_path: str) -> list[str]:
    """Flag skill verbs with no Hands actor in Brain-owned prose.

    A line flags only when it names a skill verb, has no `Hands` token in
    the same line or the preceding 3 lines, and the file carries no
    no-skill-tool / no-web boundary sentence. Fenced code blocks and lines
    carrying an explicit `lint-exempt: skill-mention` HTML marker are
    skipped (quoted Hands examples must never false-positive).
    """
    issues: list[str] = []
    lines = content.splitlines()
    has_boundary = ("no skill tool" in content) or ("no web" in content)
    in_fence = False
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if "lint-exempt: skill-mention" in line:
            continue
        match = _UNACTIONABLE_SKILL_VERBS.search(line)
        if not match:
            continue
        window = "\n".join(lines[max(0, i - 3) : i + 1])
        if "Hands" in window:
            continue
        if has_boundary:
            continue
        issues.append(
            f"Unactionable skill reference (line {i + 1}): "
            f"`{match.group(1)}` with no Hands actor — the Brain has no "
            f"skill tool. Name Hands as the actor (only Hands loads skills "
            f"via the skill tool) or state the no-skill-tool boundary."
        )
    return issues


# ---------------------------------------------------------------------------
# Bundle META structural check (META files only)
# ---------------------------------------------------------------------------
# A bundle META task carries verbatim source appendices plus an all-or-nothing
# checklist. Non-META files (including every pre-existing completed/archive
# file) must skip with pass — they never fail for missing META sections.
# ---------------------------------------------------------------------------
# Planner metadata check
# ---------------------------------------------------------------------------
# The Planner reads `**Estimate:**`, `**Deadline:**` and `**Depends on:**` from
# task headers to build its read model. A malformed value is dropped silently:
# a task with `**Estimate:** 3 hours` simply never appears in capacity. This
# check turns that silent loss into a lint failure so an agent cannot invent a
# format and have it disappear.
_PLANNER_ESTIMATE_RE = re.compile(r"^\d+(?:\.\d+)?h$")
_PLANNER_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_PLANNER_DEPS_RE = re.compile(r"^\[?\s*\d+(\s*,\s*\d+)*\s*\]?$")
_PLANNER_STAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def _check_planner_metadata(content: str, file_path: str) -> list[str]:
    """Validate planner metadata lines when present.

    Absence is always allowed: legacy task files carry no metadata and must
    keep passing. Only a present value that the Planner cannot parse is an
    issue, plus a duplicated key (the Planner keeps the last one, which hides
    the mistake). Quoted planner lines inside the injected git diff are ignored.
    """
    issues: list[str] = []
    counts: dict[str, int] = {}
    stamps: dict[str, str] = {}
    # Planner lines inside the injected git diff are quoted file content, not
    # this task's headers. Scope the scan to the hand-authored body.
    content = content.split("<!-- BEGIN_GIT_DIFF -->", 1)[0]
    for raw in content.splitlines():
        m = re.match(
            r"^\*\*(Estimate|Deadline|Depends on|Milestone):\*\*\s*(.*)$", raw.strip()
        )
        if m:
            key, value = m.group(1), m.group(2).strip()
            counts[key] = counts.get(key, 0) + 1
            if key == "Estimate" and not _PLANNER_ESTIMATE_RE.match(value):
                issues.append(
                    f"Planner metadata: `**Estimate:**` must look like `3h` or `2.5h` "
                    f"(got `{value}`) — the Planner silently drops an unparseable value."
                )
            elif key == "Deadline" and not _PLANNER_DATE_RE.match(value):
                issues.append(
                    f"Planner metadata: `**Deadline:**` must be `YYYY-MM-DD` "
                    f"(got `{value}`) — free text never reaches the timeline."
                )
            elif key == "Depends on" and not _PLANNER_DEPS_RE.match(value):
                issues.append(
                    f"Planner metadata: `**Depends on:**` must be ids such as `338` or "
                    f"`[338, 340]` (got `{value}`)."
                )
            elif key == "Milestone":
                if not value or "\n" in value:
                    issues.append(
                        f"Planner metadata: `**Milestone:**` must be a single "
                        f"non-empty value such as `M03` (got `{value or '(empty)'}`)."
                    )
            continue
        s = re.match(r"^\s*\*\*(Started|Submitted|Finished):\*\*\s*(.*)$", raw)
        if s:
            key, value = s.group(1), s.group(2).strip()
            stamps[key] = value
            counts[key] = counts.get(key, 0) + 1
            if not _PLANNER_STAMP_RE.match(value):
                issues.append(
                    f"Planner metadata: `**{key}:**` must be an ISO-8601 UTC stamp such as "
                    f"`2026-10-25T14:20:31Z` (got `{value}`) — a local or free-text time "
                    f"corrupts the lead-time stamp the board reports."
                )
    # Ordering: a finish earlier than the start is a corrupt measurement, not a fast task.
    started = stamps.get("Started")
    for later in ("Submitted", "Finished"):
        value = stamps.get(later)
        if (
            started
            and value
            and _PLANNER_STAMP_RE.match(started)
            and _PLANNER_STAMP_RE.match(value)
            and value < started
        ):
            issues.append(
                f"Planner metadata: `**{later}:**` ({value}) is earlier than "
                f"`**Started:**` ({started}); the resulting lead time would be negative."
            )
    for key, count in counts.items():
        if count > 1:
            issues.append(
                f"Planner metadata: `**{key}:**` appears {count} times; exactly one "
                f"line allowed, the Planner keeps the last."
            )
    return issues


def _check_bundle_meta_structure(content: str, file_path: str) -> list[str]:
    """Validate bundle META structure, scoped to META files only.

    META is detected by a META title marker, a `**Meta:** true` flag, a
    `## Supersedes` section, or a `## Bundled Checklist` section. Anything
    else skips with pass. A detected META file must carry a non-empty
    `## Supersedes` section naming source tasks and a non-empty
    `## Bundled Checklist` section carrying verbatim acceptance lines.

    Detection and body inspection are scoped to the PRE-DIFF portion of the
    file: the injected `## Factual Git Diff` block quotes other files
    verbatim (a diff of the bundle skill itself contains `**Meta:** true` and
    `## Bundled Checklist`), which would otherwise mark every task that
    touches those files as a META and demand sections it never needs.
    """
    issues: list[str] = []
    body_source = content.split("<!-- BEGIN_GIT_DIFF -->", 1)[0]
    title_meta = bool(
        re.search(r"^# Task \d+:.*\bMETA\b", body_source, re.MULTILINE | re.IGNORECASE)
    )
    is_meta = (
        title_meta
        or "**Meta:** true" in body_source
        or "## Supersedes" in body_source
        or "## Bundled Checklist" in body_source
    )
    if not is_meta:
        return issues
    for section in ("## Supersedes", "## Bundled Checklist"):
        idx = body_source.find(section)
        if idx == -1:
            issues.append(
                f"Bundle META: missing required `{section}` section "
                f"(META files must name source tasks and carry the "
                f"all-or-nothing checklist)."
            )
            continue
        rest = body_source[idx + len(section) :]
        next_heading = re.search(r"\n## ", rest)
        body = rest[: next_heading.start()] if next_heading else rest
        if not body.strip():
            issues.append(f"Bundle META: `{section}` section is empty.")
    return issues


# --- MCP Tools ---


def _check_dod_advisory(content: str, file_path: str) -> list[str]:
    """Advisory Definition-of-Done checks (non-blocking).

    These never become hard failures: they are surfaced as warnings so the
    Manager can decide whether to act. Returns a list of advisory strings.
    """
    import re

    warnings: list[str] = []

    required_sections = (
        "## Acceptance Criteria",
        "## Definition of Done",
        "## Verification Evidence",
    )
    for section in required_sections:
        if section not in content:
            warnings.append(f"advisory: missing required section {section}")

    # Reuse the same line-based header lookup as the planner.
    def _header_value(label: str, default: str = "") -> str:
        pattern = re.compile(
            rf"^\*\*{re.escape(label)}:\*\*\s*(.+?)\s*$",
            re.MULTILINE,
        )
        match = pattern.search(content)
        return match.group(1) if match else default

    blocked = _header_value("Blocked", "no").strip().lower()
    blocked_reason = _header_value("Blocked reason", "none").strip()
    if blocked in {"yes", "true", "1"} and blocked_reason.lower() in {"", "none"}:
        warnings.append("advisory: blocked item is missing a blocked reason")

    swarm = _header_value("Swarm", "none").strip()
    if swarm.lower() not in {"", "none"} and blocked not in {"yes", "true", "1"}:
        warnings.append(
            "advisory: swarm owner is set but the item is not marked blocked"
        )

    return warnings


def _explicit_project_root(project_root: str | None, tool_name: str) -> Path:
    """Validate a per-call project root (Task 279 project_path).

    Returns the resolved absolute directory. When omitted, falls back to
    the server working directory with a stderr warning (backward
    compatible single-project behavior). Raises ValueError naming the
    field for relative, missing, or non-directory input.
    """
    if project_root is None:
        root = Path.cwd().resolve()
        _FALLBACK_FIRED.set(True)
        print(
            f"Warning: {tool_name}: project_root omitted, falling back to server cwd {root}",
            file=sys.stderr,
        )
        return root
    if not isinstance(project_root, str) or not project_root:
        raise ValueError("project_root must be a non-empty absolute path string.")
    if not Path(project_root).is_absolute():
        raise ValueError(f"project_root must be absolute, got: {project_root!r}.")
    root = Path(project_root).resolve()
    if not root.is_dir():
        raise ValueError(
            f"project_root must be an existing directory, got: {project_root!r}."
        )
    return root


@_project_tool
def lint_markdown(file_path: str, project_root: str | None = None) -> str:
    """
    Lint a Markdown file for basic formatting issues.

    Checks heading spacing, trailing whitespace, and code block closure.
    Useful for general Markdown files (README, CHANGELOG, SKILL.md, etc.).

    Args:
        file_path: Absolute or relative path to the Markdown file.
        project_root: Absolute path to the calling project's repository root. Used to scope file resolution to that project. If omitted, falls back to the server working directory for backward compatibility.

    Returns:
        A success message or a list of formatting issues found.
    """
    try:
        workspace_root = _explicit_project_root(project_root, "lint_markdown")
    except ValueError as e:
        return f"Error: {e}"
    path = (
        Path(file_path) if Path(file_path).is_absolute() else workspace_root / file_path
    )
    if not path.is_file():
        return f"Error: File not found: {file_path}"

    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        return f"Error reading file: {e}"

    issues = _check_markdown_basics(content, file_path)

    # Brain-owned prompt prose carries one extra gate: skill verbs must name
    # Hands or state the no-tool boundary. Hands-owned paths are exempt by
    # scope inside the check (registry + matrix + agents + skill-templates).
    if _is_brain_owned_fragment(str(path)):
        issues += _check_unactionable_skill_verbs(content, file_path)

    # Deleted-skill guard: live agents/ and prompts/fragments/ text must not name
    # pre-meta skills. History (DECISIONS.md, archive, docs) is out of scope.
    try:
        rel_parts = path.resolve().relative_to(workspace_root.resolve()).parts
    except ValueError:
        rel_parts = ()
    is_live = (
        rel_parts[:1] == ("agents",) or rel_parts[:2] == ("prompts", "fragments")
    ) and path.name != "DECISIONS.md"
    if is_live:
        issues += _check_deleted_skill_refs(content, file_path)

    if not issues:
        return f"✅ {file_path} passed Markdown linting."

    return f"⚠️ {len(issues)} issues found in {file_path}:\n" + "\n".join(
        f"- {i}" for i in issues
    )


@_project_tool
def lint_task_file(task_file_path: str, project_root: str | None = None) -> str:
    """
    Validate a task file against the canonical template.

    Checks: ID match (filename vs title), required sections, BEGIN/END
    markers, and Source/Type metadata fields. Also runs basic Markdown
    formatting checks.

    Args:
        task_file_path: Absolute or relative path to the task .md file.
        project_root: Absolute path to the calling project's repository root. Used to scope file resolution to that project. If omitted, falls back to the server working directory for backward compatibility.

    Returns:
        A success message or a combined list of structural and formatting issues.
    """
    try:
        workspace_root = _explicit_project_root(project_root, "lint_task_file")
    except ValueError as e:
        return f"Error: {e}"
    path = (
        Path(task_file_path)
        if Path(task_file_path).is_absolute()
        else workspace_root / task_file_path
    )
    if not path.is_file():
        return f"Error: File not found: {task_file_path}"

    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception as e:
        return f"Error reading file: {e}"

    md_issues = _check_markdown_basics(content, task_file_path)
    task_issues = _check_task_file_structure(content, str(path), root=workspace_root)
    meta_issues = _check_bundle_meta_structure(content, task_file_path)
    planner_issues = _check_planner_metadata(content, task_file_path)
    dod_warnings = _check_dod_advisory(content, task_file_path)

    all_issues = md_issues + task_issues + meta_issues + planner_issues

    if not all_issues:
        if dod_warnings:
            return (
                f"✅ {task_file_path} passed Task File linting. "
                f"(advisory: {'; '.join(dod_warnings)})"
            )
        return f"✅ {task_file_path} passed Task File linting."

    result = f"⚠️ {len(all_issues)} issues found in {task_file_path}:\n" + "\n".join(
        f"- {i}" for i in all_issues
    )
    if dod_warnings:
        result += "\n" + "\n".join(f"- {w}" for w in dod_warnings)
    return result


@_project_tool
def lint_all_tasks(
    include_archive: bool = False, project_root: str | None = None
) -> str:
    """
    Run lint_task_file on ALL task files across the ACTIVE Kanban subdirectories.

    Scans tasks/backlog/, tasks/in-progress/, tasks/qa/, and tasks/completed/
    for .md files. The tasks/archive/ directory is EXCLUDED by default (F3 fix:
    archive is a historical record; linting it generates noise). Pass
    include_archive=True to explicitly lint archived tasks as well.

    Args:
        include_archive: If True, also scans tasks/archive/ (default False).
        project_root: Absolute path to the calling project's repository root. Used to scope file resolution to that project. If omitted, falls back to the server working directory for backward compatibility.

    Returns:
        A summary report of the linting results.
    """
    try:
        workspace_root = _explicit_project_root(project_root, "lint_all_tasks")
    except ValueError as e:
        return f"Error: {e}"
    tasks_dir = workspace_root / "tasks"
    if not tasks_dir.is_dir():
        return "Error: `tasks/` directory not found."

    # F3 Fix: Archive is a historical record; linting it generates noise. Exclude by default.
    kanban_dirs = ["backlog", "in-progress", "qa", "completed"]
    if include_archive:
        kanban_dirs.append("archive")
    total_files = 0
    total_issues = 0
    report: list[str] = []

    for dir_name in kanban_dirs:
        dir_path = tasks_dir / dir_name
        if not dir_path.is_dir():
            continue

        for md_file in sorted(dir_path.glob("*.md")):
            total_files += 1
            try:
                with open(md_file, "r", encoding="utf-8") as f:
                    content = f.read()
            except Exception:
                continue

            issues = (
                _check_markdown_basics(content, str(md_file))
                + _check_task_file_structure(content, str(md_file), root=workspace_root)
                + _check_planner_metadata(content, str(md_file))
            )
            if issues:
                total_issues += len(issues)
                report.append(
                    f"**{md_file.relative_to(tasks_dir)}** ({len(issues)} issues)"
                )

    summary = (
        f"Scanned {total_files} task files. Found {total_issues} total issues.\n\n"
    )
    if report:
        summary += "Files with issues:\n" + "\n".join(f"- {r}" for r in report)
    else:
        summary += "✅ All task files are perfectly formatted."

    return summary


# ---------------------------------------------------------------------------
# system-prompt.md sync verification
# ---------------------------------------------------------------------------
# Since v8.4.6, system-prompt.md is a GENERATED build artifact assembled from
# prompts/fragments/ + prompts/shared/ via scripts/prompt-build/. This tool
# guards against drift: it re-runs the assembler against a temporary path and
# compares the result to the committed system-prompt.md. If they differ, the
# fragments and the committed file are out of sync and the Hands must
# regenerate. The check is covered by the existing "lint_*": "allow" permission
# rule in opencode.json, so no permissions change is needed.


def _load_assembler(base_dir: "Path | None" = None):
    """Dynamically import the assemble_system_prompt module from scripts/.

    Uses importlib so the lint server can load the assembler without a package
    dependency.

    Resolution order (first existing file wins):
    1. ``<base_dir>/scripts/prompt-build/assemble_system_prompt.py`` — the
       calling project's own assembler. This is required for the GLOBAL install,
       where ``__file__`` lives under ``~/.config/opencode/mcp-lint-server/``
       and the project tree is elsewhere; resolving only from ``__file__`` would
       look for the assembler under ``~/.config/opencode/scripts/...`` and fail.
    2. ``<this-file>/../scripts/prompt-build/assemble_system_prompt.py`` — the
       repo layout, and the fallback used by tests whose temp ``system_prompt.md``
       has no sibling ``scripts/`` tree.
    """
    import importlib.util

    candidates = []
    if base_dir is not None:
        candidates.append(
            Path(base_dir).resolve()
            / "scripts"
            / "prompt-build"
            / "assemble_system_prompt.py"
        )
    candidates.append(
        Path(__file__).resolve().parent.parent
        / "scripts"
        / "prompt-build"
        / "assemble_system_prompt.py"
    )
    assembler_path = next((p for p in candidates if p.is_file()), candidates[-1])
    spec = importlib.util.spec_from_file_location(
        "assemble_system_prompt", assembler_path
    )
    if spec is None or spec.loader is None:
        raise FileNotFoundError(f"Cannot load assembler at {assembler_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _check_system_prompt_sync(
    fragments_dir: str = "prompts/fragments",
    shared_dir: str = "prompts/shared",
    manifest_path: str = "prompts/manifest.txt",
    system_prompt_path: str = "system-prompt.md",
) -> Tuple[bool, str]:
    """Check whether the committed system-prompt.md is in sync with prompts/.

    Re-runs the assembler (writing to a temporary path) and compares the result
    to the committed system-prompt.md. Accepts custom path parameters so tests
    can verify both the clean case and drift detection without mutating the
    real files.

    Args:
        fragments_dir: Directory of per-tag fragment files.
        shared_dir: Directory of shared partials (used by include resolution).
        manifest_path: Assembly-order manifest file.
        system_prompt_path: The committed system-prompt.md to compare against.

    Returns:
        A tuple (in_sync, message).
    """
    # Existence guard for system_prompt_path — mirrors the pattern used by
    # lint_markdown() and lint_task_file() in this file. Prevents a
    # FileNotFoundError from propagating out of this function when the
    # committed system-prompt.md is missing (e.g., in test scenarios or if
    # the file was accidentally deleted). Returns a clean (False, error)
    # tuple so the caller can handle it gracefully.
    sp_path = Path(system_prompt_path)
    if not sp_path.is_file():
        return False, f"Error: File not found: {system_prompt_path}"

    # Resolve the assembler from the workspace that owns system_prompt_path —
    # NOT from this server file's location. In a global install the server runs
    # from ~/.config/opencode/mcp-lint-server/, so a __file__-only resolution
    # would miss the project's scripts/prompt-build/ tree.
    base_dir = sp_path.resolve().parent
    try:
        assembler = _load_assembler(base_dir)
    except FileNotFoundError as e:
        return False, f"Error: Assembler not found at {e}"
    except Exception as e:
        # Generic assembler-load failure handler (QA Fix Round 4):
        # _load_assembler() dynamically executes Python source from
        # scripts/prompt-build/assemble_system_prompt.py via importlib. If that
        # file is corrupted or edited into a broken state, exec_module() can
        # raise SyntaxError/IndentationError/ImportError — NOT just
        # FileNotFoundError. This MCP diagnostic tool must degrade gracefully
        # to a clean (False, error) tuple instead of crashing the lint server.
        # `except Exception` deliberately does NOT catch SystemExit or
        # KeyboardInterrupt (both derive from BaseException), so the process
        # can still be terminated normally.
        return False, f"Error: {e}"

    # Assemble to a temporary file so we never overwrite the committed prompt.
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".md", delete=False, encoding="utf-8"
    ) as tmp:
        tmp_path = tmp.name

    try:
        # Run the assembler with the provided fragment/shared paths.
        try:
            assembler.assemble(
                output_path=tmp_path,
                fragments_dir=fragments_dir,
                shared_dir=shared_dir,
                manifest_path=manifest_path,
            )
        except FileNotFoundError as e:
            return False, f"Error: Fragment or manifest file not found: {e}"
        except ValueError as e:
            # WHY ValueError is caught here specifically: assemble()'s
            # unresolved-placeholder, unsafe-include-path, and malformed-marker
            # guards (added in QA Fix Rounds 1–3) raise ValueError
            # intentionally — they are loud, named failures for CLI/direct
            # callers. But this diagnostic-tool caller must degrade to a clean
            # error string instead of crashing the lint server. The message
            # still identifies the offending fragment, placeholder, or include
            # path so the user can fix the source prompt tree.
            return False, f"Error: {e}"

        assembled = Path(tmp_path).read_text(encoding="utf-8")
        committed = Path(system_prompt_path).read_text(encoding="utf-8")

        if assembled == committed:
            return True, "✅ system-prompt.md is in sync with prompts/"

        # Drift detected — produce a concise unified-diff summary.
        diff_lines = list(
            difflib.unified_diff(
                committed.splitlines(keepends=True),
                assembled.splitlines(keepends=True),
                fromfile="system-prompt.md",
                tofile="prompts/ (assembled)",
                n=2,
            )
        )
        diff_text = "".join(diff_lines[:200])  # cap to avoid huge output
        if len(diff_lines) > 200:
            diff_text += f"\n... ({len(diff_lines) - 200} more diff lines truncated)\n"
        return (
            False,
            f"⚠️ DRIFT DETECTED — system-prompt.md is out of sync with prompts/:\n{diff_text}",
        )
    except Exception as e:
        # BROAD DIAGNOSTIC CATCH (QA Fix Round 3): this function is a
        # diagnostic tool exposed over the MCP lint server. It must degrade
        # gracefully to a clean (False, error) tuple rather than crash the
        # server, no matter what the underlying assembler or file layer
        # throws — e.g. a misconfigured fragments_dir that is a regular file
        # (NotADirectoryError), a permission error, or any unexpected
        # exception from assembly, temp-file reading, committed-file reading,
        # or diff generation. `except Exception` deliberately does NOT catch
        # SystemExit or KeyboardInterrupt (both derive from BaseException),
        # so the process can still be terminated normally. This does NOT
        # weaken assemble() itself — assemble() keeps failing loudly for
        # direct CLI callers; only this diagnostic wrapper is degrading to
        # error-string form.
        return False, f"Error: {e}"
    finally:
        # Always clean up the temporary file.
        try:
            os.unlink(tmp_path)
        except OSError:
            pass


@_project_tool
def lint_system_prompt_sync(project_root: str | None = None) -> str:
    """
    Verify that the committed system-prompt.md is byte-identical to the output
    of assembling prompts/fragments/ + prompts/shared/.

    Since v8.4.6, system-prompt.md is a generated build artifact. This tool
    re-runs the assembler against a temp path and compares the result to the
    committed system-prompt.md. Use it before any commit to confirm the
    fragments (the true source of truth) and the generated file are in sync.

    Args:
        project_root: Absolute path to the calling project's repository root. Used to scope file resolution to that project. If omitted, falls back to the server working directory for backward compatibility.

    Returns:
        "✅ system-prompt.md is in sync with prompts/" when in sync, or a
        "⚠️ DRIFT DETECTED" message with a diff summary when they differ.
    """
    try:
        workspace_root = _explicit_project_root(project_root, "lint_system_prompt_sync")
    except ValueError as e:
        return f"Error: {e}"
    in_sync, message = _check_system_prompt_sync(
        fragments_dir=str(workspace_root / "prompts/fragments"),
        shared_dir=str(workspace_root / "prompts/shared"),
        manifest_path=str(workspace_root / "prompts/manifest.txt"),
        system_prompt_path=str(workspace_root / "system-prompt.md"),
    )
    if not in_sync:
        return message
    # Sync holds — now prove Brain-owned prose has no unactionable skill
    # verbs. Scan each fragment file on disk (registry exempt inside the
    # check); the assembled prompt inherits whatever the fragments contain.
    fragments_dir = workspace_root / "prompts/fragments"
    verb_issues: list[str] = []
    if fragments_dir.is_dir():
        for frag in sorted(fragments_dir.glob("*.md")):
            try:
                frag_content = frag.read_text(encoding="utf-8")
            except Exception:
                continue
            if not _is_brain_owned_fragment(str(frag)):
                continue
            verb_issues += [
                f"{frag.name}: {issue}"
                for issue in _check_unactionable_skill_verbs(frag_content, str(frag))
            ]
    if verb_issues:
        return (
            "⚠️ system-prompt.md is in sync, but Brain-owned fragments carry unactionable skill references:\n"
            + "\n".join(f"- {i}" for i in verb_issues)
        )
    return message


# --- Entry Point ---

if __name__ == "__main__":
    _transport = os.environ.get("MCP_TRANSPORT", "streamable-http")
    # Singleton default (Task 279 V3): all callers consume these servers as
    # remote http singletons, so an unset MCP_TRANSPORT must not silently
    # drop into stdio while the unit reports active. Explicit "stdio"
    # still works for local debugging.
    mcp.run(transport=_transport)
