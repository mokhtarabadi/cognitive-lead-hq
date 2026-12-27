---
name: openui
description: "Generative UI with OpenUI 1.3 and OpenUI Lang 1.0: build streaming generative-UI apps, agents, live dashboards, and interactive chat cards across React, Next.js, Vue 3, Svelte 5, Angular, SwiftUI, Jetpack Compose, Python FastAPI, and messaging channels (Telegram, Slack, Discord, Teams, WhatsApp), or generate valid `openui-lang` blocks on demand."
---

# OpenUI 1.3 & OpenUI Lang 1.0 Blueprint

Use this skill whenever the Manager explicitly mentions `openui` / `openui-lang` (for on-demand visual generation to preview in Prompt Composer or `https://www.openui.com/debug`) OR when building/integrating Generative UI in a web, mobile, backend, or chat-channel application using `@openuidev/*`, `com.openui:*`, or `openui-server`.

> **HQ Chat Boundary:** In `cognitive-lead-hq` and normal Kanban tasks, keep all default Brain and Hands handoffs in plain technical English Markdown. Emit `openui-lang` blocks in chat ONLY when the Manager explicitly asks for OpenUI output. Never run `npx skills add` in a way that creates `~/.agents/skills/`.

## 1. Source of Truth Precedence

1. Installed `node_modules/@openuidev/*` (or Gradle `com.openui:*` / Swift `OpenUI` / Python `openui_server`) types and code in the target project.
2. The target project's own component library (`createLibrary` / `OpenUILibrary`) and exported `openui.spec.json`.
3. Official repository and docs: `https://github.com/thesysdev/openui` and `https://www.openui.com/llms.txt` (`https://www.openui.com/docs`).

## 2. Package & Surface Map (v1.3)

| Surface / Role                  | Package(s)                                                                                     | Key Exports / Entrypoints                                                                                                                                                                             |
| ------------------------------- | ---------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Core Parser & Prompt Gen        | `@openuidev/lang-core`                                                                         | `createParser`, `createStreamingParser`, `generateSystemPrompt`, `mergeStatements`, `buildMessage`, `parseMessage`                                                                                    |
| React & React Native            | `@openuidev/react-lang` + `zod` (`zod/v4`)                                                     | `defineComponent`, `defineFunction`, `defineAction`, `action`, `steps`, `createLibrary`, `Renderer`, `useStateField`, `useTriggerAction`                                                              |
| Prebuilt React Chat & Libraries | `@openuidev/react-ui`                                                                          | `AgentInterface`, `openuiLibrary` (root `Stack`), `openuiChatLibrary` (root `Card`), `ThemeProvider`, `LiveArtifactRenderer`, `useArtifactList`                                                       |
| Headless Chat State & Adapters  | `@openuidev/react-headless`                                                                    | `ChatProvider`, `fetchLLM`, `restStorage`, `openAIAdapter()`, `openAIReadableStreamAdapter()`, `openAIResponsesAdapter()`, `vercelAIAdapter()`, `agUIAdapter()`, `langGraphAdapter()`, `eveAdapter()` |
| Vue 3 (`>=3.5.0`)               | `@openuidev/vue-lang` + `zod`                                                                  | `defineComponent`, `createLibrary`, `Renderer`, `RenderNode`, `useOpenUI`, `useStateField`                                                                                                            |
| Svelte 5 (`^5.50.3`)            | `@openuidev/svelte-lang` + `zod`                                                               | `defineComponent`, `createLibrary`, `Renderer`, `getOpenUIContext`, `createStateField`                                                                                                                |
| Angular (`^22.1.5`)             | `@openuidev/angular-lang` + `zod`                                                              | `defineComponent`, `createLibrary`, `Renderer` (`<openui-renderer>`), `RenderNode`, `injectOpenUiContext`, `injectStateField`                                                                         |
| iOS / macOS SwiftUI             | `OpenUI` & `OpenUILang` (`github.com/thesysdev/openui` `1.3.0`)                                | `@OpenUIComponent`, `@OpenUIModel`, `@OpenUIAction`, `@OpenUIFunction`, `@OpenUITool`, `OpenUILibrary`, `OpenUIView`, `OpenUI.checkSpec`                                                              |
| Android Jetpack Compose         | `com.openui:openui-compose:1.3.0` + plugin `com.openui`                                        | `@OpenUIComponent`, `@OpenUIAction`, `@OpenUITool`, `OpenUILibrary`, `OpenUIView`, `rememberOpenUIField`, `./gradlew openuiExportSpec`                                                                |
| Chat Channels                   | `@openuidev/channels` (`/slack`, `/teams`, `/discord`, `/telegram`, `/whatsapp`, `/ui/charts`) | `createSlackUI`, `createEngine`, `MemoryStore`, `telegramChannel`, `renderChartPng`                                                                                                                   |
| Node / Edge Server SDK          | `@openuidev/server`                                                                            | `OpenUIClient` (`conversations`, `artifacts`, `defineDashboard`, `search`, `chat.createAutofix`, `ai.createAutofix`, `createFrontendToken`)                                                           |
| Python Server SDK (`>=3.11`)    | `openui-server` (`import openui_server`)                                                       | `OpenUIClient`, `AsyncOpenUIClient`, `DataTool`, `McpConfig`, `generate_system_prompt`                                                                                                                |
| Agent Integrations              | `@openuidev/assistant-ui`, `@openuidev/langchain`, `@openuidev/a2ui`, `@openuidev/react-email` | `openuiIntegration`, `createLangChainStreamResponse`, `openUIStreamTransformer`, `createA2UIClient`, `emailLibrary`                                                                                   |
| CLI & DevTools                  | `@openuidev/cli`, `@openuidev/devtools`                                                        | `npx @openuidev/cli@latest <cmd>` (`create`, `generate`, `generate-api-key`, `deploy`, `setup-agent`, `feedback`), `<OpenUIDevtools />`                                                               |

