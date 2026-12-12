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

## [2026-12-09] ADR-007: Write-only OSC 52 bridge via hash-cached ttyd index

- **Context:** ttyd 1.7.7's bundled xterm.js drops OSC 52, so fullscreen TUIs cannot copy to the browser clipboard; the host has no sudo, ruling out compiling a patched ttyd.
- **Decision:** Ship `scripts/web-shell-osc52.js` (pure Node-testable parser plus a non-invasive `WebSocket` shim: Clipboard API, `execCommand` fallback, 1-tap toast; read queries `?` blocked, 1 MiB cap) and inject it into a runtime-cached custom index served via `ttyd -I`. The launcher extracts ttyd's stock HTML once through a short-lived authenticated loopback `ttyd /bin/true`, hashes `ttyd --version` plus script source for the cache key, and writes atomically — no minified third-party HTML is committed.
- **Consequences:** OSC 52 copy works without forking ttyd; a ttyd upgrade or script edit transparently rebuilds the cache. The extraction spawns a transient local ttyd on a random loopback port (localhost only, random credential, always terminated in `finally`).
- **Rollback:** Drop the `-I` flag and the cache block; document manual selection as the only copy path.

## [2026-12-09] ADR-006: Headless Gemini login runs outside the TUI

- **Context:** The Gemini CLI 0.73.x performs OAuth inside the TUI. Its manual-code prompt aborts after five minutes, retries once with a **new** PKCE challenge and a new URL, and renders the failure into the alternate screen, so after the terminal closes neither the code nor Google's error survives. Two login attempts from an SSH-only host produced no `oauth_creds.json` and no readable error; the machine has no `DISPLAY`, so the loopback browser flow is unreachable, and its callback port is random (`getAvailablePort()`), which rules out a fixed SSH tunnel. The Antigravity CLI's cached token cannot be reused: its refresh token answers `unauthorized_client` for the Gemini client.
- **Decision:** Add `scripts/gemini_oauth_login.py`, a one-shot PKCE helper that reads the OAuth client id and secret out of the installed bundle, builds one S256 challenge hard-coded to the CLI's own `https://codeassist.google.com/authcode` redirect, exchanges the code immediately in the same process, and prints Google's exact error JSON when the exchange fails. On success it writes `~/.gemini/oauth_creds.json` (mode 0600) in the shape `cacheCredentials` writes, which the CLI reads at startup. `--state`/`--exchange` split the URL step from the code step for cross-process use; `--dry-run` prints only the URL.
- **Consequences:** A failed login now yields a readable cause instead of a disappearing screen, and a correct login completes on the first code. The helper duplicates the CLI's PKCE sequencing, so it must be re-checked when the CLI rotates its client or adds an `auth` subcommand. A wrong `expiry_date` shape, or a missing `refresh_token` (which is why the URL carries `prompt=consent`), makes the CLI silently re-run its own login.
- **Rollback:** Delete the script, drop its `scripts/README.md` entry, and restore the TUI-only login recipe in `docs/gemini-cli.md`.

## [2026-12-12] ADR-008: Coarse-pointer mobile layer rides the OSC 52 injection path

- **Context:** On a phone the stock experience was a fixed 16px font with no touch keys, so driving agents meant fighting the virtual keyboard for Esc, Ctrl-C, arrows and the tmux prefix, and the phone joined the desktop-sized shared tmux window at an unreadable column count. Replacing ttyd (for example with a Node frontend over SSH) was rejected: it adds a service and loses the proven loopback-only bind, basic auth, and OSC 52 path for no mobile gain, and a native SSH app, while better for typing, gives up the zero-install browser flow.
- **Decision:** Ship `scripts/web-shell-mobile.js`, injected after `web-shell-osc52.js` into the same hash-cached `ttyd -I` index (cache key now hashes ttyd version plus both sources). It activates only on coarse pointers: fine-pointer desktops wrap nothing, render nothing, and resize nothing. Phones get an auto font (12px portrait, 14px landscape, short side at most 520px) applied through `window.term.options.fontSize` plus the `fit()` helper the ttyd client attaches, a fixed bottom touch toolbar (Esc, Tab, Ctrl-C, Ctrl-D, arrows, PgUp/PgDn, and one-tap tmux Detach and Copy mode) sending fixed table sequences as ttyd INPUT frames over the captured WebSocket, `viewport-fit=cover`, and a feature-detected screen wake lock. A separate `web-mobile` tmux session on its own port is documented as optional and is not installed by default.
- **Consequences:** Mobile input no longer depends on the virtual keyboard for control keys, and the desktop page is unchanged. The startup `echo` line and service unit are untouched, so rollback is removing the second injected script. The toolbar can only send the fixed key table, the OSC 52 bridge stays write-only, and real-device feel (font size on a specific handset, iOS Safari wake lock support) remains a manual check.
- **Rollback:** Remove the mobile injection and cache-key input from `scripts/web-shell.sh`, delete `scripts/web-shell-mobile.js` and its tests, and drop this entry; the OSC 52 index rebuilds itself on the old key inputs.
