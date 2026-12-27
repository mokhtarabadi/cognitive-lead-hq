# Milestone 29 Summary

**Date:** 2026-12-27
**Tasks Compacted:** 16
**Version Range:** 9.104.2 → 10.0.0
**Release Notes:** See [`CHANGELOG.md`](../../CHANGELOG.md) (`## [10.0.0] - 2026-12-27`)

## Source Distribution

| Source       | Count |
| ------------ | ----- |
| manager      | 13    |
| orchestrator | 3     |
| telegram     | 0     |

## Architectural Changes

- **Brain ACP Chat Relay:** API v2 auth, CSRF, project binding, provenance-locked inbox export, clean-room `brain_turn` relay client, safe tmux pointer delivery, auto-loop pause, Telegram gate pings, Hands Working lamp, and human-gate idle.
- **Prompt unification:** one canonical `system-prompt.md` at `10.0.0` replaced the manual twin and stage artifacts. Legacy LiteLLM automatic transport was retired, and cognitive mode locked to `manual | relay`.
- **Brain Chat and Web Shell UI:** unified typography, multi-voice drafts, icon-first controls, installable PWA, login accessibility, and graceful SSE shutdown.
- **Observability and self-improvement:** passive friction sensor, retrospective digest, Manager-gated HQ exporter, and closure XML classification hardening.
- **Release baseline:** `v9.104.2` archived Milestone 28 and consolidated project memory before the later `10.0.0` prompt rewrite.

## Files Modified

| File | Change |
| ---- | ------ |
| `brain-viewer/` | API v2, relay inbox, tmux delivery, Hands Working lamp, PWA, voice, and SSE shutdown |
| `mcp-brain-bridge/` | Relay client, pause/ack spin guard, and LiteLLM retirement |
| `system-prompt.md` | Unified prompt at `10.0.0` |
| `agents/`, `skill-templates/`, `harnesses/` | Relay executor contracts and rebuilt bundles |
| `LLM.txt` | Install and upgrade workflow for the unified prompt and relay cutover |
| `.opencode/memory/` | Memory consolidation during the `9.104.2` release |
| `DESIGN.md` | Typography, icon, and PWA contracts |

## Criteria Met

| Task | Acceptance Criteria | Status |
| ---- | ------------------- | ------ |
| 504 | Memory bank consolidated and Milestone 28 archived for `v9.104.2` | Met |
| 505 | Unified typography, multi-voice drafts, and Web Shell reconnect shipped | Met |
| 506 | Icon-first controls and installable PWA shipped on both surfaces | Met |
| 507 | Brain viewer API v2 auth, CSRF, and relay inbox shipped | Met |
| 508 | Clean-room relay `brain_turn` client shipped | Met |
| 509 | Safe tmux pointer delivery, auto-loop pause, and Telegram pings shipped | Met |
| 510 | Prompt and executor upgrades landed at `9.105.0` | Met |
| 511 | Relay execution loop, agents, skills, and `LLM.txt` synced | Met |
| 512 | Friction sensor, digest, and Manager-gated exporter shipped | Met |
| 513 | brain-viewer httpx unit dependency and graceful SSE shutdown fixed | Met |
| 514 | Closure XML classification and relay observability fixed | Met |
| 515 | Full-auto relay chaining, UI feedback, and test parity fixed | Met |
| 516 | Hands Working lamp, relay prose directive, and login a11y fixed | Met |
| 517 | Relay human-gate idle and closure provenance fixed | Met |
| 518 | Legacy LiteLLM Brain runtime retired | Met |
| 519 | System prompt unified and automatic artifacts retired | Met |

## Tasks Compacted

| File | Title | Type | Source | Goal |
| ---- | ----- | ---- | ------ | ---- |
| `504-release-v9-104-2-archive-milestone-28-and-memory-cleanup.md` | Task 504: Release v9.104.2, Milestone 28 archive, and memory cleanup | chore | manager | Archive Milestone 28, consolidate memory, and prepare the `v9.104.2` release. |
| `505-unified-typography-multi-voice-and-web-shell-reconnect.md` | Task 505: Unified typography, Brain Chat multi-voice drafts, and Web Shell auto-reconnect | feature | manager | Unify typography, add multi-voice drafts, and reconnect the Web Shell. |
| `506-icon-buttons-and-installable-pwa.md` | Task 506: Icon-first buttons and Chrome-installable PWA across Brain ACP Chat and Web Shell | feature | manager | Replace text chrome with icon controls and enable installable PWAs. |
| `507-brain-viewer-api-v2-auth-csrf-and-relay-inbox.md` | Task 507: Brain viewer API v2 auth, CSRF, and relay inbox | feature | manager | Harden Brain ACP Chat with API v2 auth, CSRF, and relay inbox export. |
| `508-clean-room-brain-turn-v2-relay-client.md` | Task 508: Clean-room brain_turn v2 relay client over brain-viewer API v2 | feature | manager | Route relay `brain_turn` through the loopback Brain ACP Chat API. |
| `509-safe-tmux-delivery-autoloop-and-telegram-pings.md` | Task 509: Safe tmux pointer delivery, auto-loop kill switch, and Telegram gate pings | feature | manager | Deliver verified tmux pointers, pause auto-loops, and send gate pings. |
| `510-prompt-and-executor-upgrades-v9-105-0.md` | Task 510: Prompt and Executor Upgrades (v9.105.0) | feature | manager | Ship `v9.105.0` prompt and executor upgrades across harnesses. |
| `511-tri-mode-relay-executor-skills-and-llm-txt-sync.md` | Task 511: Tri-Mode relay Execution Loop, Agents/Skills, and LLM.txt Sync | feature | manager | Close the relay execution loop and sync agents, skills, and `LLM.txt`. |
| `512-passive-friction-sensor-and-hq-exporter.md` | Task 512: Passive friction sensor, retrospective digest, and Manager-gated HQ exporter (v9.106.0) | feature | manager | Record friction, build retrospectives, and gate HQ issue export. |
| `513-brain-viewer-httpx-unit-and-graceful-sse-shutdown.md` | Task 513: Fix brain-viewer systemd httpx dependency and graceful SSE shutdown | bug | manager | Fix the brain-viewer unit dependency and graceful SSE shutdown. |
| `514-fix-closure-xml-classification-and-relay-observability.md` | Task 514: Fix closure XML classification and relay auto-delivery observability | bug | manager | Classify closure XML fail-closed and publish relay delivery reasons. |
| `515-full-auto-relay-chaining-ui-feedback-and-test-parity.md` | Task 515: Full-auto relay chaining, Brain ACP Chat UI feedback, and test venv parity | bug | manager | Fix relay auto-chaining, chat UI feedback, and test venv discovery. |
| `516-hands-working-lamp-relay-prose-and-login-a11y.md` | Task 516: Harness-agnostic Hands Working lamp, relay prose directive, and login a11y fix | feature | manager | Add the Hands Working lamp, relay prose directive, and login a11y fix. |
| `517-relay-human-gate-idle-and-closure-provenance.md` | Task 517: Relay human-gate idle contract and closure provenance | bug | orchestrator | Idle on relay human gates and keep closure provenance after a blocked export. |
| `518-retire-legacy-litellm-brain-runtime.md` | Task 518: Retire legacy LiteLLM Brain runtime | refactor | orchestrator | Retire LiteLLM automatic transport and lock modes to `manual \| relay`. |
| `519-unify-system-prompt-retire-automatic-artifacts.md` | Task 519: Unify system prompt and retire automatic artifacts | refactor | orchestrator | Ship one `system-prompt.md` and retire the manual twin and stage artifacts. |

