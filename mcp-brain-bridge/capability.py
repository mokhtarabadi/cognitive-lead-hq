# Sibling Docs: mcp-brain-bridge/README.md | Decisions: mcp-brain-bridge/DECISIONS.md
"""Capability preflight for mcp-brain-bridge (GitHub issue 16).

Stdlib-only, mirroring ``loop_guard``: importable without the MCP
runtime so unit tests stay offline.

A capability manifest maps every tool a turn references to exactly one
of three statuses — no silent fourth state:

- ``AVAILABLE`` — the Hands toolset provides it.
- ``UNAVAILABLE_REQUIRED`` — missing AND required: approval-sensitive
  work must stop (never silently skip) and emit the relay block.
- ``UNAVAILABLE_OPTIONAL`` — missing but not required: noted, skipped
  openly.

Availability registry grounding (read 2026-09-19): the granted tool
surface is ``opencode.json`` ``permission`` — families
``custom_context_*``, ``project_memory_*``, ``lint_*``, ``blowsh_*``,
``telegram_*``, plus ``brain_turn``, the
context tools (``get_directory_tree``, ``read_source_files``,
``bundle_tasks``), and the native core (``task``, ``skill``,
``todowrite``, ``todoread``, ``read``, ``edit``, ``write``, ``bash``, ``grep``,
``glob``, ``question``), plus the plugin tools the executor's own protocol
names: smart-compact (``compact_context``, ``compact_stats``,
``read_omitted_content``) and the goal plugin (``goal_set``,
``goal_block``, ``goal_evidence``, ``goal_complete``, ``goal_resume``).

Those plugin tools were missing until 2026-11-10, which made the manifest
report a tool the agent is told to call as ``UNAVAILABLE_OPTIONAL`` — the
quietest way to teach an agent to skip it. ``todoread`` was the same
oversight against its ``todowrite`` pair.

``question`` was previously listed in ``KNOWN_UNAVAILABLE``. The cause
was not a missing tool: OpenCode ships ``question`` as a built-in, but
its primary agents receive an explicit ``question: allow`` that
overrides the base ``question: deny``, and a custom primary agent
inherits only the deny. The agent definition now grants it explicitly
(``agents/cognitive-executor.md`` frontmatter, ``permission: question:
allow``), so ``question`` is part of the granted surface and
``KNOWN_UNAVAILABLE`` is empty. Note the granted surface is the
resolved agent toolset, not the ``opencode.json`` key list alone:
``todowrite``, ``webfetch`` and ``websearch`` are absent from that
block yet ARE granted. Unknown names still fail closed
(``UNAVAILABLE_REQUIRED`` when required); the caller ``available`` /
``unavailable`` overrides are the documented escape hatch.
"""

from __future__ import annotations

from typing import Iterable, Mapping, Optional

STATUSES = (
    "AVAILABLE",
    "UNAVAILABLE_REQUIRED",
    "UNAVAILABLE_OPTIONAL",
)

# Wildcard families granted in opencode.json `permission`.
AVAILABLE_FAMILIES = (
    "custom_context_",
    "project_memory_",
    "lint_",
    "blowsh_",
    "telegram_",
    "browser_",
)

# Exact tool names outside those families: the bridge itself,
# the context tools, and the native core.
AVAILABLE_EXACT = frozenset(
    {
        "brain_turn",
        "get_directory_tree",
        "read_source_files",
        "bundle_tasks",
        "task",
        "skill",
        "todowrite",
        "todoread",
        "compact_context",
        "compact_stats",
        "read_omitted_content",
        "goal_set",
        "goal_block",
        "goal_evidence",
        "goal_complete",
        "goal_resume",
        "read",
        "edit",
        "write",
        "bash",
        "grep",
        "glob",
        "question",
        "search_memory",
        "read_memory",
        "store_memory",
        "list_namespaces",
        "rebuild_memory_index",
        "delete_memory",
        "execute",
        "webfetch",
        "websearch",
        "plan_propose",
        "plan_materialize",
        "schedule_tasks",
        "claim_next",
        "plan_status",
        "sprint_stats",
        "qa_budget",
        "milestone_status",
        "sprint_lock",
        "sprint_daily_agenda",
        "sprint_check_daily_quota",
    }
)

# Tools referenced by live prompts/skills but absent from the granted
# toolset (see module docstring). Listed explicitly so the manifest can
# name them instead of failing open on unknown names. Empty since
# ``question`` was granted through the cognitive-executor agent's
# permission block.
KNOWN_UNAVAILABLE = frozenset()

