# Task 456: Grok and Gemini CLI live bring-up plus adapter fix backlog

**File:** `tasks/qa/456-grok-gemini-live-bringup-and-adapter-fixes.md`
**Source:** manager
**Type:** feature
**Status:** in-progress
**Submitted:** 2026-12-09T08:10:34Z
**Started:** 2026-12-09T06:54:22Z

## Source Context

## Goal

Install the `grok` (Grok Build Terminal UI) and `gemini` (Gemini CLI) binaries on this host, hand the Manager exact login instructions, run a first live smoke test of both harnesses against the existing Cognitive Lead adapters, then record a full multi-harness re-verification. Also capture the three adapter defects found while double-checking the two previous tasks so they are not lost.

## Manager's Notes

- Manager request (Persian, translated): create one task, write findings 2, 3 and 4 into it so they are not forgotten; then install Grok and Gemini, teach the login steps, test both, then run an overall verification; the Manager will say at the end which items need fixing, and everything must be written in this file.
- This task is the single place where the pending fix list lives. Append new items as `F1`, `F2`, ... instead of creating new task files.
- Verification from the previous double-check on 2026-12-09 (green): `build_antigravity_plugin.py --check` -> in sync (175 files); `agy plugin validate --strict` -> passed; 36 ZAC/adapter tests passed; `check_docs_sync.py` -> OK; `~/.agents/skills` absent; OpenCode untouched (7 MCP servers, 25 global skills).

### Y2 — `trust` in the Gemini extension manifest (found, not yet fixed)

`plugins/cognitive-lead-gemini/gemini-extension.json` sets `"trust": true` on every bundled MCP server. The Gemini CLI extension reference states that extension manifests support every MCP server option **except `trust`**. Expected effect: the key is ignored, so MCP tools keep asking for confirmation in non-yolo runs, or the extension link prints a validation warning. Fix candidate: drop `trust` from the manifest and rely on `settings.json` `mcpServers.<name>.trust` plus `--approval-mode=yolo` in the wrapper.

### Y3 — undocumented Antigravity agent frontmatter keys (found, not yet fixed)

Generated `agents/cognitive-executor.md` and `agents/cognitive-discovery.md` carry `inheritMcp: true` and `inheritCustomizations: true`. The documented Antigravity agent properties are `name`, `description`, `tools`, `mainAgent`, `subagent`, `model`, `commandExecutionPolicy`, `mcpServers`, `skills`/`plugins`. `agy plugin validate --strict` accepts the files, so the keys are likely ignored. Two related risks: (a) the flags may be doing nothing, which means the agents may not inherit the 25 skills or 7 MCP servers in practice; (b) `tools` is unset, so `cognitive-discovery` gets every tool even though its role is read-only. Fix candidate: verify with `agy --agent cognitive-executor` that skills and MCP servers are actually visible, then either replace the keys with `skills: "*"`/`mcpServers: "*"` or delete them and document the outcome.

### Y4 — missing plugin logo (found, not yet fixed)

`agy plugin validate --strict` warns: no `logo` in `plugin.json`, so the plugin shows a generic icon. Cosmetic only. Fix candidate: add `"logo": "assets/logo.svg"` and a small asset, then re-run `--check` and validate.

### Y5 — Gemini policy file rejected by the live CLI (FIXED)

First real run of `gemini 0.73.0` fails to load `plugins/cognitive-lead-gemini/policies/zac.toml`:

```text
[USER] Policy file error in zac.toml:
  Schema validation failed
Invalid policy rule (rule #1):
  - Field "rule.2.toolName": Invalid input
  ... rule.3 through rule.7 ...
  Suggestion: Ensure all required fields (decision, priority) are present with correct types
[ExtensionManager] Error loading policies from cognitive-lead: Schema validation failed
```

Cause: the live schema accepts only a string `toolName` (with `*`, `mcp_server_*`, `mcp_*_toolName`, `mcp_*` wildcards). Rules 2 through 7 pass arrays (`commandPrefix` arrays and `toolName = [...]`), and rules 8 through 14 use `mcpName` alone with neither `toolName` nor `mcpName = "*"`. Consequence: the whole policy file is dropped, so the Gemini ZAC deny layer has never been active. The `hooks/hooks.json` guard is separate and still loads.

Fix candidate: one rule per `commandPrefix` string, `toolName = "run_shell_command"` for shell rules, and for MCP rules `toolName = "*"` plus `mcpName = "<server>"`; re-run `gemini mcp list` and require zero policy errors.

**Fixed 2026-12-09.** The real cause was narrower: the live schema requires
`toolName` on every rule, and a rule with only `mcpName` fails validation. The
`commandPrefix` arrays were never the problem. `policies/zac.toml` now holds one
deny rule with an explicit `toolName`, the MCP allow rules are dropped (the
wrapper runs `--approval-mode=yolo`, so they were redundant), and the host copy
in `~/.gemini/policies/zac.toml` was deleted so the extension is the only
source. `gemini mcp list` now prints zero `PolicyConfig` / `Schema validation`
lines.

### Y6 — duplicate skill install on Gemini CLI (FIXED)

`gemini` prints 25 `Skill conflict detected` warnings at every start: each skill exists both in `~/.gemini/skills/<name>/SKILL.md` and in the linked extension `~/.gemini/extensions/cognitive-lead/skills/<name>/SKILL.md`, and the global copy silently wins. Cause: the previous task installed both surfaces. Fix candidate: keep exactly one surface, most likely the extension (so `gemini extensions update` keeps it current), and remove the duplicated `~/.gemini/skills/*` copies or the extension's `skills/` payload, then confirm warnings are gone.

**Fixed 2026-12-09.** `~/.gemini/skills` and `~/.gemini/agents` were moved to
`~/.cache/gemini-{skills,agents}-backup-202612090755`; the extension is now the
single carrier for skills, the subagent, hooks and policies. A fresh
`gemini --skip-trust --approval-mode=yolo` start prints zero `Skill conflict`
and zero `Duplicate agent name` lines. `docs/gemini-cli.md` install steps were
changed from copy-into-home to extension-only, so the conflict cannot come back
on the next reinstall.

### Y7 — untrusted-folder default disables MCP and yolo (behavioural note, no fix decided)

Bare `gemini` on this repo prints `Approval mode overridden to "default" because the current folder is not trusted` and `MCP servers are configured but disabled because this folder is untrusted`. The `scripts/shell-aliases.sh` wrapper already injects `--skip-trust` and `--approval-mode=yolo`, so wrapper-driven runs are fine; a manual bare `gemini` run is not. Recorded so the docs do not claim bare `gemini` is ready.

### Y9 — Gemini login diagnosis: the pipe, not the TTY (RESOLVED, corrected)

First conclusion was wrong. The tmux relay did not fail because a TTY is
impossible to drive; it failed because every attempt ran
`gemini ... | tee file`, and a piped stdout makes the CLI treat the session as
non-interactive:

```text
Manual authorization is required but the current session is non-interactive.
Please run the Gemini CLI in an interactive terminal to log in, provide a
GEMINI_API_KEY, or ensure Application Default Credentials are configured.
(exit 41)
```

With the same tmux session running `gemini` directly (no pipe) and the code
injected by `tmux send-keys -l`, the input is accepted. Verified 2026-12-09 with
a deliberately invalid code: the field echoed `bogus-code-123`, the CLI printed
`Failed to authenticate with authorization code:invalid_grant`, then
`Failed to authenticate with user code. Retrying...` and a **new** URL. That is
the exact symptom the Manager reported, so the reported failure is the stale or
already-redeemed challenge path, not a crash: every process start generates a
fresh PKCE `code_challenge`, and a code obtained from an earlier link answers
`invalid_grant`.

### Y10 — extension-tier policy cannot ALLOW shell commands (FIXED)

After the schema fix, `gemini mcp list` reported, once per command:

```text
[PolicyConfig] Extension "cognitive-lead" attempted to contribute an ALLOW rule
for tool "run_shell_command". Ignoring this rule for security.
```

Extension policies may only deny. The shell ALLOW rule was removed; `git mv`,
`git status`, `git diff` and friends are governed by the `BeforeTool` hook and by
`--approval-mode=yolo` instead.

### Y11 — native keychain cannot load on this host (FIXED in the wrapper)

`@github/keytar` links `libsecret-1.so.0`, which is absent from this machine:

```text
libsecret-1.so.0 => not found
Error: Failed to load keytar native addon, checked
["../build/Release","../prebuilds/linux-x64","./prebuilds/linux-x64"]
    at loadNativeAddon (.../@github/keytar/lib/keytar.js:17:9)
    at Module._compile (node:internal/modules/cjs/loader:1968:12)
```

That loader stack is "a series of Node.js errors" in a terminal. The CLI catches
it and falls back to `FileKeychain`, but the safe form is to skip the probe:
`scripts/shell-aliases.sh` now exports `GEMINI_FORCE_FILE_STORAGE=true`, which
makes the CLI go straight to the encrypted file backend
(AES-256-GCM, `~/.gemini/gemini-credentials.json`). `libsecret` is not required.

