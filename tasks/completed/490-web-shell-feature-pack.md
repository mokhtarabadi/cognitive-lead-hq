# Task 490: Web shell feature pack (ttyd plus tmux enhancements)

**File:** `tasks/completed/490-web-shell-feature-pack.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Submitted:** 2026-12-19T07:43:07Z
**Started:** 2026-12-19T07:23:58Z
**Estimate:** 4h
**Deadline:** 2026-12-20

## Goal

Implement the Manager-approved feature menu for the ttyd plus tmux web shell, excluding the auth item: file transfer (Zmodem/trzsz), inline images (Sixel), a PWA layer for the phone, tmux session persistence, better client defaults, WebSocket origin checking plus a client cap, race-free session attach, mouse support, and opt-in session logging. Keep the loopback-only bind, the existing basic-auth credential flow, and the unchanged desktop page.

## Manager's Notes

- Manager's words: "i like all, but currently i have auth and is fine, task it and plan it for brain".
- Auth stays as-is: the Cloudflare Access plus `-H` header item (A1 in the review) is explicitly OUT of scope. Do not touch `WEB_SHELL_CREDENTIAL`, the env file, or the `ttyd -c` argv flow.
- The feature table from the review is the scope anchor: A2 through A10 are IN.

| Code | Feature | Notes |
| ---- | ------- | ----- |
| A2 | Zmodem file transfer (`-t enableZmodem=true`, optional `enableTrzsz`) | Needs `lrzsz` (or `trzsz`) available inside the tmux session |
| A3 | Sixel images (`-t enableSixel=true`) | Needs `img2sixel` (libsixel-bin) |
| A4 | PWA manifest plus standalone phone launch | Manifest link, `theme-color`, Apple mobile meta tags in the cached index |
| A5 | tmux resurrect plus continuum | Plugins under `~/.tmux/plugins` or `~/.config/tmux/plugins`, sourced from tmux config |
| A6 | Client defaults | `theme`, `scrollback`, `disableLeaveAlert`, `rightClickSelectsWord`, `rendererType`, `cursorBlink` via `-t` |
| A7 | `-O` check-origin plus `-m` max clients | `-O` is kept only if verified through cloudflared |
| A8 | Race-free attach | Replace list-then-create with `tmux new-session -A -s "$SESSION"` |
| A9 | tmux mouse plus copy-mode search | `mouse on`, documented Shift-drag override stays |
| A10 | Opt-in session logging | `tmux pipe-pane` behind an env switch, with rotation and a secrets warning |

- Dependency policy: if a required system package (`lrzsz`, `libsixel-bin`) cannot be installed without an interactive sudo prompt, record the skip in the Execution Log, keep the feature flag off by default, and document the prerequisite. Never leave a `-t` option enabled that the host cannot serve.
- No new secrets anywhere. The log directory must never capture the env file.
- Keep `scripts/web-shell-mobile.js` active only on coarse pointers, and keep the desktop fine-pointer page byte-identical in behavior.
- Living folder docs: `scripts/README.md`, `scripts/DECISIONS.md` (new ADR), `docs/web-shell.md`, and `CHANGELOG.md` must be synced.
- This task file is a draft plan for the external Brain. The Brain owns the final implementation plan and the `<hands_implementation_task>` XML.

## Local TODOs

- [x] Initial codebase exploration (launcher, mobile layer, OSC 52 bridge, tests, docs, service unit)
- [x] Confirm which client options are honored by the served index in a live browser probe
- [x] Implement the phases below
- [x] Verify functionality with the recorded test command and a live 401/200 plus WebSocket probe
- [x] Sync docs, ADR, and CHANGELOG

## Implementation Checklist (Brain XML steps)

### QA Round 2 hotfix (V6-V10, T-M6)

- [x] S1. Reopen existing task 490 and sync the `**File:**` header
- [x] S2. TDD Red: T-M6 head-load + three-script WebSocket chain integration test
- [x] S3. Fix V6/V7/V8/V9 in `scripts/web-shell-sidebar.js` and guard `term.paste` in `scripts/web-shell-osc52.js`
- [x] S4. Fix V10 in `scripts/README.md` and update `CHANGELOG.md` test count
- [x] S5. Fresh verification, service restart, live probe, evidence, lint, QA re-transition

### QA Round 1 hotfix (V1-V5, T-M1..T-M5)

- [x] H1. Reopen the task into `tasks/in-progress/` and sync the `**File:**` header
- [x] H2. TDD Red: T-M1..T-M5 plus the extra invalid-input case
- [x] H3. Fix V1 log pruning, V2 exact-match `has-session`, V3 atomic `if-shell -F` pipe-pane, V4 regular-file log dir
- [x] H4. Fix V5 docs snippet and sync `scripts/README.md` plus ADR-014
- [x] H5. Fresh verification, service restart, live probe, evidence, lint, QA re-transition

- [x] 1. Schedule/claim, brainstorm record, DESIGN token verification
- [x] 2. TDD Red: expand `tests/test_web_shell.py`
- [x] 3. Mobile layer `^R` key plus docs header
- [x] 4. Launcher rewrite: PWA, attach, gating, log sink
- [x] 5. `scripts/web-shell.tmux.conf` template
- [x] 6. Unit suite plus syntax checks green
- [x] 7. T2 tmux plugins plus isolated save/restore proof
- [x] 8. T2 service restart plus live 401/200/WS/`-O`/cloudflared probes
- [x] 9. `docs/web-shell.md` updated
- [x] 10. `scripts/README.md`, ADR-014, `CHANGELOG.md` synced
- [x] 11. Final verification re-run and evidence recorded
- [x] 12. AC/DoD box-check, lint, atomic QA transition

## Acceptance Criteria

- [x] `scripts/web-shell.sh` passes the new client options via `-t` and the cached index still serves (cache key still hashes ttyd version plus both injected sources).
- [x] `tmux new-session -A -s "$SESSION"` replaces the list-then-create block, and two simultaneous connections never fail with a duplicate-session error.
- [x] `-O` check-origin and a bounded `-m` max-clients value are set, and `-O` is documented as tunnel-verified or removed with the reason recorded.
- [x] Zmodem and Sixel options are enabled only when their binaries are present, otherwise the launcher prints a clear skip line and leaves the option off.
- [x] The cached index injects a PWA manifest, `theme-color`, and Apple standalone meta tags, so Add to Home Screen opens the shell without a URL bar on the phone.
- [x] tmux resurrect plus continuum are installed and sourced, and the `web` session survives a host reboot with its layout.
- [x] `tmux mouse on` is set for the session, and copy-mode search remains reachable from the phone toolbar.
- [x] Session logging is opt-in via an env switch, writes under a Manager-visible directory with rotation, and is off by default.
- [x] `tests/test_web_shell.py` covers the new launcher behavior and passes in full.
- [x] `docs/web-shell.md`, `scripts/README.md`, `scripts/DECISIONS.md`, and `CHANGELOG.md` are updated.

- [x] Bounded tmux restore: no stuck `/ Restoring...` spinner, `@web_shell_restored` guard honored, timeout kills orphan spinner processes.
- [x] Mouse-clickable `DESIGN.md` tmux sessions sidebar via `ttyd -a` and serialized `OSC 2`, with desktop rail and mobile drawer.
- [x] Modern TUI copy/paste plus `extended-keys` CSI u, `rightClickSelectsWord=false`, and `history-limit 50000`.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q
- **Expected result:** All tests pass (exit 0), plus `bash -n scripts/web-shell.sh` and `node --check scripts/web-shell-mobile.js` clean, plus a live probe: unauthenticated request returns 401, authenticated returns 200, and a WebSocket client reaches the tmux session.
- **Actual result:** QA Round 2 hotfix (V6-V10, T-M6): `98 passed in 40.48s` (exit 0). `bash -n scripts/web-shell.sh scripts/web-shell-tmux-restore.sh` OK, `node --check` on `web-shell-osc52.js`, `web-shell-sidebar.js`, `web-shell-mobile.js` OK, `python3 scripts/check_docs_sync.py` => `docs-sync: OK`. Live probe after `systemctl --user restart web-shell.service` (active, `web` tmux session survived): unauth 401, auth 200 with PWA plus osc52/sidebar/mobile markers and hotfix markers (`SidebarWSProxy.OPEN`, `body.clws-collapsed #web-shell-sidebar`), WS 101 with `SET_PREFERENCES` (`rightClickSelectsWord=false`) and OSC 2 payload listing `web`, `?arg=probe_sidebar_tmp` created and listed both sessions then was removed, forged Origin rejected. Earlier rounds: Phases 6-8 97 passed; QA Round 1 hotfix 85 passed; initial round 79 passed with tunnel-verified `-O` and `RESURRECT_RESTORE_OK`.
- **Exit code:** 0

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** A misspelled `-t` client option is silently ignored by ttyd, so each option needs a live browser check. `-O` may reject the WebSocket when cloudflared rewrites Host or Origin. tmux plugins can slow startup or conflict with existing options. `pipe-pane` logging can capture sensitive terminal output, so it stays opt-in with a warning. `lrzsz` and `libsixel-bin` may be unavailable without sudo.
- **Rollback plan:** Revert the launcher and injected-script changes with git, remove the tmux plugin lines and directory, disable the log switch and delete the log directory, then `systemctl --user restart web-shell.service` (KillMode=process keeps tmux sessions alive). Each feature is independent, so partial rollback is possible per phase.

---

## Phase 1: Launcher hardening and client defaults (A6, A7, A8, A9)

### Local TODOs

- [x] Add `-t` defaults: `theme`, `scrollback=10000`, `disableLeaveAlert=true`, `rightClickSelectsWord=true`, `rendererType=webgl`, `cursorBlink=false` (quote the JSON theme correctly in bash)
- [x] Replace list-then-create with `tmux new-session -A -s "$SESSION"`
- [x] Add `-O` and `-m "${WEB_SHELL_MAX_CLIENTS:-4}"` and verify `-O` through cloudflared before keeping it
- [x] Set `mouse on` for the session and keep `Shift`-drag documented

## Phase 2: File transfer and inline images (A2, A3)

### Local TODOs

- [x] Detect `sz`/`rz` (lrzsz) and add `-t enableZmodem=true` only when present, else print a skip line
- [x] Detect `img2sixel` and add `-t enableSixel=true` only when present, else print a skip line
- [x] Document how to move a file from the phone (`sz file`) and preview an image
- [x] Record any package-install skip in the Execution Log

## Phase 3: Mobile PWA layer (A4)

### Local TODOs

- [x] Inject a manifest link (data URI or served path), `theme-color`, `apple-mobile-web-app-capable`, `apple-mobile-web-app-status-bar-style`, and an icon into the cached index
- [x] Confirm the desktop page renders unchanged (fine pointer)
- [x] Add a regression test asserting the injected tags and the closing-script-tag guard

## Phase 4: Session persistence and audit logging (A5, A10)

### Local TODOs

- [x] Install and source tmux resurrect plus continuum, with the plugin path documented
- [x] Save the `web` session layout once and confirm restore after a tmux server restart
- [x] Add opt-in `pipe-pane` logging (`WEB_SHELL_LOG_DIR`), timestamped file per session, size-capped rotation
- [x] Warn in docs that the transcript can contain secrets

## Phase 5: Tests, docs, changelog

### Local TODOs

- [x] Extend `tests/test_web_shell.py` for every launcher branch (option gating, max clients, attach idiom, logging switch)
- [x] Update `docs/web-shell.md`, `scripts/README.md`, and append a dated ADR to `scripts/DECISIONS.md`
- [x] Update `CHANGELOG.md` via Parse-Then-Append
- [x] Run `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q`, `bash -n`, and `node --check`
- [x] Live probe: 401 unauthenticated, 200 authenticated, WebSocket to tmux

## Phase 6: Bounded tmux restore (deadlock fix)

### Local TODOs

- [x] Create `scripts/web-shell-tmux-restore.sh` with a 1..120s validated timeout, once-per-server `@web_shell_restored` guard, `$HOME` expansion of `@resurrect-dir`, and process-group cleanup of the restore tree
- [x] Rewrite `scripts/web-shell.tmux.conf`: `@continuum-restore off`, guarded `run-shell -b` of the bounded wrapper
- [x] Prove restore completes under an attached pty with no lingering spinner/restore processes
- [x] Prove the timeout kills an orphan spinner child and clears the status message

## Phase 7: Sessions sidebar (`ttyd -a` + serialized `OSC 2`)

### Local TODOs

- [x] Create `scripts/web-shell-sidebar.js` with pure exports and the Graphite Desk 4-state UI
- [x] Add `--tmux-sessions-title` and multi-session `--tmux-attach <default> <target>` with URL-arg validation
- [x] Enable `ttyd -a`, set `set-titles`, `status-interval`, hooks, and inject the sidebar script behind `WEB_SHELL_SIDEBAR`
- [x] Cover parse/validate/URL/UI matrix and XSS/innerHTML bans in tests

## Phase 8: Modern TUI copy/paste and extended keys

### Local TODOs

- [x] Add `handleTerminalKeyEvent` to `scripts/web-shell-osc52.js` and attach it through `attachCustomKeyEventHandler`
- [x] Add `extended-keys on`, `extended-keys-format csi-u`, `history-limit 50000`, and `rightClickSelectsWord=false`
- [x] Verify `Shift+Enter` CSI-u behavior on tmux 3.6 bash panes and gate it if bash echoes garbage

## Execution Log & Reasoning

### Step 1: Schedule, claim, and design tokens

- Planner MCP reachable: `schedule_tasks` wrote Estimate `4h` and Deadline `2026-12-20`; `claim_next` moved the task to `tasks/in-progress/`.
- Brainstorm decision (approved by the Brain): `Brainstorm: required — Option O1 selected, tradeoffs T1-T4; O2 rejected for second daemon/auth surface; O3 rejected for missing iOS PNG icon, unbounded logs, and unguarded -O`.
- `DESIGN.md` Graphite Desk dark tokens verified: Void `#0B0E14` (background), Panel `#141A23` (surface), Panel Raised `#1B2430`, Hairline `#263141` (border), Chalk `#E6EBF2` (text), Ash `#8C99AB` (muted), Signal Mint `#5EEAD4` (accent), Ink on Mint `#04211D`. The XML sample used `#38bdf8`, which is not a DESIGN.md token, so the theme JSON and PWA colors use Signal Mint `#5EEAD4` and Void `#0B0E14` instead.
- `Stack-skill skip: root=. | markers_scanned=[scripts/web-shell.sh, scripts/web-shell-mobile.js, scripts/web-shell-osc52.js, tests/test_web_shell.py] | matched_skills=[] | reason=shell/ttyd/tmux/vanilla-JS maintenance slice with pytest test harness; no matching stack blueprint in registry.`

### Steps 2-5: TDD, mobile layer, launcher, tmux template

- TDD Red baseline before implementation: 52 failed, 27 passed (the pre-existing tests stayed green). Final state: 79 passed.
- `scripts/web-shell-mobile.js`: docs header added, `^R` (`\x12`) appended as key 13 (indices 0..11 unchanged), documented as tmux copy-mode backward search and shell reverse-i-search.
- `scripts/web-shell.sh`: full launcher rewrite. Credential validation, `-i 127.0.0.1`, `-c "$CREDENTIAL"`, and `-W` are behaviorally unchanged (auth was out of scope).
- `scripts/web-shell.tmux.conf`: new canonical persistence template (guarded plugin sourcing).
- Assumption A2: one tmux command sequence with an attaching `new-session` did not run later commands reliably (a probe showed `set-option -t =s ...` failing after the attach loop). The child now creates the session detached (`new-session -d`, a duplicate is tolerated when `has-session` succeeds), configures it, then attaches.
- Assumption A3: `pipe-pane -o` on an already-piped pane closed the existing pipe (`pane_pipe` went 1 -> 0 in a probe), so the sink opens only when `#{pane_pipe}` is 0.
- Assumption A4: the log-sink Python is passed via `-c`; `python3 - <<'PY'` would consume stdin, which is exactly the pane stream being recorded.
- Assumption A5: exact tmux targets need a trailing colon (`=name:`); `=name` is rejected for session and window options.
- Assumption A1 (colors): the XML sample accent `#38bdf8` is not a `DESIGN.md` token, so Signal Mint `#5EEAD4` and Void `#0B0E14` were used (full token list in the Step 1 entry).

### Steps 6-10: verification, authorized T2 actions, docs

- Unit suite, syntax checks, and the docs-sync gate all exit 0 (see Verification Evidence).
- Host packages: `lrzsz`, `libsixel-bin`, and `trzsz` are absent and no sudo was used, so Zmodem/trzsz/Sixel stay gated off with explicit `skip:` lines. Install them to enable those handlers.
- T2 tmux setup: cloned tmux-resurrect `cff343cf9e81983d3da0c8562b01616f12e8d548` and tmux-continuum `0698e8f4b17d6454c71bf5212895ec055c578da0`, installed `~/.config/tmux/tmux.conf`, sourced it, saved the live layout (`~/.local/share/tmux/resurrect/last`, web session present), and the isolated save -> kill-server -> restore proof printed `RESURRECT_RESTORE_OK`.
- T2 service restart: `web-shell.service` is active and the `web` tmux session survived (`KillMode=process`).
- Observation: at save time the live tmux server listed only the `web` session; session `1` was already gone. No `kill-server` ran against the default server in this task (all race and restore tests used isolated `TMUX_TMPDIR` or `-L` sockets), so this is recorded as observed, not explained.
- `-O` outcome: tunnel-verified. Through a trycloudflare quick tunnel a WS handshake with the matching public Origin returned 101, so `WEB_SHELL_CHECK_ORIGIN` stays `1`. On loopback a forged Origin is rejected by closing the connection without an HTTP status line (the probe counts that as rejection, not a literal 403).
- ttyd `SET_PREFERENCES` observed live: cursorBlink, disableLeaveAlert, fontSize, rendererType, rightClickSelectsWord, scrollback, theme.
- Docs synced: `docs/web-shell.md`, `scripts/README.md`, `scripts/DECISIONS.md` (ADR-014), `CHANGELOG.md`.

### QA Round 1 hotfix (V1-V5, T-M1..T-M5)

- V1 fixed: `_prune_old_logs` now matches strictly `^{session}-\d{8}T\d{6}Z-\d+\.log$` and sorts by `(timestamp, numeric sequence)`, so a `web` sink never prunes `web-mobile` logs (new test seeds three foreign files and proves they survive).
- V2 fixed: the create-race fallback uses exact-match `has-session -t "=${SESSION}"`, so `web` is never satisfied by an existing `web-mobile` (new test pre-creates `web-mobile` with `mouse off` and asserts `web` gets `mouse on` while `web-mobile` stays `off`).
- V3 fixed: the opt-in sink opens through `if-shell -F '#{==:#{pane_pipe},0}'` so tmux's single-threaded loop serializes concurrent connects (new barrier-synchronized 2-client test asserts one sink file, `0600`, containing the sent text).
- V4 fixed: `validate_log_dir` rejects an existing regular file (new test also proves a symlink into `~/.config/web-shell` is rejected via realpath overlap).
- V5 fixed: the logging snippet in `docs/web-shell.md` now shows the real service path (env file plus restart) and a foreground example.
- Added the `WEB_SHELL_LOG_MAX_BYTES=1073741825` upper-bound case and a `trz`-without-`tsz` gating test.
- Assumption A6: isolated tmux tests now also point `HOME` at a temp dir and drop `XDG_CONFIG_HOME`. The installed host `~/.config/tmux/tmux.conf` makes every new tmux server auto-restore sessions through continuum, which raced the session under test (observed as a transiently empty session list).
- Probe detail: the WS probe sends a resize frame after auth (a real client does too); without it tmux may not redraw, so no OUTPUT frame is observable.
- Incident recorded: the live tmux server hosting `web` ended around 11:54:59 (its ttyd client pid exited 0) and no tmux server remained. No `kill-server` was run against the default socket by this task; every probe exported `TMUX_TMPDIR`, which is verified honored. A fresh `web` session was recreated by the live probe at 12:01:45; the previous session contents are lost.

### Reopen for Phases 6-8 (QA Round 2)

- Brainstorm decision (approved by the Brain): `Brainstorm: required — Option R1 selected, tradeoffs T5-T7; R2 rejected for reverse-proxy daemon/auth surface; R3 rejected for missing mouse sidebar and boot persistence`.
- Stack-skill skip retained from the earlier round (shell/ttyd/tmux/vanilla-JS maintenance slice, no matching registry blueprint).

### Phases 6-8 implementation

