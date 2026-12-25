---
tags: [workflows, brain, modes]
---

# Brain calls and the cognitive mode switch

The code-backed switch is `.opencode/cognitive-mode.json`, with `COGNITIVE_MODE` as the environment override.

`manual` mode locks `brain_turn` with `MODE_LOCKED_MANUAL`. External Brain courier handoffs use `system-prompt.manual.md`. Closure approval is the standalone Hands-chat literal defined by the manual courier protocol.

`automatic` mode invokes `brain_turn` directly. Every `brain_turn` user prompt MUST open with one mode line:

- `MODE: AUTOMATIC (autopilot locked)` expects bare unfenced XML.
- `MODE: MANUAL (supervised approvals)` is the supervised automatic header. The Hands still chains QA and review turns, and the Manager answers approval prompts only.

Manual courier mode does not call `brain_turn` at all.
