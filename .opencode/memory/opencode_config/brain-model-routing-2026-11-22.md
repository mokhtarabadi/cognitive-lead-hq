---
created_at: "2026-11-22T14:39:21.265443+00:00"
status: active
tags: []
updated_at: "2026-11-22T14:39:21.265471+00:00"
---

# Brain on zen-bridge chat mount with DeepSeek V4.1 Flash (Manager order 2026-11-22)

Every Brain tier runs on the zen-bridge Go chat mount with a single model and max reasoning effort:

- BRAIN_API_BASE=http://127.0.0.1:8081/go/chat
- ~~BRAIN_UPSTREAM_MODE=chat_completions~~ — RETIRED 2026-11-27: the Brain now speaks only the
  Responses API through LiteLLM, so this switch and the chat converter no longer exist.
- BRAIN_MODEL=deepseek-v4.1-flash
- BRAIN_MODEL_LOW=deepseek-v4.1-flash
- BRAIN_MODEL_HIGH=deepseek-v4.1-flash
- BRAIN_REASONING_EFFORT=max
- BRAIN_RISK_ROUTING_ENABLED=true

Smoke test: brain_turn returned SMOKE_OK on deepseek-v4.1-flash via chat_completions mode (status=completed).


Status note (2026-12-08): brain_turn is currently locked by .opencode/cognitive-mode.json = manual; set COGNITIVE_MODE=automatic or mode automatic to re-enable the bridge. This shard is the single brain-model-routing record (the duplicate 2026-10-24 shard was removed).
