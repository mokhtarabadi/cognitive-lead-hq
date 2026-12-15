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

Options via env: `WEB_SHELL_PORT` (default 7681),
`WEB_SHELL_SESSION` (default `web`, shared by every tab that connects).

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

Optional mouse selection inside tmux copy-mode:

```bash
tmux set -g mouse on
```

Hold `Shift` while dragging to select in xterm.js instead.

## Inside the shell

Source the Hands wrappers once per tmux session so every pane gets the
approved defaults:

```bash
source scripts/shell-aliases.sh
grok --version
agy --version
```

`agy` and `agy acp` inject `--agent cognitive-executor` (`agy` also injects
`--dangerously-skip-permissions`). `grok` and `grok agent` inject
`--agent cognitive-executor` (`grok` also injects `--always-approve`).
`oc-hands` is `opencode`. ZAC deny rules still block
`git add/checkout/commit/push`. Other subcommands (`mcp`, `plugin`, `update`,
`--help`, login/logout) pass through untouched.

## On a phone

`scripts/web-shell-mobile.js` is injected into the same cached index,
right after the OSC 52 bridge, and it only activates on coarse
(touch) pointers. A desktop browser with a fine pointer gets the
page exactly as before: no wrapper, no toolbar, no resize.

On a phone it provides:

- Auto font size: 12px in portrait, 14px in landscape (short side
  up to 520px), applied through `window.term` and refit on rotation
  or virtual-keyboard resize. Tablets keep `WEB_SHELL_FONT_SIZE`.
- A bottom touch toolbar with 44px targets and safe-area padding:
  Esc, Tab, Ctrl-C, Ctrl-D, arrow keys, PgUp/PgDn, plus one-tap tmux
  Detach and Copy mode. Keys go out as fixed ttyd INPUT frames over
  the page WebSocket, so they work against the same tmux session.
- `viewport-fit=cover` for notched screens, and a screen wake lock
  while the page is visible where the browser supports it (older
  Safari simply skips it and reconnects on wake as before).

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

## Security notes

- Binds `127.0.0.1` only; check with `ss -ltn | grep 7681`.
- Unauthenticated requests get HTTP 401 (verified in task 457).
- The `0600` env file holds the credential (never commit it, never paste it
  in chat); `ttyd -c` still shows it in local process listings (`ps`), so
  run on a trusted single-user host and pair with Cloudflare Access.
- Every browser tab joins the SAME tmux session — detach with `Ctrl-b d`;
  the session (and your agents) keeps running.
