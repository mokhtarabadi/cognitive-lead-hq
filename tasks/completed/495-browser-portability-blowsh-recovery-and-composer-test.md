# Task 495: Headless Browser Portability, Blowsh :8107 Recovery, and Prompt Composer Test Alignment

**File:** `tasks/completed/495-browser-portability-blowsh-recovery-and-composer-test.md`
**Source:** manager
**Type:** bug
**Status:** closed
**Finished:** 2026-12-20T06:58:11Z
**Submitted:** 2026-12-20T06:37:14Z
**Started:** 2026-12-20T06:31:54Z
**Estimate:** 3h
**Deadline:** 2026-12-20

## Goal

Close sprint items O1, O2, and O3: add validated headless-Linux portability env vars and automatic `nvm` Node fallback to `mcp-browser-server/run-browser-mcp.sh` with an env-only systemd drop-in rollout (`T2-1`), align `blowsh` docs and switch `:8107` cleanly to `ghcr.io/mokhtarabadi/blowsh-mcp:latest` (`T2-2`), and make the Prompt Composer default-mode test quote-agnostic while aligning `tools/prompt-composer/README.md`.

## Manager's Notes

- **Brainstorm:** not required — three decoupled, reversible fixes (O1 launcher portability, O2 blowsh `:8107` port recovery, O3 quote-agnostic prompt-sync assertion) fully grounded in discovery.
- **Stack skill fallback record:** Repo root `/home/mohammad/cognitive-lead-hq`; marker scan (`Bash`, `Python`, `Node/JS`, `systemd`, `Docker`, no single downstream app framework); matched skills (`kanban-lifecycle`, `testing-verification`, `project-memory`, `browser-qa`, `blowsh`, `versioning-and-release`); reason: multi-language HQ orchestration repo governed by global workflow skills.
- **Manager-authorized T2 host operations:**
  - `T2-1`: sync `run-browser-mcp.sh` to `~/.config/opencode/mcp-browser-server/`, rewrite `~/.config/systemd/user/mcp-browser.service.d/override.conf` to `Environment=` lines only, and restart `mcp-browser.service`.
  - `T2-2`: disarm `restart=unless-stopped` on the 4 legacy `blowsh-singleton-prev-*` containers (never delete them; leave `blowsh-test-local` untouched) and recreate `blowsh-singleton` on `:8107` with `ghcr.io/mokhtarabadi/blowsh-mcp:latest`.

## Local TODOs

- [x] Phase 1 (`O1` + `T2-1`): Add 5 red-first portability tests, update `run-browser-mcp.sh`, sync living docs + memory, deploy env-only `override.conf`, restart `mcp-browser.service`, verify live `:8109` smoke probe.
- [x] Phase 2 (`O2` + `T2-2`): Align `docs/blowsh-direct-egress.md` timeouts, remove `2>/dev/null` from `docs/blowsh-proxy-options.md`, disarm legacy containers, switch `:8107` to `blowsh-singleton`, verify live `fetch_web` + `search_web` smoke probe.
- [x] Phase 3 (`O3`): Switch `tests/test_prompt_sync.py` to quote-agnostic regex, update `tools/prompt-composer/README.md` CDN wording, verify `90 passed`.
- [x] Phase 4: Run all bash-phase verification gates, update `CHANGELOG.md`, lint task file, and transition to QA.

## Acceptance Criteria

