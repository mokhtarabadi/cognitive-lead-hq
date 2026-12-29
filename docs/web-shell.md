# Web shell (ttyd plus tmux, OSC 52 clipboard)

One browser tab that drops you into a shared tmux session on this host, so
`agy` and `grok` run from any browser — including a phone.

## Systemd user service (recommended)

Install once; the shell survives logout and reboots:

```bash
mkdir -p ~/.config/systemd/user
cp services/web-shell.service ~/.config/systemd/user/web-shell.service
mkdir -p ~/.config/web-shell
chmod 700 ~/.config/web-shell
printf 'WEB_SHELL_CREDENTIAL=%s\nWEB_SHELL_PORT=7681\nWEB_SHELL_SESSION=web\n' \
  "manager:$(python3 -c 'import secrets;print(secrets.token_urlsafe(18))')" \
  > ~/.config/web-shell/env
chmod 600 ~/.config/web-shell/env
systemctl --user daemon-reload
systemctl --user enable --now web-shell.service
```

Watch it and rotate the credential without killing agents:

```bash
journalctl --user -u web-shell.service -f   # logs
systemctl --user restart web-shell.service   # rotate credential, tmux sessions survive (KillMode=process)
systemctl --user is-active web-shell.service # must print: active
```

## Manual foreground launch (fallback)

```bash
WEB_SHELL_CREDENTIAL='you:a-long-password' bash scripts/web-shell.sh
```

Open `http://127.0.0.1:7681`, log in with the same credential. The port binds
to localhost only; nothing is exposed until you front it (below).

Options via env (validated at startup; a malformed value exits 2):

| Variable                  | Default    | Purpose                                                                                                    |
| ------------------------- | ---------- | ---------------------------------------------------------------------------------------------------------- |
| `WEB_SHELL_PORT`          | `7681`     | Loopback TCP port                                                                                          |
| `WEB_SHELL_SESSION`       | `web`      | Shared tmux session name                                                                                   |
| `WEB_SHELL_FONT_SIZE`     | `16`       | Desktop font size, 8..48                                                                                   |
| `WEB_SHELL_MAX_CLIENTS`   | `4`        | Concurrent ttyd clients, 1..64                                                                             |
| `WEB_SHELL_CHECK_ORIGIN`  | `1`        | Enforce a matching WebSocket `Origin` (`-O`); tunnel-verified, set `0` only if a proxy rewrites the Origin |
| `WEB_SHELL_SCROLLBACK`    | `10000`    | xterm scrollback lines, 100..100000                                                                        |
| `WEB_SHELL_RENDERER`      | `dom`      | `webgl`, `canvas`, or `dom`. Default `dom` joins Persian and Arabic letterforms.                             |
| `WEB_SHELL_SIDEBAR`       | `1`        | Mouse-clickable sessions sidebar (`0` disables)                                                            |
| `WEB_SHELL_FILE_ROOTS`    | unset      | Colon-separated extra file-read roots for `POST /api/tmux/file`. Broad roots such as `$HOME` and `/` stay forbidden. |
| `WEB_SHELL_LOG_DIR`       | unset      | Opt-in session transcript directory (see Session logging)                                                  |
| `WEB_SHELL_LOG_MAX_BYTES` | `10485760` | Rotate a log file at this size, 1024..1073741824                                                           |
| `WEB_SHELL_LOG_KEEP`      | `5`        | Newest rotated log files kept, 1..100                                                                      |

## Put it behind cloudflared

On this host (tunnel origin):

```bash
cloudflared tunnel --url http://127.0.0.1:7681
```

Prefer a named tunnel plus a Cloudflare Access policy (PIN or email OTP) in
front of the public hostname — basic-auth alone is the second layer, not the
only one.

The public URL must be `https://`: the browser Clipboard API only runs in a
secure context, so OSC 52 auto-copy works over `https://` (cloudflared) or
`http://127.0.0.1` but NOT over plain non-localhost HTTP.

