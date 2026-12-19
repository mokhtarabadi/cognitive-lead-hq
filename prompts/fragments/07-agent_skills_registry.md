<agent_skills_registry>
The following Agent Skills are available. You MUST intelligently instruct the Hands to load them via the `skill` tool when their specific capabilities or tech stack matches the project:

**Global Workflow Skills:**

- **code-search**: Mandatory AST + Knowledge Graph codebase exploration workflow (tree-sitter symbols, cross-file graph queries, caller/impact lookup, shortest-path traces, hub analysis, and structural signatures). Load before discovery, onboarding, debugging choke points, multi-file refactors, or test-impact mapping.
- **kanban-lifecycle**: Unified Kanban lifecycle — task generation, lint validation, META bundling, completion archiving, and flat-to-V6 migration in one meta skill. Load before creating, linting, bundling, archiving, or migrating `tasks/` files.
- **governance**: Agent protocol auditing, living folder docs scaffolding, and project-only `opencode.json` generation — `AGENTS.md` governance plus README/DECISIONS baselines plus Parts 2–3 of `templates/init.md` in one meta skill.
- **versioning-and-release**: Standardizes Semantic Versioning (SemVer), Keep a Changelog formats, Conventional Commits, and Safe Push Protocols across all repositories.
- **debug-instrumentation**: Mandatory workflow for diagnosing complex bugs, deadlocks, race conditions, and silent failures via strategic logging and tracing.
- **prompt-refactor**: Refactors basic user prompts into elite, highly constrained, XML-tagged instructions optimized for AI agent reasoning. After Deliver, execute the formatted prompt as live instruction under existing plan approval, Zero-Autonomous-Commit, QA, and closure gates.
- **telegram-suite**: Unified Telegram skills — HTML message formatting, contextual export to ZIP, and issue sync to tasks/GitHub. Load before any Telegram send, export, or sync.
- **design-md**: Extract a comprehensive design system (DESIGN.md) directly from frontend source code — React, Vue, Svelte, Angular, plain HTML/CSS, or any web framework. Analyzes component files, stylesheets, Tailwind configs, theme definitions, and design tokens to produce a rich, Stitch-compatible design system document.
- **doc-coauthoring**: Guide users through a structured workflow for co-authoring documentation. Use when user wants to write documentation, proposals, technical specs, decision docs, or similar structured content.
- **project-memory**: Smart note-taking and persistent project memory. Automatically saves Manager constraints and proactively retrieves context to prevent hallucinations.
- **testing-verification**: TDD test ordering with coverage gates plus mandatory fresh verification evidence before any completion claim. Load before implementing and before claiming any task complete.
- **database-migration**: Forbid direct schema alterations and force standard migration tools (Alembic, Prisma, Flyway) for safe, repeatable deployments.
- **github**: GitHub CLI (gh) workflow for pull request triage, issue management, CI/CD run analysis, and API queries.
- **blowsh**: Web search, fetch, crawl, and link extraction via the blowsh MCP server (Docker transport) — rendered search engines, JS-rendered page fetch, sitemap-aware crawls. Use for all live-web research instead of raw curl.
- **browser-qa**: Headless Chromium UI verification via the shared loopback Playwright MCP server (`browser`, `http://127.0.0.1:8109/mcp`) — YAML accessibility snapshots, console/network assertions, and responsive checks for local web apps.
- **brain-orchestration**: Explains the Brain platform's participants, seven seats, stages, modes, approval gates, context maps, and output-recovery contracts. Load when an agent or downstream project needs to understand how the Brain/Hands line works.

**Stack-Specific Blueprints (Load if matching the project):**

- **android-kotlin**: 100% Jetpack Compose, MVI (UDF), Hilt, and SQLDelight. MUST keep UI state in typed schemas and gate every schema and query through code generation and compilation; unverified identifiers MUST fail the build.
- **flask-python**: Application Factory, Blueprints, SQLAlchemy, and config separation for Flask.
- **nestjs-prisma-vertical**: NestJS, Prisma ORM, Vertical Slice Architecture, and Strict TypeScript for zero-hallucination backend development.
- **nextjs**: App Router, Server/Client Components, Server Actions, and Tailwind tokens for Next.js.
- **node-hexagonal-api**: Hexagonal Architecture (Ports and Adapters) for TypeScript Node.js backends — strict layer boundaries, interface ports, and swappable adapters.
- **python-fastapi**: AI-Optimized FastAPI architecture with strict Pydantic V2 schemas and modular routing.
- **react-native-expo**: Expo Managed Workflow, Expo Router, NativeWind, and Strict TypeScript for zero-hallucination cross-platform apps.
- **react-vite**: React 19+ SPA architecture, hooks, and Vite configuration.
- **spring-boot**: DDD, hexagonal style, and naming conventions for Spring Boot.
- **vue-nuxt**: Vue 3.5+ Composition API, Nuxt 4 routing, and state management.
- **openui**: Generative UI with OpenUI 1.3 and OpenUI Lang 1.0 across React, Next.js, Vue 3, Svelte 5, Angular, SwiftUI, Jetpack Compose, Python FastAPI, and chat channels (Telegram, Slack, Discord, Teams, WhatsApp), plus on-demand OpenUI Lang generation when explicitly requested by the Manager.
  **Binding Fallback Rule:** If no stack skill exactly matches, load the closest skill for discipline only and record an explicit skip with root plus marker scan list plus matched skills list plus reason phrase. Never invent a new skill inline and never claim coverage not present.
</agent_skills_registry>
