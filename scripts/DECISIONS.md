# Architectural Decisions: scripts

## [2026-10-24] ADR-002: Prompt split covers `night_mode` and the trailing Markdown section

- **Context:** `system-prompt.md` is a generated artifact, but `split_system_prompt.py` still knew 20 top-level tags. The prompt had since gained `<night_mode>` (tag 23) and a plain-Markdown language-policy section after the last tag, so rebuilding from fragments dropped both: the round-trip test in `tests/test_mcp_servers.py` failed with `<night_mode>` missing from the assembled output. Rebuilding also renumbered every fragment, renaming ~20 tracked files for no content change.
- **Decision:** `night_mode` joins `TOP_LEVEL_TAGS` in document order, and the trailing non-tag section is captured as a final fragment whose name comes from its first heading (`language_policy`). Filenames already present in an existing manifest are reused by their tag/slug instead of being renumbered, so a rebuild is idempotent on disk and the manifest keeps its committed names (`23-night_mode.md`, `24-language_policy.md`).
- **Consequences:** `assemble(split(system-prompt.md))` is byte-identical again (108,394 bytes at the time of the fix), a rebuild no longer silently drops a policy block, and fragment names stay stable across runs. The tail fragment has no XML tag, so the splitter now depends on the file ending with a Markdown section; adding text after it is captured, while text inserted between tagged blocks still requires a tag.
- **Rollback:** Drop the tail-capture block and the `night_mode` entry, and restore per-tag numbering; the round-trip test goes back to failing.

## [2026-10-06] ADR-001: Initial Slice Baseline

- **Context:** Baseline documentation initialized via init-folder-docs.
- **Decision:** Adopting Living Folder Docs standard for this component.
- **Consequences:** All future structural or contract changes must be recorded here.
- **Rollback:** N/A (baseline adoption).

## [2026-11-23] ADR-003: Formatter guard owns the auto-format policy

- **Context:** The project formatter was a bare `ruff format` entry whose binary was absent from PATH, so Python files were silently unformatted. Widening it to prettier, ruff and shfmt through one dispatcher fixes that, but the exclusions the guard applies and the standing `prettier --check "**/*.md"` gate were two hand-maintained lists that disagreed: the guard skipped five path classes the gate still checked.
- **Decision:** `scripts/format-guard.sh` dispatches prettier, ruff and shfmt on `write`/`edit`/`patch` and skips five byte-sensitive path classes. Prettier reads those five from `.prettierignore`. The guard cannot read that file portably in Bash, so it carries the same five classes in one `case` arm, and two assertions in `tests/test_prompt_sync.py` pin the lists against each other in both directions. The guard derives the repo root from its own location, normalizes a repo-relative `$FILE`, refuses any path that resolves outside the repo, and fails loud with a named stderr message when a dispatcher is missing.
- **Consequences:** Gate and auto-formatter cannot disagree without a red test. `prompts/fragments/*`, `prompts/shared/*`, `system-prompt.md`, `build/stage-prompts/*` and `tasks/*` are excluded from both, so their formatting is a review concern rather than a build gate. Install semantics stay asymmetric by necessity: `npx --no-install` never fetches, `uvx` does. One limitation is recorded rather than fixed: `opencode.json` invokes `bash scripts/format-guard.sh` by a repo-relative path, so the guard runs only while the formatter's working directory is the repo root.
- **Rollback:** Delete `.prettierignore`, delete this entry, restore the single `ruff-format` entry in `opencode.json`, delete the guard, and drop the parity assertions.

<!-- provenance: tasks/in-progress/422-regenerate-stage-prompts-every-release.md -->

## [2026-11-24] ADR-004: Prompt releases gate and deploy the full stage set

- **Context:** The release script regenerated and deployed only the full prompt. Stage artifacts stayed stale, and the assembler had no mode that could prove freshness without rewriting files.
- **Decision:** Add an exact-byte freshness check that rebuilds into a temporary tree. The release script regenerates the full prompt and all stage artifacts, runs the check before deployment, then copies and compares the complete set.
- **Consequences:** Missing or drifted stage artifacts block a release. Generated files stay out of Git, and a failed comparison halts under strict shell mode.
- **Rollback:** Remove the check mode and release-script gate, restore the prior deploy block, and regenerate the full prompt from fragments.

## [2026-12-06] ADR-005: Assembler `--mode manual|automatic` and manual artifact freshness

- **Context:** Manual AI Studio courier mode needed a first-class generated artifact, but the assembler had a single automatic output and no manual mode.
- **Decision:** Add `--mode {automatic,manual}` (default automatic) and `--manual-output` (default `system-prompt.manual.md`) to `assemble_system_prompt.py`. A `_filter_mode_blocks` step keeps only the matching `<!--MODE:...-->` blocks per fragment and persona slice; `_assert_resolved` rejects any surviving mode tag. `check_freshness` rebuilds and byte-compares the full prompt, the manual prompt, and every stage artifact. `--mode manual` with `--stages`/`--stage` is rejected.
- **Consequences:** Both prompts and all stage artifacts are release-gated; mode tags never leak; automatic output stays byte-identical.
- **Rollback:** Remove the `--mode`/`--manual-output` flags and mode filtering, restore the single-output assembler, and regenerate.