- [x] `tests/test_browser_mcp.py` adds the 5 red-first portability tests and passes with exit code `0`.
- [x] `mcp-browser-server/run-browser-mcp.sh` validates `MCP_BROWSER_NO_SANDBOX`, `MCP_BROWSER_EXECUTABLE_PATH`, and `MCP_BROWSER_NODE_DIR` (exit `2` on invalid format, exit `1` on missing/non-executable), adds automatic `nvm` `PATH` fallback, passes `bash -n`, and contains zero `2>/dev/null`.
- [x] `mcp-browser-server/README.md`, `mcp-browser-server/DECISIONS.md` (`ADR-002`), `LLM.txt`, and `.opencode/memory/architecture/mcp-browser-server-policy.md` (+ rebuilt `index.md`) document the portability env vars and env-only systemd drop-in with zero task numbers in prose.
- [x] Live `mcp-browser.service` runs `run-browser-mcp.sh` with env-only `override.conf`, reports `active`, and passes the live Streamable HTTP smoke probe (`LIVE_BROWSER_MCP_SMOKE_OK tools=25`).
- [x] `docs/blowsh-direct-egress.md` aligns deploy timeouts (`86400000` / `1000000` / `10000`), and `docs/blowsh-proxy-options.md` removes `2>/dev/null`.
- [x] Live `blowsh-singleton` is the sole container on `127.0.0.1:8107` (`restart=unless-stopped`), all 4 legacy containers have `restart=no` (none deleted, `blowsh-test-local` untouched), and live `fetch_web` + `search_web` smoke probe prints `LIVE_BLOWSH_MCP_SMOKE_OK` with zero `EADDRINUSE` / `unexpected child exit`.
- [x] `tests/test_prompt_sync.py` uses a quote-agnostic regex for `prompt-mode` default and passes `90/90` with zero `-k` filter; `tools/prompt-composer/README.md` reads "over the pinned CDN Bootstrap stylesheet".
- [x] All bash-phase verification commands, task-number prose check, DSP `2>/dev/null` check, Option D1 check, and `git status --short` pass cleanly.

## Verification Evidence

- **Test command:** `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_browser_mcp.py -q` (Red-first TDD, then Green) + full verification gates below.
- **Expected result:** Red-first fails on new portability tests before launcher edit; after implementation all suites pass with exit code `0`, `tests/test_prompt_sync.py` reports `90 passed`, live `:8109` and `:8107` probes pass, `check_docs_sync.py` prints `docs-sync: OK`, DSP/D1 gates pass.
- **Actual result:**
  - **Red-first `tests/test_browser_mcp.py`:** `14 failed, 28 passed in 7.49s` (exit `1`) before editing `run-browser-mcp.sh`.
  - **1. `bash -n mcp-browser-server/run-browser-mcp.sh`:** exit `0`.
  - **2. `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_browser_mcp.py -q`:** `42 passed in 3.93s`, exit `0`.
  - **3. `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_prompt_sync.py -q`:** `90 passed in 1.35s`, exit `0` (zero `-k` filter).
  - **4. `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_zed_acp.py tests/test_tool_catalog_truth.py -q`:** `14 passed in 5.99s`, exit `0`.
  - **5. `python3 scripts/check_docs_sync.py`:** `docs-sync: OK`, exit `0`.
  - **6. Task-number prose gate:** `grep -En "Task 49[0-9]|#49[0-9]" ...` returned 0 new task numbers; only pre-existing `mcp-browser-server/DECISIONS.md:16` (`ADR-001` rollback referencing `Task 494`) matched.
  - **7. DSP `2>/dev/null` gate:** `grep -En "2>/dev/null" mcp-browser-server/run-browser-mcp.sh docs/blowsh-proxy-options.md` returned 0 hits, exit `1`.
  - **8. Option D1 + clean tree:** `OPTION_D1_OK`, zero `node_modules/` paths tracked or staged.
  - **Live `T2-1` `:8109` (`mcp-browser.service`):** `active`, `ExecStart` points to `/home/mohammad/.config/opencode/mcp-browser-server/run-browser-mcp.sh`, Streamable HTTP probe printed `LIVE_BROWSER_MCP_SMOKE_OK tools=25` (exit `0`).
  - **Live `T2-2` `:8107` (`blowsh-singleton`):** `blowsh-singleton` (`ghcr.io/mokhtarabadi/blowsh-mcp:latest`, `2.10.3`) is the sole running container on `127.0.0.1:8107->8107/tcp` with `restart=unless-stopped`; all 4 legacy containers (`blowsh-singleton-prev-fast-20261203-075546`, `blowsh-singleton-prev-20261203-075157`, `blowsh-singleton-prev-20261203-073340`, `blowsh-singleton-prev-20261129`) have `restart=no` and remain preserved for rollback (`blowsh-test-local` untouched). Streamable HTTP probe: `fetch_web` `https://example.com` (`type=html`) OK (`Example Domain`, `isError=false`), `fetch_web` `https://www.cloudflare.com/cdn-cgi/trace` OK (`isError=false`, `loc=FR`, `colo=CDG`, `warp=on` — matches host direct egress `curl` identically: `loc=FR`, `colo=CDG`, `warp=on`), `search_web` `"example domain"` OK (`chars=1027`), printed `LIVE_BLOWSH_MCP_SMOKE_OK`. Container logs show zero `EADDRINUSE` and zero `unexpected child exit`.
  - **QA Round 1 Hotfix (`V1`, `V2`, `M1`):**
    - **Red-first `tests/test_browser_mcp.py`:** `4 failed, 40 passed in 3.96s` (exit `1`) before patching `run-browser-mcp.sh` (colons exited `1` instead of `2`; directory `node` exited `0` instead of `1`; `v22.0.0/bin/node` dir beat `v20.10.0/bin/node` file).
    - **1. `bash -n mcp-browser-server/run-browser-mcp.sh`:** exit `0`.
    - **2. `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_browser_mcp.py -q`:** `44 passed in 3.19s`, exit `0`.
    - **3. `uv run --offline --project mcp-context-server --with pytest python -m pytest tests/test_prompt_sync.py -q`:** `90 passed in 0.68s`, exit `0`.
    - **4. `python3 scripts/check_docs_sync.py`:** `docs-sync: OK`, exit `0`.
    - **5. `grep -En "2>/dev/null" mcp-browser-server/run-browser-mcp.sh docs/blowsh-proxy-options.md`:** 0 hits, exit `1`.
    - **6. Live `T2-1` re-sync & `:8109` smoke probe:** `active`, `LIVE_BROWSER_MCP_SMOKE_OK tools=25`, exit `0`.
