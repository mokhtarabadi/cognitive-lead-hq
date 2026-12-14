# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
"""Input-validation pipeline and English-only gates.

Source fragments, the executor, and conventions must route every
non-English or noisy Manager input through validate, normalize,
translate, enrich, and prompt-refactor steps, and every clarification
or response must stay in simple English.
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FRAGMENT_05 = REPO / "prompts" / "fragments" / "05-user_input_processing.md"
FRAGMENT_13 = REPO / "prompts" / "fragments" / "13-constraints.md"
EXECUTOR = REPO / "agents" / "cognitive-executor.md"
CONVENTIONS = REPO / "docs" / "conventions.md"
AGENTS = REPO / "AGENTS.md"


def _read(path):
    return path.read_text(encoding="utf-8")


def test_no_manager_language_rule_in_fragments():
    for path in (FRAGMENT_05, CONVENTIONS, AGENTS, EXECUTOR):
        text = _read(path)
        assert "in the Manager's language" not in text, path
        assert "Manager's own language or English" not in text, path


def test_clarification_uses_requested_language():
    # Historical name retained for traceability; the documented policy is
    # always-English (option 1: update-tests). Evidence: fragment 05 lines 10
    # and 22, docs/conventions.md line 138, and the passing shipped-prompt gate
    # in test_prompt_sync.py.
    text_05 = _read(FRAGMENT_05)
    assert "clarification request in simple English" in text_05
    assert "per-message requested language" not in text_05
    text_conv = _read(CONVENTIONS)
    assert "in simple English, no matter which language the input used" in text_conv
    assert "per-message requested language" not in text_conv


def test_validation_runs_before_topic_shift():
    text = _read(FRAGMENT_05)
    validation = text.index("Input Validation Gate")
    topic_shift = text.index("Topic Shift Detection")
    assert validation < topic_shift


def test_pipeline_stage_order_in_fragment():
    text = _read(FRAGMENT_05)
    stages = [
        "Input Validation Gate",
        "Voice-to-Text Normalization",
        "Bilingual Translation",
        "Intent Expansion",
        "Prompt Refactor Gate",
    ]
    positions = [text.index(stage) for stage in stages]
    assert positions == sorted(positions), positions


def test_prompt_refactor_in_executor_matrix():
    text = _read(EXECUTOR)
    assert "prompt-refactor" in text


def test_executor_handoff_uses_requested_language():
    # Historical name retained: the documented policy is always-English
    # output, and this test enforces that policy semantically rather than
    # pinning one exact sentence, so wording drift in the executor no
    # longer fakes a regression (see prompts/fragments/24-language_policy.md).
    text = _read(EXECUTOR)
    start = text.index("## Output Contract")
    rest = text[start + len("## Output Contract") :]
    end = rest.find("\n## ")
    section = rest if end == -1 else rest[:end]
    assert (
        "simple English but technical" in section
        or "simple, technical English" in section
    )
    assert re.search(r"regardless of the (?:user's )?input language", section), (
        "the Output Contract lost its input-language independence clause"
    )
    assert "English inside, requested language outside" not in section
    assert not re.search(
        r"(?:respond|reply|write|answer)[^\n]{0,40}in (?:the )?"
        r"(?:Manager's|requested|input|user's) language",
        section,
        re.I,
    ), "the executor now instructs non-English Manager-facing output"
