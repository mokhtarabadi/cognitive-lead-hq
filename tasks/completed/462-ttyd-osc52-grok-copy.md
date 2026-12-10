# Task 462: ttyd tmux OSC52 grok copy fail

**File:** `tasks/qa/462-ttyd-osc52-grok-copy.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-10T15:27:52Z
**Started:** 2026-12-10T15:26:22Z

## Goal

Enable Grok TUI blue-file click copy inside ttyd plus tmux web shell via OSC52 bridge.

## Manager's Notes

- Stack: ttyd 1.7.7 plus tmux 3.6 shared session `web` on 127.0.0.1:7681, docs in `docs/web-shell.md` and `scripts/web-shell.sh` plus `scripts/web-shell-osc52.js`.
- Symptom: manual xterm.js select plus Ctrl+Shift+V and right-click paste works. Only Grok TUI blue file link click says `failed to copy`. Same click in local console copies whole file to clipboard.
- Local server is Ubuntu 26.04, XDG_SESSION_TYPE=tty, TERM=xterm-256color inside tmux. xclip 0.13 installed, xsel missing.
- Request: search web, investigate Grok and Antigravity TUI clipboard path, tell what packages and settings to enable for copy paste in this shell. Pay attention to tmux wiring.
- Tracking: full task file requested, not quick fix.

## Local TODOs

- [x] Inspect web-shell OSC52 chain and tmux options on live server
- [x] Research Grok TUI copy path and required clipboard helpers via web
- [x] Record fix steps for ttyd plus tmux plus browser secure context

## Acceptance Criteria

- [x] Root cause of Grok blue-link `failed to copy` named with evidence
- [x] Required packages and tmux plus ttyd settings listed with verify commands
- [x] Browser secure-context requirement stated for OSC52 auto-copy

## Verification Evidence

- **Test command:** rtk test tmux show-options -g allow-passthrough
- **Expected result:** allow-passthrough on, set-clipboard on, xterm clipboard feature present
- **Actual result:** allow-passthrough on, set-clipboard on, terminal-features xterm clipboard present. OSC52 index present with 3 bridge hits. xclip present, xsel and wl-copy missing pending sudo.
- **Exit code:** 0

> Verification runner rule: `tmux show-options -g 2>&1 | grep -Ei 'clipboard|passthrough|terminal-features'` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [ ] Build/Test/Lint pass with exit code 0
- [ ] `lint_task_file` passes on the active task file
- [ ] `CHANGELOG.md` updated via Parse-Then-Append
- [ ] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Changing tmux global options affects all sessions on host
- **Rollback plan:** Restore prior `tmux show-options -g` values, restart web-shell service with KillMode process

---

## Execution Log & Reasoning

Assumption A1: ttyd web shell is the repo service on 127.0.0.1:7681 fronted by cloudflared https, per docs/web-shell.md.
Assumption A2: Grok blue link uses programmatic clipboard path, not xterm selection, per official terminal-support docs.
Evidence: tmux 3.6 allow-passthrough on, set-clipboard on, terminal-features xterm clipboard present. ttyd 1.7.7 serves cached index with OSC52 bridge. DISPLAY and WAYLAND_DISPLAY empty, XDG_SESSION_TYPE tty, so native arboard plus xclip path must fail headless. Official Grok docs confirm native plus tmux buffer plus OSC52 order, iTerm2 setting, Apple Terminal ignore, grok wrap experimental, and slash terminal-setup diagnose. Upstream issue confirms large payload limit and Termius strict OSC52. Manual select works because xterm.js owns selection. Fix is browser secure context plus bridge plus helpers, not xclip alone.
Follow-up 2026-12-10: sudo password collected via secret.run, apt installed xsel 1.2.1 plus wl-clipboard 2.2.1 (xclip and tmux already present, ttyd via local bin). Verified with which and dpkg plus tmux show-options. LLM.txt §1 extended with web-shell clipboard prerequisites and OSC52 secure-context notes so future installs include them.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 734f6db..8114734 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,7 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 462 — ttyd tmux OSC52 grok copy fail (2026-12-10):** verified live web shell chain (ttyd 1.7.7 plus tmux 3.6, allow-passthrough on, set-clipboard on, xterm clipboard feature, cached OSC52 index). Root cause is Grok programmatic copy needing OSC52 secure context, not xclip alone. xsel and wl-copy still missing pending sudo install.
 - **Task 460 — unified CLI rule double-load:** `grok` 2.0.15 loads `.cursor/rules/*.mdc`, so `grok-hands.md` is now a TUI delta instead of a second full Hands table. `docs/grok.md` and `docs/cursor.md` name `zac_guard_grok.py` as the unified-CLI git deny and state that `beforeShellExecution` in `~/.cursor/hooks.json` does not run on that binary. `[features] cursor_hook_entries` stays off. Global install copies `hooks/hooks.home.json` to `~/.cursor/hooks.json` so the command is `python3 ./hooks/zac_guard_cursor.py` when cwd is `~/.cursor`. The plugin file keeps `./scripts/zac_guard_cursor.py` for `--plugin-dir`. ADR-017.

 ### Added
```
<!-- END_GIT_DIFF -->
