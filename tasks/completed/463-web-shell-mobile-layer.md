# Task 463: Web shell mobile layer for ttyd plus tmux

**File:** `tasks/qa/463-web-shell-mobile-layer.md`
**Source:** manager
**Type:** improvement
**Status:** in-progress
**Submitted:** 2026-12-12T14:07:20Z
**Started:** 2026-12-12T14:07:03Z

## Goal

Make the existing ttyd plus tmux web shell mobile friendly without replacing the backend: coarse-pointer auto font, a touch key toolbar, and a wake lock, while the desktop fine-pointer page stays unchanged.

## Manager's Notes

Manager asked for a better mobile-friendly solution or a mobile-friendly version of the current setup, then chose the "Keep ttyd, add mobile layer" path and approved the three-step plan (bridge script, launcher injection, tests plus docs) explicitly. A separate `web-mobile` tmux session was offered as optional, documented as a recipe in `docs/web-shell.md`, and not installed. HTTPS through cloudflared is still required for OSC 52 clipboard copy on the phone. A real-device smoke check on the Manager's phone is still pending and outside Hands evidence.

## Local TODOs

- [x] Probe the ttyd WebSocket INPUT frame format against a throwaway loopback ttyd
- [x] Add `scripts/web-shell-mobile.js` (auto font, touch toolbar, wake lock)
- [x] Inject both scripts in `scripts/web-shell.sh` with a combined cache key
- [x] Add mobile tests and run the full web-shell suite green
- [x] Sync `docs/web-shell.md`, `scripts/README.md`, `scripts/DECISIONS.md` (ADR-008), and `CHANGELOG.md`
- [x] Restart the live service and verify 401/200, injection order, and a WebSocket round trip
- [ ] Manager real-device smoke check on the phone browser (pending Manager)
- [x] QA hotfix: orientation font lock, race-safe wake lock, toolbar host guard and focus-preserving tap, plus M1/M2/M3 regression tests (Red-Green, 29 passed)

## Acceptance Criteria

- [x] `scripts/web-shell-mobile.js` activates only on coarse pointers, so a fine-pointer desktop wraps nothing, renders nothing, and resizes nothing
- [x] Auto font returns 12px for phone portrait and 14px for phone landscape, and null for desktop, tablet-class viewports, and invalid input
- [x] Touch toolbar sends only the fixed key table (Esc, Tab, Ctrl-C, Ctrl-D, arrows, PgUp, PgDn, tmux Detach, tmux Copy mode) as ttyd INPUT frames with 44px targets and safe-area padding
- [x] Launcher injects the OSC 52 bridge first and the mobile layer second, hashes ttyd version plus both sources into the cache key, and applies the closing-script-tag guard to both files
- [x] Live service restarted `active` on loopback port 7681 with unauthenticated 401 and authenticated 200, and the served page carries both script ids in order
- [x] A toolbar-style INPUT frame round-trips through the new cached index on a throwaway ttyd (marker echoed by the pty)
- [x] `tests/test_web_shell.py` passes 29 tests via the `rtk test` runner, and bash plus node syntax checks and Prettier on the changed docs are clean
- [x] Docs synced: phone section in `docs/web-shell.md`, `scripts/README.md` bullet, ADR-008 in `scripts/DECISIONS.md`, and the Unreleased entry in `CHANGELOG.md`

## Verification Evidence

### Implementation verification (2026-12-12)

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q
- **Expected result:** all tests pass, exit `0`
- **Actual result:** `27 passed in 2.79s`. Note: the first attempt with the system `python3` failed exit `1` with `No module named pytest` on this host, so the suite ran through the project venv python instead of hiding the miss; no test code changed for that.
- **Exit code:** 0

- **Test command:** bash -n scripts/web-shell.sh, node --check scripts/web-shell-mobile.js, plus a node helper smoke check (font rules and frame building)
- **Expected result:** both syntax checks silent, smoke output `12 14 null null`, frame `"0\\u0002d"`, key ids `esc,tab,ctrlc,ctrld,up,down,right,left,pgup,pgdn,tmux-detach,tmux-copy`
- **Actual result:** `BASH_OK`, `NODE_CHECK_OK`, smoke output exactly as expected
- **Exit code:** 0

- **Test command:** node /tmp/opencode/probe_ttyd_ws.mjs (throwaway loopback ttyd running bash, WebSocket subprotocol `tty`, bare JSON handshake, then INPUT frames)
- **Expected result:** marker echoed for both the binary frame (first byte `0x30`) and the text frame (`"0"` prefix)
- **Actual result:** `RESULT {"binaryFrame":true,"textFrame":true}`; the probe also found that the bundled client connects with subprotocol `tty` and sends a bare `{AuthToken, columns, rows}` JSON first frame, without which the server stays silent
- **Exit code:** 0

- **Test command:** systemctl --user restart web-shell.service, poll until listening, then python3 /tmp/opencode/verify_live_index.py (reads the 0600 env file, prints only statuses and counts)
- **Expected result:** service `active`, unauthenticated `401`, authenticated `200`, both script ids present once with mobile after OSC 52
- **Actual result:** `{"unauth_status": 401, "auth_status": 200, "osc52_id_count": 1, "mobile_id_count": 1, "mobile_after_osc52": true, "mobile_bar_refs": 2, "mobile_font_helper_refs": 4}`; listening on `127.0.0.1:7681`
- **Exit code:** 0

- **Test command:** node /tmp/opencode/probe_live_index_ws.mjs (throwaway ttyd serving the new cached index with a bash child, Ctrl-C frame then echo marker frame)
- **Expected result:** `{"bothScripts":true,"orderOk":true,"markerSeen":true}`
- **Actual result:** `RESULT {"indexFile":"index-083b9dcb1a0b0868.html","bothScripts":true,"orderOk":true,"markerSeen":true}`
- **Exit code:** 0

- **Test command:** npx --no-install prettier --check docs/web-shell.md scripts/README.md scripts/DECISIONS.md CHANGELOG.md
- **Expected result:** `All matched files use Prettier code style!`
- **Actual result:** clean, exit `0`
- **Exit code:** 0

### QA hotfix verification (2026-12-12, external Brain QA round, TDD Red-Green)

- **Red run (before any `scripts/web-shell-mobile.js` edit):** `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q` exited `1` with `2 failed, 27 passed`. The two failures were the intended ones: the expanded helper matrix returned `14` where the portrait-orientation case expects `12`, and the new browser-runtime matrix failed on the missing `touch-action:manipulation` button style. The missing-mobile-script launcher test already passed because the launcher guard existed.
- **Test command:** node --check scripts/web-shell-mobile.js
- **Expected result:** silent, exit `0`
- **Actual result:** silent, `node_check_exit=0`; a companion grep for the literal closing script tag in the bridge returned count `0`
- **Exit code:** 0

