---
tags: [opencode_config, brain, routing, manual-mode, relay]
---

# Brain model routing uses Brain ACP Chat Relay

- Legacy LiteLLM `automatic` mode and `litellm.responses` are retired in `v10.0.0`. They are not a live Brain transport.
- In `relay` mode (`COGNITIVE_MODE=relay` or `"mode": "relay"`), `mcp-brain-bridge/server.py` dispatches to the clean-room `mcp-brain-bridge/relay_v2.py` client over loopback Brain ACP Chat Relay (`127.0.0.1:8110`), with zero LiteLLM calls.
- `.opencode/cognitive-mode.json` defaults to `manual`, which locks `brain_turn` with `MODE_LOCKED_MANUAL`. Set `COGNITIVE_MODE=relay` (host systemd drop-in default for Brain ACP Chat) or update a downstream `.opencode/cognitive-mode.json` to `relay` to enable `brain_turn`. Legacy `automatic` fails closed to `manual`.