## Copy and paste (including OSC 52 for TUIs)

Native xterm.js selection always works:

- Select text with the mouse to copy (desktop shows a ✂ overlay on copy).
- Paste: `Ctrl+Shift+V` or right-click (Linux/Windows); `Cmd+V` on macOS.
- On mobile: long-press to select, use the browser copy/paste menu.

Automatic clipboard writes from fullscreen TUIs (OpenCode, Claude Code
`/copy`, Neovim) go through the OSC 52 bridge:

- `scripts/web-shell-osc52.js` is injected into the served `ttyd -I`
  index page and copies decoded OSC 52 payloads via the Clipboard API.
- `tmux` is wired per connection (`--tmux-attach`): `allow-passthrough on`
  lets DCS-wrapped app sequences through, `set-clipboard on` syncs
  tmux copy-mode, and `xterm*:clipboard` is appended to
  `terminal-features` once.
- The bridge is write-only: OSC 52 read queries (`?`) are blocked, so a
  remote shell can never read your browser clipboard; payloads over 1 MiB
  are dropped; when async clipboard is blocked (Safari, strict mobile
  browsers) a 1-tap fallback toast button appears instead.

Mouse mode is enabled on the web session automatically (`mouse on`), so
wheel scrolling, pane taps, and copy-mode selection work from a phone
too. Hold `Shift` while dragging to select natively in xterm.js instead.

Copy-mode search from the phone toolbar: tap `Copy mode`, then `^R`
and type the term (tmux's default emacs keytable starts a backward
search). At a shell prompt `^R` is reverse-i-search.

## Inside the shell

Source the Hands wrappers once per tmux session so every pane gets the
approved defaults:

```bash
source scripts/shell-aliases.sh
grok --version
agy --version
```

`agy` and `agy acp` inject `--agent cognitive-executor`, omitting
`--dangerously-skip-permissions` by default unless `AGY_SKIP_PERMISSIONS=1`.
Interactive `grok` / `grok-hands` injects `--always-approve` without `--agent`,
reading `[agent] name = "cognitive-executor"` from `~/.grok/config.toml`.
`grok agent`, `agent-host`, and `leader` pass through untouched.
`oc-hands` is `opencode`. ZAC deny rules still block
`git add/checkout/commit/push`. Other subcommands (`mcp`, `plugin`, `update`,
`--help`, login/logout) pass through untouched.

## On a phone

`scripts/web-shell-mobile.js` is injected into the same cached index,
right after the OSC 52 bridge, and it only activates on coarse
(touch) pointers. A desktop browser with a fine pointer gets the
page exactly as before: no wrapper, no toolbar, no resize.

On a phone it provides:

- Auto font size: 14px in portrait, 15px in landscape (short side
  up to 520px), applied through `window.term` and refit on rotation
  or virtual-keyboard resize. Tablets keep `WEB_SHELL_FONT_SIZE`.
- A bottom touch toolbar with 44px targets and safe-area padding:
  Esc, Tab, Ctrl-C, Ctrl-D, arrow keys, PgUp/PgDn, plus one-tap tmux
  Detach, Copy mode, and `^R` search. Keys go out as fixed ttyd INPUT
  frames over the page WebSocket, so they work against the same tmux
  session.
- `viewport-fit=cover` for notched screens, and a screen wake lock
  while the page is visible where the browser supports it (older
  Safari simply skips it and reconnects on wake as before).
- Add to Home Screen: the page carries a web app manifest (standalone
  display, dark theme), Apple mobile meta tags, and a generated
  180x180 PNG icon, so the shortcut opens fullscreen without the URL
  bar. Everything is a `data:` URI because `ttyd -I` serves a single
  HTML document. On Android use the browser menu's Add to Home Screen
  (no service worker is served, so Chrome shows no install banner);
  on iOS use Share, then Add to Home Screen.

Clipboard copy from TUIs still needs HTTPS (a secure context), so
front the fixed port with cloudflared as above before expecting
OSC 52 copy on the phone. The toolbar itself needs no extra setup.

