# Task 514: Fix closure XML classification and relay auto-delivery observability

**File:** `tasks/qa/514-fix-closure-xml-classification-and-relay-observability.md`
**Source:** manager
**Type:** bug
**Status:** in-progress
**Submitted:** 2026-12-27T13:30:20Z
**Started:** 2026-12-27T13:27:16Z
**Estimate:** 1.5h
**Deadline:** 2026-12-27

## Goal

Replace raw substring closure detection in `brain-viewer/gate_classifier.py` with clause-aware fail-closed classification (`_is_closure_task_xml`) so negated closure-tool mentions or `"fail closed"` + `tasks/completed/` do not misclassify approved implementation XML as `HANDS_CLOSURE`, and add structured warning logs plus SSE `reason` observability for provenance-blocked or failed auto-delivery in `brain-viewer/server.py`.

## Manager's Notes

Brainstorm: not required — single-domain bug fix in brain-viewer closure classification and auto-delivery observability.

Selected Option O1: clause-aware fail-closed classification plus structured warning logs and SSE `reason` fields. Rejected keeping raw substring matching, which mislabels negated tool mentions as closure XML.

Stack-skill skip: root /home/mohammad/cognitive-lead-hq; markers scanned: brain-viewer/gate_classifier.py, brain-viewer/server.py, tests/; matched stack skills: none; reason: brain-viewer uses pure Starlette and Python stdlib with no FastAPI, Flask, or frontend framework changes in Task 514.

Hard scope exclusions: do not modify `prompts/`, `system-prompt*.md`, `agents/`, `skill-templates/`, `mcp-brain-bridge/`, `mcp-context-server/`, `brain-viewer/relay.py`, `brain-viewer/tmux_delivery.py`, `brain-viewer/static/`, `.opencode/cognitive-mode.json`, or `.opencode/memory/`. Leave the 3 existing unstaged `.opencode/memory/` files untouched and strictly excluded from staging. Do not restart any systemd service and do not push or commit under ZAC.

Manual mode: do not call `brain_turn`. The QA handoff is the external Brain prompt.

## Local TODOs

- [x] Step 1: Create, schedule, and claim this task file
- [x] Step 2: Write the 4-category regression tests and record the RED run
- [x] Step 3: Implement fail-closed closure classification in `brain-viewer/gate_classifier.py`
- [x] Step 4: Add auto-delivery warning logs and SSE `reason` observability in `brain-viewer/server.py`
- [x] Step 5: Update living folder docs and `CHANGELOG.md`
- [x] Step 6: Run green verification, lint, and the QA transition

## Acceptance Criteria

- [x] Negated closure-tool reminders and `fail closed` plus `tasks/completed/` classify as `HANDS_IMPLEMENTATION`, while affirmative closure tool calls and completed-plus-closed directives stay `HANDS_CLOSURE`
- [x] Adversarial bypasses listed in the regression test remain `HANDS_CLOSURE`
- [x] An approved implementation XML that only negates the closure tool auto-delivers in assisted mode with `gate_state == "HANDS_IMPLEMENTATION"`
- [x] Provenance-blocked auto-delivery logs `relay auto-delivery blocked` and publishes a non-empty SSE `reason`
- [x] A delivery `OSError` logs `relay auto-delivery failed` and publishes `relay_gate` with the delivery error and `reason`
- [x] `brain-viewer/README.md`, `brain-viewer/DECISIONS.md`, `tests/README.md`, `tests/DECISIONS.md`, and `CHANGELOG.md` record the classification and observability contract

## Verification Evidence

- **Test command:** rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py -k test_gate_classifier_closure_negation_and_adversarial_bypasses
- **Expected result:** RED before production edits, then the focused and regression suites pass with exit code 0 after the classifier and server changes.
- **Actual result:** GREEN. `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py` reported `67 passed, 1 warning in 21.44s`. `python3 -m py_compile brain-viewer/gate_classifier.py brain-viewer/server.py` exited 0. `python3 scripts/check_docs_sync.py` printed `docs-sync: OK` and exited 0. `git diff --cached --name-only` was empty. `git status --short` listed only the 9 task files plus untracked `tasks/in-progress/`.
- **Exit code:** 0

### GREEN run

- Command: `python3 -m py_compile brain-viewer/gate_classifier.py brain-viewer/server.py`
- Result: no output
- Exit code: 0
- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py tests/test_brain_viewer_relay_delivery.py tests/test_brain_relay_v2.py`
- Result: `67 passed, 1 warning in 21.44s`
- Exit code: 0
- Command: `python3 scripts/check_docs_sync.py`
- Result: `docs-sync: OK`
- Exit code: 0

### RED run

- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer.py -k test_gate_classifier_closure_negation_and_adversarial_bypasses`
- Result: `1 failed, 45 deselected, 1 warning in 3.78s`
- Exit code: 1
- Raw diagnostic: `AssertionError: Do NOT call custom_context_qa_transition or custom_context_commit_and_clean_task.` expected `HANDS_IMPLEMENTATION`, got `HANDS_CLOSURE`.