- **Test command:** bash -n scripts/web-shell.sh
- **Expected result:** silent, exit `0`
- **Actual result:** silent, `bash_n_exit=0`
- **Exit code:** 0

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q
- **Expected result:** all tests pass, exit `0`, `29 passed`
- **Actual result:** `29 passed in 3.02s`
- **Exit code:** 0

- **Test command:** npx --no-install prettier --check docs/web-shell.md scripts/README.md scripts/DECISIONS.md CHANGELOG.md
- **Expected result:** `All matched files use Prettier code style!`
- **Actual result:** `All matched files use Prettier code style!`, `prettier_exit=0`
- **Exit code:** 0

- **Test command:** systemctl --user restart web-shell.service, poll until listening, then the credential-safe live verify script (unauthenticated plus authenticated GET, prints only statuses and counts)
- **Expected result:** service `active`, unauthenticated `401`, authenticated `200`, both script ids present once with mobile after OSC 52, on the rebuilt cached index
- **Actual result:** `active`, `{"unauth_status": 401, "auth_status": 200, "osc52_id_count": 1, "mobile_id_count": 1, "mobile_after_osc52": true, "mobile_bar_refs": 3, "mobile_font_helper_refs": 4}`
- **Exit code:** 0

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** The toolbar INPUT frame or the terminal-host shrink assumes a ttyd DOM shape; if either is wrong on a future ttyd upgrade, the toolbar may fail or overlay the prompt, while the terminal and OSC 52 copy path stay untouched. Font changes on rotation are debounced to avoid resize loops.
- **Rollback plan:** Remove the mobile injection and cache-key input from `scripts/web-shell.sh`, delete `scripts/web-shell-mobile.js` and its tests, restart the service, and drop ADR-008; the cached index rebuilds itself on the old key inputs.

---

## Execution Log & Reasoning

- Manager input (corrected and logged, never silent): "did you know better soulation for this setup that mobile firednly? or can we make this setup mobile frednyl? how?" Corrections: `soulation` to `solution`, `firednly` and `frednyl` to `friendly`. Clarity was 3/5 (intent identifiable, the mobile pain point and target scope were not), so one narrowing direction choice was put to the Manager. The Manager picked "Keep ttyd, add mobile layer (Recommended)" over a native SSH app and a Wetty replacement, then approved the written three-step plan.
- Assumption A1: "make task ready for manual brain" means a Kanban task record of this already-implemented, already-live change, prepared for external-Brain QA review in Manual Mode, rather than a new execution order for work that is done. Recorded here because the Manager can correct it cheaply.
- Grounding before code: read `docs/web-shell.md`, `scripts/web-shell.sh`, `scripts/web-shell-osc52.js`, `services/web-shell.service`, and the sibling folder docs; live probes showed the installed unit identical to the repo copy, the service active and enabled, loopback-only listening with unauthenticated 401, tmux mouse off, a 131-column desktop window, and the cached frontend exposing `window.term` with a `fit()` helper attached.
- Protocol discovery (cost the probe several runs, recorded so QA does not repeat it): the bundled ttyd client connects with WebSocket subprotocol `tty` and its first frame is a bare JSON `{AuthToken, columns, rows}` handshake with no command byte. Without that handshake the server establishes the socket but sends nothing. After the handshake, both a binary INPUT frame (first byte `0x30`) and a text frame (`"0"` prefix) round-trip to the pty. The browser bridge therefore sends text frames built by `buildInputFrame`, and the live-index probe re-verified the same path against the newly injected index.
- Design: the mobile script mirrors the OSC 52 bridge structure (pure Node-testable helpers plus a guarded browser install). It wraps `window.WebSocket` after the OSC 52 proxy only to capture the live socket, polls up to five seconds for `window.term`, sets `options.fontSize` and calls `fit()` (which re-sends the size to tmux), and shrinks the terminal host by the toolbar height behind a try/catch so an unknown future DOM shape degrades to overlay-only. Tmux combos are single taps (prefix byte plus key in one frame) because a two-tap prefix would race the tmux prefix timeout on touch.
- Launcher: both sources are read, both pass the closing-tag guard, the cache key hashes version plus both sources, and the two script blocks inject before `</head>` in OSC 52 then mobile order. No exec-line change was needed because `-t fontSize` remains the desktop default and the mobile layer overrides it on phones only.
- Scope discipline: the optional separate `web-mobile` session was documented as a recipe and deliberately not installed, since the Manager approved it as optional. No task file existed during implementation (ad-hoc approved plan); this file records that work now.
- Files changed: `scripts/web-shell-mobile.js` (new), `scripts/web-shell.sh`, `tests/test_web_shell.py`, `docs/web-shell.md`, `scripts/README.md`, `scripts/DECISIONS.md`, `CHANGELOG.md`.
- ZAC: nothing was staged or committed during implementation. Staging happens only through the QA transition for this task.
- Open item: the Manager real-device smoke check (font feel, toolbar reach, iOS Safari wake lock behavior) cannot be evidenced from this host and stays unchecked above.

### QA hotfix round (2026-12-12, external Brain QA findings F1-F4 plus test gaps M1-M3)