## Individual Task Summaries

### Task 504: Release v9.104.2, Milestone 28 archive, and memory cleanup

- **Type:** chore
- **Source:** manager
- **Reasoning:** Archived Milestone 28, consolidated memory, and prepared the `v9.104.2` Manager push script.

### Task 505: Unified typography, Brain Chat multi-voice drafts, and Web Shell auto-reconnect

- **Type:** feature
- **Source:** manager
- **Reasoning:** Unified type scale and zoom, added multi-voice drafts, and shipped two-tier Web Shell reconnect.

### Task 506: Icon-first buttons and Chrome-installable PWA

- **Type:** feature
- **Source:** manager
- **Reasoning:** Replaced text chrome with accessible icon controls and enabled installable PWAs on both surfaces.

### Task 507: Brain viewer API v2 auth, CSRF, and relay inbox

- **Type:** feature
- **Source:** manager
- **Reasoning:** Added loopback Bearer tokens, CSRF, project binding, and provenance-locked inbox export.

### Task 508: Clean-room brain_turn v2 relay client

- **Type:** feature
- **Source:** manager
- **Reasoning:** Routed relay turns through brain-viewer API v2 and exported Hands XML only after provenance checks.

### Task 509: Safe tmux pointer delivery, auto-loop kill switch, and Telegram gate pings

- **Type:** feature
- **Source:** manager
- **Reasoning:** Pasted verified one-line inbox pointers, capped auto-loops, and added privacy-safe gate pings.

### Task 510: Prompt and Executor Upgrades (v9.105.0)

- **Type:** feature
- **Source:** manager
- **Reasoning:** Shipped blueprint continuity, voice-to-text normalization, and always-English executor enforcement.

### Task 511: Tri-Mode relay Execution Loop, Agents/Skills, and LLM.txt Sync

- **Type:** feature
- **Source:** manager
- **Reasoning:** Added relay pause classification, handoff acks, and synced executor, skills, and `LLM.txt`.

### Task 512: Passive friction sensor, retrospective digest, and Manager-gated HQ exporter

- **Type:** feature
- **Source:** manager
- **Reasoning:** Added the friction sensor, retrospective digest, and Manager-gated HQ exporter.

### Task 513: Fix brain-viewer systemd httpx dependency and graceful SSE shutdown

- **Type:** bug
- **Source:** manager
- **Reasoning:** Restored the httpx launch dependency and closed SSE streams on shutdown.

### Task 514: Fix closure XML classification and relay auto-delivery observability

- **Type:** bug
- **Source:** manager
- **Reasoning:** Replaced substring closure detection with clause-aware fail-closed classification.

### Task 515: Full-auto relay chaining, Brain ACP Chat UI feedback, and test venv parity

- **Type:** bug
- **Source:** manager
- **Reasoning:** Authorized inbox-pointer Relay Mode chaining and surfaced relay UI feedback.

### Task 516: Harness-agnostic Hands Working lamp, relay prose directive, and login a11y fix

- **Type:** feature
- **Source:** manager
- **Reasoning:** Added the live Hands Working lamp and stopped hidden login glyph leaks.

### Task 517: Relay human-gate idle contract and closure provenance

- **Type:** bug
- **Source:** orchestrator
- **Reasoning:** Stopped question-tool use on relay human gates and preserved closure provenance.

### Task 518: Retire legacy LiteLLM Brain runtime

- **Type:** refactor
- **Source:** orchestrator
- **Reasoning:** Removed the LiteLLM automatic transport and locked cognitive mode to `manual | relay`.

### Task 519: Unify system prompt and retire automatic artifacts

- **Type:** refactor
- **Source:** orchestrator
- **Reasoning:** Shipped one `system-prompt.md` at `10.0.0` and retired the manual twin and stage artifacts.
