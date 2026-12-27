#!/usr/bin/env python3
# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
# /// script
# requires-python = ">=3.10"
# ///
"""
Assemble system-prompt.md from per-section fragments under prompts/fragments/.

Design rationale (round-trip verification):
  system-prompt.md is a GENERATED build artifact. This script is the
  "assembler": it reads prompts/manifest.txt (the ordered list of fragment
  filenames), concatenates the corresponding fragment files in order, resolves
  any <!--INCLUDE:path|PARAM=value--> markers by substituting {{PARAM}}
  placeholders in the referenced shared partial, splices the seven persona
  slices into the catalog, and writes the result to the caller-specified
  output path.

  The default output path is the real system-prompt.md. During verification
  callers pass a temp path so the real file is never overwritten before the
  byte-identity check passes.

  Byte-identity contract (enforced with split_system_prompt.py):
    - Fragments are joined with exactly one blank line ('\\n\\n') and terminated
      with a single trailing newline ('\\n'), reproducing the pristine file's
      structure.
    - Include markers replace entire blocks with <!--INCLUDE:...--> markers.
      The referenced shared file contains the full original block with only
      the phase name parameterized as {{NEXT_PHASE}}, so substitution
      reproduces the original bytes exactly.
    - Persona order comes from prompts/fragments/personas/manifest.txt, never
      from a directory listing.

Include-marker format:
    <!--INCLUDE:<path>|<PARAM1>=<value1>|<PARAM2>=<value2>-->
    The <path> is relative to the prompts/ directory.
    Each {{PARAM}} placeholder in the shared file is replaced by its value.

Mode tags are retired. Any leftover <!--MODE:...--> or <!--/MODE:...--> tag
in a fragment or persona slice fails loud with ValueError.
"""

from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path
from typing import Callable, List, Sequence

# Anchor default paths to the repository root, not the process working directory.
# `__file__` is `scripts/prompt-build/assemble_system_prompt.py`, so three parents
# reach the repo root. Callers and tests may still pass explicit path overrides.
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_OUTPUT_PATH = str(REPO_ROOT / "system-prompt.md")
DEFAULT_FRAGMENTS_DIR = str(REPO_ROOT / "prompts" / "fragments")
DEFAULT_SHARED_DIR = str(REPO_ROOT / "prompts" / "shared")
DEFAULT_MANIFEST_PATH = str(REPO_ROOT / "prompts" / "manifest.txt")

# ---------------------------------------------------------------------------
# Include-marker resolution
# ---------------------------------------------------------------------------

# Matches an include-marker comment, e.g.:
#   <!--INCLUDE:shared/validation-phase.md|NEXT_PHASE=Context-->
# Group 1 = path (relative to prompts/), group 2 = pipe-separated params.
_INCLUDE_RE = re.compile(r"<!--INCLUDE:([^|]+?)(?:\|([^>]*))?-->")
# Matches a {{PARAM}} placeholder in shared-file content.
_PARAM_RE = re.compile(r"\{\{([A-Z_]+)\}\}")

# Regex to detect any unresolved {{PLACEHOLDER}} patterns (uppercase
# alphanumeric/underscore inside double braces) after include resolution.
_UNRESOLVED_PLACEHOLDER_RE = re.compile(r"\{\{[A-Z_][A-Z0-9_]*\}\}")

#: Matches any leftover mode tag after the dual-mode markers were retired.
_LEFTOVER_MODE_TAG_RE = re.compile(r"<!--/?MODE:[^>]*-->")

#: Always-shipping personas catalog fragment: the <personas> wrapper plus the
#: <auto_load> block. The <persona> blocks themselves are slice files.
PERSONAS_CATALOG_FILENAME = "06-personas-catalog.md"

#: Directory (relative to the fragments dir) holding the persona slice files.
PERSONAS_DIR_NAME = "personas"

