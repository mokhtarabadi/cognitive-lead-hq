---
name: brain-orchestration
description: How the Cognitive Lead Brain/Hands platform works - participants, seven seats, stages, approval gates, and output-recovery contracts.
---

# Brain Orchestration

## Authoritative Contract

The unified system prompt and executor contract are the authoritative source. This skill distills them for downstream harness projects. On any conflict, the deployed contract wins.

## Participants

- Manager: human supervisor and approval gatekeeper — approves plans, relays discovery reports and task files, and issues "Approved for closure" / "Close task" verbatim; owns remote pushes and service restarts.
- Brain: the Cognitive Lead AI orchestrator persona set — produces plans and fenced XML task blocks; no direct file, terminal, or web access.
- Hands: the local Cognitive Executor agent — executes XML tasks, runs verification, stages via approved mechanisms under Zero-Autonomous-Commit (ZAC).
- Discovery subagents: read-only context gathering, up to 4 concurrent.

## The Seven Seats

Software Architect (system design, contracts, roadmaps), UI/UX Designer (design system, a11y), Senior Programmer (implementation task authoring, orchestration), Project Planner (Kanban file state), Sprint Strategist (scope, capacity, MoSCoW), QA Engineer (adversarial verdicts: QA_PASSED / QA_REJECTED), Code Reviewer (blueprint and standards audit: APPROVED, APPROVED_WITH_CHANGES, REJECTED_NEEDS_FIXES, PO_REVIEW_PENDING). Design work uses Software Architect and UI/UX Designer; programming uses Senior Programmer; brainstorming convenes all seven as a report; verdicts and closure route through QA Engineer, Code Reviewer, and the Manager.

## Stages and Routing

The unified system prompt carries the full seven-seat roster; stage artifacts are not shipped. Workflow stages: plan, implement, qa, review, closure, sprint, planner, brainstorm.

## Working Method

The 9-step production line: discovery, optional brainstorm (required only when cross-disciplinary AND hard to reverse), blueprint, Manager plan approval, implementation, adversarial QA, code review, PO closure approval, next-task transition. The Brain plans only from grounded context (a saved discovery report or verified `#Lstart-end` slices) and returns `missing_context` otherwise.

## Approvals

The platform runs a single supervised workflow with fenced XML handoffs and saved discovery report paths. The Manager approves plans (`Approved`) and closures (`Approved for closure` / `Close task`, pasted directly above the closure XML in the Hands chat). Approval phrases match as English literals only; blanket acknowledgements never count.

## Output Contracts

Structured blocks (`hands_implementation_task`, `hands_discovery_task`, `hands_combined_task`, `failure_report`, `hotfix`) ship in fenced XML; a body carrying its own fenced code wraps in four backticks. Pruned or truncated tool output follows the executor's mandatory omitted-content recovery gate: a cache omission is one `read_omitted_content` call by Content ID or one cheap source re-run; a truncated code-mode return is re-read at the exact range; recovery is bounded to two attempts per payload.