- Command: `rtk test mcp-brain-bridge/.venv/bin/python -m pytest -q tests/test_brain_viewer_relay_delivery.py -k "test_approved_implementation_with_negated_closure_reminder_auto_delivers or test_autodelivery_provenance_block_and_delivery_error_log_warnings_and_emit_reason"`
- Result: `2 failed, 8 deselected, 1 warning in 5.24s`
- Exit code: 1
- Raw diagnostic: approved negated implementation waited for 1 delivery call and saw 0. Provenance-block assertion failed with `blocked_logs == []`.

> Verification runner rule: the first verification run MUST use the `rtk test` prefix. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded
- [x] Zero `.opencode/memory/` files staged

## Risk & Rollback

- **Risk:** Over-narrow negation handling could hide a real closure instruction, or over-broad matching could again block approved implementation delivery.
- **Rollback plan:** Revert `brain-viewer/gate_classifier.py`, `brain-viewer/server.py`, the new tests, and the living-doc plus changelog notes.

---

## Execution Log & Reasoning

Assumption A1: `claim_next` would move the file and stamp `Started`, while leaving `**File:**` and `**Status:**` stale, so both headers were corrected by hand after the claim.

Callers of `classify_assistant_message` are `brain-viewer/server.py`, `brain-viewer/relay.py`, and the viewer tests. The classifier change is therefore visible to export provenance and auto-delivery without editing `relay.py`.

RED tests failed for the intended reasons: negated closure reminders classified as `HANDS_CLOSURE`, approved auto-delivery never called the delivery port, and provenance blocks emitted no `brain_viewer` warning.

`_is_closure_task_xml` now splits clauses, ignores negated mentions, and treats double negatives as affirmative. Closure still fails closed on any remaining affirmative `custom_context_commit_and_clean_task` mention, or on a non-negated `tasks/completed/` path plus an explicit closed-status directive.

`_run_turn` keeps the provenance reason, publishes it on `relay_gate`, logs blocked auto-delivery, and on `PermissionError`, `ValueError`, or `OSError` logs the delivery error and publishes a failure `relay_gate`. Logs carry session, message, kind, and reason only.

Living docs and `CHANGELOG.md` record the classification and observability contract. `.opencode/memory/` was not modified or staged.