- **Exit code:** `0`

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every multi-phase task):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Restarting `mcp-browser.service` or switching `:8107` `blowsh-singleton` temporarily interrupts live MCP endpoints; malformed env vars could break launcher startup.
- **Rollback plan:**
  - `O1`/`T2-1`: revert `mcp-browser-server/run-browser-mcp.sh` and restore the backed-up `override.conf`, then `systemctl --user daemon-reload && systemctl --user restart mcp-browser.service`.
  - `O2`/`T2-2`: stop/remove new `blowsh-singleton` and restore `restart=unless-stopped` + `docker start blowsh-singleton-prev-fast-20261203-075546`.
  - `O3`: revert `tests/test_prompt_sync.py` and `tools/prompt-composer/README.md`.

## Phase 1: `mcp-browser` Headless-Linux Portability + `T2-1` Host Rollout

### Local TODOs

- [x] Read launcher, service unit, living docs, and `tests/test_browser_mcp.py`.
- [x] Add 5 red-first portability tests to `tests/test_browser_mcp.py` and record RED failure.
- [x] Update `mcp-browser-server/run-browser-mcp.sh` with validated env vars and `nvm` fallback; verify `bash -n` and pytest green.
- [x] Update `mcp-browser-server/README.md`, `mcp-browser-server/DECISIONS.md` (`ADR-002`), `LLM.txt`, and `.opencode/memory/architecture/mcp-browser-server-policy.md` (+ `rebuild_memory_index`).
- [x] Execute `T2-1` host rollout (`install`, env-only `override.conf`, `daemon-reload` + restart, live `:8109` smoke probe).

## Phase 2: `blowsh` `:8107` Docker Recovery & Docs Alignment + `T2-2` Switchover

### Local TODOs

- [x] Read `docs/blowsh-direct-egress.md` and `docs/blowsh-proxy-options.md`.
- [x] Align deploy timeouts in `docs/blowsh-direct-egress.md` and remove `2>/dev/null` in `docs/blowsh-proxy-options.md`.
- [x] Pull `ghcr.io/mokhtarabadi/blowsh-mcp:latest`, disarm restart policy on 4 legacy containers, stop stale hijacking container, recreate `blowsh-singleton` on `:8107`, and run live `fetch_web` + `search_web` smoke probe.

## Phase 3: Prompt Composer Test & Doc Alignment

### Local TODOs

- [x] Replace single-quote assertion in `tests/test_prompt_sync.py` with quote-agnostic regex.
- [x] Update `tools/prompt-composer/README.md` CDN wording.
- [x] Run full `tests/test_prompt_sync.py` (`90 passed`, exit `0`).

## Phase 4: Full Verification, CHANGELOG & QA Transition

### Local TODOs

- [x] Run all bash-phase verification commands and record results in `## Verification Evidence`.
- [x] Update `CHANGELOG.md` via Parse-Then-Append.
- [x] Check satisfied AC/DoD boxes, run `lint_task_file`, verify clean staged set, and call `custom_context_qa_transition`.

## Execution Log & Reasoning