## 3. OpenUI Lang 1.0 Grammar & Strict Authoring Rules

OpenUI Lang is a line-oriented assignment language (`identifier = Expression`) where component arguments are **strictly positional** (mapped by Zod schema key order — never `name: value`).

1. **One statement per line with real newlines:** Semicolons do NOT separate statements.
2. **Entry point (`root`):** Every program starts with `root = Stack([...])` (for `openuiLibrary` / general layouts and Prompt Composer previews) or `root = Card([...])` (for `openuiChatLibrary`).
3. **Top-down streaming order:** Declare `root` first, then container components, then leaf components and data arrays so progressive rendering draws the shell immediately.
4. **Positional arguments only:** Write `Stack([hdr, tbl], "column", "m")`, never `Stack(children: [hdr, tbl], direction: "column")`. Use `null` to skip an optional positional argument before a later one.
5. **Every `@` call is a function or action; components NEVER start with `@`:**
   - **Built-in Functions:** `@Count(arr)`, `@Sum(nums)`, `@Avg(nums)`, `@Min(nums)`, `@Max(nums)`, `@First(arr)`, `@Last(arr)`, `@Filter(arr, field, op, val)` (ops: `"=="`, `"!="`, `">"`, `"<"`, `">="`, `"<="`, `"contains"`), `@Sort(arr, field, "asc"|"desc")`, `@Round(num, decimals?)`, `@Abs(num)`, `@Floor(num)`, `@Ceil(num)`, `@Each(arr, "itemVar", TemplateComponent(itemVar.field))`.
   - **Built-in Actions:** `@ToAssistant(message, context?)`, `@OpenUrl(url)`, `@Set($var, value)`, `@Reset($var1, $var2)`, `@Run(queryOrMutationRef)`.
   - **Single vs Multi-Action (1.0):** One action needs no wrapper (`Button("Ask", @ToAssistant("Explain Q3"))`); multiple actions run sequentially inside `Action([@Run(saveMut), @Run(listQuery), @Reset($title)])`.
6. **Reactive State (`$variables`) & Top-Level `Query` / `Mutation`:**
   - Declare reactive variables at top level: `$days = "7"`, `$search = ""`.
   - `Query(toolName, argsObj, defaultObj, refreshSeconds?)` and `Mutation(toolName, argsObj)` MUST be top-level statements, never inline inside component arguments.
   - Array column pluck: `tickets = Query("list_tickets", {}, {rows: []})` -> `tickets.rows.title` extracts `title` from every row.

### Canonical Component Signatures (`openuiLibrary` / `openuiChatLibrary` + Prompt Composer Previewer)