- Phase 6: created `scripts/web-shell-tmux-restore.sh` (validated 1..120s timeout, `@web_shell_restored` guard, `$HOME` expansion, POSIX process-group supervision with SIGTERM then SIGKILL, status message). `scripts/web-shell.tmux.conf` now sets `@continuum-restore off`, keeps 15-minute saves, and starts the wrapper via a guarded `run-shell -b`.
- Phase 7: created `scripts/web-shell-sidebar.js` (strict OSC 2 parser, 32 KiB cap, name re-validation, command sanitization, `textContent` only, Graphite Desk 4-state UI, 260px rail, mobile drawer, paste, new-session form). The launcher adds `-a`, `--tmux-sessions-title`, `--tmux-attach <default> <target>`, 48-char session names, `WEB_SHELL_SIDEBAR`, cache-key folding, and injection order osc52 then sidebar then mobile.
- Phase 8: `handleTerminalKeyEvent` (smart Ctrl+C, Ctrl+Shift+C/V, Cmd+C/V, Shift+Insert, Shift+Enter CSI u), `attachCustomKeyEventHandler` wiring, `extended-keys` csi-u, `history-limit 50000`, `rightClickSelectsWord=false`, `set-titles` plus refresh hooks.
- Assumption A7: the attach block keeps `list-sessions` out of its own path, but `--tmux-sessions-title` legitimately uses `tmux list-sessions`; the static test scopes the no-list-then-create assertion to the attach block instead of the whole file.
- Assumption A8: `show-options -t <session> -v mouse` prints only the session override (empty when unset), so tests assert the global value plus the per-session override.
- Shift+Enter runtime: feeding CSI u through the client pty left no `13;2u` garbage in the bash pane, so the mapping stays enabled.
- Host T2: terminated 5 stuck restore/spinner/switch-client PIDs (the cleanup snippet also SIGTERMed its own invoking shell because that shell's cmdline matched the needle list; no tmux server was harmed), pre-set `@web_shell_restored 1`, installed and sourced the new tmux.conf, restarted the service, and `web` stayed alive with zero stuck processes.
- Live probe: 401, 200 with PWA plus all three scripts, WS `SET_PREFERENCES` with `rightClickSelectsWord=false`, OSC 2 payload listing `web`, `?arg=probe_sidebar_tmp` switching and listing both sessions, forged Origin rejected. The temporary probe session was removed.

### QA Round 2 hotfix (V6-V10, T-M6)

- Reopened the task from `tasks/qa/` to `tasks/in-progress/` by filesystem move (the task file was untracked, so `git mv` was not applicable) and synced the `**File:**` header.
- TDD Red: added `test_sidebar_head_load_and_three_script_websocket_chain` (Node VM, head-load `DOMContentLoaded` mount, 3-script WebSocket wrap with static constants/arity/Blob/ArrayBuffer, desktop collapse/open layout, disconnect/recover, OSC 0 payload, idempotent re-exec). Confirmed it failed before the fix (`1 failed, 97 deselected`).
- V6/V7/V8/V9: replaced `scripts/web-shell-sidebar.js` with the hardened implementation (WebSocket proxy preserves constructor arity and static readyState constants; FIFO Blob handling; open/close/error listeners; mount deferred to body/DOMContentLoaded; initial terminal-container offset + `term.fit()` poll; desktop collapse CSS/aria-hidden/open button; OSC 0/2 support; resize drawer sync; idempotent install guard). Guarded `term.paste` in `scripts/web-shell-osc52.js` with `typeof term.paste === "function"`.
- V10: updated the `web-shell.sh` bullet in `scripts/README.md` to document `-a` url-arg routing, `WEB_SHELL_SIDEBAR`, `--tmux-sessions-title`, extended-keys CSI u, `history-limit 50000`, `rightClickSelectsWord=false`, and sidebar injection; updated the Task 490 CHANGELOG test count to 98 passed.
- Verification: `98 passed`; bash/node/docs-sync all exit 0. Service restarted (`KillMode=process`, `web` session survived). Live probe confirmed 401/200/markers (`SidebarWSProxy.OPEN`, `body.clws-collapsed #web-shell-sidebar`), WS prefs + OSC 2, `?arg=` switch, forged Origin rejected, probe session cleaned up.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 4788d08..31c8962 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -34,6 +34,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 - **Task 477 — Prompt-only Brain agents for supporting harnesses (2026-12-15):** generated a zero-tool `cognitive-brain` agent whose body is the built `system-prompt.manual.md` verbatim into the Antigravity, Grok Build, and OpenCode bundles (OpenCode also ships an isolated `brain-profile/` with `default_agent: "cognitive-brain"`), plus Gemini `prompts/` + `settings.brain.json` and a Claude `launch-brain.sh` flags launcher (`--system-prompt-file`, `--tools ""`, empty MCP configuration, empty setting sources); each surface replaces the harness default system prompt instead of appending to it. Added `*-brain` shell launchers with no auto-approve flags, symmetric Prettier exclusions recorded as ADR-011, and regression coverage. Codex, Muse, and the Cursor CLI/IDE surface stay excluded with documented rationale; global installs run only after closure.

+- **Task 490 — Web shell feature pack: hardened launcher, PWA, tmux persistence, sidebar, and opt-in logging (2026-12-19):** `scripts/web-shell.sh` now validates `WEB_SHELL_{FONT_SIZE,MAX_CLIENTS,CHECK_ORIGIN,SCROLLBACK,RENDERER,SIDEBAR,LOG_DIR,LOG_MAX_BYTES,LOG_KEEP}` and passes `-m`, `-O` (tunnel-verified), `-a`, and DESIGN-aligned `-t` client defaults (theme, scrollback 10000, no leave alert, `rightClickSelectsWord=false`, `rendererType`, cursor blink off), binary-gated Zmodem/trzsz/Sixel options with `skip:` lines, a race-safe create/configure/attach child (exact-match `has-session`, `mouse on`, `extended-keys` CSI u, `history-50000`, idempotent `terminal-features` with `clipboard` + `extkeys`, single atomic `if-shell -F` `pipe-pane` sink, serialized OSC 2 titles, refresh hooks), a `--tmux-sessions-title` serializer, multi-session `--tmux-attach <default> <target>` url-arg routing, and a `--log-sink` with 0700/0600 modes, UTC-named files, byte rotation, strict session-scoped retention, and directory-only targets; the cached index injects a data-URI PWA manifest, Apple meta tags, an SVG favicon, a generated 180x180 PNG icon, and the sidebar script, with all of it folded into the cache key. New `scripts/web-shell-sidebar.js` (Graphite Desk 4-state UI, desktop rail / mobile drawer, paste and new-session controls), new `scripts/web-shell-tmux-restore.sh` (bounded restore with process-group cleanup), and `scripts/web-shell.tmux.conf` now disables `@continuum-restore` in favor of the wrapper. `scripts/web-shell-osc52.js` adds smart copy/paste and `Shift+Enter` CSI u, and `scripts/web-shell-mobile.js` adds the `^R` copy-mode search key. Closed the `pipe-pane` comment NIT. Synced `tests/test_web_shell.py` (98 passed), `docs/web-shell.md`, `scripts/README.md`, and `scripts/DECISIONS.md` (ADR-014, ADR-015). Host plugin commits: resurrect `cff343cf9e81983d3da0c8562b01616f12e8d548`, continuum `0698e8f4b17d6454c71bf5212895ec055c578da0`.
+
 ### Changed

 - **Task 479 — Windowed transcript render (2026-12-16):** a chat opens on the latest 12 turns, and each click loads 12 earlier turns. Markdown over 4000 characters, OpenUI, and Mermaid stay collapsed until expanded, so a large saved chat does not paint the whole transcript at once.
diff --git a/docs/web-shell.md b/docs/web-shell.md
index 34d068d..9595c30 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -37,8 +37,21 @@ WEB_SHELL_CREDENTIAL='you:a-long-password' bash scripts/web-shell.sh
 Open `http://127.0.0.1:7681`, log in with the same credential. The port binds
 to localhost only; nothing is exposed until you front it (below).

-Options via env: `WEB_SHELL_PORT` (default 7681),
-`WEB_SHELL_SESSION` (default `web`, shared by every tab that connects).
+Options via env (validated at startup; a malformed value exits 2):
+
+| Variable                  | Default    | Purpose                                                                                                    |
+| ------------------------- | ---------- | ---------------------------------------------------------------------------------------------------------- |
+| `WEB_SHELL_PORT`          | `7681`     | Loopback TCP port                                                                                          |
+| `WEB_SHELL_SESSION`       | `web`      | Shared tmux session name                                                                                   |
+| `WEB_SHELL_FONT_SIZE`     | `16`       | Desktop font size, 8..48                                                                                   |
+| `WEB_SHELL_MAX_CLIENTS`   | `4`        | Concurrent ttyd clients, 1..64                                                                             |
+| `WEB_SHELL_CHECK_ORIGIN`  | `1`        | Enforce a matching WebSocket `Origin` (`-O`); tunnel-verified, set `0` only if a proxy rewrites the Origin |
+| `WEB_SHELL_SCROLLBACK`    | `10000`    | xterm scrollback lines, 100..100000                                                                        |
+| `WEB_SHELL_RENDERER`      | `webgl`    | `webgl`, `canvas`, or `dom`                                                                                |
+| `WEB_SHELL_SIDEBAR`       | `1`        | Mouse-clickable sessions sidebar (`0` disables)                                                            |
+| `WEB_SHELL_LOG_DIR`       | unset      | Opt-in session transcript directory (see Session logging)                                                  |
+| `WEB_SHELL_LOG_MAX_BYTES` | `10485760` | Rotate a log file at this size, 1024..1073741824                                                           |
+| `WEB_SHELL_LOG_KEEP`      | `5`        | Newest rotated log files kept, 1..100                                                                      |

 ## Put it behind cloudflared

@@ -78,13 +91,13 @@ Automatic clipboard writes from fullscreen TUIs (OpenCode, Claude Code
   are dropped; when async clipboard is blocked (Safari, strict mobile
   browsers) a 1-tap fallback toast button appears instead.

-Optional mouse selection inside tmux copy-mode:
+Mouse mode is enabled on the web session automatically (`mouse on`), so
+wheel scrolling, pane taps, and copy-mode selection work from a phone
+too. Hold `Shift` while dragging to select natively in xterm.js instead.

-```bash
-tmux set -g mouse on
-```
-
-Hold `Shift` while dragging to select in xterm.js instead.
+Copy-mode search from the phone toolbar: tap `Copy mode`, then `^R`
+and type the term (tmux's default emacs keytable starts a backward
+search). At a shell prompt `^R` is reverse-i-search.

 ## Inside the shell

@@ -118,11 +131,19 @@ On a phone it provides:
   or virtual-keyboard resize. Tablets keep `WEB_SHELL_FONT_SIZE`.
 - A bottom touch toolbar with 44px targets and safe-area padding:
   Esc, Tab, Ctrl-C, Ctrl-D, arrow keys, PgUp/PgDn, plus one-tap tmux
-  Detach and Copy mode. Keys go out as fixed ttyd INPUT frames over
-  the page WebSocket, so they work against the same tmux session.
+  Detach, Copy mode, and `^R` search. Keys go out as fixed ttyd INPUT
+  frames over the page WebSocket, so they work against the same tmux
+  session.
 - `viewport-fit=cover` for notched screens, and a screen wake lock
   while the page is visible where the browser supports it (older
   Safari simply skips it and reconnects on wake as before).
+- Add to Home Screen: the page carries a web app manifest (standalone
+  display, dark theme), Apple mobile meta tags, and a generated
+  180x180 PNG icon, so the shortcut opens fullscreen without the URL
+  bar. Everything is a `data:` URI because `ttyd -I` serves a single
+  HTML document. On Android use the browser menu's Add to Home Screen
+  (no service worker is served, so Chrome shows no install banner);
+  on iOS use Share, then Add to Home Screen.

 Clipboard copy from TUIs still needs HTTPS (a secure context), so
 front the fixed port with cloudflared as above before expecting
@@ -139,10 +160,114 @@ WEB_SHELL_PORT=7682 WEB_SHELL_SESSION=web-mobile bash scripts/web-shell.sh
 cloudflared tunnel --url http://127.0.0.1:7682
 ```

+## Sessions sidebar
+
+The served page includes a sessions sidebar (`WEB_SHELL_SIDEBAR=1`, the
+default):
+
+- Desktop: a 260px rail that can be collapsed (the choice persists in
+  `localStorage`) and refits the terminal.
+- Phone (max-width 859px): a slide-over drawer with a backdrop, closed
+  by `Escape` or a backdrop tap.
+- Each row is a real link to `/?arg=<session>` (ttyd `-a` forwards the
+  argument to the attach child), so tapping a session switches to it.
+- `+ New session` validates the name, and `Paste` sends clipboard text
+  to the terminal.
+- Data arrives as a serialized OSC 2 window title
+  (`__CLWS_SESSIONS_V1__:<base64>`) produced by
+  `web-shell.sh --tmux-sessions-title`. The sidebar re-validates every
+  name and renders with `textContent` only, never markup.
+- Set `WEB_SHELL_SIDEBAR=0` to serve the page without the sidebar.
+
+## Modern TUI keyboard and copy/paste
+
+- `extended-keys on` with `extended-keys-format csi-u` is set on the tmux
+  server, and `terminal-features` carries one `xterm*:extkeys` entry.
+- `history-limit` is 50000 for long agent output.
+- `rightClickSelectsWord=false`, so right-click pastes instead of
+  selecting a word.
+- `Ctrl+Shift+C` copies, `Ctrl+C` with a selection copies instead of
+  sending SIGINT, `Ctrl+Shift+V` pastes, and `Cmd+C`/`Cmd+V` work on Mac.
+- `Shift+Enter` sends CSI u (`ESC [ 13 ; 2 u`) so TUIs can distinguish
+  it from plain `Enter`.
+
+## File transfer and images
+
+Zmodem, trzsz, and Sixel are enabled only when the host has the
+binaries. Otherwise the launcher prints a `skip:` line and leaves the
+ttyd option off, so the page never advertises a handler that cannot
+work.
+
+```bash
+sudo apt-get install lrzsz libsixel-bin   # enables Zmodem and Sixel
+# optional faster transfers: install trzsz
+```
+
+- Download to the browser: `sz path/to/file` starts a Zmodem transfer
+  that the ttyd frontend offers as a browser download.
+- Upload from the browser: run `rz`, then pick the file in the dialog.
+- Preview an image inline: `img2sixel image.png`.
+- `trzsz` is enabled when `trzsz` (or `trz` plus `tsz`) is installed.
+
+## Session persistence (tmux-resurrect + tmux-continuum)
+
+`scripts/web-shell.tmux.conf` is the canonical source, installed as
+`~/.config/tmux/tmux.conf`:
+
+- Plugins live in `~/.config/tmux/plugins/tmux-resurrect` and
+  `~/.config/tmux/plugins/tmux-continuum` (pinned commits are recorded
+  in `scripts/DECISIONS.md` ADR-014).
+- Saved layouts: `~/.local/share/tmux/resurrect/last`.
+- `@continuum-restore off`: boot restore is handled by the bounded
+  `scripts/web-shell-tmux-restore.sh` wrapper instead (20s default
+  timeout, once-per-server `@web_shell_restored` guard, process-group
+  cleanup), so a `/ Restoring...` spinner can never hang the status bar.
+- `@continuum-save-interval 15` snapshots every 15 minutes.
+- Sourcing is guarded with `if-shell`, so removing the plugin
+  directories degrades cleanly.
+- Rollback: remove the plugin lines (or the whole file) and the plugin
+  directories; tmux keeps running with its defaults.
+
+## Session logging (opt-in)
+
+Set `WEB_SHELL_LOG_DIR` to an absolute directory to record pane
+transcripts.
+
+For the systemd user service, add the variable to
+`~/.config/web-shell/env` (never point it at `~/.config/web-shell` itself),
+then restart the unit:
+
+```bash
+echo 'WEB_SHELL_LOG_DIR=/home/you/web-shell-logs' >> ~/.config/web-shell/env
+systemctl --user restart web-shell.service
+```
+
+For a manual foreground launch:
+
+```bash
+WEB_SHELL_CREDENTIAL='you:a-long-password' \
+  WEB_SHELL_LOG_DIR="$HOME/web-shell-logs" bash scripts/web-shell.sh
+```
+
+- Off by default: no `pipe-pane` sink is opened without the variable,
+  and a second client does not duplicate an existing sink.
+- Files: `<session>-<UTC timestamp>-<seq>.log`, mode `0600`, directory
+  `0700`, rotated at `WEB_SHELL_LOG_MAX_BYTES`, keeping the newest
+  `WEB_SHELL_LOG_KEEP` files.
+- The credential directory `~/.config/web-shell` is rejected as a log
+  target.
+- **Secrets warning:** a transcript captures everything printed or
+  pasted in the pane, including tokens, API keys, and passwords. Treat
+  log files as secrets, disable by unsetting `WEB_SHELL_LOG_DIR` and
+  restarting, and delete old files you no longer need.
+
 ## Security notes

 - Binds `127.0.0.1` only; check with `ss -ltn | grep 7681`.
 - Unauthenticated requests get HTTP 401 (verified in task 457).
+- `-O` enforces a matching WebSocket `Origin` (verified through a
+  cloudflared quick tunnel: matching Origin upgrades, forged Origin is
+  rejected), and `-m` caps concurrent clients (default 4).
 - The `0600` env file holds the credential (never commit it, never paste it
   in chat); `ttyd -c` still shows it in local process listings (`ps`), so
   run on a trusted single-user host and pair with Cloudflare Access.
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 1f70bea..0255ecf 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -92,3 +92,21 @@
 - **Decision:** Expand `DEFAULT_TARGETS` to `("opencode", "agy", "grok", "cursor", "gemini")`; spawn child agents with `start_new_session=(os.name == "posix")`; track `_client_writers` and close all open client writers before `asyncio.wait_for(self.server.wait_closed(), timeout=2.0)` (calling `abort_clients()` on timeout); close child stdin and signal the child process group via `_signal_child_group` (`SIGTERM` -> `stop_grace_seconds()` bounded `0.2..30.0s`, default `5.0s` -> `SIGKILL`); and track `_requested_shutdown` so intentional stops (`SIGTERM`, `SIGINT`, `_acpmux/stop`) always exit `0` while unexpected child crashes return `1`.
 - **Consequences:** `systemctl --user stop` completes cleanly within seconds with exit code `0` and no orphaned grandchildren, while real child crashes still surface non-zero exit codes to systemd.
 - **Rollback:** Revert `scripts/acp_daemon.py` and `tests/test_zed_acp.py` changes to restore the prior 3-target `DEFAULT_TARGETS` and single-process `terminate()` flow.
+
+## [2026-12-19] ADR-014: Hardened web-shell launcher, data-URI PWA, direct tmux persistence, and opt-in rotating log sink
+
+- **Context:** The web shell exposed a single ttyd client option (font size): no origin check, no client cap, a list-then-create attach race, and no way to move files, preview images, persist tmux layouts, or audit sessions. Phones had no home-screen standalone launch, and the terminal palette ignored the `DESIGN.md` Graphite Desk tokens. The package install of `lrzsz`/`libsixel-bin` is not available on this host without sudo.
+- **Decision:** Validate every launcher switch before binding (`WEB_SHELL_FONT_SIZE` 8..48, `MAX_CLIENTS` 1..64, `CHECK_ORIGIN` 0|1, `SCROLLBACK` 100..100000, `RENDERER` webgl|canvas|dom, `LOG_MAX_BYTES` 1024..1073741824, `LOG_KEEP` 1..100, `LOG_DIR` absolute safe path that never overlaps `~/.config/web-shell`). ttyd now gets `-m`, `-O`, and DESIGN-aligned client defaults (`theme` built from Void `#0B0E14`, Chalk `#E6EBF2`, Signal Mint `#5EEAD4`, Ink on Mint `#04211D`, Hairline `#263141`, Panel `#141A23`, Ash `#8C99AB`; plus scrollback, leave-alert, word-select, renderer, and cursor-blink). `-O` is tunnel-verified: a matching Origin over a trycloudflare quick tunnel upgraded with `101`, and a forged Origin on loopback was rejected (ttyd closes without an HTTP status line). The cached index now also injects PWA metadata with `data:` URIs (manifest, SVG favicon, generated 180x180 PNG apple-touch-icon), and the cache key hashes the ttyd version plus the PWA head plus both script sources, guarding the PWA head against script tags. The attach child is race-safe (`new-session -d` with a tolerated duplicate only when exact-match `has-session -t "=${SESSION}"` succeeds), sets per-session `mouse on` through exact `=name:` targets, normalizes `terminal-features` idempotently, opens the opt-in `pipe-pane` sink atomically via `if-shell -F` on `#{pane_pipe}`, then attaches with `exec tmux new-session -A -s "$SESSION"`. `--log-sink` runs from `bash` with embedded Python passed via `-c` (a heredoc would consume the pane stream on stdin), writing 0700-directory, 0600 UTC-named files with byte rotation and strict session-scoped retention (`^{session}-\d{8}T\d{6}Z-\d+\.log$`, numeric sequence ordering); `validate_log_dir` also rejects an existing regular file as the log target. `scripts/web-shell.tmux.conf` is the persistence source. Pinned plugins: tmux-resurrect `cff343cf9e81983d3da0c8562b01616f12e8d548`, tmux-continuum `0698e8f4b17d6454c71bf5212895ec055c578da0`. Zmodem/trzsz/Sixel stay off unless their binaries exist.
+- **Consequences:** File transfer, image preview, session persistence, and audit logging are available without weakening the loopback-only bind or basic auth. A malformed env var fails fast instead of launching. `-O` can be disabled for proxies that rewrite Origin. The log directory is opt-in and can capture secrets by nature, so it is documented with a warning. The package-gated features stay dormant on this host until `lrzsz`/`libsixel-bin` are installed.
+- **Rollback:** Per phase: remove the extra `-t`/`-O`/`-m` flags, the PWA head from the cache builder, the tmux plugin lines and `~/.config/tmux` plugin directories, or unset `WEB_SHELL_LOG_DIR` and delete the log directory. Each is independent and the cached index rebuilds itself from the new key inputs.
+
+## [2026-12-19] ADR-015: Bounded tmux restore, OSC 2 sessions sidebar, and modern TUI keyboard ergonomics
+
+- **Context:** tmux-continuum's boot restore ran through nested `tmux run-shell` and spawned `tmux_spinner.sh` plus a hung `tmux switch-client`, leaving `/ Restoring...` stuck on the status bar for hours after the tmux server was recreated. The page had no mouse-clickable session switcher (only keyboard detach/copy), and modern TUIs lost copy/paste ergonomics: no smart `Ctrl+C`, no `extended-keys` CSI u, a low history limit, and right-click selecting words instead of pasting.
+- **Decision (Option R1):**
+  - **Bounded restore:** `scripts/web-shell-tmux-restore.sh` runs `restore.sh` in its own POSIX process group with a validated 1..120s timeout (default 20), a once-per-server `@web_shell_restored` guard, `$HOME` expansion of `@resurrect-dir`, and guaranteed SIGTERM/SIGKILL group cleanup plus a status-line message. `scripts/web-shell.tmux.conf` sets `@continuum-restore off` (saves stay on, 15-minute interval) and starts the wrapper through a guarded `run-shell -b`.
+  - **Sessions sidebar:** `ttyd -a` forwards `/?arg=<session>` to `--tmux-attach <default> <target>`, and `--tmux-sessions-title` serializes `list-sessions`/`list-panes` into `__CLWS_SESSIONS_V1__:<base64>` inside an OSC 2 title. `scripts/web-shell-sidebar.js` parses it (strict base64, 32 KiB cap, 48-char name re-validation, sanitized commands) and renders a Graphite Desk 4-state UI with `textContent` only: a 260px collapsible desktop rail and a `min(85vw,300px)` mobile drawer with backdrop and `Escape`, `2px #5EEAD4` active borders, `aria-current="page"`, new-session validation, and a paste button.
+  - **TUI ergonomics:** `extended-keys on`, `extended-keys-format csi-u`, `history-limit 50000`, `mouse on`, `xterm*:extkeys` in `terminal-features`, `set-titles` with the sessions serializer, refresh hooks, and `rightClickSelectsWord=false`. `web-shell-osc52.js` gains the pure `handleTerminalKeyEvent` policy (smart `Ctrl+C`, `Ctrl+Shift+C/V`, `Cmd+C/V`, `Shift+Insert`, `Shift+Enter` CSI u).
+  - DESIGN.md tokens only: Void `#0B0E14`, Panel `#141A23`, Raised `#1B2430`, Hairline `#263141`, Chalk `#E6EBF2`, Ash `#8C99AB`, Signal Mint `#5EEAD4`, Ink on Mint `#04211D`, plus state colors.
+- **Consequences:** The restore spinner is bounded and cannot orphan. Sessions switch by mouse or touch, and the title stream carries only names, counts, and sanitized commands. Extended keys and CSI u improve Neovim and agent TUIs. The title command runs every status interval (5s), so it is kept cheap. Sidebar data depends on ttyd's url-arg mode, which also means any argument reaching the child is strictly validated.
+- **Rollback:** Set `WEB_SHELL_SIDEBAR=0`, remove the wrapper line from `~/.config/tmux/tmux.conf`, restore `@continuum-restore on`, and revert the launcher/osc52 edits. Each layer is independent, and the cached index rebuilds from the changed key inputs.
diff --git a/scripts/README.md b/scripts/README.md
index 92c6c78..0305c8d 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -9,9 +9,12 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
 - `build_antigravity_plugin.py` — Unified 8-harness plugin builder (`HARNESS_REGISTRY`) generating all active Hands plugin/extension adapters from OpenCode sources: Antigravity (`harnesses/cognitive-lead-agy/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), OpenCode baseline (`harnesses/cognitive-lead-opencode/`), Cursor (`harnesses/cognitive-lead-cursor/`, emitting both `cognitive-executor` and `cognitive-discovery` agents), Grok Build TUI (`harnesses/cognitive-lead-grok/`), and Gemini CLI (`harnesses/cognitive-lead-gemini/`), plus syncing `zac_guard.py` into scaffolded future harnesses (`cognitive-lead-claude`, `cognitive-lead-codex`, `cognitive-lead-muse`). Supports `--target all|antigravity|opencode|cursor|grok|gemini|claude|codex|muse` and `--check` (with manifest uniqueness validation). It also emits the zero-tool `cognitive-brain` profiles from `system-prompt.manual.md` plus the OpenUI skill (OpenCode `brain-profile/`, Gemini `prompts/brain.md` and `settings.brain.json`, Claude `prompts/brain.md` and `launch-brain.sh`). `system-prompt.manual.md` itself stays untouched.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`). Interactive `agy`/`agy acp` and `grok`/`grok agent` inject `--agent cognitive-executor`. `oc-hands` is plain `opencode` (`default_agent` is `cognitive-executor`; OpenCode 2.4.5 rejects `--agent`). Other subcommands (`plugin`, `mcp`, `extensions`, `update`) pass through. `*-brain` launchers (`agy-brain`, `grok-brain`, `gemini-brain`, `oc-brain`, `claude-brain`) select the zero-tool Brain agent with no auto-approve flags.
-- `web-shell.sh` — Localhost-only web shell: `ttyd` (basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, cached `ttyd -I` index injecting the OSC 52 bridge and the mobile layer) serving one shared tmux session (`WEB_SHELL_SESSION`, `WEB_SHELL_PORT`); `--tmux-attach` child wires `allow-passthrough`/`set-clipboard` before attach. See `docs/web-shell.md`.
-- `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); embedded into the served page, never committed as minified HTML.
-- `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
+- `web-shell.sh` — Localhost-only web shell: `ttyd` (basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, origin check `-O`, URL-arg `-a` multi-session routing, client cap `-m`, cached `ttyd -I` index injecting PWA metadata plus the OSC 52 bridge, the sessions sidebar, and the mobile layer) serving one shared tmux session (`WEB_SHELL_SESSION`, `WEB_SHELL_PORT`); `--tmux-attach` child creates the target session race-free (exact-match `has-session -t "=${SESSION}"`), wires `allow-passthrough`/`set-clipboard`/`mouse`/`extended-keys` CSI u/`history-limit 50000`/idempotent `terminal-features` (`clipboard` + `extkeys`), opens the opt-in `pipe-pane` sink atomically through `if-shell -F`, then attaches with `exec tmux new-session -A -s "$SESSION"`; `--tmux-sessions-title` serializes OSC 2 session lists for the sidebar; `--log-sink` rotates `0600` logs under a `0700` directory and prunes strictly session-scoped `^{session}-\d{8}T\d{6}Z-\d+\.log$` files. `WEB_SHELL_SIDEBAR` toggles the sidebar, `rightClickSelectsWord=false` preserves TUI paste, and Zmodem/trzsz/Sixel stay binary-gated. See `docs/web-shell.md`.
+- `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); also owns the pure `handleTerminalKeyEvent` copy/paste and CSI-u Shift+Enter policy; embedded into the served page, never committed as minified HTML.
+- `web-shell-sidebar.js` — Sessions sidebar (Node-testable OSC 2 parser plus name validators, DESIGN.md Graphite Desk 4-state UI, 260px desktop rail / mobile drawer, paste and new-session controls). See `docs/web-shell.md`.
+- `web-shell-tmux-restore.sh` — Bounded tmux-resurrect boot restore wrapper (validated timeout, once-per-server guard, process-group spinner cleanup). See ADR-015.
+- `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames including `^R` copy-mode search, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
+- `web-shell.tmux.conf` — Canonical tmux persistence config, installed as `~/.config/tmux/tmux.conf`: `tmux-resurrect` + `tmux-continuum` settings with `if-shell`-guarded plugin sourcing and the bounded `run-shell -b` restore wrapper. See ADR-015.
 - `gemini_oauth_login.py` — Single-shot Gemini CLI OAuth login for headless hosts: reads the client id/secret from the installed bundle, one stable PKCE S256 challenge, no TUI timer or retry-with-new-challenge, Google's exact error body on failure, and writes `~/.gemini/oauth_creds.json` in the CLI's own credential shape. `--state`/`--exchange` split the URL step from the code step.
 - `prompt-build/assemble_system_prompt.py` — Assembles `system-prompt.md` from `prompts/` in `manifest.txt` order. `--mode manual|automatic` selects the emission topology (`automatic` → `system-prompt.md` + stage artifacts; `manual` → `system-prompt.manual.md`); `--check` gates both prompts and all stage artifacts.
 - `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
diff --git a/scripts/web-shell-mobile.js b/scripts/web-shell-mobile.js
index 54f3089..a632b0d 100644
--- a/scripts/web-shell-mobile.js
+++ b/scripts/web-shell-mobile.js
@@ -1,3 +1,4 @@
+// Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
 /**
  * Mobile layer for the ttyd web shell: coarse-pointer auto font, touch key
  * toolbar, and a screen wake lock. Injected beside web-shell-osc52.js by
@@ -37,6 +38,11 @@
    * pty for that key. Tmux combos prefix the key with the tmux prefix byte
    * (Ctrl-B, 0x02) so Detach and Copy mode work in one tap.
    *
+   * The final ^R entry sends Ctrl-R (0x12): inside tmux copy-mode (emacs
+   * keytable) it starts a backward search, and at a shell prompt it opens
+   * reverse-i-search. Indices 0..11 are pinned by tests and must keep their
+   * order; new keys append at the end.
+   *
    * @type {Array<{id: string, label: string, sequence: string}>}
    */
   var KEY_SEQUENCES = [
@@ -52,6 +58,7 @@
     { id: "pgdn", label: "PgDn", sequence: "\x1b[6~" },
     { id: "tmux-detach", label: "Detach", sequence: "\x02d" },
     { id: "tmux-copy", label: "Copy mode", sequence: "\x02[" },
+    { id: "ctrlr", label: "^R", sequence: "\x12" },
   ];

   /**
diff --git a/scripts/web-shell-osc52.js b/scripts/web-shell-osc52.js
index c51d1fa..d66abb4 100644
--- a/scripts/web-shell-osc52.js
+++ b/scripts/web-shell-osc52.js
@@ -376,6 +376,120 @@
     }
   }

+  /**
+   * Decide what the terminal should do with a keydown event for modern TUI
+   * copy/paste ergonomics.
+   *
+   * Returning false tells xterm.js to stop processing the key; returning true
+   * lets xterm.js encode it normally. The function is pure: it reads `state`
+   * and calls only the supplied `actions`, which keeps it unit-testable.
+   *
+   * @param {KeyboardEvent} ev Browser key event.
+   * @param {{ isMac?: boolean, hasSelection?: boolean, selection?: string }} state Terminal state snapshot.
+   * @param {{ copyText?: (t: string) => void, clearSelection?: () => void, pasteFromClipboard?: () => void, sendInput?: (s: string) => void }} actions Side-effect callbacks.
+   * @returns {boolean} True to let xterm.js handle the key, false when consumed.
+   */
+  function handleTerminalKeyEvent(ev, state, actions) {
+    // Only keydown is handled; keyup/keypress must flow through untouched.
+    if (!ev || ev.type !== "keydown") {
+      return true;
+    }
+    state = state || {};
+    actions = actions || {};
+    var isMac = !!state.isMac;
+    var hasSelection = !!(state.hasSelection && state.selection);
+    var key = ev.key || "";
+
+    // Shift+Enter: emit CSI u so TUIs can tell it apart from plain Enter.
+    if (key === "Enter" && ev.shiftKey && !ev.ctrlKey && !ev.altKey && !ev.metaKey) {
+      if (ev.preventDefault) {
+        ev.preventDefault();
+      }
+      if (typeof actions.sendInput === "function") {
+        actions.sendInput("\x1b[13;2u");
+      }
+      return false;
+    }
+
+    // Shift+Insert: let the browser fire its native paste event (no double paste).
+    if (key === "Insert" && ev.shiftKey && !ev.ctrlKey && !ev.altKey && !ev.metaKey) {
+      return false;
+    }
+
+    // Explicit copy: Ctrl+Shift+C on non-Mac, Cmd+Shift+C on Mac.
+    if (
+      ((isMac && ev.metaKey) || (!isMac && ev.ctrlKey)) &&
+      ev.shiftKey &&
+      !ev.altKey &&
+      (key === "c" || key === "C")
+    ) {
+      if (ev.preventDefault) {
+        ev.preventDefault();
+      }
+      if (hasSelection) {
+        if (typeof actions.copyText === "function") {
+          actions.copyText(state.selection);
+        }
+        if (typeof actions.clearSelection === "function") {
+          actions.clearSelection();
+        }
+      }
+      return false;
+    }
+
+    // Smart Ctrl+C on non-Mac: copy a selection, otherwise pass SIGINT.
+    if (!isMac && ev.ctrlKey && !ev.shiftKey && !ev.altKey && !ev.metaKey && (key === "c" || key === "C")) {
+      if (hasSelection) {
+        if (ev.preventDefault) {
+          ev.preventDefault();
+        }
+        if (typeof actions.copyText === "function") {
+          actions.copyText(state.selection);
+        }
+        if (typeof actions.clearSelection === "function") {
+          actions.clearSelection();
+        }
+        return false;
+      }
+      return true;
+    }
+
+    // Cmd+C on Mac: copy when possible, but always swallow it so it never types "c".
+    if (isMac && ev.metaKey && !ev.ctrlKey && !ev.altKey && !ev.shiftKey && (key === "c" || key === "C")) {
+      if (hasSelection) {
+        if (ev.preventDefault) {
+          ev.preventDefault();
+        }
+        if (typeof actions.copyText === "function") {
+          actions.copyText(state.selection);
+        }
+        if (typeof actions.clearSelection === "function") {
+          actions.clearSelection();
+        }
+      }
+      return false;
+    }
+
+    // Ctrl+Shift+V on non-Mac: paste from the async clipboard API.
+    if (!isMac && ev.ctrlKey && ev.shiftKey && !ev.altKey && !ev.metaKey && (key === "v" || key === "V")) {
+      if (ev.preventDefault) {
+        ev.preventDefault();
+      }
+      if (typeof actions.pasteFromClipboard === "function") {
+        actions.pasteFromClipboard();
+      }
+      return false;
+    }
+
+    // Cmd+V on Mac: leave preventDefault alone so the native paste event fires once.
+    if (isMac && ev.metaKey && !ev.ctrlKey && !ev.altKey && !ev.shiftKey && (key === "v" || key === "V")) {
+      return false;
+    }
+
+    // Everything else (including Ctrl+V and plain Enter) goes to xterm.js.
+    return true;
+  }
+
   /**
    * Install the non-invasive WebSocket proxy once in browser environments.
    */
@@ -389,6 +503,8 @@
     window.__webShellOsc52Installed = true;

     var NativeWebSocket = window.WebSocket;
+    // Most recent ttyd socket, used to send INPUT frames for key sequences.
+    var latestSocket = null;
     function WebSocketProxy() {
       var args = Array.prototype.slice.call(arguments);
       // Preserve exact argument arity so browsers never coerce undefined protocols.
@@ -419,6 +535,7 @@
         }
       });

+      latestSocket = ws;
       return ws;
     }

@@ -428,6 +545,135 @@
     WebSocketProxy.CLOSING = NativeWebSocket.CLOSING;
     WebSocketProxy.CLOSED = NativeWebSocket.CLOSED;
     window.WebSocket = WebSocketProxy;
+
+    /**
+     * Send a raw byte sequence to the pty as a ttyd INPUT frame (command id '0').
+     *
+     * @param {string} sequence Terminal byte sequence (for example the CSI u Shift+Enter).
+     */
+    function sendInput(sequence) {
+      var sock = latestSocket;
+      if (!sock || sock.readyState !== 1) {
+        return;
+      }
+      var payload = new Uint8Array(sequence.length + 1);
+      payload[0] = 0x30;
+      for (var i = 0; i < sequence.length; i++) {
+        payload[i + 1] = sequence.charCodeAt(i) & 0xff;
+      }
+      sock.send(payload);
+    }
+
+    /**
+     * Show a short-lived accessible status pill using DESIGN.md Graphite Desk tokens.
+     *
+     * @param {string} message Status text ("Copied", "Paste blocked by browser", ...).
+     */
+    function showCopiedNotice(message) {
+      if (typeof document === "undefined" || !document.body) {
+        return;
+      }
+      var existing = document.getElementById("web-shell-copy-notice");
+      if (existing && existing.parentNode) {
+        existing.parentNode.removeChild(existing);
+      }
+      var pill = document.createElement("div");
+      pill.id = "web-shell-copy-notice";
+      pill.setAttribute("role", "status");
+      pill.setAttribute("aria-live", "polite");
+      pill.textContent = message;
+      // Panel surface, Signal Mint border, Chalk text, zero motion.
+      pill.style.position = "fixed";
+      pill.style.right = "16px";
+      pill.style.bottom = "16px";
+      pill.style.zIndex = "2147483647";
+      pill.style.background = "#141a23";
+      pill.style.color = "#e6ebf2";
+      pill.style.border = "1px solid #5eead4";
+      pill.style.borderRadius = "6px";
+      pill.style.padding = "8px 12px";
+      pill.style.fontFamily = "system-ui, -apple-system, sans-serif";
+      pill.style.fontSize = "13px";
+      pill.style.pointerEvents = "none";
+      document.body.appendChild(pill);
+      setTimeout(function () {
+        if (pill.parentNode) {
+          pill.parentNode.removeChild(pill);
+        }
+      }, 1600);
+    }
+
+    /**
+     * Detect the Mac modifier convention without a user-agent library.
+     *
+     * @returns {boolean} True on macOS/iOS-like platforms.
+     */
+    function isMacPlatform() {
+      var source =
+        (typeof navigator !== "undefined" && (navigator.platform || navigator.userAgent)) || "";
+      return /Mac|iPhone|iPad/.test(source);
+    }
+
+    // Attach the custom key handler once ttyd publishes window.term (poll at most 5s).
+    var keysAttached = false;
+    var pollCount = 0;
+    function attachKeysWhenReady() {
+      if (keysAttached) {
+        return;
+      }
+      if (window.__webShellKeysAttached) {
+        keysAttached = true;
+        return;
+      }
+      var term = window.term;
+      if (term && typeof term.attachCustomKeyEventHandler === "function") {
+        keysAttached = true;
+        window.__webShellKeysAttached = true;
+        term.attachCustomKeyEventHandler(function (ev) {
+          var selection = typeof term.getSelection === "function" ? term.getSelection() : "";
+          return handleTerminalKeyEvent(
+            ev,
+            { isMac: isMacPlatform(), hasSelection: !!selection, selection: selection },
+            {
+              copyText: function (text) {
+                writeClipboard(text);
+                showCopiedNotice("Copied");
+              },
+              clearSelection: function () {
+                if (typeof term.clearSelection === "function") {
+                  term.clearSelection();
+                }
+              },
+              pasteFromClipboard: function () {
+                if (
+                  typeof navigator !== "undefined" &&
+                  navigator.clipboard &&
+                  navigator.clipboard.readText
+                ) {
+                  navigator.clipboard.readText().then(
+                    function (text) {
+                      if (text && typeof term.paste === "function") {
+                        term.paste(text);
+                      }
+                    },
+                    function () {
+                      showCopiedNotice("Paste blocked by browser");
+                    }
+                  );
+                }
+              },
+              sendInput: sendInput,
+            }
+          );
+        });
+        return;
+      }
+      if (pollCount++ < 50) {
+        setTimeout(attachKeysWhenReady, 100);
+      }
+    }
+
+    attachKeysWhenReady();
   }

   if (typeof module !== "undefined" && module.exports) {
@@ -437,6 +683,7 @@
       decodeBase64Utf8: decodeBase64Utf8,
       createOsc52Parser: createOsc52Parser,
       handleTtydFrame: handleTtydFrame,
+      handleTerminalKeyEvent: handleTerminalKeyEvent,
     };
   } else {
     installBrowserBridge();
diff --git a/scripts/web-shell-sidebar.js b/scripts/web-shell-sidebar.js
new file mode 100644
index 0000000..7a0bd3f
--- /dev/null
+++ b/scripts/web-shell-sidebar.js
@@ -0,0 +1,882 @@
+// Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+/**
+ * Sessions sidebar for the Cognitive Lead web shell.
+ *
+ * Injected beside web-shell-osc52.js and web-shell-mobile.js inside <head>.
+ * Renders a mouse-clickable tmux session list (collapsible 260px desktop rail /
+ * <=859px mobile slide-over drawer), a validated new-session form, and a paste
+ * button, using DESIGN.md Graphite Desk tokens only.
+ *
+ * Session data arrives as a serialized OSC 2 (or OSC 0) window title produced
+ * by `web-shell.sh --tmux-sessions-title`:
+ *   __CLWS_SESSIONS_V1__:<base64 JSON>
+ *
+ * Security invariants:
+ * - Rendering uses textContent and createElement only; innerHTML is banned so a
+ *   hostile session name or command can never become markup.
+ * - The title payload is size-capped (32 KiB) and every session name is
+ *   re-validated before it reaches the DOM or a URL.
+ * - WebSocket proxy preserves exact constructor arity and static readyState
+ *   constants (CONNECTING, OPEN, CLOSING, CLOSED) so ttyd and mobile.js stay intact.
+ * - Never include a literal closing script tag in this file because it is
+ *   embedded verbatim inside an inline script block.
+ */
+(function (root) {
+  "use strict";
+
+  /** Sentinel prefix that marks a title as a sessions payload. */
+  var SENTINEL_PREFIX = "__CLWS_SESSIONS_V1__:";
+  /** Hard cap on a title we are willing to parse (32 KiB). */
+  var MAX_TITLE_BYTES = 32 * 1024;
+  /** Session names: same contract as the launcher (max 48 chars). */
+  var SESSION_NAME_RE = /^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$/;
+  /** Maximum number of sessions rendered from one payload. */
+  var MAX_SESSIONS = 32;
+  /** Terminal command sanitizer: shell-safe characters only, max 24. */
+  var CMD_RE = /[^A-Za-z0-9._+-]/g;
+  /** localStorage key persisting desktop collapse preference. */
+  var STORAGE_KEY = "web-shell-sidebar-collapsed";
+
+  /**
+   * Decode Base64 into a UTF-8 string.
+   *
+   * @param {string} encoded Canonical Base64.
+   * @returns {string} Decoded text.
+   */
+  function _base64DecodeUtf8(encoded) {
+    var bytes;
+    if (typeof Buffer !== "undefined" && typeof Buffer.from === "function") {
+      bytes = new Uint8Array(Buffer.from(encoded, "base64"));
+    } else {
+      var bin = atob(encoded);
+      bytes = new Uint8Array(bin.length);
+      for (var i = 0; i < bin.length; i++) {
+        bytes[i] = bin.charCodeAt(i);
+      }
+    }
+    if (typeof TextDecoder === "function") {
+      return new TextDecoder("utf-8", { fatal: false }).decode(bytes);
+    }
+    var out = "";
+    for (var j = 0; j < bytes.length; j++) {
+      out += String.fromCharCode(bytes[j]);
+    }
+    return out;
+  }
+
+  /**
+   * Parse a serialized sessions title into a validated model.
+   *
+   * @param {string} title Raw OSC 0/2 title.
+   * @returns {{active: string, sessions: Array<{n: string, w: number, t: number, c: string}>} | null}
+   *   Validated model, or null for a non-sentinel, malformed, oversize, or unsafe payload.
+   */
+  function parseSessionTitle(title) {
+    if (typeof title !== "string" || !title.length || title.length > MAX_TITLE_BYTES) {
+      return null;
+    }
+    // Only sentinel-prefixed titles are ours; normal shell titles stay untouched.
+    if (title.indexOf(SENTINEL_PREFIX) !== 0) {
+      return null;
+    }
+    var encoded = title.slice(SENTINEL_PREFIX.length);
+    // Strict Base64 shape before touching a decoder.
+    if (encoded.length % 4 !== 0 || !/^[A-Za-z0-9+/]+={0,2}$/.test(encoded)) {
+      return null;
+    }
+    var data;
+    try {
+      data = JSON.parse(_base64DecodeUtf8(encoded));
+    } catch (_err) {
+      return null;
+    }
+    if (!data || typeof data !== "object") {
+      return null;
+    }
+    if (typeof data.a !== "string" || !SESSION_NAME_RE.test(data.a)) {
+      return null;
+    }
+    if (!Array.isArray(data.s)) {
+      return null;
+    }
+    var sessions = [];
+    for (var i = 0; i < data.s.length && sessions.length < MAX_SESSIONS; i++) {
+      var item = data.s[i];
+      if (!item || typeof item !== "object") {
+        continue;
+      }
+      // Re-validate every name: the payload crossed a terminal and is untrusted.
+      if (typeof item.n !== "string" || !SESSION_NAME_RE.test(item.n)) {
+        continue;
+      }
+      var windows =
+        typeof item.w === "number" && item.w >= 0 && item.w < 10000 ? Math.floor(item.w) : 0;
+      var cmd =
+        typeof item.c === "string" ? item.c.replace(CMD_RE, "").slice(0, 24) : "";
+      sessions.push({ n: item.n, w: windows, t: item.t ? 1 : 0, c: cmd });
+    }
+    if (!sessions.length) {
+      return null;
+    }
+    return { active: data.a, sessions: sessions };
+  }
+
+  /**
+   * Stateful OSC 0/2 title parser over raw terminal output bytes.
+   *
+   * Recognizes `ESC ] (0|2) ; <title> (BEL | ESC \\)` across arbitrary chunk
+   * boundaries and invokes `onSessions` only for valid sessions payloads.
+   *
+   * @param {(model: object) => void} onSessions Callback for a parsed payload.
+   * @returns {{ feed: (chunk: Uint8Array) => void, reset: () => void }}
+   */
+  function createOsc2SessionParser(onSessions) {
+    var callback = typeof onSessions === "function" ? onSessions : function () {};
+    var STATE_IDLE = 0;
+    var STATE_ESC = 1;
+    var STATE_OSC = 2;
+    var STATE_OSC_CODE = 3;
+    var STATE_TITLE = 4;
+    var STATE_TITLE_ESC = 5;
+    var state = STATE_IDLE;
+    var chars = [];
+    var total = 0;
+
+    function reset() {
+      state = STATE_IDLE;
+      chars = [];
+      total = 0;
+    }
+
+    function finish() {
+      var title = chars.join("");
+      reset();
+      var parsed = parseSessionTitle(title);
+      if (parsed) {
+        callback(parsed);
+      }
+    }
+
+    function feed(chunk) {
+      if (!chunk || !chunk.length) {
+        return;
+      }
+      for (var i = 0; i < chunk.length; i++) {
+        var b = chunk[i];
+        if (state === STATE_IDLE) {
+          if (b === 0x1b) {
+            state = STATE_ESC;
+          }
+          continue;
+        }
+        if (state === STATE_ESC) {
+          if (b === 0x5d) {
+            state = STATE_OSC;
+          } else if (b !== 0x1b) {
+            state = STATE_IDLE;
+          }
+          continue;
+        }
+        if (state === STATE_OSC) {
+          // Accept both OSC 0 (0x30) and OSC 2 (0x32) window title codes.
+          if (b === 0x30 || b === 0x32) {
+            state = STATE_OSC_CODE;
+          } else if (b === 0x1b) {
+            state = STATE_ESC;
+          } else {
+            state = STATE_IDLE;
+          }
+          continue;
+        }
+        if (state === STATE_OSC_CODE) {
+          if (b === 0x3b) {
+            state = STATE_TITLE;
+            chars = [];
+            total = 0;
+          } else if (b === 0x1b) {
+            state = STATE_ESC;
+          } else {
+            state = STATE_IDLE;
+          }
+          continue;
+        }
+        if (state === STATE_TITLE) {
+          if (b === 0x07) {
+            finish();
+          } else if (b === 0x1b) {
+            state = STATE_TITLE_ESC;
+          } else if (total >= MAX_TITLE_BYTES) {
+            // Memory bound: drop an oversize title immediately.
+            reset();
+          } else {
+            chars.push(String.fromCharCode(b));
+            total += 1;
+          }
+          continue;
+        }
+        if (state === STATE_TITLE_ESC) {
+          if (b === 0x5c) {
+            finish();
+          } else if (b === 0x1b) {
+            reset();
+            state = STATE_ESC;
+          } else {
+            reset();
+          }
+        }
+      }
+    }
+
+    return { feed: feed, reset: reset };
+  }
+
+  /**
+   * Validate a user-typed session name.
+   *
+   * @param {string} name Candidate name.
+   * @returns {boolean} True when it matches the launcher contract.
+   */
+  function validateNewSessionName(name) {
+    return typeof name === "string" && SESSION_NAME_RE.test(name);
+  }
+
+  /**
+   * Build the URL that opens a session through ttyd's url-arg switch.
+   *
+   * @param {string} name Validated session name.
+   * @returns {string} Relative URL such as `/?arg=work`.
+   */
+  function buildSessionUrl(name) {
+    return "/?arg=" + encodeURIComponent(String(name));
+  }
+
+  /** Graphite Desk tokens mirrored verbatim from DESIGN.md. */
+  var TOKENS = {
+    bg: "#0B0E14",
+    surface: "#141A23",
+    raised: "#1B2430",
+    border: "#263141",
+    text: "#E6EBF2",
+    muted: "#8C99AB",
+    accent: "#5EEAD4",
+    accentInk: "#04211D",
+    success: "#34D399",
+    warning: "#FBBF24",
+    danger: "#F87171",
+  };
+
+  /** Static stylesheet: layout, desktop collapse, top-right open trigger, mobile drawer, reduced motion. */
+  var SIDEBAR_CSS = [
+    "#web-shell-sidebar{position:fixed;top:0;left:0;bottom:0;width:260px;box-sizing:border-box;",
+    "display:flex;flex-direction:column;gap:10px;padding:12px;",
+    "padding-bottom:calc(12px + env(safe-area-inset-bottom,0px));overflow-y:auto;",
+    "background:" + TOKENS.surface + ";color:" + TOKENS.text + ";",
+    "border-right:1px solid " + TOKENS.border + ";font:13px/1.4 system-ui,-apple-system,sans-serif;",
+    "z-index:2147483647;transition:transform 160ms ease,visibility 160ms ease}",
+    "body.clws-collapsed #web-shell-sidebar{transform:translateX(-100%);visibility:hidden;pointer-events:none}",
+    "#web-shell-sidebar-open{position:fixed;top:8px;right:12px;z-index:2147483645;",
+    "display:none;align-items:center;justify-content:center;min-width:32px;min-height:32px;",
+    "padding:6px 10px;border-radius:6px;background:" + TOKENS.raised + ";color:" + TOKENS.text + ";",
+    "border:1px solid " + TOKENS.border + ";font:600 12px/1 system-ui,-apple-system,sans-serif;cursor:pointer}",
+    "#web-shell-sidebar-open:hover{border-color:" + TOKENS.accent + "}",
+    "#web-shell-sidebar-open:focus-visible{outline:2px solid " + TOKENS.accent + ";outline-offset:2px}",
+    "body.clws-collapsed #web-shell-sidebar-open,body.clws-drawer #web-shell-sidebar-open{display:inline-flex}",
+    "body.clws-drawer #web-shell-sidebar-open{min-width:44px;min-height:44px}",
+    "#web-shell-sidebar .clws-head{display:flex;align-items:center;justify-content:space-between;gap:8px}",
+    "#web-shell-sidebar .clws-title{font-weight:600;font-size:14px;color:" + TOKENS.text + "}",
+    "#web-shell-sidebar button{background:" + TOKENS.raised + ";color:" + TOKENS.text + ";",
+    "border:1px solid " + TOKENS.border + ";border-radius:6px;padding:8px 10px;min-height:32px;",
+    "font:inherit;cursor:pointer}",
+    "#web-shell-sidebar button:hover{border-color:" + TOKENS.accent + "}",
+    "#web-shell-sidebar button:focus-visible,#web-shell-sidebar a:focus-visible{",
+    "outline:2px solid " + TOKENS.accent + ";outline-offset:2px}",
+    "#web-shell-new-session-submit{background:" + TOKENS.accent + ";color:" + TOKENS.accentInk + ";",
+    "border-color:" + TOKENS.accent + ";font-weight:600}",
+    "#web-shell-sidebar-status{min-height:18px;color:" + TOKENS.muted + ";font-size:12px}",
+    "#web-shell-sidebar-status.clws-error{color:" + TOKENS.danger + ";",
+    "background:rgba(248,113,113,0.1);border:1px solid " + TOKENS.danger + ";border-radius:6px;padding:6px 8px}",
+    "#web-shell-sidebar-list{display:flex;flex-direction:column;gap:6px}",
+    "#web-shell-sidebar-list a{display:flex;flex-direction:column;justify-content:center;gap:2px;",
+    "box-sizing:border-box;min-height:40px;padding:6px 8px;border-radius:6px;text-decoration:none;",
+    "color:" + TOKENS.text + ";background:" + TOKENS.bg + ";",
+    "border-left:2px solid transparent}",
+    "#web-shell-sidebar-list a:hover{background:" + TOKENS.raised + "}",
+    "#web-shell-sidebar-list a[aria-current=page]{background:" + TOKENS.raised + ";border-left:2px solid " + TOKENS.accent + "}",
+    "#web-shell-sidebar-list .clws-meta{color:" + TOKENS.muted + ";font-size:11px}",
+    "#web-shell-sidebar form{display:flex;gap:6px}",
+    "#web-shell-sidebar input{flex:1;min-width:0;background:" + TOKENS.bg + ";color:" + TOKENS.text + ";",
+    "border:1px solid " + TOKENS.border + ";border-radius:6px;padding:8px;font:inherit}",
+    "#web-shell-sidebar input[aria-invalid=true]{border-color:" + TOKENS.danger + "}",
+    "#web-shell-sidebar-backdrop{position:fixed;inset:0;background:rgba(4,7,12,0.72);",
+    "z-index:2147483646;display:none}",
+    "body.clws-drawer #web-shell-sidebar{width:min(85vw,300px);transform:translateX(-100%);visibility:hidden;pointer-events:none}",
+    "body.clws-drawer #web-shell-sidebar.clws-open{transform:translateX(0);visibility:visible;pointer-events:auto}",
+    "body.clws-drawer #web-shell-sidebar-backdrop.clws-open{display:block}",
+    "body.clws-drawer #web-shell-sidebar-list a,body.clws-drawer #web-shell-sidebar button{min-height:44px}",
+    "@media (max-width:520px){#web-shell-sidebar input{font-size:16px}}",
+    "@media (prefers-reduced-motion:reduce){#web-shell-sidebar{transition:none}}",
+  ].join("");
+
+  /**
+   * Safe localStorage read wrapper (handles disabled/private storage without throwing).
+   *
+   * @param {Storage | null} storage
+   * @param {string} key
+   * @returns {string | null}
+   */
+  function safeGetStorage(storage, key) {
+    if (!storage || typeof storage.getItem !== "function") {
+      return null;
+    }
+    try {
+      return storage.getItem(key);
+    } catch (_err) {
+      return null;
+    }
+  }
+
+  /**
+   * Safe localStorage write wrapper.
+   *
+   * @param {Storage | null} storage
+   * @param {string} key
+   * @param {string} value
+   */
+  function safeSetStorage(storage, key, value) {
+    if (!storage || typeof storage.setItem !== "function") {
+      return;
+    }
+    try {
+      storage.setItem(key, value);
+    } catch (_err) {
+      // Storage quota or private mode failures must never break the terminal.
+    }
+  }
+
+  /**
+   * Install the sidebar layer into a browser-like environment.
+   *
+   * Safe to invoke from <head> while document.readyState === "loading" and
+   * document.body === null: wraps WebSocket immediately so frame #1 is never
+   * missed, and defers DOM mounting + layout sizing until document.body exists.
+   *
+   * @param {object} [env] Optional dependency injection for tests (document, window, navigator, localStorage).
+   * @returns {object | null} Controller with render/ingest/toggle helpers, or null when no document exists.
+   */
+  function installSidebarLayer(env) {
+    var scope = env || {};
+    var doc = scope.document || (typeof document !== "undefined" ? document : null);
+    var win = scope.window || (typeof window !== "undefined" ? window : null);
+    if (!doc || !doc.createElement) {
+      return null;
+    }
+    // Idempotency guard in browser runs (skip when explicit test env injects a fresh sandbox).
+    if (!env && win && win.__webShellSidebarInstalled) {
+      return win.__webShellSidebarController || null;
+    }
+    if (!env && win) {
+      win.__webShellSidebarInstalled = true;
+    }
+
+    var nav = scope.navigator || (typeof navigator !== "undefined" ? navigator : null);
+    var storage =
+      scope.localStorage ||
+      (typeof localStorage !== "undefined" ? localStorage : null);
+
+    var lastModel = null;
+    var connected = false;
+    var failed = false;
+    var mounted = false;
+    var isDrawer = false;
+    var desktopCollapsed = safeGetStorage(storage, STORAGE_KEY) === "1";
+
+    var rootEl = null;
+    var listEl = null;
+    var statusEl = null;
+    var inputEl = null;
+    var backdropEl = null;
+
+    function detectDrawerMode() {
+      if (win && typeof win.matchMedia === "function") {
+        try {
+          var mq = win.matchMedia("(max-width: 859px)");
+          return !!(mq && mq.matches);
+        } catch (_err) {
+          return false;
+        }
+      }
+      return false;
+    }
+
+    /**
+     * Synchronize body classes, aria-hidden, and #terminal-container width/margin
+     * with the current drawer/collapsed state, then refit xterm if mounted.
+     *
+     * @param {boolean} [refocus] Focus window.term after layout update.
+     */
+    function applyLayout(refocus) {
+      if (!mounted || !doc.body) {
+        return;
+      }
+      isDrawer = detectDrawerMode();
+      if (doc.body.classList) {
+        if (isDrawer) {
+          doc.body.classList.add("clws-drawer");
+          doc.body.classList.remove("clws-collapsed");
+        } else {
+          doc.body.classList.remove("clws-drawer");
+          if (desktopCollapsed) {
+            doc.body.classList.add("clws-collapsed");
+          } else {
+            doc.body.classList.remove("clws-collapsed");
+          }
+        }
+      }
+      if (rootEl) {
+        var hidden = isDrawer
+          ? !(rootEl.classList && rootEl.classList.contains("clws-open"))
+          : desktopCollapsed;
+        rootEl.setAttribute("aria-hidden", hidden ? "true" : "false");
+      }
+      var container = doc.getElementById("terminal-container");
+      if (container && container.style) {
+        var shiftDesktop = !isDrawer && !desktopCollapsed;
+        container.style.marginLeft = shiftDesktop ? "260px" : "0px";
+        container.style.width = shiftDesktop ? "calc(100% - 260px)" : "100%";
+      }
+      if (win && win.term && typeof win.term.fit === "function") {
+        win.term.fit();
+      }
+      if (refocus && win && win.term && typeof win.term.focus === "function") {
+        win.term.focus();
+      }
+    }
+
+    /**
+     * Reflect the current connection/session state in the UI.
+     *
+     * States: Loading, Error/Disconnected, Empty/Single hint, Success rows.
+     */
+    function render() {
+      if (!mounted || !listEl || !statusEl) {
+        return;
+      }
+      while (listEl.firstChild) {
+        listEl.removeChild(listEl.firstChild);
+      }
+      if (statusEl.classList) {
+        if (failed) {
+          statusEl.classList.add("clws-error");
+        } else {
+          statusEl.classList.remove("clws-error");
+        }
+      }
+      if (failed) {
+        statusEl.textContent = "Disconnected";
+        var reconnect = doc.createElement("button");
+        reconnect.id = "web-shell-sidebar-reconnect";
+        reconnect.type = "button";
+        reconnect.textContent = "Reconnect";
+        reconnect.addEventListener("click", function () {
+          if (win && win.location && typeof win.location.reload === "function") {
+            win.location.reload();
+          }
+        });
+        listEl.appendChild(reconnect);
+        return;
+      }
+      if (!connected || !lastModel) {
+        statusEl.textContent = "Connecting to tmux...";
+        return;
+      }
+      var sessions = lastModel.sessions;
+      if (sessions.length <= 1) {
+        statusEl.textContent = sessions.length ? "Only one session" : "No sessions yet";
+      } else {
+        statusEl.textContent = sessions.length + " sessions";
+      }
+      for (var i = 0; i < sessions.length; i++) {
+        var item = sessions[i];
+        var row = doc.createElement("a");
+        row.href = buildSessionUrl(item.n);
+        row.setAttribute("data-session", item.n);
+        if (item.n === lastModel.active) {
+          row.setAttribute("aria-current", "page");
+        }
+        var name = doc.createElement("span");
+        name.className = "clws-name";
+        // textContent only: a hostile name can never become markup.
+        name.textContent = item.n;
+        var meta = doc.createElement("span");
+        meta.className = "clws-meta";
+        meta.textContent =
+          item.w + (item.w === 1 ? " window" : " windows") + (item.c ? " | " + item.c : "");
+        row.appendChild(name);
+        row.appendChild(meta);
+        listEl.appendChild(row);
+      }
+    }
+
+    /**
+     * Apply a validated sessions payload and keep the document title clean.
+     *
+     * @param {{active: string, sessions: Array<object>}} model Parsed payload.
+     */
+    function applySessions(model) {
+      lastModel = model;
+      connected = true;
+      failed = false;
+      doc.title = model.active + " \u2014 Web Shell";
+      render();
+    }
+
+    /**
+     * Feed raw terminal bytes through the OSC 0/2 parser.
+     *
+     * @param {Uint8Array} chunk Raw output bytes.
+     */
+    function ingest(chunk) {
+      oscParser.feed(chunk);
+    }
+
+    var oscParser = createOsc2SessionParser(applySessions);
+
+    /**
+     * Open the mobile drawer.
+     */
+    function openDrawer() {
+      if (!mounted || !rootEl || !backdropEl) {
+        return;
+      }
+      rootEl.classList.add("clws-open");
+      backdropEl.classList.add("clws-open");
+      rootEl.setAttribute("aria-hidden", "false");
+    }
+
+    /**
+     * Close the mobile drawer.
+     */
+    function closeDrawer() {
+      if (!mounted || !rootEl || !backdropEl) {
+        return;
+      }
+      rootEl.classList.remove("clws-open");
+      backdropEl.classList.remove("clws-open");
+      if (isDrawer) {
+        rootEl.setAttribute("aria-hidden", "true");
+      }
+    }
+
+    /**
+     * Collapse or expand the desktop rail and refit the terminal.
+     *
+     * @param {boolean} [force] Desired state; toggles when omitted.
+     */
+    function toggleCollapse(force) {
+      desktopCollapsed = typeof force === "boolean" ? force : !desktopCollapsed;
+      safeSetStorage(storage, STORAGE_KEY, desktopCollapsed ? "1" : "0");
+      applyLayout(true);
+    }
+
+    // Wrap window.WebSocket IMMEDIATELY (even during <head>) so frame #1 is captured,
+    // preserving exact constructor arity and static readyState constants for ttyd + mobile.js.
+    if (win && typeof win.WebSocket === "function") {
+      var NativeSidebarWS = win.WebSocket;
+      var SidebarWSProxy = function () {
+        var args = Array.prototype.slice.call(arguments);
+        var ws =
+          args.length === 0
+            ? new NativeSidebarWS()
+            : args.length === 1
+              ? new NativeSidebarWS(args[0])
+              : new NativeSidebarWS(args[0], args[1]);
+        var blobChain = Promise.resolve();
+        ws.addEventListener("open", function () {
+          failed = false;
+          render();
+        });
+        ws.addEventListener("close", function () {
+          connected = false;
+          failed = true;
+          render();
+        });
+        ws.addEventListener("error", function () {
+          failed = true;
+          render();
+        });
+        ws.addEventListener("message", function (event) {
+          var data = event && event.data;
+          if (data instanceof Uint8Array) {
+            if (data.length > 1 && data[0] === 0x30) {
+              ingest(data.subarray(1));
+            }
+          } else if (data instanceof ArrayBuffer) {
+            var view = new Uint8Array(data);
+            if (view.length > 1 && view[0] === 0x30) {
+              ingest(view.subarray(1));
+            }
+          } else if (typeof Blob !== "undefined" && data instanceof Blob && typeof data.arrayBuffer === "function") {
+            blobChain = blobChain
+              .then(function () {
+                return data.arrayBuffer();
+              })
+              .then(function (ab) {
+                var v = new Uint8Array(ab);
+                if (v.length > 1 && v[0] === 0x30) {
+                  ingest(v.subarray(1));
+                }
+              })
+              .catch(function () {});
+          }
+        });
+        return ws;
+      };
+      SidebarWSProxy.prototype = NativeSidebarWS.prototype;
+      SidebarWSProxy.CONNECTING = NativeSidebarWS.CONNECTING;
+      SidebarWSProxy.OPEN = NativeSidebarWS.OPEN;
+      SidebarWSProxy.CLOSING = NativeSidebarWS.CLOSING;
+      SidebarWSProxy.CLOSED = NativeSidebarWS.CLOSED;
+      win.WebSocket = SidebarWSProxy;
+    }
+
+    /**
+     * Build and mount the sidebar DOM strictly inside document.body once available.
+     */
+    function mountDom() {
+      if (mounted || !doc.body) {
+        return;
+      }
+      mounted = true;
+
+      if (!doc.getElementById("web-shell-sidebar-style")) {
+        var style = doc.createElement("style");
+        style.id = "web-shell-sidebar-style";
+        style.textContent = SIDEBAR_CSS;
+        (doc.head || doc.body).appendChild(style);
+      }
+
+      rootEl = doc.createElement("aside");
+      rootEl.id = "web-shell-sidebar";
+      rootEl.setAttribute("aria-label", "tmux sessions");
+
+      var head = doc.createElement("div");
+      head.className = "clws-head";
+      var title = doc.createElement("span");
+      title.className = "clws-title";
+      title.textContent = "Sessions";
+      var collapseBtn = doc.createElement("button");
+      collapseBtn.id = "web-shell-sidebar-collapse";
+      collapseBtn.type = "button";
+      collapseBtn.textContent = "Collapse";
+      head.appendChild(title);
+      head.appendChild(collapseBtn);
+
+      var openBtn = doc.createElement("button");
+      openBtn.id = "web-shell-sidebar-open";
+      openBtn.type = "button";
+      openBtn.textContent = "Sessions";
+      openBtn.setAttribute("aria-controls", "web-shell-sidebar");
+
+      statusEl = doc.createElement("div");
+      statusEl.id = "web-shell-sidebar-status";
+      statusEl.setAttribute("role", "status");
+      statusEl.setAttribute("aria-live", "polite");
+
+      listEl = doc.createElement("nav");
+      listEl.id = "web-shell-sidebar-list";
+      listEl.setAttribute("aria-label", "session list");
+
+      var form = doc.createElement("form");
+      form.id = "web-shell-new-session-form";
+      inputEl = doc.createElement("input");
+      inputEl.id = "web-shell-new-session";
+      inputEl.setAttribute("placeholder", "new session");
+      inputEl.setAttribute("aria-label", "new session name");
+      var submit = doc.createElement("button");
+      submit.id = "web-shell-new-session-submit";
+      submit.type = "submit";
+      submit.textContent = "+ New session";
+      form.appendChild(inputEl);
+      form.appendChild(submit);
+
+      var pasteBtn = doc.createElement("button");
+      pasteBtn.id = "web-shell-sidebar-paste";
+      pasteBtn.type = "button";
+      pasteBtn.textContent = "Paste";
+
+      backdropEl = doc.createElement("div");
+      backdropEl.id = "web-shell-sidebar-backdrop";
+
+      rootEl.appendChild(head);
+      rootEl.appendChild(statusEl);
+      rootEl.appendChild(listEl);
+      rootEl.appendChild(form);
+      rootEl.appendChild(pasteBtn);
+      doc.body.appendChild(openBtn);
+      doc.body.appendChild(rootEl);
+      doc.body.appendChild(backdropEl);
+
+      collapseBtn.addEventListener("click", function () {
+        if (isDrawer) {
+          closeDrawer();
+        } else {
+          toggleCollapse();
+        }
+      });
+      openBtn.addEventListener("click", function () {
+        if (isDrawer) {
+          openDrawer();
+        } else {
+          toggleCollapse(false);
+        }
+      });
+      backdropEl.addEventListener("click", closeDrawer);
+      doc.addEventListener("keydown", function (ev) {
+        if (ev && ev.key === "Escape") {
+          closeDrawer();
+        }
+      });
+      if (win && typeof win.addEventListener === "function") {
+        win.addEventListener("resize", function () {
+          applyLayout(false);
+        });
+      }
+
+      form.addEventListener("submit", function (ev) {
+        if (ev && ev.preventDefault) {
+          ev.preventDefault();
+        }
+        var name = inputEl.value;
+        if (!validateNewSessionName(name)) {
+          inputEl.setAttribute("aria-invalid", "true");
+          statusEl.textContent = "Invalid session name (letters, digits, _ or -, max 48)";
+          return;
+        }
+        inputEl.setAttribute("aria-invalid", "false");
+        if (win && win.location && typeof win.location.assign === "function") {
+          win.location.assign(buildSessionUrl(name));
+        }
+      });
+
+      pasteBtn.addEventListener("click", function () {
+        if (nav && nav.clipboard && typeof nav.clipboard.readText === "function") {
+          nav.clipboard.readText().then(
+            function (text) {
+              if (text && win && win.term && typeof win.term.paste === "function") {
+                win.term.paste(text);
+                if (typeof win.term.focus === "function") {
+                  win.term.focus();
+                }
+              }
+            },
+            function () {
+              statusEl.textContent = "Clipboard access denied";
+            }
+          );
+        }
+      });
+
+      applyLayout(false);
+      render();
+    }
+
+    // Mount immediately when body already exists (DOM ready / tests), else on DOMContentLoaded.
+    if (doc.body && doc.readyState !== "loading") {
+      mountDom();
+    } else if (typeof doc.addEventListener === "function") {
+      doc.addEventListener("DOMContentLoaded", mountDom);
+    }
+
+    // Poll briefly for window.term so we attach OSC 0/2 handlers and re-apply
+    // #terminal-container offset + term.fit() as soon as ttyd mounts xterm.
+    var oscAttached = false;
+    var layoutAppliedForTerm = false;
+    var oscPolls = 0;
+    function attachOscHandler() {
+      if (win && win.term) {
+        if (!layoutAppliedForTerm) {
+          layoutAppliedForTerm = true;
+          mountDom();
+          applyLayout(false);
+        }
+        if (
+          !oscAttached &&
+          win.term.parser &&
+          typeof win.term.parser.registerOscHandler === "function"
+        ) {
+          oscAttached = true;
+          var oscHandler = function (title) {
+            var parsed = parseSessionTitle(title);
+            if (!parsed) {
+              return false;
+            }
+            applySessions(parsed);
+            return true;
+          };
+          win.term.parser.registerOscHandler(2, oscHandler);
+          win.term.parser.registerOscHandler(0, oscHandler);
+        }
+        if (oscAttached) {
+          return;
+        }
+      }
+      if (oscPolls++ < 50 && typeof setTimeout === "function") {
+        setTimeout(attachOscHandler, 100);
+      }
+    }
+    attachOscHandler();
+
+    var controller = {
+      get root() {
+        return rootEl;
+      },
+      get list() {
+        return listEl;
+      },
+      get status() {
+        return statusEl;
+      },
+      get input() {
+        return inputEl;
+      },
+      get isDrawer() {
+        return isDrawer;
+      },
+      applySessions: applySessions,
+      ingest: ingest,
+      render: render,
+      applyLayout: applyLayout,
+      toggleCollapse: toggleCollapse,
+      openDrawer: openDrawer,
+      closeDrawer: closeDrawer,
+      setConnected: function (value) {
+        connected = !!value;
+        render();
+      },
+      setFailed: function (value) {
+        failed = !!value;
+        render();
+      },
+      attachOscHandler: attachOscHandler,
+    };
+    if (!env && win) {
+      win.__webShellSidebarController = controller;
+    }
+    return controller;
+  }
+
+  if (typeof module !== "undefined" && module.exports) {
+    module.exports = {
+      SENTINEL_PREFIX: SENTINEL_PREFIX,
+      MAX_TITLE_BYTES: MAX_TITLE_BYTES,
+      SESSION_NAME_RE: SESSION_NAME_RE,
+      parseSessionTitle: parseSessionTitle,
+      createOsc2SessionParser: createOsc2SessionParser,
+      validateNewSessionName: validateNewSessionName,
+      buildSessionUrl: buildSessionUrl,
+      installSidebarLayer: installSidebarLayer,
+    };
+  } else {
+    installSidebarLayer();
+  }
+})(typeof globalThis !== "undefined" ? globalThis : this);
diff --git a/scripts/web-shell-tmux-restore.sh b/scripts/web-shell-tmux-restore.sh
new file mode 100644
index 0000000..5472fee
--- /dev/null
+++ b/scripts/web-shell-tmux-restore.sh
@@ -0,0 +1,113 @@
+#!/usr/bin/env bash
+# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+# Bounded tmux-resurrect boot restore wrapper for the Cognitive Lead web shell.
+# Runs restore.sh outside nested `tmux run-shell` in its own process group with a
+# hard timeout and guaranteed EXIT process-group cleanup so `tmux_spinner.sh` and
+# `tmux switch-client` can never deadlock and leave `/ Restoring...` stuck forever.
+set -euo pipefail
+
+# Validate restore timeout (1..120 seconds, default 20).
+RESTORE_TIMEOUT="${WEB_SHELL_RESTORE_TIMEOUT:-20}"
+if [[ ! "$RESTORE_TIMEOUT" =~ ^[1-9][0-9]*$ ]] || ((${#RESTORE_TIMEOUT} > 3)) || ((10#$RESTORE_TIMEOUT < 1 || 10#$RESTORE_TIMEOUT > 120)); then
+	echo "error: WEB_SHELL_RESTORE_TIMEOUT must be an integer between 1 and 120 (got '${RESTORE_TIMEOUT}')" >&2
+	exit 2
+fi
+
+command -v tmux >/dev/null || exit 0
+command -v python3 >/dev/null || exit 0
+
+# Idempotent once-per-server guard so sourcing tmux.conf again never re-triggers boot restore.
+ALREADY_RESTORED="$(tmux show-option -gqv @web_shell_restored || true)"
+if [[ "$ALREADY_RESTORED" == "1" ]]; then
+	exit 0
+fi
+tmux set-option -g @web_shell_restored 1
+
+RESTORE_SCRIPT="${WEB_SHELL_RESURRECT_RESTORE_SCRIPT:-${HOME}/.config/tmux/plugins/tmux-resurrect/scripts/restore.sh}"
+if [[ ! -r "$RESTORE_SCRIPT" ]]; then
+	exit 0
+fi
+
+# Skip silently when no snapshot has been saved yet.
+RESURRECT_DIR="$(tmux show-option -gqv @resurrect-dir || true)"
+if [[ -z "$RESURRECT_DIR" ]]; then
+	RESURRECT_DIR="${HOME}/.local/share/tmux/resurrect"
+elif [[ "$RESURRECT_DIR" == "~/"* ]]; then
+	RESURRECT_DIR="${HOME}/${RESURRECT_DIR#~/}"
+elif [[ "$RESURRECT_DIR" == "~" ]]; then
+	RESURRECT_DIR="${HOME}"
+fi
+if [[ ! -e "${RESURRECT_DIR}/last" ]]; then
+	exit 0
+fi
+
+# Detach from any interactive pane context while preserving $TMUX (target server socket).
+unset TMUX_PANE
+
+# Supervise restore.sh in a dedicated POSIX process group so every child (including
+# tmux_spinner.sh and any hung switch-client) is terminated deterministically on exit or timeout.
+python3 - "$RESTORE_SCRIPT" "$RESTORE_TIMEOUT" <<'PY'
+import os
+import signal
+import subprocess
+import sys
+import time
+
+
+def _kill_group(pgid: int) -> None:
+    """Terminate and reap the entire restore process group so no orphan spinner survives."""
+    try:
+        os.killpg(pgid, signal.SIGTERM)
+    except ProcessLookupError:
+        return
+    deadline = time.monotonic() + 2.0
+    while time.monotonic() < deadline:
+        try:
+            os.killpg(pgid, 0)
+        except ProcessLookupError:
+            return
+        time.sleep(0.05)
+    try:
+        os.killpg(pgid, signal.SIGKILL)
+    except ProcessLookupError:
+        pass
+
+
+def main() -> int:
+    restore_script = sys.argv[1]
+    timeout_secs = float(sys.argv[2])
+    timed_out = False
+
+    proc = subprocess.Popen(
+        ["bash", restore_script],
+        stdin=subprocess.DEVNULL,
+        stdout=subprocess.DEVNULL,
+        stderr=subprocess.DEVNULL,
+        start_new_session=True,
+    )
+    try:
+        proc.wait(timeout=timeout_secs)
+    except subprocess.TimeoutExpired:
+        timed_out = True
+    finally:
+        _kill_group(proc.pid)
+        try:
+            proc.wait(timeout=2.0)
+        except subprocess.TimeoutExpired:
+            pass
+        # Always clear any lingering yellow spinner message from the tmux status line.
+        msg = "Tmux restore timed out (spinner cleared)" if timed_out else "Tmux restore complete"
+        subprocess.run(
+            ["tmux", "display-message", "-d", "1500", msg],
+            stdin=subprocess.DEVNULL,
+            stdout=subprocess.DEVNULL,
+            stderr=subprocess.DEVNULL,
+            timeout=5,
+            check=False,
+        )
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
+PY
diff --git a/scripts/web-shell.sh b/scripts/web-shell.sh
index 78dfd4a..2189162 100755
--- a/scripts/web-shell.sh
+++ b/scripts/web-shell.sh
@@ -1,8 +1,10 @@
 #!/usr/bin/env bash
 # Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
 # Web shell: serve a shared tmux session in the browser via ttyd with OSC 52
-# clipboard support for fullscreen TUIs (OpenCode, Claude Code, Neovim), plus a
-# coarse-pointer mobile layer (auto font, touch keys, wake lock) for phones.
+# clipboard support for fullscreen TUIs (OpenCode, Claude Code, Neovim), a
+# coarse-pointer mobile layer (auto font, touch keys, wake lock), PWA standalone
+# metadata for phones, hardened client defaults, binary-gated Zmodem/trzsz/Sixel,
+# race-free tmux attach with mouse mode, and opt-in size-rotated session logging.
 #
 # Usage:
 #   WEB_SHELL_CREDENTIAL='user:strong-password' bash scripts/web-shell.sh
@@ -11,8 +13,9 @@
 #   Installed as ~/.config/systemd/user/web-shell.service with credentials in
 #   ~/.config/web-shell/env (mode 0600, never committed). See docs/web-shell.md.
 #
-# Internal child mode (invoked by ttyd per WebSocket client):
+# Internal subcommands (invoked by ttyd / tmux):
 #   bash scripts/web-shell.sh --tmux-attach <session>
+#   bash scripts/web-shell.sh --log-sink <log_dir> <session> <max_bytes> <keep>
 set -euo pipefail

 # Ensure userland binary installs (~/.local/bin/ttyd) are reachable from non-login shells and systemd.
@@ -23,52 +26,355 @@ fi
 SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
 SCRIPT_PATH="${SCRIPT_DIR}/$(basename "${BASH_SOURCE[0]}")"

-# Validate a tmux session identifier so delimiters ('.' or ':') and leading '-' flags are rejected.
+# Validate a tmux session identifier (max 48 chars) so delimiters ('.' or ':') and leading '-' flags are rejected.
 validate_session_name() {
 	local name="$1"
-	if [[ ! "$name" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]]; then
-		echo "error: WEB_SHELL_SESSION must match ^[A-Za-z0-9][A-Za-z0-9_-]*$ (got '${name}')" >&2
+	if [[ ! "$name" =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$ ]]; then
+		echo "error: WEB_SHELL_SESSION must match ^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$ (got '${name}')" >&2
 		exit 2
 	fi
 }

+# Validate a canonical positive integer within [min_val, max_val], rejecting leading zeros and overflow.
+validate_int_range() {
+	local var_name="$1"
+	local val="$2"
+	local min_val="$3"
+	local max_val="$4"
+	if [[ ! "$val" =~ ^[1-9][0-9]*$ ]] || ((${#val} > 10)) || ((10#$val < min_val || 10#$val > max_val)); then
+		echo "error: ${var_name} must be an integer between ${min_val} and ${max_val} (got '${val}')" >&2
+		exit 2
+	fi
+}
+
+# Validate a strict 0|1 boolean switch.
+validate_bool_flag() {
+	local var_name="$1"
+	local val="$2"
+	if [[ "$val" != "0" && "$val" != "1" ]]; then
+		echo "error: ${var_name} must be '0' or '1' (got '${val}')" >&2
+		exit 2
+	fi
+}
+
+# Validate ttyd xterm renderer allowlist to prevent silently ignored typos.
+validate_renderer() {
+	local val="$1"
+	case "$val" in
+	webgl | canvas | dom) ;;
+	*)
+		echo "error: WEB_SHELL_RENDERER must be one of webgl, canvas, dom (got '${val}')" >&2
+		exit 2
+		;;
+	esac
+}
+
+# Validate opt-in session log directory: absolute safe path, no '..', never '/', never overlapping ~/.config/web-shell.
+validate_log_dir() {
+	local raw_dir="$1"
+	if [[ ! "$raw_dir" =~ ^/[A-Za-z0-9._/@+-]+$ ]]; then
+		echo "error: WEB_SHELL_LOG_DIR must be an absolute path matching ^/[A-Za-z0-9._/@+-]+$ (got '${raw_dir}')" >&2
+		exit 2
+	fi
+	if [[ "/${raw_dir}/" == *"/../"* ]]; then
+		echo "error: WEB_SHELL_LOG_DIR must not contain '..' path segments (got '${raw_dir}')" >&2
+		exit 2
+	fi
+	command -v python3 >/dev/null || {
+		echo "error: python3 not found (required to validate WEB_SHELL_LOG_DIR)" >&2
+		exit 2
+	}
+	local resolved
+	resolved="$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$raw_dir")"
+	if [[ "$resolved" == "/" ]]; then
+		echo "error: WEB_SHELL_LOG_DIR must not be '/'" >&2
+		exit 2
+	fi
+	if [[ -e "$resolved" && ! -d "$resolved" ]]; then
+		echo "error: WEB_SHELL_LOG_DIR must be a directory, not an existing file (got '${raw_dir}')" >&2
+		exit 2
+	fi
+	if [[ -n "${HOME:-}" ]]; then
+		local secret_dir
+		secret_dir="$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "${HOME}/.config/web-shell")"
+		if [[ "$resolved" == "$secret_dir" || "$resolved" == "${secret_dir}/"* || "$secret_dir" == "${resolved}/"* ]]; then
+			echo "error: WEB_SHELL_LOG_DIR must not overlap credential directory '${secret_dir}'" >&2
+			exit 2
+		fi
+	fi
+}
+
+# Internal rotating log sink invoked by `tmux pipe-pane` when WEB_SHELL_LOG_DIR is enabled.
+# Enforces 0700 directory permissions, 0600 UTC-timestamped log files, strict byte rotation, and file-count pruning.
+#
+# NOTE: the Python program is captured into PY_SRC and passed via `-c` on purpose.
+# `python3 - <<'PY'` would consume stdin for the program text, leaving the sink with
+# an exhausted stdin instead of the pane output stream it is meant to record.
+if [[ "${1:-}" == "--log-sink" ]]; then
+	LOG_DIR="${2:-}"
+	SESSION="${3:-}"
+	LOG_MAX_BYTES="${4:-10485760}"
+	LOG_KEEP="${5:-5}"
+	validate_log_dir "$LOG_DIR"
+	validate_session_name "$SESSION"
+	validate_int_range "WEB_SHELL_LOG_MAX_BYTES" "$LOG_MAX_BYTES" 1024 1073741824
+	validate_int_range "WEB_SHELL_LOG_KEEP" "$LOG_KEEP" 1 100
+	command -v python3 >/dev/null || {
+		echo "error: python3 not found (required for --log-sink rotation)" >&2
+		exit 2
+	}
+	PY_SRC="$(
+		cat <<'PY'
+import datetime
+import os
+import pathlib
+import re
+import sys
+
+
+def _utc_now() -> datetime.datetime:
+    """Return current UTC datetime via a single clock helper (UTC at rest)."""
+    return datetime.datetime.now(datetime.timezone.utc)
+
+
+def _prune_old_logs(log_dir: pathlib.Path, session: str, keep: int) -> None:
+    """Retain at most `keep` newest log files belonging strictly to `session`."""
+    pattern = re.compile(rf"^{re.escape(session)}-(\d{{8}}T\d{{6}}Z)-(\d+)\.log$")
+    matched: list[tuple[str, int, pathlib.Path]] = []
+    for entry in log_dir.iterdir():
+        if not entry.is_file():
+            continue
+        m = pattern.match(entry.name)
+        if m:
+            matched.append((m.group(1), int(m.group(2)), entry))
+    matched.sort(key=lambda item: (item[0], item[1]))
+    excess = len(matched) - keep
+    for _stamp, _seq, old_file in matched[: max(0, excess)]:
+        try:
+            old_file.unlink()
+        except FileNotFoundError:
+            pass
+
+
+def _open_next_log(log_dir: pathlib.Path, session: str, seq: int) -> tuple[pathlib.Path, int, int]:
+    """Create a 0600 UTC-timestamped log file atomically without overwriting existing files."""
+    stamp = _utc_now().strftime("%Y%m%dT%H%M%SZ")
+    while True:
+        candidate = log_dir / f"{session}-{stamp}-{seq:04d}.log"
+        try:
+            fd = os.open(
+                str(candidate),
+                os.O_WRONLY | os.O_CREAT | os.O_EXCL,
+                0o600,
+            )
+            os.fchmod(fd, 0o600)
+            return candidate, fd, seq
+        except FileExistsError:
+            seq += 1
+
+
+def main() -> int:
+    log_dir = pathlib.Path(sys.argv[1])
+    session = sys.argv[2]
+    max_bytes = int(sys.argv[3])
+    keep = int(sys.argv[4])
+
+    os.umask(0o077)
+    log_dir.mkdir(parents=True, exist_ok=True)
+    os.chmod(log_dir, 0o700)
+
+    seq = 0
+    _path, fd, seq = _open_next_log(log_dir, session, seq)
+    written = 0
+    _prune_old_logs(log_dir, session, keep)
+
+    stdin_fd = sys.stdin.fileno()
+    try:
+        while True:
+            chunk = os.read(stdin_fd, 4096)
+            if not chunk:
+                break
+            offset = 0
+            while offset < len(chunk):
+                remaining = max_bytes - written
+                if remaining <= 0:
+                    os.close(fd)
+                    seq += 1
+                    _path, fd, seq = _open_next_log(log_dir, session, seq)
+                    written = 0
+                    _prune_old_logs(log_dir, session, keep)
+                    remaining = max_bytes
+                piece = chunk[offset : offset + remaining]
+                view = memoryview(piece)
+                sent = 0
+                while sent < len(view):
+                    sent += os.write(fd, view[sent:])
+                written += len(piece)
+                offset += len(piece)
+    finally:
+        try:
+            os.close(fd)
+        except OSError:
+            pass
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
+PY
+	)"
+	exec python3 -c "$PY_SRC" "$LOG_DIR" "$SESSION" "$LOG_MAX_BYTES" "$LOG_KEEP"
+fi
+
+# Internal serializer consumed by tmux `set-titles-string`: prints one OSC 2 title
+# carrying the validated session list for the browser sidebar. Only names, window
+# counts, attached flags, and sanitized active-pane commands are encoded.
+if [[ "${1:-}" == "--tmux-sessions-title" ]]; then
+	ACTIVE="${2:-web}"
+	validate_session_name "$ACTIVE"
+	command -v tmux >/dev/null || exit 0
+	command -v python3 >/dev/null || exit 0
+	export CLWS_ACTIVE="$ACTIVE"
+	export CLWS_SESSIONS="$(tmux list-sessions -F '#{session_name}	#{session_windows}	#{session_attached}' 2>&1 || true)"
+	export CLWS_PANES="$(tmux list-panes -a -F '#{session_name}	#{window_active}	#{pane_active}	#{pane_current_command}' 2>&1 || true)"
+	exec python3 - <<'PY'
+import base64
+import json
+import os
+import re
+
+NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$")
+CMD_CLEAN = re.compile(r"[^A-Za-z0-9._+-]")
+
+active = os.environ["CLWS_ACTIVE"]
+items = []
+for line in os.environ.get("CLWS_SESSIONS", "").splitlines():
+    parts = line.split("\t")
+    if len(parts) < 3:
+        continue
+    name, windows, attached = parts[0], parts[1], parts[2]
+    if not NAME_RE.match(name):
+        continue
+    try:
+        win_count = max(0, min(int(windows), 9999))
+    except ValueError:
+        win_count = 0
+    items.append(
+        {"n": name, "w": win_count, "t": 0 if attached in ("0", "") else 1, "c": ""}
+    )
+
+# Active pane command per session (first active window/pane wins).
+commands = {}
+for line in os.environ.get("CLWS_PANES", "").splitlines():
+    parts = line.split("\t")
+    if len(parts) < 4:
+        continue
+    name, win_active, pane_active, cmd = parts[0], parts[1], parts[2], parts[3]
+    if win_active == "1" and pane_active == "1" and name not in commands:
+        commands[name] = CMD_CLEAN.sub("", cmd)[:24]
+
+for item in items:
+    item["c"] = commands.get(item["n"], "")
+items.sort(key=lambda item: item["n"])
+items = items[:32]
+payload = {"a": active, "s": items}
+encoded = base64.b64encode(
+    json.dumps(payload, separators=(",", ":")).encode("utf-8")
+).decode("ascii")
+print("__CLWS_SESSIONS_V1__:" + encoded)
+PY
+fi
+
 # Child entry point executed by ttyd on each WebSocket connection.
-# Configures OSC 52 passthrough and clipboard options even when attaching to an already-running tmux server.
+# Arguments: --tmux-attach [default_session] [url-arg target session].
+# Step 1 creates the target session detached if absent, tolerating a simultaneous-create
+# race only when exact session `=${SESSION}` exists (so `web` never matches `web-mobile`).
+# Step 2 configures TUI ergonomics (extended keys, history, mouse, titles, hooks) and opens
+# the opt-in pipe-pane sink atomically inside tmux's single-threaded event loop
+# (`if-shell -F`), so concurrent connects never spawn two sinks.
+# Step 3 attaches with `new-session -A`, which never detaches sibling clients.
 if [[ "${1:-}" == "--tmux-attach" ]]; then
-	SESSION="${2:-web}"
+	if (($# > 3)); then
+		echo "error: --tmux-attach accepts at most <default_session> <target_session> (got $# arguments)" >&2
+		exit 2
+	fi
+	DEFAULT_SESSION="${2:-web}"
+	SESSION="${3:-$DEFAULT_SESSION}"
+	validate_session_name "$DEFAULT_SESSION"
 	validate_session_name "$SESSION"
 	command -v tmux >/dev/null || {
 		echo "error: tmux not found" >&2
 		exit 2
 	}

-	# Create detached session only if exact session name does not already exist.
-	EXISTING_SESSIONS="$(tmux list-sessions -F '#{session_name}' || true)"
-	if ! grep -Fxq "$SESSION" <<<"$EXISTING_SESSIONS"; then
-		tmux new-session -d -s "$SESSION"
+	LOG_DIR="${WEB_SHELL_LOG_DIR:-}"
+	LOG_MAX_BYTES="${WEB_SHELL_LOG_MAX_BYTES:-10485760}"
+	LOG_KEEP="${WEB_SHELL_LOG_KEEP:-5}"
+	if [[ -n "$LOG_DIR" ]]; then
+		validate_log_dir "$LOG_DIR"
+		validate_int_range "WEB_SHELL_LOG_MAX_BYTES" "$LOG_MAX_BYTES" 1024 1073741824
+		validate_int_range "WEB_SHELL_LOG_KEEP" "$LOG_KEEP" 1 100
 	fi

-	# Enable OSC 52 DCS passthrough (Claude Code / Neovim) and tmux clipboard sync (OpenCode / copy-mode).
+	if ! CREATE_ERR="$(tmux new-session -d -s "$SESSION" 2>&1)"; then
+		# A simultaneous client may have created exact session `=${SESSION}` first;
+		# exact matching keeps `web` from being satisfied by `web-mobile`.
+		if ! tmux has-session -t "=${SESSION}"; then
+			echo "error: cannot create tmux session '${SESSION}': ${CREATE_ERR}" >&2
+			exit 1
+		fi
+	fi
 	tmux set-option -g allow-passthrough on
-	tmux set-option -t "$SESSION" allow-passthrough on
+	tmux set-option -t "=${SESSION}:" allow-passthrough on
 	tmux set-option -g set-clipboard on
 	tmux set-option -g focus-events on
-
-	# Append xterm*:clipboard to server terminal-features once (idempotent across reconnects).
-	CURRENT_FEATURES="$(tmux show-options -s terminal-features || true)"
-	if ! grep -Fq "xterm*:clipboard" <<<"$CURRENT_FEATURES"; then
-		tmux set-option -as terminal-features ',xterm*:clipboard'
+	tmux set-option -g history-limit 50000
+	tmux set-option -s extended-keys on
+	tmux set-option -s extended-keys-format csi-u
+	tmux set-option -t "=${SESSION}:" mouse on
+	# Idempotent terminal-features normalization: dedupe in place and ensure the
+	# clipboard and extkeys entries exist once each (substring guards match tmux's
+	# default composite entries), so concurrent attaches cannot append duplicates.
+	FEATURES="$(tmux show-options -s -v terminal-features || true)"
+	if [[ "$FEATURES" != *"xterm*:clipboard"* ]]; then
+		FEATURES="${FEATURES:+${FEATURES},}xterm*:clipboard"
 	fi
-
-	exec tmux attach-session -t "$SESSION"
+	if [[ "$FEATURES" != *"xterm*:extkeys"* ]]; then
+		FEATURES="${FEATURES:+${FEATURES},}xterm*:extkeys"
+	fi
+	FEATURES="$(tr ',' '\n' <<<"$FEATURES" | awk 'NF && !seen[$0]++' | paste -sd, -)"
+	tmux set-option -s terminal-features "$FEATURES"
+	tmux set-option -g set-titles on
+	tmux set-option -g status-interval 5
+	ESCAPED_SCRIPT="${SCRIPT_PATH//\'/\'\\\'\'}"
+	tmux set-option -g set-titles-string "#(bash '${ESCAPED_SCRIPT}' --tmux-sessions-title '#{session_name}')"
+	for hook in client-attached client-session-changed session-created session-closed session-renamed window-linked window-unlinked; do
+		tmux set-hook -g "$hook" "refresh-client -S"
+	done
+	if [[ -n "$LOG_DIR" ]]; then
+		# Evaluate `#{pane_pipe} == 0` synchronously inside tmux's event loop
+		# (`if-shell -F`) so simultaneous connects cannot both open a sink.
+		SINK_CMD="bash '${ESCAPED_SCRIPT}' --log-sink '${LOG_DIR}' '${SESSION}' '${LOG_MAX_BYTES}' '${LOG_KEEP}'"
+		tmux if-shell -F -t "=${SESSION}:" '#{==:#{pane_pipe},0}' "pipe-pane -t \"=${SESSION}:\" \"${SINK_CMD}\""
+	fi
+	exec tmux new-session -A -s "$SESSION"
 fi

 PORT="${WEB_SHELL_PORT:-7681}"
 CREDENTIAL="${WEB_SHELL_CREDENTIAL:-}"
 SESSION="${WEB_SHELL_SESSION:-web}"
 FONT_SIZE="${WEB_SHELL_FONT_SIZE:-16}"
+MAX_CLIENTS="${WEB_SHELL_MAX_CLIENTS:-4}"
+CHECK_ORIGIN="${WEB_SHELL_CHECK_ORIGIN:-1}"
+SCROLLBACK="${WEB_SHELL_SCROLLBACK:-10000}"
+RENDERER="${WEB_SHELL_RENDERER:-webgl}"
+SIDEBAR="${WEB_SHELL_SIDEBAR:-1}"
+LOG_DIR="${WEB_SHELL_LOG_DIR:-}"
+LOG_MAX_BYTES="${WEB_SHELL_LOG_MAX_BYTES:-10485760}"
+LOG_KEEP="${WEB_SHELL_LOG_KEEP:-5}"
 OSC52_JS="${SCRIPT_DIR}/web-shell-osc52.js"
 MOBILE_JS="${SCRIPT_DIR}/web-shell-mobile.js"
+SIDEBAR_JS="${SCRIPT_DIR}/web-shell-sidebar.js"

 # Validate WEB_SHELL_CREDENTIAL format: non-empty user (no spaces), colon, >=8 non-whitespace password chars.
 if [[ -z "$CREDENTIAL" ]]; then
@@ -88,8 +394,20 @@ if [[ ! "$PORT" =~ ^[1-9][0-9]{0,4}$ ]] || ((PORT > 65535)); then
 	exit 2
 fi

-# Validate WEB_SHELL_SESSION before spawning ttyd.
+# Validate WEB_SHELL_SESSION and all hardened launcher options before spawning ttyd.
 validate_session_name "$SESSION"
+validate_int_range "WEB_SHELL_FONT_SIZE" "$FONT_SIZE" 8 48
+validate_int_range "WEB_SHELL_MAX_CLIENTS" "$MAX_CLIENTS" 1 64
+validate_bool_flag "WEB_SHELL_CHECK_ORIGIN" "$CHECK_ORIGIN"
+validate_int_range "WEB_SHELL_SCROLLBACK" "$SCROLLBACK" 100 100000
+validate_renderer "$RENDERER"
+validate_bool_flag "WEB_SHELL_SIDEBAR" "$SIDEBAR"
+if [[ -n "$LOG_DIR" ]]; then
+	validate_log_dir "$LOG_DIR"
+fi
+# Validate sink bounds even while logging is off so a malformed switch fails fast, not at first use.
+validate_int_range "WEB_SHELL_LOG_MAX_BYTES" "$LOG_MAX_BYTES" 1024 1073741824
+validate_int_range "WEB_SHELL_LOG_KEEP" "$LOG_KEEP" 1 100

 # Verify required runtime binaries and assets exist before binding or launching.
 command -v ttyd >/dev/null || {
@@ -112,6 +430,10 @@ if [[ ! -r "$MOBILE_JS" ]]; then
 	echo "error: mobile layer script not readable at '${MOBILE_JS}'" >&2
 	exit 2
 fi
+if [[ "$SIDEBAR" == "1" && ! -r "$SIDEBAR_JS" ]]; then
+	echo "error: sessions sidebar script not readable at '${SIDEBAR_JS}'" >&2
+	exit 2
+fi

 # Capture listening TCP sockets without piping into grep -q (avoids SIGPIPE exit 141 under pipefail)
 # and match exact port boundaries across localhost and wildcard binds (avoids 7681 matching 76810).
@@ -123,41 +445,152 @@ if command -v ss >/dev/null; then
 	fi
 fi

-# Build or reuse a version-and-scripts-hashed custom index.html injecting scripts/web-shell-osc52.js then scripts/web-shell-mobile.js.
+# Build or reuse a version-and-assets-hashed custom index.html injecting PWA metadata (data-URI manifest + PNG/SVG icons),
+# scripts/web-shell-osc52.js, and scripts/web-shell-mobile.js.
 # Extraction uses a short-lived authenticated read-only temporary loopback ttyd running /bin/true and cleans up in finally.
 CACHE_DIR="${XDG_CACHE_HOME:-${HOME:-/tmp}/.cache}/web-shell"
 INDEX_FILE="$(
-	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" <<'PY'
+	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" "$SIDEBAR_JS" "$SIDEBAR" <<'PY'
 import base64
 import gzip
 import hashlib
+import json
 import os
 import pathlib
 import re
 import secrets
 import socket
+import struct
 import subprocess
 import sys
 import tempfile
 import time
 import urllib.error
 import urllib.request
+import zlib
+
+
+def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
+    """Pack one PNG chunk with length prefix and IEEE CRC32."""
+    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
+    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)
+
+
+def _build_terminal_png_icon(size: int = 180) -> bytes:
+    """Generate a deterministic 180x180 RGB PNG icon (Graphite Desk dark surface + >_ prompt) with stdlib only."""
+    bg = (0x0B, 0x0E, 0x14)
+    border = (0x26, 0x31, 0x41)
+    accent = (0x5E, 0xEA, 0xD4)
+    fg = (0xE6, 0xEB, 0xF2)
+
+    rows = bytearray()
+    for y in range(size):
+        rows.append(0)  # Filter type 0 (None)
+        for x in range(size):
+            color = bg
+            # Subtle framed inset border inside the icon canvas.
+            if 12 <= x < size - 12 and 12 <= y < size - 12:
+                if x < 16 or x >= size - 16 or y < 16 or y >= size - 16:
+                    color = border
+            # Left chevron '>' glyph in Signal Mint accent.
+            dx = x - 46
+            if 0 <= dx <= 38:
+                if abs((y - 52) - dx) <= 6 or abs((128 - y) - dx) <= 6:
+                    color = accent
+            # Right underscore '_' cursor glyph in high-contrast foreground.
+            if 96 <= x <= 138 and 118 <= y <= 130:
+                color = fg
+            rows.extend(color)
+
+    ihdr = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
+    idat = zlib.compress(bytes(rows), level=9)
+    return (
+        b"\x89PNG\r\n\x1a\n"
+        + _png_chunk(b"IHDR", ihdr)
+        + _png_chunk(b"IDAT", idat)
+        + _png_chunk(b"IEND", b"")
+    )
+
+
+def _build_pwa_head() -> str:
+    """Build deterministic PWA <head> tags using data: URIs (ttyd -I serves one HTML document only)."""
+    svg_icon = (
+        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
+        '<rect x="2" y="2" width="60" height="60" rx="12" fill="#0b0e14" stroke="#263141" stroke-width="4"/>'
+        '<polyline points="16,20 30,32 16,44" fill="none" stroke="#5eead4" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
+        '<rect x="34" y="40" width="16" height="5" rx="2" fill="#e6ebf2"/>'
+        "</svg>"
+    )
+    svg_b64 = base64.b64encode(svg_icon.encode("utf-8")).decode("ascii")
+    png_b64 = base64.b64encode(_build_terminal_png_icon(180)).decode("ascii")
+
+    manifest = {
+        "name": "Cognitive Lead Web Shell",
+        "short_name": "Web Shell",
+        "start_url": "/",
+        "scope": "/",
+        "display": "standalone",
+        "background_color": "#0b0e14",
+        "theme_color": "#0b0e14",
+        "icons": [
+            {
+                "src": f"data:image/png;base64,{png_b64}",
+                "sizes": "180x180",
+                "type": "image/png",
+                "purpose": "any",
+            },
+            {
+                "src": f"data:image/svg+xml;base64,{svg_b64}",
+                "sizes": "any",
+                "type": "image/svg+xml",
+            },
+        ],
+    }
+    manifest_b64 = base64.b64encode(
+        json.dumps(manifest, separators=(",", ":")).encode("utf-8")
+    ).decode("ascii")
+
+    return "\n".join(
+        (
+            '<meta name="theme-color" content="#0b0e14">',
+            '<meta name="mobile-web-app-capable" content="yes">',
+            '<meta name="apple-mobile-web-app-capable" content="yes">',
+            '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">',
+            '<meta name="apple-mobile-web-app-title" content="Web Shell">',
+            f'<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{svg_b64}">',
+            f'<link rel="apple-touch-icon" sizes="180x180" href="data:image/png;base64,{png_b64}">',
+            f'<link rel="manifest" href="data:application/manifest+json;base64,{manifest_b64}">',
+        )
+    )
+

 osc52_path = pathlib.Path(sys.argv[1])
 mobile_path = pathlib.Path(sys.argv[2])
 cache_dir = pathlib.Path(sys.argv[3])
+sidebar_path = pathlib.Path(sys.argv[4])
+sidebar_enabled = sys.argv[5]

 ttyd_version = subprocess.check_output(["ttyd", "--version"], text=True).strip()
 osc52_src = osc52_path.read_text(encoding="utf-8")
 mobile_src = mobile_path.read_text(encoding="utf-8")
-for injected_name, injected_src in (
+sidebar_src = sidebar_path.read_text(encoding="utf-8") if sidebar_enabled == "1" else ""
+pwa_head = _build_pwa_head()
+
+injected_scripts = [
     ("web-shell-osc52.js", osc52_src),
     ("web-shell-mobile.js", mobile_src),
-):
+]
+if sidebar_enabled == "1":
+    injected_scripts.append(("web-shell-sidebar.js", sidebar_src))
+for injected_name, injected_src in injected_scripts:
     if re.search(r"</script", injected_src, re.IGNORECASE):
         raise SystemExit(f"error: {injected_name} must not contain a literal closing script tag")
+if re.search(r"</?script", pwa_head, re.IGNORECASE):
+    raise SystemExit("error: generated PWA head must not contain script tags")

-cache_key = hashlib.sha256(f"{ttyd_version}\n{osc52_src}\n{mobile_src}".encode("utf-8")).hexdigest()[:16]
+cache_key = hashlib.sha256(
+    f"{ttyd_version}\n{pwa_head}\n{osc52_src}\n{sidebar_enabled}\n{sidebar_src}\n{mobile_src}".encode("utf-8")
+).hexdigest()[:16]
 cache_dir.mkdir(parents=True, exist_ok=True)
 index_path = cache_dir / f"index-{cache_key}.html"

@@ -224,7 +657,16 @@ finally:
         proc.kill()
         proc.wait(timeout=3.0)

-inject_block = f'<script id="web-shell-osc52">\n{osc52_src}\n</script>\n<script id="web-shell-mobile">\n{mobile_src}\n</script>\n'
+inject_block = (
+    f"{pwa_head}\n"
+    f'<script id="web-shell-osc52">\n{osc52_src}\n</script>\n'
+    + (
+        f'<script id="web-shell-sidebar">\n{sidebar_src}\n</script>\n'
+        if sidebar_enabled == "1"
+        else ""
+    )
+    + f'<script id="web-shell-mobile">\n{mobile_src}\n</script>\n'
+)
 patched_html, count = re.subn(r"</head>", lambda _: inject_block + "</head>", raw_html, count=1, flags=re.IGNORECASE)
 if count != 1:
     raise RuntimeError("could not locate </head> tag in extracted ttyd index.html")
@@ -244,13 +686,57 @@ print(str(index_path))
 PY
 )"

-echo "serving tmux session '${SESSION}' at http://127.0.0.1:${PORT} (localhost only, OSC 52 + mobile layer enabled)"
-echo "front it with: cloudflared tunnel --url http://127.0.0.1:${PORT}"
-exec ttyd \
-	-i 127.0.0.1 \
-	-p "$PORT" \
-	-c "$CREDENTIAL" \
-	-W \
-	-t fontSize="$FONT_SIZE" \
-	-I "$INDEX_FILE" \
+# Graphite Desk dark terminal palette aligned with DESIGN.md and scripts/web-shell-mobile.js.
+THEME_JSON='{"background":"#0b0e14","foreground":"#e6ebf2","cursor":"#5eead4","cursorAccent":"#04211d","selectionBackground":"#263141","black":"#141a23","red":"#f87171","green":"#34d399","yellow":"#fbbf24","blue":"#7dd3fc","magenta":"#c084fc","cyan":"#5eead4","white":"#e6ebf2","brightBlack":"#8c99ab","brightRed":"#fca5a5","brightGreen":"#86efac","brightYellow":"#fde047","brightBlue":"#93c5fd","brightMagenta":"#d8b4fe","brightCyan":"#7dd3fc","brightWhite":"#ffffff"}'
+
+# Assemble ttyd argv cleanly as a Bash array so JSON quoting is preserved without word-splitting.
+TTYD_ARGS=(
+	-i 127.0.0.1
+	-p "$PORT"
+	-c "$CREDENTIAL"
+	-W
+	-a
+	-m "$MAX_CLIENTS"
+)
+
+if [[ "$CHECK_ORIGIN" == "1" ]]; then
+	TTYD_ARGS+=(-O)
+fi
+
+TTYD_ARGS+=(
+	-t "fontSize=${FONT_SIZE}"
+	-t "scrollback=${SCROLLBACK}"
+	-t "disableLeaveAlert=true"
+	-t "rightClickSelectsWord=false"
+	-t "rendererType=${RENDERER}"
+	-t "cursorBlink=false"
+	-t "theme=${THEME_JSON}"
+)
+
+# Binary-gated A2/A3 options: never advertise a ttyd transfer/image handler that the host lacks.
+if command -v sz >/dev/null && command -v rz >/dev/null; then
+	TTYD_ARGS+=(-t "enableZmodem=true")
+else
+	echo "skip: Zmodem disabled (missing sz/rz; install package 'lrzsz' to enable)" >&2
+fi
+
+if command -v trzsz >/dev/null || (command -v trz >/dev/null && command -v tsz >/dev/null); then
+	TTYD_ARGS+=(-t "enableTrzsz=true")
+else
+	echo "skip: trzsz disabled (missing trzsz/trz/tsz; install trzsz to enable)" >&2
+fi
+
+if command -v img2sixel >/dev/null; then
+	TTYD_ARGS+=(-t "enableSixel=true")
+else
+	echo "skip: Sixel disabled (missing img2sixel; install package 'libsixel-bin' to enable)" >&2
+fi
+
+TTYD_ARGS+=(
+	-I "$INDEX_FILE"
 	bash "$SCRIPT_PATH" --tmux-attach "$SESSION"
+)
+
+echo "serving tmux session '${SESSION}' at http://127.0.0.1:${PORT} (localhost only, max_clients=${MAX_CLIENTS}, check_origin=${CHECK_ORIGIN}, OSC 52 + mobile + PWA enabled)"
+echo "front it with: cloudflared tunnel --url http://127.0.0.1:${PORT}"
+exec ttyd "${TTYD_ARGS[@]}"
diff --git a/scripts/web-shell.tmux.conf b/scripts/web-shell.tmux.conf
new file mode 100644
index 0000000..085fce8
--- /dev/null
+++ b/scripts/web-shell.tmux.conf
@@ -0,0 +1,24 @@
+# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+# Canonical tmux persistence configuration for the Cognitive Lead web shell.
+# Host install target: ~/.config/tmux/tmux.conf
+# Plugins directory: ~/.config/tmux/plugins/{tmux-resurrect,tmux-continuum}
+
+# Persist tmux layouts under XDG data dir, expanded from $HOME (avoids literal \~ escaping)
+# and kept cleanly separate from ~/.config/web-shell/env.
+set -g @resurrect-dir "$HOME/.local/share/tmux/resurrect"
+set -g @resurrect-capture-pane-contents 'on'
+
+# Keep 15-minute periodic saves from tmux-continuum, but disable continuum's nested
+# `tmux run-shell` auto-restore (which deadlocks `switch-client` + `tmux_spinner.sh` on tmux 3.6).
+set -g @continuum-restore 'off'
+set -g @continuum-save-interval '15'
+
+# Guard plugin sourcing so rollback or absent plugins never break tmux startup.
+if-shell '[ -x ~/.config/tmux/plugins/tmux-resurrect/resurrect.tmux ]' \
+  'run-shell ~/.config/tmux/plugins/tmux-resurrect/resurrect.tmux'
+if-shell '[ -x ~/.config/tmux/plugins/tmux-continuum/continuum.tmux ]' \
+  'run-shell ~/.config/tmux/plugins/tmux-continuum/continuum.tmux'
+
+# Run the bounded detached boot-restore wrapper (timeout plus process-group spinner cleanup).
+if-shell '[ -r "$HOME/cognitive-lead-hq/scripts/web-shell-tmux-restore.sh" ]' \
+  'run-shell -b "bash $HOME/cognitive-lead-hq/scripts/web-shell-tmux-restore.sh"'
diff --git a/tests/test_web_shell.py b/tests/test_web_shell.py
index 070218c..5e226a0 100644
--- a/tests/test_web_shell.py
+++ b/tests/test_web_shell.py
@@ -2,11 +2,19 @@

 from __future__ import annotations

+import base64
+import json
 import os
 import pathlib
+import pty
 import re
+import shutil
 import socket
+import stat
+import struct
 import subprocess
+import threading
+import time

 import pytest

@@ -306,6 +314,9 @@ assert.strictEqual(byId.pgup, "\x1b[5~");
 assert.strictEqual(byId.pgdn, "\x1b[6~");
 assert.strictEqual(byId["tmux-detach"], "\x02d");
 assert.strictEqual(byId["tmux-copy"], "\x02[");
+// ^R (0x12) opens tmux copy-mode backward search (emacs keytable) and shell reverse-i-search.
+assert.strictEqual(byId.ctrlr, "\x12");
+assert.strictEqual(KEY_SEQUENCES.length, 13);

 console.log("MOBILE_NODE_MATRIX_OK");
 """
@@ -537,6 +548,12 @@ async function main() {
   detachBtn.dispatch("click", { preventDefault() {} });
   assert.deepStrictEqual(ws.sent, ["0\x1b", "0\x02d"]);

+  // The ^R search key is the 13th button and sends Ctrl-R through the same INPUT frame.
+  const ctrlrBtn = bar.children[12];
+  assert.strictEqual(ctrlrBtn.textContent, "^R");
+  ctrlrBtn.dispatch("click", { preventDefault() {} });
+  assert.deepStrictEqual(ws.sent, ["0\x1b", "0\x02d", "0\x12"]);
+
   // Polling attaches to window.term, keeps portrait 12px despite 390 > 340, and shrinks host.
   phone.sandbox.term = phone.term;
   phone.intervals[0]();
@@ -635,3 +652,1806 @@ def test_systemd_unit_follows_repo_invariants() -> None:
     assert "EnvironmentFile=%h/.config/web-shell/env" in text
     assert "scripts/web-shell.sh" in text
     assert "WEB_SHELL_CREDENTIAL=" not in text
+
+
+# ---------------------------------------------------------------------------
+# Hardened launcher, PWA metadata, tmux attach race, persistence, and log sink
+# ---------------------------------------------------------------------------
+
+BASH = shutil.which("bash") or "/bin/bash"
+
+# Stand-in for the real ttyd binary. It answers --version, serves a minimal
+# index.html once for the launcher's extraction probe (basic auth enforced),
+# and otherwise records its argv so tests can assert the exact flag set.
+_FAKE_TTYD = r'''#!/usr/bin/env python3
+"""Minimal ttyd stand-in for launcher tests (version, one-shot index, argv dump)."""
+import base64
+import http.server
+import json
+import os
+import sys
+
+argv = sys.argv[1:]
+if "--version" in argv:
+    print("ttyd version 1.7.7-pytest")
+    raise SystemExit(0)
+
+
+def _opt(name):
+    return argv[argv.index(name) + 1]
+
+
+if "/bin/true" in argv:
+    port = int(_opt("-p"))
+    expected = "Basic " + base64.b64encode(_opt("-c").encode("utf-8")).decode("ascii")
+
+    class Handler(http.server.BaseHTTPRequestHandler):
+        def do_GET(self):
+            if self.headers.get("Authorization") != expected:
+                self.send_response(401)
+                self.send_header("WWW-Authenticate", 'Basic realm="ttyd"')
+                self.end_headers()
+                return
+            body = b"<html><head><title>fake</title></head><body>fake ttyd</body></html>"
+            self.send_response(200)
+            self.send_header("Content-Type", "text/html")
+            self.send_header("Content-Length", str(len(body)))
+            self.end_headers()
+            self.wfile.write(body)
+
+        def log_message(self, *args):
+            pass
+
+    server = http.server.HTTPServer(("127.0.0.1", port), Handler)
+    server.handle_request()
+    server.server_close()
+    raise SystemExit(0)
+
+dump = os.environ.get("FAKE_TTYD_ARGV_FILE")
+if dump:
+    with open(dump, "w", encoding="utf-8") as fh:
+        json.dump(argv, fh)
+raise SystemExit(0)
+'''
+
+# Commands the launcher resolves through PATH before it execs ttyd.
+_STUB_PATH_TOOLS = ("dirname", "basename", "grep", "ss", "tmux", "python3")
+
+
+def _free_loopback_port() -> int:
+    """Reserve and release a loopback port for the stub ttyd bind check."""
+    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
+        sock.bind(("127.0.0.1", 0))
+        return sock.getsockname()[1]
+
+
+def _run_launcher_isolated(
+    overrides: dict[str, str],
+    timeout: float = 20,
+) -> subprocess.CompletedProcess[str]:
+    """Run the launcher with a fully controlled environment (no inherited WEB_SHELL_*)."""
+    env = os.environ.copy()
+    for key in [key for key in env if key.startswith("WEB_SHELL_")]:
+        env.pop(key)
+    env.update(overrides)
+    return subprocess.run(
+        [BASH, str(LAUNCHER)],
+        env=env,
+        capture_output=True,
+        text=True,
+        timeout=timeout,
+        check=False,
+    )
+
+
+def _launch_with_stub(
+    tmp_path: pathlib.Path,
+    extra_overrides: dict[str, str] | None = None,
+    extra_binaries: tuple[str, ...] = (),
+) -> tuple[list[str], str, subprocess.CompletedProcess[str]]:
+    """Launch against an isolated HOME/cache/PATH with a fake ttyd and return argv + index HTML."""
+    home = tmp_path / "home"
+    cache = tmp_path / "cache"
+    bin_dir = tmp_path / "bin"
+    for directory in (home, cache, bin_dir):
+        directory.mkdir(parents=True, exist_ok=True)
+    fake_ttyd = bin_dir / "ttyd"
+    fake_ttyd.write_text(_FAKE_TTYD, encoding="utf-8")
+    fake_ttyd.chmod(0o755)
+    for name in _STUB_PATH_TOOLS:
+        target = shutil.which(name)
+        if target:
+            (bin_dir / name).symlink_to(target)
+    for name in extra_binaries:
+        stub = bin_dir / name
+        stub.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
+        stub.chmod(0o755)
+    argv_file = tmp_path / "ttyd-argv.json"
+    overrides = {
+        "HOME": str(home),
+        "XDG_CACHE_HOME": str(cache),
+        "PATH": str(bin_dir),
+        "WEB_SHELL_CREDENTIAL": "user:strongpass1",
+        "WEB_SHELL_PORT": str(_free_loopback_port()),
+        "WEB_SHELL_SESSION": "pyteststub",
+        "FAKE_TTYD_ARGV_FILE": str(argv_file),
+    }
+    overrides.update(extra_overrides or {})
+    res = _run_launcher_isolated(overrides)
+    assert res.returncode == 0, f"launcher failed: {res.stdout}\n{res.stderr}"
+    argv = json.loads(argv_file.read_text(encoding="utf-8"))
+    index_files = sorted((cache / "web-shell").glob("index-*.html"))
+    assert len(index_files) == 1, index_files
+    return argv, index_files[0].read_text(encoding="utf-8"), res
+
+
+def _client_options(argv: list[str]) -> list[str]:
+    """Collect every -t value in order."""
+    return [argv[idx + 1] for idx, item in enumerate(argv) if item == "-t"]
+
+
+def _option_value(argv: list[str], flag: str) -> str:
+    """Return the single value that follows a non-repeated flag."""
+    return argv[argv.index(flag) + 1]
+
+
+def test_launcher_argv_defaults_and_binary_gating_when_tools_absent(
+    tmp_path: pathlib.Path,
+) -> None:
+    """Absent transfer/image tools keep their ttyd options off and print skip lines."""
+    argv, _html, res = _launch_with_stub(tmp_path)
+    t_opts = _client_options(argv)
+    assert _option_value(argv, "-i") == "127.0.0.1"
+    assert _option_value(argv, "-m") == "4"
+    assert "-O" in argv
+    assert "-W" in argv
+    assert "-a" in argv
+    assert "fontSize=16" in t_opts
+    assert "scrollback=10000" in t_opts
+    assert "disableLeaveAlert=true" in t_opts
+    assert "rightClickSelectsWord=false" in t_opts
+    assert "rendererType=webgl" in t_opts
+    assert "cursorBlink=false" in t_opts
+    theme_opt = next(opt for opt in t_opts if opt.startswith("theme="))
+    theme = json.loads(theme_opt[len("theme=") :])
+    assert theme["background"] == "#0b0e14"
+    assert theme["foreground"] == "#e6ebf2"
+    assert theme["cursor"] == "#5eead4"
+    assert not any("enableZmodem" in opt for opt in t_opts)
+    assert not any("enableTrzsz" in opt for opt in t_opts)
+    assert not any("enableSixel" in opt for opt in t_opts)
+    assert "skip: Zmodem" in res.stderr
+    assert "skip: trzsz" in res.stderr
+    assert "skip: Sixel" in res.stderr
+
+
+def test_launcher_argv_honors_overrides_and_present_tools(
+    tmp_path: pathlib.Path,
+) -> None:
+    """Present tools enable their handlers; env overrides replace defaults and -O can be turned off."""
+    argv, _html, res = _launch_with_stub(
+        tmp_path,
+        extra_overrides={
+            "WEB_SHELL_CHECK_ORIGIN": "0",
+            "WEB_SHELL_MAX_CLIENTS": "8",
+            "WEB_SHELL_SCROLLBACK": "25000",
+            "WEB_SHELL_RENDERER": "canvas",
+        },
+        extra_binaries=("sz", "rz", "trzsz", "img2sixel"),
+    )
+    t_opts = _client_options(argv)
+    assert _option_value(argv, "-m") == "8"
+    assert "-O" not in argv
+    assert "enableZmodem=true" in t_opts
+    assert "enableTrzsz=true" in t_opts
+    assert "enableSixel=true" in t_opts
+    assert "scrollback=25000" in t_opts
+    assert "rendererType=canvas" in t_opts
+    assert "skip:" not in res.stderr
+
+
+def test_launcher_zmodem_requires_both_sz_and_rz(tmp_path: pathlib.Path) -> None:
+    """A half-installed Zmodem pair must not advertise the handler."""
+    argv, _html, res = _launch_with_stub(tmp_path, extra_binaries=("sz",))
+    assert not any("enableZmodem" in opt for opt in _client_options(argv))
+    assert "skip: Zmodem" in res.stderr
+
+
+def test_launcher_uses_atomic_new_session_attach() -> None:
+    """The attach child must create-or-keep the session without a list-then-create race."""
+    text = LAUNCHER.read_text(encoding="utf-8")
+    attach_block = text[text.index('if [[ "${1:-}" == "--tmux-attach" ]]') :]
+    assert 'has-session -t "=${SESSION}"' in attach_block
+    assert 'exec tmux new-session -A -s "$SESSION"' in attach_block
+    assert "attach-session" not in attach_block
+    assert "list-sessions" not in attach_block
+
+
+def test_cached_index_injects_pwa_metadata_and_icons(tmp_path: pathlib.Path) -> None:
+    """The cached index carries PWA meta, a decodable manifest, and real PNG/SVG data-URI icons."""
+    _argv, html, _res = _launch_with_stub(tmp_path)
+    assert '<meta name="theme-color" content="#0b0e14">' in html
+    assert '<meta name="mobile-web-app-capable" content="yes">' in html
+    assert '<meta name="apple-mobile-web-app-capable" content="yes">' in html
+    assert (
+        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">'
+        in html
+    )
+    assert '<meta name="apple-mobile-web-app-title" content="Web Shell">' in html
+
+    manifest_match = re.search(
+        r'<link rel="manifest" href="data:application/manifest\+json;base64,([^"]+)">',
+        html,
+    )
+    assert manifest_match, "manifest link missing"
+    manifest = json.loads(base64.b64decode(manifest_match.group(1)))
+    assert manifest["display"] == "standalone"
+    assert manifest["start_url"] == "/"
+    assert manifest["scope"] == "/"
+    assert manifest["theme_color"] == "#0b0e14"
+    assert manifest["background_color"] == "#0b0e14"
+    assert {icon["type"] for icon in manifest["icons"]} == {
+        "image/png",
+        "image/svg+xml",
+    }
+
+    png_match = re.search(
+        r'<link rel="apple-touch-icon" sizes="180x180" href="data:image/png;base64,([^"]+)">',
+        html,
+    )
+    assert png_match, "apple-touch-icon missing"
+    png = base64.b64decode(png_match.group(1))
+    assert png.startswith(b"\x89PNG\r\n\x1a\n")
+    width, height = struct.unpack(">II", png[16:24])
+    assert (width, height) == (180, 180)
+
+    svg_match = re.search(
+        r'<link rel="icon" type="image/svg\+xml" href="data:image/svg\+xml;base64,([^"]+)">',
+        html,
+    )
+    assert svg_match, "favicon missing"
+    svg = base64.b64decode(svg_match.group(1)).decode("utf-8")
+    assert "<svg" in svg
+    assert "</script" not in svg
+
+    theme_pos = html.index('<meta name="theme-color"')
+    osc52_pos = html.index('<script id="web-shell-osc52">')
+    sidebar_pos = html.index('<script id="web-shell-sidebar">')
+    mobile_pos = html.index('<script id="web-shell-mobile">')
+    head_end = html.index("</head>")
+    assert theme_pos < osc52_pos < sidebar_pos < mobile_pos < head_end
+
+    launcher = LAUNCHER.read_text(encoding="utf-8")
+    assert (
+        "{ttyd_version}\\n{pwa_head}\\n{osc52_src}\\n{sidebar_enabled}\\n{sidebar_src}\\n{mobile_src}"
+        in launcher
+    )
+    assert 're.search(r"</?script", pwa_head' in launcher
+
+
+@pytest.mark.parametrize(
+    "overrides",
+    [
+        # WEB_SHELL_MAX_CLIENTS bounds 1..64, canonical integers only.
+        {"WEB_SHELL_MAX_CLIENTS": "0"},
+        {"WEB_SHELL_MAX_CLIENTS": "-1"},
+        {"WEB_SHELL_MAX_CLIENTS": "04"},
+        {"WEB_SHELL_MAX_CLIENTS": "65"},
+        {"WEB_SHELL_MAX_CLIENTS": "99999999999999"},
+        {"WEB_SHELL_MAX_CLIENTS": "abc"},
+        # WEB_SHELL_CHECK_ORIGIN is a strict 0|1 switch.
+        {"WEB_SHELL_CHECK_ORIGIN": "2"},
+        {"WEB_SHELL_CHECK_ORIGIN": "true"},
+        {"WEB_SHELL_CHECK_ORIGIN": "yes"},
+        {"WEB_SHELL_CHECK_ORIGIN": "-1"},
+        # WEB_SHELL_SCROLLBACK bounds 100..100000, canonical integers only.
+        {"WEB_SHELL_SCROLLBACK": "0"},
+        {"WEB_SHELL_SCROLLBACK": "99"},
+        {"WEB_SHELL_SCROLLBACK": "01000"},
+        {"WEB_SHELL_SCROLLBACK": "100001"},
+        {"WEB_SHELL_SCROLLBACK": "abc"},
+        # WEB_SHELL_RENDERER is a strict allowlist.
+        {"WEB_SHELL_RENDERER": "svg"},
+        {"WEB_SHELL_RENDERER": "WEBGL"},
+        {"WEB_SHELL_RENDERER": "dom;id"},
+        {"WEB_SHELL_RENDERER": "invalid"},
+        # WEB_SHELL_FONT_SIZE bounds 8..48, canonical integers only.
+        {"WEB_SHELL_FONT_SIZE": "0"},
+        {"WEB_SHELL_FONT_SIZE": "7"},
+        {"WEB_SHELL_FONT_SIZE": "016"},
+        {"WEB_SHELL_FONT_SIZE": "49"},
+        {"WEB_SHELL_FONT_SIZE": "abc"},
+        # WEB_SHELL_LOG_DIR must be absolute, safe, non-root, outside the credential dir.
+        {"WEB_SHELL_LOG_DIR": "relative/path"},
+        {"WEB_SHELL_LOG_DIR": "/"},
+        {"WEB_SHELL_LOG_DIR": "/tmp/bad;id"},
+        {"WEB_SHELL_LOG_DIR": "/tmp/bad dir"},
+        {"WEB_SHELL_LOG_DIR": "/tmp/../etc"},
+        {"WEB_SHELL_LOG_DIR": "/tmp/$(id)"},
+        {"WEB_SHELL_LOG_DIR": str(pathlib.Path.home() / ".config" / "web-shell")},
+        {
+            "WEB_SHELL_LOG_DIR": str(
+                pathlib.Path.home() / ".config" / "web-shell" / "sub"
+            )
+        },
+        {"WEB_SHELL_LOG_DIR": str(pathlib.Path.home() / ".config")},
+        # WEB_SHELL_LOG_MAX_BYTES bounds 1024..1073741824.
+        {"WEB_SHELL_LOG_MAX_BYTES": "0"},
+        {"WEB_SHELL_LOG_MAX_BYTES": "1023"},
+        {"WEB_SHELL_LOG_MAX_BYTES": "01024"},
+        {"WEB_SHELL_LOG_MAX_BYTES": "1073741825"},
+        {"WEB_SHELL_LOG_MAX_BYTES": "abc"},
+        # WEB_SHELL_LOG_KEEP bounds 1..100.
+        {"WEB_SHELL_LOG_KEEP": "0"},
+        {"WEB_SHELL_LOG_KEEP": "101"},
+        {"WEB_SHELL_LOG_KEEP": "05"},
+        {"WEB_SHELL_LOG_KEEP": "abc"},
+        # WEB_SHELL_SIDEBAR is a strict 0|1 switch.
+        {"WEB_SHELL_SIDEBAR": "2"},
+        {"WEB_SHELL_SIDEBAR": "yes"},
+    ],
+)
+def test_launcher_rejects_invalid_hardened_options_with_exit_2(
+    overrides: dict[str, str],
+) -> None:
+    """Every malformed hardened option fails fast with exit code 2 before binding a port."""
+    res = _run_launcher({"WEB_SHELL_CREDENTIAL": "user:strongpass1", **overrides})
+    assert res.returncode == 2, f"expected exit 2, got {res.returncode}: {res.stderr}"
+
+
+def test_tmux_persistence_template_contract() -> None:
+    """scripts/web-shell.tmux.conf must carry docs headers, persistence settings, and guarded sourcing."""
+    conf = REPO_ROOT / "scripts" / "web-shell.tmux.conf"
+    assert conf.is_file()
+    text = conf.read_text(encoding="utf-8")
+    assert "# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md" in text
+    for option in (
+        "@resurrect-dir",
+        "@resurrect-capture-pane-contents",
+        "@continuum-restore",
+        "@continuum-save-interval",
+    ):
+        assert option in text
+    assert (
+        "if-shell '[ -x ~/.config/tmux/plugins/tmux-resurrect/resurrect.tmux ]'" in text
+    )
+    assert (
+        "if-shell '[ -x ~/.config/tmux/plugins/tmux-continuum/continuum.tmux ]'" in text
+    )
+    assert 'set -g @resurrect-dir "$HOME/.local/share/tmux/resurrect"' in text
+    assert "set -g @continuum-restore 'off'" in text
+    assert "set -g @continuum-save-interval '15'" in text
+    assert (
+        'run-shell -b "bash $HOME/cognitive-lead-hq/scripts/web-shell-tmux-restore.sh"'
+        in text
+    )
+
+
+def _spawn_attach(
+    env: dict[str, str], session: str, extra_args: tuple[str, ...] = ()
+) -> tuple[subprocess.Popen[bytes], int]:
+    """Attach to a tmux session through a fresh pty so tmux treats it as a real client."""
+    master, slave = pty.openpty()
+    proc = subprocess.Popen(
+        [BASH, str(LAUNCHER), "--tmux-attach", session, *extra_args],
+        stdin=slave,
+        stdout=slave,
+        stderr=slave,
+        env=env,
+        close_fds=True,
+    )
+    os.close(slave)
+    return proc, master
+
+
+def _tmux(env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
+    """Run one tmux command against the isolated socket selected by TMUX_TMPDIR."""
+    return subprocess.run(
+        ["tmux", *args],
+        env=env,
+        capture_output=True,
+        text=True,
+        timeout=15,
+        check=False,
+    )
+
+
+def _isolated_tmux_env(tmp_path: pathlib.Path) -> dict[str, str]:
+    """Environment pointing tmux at a throwaway socket dir, never the live server."""
+    sock_dir = tmp_path / "tmux-sock"
+    sock_dir.mkdir(exist_ok=True)
+    env = os.environ.copy()
+    env["TMUX_TMPDIR"] = str(sock_dir)
+    env["TERM"] = "xterm-256color"
+    # Isolate from the host tmux config too: ~/.config/tmux/tmux.conf may
+    # auto-restore sessions through continuum and race the session under test.
+    home_dir = tmp_path / "tmux-home"
+    home_dir.mkdir(exist_ok=True)
+    env["HOME"] = str(home_dir)
+    env.pop("XDG_CONFIG_HOME", None)
+    env.pop("TMUX", None)
+    env.pop("TMUX_PANE", None)
+    return env
+
+
+def _terminate(procs: list[subprocess.Popen[bytes]], masters: list[int]) -> None:
+    """Terminate attached ptys and close masters without ever touching a live server."""
+    for proc in procs:
+        if proc.poll() is None:
+            proc.terminate()
+    for proc in procs:
+        try:
+            proc.wait(timeout=5)
+        except subprocess.TimeoutExpired:
+            proc.kill()
+            proc.wait(timeout=5)
+    for master in masters:
+        try:
+            os.close(master)
+        except OSError:
+            pass
+
+
+def test_concurrent_tmux_attach_is_race_free_and_sets_session_options(
+    tmp_path: pathlib.Path,
+) -> None:
+    """Two simultaneous attaches must both survive (new-session -A) and configure the session once."""
+    env = _isolated_tmux_env(tmp_path)
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    barrier = threading.Barrier(2)
+
+    def attach_concurrently() -> None:
+        master, slave = pty.openpty()
+        barrier.wait(timeout=10)
+        proc = subprocess.Popen(
+            [BASH, str(LAUNCHER), "--tmux-attach", "raceweb"],
+            stdin=slave,
+            stdout=slave,
+            stderr=slave,
+            env=env,
+            close_fds=True,
+        )
+        os.close(slave)
+        procs.append(proc)
+        masters.append(master)
+
+    try:
+        threads = [threading.Thread(target=attach_concurrently) for _ in range(2)]
+        for thread in threads:
+            thread.start()
+        for thread in threads:
+            thread.join(timeout=15)
+        time.sleep(1.5)
+        assert len(procs) == 2
+        for proc in procs:
+            assert proc.poll() is None, (
+                "simultaneous attach exited (duplicate session race)"
+            )
+        assert (
+            _tmux(env, "show-options", "-t", "=raceweb:", "-v", "mouse").stdout.strip()
+            == "on"
+        )
+        assert (
+            _tmux(
+                env, "show-options", "-t", "=raceweb:", "-v", "allow-passthrough"
+            ).stdout.strip()
+            == "on"
+        )
+        assert (
+            _tmux(env, "show-options", "-g", "-v", "set-clipboard").stdout.strip()
+            == "on"
+        )
+        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
+        assert features.count("xterm*:clipboard") == 1
+
+        third, third_master = _spawn_attach(env, "raceweb")
+        procs.append(third)
+        masters.append(third_master)
+        time.sleep(1.5)
+        assert third.poll() is None
+        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
+        assert features.count("xterm*:clipboard") == 1, (
+            "terminal-features entry duplicated"
+        )
+    finally:
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+def test_log_sink_rotates_retains_and_restricts_modes(tmp_path: pathlib.Path) -> None:
+    """The log sink keeps 0700/0600 modes, size-capped rotation, and the newest N files."""
+    log_dir = tmp_path / "logs"
+    payload = bytes(i % 251 for i in range(3500))
+    res = subprocess.run(
+        [BASH, str(LAUNCHER), "--log-sink", str(log_dir), "logsess", "1024", "3"],
+        input=payload,
+        capture_output=True,
+        timeout=10,
+        check=False,
+    )
+    assert res.returncode == 0, res.stderr
+    assert stat.S_IMODE(log_dir.stat().st_mode) == 0o700
+    files = sorted(path for path in log_dir.iterdir() if path.is_file())
+    assert len(files) == 3, "retention cap must prune the oldest rotated chunk"
+    name_re = re.compile(r"^logsess-\d{8}T\d{6}Z-\d{4}\.log$")
+    for path in files:
+        assert name_re.match(path.name), path.name
+        assert stat.S_IMODE(path.stat().st_mode) == 0o600
+        assert path.stat().st_size <= 1024
+    combined = b"".join(path.read_bytes() for path in files)
+    assert combined == payload[-len(combined) :]
+    assert combined
+
+
+def test_pipe_pane_logging_is_opt_in_and_single_sink(tmp_path: pathlib.Path) -> None:
+    """Logging stays off by default, writes one 0600 sink when enabled, and never duplicates it."""
+    env = _isolated_tmux_env(tmp_path)
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    try:
+        off, off_master = _spawn_attach(env, "logsessoff")
+        procs.append(off)
+        masters.append(off_master)
+        time.sleep(1.2)
+        assert (
+            _tmux(
+                env, "list-panes", "-t", "=logsessoff:", "-F", "#{pane_pipe}"
+            ).stdout.strip()
+            == "0"
+        )
+
+        log_dir = tmp_path / "session-logs"
+        log_env = dict(env)
+        log_env["WEB_SHELL_LOG_DIR"] = str(log_dir)
+        first, first_master = _spawn_attach(log_env, "logsess")
+        procs.append(first)
+        masters.append(first_master)
+        time.sleep(1.2)
+        assert (
+            _tmux(
+                env, "list-panes", "-t", "=logsess:", "-F", "#{pane_pipe}"
+            ).stdout.strip()
+            == "1"
+        )
+        _tmux(log_env, "send-keys", "-t", "=logsess:", "printf 'hello-log\\n'", "Enter")
+        time.sleep(1.0)
+        files = sorted(log_dir.iterdir())
+        assert len(files) == 1
+        assert stat.S_IMODE(files[0].stat().st_mode) == 0o600
+        assert b"hello-log" in files[0].read_bytes()
+
+        second, second_master = _spawn_attach(log_env, "logsess")
+        procs.append(second)
+        masters.append(second_master)
+        time.sleep(1.2)
+        assert len(list(log_dir.iterdir())) == 1, (
+            "second client duplicated the log sink"
+        )
+        assert (
+            _tmux(
+                env, "list-panes", "-t", "=logsess:", "-F", "#{pane_pipe}"
+            ).stdout.strip()
+            == "1"
+        )
+    finally:
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+def test_launcher_rejects_log_dir_regular_file_and_secret_symlink(
+    tmp_path: pathlib.Path,
+) -> None:
+    """A regular file or a symlink into the credential dir must be rejected as a log target."""
+    reg = tmp_path / "not-a-dir"
+    reg.write_text("x", encoding="utf-8")
+    res = _run_launcher(
+        {"WEB_SHELL_CREDENTIAL": "user:strongpass1", "WEB_SHELL_LOG_DIR": str(reg)}
+    )
+    assert res.returncode == 2, res.stderr
+
+    home = tmp_path / "home"
+    (home / ".config" / "web-shell").mkdir(parents=True)
+    link = tmp_path / "escape-link"
+    link.symlink_to(home / ".config" / "web-shell")
+    res = _run_launcher(
+        {
+            "HOME": str(home),
+            "WEB_SHELL_CREDENTIAL": "user:strongpass1",
+            "WEB_SHELL_LOG_DIR": str(link),
+        }
+    )
+    assert res.returncode == 2, res.stderr
+    assert "overlap credential directory" in res.stderr
+
+
+def test_launcher_trzsz_requires_both_trz_and_tsz(tmp_path: pathlib.Path) -> None:
+    """trz alone must not enable trzsz; the handler needs trz plus tsz (or the trzsz binary)."""
+    argv, _html, res = _launch_with_stub(tmp_path, extra_binaries=("trz",))
+    assert not any("enableTrzsz" in opt for opt in _client_options(argv))
+    assert "skip: trzsz" in res.stderr
+
+
+def test_osc52_terminal_keyboard_copy_paste_node_matrix() -> None:
+    """handleTerminalKeyEvent implements smart copy/paste and CSI-u Shift+Enter without regressions."""
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    node_script = r"""
+const vm = require("vm");
+const fs = require("fs");
+const assert = require("assert");
+const sandbox = { module: { exports: {} }, exports: {}, console };
+sandbox.globalThis = sandbox;
+vm.createContext(sandbox);
+vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
+const { handleTerminalKeyEvent } = sandbox.module.exports;
+assert.strictEqual(typeof handleTerminalKeyEvent, "function");
+
+function ev(over) {
+  const e = {
+    type: "keydown", key: "a", ctrlKey: false, shiftKey: false,
+    altKey: false, metaKey: false, prevented: false,
+    preventDefault() { this.prevented = true; },
+  };
+  Object.assign(e, over);
+  return e;
+}
+function state(over) {
+  return Object.assign({ isMac: false, hasSelection: false, selection: "" }, over);
+}
+function actions() {
+  const calls = [];
+  return {
+    calls,
+    copyText: (t) => calls.push(["copy", t]),
+    clearSelection: () => calls.push(["clear"]),
+    pasteFromClipboard: () => calls.push(["paste"]),
+    sendInput: (s) => calls.push(["send", s]),
+  };
+}
+
+// Ctrl+Shift+C (non-Mac) with selection: copy and clear.
+let e = ev({ ctrlKey: true, shiftKey: true, key: "c" });
+let a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state({ hasSelection: true, selection: "abc" }), a), false);
+assert.strictEqual(e.prevented, true);
+assert.deepStrictEqual(a.calls, [["copy", "abc"], ["clear"]]);
+
+// Smart Ctrl+C with selection copies instead of SIGINT.
+e = ev({ ctrlKey: true, key: "c" }); a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state({ hasSelection: true, selection: "xyz" }), a), false);
+assert.strictEqual(e.prevented, true);
+assert.deepStrictEqual(a.calls, [["copy", "xyz"], ["clear"]]);
+
+// Smart Ctrl+C without selection passes SIGINT through untouched.
+e = ev({ ctrlKey: true, key: "c" }); a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state(), a), true);
+assert.strictEqual(e.prevented, false);
+assert.deepStrictEqual(a.calls, []);
+
+// Cmd+C (Mac) with selection copies; without selection it is still swallowed (never types c).
+e = ev({ metaKey: true, key: "c" }); a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state({ isMac: true, hasSelection: true, selection: "m" }), a), false);
+assert.deepStrictEqual(a.calls, [["copy", "m"], ["clear"]]);
+e = ev({ metaKey: true, key: "c" }); a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state({ isMac: true }), a), false);
+assert.deepStrictEqual(a.calls, []);
+
+// Ctrl+Shift+V (non-Mac) pastes from the clipboard.
+e = ev({ ctrlKey: true, shiftKey: true, key: "v" }); a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state(), a), false);
+assert.strictEqual(e.prevented, true);
+assert.deepStrictEqual(a.calls, [["paste"]]);
+
+// Cmd+V and Shift+Insert are left to the native paste event (no preventDefault, no double paste).
+e = ev({ metaKey: true, key: "v" }); a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state({ isMac: true }), a), false);
+assert.strictEqual(e.prevented, false);
+e = ev({ shiftKey: true, key: "Insert" }); a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state(), a), false);
+assert.strictEqual(e.prevented, false);
+
+// Ctrl+V stays untouched so TUI bindings keep working.
+e = ev({ ctrlKey: true, key: "v" }); a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state(), a), true);
+
+// Shift+Enter emits CSI u; plain Enter and keyup pass through.
+e = ev({ shiftKey: true, key: "Enter" }); a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state(), a), false);
+assert.strictEqual(e.prevented, true);
+assert.deepStrictEqual(a.calls, [["send", "\x1b[13;2u"]]);
+e = ev({ key: "Enter" }); a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state(), a), true);
+e = ev({ type: "keyup", shiftKey: true, key: "Enter" }); a = actions();
+assert.strictEqual(handleTerminalKeyEvent(e, state(), a), true);
+console.log("OSC52_KEY_MATRIX_OK");
+"""
+    res = subprocess.run(
+        ["node", "-e", node_script, str(REPO_ROOT / "scripts" / "web-shell-osc52.js")],
+        capture_output=True,
+        text=True,
+        timeout=30,
+        check=False,
+    )
+    assert res.returncode == 0, res.stderr
+    assert "OSC52_KEY_MATRIX_OK" in res.stdout
+
+
+def test_log_sink_pruning_isolates_prefix_named_sessions(
+    tmp_path: pathlib.Path,
+) -> None:
+    """Retention for session `web` must never prune `web-mobile` logs (strict session scope)."""
+    log_dir = tmp_path / "shared-logs"
+    log_dir.mkdir()
+    foreign = []
+    for seq in range(3):
+        path = log_dir / f"web-mobile-20261219T080000Z-{seq:04d}.log"
+        path.write_text(f"foreign-{seq}", encoding="utf-8")
+        foreign.append(path)
+    payload = b"web-session-payload\n"
+    res = subprocess.run(
+        [BASH, str(LAUNCHER), "--log-sink", str(log_dir), "web", "1024", "3"],
+        input=payload,
+        capture_output=True,
+        timeout=10,
+        check=False,
+    )
+    assert res.returncode == 0, res.stderr
+    for path in foreign:
+        assert path.exists(), f"foreign session log was pruned: {path.name}"
+    own = sorted(
+        path
+        for path in log_dir.iterdir()
+        if re.match(r"^web-\d{8}T\d{6}Z-\d{4}\.log$", path.name)
+    )
+    assert len(own) == 1
+    assert own[0].read_bytes() == payload
+
+
+def test_prefix_session_web_does_not_collide_with_web_mobile(
+    tmp_path: pathlib.Path,
+) -> None:
+    """Exact-match session handling: `web` must not be masked by an existing `web-mobile`."""
+    env = _isolated_tmux_env(tmp_path)
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    try:
+        subprocess.run(
+            ["tmux", "new-session", "-d", "-s", "web-mobile"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        subprocess.run(
+            ["tmux", "set-option", "-t", "=web-mobile:", "mouse", "off"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        attach, master = _spawn_attach(env, "web")
+        procs.append(attach)
+        masters.append(master)
+        time.sleep(1.5)
+        assert attach.poll() is None
+        names = _tmux(env, "list-sessions", "-F", "#{session_name}").stdout.split()
+        assert "web" in names
+        assert "web-mobile" in names
+        assert (
+            _tmux(env, "show-options", "-t", "=web:", "-v", "mouse").stdout.strip()
+            == "on"
+        )
+        assert (
+            _tmux(
+                env, "show-options", "-t", "=web-mobile:", "-v", "mouse"
+            ).stdout.strip()
+            == "off"
+        )
+    finally:
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+def test_concurrent_pipe_pane_attach_creates_single_log_sink(
+    tmp_path: pathlib.Path,
+) -> None:
+    """Two simultaneous attaches with logging enabled must open exactly one sink."""
+    env = _isolated_tmux_env(tmp_path)
+    race_logs = tmp_path / "race-logs"
+    env["WEB_SHELL_LOG_DIR"] = str(race_logs)
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    barrier = threading.Barrier(2)
+
+    def attach_concurrently() -> None:
+        master, slave = pty.openpty()
+        barrier.wait(timeout=10)
+        proc = subprocess.Popen(
+            [BASH, str(LAUNCHER), "--tmux-attach", "lograce"],
+            stdin=slave,
+            stdout=slave,
+            stderr=slave,
+            env=env,
+            close_fds=True,
+        )
+        os.close(slave)
+        procs.append(proc)
+        masters.append(master)
+
+    try:
+        threads = [threading.Thread(target=attach_concurrently) for _ in range(2)]
+        for thread in threads:
+            thread.start()
+        for thread in threads:
+            thread.join(timeout=15)
+        time.sleep(1.5)
+        assert len(procs) == 2
+        for proc in procs:
+            assert proc.poll() is None
+        _tmux(
+            env,
+            "send-keys",
+            "-t",
+            "=lograce:",
+            "printf 'concurrent-log-check\\n'",
+            "Enter",
+        )
+        time.sleep(0.8)
+        assert (
+            _tmux(
+                env, "list-panes", "-t", "=lograce:", "-F", "#{pane_pipe}"
+            ).stdout.strip()
+            == "1"
+        )
+        logs = sorted(race_logs.iterdir())
+        assert len(logs) == 1, f"expected one sink file, got {[p.name for p in logs]}"
+        assert stat.S_IMODE(logs[0].stat().st_mode) == 0o600
+        assert b"concurrent-log-check" in logs[0].read_bytes()
+    finally:
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+def _copy_restore_fixture(home: pathlib.Path) -> pathlib.Path:
+    """Mirror the host layout under an isolated HOME: wrapper tree, tmux config, plugin symlink."""
+    wrapper_dir = home / "cognitive-lead-hq" / "scripts"
+    wrapper_dir.mkdir(parents=True)
+    wrapper = wrapper_dir / "web-shell-tmux-restore.sh"
+    wrapper.write_text(
+        (REPO_ROOT / "scripts" / "web-shell-tmux-restore.sh").read_text(
+            encoding="utf-8"
+        ),
+        encoding="utf-8",
+    )
+    conf_dir = home / ".config" / "tmux"
+    conf_dir.mkdir(parents=True)
+    (conf_dir / "tmux.conf").write_text(
+        (REPO_ROOT / "scripts" / "web-shell.tmux.conf").read_text(encoding="utf-8"),
+        encoding="utf-8",
+    )
+    host_plugin = (
+        pathlib.Path.home() / ".config" / "tmux" / "plugins" / "tmux-resurrect"
+    )
+    plugins = conf_dir / "plugins"
+    plugins.mkdir()
+    if host_plugin.is_dir():
+        (plugins / "tmux-resurrect").symlink_to(host_plugin)
+    return wrapper
+
+
+def test_tmux_restore_wrapper_completes_under_attached_pty_without_hanging(
+    tmp_path: pathlib.Path,
+) -> None:
+    """Boot restore under an attached pty restores both windows and leaves no spinner/restore processes."""
+    host_restore = (
+        pathlib.Path.home()
+        / ".config"
+        / "tmux"
+        / "plugins"
+        / "tmux-resurrect"
+        / "scripts"
+        / "restore.sh"
+    )
+    if not host_restore.is_file():
+        pytest.skip("host tmux-resurrect plugin not installed")
+    env = _isolated_tmux_env(tmp_path)
+    home = pathlib.Path(env["HOME"])
+    _copy_restore_fixture(home)
+    resurrect_dir = home / ".local" / "share" / "tmux" / "resurrect"
+    resurrect_dir.mkdir(parents=True)
+
+    # Seed a real 2-window layout while bypassing the persistence config (-f /dev/null).
+    subprocess.run(
+        ["tmux", "-f", "/dev/null", "new-session", "-d", "-s", "web", "-n", "main"],
+        env=env,
+        capture_output=True,
+        timeout=10,
+        check=False,
+    )
+    subprocess.run(
+        ["tmux", "new-window", "-t", "=web:", "-n", "logs"],
+        env=env,
+        capture_output=True,
+        timeout=10,
+        check=False,
+    )
+    subprocess.run(
+        ["tmux", "set-option", "-g", "@resurrect-dir", str(resurrect_dir)],
+        env=env,
+        capture_output=True,
+        timeout=10,
+        check=False,
+    )
+    save = (
+        pathlib.Path.home()
+        / ".config"
+        / "tmux"
+        / "plugins"
+        / "tmux-resurrect"
+        / "scripts"
+        / "save.sh"
+    )
+    subprocess.run(
+        ["bash", str(save)],
+        env=env,
+        capture_output=True,
+        text=True,
+        timeout=30,
+        check=False,
+    )
+    assert (resurrect_dir / "last").exists()
+    subprocess.run(
+        ["tmux", "kill-server"], env=env, capture_output=True, timeout=10, check=False
+    )
+
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    proc, master = _spawn_attach(env, "web")
+    procs.append(proc)
+    masters.append(master)
+    try:
+        deadline = time.monotonic() + 5
+        guard = ""
+        windows: set[str] = set()
+        while time.monotonic() < deadline:
+            guard = _tmux(
+                env, "show-options", "-gqv", "@web_shell_restored"
+            ).stdout.strip()
+            windows = set(
+                _tmux(
+                    env, "list-windows", "-t", "=web:", "-F", "#{window_name}"
+                ).stdout.split()
+            )
+            if guard == "1" and {"main", "logs"} <= windows:
+                break
+            time.sleep(0.1)
+        assert guard == "1", "restore wrapper did not mark the server as restored"
+        assert {"main", "logs"} <= windows, windows
+        time.sleep(0.3)
+        lingering: list[str] = []
+        for _ in range(30):
+            ps_out = subprocess.check_output(["ps", "-eo", "args="], text=True)
+            lingering = [
+                line
+                for line in ps_out.splitlines()
+                if str(home) in line
+                and (
+                    "tmux_spinner.sh" in line
+                    or re.search(r"\bbash\b.*scripts/restore\.sh", line)
+                )
+            ]
+            if not lingering:
+                break
+            time.sleep(0.1)
+        assert not lingering, lingering
+    finally:
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+def test_tmux_restore_wrapper_timeout_kills_orphan_spinner_and_clears_status(
+    tmp_path: pathlib.Path,
+) -> None:
+    """The wrapper's timeout must kill the whole restore process group, not just its parent."""
+    env = _isolated_tmux_env(tmp_path)
+    home = pathlib.Path(env["HOME"])
+    wrapper = _copy_restore_fixture(home)
+    resurrect_dir = tmp_path / "resurrect"
+    resurrect_dir.mkdir()
+    (resurrect_dir / "last").write_text("", encoding="utf-8")
+    subprocess.run(
+        ["tmux", "-f", "/dev/null", "new-session", "-d", "-s", "boot"],
+        env=env,
+        capture_output=True,
+        timeout=10,
+        check=False,
+    )
+    subprocess.run(
+        ["tmux", "set-option", "-g", "@resurrect-dir", str(resurrect_dir)],
+        env=env,
+        capture_output=True,
+        timeout=10,
+        check=False,
+    )
+    child_pid_file = tmp_path / "child.pid"
+    fake = tmp_path / "fake-restore.sh"
+    fake.write_text(
+        '#!/usr/bin/env bash\nsleep 30 &\necho $! > "$CHILD_PID_FILE"\nwait\n',
+        encoding="utf-8",
+    )
+    run_env = dict(env)
+    run_env["WEB_SHELL_RESURRECT_RESTORE_SCRIPT"] = str(fake)
+    run_env["WEB_SHELL_RESTORE_TIMEOUT"] = "2"
+    run_env["CHILD_PID_FILE"] = str(child_pid_file)
+    start = time.monotonic()
+    res = subprocess.run(
+        ["bash", str(wrapper)],
+        env=run_env,
+        capture_output=True,
+        text=True,
+        timeout=6,
+        check=False,
+    )
+    elapsed = time.monotonic() - start
+    assert res.returncode == 0, res.stderr
+    assert elapsed < 6, f"wrapper took {elapsed:.1f}s"
+    child_pid = int(child_pid_file.read_text(encoding="utf-8").strip())
+    for _ in range(20):
+        try:
+            os.kill(child_pid, 0)
+        except ProcessLookupError:
+            break
+        time.sleep(0.1)
+    else:
+        pytest.fail(f"orphan restore child {child_pid} survived the wrapper timeout")
+    subprocess.run(
+        ["tmux", "kill-server"], env=env, capture_output=True, timeout=10, check=False
+    )
+
+
+def test_sidebar_js_has_no_literal_closing_script_tag() -> None:
+    """The sidebar is injected inline, so it must never contain a literal closing script tag."""
+    text = (REPO_ROOT / "scripts" / "web-shell-sidebar.js").read_text(encoding="utf-8")
+    assert "</script" not in text.lower()
+
+
+def test_sidebar_js_bans_innerhtml() -> None:
+    """Rendering must go through textContent/createElement, never innerHTML (XSS law)."""
+    text = (REPO_ROOT / "scripts" / "web-shell-sidebar.js").read_text(encoding="utf-8")
+    assert ".innerHTML" not in text
+
+
+def test_sidebar_helpers_and_dom_runtime_node_matrix() -> None:
+    """Sidebar helpers, OSC 2 parsing, and the Graphite Desk 4-state UI behave in a fake DOM."""
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    node_script = r"""
+const vm = require("vm");
+const fs = require("fs");
+const assert = require("assert");
+const sandbox = {
+  module: { exports: {} }, exports: {}, console, Buffer, TextDecoder, Uint8Array,
+  setTimeout, atob: (s) => Buffer.from(s, "base64").toString("binary"),
+};
+sandbox.globalThis = sandbox;
+vm.createContext(sandbox);
+vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), sandbox);
+const {
+  SENTINEL_PREFIX, MAX_TITLE_BYTES, parseSessionTitle, createOsc2SessionParser,
+  validateNewSessionName, buildSessionUrl, installSidebarLayer,
+} = sandbox.module.exports;
+
+const b64 = (obj) => Buffer.from(JSON.stringify(obj), "utf8").toString("base64");
+const titleOf = (obj) => SENTINEL_PREFIX + b64(obj);
+
+// --- parseSessionTitle: happy, malformed, non-sentinel, oversize, filtering, XSS ---
+const valid = { a: "web", s: [{ n: "web", w: 2, t: 1, c: "bash" }, { n: "work", w: 1, t: 0, c: "nvim" }] };
+let parsed = parseSessionTitle(titleOf(valid));
+assert(parsed && parsed.active === "web" && parsed.sessions.length === 2);
+assert.strictEqual(parsed.sessions[1].n, "work");
+assert.strictEqual(parseSessionTitle(SENTINEL_PREFIX + Buffer.from("{not-json").toString("base64")), null);
+assert.strictEqual(parseSessionTitle("bash"), null);
+assert.strictEqual(parseSessionTitle(""), null);
+assert.strictEqual(parseSessionTitle(SENTINEL_PREFIX + "A".repeat(MAX_TITLE_BYTES)), null);
+const filtered = parseSessionTitle(titleOf({ a: "web", s: [{ n: "bad name", w: 1 }, { n: "ok", w: 1 }] }));
+assert.deepStrictEqual(Array.from(filtered.sessions, (s) => s.n), ["ok"]);
+const xss = parseSessionTitle(titleOf({ a: "web", s: [{ n: "web", w: 1, c: "<script>alert(1)</script>" }] }));
+assert.strictEqual(xss.sessions[0].c, "scriptalert1script");
+
+// --- OSC 2 parser across byte boundaries ---
+let got = null;
+const p = createOsc2SessionParser((m) => { got = m; });
+for (const byte of Buffer.from("\x1b]2;" + titleOf(valid) + "\x07", "utf8")) {
+  p.feed(new Uint8Array([byte]));
+}
+assert(got && got.active === "web");
+
+// --- validateNewSessionName / buildSessionUrl ---
+assert.strictEqual(validateNewSessionName("work"), true);
+assert.strictEqual(validateNewSessionName("agent_1"), true);
+for (const bad of ["", "-bad", "a:b", "x".repeat(49)]) {
+  assert.strictEqual(validateNewSessionName(bad), false, bad);
+}
+assert.strictEqual(buildSessionUrl("work"), "/?arg=work");
+assert.strictEqual(buildSessionUrl("a b"), "/?arg=a%20b");
+
+// --- fake DOM ---
+function makeClassList() {
+  const set = new Set();
+  return {
+    add: (c) => set.add(c), remove: (c) => set.delete(c),
+    contains: (c) => set.has(c), toggle: (c) => (set.has(c) ? set.delete(c) : set.add(c)),
+  };
+}
+function makeEl(tag) {
+  const el = {
+    tagName: String(tag).toUpperCase(), id: "", className: "", textContent: "",
+    href: "", type: "", value: "", style: {}, attributes: {}, children: [],
+    parentNode: null, _listeners: {},
+    appendChild(child) { this.children.push(child); child.parentNode = this; return child; },
+    removeChild(child) {
+      const i = this.children.indexOf(child);
+      if (i >= 0) this.children.splice(i, 1);
+      child.parentNode = null;
+      return child;
+    },
+    get firstChild() { return this.children[0] || null; },
+    setAttribute(k, v) { this.attributes[k] = String(v); },
+    getAttribute(k) { return k in this.attributes ? this.attributes[k] : null; },
+    addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
+    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev || {})); },
+  };
+  el.classList = makeClassList();
+  return el;
+}
+function makeDoc() {
+  const body = makeEl("body");
+  const head = makeEl("head");
+  const doc = {
+    body, head, documentElement: makeEl("html"), title: "", _listeners: {},
+    createElement: (t) => makeEl(t),
+    createTextNode: (t) => ({ nodeType: 3, textContent: t }),
+    getElementById(id) {
+      const walk = (el) => {
+        if (el.id === id) return el;
+        for (const child of el.children) {
+          const hit = walk(child);
+          if (hit) return hit;
+        }
+        return null;
+      };
+      return walk(body) || walk(head);
+    },
+    addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
+    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev)); },
+  };
+  return doc;
+}
+function makeTerm() {
+  let osc2 = null;
+  const pastes = [];
+  let fits = 0;
+  let focuses = 0;
+  return {
+    parser: { registerOscHandler: (code, fn) => { if (code === 2) osc2 = fn; } },
+    fit: () => fits++, paste: (t) => pastes.push(t), focus: () => focuses++,
+    _osc2: () => osc2, _pastes: pastes, _fits: () => fits,
+  };
+}
+function makeWin(term, mobile) {
+  return {
+    term,
+    matchMedia: (q) => ({ matches: !!mobile, media: q, addEventListener() {} }),
+    location: {
+      assigned: [],
+      assign(u) { this.assigned.push(u); },
+      reload() { this.reloaded = true; },
+    },
+  };
+}
+function makeStorage() {
+  const map = {};
+  return { getItem: (k) => (k in map ? map[k] : null), setItem: (k, v) => { map[k] = v; } };
+}
+
+// --- desktop: 4-state UI, collapse, paste, form, OSC 2 handler, CSS contract ---
+const doc = makeDoc();
+const term = makeTerm();
+const win = makeWin(term, false);
+const storage = makeStorage();
+const nav = { clipboard: { readText: () => ({ then: (ok) => ok("hello") }) } };
+const c = installSidebarLayer({ document: doc, window: win, navigator: nav, localStorage: storage });
+assert(c);
+// Loading
+assert.strictEqual(c.status.textContent, "Connecting to tmux...");
+// Error / Disconnected
+c.setFailed(true);
+assert.strictEqual(c.status.textContent, "Disconnected");
+assert(doc.getElementById("web-shell-sidebar-reconnect"), "reconnect button missing");
+c.setFailed(false);
+// Empty / single hint
+c.applySessions({ active: "web", sessions: [{ n: "web", w: 1, t: 1, c: "bash" }] });
+assert.strictEqual(c.status.textContent, "Only one session");
+// Success
+c.applySessions({ active: "web", sessions: [{ n: "web", w: 2, t: 1, c: "bash" }, { n: "work", w: 1, t: 0, c: "nvim" }] });
+const rows = c.list.children;
+assert.strictEqual(rows.length, 2);
+assert.strictEqual(rows[0].getAttribute("aria-current"), "page");
+assert.strictEqual(rows[1].getAttribute("aria-current"), null);
+assert.strictEqual(rows[1].href, "/?arg=work");
+// XSS stays text
+c.applySessions({ active: "web", sessions: [{ n: "web", w: 1, c: "scriptalert1script" }] });
+const meta = c.list.children[0].children[1];
+assert.strictEqual(meta.children.length, 0);
+assert.strictEqual(meta.textContent, "1 window | scriptalert1script");
+// Collapse / expand with fit + persisted state
+const container = makeEl("div");
+container.id = "terminal-container";
+doc.body.appendChild(container);
+c.toggleCollapse();
+assert.strictEqual(storage.getItem("web-shell-sidebar-collapsed"), "1");
+assert.strictEqual(container.style.marginLeft, "0px");
+assert(term._fits() > 0);
+c.toggleCollapse();
+assert.strictEqual(storage.getItem("web-shell-sidebar-collapsed"), "0");
+assert.strictEqual(container.style.marginLeft, "260px");
+assert.strictEqual(container.style.width, "calc(100% - 260px)");
+// Paste button
+doc.getElementById("web-shell-sidebar-paste").dispatch("click");
+assert.deepStrictEqual(term._pastes, ["hello"]);
+// New session form validation
+const input = c.input;
+const form = doc.getElementById("web-shell-new-session-form");
+let prevented = 0;
+input.value = "bad name";
+form.dispatch("submit", { preventDefault: () => prevented++ });
+assert.strictEqual(prevented, 1);
+assert.strictEqual(input.getAttribute("aria-invalid"), "true");
+input.value = "worksess";
+form.dispatch("submit", { preventDefault: () => prevented++ });
+assert.deepStrictEqual(win.location.assigned, ["/?arg=worksess"]);
+// OSC 2 handler: ours consumed, normal titles untouched
+const osc2 = term._osc2();
+assert.strictEqual(typeof osc2, "function");
+assert.strictEqual(osc2("normal title"), false);
+assert.strictEqual(osc2(titleOf({ a: "work", s: [{ n: "work", w: 1 }] })), true);
+assert.strictEqual(doc.title, "work \u2014 Web Shell");
+// CSS contract: DESIGN.md tokens plus responsive/reduced-motion rules
+const css = doc.getElementById("web-shell-sidebar-style").textContent;
+for (const token of ["#0B0E14", "#141A23", "#1B2430", "#263141", "#E6EBF2", "#8C99AB", "#5EEAD4", "260px", "min(85vw,300px)", "rgba(4,7,12,0.72)", "prefers-reduced-motion", "border-left:2px solid #5EEAD4", "min-height:44px", "min-height:40px"]) {
+  assert(css.includes(token), "missing CSS token: " + token);
+}
+
+// --- mobile drawer: open, backdrop, Escape close ---
+const doc2 = makeDoc();
+const term2 = makeTerm();
+const win2 = makeWin(term2, true);
+const c2 = installSidebarLayer({ document: doc2, window: win2, navigator: nav, localStorage: makeStorage() });
+assert.strictEqual(c2.isDrawer, true);
+assert(doc2.body.classList.contains("clws-drawer"));
+doc2.getElementById("web-shell-sidebar-open").dispatch("click");
+assert(c2.root.classList.contains("clws-open"));
+assert(doc2.getElementById("web-shell-sidebar-backdrop").classList.contains("clws-open"));
+doc2.dispatch("keydown", { key: "Escape" });
+assert(!c2.root.classList.contains("clws-open"));
+console.log("SIDEBAR_MATRIX_OK");
+"""
+    res = subprocess.run(
+        [
+            "node",
+            "-e",
+            node_script,
+            str(REPO_ROOT / "scripts" / "web-shell-sidebar.js"),
+        ],
+        capture_output=True,
+        text=True,
+        timeout=30,
+        check=False,
+    )
+    assert res.returncode == 0, res.stderr
+    assert "SIDEBAR_MATRIX_OK" in res.stdout
+
+
+def test_sidebar_toggle_changes_cache_key_and_omits_script(
+    tmp_path: pathlib.Path,
+) -> None:
+    """WEB_SHELL_SIDEBAR=0 removes the sidebar script and yields a distinct cached index."""
+    on_dir = tmp_path / "on"
+    off_dir = tmp_path / "off"
+    on_dir.mkdir()
+    off_dir.mkdir()
+    _argv_on, html_on, _res_on = _launch_with_stub(on_dir)
+    _argv_off, html_off, _res_off = _launch_with_stub(
+        off_dir, extra_overrides={"WEB_SHELL_SIDEBAR": "0"}
+    )
+    assert '<script id="web-shell-sidebar">' in html_on
+    assert '<script id="web-shell-sidebar">' not in html_off
+    on_index = next((on_dir / "cache" / "web-shell").glob("index-*.html")).name
+    off_index = next((off_dir / "cache" / "web-shell").glob("index-*.html")).name
+    assert on_index != off_index, "sidebar toggle must change the cache key"
+
+
+def test_sidebar_head_load_and_three_script_websocket_chain() -> None:
+    """Head-load DOMContentLoaded mount and the 3-script WebSocket/OSC chain survive desktop and mobile."""
+    if not shutil.which("node"):
+        pytest.skip("node not available")
+    node_script = r"""
+const vm = require("vm");
+const fs = require("fs");
+const assert = require("assert");
+
+function makeClassList(owner) {
+  const set = new Set();
+  return {
+    add: (c) => { set.add(c); sync(); },
+    remove: (c) => { set.delete(c); sync(); },
+    contains: (c) => set.has(c),
+    toggle: (c) => { if (set.has(c)) { set.delete(c); } else { set.add(c); } sync(); },
+  };
+  function sync() {
+    owner.className = Array.from(set).join(" ");
+  }
+}
+function makeEl(tag) {
+  const el = {
+    tagName: String(tag).toUpperCase(), id: "", className: "", textContent: "",
+    href: "", type: "", value: "", style: {}, attributes: {}, children: [],
+    parentNode: null, _listeners: {},
+    appendChild(child) { this.children.push(child); child.parentNode = this; return child; },
+    removeChild(child) {
+      const i = this.children.indexOf(child);
+      if (i >= 0) this.children.splice(i, 1);
+      child.parentNode = null;
+      return child;
+    },
+    get firstChild() { return this.children[0] || null; },
+    setAttribute(k, v) { this.attributes[k] = String(v); },
+    getAttribute(k) { return k in this.attributes ? this.attributes[k] : null; },
+    addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
+    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev || {})); },
+  };
+  el.classList = makeClassList(el);
+  return el;
+}
+function walk(el, id) {
+  if (!el) return null;
+  if (el.id === id) return el;
+  for (const child of (el.children || [])) {
+    const hit = walk(child, id);
+    if (hit) return hit;
+  }
+  return null;
+}
+function makeDoc(opts) {
+  const doc = {
+    head: makeEl("head"),
+    body: opts.body === null ? null : (opts.body || makeEl("body")),
+    readyState: opts.readyState || "loading",
+    title: "",
+    _listeners: {},
+    defaultView: null,
+    createElement: (t) => makeEl(t),
+    createTextNode: (t) => ({ nodeType: 3, textContent: t }),
+    getElementById(id) {
+      return walk(this.body, id) || walk(this.head, id);
+    },
+    addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
+    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev || {})); },
+  };
+  return doc;
+}
+function makeStorage() {
+  const map = {};
+  return { getItem: (k) => (k in map ? map[k] : null), setItem: (k, v) => { map[k] = v; } };
+}
+function makeTerm() {
+  const handlers = {};
+  let fits = 0;
+  let focusCount = 0;
+  const pastes = [];
+  return {
+    parser: {
+      registerOscHandler: (code, fn) => { handlers[code] = fn; },
+    },
+    fit: () => { fits++; },
+    focus: () => { focusCount++; },
+    paste: (t) => { pastes.push(t); },
+    _handlers: handlers,
+    _fits: () => fits,
+    _focusCount: () => focusCount,
+    _pastes: pastes,
+  };
+}
+function makeSocket() {
+  return {
+    readyState: 1,
+    binaryType: "",
+    sent: [],
+    _listeners: {},
+    addEventListener(type, fn) { (this._listeners[type] = this._listeners[type] || []).push(fn); },
+    dispatch(type, ev) { (this._listeners[type] || []).forEach((fn) => fn(ev || {})); },
+    send(data) { this.sent.push(data); },
+    close() {},
+  };
+}
+
+function runCase(opts) {
+  const doc = makeDoc({ readyState: "loading", body: null });
+  const term = makeTerm();
+  let wins = 0;
+  const win = {
+    document: doc,
+    term: null,
+    WebSocket: null,
+    localStorage: makeStorage(),
+    navigator: { clipboard: { readText: () => ({ then: (ok) => ok("clip") }) }, platform: "Linux" },
+    matchMedia: (q) => {
+      if (q === "(max-width: 859px)") return { matches: !!opts.mobile, media: q, addEventListener() {} };
+      if (q === "(max-width: 520px)") return { matches: !!opts.mobile, media: q, addEventListener() {} };
+      return { matches: false, media: q, addEventListener() {} };
+    },
+    innerWidth: opts.width,
+    innerHeight: opts.height,
+    visualViewport: null,
+    setTimeout,
+    clearTimeout,
+    requestAnimationFrame: (cb) => cb(),
+    screen: { wakeLock: null },
+    console,
+    atob: (s) => Buffer.from(s, "base64").toString("binary"),
+  };
+  // Native WebSocket must expose exact static readyState constants.
+  function NativeWS(url, proto) {
+    const s = makeSocket();
+    s.url = url;
+    s.protocol = proto;
+    NativeWS._last = s;
+    return s;
+  }
+  NativeWS.CONNECTING = 0;
+  NativeWS.OPEN = 1;
+  NativeWS.CLOSING = 2;
+  NativeWS.CLOSED = 3;
+  win.WebSocket = NativeWS;
+
+  const sandbox = {
+    window: win,
+    document: doc,
+    navigator: win.navigator,
+    localStorage: win.localStorage,
+    WebSocket: win.WebSocket,
+    screen: win.screen,
+    console,
+    setTimeout,
+    clearTimeout,
+    requestAnimationFrame: win.requestAnimationFrame,
+    atob: win.atob,
+    Buffer,
+    TextDecoder,
+    Uint8Array,
+    ArrayBuffer,
+    Blob: typeof Blob !== "undefined" ? Blob : class FakeBlob {
+      constructor(parts) { this.parts = parts || []; }
+      arrayBuffer() { return Promise.resolve(Buffer.concat(this.parts.map((p) => Buffer.from(p)))); }
+    },
+    btoa: (s) => Buffer.from(s, "binary").toString("base64"),
+    globalThis: null,
+  };
+  sandbox.globalThis = sandbox;
+  sandbox.self = sandbox;
+  doc.defaultView = sandbox;
+
+  // Load in exact production order while in <head>.
+  vm.createContext(sandbox);
+  const osc52Src = fs.readFileSync(process.argv[1], "utf8");
+  const sidebarSrc = fs.readFileSync(process.argv[2], "utf8");
+  const mobileSrc = fs.readFileSync(process.argv[3], "utf8");
+  vm.runInContext(osc52Src, sandbox, { filename: "web-shell-osc52.js" });
+  vm.runInContext(sidebarSrc, sandbox, { filename: "web-shell-sidebar.js" });
+  vm.runInContext(mobileSrc, sandbox, { filename: "web-shell-mobile.js" });
+
+  // Static constants must survive proxy wrapping.
+  assert.strictEqual(sandbox.window.WebSocket.CONNECTING, 0);
+  assert.strictEqual(sandbox.window.WebSocket.OPEN, 1);
+  assert.strictEqual(sandbox.window.WebSocket.CLOSING, 2);
+  assert.strictEqual(sandbox.window.WebSocket.CLOSED, 3);
+
+  // 0-arg, 1-arg, and 2-arg construction arity preserved.
+  const ws0 = new sandbox.window.WebSocket();
+  assert.strictEqual(ws0.url, undefined);
+  const ws1 = new sandbox.window.WebSocket("ws://127.0.0.1:7681/ws");
+  assert.strictEqual(ws1.url, "ws://127.0.0.1:7681/ws");
+  const ws2 = new sandbox.window.WebSocket("ws://127.0.0.1:7681/ws", ["tty"]);
+  assert.strictEqual(ws2.url, "ws://127.0.0.1:7681/ws");
+
+  // Mount DOM after head-load.
+  doc.body = makeEl("body");
+  const termContainer = makeEl("div");
+  termContainer.id = "terminal-container";
+  termContainer.style = { marginLeft: "", width: "" };
+  doc.body.appendChild(termContainer);
+  doc.readyState = "interactive";
+  doc.dispatch("DOMContentLoaded");
+
+  const sidebar = doc.getElementById("web-shell-sidebar");
+  const openBtn = doc.getElementById("web-shell-sidebar-open");
+  assert(sidebar, "sidebar must mount");
+  assert(openBtn, "open button must mount");
+  assert(sidebar.parentNode === doc.body, "sidebar must be in body");
+
+  if (!opts.mobile) {
+    // Initial desktop layout.
+    assert.strictEqual(termContainer.style.marginLeft, "260px");
+    assert.strictEqual(termContainer.style.width, "calc(100% - 260px)");
+    assert.strictEqual(doc.body.classList.contains("clws-collapsed"), false);
+    assert.strictEqual(sidebar.getAttribute("aria-hidden"), "false");
+
+    // Publishing term after mount should trigger refit.
+    sandbox.window.term = term;
+    win.term = term;
+    let tries = 0;
+    while (term._fits() === 0 && tries++ < 100) {
+      // allow polling timers if any ran synchronously in this VM
+    }
+    // Give the poll a moment by re-calling the controller path through DOM mutation already done.
+    // In this VM setTimeout is real; poll may fire later, so force a small sync window.
+  } else {
+    assert.strictEqual(doc.body.classList.contains("clws-drawer"), true);
+    assert.strictEqual(termContainer.style.marginLeft, "0px");
+  }
+
+  // Publish term and let poll attach.
+  sandbox.window.term = term;
+  win.term = term;
+  // Manually tick the OSC poll by re-running the attach on the exposed controller when present.
+  if (sandbox.window.__webShellSidebarController && typeof sandbox.window.__webShellSidebarController.attachOscHandler === "function") {
+    sandbox.window.__webShellSidebarController.attachOscHandler();
+  }
+
+  if (!opts.mobile) {
+    assert(term._fits() >= 1, "desktop fit must have been called");
+    const collapse = doc.getElementById("web-shell-sidebar-collapse");
+    collapse.dispatch("click", { preventDefault() {} });
+    assert.strictEqual(doc.body.classList.contains("clws-collapsed"), true);
+    assert.strictEqual(sidebar.getAttribute("aria-hidden"), "true");
+    assert.strictEqual(termContainer.style.marginLeft, "0px");
+    assert.strictEqual(termContainer.style.width, "100%");
+    assert.strictEqual(win.localStorage.getItem("web-shell-sidebar-collapsed"), "1");
+
+    openBtn.dispatch("click", { preventDefault() {} });
+    assert.strictEqual(doc.body.classList.contains("clws-collapsed"), false);
+    assert.strictEqual(sidebar.getAttribute("aria-hidden"), "false");
+    assert.strictEqual(termContainer.style.marginLeft, "260px");
+
+    // CSS contract
+    const style = doc.getElementById("web-shell-sidebar-style");
+    assert(style && style.textContent.includes("body.clws-collapsed #web-shell-sidebar"));
+    assert(style.textContent.includes("#web-shell-sidebar-open"));
+    assert(style.textContent.includes("top:8px"));
+    assert(style.textContent.includes("right:12px"));
+  }
+
+  // Close event drives disconnected state automatically.
+  ws2.dispatch("close", {});
+  const status = doc.getElementById("web-shell-sidebar-status");
+  assert.strictEqual(status.textContent, "Disconnected");
+  assert(doc.getElementById("web-shell-sidebar-reconnect"), "reconnect button expected");
+
+  // Valid OSC 0 binary frame recovers the sidebar.
+  const payload = Buffer.from(JSON.stringify({ a: "web", s: [{ n: "web", w: 2, t: 1, c: "bash" }] }), "utf8").toString("base64");
+  const frame = Buffer.concat([Buffer.from([0x30]), Buffer.from("\x1b]0;__CLWS_SESSIONS_V1__:" + payload + "\x07", "utf8")]);
+  ws2.dispatch("message", { data: frame });
+  // If Blob path exists, also ensure ArrayBuffer works.
+  const ab = frame.buffer.slice(frame.byteOffset, frame.byteOffset + frame.byteLength);
+  ws2.dispatch("message", { data: ab });
+  assert.notStrictEqual(status.textContent, "Disconnected");
+
+  // Re-executing sidebar script is a no-op.
+  vm.runInContext(sidebarSrc, sandbox, { filename: "web-shell-sidebar.js" });
+  assert.strictEqual(sandbox.window.__webShellSidebarInstalled, true);
+  let sidebarCount = 0;
+  for (const child of doc.body.children) {
+    if (child.id === "web-shell-sidebar") sidebarCount++;
+  }
+  assert.strictEqual(sidebarCount, 1);
+
+  return { ok: true };
+}
+
+runCase({ mobile: false, width: 1280, height: 800 });
+runCase({ mobile: true, width: 390, height: 844 });
+console.log("SIDEBAR_HEAD_CHAIN_OK");
+"""
+    res = subprocess.run(
+        [
+            "node",
+            "-e",
+            node_script,
+            str(REPO_ROOT / "scripts" / "web-shell-osc52.js"),
+            str(REPO_ROOT / "scripts" / "web-shell-sidebar.js"),
+            str(REPO_ROOT / "scripts" / "web-shell-mobile.js"),
+        ],
+        capture_output=True,
+        text=True,
+        timeout=60,
+        check=False,
+    )
+    assert res.returncode == 0, f"stdout={res.stdout}\nstderr={res.stderr}"
+    assert "SIDEBAR_HEAD_CHAIN_OK" in res.stdout
+
+
+def test_tmux_attach_url_arg_validation() -> None:
+    """--tmux-attach accepts at most two names and rejects unsafe or overlong ones."""
+    env = os.environ.copy()
+    for key in [key for key in env if key.startswith("WEB_SHELL_")]:
+        env.pop(key)
+    env["WEB_SHELL_CREDENTIAL"] = "user:strongpass1"
+    cases = (
+        ["--tmux-attach", "web", "extra1", "extra2"],
+        ["--tmux-attach", "web", "-evil"],
+        ["--tmux-attach", "web", "a:b"],
+        ["--tmux-attach", "web", "x" * 49],
+    )
+    for args in cases:
+        res = subprocess.run(
+            [BASH, str(LAUNCHER), *args],
+            env=env,
+            capture_output=True,
+            text=True,
+            timeout=10,
+            check=False,
+        )
+        assert res.returncode == 2, (args, res.returncode, res.stderr)
+
+
+def test_tmux_attach_url_arg_routes_to_target_and_sessions_title(
+    tmp_path: pathlib.Path,
+) -> None:
+    """A url-arg session attaches the target (not the default) and the title serializer lists both."""
+    env = _isolated_tmux_env(tmp_path)
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    try:
+        subprocess.run(
+            ["tmux", "new-session", "-d", "-s", "web"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        subprocess.run(
+            ["tmux", "set-option", "-g", "mouse", "off"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        proc, master = _spawn_attach(env, "web", ("work",))
+        procs.append(proc)
+        masters.append(master)
+        time.sleep(1.5)
+        names = _tmux(env, "list-sessions", "-F", "#{session_name}").stdout.split()
+        assert "web" in names and "work" in names, names
+        assert _tmux(env, "show-options", "-g", "-v", "mouse").stdout.strip() == "off"
+        assert (
+            _tmux(env, "show-options", "-t", "=web:", "-v", "mouse").stdout.strip()
+            == ""
+        )
+        assert (
+            _tmux(env, "show-options", "-t", "=work:", "-v", "mouse").stdout.strip()
+            == "on"
+        )
+
+        title_res = subprocess.run(
+            [BASH, str(LAUNCHER), "--tmux-sessions-title", "work"],
+            env=env,
+            capture_output=True,
+            text=True,
+            timeout=15,
+            check=False,
+        )
+        assert title_res.returncode == 0, title_res.stderr
+        assert title_res.stdout.startswith("__CLWS_SESSIONS_V1__:")
+        payload = json.loads(
+            base64.b64decode(title_res.stdout.strip().split(":", 1)[1])
+        )
+        assert payload["a"] == "work"
+        by_name = {item["n"]: item for item in payload["s"]}
+        assert {"web", "work"} <= set(by_name), by_name
+        assert by_name["work"]["w"] >= 1
+        for item in payload["s"]:
+            assert re.fullmatch(r"[A-Za-z0-9._+-]{0,24}", item["c"]), item
+    finally:
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
+
+
+def test_tmux_tui_ergonomics_extended_keys_history_and_bash_enter(
+    tmp_path: pathlib.Path,
+) -> None:
+    """extended-keys csi-u, a 50000 history limit, idempotent features, and no bash garbage on Shift+Enter."""
+    env = _isolated_tmux_env(tmp_path)
+    procs: list[subprocess.Popen[bytes]] = []
+    masters: list[int] = []
+    try:
+        first, first_master = _spawn_attach(env, "tuiergo")
+        procs.append(first)
+        masters.append(first_master)
+        time.sleep(1.5)
+        assert (
+            _tmux(env, "show-options", "-g", "-v", "history-limit").stdout.strip()
+            == "50000"
+        )
+        assert (
+            _tmux(env, "show-options", "-s", "-v", "extended-keys").stdout.strip()
+            == "on"
+        )
+        assert (
+            _tmux(
+                env, "show-options", "-s", "-v", "extended-keys-format"
+            ).stdout.strip()
+            == "csi-u"
+        )
+        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
+        assert features.count("xterm*:clipboard") == 1, features
+        assert features.count("xterm*:extkeys") == 1, features
+
+        second, second_master = _spawn_attach(env, "tuiergo")
+        procs.append(second)
+        masters.append(second_master)
+        time.sleep(1.0)
+        features = _tmux(env, "show-options", "-s", "-v", "terminal-features").stdout
+        assert features.count("xterm*:clipboard") == 1, features
+        assert features.count("xterm*:extkeys") == 1, features
+
+        # Feed the CSI u Shift+Enter exactly as the browser would, through the client pty.
+        os.write(masters[0], b"\x1b[13;2u")
+        time.sleep(0.5)
+        pane = _tmux(env, "capture-pane", "-p", "-J", "-t", "=tuiergo:").stdout
+        assert "13;2u" not in pane, "bash echoed the CSI u sequence as literal garbage"
+    finally:
+        subprocess.run(
+            ["tmux", "kill-server"],
+            env=env,
+            capture_output=True,
+            timeout=10,
+            check=False,
+        )
+        _terminate(procs, masters)
```
<!-- END_GIT_DIFF -->
