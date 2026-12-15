# Sibling Docs: tools/brain-workbench/README.md | Decisions: tools/brain-workbench/DECISIONS.md
"""Split a Brain turn into markdown, OpenUI, Mermaid, and Hands XML blocks."""

from __future__ import annotations

import re

_HANDS_TAGS = (
    "hands_discovery_task",
    "hands_implementation_task",
    "hands_combined_task",
)
_FENCE_OPEN = re.compile(r"(`{3,4})([A-Za-z0-9_-]*)[^\n]*\n")
_BARE_HANDS = re.compile(
    r"<(hands_discovery_task|hands_implementation_task|hands_combined_task)\b[^>]*>.*?</\1>",
    re.DOTALL,
)
_LABELS = {
    "text_quote": "Text Quote",
    "openui_block": "OpenUI Block",
    "mermaid_block": "Mermaid Diagram",
    "xml_block": "Hands XML",
}


def normalize_excerpt(text: str, max_len: int = 240) -> str:
    """Collapse a quote to one line and cap it at max_len characters."""
    one = re.sub(r"\s+", " ", text or "").strip()
    if len(one) <= max_len:
        return one
    return one[: max_len - 3] + "..."


def _hands_tag(inner: str) -> str | None:
    for tag in _HANDS_TAGS:
        if f"<{tag}" in inner and f"</{tag}>" in inner:
            return tag
    return None


def _extract_hands(inner: str) -> tuple[str, str] | None:
    """Return the verbatim outer Hands element and its tag name."""
    match = _BARE_HANDS.search(inner)
    if match is None:
        return None
    return match.group(0), match.group(1)


def _closing_fence(text: str, body_at: int, ticks: str) -> re.Match[str] | None:
    """Match a closing fence of the same backtick count, ignoring later opening lines."""
    return re.compile("\n" + re.escape(ticks) + r"[ \t]*(?:\n|$)").search(text, body_at)


def segment_brain_output(raw_text: str) -> list[dict]:
    """Walk the turn once. Special fences and bare Hands tags become their own blocks."""
    text = (raw_text or "").replace("\r\n", "\n")
    segments: list[dict] = []
    prose_start = 0
    index = 0

    def flush(end: int) -> None:
        nonlocal prose_start, index
        chunk = text[prose_start:end]
        if chunk.strip():
            segments.append({"index": index, "type": "markdown", "raw": chunk.strip("\n")})
            index += 1
        prose_start = end

    cursor = 0
    while cursor < len(text):
        at_line = cursor == 0 or text[cursor - 1] == "\n"
        if at_line:
            opened = _FENCE_OPEN.match(text, cursor)
            if opened:
                ticks = opened.group(1)
                lang = opened.group(2).lower()
                body_at = opened.end()
                closed = _closing_fence(text, body_at, ticks)
                if closed is not None:
                    close_at = closed.start()
                    inner = text[body_at:close_at]
                    block_end = closed.end()
                    kind = None
                    tag_name = None
                    raw = inner
                    if lang in {"openui", "openui-lang"}:
                        kind = "openui"
                    elif lang == "mermaid":
                        kind = "mermaid"
                    elif lang in {"xml", ""}:
                        extracted = _extract_hands(inner)
                        if extracted:
                            kind = "hands_xml"
                            raw, tag_name = extracted
                    if kind:
                        flush(cursor)
                        item = {"index": index, "type": kind, "raw": raw}
                        if tag_name:
                            item["tag_name"] = tag_name
                        segments.append(item)
                        index += 1
                        prose_start = block_end
                        cursor = block_end
                        continue
            bare = _BARE_HANDS.match(text, cursor) if at_line or cursor == 0 else None
            if bare and (cursor == 0 or text[cursor - 1] == "\n"):
                flush(cursor)
                segments.append(
                    {
                        "index": index,
                        "type": "hands_xml",
                        "raw": bare.group(0),
                        "tag_name": bare.group(1),
                    }
                )
                index += 1
                prose_start = bare.end()
                cursor = bare.end()
                continue
        cursor += 1
    flush(len(text))
    return segments


def format_review_batch(comments: list[dict], intro_note: str = "") -> str:
    """Serialize pending comments into one MANAGER REVIEW message."""
    lines = ["> MANAGER REVIEW", ">"]
    intro = (intro_note or "").strip()
    if intro:
        for line in intro.splitlines():
            lines.append(f"> {line}")
        lines.append(">")
    for comment in comments:
        target = str(comment.get("target_type") or "text_quote")
        label = _LABELS.get(target, target)
        if target == "text_quote":
            title = label
        else:
            title = f"{label} #{comment.get('block_index')}"
        excerpt = normalize_excerpt(str(comment.get("quote_text") or ""))
        lines.append(f'> - **{title}:** "{excerpt}"')
        body = str(comment.get("comment_text") or "").replace("\r\n", "\n")
        for line in body.split("\n"):
            lines.append(f">   {line}")
    return "\n".join(lines) + "\n"