- **Stack skill fallback:** Multi-language HQ orchestration repo (`Bash`, `Python`, `Node/JS`, `systemd`, `Docker`); no single downstream app framework skill matches, so workflow skills (`kanban-lifecycle`, `testing-verification`, `project-memory`, `browser-qa`, `blowsh`, `versioning-and-release`) governed execution.
- **Previous `override.conf` backup (paths only):**
  - `Environment=PATH=/home/mohammad/.nvm/versions/node/v26.13.1/bin:/usr/local/bin:/usr/bin:/bin`
  - `ExecStart=`
  - `ExecStart=%h/.config/opencode/mcp-browser-server/node_modules/.bin/playwright-mcp --host 127.0.0.1 --port 8109 --headless --isolated --no-sandbox --executable-path /home/mohammad/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell`
- **O1 (`mcp-browser` portability + `T2-1`):** Added 5 red-first tests in `tests/test_browser_mcp.py` (observed `14 failed, 28 passed`), then implemented `SAFE_ABS_PATH_RE` format validation (exit `2`), runtime existence/executable checks (exit `1`), explicit `MCP_BROWSER_NODE_DIR` `PATH` prepend, version-sorted `~/.nvm/versions/node/*/bin` fallback, and optional `--no-sandbox` / `--executable-path` flags in `mcp-browser-server/run-browser-mcp.sh`. Kept `services/mcp-browser.service` portable. Updated `mcp-browser-server/README.md`, `mcp-browser-server/DECISIONS.md` (`ADR-002`), `LLM.txt`, and `.opencode/memory/architecture/mcp-browser-server-policy.md` (+ rebuilt `index.md`: 41 memories indexed). Synced launcher and rewrote `override.conf` to `Environment=` lines only, restarted `mcp-browser.service` (`active`), and verified `LIVE_BROWSER_MCP_SMOKE_OK tools=25`.
- **O2 (`blowsh` `:8107` recovery + `T2-2`):** Aligned `docs/blowsh-direct-egress.md` deploy timeouts (`86400000` / `1000000` / `10000`) to match its production anti-orphan-Firefox section and removed `2>/dev/null` from `docs/blowsh-proxy-options.md`. Pulled `ghcr.io/mokhtarabadi/blowsh-mcp:latest` (digest `sha256:34b37c9d...`), disarmed `restart=no` on all 4 legacy containers without deleting them (`blowsh-test-local` untouched), stopped `blowsh-singleton-prev-fast-20261203-075546`, removed exited `blowsh-singleton`, and started fresh `blowsh-singleton` (`2.10.3`) with `PROXY_TYPE=none` and aligned timeouts. Verified `fetch_web` (`example.com`, `cloudflare.com/cdn-cgi/trace` matching host direct egress `warp=on`, `colo=CDG`, `loc=FR`) and `search_web` (`LIVE_BLOWSH_MCP_SMOKE_OK`). Note: `blowsh-mcp` v2.10.3 markdown extraction of `example.com` omits the `<title>`/`<h1>`, so the HTML fetch confirmed `"Example Domain"` while markdown returned body text with `isError=false`.
- **O3 (Prompt Composer test + doc alignment):** Replaced single-quoted `'prompt-mode': 'manual'` check in `tests/test_prompt_sync.py` with a quote-agnostic regex and updated `tools/prompt-composer/README.md` to reference the pinned CDN Bootstrap stylesheet. Full `tests/test_prompt_sync.py` passed `90/90`.
- **QA Round 1 Hotfix (`V1`, `V2`, `M1`):** Tightened `SAFE_ABS_PATH_RE` in `mcp-browser-server/run-browser-mcp.sh` to remove `:` (rejecting POSIX `PATH` separator injection with exit `2`), added regular-file checks (`-f`) alongside `-x` for both `MCP_BROWSER_NODE_DIR/node` and `nvm` fallback candidates (skipping directories named `node`), and expanded `tests/test_browser_mcp.py` with red-first regression tests covering colons, directory `node`, and `sort -V` (`v20.10.0` > `v20.9.0`, skipping dir `v22.0.0/bin/node`). Re-synced the host launcher, restarted `mcp-browser.service` (`active`), verified `LIVE_BROWSER_MCP_SMOKE_OK tools=25`, and updated `CHANGELOG.md` pass count (`42 passed` -> `44 passed`).

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `fc2413d02e58d5669fb8dddaeaeed4e9cf8bd48c`
<!-- END_GIT_DIFF -->
