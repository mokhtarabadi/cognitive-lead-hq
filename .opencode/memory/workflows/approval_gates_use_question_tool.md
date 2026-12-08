---
created_at: '2026-12-08T06:26:45.570183+00:00'
status: active
tags: []
updated_at: '2026-12-08T06:26:45.570204+00:00'
---

# Approval gates must use the question tool (Manager standing rule 2026-09-27)

Whenever the cognitive executor needs Manager approval — after presenting a plan, after the Code Reviewer accepts code (PO_REVIEW_PENDING relay), or at any other approval gate — it MUST ask through the question tool (blocking options), never through plain prose. Reason: a prose question can be rolled past by an auto-continue loop instead of answered. This holds in automatic / OpenCode-direct approval gates; Manual AI Studio Courier Mode collects Approved / Approved for closure / Close task in external web chat instead of the question tool. Only hard blockers (missing credentials, Clarification Halt) may use prose. Blanket acknowledgements (ok/yes/looks good/emoji) never count as approval at any gate.