#: Ordered index of the persona slice files inside the personas directory.
PERSONAS_MANIFEST_NAME = "manifest.txt"

#: Retired artifacts that must be absent before the freshness gate can pass.
RETIRED_MANUAL_PROMPT = "system-prompt.manual.md"
RETIRED_STAGE_MANIFEST = Path("prompts") / "stage-manifest.json"
RETIRED_STAGE_DIR = Path("build") / "stage-prompts"


def _reject_mode_tags(text: str, source_name: str) -> None:
    """Fail loud when a loaded fragment or persona slice still carries a mode tag.

    Dual-mode markers were a build-time filter. The unified prompt has one
    body, so a surviving tag would either leak into the shipped artifact or
    silently drop content. Both outcomes are forbidden.

    Args:
        text: Loaded fragment or persona text.
        source_name: Human-readable source label for the error.

    Raises:
        ValueError: if any ``<!--MODE:...-->`` or ``<!--/MODE:...-->`` tag remains.
    """
    leftover = _LEFTOVER_MODE_TAG_RE.search(text)
    if leftover is not None:
        raise ValueError(
            f"Leftover mode tag {leftover.group(0)!r} in {source_name}; "
            "mode markers are retired and must not appear in prompt sources."
        )


def _safe_include_path(rel_path: str, prompts_dir: Path) -> Path:
    """Resolve an include-marker path and enforce the prompts/ security boundary.

    The include-path contract is:
      1. Absolute include paths are rejected outright.
      2. The candidate path is resolved to its canonical absolute form.
      3. The resolved path MUST remain inside the resolved prompts_dir.

    A malicious or buggy include marker must never read arbitrary host files
    into the generated system-prompt.md. Failing loudly with ValueError keeps
    the failure visible.

    Args:
        rel_path: The include-marker path fragment, relative to prompts_dir.
        prompts_dir: The prompts/ directory that include paths must stay inside.

    Returns:
        The resolved, validated absolute Path of the shared file.

    Raises:
        ValueError: if the path is absolute or resolves outside prompts_dir.
    """
    stripped = rel_path.strip()
    if Path(stripped).is_absolute():
        raise ValueError(
            f"Unsafe include path {rel_path!r}: absolute include paths are not "
            f"allowed; include paths must be relative to prompts/."
        )

    resolved_prompts = prompts_dir.resolve()
    candidate = (resolved_prompts / stripped).resolve()

    if candidate != resolved_prompts and resolved_prompts not in candidate.parents:
        raise ValueError(
            f"Unsafe include path {rel_path!r}: resolves to {candidate}, outside "
            f"the prompts/ directory ({resolved_prompts}). Include paths must "
            f"stay inside prompts/."
        )

    return candidate


def _safe_fragment_path(filename: str, fragments_dir: Path) -> Path:
    """Resolve a manifest entry and enforce the fragments/ security boundary.

    The manifest is an untrusted input surface. Empty, absolute, and
    path-traversal entries are rejected with ValueError.

    Args:
        filename: A manifest entry, already stripped of surrounding whitespace.
        fragments_dir: The fragments directory that manifest entries must stay
            inside.

    Returns:
        The resolved, validated absolute Path of the fragment file.

    Raises:
        ValueError: if the entry is empty, absolute, or resolves outside
            fragments_dir.
    """
    stripped = filename.strip()
    if not stripped:
        raise ValueError(
            "Unsafe manifest entry: empty manifest entry is not allowed; "
            "each manifest line must name a fragment file."
        )

    if Path(stripped).is_absolute():
        raise ValueError(
            f"Unsafe manifest entry {stripped!r}: absolute manifest entries are "
            f"not allowed; manifest entries must be relative to fragments/."
        )

    resolved_fragments = fragments_dir.resolve()
    candidate = (resolved_fragments / stripped).resolve()

    if candidate != resolved_fragments and resolved_fragments not in candidate.parents:
        raise ValueError(
            f"Unsafe manifest entry {stripped!r}: resolves to {candidate}, "
            f"outside the fragments/ directory ({resolved_fragments}). Manifest "
            f"entries must stay inside fragments/."
        )

    return candidate


