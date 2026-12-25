---
tags: [workflows, dependencies, systemd, opencode]
---

# Upstream Upgrade Dependency Sync

After EVERY upstream git-pull upgrade of a deployed server, sync venv dependencies BEFORE restarting the service.

1. `systemctl --user stop <service>` to halt crash loops.
2. Run `uv sync --frozen` in the server directory.
3. Verify every declared import resolves.
4. Restart the service and confirm `NRestarts=0` plus a clean port response.

Never run telegram's own pytest suite. Live-network tests hang.

The full install refresh chain lives in `workflows/global-install-upgrade`, which is the single source of truth.
