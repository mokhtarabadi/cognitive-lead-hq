---
tags: [workflows, zed, acp]
---

# Zed + SSH Remote + persistent ACP daemons are the first-class Hands workspace (2026-12-12)

Zed Editor (Desktop/Mobile over SSH Remote) is the primary Hands workspace in Manual Mode, paired with the External Brain. All three CLIs run as switchable ACP v1 servers behind persistent daemons so SSH drops never kill in-flight work (upstream zed-industries/zed#60213).

- Daemon: scripts/acp_daemon.py (stdlib-only Unix-socket multiplexer, 0600 sockets in $XDG_RUNTIME_DIR/cognitive-lead-acp/, cached initialize, bounded offline FIFO replay on session/load, offline permission queueing never auto-approves, fs/terminal client caps stripped).
- Wrapper: scripts/acp-hands.sh (global ~/.config/opencode/scripts/); agy served WITHOUT --dangerously-skip-permissions so settings.json ZAC denies stay enforced; grok served as grok --no-auto-update agent --always-approve stdio (global flag position verified live).
- Units: acp-{opencode,agy,grok}.service (systemd --user, Restart=always, zero secrets). Status: acp-status or acp-hands.sh status (non-evicting).
- Zed config: ~/.config/zed/settings.json agent_servers from zed/settings.json.template (/ABSOLUTE_HOME substituted with $HOME at install).
- Reconnect workflow: daemon keeps child running while offline; on reconnect run workspace: reload if Zed shows the #60213 disconnected banner, or load the previous session (session/load replays offline updates); check tasks/qa/ for staged results.
- Runbook: docs/zed-acp.md; install section LLM.txt §7.8.
