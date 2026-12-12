# Task 466: Zed ACP Persistent Daemons And Wrappers

**File:** `tasks/completed/466-zed-acp-persistent-daemons-and-wrappers.md`
**Source:** orchestrator
**Type:** feature
**Status:** closed
**Finished:** 2026-12-12T17:19:21Z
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
- Closure (2026-12-12): Manager approved closure with exact literal "Approved for closure" after Code Reviewer PO_REVIEW_PENDING; moved to tasks/completed/ and committed atomically via custom_context_commit_and_clean_task.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `1b9d84eecacb2c0ab0baedff13a071c65a4e5116`
<!-- END_GIT_DIFF -->
