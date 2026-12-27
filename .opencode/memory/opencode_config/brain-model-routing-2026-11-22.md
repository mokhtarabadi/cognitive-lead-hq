---
tags: [opencode_config, brain, routing, manual-mode, relay]
---

# Brain model routing uses Responses API (automatic) or Brain Viewer API v2 (relay)

- In `automatic` mode, `mcp-brain-bridge/server.py` speaks the OpenAI Responses API only, via `litellm.responses` against `{api_base}/responses`. The retired `/go/chat` mount and `chat_completions` smoke notes are not current.
- In `relay` mode (`COGNITIVE_MODE=relay` or `"mode": "relay"`), `mcp-brain-bridge/server.py` dispatches immediately after the `manual` lock to the clean-room `mcp-brain-bridge/relay_v2.py` client over loopback `brain-viewer` API v2 (`127.0.0.1:8110`), with zero LiteLLM calls.
- `.opencode/cognitive-mode.json` defaults to `manual`, which locks `brain_turn` with `MODE_LOCKED_MANUAL`. Set `COGNITIVE_MODE=relay` (host systemd drop-in default for Brain ACP Chat) or `COGNITIVE_MODE=automatic` — or update `.opencode/cognitive-mode.json` — to enable `brain_turn`.