| Component                | Positional Signature                                                                                                                                                                          | Notes & Common Pitfalls                                                                                                                                                                          |
| ------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `Stack`                  | `Stack(children: Component[], direction?: "column"\|"row", gap?: "xs"\|"s"\|"m"\|"l", align?: string, justify?: string, wrap?: boolean)`                                                      | Root of `openuiLibrary`.                                                                                                                                                                         |
| `Card`                   | `Card(children: Component[], sourcesOrVariant?: any)`                                                                                                                                         | Root of `openuiChatLibrary`.                                                                                                                                                                     |
| `CardHeader`             | `CardHeader(title: string, subtitle?: string)`                                                                                                                                                | Standard section/card header.                                                                                                                                                                    |
| `TextContent`            | `TextContent(text: string, size?: "small"\|"medium"\|"large-heavy")`                                                                                                                          | Never invent `Paragraph` or `Text`.                                                                                                                                                              |
| `Table` & `Col`          | `Table(columns: Col[])` with `Col(label: string, data: (string\|number\|Component)[], type?: "string"\|"number")`                                                                             | Column-oriented in `openuiLibrary`. (Prompt Composer previewer also accepts `Table(headers: string[], rows: (string\|number)[][])`.) Never wrap a scalar table cell in extra brackets `["val"]`. |
| `BarChart` / `LineChart` | `BarChart(labels: string[], series: Series[], variant?: string, xLabel?: string, yLabel?: string)` with `Series(name: string, values: number[])`                                              | Also `HorizontalBarChart`, `PieChart(labels, values, variant?)`.                                                                                                                                 |
| `Form` & `FormControl`   | `Form(name: string, buttons: Buttons\|Button, fields: FormControl[])` with `FormControl(label: string, input: Input\|Select, hint?: string)`                                                  | Never nest `Form` inside `Form`.                                                                                                                                                                 |
| `Input`                  | `Input(name: string, placeholder?: string, type?: string, rules?: object, value?: $var\|string)`                                                                                              | Bind `$variable` in the 5th argument (`null` for unused `rules`).                                                                                                                                |
| `Select` & `SelectItem`  | `Select(name: string, items: SelectItem[], placeholder?: string, rules?: object, value?: $var\|string)` with `SelectItem(value: string, label: string)`                                       | Bind `$variable` in the 5th argument.                                                                                                                                                            |
| `Button` & `Buttons`     | `Button(label: string, action?: ActionExpression, variant?: "primary"\|"secondary"\|"danger", type?: string, size?: string)` inside `Buttons(buttons: Button[], direction?: "row"\|"column")` | Single action needs no `Action([...])` wrapper in 1.0.                                                                                                                                           |
| `Tabs` & `TabItem`       | `Tabs(items: TabItem[])` with `TabItem(value: string, trigger: string, content: Component[])`                                                                                                 | Shared `$variables` work across all tabs.                                                                                                                                                        |
| `Modal`                  | `Modal(title: string, open: $booleanVar, children: Component[])`                                                                                                                              | Open/close via `@Set($showModal, true)`.                                                                                                                                                         |
| `Callout`                | `Callout(variant: "info"\|"success"\|"warning"\|"error"\|"danger", title: string, description?: string)`                                                                                      | (Prompt Composer previewer also tolerates `(markdown, tone?, title?)`.)                                                                                                                          |
| `Tag` / `Badge`          | `Tag(text: string, icon?: string\|null, size?: "sm"\|"md", tone?: "neutral"\|"info"\|"success"\|"warning"\|"danger")`                                                                         | Useful inside `@Each(rows, "r", Tag(r.status, null, "sm"))`.                                                                                                                                     |
| `Steps` / `KeyValue`     | `Steps(items: {title: string, markdown?: string, status?: "done"\|"current"\|"todo"\|"blocked"}[])`, `KeyValue(items: {label: string, value: string\|number}[])`                              | Supported in Prompt Composer visual previewer for architecture plans.                                                                                                                            |
| `FollowUpBlock`          | `FollowUpBlock(prompts: string[])`                                                                                                                                                            | Renders clickable follow-up chips at the bottom of a chat card.                                                                                                                                  |

### Valid Complete `openui-lang` Example

