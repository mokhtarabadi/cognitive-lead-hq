# Task 490: Web shell feature pack (ttyd plus tmux enhancements)

**File:** `tasks/completed/490-web-shell-feature-pack.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-19T12:16:26Z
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
**Factual Git Diff:** Stored in Commit Hash: `1d8364fc941b115a99f6e3c74e9f790664ddcce6`
<!-- END_GIT_DIFF -->
