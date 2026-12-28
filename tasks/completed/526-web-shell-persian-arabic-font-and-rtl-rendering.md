# Task 526: Web shell Persian Arabic font and RTL rendering

**File:** `tasks/qa/526-web-shell-persian-arabic-font-and-rtl-rendering.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-28T08:21:46Z
**Started:** 2026-12-28T07:58:59Z
**Deadline:** 2026-12-28
**Estimate:** 1.5h

## Goal

Add Persian and Arabic font support (`Vazirmatn` / RTL-capable fallback stack) and proper RTL/BiDi text rendering in `web-shell` (`scripts/web-shell.sh`, `scripts/web-shell-proxy.py`, and injected `scripts/web-shell-*.js`) so Persian and Arabic text renders legibly and accurately in the web terminal.

## Manager's Notes

`[INFERRED]` constraints: Require a Discovery-First technical spike evaluating `xterm.js` RTL/BiDi shaping and font fallback so Persian and Arabic render cleanly without breaking LTR cursor geometry, ANSI escape sequences, or interactive TUIs (`tmux`, `vim`, `opencode`). Preserve `DESIGN.md` CDN-first zero-vendoring policy and existing `tests/test_web_shell.py` coverage.

Do not vendor font binaries. Load webfonts from a pinned CDN. Keep ASCII and TUI cursor alignment unchanged. The discovery spike must be verified before font or RTL implementation.

## Local TODOs

- [x] Run a discovery-first spike of `xterm.js` RTL/BiDi shaping and font fallback
- [x] Record spike evidence before any web-shell edit
- [x] Add Vazirmatn or an RTL-capable fallback stack through the CDN-first policy
- [x] Implement Persian and Arabic RTL/BiDi rendering in the web-shell scripts
- [x] Add Playwright visual or DOM checks plus offline `tests/test_web_shell.py` regressions
- [x] Confirm ASCII, ANSI, and TUI cursor alignment still hold

## Acceptance Criteria

- [x] Discovery spike is verified before implementation
- [x] Persian and Arabic font plus RTL rendering is implemented without breaking ASCII or TUI cursor alignment
- [x] Playwright visual or DOM checks pass for Persian and Arabic text
- [x] Offline `tests/test_web_shell.py` regression tests pass
- [x] `DESIGN.md` CDN-first zero-vendoring policy is preserved

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_web_shell.py
- **Expected result:** Offline web-shell regressions pass, and Playwright checks confirm Persian and Arabic rendering
- **Actual result:** RED selector exited 1 with `4 failed, 1 passed, 126 deselected in 5.97s` before script edits. After implementation and doc sync, the web-shell suite passed `131 passed in 82.86s`. The ordered post-doc command `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_web_shell.py tests/test_prompt_sync.py` passed `237 passed in 83.75s`. Live Chromium on ephemeral `127.0.0.1:59357` with `WEB_SHELL_RENDERER=dom` showed joined Persian and Arabic letterforms, restored `fontFamily` containing JetBrains Mono and Vazirmatn, loaded faces for both families, Google Fonts CSS and woff2 HTTP 200, ASCII ruler width `300` at cell `10`, and TUI box widths `320.25` / `320.03125` / `320.25`. `Alt+Shift+R` opened `#clws-rtl-reader` with Persian and Arabic paragraphs `dir="rtl"` and Vazirmatn in the computed font stack. `Escape` closed the drawer, `defaultPrevented` was true, and focus returned to `.xterm-helper-textarea`. `.xterm` stayed `ltr`. Font binary scan printed no files. The only console errors were the pre-existing Bootstrap Icons CDN CORS failure, which this diff did not touch. Ephemeral ttyd was stopped and production `127.0.0.1:7681` stayed up.
- **Exit code:** 0
- **RED command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_web_shell.py -k "renderer_overrides or rtl_script_injected or rtl_font_sync or chrome_vazirmatn or launcher_argv_defaults"` exited 1 before script edits.
- **Post-doc command:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_web_shell.py tests/test_prompt_sync.py` exited 0 with `237 passed in 83.75s`.
- **Syntax:** `bash -n scripts/web-shell.sh` exited 0. `node --check` on the six web-shell scripts exited 0. `grep -iE "</script|innerHTML" scripts/web-shell-rtl.js` exited 1.
- **Vendored fonts:** the maxdepth-4 font binary scan printed no paths.
- **Staged names before QA transition:** `git diff --cached --name-only` printed nothing. `.opencode/cognitive-mode.json` stayed unstaged.
- **QA Round 1 RED:** `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_web_shell.py -k "qa_round1_regressions"` exited 1. Raw rerun failed because `fonts.load` ran 4 times before the stylesheet `load` event.
- **QA Round 1 GREEN:** the same targeted command exited 0 with `3 passed, 129 deselected in 0.59s` when combined with the existing RTL reader and chrome tests. `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_web_shell.py` exited 0 with `132 passed in 84.74s`. `rtk test uv run --offline --project mcp-context-server --with pytest python -m pytest -q tests/test_web_shell.py tests/test_prompt_sync.py` exited 0 with `238 passed in 84.61s`. `node --check scripts/web-shell-rtl.js` exited 0. The `innerHTML` and closing-script grep exited 1.

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** RTL or font changes can shift xterm cursor geometry and break interactive TUIs.
- **Rollback plan:** Revert the web-shell font and RTL patch and restore the previous injected scripts.

---

## Execution Log & Reasoning

### Claim and spike record

- Planner `schedule_tasks` wrote `**Deadline:** 2026-12-28` and left `**Estimate:** 1.5h`.
- Planner `claim_next` moved the file to `tasks/in-progress/` and stamped `**Started:** 2026-12-28T07:58:59Z`. Status became `in-progress`. The live planner left `**File:**` on the backlog path, so only that header was normalized to the in-progress path.
- Assumption A1: the approved Option O1 blueprint is the implementation plan. Reason: the relay handoff is the Manager-approved implementation XML.
- Verified empirical spike evidence is in `context-reports/task-526-rtl-spike.md`. `ttyd 1.7.7` truncates `-t fontFamily` at the comma. `webgl` and `canvas` render disconnected Persian/Arabic, while `dom` joins letterforms. `document.fonts.ready` resolved with `0` faces until explicit `document.fonts.load`. `WEB_SHELL_SIDEBAR=0` lacked a font-sync refresh hook.
- Brainstorm: required. Winning `option_ref: O1` (`dom` default + `scripts/web-shell-rtl.js` + chrome parity). Deciding `tradeoff_refs: T1, T2, T3`. `O2` rejected because `webgl` breaks Persian/Arabic joining by default. `O3` rejected because `bicon`/`fribidi` are absent and forcing RTL on `.xterm-rows` breaks TUI cursor alignment.
- Stack-skill skip: repo root `/home/mohammad/cognitive-lead-hq`; markers `build.gradle.kts`, `pyproject.toml`, `package.json`; matched stack skills empty; reason: Web Shell is Bash, vanilla browser JavaScript, and pytest.
- Graph at claim time: `context-reports/graph_20261228_083135_853bd54b.json`, 15643 nodes, 27296 edges, coverage 107/107 files and 818/818 docs, complete.

### Implementation

- RED-first tests landed before script edits. The selector failed because the default renderer was still `webgl`, `scripts/web-shell-rtl.js` was missing, and the file-link preview font lacked Vazirmatn. The override test already passed.
- Created `scripts/web-shell-rtl.js`. The launcher now defaults `WEB_SHELL_RENDERER` to `dom`, injects the RTL script in both sidebar modes, and hashes `rtl_src` into the cache key. Chrome scripts use Vazirmatn and `dir="auto"` on dynamic labels. The sidebar gained `#web-shell-rtl-reader-btn`.
- `scripts/web-shell-filelinks.js` no longer reassigns `term.options`, because that assignment threw `Option "cols" can only be set in the constructor`.
- Living docs, ADR-026, `DESIGN.md`, and `CHANGELOG.md` were synced. `scripts/web-shell-proxy.py` and `.opencode/cognitive-mode.json` were left untouched.
- Assumption A2: the Bootstrap Icons CORS console error is outside this change. Reason: the launcher diff has no icon-link hunk, and the pinned stylesheet URL is unchanged.
- Assumption A3: production `web-shell.service` was not restarted. Reason: this handoff forbids that restart, so the live service still serves the previous cached index until a later authorized restart.

### QA Round 1 Hotfix

- QA Round 1 rejected V1-V4 inside `scripts/web-shell-rtl.js`. The task stayed in `tasks/qa/`.
- V1: `refreshTerminalFonts` now waits for `#web-shell-fonts` before `fonts.load`, and a synchronous `fonts.load` throw resolves fail-soft.
- V2: whitespace-only selection falls back to the viewport, and trailing blank rows are dropped before join.
- V3: `readTerminalSnapshot` reports `Terminal buffer unavailable`, the reader status uses `clws-rtl-reader-error`, and Copy writes `lastRenderedText`.
- V4: `CODE_TOKEN_RE` keeps leading `/` and `~/` inside path tokens and ignores empty backtick spans.
- RED exited 1 before the script edit. After the fix, web-shell passed 132 and the combined suite passed 238.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index b2bc8e5..256bae8 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -6,6 +6,10 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ## [Unreleased]

+### Added
+
+- Web Shell now defaults to the DOM renderer, restores the Vazirmatn terminal stack after ttyd truncates `fontFamily`, and adds an `Alt+Shift+R` RTL reading drawer with chrome `dir="auto"` parity (Task 526).
+
 ### Changed

 - Summarized large generated diffs on Brain QA and Relay attach in `mcp-brain-bridge`: lockfiles, generated `harnesses/` copies, and `R098`-`R100` `tasks/archive/` renames now attach as compact `--name-status` / `--stat` lines with 16-hex raw section digests, while hand-authored code, doc, and test hunks stay verbatim and the on-disk Factual Git Diff is unchanged. `BRAIN_DIFF_SUMMARIZE_GENERATED=0` restores the raw attach (Task 525).
diff --git a/DESIGN.md b/DESIGN.md
index 12753d3..0878c10 100644
--- a/DESIGN.md
+++ b/DESIGN.md
@@ -164,6 +164,7 @@ The workbench is the same instrument panel used as a chat. Tokens stay `--bg`, `
 - **Sidebar rail:** `260px` desktop sidebar on `--gd-surface`; `<= 859px` collapses into a `min(85vw, 300px)` slide-over drawer with `rgba(4,7,12,0.72)` backdrop.
 - **Active row:** 2px `solid var(--gd-accent)` leading border on the active session/window/pane row; hover lifts to `--gd-raised`.
 - **Focus Mode:** `Alt+Shift+F` toggles Focus Mode (hide sidebar/chrome; terminal/chat fills viewport). `Escape` exits Focus Mode in Brain ACP Chat; in Web Shell `Escape` closes drawer only (never steals TUI `Escape`).
+- **RTL Reader:** `Alt+Shift+R` toggles the Web Shell RTL / BiDi reading drawer (`#clws-rtl-reader`). `Escape` closes that drawer only while it is open.
 - **Theme toggle:** `Alt+Shift+L` toggles Light/Dark and persists preference (`bv_theme` in Brain ACP Chat, `web-shell-theme` in Web Shell).
 - **Restore bar:** floating pill Focus Restore Bar (`Show controls`, `Fullscreen` / `Exit FS`) remains reachable while focused/fullscreen.
 - **Minimal message actions:** compact message action buttons (`Copy`, `Copy fences`, `Expand all` / `Collapse all`, user `Copy` / `Reuse`, `HH:MM` tabular-nums timestamp) using `--gd-*` tokens; no bloated chrome.