def _resolve_includes(text: str, prompts_dir: Path) -> str:
    """Resolve all <!--INCLUDE:--> markers in *text*.

    For each marker, validates the include path, reads the shared file,
    substitutes {{PARAM}} placeholders, and replaces the marker with the
    resulting text. Shared files are read as-is so resolution stays
    byte-identical to the original embedded block.

    Args:
        text: Text that may contain include-marker comments.
        prompts_dir: The prompts/ directory that include paths resolve against.

    Returns:
        The text with all include markers substituted by their resolved content.
    """

    def _replace(match: re.Match) -> str:
        rel_path = match.group(1)
        params_str = match.group(2) or ""

        params: dict[str, str] = {}
        if params_str:
            for token in params_str.split("|"):
                if "=" in token:
                    key, value = token.split("=", 1)
                    params[key] = value

        shared_path = _safe_include_path(rel_path, prompts_dir)
        shared_content = shared_path.read_text(encoding="utf-8")

        for key, value in params.items():
            shared_content = shared_content.replace(f"{{{{{key}}}}}", value)

        return shared_content

    return _INCLUDE_RE.sub(_replace, text)


def _assert_resolved(fragment: str, label: str) -> None:
    """Fail loudly when a fragment still carries an include marker, placeholder, or mode tag.

    Args:
        fragment: The resolved fragment text.
        label: Human-readable name of the source.

    Raises:
        ValueError: if an include marker, placeholder, or mode tag survives.
    """
    if "<!--INCLUDE:" in fragment:
        raise ValueError(
            f"Unresolved include marker in fragment {label}: a fragment "
            f"still contains the literal '<!--INCLUDE:' marker after "
            f"resolution. The marker is malformed or unresolved and must "
            f"never leak into the generated system-prompt.md."
        )
    unresolved = _UNRESOLVED_PLACEHOLDER_RE.search(fragment)
    if unresolved:
        raise ValueError(
            f"Unresolved placeholder {unresolved.group(0)} in fragment {label} "
            f"— an include marker is missing a required PARAM."
        )
    _reject_mode_tags(fragment, label)


def _personas_dir(fragments_dir: Path) -> Path:
    """Return the persona-slice directory for a fragments directory."""
    return fragments_dir / PERSONAS_DIR_NAME