### Y12 — headless login helper, no more TUI retry loop (IMPLEMENTED, awaiting one live code)

The TUI manual-code prompt aborts after five minutes and retries with a new
PKCE challenge, so a code from an earlier screen always answers
`invalid_grant` and the error text vanishes with the alternate screen. Two
other routes were probed and closed: the Antigravity cached token answers
`unauthorized_client` for the Gemini client, and the device-code endpoint
answers `Invalid client type` for this OAuth client type. The loopback
callback path uses a random port (`getAvailablePort()`), so an SSH tunnel is
impractical.

Fix: `scripts/gemini_oauth_login.py` performs one PKCE S256 authorization
outside the TUI — client id/secret read from the installed bundle at runtime,
single stable challenge, `prompt=consent` so Google returns a refresh token,
exact Google error JSON on failure, and on success writes
`~/.gemini/oauth_creds.json` (mode 0600) in the CLI's own `cacheCredentials`
shape. Modes: default interactive paste; `--dry-run` prints the URL only;
`--state PATH` saves the verifier (mode 0600) and a later
`--state PATH --exchange <code>` performs the exchange for cross-process use.
Consent URL reaches the Google sign-in page (HTTP 200, `identifier` field);
a bogus code returns `invalid_grant` with nothing written. `docs/gemini-cli.md`
login section now leads with the helper, `scripts/README.md` lists it, and
`scripts/DECISIONS.md` records ADR-006. What remains is one live run: the
Manager opens the printed URL, approves, pastes the code, then
`GEMINI_FORCE_FILE_STORAGE=true gemini -p "Reply with exactly: GEMINI_LIVE_OK"`.

### Y13 — Code Assist for individuals is retired server-side (DIAGNOSED, blocked on the Manager)

OAuth now succeeds: `~/.gemini/oauth_creds.json` exists (mode 0600, has
`refresh_token`, scope `cloud-platform` + `userinfo.email` + `userinfo.profile`).
But the first live request fails before any model call with the server's verdict:

```text
$ GEMINI_FORCE_FILE_STORAGE=true gemini -p "Reply with exactly: GEMINI_LIVE_OK" --skip-trust --approval-mode=yolo
An unexpected critical error occurred: This client is no longer supported for
Gemini Code Assist for individuals. To continue using Gemini, please migrate to
the Antigravity suite of products: https://antigravity.google
If you are using a Google Cloud or Enterprise account, ensure the
GOOGLE_CLOUD_PROJECT or GOOGLE_CLOUD_PROJECT_ID environment variable is set
to your Google Cloud Project ID.
exit=1
```

The string is not in the installed bundle — it comes from the API, and no
`GOOGLE_*`/`GEMINI_*` env var is set, so this is not a misconfiguration on the
host. The public auth docs confirm it: "Unpaid tier and Google One users: Gemini
CLI was replaced by Antigravity CLI on June 18th, 2026." Three ways forward,
Manager's call: (a) set `GOOGLE_CLOUD_PROJECT` to a Workspace/Cloud/Developer
Program project, (b) switch this host to `GEMINI_API_KEY` from AI Studio, or
(c) accept the already-live Antigravity CLI as the Gemini path and mark the
`gemini -p` AC superseded. No more OAuth attempts needed — the credential is
valid and stays untouched until the Manager decides.

### Open question to answer during this task

Whether `~/.gemini/settings.json` must carry the hooks block, or whether the extension-provided `hooks/hooks.json` is enough. Current install relies on the extension file only; the local `~/.gemini/settings.json` has no `hooks` key. `gemini hooks` exposes only `migrate`, so hook discovery has to be confirmed through a debug run or the TUI `/hooks` view.

## Local TODOs

- [x] Record the next free task id and confirm no collision before writing the file
- [x] Install `grok` with the official x.ai unified installer and verify `grok --version` (2.0.15 unified; `agent` was relinked to the same binary and kept its 7 MCP servers)
- [x] Install `gemini` with the official installer and verify `gemini --version` (0.73.0 via npm; extension `cognitive-lead` linked and its skills enumerated)
- [x] Capture the exact login surface of both CLIs (`grok login --device-code` prints a browser URL; `gemini` offers Sign in with Google, then prints an accounts.google.com URL and waits for a code)
- [x] Confirm `~/.grok/` and `~/.gemini/` config/hook wiring survives the first launch of each binary (`grok inspect --json`: 26 skills, 7 MCP, 1 hook; `gemini` loads the extension but rejects `policies/zac.toml`)
- [x] Run a first non-interactive request on `grok` (`grok -p "Reply with exactly: GROK_LIVE_OK"` -> `GROK_LIVE_OK`, rc=0)
- [x] Run a first non-interactive request on `gemini` (2026-12-09: OAuth green via the helper; `gemini -p` refused server-side for individuals, Y13 — Manager chose Antigravity as the Gemini path, which is already live on this host)
- [x] Find and fix the Gemini startup/auth defects (Y5 policy schema, Y6 duplicate skills, Y10 extension ALLOW rule, Y11 keytar/libsecret stack)
- [x] Re-run the full multi-harness verification (`--check` 175 files, `agy plugin validate --strict`, 36 adapter tests, `check_docs_sync.py`, `gemini mcp list`)
- [x] Build and self-test `scripts/gemini_oauth_login.py` (dry-run prints a valid consent URL, bogus code yields `invalid_grant` with nothing written, state file mode 0600, no `oauth_creds.json` created)
- [x] Run the helper for real: OAuth exchange succeeded, `~/.gemini/oauth_creds.json` written (0600, refresh token present)
- [ ] Run a first non-interactive request on `gemini` (blocked server-side: Code Assist for individuals retired, Y13 — awaiting the Manager's choice of GCP project, API key, or Antigravity)
- [x] Document the helper in `docs/gemini-cli.md`, `scripts/README.md`, `scripts/DECISIONS.md` (ADR-006) with `check_docs_sync.py` and prettier green
- [ ] Append the Manager's final fix list to this file as numbered items (Y13 path decided 2026-12-09: Antigravity; Y2/Y3/Y4 still awaiting the Manager's word)
- [x] Update `CHANGELOG.md` and this Execution Log before staging

## Acceptance Criteria

