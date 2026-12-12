# Task 463: Web shell mobile layer for ttyd plus tmux

**File:** `tasks/completed/463-web-shell-mobile-layer.md`
**Source:** manager
**Type:** improvement
**Status:** closed
**Finished:** 2026-12-12T14:29:20Z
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
- Closure approved by Manager ("Approved for closure") after QA_PASSED and Code Reviewer technical approval.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `97d14b1812216ffd353e888cb2cd88f04435f4e2`
<!-- END_GIT_DIFF -->