- TDD order was followed: the tests were widened first and run red before any bridge edit. The red run failed exactly where intended: the portrait-with-virtual-keyboard case returned the landscape size (`14` actual against `12` expected) because orientation was inferred from `width < height` alone, and the browser-runtime matrix failed on the missing `touch-action:manipulation` button style. The missing-mobile-script launcher test passed already in red, because the launcher readability guard from the first round already fails closed; it stays as a regression guard.
- Fix F1 (orientation font lock): added `detectScreenOrientation()` reading the Screen Orientation API type prefix (`portrait*` or `landscape*`) with the legacy `window.orientation` fallback (absolute 90 is landscape), and made `fontSizeForViewport` honor an explicit `orientation` field after the coarse, dimension, and phone-ceiling checks. `applyFontSize` now passes the detected orientation, so a portrait phone with the soft keyboard open (390x340) keeps 12px instead of flipping to landscape sizing. The widened helper matrix also locks the 520/521 short-side boundary, the square viewport, and fuzz inputs (negative, NaN, Infinity, non-boolean coarse) to null where required.
- Fix F2 (wake-lock races): added a `wakeLockPending` flag so duplicate visible events during an in-flight `request()` cannot stack requests, tightened feature detection to require a callable `navigator.wakeLock.request` (a null stub is now a safe no-op), and routed every release through a helper that swallows both synchronous throws and async rejections from already-released sentinels. A sentinel that resolves after the tab hid is released immediately instead of being stored, and the `release` event listener only clears the stored lock when it is still the same sentinel. The vm-sandbox runtime matrix drives the exact race sequence (hidden-before-resolve, rejected release promises) and asserts no unhandled rejection escapes.
- Fix F3 (host shrink guard): `constrainTerminalHost()` now returns early unless the toolbar element is actually mounted in the DOM, so polls or resize events before the bar builds cannot shrink the terminal host for a bar that never appears.
- Fix F4 (tap behavior and focus): toolbar buttons gained `touch-action:manipulation` (removes the double-tap zoom delay) and a `mousedown` handler that prevents default, which keeps xterm focus on tap so the virtual keyboard is not dismissed when reaching for a toolbar key. The existing click blur remains for the keyboard-navigation case.
- Fix M1 (runtime matrix): the new `test_mobile_browser_runtime_isolation_and_behaviors` executes the real bridge source in Node `vm` sandboxes and covers fine-pointer desktop isolation (no wrap, no bar, no resize, no wake lock), throwing `matchMedia` treated as a fine pointer, coarse-pointer proxy arity and subprotocol passthrough, readyState send gating, idempotent re-execution, viewport meta completion, and the wake-lock race sequence above.
- Fix M3 (launcher fail-closed): the new `test_launcher_rejects_missing_mobile_script` copies the launcher without the mobile script into a temp directory and asserts exit `2` with the not-readable stderr message.
- Green verification: node and bash syntax checks silent exit `0`, the full suite at `29 passed` (test counts in Acceptance Criteria and `CHANGELOG.md` updated from 27 to 29), Prettier clean on the four synced docs, and the live service restarted onto a rebuilt cached index with unauthenticated `401`, authenticated `200`, and both script ids in order. The mobile-bar reference count rose from 2 to 3 solely because the host guard adds one more `getElementById` call.
- Scope this round: only `scripts/web-shell-mobile.js` and `tests/test_web_shell.py` changed behaviorally, plus the count updates in this file and `CHANGELOG.md`. The launcher, docs, and ADR needed no edits because the hotfix changes no contract they describe. ZAC still applies: nothing is committed by the Hands.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 8b27e0a..5a3e311 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -13,6 +13,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Web shell mobile layer (2026-12-12):** added `scripts/web-shell-mobile.js` (coarse-pointer-only auto font 12px portrait / 14px landscape via `window.term.options.fontSize` plus `fit()`, 44px touch toolbar sending fixed ttyd INPUT frames for Esc, Tab, Ctrl-C, Ctrl-D, arrows, PgUp/PgDn and one-tap tmux Detach/Copy mode, `viewport-fit=cover`, feature-detected wake lock) and taught `scripts/web-shell.sh` to inject it after the OSC 52 bridge with both sources in the cache key and the closing-tag guard. The desktop fine-pointer page is unchanged. An optional separate `web-mobile` session on port 7682 is documented in `docs/web-shell.md` and not installed. ADR-008 in `scripts/DECISIONS.md`. Verified: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q` exits 0 with 27 passed, `bash -n` and `node --check` clean, and the ttyd INPUT frame format probed live against a throwaway loopback ttyd (binary and text frames round-trip after the JSON handshake).
+
 - **Task 461 — Antigravity Hands audit (`agy 1.5.28`) and `agy-auth` multi-account CLI docs (2026-12-10):** audited `.agents/plugins/cognitive-lead/` and `scripts/build_antigravity_plugin.py` against live `agy 1.5.28` (`175` generated files, `25` skills, strict validation clean), cleared plugin `scripts/__pycache__/`, updated `docs/antigravity.md` for `agy 1.5.28` (`agy login`, `agy logout`, `agy usage`, `usageIndicators`, manual `~/.gemini/antigravity-cli/settings.json` guidance), and documented `@fikrilal/agy-auth` multi-account CLI setup, switching, rotation, storage/`encryption.key` backup, restart/terms caveats, and `zcop/agy-cli-manager` as an optional log-tailing complement.

 - **Task 458 — multi-harness adapter fixes (Antigravity executor tools, logo, agentMode, Gemini trust cleanup) and full verification (2026-12-09):** fixed the Antigravity `cognitive-executor` agent tool-surface regression when switched via `/agents` by adding the explicit built-in `tools:` allowlist (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `manage_subagents`, `define_subagent`, `send_message`, `manage_task`, `schedule`, `ask_question`, `update_steps`) and removing undocumented `inheritMcp`/`inheritCustomizations` in `scripts/build_antigravity_plugin.py` (resolving Task 456 `Y3`); added `.agents/plugins/cognitive-lead/assets/logo.svg` and `"logo": "assets/logo.svg"` in `plugin.json` (`Y4`) so `agy plugin validate --strict` passes with zero warnings; removed unsupported `"trust": true` keys from `.agents/plugins/cognitive-lead-gemini/gemini-extension.json` (`Y2`); persisted `"agentMode": "auto"` in `~/.gemini/antigravity-cli/settings.json` to clear the unconfigured-default notice; updated `docs/antigravity.md` and `docs/grok.md` from fresh upstream docs; and added regression tests in `tests/test_antigravity_zac_guard.py` and `tests/test_grok_gemini_adapters.py`. Rebuilt all targets (`175` generated files in sync), reinstalled `~/.gemini/config/plugins/cognitive-lead`, and verified: `38 passed`, `docs-sync: OK`, Prettier clean, `gemini mcp list` clean, `grok inspect --json` active (`hooks: 1`, `mcpServers: 7`), live `agy --agent cognitive-executor -p` confirming all five core tools (`run_command`, `edit_file`, `write_file`, `call_mcp_tool`, `update_steps`), `~/.agents/skills/` absent, OpenCode untouched (25 skills), and Task 457's staged files untouched.
diff --git a/docs/web-shell.md b/docs/web-shell.md
index eefb194..f132bf9 100644
--- a/docs/web-shell.md
+++ b/docs/web-shell.md
@@ -103,6 +103,41 @@ agy --version
 `--help`, login/logout) pass through untouched — see the file header for the
 full list.

+## On a phone
+
+`scripts/web-shell-mobile.js` is injected into the same cached index,
+right after the OSC 52 bridge, and it only activates on coarse
+(touch) pointers. A desktop browser with a fine pointer gets the
+page exactly as before: no wrapper, no toolbar, no resize.
+
+On a phone it provides:
+
+- Auto font size: 12px in portrait, 14px in landscape (short side
+  up to 520px), applied through `window.term` and refit on rotation
+  or virtual-keyboard resize. Tablets keep `WEB_SHELL_FONT_SIZE`.
+- A bottom touch toolbar with 44px targets and safe-area padding:
+  Esc, Tab, Ctrl-C, Ctrl-D, arrow keys, PgUp/PgDn, plus one-tap tmux
+  Detach and Copy mode. Keys go out as fixed ttyd INPUT frames over
+  the page WebSocket, so they work against the same tmux session.
+- `viewport-fit=cover` for notched screens, and a screen wake lock
+  while the page is visible where the browser supports it (older
+  Safari simply skips it and reconnects on wake as before).
+
+Clipboard copy from TUIs still needs HTTPS (a secure context), so
+front the fixed port with cloudflared as above before expecting
+OSC 52 copy on the phone. The toolbar itself needs no extra setup.
+
+One membership caveat: every tab joins the same tmux session at the
+smallest attached client size, so a phone can shrink the window for
+the desktop too. If that bothers you, run a second foreground
+instance for the phone on its own port and session, behind its own
+cloudflared URL:
+
+```bash
+WEB_SHELL_PORT=7682 WEB_SHELL_SESSION=web-mobile bash scripts/web-shell.sh
+cloudflared tunnel --url http://127.0.0.1:7682
+```
+
 ## Security notes

 - Binds `127.0.0.1` only; check with `ss -ltn | grep 7681`.
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index e01a3de..daa2aec 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -50,3 +50,10 @@
 - **Decision:** Add `scripts/gemini_oauth_login.py`, a one-shot PKCE helper that reads the OAuth client id and secret out of the installed bundle, builds one S256 challenge hard-coded to the CLI's own `https://codeassist.google.com/authcode` redirect, exchanges the code immediately in the same process, and prints Google's exact error JSON when the exchange fails. On success it writes `~/.gemini/oauth_creds.json` (mode 0600) in the shape `cacheCredentials` writes, which the CLI reads at startup. `--state`/`--exchange` split the URL step from the code step for cross-process use; `--dry-run` prints only the URL.
 - **Consequences:** A failed login now yields a readable cause instead of a disappearing screen, and a correct login completes on the first code. The helper duplicates the CLI's PKCE sequencing, so it must be re-checked when the CLI rotates its client or adds an `auth` subcommand. A wrong `expiry_date` shape, or a missing `refresh_token` (which is why the URL carries `prompt=consent`), makes the CLI silently re-run its own login.
 - **Rollback:** Delete the script, drop its `scripts/README.md` entry, and restore the TUI-only login recipe in `docs/gemini-cli.md`.