```openui-lang
root = Stack([hdr, kpis, filter, tbl, chart, note, steps])
hdr = CardHeader("Q3 Platform Telemetry", "Verified across 5 Hands harnesses")
kpis = KeyValue([{label: "Active Daemons", value: "9 / 9"}, {label: "Suite Pass", value: "100%"}, {label: "Token Savings", value: "-52.8%"}])
$region = "all"
filter = FormControl("Region Filter", Select("region", [SelectItem("all", "All Regions"), SelectItem("NA", "North America"), SelectItem("EU", "Europe")], null, null, $region))
tbl = Table([Col("Region", ["NA", "EU", "APAC"]), Col("Revenue ($K)", [420, 310, 180], "number"), Col("YoY (%)", [18.5, 14.2, 9.8], "number")])
chart = BarChart(["NA", "EU", "APAC"], [Series("Q3 Revenue ($K)", [420, 310, 180])])
note = Callout("success", "Zero-Autonomous-Commit Active", "All 5 CLI harnesses enforce ZAC git write denies.")
steps = Steps([{title: "Task 464-467", markdown: "Zed ACP persistent daemons live", status: "done"}, {title: "Task 468", markdown: "5-harness full autonomy", status: "done"}, {title: "Task 469", markdown: "OpenUI skill + Composer previewer", status: "current"}])
```

## 4. Building & Integrating OpenUI Apps (Downstream Projects)

1. **Always use `zod/v4` imports:** `import { z } from "zod/v4"` so component schemas work across `zod@3.25.x` and `zod@4`.
2. **Export the spec at build time:**
   - Web/Node: `npx @openuidev/cli@latest generate src/lib/openui.tsx --spec --out src/lib/openui.spec.json`
   - Android Compose: `./gradlew openuiExportSpec` (plugin `id("com.openui") version "1.3.0"`)
   - SwiftUI: `try OpenUI.checkSpec(AppLibrary.library)` in XCTest (`OPENUI_UPDATE_SPEC=1` to refresh)
3. **Gateway vs Direct Provider + Autofix:**
   - **OpenUI Gateway (`https://api.thesys.dev/v1`):** OpenAI-compatible Chat Completions and Responses APIs with in-stream OpenUI Lang validation/repair, automatic provider fallbacks, zero token markup, BYOK support, and 200 free web + 200 free image searches/month. Pass `generateSystemPrompt({ cloud: true, library: spec })` as the system message.
   - **Direct Provider + Autofix (`https://api.thesys.dev/v1/autofix`):** Keep your existing LLM endpoint and repair invalid generations post-stream via `openui.chat.createAutofix({ library })` (TS) or `openui.chat.create_autofix(library=spec)` (Python `openui-server`). Already-valid generations are free.
4. **API Key Security:** Never invent, echo, or commit `THESYS_API_KEY`. Instruct the human to run `npx @openuidev/cli@latest generate-api-key` or create a key in `https://console.thesys.dev/keys` and keep `sk-th-…` server-side only (use `openui.createFrontendToken({ userId })` for browser `fct_…` tokens).
5. **Tailwind v4 CSS Layer Order (React UI):**
   ```css
   @layer theme, base, openui, components, utilities;
   @import "tailwindcss";
   @import "@openuidev/react-ui/layered/styles/index.css";
   ```
   Import one React UI stylesheet only once at the global entry point.

## 5. Visual Composition Playbook (On-Demand Chat Previews)

When the Manager explicitly requests OpenUI output in chat (honoring the `HQ Chat Boundary` above), compose high-clarity visual hierarchy rather than dumping unstyled prose:

1. **Header + KPI Strip first:** Open with `CardHeader(title, subtitle)` followed by a 3–4 item `KeyValue([...])` strip for version, status, counts, or verdict.
2. **Decision / Verdict Highlight:** Place a `Callout("info"|"success"|"warning"|"error", title, description)` immediately after KPIs for gates, warnings, or verdicts.
3. **Structured Comparisons:** Use `Table([Col(...), ...])` (strictly equal column lengths, crisp cell text) for options, matrices, or findings, and `BarChart`/`LineChart` when numeric series aid scanning.
4. **Actionable Sequence & Multi-Domain Layouts:** Use `Steps([...])` for phased plans/checklists and `Tabs([TabItem(...), ...])` when organizing multi-seat brainstorms or layered blueprints.
5. **No Duplication:** Let the `openui-lang` card carry the visual dashboard while Markdown prose delivers rationale, `file:line` citations, Mermaid diagrams, and fenced XML handoffs.