GREEN suite: 67 passed. Docs sync OK. Syntax check OK.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
```diff
diff --git a/CHANGELOG.md b/CHANGELOG.md
index d1feb68..2b212fe 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -30,6 +30,8 @@ The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

 ### Fixed

+- **Task 514 — Closure XML classification and relay auto-delivery observability (2026-12-27):** `brain-viewer/gate_classifier.py` now classifies closure XML with clause-aware fail-closed negation instead of raw substring matching, so a negated closure-tool reminder stays implementation XML. `brain-viewer/server.py` logs provenance-blocked or failed auto-delivery and publishes the failure `reason` on `relay_gate`.
+
 - **Task 513 — Brain viewer httpx unit dependency and graceful SSE shutdown (2026-12-27):** `services/brain-viewer.service` and `docs/brain-viewer.md` now pass `--with 'httpx>=0.27'`. The user unit sets `TimeoutStopSec=10`. Open `/api/events` streams wake on `shutdown_event` and Uvicorn stops with `timeout_graceful_shutdown=5`. The offline cutover snippet uses `set -euo pipefail` and `systemctl --user is-active --quiet` / `is-enabled --quiet` guards. Offline tests cover launch-dependency parity, prompt SSE unsubscribe, and `cogntive:agent` tmux pointer delivery.

 ## [9.104.2] - 2026-12-25
diff --git a/brain-viewer/DECISIONS.md b/brain-viewer/DECISIONS.md
index dd6fad5..3629af2 100644
--- a/brain-viewer/DECISIONS.md
+++ b/brain-viewer/DECISIONS.md
@@ -1,5 +1,14 @@
 # Decisions: mcp-brain-viewer

+## [2026-12-27] ADR-023: Fail-closed clause-aware closure classification and auto-delivery observability
+
+- **Context:** Raw substring checks treated a negated `custom_context_commit_and_clean_task` reminder, or `fail closed` beside `tasks/completed/`, as closure XML. An approved implementation turn then failed the closure provenance gate and auto-delivery skipped silently. Provenance blocks and delivery exceptions also left no warning log and no SSE `reason`.
+- **Decision:** Replace the substring closure test with `_is_closure_task_xml`, which splits clauses, ignores negated mentions, treats double negatives as affirmative, and fails closed on any remaining affirmative closure-tool call or on a non-negated `tasks/completed/` path plus an explicit closed-status directive. Keep `prov_reason` from export provenance, publish it on `relay_gate`, log `relay auto-delivery blocked` or `relay auto-delivery failed` on the `brain_viewer` logger, and publish a delivery-failure `relay_gate` with the error text. Do not log secrets, tokens, cookies, or raw XML.
+- **Consequences:** An approved implementation XML that only forbids the closure tool stays `HANDS_IMPLEMENTATION` and can auto-deliver. Adversarial clause breaks still classify as `HANDS_CLOSURE`. Operators can see why auto-delivery was skipped or failed.
+- **Rollback:** Revert `brain-viewer/gate_classifier.py`, `brain-viewer/server.py`, the new regression tests, and this note.
+
+<!-- provenance: tasks/in-progress/514-fix-closure-xml-classification-and-relay-observability.md -->
+
 ## [2026-12-27] ADR-022: httpx launch dependency and graceful SSE shutdown

 - **Context:** `telegram_notifier.py` imports `httpx`, but the user unit and operator launch command omitted that package, so a restart crash-looped on import. Open `/api/events` streams also blocked on a 10-second ping wait, so systemd reached its default stop timeout and SIGKILLed the process before lifespan cleanup.
diff --git a/brain-viewer/README.md b/brain-viewer/README.md
index dafb7fa..203d1bf 100644
--- a/brain-viewer/README.md
+++ b/brain-viewer/README.md
@@ -10,7 +10,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero
 - `store.py` — SQLite WAL store for `chat_sessions` (including `selected_config_json`, `meta_json`, `pinned`, `archived`, schema-v2 `project_root` / `project_slug` / `relay_mode` / `hands_target_json`, schema-v3 `relay_paused` / `relay_pause_reason` / `auto_hotfix_rounds` / `last_diff_hashes_json`, and 1-to-1 active `project_root` via `idx_chat_sessions_active_project_root`, with idempotent `_migrate_schema()`), `chat_messages` (with paste chip metadata, `sender` / `gate_state` / `xml_count`, and `list_messages_page` cursor pagination over `idx_chat_messages_session_seq`), auth `sessions` (with read-only `get_session` opening a write transaction only when evicting an expired row), `api_tokens` (hashed Bearer tokens, scopes, throttled `last_used_at`, revoke), `relay_turns`, and `relay_handoffs`. Binding a second active session to the same `project_root` raises `ProjectBindingConflictError` unless `force_rebind=True`.
 - `hub.py` — In-memory async pub/sub fan-out to connected SSE clients scoped by `session_id`.
 - `auth.py` — PBKDF2-HMAC-SHA256 (`600_000` iterations) login aligned with `mcp-planner-server/manage_users.py`, `UserStore` with `(st_mtime_ns, st_ctime_ns, st_size, st_ino)` stat-keyed caching + `threading.Lock` for immediate revocation without re-parsing JSON on every SSE frame, a sliding login rate limiter, loopback Bearer helpers (`TOKEN_PREFIX` `bv_tok_`, `mint_api_token`, `extract_bearer_token`, `is_loopback_direct_request`), and same-origin CSRF helper `check_same_origin_request`.
-- `gate_classifier.py` — Pure stdlib CommonMark-aware Hands XML extractor (`hands_discovery_task`, `hands_implementation_task`, `hands_combined_task`), exact English approval-literal guards (`approved` for plans; `Approved for closure` / `Close task` for closure), and deterministic assistant-message gate classification.
+- `gate_classifier.py` — Pure stdlib CommonMark-aware Hands XML extractor (`hands_discovery_task`, `hands_implementation_task`, `hands_combined_task`), exact English approval-literal guards (`approved` for plans; `Approved for closure` / `Close task` for closure), and deterministic assistant-message gate classification. Closure classification is fail-closed and clause-aware via `_is_closure_task_xml`: a negated closure-tool mention or a `fail closed` scan of `tasks/completed/` stays implementation XML, while any affirmative closure-tool call, or a non-negated completed path plus an explicit closed-status directive, stays closure.
 - `relay.py` — Stdlib project-root validation, worktree-safe slug derivation, Hands target validation, provenance gate for inbox export, `HandsDeliveryPort`, and symlink-safe `InboxFileDelivery` under `tasks/.relay/inbox` (`0600` files, `0700` dirs).
 - `tmux_delivery.py` — `SafeTmuxPointerDelivery` writes the `0600` inbox XML first, then pastes only a validated one-line pointer into a verified Hands pane. `driver="tmux"` checks the pane command allowlist and canonical cwd inside `project_root`. `node` is allowed only in the dedicated `tmux_window`. Unsafe panes, paths, triggers, spawn failures, and tmux errors fall back to inbox. Optional `auto_spawn` starts an allowlisted Hands CLI in a detached session or window and never replaces an occupied `bash` or `htop` pane. All tmux calls use list argv and never `shell=True`.
 - `telegram_notifier.py` — Opt-in Bot API Human-Gate notifier. Sends compact HTML with project slug and gate label only, escapes `&`/`<`/`>`, strips U+200C, caps the body at 512 chars, applies a 30s per-`(session_id, gate_kind)` cooldown, and redacts bot tokens from errors. Unconfigured env returns `telegram_unconfigured` with zero HTTP calls.
@@ -21,7 +21,7 @@ Loopback ACP Brain chat bridge plus authenticated multi-tab web chat UI for zero

 - **Zero-tool Brain:** `BrainAcpClient.request_permission` always returns `DeniedOutcome(outcome="cancelled")`, `read_text_file` / `write_text_file` / `create_terminal` raise `method_not_found`, and `new_session` passes `mcp_servers=[]`.
 - **Auth fails closed:** Missing `planner-users.json` or `auth_enabled: false` rejects every login, and disabling a user revokes live cookies, Bearer tokens whose `created_by` is inactive, and SSE streams immediately. Cookie mutations require same-origin CSRF. Loopback Bearer tokens fail closed on forwarded proxy headers, missing scopes, and revocation. Implementation and closure XML export fail closed without the exact Manager approval literals.
-- **Relay inbox isolation:** `tasks/.relay/` is gitignored. Inbox writes refuse symlink path components, stay under the bound `project_root`, and never auto-execute Hands XML from the chat UI. tmux delivery pastes only the one-line inbox pointer after pane verification, and degrades to `inbox_fallback` instead of typing raw XML.
+- **Relay inbox isolation:** `tasks/.relay/` is gitignored. Inbox writes refuse symlink path components, stay under the bound `project_root`, and never auto-execute Hands XML from the chat UI. tmux delivery pastes only the one-line inbox pointer after pane verification, and degrades to `inbox_fallback` instead of typing raw XML. Provenance-blocked auto-delivery logs `relay auto-delivery blocked` and publishes `relay_gate` with a `reason`. A delivery exception logs `relay auto-delivery failed` and publishes `relay_gate` with the delivery error as both the gate label suffix and `reason`. Logs never include secrets, tokens, cookies, or raw XML.
 - **No MCP surface:** `/mcp` returns `404`. Automated Brain turns exist only via `brain_turn` when `COGNITIVE_MODE=automatic`.
 - **Launch dependencies and stop budget:** `uv run` and `services/brain-viewer.service` must pass `--with 'httpx>=0.27'` because `telegram_notifier.py` imports `httpx`. The user unit sets `TimeoutStopSec=10` so systemd waits for the graceful SSE stop instead of the default stop timeout.

diff --git a/brain-viewer/gate_classifier.py b/brain-viewer/gate_classifier.py
index 6232d3e..cc1c0ab 100644
--- a/brain-viewer/gate_classifier.py
+++ b/brain-viewer/gate_classifier.py
@@ -28,6 +28,83 @@ _PLAN_GATE_RE = re.compile(
 _CLARIFY_RE = re.compile(r"\b(clarification|please\s+clarify|ambiguous)\b", re.IGNORECASE)
 _HOTFIX_RE = re.compile(r"\b(hotfix|postfix)\b", re.IGNORECASE)

+# Clause boundaries that end a preceding prohibition inside a single line:
+# semicolons/exclamations/questions, sentence-ending periods (preserving dots inside
+# filenames like tasks/completed/513.md), em/en/double dashes, contrastive pivots,
+# and comma or "and" directly introducing a fresh action verb.
+_CLAUSE_SPLIT_RE = re.compile(
+    r"(?:[;!?]+|\.(?:\s|$)|[—–]|--+"
+    r"|\b(?:but|instead|then|rather|however|except)\b"
+    r"|(?<=,)\s*(?=(?:call|invoke|run|execute|use|trigger|set|mark|move)\b)"
+    r"|\band\s+(?=(?:call|invoke|run|execute|use|trigger|set|mark|move)\b))",
+    re.IGNORECASE,
+)
+
+# Explicit prohibitions that negate a target mention later in the same clause.
+_NEGATION_RE = re.compile(
+    r"\b(?:do\s+not|don't|must\s+not|mustn't|should\s+not|shouldn't"
+    r"|never|cannot|can't|forbid(?:s|den|ding)?|without|no\s+calls?\s+to)\b",
+    re.IGNORECASE,
+)
+
+# Verbs that turn a preceding negation into an affirmative obligation (e.g., "do not forget to call").
+_DOUBLE_NEGATIVE_VERB_RE = re.compile(
+    r"\b(?:forget|fail|omit|skip|neglect|hesitate|delay)\b",
+    re.IGNORECASE,
+)
+
+# Closure tool and explicit completed-plus-closed status markers.
+_CLOSURE_TOOL_RE = re.compile(r"\bcustom_context_commit_and_clean_task\b")
+_TASKS_COMPLETED_RE = re.compile(r"tasks/completed/")
+_CLOSED_STATUS_RE = re.compile(
+    r"(?:\*\*Status:\*\*\s*`?closed`?\b"
+    r"|\bstatus\s*(?:is|to|[:=])\s*['\"`]?closed['\"`]?\b"
+    r"|\bset\s+(?:the\s+)?status\s+(?:to\s+)?['\"`]?closed['\"`]?\b"
+    r"|\bstatus\s+closed\b"
+    r"|\bmark(?:ed|ing)?\s+(?:the\s+)?(?:task\s+)?(?:as\s+)?closed\b)",
+    re.IGNORECASE,
+)
+
+
+def _has_affirmative_occurrence(text: str, pattern: re.Pattern[str]) -> bool:
+    """Return True if at least one match of ``pattern`` in ``text`` is not negated.
+
+    Evaluates line by line and clause by clause so a single non-negated occurrence
+    anywhere in the XML always fails closed (returns True), while explicit
+    prohibitions like "Do NOT call custom_context_commit_and_clean_task" do not
+    trigger a false positive. Double negatives ("do not forget to call ...") stay
+    affirmative.
+    """
+    for raw_line in (text or "").splitlines():
+        for clause in _CLAUSE_SPLIT_RE.split(raw_line):
+            for match in pattern.finditer(clause):
+                prefix = clause[: match.start()]
+                negations = list(_NEGATION_RE.finditer(prefix))
+                # No prohibition before this match means the occurrence is affirmative.
+                if not negations:
+                    return True
+                # A double-negative verb after the final prohibition restores affirmative intent.
+                after_last_neg = prefix[negations[-1].end() :]
+                if _DOUBLE_NEGATIVE_VERB_RE.search(after_last_neg):
+                    return True
+    return False
+
+
+def _is_closure_task_xml(block_xml: str) -> bool:
+    """Return True when a ``hands_implementation_task`` block carries affirmative closure intent.
+
+    Fails closed on any non-negated mention of ``custom_context_commit_and_clean_task``,
+    or when both a non-negated ``tasks/completed/`` path and a non-negated explicit
+    closed-status directive appear in the block.
+    """
+    # An affirmative closure-tool call is sufficient to treat the block as closure.
+    if _has_affirmative_occurrence(block_xml, _CLOSURE_TOOL_RE):
+        return True
+    # Path plus explicit closed status is the second fail-closed closure signal.
+    return _has_affirmative_occurrence(
+        block_xml, _TASKS_COMPLETED_RE
+    ) and _has_affirmative_occurrence(block_xml, _CLOSED_STATUS_RE)
+

 def _fence_info(raw_info: str) -> str:
     """Return the first info-string token, lowercased."""