One membership caveat: every tab joins the same tmux session at the
smallest attached client size, so a phone can shrink the window for
the desktop too. If that bothers you, run a second foreground
instance for the phone on its own port and session, behind its own
cloudflared URL:

```bash
WEB_SHELL_PORT=7682 WEB_SHELL_SESSION=web-mobile bash scripts/web-shell.sh
cloudflared tunnel --url http://127.0.0.1:7682
```

## Sessions sidebar

The served page includes an in-place `Ctrl+b s` tmux tree sidebar
(`WEB_SHELL_SIDEBAR=1`, the default) backed by a stdlib-only loopback proxy
(`scripts/web-shell-proxy.py`):

- Desktop: a 260px rail that can be collapsed (the choice persists in
  `localStorage`) and refits the terminal.
- Phone (max-width 859px): a slide-over drawer with a backdrop, closed
  by `Escape` or a backdrop tap.
- Expandable hierarchy: `sessions -> windows -> panes` (split panes appear
  under their window automatically, and active copy/view-mode panes show a
  `[mode]` indicator).
- Clicking any session, window, or pane calls `POST /api/tmux/switch` in-place
  for that browser tab (`clws_client` -> `@clws_tty_<id>`) with zero page
  reloads and zero WebSocket disconnects. Other tabs stay on their own target.
- `+` on a session calls `POST /api/tmux/new-window`; `+ New session` validates
  the name and calls `POST /api/tmux/new-session` in-place; `Paste` sends
  clipboard text to the terminal.
- `×` on a session row is a two-click close control (`×` -> `?`, auto-reset
  after `4s`) calling `POST /api/tmux/kill-session`. When the target session
  has attached browser tabs or tmux clients, the proxy switches every live
  client to a deterministic surviving session (`web` if present, else first
  sorted) before closing with exact `=<session>` targeting. The last remaining
  session cannot be closed (`×` is disabled in the UI and the proxy returns
  HTTP `409`). Pressing `Escape` cancels confirmation only when the armed `?`
  button has focus so TUI `Escape` stays untouched.
- The sidebar re-validates every payload and renders with `textContent` only,
  never markup. Global bare `refresh-client -S` hooks and the old `OSC 2`
  title serializer are removed so detached creates never trigger
  `(null):0: no current client`.
- Set `WEB_SHELL_SIDEBAR=0` to bypass `scripts/web-shell-proxy.py`, exec
  `ttyd` directly, and serve the page without the sidebar.

## Theme, fonts, and focus mode

