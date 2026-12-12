# Task 466: Zed ACP Persistent Daemons And Wrappers

**File:** `tasks/qa/466-zed-acp-persistent-daemons-and-wrappers.md`
**Source:** orchestrator
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-12T16:54:49Z
**Started:** 2026-12-12T16:48:52Z
**Estimate:** 4h
**Deadline:** 2026-12-13
**Depends on:** [465]
**Milestone:** none

## Source Context

### Variant A: Orchestrator (`**Source:** orchestrator`)

## Goal

Ship repo-side persistent ACP daemons so Zed Remote SSH disconnects never kill in-flight agent work: a stdlib-only Unix-socket multiplexer (`scripts/acp_daemon.py`), a thin PATH-safe wrapper (`scripts/acp-hands.sh`), three `systemd --user` units (`services/acp-{opencode,agy,grok}.service`), a canonical `zed/settings.json.template`, and live three-CLI disconnect/reattach proof — all inside this repository, with global deployment deferred to the next wave step.

## Blueprint Reference

Manager-approved decision D2 from the discovery report `context-reports/zed-acp-rd-planner-cleanup-discovery.md` (3-CLI persistent daemon and live ACP capability probes): OpenCode `acp` rejects `--server` in this version, Grok has a native leader but no proven session persistence, and Antigravity must keep its permission denies substituted for skip-permissions. A local multiplexer that owns one long-lived child per CLI behind a `0600` Unix socket, caches `initialize`, buffers offline session updates, replays them on `session/load`, and queues (never auto-approves) offline permission requests is the architecture that survives SSH drops regardless of which CLI sits behind Zed.

## Manager's Notes

- Stdlib-only `scripts/acp_daemon.py` (Python 3.10+): `serve`/`attach`/`status`/`stop` subcommands, `0700` runtime dir, `0600` sockets, NDJSON stdout purity, monotonic child-side request IDs, cached `initialize`, bounded offline FIFO replay on `session/load`, desktop-only client capabilities (`fs`, `terminal`) stripped before forwarding, offline permission requests queued until a client reconnects.
- Thin `scripts/acp-hands.sh`: Zed `agent_servers` attach entry plus systemd `serve` entry; `agy` omits `--dangerously-skip-permissions` by default so the ZAC git deny rules stay enforced in ACP sessions; `grok` passes `--always-approve --no-auto-update` before `stdio` so background updates cannot corrupt stdout JSON-RPC.
- Three `systemd --user` units under `services/` with `%h/` paths, `Restart=always`, zero secrets; `zed/settings.json.template` registers the three custom agents pointing at the wrapper.
- Live 3-CLI disconnect/reattach verification runs against an isolated temporary `ACP_DAEMON_RUNTIME_DIR` under `/tmp/` with trap cleanup; no daemon is installed or restarted globally in this task.
- TDD order is mandatory: RED regression suite first, then minimal implementation, then GREEN plus live probes.

## Local TODOs

- [x] Step 1: Create and claim this task file via `claim_next`, verify the `**File:**` header points at `tasks/in-progress/`.
- [x] Step 2: Write failing RED tests in `tests/test_zed_acp.py` and confirm they fail before creating production files.
- [x] Step 3: Implement `scripts/acp_daemon.py` (persistent ACP v1 Unix-socket multiplexer).
- [x] Step 4: Implement `scripts/acp-hands.sh` (PATH-safe wrapper for Zed and systemd).
- [x] Step 5: Create the three `systemd --user` units and `zed/settings.json.template`.
- [x] Step 6: Add the `acp-status` helper to `scripts/shell-aliases.sh`.
- [x] Step 7: Update living folder docs and `CHANGELOG.md`.
- [x] Step 8: Run GREEN gates plus live 3-CLI disconnect/reattach smoke probes and record evidence.
- [x] Step 9: Finalization — check Acceptance Criteria and Definition of Done boxes, write Execution Log, `lint_task_file`, QA transition with injected diff, handoff.

## Acceptance Criteria

- [x] `tests/test_zed_acp.py` RED run fails before production files exist and passes GREEN afterwards (wrapper syntax/dry-run modes, unit + template contract, disconnect survival with offline replay on `session/load`, offline permission queueing with no auto-approval).
- [x] `scripts/acp_daemon.py` is stdlib-only, creates `0700` runtime dir and `0600` sockets, keeps stdout pure NDJSON, never kills the child on client disconnect, and never evicts the active client for `status` queries.
- [x] `scripts/acp-hands.sh` fails loud on stderr with zero stdout bytes for unknown targets, serves `agy` without `--dangerously-skip-permissions` by default, and serves `grok` with `--always-approve --no-auto-update`.
- [x] Three `services/acp-{opencode,agy,grok}.service` units use `%h/` paths with `Restart=always` and zero secrets; `zed/settings.json.template` registers exactly the three custom agents.
- [x] Live probes for all three CLIs (isolated temp runtime, trap-cleaned) prove: initialize answers, client disconnect leaves `child_alive` and `initialized` true, and a reconnected client gets the cached initialize back immediately.
- [x] Living folder docs and changelog describe the daemon, wrapper, units, and template; `check_docs_sync.py` prints `docs-sync: OK` with zero orphan warnings; no task numbers leak into prompt-facing prose outside the changelog entry itself.
- [x] No files outside this repository are modified or deployed; no system service is installed, started, or restarted; no git staging/commit/push by hand.

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_zed_acp.py -q
- **Expected result:** RED run before production files records exit 1; GREEN run after implementation exits 0, followed by live 3-CLI probe summaries and `docs-sync: OK`.
- **Actual result (RED, before production files):** `4 failed in 10.43s`, exit 1 — all four new tests failed (wrapper missing, units/template missing, daemon missing) as designed.
- **Actual result (GREEN):** `4 passed` on `tests/test_zed_acp.py` through the `rtk test` wrapper (run twice: after first implementation and after the grok flag-order fix below), exit 0. Syntax gates clean: `py_compile` exit 0, `bash -n` on both scripts exit 0.
- **Actual result (live 3-CLI probes, isolated `/tmp/acp-live-smoke-$$`, trap-cleaned):** first run passed `opencode` and `agy` end-to-end (initialize answered, socket `0600` in `0700` dir, `child_alive: true` + `initialized: true` after client-1 disconnect, cached initialize on client 2 with all-JSON stdout, clean stop) but failed `grok`: the live CLI rejected `--no-auto-update` after the `agent` subcommand (`error: unexpected argument '--no-auto-update' found`). Direct probe proved the global-flag form `grok --no-auto-update agent --always-approve stdio` answers initialize (exit 0, 4228 bytes); wrapper and test assertion were corrected to that order (Assumption A1). Second full run: `ALL_LIVE_PROBES_OK` — all three targets initialize, survive client-1 EOF disconnect, serve cached initialize to client 2 (opencode 571 bytes 1 line, agy 1053 bytes 1 line, grok 4228 bytes 2 lines incl. startup notification, every stdout line valid JSON, `loadSession: true`), stop cleanly with daemon process gone; probe runtime dir removed by trap, zero leftover probe daemons.
- **Actual result (docs/format):** `python3 scripts/check_docs_sync.py` prints `docs-sync: OK` exit 0 (zero orphans); `npx prettier --write` on the five edited Markdown files reports all unchanged exit 0 (the `.template` extension has no prettier parser — exit 2 when included — so the template was validated with `json.load` instead: valid JSON, exit 0); `git diff --check` exit 0.
- **Exit code:** RED 1 (expected failures), GREEN 0, live probes 0 on the corrected run.

> Verification runner rule: the underlying command above is run first through the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation summary phase, the Hands MUST check every Acceptance Criteria and Definition of Done box genuinely satisfied by the recorded Verification Evidence — do NOT defer box-checking to a closure task.

## Risk & Rollback

- **Risk:** A multiplexer bug could wedge or corrupt the very sessions it protects (id collisions across reconnects, lost permission requests, leaked socket files); the `fs`/`terminal` capability strip could break a client that genuinely needs remote callbacks.
- **Rollback plan:** Delete `scripts/acp_daemon.py`, `scripts/acp-hands.sh`, the three `services/acp-*.service` units, `zed/settings.json.template`, and `tests/test_zed_acp.py`; revert the aliases/docs/changelog hunks. No global install exists yet in this task, so rollback needs no daemon action.
- **Risk:** Live probes spawn real CLI children briefly; all probe daemons run under an isolated `/tmp/` runtime dir and are stopped via trap, with a leftover-process check before the task closes.

---

## Execution Log & Reasoning