@@ -177,6 +178,7 @@ Both the **Multi-Voice Composer Tray** (`brain-viewer`) and the **Web Shell Reco
 | --- | --- | --- | --- | --- |
 | **Multi-Voice Composer Tray** (`#voice-tray`, `#voice-clips-list`) | Tray hidden; `#btn-record-voice` ready (`--gd-muted` icon, badge hidden). | Recording/requesting/sending: `--gd-danger` dot + `--gd-text` status + tabular-nums timer; `#voice-clips-list` shows active clip count (up to 4). | Inline `--gd-danger` border/text message; queued clips and `blob:` URLs stay preserved for Retry or Download. | Clips ready (`--gd-surface`/`--gd-raised`): single clip mirrors `#voice-preview-audio` + Download; 2–4 clips list rows with `<audio>`, Download, and Remove. |
 | **Web Shell Reconnect Banner** (`#web-shell-reconnect-banner`) | Hidden while WebSocket is `OPEN` and steady (`#web-shell-conn-dot` `--gd-success`). | `reconnecting` / `offline`: floating pill (`--gd-raised`, `--gd-warning` border) with attempt/countdown text, `Retry now`, and `Reload`. | `auth_required` / `failed`: `--gd-danger` border with clear action copy (`Reload` or `Retry now` + `Reload`). | Transient `Reconnected` notice (`--gd-success` border, auto-hides after `2s`) while syncing sidebar dot and tmux tree. |
+| **Web Shell RTL Reader** (`#clws-rtl-reader`, `#web-shell-rtl-reader-btn`) | Drawer hidden; sidebar button `aria-pressed="false"`. | Open drawer shows viewport or selection text, `dir` per paragraph, and isolated LTR code tokens. | Clipboard or buffer failure writes `--gd-danger` text to `#clws-rtl-reader-status` and keeps the drawer open. | Copy success writes a polite status and leaves the drawer open until Close or `Escape`. |
 | **Icon Toolbars** (`.btn-icon-only`, `.clws-icon-btn`) | Hairline `--gd-border`, `--gd-muted`/`--gd-text` glyph, `aria-label` + `title` + `.sr-only` text. | Pressed/active (`aria-pressed="true"` / `.is-active`): `--gd-accent` border/text; recording mic uses `--gd-danger`. | Disabled/unavailable: `opacity: 0.45`, `cursor: not-allowed`; copy error swaps icon to `bi-exclamation-triangle`. | Transient confirmation swaps glyph (`bi-check2` / `bi-clipboard-check`) without shifting button width. |
 | **Install App Button** (`#btn-install-app`, `#web-shell-install-app`) | Hidden when already `display-mode: standalone` or before `beforeinstallprompt` fires. | Prompt in flight: button disabled (single-flight re-entrancy guard) while awaiting `userChoice`. | Dismissed or unavailable: button hides cleanly with zero thrown errors. | `accepted` / `appinstalled`: button hides and announces installation via polite live region. |
 | **Project & Relay Strip** (`#relay-status-bar`, `#relay-popover`) | `--gd-surface` pill (`Manual · Unbound`) + compact `.btn-icon-only` `bi-link-45deg` bind trigger (`32x32px` desktop / `44x44px` coarse touch). | `--gd-info` / `--gd-accent` pill (`<project_slug> · <mode>`) while a turn or export runs. | `--gd-danger` border/text naming invalid project root, binding conflict (`409`), or blocked gate while preserving manual XML copy. | `--gd-warning` gate highlight (`Plan ready`, `Clarification needed`, `PO closure pending`) paired with a gate-specific polite live announcement and browser notification. |
diff --git a/docs/web-shell.md b/docs/web-shell.md
index f91c965..1df58b4 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -47,7 +47,7 @@ Options via env (validated at startup; a malformed value exits 2):
 | `WEB_SHELL_MAX_CLIENTS`   | `4`        | Concurrent ttyd clients, 1..64                                                                             |
 | `WEB_SHELL_CHECK_ORIGIN`  | `1`        | Enforce a matching WebSocket `Origin` (`-O`); tunnel-verified, set `0` only if a proxy rewrites the Origin |
 | `WEB_SHELL_SCROLLBACK`    | `10000`    | xterm scrollback lines, 100..100000                                                                        |
-| `WEB_SHELL_RENDERER`      | `webgl`    | `webgl`, `canvas`, or `dom`                                                                                |
+| `WEB_SHELL_RENDERER`      | `dom`      | `webgl`, `canvas`, or `dom`. Default `dom` joins Persian and Arabic letterforms.                             |
 | `WEB_SHELL_SIDEBAR`       | `1`        | Mouse-clickable sessions sidebar (`0` disables)                                                            |
 | `WEB_SHELL_FILE_ROOTS`    | unset      | Colon-separated extra file-read roots for `POST /api/tmux/file`. Broad roots such as `$HOME` and `/` stay forbidden. |
 | `WEB_SHELL_LOG_DIR`       | unset      | Opt-in session transcript directory (see Session logging)                                                  |
@@ -199,13 +199,15 @@ The served page includes an in-place `Ctrl+b s` tmux tree sidebar

 - `Alt+Shift+L` toggles Light/Dark mode and persists the choice (`web-shell-theme`). The terminal xterm palette updates live (no reload) using the Graphite Desk Light/Dark ANSI tokens.
 - `Alt+Shift+F` toggles Focus Mode (hides sidebar/mobile bar and expands the terminal). A floating `Show controls` / `Fullscreen` pill remains reachable while focused. `Escape` closes only an open mobile drawer and never exits Focus Mode (TUI-safe).