# Approval-sensitive stages imply required tools even when the caller
# does not list them: QA always needs the task linter, closure always
# needs the commit path, planning/review always need the bridge.
STAGE_REQUIRED_TOOLS: Mapping[str, tuple[str, ...]] = {
    "plan": ("brain_turn",),
    "implement": (),
    "qa": ("lint_task_file",),
    "review": ("brain_turn",),
    "closure": ("custom_context_commit_and_clean_task",),
    "sprint": ("sprint_daily_agenda",),
    "planner": ("plan_status",),
    "brainstorm": ("brain_turn",),
}

# The single approval rule (reconciles the contradictory handoff lines:
# autonomy "questions ride along" covers informational Q1/Q2 only —
# approval gates below are explicit blocking exceptions, collected
# through the mode-appropriate channel).
_PLAN_APPROVALS = frozenset({"approved", "approved for closure"})
_CLOSURE_APPROVALS = frozenset({"approved for closure", "close task"})


class CapabilityBlockedError(RuntimeError):
    """A required tool is unavailable for this stage."""

    def __init__(self, missing: Iterable[str], stage: Optional[str]) -> None:
        self.missing = tuple(missing)
        self.stage = stage
        names = ", ".join(self.missing)
        super().__init__(
            f"capability preflight: required tool(s) unavailable "
            f"for stage {stage!r}: {names}"
        )


def _is_available(name: str, available: frozenset, unavailable: frozenset) -> bool:
    if name in unavailable:
        return False
    if name in available:
        return True
    if name in KNOWN_UNAVAILABLE:
        return False
    if name in AVAILABLE_EXACT:
        return True
    return any(name.startswith(fam) for fam in AVAILABLE_FAMILIES)


def build_manifest(
    referenced: Iterable[str],
    required: Iterable[str] = (),
    available: Iterable[str] = (),
    unavailable: Iterable[str] = (),
) -> dict:
    """Map each referenced tool to exactly one of ``STATUSES``."""
    required_set = frozenset(required)
    available_set = frozenset(available)
    unavailable_set = frozenset(unavailable)
    manifest: dict = {}
    for name in referenced:
        if _is_available(name, available_set, unavailable_set):
            manifest[name] = "AVAILABLE"
        elif name in required_set:
            manifest[name] = "UNAVAILABLE_REQUIRED"
        else:
            manifest[name] = "UNAVAILABLE_OPTIONAL"
    return manifest


def evaluate(
    referenced: Iterable[str] = (),
    required: Iterable[str] = (),
    stage: Optional[str] = None,
    available: Iterable[str] = (),
    unavailable: Iterable[str] = (),
) -> dict:
    """Build the manifest, merging stage-implied requirements first."""
    refs = list(referenced)
    reqs = list(required)
    if stage is not None:
        for implied in STAGE_REQUIRED_TOOLS.get(stage, ()):
            if implied not in refs:
                refs.append(implied)
            if implied not in reqs:
                reqs.append(implied)
    return build_manifest(refs, reqs, available, unavailable)


def gate(manifest: Mapping[str, str], stage: Optional[str] = None) -> None:
    """Raise ``CapabilityBlockedError`` when a required tool is missing."""
    missing = sorted(
        name for name, status in manifest.items() if status == "UNAVAILABLE_REQUIRED"
    )
    if missing:
        raise CapabilityBlockedError(missing, stage)


def format_relay_block(error: CapabilityBlockedError) -> str:
    """The single relay rule: missing tool → narrow question + answer slot.

    Carries only the missing names, the stage, and the question the
    human must answer. Never carries file content.
    """
    names = ", ".join(error.missing)
    return (
        "[capability-blocked] Required tool(s) unavailable "
        f"for stage {error.stage!r}: {names}.\n"
        f"Question: how should this turn proceed without {names} "
        f"(provide an alternative tool, defer the step, or abort)?\n"
        "Answer slot: <manager answer here — the Hands resumes from it>."
    )


def is_approval(text: object, gate_name: object) -> bool:
    """Single approval rule. Closure accepts only the two exact phrases
    (case-insensitive; bare 'approved' never counts). The plan gate
    accepts 'approved' (any case) and 'approved for closure'. Blanket
    acknowledgements ('ok', 'yes', 'looks good', emoji) never count.
    Unknown gates never approve."""
    if not isinstance(text, str) or not isinstance(gate_name, str):
        return False
    normalized = " ".join(text.split()).casefold()
    if gate_name == "closure":
        return normalized in _CLOSURE_APPROVALS
    if gate_name == "plan":
        return normalized in _PLAN_APPROVALS
    return False
