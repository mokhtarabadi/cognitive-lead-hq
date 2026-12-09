# Task 457: Web shell via ttyd plus tmux for agy and grok

**File:** `tasks/completed/457-web-shell-ttyd-tmux.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-09T11:27:12Z
**Submitted:** 2026-12-09T09:46:58Z
**Started:** 2026-12-09T09:39:10Z

## Goal

Serve a browser shell on a local port with tmux, copy/paste, basic-auth, and cloudflared-ready docs so the Manager runs `agy` and `grok` from any browser.

## Manager's Notes

Persian verbatim: "میتونی یه شل بیاری برام بالا؟ قبلا یه ست اپی بود tmux میداد بهم روی وب؟ کانفیگش کن لوکالی بیاد بالا یه پورت من میارمش پشت cloudflared وصل میشم بهش agy و grok رو اونجا کار میکنم باهاشون قابیلبت کپی و پست ایتا همه چی داشته باشه". English: bring a shell up on the web as before (tmux on web), bind locally on one port, Manager fronts it with cloudflared; agy and grok run inside; full copy/paste. Research via blowsh; document in this repo; explain the shell aliases.

## Local TODOs

- [x] Install ttyd to `~/.local/bin` (no sudo on host) and verify version
- [x] Add `scripts/web-shell.sh` launcher (localhost bind, basic-auth, tmux attach)
- [x] Verify login prompt plus tmux attach with agy and grok smoke tests
- [x] Write `docs/web-shell.md` and sync README plus CHANGELOG
- [x] Explain shell aliases to the Manager (in QA handoff)
- [x] Add `scripts/web-shell-osc52.js` write-only OSC 52 bridge (Node-verified exports)
- [x] Wire `--tmux-attach` OSC 52 passthrough + cached `ttyd -I` index in launcher
- [x] Add `services/web-shell.service` (installed, enabled, active on 127.0.0.1:7681)
- [x] Add `tests/test_web_shell.py` (24 tests green) and sync all docs/ADRs/CHANGELOG

## Acceptance Criteria

- [x] `ttyd --version` succeeds from userland install
- [x] `scripts/web-shell.sh` serves tmux on 127.0.0.1:7681 behind basic-auth
- [x] Unauthenticated HTTP probe gets 401; wrong ordering never exposes a shell
- [x] `agy --version` and `grok --version` succeed inside the served tmux session
- [x] Copy/paste path documented (xterm.js select-to-copy, Ctrl+Shift+C/V, right-click paste)
- [x] `docs/web-shell.md` exists with launch plus cloudflared steps; aliases explained to Manager
- [x] `services/web-shell.service` installed to `~/.config/systemd/user/`, enabled, `active` on `127.0.0.1:7681` with `0600` env file (secret never printed)
- [x] Served `GET /` contains `id="web-shell-osc52"` + `createOsc52Parser`; `tmux` shows `allow-passthrough on`, `set-clipboard on`, `xterm*:clipboard`
- [x] Live WS `0x30` OUTPUT carries both raw and DCS-wrapped OSC 52 through the running service (`LIVE_SYSTEMD_AND_OSC52_E2E_OK`)
- [x] `tests/test_web_shell.py` 24 passed; syntax/docs-sync/prettier gates exit 0

## Verification Evidence

### systemd + OSC 52 implementation verification (2026-12-09)

- **Test command:** rtk test uv run --with pytest --with pyyaml python -m pytest tests/test_web_shell.py -q (note: bare `rtk test pytest tests/test_web_shell.py` fails with `pytest: command not found` on this host — pytest runs via `uv run`; recorded here instead of hiding it)
- **Expected result:** all tests pass, exit `0`
- **Actual result:** `24 passed in 2.58s`
- **Exit code:** 0

- **Test command:** rtk test bash -c 'bash -n scripts/web-shell.sh && python3 scripts/check_docs_sync.py && npx --no-install prettier --check docs/web-shell.md docs/services.md services/README.md services/DECISIONS.md scripts/README.md scripts/DECISIONS.md CHANGELOG.md'
- **Expected result:** `docs-sync: OK`, prettier clean, exit `0`
- **Actual result:** `docs-sync: OK`; `All matched files use Prettier code style!`; `bash -n` silent
- **Exit code:** 0

- **Test command:** install + env bootstrap + enable/restart (bash_phase step 3: `cp services/web-shell.service ~/.config/systemd/user/`, python env bootstrap, `daemon-reload`, `enable --now`, `restart`, `is-active`, `ss -ltnH sport = :7681`)
- **Expected result:** `active` and `127.0.0.1:7681` listening, exit `0`, no secret printed
- **Actual result:** `CREATED_ENV_FILE_0600` (dir `0700`, file `0600`); `active`; `LISTEN 0 128 127.0.0.1:7681 0.0.0.0:*`; stdout carried only status words, never the password
- **Exit code:** 0

- **Test command:** rtk test python3 -c '{live E2E vs running service: env 0600 check, 401/200 probes, patched HTML contains web-shell-osc52, /token, WS tty handshake, tmux option asserts, raw + DCS-wrapped OSC 52 round-trip}'
- **Expected result:** `LIVE_SYSTEMD_AND_OSC52_E2E_OK`, exit `0`
- **Actual result:** `LIVE_SYSTEMD_AND_OSC52_E2E_OK` — 401/200 confirmed; served HTML carries the injected bridge; `allow-passthrough on`, `set-clipboard on`, `xterm*:clipboard` confirmed on the live session; both `]52;c;T1NDNTJfUkFX` and `]52;c;T1NDNTJfRENT` arrived on the WS `0x30` OUTPUT stream. First attempt failed on the prescribed `tmux -t =<session>` prefix (tmux 3.6: `no such window`); fixed to plain `-t "$SESSION"` (see Execution Log), restarted the unit, re-ran green.
- **Exit code:** 0

- **Test command:** systemctl --user is-active web-shell.service
- **Expected result:** `active`, exit `0`
- **Actual result:** `active`
- **Exit code:** 0

- **Test command (pre-closure re-verify after removing unused `import sys`):** rtk test uv run --with pytest --with pyyaml python -m pytest tests/test_web_shell.py -q
- **Expected result:** `24 passed`, exit `0`
- **Actual result:** `24 passed in 2.82s`
- **Exit code:** 0

### QA hotfix verification (2026-12-09, hardened launcher)

- **Test command:** rtk test bash -c 'bash -n scripts/web-shell.sh && python3 scripts/check_docs_sync.py && npx --no-install prettier --check docs/web-shell.md scripts/README.md CHANGELOG.md'
- **Expected result:** exit 0 (`docs-sync: OK`, prettier clean, `bash -n` silent)
- **Actual result:** `docs-sync: OK`; `All matched files use Prettier code style!`; syntax OK
- **Exit code:** 0

- **Test command:** rtk test bash -c '{18-case negative matrix: 8 credential + 6 port + 4 session guards, each expecting exit 2}'
- **Expected result:** `ALL_NEGATIVE_INPUT_GUARDS_OK`, exit 0
- **Actual result:** `ALL_NEGATIVE_INPUT_GUARDS_OK` — every invalid credential (unset, empty, no colon, empty user with `administrator:`, empty password, space in user, 7-char password, whitespace-only password), port (`0`, `07681`, `65536`, `999999`, `abc`, `7681.*`), and session (`-bad`, `a:b`, `a.b`, `bad name`) input exited 2
- **Exit code:** 0

- **Test command:** rtk test python3 -c '{port-collision boundary: bind 127.0.0.1:17681 probe 17681; bind 0.0.0.0:17682 probe 17682; bind 127.0.0.1:17681 probe 1768}'
- **Expected result:** `ALL_PORT_COLLISION_GUARDS_OK`, exit 0
- **Actual result:** `ALL_PORT_COLLISION_GUARDS_OK` — busy localhost and wildcard binds exit 1; bound `17681` does not false-positive probe `1768`
- **Exit code:** 0

- **Test command:** live `scripts/web-shell.sh` on 127.0.0.1:17873 (trap cleanup) — curl 401/200 probes, POST `/token`, real WS handshake (`tty` subprotocol + server token), typed `agy --version; grok --version` inside spawned tmux session `qa457e2e`, output read back via `tmux capture-pane`
- **Expected result:** 401 unauthenticated, 200 authenticated, `101 Switching Protocols`, `started process` in server log, both CLIs print version strings with exit 0
- **Actual result:** `HTTP 401`, `HTTP 200`, `101 Switching Protocols`, server log `started process, pid: ...`; served pane shows `1.5.27` (agy) and `grok 2.0.15 (f5c6f2a85b5a, public 1.0.106) [unified]` (grok); `source scripts/shell-aliases.sh && agy --version && grok --version` exits `AGY_EXIT=0`, `GROK_EXIT=0`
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

- **Risk:** exposed shell without auth; mitigated by 127.0.0.1 bind plus basic-auth plus credential via secret card, never in repo.
- **Rollback plan:** kill ttyd, `rm ~/.local/bin/ttyd scripts/web-shell.sh`, revert docs; no repo state besides new files.

---

## Execution Log & Reasoning

- Tool choice: ttyd over wetty/tmate (blowsh research 2026-12-09: ttyd spawns any command incl. `tmux attach`, ships read-only by default so `-W` is explicit, C binary ~1.3 MB, SSL plus basic-auth built in; wetty tunnels over SSH with no read-only mode, tmate needs a third-party relay).
- No sudo on host: installed the official static `ttyd.x86_64` release binary to `~/.local/bin` (curl egress verified first); version `1.7.7-40e79c7`.
- Launcher guards fail fast: missing `WEB_SHELL_CREDENTIAL` or malformed `user:pass` exits 2; busy port exits 1; `tmux new -A -s` makes every browser tab share one session.
- Verification honesty: a plain HTTP GET never spawns the pty (by design), so the WS layer was tested with a real handshake. Two findings from the binary plus client source: the WS subprotocol must be `tty`, and the first message must carry the server-issued `/token` (raw credential is ignored, no spawn). Final proof run: `401/401/200` on HTTP, `101 Switching Protocols` with `Sec-WebSocket-Protocol: tty`, server log `started process`, tmux session listed, typed SMOKE echoed back through the pty.
- The stray `0` echo in raw captures is my test harness's INPUT-frame prefix byte, not a product defect; the real xterm client frames it correctly.
- Assumption A1: cloudflared fronting plus Access policy is the Manager's side (docs give the exact command); localhost bind plus basic-auth is the second layer, never the only one.
- QA hotfix (2026-12-09, F1–F4): replaced the launcher with the hardened version — split auth check validates user (non-empty, no spaces) and password (min 8 non-whitespace chars) separately instead of the length-9 shortcut; port check captures `ss -ltnH` once (no `grep -q` under pipefail, no SIGPIPE 141) and matches exact port boundaries across localhost plus wildcard binds (127.0.0.1, 0.0.0.0, `*`, `[::]`, `[::1]`); `WEB_SHELL_PORT` must be canonical 1–65535 (rejects `0`, leading zeros, overflow, regex payloads); `WEB_SHELL_SESSION` charset-pinned so tmux never sees `.`, `:`, or leading `-`; `~/.local/bin` prepended for non-login shells so `ttyd` resolves. Docs security note now states the `ttyd -c` argv visibility. Full matrix green: 18 negative cases exit 2, both bind families exit 1, prefix ports clean, live WS pty prints both real version strings with exit 0.
- Brainstorm reference: no Option/Tradeoff labels arrived with this turn's task context, so there is no O1/T1–T3 selection to record. The design instead follows the prior discovery report (`context-reports/task-457-systemd-osc52-discovery.md`): hash-cached `ttyd -I` injection chosen over compiling ttyd from source (no sudo) and over committing 180 KB minified HTML; `EnvironmentFile` 0600 over inline `Environment=`; `KillMode=process` so rotation never kills running agents.
- Implementation correction (logged, not hidden): the prescribed `tmux -t "=<session>"` exact-name prefix fails on this host's tmux 3.6 (`no such window: =web`, child exit 1, confirmed via direct `--tmux-attach` run). Replaced both occurrences plus the `attach-session` target with plain `-t "$SESSION"` — safe because `validate_session_name` already rejects `.`, `:`, and leading `-`, making the name unambiguous. Re-ran `bash -n`, restarted the unit, and the full live E2E went green with zero other changes.
- Pre-closure review cleanup (2026-12-09): removed unused `import sys` from `tests/test_web_shell.py:10` and recorded Option O1 (Tradeoffs T1–T3) traceability matching `services/DECISIONS.md` ADR-003 and `scripts/DECISIONS.md` ADR-007.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `b52314c0c381763c7cbc646707cff3d215c942c8`
<!-- END_GIT_DIFF -->
