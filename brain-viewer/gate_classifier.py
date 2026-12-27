# Sibling Docs: brain-viewer/README.md | Decisions: brain-viewer/DECISIONS.md
"""Pure stdlib Hands XML extraction, approval-literal guards, and gate classification."""

from __future__ import annotations

import re
from typing import Any

HANDS_XML_TAGS = (
    "hands_discovery_task",
    "hands_implementation_task",
    "hands_combined_task",
)

_TAG_ALT = "|".join(HANDS_XML_TAGS)
_OPEN_TAG_RE = re.compile(rf"^<({_TAG_ALT})>\s*$")
_CLOSE_TAG_RE = re.compile(rf"^</({_TAG_ALT})>\s*$")
_FENCE_OPEN_RE = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
_VERDICT_RE = re.compile(r"^VERDICT:\s*(QA_PASSED|QA_REJECTED)\s*$")
_CITE_RE = re.compile(r"^CITE:\s*(.+?)\s*$")
_REVIEW_RE = re.compile(
    r"^(?:REVIEW(?:_STATUS)?:\s*)?(APPROVED_WITH_CHANGES|REJECTED_NEEDS_FIXES|APPROVED)\s*$"
)
_PLAN_GATE_RE = re.compile(
    r'(reply\s+["\'`*]*approved["\'`*]*|await(?:ing)?\s+.*approval|approval\s+gate|technical\s+blueprint|confirm\s+to\s+proceed)',
    re.IGNORECASE,
)
_CLARIFY_RE = re.compile(r"\b(clarification|please\s+clarify|ambiguous)\b", re.IGNORECASE)
_HOTFIX_RE = re.compile(r"\b(hotfix|postfix)\b", re.IGNORECASE)

# Clause boundaries that end a preceding prohibition inside a single line:
# semicolons/exclamations/questions, sentence-ending periods (preserving dots inside
# filenames like tasks/completed/513.md), em/en/double dashes, contrastive pivots,
# and comma or "and" directly introducing a fresh action verb.
_CLAUSE_SPLIT_RE = re.compile(
    r"(?:[;!?]+|\.(?:\s|$)|[—–]|--+"
    r"|\b(?:but|instead|then|rather|however|except)\b"
    r"|(?<=,)\s*(?=(?:call|invoke|run|execute|use|trigger|set|mark|move)\b)"
    r"|\band\s+(?=(?:call|invoke|run|execute|use|trigger|set|mark|move)\b))",
    re.IGNORECASE,
)

# Explicit prohibitions that negate a target mention later in the same clause.
_NEGATION_RE = re.compile(
    r"\b(?:do\s+not|don't|must\s+not|mustn't|should\s+not|shouldn't"
    r"|never|cannot|can't|forbid(?:s|den|ding)?|without|no\s+calls?\s+to)\b",
    re.IGNORECASE,
)

# Verbs that turn a preceding negation into an affirmative obligation (e.g., "do not forget to call").
_DOUBLE_NEGATIVE_VERB_RE = re.compile(
    r"\b(?:forget|fail|omit|skip|neglect|hesitate|delay)\b",
    re.IGNORECASE,
)

# Closure tool and explicit completed-plus-closed status markers.
_CLOSURE_TOOL_RE = re.compile(r"\bcustom_context_commit_and_clean_task\b")
_TASKS_COMPLETED_RE = re.compile(r"tasks/completed/")
_CLOSED_STATUS_RE = re.compile(
    r"(?:\*\*Status:\*\*\s*`?closed`?\b"
    r"|\bstatus\s*(?:is|to|[:=])\s*['\"`]?closed['\"`]?\b"
    r"|\bset\s+(?:the\s+)?status\s+(?:to\s+)?['\"`]?closed['\"`]?\b"
    r"|\bstatus\s+closed\b"
    r"|\bmark(?:ed|ing)?\s+(?:the\s+)?(?:task\s+)?(?:as\s+)?closed\b)",
    re.IGNORECASE,
)