def persona_slice_order(personas_dir: Path) -> List[str]:
    """Return the persona slice filenames in canonical catalog order.

    The order is declared by the personas manifest, not by the filesystem
    listing. An alphabetical listing would silently reorder the shipped
    prompt and break byte-identity.

    Args:
        personas_dir: Directory holding the persona slice files.

    Returns:
        The slice filenames in catalog order.

    Raises:
        FileNotFoundError: if the personas manifest or a listed slice is missing.
        ValueError: if the personas manifest is empty, or if a slice file on
            disk is not listed.
    """
    manifest = personas_dir / PERSONAS_MANIFEST_NAME
    if not manifest.is_file():
        raise FileNotFoundError(
            f"Personas manifest not found: {manifest}. The personas catalog "
            f"needs the ordered persona slice index."
        )

    names = [
        line.strip()
        for line in manifest.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if not names:
        raise ValueError(f"Personas manifest {manifest} lists no persona slices.")

    on_disk = sorted(p.name for p in personas_dir.glob("*.md"))
    orphans = [name for name in on_disk if name not in names]
    if orphans:
        raise ValueError(
            f"Persona slice file(s) not listed in {manifest}: {orphans}. Every "
            f"slice must be declared in the personas manifest."
        )

    missing = [name for name in names if not (personas_dir / name).is_file()]
    if missing:
        raise FileNotFoundError(
            f"Persona slice file(s) listed in {manifest} but missing on disk: "
            f"{missing}."
        )

    return names


def _read_persona_blocks(
    personas_dir: Path,
    filenames: Sequence[str],
) -> List[str]:
    """Read persona slice files and return their verbatim block texts.

    Each slice holds exactly one ``<persona name="...">...</persona>`` block.
    Trailing newlines are stripped because the assembler joins fragments with
    a single blank line. Mode tags are rejected before the text is kept.

    Args:
        personas_dir: Directory holding the persona slice files.
        filenames: Slice filenames to read, in the order they must ship.

    Returns:
        The persona block texts, in the requested order.
    """
    blocks: List[str] = []
    for name in filenames:
        path = _safe_fragment_path(name, personas_dir)
        text = path.read_text(encoding="utf-8")
        # Reject retired mode tags on the raw slice before include resolution.
        _reject_mode_tags(text, f"{PERSONAS_DIR_NAME}/{name}")
        _assert_resolved(text, f"{PERSONAS_DIR_NAME}/{name}")
        blocks.append(text.rstrip("\n"))
    return blocks


def _splice_persona_blocks(catalog_text: str, blocks: Sequence[str]) -> str:
    """Insert persona blocks into the personas catalog.

    The catalog holds the ``<personas>`` wrapper, the ``<auto_load>`` block
    and the closing tag. Persona blocks go right after the ``<personas>``
    opening line, separated by a single blank line.

    Args:
        catalog_text: The catalog fragment text (without trailing newline).
        blocks: The persona block texts to splice in, in shipping order.

    Returns:
        The catalog text with the persona blocks inserted.

    Raises:
        ValueError: if the catalog does not start with the ``<personas>``
            opening line.
    """
    if not blocks:
        return catalog_text

    opening = "<personas>\n"
    if not catalog_text.startswith(opening):
        raise ValueError(
            "The personas catalog must start with the '<personas>' opening "
            "line; the persona blocks are spliced in directly after it."
        )

    return opening + "\n\n".join(blocks) + "\n\n" + catalog_text[len(opening) :]


def _build_prompt(
    frag_dir: Path,
    prompts_dir: Path,
    filenames: Sequence[str],
    catalog_filename: str,
    persona_loader: Callable[[], Sequence[str]],
) -> str:
    """Assemble the prompt text from the fragment manifest (no file writes).

    Args:
        frag_dir: Directory holding the fragment files.
        prompts_dir: The prompts/ directory (include paths are relative to it).
        filenames: The fragment filenames in assembly order.
        catalog_filename: The personas catalog fragment filename.
        persona_loader: Zero-argument callable returning the persona blocks to
            splice into the catalog.

    Returns:
        The assembled prompt text, terminated with a single trailing newline.

    Raises:
        ValueError: on an unresolved include, placeholder, leftover mode tag,
            unsafe manifest entry, drifted closing tag, or missing catalog.
    """
    parts: List[str] = []
    catalog_seen = False
    for filename in filenames:
        fragment_path = _safe_fragment_path(filename, frag_dir)
        fragment = fragment_path.read_text(encoding="utf-8")
        # Reject retired mode tags on the raw fragment before includes expand.
        _reject_mode_tags(fragment, filename)
        fragment = _resolve_includes(fragment, prompts_dir)
        _assert_resolved(fragment, filename)
        fragment = fragment.rstrip("\n")
        if filename == catalog_filename:
            catalog_seen = True
            fragment = _splice_persona_blocks(fragment, persona_loader())
        parts.append(fragment)

    if not catalog_seen:
        raise ValueError(
            f"The personas catalog fragment {catalog_filename!r} is not listed "
            f"in the fragment manifest ({list(filenames)})."
        )

    assembled = "\n\n".join(parts) + "\n"

    # Prettier can indent a pure closing tag. Strip that indentation so the
    # artifact stays byte-stable regardless of fragment formatting.
    closing_tag_only_re = re.compile(r"^\s*(</[a-zA-Z_][a-zA-Z0-9_]*>)\s*$")
    normalized_lines = []
    for line in assembled.splitlines():
        match = closing_tag_only_re.match(line)
        if match:
            normalized_lines.append(match.group(1))
        else:
            normalized_lines.append(line)
    assembled = "\n".join(normalized_lines) + "\n"

    drifted_closing_tag_re = re.compile(r"^\s+</[a-zA-Z_][a-zA-Z0-9_]*>\s*$")
    for line in assembled.splitlines():
        if drifted_closing_tag_re.match(line):
            raise ValueError(
                f"Drifted closing tag detected after normalization: {line!r}. "
                f"The closing-tag normalization regex in assemble() missed this "
                f"case — fix the regex before writing system-prompt.md."
            )

    return assembled


def assemble(
    output_path: str = DEFAULT_OUTPUT_PATH,
    fragments_dir: str = DEFAULT_FRAGMENTS_DIR,
    shared_dir: str = DEFAULT_SHARED_DIR,
    manifest_path: str = DEFAULT_MANIFEST_PATH,
) -> str:
    """Assemble system-prompt.md from fragments and include markers.

    Reads the manifest, resolves include markers, splices all seven persona
    slices from ``prompts/fragments/personas/manifest.txt``, and writes one
    unified prompt. ``shared_dir`` stays in the signature so callers and the
    CLI keep a stable contract; include paths resolve from the prompts parent.
    Defaults resolve from ``REPO_ROOT`` so assembly stays correct when the
    process CWD is outside the repository.

    Args:
        output_path: Where to write the assembled prompt. Defaults to the
            repository ``system-prompt.md``.
        fragments_dir: Directory containing per-tag fragment files. Defaults
            to the repository ``prompts/fragments``.
        shared_dir: Directory containing shared partials. Kept for caller
            compatibility; include resolution uses the fragments parent.
            Defaults to the repository ``prompts/shared``.
        manifest_path: Path to the assembly-order manifest. Defaults to the
            repository ``prompts/manifest.txt``.

    Returns:
        The assembled system-prompt text (also written to output_path).
    """
    # shared_dir is part of the public signature even though include paths
    # resolve from fragments_dir.parent. Callers pass it explicitly.
    _ = shared_dir
    frag_dir = Path(fragments_dir)
    prompts_dir = frag_dir.parent
    personas_dir = _personas_dir(frag_dir)

    def _load_persona_blocks() -> List[str]:
        return _read_persona_blocks(personas_dir, persona_slice_order(personas_dir))

    manifest = Path(manifest_path).read_text(encoding="utf-8").splitlines()
    filenames = [line.strip() for line in manifest if line.strip()]

    assembled = _build_prompt(
        frag_dir,
        prompts_dir,
        filenames,
        PERSONAS_CATALOG_FILENAME,
        _load_persona_blocks,
    )

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(assembled, encoding="utf-8")

    return assembled


def _retired_artifact_offenders(repo_root: Path) -> List[str]:
    """Return messages for retired prompt artifacts that still exist.

    Args:
        repo_root: Repository root that owns the shipped prompt.

    Returns:
        One offender string per surviving retired artifact.
    """
    offenders: List[str] = []
    manual = repo_root / RETIRED_MANUAL_PROMPT
    if manual.exists():
        offenders.append(f"retired manual prompt still present: {manual}")
    stage_manifest = repo_root / RETIRED_STAGE_MANIFEST
    if stage_manifest.exists():
        offenders.append(f"retired stage manifest still present: {stage_manifest}")
    stage_dir = repo_root / RETIRED_STAGE_DIR
    if stage_dir.is_dir():
        for path in sorted(stage_dir.glob("system-prompt.*.md")):
            offenders.append(f"retired stage artifact still present: {path}")
    return offenders


def check_freshness(
    output_path: str = DEFAULT_OUTPUT_PATH,
    fragments_dir: str = DEFAULT_FRAGMENTS_DIR,
    shared_dir: str = DEFAULT_SHARED_DIR,
    manifest_path: str = DEFAULT_MANIFEST_PATH,
) -> int:
    """Fail when the shipped prompt is stale or a retired artifact still exists.

    Regeneration is the only honest definition of fresh. The prompt is rebuilt
    into a throwaway directory and compared byte-for-byte against output_path,
    so a check never rewrites the tree it audits. Defaults resolve from
    ``REPO_ROOT`` so ``--check`` succeeds from any working directory. The repo
    root is inferred from the fragments directory parent parent when that
    layout is used, otherwise from ``REPO_ROOT``.

    Returns:
        The number of stale, missing, or retired artifacts. Zero means current.
    """
    offenders: List[str] = []
    shipped = Path(output_path)
    # Default layout: prompts/fragments -> repo root is two parents up.
    frag_dir = Path(fragments_dir)
    if frag_dir.name == "fragments" and frag_dir.parent.name == "prompts":
        repo_root = frag_dir.parent.parent.resolve()
    else:
        # Non-default fragment layouts still audit retired artifacts from the
        # repository that owns this assembler, not from an arbitrary CWD.
        repo_root = REPO_ROOT
    offenders.extend(_retired_artifact_offenders(repo_root))

    with tempfile.TemporaryDirectory() as tmp:
        rebuilt = Path(tmp) / "system-prompt.md"
        assemble(
            output_path=str(rebuilt),
            fragments_dir=fragments_dir,
            shared_dir=shared_dir,
            manifest_path=manifest_path,
        )
        if not shipped.is_file():
            offenders.append(f"missing full prompt: {output_path}")
        elif shipped.read_bytes() != rebuilt.read_bytes():
            offenders.append(
                f"stale full prompt: {output_path} (regenerate: "
                "assemble_system_prompt.py)"
            )

    for line in offenders:
        print(f"CHECK FAILED: {line}", file=sys.stderr)
    if not offenders:
        print("check: system-prompt.md is current")
    return len(offenders)


def main() -> None:
    """Command-line entry point for assembling the unified system-prompt.md.

    Usage:
      python3 assemble_system_prompt.py
      python3 assemble_system_prompt.py --output /tmp/assembled.md
      python3 assemble_system_prompt.py --check
    """
    parser = argparse.ArgumentParser(
        description="Assemble system-prompt.md from prompts/fragments/.",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT_PATH,
        help="Output path (default: repository system-prompt.md). Use a temp "
        "path for verification before overwriting the real file.",
    )
    parser.add_argument(
        "--fragments-dir",
        default=DEFAULT_FRAGMENTS_DIR,
        help="Directory holding the fragment files (default: repository "
        "prompts/fragments).",
    )
    parser.add_argument(
        "--shared-dir",
        default=DEFAULT_SHARED_DIR,
        help="Directory holding the shared partials (default: repository "
        "prompts/shared).",
    )
    parser.add_argument(
        "--manifest",
        default=DEFAULT_MANIFEST_PATH,
        help="Assembly-order manifest (default: repository prompts/manifest.txt).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify the shipped system-prompt.md is current and retired "
        "artifacts are absent; write nothing and exit 1 on drift.",
    )
    args = parser.parse_args()

    if args.check:
        raise SystemExit(
            check_freshness(
                output_path=args.output,
                fragments_dir=args.fragments_dir,
                shared_dir=args.shared_dir,
                manifest_path=args.manifest,
            )
        )

    result = assemble(
        output_path=args.output,
        fragments_dir=args.fragments_dir,
        shared_dir=args.shared_dir,
        manifest_path=args.manifest,
    )
    print(f"Assembled {len(result)} bytes -> {Path(args.output)}")


if __name__ == "__main__":
    main()