-- Google Fonts v2 CDN (`Inter`, `JetBrains Mono`, `Vazirmatn`, `display=swap`) is injected into the cached `ttyd` index in BOTH sidebar and non-sidebar modes. `ttyd` uses `"JetBrains Mono", "Vazirmatn", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace` for terminal text.
+- Google Fonts v2 CDN (`Inter`, `JetBrains Mono`, `Vazirmatn`, `display=swap`) is injected into the cached `ttyd` index in BOTH sidebar and non-sidebar modes. `ttyd` 1.7.7 truncates the comma-separated `-t fontFamily` value, so `scripts/web-shell-rtl.js` restores `"JetBrains Mono", "Vazirmatn", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`, explicitly loads those faces, and refreshes the terminal.
+- Default renderer is `WEB_SHELL_RENDERER=dom`. Set `WEB_SHELL_RENDERER=webgl` only when the GPU renderer is required and disconnected Arabic letterforms are acceptable.
+- `Alt+Shift+R` opens the RTL Reading Drawer. Persian and Arabic paragraphs use `dir="rtl"`. Paths, URLs, flags, and file names stay isolated `dir="ltr"` code tokens. The xterm grid itself stays LTR so TUI cursor geometry is unchanged.
 - The proxy adds baseline HTTP security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`) to API/auth responses and to proxied HTTP responses.

 ## Persian / Arabic rendering and OS prerequisites

 - **Host runtime:** `scripts/web-shell.sh --tmux-attach` forces `LANG=C.UTF-8` when `LANG` is not UTF-8 and runs `tmux -u`, then propagates the locale with `tmux set-environment -g LANG` so Persian/Arabic glyphs pass cleanly through tmux to xterm.js.
-- **Linux workstation/host:** `sudo apt update && sudo apt install -y fonts-vazirmatn libfribidi-bin` (optional `fribidi` for visual bidi piping in CLI scripts). Set `WEB_SHELL_RENDERER=dom` in `~/.config/web-shell/env` when browser bidi shaping is preferred over the default `webgl` canvas renderer.
+- **Linux workstation/host:** `sudo apt update && sudo apt install -y fonts-vazirmatn libfribidi-bin` (optional `fribidi` for visual bidi piping in CLI scripts). The launcher defaults to `WEB_SHELL_RENDERER=dom` so the browser shapes Persian and Arabic. `scripts/web-shell-rtl.js` syncs the Vazirmatn fallback and provides the `Alt+Shift+R` reading drawer.
 - **Windows workstation:** use Windows Terminal, install `JetBrains Mono` and `Vazirmatn`, configure JetBrains Mono with Vazirmatn as fallback (DirectWrite handles Arabic/Persian shaping), and use UTF-8 (`chcp 65001`, or `LANG=C.UTF-8` inside WSL2).

 ## Modern TUI keyboard and copy/paste
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 7d7551e..5ee4ce4 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -1,5 +1,12 @@
 # Architectural Decisions: scripts

+## [2026-12-28] ADR-026: Web Shell defaults to DOM renderer with dedicated RTL font-sync and BiDi reader
+
+- **Context:** Empirical spike evidence showed ttyd 1.7.7 truncates `-t fontFamily` at the first comma, `webgl` and `canvas` draw disconnected Persian and Arabic letters, and `dom` joins those letterforms. `document.fonts.ready` could resolve before any face loaded. `WEB_SHELL_SIDEBAR=0` had no font-sync refresh hook. `bicon` and `fribidi` were absent, and forcing RTL on `.xterm-rows` would break TUI cursor alignment.
+- **Decision:** Default `WEB_SHELL_RENDERER` to `dom`. Inject `scripts/web-shell-rtl.js` in both sidebar modes before the sidebar script. That script restores the JetBrains Mono plus Vazirmatn stack, explicitly loads the faces, clears the glyph atlas, and opens an `Alt+Shift+R` reading drawer. The xterm grid stays LTR. Chrome surfaces use `--gd-sans` with Vazirmatn and `dir="auto"` on dynamic labels.
+- **Consequences:** Persian and Arabic render joined by default. Operators who need the GPU renderer can set `WEB_SHELL_RENDERER=webgl`. The cached index hash includes the RTL script. Production `web-shell.service` picks up the new index only after a later restart.
+- **Rollback:** Restore `WEB_SHELL_RENDERER` default `webgl`, remove `scripts/web-shell-rtl.js` injection, and revert the chrome typography edits.
+
 ## [2026-12-27] ADR-025: Assembler defaults resolve from the repository root

 - **Context:** `assemble()`, `check_freshness()`, and the CLI defaulted to CWD-relative `prompts/` and `system-prompt.md`, so `--check` failed when launched from outside the repository.
diff --git a/scripts/README.md b/scripts/README.md
index 35d0ddb..4b7c248 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -9,13 +9,14 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). Harness prompt copies are written as `prompts/system-prompt.md`.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags. `grok-brain` also sets `--cwd` to `harnesses/cognitive-lead-grok/brain-profile` and `--disallowed-tools` from that profile, because `tools: []` does not drop the Grok catalog.
-- `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the sessions sidebar, the mobile layer, the file-link layer, the notification layer, and the two-tier auto-reconnect engine (`web-shell-reconnect.js`); UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, terminal font is JetBrains Mono stack, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
+- `web-shell.sh` — Localhost-only web shell: launches `scripts/web-shell-proxy.py` fronting internal `ttyd` when `WEB_SHELL_SIDEBAR=1` (or execs `ttyd` directly when `WEB_SHELL_SIDEBAR=0`). Basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` client-tag/fallback routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus Google Fonts v2 CDN head (both sidebar modes), the OSC 52 bridge, the RTL font-sync and reading drawer (`web-shell-rtl.js`), the sessions sidebar, the mobile layer, the file-link layer, the notification layer, and the two-tier auto-reconnect engine (`web-shell-reconnect.js`); UTF-8 `LANG` is enforced before the first tmux call with `tmux -u` and `set-environment -g LANG`; `--tmux-attach` creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` including `xterm*:hyperlinks`, unsets stale bare global `refresh-client -S` hooks, records optional `@clws_tty_<client_tag>`, opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `rightClickSelectsWord=false` preserves TUI paste, default renderer is `dom`, the terminal font stack is JetBrains Mono plus Vazirmatn after `web-shell-rtl.js` restores the ttyd-truncated `fontFamily`, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md` and ADR-026.
 - `web-shell-proxy.py` — Stdlib-only `asyncio` loopback HTTP/WebSocket reverse proxy and `/api/tmux/*` control plane (`GET /api/tmux/tree`, `POST /api/tmux/{switch,new-session,new-window,kill-session,file}`): constant-time Basic auth (`hmac.compare_digest`), public `GET`-only static PWA routes (`/manifest.webmanifest`, `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, `/icon-maskable-512.png` with pure-stdlib Graphite Desk PNG/SVG icons; `/` and `/sw.js` and `/api/tmux/*` stay strictly `401` without auth), strict `Origin`/CSRF (`403`), `application/json` (`415`), header/body bounds (`431`/`413`), regex input allowlists, raw bidirectional `/ws` tunnel stripping untrusted `?arg=`, per-tab `@clws_tty_<id>` client isolation (`409` if ambiguous), `asyncio.Lock`-serialized `kill-session` with multi-client migration to a deterministic fallback and `409` last-session refusal, baseline security headers on API/auth and proxied HTTP responses (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), tmux bell flags on the session tree, authenticated zero-cache `GET /sw.js`, and clean `SIGTERM` child reap without touching tmux. See `docs/web-shell.md` and ADR-016 / ADR-023.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
 - `web-shell-sidebar.js` — In-place `Ctrl+b s` tmux tree sidebar (Node-testable validators, `normalizeTreePayload`, `appendClientIdToWsUrl`, `DESIGN.md` Graphite Desk expandable `sessions -> windows -> panes` UI, `textContent`-only rendering, 260px desktop rail / mobile drawer, Light/Dark + Focus/Fullscreen controls, in-place switch/new-session/new-window, poll-safe two-click `×` -> `?` session close control with non-destructive inline action errors, paste control, bell badges, rising-edge background alerts, a 10-second hidden-tab poll while alerts are enabled, and service-worker session focus). See `docs/web-shell.md` and ADR-016.
 - `web-shell-tmux-restore.sh` — Bounded tmux-resurrect boot restore wrapper (validated timeout, once-per-server guard, process-group spinner cleanup). See ADR-015.
 - `web-shell-notify.js` — Active-pane OSC/BEL notification parser and `Alerts` popover, injected after the file-link layer. Parses `OSC 9`, `OSC 777`, `OSC 99`, standalone `BEL`, and one tmux DCS unwrap. Ignores progress OSC, capability probes, and oversized OSC payloads. Registers zero-cache `/sw.js`, requests permission only on click, and renders the popover with `textContent` only. See `docs/web-shell.md` and ADR-021.
 - `web-shell-filelinks.js` — Clickable TUI file links injected after the mobile layer: OSC 8, `~/`, and wrapped plain paths, capture-phase click interception on mouse-reporting TUIs, 4-row box-wrap stitching, lazy first-click bind, plain-click copy through CSRF-protected `POST /api/tmux/file`, optional preview drawer on `Alt+Click` or toast `Preview`, `textContent`-only toast and drawer, and a request-sequence guard. Error toasts offer `Copy path` and `Dismiss` when a read is rejected. Reads stay inside the active pane git root or `WEB_SHELL_FILE_ROOTS`, with a secret denylist, symlink containment, regular-file-only opens, and a 1 MiB UTF-8 cap. See `docs/web-shell.md`, ADR-019, and ADR-020.
+- `web-shell-rtl.js` — Restores the JetBrains Mono plus Vazirmatn terminal stack after ttyd truncates `fontFamily`, loads those faces, and opens the `Alt+Shift+R` RTL reading drawer without changing xterm LTR cursor geometry. Injected in both sidebar modes. See `docs/web-shell.md` and ADR-026.
 - `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 14px/15px via `window.term` with `clws_font_size_v1` user override in `10..28`, 44px toolbar sending ttyd INPUT frames including `^R` copy-mode search, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
 - `web-shell-reconnect.js` — Automatic two-tier WebSocket reconnect engine (Node-testable `createReconnectController`, `GRACE_MS=400`, `GET /token` probe with exponential backoff `1s..15s`, Tier 1 synthetic `Enter`, Tier 2 `3-per-60s` bounded reload guard in `sessionStorage` `clws_reload_guard_v1`, standalone `#web-shell-reconnect-banner` using `DESIGN.md` tokens, zero `innerHTML`, works under both `SIDEBAR=1` and `SIDEBAR=0`, exposes `win.__clwsReconnect`). See `docs/web-shell.md` and ADR-022.
 - `web-shell.tmux.conf` — Canonical tmux persistence config, installed as `~/.config/tmux/tmux.conf`: `tmux-resurrect` + `tmux-continuum` settings with `if-shell`-guarded plugin sourcing and the bounded `run-shell -b` restore wrapper. See ADR-015.
diff --git a/scripts/web-shell-filelinks.js b/scripts/web-shell-filelinks.js
index 7e5ccaf..ece898e 100644
--- a/scripts/web-shell-filelinks.js
+++ b/scripts/web-shell-filelinks.js
@@ -745,7 +745,7 @@
         ".clws-sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;}" +
         "@media (pointer: coarse){#clws-filelinks-toast button,#clws-filelinks-drawer button{min-height:44px;min-width:44px;}}" +
         "#clws-filelinks-toast button:focus,#clws-filelinks-drawer button:focus{outline:2px solid var(--gd-accent, #5eead4);}" +
-        "#clws-filelinks-drawer pre{white-space:pre-wrap;font-family:var(--gd-mono, \"JetBrains Mono\", ui-monospace, monospace);font-size:13.5px;line-height:1.55;color:var(--gd-text, #e6ebf2);}";
+        "#clws-filelinks-drawer pre{white-space:pre-wrap;font-family:var(--gd-mono, \"JetBrains Mono\", \"Vazirmatn\", ui-monospace, monospace);font-size:13.5px;line-height:1.55;color:var(--gd-text, #e6ebf2);}";
       if (doc.head && doc.head.appendChild) {
         doc.head.appendChild(style);
       } else if (doc.body) {
@@ -795,6 +795,7 @@
       toast.id = "clws-filelinks-toast";
       toast.setAttribute("role", "status");
       toast.setAttribute("aria-live", "polite");
+      toast.setAttribute("dir", "auto");
       toast.hidden = true;
       doc.body.appendChild(toast);
       return toast;
@@ -907,6 +908,7 @@
         String(payload.line_count || 0) +
         " lines";
       var pre = doc.createElement("pre");
+      pre.setAttribute("dir", "auto");
       // Empty regular files still open; say so instead of showing a blank preview.
       if ((payload.size_bytes || 0) === 0 && !(payload.content || "")) {
         pre.textContent = "Empty file (0 B)";
@@ -1143,7 +1145,11 @@
     }

     function bindTerm(term) {
-      term.options = term.options || {};
+      // Never reassign term.options. xterm treats cols/rows as constructor-only,
+      // and replacing the options object copies those keys and throws.
+      if (!term.options) {
+        return;
+      }
       term.options.linkHandler = {
         activate: function (event, uri) {
           var parsed = parseFileUri(uri);
diff --git a/scripts/web-shell-notify.js b/scripts/web-shell-notify.js
index 1771b92..34a12d3 100644
--- a/scripts/web-shell-notify.js
+++ b/scripts/web-shell-notify.js
@@ -691,7 +691,7 @@
         style.setAttribute("id", "clws-notify-style");
       }
       style.textContent =
-        "#clws-notify-popover{position:fixed;top:52px;right:12px;z-index:2147483000;min-width:240px;max-width:min(320px,calc(100vw - 24px));display:flex;flex-direction:column;gap:8px;padding:12px;border-radius:8px;background:var(--gd-surface,#141a23);border:1px solid var(--gd-border,#263141);color:var(--gd-text,#e6ebf2);box-shadow:0 12px 30px rgba(0,0,0,0.35);font:14px/1.45 var(--gd-sans,Inter,Vazirmatn,sans-serif)}" +
+        "#clws-notify-popover{position:fixed;top:52px;right:12px;z-index:2147483000;min-width:240px;max-width:min(320px,calc(100vw - 24px));display:flex;flex-direction:column;gap:8px;padding:12px;border-radius:8px;background:var(--gd-surface,#141a23);border:1px solid var(--gd-border,#263141);color:var(--gd-text,#e6ebf2);box-shadow:0 12px 30px rgba(0,0,0,0.35);font:14px/1.45 var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif)}" +
         "#clws-notify-popover[hidden]{display:none}" +
         "#clws-notify-popover label{display:flex;align-items:center;gap:8px;min-height:32px;cursor:pointer;font-size:13.5px}" +
         "#clws-notify-popover button{min-height:32px;padding:4px 10px;border-radius:6px;background:var(--gd-raised,#1b2430);border:1px solid var(--gd-border,#263141);color:var(--gd-text,#e6ebf2);cursor:pointer;font-size:13px}" +
@@ -727,6 +727,7 @@
         status.setAttribute("id", "clws-notify-permission-status");
         status.setAttribute("role", "status");
         status.setAttribute("aria-live", "polite");
+        status.setAttribute("dir", "auto");
       }

       var permBtn = doc.createElement("button");
diff --git a/scripts/web-shell-osc52.js b/scripts/web-shell-osc52.js
index 353a5f0..ebdfc13 100644
--- a/scripts/web-shell-osc52.js
+++ b/scripts/web-shell-osc52.js
@@ -307,13 +307,14 @@
     btn.style.right = "16px";
     btn.style.bottom = "16px";
     btn.style.zIndex = "2147483647";
-    btn.style.background = "#111827";
-    btn.style.color = "#f9fafb";
-    btn.style.border = "2px solid #38bdf8";
+    btn.style.background = "var(--gd-surface, #141a23)";
+    btn.style.color = "var(--gd-text, #e6ebf2)";
+    btn.style.border = "2px solid var(--gd-accent, #5eead4)";
     btn.style.borderRadius = "6px";
     btn.style.padding = "10px 14px";
-    btn.style.fontFamily = "system-ui, -apple-system, sans-serif";
+    btn.style.fontFamily = "var(--gd-sans, \"Inter\", \"Vazirmatn\", system-ui, -apple-system, sans-serif)";
     btn.style.fontSize = "14px";
+    btn.setAttribute("dir", "auto");
     btn.style.cursor = "pointer";

     var dismissed = false;
@@ -587,13 +588,14 @@
       pill.style.right = "16px";
       pill.style.bottom = "16px";
       pill.style.zIndex = "2147483647";
-      pill.style.background = "#141a23";
-      pill.style.color = "#e6ebf2";
-      pill.style.border = "1px solid #5eead4";
+      pill.style.background = "var(--gd-surface, #141a23)";
+      pill.style.color = "var(--gd-text, #e6ebf2)";
+      pill.style.border = "1px solid var(--gd-accent, #5eead4)";
       pill.style.borderRadius = "6px";
       pill.style.padding = "8px 12px";
-      pill.style.fontFamily = "system-ui, -apple-system, sans-serif";
+      pill.style.fontFamily = "var(--gd-sans, \"Inter\", \"Vazirmatn\", system-ui, -apple-system, sans-serif)";
       pill.style.fontSize = "13px";
+      pill.setAttribute("dir", "auto");
       pill.style.pointerEvents = "none";
       document.body.appendChild(pill);
       setTimeout(function () {
diff --git a/scripts/web-shell-reconnect.js b/scripts/web-shell-reconnect.js
index 62eef6d..f1c79bd 100644
--- a/scripts/web-shell-reconnect.js
+++ b/scripts/web-shell-reconnect.js
@@ -591,7 +591,7 @@
         "display:flex;align-items:center;gap:10px;padding:8px 14px;border-radius:999px;" +
         "background:var(--gd-raised,#1b2430);color:var(--gd-text,#e6ebf2);" +
         "border:1px solid var(--gd-warning,#fbbf24);box-shadow:0 8px 24px rgba(0,0,0,0.4);" +
-        "font:500 14px/1.35 var(--gd-sans,Inter,Vazirmatn,system-ui,-apple-system,sans-serif);max-width:calc(100vw - 24px)}" +
+        "font:500 14px/1.35 var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif);max-width:calc(100vw - 24px)}" +
         "#web-shell-reconnect-banner[hidden]{display:none}" +
         "#web-shell-reconnect-banner[data-state=auth_required],#web-shell-reconnect-banner[data-state=failed]{border-color:var(--gd-danger,#f87171)}" +
         "#web-shell-reconnect-banner[data-state=connected]{border-color:var(--gd-success,#34d399)}" +
@@ -619,6 +619,7 @@

       var textEl = doc.createElement("span");
       textEl.id = "web-shell-reconnect-text";
+      textEl.setAttribute("dir", "auto");
       var retryBtn = doc.createElement("button");
       retryBtn.id = "web-shell-reconnect-retry";
       retryBtn.type = "button";
diff --git a/scripts/web-shell-rtl.js b/scripts/web-shell-rtl.js
new file mode 100644
index 0000000..c4ff7c5
--- /dev/null
+++ b/scripts/web-shell-rtl.js
@@ -0,0 +1,782 @@
+// Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+/**
+ * Web Shell RTL font sync and BiDi reading drawer.
+ *
+ * ttyd 1.7.7 truncates a comma-separated -t fontFamily value, so this script
+ * restores the full JetBrains Mono + Vazirmatn stack after the terminal mounts.
+ * The DOM renderer joins Persian and Arabic letterforms. The terminal grid stays
+ * LTR so TUI cursor geometry is unchanged. Alt+Shift+R opens a reading drawer
+ * that applies dir per paragraph and isolates code, URL, path, and flag tokens.
+ *
+ * Security invariants:
+ * - No closing script tag literal, because this file is inlined into the ttyd index.
+ * - No markup assignment. The drawer is built with createElement and textContent.
+ * - Never mutate .xterm direction, rows, or cursor geometry.
+ * - Selection extraction is capped at 64 KiB. Missing buffers fail soft.
+ */
+(function (root) {
+  "use strict";
+
+  /** Full terminal stack. ttyd may truncate the launcher value at the first comma. */
+  var TERMINAL_FONT_FAMILY =
+    '"JetBrains Mono", "Vazirmatn", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
+  /** First strong RTL scalars: Hebrew, Arabic, and Arabic presentation forms. */
+  var RTL_STRONG_RE = /[\u0590-\u05FF\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]/;
+  /** First strong LTR scalars: Latin and Greek/Cyrillic letters. */
+  var LTR_STRONG_RE = /[A-Za-z\u00C0-\u024F\u0370-\u052F]/;
+  /**
+   * One linear pass over inline technical tokens.
+   * Alternatives are disjoint and use bounded character classes, so the scan stays linear.
+   */
+  var CODE_TOKEN_RE =
+    /`[^`\n]*`|https?:\/\/[^\s<>"']+|(?:[A-Za-z0-9._+-]+\/)+[A-Za-z0-9._+-]+|--[A-Za-z][A-Za-z0-9-]*|\b[A-Za-z0-9][A-Za-z0-9._-]*\.[A-Za-z][A-Za-z0-9]{0,14}\b/g;
+  /** Hard cap for copied or selected terminal text. */
+  var SELECTION_CAP = 64 * 1024;
+  /** Bound font and stylesheet waits so a missing CDN cannot hang the page. */
+  var FONT_WAIT_MS = 3000;
+
+  var drawerOpen = false;
+  var toggleListeners = [];
+  var installedWin = null;
+  var installedDoc = null;
+
+  /**
+   * Strip CSI, OSC, and single-byte ESC sequences from terminal text.
+   * @param {string} text Raw terminal text.
+   * @returns {string} Text without ANSI escapes.
+   */
+  function stripAnsi(text) {
+    return String(text == null ? "" : text)
+      .replace(/\x1b\[[0-9;?]*[ -/]*[@-~]/g, "")
+      .replace(/\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)/g, "")
+      .replace(/\x1b[@-Z\\-_]/g, "");
+  }
+
+  /**
+   * Return true when the string contains at least one strong RTL scalar.
+   * @param {string} text Candidate text.
+   * @returns {boolean}
+   */
+  function hasRtlText(text) {
+    return RTL_STRONG_RE.test(String(text == null ? "" : text));
+  }
+
+  /**
+   * Choose paragraph direction from the first strong character.
+   * Digits, punctuation, and whitespace are skipped. No strong character means LTR.
+   * @param {string} text Paragraph text.
+   * @returns {"rtl"|"ltr"}
+   */
+  function detectDir(text) {
+    var value = String(text == null ? "" : text);
+    for (var i = 0; i < value.length; i++) {
+      var ch = value.charAt(i);
+      if (RTL_STRONG_RE.test(ch)) {
+        return "rtl";
+      }
+      if (LTR_STRONG_RE.test(ch)) {
+        return "ltr";
+      }
+    }
+    return "ltr";
+  }
+
+  /**
+   * Split one line into prose and isolated technical tokens.
+   * @param {string} text Source line.
+   * @returns {Array<{type: string, text: string}>}
+   */
+  function tokenizeBidiInline(text) {
+    var value = String(text == null ? "" : text);
+    var tokens = [];
+    var last = 0;
+    CODE_TOKEN_RE.lastIndex = 0;
+    var match;
+    while ((match = CODE_TOKEN_RE.exec(value))) {
+      if (match.index > last) {
+        tokens.push({ type: "text", text: value.slice(last, match.index) });
+      }
+      var raw = match[0];
+      // Backtick spans keep their inner text and drop the delimiters.
+      if (raw.charAt(0) === "`" && raw.charAt(raw.length - 1) === "`" && raw.length >= 2) {
+        raw = raw.slice(1, -1);
+      }
+      tokens.push({ type: "code", text: raw });
+      last = match.index + match[0].length;
+      if (match[0].length === 0) {
+        CODE_TOKEN_RE.lastIndex += 1;
+      }
+    }
+    if (last < value.length) {
+      tokens.push({ type: "text", text: value.slice(last) });
+    }
+    if (!tokens.length) {
+      tokens.push({ type: "text", text: value });
+    }
+    return tokens;
+  }
+
+  /**
+   * Prefer a non-empty terminal selection, otherwise stitch the visible viewport.
+   * Wrapped rows (`isWrapped`) join without a newline. Failures return an empty string.
+   * @param {object} term xterm handle.
+   * @returns {string}
+   */
+  function extractTerminalLines(term) {
+    if (!term) {
+      return "";
+    }
+    try {
+      if (typeof term.getSelection === "function") {
+        var selected = term.getSelection();
+        if (selected) {
+          selected = String(selected);
+          if (selected.length > SELECTION_CAP) {
+            selected = selected.slice(0, SELECTION_CAP);
+          }
+          return stripAnsi(selected);
+        }
+      }
+    } catch (_selErr) {
+      // A hostile or partial term handle must not break the drawer.
+    }
+    try {
+      var buf = term.buffer && term.buffer.active;
+      if (!buf || typeof buf.getLine !== "function") {
+        return "";
+      }
+      var rowCount = Math.min(Math.max(Number(term.rows) || 0, 0), 200);
+      var base = Number(buf.baseY) || 0;
+      var lines = [];
+      var current = "";
+      var sawRow = false;
+      for (var y = 0; y < rowCount; y++) {
+        var line = buf.getLine(base + y);
+        if (!line) {
+          continue;
+        }
+        sawRow = true;
+        var piece = "";
+        if (typeof line.translateToString === "function") {
+          piece = line.translateToString(true);
+        }
+        piece = stripAnsi(piece);
+        // Wrapped continuation rows belong to the previous logical line.
+        if (line.isWrapped) {
+          current += piece;
+        } else {
+          if (sawRow && (current || lines.length)) {
+            lines.push(current);
+          }
+          current = piece;
+        }
+      }
+      if (current) {
+        lines.push(current);
+      }
+      var joined = lines.join("\n");
+      if (joined.length > SELECTION_CAP) {
+        joined = joined.slice(0, SELECTION_CAP);
+      }
+      return joined;
+    } catch (_bufErr) {
+      return "";
+    }
+  }
+
+  /**
+   * Apply the full terminal font stack immediately.
+   * @param {object} term xterm handle.
+   */
+  function applyTerminalFontStack(term) {
+    if (!term || !term.options) {
+      return;
+    }
+    try {
+      term.options.fontFamily = TERMINAL_FONT_FAMILY;
+    } catch (_fontErr) {
+      // Some xterm builds expose a read-only options object during teardown.
+    }
+  }
+
+  /**
+   * Resolve after a promise, a timeout, or a rejection. Never rejects.
+   * @param {Promise} promise Candidate promise.
+   * @param {number} ms Timeout.
+   * @returns {Promise<void>}
+   */
+  function settleWithTimeout(promise, ms) {
+    return new Promise(function (resolve) {
+      var done = false;
+      var timer = setTimeout(function () {
+        if (!done) {
+          done = true;
+          resolve();
+        }
+      }, ms);
+      Promise.resolve(promise).then(
+        function () {
+          if (!done) {
+            done = true;
+            clearTimeout(timer);
+            resolve();
+          }
+        },
+        function () {
+          if (!done) {
+            done = true;
+            clearTimeout(timer);
+            resolve();
+          }
+        }
+      );
+    });
+  }
+
+  /**
+   * Wait for the Google Fonts stylesheet when it is still loading.
+   * @param {Document} doc Page document.
+   * @returns {Promise<void>}
+   */
+  function waitForFontsStylesheet(doc) {
+    return new Promise(function (resolve) {
+      if (!doc || typeof doc.getElementById !== "function") {
+        resolve();
+        return;
+      }
+      var link = doc.getElementById("web-shell-fonts");
+      if (!link) {
+        resolve();
+        return;
+      }
+      var sheetReady = false;
+      try {
+        sheetReady = !!(link.sheet || link.relList);
+      } catch (_sheetErr) {
+        sheetReady = false;
+      }
+      if (sheetReady && link.sheet) {
+        resolve();
+        return;
+      }
+      var finished = false;
+      var timer = setTimeout(function () {
+        if (!finished) {
+          finished = true;
+          resolve();
+        }
+      }, FONT_WAIT_MS);
+      function finish() {
+        if (finished) {
+          return;
+        }
+        finished = true;
+        clearTimeout(timer);
+        resolve();
+      }
+      if (typeof link.addEventListener === "function") {
+        link.addEventListener("load", finish);
+        link.addEventListener("error", finish);
+      } else {
+        finish();
+      }
+    });
+  }
+
+  /**
+   * Re-apply the font stack, explicitly load JetBrains Mono and Vazirmatn, then
+   * clear the glyph atlas and refit. CDN failures restore the stack and still refresh.
+   * @param {Window} win Window handle.
+   * @param {Document} doc Document handle.
+   * @param {object} term xterm handle.
+   * @returns {Promise<void>}
+   */
+  function refreshTerminalFonts(win, doc, term) {
+    applyTerminalFontStack(term);
+    var fonts = doc && doc.fonts;
+    var waits = [waitForFontsStylesheet(doc)];
+    if (fonts && typeof fonts.load === "function") {
+      waits.push(
+        settleWithTimeout(fonts.load('400 16px "JetBrains Mono"', "0123"), FONT_WAIT_MS)
+      );
+      waits.push(
+        settleWithTimeout(fonts.load('400 16px "Vazirmatn"', "سلام مرحبا"), FONT_WAIT_MS)
+      );
+    }
+    if (fonts && fonts.ready) {
+      waits.push(settleWithTimeout(fonts.ready, FONT_WAIT_MS));
+    }
+    return Promise.all(waits).then(
+      function () {
+        applyTerminalFontStack(term);
+        try {
+          if (term && typeof term.clearTextureAtlas === "function") {
+            term.clearTextureAtlas();
+          }
+        } catch (_atlasErr) {}
+        try {
+          if (term && typeof term.refresh === "function") {
+            var last = Math.max(0, (Number(term.rows) || 1) - 1);
+            term.refresh(0, last);
+          }
+        } catch (_refreshErr) {}
+        try {
+          if (term && typeof term.fit === "function") {
+            term.fit();
+          }
+        } catch (_fitErr) {}
+      },
+      function () {
+        applyTerminalFontStack(term);
+        try {
+          if (term && typeof term.refresh === "function") {
+            term.refresh(0, Math.max(0, (Number(term.rows) || 1) - 1));
+          }
+        } catch (_refreshErr2) {}
+        try {
+          if (term && typeof term.fit === "function") {
+            term.fit();
+          }
+        } catch (_fitErr2) {}
+      }
+    );
+  }
+
+  /**
+   * Build one icon button for the reader chrome.
+   * @param {Document} doc Document.
+   * @param {string} id Element id.
+   * @param {string} icon Bootstrap icon class.
+   * @param {string} label Accessible name.
+   * @returns {HTMLButtonElement}
+   */
+  function makeIconButton(doc, id, icon, label) {
+    var btn = doc.createElement("button");
+    btn.id = id;
+    btn.type = "button";
+    btn.className = "clws-icon-btn";
+    btn.setAttribute("aria-label", label);
+    btn.setAttribute("title", label);
+    var glyph = doc.createElement("i");
+    glyph.className = "bi " + icon;
+    glyph.setAttribute("aria-hidden", "true");
+    var sr = doc.createElement("span");
+    sr.className = "clws-sr-only";
+    sr.textContent = label;
+    btn.appendChild(glyph);
+    btn.appendChild(sr);
+    return btn;
+  }
+
+  /**
+   * Remove every child node without markup assignment.
+   * @param {Node} node Parent node.
+   */
+  function clearNode(node) {
+    if (!node) {
+      return;
+    }
+    while (node.children && node.children.length) {
+      node.removeChild(node.children[0]);
+    }
+    node.textContent = "";
+  }
+
+  /**
+   * Write a polite status line. Error text uses the danger token via a class.
+   * @param {Document} doc Document.
+   * @param {string} message Status text.
+   * @param {boolean} isError Whether this is a failure.
+   */
+  function setReaderStatus(doc, message, isError) {
+    var status = doc && doc.getElementById ? doc.getElementById("clws-rtl-reader-status") : null;
+    if (!status) {
+      return;
+    }
+    status.textContent = message || "";
+    status.className = isError ? "clws-rtl-reader-error" : "";
+  }
+
+  /**
+   * Ensure the reader stylesheet exists once.
+   * @param {Document} doc Document.
+   */
+  function ensureReaderStyle(doc) {
+    if (!doc || doc.getElementById("clws-rtl-reader-style")) {
+      return;
+    }
+    var style = doc.createElement("style");
+    style.id = "clws-rtl-reader-style";
+    style.textContent =
+      "#clws-rtl-reader{position:fixed;inset-block:0;inset-inline-end:0;z-index:2147483646;width:min(420px,100vw);box-sizing:border-box;display:flex;flex-direction:column;gap:8px;padding-block:12px;padding-inline:12px;background:var(--gd-surface,#141A23);color:var(--gd-text,#E6EBF2);border-inline-start:1px solid var(--gd-border,#263141);font:14px/1.55 var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif)}" +
+      "#clws-rtl-reader[hidden]{display:none}" +
+      "#clws-rtl-reader .clws-rtl-reader-head{display:flex;align-items:center;justify-content:space-between;gap:8px}" +
+      "#clws-rtl-reader .clws-icon-btn{display:inline-flex;align-items:center;justify-content:center;min-width:32px;min-height:32px;padding:4px 6px;border-radius:6px;border:1px solid var(--gd-border,#263141);background:var(--gd-raised,#1B2430);color:var(--gd-text,#E6EBF2);cursor:pointer}" +
+      "#clws-rtl-reader .clws-icon-btn:focus-visible{outline:2px solid var(--gd-accent,#5EEAD4);outline-offset:2px}" +
+      "#clws-rtl-reader-body{overflow:auto;flex:1;min-height:0}" +
+      "#clws-rtl-reader-body p{margin-block:6px;margin-inline:0}" +
+      "#clws-rtl-reader .clws-rtl-empty{font-style:italic;color:var(--gd-muted,#8C99AB)}" +
+      "#clws-rtl-reader-status{min-height:18px;color:var(--gd-muted,#8C99AB);font-size:13px}" +
+      "#clws-rtl-reader-status.clws-rtl-reader-error{color:var(--gd-danger,#F87171)}" +
+      ".clws-rtl-code{font-family:var(--gd-mono,\"JetBrains Mono\",\"Vazirmatn\",ui-monospace,monospace);unicode-bidi:isolate;direction:ltr}" +
+      ".clws-sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}" +
+      "@media (pointer:coarse){#clws-rtl-reader .clws-icon-btn{min-width:44px;min-height:44px}}";
+    if (doc.head && typeof doc.head.appendChild === "function") {
+      doc.head.appendChild(style);
+    } else if (doc.body) {
+      doc.body.appendChild(style);
+    }
+  }
+
+  /**
+   * Create the hidden reader drawer.
+   * @param {Document} doc Document.
+   * @returns {HTMLElement|null}
+   */
+  function ensureReader(doc) {
+    if (!doc || typeof doc.createElement !== "function" || !doc.body) {
+      return null;
+    }
+    ensureReaderStyle(doc);
+    var drawer = doc.getElementById("clws-rtl-reader");
+    if (drawer) {
+      return drawer;
+    }
+    drawer = doc.createElement("div");
+    drawer.id = "clws-rtl-reader";
+    drawer.hidden = true;
+    drawer.setAttribute("role", "dialog");
+    drawer.setAttribute("aria-modal", "false");
+    drawer.setAttribute("aria-label", "RTL / BiDi Terminal Reader");
+    var head = doc.createElement("div");
+    head.className = "clws-rtl-reader-head";
+    var title = doc.createElement("div");
+    title.textContent = "RTL Reader";
+    var actions = doc.createElement("div");
+    var refreshBtn = makeIconButton(doc, "clws-rtl-reader-refresh", "bi-arrow-clockwise", "Refresh");
+    var copyBtn = makeIconButton(doc, "clws-rtl-reader-copy", "bi-clipboard", "Copy");
+    var closeBtn = makeIconButton(doc, "clws-rtl-reader-close", "bi-x-lg", "Close");
+    actions.appendChild(refreshBtn);
+    actions.appendChild(copyBtn);
+    actions.appendChild(closeBtn);
+    head.appendChild(title);
+    head.appendChild(actions);
+    var status = doc.createElement("div");
+    status.id = "clws-rtl-reader-status";
+    status.setAttribute("role", "status");
+    status.setAttribute("aria-live", "polite");
+    var body = doc.createElement("div");
+    body.id = "clws-rtl-reader-body";
+    drawer.appendChild(head);
+    drawer.appendChild(status);
+    drawer.appendChild(body);
+    doc.body.appendChild(drawer);
+    refreshBtn.addEventListener("click", function () {
+      renderReader(doc, currentTerm());
+    });
+    copyBtn.addEventListener("click", function () {
+      copyReaderText(doc);
+    });
+    closeBtn.addEventListener("click", function () {
+      closeReader(doc);
+    });
+    return drawer;
+  }
+
+  /**
+   * Resolve the live terminal handle.
+   * @returns {object|null}
+   */
+  function currentTerm() {
+    if (installedWin && installedWin.term) {
+      return installedWin.term;
+    }
+    return null;
+  }
+
+  /**
+   * Notify sidebar and other chrome that the drawer open state changed.
+   * @param {boolean} open Whether the drawer is open.
+   */
+  function emitToggle(open) {
+    for (var i = 0; i < toggleListeners.length; i++) {
+      try {
+        toggleListeners[i](open);
+      } catch (_cbErr) {}
+    }
+  }
+
+  /**
+   * Render extracted terminal lines into the drawer body.
+   * @param {Document} doc Document.
+   * @param {object} term xterm handle.
+   */
+  function renderReader(doc, term) {
+    var drawer = ensureReader(doc);
+    if (!drawer) {
+      return;
+    }
+    var body = doc.getElementById("clws-rtl-reader-body");
+    if (!body) {
+      return;
+    }
+    clearNode(body);
+    var text = "";
+    try {
+      text = extractTerminalLines(term);
+    } catch (_extractErr) {
+      setReaderStatus(doc, "Terminal buffer unavailable", true);
+      text = "";
+    }
+    if (!String(text || "").replace(/\s+/g, "")) {
+      var empty = doc.createElement("p");
+      empty.className = "clws-rtl-empty";
+      empty.textContent = "No terminal text in the current view.";
+      body.appendChild(empty);
+      setReaderStatus(doc, "", false);
+      return;
+    }
+    var lines = String(text).split(/\n/);
+    for (var i = 0; i < lines.length; i++) {
+      var line = lines[i];
+      var para = doc.createElement("p");
+      para.setAttribute("dir", detectDir(line));
+      var tokens = tokenizeBidiInline(line);
+      for (var t = 0; t < tokens.length; t++) {
+        var tok = tokens[t];
+        if (tok.type === "code") {
+          var code = doc.createElement("code");
+          code.className = "clws-rtl-code";
+          code.setAttribute("dir", "ltr");
+          code.textContent = tok.text;
+          para.appendChild(code);
+        } else if (tok.text) {
+          var span = doc.createElement("span");
+          span.textContent = tok.text;
+          para.appendChild(span);
+        }
+      }
+      body.appendChild(para);
+    }
+    setReaderStatus(doc, "", false);
+  }
+
+  /**
+   * Copy the current reader text. Clipboard failure stays inline and keeps the drawer open.
+   * @param {Document} doc Document.
+   */
+  function copyReaderText(doc) {
+    var term = currentTerm();
+    var text = extractTerminalLines(term);
+    var nav = installedWin && installedWin.navigator;
+    if (!nav || !nav.clipboard || typeof nav.clipboard.writeText !== "function") {
+      setReaderStatus(doc, "Clipboard copy failed", true);
+      return;
+    }
+    Promise.resolve()
+      .then(function () {
+        return nav.clipboard.writeText(text);
+      })
+      .then(
+        function () {
+          setReaderStatus(doc, "Copied", false);
+        },
+        function () {
+          setReaderStatus(doc, "Clipboard copy failed", true);
+        }
+      );
+  }
+
+  /**
+   * Open the reader and render the current terminal text.
+   * @param {Document} doc Document.
+   */
+  function openReader(doc) {
+    var drawer = ensureReader(doc);
+    if (!drawer) {
+      return;
+    }
+    renderReader(doc, currentTerm());
+    drawer.hidden = false;
+    drawerOpen = true;
+    emitToggle(true);
+  }
+
+  /**
+   * Close the reader and return focus to the terminal.
+   * @param {Document} doc Document.
+   */
+  function closeReader(doc) {
+    var drawer = doc && doc.getElementById ? doc.getElementById("clws-rtl-reader") : null;
+    if (drawer) {
+      drawer.hidden = true;
+    }
+    drawerOpen = false;
+    emitToggle(false);
+    var term = currentTerm();
+    if (term && typeof term.focus === "function") {
+      try {
+        term.focus();
+      } catch (_focusErr) {}
+    }
+  }
+
+  /**
+   * Toggle the reader drawer.
+   * @returns {boolean} True when the drawer is open after the toggle.
+   */
+  function toggleReader() {
+    if (!installedDoc) {
+      return false;
+    }
+    if (drawerOpen) {
+      closeReader(installedDoc);
+    } else {
+      openReader(installedDoc);
+    }
+    return drawerOpen;
+  }
+
+  /**
+   * Register a drawer-state listener. Used by the sidebar button.
+   * @param {Function} cb Callback receiving the open boolean.
+   */
+  function onToggle(cb) {
+    if (typeof cb === "function") {
+      toggleListeners.push(cb);
+    }
+  }
+
+  /**
+   * True when the event target is a form field that is not the xterm helper.
+   * @param {EventTarget} target Event target.
+   * @returns {boolean}
+   */
+  function isUnrelatedField(target) {
+    if (!target || !target.tagName) {
+      return false;
+    }
+    var tag = String(target.tagName).toUpperCase();
+    if (tag !== "INPUT" && tag !== "TEXTAREA" && tag !== "SELECT") {
+      return false;
+    }
+    var cls = String(target.className || "");
+    return cls.indexOf("xterm-helper-textarea") < 0;
+  }
+
+  /**
+   * Install font sync, the reader drawer, and keyboard handlers.
+   * @param {Window} win Window.
+   * @param {Document} doc Document.
+   * @param {object} [termHandle] Optional terminal handle for tests.
+   * @returns {object} Public API.
+   */
+  function installRtlSupport(win, doc, termHandle) {
+    if (!win || !doc) {
+      return api;
+    }
+    installedWin = win;
+    installedDoc = doc;
+    if (termHandle) {
+      win.term = termHandle;
+    }
+    win.__clwsRtl = api;
+    if (win.__webShellRtlInstalled) {
+      applyTerminalFontStack(win.term);
+      return api;
+    }
+    win.__webShellRtlInstalled = true;
+    ensureReader(doc);
+
+    function bindTerm(term) {
+      if (!term) {
+        return;
+      }
+      win.term = term;
+      applyTerminalFontStack(term);
+      refreshTerminalFonts(win, doc, term);
+    }
+
+    if (win.term) {
+      bindTerm(win.term);
+    } else if (typeof win.setTimeout === "function" || typeof setTimeout === "function") {
+      var polls = 0;
+      var timerFn = typeof win.setTimeout === "function" ? win.setTimeout.bind(win) : setTimeout;
+      (function poll() {
+        if (win.term) {
+          bindTerm(win.term);
+          return;
+        }
+        polls += 1;
+        if (polls < 50) {
+          timerFn(poll, 100);
+        }
+      })();
+    }
+
+    if (typeof doc.addEventListener === "function") {
+      doc.addEventListener(
+        "keydown",
+        function (ev) {
+          if (!ev) {
+            return;
+          }
+          var key = String(ev.key || "");
+          // Escape closes the drawer only while it is open, and never steals a closed TUI Escape.
+          if (key === "Escape") {
+            if (!drawerOpen) {
+              return;
+            }
+            if (typeof ev.preventDefault === "function") {
+              ev.preventDefault();
+            }
+            if (typeof ev.stopPropagation === "function") {
+              ev.stopPropagation();
+            }
+            closeReader(doc);
+            return;
+          }
+          var isToggle =
+            ev.altKey &&
+            ev.shiftKey &&
+            !ev.ctrlKey &&
+            !ev.metaKey &&
+            (key === "R" || key === "r");
+          if (!isToggle) {
+            return;
+          }
+          if (isUnrelatedField(ev.target)) {
+            return;
+          }
+          if (typeof ev.preventDefault === "function") {
+            ev.preventDefault();
+          }
+          toggleReader();
+        },
+        true
+      );
+    }
+    return api;
+  }
+
+  var api = {
+    TERMINAL_FONT_FAMILY: TERMINAL_FONT_FAMILY,
+    stripAnsi: stripAnsi,
+    hasRtlText: hasRtlText,
+    detectDir: detectDir,
+    tokenizeBidiInline: tokenizeBidiInline,
+    extractTerminalLines: extractTerminalLines,
+    applyTerminalFontStack: applyTerminalFontStack,
+    refreshTerminalFonts: refreshTerminalFonts,
+    installRtlSupport: installRtlSupport,
+    toggleReader: toggleReader,
+    onToggle: onToggle,
+  };
+
+  if (typeof module !== "undefined" && module.exports) {
+    module.exports = api;
+  }
+  if (typeof window !== "undefined" && typeof document !== "undefined") {
+    installRtlSupport(window, document);
+  }
+})(typeof globalThis !== "undefined" ? globalThis : this);
diff --git a/scripts/web-shell-sidebar.js b/scripts/web-shell-sidebar.js
index eae4b69..f232272 100644
--- a/scripts/web-shell-sidebar.js
+++ b/scripts/web-shell-sidebar.js
@@ -305,7 +305,7 @@
     "#web-shell-sidebar-open{position:fixed;top:8px;right:12px;z-index:2147483645;",
     "display:none;align-items:center;justify-content:center;min-width:32px;min-height:32px;",
     "padding:6px 10px;border-radius:6px;background:var(--gd-raised,#1B2430);color:var(--gd-text,#E6EBF2);",
-    "border:1px solid var(--gd-border,#263141);font:600 12px/1 system-ui,-apple-system,sans-serif;cursor:pointer}",
+    "border:1px solid var(--gd-border,#263141);font:600 12px/1 var(--gd-sans,\"Inter\",\"Vazirmatn\",system-ui,-apple-system,sans-serif);cursor:pointer}",
     "#web-shell-sidebar-open:hover{border-color:var(--gd-accent,#5EEAD4)}",
     "#web-shell-sidebar-open:focus-visible{outline:2px solid var(--gd-accent,#5EEAD4);outline-offset:2px}",
     "body.clws-collapsed #web-shell-sidebar-open,body.clws-drawer #web-shell-sidebar-open{display:inline-flex}",
@@ -1095,6 +1095,7 @@
           var sName = doc.createElement("span");
           sName.className = "clws-session-name";
           sName.textContent = sess.name;
+          sName.setAttribute("dir", "auto");
           var sBadge = doc.createElement("span");
           sBadge.className = "clws-badge";
           sBadge.textContent = sess.windows.length + "w";
@@ -1196,6 +1197,7 @@
                 }
                 var winLabel = doc.createElement("span");
                 winLabel.textContent = w.index + ": " + w.name;
+                winLabel.setAttribute("dir", "auto");
                 var winMeta = doc.createElement("span");
                 winMeta.className = "clws-meta";
                 winMeta.textContent = activePaneObj && activePaneObj.cmd ? activePaneObj.cmd : "";
@@ -1235,6 +1237,7 @@
                       }
                       var pLabel = doc.createElement("span");
                       pLabel.textContent = "pane " + p.index + (p.cmd ? " \u00b7 " + p.cmd : "");
+                      pLabel.setAttribute("dir", "auto");
                       paneBtn.appendChild(pLabel);
                       if (p.mode) {
                         var pMode = doc.createElement("span");
@@ -1418,6 +1421,27 @@
       });
       controls.appendChild(alertsBtn);

+      // RTL reading drawer toggle. The reader script owns Alt+Shift+R and drawer state.
+      var rtlReaderBtn = doc.createElement("button");
+      rtlReaderBtn.id = "web-shell-rtl-reader-btn";
+      rtlReaderBtn.type = "button";
+      setIconButton(rtlReaderBtn, "bi-text-right", "RTL Reader", "RTL Reader (Alt+Shift+R)");
+      rtlReaderBtn.setAttribute("aria-pressed", "false");
+      rtlReaderBtn.addEventListener("click", function (ev) {
+        if (ev && typeof ev.stopPropagation === "function") {
+          ev.stopPropagation();
+        }
+        if (win && win.__clwsRtl && typeof win.__clwsRtl.toggleReader === "function") {
+          win.__clwsRtl.toggleReader();
+        }
+      });
+      if (win && win.__clwsRtl && typeof win.__clwsRtl.onToggle === "function") {
+        win.__clwsRtl.onToggle(function (open) {
+          rtlReaderBtn.setAttribute("aria-pressed", open ? "true" : "false");
+        });
+      }
+      controls.appendChild(rtlReaderBtn);
+
       // Chrome/Edge standalone PWA install trigger (hidden until beforeinstallprompt fires).
       var installBtn = doc.createElement("button");
       installBtn.id = "web-shell-install-app";
@@ -1601,6 +1625,7 @@
       statusEl.id = "web-shell-sidebar-status";
       statusEl.setAttribute("role", "status");
       statusEl.setAttribute("aria-live", "polite");
+      statusEl.setAttribute("dir", "auto");

       listEl = doc.createElement("nav");
       listEl.id = "web-shell-sidebar-list";
@@ -1800,13 +1825,22 @@
           });
         }
         applyLayout(false);
-        // Re-apply font after Google Fonts finish loading so xterm measures glyphs correctly.
-        if (doc && doc.fonts && doc.fonts.ready && typeof doc.fonts.ready.then === "function") {
+        // Prefer the shared RTL font-sync helper so SIDEBAR=0 and SIDEBAR=1 share one refresh path.
+        if (win && win.__clwsRtl && typeof win.__clwsRtl.refreshTerminalFonts === "function") {
+          win.__clwsRtl.refreshTerminalFonts(win, doc, t);
+        } else if (doc && doc.fonts && doc.fonts.ready && typeof doc.fonts.ready.then === "function") {
+          // Standalone sidebar fallback: restore the stack, drop stale glyph atlases, then refit.
           doc.fonts.ready.then(function () {
             var t2 = getTerm();
             if (t2 && t2.options) {
               try { t2.options.fontFamily = TERMINAL_FONT_FAMILY; } catch (_err2) {}
             }
+            try {
+              if (t2 && typeof t2.clearTextureAtlas === "function") t2.clearTextureAtlas();
+            } catch (_atlasErr) {}
+            try {
+              if (t2 && typeof t2.refresh === "function") t2.refresh(0, Math.max(0, (Number(t2.rows) || 1) - 1));
+            } catch (_refreshErr) {}
             fitTerm();
           });
         }
diff --git a/scripts/web-shell.sh b/scripts/web-shell.sh
index 5a4669f..27db8f0 100755
--- a/scripts/web-shell.sh
+++ b/scripts/web-shell.sh
@@ -336,7 +336,7 @@ FONT_SIZE="${WEB_SHELL_FONT_SIZE:-16}"
 MAX_CLIENTS="${WEB_SHELL_MAX_CLIENTS:-4}"
 CHECK_ORIGIN="${WEB_SHELL_CHECK_ORIGIN:-1}"
 SCROLLBACK="${WEB_SHELL_SCROLLBACK:-10000}"
-RENDERER="${WEB_SHELL_RENDERER:-webgl}"
+RENDERER="${WEB_SHELL_RENDERER:-dom}"
 SIDEBAR="${WEB_SHELL_SIDEBAR:-1}"
 LOG_DIR="${WEB_SHELL_LOG_DIR:-}"
 LOG_MAX_BYTES="${WEB_SHELL_LOG_MAX_BYTES:-10485760}"
@@ -346,6 +346,7 @@ MOBILE_JS="${SCRIPT_DIR}/web-shell-mobile.js"
 FILELINKS_JS="${SCRIPT_DIR}/web-shell-filelinks.js"
 NOTIFY_JS="${SCRIPT_DIR}/web-shell-notify.js"
 RECONNECT_JS="${SCRIPT_DIR}/web-shell-reconnect.js"
+RTL_JS="${SCRIPT_DIR}/web-shell-rtl.js"
 SIDEBAR_JS="${SCRIPT_DIR}/web-shell-sidebar.js"
 PROXY_PY="${SCRIPT_DIR}/web-shell-proxy.py"

@@ -431,7 +432,7 @@ fi
 # Extraction uses a short-lived authenticated read-only temporary loopback ttyd running /bin/true and cleans up in finally.
 CACHE_DIR="${XDG_CACHE_HOME:-${HOME:-/tmp}/.cache}/web-shell"
 INDEX_FILE="$(
-	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" "$SIDEBAR_JS" "$SIDEBAR" "$FILELINKS_JS" "$NOTIFY_JS" "$RECONNECT_JS" <<'PY'
+	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" "$SIDEBAR_JS" "$SIDEBAR" "$FILELINKS_JS" "$NOTIFY_JS" "$RECONNECT_JS" "$RTL_JS" <<'PY'
 import base64
 import gzip
 import hashlib
@@ -598,6 +599,7 @@ sidebar_enabled = sys.argv[5]
 filelinks_path = pathlib.Path(sys.argv[6])
 notify_path = pathlib.Path(sys.argv[7])
 reconnect_path = pathlib.Path(sys.argv[8])
+rtl_path = pathlib.Path(sys.argv[9])

 ttyd_version = subprocess.check_output(["ttyd", "--version"], text=True).strip()
 osc52_src = osc52_path.read_text(encoding="utf-8")
@@ -607,6 +609,9 @@ notify_src = notify_path.read_text(encoding="utf-8")
 if not reconnect_path.is_file():
     raise SystemExit(f"error: missing reconnect script: {reconnect_path}")
 reconnect_src = reconnect_path.read_text(encoding="utf-8")
+if not rtl_path.is_file():
+    raise SystemExit(f"error: missing rtl script: {rtl_path}")
+rtl_src = rtl_path.read_text(encoding="utf-8")
 sidebar_src = sidebar_path.read_text(encoding="utf-8") if sidebar_enabled == "1" else ""
 pwa_head = _build_pwa_head(sidebar_enabled)
 # Google Fonts v2 CDN (display=swap) + pinned Bootstrap Icons 1.11.3 CDN SRI for both sidebar modes.
@@ -619,6 +624,7 @@ fonts_head = (

 injected_scripts = [
     ("web-shell-osc52.js", osc52_src),
+    ("web-shell-rtl.js", rtl_src),
     ("web-shell-mobile.js", mobile_src),
     ("web-shell-filelinks.js", filelinks_src),
     ("web-shell-notify.js", notify_src),
@@ -636,8 +642,10 @@ if fonts_head and re.search(r"</?script", fonts_head, re.IGNORECASE):

 if re.search(r"</?script", reconnect_src, re.IGNORECASE):
     raise SystemExit("error: web-shell-reconnect.js must not contain script tags")
+if re.search(r"</?script", rtl_src, re.IGNORECASE):
+    raise SystemExit("error: web-shell-rtl.js must not contain script tags")
 cache_key = hashlib.sha256(
-    f"{ttyd_version}\n{pwa_head}\n{fonts_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}\n{filelinks_src}\n{notify_src}\n{reconnect_src}".encode("utf-8")
+    f"{ttyd_version}\n{pwa_head}\n{fonts_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}\n{filelinks_src}\n{notify_src}\n{reconnect_src}\n{rtl_src}".encode("utf-8")
 ).hexdigest()[:16]
 cache_dir.mkdir(parents=True, exist_ok=True)
 index_path = cache_dir / f"index-{cache_key}.html"
@@ -709,6 +717,7 @@ inject_block = (
     f"{pwa_head}\n"
     + (f"{fonts_head}\n" if fonts_head else "")
     + f'<script id="web-shell-osc52">\n{osc52_src}\n</script>\n'
+    + f'<script id="web-shell-rtl">\n{rtl_src}\n</script>\n'
     + (
         f'<script id="web-shell-sidebar">\n{sidebar_src}\n</script>\n'
         if sidebar_enabled == "1"
diff --git a/tests/test_web_shell.py b/tests/test_web_shell.py
index 7bfed65..10b3e97 100644
--- a/tests/test_web_shell.py
+++ b/tests/test_web_shell.py
@@ -814,7 +814,9 @@ def test_launcher_argv_defaults_and_binary_gating_when_tools_absent(
     assert "scrollback=10000" in t_opts
     assert "disableLeaveAlert=true" in t_opts
     assert "rightClickSelectsWord=false" in t_opts
-    assert "rendererType=webgl" in t_opts
+    assert "rendererType=dom" in t_opts
+    assert "window.__clwsRtl" in html or "clws-rtl-reader" in html
+    assert 'id="web-shell-rtl"' in html
     assert "cursorBlink=false" in t_opts
     assert any(
         opt.startswith("fontFamily=") and "JetBrains Mono" in opt for opt in t_opts
@@ -842,6 +844,8 @@ def test_launcher_argv_defaults_and_binary_gating_when_tools_absent(
     assert 'id="web-shell-fonts"' in html2
     assert "fonts.googleapis.com" in html2
     assert "/fonts/jetbrains-mono-latin-var.woff2" not in html2
+    assert "window.__clwsRtl" in html2 or "clws-rtl-reader" in html2
+    assert 'id="web-shell-rtl"' in html2


 def test_launcher_argv_honors_overrides_and_present_tools(
@@ -958,7 +962,7 @@ def test_cached_index_injects_pwa_metadata_and_icons(tmp_path: pathlib.Path) ->

     launcher = LAUNCHER.read_text(encoding="utf-8")
     assert (
-        "{ttyd_version}\\n{pwa_head}\\n{fonts_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}\\n{filelinks_src}\\n{notify_src}\\n{reconnect_src}"
+        "{ttyd_version}\\n{pwa_head}\\n{fonts_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}\\n{filelinks_src}\\n{notify_src}\\n{reconnect_src}\\n{rtl_src}"
         in launcher
     )
     assert 're.search(r"</?script", pwa_head' in launcher
@@ -7499,3 +7503,451 @@ def test_web_shell_sidebar_icon_buttons_and_pwa_install_matrix() -> None:
     assert "SIDEBAR_ICON_AND_PWA_MATRIX_OK" in res.stdout, res.stderr + res.stdout


+def test_launcher_renderer_overrides_webgl_canvas_and_invalid(tmp_path: pathlib.Path) -> None:
+    """Renderer overrides stay on the allowlist; an unknown value exits 2."""
+    for renderer in ("webgl", "canvas", "dom"):
+        argv, _html, _res = _launch_with_stub(
+            tmp_path / renderer, {"WEB_SHELL_RENDERER": renderer}
+        )
+        assert f"rendererType={renderer}" in _client_options(argv)
+    bad = _run_launcher(
+        {
+            "WEB_SHELL_CREDENTIAL": "user:strongpass1",
+            "WEB_SHELL_RENDERER": "invalid",
+        }
+    )
+    assert bad.returncode == 2, bad.stderr
+    assert "WEB_SHELL_RENDERER" in bad.stderr
+
+
+def test_rtl_script_injected_and_cache_key_sensitive(tmp_path: pathlib.Path) -> None:
+    """The RTL script is injection-safe, present in both sidebar modes, and hashed into the cache key."""
+    rtl_path = REPO_ROOT / "scripts" / "web-shell-rtl.js"
+    assert rtl_path.is_file()
+    rtl_src = rtl_path.read_text(encoding="utf-8")
+    assert "</script" not in rtl_src.lower()
+    assert ".innerHTML" not in rtl_src
+    _argv, html, _res = _launch_with_stub(tmp_path / "side1")
+    _argv2, html2, _res2 = _launch_with_stub(
+        tmp_path / "side0", {"WEB_SHELL_SIDEBAR": "0"}
+    )
+    assert 'id="web-shell-rtl"' in html
+    assert 'id="web-shell-rtl"' in html2
+    assert "clws-rtl-reader" in html and "clws-rtl-reader" in html2
+    launcher = LAUNCHER.read_text(encoding="utf-8")
+    assert "rtl_src" in launcher
+    assert "rtl_src" in launcher[launcher.index("cache_key") : launcher.index("cache_key") + 400]
+
+
+def test_web_shell_rtl_font_sync_and_reader_node_vm() -> None:
+    """Font-stack restore, BiDi helpers, and the RTL reader drawer stay Node-testable."""
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    rtl_path = REPO_ROOT / "scripts" / "web-shell-rtl.js"
+    assert rtl_path.is_file()
+    node_script = r"""
+const vm = require("vm");
+const fs = require("fs");
+const assert = require("assert");
+
+function makeClassList() {
+  const set = new Set();
+  return {
+    add(v) { set.add(v); },
+    remove(v) { set.delete(v); },
+    contains(v) { return set.has(v); },
+  };
+}
+function makeEl(tag) {
+  const attrs = {};
+  const listeners = {};
+  const children = [];
+  const el = {
+    tagName: String(tag || "").toUpperCase(),
+    id: "", className: "", textContent: "", hidden: false, style: {}, children,
+    classList: makeClassList(),
+    setAttribute(k, v) { attrs[k] = String(v); if (k === "id") this.id = String(v); if (k === "class") this.className = String(v); },
+    getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
+    appendChild(c) { children.push(c); c.parentNode = this; return c; },
+    removeChild(c) { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); return c; },
+    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
+    dispatch(ev, e) { (listeners[ev] || []).forEach(fn => fn(e)); },
+    focus() { this.focused = true; },
+    querySelectorAll(sel) {
+      const out = [];
+      const walk = (n) => {
+        if (!n) return;
+        if (sel === "p" && n.tagName === "P") out.push(n);
+        if (sel === "code" && n.tagName === "CODE") out.push(n);
+        (n.children || []).forEach(walk);
+      };
+      walk(this);
+      return out;
+    },
+  };
+  return el;
+}
+
+const loads = [];
+const body = makeEl("body");
+const head = makeEl("head");
+const html = makeEl("html");
+const xterm = makeEl("div");
+xterm.className = "xterm";
+xterm.setAttribute("dir", "ltr");
+body.appendChild(xterm);
+const helper = makeEl("textarea");
+helper.className = "xterm-helper-textarea";
+body.appendChild(helper);
+const docListeners = {};
+const fonts = {
+  ready: Promise.resolve(),
+  load(spec, sample) {
+    loads.push(String(spec) + " " + String(sample || ""));
+    return Promise.resolve([{ family: spec }]);
+  },
+};
+const document = {
+  readyState: "complete",
+  documentElement: html,
+  body,
+  head,
+  fonts,
+  createElement: makeEl,
+  getElementById(id) {
+    const walk = (n) => {
+      if (!n) return null;
+      if (n.id === id) return n;
+      for (const c of (n.children || [])) { const hit = walk(c); if (hit) return hit; }
+      return null;
+    };
+    return walk(body) || walk(head);
+  },
+  querySelector(sel) {
+    if (sel === ".xterm") return xterm;
+    if (sel === ".xterm-helper-textarea") return helper;
+    return null;
+  },
+  addEventListener(ev, fn) { (docListeners[ev] = docListeners[ev] || []).push(fn); },
+};
+let atlasClears = 0;
+let refreshCalls = [];
+let fitCalls = 0;
+let focusCalls = 0;
+const term = {
+  options: { fontFamily: '"JetBrains Mono"' },
+  rows: 4,
+  clearTextureAtlas() { atlasClears += 1; },
+  refresh(start, end) { refreshCalls.push([start, end]); },
+  fit() { fitCalls += 1; },
+  focus() { focusCalls += 1; },
+  getSelection() { return ""; },
+  buffer: {
+    active: {
+      baseY: 0,
+      length: 4,
+      getLine(y) {
+        const rows = [
+          { text: "\x1b[32mOK\x1b[0m سلام", wrapped: false },
+          { text: "ادامه", wrapped: true },
+          { text: "git status", wrapped: false },
+          { text: "", wrapped: false },
+        ];
+        const row = rows[y];
+        if (!row) return null;
+        return {
+          isWrapped: row.wrapped,
+          translateToString() { return row.text; },
+        };
+      },
+    },
+  },
+};
+const sandbox = {
+  module: { exports: {} },
+  exports: {},
+  console,
+  Promise,
+  setTimeout,
+  clearTimeout,
+  window: null,
+  document,
+  navigator: { clipboard: { writeText() { return Promise.reject(new Error("denied")); } } },
+};
+sandbox.window = sandbox;
+sandbox.term = term;
+sandbox.document = document;
+sandbox.navigator = sandbox.navigator;
+vm.createContext(sandbox);
+vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox, { filename: "web-shell-rtl.js" });
+const api = sandbox.module.exports;
+assert(api, "module.exports missing");
+
+api.installRtlSupport(sandbox, document, term);
+assert(String(term.options.fontFamily).includes("Vazirmatn"), "truncated fontFamily was not restored");
+assert(String(term.options.fontFamily).includes("JetBrains Mono"));
+
+(async () => {
+  await api.refreshTerminalFonts(sandbox, document, term);
+  assert(loads.some((item) => item.includes("JetBrains Mono")), "JetBrains Mono load missing");
+  assert(loads.some((item) => item.includes("Vazirmatn")), "Vazirmatn load missing");
+  assert(atlasClears >= 1, "clearTextureAtlas missing");
+  assert(refreshCalls.some((pair) => pair[0] === 0 && pair[1] === 3), "refresh range missing");
+  assert(fitCalls >= 1, "fit missing");
+
+  const offlineDoc = Object.assign({}, document, {
+    fonts: {
+      ready: Promise.resolve(),
+      load() { return Promise.reject(new Error("offline")); },
+    },
+  });
+  term.options.fontFamily = '"JetBrains Mono"';
+  await api.refreshTerminalFonts(sandbox, offlineDoc, term);
+  assert(String(term.options.fontFamily).includes("Vazirmatn"), "offline refresh must still restore fontFamily");
+
+  assert.strictEqual(api.detectDir("سلام دنیا — آزمون خط فارسی ۱۴۰۵"), "rtl");
+  assert.strictEqual(api.detectDir("مرحبا بالعالم — اختبار النص العربي ١٢٣"), "rtl");
+  assert.strictEqual(api.detectDir("1. بررسی فایل‌ها"), "rtl");
+  assert.strictEqual(api.detectDir("git status — بررسی فایل‌ها"), "ltr");
+  assert.strictEqual(api.detectDir("0123456789"), "ltr");
+
+  const tokens = api.tokenizeBidiInline("بررسی فایل scripts/web-shell-rtl.js با --check و https://example.com");
+  const codes = tokens.filter((tok) => tok.type === "code").map((tok) => tok.text);
+  assert(codes.includes("scripts/web-shell-rtl.js"));
+  assert(codes.includes("--check"));
+  assert(codes.includes("https://example.com"));
+  assert(tokens.some((tok) => tok.type === "text" && tok.text.includes("بررسی")));
+
+  const selected = api.extractTerminalLines({
+    getSelection() { return "picked"; },
+    buffer: term.buffer,
+    rows: 4,
+  });
+  assert.strictEqual(selected, "picked");
+  const viewport = api.extractTerminalLines(term);
+  assert(viewport.includes("OK سلامادامه") || viewport.includes("OK سلام"));
+  assert(!viewport.includes("\x1b[32m"));
+  assert.strictEqual(api.extractTerminalLines({ rows: 2 }), "");
+
+  function fire(key, extra) {
+    const ev = Object.assign({
+      key,
+      altKey: false,
+      shiftKey: false,
+      ctrlKey: false,
+      metaKey: false,
+      target: helper,
+      prevented: false,
+      stopped: false,
+      preventDefault() { this.prevented = true; },
+      stopPropagation() { this.stopped = true; },
+    }, extra || {});
+    (docListeners.keydown || []).forEach((fn) => fn(ev));
+    return ev;
+  }
+
+  term.getSelection = () => "سلام دنیا\ngit status scripts/web-shell-rtl.js";
+  fire("R", { altKey: true, shiftKey: true });
+  const drawer = document.getElementById("clws-rtl-reader");
+  assert(drawer, "drawer missing");
+  assert.strictEqual(drawer.hidden, false);
+  const paras = drawer.querySelectorAll("p");
+  assert(paras.some((p) => p.getAttribute("dir") === "rtl"), "Persian paragraph dir missing");
+  const code = drawer.querySelectorAll("code").find((node) => node.className === "clws-rtl-code" || (node.getAttribute("class") || "").includes("clws-rtl-code"));
+  assert(code, "isolated code span missing");
+  assert.strictEqual(code.getAttribute("dir"), "ltr");
+
+  const escOpen = fire("Escape");
+  assert.strictEqual(drawer.hidden, true);
+  assert.strictEqual(escOpen.prevented, true);
+  assert.strictEqual(escOpen.stopped, true);
+  assert(focusCalls >= 1, "term.focus missing after Escape");
+
+  const escClosed = fire("Escape");
+  assert.strictEqual(escClosed.prevented, false);
+  assert.strictEqual(escClosed.stopped, false);
+
+  term.getSelection = () => "";
+  term.buffer.active.getLine = () => ({ isWrapped: false, translateToString() { return ""; } });
+  api.toggleReader ? api.toggleReader() : fire("R", { altKey: true, shiftKey: true });
+  if (drawer.hidden) fire("R", { altKey: true, shiftKey: true });
+  const emptyText = (function collect(n) {
+    let out = n.textContent || "";
+    (n.children || []).forEach((c) => { out += collect(c); });
+    return out;
+  })(drawer);
+  assert(/no terminal text|empty/i.test(emptyText), "empty-state notice missing: " + emptyText);
+
+  term.getSelection = () => "سلام";
+  if (!drawer.hidden) fire("Escape");
+  fire("R", { altKey: true, shiftKey: true });
+  const copyBtn = document.getElementById("clws-rtl-reader-copy");
+  assert(copyBtn, "copy button missing");
+  copyBtn.dispatch("click", { preventDefault() {}, stopPropagation() {} });
+  for (let i = 0; i < 8; i++) await Promise.resolve();
+  const status = document.getElementById("clws-rtl-reader-status");
+  assert(status && String(status.textContent || "").length > 0, "clipboard error status missing");
+  assert.strictEqual(drawer.hidden, false, "clipboard failure must keep the drawer open");
+  assert.strictEqual(xterm.getAttribute("dir"), "ltr");
+  console.log("RTL_FONT_SYNC_READER_OK");
+})().catch((err) => { console.error(err); process.exit(1); });
+"""
+    res = subprocess.run(
+        ["node", "-e", node_script, str(rtl_path)],
+        capture_output=True,
+        text=True,
+        timeout=30,
+        check=False,
+    )
+    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
+    assert "RTL_FONT_SYNC_READER_OK" in res.stdout
+
+
+def test_web_shell_chrome_vazirmatn_and_dir_auto_parity() -> None:
+    """Chrome surfaces keep Vazirmatn, Graphite Desk tokens, and dir=auto on dynamic text."""
+    filelinks = (REPO_ROOT / "scripts" / "web-shell-filelinks.js").read_text(encoding="utf-8")
+    assert '#clws-filelinks-drawer pre' in filelinks
+    pre_rule = filelinks[filelinks.index("#clws-filelinks-drawer pre") :]
+    assert "Vazirmatn" in pre_rule[:240]
+    assert 'setAttribute("dir", "auto")' in filelinks or "dir=\"auto\"" in filelinks
+
+    osc52 = (REPO_ROOT / "scripts" / "web-shell-osc52.js").read_text(encoding="utf-8")
+    assert "--gd-sans" in osc52 and "Vazirmatn" in osc52
+    assert "--gd-surface" in osc52 and "--gd-text" in osc52 and "--gd-accent" in osc52
+    assert 'setAttribute("dir", "auto")' in osc52
+
+    sidebar = (REPO_ROOT / "scripts" / "web-shell-sidebar.js").read_text(encoding="utf-8")
+    open_rule = sidebar[sidebar.index("#web-shell-sidebar-open{") :]
+    assert "--gd-sans" in open_rule[:400]
+    assert "web-shell-rtl-reader-btn" in sidebar
+    assert 'setAttribute("dir", "auto")' in sidebar
+
+    notify = (REPO_ROOT / "scripts" / "web-shell-notify.js").read_text(encoding="utf-8")
+    reconnect = (REPO_ROOT / "scripts" / "web-shell-reconnect.js").read_text(encoding="utf-8")
+    assert "Vazirmatn" in notify and "--gd-sans" in notify
+    assert 'setAttribute("dir", "auto")' in notify
+    assert "Vazirmatn" in reconnect and "--gd-sans" in reconnect
+    assert 'setAttribute("dir", "auto")' in reconnect
+
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    node_script = r"""
+const vm = require("vm");
+const fs = require("fs");
+const assert = require("assert");
+function makeClassList(owner) {
+  const set = new Set();
+  return {
+    add(v) { set.add(v); if (owner) owner.className = Array.from(set).join(" "); },
+    remove(v) { set.delete(v); },
+    contains(v) { return set.has(v); },
+  };
+}
+function makeEl(tag) {
+  const attrs = {};
+  const listeners = {};
+  const children = [];
+  const el = {
+    tagName: String(tag || "").toUpperCase(),
+    id: "", className: "", textContent: "", hidden: false, disabled: false,
+    style: {}, dataset: {}, children,
+    setAttribute(k, v) { attrs[k] = String(v); if (k === "id") this.id = String(v); },
+    getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null; },
+    appendChild(c) { children.push(c); c.parentNode = this; return c; },
+    removeChild(c) { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); },
+    replaceChildren(...nodes) { children.length = 0; nodes.forEach((n) => this.appendChild(n)); },
+    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
+    dispatch(ev, e) { (listeners[ev] || []).forEach((fn) => fn(e || { preventDefault() {}, stopPropagation() {} })); },
+    querySelector() { return null; },
+    querySelectorAll() { return []; },
+    focus() {},
+  };
+  el.classList = makeClassList(el);
+  return el;
+}
+const body = makeEl("body");
+const head = makeEl("head");
+const html = makeEl("html");
+const term = { options: {}, rows: 24, fit() {}, focus() {} };
+const sandbox = {
+  module: { exports: {} }, exports: {}, console, Promise,
+  setTimeout: (fn) => { if (typeof fn === "function") fn(); return 1; },
+  clearTimeout() {}, setInterval() { return 1; }, clearInterval() {},
+  window: {
+    innerWidth: 1200,
+    matchMedia: () => ({ matches: false, addEventListener() {}, removeEventListener() {} }),
+    term,
+    location: { reload() {} },
+  },
+  document: {
+    readyState: "complete",
+    documentElement: html,
+    body, head,
+    fonts: { ready: Promise.resolve(), load() { return Promise.resolve([]); } },
+    createElement: makeEl,
+    getElementById(id) {
+      const walk = (n) => {
+        if (!n) return null;
+        if (n.id === id) return n;
+        for (const c of (n.children || [])) { const hit = walk(c); if (hit) return hit; }
+        return null;
+      };
+      return walk(body) || walk(head);
+    },
+    querySelector() { return null; },
+    addEventListener() {},
+  },
+  localStorage: { getItem() { return null; }, setItem() {} },
+  navigator: { clipboard: { writeText: async () => {} } },
+  WebSocket: function () { this.readyState = 0; this.send = () => {}; this.close = () => {}; },
+  fetch: async () => ({ ok: true, json: async () => ({ sessions: [] }), headers: { get() { return "application/json"; } } }),
+};
+sandbox.globalThis = sandbox;
+sandbox.window.document = sandbox.document;
+sandbox.window.localStorage = sandbox.localStorage;
+sandbox.window.navigator = sandbox.navigator;
+vm.createContext(sandbox);
+vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox, { filename: "web-shell-rtl.js" });
+sandbox.window.__clwsRtl = sandbox.module.exports;
+if (sandbox.module.exports.installRtlSupport) {
+  sandbox.module.exports.installRtlSupport(sandbox.window, sandbox.document, term);
+}
+sandbox.module = { exports: {} };
+vm.runInContext(fs.readFileSync(process.argv[2], "utf8"), sandbox, { filename: "web-shell-sidebar.js" });
+const sidebarApi = sandbox.module.exports;
+sidebarApi.installSidebarLayer({
+  document: sandbox.document,
+  window: sandbox.window,
+  localStorage: sandbox.localStorage,
+  fetch: sandbox.fetch,
+  setTimeout: sandbox.setTimeout,
+  clearTimeout: sandbox.clearTimeout,
+});
+const btn = sandbox.document.getElementById("web-shell-rtl-reader-btn");
+assert(btn, "RTL reader button missing");
+assert.strictEqual(btn.getAttribute("aria-pressed"), "false");
+btn.dispatch("click");
+assert.strictEqual(btn.getAttribute("aria-pressed"), "true");
+btn.dispatch("click");
+assert.strictEqual(btn.getAttribute("aria-pressed"), "false");
+const status = sandbox.document.getElementById("web-shell-sidebar-status");
+assert(status && status.getAttribute("dir") === "auto");
+console.log("CHROME_RTL_PARITY_OK");
+"""
+    res = subprocess.run(
+        [
+            "node",
+            "-e",
+            node_script,
+            str(REPO_ROOT / "scripts" / "web-shell-rtl.js"),
+            str(REPO_ROOT / "scripts" / "web-shell-sidebar.js"),
+        ],
+        capture_output=True,
+        text=True,
+        timeout=30,
+        check=False,
+    )
+    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
+    assert "CHROME_RTL_PARITY_OK" in res.stdout
+
+
```
<!-- END_GIT_DIFF -->