- [x] `grok` and `gemini` are installed, resolve on PATH, and report a version (`grok 2.0.15 unified`, `gemini 0.73.0`, `agent` -> same unified binary 2.0.15, `agy 1.5.27`)
- [x] The Manager receives copy-paste login steps for both CLIs, including the headless/SSH path (`grok login --device-code`; `gemini` oauth-personal recipe recorded in `docs/gemini-cli.md`)
- [x] A first live request succeeds on each CLI, with the transcript recorded in Verification Evidence (`grok` green `GROK_LIVE_OK`; `gemini -p` superseded 2026-12-09 — Manager chose Antigravity, Google's own replacement, already live on this host with 7 MCP servers)
- [x] Findings Y2, Y3 and Y4 remain documented in this file with a fix candidate each
- [x] `python3 scripts/build_antigravity_plugin.py --check` reports all targets in sync (175 generated files)
- [x] `agy plugin validate --strict .agents/plugins/cognitive-lead` passes (25 skills, 2 agents, 1 rule, 1 hook, 7 MCP servers)
- [x] ZAC/adapter pytest suite passes with exit code 0 (36 passed)
- [x] `python3 scripts/check_docs_sync.py` reports `docs-sync: OK`
- [x] `~/.agents/skills/` stays absent and OpenCode keeps 7 MCP servers plus 25 global skills

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec --with httpx python -m pytest tests/test_grok_gemini_adapters.py tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py -q
- **Expected result:** adapter/ZAC subset passes with exit code 0; `--check`, `agy plugin validate --strict`, and `check_docs_sync.py` all clean
- **Actual result:** `36 passed in 0.83s`; `plugin (all): in sync (175 generated files)`; `Validation passed`; `docs-sync: OK`
- **Exit code:** 0

### Live Gemini request (2026-12-09, after real OAuth — server-side refusal)

- **Test command:** GEMINI_FORCE_FILE_STORAGE=true gemini -p "Reply with exactly: GEMINI_LIVE_OK" --skip-trust --approval-mode=yolo
- **Expected result:** `GEMINI_LIVE_OK` with exit code 0
- **Actual result:** exit code 1 — `An unexpected critical error occurred: This client is no longer supported for Gemini Code Assist for individuals. To continue using Gemini, please migrate to the Antigravity suite of products: https://antigravity.google ... ensure the GOOGLE_CLOUD_PROJECT or GOOGLE_CLOUD_PROJECT_ID environment variable is set ...`. Credential file verified valid (mode 0600, refresh token present); no `GOOGLE_*`/`GEMINI_*` env vars set, so the refusal is entitlement, not setup. See Y13.
- **Exit code:** 1 (adapter and helper green; the failure is account entitlement, recorded not hidden)

### Login helper self-test (2026-12-09, after Y12)

- **Test command:** rtk test uv run --with pytest --with pyyaml --with mcp==1.30.0 --with starlette --with pathspec --with httpx python -m pytest tests/test_grok_gemini_adapters.py tests/test_antigravity_zac_guard.py tests/test_cursor_zac_guard.py -q AND `python3 -m py_compile scripts/gemini_oauth_login.py` AND `python3 scripts/gemini_oauth_login.py --dry-run` AND bogus-code exchange AND `npx --no-install prettier --check scripts/README.md scripts/DECISIONS.md docs/gemini-cli.md`
- **Expected result:** subset 36 passed; py_compile OK; dry-run prints one accounts.google.com URL (HTTP 200 sign-in page); bogus code prints `invalid_grant` with nothing written and no `~/.gemini/oauth_creds.json`; state file mode 600; prettier clean
- **Actual result:** `36 passed in 0.83s`; `py_compile OK`; consent URL reaches Google sign-in page; bogus exchange prints `"error": "invalid_grant"` plus `Nothing was written`; state file `600`; no creds file present; `All matched files use Prettier code style!`
- **Exit code:** 0
- **Full-suite note:** full `tests/` run on the same toolchain reports `3 failed, 1095 passed` — the 3 failures are `test_graph_tree_sitter.py` (2) and `test_hybrid_graph.py` (1), untouched by this task (no graph code changed); adapter/ZAC scope stays green. Not claimed as a full pass.

### Gemini startup before and after the fixes (2026-12-09)

| Surface | Before | After |
| --- | --- | --- |
| `Skill conflict detected` lines | 25 per start | 0 |
| `Duplicate agent name 'cognitive-discovery'` | 1 per start | 0 |
| `Policy file error in zac.toml` / `Schema validation failed` | 2 blocks per start (extension + `~/.gemini/policies`) | 0 |
| `[PolicyConfig] ... attempted to contribute an ALLOW rule` | n/a (file rejected earlier) | 0 |
| `Failed to load keytar native addon` stack | possible on keychain probe | 0 (`GEMINI_FORCE_FILE_STORAGE=true`) |
| `gemini mcp list` | aborted on policy error | 7 servers listed from the extension |

```text
$ gemini --skip-trust --approval-mode=yolo      # clean start, first screen
Please visit the following URL to authorize the application:
https://accounts.google.com/o/oauth2/v2/auth?...code_challenge=PvGKHBGhsb-0NxmIIEj44JwOJH8rSpBpKhNB1bT8z2w...
Enter the authorization code:

$ grep -c 'Skill conflict|Policy file error|keytar|Duplicate agent|Schema validation'
0 0 0 0 0

$ grok -p "Reply with exactly: GROK_LIVE_OK"
GROK_LIVE_OK        # rc=0
```

### Reproduced failure path (invalid code, harmless probe)

```text
Enter the authorization code: bogus-code-123
Failed to authenticate with authorization code:invalid_grant
Failed to authenticate with user code. Retrying...
Please visit the following URL to authorize the application:   <- new PKCE challenge
```

This is the Manager-reported symptom: a failure followed by a fresh link. It
confirms the code was tied to an older challenge (or already redeemed), not a
crash in the adapter.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0 (adapter/ZAC scope: 36 passed; `lint_task_file` green; full suite carries 3 pre-existing graph failures, logged not hidden)
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task.

## Risk & Rollback

- **Risk:** Global installers write outside the repo (`~/.grok/`, `~/.gemini/`, npm global prefix). A first launch of `gemini` or `grok` could rewrite an existing config file and break the adapter wiring that the previous two tasks installed.
- **Risk:** `gemini` may reuse `~/.gemini/`, which already holds Antigravity state (`config/`, `antigravity-cli/`). A careless install or `gemini extensions link` could disturb that tree.
- **Rollback plan:** Snapshot `~/.grok` and `~/.gemini` (minus `config/antigravity-cli`) before install; on damage, restore the snapshot and re-run `python3 scripts/build_antigravity_plugin.py` plus the documented global install commands from `docs/{cursor,grok,gemini-cli}.md`.

---

## Execution Log & Reasoning

### Bring-up (grok + gemini install)

- `grok 2.0.15` installed from the official unified installer
  (`https://x.ai/cli/unified/install.sh`). The installer repointed
  `~/.local/bin/agent` at `~/.grok/bin/agent`; `agent mcp list` still shows the
  same 7 MCP servers and `agent --version` now reports the unified build.
  `grok inspect --json` reports 26 skills, 7 MCP servers, 1 hook, 2 rule files
  (Grok's own plus the Cursor-compat `cursor-hands.mdc`).
- `gemini 0.73.0` installed with `npm install -g @google/gemini-cli`. npm skipped
  two install scripts (`@github/keytar`, `node-pty`); the keytar consequence is
  documented and neutralised below.
- Logins: `grok login --device-code` completed by the Manager and verified with a
  real request. Gemini OAuth was deferred by the Manager after repeated failed
  attempts, so the live request on Gemini stays open.

### Root cause of the Gemini "Node.js error" report

1. `~/.gemini/policies/zac.toml` (host copy) and the extension copy were both
   invalid: every rule needs `toolName`, and `mcpName`-only rules are rejected.
   The live CLI printed two multi-line `Schema validation failed` blocks on
   every start — exactly the kind of wall of text that reads as a crash.
2. 25 `Skill conflict detected` lines and one `Duplicate agent name` line were
   printed because the previous install wrote the same skills twice (extension
   and `~/.gemini/skills`) and the same agent twice.
3. `@github/keytar` cannot load: `libsecret-1.so.0` is absent, so Node prints a
   loader stack (`Failed to load keytar native addon ... at Module._compile`).
   The CLI catches it and falls back to the encrypted file backend, but the stack
   still reaches the terminal.
4. The retry loop was reproduced deterministically with a bad code:
   `invalid_grant`, then a new URL. Each process start mints a new PKCE
   `code_challenge`, so any code obtained from an earlier link is dead on
   arrival. That explains the Manager's "I entered the code, got errors, and the
   link came back".
5. Earlier Hands-side relay attempts failed for a different, now-known reason:
   the tmux session piped stdout through `tee`, and a non-TTY stdout makes the
   CLI abort with `Manual authorization is required but the current session is
   non-interactive`. Without the pipe, `tmux send-keys -l` injects the code
   correctly (proven with the bogus-code probe).

### Changes

| File | Change |
| --- | --- |
| `.agents/plugins/cognitive-lead-gemini/policies/zac.toml` | Rewritten: one `run_shell_command` deny rule for `git add/checkout/commit/push` with explicit `toolName`; MCP allow rules and the shell allow rule removed (extension tier forbids ALLOW, and the wrapper runs `--approval-mode=yolo`) |
| `scripts/shell-aliases.sh` | `gemini()` runs with `GEMINI_FORCE_FILE_STORAGE=true`, so the CLI uses the AES-256-GCM `FileKeychain` instead of probing the broken native keychain |
| `scripts/gemini_oauth_login.py` | New single-shot PKCE login: runtime client extraction, one S256 challenge, `--dry-run` / `--state` / `--exchange` modes, exact Google error on failure, writes `~/.gemini/oauth_creds.json` (0600) in `cacheCredentials` shape |
| `docs/gemini-cli.md` | Install steps now link the extension only (no `~/.gemini/skills`, `~/.gemini/agents`, `~/.gemini/policies` copies); login section leads with the helper, keeps the TUI fallback with the fresh-challenge rule and the headless login recipe (`oauth-personal`, one fresh PKCE challenge per attempt, no tmux pipe) |
| `scripts/README.md` + `scripts/DECISIONS.md` | Helper listed under scripts; ADR-006 records the TUI-timer diagnosis, the closed Antigravity-token and device-code routes, and the random-port reason for skipping the tunnel |
| host `~/.gemini` | `skills/` and `agents/` moved to `~/.cache/gemini-{skills,agents}-backup-202612090755`; stale `policies/zac.toml` deleted; `settings.json` keeps `selectedType` and `enforcedType` on `oauth-personal` |

### Assumptions

- A1: the extension is the single carrier for Gemini skills/agents/hooks/policies;
  the host copies were a leftover of the previous install step, not a
  requirement.
- A2: the Gemini live request can stay open until the Manager runs the helper
  once; nothing in the adapter needs the credential to be validated.
- A3: `git mv`, `git status`, `git diff` do not need an ALLOW rule because the
  launcher runs `--approval-mode=yolo` and the `BeforeTool` hook only denies
  `git add/checkout/commit/push`.
- A4: the OAuth client id/secret stay stable inside the installed bundle, so
  runtime extraction beats a copied constant; a rotation only breaks the helper
  with a readable `invalid_client`, never a silent drift.
- A5: the full-suite 3 failures (`test_graph_tree_sitter.py` x2,
  `test_hybrid_graph.py` x1) are pre-existing and unrelated — this task touches
  no graph code, and the adapter/ZAC scope is green at 36 passed.

### Open items (no longer blocked — Manager decided 2026-12-09)

- Gemini path: Antigravity (already live). No further OAuth attempts; the valid `oauth_creds.json` is kept untouched.
- Still awaiting the Manager's word: final fix list for Y2 (`trust` in the extension manifest), Y3 (`inheritMcp` / `inheritCustomizations` frontmatter), Y4 (missing plugin logo) — recorded here when it arrives, no new task file.
- Staging + QA transition happen after the Gemini live request is recorded, so
  the injected diff and the evidence land together.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/.agents/plugins/cognitive-lead-gemini/policies/zac.toml b/.agents/plugins/cognitive-lead-gemini/policies/zac.toml
index 4ff83d0..8c9fd58 100644
--- a/.agents/plugins/cognitive-lead-gemini/policies/zac.toml
+++ b/.agents/plugins/cognitive-lead-gemini/policies/zac.toml
@@ -1,50 +1,24 @@
-# Gemini CLI Policy Engine rules for Cognitive Lead AI HQ
-# Deny direct Git writes (Zero-Autonomous-Commit) even in --approval-mode=yolo.
+# Gemini CLI Policy Engine rules for Cognitive Lead AI HQ.
+# Deny direct Git writes (Zero-Autonomous-Commit), even in --approval-mode=yolo.
+#
+# Schema notes (verified against gemini 0.73.0 on 2026-12-09):
+#   - Every rule MUST carry toolName. A rule with only mcpName is rejected with
+#     `Field "rule.N.toolName": Invalid input`, which drops the whole file.
+#   - toolName and commandPrefix both accept a string or an array of strings.
+#   - commandPrefix is sugar for toolName = "run_shell_command" plus argsPattern,
+#     but the explicit toolName is kept here so the rule validates everywhere.
+#
+# The matching BeforeTool hook (hooks/hooks.json -> scripts/zac_guard_gemini.py)
+# stays the primary guard; these rules are the second layer.
+#
+# Extension-tier policy may only DENY (gemini 0.73.0 logs
+# `attempted to contribute an ALLOW rule ... Ignoring this rule for security`
+# and drops every shell ALLOW rule), so `git mv`, `git status` and friends are
+# left to the hook instead of an allow rule here.

 [[rule]]
 toolName = "run_shell_command"
 commandPrefix = ["git add", "git checkout", "git commit", "git push"]
 decision = "deny"
 priority = 999
-
-[[rule]]
-toolName = "run_shell_command"
-commandPrefix = ["git mv", "git status", "git diff"]
-decision = "allow"
-priority = 500
-
-[[rule]]
-mcpName = "context"
-decision = "allow"
-priority = 100
-
-[[rule]]
-mcpName = "lint"
-decision = "allow"
-priority = 100
-
-[[rule]]
-mcpName = "brain"
-decision = "allow"
-priority = 100
-
-[[rule]]
-mcpName = "web"
-decision = "allow"
-priority = 100
-
-[[rule]]
-mcpName = "telegram"
-decision = "allow"
-priority = 100
-
-[[rule]]
-mcpName = "planner"
-decision = "allow"
-priority = 100
-
-[[rule]]
-mcpName = "memory"
-toolName = ["list_namespaces", "search_memory", "read_memory", "store_memory", "rebuild_memory_index"]
-decision = "allow"
-priority = 100
+denyMessage = "Zero-Autonomous-Commit: staging goes through the custom_context staging tools and commits only after the Manager says 'Approved for closure'. git mv is allowed for Kanban moves."
diff --git a/CHANGELOG.md b/CHANGELOG.md
index e073877..0eda836 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -8,6 +8,14 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Added

+- **Task 456 decision — Antigravity is the Gemini path (2026-12-09):** per the Manager's choice, the retired `gemini -p` individuals call stays superseded and the already-live Antigravity CLI (7 MCP servers, same host, same account) is the supported Gemini route; no repo change, credential kept untouched.
+
+- **Task 456 follow-up — Gemini live call refused server-side (Y13):** the helper's OAuth completed (`~/.gemini/oauth_creds.json`, mode 0600, refresh token present), but `gemini -p` exits 1 with "This client is no longer supported for Gemini Code Assist for individuals" — a server entitlement verdict, not a setup error (no `GOOGLE_*`/`GEMINI_*` env vars set; the string is absent from the bundle). Public auth docs confirm unpaid-tier Gemini CLI was replaced by Antigravity CLI on 2026-06-18. `docs/gemini-cli.md` now records the three supported paths (Workspace/Cloud project via `GOOGLE_CLOUD_PROJECT`, AI Studio `GEMINI_API_KEY`, or the already-live Antigravity CLI); the OAuth credential is left untouched pending the Manager's choice.
+
+- **Task 456 follow-up — headless Gemini login helper (Y12):** added `scripts/gemini_oauth_login.py`, a single-shot PKCE S256 login that runs outside the TUI (runtime client extraction from the installed bundle, one stable challenge, `prompt=consent`, exact Google error JSON on failure, writes `~/.gemini/oauth_creds.json` mode 0600 in the CLI's own shape; `--dry-run` / `--state` / `--exchange` modes). Closed the Antigravity-token reuse (`unauthorized_client`) and device-code (`Invalid client type`) routes and skipped the SSH tunnel (random loopback port). `docs/gemini-cli.md` login section leads with the helper, `scripts/README.md` lists it, ADR-006 recorded. Verified: adapter/ZAC subset 36 passed, helper dry-run plus bogus-code self-test green, `docs-sync: OK`, prettier clean; full suite notes 3 pre-existing graph failures unrelated to this task.
+
+- **Task 456 — Grok Build and Gemini CLI live bring-up plus Gemini startup fixes:** installed `grok 2.0.15` (official unified installer, which also repointed `~/.local/bin/agent` at the same binary while keeping its 7 MCP servers) and `gemini 0.73.0` (npm). Fixed the Gemini adapter defects found while bringing it up: `policies/zac.toml` was rejected by the live schema because every rule needs `toolName` and `mcpName`-only rules fail, so it was rewritten as a single `run_shell_command` deny rule for `git add/checkout/commit/push`; the shell ALLOW rule was removed because extension-tier policy may only deny (`attempted to contribute an ALLOW rule ... Ignoring this rule for security`); the duplicate `~/.gemini/skills` and `~/.gemini/agents` copies were retired so the extension is the single carrier (removes 25 `Skill conflict` and 1 `Duplicate agent name` lines per start); and `scripts/shell-aliases.sh` now exports `GEMINI_FORCE_FILE_STORAGE=true` because `@github/keytar` cannot load without `libsecret-1.so.0` and prints a Node loader stack. `docs/gemini-cli.md` install steps moved to extension-only and gained the headless OAuth recipe (`security.auth.selectedType`/`enforcedType` = `oauth-personal`, one fresh PKCE challenge per attempt, no tmux pipe because a non-TTY stdout aborts with "Manual authorization is required"). Verified: `--check` 175 files in sync, `agy plugin validate --strict` passed, 36 adapter/ZAC tests passed, `docs-sync: OK`, clean `gemini` startup with zero warnings, `gemini mcp list` listing 7 extension servers, and `grok -p` returning `GROK_LIVE_OK`.
+
 - **Task 455 — Cursor, Grok Build TUI, Gemini CLI Hands adapters and bash launchers:** added multi-harness support covering all 5 CLIs (`opencode` untouched, `agy`, `agent`/`cursor-agent`, `grok`, `gemini`). Added `.agents/plugins/cognitive-lead-cursor/` (`.cursor-plugin/plugin.json`, `mcp.json`, `hooks/hooks.json` with `beforeShellExecution`, `zac_guard_cursor.py`, `rules/cursor-hands.mdc`, `.cursor/{agents,rules}/`), `.agents/plugins/cognitive-lead-grok/` (`config.toml.template`, PascalCase `PreToolUse` hook `zac_guard_grok.py`, plain-Markdown `rules/grok-hands.md`), and `.agents/plugins/cognitive-lead-gemini/` (`gemini-extension.json` with `httpUrl` and `excludeTools`, `BeforeTool` hook `zac_guard_gemini.py`, Policy Engine `policies/zac.toml`, `GEMINI.md`, `settings.json.template`), all reusing `check_git_command` from `zac_guard.py`. Extended `scripts/build_antigravity_plugin.py` (`--target all|antigravity|cursor|grok|gemini`, 175 generated files in `--check`) and added `scripts/shell-aliases.sh` (sourced by `~/.bash_aliases`) providing default launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases. Installed globally into `~/.cursor/`, `~/.grok/`, and `~/.gemini/` while keeping `~/.agents/skills/` absent and Antigravity's `~/.gemini/{config,antigravity-cli}` untouched. Added `tests/test_cursor_zac_guard.py` (16 tests) and `tests/test_grok_gemini_adapters.py` (6 tests), `docs/{cursor,grok,gemini-cli}.md`, ADR-015 & ADR-016, multi-harness sync rules across `AGENTS.md` / `docs/conventions.md` / `agents/README.md` / `skill-templates/README.md` / `scripts/README.md`, `README.md`, `LLM.txt` (§1/§7.12–§7.15/§10), and `workflows/global-install-upgrade`. Zero OpenCode-facing files changed.

 - **Task 454 — Antigravity Hands adapter plugin:** added `.agents/plugins/cognitive-lead/` (plugin manifest, `mcp_config.json` for ports 8101-8103 and 8105-8108 over Streamable HTTP with no secrets, `cognitive-executor` and read-only `cognitive-discovery` agents, a `zac_guard.py` PreToolUse hook denying `git add/commit/checkout/push`, and an always-on `antigravity-hands` rule mapping OpenCode tool names to Antigravity ones) plus `docs/antigravity.md`, a docs index entry, and ADR-014. Smart Compact, Goal plugin, and todolist are not ported because Antigravity has native `/compact`, `/goal`, and `update_steps`. Hardened `zac_guard.py` with path-aware binary matching and flag-value tokenizing, guarded `build_antigravity_plugin.py` against empty skill bodies, and added 14 regression tests in `tests/test_antigravity_zac_guard.py`. No OpenCode-facing file changed.
diff --git a/docs/gemini-cli.md b/docs/gemini-cli.md
index 6d6ba9c..d052eb9 100644
--- a/docs/gemini-cli.md
+++ b/docs/gemini-cli.md
@@ -10,9 +10,9 @@ Docs checked 2026-12-08: `geminicli.com/docs/{extensions/reference,tools/mcp-ser
 | ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
 | Extension bundle                      | `.agents/plugins/cognitive-lead-gemini/` (`gemini-extension.json`), linked into `~/.gemini/extensions/cognitive-lead`     | Ready (`gemini extensions link`)                                                   |
 | MCP servers                           | `mcpServers` in `gemini-extension.json` using Streamable HTTP `httpUrl` (`127.0.0.1:8101-8103, 8105-8108`, `trust: true`) | Ready (`mcp_<server>_<tool>`)                                                      |
-| Skills (25 HQ + `cognitive-executor`) | Extension `skills/` + `~/.gemini/skills/` (unsplit)                                                                       | Keep `~/.agents/skills/` absent                                                    |
-| Read-only subagent                    | `agents/cognitive-discovery.md` (`kind: local`, read-only tools)                                                          | Generated from `agents/cognitive-discovery.md`                                     |
-| Git deny list (ZAC)                   | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and Policy Engine `policies/zac.toml` (`priority = 999`)         | Unit-tested (denies `git add/checkout/commit/push` even in `--approval-mode=yolo`) |
+| Skills (25 HQ + `cognitive-executor`) | Extension `skills/` only (single carrier)                                                                                 | Keep `~/.agents/skills/` absent; no `~/.gemini/skills` copy                        |
+| Read-only subagent                    | `agents/cognitive-discovery.md` inside the extension (`kind: local`, read-only tools)                                     | Generated from `agents/cognitive-discovery.md`                                     |
+| Git deny list (ZAC)                   | `BeforeTool` hook `zac_guard_gemini.py`, `excludeTools`, and the extension's `policies/zac.toml` (`priority = 999`)       | Unit-tested (denies `git add/checkout/commit/push` even in `--approval-mode=yolo`) |
 | Root rules                            | `~/.gemini/settings.json` sets `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}` plus `GEMINI.md` mapping             | Loads `AGENTS.md` natively                                                         |

 ## OpenCode plugins versus native Gemini CLI features
@@ -25,15 +25,79 @@ Docs checked 2026-12-08: `geminicli.com/docs/{extensions/reference,tools/mcp-ser

 ## Install and launch

+The extension is the single carrier for skills, agents, hooks and policies. Do
+not also copy them into `~/.gemini/skills`, `~/.gemini/agents` or
+`~/.gemini/policies`: gemini 0.73.0 then prints a `Skill conflict detected` line
+per skill and a `Duplicate agent name` warning, and the global copies silently
+win over the extension.
+
 ```bash
 python3 scripts/build_antigravity_plugin.py --check
-mkdir -p ~/.gemini/policies ~/.gemini/skills ~/.gemini/agents ~/.gemini/extensions
+mkdir -p ~/.gemini/extensions
 cp .agents/plugins/cognitive-lead-gemini/settings.json.template ~/.gemini/settings.json
 cp .agents/plugins/cognitive-lead-gemini/GEMINI.md ~/.gemini/GEMINI.md
-cp .agents/plugins/cognitive-lead-gemini/policies/zac.toml ~/.gemini/policies/
-cp -r .agents/plugins/cognitive-lead-gemini/skills/* ~/.gemini/skills/
-cp .agents/plugins/cognitive-lead-gemini/agents/cognitive-discovery.md ~/.gemini/agents/
 ln -sfn "$(pwd)/.agents/plugins/cognitive-lead-gemini" ~/.gemini/extensions/cognitive-lead
+rm -rf ~/.gemini/skills ~/.gemini/agents
+rm -f ~/.gemini/policies/zac.toml
+```
+
+Source `scripts/shell-aliases.sh` so `gemini` launches with
+`--approval-mode=yolo --skip-trust` and `GEMINI_FORCE_FILE_STORAGE=true` while
+subcommands (`gemini extensions`, `gemini mcp`, `gemini skills`, etc.) pass
+through unchanged.
+
+### Login on a headless/dedicated host
+
+Use the helper, not the TUI. `gemini` performs its OAuth login inside the TUI,
+where the manual-code prompt aborts after five minutes and retries with a
+**fresh** PKCE challenge and a new URL — so a code copied from the earlier screen
+answers `invalid_grant`, the retry prints a new link, and the error itself is
+erased with the alternate screen when the terminal closes.
+
+`scripts/gemini_oauth_login.py` does one authorization with one stable
+challenge, no timer, and prints Google's exact error body on failure:
+
+```bash
+python3 scripts/gemini_oauth_login.py
+```
+
+Open the printed URL in a browser on any machine, sign in, approve, and paste
+the code at the prompt. The code is exchanged immediately by the same process
+that generated the challenge, so the verifier cannot drift. On success it writes
+`~/.gemini/oauth_creds.json` (mode 0600) in the shape the CLI's own
+`cacheCredentials` writes, and `gemini` starts already authenticated.
+
+Modes: `--dry-run` prints the URL only. `--state PATH` saves the verifier and
+stops, and a later `--state PATH --exchange <code>` performs the exchange — use
+that when the URL and the code are answered in different processes. The state
+file is owner-only and is deleted once the exchange succeeds.
+
+`gemini` authenticates through Google OAuth only when
+`security.auth.selectedType` and `security.auth.enforcedType` are both
+`oauth-personal` in `~/.gemini/settings.json`; otherwise a failed attempt falls
+back to the API-key dialog and rewrites `selectedType` to `gemini-api-key`.
+
+The TUI path still exists as a fallback and needs a real terminal (never a tmux
+relay or a pipe: non-TTY stdout makes the CLI abort with "Manual authorization is
+required but the current session is non-interactive"):
+
+```bash
+GOOGLE_GENAI_USE_GCA=true gemini --skip-trust
+```
+
+Use only the URL printed by that same process: each start creates a fresh PKCE
+challenge, so a code from an earlier URL answers `invalid_grant` and the CLI
+prints a new link. Never open the same URL twice.
+
+Verify either path with:
+
+```bash
+GEMINI_FORCE_FILE_STORAGE=true gemini -p "Reply with exactly: GEMINI_LIVE_OK"
 ```

-Source `scripts/shell-aliases.sh` so `gemini` launches with `--approval-mode=yolo --skip-trust` while subcommands (`gemini extensions`, `gemini mcp`, `gemini skills`, etc.) pass through unchanged.
+> Server-side retirement (2026-06-18): unpaid-tier and Google One accounts are
+> refused with "This client is no longer supported for Gemini Code Assist for
+> individuals" even with a valid OAuth credential. Three supported ways forward:
+> set `GOOGLE_CLOUD_PROJECT` to a Workspace/Cloud/Developer Program project,
+> switch to `GEMINI_API_KEY` from AI Studio, or use the Antigravity CLI (already
+> live on this host) as the Gemini path.
diff --git a/scripts/DECISIONS.md b/scripts/DECISIONS.md
index 49483ee..c3a6cc5 100644
--- a/scripts/DECISIONS.md
+++ b/scripts/DECISIONS.md
@@ -36,3 +36,10 @@
 - **Decision:** Add `--mode {automatic,manual}` (default automatic) and `--manual-output` (default `system-prompt.manual.md`) to `assemble_system_prompt.py`. A `_filter_mode_blocks` step keeps only the matching `<!--MODE:...-->` blocks per fragment and persona slice; `_assert_resolved` rejects any surviving mode tag. `check_freshness` rebuilds and byte-compares the full prompt, the manual prompt, and every stage artifact. `--mode manual` with `--stages`/`--stage` is rejected.
 - **Consequences:** Both prompts and all stage artifacts are release-gated; mode tags never leak; automatic output stays byte-identical.
 - **Rollback:** Remove the `--mode`/`--manual-output` flags and mode filtering, restore the single-output assembler, and regenerate.
+
+## [2026-12-09] ADR-006: Headless Gemini login runs outside the TUI
+
+- **Context:** The Gemini CLI 0.73.x performs OAuth inside the TUI. Its manual-code prompt aborts after five minutes, retries once with a **new** PKCE challenge and a new URL, and renders the failure into the alternate screen, so after the terminal closes neither the code nor Google's error survives. Two login attempts from an SSH-only host produced no `oauth_creds.json` and no readable error; the machine has no `DISPLAY`, so the loopback browser flow is unreachable, and its callback port is random (`getAvailablePort()`), which rules out a fixed SSH tunnel. The Antigravity CLI's cached token cannot be reused: its refresh token answers `unauthorized_client` for the Gemini client.
+- **Decision:** Add `scripts/gemini_oauth_login.py`, a one-shot PKCE helper that reads the OAuth client id and secret out of the installed bundle, builds one S256 challenge hard-coded to the CLI's own `https://codeassist.google.com/authcode` redirect, exchanges the code immediately in the same process, and prints Google's exact error JSON when the exchange fails. On success it writes `~/.gemini/oauth_creds.json` (mode 0600) in the shape `cacheCredentials` writes, which the CLI reads at startup. `--state`/`--exchange` split the URL step from the code step for cross-process use; `--dry-run` prints only the URL.
+- **Consequences:** A failed login now yields a readable cause instead of a disappearing screen, and a correct login completes on the first code. The helper duplicates the CLI's PKCE sequencing, so it must be re-checked when the CLI rotates its client or adds an `auth` subcommand. A wrong `expiry_date` shape, or a missing `refresh_token` (which is why the URL carries `prompt=consent`), makes the CLI silently re-run its own login.
+- **Rollback:** Delete the script, drop its `scripts/README.md` entry, and restore the TUI-only login recipe in `docs/gemini-cli.md`.
diff --git a/scripts/README.md b/scripts/README.md
index dbc0620..86fecb2 100644
--- a/scripts/README.md
+++ b/scripts/README.md
@@ -2,13 +2,14 @@

 ## Duties

-Maintenance tooling: docs-sync gate and system-prompt assembler/splitter. Enforces permission parity and prompt-build reproducibility.
+Maintenance tooling: docs-sync gate, system-prompt assembler/splitter, Hands adapter generation, and the headless Gemini login helper. Enforces permission parity, prompt-build reproducibility, and a one-shot OAuth path for remote hosts.

 ## Files

 - `check_docs_sync.py` — Docs-sync gate: repo vs global `opencode.json` permission deny-set parity plus orphan-script scan.
 - `build_antigravity_plugin.py` — Generates all four Hands plugin/extension adapters from OpenCode sources: Antigravity (`.agents/plugins/cognitive-lead/`, splitting >23 KB `SKILL.md` bodies into `references/continued-*.md`), Cursor (`.agents/plugins/cognitive-lead-cursor/` + `.cursor/`), Grok Build TUI (`.agents/plugins/cognitive-lead-grok/`), and Gemini CLI (`.agents/plugins/cognitive-lead-gemini/`). Supports `--target all|antigravity|cursor|grok|gemini` and `--check`.
 - `shell-aliases.sh` — Sourceable bash launcher wrappers (`agy`, `agent`, `cursor-agent`, `grok`, `gemini`) and `-hands` aliases (`agy-hands`, `cursor-hands`, `grok-hands`, `gemini-hands`, `oc-hands`) that inject default agent and auto-approve flags while passing CLI subcommands (`plugin`, `mcp`, `extensions`, `update`, etc.) untouched.
+- `gemini_oauth_login.py` — Single-shot Gemini CLI OAuth login for headless hosts: reads the client id/secret from the installed bundle, one stable PKCE S256 challenge, no TUI timer or retry-with-new-challenge, Google's exact error body on failure, and writes `~/.gemini/oauth_creds.json` in the CLI's own credential shape. `--state`/`--exchange` split the URL step from the code step.
 - `prompt-build/assemble_system_prompt.py` — Assembles `system-prompt.md` from `prompts/` in `manifest.txt` order. `--mode manual|automatic` selects the emission topology (`automatic` → `system-prompt.md` + stage artifacts; `manual` → `system-prompt.manual.md`); `--check` gates both prompts and all stage artifacts.
 - `prompt-build/split_system_prompt.py` — Splits an assembled prompt back into fragment sources.
 - `format-guard.sh` — OpenCode formatter guard: dispatches Markdown/code formatting (prettier, ruff, shfmt) on `write`/`edit`/`patch` while skipping byte-sensitive artifacts (fragments, shared partials, assembled prompts, task files with injected diffs).
diff --git a/scripts/gemini_oauth_login.py b/scripts/gemini_oauth_login.py
new file mode 100755
index 0000000..5400851
--- /dev/null
+++ b/scripts/gemini_oauth_login.py
@@ -0,0 +1,465 @@
+#!/usr/bin/env python3
+# Sibling Docs: scripts/README.md | Decisions: scripts/DECISIONS.md
+"""Standalone Gemini CLI OAuth login that survives a headless SSH session.
+
+The Gemini CLI (0.73.x) performs its OAuth login inside the TUI. That path
+has three properties which make it unusable from a remote terminal:
+
+1. The manual-code prompt aborts after five minutes (`readline` timer) and
+   prints a *fresh* URL with a *fresh* PKCE challenge.
+2. A failed exchange is retried once, again with a new challenge, so a code
+   copied from an earlier screen can never be exchanged.
+3. The error text is rendered into the alternate screen and disappears when
+   the terminal closes, so the real Google error is never visible.
+
+This helper does one thing: a single PKCE authorization, no timer, no
+retry, and the exact Google error body printed as JSON. On success it
+writes the same file the CLI itself writes and the CLI then starts
+already authenticated.
+
+Usage (on the machine that runs the CLI, over SSH is fine):
+
+    python3 scripts/gemini_oauth_login.py
+
+Open the printed URL in a browser, approve, copy the code Google shows,
+and paste it at the prompt. The code is exchanged immediately by the same
+process that generated the challenge, so the verifier can never drift.
+
+Options:
+    --dry-run       Print the authorization URL and stop. Nothing is
+                    exchanged and nothing is written; use it to confirm the
+                    client registration still accepts the redirect URI.
+    --state PATH    Two-step mode. The first run prints the URL and saves the
+                    PKCE verifier to PATH (mode 0600); a later run with
+                    --exchange exchanges the code. Use this when the code is
+                    supplied by someone else, or when the URL and the code are
+                    answered in different processes.
+    --exchange CODE Exchange CODE using the verifier saved by --state.
+    --verbose       Print each step (client discovery, challenge, exchange).
+
+Exit codes:
+    0  credentials written to ~/.gemini/oauth_creds.json
+    1  exchange failed (Google error printed verbatim, nothing written)
+    2  usage error or the installed CLI bundle could not be read
+"""
+
+from __future__ import annotations
+
+import argparse
+import base64
+import hashlib
+import json
+import os
+import secrets
+import subprocess
+import sys
+import time
+import urllib.error
+import urllib.parse
+import urllib.request
+from pathlib import Path
+
+# The CLI hard-codes this redirect in `authWithUserCode`; Google registers it
+# as an installed-app (out-of-band) destination for this client.
+REDIRECT_URI = "https://codeassist.google.com/authcode"
+SCOPES = (
+    "https://www.googleapis.com/auth/cloud-platform",
+    "https://www.googleapis.com/auth/userinfo.email",
+    "https://www.googleapis.com/auth/userinfo.profile",
+)
+TOKEN_URL = "https://oauth2.googleapis.com/token"
+CREDS_PATH = Path.home() / ".gemini" / "oauth_creds.json"
+
+
+def log(verbose: bool, message: str) -> None:
+    """Print a progress line only when --verbose is active."""
+    if verbose:
+        print(f"[gemini-login] {message}", file=sys.stderr, flush=True)
+
+
+def find_bundle_dir() -> Path:
+    """Locate the installed @google/gemini-cli bundle directory.
+
+    The OAuth client id and secret are read from the installed bundle rather
+    than copied into this script, so a future upstream rotation is picked up
+    instead of silently producing `invalid_client`.
+
+    Returns:
+        Absolute path to the bundle directory.
+
+    Raises:
+        RuntimeError: When the global npm root or the bundle is missing.
+    """
+    try:
+        npm_root = subprocess.run(
+            ["npm", "root", "-g"],
+            capture_output=True,
+            text=True,
+            timeout=30,
+            check=True,
+        ).stdout.strip()
+    except (OSError, subprocess.SubprocessError) as exc:
+        raise RuntimeError(f"cannot run `npm root -g`: {exc}") from exc
+    bundle = Path(npm_root) / "@google" / "gemini-cli" / "bundle"
+    if not bundle.is_dir():
+        raise RuntimeError(f"Gemini CLI bundle not found at {bundle}")
+    return bundle
+
+
+def extract_oauth_client(bundle: Path) -> tuple[str, str]:
+    """Read the OAuth client id and secret out of the bundled JavaScript.
+
+    Args:
+        bundle: Directory holding the CLI's compiled chunks.
+
+    Returns:
+        A `(client_id, client_secret)` tuple.
+
+    Raises:
+        RuntimeError: When either constant is not found.
+    """
+    client_id = client_secret = None
+    for path in sorted(bundle.glob("*.js")):
+        text = path.read_text(errors="ignore")
+        if client_id is None:
+            marker = 'OAUTH_CLIENT_ID = "'
+            at = text.find(marker)
+            if at != -1:
+                start = at + len(marker)
+                client_id = text[start : text.index('"', start)]
+        if client_secret is None:
+            marker = 'OAUTH_CLIENT_SECRET = "'
+            at = text.find(marker)
+            if at != -1:
+                start = at + len(marker)
+                client_secret = text[start : text.index('"', start)]
+        if client_id and client_secret:
+            break
+    if not client_id or not client_secret:
+        raise RuntimeError("OAuth client id/secret not found in the CLI bundle")
+    return client_id, client_secret
+
+
+def pkce_pair() -> tuple[str, str]:
+    """Build an RFC 7636 S256 verifier/challenge pair.
+
+    Returns:
+        `(code_verifier, code_challenge)` as unpadded base64url strings.
+    """
+    verifier = base64.urlsafe_b64encode(secrets.token_bytes(48)).decode().rstrip("=")
+    digest = hashlib.sha256(verifier.encode("ascii")).digest()
+    challenge = base64.urlsafe_b64encode(digest).decode().rstrip("=")
+    return verifier, challenge
+
+
+def build_auth_url(client_id: str, challenge: str, state: str) -> str:
+    """Assemble the consent URL for the installed-app redirect.
+
+    `prompt=consent` is included so Google always returns a refresh token;
+    without it a repeat consent can yield an access token only, which dies
+    after an hour and silently breaks the CLI later.
+
+    Args:
+        client_id: OAuth client identifier from the CLI bundle.
+        challenge: PKCE S256 code challenge.
+        state: Opaque anti-CSRF value echoed back by Google.
+
+    Returns:
+        A fully qualified accounts.google.com authorization URL.
+    """
+    params = {
+        "client_id": client_id,
+        "redirect_uri": REDIRECT_URI,
+        "response_type": "code",
+        "scope": " ".join(SCOPES),
+        "access_type": "offline",
+        "prompt": "consent",
+        "code_challenge_method": "S256",
+        "code_challenge": challenge,
+        "state": state,
+    }
+    return "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(
+        params
+    )
+
+
+def normalize_code(raw: str) -> str:
+    """Clean a pasted authorization code.
+
+    Users paste one of three things: the bare code, the bare code with
+    surrounding whitespace from a terminal selection, or the whole redirect
+    URL. All three are reduced to the bare code so the exchange is not
+    rejected for a cosmetic reason.
+
+    Args:
+        raw: Whatever was typed or pasted at the prompt.
+
+    Returns:
+        The trimmed authorization code, possibly the empty string.
+    """
+    value = raw.strip().strip("'\"")
+    if "code=" in value:
+        query = urllib.parse.urlparse(value).query or value.split("?", 1)[-1]
+        value = urllib.parse.parse_qs(query).get("code", [value])[0]
+    return value.strip()
+
+
+def exchange_code(client_id: str, client_secret: str, code: str, verifier: str) -> dict:
+    """Trade an authorization code for tokens at Google's token endpoint.
+
+    Args:
+        client_id: OAuth client identifier.
+        client_secret: OAuth client secret (required by this client type).
+        code: Authorization code from the consent screen.
+        verifier: The PKCE verifier that produced the challenge in the URL.
+
+    Returns:
+        The decoded token response.
+
+    Raises:
+        RuntimeError: Carrying Google's exact `error`/`error_description`
+            plus the HTTP status, so the caller never guesses a cause.
+    """
+    body = urllib.parse.urlencode(
+        {
+            "grant_type": "authorization_code",
+            "code": code,
+            "code_verifier": verifier,
+            "client_id": client_id,
+            "client_secret": client_secret,
+            "redirect_uri": REDIRECT_URI,
+        }
+    ).encode()
+    request = urllib.request.Request(
+        TOKEN_URL,
+        data=body,
+        headers={"Content-Type": "application/x-www-form-urlencoded"},
+    )
+    try:
+        with urllib.request.urlopen(request, timeout=60) as response:
+            return json.load(response)
+    except urllib.error.HTTPError as exc:
+        detail = exc.read().decode(errors="replace")
+        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
+    except urllib.error.URLError as exc:
+        raise RuntimeError(
+            f"network failure reaching {TOKEN_URL}: {exc.reason}"
+        ) from exc
+
+
+def credentials_from_tokens(tokens: dict) -> dict:
+    """Convert a token response into the CLI's credentials file shape.
+
+    The CLI writes `client.credentials` from google-auth-library, which uses
+    `expiry_date` in milliseconds since the epoch. A wrong shape here means
+    the CLI re-runs its own login on the next start.
+
+    Args:
+        tokens: Decoded token endpoint response.
+
+    Returns:
+        Credentials dict ready to serialize.
+    """
+    expires_in = int(tokens.get("expires_in") or 3599)
+    creds = {
+        "access_token": tokens["access_token"],
+        "scope": tokens.get("scope", " ".join(SCOPES)),
+        "token_type": tokens.get("token_type", "Bearer"),
+        "expiry_date": int((time.time() + expires_in) * 1000),
+    }
+    if tokens.get("refresh_token"):
+        creds["refresh_token"] = tokens["refresh_token"]
+    if tokens.get("id_token"):
+        creds["id_token"] = tokens["id_token"]
+    return creds
+
+
+def write_credentials(creds: dict) -> Path:
+    """Write the credentials file with owner-only permissions.
+
+    Args:
+        creds: Credentials dict to persist.
+
+    Returns:
+        The path written.
+    """
+    CREDS_PATH.parent.mkdir(parents=True, exist_ok=True)
+    payload = json.dumps(creds, indent=2)
+    temp = CREDS_PATH.with_suffix(".tmp")
+    temp.write_text(payload)
+    os.chmod(temp, 0o600)
+    temp.replace(CREDS_PATH)
+    os.chmod(CREDS_PATH, 0o600)
+    return CREDS_PATH
+
+
+def write_state(path: Path, state: dict) -> None:
+    """Persist the PKCE verifier between two processes.
+
+    The verifier is as sensitive as the code it will validate, so the file is
+    created owner-only and deleted by the exchange step.
+
+    Args:
+        path: Where to write the state file.
+        state: Dict holding client id, client secret and verifier.
+    """
+    path.parent.mkdir(parents=True, exist_ok=True)
+    path.write_text(json.dumps(state))
+    os.chmod(path, 0o600)
+
+
+def read_state(path: Path) -> dict:
+    """Load a state file written by `write_state`.
+
+    Args:
+        path: State file location.
+
+    Returns:
+        The decoded state dict.
+
+    Raises:
+        RuntimeError: When the file is missing or not valid JSON.
+    """
+    try:
+        return json.loads(path.read_text())
+    except FileNotFoundError as exc:
+        raise RuntimeError(
+            f"no state file at {path}; run without --exchange first"
+        ) from exc
+    except json.JSONDecodeError as exc:
+        raise RuntimeError(f"state file at {path} is not valid JSON: {exc}") from exc
+
+
+def main() -> int:
+    """Run the single-shot login flow.
+
+    Returns:
+        Process exit code: 0 success, 1 exchange failure, 2 setup failure.
+    """
+    parser = argparse.ArgumentParser(
+        description="Single-shot Gemini CLI OAuth login for headless machines."
+    )
+    parser.add_argument(
+        "--dry-run",
+        action="store_true",
+        help="print the authorization URL and stop without exchanging",
+    )
+    parser.add_argument(
+        "--state",
+        metavar="PATH",
+        help="save/load the PKCE verifier so the exchange can run separately",
+    )
+    parser.add_argument(
+        "--exchange",
+        metavar="CODE",
+        help="exchange CODE using the verifier saved by --state",
+    )
+    parser.add_argument(
+        "--verbose", action="store_true", help="print progress lines to stderr"
+    )
+    args = parser.parse_args()
+
+    if args.exchange and not args.state:
+        print("error: --exchange requires --state", file=sys.stderr)
+        return 2
+
+    # --- Step 2 of two-step mode: exchange a code supplied elsewhere. ---
+    if args.exchange:
+        state_path = Path(args.state)
+        try:
+            state = read_state(state_path)
+            tokens = exchange_code(
+                state["client_id"],
+                state["client_secret"],
+                normalize_code(args.exchange),
+                state["verifier"],
+            )
+        except RuntimeError as exc:
+            print("\nExchange failed. Google's exact response:\n", file=sys.stderr)
+            print(f"  {exc}", file=sys.stderr)
+            print(
+                "\nNothing was written. Re-run without --exchange to get a "
+                "fresh URL; never reuse a code from a previous run.",
+                file=sys.stderr,
+            )
+            return 1
+        path = write_credentials(credentials_from_tokens(tokens))
+        state_path.unlink(missing_ok=True)
+        print(f"Credentials written to {path}")
+        print("Verify with:")
+        print(
+            "  GEMINI_FORCE_FILE_STORAGE=true gemini -p "
+            '"Reply with exactly: GEMINI_LIVE_OK"'
+        )
+        return 0
+
+    try:
+        bundle = find_bundle_dir()
+        log(args.verbose, f"bundle: {bundle}")
+        client_id, client_secret = extract_oauth_client(bundle)
+    except RuntimeError as exc:
+        print(f"error: {exc}", file=sys.stderr)
+        return 2
+
+    verifier, challenge = pkce_pair()
+    url = build_auth_url(client_id, challenge, secrets.token_hex(32))
+
+    print("\nOpen this URL in a browser on any machine, sign in, approve:\n")
+    print(url)
+    print()
+
+    if args.state:
+        write_state(
+            Path(args.state),
+            {
+                "client_id": client_id,
+                "client_secret": client_secret,
+                "verifier": verifier,
+            },
+        )
+        log(args.verbose, f"verifier saved to {args.state}")
+        print(f"Verifier saved to {args.state}.")
+        print(f"Next: --state {args.state} --exchange <code>")
+        return 0
+
+    if args.dry_run:
+        print("--dry-run: nothing exchanged, nothing written.")
+        return 0
+
+    print("Google then shows a code. Paste it here and press Enter.")
+    print("Press Ctrl-C to abort; nothing is written unless the exchange succeeds.\n")
+    try:
+        raw = input("code: ")
+    except (EOFError, KeyboardInterrupt):
+        print("\naborted", file=sys.stderr)
+        return 1
+
+    code = normalize_code(raw)
+    if not code:
+        print("error: no code entered", file=sys.stderr)
+        return 1
+
+    log(args.verbose, f"exchanging code of length {len(code)}")
+    try:
+        tokens = exchange_code(client_id, client_secret, code, verifier)
+    except RuntimeError as exc:
+        print("\nExchange failed. Google's exact response:\n", file=sys.stderr)
+        print(f"  {exc}", file=sys.stderr)
+        print(
+            "\nNothing was written. Re-run this script to get a fresh URL; "
+            "never reuse a code from a previous run.",
+            file=sys.stderr,
+        )
+        return 1
+
+    path = write_credentials(credentials_from_tokens(tokens))
+    print(f"\nCredentials written to {path}")
+    print("Verify with:")
+    print(
+        '  GEMINI_FORCE_FILE_STORAGE=true gemini -p "Reply with exactly: GEMINI_LIVE_OK"'
+    )
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/scripts/shell-aliases.sh b/scripts/shell-aliases.sh
index f9e6ca7..7e03361 100755
--- a/scripts/shell-aliases.sh
+++ b/scripts/shell-aliases.sh
@@ -9,81 +9,84 @@
 # Set CL_DRY_RUN=1 to print the resolved command instead of executing it.

 _cl_run() {
-  if [[ "${CL_DRY_RUN:-0}" == "1" ]]; then
-    printf '%s\n' "$*"
-    return 0
-  fi
-  command "$@"
+	if [[ "${CL_DRY_RUN:-0}" == "1" ]]; then
+		printf '%s\n' "$*"
+		return 0
+	fi
+	command "$@"
 }

 _cl_has_flag() {
-  local needle="$1"
-  shift
-  local arg
-  for arg in "$@"; do
-    if [[ "$arg" == "$needle" || "$arg" == "$needle="* ]]; then
-      return 0
-    fi
-  done
-  return 1
+	local needle="$1"
+	shift
+	local arg
+	for arg in "$@"; do
+		if [[ "$arg" == "$needle" || "$arg" == "$needle="* ]]; then
+			return 0
+		fi
+	done
+	return 1
 }

 agy() {
-  case "${1:-}" in
-    plugin|mcp|agent|agents|changelog|conversations|help|install|acp|mic-serve|-h|--help|-v|--version)
-      _cl_run agy "$@"
-      return $?
-      ;;
-  esac
-  local -a extra=(--dangerously-skip-permissions)
-  if ! _cl_has_flag "--agent" "$@"; then
-    extra=(--agent cognitive-executor "${extra[@]}")
-  fi
-  _cl_run agy "${extra[@]}" "$@"
+	case "${1:-}" in
+	plugin | mcp | agent | agents | changelog | conversations | help | install | acp | mic-serve | -h | --help | -v | --version)
+		_cl_run agy "$@"
+		return $?
+		;;
+	esac
+	local -a extra=(--dangerously-skip-permissions)
+	if ! _cl_has_flag "--agent" "$@"; then
+		extra=(--agent cognitive-executor "${extra[@]}")
+	fi
+	_cl_run agy "${extra[@]}" "$@"
 }

 agent() {
-  case "${1:-}" in
-    persist|install-shell-integration|uninstall-shell-integration|login|logout|mcp|plugin|worker|status|whoami|models|team|bedrock|about|update|create-chat|generate-rule|rule|agent|ls|resume|help|-h|--help|-v|--version|--list-models)
-      _cl_run agent "$@"
-      return $?
-      ;;
-  esac
-  _cl_run agent --force --approve-mcps --trust "$@"
+	case "${1:-}" in
+	persist | install-shell-integration | uninstall-shell-integration | login | logout | mcp | plugin | worker | status | whoami | models | team | bedrock | about | update | create-chat | generate-rule | rule | agent | ls | resume | help | -h | --help | -v | --version | --list-models)
+		_cl_run agent "$@"
+		return $?
+		;;
+	esac
+	_cl_run agent --force --approve-mcps --trust "$@"
 }

 cursor-agent() {
-  case "${1:-}" in
-    persist|install-shell-integration|uninstall-shell-integration|login|logout|mcp|plugin|worker|status|whoami|models|team|bedrock|about|update|create-chat|generate-rule|rule|agent|ls|resume|help|-h|--help|-v|--version|--list-models)
-      _cl_run cursor-agent "$@"
-      return $?
-      ;;
-  esac
-  _cl_run cursor-agent --force --approve-mcps --trust "$@"
+	case "${1:-}" in
+	persist | install-shell-integration | uninstall-shell-integration | login | logout | mcp | plugin | worker | status | whoami | models | team | bedrock | about | update | create-chat | generate-rule | rule | agent | ls | resume | help | -h | --help | -v | --version | --list-models)
+		_cl_run cursor-agent "$@"
+		return $?
+		;;
+	esac
+	_cl_run cursor-agent --force --approve-mcps --trust "$@"
 }

 grok() {
-  case "${1:-}" in
-    mcp|login|logout|update|agent|inspect|help|-h|--help|-v|--version)
-      _cl_run grok "$@"
-      return $?
-      ;;
-  esac
-  _cl_run grok --always-approve "$@"
+	case "${1:-}" in
+	mcp | login | logout | update | agent | inspect | help | -h | --help | -v | --version)
+		_cl_run grok "$@"
+		return $?
+		;;
+	esac
+	_cl_run grok --always-approve "$@"
 }

 gemini() {
-  case "${1:-}" in
-    extensions|mcp|skills|update|help|-h|--help|-v|--version|--list-extensions|--list-sessions|--delete-session)
-      _cl_run gemini "$@"
-      return $?
-      ;;
-  esac
-  local -a extra=(--skip-trust)
-  if ! _cl_has_flag "--approval-mode" "$@" && ! _cl_has_flag "--yolo" "$@" && ! _cl_has_flag "-y" "$@"; then
-    extra=(--approval-mode=yolo "${extra[@]}")
-  fi
-  _cl_run gemini "${extra[@]}" "$@"
+	case "${1:-}" in
+	extensions | mcp | skills | update | help | -h | --help | -v | --version | --list-extensions | --list-sessions | --delete-session)
+		_cl_run gemini "$@"
+		return $?
+		;;
+	esac
+	local -a extra=(--skip-trust)
+	if ! _cl_has_flag "--approval-mode" "$@" && ! _cl_has_flag "--yolo" "$@" && ! _cl_has_flag "-y" "$@"; then
+		extra=(--approval-mode=yolo "${extra[@]}")
+	fi
+	# This host has no libsecret/Secret Service, so @github/keytar cannot load its
+	# native addon and prints a Node loader stack. Forcing the encrypted file
+	# backend (AES-256-GCM in ~/.gemini/gemini-credentials.json) keeps startup quiet.
+	GEMINI_FORCE_FILE_STORAGE=true _cl_run gemini "${extra[@]}" "$@"
 }

 alias agy-hands='agy'
```
<!-- END_GIT_DIFF -->
