# Task 495: Headless Browser Portability, Blowsh :8107 Recovery, and Prompt Composer Test Alignment

**File:** `tasks/qa/495-browser-portability-blowsh-recovery-and-composer-test.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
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
```diff
diff --git a/.opencode/memory/architecture/mcp-browser-server-policy.md b/.opencode/memory/architecture/mcp-browser-server-policy.md
index ef03794..bb25807 100644
--- a/.opencode/memory/architecture/mcp-browser-server-policy.md
+++ b/.opencode/memory/architecture/mcp-browser-server-policy.md
@@ -9,5 +9,6 @@ Local web UI verification uses pinned Microsoft `@playwright/mcp@0.0.88` (`engin
 - **Boundary:** strictly separate from `blowsh` (`http://127.0.0.1:8107/mcp`), which handles SSRF-guarded public internet search/fetch/crawl.
 - **Host header quirk:** omit `--allowed-hosts` by default because `@playwright/mcp@0.0.88` matches `Host` including port when overridden and rejects `127.0.0.1:<port>` with HTTP `403`, whereas the built-in default safely allows `localhost`, loopback IPs, and `--host`.
 - **Launcher validation:** `HOSTS_RE` requires explicit comma-separated `host[:port]` (rejects wildcard `*`, leading `-`, empty items); `ORIGIN_RE` requires explicit semicolon-separated `http://` or `https://` origins (rejects `file://`, leading `-`, empty segments, whitespace, shell metacharacters).
+- **Headless Linux portability (env-only drop-in policy):** never override `ExecStart=` in `~/.config/systemd/user/mcp-browser.service.d/override.conf` to bypass `run-browser-mcp.sh`. Use `Environment=` lines only: `MCP_BROWSER_NO_SANDBOX` (`0`|`1`, adds `--no-sandbox`), `MCP_BROWSER_EXECUTABLE_PATH` (clean absolute executable path, adds `--executable-path`), and `MCP_BROWSER_NODE_DIR` (clean absolute directory containing executable `node`, prepended to `PATH`). When `MCP_BROWSER_NODE_DIR` is unset and `node` is missing from `PATH`, the launcher automatically selects the highest executable `~/.nvm/versions/node/*/bin`. Format violations exit `2`; missing/non-executable paths exit `1`.
 - **RCE-equivalent tool guard:** upstream ships no CLI flag to remove `browser_run_code_unsafe`, so defense-in-depth denies it at the harness permission layer (`opencode.json`, `opencode.json.template`, `agy/settings.json.template`, `cursor/cli-config.permissions.json`, `gemini-extension.json`, `policies/zac.toml`).
-- **Git hygiene:** `mcp-browser-server/node_modules/`, `package-lock.json`, and `.npm-cache/` stay gitignored and are never staged.
\ No newline at end of file
+- **Git hygiene:** `mcp-browser-server/node_modules/`, `package-lock.json`, and `.npm-cache/` stay gitignored and are never staged.
diff --git a/CHANGELOG.md b/CHANGELOG.md
index be158b3..7eb50d0 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 495 — `mcp-browser` headless-Linux portability, `blowsh` `:8107` recovery, and Prompt Composer test alignment (2026-12-20):** added validated portability environment variables (`MCP_BROWSER_NO_SANDBOX`, `MCP_BROWSER_EXECUTABLE_PATH`, `MCP_BROWSER_NODE_DIR`) and automatic version-sorted `~/.nvm/versions/node/*/bin` `PATH` fallback to `mcp-browser-server/run-browser-mcp.sh` with 5 red-first TDD tests in `tests/test_browser_mcp.py` (`42 passed`). Documented the env-only systemd drop-in contract in `mcp-browser-server/README.md`, `mcp-browser-server/DECISIONS.md` (`ADR-002`), `LLM.txt`, and `.opencode/memory/architecture/mcp-browser-server-policy.md` (+ rebuilt `index.md`), and rolled out `T2-1` to host `mcp-browser.service` (`active`, `LIVE_BROWSER_MCP_SMOKE_OK tools=25`). Aligned `docs/blowsh-direct-egress.md` deploy timeouts (`86400000` / `1000000` / `10000`), removed `2>/dev/null` from `docs/blowsh-proxy-options.md`, and executed `T2-2` switching `:8107` cleanly to `blowsh-singleton` (`ghcr.io/mokhtarabadi/blowsh-mcp:latest` `2.10.3`, `restart=unless-stopped`, 4 legacy containers disarmed to `restart=no` without deletion). Updated `tests/test_prompt_sync.py` to a quote-agnostic regex for `prompt-mode` default (`90 passed` with zero `-k` filter) and aligned `tools/prompt-composer/README.md` to reference the pinned CDN Bootstrap stylesheet.
+
 - **Task 485 — Windowed brain chat history, lazy Mermaid, dead-code cleanup, and Grok config cleanup (2026-12-17):** added `ViewerStore.list_messages_page` (`limit` 1..200 default `20`, `before_seq`, `after_seq`) in `mcp-brain-viewer/store.py` and `GET /api/sessions/{id}/messages` + windowed `GET /api/sessions/{id}` in `mcp-brain-viewer/server.py`. Updated `mcp-brain-viewer/static/` (`index.html?v=8`, `viewer.css`, `viewer.js`) with `#load-older-bar` scroll-anchored older-page prepends, `?after_seq=` delta reconciliation, `.msg-card` `content-visibility: auto`, lazy Mermaid rendering on `<details>` `toggle` expand (with open-only theme re-renders), dead-code removal (`STREAM_PLAIN_THRESHOLD`, `renderStreamingBody`, `renderMermaid`), `restoreUnsentDraft` `resetStreamingState()`, dynamic `mediaInputEl.accept` + inline attachment errors, and cleaned stale `[mcp_servers.brain-viewer]` from `~/.grok/config.toml`.

 - **Task 484 — ACP Brain chat and removal of the viewer MCP (2026-12-16):** replaced the `mcp-brain-viewer` MCP server (`render_output`, `viewer_status`, `/mcp`) and project feeds with a loopback ACP JSON-RPC chat bridge (`mcp-brain-viewer/acp_bridge.py`, `agent-client-protocol`) spawning zero-tool `cognitive-brain` subprocesses (`agy acp --agent cognitive-brain --stdio`, fail-closed `opencode acp`, fail-closed `gemini -e none --acp`, fail-closed `grok --no-auto-update --agent cognitive-brain --no-subagents agent stdio`) with `mcp_servers=[]`, per-session `selected_config` persistence + reopen re-application, real ACP `UsageUpdate`/`PromptResponse.usage`/`agent_info`/`prompt_capabilities` telemetry (`meta`), `AvailableCommandsUpdate` slash-command capture (`commands`), ACP `image_block`/`audio_block` attachment dispatch, ACP-chat-only `ACP_CHAT_OPENUI_PREFERENCE` + compact follow-up `ACP_CHAT_OPENUI_REMINDER` (bypassed on `/` slash commands), dead-process recovery, `session/load` replay suppression, `> 64 KiB` UTF-8-safe paste chunking, Strategy C multi-turn ingestion for `> 128 KiB` pastes (`suppress_turn` + `status` events), and strict permission denial. Made `POST /api/sessions/{id}/prompt` asynchronous (`202 Accepted` + SSE `retry: 2000`, `10s` ping, immediate `commands` replay, `meta`, `done`/`turn_error` + `409` overlap guard + `attachments` validation + slash-command auto-title guard) so turns over 100s survive Cloudflare proxy timeouts, and added `PATCH /api/sessions/{id}` (`title`, `pinned`, `archived`). Built a responsive two-pane chat inbox UI (`mcp-brain-viewer/static/`) with WCAG AA Dark/Light theme switching (`DESIGN.md` + `theme.css`), `#acp-meta-bar` telemetry, O(1) hidden thought length tracking (`streamingThoughtLen`) + adaptive `requestAnimationFrame` (`120–450ms`) + `24 KiB` plain-text streaming & `8 KiB` live thought tail-capping (preventing browser "Page Unresponsive" freezes), incremental `reconcileSessionState` polling, `AbortController` timeouts, 3s reconnect polling, `online`/`visibilitychange` recovery, JSON `{text, pastes}` `localStorage` drafts (`bv_draft:<id>`, cleared only on `202`), smart auto-scroll, `>= 4 KB` UTF-8 paste chips (`resource` blocks), media attach (`#btn-attach-media` + clipboard file paste), `agent_thought_chunk` toggle, model/variant `config_options` pickers, inbox `All`/`Pinned`/`Archived` filters + pin/inline-rename/archive/2-click delete, slash-command popover (`#slash-menu`, `#btn-slash-cmds`, zero-arg `/usage` spacing fix), default-collapsed universal fences (`<details class="fence-block">`) + `Copy all fences` (dynamic 4-backtick wrapping) + `execCommand` clipboard fallback, strict `0..100` `data-pct` allowlist in `safe-markdown.js` + `BarChart` width hydration (`openui-preview.js`), Prompt Composer `toggleComposerTheme` closure fix, and Mermaid 12.4.1 from pinned jsDelivr CDN with SRI. Removed the headless Brain pipe from `agents/cognitive-executor.md`, `brain-viewer` MCP wiring from `scripts/build_antigravity_plugin.py` (while generating zero-tool `cognitive-brain` / `prompts/brain.md` across all 8 harnesses including Cursor without `CURSOR_BANNER`, Codex, and Muse), and stale `brain-viewer`/`render_output` references across scripts, harnesses, and docs, regenerating all 8 harnesses. `system-prompt.md`, `system-prompt.manual.md`, and `mcp-brain-bridge/` stay byte-identical, and production `600_000` PBKDF2 iterations remain untouched and regression-pinned.
diff --git a/LLM.txt b/LLM.txt
index b381d68..1c85540 100644
--- a/LLM.txt
+++ b/LLM.txt
@@ -540,6 +540,16 @@ chmod +x ~/.config/opencode/mcp-browser-server/run-browser-mcp.sh
 npm install --no-package-lock --prefix ~/.config/opencode/mcp-browser-server
 npx --prefix ~/.config/opencode/mcp-browser-server playwright install chromium

+# Optional (headless Ubuntu/AppArmor hosts): configure portability via an
+# env-only drop-in so ExecStart stays routed through run-browser-mcp.sh.
+# mkdir -p ~/.config/systemd/user/mcp-browser.service.d
+# cat <<'EOF' > ~/.config/systemd/user/mcp-browser.service.d/override.conf
+# [Service]
+# Environment=MCP_BROWSER_NODE_DIR=/path/to/node/bin
+# Environment=MCP_BROWSER_NO_SANDBOX=1
+# Environment=MCP_BROWSER_EXECUTABLE_PATH=/path/to/chrome-headless-shell
+# EOF
+
 systemctl --user daemon-reload
 for s in lint context memory brain telegram planner browser; do
   systemctl --user enable --now mcp-$s
diff --git a/docs/blowsh-direct-egress.md b/docs/blowsh-direct-egress.md
index 88a3c31..d49a8ae 100644
--- a/docs/blowsh-direct-egress.md
+++ b/docs/blowsh-direct-egress.md
@@ -14,9 +14,9 @@ docker run -d --name blowsh-singleton --restart unless-stopped \
   -e BROWSH_QUEUE_TIMEOUT_MS=600000 \
   -e BROWSH_RENDER_WALL_CLOCK_MS=120000 \
   -e SEARCH_DEADLINE_MS=900000 \
-  -e BROWSH_HEALTH_PROBE_TIMEOUT_MS=5000 \
-  -e BROWSH_RECYCLE_REQUESTS=100 \
-  -e BROWSH_IDLE_TIMEOUT_MS=600000 \
+  -e BROWSH_HEALTH_PROBE_TIMEOUT_MS=10000 \
+  -e BROWSH_RECYCLE_REQUESTS=1000000 \
+  -e BROWSH_IDLE_TIMEOUT_MS=86400000 \
   -e BROWSH_PREWARM=1 \
   -e SEARCH_BLOCKED_ENGINE_TTL_MS=600000 \
   -e SEARCH_FLAKY_SKIP_TTL_MS=120000 \
@@ -72,9 +72,9 @@ docker run -d --name blowsh-singleton --restart unless-stopped \
   -e BROWSH_QUEUE_TIMEOUT_MS=600000 \
   -e BROWSH_RENDER_WALL_CLOCK_MS=120000 \
   -e SEARCH_DEADLINE_MS=900000 \
-  -e BROWSH_HEALTH_PROBE_TIMEOUT_MS=5000 \
-  -e BROWSH_RECYCLE_REQUESTS=100 \
-  -e BROWSH_IDLE_TIMEOUT_MS=600000 \
+  -e BROWSH_HEALTH_PROBE_TIMEOUT_MS=10000 \
+  -e BROWSH_RECYCLE_REQUESTS=1000000 \
+  -e BROWSH_IDLE_TIMEOUT_MS=86400000 \
   -e BROWSH_PREWARM=1 \
   -e SEARCH_BLOCKED_ENGINE_TTL_MS=600000 \
   -e SEARCH_FLAKY_SKIP_TTL_MS=120000 \
diff --git a/docs/blowsh-proxy-options.md b/docs/blowsh-proxy-options.md
index e905f1d..e8e7f86 100644
--- a/docs/blowsh-proxy-options.md
+++ b/docs/blowsh-proxy-options.md
@@ -34,7 +34,7 @@ proxy.
 Direct (default):

 ```bash
-docker rm -f blowsh-singleton 2>/dev/null || true
+docker rm -f blowsh-singleton || true
 docker run -d --name blowsh-singleton --restart unless-stopped \
   -p 127.0.0.1:8107:8107 \
   -v browsh-profile:/data/browsh-profile \
diff --git a/mcp-browser-server/DECISIONS.md b/mcp-browser-server/DECISIONS.md
index 8ad2fa9..7003218 100644
--- a/mcp-browser-server/DECISIONS.md
+++ b/mcp-browser-server/DECISIONS.md
@@ -14,3 +14,10 @@
   - `T3`: Local UI QA (`:8109`) remains strictly isolated from public-internet `blowsh` (`:8107`).
 - **Consequences:** All 8 harnesses gain one shared loopback Streamable HTTP `browser` MCP server with zero per-agent browser spawn overhead and exact `tools/list` parity verified in `tests/test_browser_mcp.py`.
 - **Rollback:** Revert the Task 494 changes across `mcp-browser-server/`, `services/mcp-browser.service`, `skill-templates/browser-qa/`, `agents/cognitive-executor.md`, `opencode.json`, `harnesses/`, `scripts/build_antigravity_plugin.py`, and `prompts/fragments/`, then remove untracked `mcp-browser-server/node_modules/`.
+
+## [2026-12-20] ADR-002: Headless Linux Portability via Validated Launcher Env Vars and Env-Only Drop-In
+
+- **Context:** On headless Ubuntu/AppArmor hosts, Chromium may require `--no-sandbox` and an explicit `--executable-path` pointing at Playwright's `chrome-headless-shell`, and non-interactive `systemd --user` units often lack `nvm`'s `node` directory on `PATH`. Using a systemd `ExecStart=` override to invoke `playwright-mcp` directly bypasses `run-browser-mcp.sh` and drops loopback binding and flag-injection validation.
+- **Decision:** Keep `services/mcp-browser.service` portable and untouched (`ExecStart=.../run-browser-mcp.sh`). Add three strictly validated optional environment variables to `mcp-browser-server/run-browser-mcp.sh`: `MCP_BROWSER_NO_SANDBOX` (`0` or `1`), `MCP_BROWSER_EXECUTABLE_PATH` (clean absolute executable path without traversal/whitespace/leading `-`), and `MCP_BROWSER_NODE_DIR` (clean absolute directory containing executable `node`), plus an automatic version-sorted `~/.nvm/versions/node/*/bin` `PATH` fallback when `node` is missing. Configure host-specific overrides strictly via `Environment=` lines in `~/.config/systemd/user/mcp-browser.service.d/override.conf`.
+- **Consequences:** All host deployments keep uniform loopback, DSP, and flag-injection enforcement while supporting AppArmor/headless Linux and `nvm`-managed Node installs without hardcoding user paths in the repo unit file.
+- **Rollback:** Revert `mcp-browser-server/run-browser-mcp.sh` and restore the previous `override.conf`, then run `systemctl --user daemon-reload && systemctl --user restart mcp-browser.service`.
diff --git a/mcp-browser-server/README.md b/mcp-browser-server/README.md
index 1004193..6668296 100644
--- a/mcp-browser-server/README.md
+++ b/mcp-browser-server/README.md
@@ -12,7 +12,7 @@ Stays strictly separate from `blowsh` (`http://127.0.0.1:8107/mcp`), which handl
 - `.gitignore` — Excludes `node_modules/`, `package-lock.json`, `.npm-cache/`, `output/`, and `*.log`.
 - `run-browser-mcp.sh` — Defensive-Shell-Protocol launcher (`set -euo pipefail`, zero `2>/dev/null`), enforcing loopback host (`127.0.0.1`/`::1`), unprivileged port bounds (`1024..65535`), strict override validation, and `--dry-run`.
 - `README.md` — This file.
-- `DECISIONS.md` — Architectural decision records (`ADR-001`).
+- `DECISIONS.md` — Architectural decision records (`ADR-001`, `ADR-002`).

 ## Verified CLI Flags & Environment Contract

@@ -27,6 +27,9 @@ Verified directly against `mcp-browser-server/node_modules/.bin/playwright-mcp -
 | `MCP_BROWSER_ALLOWED_HOSTS` | `--allowed-hosts` | *(omitted)* | Optional comma-separated explicit `host[:port]` list (rejects wildcard `*`, leading `-`, empty items). Omitted by default because upstream matches `Host` including port when overridden, whereas the built-in default safely permits `localhost`, loopback IPs, and `--host`. |
 | `MCP_BROWSER_ALLOWED_ORIGINS` | `--allowed-origins` | *(omitted)* | Optional semicolon-separated explicit `http://` or `https://` origins (rejects `file://`, leading `-`, empty segments, whitespace, shell metacharacters). |
 | `MCP_BROWSER_VIEWPORT` | `--viewport-size` | *(omitted)* | Optional `WxH` pixels (e.g. `1280x800`). |
+| `MCP_BROWSER_NO_SANDBOX` | `--no-sandbox` | `0` | Strictly `0` or `1`; set `1` on headless Linux / AppArmor hosts where Chromium's user-namespace sandbox is blocked. |
+| `MCP_BROWSER_EXECUTABLE_PATH` | `--executable-path` | *(omitted)* | Optional clean absolute path to an executable browser binary (e.g. Playwright `chrome-headless-shell`). Rejects traversal, whitespace, leading `-`, and shell metacharacters (exit `2`); missing/non-executable exits `1`. |
+| `MCP_BROWSER_NODE_DIR` | *(prepended to `PATH`)* | *(auto `nvm` fallback)* | Optional clean absolute directory containing an executable `node` binary. When unset and `node` is absent from `PATH`, the launcher automatically picks the highest executable `~/.nvm/versions/node/*/bin` without sourcing `nvm.sh`. |
 | `MCP_BROWSER_BIN` | *(argv[0])* | `node_modules/.bin/playwright-mcp` | Optional explicit executable override. |

 ## Verified MCP Tool Catalog (`tools/list`, 25 tools)
@@ -86,3 +89,16 @@ Every tool below was captured live from `POST http://127.0.0.1:<port>/mcp` (`too
 2. Install packages (`npm install --no-package-lock`) and Chromium (`npx playwright install chromium`).
 3. Verify `bash ~/.config/opencode/mcp-browser-server/run-browser-mcp.sh --dry-run`.
 4. Enable and start: `systemctl --user daemon-reload && systemctl --user enable --now mcp-browser.service`.
+
+### Headless Linux / AppArmor Systemd Drop-In (Env-Only)
+
+Never override `ExecStart=` to call `playwright-mcp` directly (that bypasses loopback, flag-injection, and path validation in `run-browser-mcp.sh`). Instead, add an env-only drop-in at `~/.config/systemd/user/mcp-browser.service.d/override.conf`:
+
+```ini
+[Service]
+Environment=MCP_BROWSER_NODE_DIR=/path/to/node/bin
+Environment=MCP_BROWSER_NO_SANDBOX=1
+Environment=MCP_BROWSER_EXECUTABLE_PATH=/path/to/chrome-headless-shell
+```
+
+`MCP_BROWSER_NODE_DIR` is optional when `node` is on `PATH` or installed under `~/.nvm/versions/node/*/bin`. After creating or editing the drop-in, run `systemctl --user daemon-reload && systemctl --user restart mcp-browser.service`.
diff --git a/mcp-browser-server/run-browser-mcp.sh b/mcp-browser-server/run-browser-mcp.sh
index 8e634af..a4ce968 100755
--- a/mcp-browser-server/run-browser-mcp.sh
+++ b/mcp-browser-server/run-browser-mcp.sh
@@ -11,6 +11,9 @@
 #   MCP_BROWSER_ALLOWED_HOSTS    Optional comma-separated Host allowlist (--allowed-hosts)
 #   MCP_BROWSER_ALLOWED_ORIGINS  Optional semicolon-separated trusted origins (--allowed-origins)
 #   MCP_BROWSER_VIEWPORT         Optional viewport WxH (e.g. 1280x800 -> --viewport-size)
+#   MCP_BROWSER_NO_SANDBOX       Optional "0" (default) or "1" (--no-sandbox for headless Linux/AppArmor)
+#   MCP_BROWSER_EXECUTABLE_PATH  Optional clean absolute path to executable browser (--executable-path)
+#   MCP_BROWSER_NODE_DIR         Optional clean absolute directory containing executable node binary
 #
 # CLI options:
 #   --dry-run                    Print resolved argv (one line per token) and exit 0
@@ -47,6 +50,68 @@ if [[ ! "${PORT}" =~ ^[1-9][0-9]{3,4}$ ]] || (( PORT < 1024 || PORT > 65535 ));
   exit 2
 fi

+# Strict safe absolute path pattern (rejects spaces, control chars, shell metacharacters, and leading '-').
+SAFE_ABS_PATH_RE='^/[A-Za-z0-9._/@:+-]+$'
+
+# 1. Validate format of all portability env vars first so malformed config always fails fast with exit 2.
+NO_SANDBOX="${MCP_BROWSER_NO_SANDBOX:-0}"
+if [[ ! "${NO_SANDBOX}" =~ ^(0|1)$ ]]; then
+  echo "ERROR: MCP_BROWSER_NO_SANDBOX must be 0 or 1 (got: ${NO_SANDBOX})" >&2
+  exit 2
+fi
+
+EXEC_PATH="${MCP_BROWSER_EXECUTABLE_PATH:-}"
+if [[ -n "${EXEC_PATH}" ]]; then
+  if [[ ! "${EXEC_PATH}" =~ ${SAFE_ABS_PATH_RE} ]] || [[ "${EXEC_PATH}" =~ (^|/)\.\.(/|$) ]]; then
+    echo "ERROR: MCP_BROWSER_EXECUTABLE_PATH must be a clean absolute path without traversal: ${EXEC_PATH}" >&2
+    exit 2
+  fi
+fi
+
+NODE_DIR="${MCP_BROWSER_NODE_DIR:-}"
+if [[ -n "${NODE_DIR}" ]]; then
+  if [[ ! "${NODE_DIR}" =~ ${SAFE_ABS_PATH_RE} ]] || [[ "${NODE_DIR}" =~ (^|/)\.\.(/|$) ]]; then
+    echo "ERROR: MCP_BROWSER_NODE_DIR must be a clean absolute path without traversal: ${NODE_DIR}" >&2
+    exit 2
+  fi
+fi
+
+# 2. Enforce runtime file/dir existence checks (exit 1 on missing dependency).
+if [[ -n "${EXEC_PATH}" ]]; then
+  if [[ ! -f "${EXEC_PATH}" || ! -x "${EXEC_PATH}" ]]; then
+    echo "ERROR: MCP_BROWSER_EXECUTABLE_PATH is missing or not executable: ${EXEC_PATH}" >&2
+    exit 1
+  fi
+fi
+
+if [[ -n "${NODE_DIR}" ]]; then
+  if [[ ! -d "${NODE_DIR}" || ! -x "${NODE_DIR}/node" ]]; then
+    echo "ERROR: MCP_BROWSER_NODE_DIR does not contain an executable node binary: ${NODE_DIR}" >&2
+    exit 1
+  fi
+  export PATH="${NODE_DIR}:${PATH:-/usr/local/bin:/usr/bin:/bin}"
+elif ! command -v node >/dev/null; then
+  # Non-interactive systemd fallback: locate highest executable nvm Node bin without sourcing nvm.sh.
+  if [[ -n "${HOME:-}" && -d "${HOME}/.nvm/versions/node" ]]; then
+    NVM_BIN=""
+    mapfile -t _nvm_candidates < <(
+      shopt -s nullglob
+      bins=("${HOME}/.nvm/versions/node"/*/bin)
+      if (( ${#bins[@]} > 0 )); then
+        printf '%s\n' "${bins[@]}" | sort -V
+      fi
+    )
+    for candidate in "${_nvm_candidates[@]}"; do
+      if [[ -x "${candidate}/node" ]]; then
+        NVM_BIN="${candidate}"
+      fi
+    done
+    if [[ -n "${NVM_BIN}" ]]; then
+      export PATH="${NVM_BIN}:${PATH:-/usr/local/bin:/usr/bin:/bin}"
+    fi
+  fi
+fi
+
 BIN="${MCP_BROWSER_BIN:-${SCRIPT_DIR}/node_modules/.bin/playwright-mcp}"

 # Build argv strictly from CLI flags verified against @playwright/mcp@0.0.88 --help.
@@ -61,6 +126,14 @@ CMD=(
   "--isolated"
 )

+if [[ "${NO_SANDBOX}" == "1" ]]; then
+  CMD+=("--no-sandbox")
+fi
+
+if [[ -n "${EXEC_PATH}" ]]; then
+  CMD+=("--executable-path" "${EXEC_PATH}")
+fi
+
 if [[ -n "${MCP_BROWSER_ALLOWED_HOSTS:-}" ]]; then
   ALLOWED_HOSTS="${MCP_BROWSER_ALLOWED_HOSTS}"
   # Require explicit comma-separated host[:port] entries starting with an alphanumeric
diff --git a/tests/test_browser_mcp.py b/tests/test_browser_mcp.py
index ed8507e..30e7063 100644
--- a/tests/test_browser_mcp.py
+++ b/tests/test_browser_mcp.py
@@ -434,3 +434,190 @@ def test_llm_txt_provisions_browser_server_before_starting_service_and_cursor_do
     cursor_doc = (REPO / "docs/cursor.md").read_text(encoding="utf-8")
     assert "all 8 daemons" in cursor_doc
     assert "all 7 daemons" not in cursor_doc
+
+
+def _make_argv_stub(tmp_path: Path) -> tuple[Path, Path]:
+    """Create an executable playwright-mcp stub that records argv and PATH to JSON."""
+    argv_out = tmp_path / "captured.json"
+    stub = tmp_path / "playwright-mcp-stub"
+    stub.write_text(
+        f"""#!/usr/bin/env python3
+import json, os, sys
+from pathlib import Path
+Path({str(argv_out)!r}).write_text(
+    json.dumps({{"argv": sys.argv[1:], "path": os.environ.get("PATH", "")}}),
+    encoding="utf-8",
+)
+""",
+        encoding="utf-8",
+    )
+    stub.chmod(0o755)
+    return stub, argv_out
+
+
+def test_launcher_accepts_executable_path_and_no_sandbox_flags(tmp_path: Path):
+    """MCP_BROWSER_EXECUTABLE_PATH and MCP_BROWSER_NO_SANDBOX=1 pass through to playwright-mcp argv."""
+    stub, argv_out = _make_argv_stub(tmp_path)
+    stub_chrome = tmp_path / "chrome-headless-shell"
+    stub_chrome.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
+    stub_chrome.chmod(0o755)
+
+    res = subprocess.run(
+        ["bash", str(LAUNCHER)],
+        capture_output=True,
+        text=True,
+        env=_sanitized_env(
+            MCP_BROWSER_BIN=str(stub),
+            MCP_BROWSER_EXECUTABLE_PATH=str(stub_chrome),
+            MCP_BROWSER_NO_SANDBOX="1",
+        ),
+        check=False,
+    )
+    assert res.returncode == 0, res.stderr
+    captured = json.loads(argv_out.read_text(encoding="utf-8"))
+    argv = captured["argv"]
+    assert "--no-sandbox" in argv
+    assert "--executable-path" in argv
+    assert argv[argv.index("--executable-path") + 1] == str(stub_chrome)
+
+
+@pytest.mark.parametrize("no_sandbox", [None, "0"])
+def test_launcher_defaults_omit_no_sandbox_and_executable_path(
+    tmp_path: Path, no_sandbox: str | None
+):
+    """Default launcher argv omits --no-sandbox and --executable-path."""
+    stub, argv_out = _make_argv_stub(tmp_path)
+    overrides: dict[str, str] = {"MCP_BROWSER_BIN": str(stub)}
+    if no_sandbox is not None:
+        overrides["MCP_BROWSER_NO_SANDBOX"] = no_sandbox
+
+    res = subprocess.run(
+        ["bash", str(LAUNCHER)],
+        capture_output=True,
+        text=True,
+        env=_sanitized_env(**overrides),
+        check=False,
+    )
+    assert res.returncode == 0, res.stderr
+    argv = json.loads(argv_out.read_text(encoding="utf-8"))["argv"]
+    assert "--no-sandbox" not in argv
+    assert "--executable-path" not in argv
+
+
+@pytest.mark.parametrize(
+    ("env_key", "bad_val"),
+    [
+        ("MCP_BROWSER_NO_SANDBOX", "2"),
+        ("MCP_BROWSER_NO_SANDBOX", "true"),
+        ("MCP_BROWSER_NO_SANDBOX", "-1"),
+        ("MCP_BROWSER_NO_SANDBOX", "yes"),
+        ("MCP_BROWSER_EXECUTABLE_PATH", "relative/chrome"),
+        ("MCP_BROWSER_EXECUTABLE_PATH", "/tmp/../bin/chrome"),
+        ("MCP_BROWSER_EXECUTABLE_PATH", "-/bin/chrome"),
+        ("MCP_BROWSER_EXECUTABLE_PATH", "/tmp/bad path/chrome"),
+        ("MCP_BROWSER_EXECUTABLE_PATH", "/tmp/a;id"),
+        ("MCP_BROWSER_NODE_DIR", "relative/bin"),
+        ("MCP_BROWSER_NODE_DIR", "/tmp/../bin"),
+        ("MCP_BROWSER_NODE_DIR", "/tmp/bad dir"),
+    ],
+)
+def test_launcher_rejects_invalid_portability_env_vars_with_exit_2(
+    env_key: str, bad_val: str
+):
+    """Malformed portability env vars fail closed with exit 2 before exec."""
+    res = subprocess.run(
+        ["bash", str(LAUNCHER), "--dry-run"],
+        capture_output=True,
+        text=True,
+        env=_sanitized_env(**{env_key: bad_val}),
+        check=False,
+    )
+    assert res.returncode == 2, f"{env_key}={bad_val!r}: rc={res.returncode}, stderr={res.stderr}"
+    assert res.stderr.strip() != ""
+
+
+def test_launcher_rejects_missing_or_non_executable_paths_with_exit_1(tmp_path: Path):
+    """Missing, non-executable, or directory portability paths exit 1 before exec."""
+    stub, _argv_out = _make_argv_stub(tmp_path)
+    non_exec = tmp_path / "chrome-noexec"
+    non_exec.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
+    non_exec.chmod(0o644)
+
+    empty_node_dir = tmp_path / "empty-node-bin"
+    empty_node_dir.mkdir()
+
+    for env_key, bad_path in [
+        ("MCP_BROWSER_EXECUTABLE_PATH", str(tmp_path / "missing-chrome")),
+        ("MCP_BROWSER_EXECUTABLE_PATH", str(non_exec)),
+        ("MCP_BROWSER_EXECUTABLE_PATH", str(tmp_path)),
+        ("MCP_BROWSER_NODE_DIR", str(empty_node_dir)),
+    ]:
+        res = subprocess.run(
+            ["bash", str(LAUNCHER)],
+            capture_output=True,
+            text=True,
+            env=_sanitized_env(MCP_BROWSER_BIN=str(stub), **{env_key: bad_path}),
+            check=False,
+        )
+        assert res.returncode == 1, f"{env_key}={bad_path!r}: rc={res.returncode}, stderr={res.stderr}"
+        assert res.stderr.strip() != ""
+
+
+def test_launcher_resolves_node_via_node_dir_and_nvm_fallback(tmp_path: Path):
+    """Explicit MCP_BROWSER_NODE_DIR and automatic nvm fallback prepend node bin to PATH."""
+    stub, argv_out = _make_argv_stub(tmp_path)
+
+    # Case 1: Explicit MCP_BROWSER_NODE_DIR prepends to PATH.
+    explicit_bin = tmp_path / "custom-node-bin"
+    explicit_bin.mkdir()
+    explicit_node = explicit_bin / "node"
+    explicit_node.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
+    explicit_node.chmod(0o755)
+
+    res1 = subprocess.run(
+        ["bash", str(LAUNCHER)],
+        capture_output=True,
+        text=True,
+        env=_sanitized_env(MCP_BROWSER_BIN=str(stub), MCP_BROWSER_NODE_DIR=str(explicit_bin)),
+        check=False,
+    )
+    assert res1.returncode == 0, res1.stderr
+    path1 = json.loads(argv_out.read_text(encoding="utf-8"))["path"]
+    assert path1.split(":")[0] == str(explicit_bin)
+
+    # Case 2: Without node on PATH, automatic nvm fallback selects highest executable version.
+    fake_home = tmp_path / "home"
+    v20_bin = fake_home / ".nvm" / "versions" / "node" / "v20.1.0" / "bin"
+    v22_bin = fake_home / ".nvm" / "versions" / "node" / "v22.5.0" / "bin"
+    v20_bin.mkdir(parents=True)
+    v22_bin.mkdir(parents=True)
+    for bdir in (v20_bin, v22_bin):
+        nbin = bdir / "node"
+        nbin.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
+        nbin.chmod(0o755)
+
+    # Minimal PATH without node (keep /bin:/usr/bin only; ensure python3/bash/sort/dirname still resolve).
+    node_free_dir = tmp_path / "no-node-path"
+    node_free_dir.mkdir()
+    for tool in ("bash", "dirname", "cd", "sort", "printf", "python3"):
+        found = subprocess.run(["which", tool], capture_output=True, text=True, check=False).stdout.strip()
+        if found and Path(found).is_file():
+            target = node_free_dir / tool
+            if not target.exists():
+                target.symlink_to(found)
+
+    env2 = _sanitized_env(
+        MCP_BROWSER_BIN=str(stub),
+        HOME=str(fake_home),
+        PATH=str(node_free_dir),
+    )
+    res2 = subprocess.run(
+        ["bash", str(LAUNCHER)],
+        capture_output=True,
+        text=True,
+        env=env2,
+        check=False,
+    )
+    assert res2.returncode == 0, res2.stderr
+    path2 = json.loads(argv_out.read_text(encoding="utf-8"))["path"]
+    assert path2.split(":")[0] == str(v22_bin)
diff --git a/tests/test_prompt_sync.py b/tests/test_prompt_sync.py
index b61d9a0..b8b30d9 100644
--- a/tests/test_prompt_sync.py
+++ b/tests/test_prompt_sync.py
@@ -1327,7 +1327,11 @@ def test_prompt_composer_defaults_to_manual_prompt():
         encoding="utf-8"
     )
     assert "system-prompt.manual.md" in html
-    assert "'prompt-mode': 'manual'" in html
+    # Match single or double quotes so Prettier formatting of DEFAULT_STATE does not break the check.
+    assert re.search(
+        r"""['"]prompt-mode['"]\s*:\s*['"]manual['"]""",
+        html,
+    ), "Prompt Composer DEFAULT_STATE must default prompt-mode to manual"
     assert 'id="prompt-mode"' in html
     assert "onPromptModeChange()" in html
     assert "system-prompt.md" in html
diff --git a/tools/prompt-composer/README.md b/tools/prompt-composer/README.md
index 27f4ac4..3ff5545 100644
--- a/tools/prompt-composer/README.md
+++ b/tools/prompt-composer/README.md
@@ -10,7 +10,7 @@ Standalone Graphite Desk web tool for composing a Brain↔Hands message and copy
 - `openui-preview.js` — Zero-CDN OpenUI Lang 1.0 parser and XSS-escaped HTML renderer (`window.OpenUIPreview` / CommonJS `module.exports`).
 - `README.md` — This contract.
 - `DECISIONS.md` — Architectural decisions for the slice.
-- `theme.css` — Graphite Desk token adapter over the local Bootstrap stylesheet, including `.openui-*` preview styles.
+- `theme.css` — Graphite Desk token adapter over the pinned CDN Bootstrap stylesheet, including `.openui-*` preview styles.
 - Bootstrap 5.3.3 CSS/JS and Google Fonts load from pinned CDNs (jsDelivr SRI + Google Fonts v2 `display=swap`). No vendored third-party frontend assets. No build step.

 ## Key Risks & Invariants
```
<!-- END_GIT_DIFF -->
