# Browser IDE (`code-server`) + Side-by-Side Hands Workflow

Run VS Code in the browser via `code-server` bound strictly to loopback (`127.0.0.1:8080`) under a `systemd --user` service, paired with the integrated right-side terminal running Hands CLI launchers (`agy-hands`, `oc-hands`, `grok-hands`) and Brain ACP Chat (`http://127.0.0.1:8110`).

## 1. User-Level Install (No Root Required)

```bash
CODE_SERVER_VER="4.151.0"  # replace with latest release from github.com/coder/code-server/releases
mkdir -p ~/.local/lib ~/.local/bin
curl -fsSL "https://github.com/coder/code-server/releases/download/v${CODE_SERVER_VER}/code-server-${CODE_SERVER_VER}-linux-amd64.tar.gz" \
  | tar -xz -C ~/.local/lib
ln -sfn "$HOME/.local/lib/code-server-${CODE_SERVER_VER}-linux-amd64" "$HOME/.local/lib/code-server"
ln -sfn "$HOME/.local/lib/code-server/bin/code-server" "$HOME/.local/bin/code-server"
code-server --version
```

## 2. Loopback Configuration

Generate a strong password locally (never commit real credentials to any repository file):

```bash
python3 -c 'import secrets; print(secrets.token_hex(12))'
```

Write `~/.config/code-server/config.yaml` with `chmod 600`:

```bash
mkdir -p ~/.config/code-server
chmod 700 ~/.config/code-server
cat > ~/.config/code-server/config.yaml <<'EOF'
bind-addr: 127.0.0.1:8080
auth: password
password: <your-generated-password>
cert: false
EOF
chmod 600 ~/.config/code-server/config.yaml
```

## 3. `systemd --user` Service

Install `services/code-server.service` and enable user lingering so the IDE survives SSH disconnects:

```bash
mkdir -p ~/.config/systemd/user
cp services/code-server.service ~/.config/systemd/user/code-server.service
systemctl --user daemon-reload
systemctl --user enable --now code-server.service
sudo loginctl enable-linger "$USER"
```

Service management:

```bash
systemctl --user status code-server.service
systemctl --user restart code-server.service
systemctl --user stop code-server.service
systemctl --user start code-server.service
journalctl --user -u code-server.service -f
```

## 4. Remote Access (SSH Tunnel or Cloudflare Access)

Keep `bind-addr: 127.0.0.1:8080` loopback-only. Access remotely over an SSH tunnel:

```bash
ssh -N -L 8080:127.0.0.1:8080 <user>@<host>
```

Or expose `http://127.0.0.1:8080` behind Cloudflare Tunnel + Cloudflare Access so edge auth sits in front of `code-server`'s password gate.

## 5. Side-by-Side Hands Development Workflow

1. Open `/home/<user>/cognitive-lead-hq` (or your target project) in `code-server` at `http://127.0.0.1:8080` with source files, task files, and git diffs on the left.
2. Open the integrated terminal panel on the right (``Ctrl+` ``) and source `scripts/shell-aliases.sh` (or use your login shell where aliases are installed) to launch `agy-hands`, `oc-hands`, or `grok-hands`.
3. Open Brain ACP Chat (`http://127.0.0.1:8110`, served by `services/brain-viewer.service`) in a side-by-side browser tab for voice notes, text prompts, Focus/Fullscreen mode, and inline Markdown/OpenUI selection review comments (`> **MANAGER REVIEW:**`).

## 6. Upgrade & Uninstall

Upgrade by unpacking the new tarball into `~/.local/lib/`, updating the `~/.local/lib/code-server` symlink, and restarting the service:

```bash
systemctl --user restart code-server.service
```

Uninstall:

```bash
systemctl --user disable --now code-server.service
rm -f ~/.config/systemd/user/code-server.service ~/.local/bin/code-server ~/.local/lib/code-server
rm -rf ~/.local/lib/code-server-* ~/.config/code-server
systemctl --user daemon-reload
```
