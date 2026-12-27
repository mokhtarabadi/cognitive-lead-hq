---
tags: [workflows, brain, modes, relay]
---

# Brain calls and the cognitive mode switch

The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as the environment override. Live values are `manual` and `relay`. Legacy `automatic` fails closed to `manual`. Invalid values also fail closed to `manual`.

- `manual` mode (git default) locks `brain_turn` with `MODE_LOCKED_MANUAL`. External Brain courier handoffs use unified `system-prompt.md` and fenced XML. Closure approval is the standalone Hands-chat literal defined by the manual courier protocol.
- `relay` mode routes `brain_turn` through `mcp-brain-bridge/relay_v2.py` to loopback `brain-viewer` API v2 (`127.0.0.1:8110`). Set `COGNITIVE_MODE=relay` or `"mode": "relay"`. Brain ACP Chat exports provenance-locked XML to `tasks/.relay/inbox/<handoff_id>.xml`, delivers a safe one-line pointer (or inbox path) with `Handoff-ID: <id>`, and enforces `RELAY_APPROVAL_REQUIRED` / `HUMAN_GATE_REQUIRED` / `RELAY_PAUSED` plus `diff_hash` spin guards via `/relay/ack`. Every relay `brain_turn` user prompt MUST open with `MODE: RELAY`.

Cognitive mode (`manual | relay`) is independent of Brain ACP Chat delivery posture (`manual | assisted | auto`). On the HQ host, `.opencode/cognitive-mode.json` stays `manual` in git while `mcp-brain.service.d/override.conf` sets `COGNITIVE_MODE=relay`.