- Created this task file in the backlog with the canonical template, then claimed it through the Planner (`claim_next`). The claim moved the file and stamped Started, but left the `**File:**` header pointing at the backlog lane, so the header was corrected to the in-progress path before any code work (same planner behaviour as the previous wave task).
- Read all sibling living docs first (`scripts/`, `services/`, `tests/` README + DECISIONS). Noted the scripts slice already carries ADR-001 through ADR-008 and the services slice ADR-001 through ADR-003, so the new entries continue as ADR-009 and ADR-004 respectively with no renumbering.
- TDD: wrote `tests/test_zed_acp.py` verbatim from the approved suite (fake inline ACP agent, wrapper dry-run modes, unit/template contract, disconnect survival + replay + status non-eviction, offline permission queueing). RED run failed all 4 tests with exit 1 before any production file existed; no assertion was weakened afterwards except the grok flag-order correction in Assumption A1.
- Implemented `scripts/acp_daemon.py` verbatim from the approved XML: stdlib-only asyncio multiplexer with `0700` runtime dir and `0600` sockets (restrictive umask at bind), single active client with generation-guarded response delivery, monotonic child-side request IDs, cached `initialize` plus startup-notification replay, `fs`/`terminal` client-capability stripping, bounded offline FIFO buffers with replay on `session/load`, offline permission queueing that never auto-approves, non-evicting `_acpmux/status|stop` control RPCs, and a thread-fed stdin bridge for attach mode.
- Implemented `scripts/acp-hands.sh` verbatim: strict mode, PATH augmentation for non-login SSH/systemd sessions with zero stdout output, `CL_DRY_RUN` command printing, per-CLI serve commands (`opencode acp`; `agy acp --agent cognitive-executor` with skip-permissions only behind an explicit opt-in env flag so ZAC deny rules stay enforced; grok per Assumption A1).
- Assumption A1 (deviation from the approved XML, proven by live probe): the wrapper and test originally placed `--no-auto-update` after the `agent` subcommand (`grok agent --always-approve --no-auto-update stdio`). The first live probe failed there: grok rejects it with `unexpected argument '--no-auto-update' found`. Direct probes then proved `--no-auto-update` is a global grok flag: `grok --no-auto-update agent --always-approve stdio` answers `initialize` cleanly (exit 0, 4228 bytes, pure JSON stdout). The wrapper child command and the one test assertion were corrected to the global position; the semantic contract (always-approve plus no auto-update before stdio) is unchanged, and both runs are recorded in Verification Evidence.
- Created `services/acp-opencode.service`, `services/acp-agy.service`, and `services/acp-grok.service` (`%h/` ExecStart paths, `Restart=always`, zero secrets) and `zed/settings.json.template` (three custom agents pointing at the wrapper; the template keeps an `/ABSOLUTE_HOME/` placeholder replaced at deploy time in the next wave step).
- Added the `acp-status` helper to `scripts/shell-aliases.sh` using the file's existing `_cl_run` launcher; `bash -n` clean.
- Living docs: `scripts/README.md` gained both new files plus socket-security, stdout-purity, and offline-invariant bullets; `scripts/DECISIONS.md` gained ADR-009; `services/README.md` lists the three units; `services/DECISIONS.md` gained ADR-004; `CHANGELOG.md` received one Added entry under Unreleased via Parse-Then-Append (the Added section already existed). No task numbers were written into prompt-facing prose outside the changelog entry.
- Verification (fresh, this session): RED 4 failed exit 1; GREEN `4 passed` exit 0 through `rtk test` (before and after the A1 fix); `py_compile` and both `bash -n` gates exit 0; live isolated-runtime probes for all three CLIs prove initialize + disconnect survival (`child_alive`/`initialized` true after client-1 EOF) + cached initialize on reconnect with all-JSON stdout and trap-cleaned shutdown (opencode 571 bytes, agy 1053 bytes, grok 4228 bytes with its startup notification replayed); `docs-sync: OK`; Prettier clean on edited Markdown; `git diff --check` exit 0.
- Scope held: every edit stayed inside this repository; probe daemons ran only under an isolated `/tmp/` runtime dir and were stopped and removed; no global install, no `systemctl` install/start/restart, and no hand-run git staging/commit/push happened here — staging occurs only through the QA transition tool that follows this log.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index df924b9..f613dd8 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -14,6 +14,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 466 — Persistent Zed ACP daemons and wrappers (2026-12-12):** added stdlib-only `scripts/acp_daemon.py` (persistent ACP v1 Unix-socket multiplexer: `0600` sockets in a `0700` runtime dir, cached `initialize`, bounded offline update buffering with replay on `session/load`, offline permission queueing with no auto-approval, desktop `fs`/`terminal` capability stripping, non-evicting `status` control RPCs), thin PATH-safe `scripts/acp-hands.sh` (Zed attach plus systemd serve; `agy` without `--dangerously-skip-permissions` by default to preserve ZAC denies, `grok` with `--always-approve --no-auto-update`), `services/acp-{opencode,agy,grok}.service` user units, canonical `zed/settings.json.template`, an `acp-status` shell helper, and `tests/test_zed_acp.py` regression coverage plus live 3-CLI disconnect/reattach verification. ADR-009 in `scripts/DECISIONS.md`, ADR-004 in `services/DECISIONS.md`.
+
 - **Web shell mobile layer (2026-12-12):** added `scripts/web-shell-mobile.js` (coarse-pointer-only auto font 12px portrait / 14px landscape via `window.term.options.fontSize` plus `fit()`, 44px touch toolbar sending fixed ttyd INPUT frames for Esc, Tab, Ctrl-C, Ctrl-D, arrows, PgUp/PgDn and one-tap tmux Detach/Copy mode, `viewport-fit=cover`, feature-detected wake lock) and taught `scripts/web-shell.sh` to inject it after the OSC 52 bridge with both sources in the cache key and the closing-tag guard. The desktop fine-pointer page is unchanged. An optional separate `web-mobile` session on port 7682 is documented in `docs/web-shell.md` and not installed. ADR-008 in `scripts/DECISIONS.md`. Verified: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest tests/test_web_shell.py -q` exits 0 with 29 passed, `bash -n` and `node --check` clean, and the ttyd INPUT frame format probed live against a throwaway loopback ttyd (binary and text frames round-trip after the JSON handshake).

 - **Task 461 — Antigravity Hands audit (`agy 1.5.28`) and `agy-auth` multi-account CLI docs (2026-12-10):** audited `.agents/plugins/cognitive-lead/` and `scripts/build_antigravity_plugin.py` against live `agy 1.5.28` (`175` generated files, `25` skills, strict validation clean), cleared plugin `scripts/__pycache__/`, updated `docs/antigravity.md` for `agy 1.5.28` (`agy login`, `agy logout`, `agy usage`, `usageIndicators`, manual `~/.gemini/antigravity-cli/settings.json` guidance), and documented `@fikrilal/agy-auth` multi-account CLI setup, switching, rotation, storage/`encryption.key` backup, restart/terms caveats, and `zcop/agy-cli-manager` as an optional log-tailing complement.
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index daa2aec..e0dc9da 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -57,3 +57,10 @@
 - **Decision:** Ship `scripts/web-shell-mobile.js`, injected after `web-shell-osc52.js` into the same hash-cached `ttyd -I` index (cache key now hashes ttyd version plus both sources). It activates only on coarse pointers: fine-pointer desktops wrap nothing, render nothing, and resize nothing. Phones get an auto font (12px portrait, 14px landscape, short side at most 520px) applied through `window.term.options.fontSize` plus the `fit()` helper the ttyd client attaches, a fixed bottom touch toolbar (Esc, Tab, Ctrl-C, Ctrl-D, arrows, PgUp/PgDn, and one-tap tmux Detach and Copy mode) sending fixed table sequences as ttyd INPUT frames over the captured WebSocket, `viewport-fit=cover`, and a feature-detected screen wake lock. A separate `web-mobile` tmux session on its own port is documented as optional and is not installed by default.
 - **Consequences:** Mobile input no longer depends on the virtual keyboard for control keys, and the desktop page is unchanged. The startup `echo` line and service unit are untouched, so rollback is removing the second injected script. The toolbar can only send the fixed key table, the OSC 52 bridge stays write-only, and real-device feel (font size on a specific handset, iOS Safari wake lock support) remains a manual check.
 - **Rollback:** Remove the mobile injection and cache-key input from `scripts/web-shell.sh`, delete `scripts/web-shell-mobile.js` and its tests, and drop this entry; the OSC 52 index rebuilds itself on the old key inputs.
+
+## [2026-12-12] ADR-009: Stdlib Python persistent ACP multiplexer daemon behind Unix sockets
+
+- **Context:** Zed Remote SSH kills ACP agent subprocesses when the SSH connection drops (upstream `zed-industries/zed#60213`: reconnect succeeds but the thread is dead, only a workspace reload recovers it), and none of the three CLIs offers a documented persistent-session attach in its current version: OpenCode `acp` rejects `--server` even against a live `opencode serve`, Grok's native leader exists but session survival across client disconnect is unproven beyond `initialize`, and a systemd socket bridge that spawns a fresh `agy` per connection solves auth ambient access but not session persistence. Every CLI advertises `loadSession` plus resume/list session capabilities, so a local multiplexer that keeps one child alive and replays state can close the gap without upstream changes.
+- **Decision:** Ship `scripts/acp_daemon.py`, a stdlib-only Python 3.10+ asyncio multiplexer: one long-lived child per name behind a `0600` Unix socket in a `0700` runtime dir (`ACP_DAEMON_RUNTIME_DIR`, else `$XDG_RUNTIME_DIR/cognitive-lead-acp/`). Client disconnect never stops the child; a single active client owns the session stream while `_acpmux/status|stop` control RPCs never evict it; monotonic child-side request IDs prevent collisions across reconnects and stale responses are never delivered to a replacement client; the first `initialize` result and startup notifications are cached and answered from cache on reconnect; desktop-only `fs`/`terminal` client capabilities are stripped from forwarded `initialize` params so server-side CLIs use native local tools; session notifications arriving while detached buffer in a bounded FIFO (16 MiB default) and replay on `session/load` (or land live and clear the buffer when replay already happened during load); agent permission requests raised while detached queue for the next client after its `initialize` and are forwarded verbatim — never auto-approved. `scripts/acp-hands.sh` is the thin DSP-compliant wrapper: PATH-safe for non-login SSH and systemd sessions, zero stdout bytes on error paths, `agy` served without `--dangerously-skip-permissions` by default.
+- **Consequences:** Zed threads survive SSH drops and laptop sleep at the agent layer; the only remaining upstream gap is Zed reattaching via `session/load` on reconnect, which the daemon supports but cannot force. The daemon is deliberately single-host and single-active-client; history is in-memory only (a daemon restart loses buffered offline events), and session IDs are preserved untranslated so existing thread history stays valid. Regression coverage lives in `tests/test_zed_acp.py` (fake-agent disconnect survival, replay, permission queueing, socket modes, wrapper dry-runs) plus live 3-CLI probes.
+- **Rollback:** Delete `scripts/acp_daemon.py`, `scripts/acp-hands.sh`, and the `acp-status` alias helper; Zed falls back to launching each CLI directly over stdio and threads die on SSH drop again.
diff --git a/scripts/README.md b/scripts/README.md
index ed15f14..c0afe9a 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -16,6 +16,8 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - `prompt-build/assemble_system_prompt.py` — Assembles `system-prompt.md` from `prompts/` in `manifest.txt` order. `--mode manual|automatic` selects the emission topology (`automatic` → `system-prompt.md` + stage artifacts; `manual` → `system-prompt.manual.md`); `--check` gates both prompts and all stage artifacts.
 - `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
 - `format-guard.sh` — OpenCode formatter guard: dispatches Markdown/code formatting (prettier, ruff, shfmt) on `write`/`edit`/`patch` while skipping byte-sensitive artifacts (fragments, shared partials, assembled prompts, task files with injected diffs).
+- `acp_daemon.py` — Persistent ACP v1 Unix-socket multiplexer (stdlib-only): owns one long-lived agent child per name behind a `0600` socket in a `0700` runtime dir, caches `initialize`, buffers offline session updates for replay on `session/load`, and queues agent permission requests while detached. Subcommands: `serve <name> -- <cmd...>`, `attach <name>`, `status [name] [--json]`, `stop <name>`. Runtime dir from `ACP_DAEMON_RUNTIME_DIR`, else `$XDG_RUNTIME_DIR/cognitive-lead-acp/`, else `~/.local/state/cognitive-lead-acp/`.
+- `acp-hands.sh` — PATH-safe ACP launcher for Zed `agent_servers` and systemd: attach mode bridges Zed stdio to the daemon socket; `serve` mode starts the daemon with the per-CLI child command (`opencode acp`, `agy acp --agent cognitive-executor` without skip-permissions by default, `grok agent --always-approve --no-auto-update stdio`). `CL_DRY_RUN=1` prints the resolved command. `zed/settings.json.template` (repo root) carries the canonical Zed registration.

 ## Key Risks & Invariants

@@ -24,3 +26,6 @@ Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands ada
 - Version bump in `<system_version>` required on every prompt rebuild.
 - Every prompt release regenerates AND verifies the full prompt plus all eight stage artifacts before global install; `assemble_system_prompt.py --check` exits 1 on drift.
 - Auto-format exclusions live in two places: `.prettierignore`, which prettier reads, and the `case` arm in `scripts/format-guard.sh`. Both directions are pinned by `test_format_guard_matches_prettierignore` and `test_prettierignore_covers_guard_arms`, so editing one without the other is a red test. The exclusion is defense in depth: these files are Prettier-stable today, and the guard keeps them that way rather than repairing them.
+- ACP daemon socket security: runtime dir is `0700` and daemon sockets are `0600` (bound under a restrictive umask); the daemon binds loopback Unix sockets only, never TCP, and holds zero secrets.
+- ACP stdout purity: attach mode and Zed-facing wrapper stdout carry NDJSON JSON-RPC only — the wrapper writes nothing to stdout on any error path (invalid targets fail on stderr), and the daemon drops non-JSON child stdout lines to stderr instead of forwarding them.
+- ACP offline invariants: a client disconnect never kills the child agent or in-flight prompts; offline session notifications buffer in a bounded FIFO (16 MiB default, `ACP_DAEMON_MAX_BUFFER_BYTES`) and replay on `session/load`; agent permission requests raised while detached queue for the next client and are never auto-approved; `status` control RPCs never evict the active client; desktop-only `fs`/`terminal` client capabilities are stripped from `initialize` so server-side CLIs use native local tools.
diff --git a/scripts/acp-hands.sh b/scripts/acp-hands.sh
new file mode 100755
index 0000000..c954246
--- /dev/null
+++ b/scripts/acp-hands.sh
@@ -0,0 +1,104 @@
+#!/usr/bin/env bash
+# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+# Cognitive Lead AI HQ — PATH-safe ACP launcher for Zed agent_servers and systemd daemons.
+#
+# Usage:
+#   scripts/acp-hands.sh <opencode|agy|grok>        Attach stdio to the running ACP daemon socket.
+#   scripts/acp-hands.sh serve <opencode|agy|grok>  Run the persistent ACP daemon (used by systemd).
+#   scripts/acp-hands.sh status [name] [--json]     Inspect daemon status without evicting clients.
+#   scripts/acp-hands.sh stop <opencode|agy|grok>   Stop one persistent ACP daemon gracefully.
+#
+# Set CL_DRY_RUN=1 to print the resolved command without executing it.
+
+set -euo pipefail
+
+SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
+DAEMON_PY="$SCRIPT_DIR/acp_daemon.py"
+
+# Augment PATH for non-login SSH and systemd sessions without printing anything to stdout.
+_cl_setup_path() {
+	local extra=""
+	for dir in "$HOME/.opencode/bin" "$HOME/.local/bin" "$HOME/.grok/bin"; do
+		if [[ -d "$dir" ]]; then
+			extra="${extra:+$extra:}$dir"
+		fi
+	done
+	if [[ -d "$HOME/.nvm/versions/node" ]]; then
+		local latest_nvm=""
+		latest_nvm="$(find "$HOME/.nvm/versions/node" -maxdepth 2 -type d -name bin | sort -V | tail -n 1 || true)"
+		if [[ -n "$latest_nvm" ]]; then
+			extra="${extra:+$extra:}$latest_nvm"
+		fi
+	fi
+	if [[ -n "$extra" ]]; then
+		export PATH="$extra:$PATH"
+	fi
+}
+
+_cl_exec() {
+	if [[ "${CL_DRY_RUN:-0}" == "1" ]]; then
+		printf '%s\n' "$*"
+		return 0
+	fi
+	exec "$@"
+}
+
+_cl_serve_target() {
+	local target="${1:-}"
+	local -a child_cmd=()
+	case "$target" in
+	opencode)
+		child_cmd=(opencode acp)
+		;;
+	agy)
+		# Omit --dangerously-skip-permissions by default so ~/.gemini/antigravity-cli/settings.json
+		# ZAC deny rules (git add/checkout/commit/push) remain enforced in ACP sessions.
+		child_cmd=(agy acp --agent cognitive-executor)
+		if [[ "${ACP_AGY_SKIP_PERMISSIONS:-0}" == "1" ]]; then
+			child_cmd+=(--dangerously-skip-permissions)
+		fi
+		;;
+	grok)
+		# --no-auto-update is a global grok flag and must precede the agent subcommand;
+		# agent-level --always-approve must precede stdio. Keeps stdout JSON-RPC pure.
+		child_cmd=(grok --no-auto-update agent --always-approve stdio)
+		;;
+	*)
+		printf 'ERROR: unsupported ACP target: %s (expected opencode, agy, or grok)\n' "$target" >&2
+		return 2
+		;;
+	esac
+	_cl_exec python3 "$DAEMON_PY" serve "$target" -- "${child_cmd[@]}"
+}
+
+_cl_setup_path
+
+case "${1:-}" in
+opencode | agy | grok)
+	_cl_exec python3 "$DAEMON_PY" attach "$1"
+	;;
+serve)
+	shift
+	_cl_serve_target "${1:-}"
+	;;
+status)
+	shift
+	_cl_exec python3 "$DAEMON_PY" status "$@"
+	;;
+stop)
+	shift
+	case "${1:-}" in
+	opencode | agy | grok)
+		_cl_exec python3 "$DAEMON_PY" stop "$1"
+		;;
+	*)
+		printf 'ERROR: unsupported ACP stop target: %s\n' "${1:-}" >&2
+		exit 2
+		;;
+	esac
+	;;
+*)
+	printf 'Usage: %s <opencode|agy|grok|serve <target>|status [target]|stop <target>>\n' "$0" >&2
+	exit 2
+	;;
+esac
diff --git a/scripts/acp_daemon.py b/scripts/acp_daemon.py
new file mode 100755
index 0000000..360c63b
--- /dev/null
+++ b/scripts/acp_daemon.py
@@ -0,0 +1,817 @@
+#!/usr/bin/env python3
+# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+"""Persistent Unix-socket multiplexer daemon for ACP v1 stdio agents.
+
+Keeps one long-lived ACP agent child process (OpenCode, Antigravity, or Grok
+Build) alive behind a user-private (0600) Unix domain socket so SSH drops or
+laptop sleep in Zed Remote SSH never kill an in-flight task.
+
+Subcommands:
+    serve <name> -- <cmd...>   Run the persistent daemon for one ACP agent.
+    attach <name>              Bridge stdin/stdout NDJSON to the daemon socket.
+    status [name] [--json]     Query running daemon status without evicting clients.
+    stop <name>                Gracefully stop the daemon and its child agent.
+"""
+
+from __future__ import annotations
+
+import asyncio
+from collections import deque
+import json
+import os
+from pathlib import Path
+import re
+import signal
+import socket
+import sys
+import threading
+import time
+from typing import Any
+
+# Large NDJSON line cap (16 MiB) so big tool-diff updates never trip StreamReader.
+MAX_LINE_BYTES = 16 * 1024 * 1024
+DEFAULT_MAX_BUFFER_BYTES = 16 * 1024 * 1024
+DEFAULT_TARGETS = ("opencode", "agy", "grok")
+NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
+# Strip desktop-only client callbacks so server-side CLIs use native local tools
+# and never stall waiting on a disconnected remote desktop GUI.
+STRIPPED_CLIENT_CAPS = ("fs", "terminal")
+
+
+def validate_name(name: str) -> str:
+    """Validate a daemon name against path-traversal or shell-unsafe characters."""
+    if not NAME_RE.match(name):
+        raise ValueError(f"Invalid ACP daemon name: {name!r}")
+    return name
+
+
+def resolve_runtime_dir() -> Path:
+    """Resolve the user-private runtime directory for ACP Unix sockets."""
+    explicit = (os.environ.get("ACP_DAEMON_RUNTIME_DIR") or "").strip()
+    if explicit:
+        return Path(explicit).expanduser()
+    xdg = (os.environ.get("XDG_RUNTIME_DIR") or "").strip()
+    if xdg and os.access(xdg, os.W_OK):
+        return Path(xdg) / "cognitive-lead-acp"
+    return Path.home() / ".local" / "state" / "cognitive-lead-acp"
+
+
+def max_buffer_bytes() -> int:
+    """Parse ACP_DAEMON_MAX_BUFFER_BYTES with safe positive fallback."""
+    raw = (os.environ.get("ACP_DAEMON_MAX_BUFFER_BYTES") or "").strip()
+    if not raw:
+        return DEFAULT_MAX_BUFFER_BYTES
+    try:
+        value = int(raw)
+    except ValueError:
+        return DEFAULT_MAX_BUFFER_BYTES
+    return value if value >= 4096 else DEFAULT_MAX_BUFFER_BYTES
+
+
+def socket_path_for(name: str) -> Path:
+    """Return the Unix domain socket path for a validated daemon name."""
+    validate_name(name)
+    return resolve_runtime_dir() / f"{name}.sock"
+
+
+def _is_socket_live(sock_path: Path) -> bool:
+    """Return True iff an active daemon is accepting connections on sock_path."""
+    if not sock_path.exists():
+        return False
+    probe = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
+    probe.settimeout(1.0)
+    try:
+        probe.connect(str(sock_path))
+        return True
+    except OSError:
+        return False
+    finally:
+        probe.close()
+
+
+def _sanitize_init_params(params: Any) -> Any:
+    """Return a shallow copy of initialize params with desktop-only caps stripped."""
+    if not isinstance(params, dict):
+        return params
+    out = dict(params)
+    caps = out.get("clientCapabilities")
+    if isinstance(caps, dict):
+        out["clientCapabilities"] = {
+            k: v for k, v in caps.items() if k not in STRIPPED_CLIENT_CAPS
+        }
+    return out
+
+
+class ACPDaemon:
+    """Owns one persistent ACP child process and multiplexes reconnecting clients."""
+
+    def __init__(self, name: str, child_cmd: list[str], sock_path: Path) -> None:
+        self.name = validate_name(name)
+        self.child_cmd = child_cmd
+        self.sock_path = sock_path
+        self.buffer_cap = max_buffer_bytes()
+
+        self.child: asyncio.subprocess.Process | None = None
+        self.server: asyncio.AbstractServer | None = None
+        self.shutdown_event = asyncio.Event()
+        self.started_at = time.time()
+
+        # Single active ACP client connection (control connections never touch this).
+        self.active_writer: asyncio.StreamWriter | None = None
+        self.client_gen = 0
+
+        # Monotonic child-side request ID counter preventing collisions across reconnects.
+        self._next_child_id = 1
+        # child_id -> (client_gen, orig_client_id, method, session_id)
+        self.pending_client_reqs: dict[int, tuple[int, Any, str, str | None]] = {}
+
+        # Cached ACP initialize result and startup unsolicited notifications.
+        self.cached_init_result: Any = None
+        self.init_in_flight = False
+        self.init_done = asyncio.Event()
+        self.startup_notifications: dict[str, bytes] = {}
+
+        # Session state and bounded offline FIFO notification buffers.
+        self.sessions: set[str] = set()
+        self.in_flight_prompts: set[str] = set()
+        self.loading_sessions: dict[str, int] = {}
+        self.offline_buffers: dict[str, deque[bytes]] = {}
+        self.buffered_bytes = 0
+        self.dropped_events = 0
+
+        # Agent->client requests (e.g. session/request_permission) awaiting a reply.
+        self.pending_agent_reqs: dict[Any, bytes] = {}
+        self.offline_agent_queue: deque[Any] = deque()
+        self.recent_stderr: deque[str] = deque(maxlen=200)
+
+    def _alloc_child_id(self) -> int:
+        cid = self._next_child_id
+        self._next_child_id += 1
+        return cid
+
+    async def _write_child(self, payload: dict[str, Any]) -> None:
+        """Serialize one NDJSON message to the persistent child's stdin."""
+        if self.child is None or self.child.stdin is None:
+            raise RuntimeError("child process stdin is unavailable")
+        line = (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")
+        self.child.stdin.write(line)
+        await self.child.stdin.drain()
+
+    async def _write_client_bytes(
+        self, writer: asyncio.StreamWriter | None, raw_line: bytes
+    ) -> bool:
+        """Write one NDJSON line to a client socket; return False if disconnected."""
+        if writer is None or writer.is_closing():
+            return False
+        try:
+            writer.write(raw_line)
+            await writer.drain()
+            return True
+        except OSError:
+            return False
+
+    async def _write_client_obj(
+        self, writer: asyncio.StreamWriter | None, obj: dict[str, Any]
+    ) -> bool:
+        raw = (json.dumps(obj, separators=(",", ":")) + "\n").encode("utf-8")
+        return await self._write_client_bytes(writer, raw)
+
+    def _buffer_offline_update(self, session_id: str, raw_line: bytes) -> None:
+        """Append one session notification to the bounded offline FIFO buffer."""
+        buf = self.offline_buffers.setdefault(session_id, deque())
+        buf.append(raw_line)
+        self.buffered_bytes += len(raw_line)
+        # Evict oldest buffered events across sessions if cap is exceeded.
+        while self.buffered_bytes > self.buffer_cap:
+            evicted = False
+            for key in list(self.offline_buffers.keys()):
+                q = self.offline_buffers[key]
+                if q:
+                    dropped = q.popleft()
+                    self.buffered_bytes -= len(dropped)
+                    self.dropped_events += 1
+                    evicted = True
+                    if not q:
+                        del self.offline_buffers[key]
+                    break
+            if not evicted:
+                break
+
+    def _clear_session_buffer(self, session_id: str) -> None:
+        q = self.offline_buffers.pop(session_id, None)
+        if q:
+            self.buffered_bytes = max(0, self.buffered_bytes - sum(len(x) for x in q))
+
+    async def _flush_session_buffer(
+        self, session_id: str, writer: asyncio.StreamWriter | None
+    ) -> None:
+        """Replay buffered offline updates for session_id to writer and clear them."""
+        q = self.offline_buffers.pop(session_id, None)
+        if not q:
+            return
+        total = sum(len(x) for x in q)
+        self.buffered_bytes = max(0, self.buffered_bytes - total)
+        for line in q:
+            ok = await self._write_client_bytes(writer, line)
+            if not ok:
+                # Client died mid-replay: re-queue remaining item without loss.
+                self._buffer_offline_update(session_id, line)
+
+    async def _flush_offline_agent_reqs(
+        self, writer: asyncio.StreamWriter | None
+    ) -> None:
+        """Send all queued agent->client requests (e.g. permissions) to reconnected client."""
+        while self.offline_agent_queue:
+            req_id = self.offline_agent_queue[0]
+            raw = self.pending_agent_reqs.get(req_id)
+            if raw is None:
+                self.offline_agent_queue.popleft()
+                continue
+            ok = await self._write_client_bytes(writer, raw)
+            if not ok:
+                return
+            self.offline_agent_queue.popleft()
+
+    def _status_payload(self) -> dict[str, Any]:
+        """Build a JSON-serializable status snapshot for control clients."""
+        return {
+            "name": self.name,
+            "pid": os.getpid(),
+            "child_pid": self.child.pid if self.child else None,
+            "child_alive": self.child is not None and self.child.returncode is None,
+            "initialized": self.cached_init_result is not None,
+            "client_connected": (
+                self.active_writer is not None and not self.active_writer.is_closing()
+            ),
+            "sessions": sorted(self.sessions),
+            "in_flight_prompts": sorted(self.in_flight_prompts),
+            "buffered_events": sum(len(q) for q in self.offline_buffers.values()),
+            "buffered_bytes": self.buffered_bytes,
+            "dropped_events": self.dropped_events,
+            "pending_agent_requests": len(self.pending_agent_reqs),
+            "socket_path": str(self.sock_path),
+            "uptime_seconds": round(time.time() - self.started_at, 1),
+        }
+
+    async def _pump_child_stderr(self) -> None:
+        """Continuously drain child stderr so pipe buffers never deadlock the agent."""
+        assert self.child is not None and self.child.stderr is not None
+        while True:
+            raw = await self.child.stderr.readline()
+            if not raw:
+                return
+            text = raw.decode("utf-8", errors="replace").rstrip("\n")
+            self.recent_stderr.append(text)
+            sys.stderr.write(f"[acp-{self.name}] {text}\n")
+            sys.stderr.flush()
+
+    async def _pump_child_stdout(self) -> None:
+        """Read NDJSON lines from child stdout and route responses/updates/requests."""
+        assert self.child is not None and self.child.stdout is not None
+        while True:
+            raw = await self.child.stdout.readline()
+            if not raw:
+                # Child exited; stop daemon so systemd can restart cleanly.
+                self.shutdown_event.set()
+                return
+            text = raw.decode("utf-8", errors="replace").strip()
+            if not text:
+                continue
+            try:
+                msg = json.loads(text)
+            except json.JSONDecodeError:
+                sys.stderr.write(
+                    f"[acp-{self.name}] dropped non-JSON child stdout: {text[:200]}\n"
+                )
+                sys.stderr.flush()
+                continue
+            if not isinstance(msg, dict):
+                continue
+
+            has_id = "id" in msg and msg["id"] is not None
+            has_method = isinstance(msg.get("method"), str)
+
+            if has_id and not has_method:
+                # Response to a client->child request.
+                await self._handle_child_response(msg)
+            elif has_id and has_method:
+                # Agent->client request (for example session/request_permission).
+                req_id = msg["id"]
+                line_bytes = (json.dumps(msg, separators=(",", ":")) + "\n").encode(
+                    "utf-8"
+                )
+                self.pending_agent_reqs[req_id] = line_bytes
+                ok = await self._write_client_bytes(self.active_writer, line_bytes)
+                if not ok and req_id not in self.offline_agent_queue:
+                    self.offline_agent_queue.append(req_id)
+            elif has_method:
+                # Notification from child (for example session/update or startup MCP list).
+                await self._handle_child_notification(msg)
+
+    async def _handle_child_response(self, msg: dict[str, Any]) -> None:
+        child_id = msg["id"]
+        entry = self.pending_client_reqs.pop(child_id, None)
+        if entry is None:
+            return
+        req_gen, orig_id, method, sid = entry
+        result = msg.get("result")
+
+        if method == "initialize" and "result" in msg:
+            self.cached_init_result = result
+            self.init_in_flight = False
+            self.init_done.set()
+        elif method == "initialize":
+            self.init_in_flight = False
+            self.init_done.set()
+
+        if method == "session/new" and isinstance(result, dict):
+            new_sid = result.get("sessionId")
+            if isinstance(new_sid, str) and new_sid:
+                self.sessions.add(new_sid)
+        elif method == "session/prompt" and sid:
+            self.in_flight_prompts.discard(sid)
+        elif method in ("session/close", "session/delete") and sid:
+            self.sessions.discard(sid)
+            self.in_flight_prompts.discard(sid)
+            self._clear_session_buffer(sid)
+
+        # Never deliver a disconnected client's response to a replacement client.
+        if req_gen != self.client_gen or self.active_writer is None:
+            return
+
+        if method == "session/load" and sid:
+            live_updates = self.loading_sessions.pop(sid, 0)
+            if "result" in msg:
+                self.sessions.add(sid)
+                if live_updates == 0:
+                    await self._flush_session_buffer(sid, self.active_writer)
+                else:
+                    self._clear_session_buffer(sid)
+            out = dict(msg, id=orig_id)
+            await self._write_client_obj(self.active_writer, out)
+            return
+
+        out = dict(msg, id=orig_id)
+        await self._write_client_obj(self.active_writer, out)
+
+        if method == "session/resume" and sid and "result" in msg:
+            self.sessions.add(sid)
+            await self._flush_session_buffer(sid, self.active_writer)
+
+    async def _handle_child_notification(self, msg: dict[str, Any]) -> None:
+        method = msg["method"]
+        params = msg.get("params")
+        sid = params.get("sessionId") if isinstance(params, dict) else None
+        raw = (json.dumps(msg, separators=(",", ":")) + "\n").encode("utf-8")
+
+        if not isinstance(sid, str) or not sid:
+            # Startup/global notification (e.g. _x.ai/mcp/servers_updated).
+            self.startup_notifications[method] = raw
+            await self._write_client_bytes(self.active_writer, raw)
+            return
+
+        if self.active_writer is not None and not self.active_writer.is_closing():
+            ok = await self._write_client_bytes(self.active_writer, raw)
+            if ok:
+                if sid in self.loading_sessions:
+                    self.loading_sessions[sid] += 1
+                return
+        # Detached: keep notification in bounded FIFO buffer for reconnect replay.
+        self._buffer_offline_update(sid, raw)
+
+    def _claim_active_client(self, writer: asyncio.StreamWriter) -> int:
+        """Promote writer to the sole active ACP client, detaching any prior client."""
+        if self.active_writer is not None and self.active_writer is not writer:
+            old = self.active_writer
+            try:
+                old.close()
+            except OSError:
+                pass
+            # Re-queue any unanswered agent->client requests for the replacement client.
+            for req_id in self.pending_agent_reqs:
+                if req_id not in self.offline_agent_queue:
+                    self.offline_agent_queue.append(req_id)
+        self.active_writer = writer
+        self.client_gen += 1
+        return self.client_gen
+
+    def _release_active_client(self, writer: asyncio.StreamWriter) -> None:
+        """Detach writer without stopping the child or cancelling in-flight prompts."""
+        if self.active_writer is writer:
+            self.active_writer = None
+            for req_id in self.pending_agent_reqs:
+                if req_id not in self.offline_agent_queue:
+                    self.offline_agent_queue.append(req_id)
+
+    async def _handle_client(
+        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
+    ) -> None:
+        """Serve one Unix-socket connection (either control command or ACP client)."""
+        claimed_gen: int | None = None
+        try:
+            while True:
+                raw = await reader.readline()
+                if not raw:
+                    break
+                text = raw.decode("utf-8", errors="replace").strip()
+                if not text:
+                    continue
+                try:
+                    msg = json.loads(text)
+                except json.JSONDecodeError:
+                    continue
+                if not isinstance(msg, dict):
+                    continue
+
+                method = msg.get("method")
+                req_id = msg.get("id")
+
+                # Internal control RPCs never evict the active Zed ACP client.
+                if isinstance(method, str) and method.startswith("_acpmux/"):
+                    if method == "_acpmux/status":
+                        await self._write_client_obj(
+                            writer,
+                            {
+                                "jsonrpc": "2.0",
+                                "id": req_id,
+                                "result": self._status_payload(),
+                            },
+                        )
+                    elif method == "_acpmux/stop":
+                        await self._write_client_obj(
+                            writer,
+                            {"jsonrpc": "2.0", "id": req_id, "result": {"ok": True}},
+                        )
+                        self.shutdown_event.set()
+                    else:
+                        await self._write_client_obj(
+                            writer,
+                            {
+                                "jsonrpc": "2.0",
+                                "id": req_id,
+                                "error": {
+                                    "code": -32601,
+                                    "message": f"Unknown control method: {method}",
+                                },
+                            },
+                        )
+                    return
+
+                # First non-control message promotes this connection to active ACP client.
+                if claimed_gen is None:
+                    claimed_gen = self._claim_active_client(writer)
+
+                has_id = "id" in msg and req_id is not None
+                has_method = isinstance(method, str)
+
+                if has_id and not has_method:
+                    # Response from client to an agent-initiated request (e.g. permission).
+                    self.pending_agent_reqs.pop(req_id, None)
+                    await self._write_child(msg)
+                    continue
+
+                if has_id and has_method:
+                    if method == "initialize":
+                        await self._handle_client_initialize(writer, claimed_gen, msg)
+                        continue
+
+                    params = msg.get("params")
+                    sid = params.get("sessionId") if isinstance(params, dict) else None
+                    if method == "session/prompt" and isinstance(sid, str) and sid:
+                        self.sessions.add(sid)
+                        self.in_flight_prompts.add(sid)
+                    elif method == "session/load" and isinstance(sid, str) and sid:
+                        self.loading_sessions[sid] = 0
+
+                    cid = self._alloc_child_id()
+                    self.pending_client_reqs[cid] = (
+                        claimed_gen,
+                        req_id,
+                        method,
+                        sid if isinstance(sid, str) else None,
+                    )
+                    fwd = dict(msg, id=cid)
+                    await self._write_child(fwd)
+                    continue
+
+                if has_method:
+                    # Client->child notification (for example session/cancel).
+                    await self._write_child(msg)
+        finally:
+            if claimed_gen is not None:
+                self._release_active_client(writer)
+            try:
+                writer.close()
+                await writer.wait_closed()
+            except OSError:
+                pass
+
+    async def _handle_client_initialize(
+        self, writer: asyncio.StreamWriter, gen: int, msg: dict[str, Any]
+    ) -> None:
+        """Answer initialize from cache on reconnect, or forward once on cold start."""
+        req_id = msg["id"]
+        if self.cached_init_result is not None:
+            for notif in self.startup_notifications.values():
+                await self._write_client_bytes(writer, notif)
+            await self._write_client_obj(
+                writer,
+                {"jsonrpc": "2.0", "id": req_id, "result": self.cached_init_result},
+            )
+            await self._flush_offline_agent_reqs(writer)
+            return
+
+        if self.init_in_flight:
+            await self.init_done.wait()
+            if self.cached_init_result is not None:
+                await self._write_client_obj(
+                    writer,
+                    {"jsonrpc": "2.0", "id": req_id, "result": self.cached_init_result},
+                )
+                await self._flush_offline_agent_reqs(writer)
+            return
+
+        self.init_in_flight = True
+        self.init_done.clear()
+        cid = self._alloc_child_id()
+        self.pending_client_reqs[cid] = (gen, req_id, "initialize", None)
+        fwd = dict(msg, id=cid, params=_sanitize_init_params(msg.get("params")))
+        await self._write_child(fwd)
+
+    async def run(self) -> int:
+        """Start the child agent, bind the 0600 Unix socket, and serve until stop."""
+        runtime_dir = self.sock_path.parent
+        runtime_dir.mkdir(parents=True, exist_ok=True)
+        os.chmod(runtime_dir, 0o700)
+
+        if _is_socket_live(self.sock_path):
+            sys.stderr.write(
+                f"ERROR: ACP daemon '{self.name}' is already running at {self.sock_path}\n"
+            )
+            return 1
+        if self.sock_path.exists():
+            self.sock_path.unlink()
+
+        self.child = await asyncio.create_subprocess_exec(
+            *self.child_cmd,
+            stdin=asyncio.subprocess.PIPE,
+            stdout=asyncio.subprocess.PIPE,
+            stderr=asyncio.subprocess.PIPE,
+            limit=MAX_LINE_BYTES,
+        )
+
+        # Bind with restrictive umask so no world-readable window exists.
+        old_umask = os.umask(0o077)
+        try:
+            self.server = await asyncio.start_unix_server(
+                self._handle_client, path=str(self.sock_path), limit=MAX_LINE_BYTES
+            )
+            os.chmod(self.sock_path, 0o600)
+        finally:
+            os.umask(old_umask)
+
+        loop = asyncio.get_running_loop()
+        for sig in (signal.SIGTERM, signal.SIGINT):
+            loop.add_signal_handler(sig, self.shutdown_event.set)
+
+        stdout_task = asyncio.create_task(self._pump_child_stdout())
+        stderr_task = asyncio.create_task(self._pump_child_stderr())
+
+        await self.shutdown_event.wait()
+
+        # Graceful teardown: stop accepting new sockets, close active client, stop child.
+        if self.server is not None:
+            self.server.close()
+            await self.server.wait_closed()
+        if self.active_writer is not None:
+            try:
+                self.active_writer.close()
+            except OSError:
+                pass
+        if self.child is not None and self.child.returncode is None:
+            self.child.terminate()
+            try:
+                await asyncio.wait_for(self.child.wait(), timeout=5.0)
+            except asyncio.TimeoutError:
+                self.child.kill()
+                await self.child.wait()
+
+        for task in (stdout_task, stderr_task):
+            task.cancel()
+            try:
+                await task
+            except asyncio.CancelledError:
+                pass
+
+        if self.sock_path.exists():
+            try:
+                self.sock_path.unlink()
+            except OSError:
+                pass
+
+        return (
+            0
+            if (self.child is None or self.child.returncode in (0, -signal.SIGTERM))
+            else 1
+        )
+
+
+async def run_attach(name: str) -> int:
+    """Attach stdin/stdout NDJSON to a running ACP daemon Unix socket cleanly."""
+    sock_path = socket_path_for(name)
+    try:
+        reader, writer = await asyncio.open_unix_connection(
+            str(sock_path), limit=MAX_LINE_BYTES
+        )
+    except OSError as exc:
+        sys.stderr.write(
+            f"ERROR: cannot connect to ACP daemon '{name}' at {sock_path}: {exc}. "
+            f"Start it with: systemctl --user start acp-{name}\n"
+        )
+        return 1
+
+    loop = asyncio.get_running_loop()
+    in_queue: asyncio.Queue[bytes | None] = asyncio.Queue()
+
+    # Dedicated reader thread works reliably across pipes, ttys, and redirected files.
+    def _read_stdin() -> None:
+        try:
+            while True:
+                line = sys.stdin.buffer.readline()
+                if not line:
+                    break
+                loop.call_soon_threadsafe(in_queue.put_nowait, line)
+        finally:
+            loop.call_soon_threadsafe(in_queue.put_nowait, None)
+
+    threading.Thread(target=_read_stdin, daemon=True).start()
+
+    async def _stdin_to_sock() -> None:
+        while True:
+            line = await in_queue.get()
+            if line is None:
+                return
+            writer.write(line)
+            await writer.drain()
+
+    async def _sock_to_stdout() -> None:
+        while True:
+            line = await reader.readline()
+            if not line:
+                return
+            try:
+                sys.stdout.buffer.write(line)
+                sys.stdout.buffer.flush()
+            except BrokenPipeError:
+                return
+
+    t_in = asyncio.create_task(_stdin_to_sock())
+    t_out = asyncio.create_task(_sock_to_stdout())
+    done, pending = await asyncio.wait(
+        {t_in, t_out}, return_when=asyncio.FIRST_COMPLETED
+    )
+    for task in pending:
+        task.cancel()
+        try:
+            await task
+        except asyncio.CancelledError:
+            pass
+    try:
+        writer.close()
+        await writer.wait_closed()
+    except OSError:
+        pass
+    # Propagate any unexpected task error while keeping clean EOF exit 0.
+    for task in done:
+        exc = task.exception()
+        if exc is not None and not isinstance(
+            exc, (BrokenPipeError, ConnectionResetError)
+        ):
+            sys.stderr.write(f"ERROR: ACP attach bridge failed: {exc}\n")
+            return 1
+    return 0
+
+
+def _control_rpc(name: str, method: str) -> dict[str, Any] | None:
+    """Send one synchronous control RPC (_acpmux/status or _acpmux/stop) to a daemon."""
+    sock_path = socket_path_for(name)
+    if not sock_path.exists():
+        return None
+    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
+    sock.settimeout(3.0)
+    try:
+        sock.connect(str(sock_path))
+        req = (
+            json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": {}})
+            + "\n"
+        )
+        sock.sendall(req.encode("utf-8"))
+        buf = b""
+        while b"\n" not in buf:
+            chunk = sock.recv(65536)
+            if not chunk:
+                break
+            buf += chunk
+        if not buf:
+            return None
+        resp = json.loads(buf.decode("utf-8").splitlines()[0])
+        return resp.get("result")
+    except OSError:
+        return None
+    finally:
+        sock.close()
+
+
+def cmd_status(args: list[str]) -> int:
+    """Print daemon status for one target or all default targets."""
+    as_json = "--json" in args
+    names = [a for a in args if a != "--json"]
+    if len(names) == 1:
+        res = _control_rpc(names[0], "_acpmux/status")
+        if res is None:
+            if as_json:
+                print(json.dumps({"name": names[0], "running": False}))
+            else:
+                print(f"{names[0]}: STOPPED ({socket_path_for(names[0])})")
+            return 1
+        if as_json:
+            print(json.dumps(res))
+        else:
+            print(
+                f"{res['name']}: RUNNING pid={res['pid']} child={res['child_pid']} "
+                f"connected={res['client_connected']} sessions={len(res['sessions'])} "
+                f"in_flight={len(res['in_flight_prompts'])} buffered={res['buffered_events']}"
+            )
+        return 0
+
+    targets = names or list(DEFAULT_TARGETS)
+    rows = []
+    for target in targets:
+        res = _control_rpc(target, "_acpmux/status")
+        if res is None:
+            rows.append(
+                {
+                    "name": target,
+                    "running": False,
+                    "socket_path": str(socket_path_for(target)),
+                }
+            )
+        else:
+            rows.append(dict(res, running=True))
+    if as_json:
+        print(json.dumps(rows, indent=2))
+    else:
+        for row in rows:
+            if not row["running"]:
+                print(f"{row['name']}: STOPPED ({row['socket_path']})")
+            else:
+                print(
+                    f"{row['name']}: RUNNING pid={row['pid']} child={row['child_pid']} "
+                    f"connected={row['client_connected']} sessions={len(row['sessions'])} "
+                    f"in_flight={len(row['in_flight_prompts'])} buffered={row['buffered_events']}"
+                )
+    return 0
+
+
+def main(argv: list[str] | None = None) -> int:
+    args = list(sys.argv[1:] if argv is None else argv)
+    if not args:
+        sys.stderr.write("Usage: acp_daemon.py <serve|attach|status|stop> ...\n")
+        return 2
+
+    sub = args[0]
+    if sub == "serve":
+        if len(args) < 4 or "--" not in args[2:]:
+            sys.stderr.write("Usage: acp_daemon.py serve <name> -- <cmd...>\n")
+            return 2
+        name = args[1]
+        sep = args.index("--", 2)
+        child_cmd = args[sep + 1 :]
+        if not child_cmd:
+            sys.stderr.write("ERROR: missing child command after --\n")
+            return 2
+        daemon = ACPDaemon(name, child_cmd, socket_path_for(name))
+        return asyncio.run(daemon.run())
+
+    if sub == "attach":
+        if len(args) != 2:
+            sys.stderr.write("Usage: acp_daemon.py attach <name>\n")
+            return 2
+        return asyncio.run(run_attach(args[1]))
+
+    if sub == "status":
+        return cmd_status(args[1:])
+
+    if sub == "stop":
+        if len(args) != 2:
+            sys.stderr.write("Usage: acp_daemon.py stop <name>\n")
+            return 2
+        res = _control_rpc(args[1], "_acpmux/stop")
+        return 0 if res is not None else 1
+
+    sys.stderr.write(f"Unknown subcommand: {sub}\n")
+    return 2
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/scripts/shell-aliases.sh b/scripts/shell-aliases.sh
index 7e03361..fb9fde1 100755
--- a/scripts/shell-aliases.sh
+++ b/scripts/shell-aliases.sh
@@ -94,3 +94,9 @@ alias cursor-hands='agent'
 alias grok-hands='grok'
 alias gemini-hands='gemini'
 alias oc-hands='opencode --agent cognitive-executor'
+
+acp-status() {
+	local script_dir=""
+	script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
+	_cl_run "$script_dir/acp-hands.sh" status "$@"
+}
diff --git a/services/DECISIONS.md b/services/DECISIONS.md
index b1e2110..0e046bc 100644
--- a/services/DECISIONS.md
+++ b/services/DECISIONS.md
@@ -29,3 +29,10 @@
 - **Decision:** `services/web-shell.service` reads `EnvironmentFile=%h/.config/web-shell/env` (directory `0700`, file `0600`, created at install, never committed) and sets `KillMode=process` so restarts replace only the `ttyd` process while the `tmux` server and its sessions survive.
 - **Consequences:** Install step must create the env file (documented in `docs/web-shell.md`); a missing file fails the unit fast instead of serving an open shell.
 - **Rollback:** Remove the unit and the env file; fall back to manual `bash scripts/web-shell.sh` launch.
+
+## [2026-12-12] ADR-004: Persistent ACP daemon user units with ZAC-preserving agy flags
+
+- **Context:** Zed Remote SSH disconnects kill per-connection ACP subprocesses, so each CLI needs a long-lived daemon behind a user-private Unix socket (`scripts/acp_daemon.py`). For Antigravity the obvious launch flag `--dangerously-skip-permissions` would silently disable the `git add/checkout/commit/push` deny rules in `~/.gemini/antigravity-cli/settings.json` that preserve Zero-Autonomous-Commit inside ACP sessions; live probes proved `agy acp --agent cognitive-executor` answers `initialize` cleanly without it.
+- **Decision:** Ship `acp-opencode.service`, `acp-agy.service`, and `acp-grok.service` as `systemd --user` units with `%h/`-pathed `ExecStart` (`%h/.config/opencode/scripts/acp-hands.sh serve <cli>`), `Restart=always`, and zero secrets. The wrapper serves `agy` as `agy acp --agent cognitive-executor` and only appends `--dangerously-skip-permissions` when `ACP_AGY_SKIP_PERMISSIONS=1` is explicitly set; `grok` is served with `--always-approve --no-auto-update` so the ZAC-gated tool flow stays non-interactive while background updates cannot corrupt stdout JSON-RPC.
+- **Consequences:** The three units install with the same one-pass provisioning as the MCP singletons; sockets stay `0600` inside a `0700` runtime dir, so unattended session persistence costs no network exposure. Antigravity permission prompts inside Zed resolve through the settings.json allow/ask/deny rules instead of a blanket skip. The units are inert until deployed and enabled in the later global-sync wave step.
+- **Rollback:** Remove the three `acp-*.service` repo files (and their installed copies when deployed); Zed launches each CLI directly over stdio again and sessions die on SSH disconnect.
diff --git a/services/README.md b/services/README.md
index 4bc342e..acdc4b3 100644
--- a/services/README.md
+++ b/services/README.md
@@ -11,6 +11,7 @@ OS service singletons for MCP daemons: systemd units plus launchd plists and Win
 - `mcp-telegram.service` — Telegram sync service unit.
 - `web-shell.service` — Browser web shell: `ttyd` + `tmux` on `127.0.0.1:7681` with an OSC 52 clipboard bridge. Credentials live in `~/.config/web-shell/env` (`EnvironmentFile`, mode 0600, zero secrets in the unit); `KillMode=process` keeps tmux sessions alive across restarts. See `docs/web-shell.md`.
 - `zen-bridge.service` — not an MCP daemon: the loopback gateway sidecar on `127.0.0.1:8081` that the Brain uses as its provider hop (`BRAIN_API_BASE`). Reads the single global `.env` and launches through the venv built by `uv`.
+- `acp-opencode.service` / `acp-agy.service` / `acp-grok.service` — Persistent ACP daemons (not MCP): each keeps one CLI agent child alive behind a `0600` Unix socket under `$XDG_RUNTIME_DIR/cognitive-lead-acp/` so Zed Remote SSH disconnects never kill sessions. `ExecStart` runs `%h/.config/opencode/scripts/acp-hands.sh serve <cli>`; zero secrets in unit files. See `scripts/acp_daemon.py` and ADR-004.
 - `launchd/ai.cognitivelead.mcp-*.plist` — macOS launchd singletons mirroring the systemd units.
 - `windows/mcp-singleton-template.xml` — Windows singleton template.

diff --git a/services/acp-agy.service b/services/acp-agy.service
new file mode 100644
index 0000000..d142546
--- /dev/null
+++ b/services/acp-agy.service
@@ -0,0 +1,13 @@
+[Unit]
+Description=Cognitive Lead Persistent ACP Daemon (Antigravity CLI)
+After=network-online.target
+Wants=network-online.target
+
+[Service]
+Type=simple
+ExecStart=%h/.config/opencode/scripts/acp-hands.sh serve agy
+Restart=always
+RestartSec=3
+
+[Install]
+WantedBy=default.target
diff --git a/services/acp-grok.service b/services/acp-grok.service
new file mode 100644
index 0000000..4f6001c
--- /dev/null
+++ b/services/acp-grok.service
@@ -0,0 +1,13 @@
+[Unit]
+Description=Cognitive Lead Persistent ACP Daemon (Grok Build CLI)
+After=network-online.target
+Wants=network-online.target
+
+[Service]
+Type=simple
+ExecStart=%h/.config/opencode/scripts/acp-hands.sh serve grok
+Restart=always
+RestartSec=3
+
+[Install]
+WantedBy=default.target
diff --git a/services/acp-opencode.service b/services/acp-opencode.service
new file mode 100644
index 0000000..0d122a8
--- /dev/null
+++ b/services/acp-opencode.service
@@ -0,0 +1,13 @@
+[Unit]
+Description=Cognitive Lead Persistent ACP Daemon (OpenCode)
+After=network-online.target
+Wants=network-online.target
+
+[Service]
+Type=simple
+ExecStart=%h/.config/opencode/scripts/acp-hands.sh serve opencode
+Restart=always
+RestartSec=3
+
+[Install]
+WantedBy=default.target
diff --git a/tests/test_zed_acp.py b/tests/test_zed_acp.py
new file mode 100644
index 0000000..1efa3ca
--- /dev/null
+++ b/tests/test_zed_acp.py
@@ -0,0 +1,573 @@
+# Sibling Docs: tests/README.md | Decisions: tests/DECISIONS.md
+"""Regression tests for persistent Zed ACP daemons, wrapper script, units, and template."""
+
+from __future__ import annotations
+
+import json
+import os
+import stat
+import subprocess
+import sys
+import tempfile
+import time
+from pathlib import Path
+
+import pytest
+
+REPO = Path(__file__).resolve().parent.parent
+DAEMON = REPO / "scripts" / "acp_daemon.py"
+WRAPPER = REPO / "scripts" / "acp-hands.sh"
+ZED_TEMPLATE = REPO / "zed" / "settings.json.template"
+SERVICES_DIR = REPO / "services"
+
+# Inline fake ACP v1 agent used to deterministically prove disconnect survival,
+# offline update buffering, replay on session/load, and permission queueing.
+FAKE_AGENT_CODE = r"""
+import json
+import sys
+import threading
+import time
+from pathlib import Path
+
+marker_file = Path(sys.argv[1])
+write_lock = threading.Lock()
+sessions = {}
+
+
+def send(obj):
+    with write_lock:
+        sys.stdout.write(json.dumps(obj) + "\n")
+        sys.stdout.flush()
+
+
+# Emit one startup unsolicited notification (mirrors grok agent stdio).
+send({"jsonrpc": "2.0", "method": "_fake/startup", "params": {"ready": True}})
+
+for raw in sys.stdin:
+    line = raw.strip()
+    if not line:
+        continue
+    msg = json.loads(line)
+    method = msg.get("method")
+    req_id = msg.get("id")
+    params = msg.get("params") or {}
+
+    if method == "initialize":
+        # Echo clientCapabilities so tests can verify fs/terminal stripping.
+        send(
+            {
+                "jsonrpc": "2.0",
+                "id": req_id,
+                "result": {
+                    "protocolVersion": 1,
+                    "agentInfo": {"name": "FakeACP", "version": "1.0"},
+                    "agentCapabilities": {
+                        "loadSession": True,
+                        "sessionCapabilities": {"list": {}, "resume": {}, "close": {}},
+                    },
+                    "_echoClientCapabilities": params.get("clientCapabilities", {}),
+                },
+            }
+        )
+    elif method == "session/new":
+        sid = f"sess-{len(sessions) + 1}"
+        sessions[sid] = {"updates": []}
+        send({"jsonrpc": "2.0", "id": req_id, "result": {"sessionId": sid}})
+    elif method == "session/list":
+        send(
+            {
+                "jsonrpc": "2.0",
+                "id": req_id,
+                "result": {"sessions": [{"sessionId": s} for s in sessions]},
+            }
+        )
+    elif method == "session/load":
+        sid = params.get("sessionId")
+        # Deliberately emit NO live updates during load so the daemon's offline
+        # buffer replay path is exercised deterministically.
+        send({"jsonrpc": "2.0", "id": req_id, "result": {"sessionId": sid}})
+    elif method == "session/prompt":
+        sid = params.get("sessionId")
+        mode = params.get("mode", "slow")
+        if mode == "slow":
+            def _work(rid=req_id, session_id=sid):
+                time.sleep(0.35)
+                send(
+                    {
+                        "jsonrpc": "2.0",
+                        "method": "session/update",
+                        "params": {
+                            "sessionId": session_id,
+                            "update": {"kind": "offline_chunk", "text": "finished while detached"},
+                        },
+                    }
+                )
+                marker_file.write_text("completed-offline", encoding="utf-8")
+                send(
+                    {
+                        "jsonrpc": "2.0",
+                        "id": rid,
+                        "result": {"stopReason": "end_turn"},
+                    }
+                )
+
+            threading.Thread(target=_work, daemon=True).start()
+        elif mode == "ask_perm":
+            def _ask(rid=req_id, session_id=sid):
+                time.sleep(0.25)
+                send(
+                    {
+                        "jsonrpc": "2.0",
+                        "id": "agent-perm-1",
+                        "method": "session/request_permission",
+                        "params": {"sessionId": session_id, "tool": "rm -rf /tmp/x"},
+                    }
+                )
+                # Keep prompt open until permission response arrives.
+                sessions[session_id]["pending_prompt_id"] = rid
+
+            threading.Thread(target=_ask, daemon=True).start()
+    elif req_id == "agent-perm-1" and "result" in msg:
+        # Permission response received from reconnected client.
+        decision = msg["result"].get("decision")
+        for sid, state in sessions.items():
+            rid = state.pop("pending_prompt_id", None)
+            if rid is not None:
+                marker_file.write_text(f"perm:{decision}", encoding="utf-8")
+                send(
+                    {
+                        "jsonrpc": "2.0",
+                        "id": rid,
+                        "result": {"stopReason": f"perm_{decision}"},
+                    }
+                )
+"""
+
+
+def _short_runtime_dir() -> Path:
+    """Return a short temp dir so AF_UNIX socket paths stay well under 104 bytes."""
+    return Path(tempfile.mkdtemp(prefix="acp-test-", dir="/tmp"))
+
+
+def _wait_for_socket(sock_path: Path, timeout: float = 5.0) -> None:
+    deadline = time.monotonic() + timeout
+    while time.monotonic() < deadline:
+        if sock_path.exists():
+            return
+        time.sleep(0.05)
+    raise AssertionError(f"daemon socket did not appear: {sock_path}")
+
+
+def test_wrapper_syntax_and_dry_run_modes():
+    """scripts/acp-hands.sh passes bash -n and resolves serve/attach commands cleanly."""
+    assert WRAPPER.is_file(), "scripts/acp-hands.sh missing"
+    assert DAEMON.is_file(), "scripts/acp_daemon.py missing"
+
+    syntax = subprocess.run(
+        ["bash", "-n", str(WRAPPER)], capture_output=True, text=True
+    )
+    assert syntax.returncode == 0, syntax.stderr
+
+    text = WRAPPER.read_text(encoding="utf-8")
+    assert "set -euo pipefail" in text
+
+    env = dict(os.environ, CL_DRY_RUN="1")
+    for target in ("opencode", "agy", "grok"):
+        attach = subprocess.run(
+            ["bash", str(WRAPPER), target], capture_output=True, text=True, env=env
+        )
+        assert attach.returncode == 0, attach.stderr
+        assert f"acp_daemon.py attach {target}" in attach.stdout
+
+    serve_oc = subprocess.run(
+        ["bash", str(WRAPPER), "serve", "opencode"],
+        capture_output=True,
+        text=True,
+        env=env,
+    )
+    assert serve_oc.returncode == 0, serve_oc.stderr
+    assert "serve opencode --" in serve_oc.stdout and "acp" in serve_oc.stdout
+
+    serve_agy = subprocess.run(
+        ["bash", str(WRAPPER), "serve", "agy"],
+        capture_output=True,
+        text=True,
+        env=env,
+    )
+    assert serve_agy.returncode == 0, serve_agy.stderr
+    assert "--agent cognitive-executor" in serve_agy.stdout
+    assert "--dangerously-skip-permissions" not in serve_agy.stdout
+
+    serve_grok = subprocess.run(
+        ["bash", str(WRAPPER), "serve", "grok"],
+        capture_output=True,
+        text=True,
+        env=env,
+    )
+    assert serve_grok.returncode == 0, serve_grok.stderr
+    assert "--no-auto-update agent --always-approve stdio" in serve_grok.stdout
+
+    bad = subprocess.run(
+        ["bash", str(WRAPPER), "unknown-cli"],
+        capture_output=True,
+        text=True,
+        env=env,
+    )
+    assert bad.returncode != 0
+    assert bad.stdout == "", "invalid target must write zero bytes to stdout"
+    assert bad.stderr.strip() != ""
+
+
+def test_systemd_units_and_zed_template_contract():
+    """All three ACP systemd units and zed/settings.json.template follow HQ contracts."""
+    for name in ("opencode", "agy", "grok"):
+        unit = SERVICES_DIR / f"acp-{name}.service"
+        assert unit.is_file(), f"missing unit: {unit}"
+        body = unit.read_text(encoding="utf-8")
+        assert f"acp-hands.sh serve {name}" in body
+        assert "Restart=always" in body
+        assert "%h/" in body
+        assert "/home/" not in body, f"hardcoded home path in {unit.name}"
+        if name == "agy":
+            assert "--dangerously-skip-permissions" not in body
+
+    assert ZED_TEMPLATE.is_file(), "zed/settings.json.template missing"
+    cfg = json.loads(ZED_TEMPLATE.read_text(encoding="utf-8"))
+    servers = cfg["agent_servers"]
+    assert set(servers.keys()) == {
+        "OpenCode (Hands)",
+        "Antigravity (Hands)",
+        "Grok Build (Hands)",
+    }
+    expected_args = {
+        "OpenCode (Hands)": ["opencode"],
+        "Antigravity (Hands)": ["agy"],
+        "Grok Build (Hands)": ["grok"],
+    }
+    for label, args in expected_args.items():
+        entry = servers[label]
+        assert entry["type"] == "custom"
+        assert entry["command"].endswith("scripts/acp-hands.sh")
+        assert entry["args"] == args
+        assert isinstance(entry["env"], dict)
+
+
+def test_acp_daemon_disconnect_survival_replay_and_status(tmp_path):
+    """Client disconnect must NOT kill child; offline updates replay on session/load; status must not evict."""
+    runtime_dir = _short_runtime_dir()
+    fake_script = tmp_path / "fake_acp.py"
+    fake_script.write_text(FAKE_AGENT_CODE, encoding="utf-8")
+    marker = tmp_path / "marker.txt"
+    env = dict(os.environ, ACP_DAEMON_RUNTIME_DIR=str(runtime_dir))
+
+    daemon_proc = subprocess.Popen(
+        [
+            sys.executable,
+            str(DAEMON),
+            "serve",
+            "fake",
+            "--",
+            sys.executable,
+            "-u",
+            str(fake_script),
+            str(marker),
+        ],
+        stdout=subprocess.PIPE,
+        stderr=subprocess.PIPE,
+        text=True,
+        env=env,
+    )
+    sock_path = runtime_dir / "fake.sock"
+    try:
+        _wait_for_socket(sock_path)
+        assert stat.S_IMODE(runtime_dir.stat().st_mode) == 0o700
+        assert stat.S_IMODE(sock_path.stat().st_mode) == 0o600
+
+        # Client 1 connects, initializes (with fs/terminal caps that must be stripped),
+        # creates a session, starts a slow prompt, and disconnects BEFORE completion.
+        c1 = subprocess.Popen(
+            [sys.executable, str(DAEMON), "attach", "fake"],
+            stdin=subprocess.PIPE,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+            env=env,
+        )
+        assert c1.stdin and c1.stdout
+        c1.stdin.write(
+            json.dumps(
+                {
+                    "jsonrpc": "2.0",
+                    "id": 1,
+                    "method": "initialize",
+                    "params": {
+                        "protocolVersion": 1,
+                        "clientCapabilities": {
+                            "fs": {"readTextFile": True},
+                            "terminal": True,
+                            "customCap": True,
+                        },
+                    },
+                }
+            )
+            + "\n"
+        )
+        c1.stdin.flush()
+
+        # Drain lines until id=1 initialize response arrives (startup notification may precede it).
+        init_resp = None
+        for _ in range(5):
+            raw = c1.stdout.readline()
+            msg = json.loads(raw)
+            if msg.get("id") == 1:
+                init_resp = msg
+                break
+        assert init_resp is not None
+        echoed_caps = init_resp["result"]["_echoClientCapabilities"]
+        assert "fs" not in echoed_caps
+        assert "terminal" not in echoed_caps
+        assert echoed_caps.get("customCap") is True
+
+        # Status check while Client 1 is attached must NOT disconnect Client 1.
+        st = subprocess.run(
+            [sys.executable, str(DAEMON), "status", "fake", "--json"],
+            capture_output=True,
+            text=True,
+            env=env,
+            timeout=5,
+        )
+        assert st.returncode == 0, st.stderr
+        st_data = json.loads(st.stdout)
+        assert st_data["child_alive"] is True
+        assert st_data["client_connected"] is True
+
+        c1.stdin.write(
+            json.dumps(
+                {"jsonrpc": "2.0", "id": 2, "method": "session/new", "params": {}}
+            )
+            + "\n"
+        )
+        c1.stdin.flush()
+        new_resp = json.loads(c1.stdout.readline())
+        assert new_resp["id"] == 2
+        sid = new_resp["result"]["sessionId"]
+
+        # Start slow prompt, then abruptly close Client 1 stdin (simulating SSH drop).
+        c1.stdin.write(
+            json.dumps(
+                {
+                    "jsonrpc": "2.0",
+                    "id": 3,
+                    "method": "session/prompt",
+                    "params": {"sessionId": sid, "mode": "slow"},
+                }
+            )
+            + "\n"
+        )
+        c1.stdin.flush()
+        time.sleep(0.05)
+        c1.stdin.close()
+        c1.wait(timeout=5)
+
+        # Wait for fake agent to finish writing marker while detached.
+        deadline = time.monotonic() + 3.0
+        while time.monotonic() < deadline and not marker.exists():
+            time.sleep(0.05)
+        assert marker.read_text(encoding="utf-8") == "completed-offline"
+
+        # Client 2 connects (reusing id=1, id=2!) and gets cached initialize + replayed update on session/load.
+        c2 = subprocess.Popen(
+            [sys.executable, str(DAEMON), "attach", "fake"],
+            stdin=subprocess.PIPE,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+            env=env,
+        )
+        assert c2.stdin and c2.stdout
+        c2.stdin.write(
+            json.dumps(
+                {
+                    "jsonrpc": "2.0",
+                    "id": 1,
+                    "method": "initialize",
+                    "params": {"protocolVersion": 1, "clientCapabilities": {}},
+                }
+            )
+            + "\n"
+        )
+        c2.stdin.flush()
+        c2_init = None
+        for _ in range(5):
+            msg = json.loads(c2.stdout.readline())
+            if msg.get("id") == 1:
+                c2_init = msg
+                break
+        assert c2_init is not None
+        assert c2_init["result"]["agentInfo"]["name"] == "FakeACP"
+
+        c2.stdin.write(
+            json.dumps(
+                {
+                    "jsonrpc": "2.0",
+                    "id": 2,
+                    "method": "session/load",
+                    "params": {"sessionId": sid},
+                }
+            )
+            + "\n"
+        )
+        c2.stdin.flush()
+
+        replayed_updates = []
+        load_resp = None
+        for _ in range(10):
+            msg = json.loads(c2.stdout.readline())
+            if msg.get("method") == "session/update":
+                replayed_updates.append(msg)
+            elif msg.get("id") == 2:
+                load_resp = msg
+                break
+        assert load_resp is not None
+        assert any(
+            u["params"]["update"]["text"] == "finished while detached"
+            for u in replayed_updates
+        )
+
+        c2.stdin.close()
+        c2.wait(timeout=5)
+    finally:
+        subprocess.run(
+            [sys.executable, str(DAEMON), "stop", "fake"],
+            capture_output=True,
+            text=True,
+            env=env,
+            timeout=5,
+        )
+        daemon_proc.wait(timeout=5)
+
+
+def test_acp_daemon_queues_offline_permission_request_never_auto_approves(tmp_path):
+    """Agent permission requests while detached must queue until a client reconnects."""
+    runtime_dir = _short_runtime_dir()
+    fake_script = tmp_path / "fake_acp_perm.py"
+    fake_script.write_text(FAKE_AGENT_CODE, encoding="utf-8")
+    marker = tmp_path / "perm_marker.txt"
+    env = dict(os.environ, ACP_DAEMON_RUNTIME_DIR=str(runtime_dir))
+
+    daemon_proc = subprocess.Popen(
+        [
+            sys.executable,
+            str(DAEMON),
+            "serve",
+            "permtest",
+            "--",
+            sys.executable,
+            "-u",
+            str(fake_script),
+            str(marker),
+        ],
+        stdout=subprocess.PIPE,
+        stderr=subprocess.PIPE,
+        text=True,
+        env=env,
+    )
+    sock_path = runtime_dir / "permtest.sock"
+    try:
+        _wait_for_socket(sock_path)
+        c1 = subprocess.Popen(
+            [sys.executable, str(DAEMON), "attach", "permtest"],
+            stdin=subprocess.PIPE,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+            env=env,
+        )
+        assert c1.stdin and c1.stdout
+        c1.stdin.write(
+            json.dumps(
+                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}
+            )
+            + "\n"
+        )
+        c1.stdin.flush()
+        for _ in range(5):
+            if json.loads(c1.stdout.readline()).get("id") == 1:
+                break
+        c1.stdin.write(
+            json.dumps(
+                {"jsonrpc": "2.0", "id": 2, "method": "session/new", "params": {}}
+            )
+            + "\n"
+        )
+        c1.stdin.flush()
+        sid = json.loads(c1.stdout.readline())["result"]["sessionId"]
+        c1.stdin.write(
+            json.dumps(
+                {
+                    "jsonrpc": "2.0",
+                    "id": 3,
+                    "method": "session/prompt",
+                    "params": {"sessionId": sid, "mode": "ask_perm"},
+                }
+            )
+            + "\n"
+        )
+        c1.stdin.flush()
+        time.sleep(0.05)
+        c1.stdin.close()
+        c1.wait(timeout=5)
+
+        # Wait past the 0.25s delay — daemon must NOT auto-approve while offline.
+        time.sleep(0.4)
+        assert not marker.exists(), "daemon must never auto-approve offline permissions"
+
+        # Client 2 reconnects and receives the queued permission request after initialize.
+        c2 = subprocess.Popen(
+            [sys.executable, str(DAEMON), "attach", "permtest"],
+            stdin=subprocess.PIPE,
+            stdout=subprocess.PIPE,
+            stderr=subprocess.PIPE,
+            text=True,
+            env=env,
+        )
+        assert c2.stdin and c2.stdout
+        c2.stdin.write(
+            json.dumps(
+                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}
+            )
+            + "\n"
+        )
+        c2.stdin.flush()
+        perm_req = None
+        for _ in range(8):
+            msg = json.loads(c2.stdout.readline())
+            if msg.get("method") == "session/request_permission":
+                perm_req = msg
+                break
+        assert perm_req is not None
+        assert perm_req["id"] == "agent-perm-1"
+
+        # Client 2 denies it explicitly -> child records perm:deny.
+        c2.stdin.write(
+            json.dumps(
+                {"jsonrpc": "2.0", "id": perm_req["id"], "result": {"decision": "deny"}}
+            )
+            + "\n"
+        )
+        c2.stdin.flush()
+        deadline = time.monotonic() + 2.0
+        while time.monotonic() < deadline and not marker.exists():
+            time.sleep(0.05)
+        assert marker.read_text(encoding="utf-8") == "perm:deny"
+        c2.stdin.close()
+        c2.wait(timeout=5)
+    finally:
+        subprocess.run(
+            [sys.executable, str(DAEMON), "stop", "permtest"],
+            capture_output=True,
+            text=True,
+            env=env,
+            timeout=5,
+        )
+        daemon_proc.wait(timeout=5)
diff --git a/zed/settings.json.template b/zed/settings.json.template
new file mode 100644
index 0000000..218e87e
--- /dev/null
+++ b/zed/settings.json.template
@@ -0,0 +1,22 @@
+{
+  "agent_servers": {
+    "OpenCode (Hands)": {
+      "type": "custom",
+      "command": "/ABSOLUTE_HOME/.config/opencode/scripts/acp-hands.sh",
+      "args": ["opencode"],
+      "env": {}
+    },
+    "Antigravity (Hands)": {
+      "type": "custom",
+      "command": "/ABSOLUTE_HOME/.config/opencode/scripts/acp-hands.sh",
+      "args": ["agy"],
+      "env": {}
+    },
+    "Grok Build (Hands)": {
+      "type": "custom",
+      "command": "/ABSOLUTE_HOME/.config/opencode/scripts/acp-hands.sh",
+      "args": ["grok"],
+      "env": {}
+    }
+  }
+}
```
<!-- END_GIT_DIFF -->