def _has_affirmative_occurrence(text: str, pattern: re.Pattern[str]) -> bool:
    """Return True if at least one match of ``pattern`` in ``text`` is not negated.

    Evaluates line by line and clause by clause so a single non-negated occurrence
    anywhere in the XML always fails closed (returns True), while explicit
    prohibitions like "Do NOT call custom_context_commit_and_clean_task" do not
    trigger a false positive. Double negatives ("do not forget to call ...") stay
    affirmative.
    """
    for raw_line in (text or "").splitlines():
        for clause in _CLAUSE_SPLIT_RE.split(raw_line):
            for match in pattern.finditer(clause):
                prefix = clause[: match.start()]
                negations = list(_NEGATION_RE.finditer(prefix))
                # No prohibition before this match means the occurrence is affirmative.
                if not negations:
                    return True
                # A double-negative verb after the final prohibition restores affirmative intent.
                after_last_neg = prefix[negations[-1].end() :]
                if _DOUBLE_NEGATIVE_VERB_RE.search(after_last_neg):
                    return True
    return False


def _is_closure_task_xml(block_xml: str) -> bool:
    """Return True when a ``hands_implementation_task`` block carries affirmative closure intent.

    Fails closed on any non-negated mention of ``custom_context_commit_and_clean_task``,
    or when both a non-negated ``tasks/completed/`` path and a non-negated explicit
    closed-status directive appear in the block.
    """
    # An affirmative closure-tool call is sufficient to treat the block as closure.
    if _has_affirmative_occurrence(block_xml, _CLOSURE_TOOL_RE):
        return True
    # Path plus explicit closed status is the second fail-closed closure signal.
    return _has_affirmative_occurrence(
        block_xml, _TASKS_COMPLETED_RE
    ) and _has_affirmative_occurrence(block_xml, _CLOSED_STATUS_RE)


def _fence_info(raw_info: str) -> str:
    """Return the first info-string token, lowercased."""
    token = (raw_info or "").strip().split(None, 1)
    return token[0].lower() if token else ""


def _is_fence_close(line: str, fence_char: str, opener_len: int) -> bool:
    """Close only on the same fence char repeated at least opener_len times."""
    stripped = line.rstrip("\n")
    match = re.match(r"^( {0,3})([`~]+)[ \t]*$", stripped)
    if not match:
        return False
    marks = match.group(2)
    return marks[0] == fence_char and len(marks) >= opener_len and set(marks) == {fence_char}


def _extract_complete_blocks(text: str, diagnostics: list[str]) -> list[dict[str, str]]:
    """Extract complete line-anchored Hands XML blocks from a text region."""
    lines = text.splitlines()
    blocks: list[dict[str, str]] = []
    idx = 0
    while idx < len(lines):
        open_match = _OPEN_TAG_RE.match(lines[idx])
        if not open_match:
            idx += 1
            continue
        tag = open_match.group(1)
        end = idx + 1
        found = False
        while end < len(lines):
            close_match = _CLOSE_TAG_RE.match(lines[end])
            if close_match and close_match.group(1) == tag:
                found = True
                break
            # A nested opener of the same family without a close is truncated.
            end += 1
        if not found:
            if "truncated_xml" not in diagnostics:
                diagnostics.append("truncated_xml")
            idx += 1
            continue
        block_str = "\n".join(lines[idx : end + 1])
        blocks.append({"tag": tag, "xml": block_str})
        idx = end + 1
    return blocks