- `Alt+Shift+L` toggles Light/Dark mode and persists the choice (`web-shell-theme`). The terminal xterm palette updates live (no reload) using the Graphite Desk Light/Dark ANSI tokens.
- `Alt+Shift+F` toggles Focus Mode (hides sidebar/mobile bar and expands the terminal). A floating `Show controls` / `Fullscreen` pill remains reachable while focused. `Escape` closes only an open mobile drawer and never exits Focus Mode (TUI-safe).
- Google Fonts v2 CDN (`Inter`, `JetBrains Mono`, `Vazirmatn`, `display=swap`) is injected into the cached `ttyd` index in BOTH sidebar and non-sidebar modes. `ttyd` 1.7.7 truncates the comma-separated `-t fontFamily` value, so `scripts/web-shell-rtl.js` restores `"JetBrains Mono", "Vazirmatn", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`, explicitly loads those faces, and refreshes the terminal.
- Default renderer is `WEB_SHELL_RENDERER=dom`. Set `WEB_SHELL_RENDERER=webgl` only when the GPU renderer is required and disconnected Arabic letterforms are acceptable.
- `Alt+Shift+R` opens the RTL Reading Drawer. Persian and Arabic paragraphs use `dir="rtl"`. Paths, URLs, flags, and file names stay isolated `dir="ltr"` code tokens. The xterm grid itself stays LTR so TUI cursor geometry is unchanged.
- The proxy adds baseline HTTP security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`) to API/auth responses and to proxied HTTP responses.

## Persian / Arabic rendering and OS prerequisites

- **Host runtime:** `scripts/web-shell.sh --tmux-attach` forces `LANG=C.UTF-8` when `LANG` is not UTF-8 and runs `tmux -u`, then propagates the locale with `tmux set-environment -g LANG` so Persian/Arabic glyphs pass cleanly through tmux to xterm.js.
- **Linux workstation/host:** `sudo apt update && sudo apt install -y fonts-vazirmatn libfribidi-bin` (optional `fribidi` for visual bidi piping in CLI scripts). The launcher defaults to `WEB_SHELL_RENDERER=dom` so the browser shapes Persian and Arabic. `scripts/web-shell-rtl.js` syncs the Vazirmatn fallback and provides the `Alt+Shift+R` reading drawer.
- **Windows workstation:** use Windows Terminal, install `JetBrains Mono` and `Vazirmatn`, configure JetBrains Mono with Vazirmatn as fallback (DirectWrite handles Arabic/Persian shaping), and use UTF-8 (`chcp 65001`, or `LANG=C.UTF-8` inside WSL2).

## Modern TUI keyboard and copy/paste

- `extended-keys on` with `extended-keys-format csi-u` is set on the tmux
  server, and `terminal-features` carries one `xterm*:extkeys` entry.
- `terminal-features` also carries one `xterm*:hyperlinks` entry so OSC 8 file links stay clickable.
- `history-limit` is 50000 for long agent output.
- `rightClickSelectsWord=false`, so right-click pastes instead of
  selecting a word.
- `Ctrl+Shift+C` copies, `Ctrl+C` with a selection copies instead of
  sending SIGINT, `Ctrl+Shift+V` pastes, and `Cmd+C`/`Cmd+V` work on Mac.
- `Shift+Enter` sends CSI u (`ESC [ 13 ; 2 u`) so TUIs can distinguish
  it from plain `Enter`.

## Clickable file links

- `scripts/web-shell-filelinks.js` turns OSC 8 `file://` links, `~/` paths, and wrapped plain paths into clickable ranges. Any `scheme://` URI is masked so foreign hosts and web links stay unowned here. A wrapped path stays clickable on every continuation row. Hard-wrapped TUI rows with `isWrapped: false` are stitched across at most 4 rows after box borders and right-aligned timestamps are stripped, so a path split by a popup box or a timestamp stays one link.
- On mouse-reporting fullscreen TUIs (`mouse_any=1`, `mouse_sgr=1`), capture-phase `mousedown`, `mouseup`, and `click` intercept a matched file cell so the click copies or previews instead of leaking SGR mouse reports to the PTY. Non-file cells, including `[Copy]`, `[Esc]`, blank cells, and timestamps, pass through untouched. A drag of 6px or more cancels the click. `Shift+Drag` keeps native selection. A plain click copies the UTF-8 file through `POST /api/tmux/file`, including the sidebar `client_id` when present. `Alt+Click`, or the toast `Preview` button, opens the preview drawer. The script polls for `window.term` for up to 60 seconds and also binds on the first capture-phase click. JSON errors, including `403` and `404`, show the server message plus `Copy path` and `Dismiss`. `Copy path` writes the clicked raw path. Success toasts auto-dismiss after 5 seconds. `Escape` closes the drawer and returns focus to the terminal only while the drawer is open.
- The proxy resolves the active pane directory from `client_id` or `pane_id`. Relative paths resolve against that directory. Allowed roots are the pane git root and any safe directory listed in `WEB_SHELL_FILE_ROOTS`. `$HOME`, `/`, nested system directories such as `/etc/ssh`, and sensitive directories such as `$HOME/.ssh` are rejected unless an explicit safe extra root matches.
- Secret names and directories are denied, including `.env`, `.env.local`, private keys, `*.pem`, `planner-users.json`, and `.git/config`. `.env.example`, `.env.sample`, and `.env.template` remain readable. Traversal, symlink escapes, directories, FIFOs, binaries, and non-UTF-8 files fail closed. Files larger than 1 MiB return `413`.
- `WEB_SHELL_SIDEBAR=0` skips the proxy. A file-link click then shows a proxy-required notice and does not throw.

## Agent notifications

- `scripts/web-shell-notify.js` watches the active pane stream for `OSC 9` (skipping `OSC 9;4` progress), `OSC 777;notify`, `OSC 99` including two-part base64 payloads, and a standalone `BEL`. tmux `ESC P tmux;` passthrough is unwrapped once. `OSC 99` capability probes, window-title OSC sequences, and OSC payloads larger than 4 KiB are ignored, and an oversized sequence never leaks its trailing `BEL` as a new alert.
- Background panes are covered by tmux `window_bell_flag` and `session_alerts` on the sidebar tree. Alerting rows show a bell dot. A notification fires once on the rising edge, not on every poll and not for bells that were already set on first load. While the tab is hidden, the sidebar refreshes every 10 seconds only when alerts are enabled.
- The authenticated proxy serves a zero-cache `/sw.js` for desktop and Android. The worker handles install, activate, and notification click only. It does not cache responses. A click focuses the shell and asks the sidebar to switch to the alerting session.
- The sidebar `Alerts` button opens a settings popover. Permission is requested only when the operator clicks `Enable permission`. Defaults keep alerts off, suppress them while the tab is focused, include terminal BEL, and leave the chime off.
- Optional agent config, when the operator wants those CLIs to emit desktop notifications: OpenCode `"attention": {"notifications": true}`; Gemini CLI `"general": {"enableNotifications": true}`.

## Auto-reconnect, icon buttons, PWA & font zoom

- **Two-tier reconnect (`scripts/web-shell-reconnect.js`):** Works in both `WEB_SHELL_SIDEBAR=1` and `WEB_SHELL_SIDEBAR=0`. After a `/ws` close (including clean `1000` and abnormal `1006`), waits `400ms` grace, probes `GET /token` with exponential backoff (`1s..15s`), halts immediately on `401`/`403` (`Session authentication required — reload to sign in`), tries Tier 1 in-place recovery via synthetic `Enter` on `window.term.textarea` (`2500ms` wait), and falls back to Tier 2 reload capped at `3` reloads per `60s` (`sessionStorage` `clws_reload_guard_v1`). A standalone `#web-shell-reconnect-banner` shows status and icon-only `Retry now`/`Reload` actions, while `scripts/web-shell-sidebar.js` syncs `#web-shell-conn-dot`, status text, and tmux tree refresh.
- **Icon-first chrome & Chrome-installable PWA:** `scripts/web-shell.sh` loads pinned `bootstrap-icons@1.11.3` CSS with verified SHA-384 SRI in both sidebar modes. With `WEB_SHELL_SIDEBAR=1`, `scripts/web-shell-proxy.py` serves public `GET`-only `/manifest.webmanifest` (`id: "/?app=cognitive-web-shell"`, `display: "standalone"`), `/icon.svg`, `/apple-touch-icon.png`, `/icon-192.png`, `/icon-512.png`, and `/icon-maskable-512.png` (keeping `/`, `/sw.js`, `/ws`, `/token`, and `/api/tmux/*` strictly behind Basic Auth `401`). With `WEB_SHELL_SIDEBAR=0`, the launcher emits an upgraded `data:` URI manifest containing `192x192`, `512x512`, `maskable-512`, and SVG icons. Sidebar `#web-shell-install-app` surfaces Chrome's `beforeinstallprompt` cleanly.
- **Terminal typography & zoom:** Desktop defaults to `WEB_SHELL_FONT_SIZE=16`; mobile phones default to `14px` portrait / `15px` landscape. Sidebar `A-`/`Auto`/`A+` controls adjust terminal font size within `10..28px` and persist `clws_font_size_v1` in `localStorage`, taking precedence over mobile auto-sizing until reset to `Auto`.

## File transfer and images

Zmodem, trzsz, and Sixel are enabled only when the host has the
binaries. Otherwise the launcher prints a `skip:` line and leaves the
ttyd option off, so the page never advertises a handler that cannot
work.

```bash
sudo apt-get install lrzsz libsixel-bin   # enables Zmodem and Sixel
# optional faster transfers: install trzsz
```

- Download to the browser: `sz path/to/file` starts a Zmodem transfer
  that the ttyd frontend offers as a browser download.
- Upload from the browser: run `rz`, then pick the file in the dialog.
- Preview an image inline: `img2sixel image.png`.
- `trzsz` is enabled when `trzsz` (or `trz` plus `tsz`) is installed.

## Session persistence (tmux-resurrect + tmux-continuum)

`scripts/web-shell.tmux.conf` is the canonical source, installed as
`~/.config/tmux/tmux.conf`:

- Plugins live in `~/.config/tmux/plugins/tmux-resurrect` and
  `~/.config/tmux/plugins/tmux-continuum` (pinned commits are recorded
  in `scripts/DECISIONS.md` ADR-014).
- Saved layouts: `~/.local/share/tmux/resurrect/last`.
- `@continuum-restore off`: boot restore is handled by the bounded
  `scripts/web-shell-tmux-restore.sh` wrapper instead (20s default
  timeout, once-per-server `@web_shell_restored` guard, process-group
  cleanup), so a `/ Restoring...` spinner can never hang the status bar.
- `@continuum-save-interval 15` snapshots every 15 minutes.
- Sourcing is guarded with `if-shell`, so removing the plugin
  directories degrades cleanly.
- Rollback: remove the plugin lines (or the whole file) and the plugin
  directories; tmux keeps running with its defaults.

## Session logging (opt-in)

Set `WEB_SHELL_LOG_DIR` to an absolute directory to record pane
transcripts.

For the systemd user service, add the variable to
`~/.config/web-shell/env` (never point it at `~/.config/web-shell` itself),
then restart the unit:

```bash
echo 'WEB_SHELL_LOG_DIR=/home/you/web-shell-logs' >> ~/.config/web-shell/env
systemctl --user restart web-shell.service
```

For a manual foreground launch:

```bash
WEB_SHELL_CREDENTIAL='you:a-long-password' \
  WEB_SHELL_LOG_DIR="$HOME/web-shell-logs" bash scripts/web-shell.sh
```

- Off by default: no `pipe-pane` sink is opened without the variable,
  and a second client does not duplicate an existing sink.
- Files: `<session>-<UTC timestamp>-<seq>.log`, mode `0600`, directory
  `0700`, rotated at `WEB_SHELL_LOG_MAX_BYTES`, keeping the newest
  `WEB_SHELL_LOG_KEEP` files.
- The credential directory `~/.config/web-shell` is rejected as a log
  target.
- **Secrets warning:** a transcript captures everything printed or
  pasted in the pane, including tokens, API keys, and passwords. Treat
  log files as secrets, disable by unsetting `WEB_SHELL_LOG_DIR` and
  restarting, and delete old files you no longer need.

## Security notes

- Binds `127.0.0.1` only; check with `ss -ltn | grep 7681`.
- Unauthenticated requests get HTTP 401 (verified in task 457).
- `-O` enforces a matching WebSocket `Origin` (verified through a
  cloudflared quick tunnel: matching Origin upgrades, forged Origin is
  rejected), and `-m` caps concurrent clients (default 4).
- The `0600` env file holds the credential (never commit it, never paste it
  in chat); `ttyd -c` still shows it in local process listings (`ps`), so
  run on a trusted single-user host and pair with Cloudflare Access.
- Every browser tab joins the SAME tmux session — detach with `Ctrl-b d`;
  the session (and your agents) keeps running.