+
+## [2026-12-12] ADR-008: Coarse-pointer mobile layer rides the OSC 52 injection path
+
+- **Context:** On a phone the stock experience was a fixed 16px font with no touch keys, so driving agents meant fighting the virtual keyboard for Esc, Ctrl-C, arrows and the tmux prefix, and the phone joined the desktop-sized shared tmux window at an unreadable column count. Replacing ttyd (for example with a Node frontend over SSH) was rejected: it adds a service and loses the proven loopback-only bind, basic auth, and OSC 52 path for no mobile gain, and a native SSH app, while better for typing, gives up the zero-install browser flow.
+- **Decision:** Ship `scripts/web-shell-mobile.js`, injected after `web-shell-osc52.js` into the same hash-cached `ttyd -I` index (cache key now hashes ttyd version plus both sources). It activates only on coarse pointers: fine-pointer desktops wrap nothing, render nothing, and resize nothing. Phones get an auto font (12px portrait, 14px landscape, short side at most 520px) applied through `window.term.options.fontSize` plus the `fit()` helper the ttyd client attaches, a fixed bottom touch toolbar (Esc, Tab, Ctrl-C, Ctrl-D, arrows, PgUp/PgDn, and one-tap tmux Detach and Copy mode) sending fixed table sequences as ttyd INPUT frames over the captured WebSocket, `viewport-fit=cover`, and a feature-detected screen wake lock. A separate `web-mobile` tmux session on its own port is documented as optional and is not installed by default.
+- **Consequences:** Mobile input no longer depends on the virtual keyboard for control keys, and the desktop page is unchanged. The startup `echo` line and service unit are untouched, so rollback is removing the second injected script. The toolbar can only send the fixed key table, the OSC 52 bridge stays write-only, and real-device feel (font size on a specific handset, iOS Safari wake lock support) remains a manual check.
+- **Rollback:** Remove the mobile injection and cache-key input from `scripts/web-shell.sh`, delete `scripts/web-shell-mobile.js` and its tests, and drop this entry; the OSC 52 index rebuilds itself on the old key inputs.
diff --git a/scripts/README.md b/scripts/README.md
index 33d1bb5..ed15f14 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -9,8 +9,9 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
 - `build_antigravity_plugin.py` — Generates all four Hands plugin/extension adapters from OpenCode sources: Antigravity (`.agents/plugins/cognitive-lead/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), Cursor (`.agents/plugins/cognitive-lead-cursor/` + `.cursor/`), Grok Build TUI (`.agents/plugins/cognitive-lead-grok/`), and Gemini CLI (`.agents/plugins/cognitive-lead-gemini/`). Supports `--target all|antigravity|cursor|grok|gemini` and `--check`.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`) that inject default agent and auto-approve flags while passing CLI subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched.
-- `web-shell.sh` — Localhost-only web shell: `ttyd` (basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, cached `ttyd -I` index injecting the OSC 52 bridge) serving one shared tmux session (`WEB_SHELL_SESSION`, `WEB_SHELL_PORT`); `--tmux-attach` child wires `allow-passthrough`/`set-clipboard` before attach. See `docs/web-shell.md`.
+- `web-shell.sh` — Localhost-only web shell: `ttyd` (basic-auth via `WEB_SHELL_CREDENTIAL`, writable `-W`, cached `ttyd -I` index injecting the OSC 52 bridge and the mobile layer) serving one shared tmux session (`WEB_SHELL_SESSION`, `WEB_SHELL_PORT`); `--tmux-attach` child wires `allow-passthrough`/`set-clipboard` before attach. See `docs/web-shell.md`.
 - `web-shell-osc52.js` — Write-only OSC 52 clipboard bridge (Node-testable streaming parser + browser WebSocket shim, read queries blocked, 1 MiB cap, toast fallback); embedded into the served page, never committed as minified HTML.