def extract_xml_blocks(text: str) -> tuple[list[dict[str, str]], list[str]]:
    """Extract Hands XML from bare prose and ```xml fences.

    CommonMark fences close only on the same fence character repeated at least
    as many times as the opener. XML inside non-xml fences is ignored. A
    three-backtick ```xml fence that closes early because of an inner
    ```python fence is scanned forward to the next xml fence opener for the
    matching closing tag (mcp-brain-bridge ADR-008). Truncated openers record
    ``truncated_xml`` and are never repaired or returned.
    """
    diagnostics: list[str] = []
    if not isinstance(text, str) or not text:
        return [], diagnostics

    lines = text.splitlines()
    blocks: list[dict[str, str]] = []
    outside_chunks: list[str] = []
    idx = 0
    n = len(lines)

    while idx < n:
        fence_match = _FENCE_OPEN_RE.match(lines[idx])
        if not fence_match:
            outside_chunks.append(lines[idx])
            idx += 1
            continue

        fence_marks = fence_match.group(2)
        fence_char = fence_marks[0]
        opener_len = len(fence_marks)
        info = _fence_info(fence_match.group(3))
        body_start = idx + 1
        close_at: int | None = None
        scan = body_start
        while scan < n:
            if _is_fence_close(lines[scan], fence_char, opener_len):
                close_at = scan
                break
            scan += 1

        if info == "xml":
            body_end = close_at if close_at is not None else n
            body = "\n".join(lines[body_start:body_end])
            region_blocks = _extract_complete_blocks(body, diagnostics)
            # Three-backtick xml fences can close early on an inner ```python sample.
            # If an opener remains without its closer, scan forward to the next xml fence.
            if (
                opener_len == 3
                and fence_char == "`"
                and close_at is not None
                and _has_unclosed_hands_opener(body)
            ):
                forward_end = close_at + 1
                next_xml = None
                look = close_at + 1
                while look < n:
                    nxt = _FENCE_OPEN_RE.match(lines[look])
                    if nxt and _fence_info(nxt.group(3)) == "xml":
                        next_xml = look
                        break
                    look += 1
                scan_until = next_xml if next_xml is not None else n
                extended = "\n".join(lines[body_start:scan_until])
                # Drop a prior truncated diagnostic if the forward scan recovers the block.
                recovered_diags: list[str] = []
                recovered = _extract_complete_blocks(extended, recovered_diags)
                if recovered:
                    region_blocks = recovered
                    if "truncated_xml" in diagnostics and "truncated_xml" not in recovered_diags:
                        diagnostics.remove("truncated_xml")
                    diagnostics.extend(d for d in recovered_diags if d not in diagnostics)
                    # Advance past the recovered region; keep the next xml fence for later.
                    idx = scan_until
                    blocks.extend(region_blocks)
                    continue
                diagnostics.extend(d for d in recovered_diags if d not in diagnostics)
            blocks.extend(region_blocks)
            idx = (close_at + 1) if close_at is not None else n
            continue

        # Non-xml fences hide any XML literals from extraction.
        idx = (close_at + 1) if close_at is not None else n

    outside_text = "\n".join(outside_chunks)
    blocks.extend(_extract_complete_blocks(outside_text, diagnostics))
    return blocks, diagnostics


