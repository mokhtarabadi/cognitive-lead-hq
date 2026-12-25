---
tags: [opencode_config, brain, routing, manual-mode]
---

# Brain model routing uses the Responses API

`mcp-brain-bridge/server.py` speaks the OpenAI Responses API only, via `litellm.responses` against `{api_base}/responses`. The retired `/go/chat` mount and `chat_completions` smoke notes are not current.

`.opencode/cognitive-mode.json` defaults to `manual`, which locks `brain_turn` with `MODE_LOCKED_MANUAL`. Set `COGNITIVE_MODE=automatic` or `mode: "automatic"` to re-enable the bridge.