+- `web-shell-mobile.js` — Coarse-pointer-only mobile layer (Node-testable auto-font rules + fixed touch-key table; phone font 12px/14px via `window.term`, 44px toolbar sending ttyd INPUT frames, wake lock); injected after the OSC 52 bridge, desktops untouched. See `docs/web-shell.md` (On a phone) and ADR-008.
 - `gemini_oauth_login.py` — Single-shot Gemini CLI OAuth login for headless hosts: reads the client id/secret from the installed bundle, one stable PKCE S256 challenge, no TUI timer or retry-with-new-challenge, Google's exact error body on failure, and writes `~/.gemini/oauth_creds.json` in the CLI's own credential shape. `--state`/`--exchange` split the URL step from the code step.
 - `prompt-build/assemble_system_prompt.py` — Assembles `system-prompt.md` from `prompts/` in `manifest.txt` order. `--mode manual|automatic` selects the emission topology (`automatic` → `system-prompt.md` + stage artifacts; `manual` → `system-prompt.manual.md`); `--check` gates both prompts and all stage artifacts.
 - `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
diff --git a/scripts/web-shell-mobile.js b/scripts/web-shell-mobile.js
new file mode 100644
index 0000000..2c986c9
--- /dev/null
+++ b/scripts/web-shell-mobile.js
@@ -0,0 +1,415 @@
+/**
+ * Mobile layer for the ttyd web shell: coarse-pointer auto font, touch key
+ * toolbar, and a screen wake lock. Injected beside web-shell-osc52.js by
+ * scripts/web-shell.sh through the same cached-index mechanism.
+ *
+ * Safety contract:
+ * - Coarse pointers only. On a desktop (fine pointer) nothing is wrapped,
+ *   rendered, or resized, so the existing experience stays byte-identical.
+ * - Input sequences come from a fixed table below. Nothing is read from the
+ *   page, the network, or storage, and no code is evaluated.
+ * - Every browser touchpoint is defensive. A failure here must never break
+ *   the terminal, so wiring errors are swallowed by design.
+ * - Never include the literal closing script tag in this file, because the
+ *   launcher inlines it into index.html verbatim.
+ */
+(function (root) {
+  "use strict";
+
+  // ttyd client-to-server INPUT command byte, as a one-character string.
+  // The bundled client sends data as a binary frame with this first byte,
+  // and the server also accepts the same byte as a text frame prefix.
+  var TTYD_CMD_INPUT = "0";
+
+  // Viewport short side (CSS px) at or below which a coarse pointer is a
+  // phone. Tablets and desktop windows keep the launcher font size.
+  var PHONE_MAX_SHORT_SIDE = 520;
+
+  // Auto font sizes for phones. Desktop remains WEB_SHELL_FONT_SIZE (16).
+  var PORTRAIT_FONT_SIZE = 12;
+  var LANDSCAPE_FONT_SIZE = 14;
+
+  // Toolbar height budget in px: 6px padding + 44px button + 6px padding.
+  var TOOLBAR_HEIGHT_PX = 56;
+
+  /**
+   * Fixed touch-key table. `sequence` is the exact byte string sent to the
+   * pty for that key. Tmux combos prefix the key with the tmux prefix byte
+   * (Ctrl-B, 0x02) so Detach and Copy mode work in one tap.
+   *
+   * @type {Array<{id: string, label: string, sequence: string}>}
+   */
+  var KEY_SEQUENCES = [
+    { id: "esc", label: "Esc", sequence: "\x1b" },
+    { id: "tab", label: "Tab", sequence: "\t" },
+    { id: "ctrlc", label: "^C", sequence: "\x03" },
+    { id: "ctrld", label: "^D", sequence: "\x04" },
+    { id: "up", label: "\u2191", sequence: "\x1b[A" },
+    { id: "down", label: "\u2193", sequence: "\x1b[B" },
+    { id: "right", label: "\u2192", sequence: "\x1b[C" },
+    { id: "left", label: "\u2190", sequence: "\x1b[D" },
+    { id: "pgup", label: "PgUp", sequence: "\x1b[5~" },
+    { id: "pgdn", label: "PgDn", sequence: "\x1b[6~" },
+    { id: "tmux-detach", label: "Detach", sequence: "\x02d" },
+    { id: "tmux-copy", label: "Copy mode", sequence: "\x02[" },
+  ];
+
+  /**
+   * Pick an auto font size for a viewport, or null to leave xterm alone.
+   *
+   * Rules, in order:
+   * - Invalid dimensions or a fine pointer return null (desktop untouched).
+   * - Short side above the phone ceiling returns null (tablet untouched).
+   * - Portrait phones get 12px, landscape phones get 14px.
+   *
+   * @param {{width: number, height: number, coarse: boolean}} viewport
+   * @returns {number | null} Font size in px, or null for no change.
+   */
+  function fontSizeForViewport(viewport) {
+    if (!viewport || viewport.coarse !== true) {
+      return null;
+    }
+    var width = viewport.width;
+    var height = viewport.height;
+    if (
+      typeof width !== "number" ||
+      typeof height !== "number" ||
+      !isFinite(width) ||
+      !isFinite(height) ||
+      width <= 0 ||
+      height <= 0
+    ) {
+      return null;
+    }
+    if (Math.min(width, height) > PHONE_MAX_SHORT_SIDE) {
+      return null;
+    }
+    return width < height ? PORTRAIT_FONT_SIZE : LANDSCAPE_FONT_SIZE;
+  }
+
+  /**
+   * Build one ttyd INPUT frame for a key sequence.
+   *
+   * @param {string} sequence Raw key bytes from KEY_SEQUENCES.
+   * @returns {string | null} The framed string, or null for empty input.
+   */
+  function buildInputFrame(sequence) {
+    if (typeof sequence !== "string" || sequence.length === 0) {
+      return null;
+    }
+    return TTYD_CMD_INPUT + sequence;
+  }
+
+  /**
+   * Report whether the primary pointer is coarse (touch). Any failure to
+   * ask matchMedia counts as a fine pointer, so desktops stay untouched.
+   *
+   * @returns {boolean} True only on a positively detected coarse pointer.
+   */
+  function isCoarsePointer() {
+    try {
+      return (
+        root &&
+        typeof root.matchMedia === "function" &&
+        root.matchMedia("(pointer: coarse)").matches === true
+      );
+    } catch (_err) {
+      return false;
+    }
+  }
+
+  /**
+   * Ensure the viewport meta covers the notch area (viewport-fit=cover).
+   * Runs in <head>, before the ttyd client measures the window.
+   */
+  function ensureViewportMeta() {
+    try {
+      if (typeof document === "undefined" || !document.head) {
+        return;
+      }
+      var meta = document.querySelector('meta[name="viewport"]');
+      if (!meta) {
+        meta = document.createElement("meta");
+        meta.setAttribute("name", "viewport");
+        meta.setAttribute(
+          "content",
+          "width=device-width, initial-scale=1, viewport-fit=cover",
+        );
+        document.head.appendChild(meta);
+        return;
+      }
+      var content = meta.getAttribute("content") || "";
+      if (content.indexOf("viewport-fit") === -1) {
+        meta.setAttribute(
+          "content",
+          content + (content ? ", " : "") + "viewport-fit=cover",
+        );
+      }
+    } catch (_err) {
+      // A missing meta tweak must never block terminal startup.
+    }
+  }
+
+  /**
+   * Install the mobile layer once, coarse pointers only.
+   *
+   * Wraps window.WebSocket after the OSC 52 proxy to capture the live ttyd
+   * socket for toolbar sends, polls briefly for window.term (the ttyd
+   * client exposes it with a fit() helper attached), auto-sizes the font,
+   * builds the touch toolbar, shrinks the terminal host by the toolbar
+   * height, and holds a screen wake lock while the page is visible.
+   */
+  function installMobileLayer() {
+    if (typeof window === "undefined" || typeof window.WebSocket !== "function") {
+      return;
+    }
+    if (window.__webShellMobileInstalled) {
+      return;
+    }
+    if (!isCoarsePointer()) {
+      // Desktop path: wrap nothing, render nothing, resize nothing.
+      return;
+    }
+    window.__webShellMobileInstalled = true;
+    ensureViewportMeta();
+
+    var latestSocket = null;
+
+    /**
+     * Send one table sequence as a ttyd INPUT frame over the captured
+     * socket. Returns false when no open socket exists yet.
+     *
+     * @param {string} sequence Raw key bytes from KEY_SEQUENCES.
+     * @returns {boolean} True if the frame was handed to the socket.
+     */
+    function sendSequence(sequence) {
+      var frame = buildInputFrame(sequence);
+      if (!frame || !latestSocket || latestSocket.readyState !== 1) {
+        return false;
+      }
+      try {
+        latestSocket.send(frame);
+        return true;
+      } catch (_err) {
+        return false;
+      }
+    }
+
+    var NativeWebSocket = window.WebSocket;
+    function MobileWebSocketProxy() {
+      var args = Array.prototype.slice.call(arguments);
+      // Preserve exact argument arity for the same reason as the OSC 52
+      // proxy: browsers coerce an explicit undefined protocols argument.
+      var ws =
+        args.length === 0
+          ? new NativeWebSocket()
+          : args.length === 1
+            ? new NativeWebSocket(args[0])
+            : new NativeWebSocket(args[0], args[1]);
+      latestSocket = ws;
+      return ws;
+    }
+    MobileWebSocketProxy.prototype = NativeWebSocket.prototype;
+    MobileWebSocketProxy.CONNECTING = NativeWebSocket.CONNECTING;
+    MobileWebSocketProxy.OPEN = NativeWebSocket.OPEN;
+    MobileWebSocketProxy.CLOSING = NativeWebSocket.CLOSING;
+    MobileWebSocketProxy.CLOSED = NativeWebSocket.CLOSED;
+    window.WebSocket = MobileWebSocketProxy;
+
+    /**
+     * Apply the auto font size to window.term and refit through its fit()
+     * helper, which re-sends the terminal size to tmux via ttyd resize.
+     */
+    function applyFontSize() {
+      try {
+        var size = fontSizeForViewport({
+          width: window.innerWidth,
+          height: window.innerHeight,
+          coarse: isCoarsePointer(),
+        });
+        var term = window.term;
+        if (size === null || !term) {
+          return;
+        }
+        if (term.options && term.options.fontSize !== size) {
+          term.options.fontSize = size;
+        }
+        if (typeof term.fit === "function") {
+          term.fit();
+        }
+      } catch (_err) {
+        // Layout races during rotation must never break the terminal.
+      }
+    }
+
+    /**
+     * Shrink the terminal host by the toolbar height so the prompt row is
+     * not hidden behind the bar, then refit. Guarded: if the ttyd DOM
+     * shape differs from the expectation, the bar simply overlays.
+     */
+    function constrainTerminalHost() {
+      try {
+        var term = window.term;
+        var element = term && term.element;
+        var host = element && element.parentElement;
+        if (host) {
+          host.style.height =
+            "calc(100dvh - " +
+            TOOLBAR_HEIGHT_PX +
+            "px - env(safe-area-inset-bottom, 0px))";
+        }
+        if (term && typeof term.fit === "function") {
+          term.fit();
+        }
+      } catch (_err) {
+        // Overlay-only fallback is acceptable on unknown DOM shapes.
+      }
+    }
+
+    /**
+     * Build the fixed bottom touch toolbar once the body exists. Buttons
+     * are real <button> elements with 44px minimum targets (DESIGN.md
+     * coarse-pointer rule), horizontally scrollable on narrow screens.
+     */
+    function buildToolbar() {
+      try {
+        if (typeof document === "undefined" || !document.body) {
+          return;
+        }
+        if (document.getElementById("web-shell-mobile-bar")) {
+          return;
+        }
+        var bar = document.createElement("div");
+        bar.id = "web-shell-mobile-bar";
+        bar.setAttribute("role", "toolbar");
+        bar.setAttribute("aria-label", "Terminal keys");
+        bar.style.cssText =
+          "position:fixed;left:0;right:0;bottom:0;z-index:2147483646;" +
+          "display:flex;gap:6px;overflow-x:auto;-webkit-overflow-scrolling:touch;" +
+          "padding:6px;padding-bottom:calc(6px + env(safe-area-inset-bottom, 0px));" +
+          "background:#0b0e14;border-top:1px solid #263141";
+
+        KEY_SEQUENCES.forEach(function (keyDef) {
+          var btn = document.createElement("button");
+          btn.type = "button";
+          btn.textContent = keyDef.label;
+          btn.setAttribute("aria-label", keyDef.label + " key");
+          btn.style.cssText =
+            "flex:0 0 auto;min-width:44px;min-height:44px;padding:0 10px;" +
+            "border-radius:8px;border:1px solid #263141;background:#1b2430;" +
+            "color:#e6ebf2;font-family:system-ui,-apple-system,sans-serif;" +
+            "font-size:14px;cursor:pointer";
+          btn.addEventListener("click", function (event) {
+            event.preventDefault();
+            sendSequence(keyDef.sequence);
+            // Blur so the virtual keyboard Enter/Space cannot re-trigger.
+            btn.blur();
+          });
+          bar.appendChild(btn);
+        });
+
+        document.body.appendChild(bar);
+        constrainTerminalHost();
+      } catch (_err) {
+        // No toolbar is better than a broken terminal.
+      }
+    }
+
+    var wakeLock = null;
+
+    /**
+     * Hold a screen wake lock while visible so a phone does not sleep and
+     * drop the WebSocket mid-agent-run. Feature-detected: older Safari
+     * simply skips this and reconnects on wake as before.
+     */
+    function updateWakeLock() {
+      try {
+        if (typeof navigator === "undefined" || !("wakeLock" in navigator)) {
+          return;
+        }
+        if (document.visibilityState === "visible") {
+          if (wakeLock) {
+            return;
+          }
+          navigator.wakeLock
+            .request("screen")
+            .then(function (sentinel) {
+              wakeLock = sentinel;
+              sentinel.addEventListener("release", function () {
+                wakeLock = null;
+              });
+            })
+            .catch(function () {});
+        } else if (wakeLock) {
+          wakeLock.release();
+          wakeLock = null;
+        }
+      } catch (_err) {
+        // Wake lock is a nicety, never a startup dependency.
+      }
+    }
+
+    // Poll briefly for window.term, which the ttyd client publishes after
+    // constructing xterm. Five seconds is ample on a phone-class network
+    // because the bundle is already parsed before this head script loads.
+    var pollAttempts = 0;
+    var pollTimer = setInterval(function () {
+      pollAttempts += 1;
+      if (window.term) {
+        clearInterval(pollTimer);
+        applyFontSize();
+        constrainTerminalHost();
+        // One delayed re-apply covers first-layout races where the fit
+        // ran before the container got its final phone viewport size.
+        setTimeout(function () {
+          applyFontSize();
+          constrainTerminalHost();
+        }, 300);
+      } else if (pollAttempts >= 100) {
+        clearInterval(pollTimer);
+      }
+    }, 50);
+
+    // Re-apply on rotation and virtual-keyboard viewport changes.
+    var resizeTimer = null;
+    function scheduleReapply() {
+      if (resizeTimer !== null) {
+        clearTimeout(resizeTimer);
+      }
+      resizeTimer = setTimeout(function () {
+        resizeTimer = null;
+        applyFontSize();
+        constrainTerminalHost();
+      }, 150);
+    }
+    window.addEventListener("resize", scheduleReapply);
+    window.addEventListener("orientationchange", scheduleReapply);
+    if (window.visualViewport && window.visualViewport.addEventListener) {
+      window.visualViewport.addEventListener("resize", scheduleReapply);
+    }
+
+    document.addEventListener("visibilitychange", updateWakeLock);
+    updateWakeLock();
+
+    if (document.readyState === "loading") {
+      document.addEventListener("DOMContentLoaded", buildToolbar);
+    } else {
+      buildToolbar();
+    }
+  }
+
+  if (typeof module !== "undefined" && module.exports) {
+    module.exports = {
+      TTYD_CMD_INPUT: TTYD_CMD_INPUT,
+      PHONE_MAX_SHORT_SIDE: PHONE_MAX_SHORT_SIDE,
+      PORTRAIT_FONT_SIZE: PORTRAIT_FONT_SIZE,
+      LANDSCAPE_FONT_SIZE: LANDSCAPE_FONT_SIZE,
+      TOOLBAR_HEIGHT_PX: TOOLBAR_HEIGHT_PX,
+      KEY_SEQUENCES: KEY_SEQUENCES,
+      fontSizeForViewport: fontSizeForViewport,
+      buildInputFrame: buildInputFrame,
+    };
+  } else {
+    installMobileLayer();
+  }
+})(typeof globalThis !== "undefined" ? globalThis : this);
diff --git a/scripts/web-shell.sh b/scripts/web-shell.sh
index 0e51599..78dfd4a 100755
--- a/scripts/web-shell.sh
+++ b/scripts/web-shell.sh
@@ -1,7 +1,8 @@
 #!/usr/bin/env bash
 # Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
 # Web shell: serve a shared tmux session in the browser via ttyd with OSC 52
-# clipboard support for fullscreen TUIs (OpenCode, Claude Code, Neovim).
+# clipboard support for fullscreen TUIs (OpenCode, Claude Code, Neovim), plus a
+# coarse-pointer mobile layer (auto font, touch keys, wake lock) for phones.
 #
 # Usage:
 #   WEB_SHELL_CREDENTIAL='user:strong-password' bash scripts/web-shell.sh
@@ -67,6 +68,7 @@ CREDENTIAL="${WEB_SHELL_CREDENTIAL:-}"
 SESSION="${WEB_SHELL_SESSION:-web}"
 FONT_SIZE="${WEB_SHELL_FONT_SIZE:-16}"
 OSC52_JS="${SCRIPT_DIR}/web-shell-osc52.js"
+MOBILE_JS="${SCRIPT_DIR}/web-shell-mobile.js"

 # Validate WEB_SHELL_CREDENTIAL format: non-empty user (no spaces), colon, >=8 non-whitespace password chars.
 if [[ -z "$CREDENTIAL" ]]; then
@@ -106,6 +108,10 @@ if [[ ! -r "$OSC52_JS" ]]; then
 	echo "error: OSC 52 bridge script not readable at '${OSC52_JS}'" >&2
 	exit 2
 fi
+if [[ ! -r "$MOBILE_JS" ]]; then
+	echo "error: mobile layer script not readable at '${MOBILE_JS}'" >&2
+	exit 2
+fi

 # Capture listening TCP sockets without piping into grep -q (avoids SIGPIPE exit 141 under pipefail)
 # and match exact port boundaries across localhost and wildcard binds (avoids 7681 matching 76810).
@@ -117,11 +123,11 @@ if command -v ss >/dev/null; then
 	fi
 fi

-# Build or reuse a version-and-script-hashed custom index.html injecting scripts/web-shell-osc52.js.
+# Build or reuse a version-and-scripts-hashed custom index.html injecting scripts/web-shell-osc52.js then scripts/web-shell-mobile.js.
 # Extraction uses a short-lived authenticated read-only temporary loopback ttyd running /bin/true and cleans up in finally.
 CACHE_DIR="${XDG_CACHE_HOME:-${HOME:-/tmp}/.cache}/web-shell"
 INDEX_FILE="$(
-	python3 - "$OSC52_JS" "$CACHE_DIR" <<'PY'
+	python3 - "$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR" <<'PY'
 import base64
 import gzip
 import hashlib
@@ -138,14 +144,20 @@ import urllib.error
 import urllib.request

 osc52_path = pathlib.Path(sys.argv[1])
-cache_dir = pathlib.Path(sys.argv[2])
+mobile_path = pathlib.Path(sys.argv[2])
+cache_dir = pathlib.Path(sys.argv[3])

 ttyd_version = subprocess.check_output(["ttyd", "--version"], text=True).strip()
 osc52_src = osc52_path.read_text(encoding="utf-8")
-if re.search(r"</script", osc52_src, re.IGNORECASE):
-    raise SystemExit("error: web-shell-osc52.js must not contain a literal closing script tag")
+mobile_src = mobile_path.read_text(encoding="utf-8")
+for injected_name, injected_src in (
+    ("web-shell-osc52.js", osc52_src),
+    ("web-shell-mobile.js", mobile_src),
+):
+    if re.search(r"</script", injected_src, re.IGNORECASE):
+        raise SystemExit(f"error: {injected_name} must not contain a literal closing script tag")

-cache_key = hashlib.sha256(f"{ttyd_version}\n{osc52_src}".encode("utf-8")).hexdigest()[:16]
+cache_key = hashlib.sha256(f"{ttyd_version}\n{osc52_src}\n{mobile_src}".encode("utf-8")).hexdigest()[:16]
 cache_dir.mkdir(parents=True, exist_ok=True)
 index_path = cache_dir / f"index-{cache_key}.html"

@@ -212,7 +224,7 @@ finally:
         proc.kill()
         proc.wait(timeout=3.0)

-inject_block = f'<script id="web-shell-osc52">\n{osc52_src}\n</script>\n'
+inject_block = f'<script id="web-shell-osc52">\n{osc52_src}\n</script>\n<script id="web-shell-mobile">\n{mobile_src}\n</script>\n'
 patched_html, count = re.subn(r"</head>", lambda _: inject_block + "</head>", raw_html, count=1, flags=re.IGNORECASE)
 if count != 1:
     raise RuntimeError("could not locate </head> tag in extracted ttyd index.html")
@@ -232,7 +244,7 @@ print(str(index_path))
 PY
 )"

-echo "serving tmux session '${SESSION}' at http://127.0.0.1:${PORT} (localhost only, OSC 52 enabled)"
+echo "serving tmux session '${SESSION}' at http://127.0.0.1:${PORT} (localhost only, OSC 52 + mobile layer enabled)"
 echo "front it with: cloudflared tunnel --url http://127.0.0.1:${PORT}"
 exec ttyd \
 	-i 127.0.0.1 \
diff --git a/tests/test_web_shell.py b/tests/test_web_shell.py
index 7cffa2b..0b93039 100644
--- a/tests/test_web_shell.py
+++ b/tests/test_web_shell.py
@@ -13,6 +13,7 @@ import pytest
 REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
 LAUNCHER = REPO_ROOT / "scripts" / "web-shell.sh"
 OSC52_JS = REPO_ROOT / "scripts" / "web-shell-osc52.js"
+MOBILE_JS = REPO_ROOT / "scripts" / "web-shell-mobile.js"
 UNIT_FILE = REPO_ROOT / "services" / "web-shell.service"


@@ -221,6 +222,95 @@ console.log("OSC52_NODE_MATRIX_OK");
     assert "OSC52_NODE_MATRIX_OK" in res.stdout


+def test_mobile_js_has_no_literal_closing_script_tag() -> None:
+    """Inlining scripts/web-shell-mobile.js must never prematurely close <script>."""
+    src = MOBILE_JS.read_text(encoding="utf-8")
+    assert not re.search(r"</script", src, re.IGNORECASE)
+
+
+def test_mobile_helpers_node_matrix() -> None:
+    """Verify phone-only auto font rules, INPUT framing, and the fixed key table."""
+    node_script = r"""
+const assert = require("assert");
+const path = require("path");
+const {
+  TTYD_CMD_INPUT,
+  KEY_SEQUENCES,
+  fontSizeForViewport,
+  buildInputFrame,
+} = require(path.resolve(process.argv[1]));
+
+assert.strictEqual(TTYD_CMD_INPUT, "0");
+
+// 1. Desktop (fine pointer) is always untouched, whatever the size.
+assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: false }), null);
+assert.strictEqual(fontSizeForViewport({ width: 1920, height: 1080, coarse: false }), null);
+
+// 2. Phone portrait gets 12px, phone landscape gets 14px.
+assert.strictEqual(fontSizeForViewport({ width: 390, height: 844, coarse: true }), 12);
+assert.strictEqual(fontSizeForViewport({ width: 844, height: 390, coarse: true }), 14);
+
+// 3. Tablet-class coarse viewports (short side over 520) stay untouched.
+assert.strictEqual(fontSizeForViewport({ width: 820, height: 1180, coarse: true }), null);
+
+// 4. Invalid viewports never produce a font size.
+assert.strictEqual(fontSizeForViewport(null), null);
+assert.strictEqual(fontSizeForViewport({ width: 0, height: 844, coarse: true }), null);
+assert.strictEqual(fontSizeForViewport({ width: 390, coarse: true }), null);
+
+// 5. INPUT framing prepends the ttyd command byte and rejects empties.
+assert.strictEqual(buildInputFrame("\x1b"), "0\x1b");
+assert.strictEqual(buildInputFrame("\x03"), "0\x03");
+assert.strictEqual(buildInputFrame("\x02d"), "0\x02d");
+assert.strictEqual(buildInputFrame(""), null);
+assert.strictEqual(buildInputFrame(null), null);
+assert.strictEqual(buildInputFrame(42), null);
+
+// 6. Fixed key table covers navigation, control keys, and tmux combos.
+const byId = {};
+for (const keyDef of KEY_SEQUENCES) {
+  assert.strictEqual(typeof keyDef.id, "string");
+  assert.strictEqual(typeof keyDef.sequence, "string");
+  assert.ok(keyDef.sequence.length > 0);
+  byId[keyDef.id] = keyDef.sequence;
+}
+assert.strictEqual(byId.esc, "\x1b");
+assert.strictEqual(byId.tab, "\t");
+assert.strictEqual(byId.ctrlc, "\x03");
+assert.strictEqual(byId.ctrld, "\x04");
+assert.strictEqual(byId.up, "\x1b[A");
+assert.strictEqual(byId.down, "\x1b[B");
+assert.strictEqual(byId.right, "\x1b[C");
+assert.strictEqual(byId.left, "\x1b[D");
+assert.strictEqual(byId.pgup, "\x1b[5~");
+assert.strictEqual(byId.pgdn, "\x1b[6~");
+assert.strictEqual(byId["tmux-detach"], "\x02d");
+assert.strictEqual(byId["tmux-copy"], "\x02[");
+
+console.log("MOBILE_NODE_MATRIX_OK");
+"""
+    res = subprocess.run(
+        ["node", "-e", node_script, str(MOBILE_JS)],
+        capture_output=True,
+        text=True,
+        timeout=10,
+        check=False,
+    )
+    assert res.returncode == 0, f"node matrix failed: {res.stdout}\n{res.stderr}"
+    assert "MOBILE_NODE_MATRIX_OK" in res.stdout
+
+
+def test_launcher_injects_mobile_layer_with_combined_cache_key() -> None:
+    """Launcher must inject both scripts (mobile after OSC 52) and hash both into the cache key."""
+    text = LAUNCHER.read_text(encoding="utf-8")
+    assert 'MOBILE_JS="${SCRIPT_DIR}/web-shell-mobile.js"' in text
+    assert '"$OSC52_JS" "$MOBILE_JS" "$CACHE_DIR"' in text
+    assert "{mobile_src}" in text
+    assert 'id="web-shell-osc52"' in text
+    assert 'id="web-shell-mobile"' in text
+    assert text.index('id="web-shell-osc52"') < text.index('id="web-shell-mobile"')
+
+
 def test_systemd_unit_follows_repo_invariants() -> None:
     """services/web-shell.service must match services/*.service conventions with zero secrets."""
     text = UNIT_FILE.read_text(encoding="utf-8")
```
<!-- END_GIT_DIFF -->