def _has_unclosed_hands_opener(text: str) -> bool:
    """Return True when a line-anchored Hands opener has no matching closer."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        open_match = _OPEN_TAG_RE.match(line)
        if not open_match:
            continue
        tag = open_match.group(1)
        closed = False
        for later in lines[i + 1 :]:
            close_match = _CLOSE_TAG_RE.match(later)
            if close_match and close_match.group(1) == tag:
                closed = True
                break
        if not closed:
            return True
    return False


def is_plan_approval_literal(text: str) -> bool:
    """Return True only for the English plan-approval literal `approved`."""
    return re.fullmatch(r"\s*approved\s*[.!]?\s*", text or "", re.IGNORECASE) is not None


def is_closure_approval_literal(text: str) -> bool:
    """Return True only for `Approved for closure` or `Close task`."""
    return (
        re.fullmatch(
            r"\s*(approved\s+for\s+closure|close\s+task)\s*[.!]?\s*",
            text or "",
            re.IGNORECASE,
        )
        is not None
    )


def _parse_verdict_fields(content: str) -> tuple[str | None, str | None, list[str]]:
    """Parse line-anchored VERDICT, CITE, and review-status lines."""
    verdict: str | None = None
    review_status: str | None = None
    cites: list[str] = []
    for raw_line in (content or "").splitlines():
        line = raw_line.strip()
        verdict_match = _VERDICT_RE.match(line)
        if verdict_match:
            verdict = verdict_match.group(1)
            continue
        cite_match = _CITE_RE.match(line)
        if cite_match:
            cites.append(cite_match.group(1))
            continue
        review_match = _REVIEW_RE.match(line)
        if review_match and review_status is None:
            review_status = review_match.group(1)
    return verdict, review_status, cites


def _empty_result(
    *,
    kind: str,
    handoff_kind: str | None,
    gate_required: bool,
    required_approval: str | None,
    gate_label: str,
    verdict: str | None,
    review_status: str | None,
    cites: list[str],
    blocks: list[dict[str, str]],
    diagnostics: list[str],
) -> dict[str, Any]:
    """Build the canonical classification dict."""
    return {
        "kind": kind,
        "handoff_kind": handoff_kind,
        "gate_required": gate_required,
        "required_approval": required_approval,
        "gate_label": gate_label,
        "verdict": verdict,
        "review_status": review_status,
        "cites": cites,
        "xml_blocks": blocks,
        "xml_count": len(blocks),
        "xml_types": [b["tag"] for b in blocks],
        "diagnostics": diagnostics,
    }


def classify_assistant_message(content: str) -> dict[str, Any]:
    """Classify one assistant message into a Hands handoff or human gate."""
    text = content or ""
    blocks, diagnostics = extract_xml_blocks(text)
    verdict, review_status, cites = _parse_verdict_fields(text)

    kind = "CONVERSATION"
    handoff_kind: str | None = None
    gate_required = False
    required_approval: str | None = None
    gate_label = ""

    if blocks:
        # First complete Hands block decides the handoff family.
        tag = blocks[0]["tag"]
        block_xml = blocks[0]["xml"]
        if tag == "hands_discovery_task":
            kind = "HANDS_DISCOVERY"
            handoff_kind = "discovery"
            gate_required = False
            required_approval = None
            gate_label = ""
        elif tag == "hands_combined_task":
            kind = "HANDS_IMPLEMENTATION"
            handoff_kind = "implementation"
            gate_required = True
            required_approval = "plan"
            gate_label = "Implementation XML ready"
        elif tag == "hands_implementation_task":
            # Clause-aware closure detection ignores negated tool and path mentions.
            is_closure = _is_closure_task_xml(block_xml)
            if is_closure:
                kind = "HANDS_CLOSURE"
                handoff_kind = "closure"
                gate_required = True
                required_approval = "closure"
                gate_label = "Closure XML ready"
            elif (
                verdict == "QA_REJECTED"
                or review_status in ("REJECTED_NEEDS_FIXES", "APPROVED_WITH_CHANGES")
                or _HOTFIX_RE.search(text)
            ):
                kind = "HANDS_HOTFIX"
                handoff_kind = "hotfix"
                gate_required = False
                required_approval = None
                gate_label = ""
            else:
                kind = "HANDS_IMPLEMENTATION"
                handoff_kind = "implementation"
                gate_required = True
                required_approval = "plan"
                gate_label = "Implementation XML ready"
    else:
        if "PO_REVIEW_PENDING" in text:
            kind = "HUMAN_GATE_PO_REVIEW"
            handoff_kind = None
            gate_required = True
            required_approval = "closure"
            gate_label = "PO closure approval required"
        elif verdict == "QA_REJECTED" or review_status in (
            "REJECTED_NEEDS_FIXES",
            "APPROVED_WITH_CHANGES",
        ):
            kind = "HUMAN_GATE_ESCALATION"
            handoff_kind = None
            gate_required = True
            required_approval = None
            gate_label = "Escalation — manual review required"
        elif _PLAN_GATE_RE.search(text):
            kind = "HUMAN_GATE_PLAN"
            handoff_kind = None
            gate_required = True
            required_approval = "plan"
            gate_label = "Plan ready for approval"
        elif _CLARIFY_RE.search(text) and "?" in text:
            kind = "HUMAN_GATE_CLARIFY"
            handoff_kind = None
            gate_required = True
            required_approval = None
            gate_label = "Clarification needed"

    return _empty_result(
        kind=kind,
        handoff_kind=handoff_kind,
        gate_required=gate_required,
        required_approval=required_approval,
        gate_label=gate_label,
        verdict=verdict,
        review_status=review_status,
        cites=cites,
        blocks=blocks,
        diagnostics=diagnostics,
    )