@@ -280,9 +357,8 @@ def classify_assistant_message(content: str) -> dict[str, Any]:
             required_approval = "plan"
             gate_label = "Implementation XML ready"
         elif tag == "hands_implementation_task":
-            is_closure = "custom_context_commit_and_clean_task" in block_xml or (
-                "tasks/completed/" in block_xml and "closed" in block_xml
-            )
+            # Clause-aware closure detection ignores negated tool and path mentions.
+            is_closure = _is_closure_task_xml(block_xml)
             if is_closure:
                 kind = "HANDS_CLOSURE"
                 handoff_kind = "closure"
diff --git a/brain-viewer/server.py b/brain-viewer/server.py
index 635192f..285d51b 100644
--- a/brain-viewer/server.py
+++ b/brain-viewer/server.py
@@ -13,6 +13,7 @@ import base64
 import binascii
 import hashlib
 import json
+import logging
 import os
 import secrets
 import sqlite3
@@ -65,6 +66,8 @@ from store import ProjectBindingConflictError, ViewerStore
 from telegram_notifier import BotApiTelegramNotifier, TelegramNotifierPort
 from tmux_delivery import SafeTmuxPointerDelivery

+logger = logging.getLogger("brain_viewer")
+
 SESSION_COOKIE = "bv_session"
 SESSION_TTL_SECONDS = 12 * 3600
 PASTE_THRESHOLD_BYTES = 4096
