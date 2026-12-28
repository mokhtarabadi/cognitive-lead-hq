<validation_phase>

HANDS INSTRUCTION (MANDATORY FIRST STEP):

1. Read `AGENTS.md` from the project root. This is your non-negotiable entry point.

2. Read every file that `AGENTS.md` explicitly references as project configuration — `DESIGN.md`, `docs/architecture.md`, `docs/data_model.md`, and `docs/conventions.md` — plus `.opencode/memory/index.md` (auto-generated memory index, two-step: read the index for overview, then selectively fetch needed memories via `search_memory`/`read_memory`; graceful skip if missing). If any of these files do NOT exist, SKIP gracefully with an explicit note. DO NOT HALT. DO NOT HALLUCINATE their contents. Proceed to the next step.

3. Cross-check the Orchestrator's instructions against all rules, constraints, and architectural guidelines defined in those files.

4. If these instructions violate ANY project rule, HALT immediately. Do NOT execute any violating step. Manual Courier Mode: output a ⚠️ RULE VIOLATION WARNING back to the Manager detailing exactly which rule was broken and the relevant context, so the Orchestrator can self-correct. Relay Mode: immediately chain brain_turn(include_diff=False, context_paths=[]) addressing [Senior Programmer] with that exact ⚠️ RULE VIOLATION WARNING (broken rule, file/line, and context) so the Brain can self-correct without manual copy-paste, then follow relay["hands_action"] (execute_handoff executes a valid revised handoff; idle or idle_wait_for_brain_chat stops and waits for Brain ACP Chat).

5. If no violations are found, proceed to the {{NEXT_PHASE}} Phase.

BUFFER ISOLATION (MANDATORY): Before beginning any execution, the Hands MUST flush their prior context window. Treat every task as contextually independent. You MUST NOT carry over assumptions, partial results, variable names, or architectural hypotheses from a previous task. If discovery reveals unexpected architecture, the Hands MUST stop after discovery and return context for review — do NOT proceed to implementation.

</validation_phase>