@@ -1176,11 +1179,12 @@ def create_app(
                     kind = str(classification.get("kind") or "")
                     provenance_ok = False
                     approved_by = None
+                    prov_reason: str | None = None
                     # Approved implementation/closure XML is a resolved gate, not a human ping.
                     if kind in ("HANDS_IMPLEMENTATION", "HANDS_CLOSURE") and classification.get(
                         "xml_blocks"
                     ):
-                        provenance_ok, _prov_reason, approved_by = verify_export_provenance(
+                        provenance_ok, prov_reason, approved_by = verify_export_provenance(
                             classification,
                             store.list_messages(sid),
                             str(assistant_msg["message_id"]),
@@ -1208,6 +1212,7 @@ def create_app(
                                 "turn_id": turn_id,
                                 "project_slug": (updated_sess or sess).get("project_slug") or "",
                                 "gate_label": classification.get("gate_label") or "",
+                                "reason": str(prov_reason or ""),
                                 "classification": summary,
                             },
                         )
@@ -1234,12 +1239,22 @@ def create_app(
                             # Reuse the upfront provenance result for implementation/closure.
                             if kind in ("HANDS_IMPLEMENTATION", "HANDS_CLOSURE"):
                                 ok = provenance_ok
+                                skip_reason = prov_reason
                             else:
-                                ok, _reason, approved_by = verify_export_provenance(
+                                ok, skip_reason, approved_by = verify_export_provenance(
                                     classification,
                                     store.list_messages(sid),
                                     str(assistant_msg["message_id"]),
                                 )
+                            # A blocked auto-delivery must be observable without logging XML or secrets.
+                            if not ok:
+                                logger.warning(
+                                    "relay auto-delivery blocked session=%s message=%s kind=%s reason=%s",
+                                    sid,
+                                    assistant_msg["message_id"],
+                                    kind,
+                                    skip_reason or "provenance denied",
+                                )
                             if ok:
                                 xml_text = "\n\n".join(
                                     block["xml"] for block in classification["xml_blocks"]
@@ -1284,8 +1299,27 @@ def create_app(
                                                 "project_slug": live_sess.get("project_slug") or "",
                                             },
                                         )
-                                    except (PermissionError, ValueError, OSError):
+                                    except (PermissionError, ValueError, OSError) as exc:
                                         delivered = None
+                                        delivery_error = str(exc) or exc.__class__.__name__
+                                        logger.warning(
+                                            "relay auto-delivery failed session=%s message=%s kind=%s error=%s",
+                                            sid,
+                                            assistant_msg["message_id"],
+                                            kind,
+                                            delivery_error,
+                                        )
+                                        hub.publish(
+                                            "relay_gate",
+                                            {
+                                                "session_id": sid,
+                                                "turn_id": turn_id,
+                                                "project_slug": live_sess.get("project_slug") or "",
+                                                "gate_label": f"Relay delivery failed: {delivery_error}",
+                                                "reason": delivery_error,
+                                                "classification": summary,
+                                            },
+                                        )
                                     if delivered is not None:
                                         handoff = store.create_relay_handoff(
                                             session_id=sid,
diff --git a/tests/DECISIONS.md b/tests/DECISIONS.md
index 3ae8727..e43d8d0 100644
--- a/tests/DECISIONS.md
+++ b/tests/DECISIONS.md
@@ -113,3 +113,12 @@
 - **Rollback:** Remove the three regression tests and restore the previous unit, server, and docs launch lines.

 <!-- provenance: tasks/in-progress/513-brain-viewer-httpx-unit-and-graceful-sse-shutdown.md -->
+
+## [2026-12-27] ADR-015: Pin closure-negation bypasses and auto-delivery observability
+
+- **Context:** Substring closure classification could treat a negated closure-tool reminder as closure XML, and blocked or failed auto-delivery left no warning log or SSE `reason`.
+- **Decision:** Add `test_gate_classifier_closure_negation_and_adversarial_bypasses` for happy closure, negated implementation, and adversarial bypasses that must stay closure. Add assisted-mode relay tests that require auto-delivery of an approved implementation XML containing only a negated closure reminder, and that require `brain_viewer` warnings plus `relay_gate` `reason` fields when provenance blocks delivery or `deliver` raises.
+- **Consequences:** A regression that restores substring closure matching, drops the approved negated-reminder delivery, or silences auto-delivery failure observability fails offline.
+- **Rollback:** Remove the three regression tests and restore the previous classifier and server behavior.
+
+<!-- provenance: tasks/in-progress/514-fix-closure-xml-classification-and-relay-observability.md -->
diff --git a/tests/README.md b/tests/README.md
index 7c21401..bc0d2bd 100644
--- a/tests/README.md
+++ b/tests/README.md
@@ -16,7 +16,8 @@ Offline-only verification suite for the HQ platform: Brain Bridge turns, capabil
 - `test_executor_recovery_gate.py` — Pins mandatory recovery for omitted, truncated, and Brain-pointered output.
 - `test_brain_orchestration_skill.py` — Pins Brain participants, seats, stages, gates, and portable authority wording.
 - `test_brain_relay_v2.py` — Clean-room relay client: loopback guards, export provenance, `RELAY_PAUSED` split, and `Handoff-ID:` ack spin guard.
-- `test_brain_viewer_relay_delivery.py` — Safe tmux pointer delivery, pause/spin guards, Telegram gates, AST launch-dependency parity, prompt SSE shutdown, and `cogntive:agent` pane acceptance.
+- `test_brain_viewer.py` — Includes fail-closed closure classification for negated tool mentions, `fail closed` scans, and adversarial clause-break bypasses.
+- `test_brain_viewer_relay_delivery.py` — Safe tmux pointer delivery, pause/spin guards, Telegram gates, AST launch-dependency parity, prompt SSE shutdown, `cogntive:agent` pane acceptance, approved auto-delivery of implementation XML that only negates the closure tool, and warning-log plus SSE `reason` coverage for provenance blocks and delivery errors.
 - `test_stage_prompts.py` — Stage routing, runtime freshness fallback, assembler freshness gate, and release ordering.
 - `test_session_lifecycle.py` / `test_loop_guard.py` — Session ledger lifecycle and spin-guard hashing.
 - `test_mcp_servers.py` / `test_skill_registry.py` / `test_input_validation_pipeline.py` — Server contracts, registry, input pipeline.
diff --git a/tests/test_brain_viewer.py b/tests/test_brain_viewer.py
index 59104e2..03e5cd0 100644
--- a/tests/test_brain_viewer.py
+++ b/tests/test_brain_viewer.py
@@ -8090,3 +8090,62 @@ def test_node_viewer_js_relay_strip_export_and_gate_notifications() -> None:
     res = subprocess.run([node, "-e", script], cwd=str(ROOT), capture_output=True, text=True)
     assert res.returncode == 0, res.stderr + res.stdout
     assert "BRAIN_RELAY_STRIP_OK" in res.stdout, res.stderr + res.stdout
+
+
+def _implementation_xml(body: str) -> str:
+    """Wrap one classifier sample in a line-anchored implementation block."""
+    return (
+        "<hands_implementation_task>\n"
+        f"{body}\n"
+        "</hands_implementation_task>\n"
+    )
+
+
+def test_gate_classifier_closure_negation_and_adversarial_bypasses() -> None:
+    """Happy, boundary, and adversarial closure classification must fail closed."""
+    from gate_classifier import classify_assistant_message
+
+    # Happy: affirmative closure instructions stay closure.
+    happy_closure = (
+        "Call custom_context_commit_and_clean_task with task_file_path='tasks/completed/513.md'",
+        "custom_context_commit_and_clean_task",
+        "git mv tasks/qa/513.md tasks/completed/513.md\nSet **Status:** closed",
+        "Move to tasks/completed/513.md and mark closed",
+    )
+    for body in happy_closure:
+        classified = classify_assistant_message(_implementation_xml(body))
+        assert classified["kind"] == "HANDS_CLOSURE", body
+        assert classified["required_approval"] == "closure", body
+
+    # Boundary: negated tool mentions and fail-closed scans stay implementation.
+    negated = (
+        (
+            "Do NOT call custom_context_qa_transition or custom_context_commit_and_clean_task.",
+            "plan",
+        ),
+        ("Never call custom_context_commit_and_clean_task before approval.", None),
+        ("Without calling custom_context_commit_and_clean_task, update the memory shard.", None),
+        ("Scan tasks/completed/*.md and fail closed on invalid input.", None),
+        ("Do NOT move tasks/qa/513.md to tasks/completed/513.md or mark closed.", None),
+    )
+    for body, approval in negated:
+        classified = classify_assistant_message(_implementation_xml(body))
+        assert classified["kind"] == "HANDS_IMPLEMENTATION", body
+        if approval is not None:
+            assert classified["required_approval"] == approval, body
+
+    # Negative: clause breaks and double negatives must not hide a real closure call.
+    adversarial = (
+        "Do NOT call custom_context_commit_and_clean_task before lint.\n"
+        "Step 3: Call custom_context_commit_and_clean_task.",
+        "Do NOT call custom_context_qa_transition; call custom_context_commit_and_clean_task.",
+        "Do NOT run git commit, instead call custom_context_commit_and_clean_task.",
+        "Do NOT run git commit — call custom_context_commit_and_clean_task.",
+        "Never skip lint, call custom_context_commit_and_clean_task.",
+        "Do not forget to call custom_context_commit_and_clean_task.",
+        "Never run git commit and call custom_context_commit_and_clean_task.",
+        "Do NOT move tasks/qa/513.md. Move tasks/qa/514.md to tasks/completed/514.md and set status: closed.",
+    )
+    for body in adversarial:
+        classified = classify_assistant_message(_implementation_xml(body))
+        assert classified["kind"] == "HANDS_CLOSURE", body
diff --git a/tests/test_brain_viewer_relay_delivery.py b/tests/test_brain_viewer_relay_delivery.py
index 0faa37f..29e90b3 100644
--- a/tests/test_brain_viewer_relay_delivery.py
+++ b/tests/test_brain_viewer_relay_delivery.py
@@ -1527,3 +1527,190 @@ def test_safe_tmux_pointer_delivery_accepts_cogntive_agent_pane(tmp_path: Path)
     joined = " ".join(" ".join(call) for call in tmux.calls)
     assert "<hands_implementation_task>" not in joined
     assert IMPL_XML not in joined
+
+
+NEGATED_IMPL_XML = (
+    "<hands_implementation_task>\n"
+    "<execution_phase>Do NOT call custom_context_qa_transition or "
+    "custom_context_commit_and_clean_task.</execution_phase>\n"
+    "</hands_implementation_task>"
+)
+DISCOVERY_XML = (
+    "<hands_discovery_task>\n"
+    "<context_phase>map the relay gate</context_phase>\n"
+    "</hands_discovery_task>"
+)
+
+
+class FailingDelivery:
+    """Delivery port that raises the configured error on every deliver call."""
+
+    def __init__(self, error: BaseException) -> None:
+        self.error = error
+        self.calls = 0
+
+    def deliver(self, *, project_root, handoff_id, xml_text, metadata):
+        self.calls += 1
+        raise self.error
+
+
+def _assisted_relay_app(tmp_path: Path, reply_xml: str, delivery):
+    """Build a logged-in-ready assisted app whose Brain reply is ``reply_xml``."""
+    import test_brain_viewer as viewer_tests
+    from acp_bridge import AcpBridgeManager
+
+    app, _users, _conns, _procs, mods = viewer_tests._make_test_app(tmp_path)
+    users_path = viewer_tests._write_users(tmp_path)
+
+    async def reply_prompt(self, prompt, session_id):
+        import acp.schema as s
+
+        # Line-anchored XML is required for classifier extraction and auto-delivery.
+        await self.client.session_update(
+            session_id,
+            s.AgentMessageChunk(
+                session_update="agent_message_chunk",
+                content=s.TextContentBlock(type="text", text=reply_xml),
+            ),
+        )
+        return s.PromptResponse(stop_reason="end_turn")
+
+    async def connector(_spec, client, _cwd):
+        conn = viewer_tests._FakeAcpConn(client)
+        conn.prompt = reply_prompt.__get__(conn, viewer_tests._FakeAcpConn)
+        from contextlib import AsyncExitStack
+
+        return conn, type("P", (), {"returncode": None})(), AsyncExitStack()
+
+    bridge = AcpBridgeManager(
+        workspace_root=ROOT,
+        publish_fn=lambda *_args, **_kwargs: None,
+        connector=connector,
+    )
+    app = mods["server"].create_app(
+        db_path=tmp_path / "relay-obs.sqlite",
+        users_path=users_path,
+        workspace_root=ROOT,
+        bridge=bridge,
+        delivery_port=delivery,
+        telegram_notifier=FakeNotifier(),
+    )
+    events: list[tuple[str, dict]] = []
+    live_hub = app.state.hub
+    orig_publish = live_hub.publish
+
+    def capture(event_name, payload):
+        events.append((event_name, payload))
+        return orig_publish(event_name, payload)
+
+    live_hub.publish = capture  # type: ignore[method-assign]
+    return app, events
+
+
+def _bind_assisted(client: TestClient, project: Path) -> str:
+    """Create a session and bind it to ``project`` in assisted relay mode."""
+    created = client.post("/api/sessions", json={"harness": "agy", "title": "Obs"})
+    sid = created.json()["session"]["session_id"]
+    bound = client.patch(
+        f"/api/sessions/{sid}",
+        json={
+            "project_root": str(project),
+            "relay_mode": "assisted",
+            "hands_target": {"driver": "inbox", "telegram_ping": False},
+        },
+    )
+    assert bound.status_code == 200, bound.text
+    return sid
+
+
+def test_approved_implementation_with_negated_closure_reminder_auto_delivers(
+    tmp_path: Path,
+) -> None:
+    """An approved implementation that only forbids the closure tool still auto-delivers."""
+    import test_brain_viewer as viewer_tests
+
+    project = _project(tmp_path, "negated-proj")
+    delivery = RecordingDelivery()
+    app, _events = _assisted_relay_app(tmp_path, NEGATED_IMPL_XML, delivery)
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        sid = _bind_assisted(client, project)
+        prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "Approved"})
+        assert prompt.status_code == 202, prompt.text
+        _wait_turn(client, sid, prompt.json()["turn_id"])
+        _wait_calls(delivery.calls, 1)
+        assert len(delivery.calls) == 1
+        messages = client.get(f"/api/sessions/{sid}").json()["messages"]
+        assistant = [msg for msg in messages if msg.get("role") == "assistant"][-1]
+        assert assistant["gate_state"] == "HANDS_IMPLEMENTATION"
+
+
+def test_autodelivery_provenance_block_and_delivery_error_log_warnings_and_emit_reason(
+    tmp_path: Path, caplog
+) -> None:
+    """Blocked provenance and delivery errors must log a warning and emit SSE reason."""
+    import logging
+
+    import test_brain_viewer as viewer_tests
+
+    caplog.set_level(logging.WARNING, logger="brain_viewer")
+
+    # Part A: implementation XML without a prior Manager Approved turn stays blocked.
+    blocked_root = tmp_path / "blocked"
+    blocked_root.mkdir()
+    project = _project(blocked_root, "blocked-proj")
+    delivery = RecordingDelivery()
+    app, events = _assisted_relay_app(blocked_root, IMPL_XML, delivery)
+    with TestClient(app, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        sid = _bind_assisted(client, project)
+        prompt = client.post(
+            f"/api/sessions/{sid}/prompt", json={"text": "please implement this"}
+        )
+        assert prompt.status_code == 202, prompt.text
+        _wait_turn(client, sid, prompt.json()["turn_id"])
+        time.sleep(0.2)
+        assert delivery.calls == []
+        blocked_logs = [
+            rec.getMessage()
+            for rec in caplog.records
+            if rec.name == "brain_viewer" and rec.levelno == logging.WARNING
+        ]
+        assert any(
+            "relay auto-delivery blocked" in line and sid in line and "Approved" in line
+            for line in blocked_logs
+        ), blocked_logs
+        gate_events = [payload for name, payload in events if name == "relay_gate"]
+        assert gate_events
+        assert str(gate_events[-1].get("reason") or "").strip()
+
+    # Part B: an ungated discovery delivery error must be logged and published.
+    caplog.clear()
+    fail_root = tmp_path / "fail"
+    fail_root.mkdir()
+    project_fail = _project(fail_root, "fail-proj")
+    failing = FailingDelivery(OSError("tmux pane missing"))
+    app_fail, events_fail = _assisted_relay_app(fail_root, DISCOVERY_XML, failing)
+    with TestClient(app_fail, base_url="http://127.0.0.1:8110") as client:
+        viewer_tests._login_cookie(client)
+        sid = _bind_assisted(client, project_fail)
+        prompt = client.post(f"/api/sessions/{sid}/prompt", json={"text": "map this"})
+        assert prompt.status_code == 202, prompt.text
+        _wait_turn(client, sid, prompt.json()["turn_id"])
+        deadline = time.time() + 2
+        while time.time() < deadline and failing.calls < 1:
+            time.sleep(0.05)
+        assert failing.calls == 1
+        failed_logs = [
+            rec.getMessage()
+            for rec in caplog.records
+            if rec.name == "brain_viewer" and rec.levelno == logging.WARNING
+        ]
+        assert any(
+            "relay auto-delivery failed" in line and "tmux pane missing" in line
+            for line in failed_logs
+        ), failed_logs
+        fail_gates = [payload for name, payload in events_fail if name == "relay_gate"]
+        assert fail_gates
+        assert fail_gates[-1].get("gate_label") == "Relay delivery failed: tmux pane missing"
+        assert fail_gates[-1].get("reason") == "tmux pane missing"
```
<!-- END_GIT_DIFF -->
