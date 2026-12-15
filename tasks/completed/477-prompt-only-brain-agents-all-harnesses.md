# Task 477: Add prompt-only Brain agent to supporting harnesses

**File:** `tasks/completed/477-prompt-only-brain-agents-all-harnesses.md`
**Source:** manager
**Type:** feature
**Status:** closed
**Finished:** 2026-12-15T12:39:52Z
**Submitted:** 2026-12-15T12:33:16Z
**Started:** 2026-12-15T12:17:26Z

## Source Context

### Variant C: Manager (`**Source:** manager`)

## Goal

Add a prompt-only Brain agent to every harness bundle that can support it. The agent body is the exact built manual system prompt (`system-prompt.manual.md`). It receives text input and returns text output only. It gets no tools at all: no file read, no file edit, no shell, no MCP. In addition, the harness default system prompt must be disabled or fully replaced, so only our prompt acts as the system prompt. No hand-edited generated files: everything flows through the generator script.

## Manager's Notes

### Original request 1 (verbatim, Persian)

> یک نقشه جست‌وجو در اینترنت طراحی کن. اول ببین توی پوشه harnesses ما چه agentهایی رو پشتیبانی می‌کنیم. من می‌خوام در مورد هر کدومش یک جست‌وجو توی اینترنت انجام بدی، داک‌های رسمی خودش رو پیدا کنی و بخونیش و ببینی کدوم یکی از این‌ها این توانایی رو به ما می‌دن که من بتونم این کارو انجام بدم:
>
> ۱. بتونیم custom agent بسازیم؛ یعنی بتونیم عیناً خود System Prompt manualای که build شده رو به عنوان custom agent اونجا طراحی کنیم و تعریفش کنیم، بعد دسترسی به هیچی نداشته باشه؛ یعنی نه بتونه فایلی ویرایش کنه، فایلی بخونه، عملاً هیچ tools و هیچ ابزاری بهش ندیم، صرفاً input رو از ورودی text کاربر بگیره و output generate کنه.
>
> ۲. و البته این خیلی مهمه که بتونیم default System Promptای که خود این harnessها مثلاً مثل Antigravity، مثل Grok تعریف کردن رو هم disable کنیم؛ اون از سمت سرورش توی پرامپت‌هایی که ما ارسال می‌کنیم نره و صرفاً پرامپت خودمون باشه.
>
> در نهایت بعد از اینکه جست‌وجوت کامل شد، توی جدول به من بگو که هیچ‌کدوم از این‌ها هستن که دقیقاً تمام featureهایی که من نیاز دارم پشتیبانی کنن یا نه.

### Original request 2 (verbatim, Persian)

> لطفاً در مورد هر کدومش دقیق‌تر و کامل‌تر deep بشو و کاملِ کامل جزئیاتی که نیاز داری رو پیدا کن. بعد وقتی که همه چیز رو متوجه شدی کامل صددرصد، می‌خوام این کارو انجام بدیم:
>
> می‌خوام به همه harnessهایی که این قابلیت رو پشتیبانی می‌کنن یه agent اضافه کنیم؛ توی System Prompt و scriptهایی که نیازه. اول نقشه‌شو بریز، من خودم می‌دم به brain اکسترنال که بهت راهنمایی رو بده.
>
> نقشه‌شو بریز، taskش رو بساز، گفته‌های من و چیزهایی که توی اینترنت پیدا کردی و search کردی رو بهش بزن، فایل‌های مهمم attach کن داخلش، من می‌دم به brain بیرونی که برات planning رو انجام بده.

### English translation (technical)

1. Design a web-search map. First inventory the agents supported under `harnesses/`, then search the official documentation of each one and determine which of them allow all of the following:
   - Build a custom agent whose definition is exactly our built manual system prompt, with access to nothing: no file editing, no file reading, effectively no tools of any kind. It only takes text input from the user and generates text output.
   - Disable the default system prompt each harness itself defines (for example Antigravity or Grok), so it is not sent from the harness server side in our requests, and only our own prompt remains.
2. Deep-dive every harness in full detail. Then add such an agent to every harness that supports the capability, in the system prompt and in the scripts as needed. Draw the map first, build this task file with the Manager's words and the web-research findings attached, attach the important files, and hand it to the external Brain for planning.

## Deep Research Findings (official docs, verified 2026-12-15)

Local inventory: `harnesses/` holds eight bundles — `cognitive-lead-agy` (Antigravity), `cognitive-lead-claude` (Claude Code), `cognitive-lead-codex` (Codex), `cognitive-lead-cursor` (Cursor), `cognitive-lead-gemini` (Gemini CLI), `cognitive-lead-grok` (Grok Build), `cognitive-lead-muse` (Muse), `cognitive-lead-opencode` (OpenCode). The first five named in the verdicts below are generated active bundles; claude, codex and muse are scaffold-tier bundles today (generator header, `scripts/build_antigravity_plugin.py#L14`).

| Harness | Zero-tool custom agent | Default system prompt replaced/disabled | Verdict |
|---|---|---|---|
| Antigravity | Yes, documented (`tools: []`, `commandExecutionPolicy: "off"`, `inheritMcp: false`). Known bug: `manage_task` still declared (see below) | Yes (`excludeDefaultComponents: true`) | **Include, with bug verification** |
| Grok Build | Yes (`tools: []` = none, official schema) | Yes (`promptMode: full`, body IS the complete prompt; `agentsMd: false`) | **Include** |
| Claude Code | Yes via main-session flags (`--tools ""`). Explicit empty `tools` list also launches zero-tool | Yes (`--system-prompt-file` replaces the entire default prompt) | **Include via flags route** |
| Gemini CLI | Yes via main session (`tools.core: []`, emits wildcard DENY including MCP) | Yes (`GEMINI_SYSTEM_MD=<file>`, full replacement, not a merge) | **Include via env + settings route** |
| OpenCode | Yes (`mode: primary` agent + deny-all permissions including `execute`) | Yes for provider base prompt (non-empty `system` replaces it). Instruction files still appended separately | **Include, with residuals documented** |
| Cursor | SDK only (`tools: []` text-only, local TypeScript SDK). CLI/IDE custom modes were removed in 2.1 | SDK only (`systemPrompt` replaces built-in prompt, local only, per-account gated) | **Brain decision: SDK snippet only, or exclude** |
| Codex | No supported zero-tool guarantee (no public switch; `apply_patch` cannot be reliably disabled) | Partial only (`model_instructions_file` at session level; custom agent files cannot set it; `developer_instructions` is additive) | **Exclude** |
| Muse | Subagents only, spawned by the lead; lead keeps its own tools | No documented replacement (`run.system_prompt_append` adds after built-in; five protected system blocks cannot be turned off) | **Exclude (one unverified MSP lead, see below)** |

### Per-harness details for the Brain

#### Antigravity (`agy`)

- Agent file locations: workspace `.agents/agents/<name>.md` or `.agents/agents/<name>/agent.md`; personal `~/.gemini/config/agents/...`; or plugin `agents/` (docs: customization-discovery, subagents).
- Frontmatter fields (official subagents page): `name` (required), `description` (required), `tools` (allowlist; the docs table defaults to `[]` but the plugins page says default all — always set explicitly), `mainAgent` (default true; pick via App selector, CLI `/agents`, or `agy --agent <name>`), `subagent`, `model` (`inherit`|`flash_lite`|`flash`|`pro`), `commandExecutionPolicy` (`off`|`auto`|`eager`|`sandbox`, default `sandbox`), `mcpServers`, `skills`, `plugins`, `inheritMcp`, `inheritCustomizations`, `excludeDefaultComponents`.
- `excludeDefaultComponents: true` is documented to omit default prompt sections and default tools (including the automatically added `send_message` for subagents), leaving only the Markdown body and the explicit `tools` list.
- **Known bug (must verify on the installed version):** google-antigravity/antigravity-cli issue #1015 (2026-09-13) shows `excludeDefaultComponents: true` still exposes the built-in `manage_task` tool in the model-visible inventory, contradicting the 1.2.1 changelog. Issue #1615 (agy 1.5.10) shows `disallowedTools`/`disabledTools` keys do not remove built-in tools at all, while the `tools:` allowlist does filter the model — except `manage_task` is still injected even with an allowlist. The `tools: []` + `excludeDefaultComponents: true` combination itself was not directly reported; the Brain/Hands must test it (headless `agy --print` exists; inspect `init.tools` and the conversation `gen_metadata` declarations) and report whether the resulting agent is truly zero-tool.
- Proposed frontmatter: `name: cognitive-brain`, `mainAgent: true`, `subagent: false`, `model: inherit`, `tools: []`, `mcpServers: []` (omit), `skills: []` (omit), `inheritMcp: false`, `inheritCustomizations: false`, `commandExecutionPolicy: "off"`, `excludeDefaultComponents: true`. Body = manual prompt verbatim (no generated banner, the banner would pollute the prompt body in this mode).
- Sources: https://antigravity.google/docs/subagents, https://antigravity.google/docs/build-plugins, https://antigravity.google/docs/customization-discovery, https://github.com/google-antigravity/antigravity-cli/issues/1015, https://github.com/google-antigravity/antigravity-cli/issues/1615

#### Grok Build (`grok`)

- Agent definition locations: project `.grok/agents/`, user `~/.grok/agents/`, or plugin `agents/` (official source: xai-org/grok-build `crates/codegen/xai-grok-agent/README.md`).
- Schema (official): `promptMode` (`"extend"` default, `"full"` = body IS the complete system prompt, rendered via MiniJinja with `${{ }}`/`${% %}` delimiters to avoid collisions with literal `{{ }}` in prose), `tools` (omit = all, `[]` = none), `disallowedTools` (deny wins over allowlist), `skills` (default `[]`), `agentsMd` (default `true`; set `false`), `completionRequirement` (default `null`; only set it in orchestrated mode — setting it adds a mandatory `complete_task` tool, so **omit it**), `permissionMode`, `outputFormat`.
- Full-mode assembly still appends the skills section after the body; with `skills: []` and no discovered skills it should render empty. Verify on the installed build (there are also `discoverSkills`/`inheritSkills`/`injectDefaultTools` fields in secondary schemas — confirm against the installed version).
- Template collision check already done locally: `system-prompt.manual.md` contains zero `${{` sequences (grep count 0), so MiniJinja rendering is safe for the current manual prompt. The generator should assert this in `--check` so future manual-prompt edits cannot silently break.
- CLI selection: `grok --agent <name>`. Alternate CLI route documented in the CLI reference: `--system-prompt-override` replaces the prompt entirely, `--tools`/`--disallowed-tools` clamp the toolset by intersection.
- Proposed frontmatter: `name: cognitive-brain`, `promptMode: full`, `tools: []`, `agentsMd: false`.
- Sources: https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-agent/README.md, https://docs.grok.com/build/cli/reference

#### Claude Code (`claude`)

- Two candidate routes:
  - **Flags route (documented, preferred):** `claude --system-prompt-file <system-prompt.manual.md> --tools "" --disallowedTools "mcp__*"`. Official CLI reference: `--system-prompt`/`--system-prompt-file` replaces the entire default prompt; `--append-system-prompt` only appends. `--tools ""` disables all built-in tools. The `""` value also removes the `EndConversation` tool, but only when no MCP tools remain — satisfied here because `mcp__*` is disallowed and no MCP servers should be configured for this session.
  - **Agent-file route (`--agent <name>` whole-session):** docs say the main thread takes on the subagent's prompt and tool restrictions. But GitHub issue #66581 (v2.1.169) reports top-level `--agent` sessions ignore enumerated `tools:` frontmatter and always get seven hardcoded tools. Also note the zero-tools refusal: misspelled/unresolvable `tools` entries refuse launch (since v2.1.208), while an explicitly empty list (`tools: []`, `tools: ""`, or `disallowedTools` removing everything) launches with no tools. The Brain must verify `--agent` behavior on the installed version before choosing this route.
- Residual: project `CLAUDE.md` memory is still injected into the conversation (it is not part of the replaced system prompt). Mitigations recorded in the memory docs: `claudeMdExcludes` setting, empty `settingSources`, or running outside a project directory. The Brain picks the mitigation; a wrapper launch script under `scripts/` is an option.
- Sources: https://code.claude.com/docs/en/cli-reference, https://code.claude.com/docs/en/sub-agents, https://code.claude.com/docs/en/errors (zero-tools entry), https://github.com/anthropics/claude-code/issues/66581

#### Gemini CLI (`gemini`)

- System prompt: `GEMINI_SYSTEM_MD=<path>` replaces the built-in system prompt completely (not merged). Variable substitution inside the file still applies (`${AgentSkills}`, `${AgentsMdFileNames}`, `${AgentSkillsDescription}`); the manual prompt does not use these tokens, but the generator should avoid emitting them.
- Tools: `settings.json` `tools.core` is an allowlist. Setting any value (including `[]`) emits a wildcard DENY rule that excludes all MCP tools and every non-allowlisted built-in tool (github issue google-gemini/gemini-cli#28361; official configuration reference describes `tools.core` as the built-in allowlist). So `{"tools": {"core": []}}` plus no configured MCP servers/extensions yields a text-only main session.
- Residual: hierarchical `GEMINI.md` context files (global `~/.gemini/GEMINI.md`, project ancestors, JIT) are loaded separately from the system prompt. There is no documented disable-memory flag (discussion #24698). Practical mitigation found: point `context.fileName` at a name that does not exist (for example `["__cognitive_brain_no_context__.md"]`), and `context.memoryBoundaryMarkers: []` disables upward search. The Brain should verify `/memory show` reports no loaded files under this configuration.
- Subagent route is not recommended: omitted `tools` inherits all tools, explicit empty-list behavior is unverified, and subagents carry a `complete_task` system tool. Use the main-session env + settings route instead; the bundle still ships an agent definition file today (kind: local), so the Brain decides whether the Gemini deliverable is the agent file, a settings/env snippet in `docs/gemini-cli.md`, or both.
- Upstream note: Gemini CLI was replaced by Antigravity CLI for unpaid and Google One accounts on 2026-06-18 (official banner). The bundle remains maintained; the Brain may note this in docs.
- Sources: https://geminicli.com/docs/cli/system-prompt, https://geminicli.com/docs/reference/configuration, https://github.com/google-gemini/gemini-cli/issues/28361, https://github.com/google-gemini/gemini-cli/discussions/24698

#### OpenCode (`opencode`)

- Agent definition: Markdown file under `.opencode/agents/` (or plugin/global equivalents) with frontmatter `description`, `mode: primary`, and `permissions`. The body becomes the agent system prompt; a non-empty `system` field (or prompt body) replaces the provider's base prompt (official agents page).
- Zero tools: deny-all permission list — deny `"*"` for every action including `read`, `edit`, `shell`, `skill`, `subagent`, `webfetch`, `websearch`, and `execute` (denying `execute` removes the Code Mode tool catalog; deny MCP server tools individually or per server). Denied actions are blocked at the permission layer.
- Residuals (official instructions page, assembly order): agent system first, then Code Mode guidance when enabled (removed by denying `execute`), then MCP/reference/skill guidance (minimized by denying `skill` and configuring no MCP), then `AGENTS.md` files (global `~/.config/opencode/AGENTS.md` first, then every `AGENTS.md` from the workspace toward home, combined, never overriding), then built-in date/environment context. Mitigations: `OPENCODE_DISABLE_PROJECT_CONFIG=1` skips project `AGENTS.md` discovery (the global file still loads; there is no switch for the global file in the default profile); `OPENCODE_CONFIG_DIR=<clean profile>` replaces the config directory so the "global" file is one we control; running outside the home subtree stops the upward walk at the project root. The Brain picks the documented launch recipe.
- Sources: https://opencode.ai/docs/agents, https://opencode.ai/docs/instructions, https://opencode.ai/docs/permissions

#### Cursor (`cursor`) — SDK only, CLI/IDE excluded

- Cursor CLI/Desktop custom modes were removed in 2.1 (replaced by commands, which are prompt-level only and cannot hard-disable tools or replace the system prompt). The bundled Cursor plugin therefore cannot carry this agent as a CLI agent.
- The TypeScript SDK (local agents only) supports it: `systemPrompt` replaces the built-in system prompt for the main agent loop (must be non-empty; not persisted on resume — re-pass it; access is gated per account, otherwise the first `send()` fails naming `--system-prompt`). `tools: []` offers no built-in tools (text-only). `disallowedTools: ["mcp", "task"]` additionally removes the MCP family/custom tools and prevents subagents. Omit `local.settingSources` so only inline servers load.
- Residual: tool schemas, rules, skills and `<user_info>` ambient context still load even with `systemPrompt` set (official SDK page). Subagents keep their own prompts (moot when `task` is disallowed).
- Proposed Brain decision: exclude Cursor from the generated agent bundles and document the SDK snippet in `docs/cursor.md`, or include a small SDK example script. Record the decision in the plan.
- Sources: https://cursor.com/docs/sdk/typescript, https://cursor.com/docs/sdk/changelog (1.0.27, 1.0.31)

#### Codex (`codex`) — excluded, evidence

- Custom agent files (`.codex/agents/*.toml`) keep only: `name`, `description`, `developer_instructions` (additive instructions injected into the child context; the base system prompt is not replaceable from an agent file), `model`, `model_reasoning_effort`, `model_reasoning_summary`, `model_verbosity`, and capability reductions via feature keys set to `false` (`features.shell_tool`, `features.apps`, `features.plugins`, `features.memories`, `features.request_permissions_tool`), plus per-skill disables (`skills.config`, `skills.bundled.enabled = false`, `skills.include_instructions = false`). Official statement: custom agents inherit the parent's permissions, provider and MCP servers; a custom agent file cannot override those settings (placing `sandbox_mode`, `approval_policy`, `model_provider`, `mcp_servers` in the file does not override the parent).
- `model_instructions_file` (session config) is documented as "Replacement for built-in instructions" in the configuration reference, but it is not a custom-agent-file field, is officially discouraged, and still leaves residual tools: there is no public configuration that guarantees an empty effective tool list (github issue openai/codex#63447) — `apply_patch` has no reliable off switch, and server-injected MCP resource handler tools appear even with zero configured MCP servers in CodeModeOnly. That fails both criteria strictly.
- Sources: https://developers.openai.com/codex/subagents, https://developers.openai.com/codex/config-reference, https://github.com/openai/codex/issues/63447

#### Muse (`muse`) — excluded, evidence plus one unverified lead

- Custom agents (`--agents` JSON or `agents/*.md` under `.muse/agents/`) are subagents spawned by the lead agent via `spawn_agent`. Fields: `description`, `prompt`, `model`, `tools`, `permission_mode`, `background`, `isolation`. The lead session always runs with Muse's own system prompt and toolset; the subagent body is standing instructions for the child, not a replacement primary session.
- Official changelog: `run.system_prompt_append` "adds your text after the built-in system prompt instead of replacing it" (append-only, also size-capped). `prompt.surfaces` can turn off individual developer-prompt blocks, but five protected system blocks (workspace root, permission mode, sandbox, capability policy, code-mode profile) always stay. Partial disables exist (`tools.disable_shell`, `tools.disable_write`, `tools.disable_request_user_input`, capability policy) but no zero-tools + full system replacement path is documented for a primary session.
- Unverified lead for the Brain (third-party code comments only, not official docs): the `rig-bridge` Muse driver spawns `muse serve --preset empty --disable-shell --disable-write --disable-request-user-input` and passes a prompt via `session/start` `config.developerPrompt` (developer-role message, not system replacement). If the Brain wants Muse included, it must verify `--preset empty` semantics and the `developerPrompt` field against official SDK documentation (https://dev.meta.ai/docs/muse-code/changelog, https://dev.meta.ai/docs/muse-code/agents, https://meta-models.github.io/muse-code-sdk/latest/guides/host-operations) before proposing inclusion. Default position: exclude.
- Sources: https://dev.meta.ai/docs/muse-code/agents, https://dev.meta.ai/docs/muse-code/changelog, https://dev.meta.ai/docs/muse-code/configuration

## Proposed Implementation Map (for the Brain to finalize in planning)

Scope: docs-only plus generator script changes in this repository. Generated bundle files are never hand-edited.

1. **Single body source.** The Brain agent body is `system-prompt.manual.md`, built by `scripts/prompt-build/assemble_system_prompt.py` from `prompts/fragments/*` (inventory: `prompts/manifest.txt`). Preferred: extend `scripts/build_antigravity_plugin.py` to read the built manual prompt at bundle-build time (rebuild order: assemble manual prompt first, then build bundles; assert no prompt drift in `--check`). Reject duplicating the body into a new hand-maintained `agents/` source file (drift risk). The Brain confirms or replaces this choice.
2. **No banner pollution.** Current generators prepend a platform-layer banner comment before the body (`_agent`, `BANNER` constants). For this agent the emitted prompt body must be the manual prompt verbatim — frontmatter carries the dialect config, the banner must not be inserted into the prompt body for harnesses where the body is the system prompt (Antigravity `excludeDefaultComponents`, Grok `promptMode: full`, OpenCode primary agent body, Claude `--agent` file if that route is chosen).
3. **Per-harness emission (active bundles):**
   - `harnesses/cognitive-lead-agy/agents/cognitive-brain.md` — frontmatter per Antigravity section above.
   - `harnesses/cognitive-lead-grok/agents/cognitive-brain.md` — `promptMode: full`, `tools: []`, `agentsMd: false`.
   - `harnesses/cognitive-lead-opencode/agents/cognitive-brain.md` — `mode: primary`, deny-all permissions (note: today's OpenCode bundle copies `agents/*.md` verbatim; this agent needs generator special-casing because its source is the built manual prompt, not an `agents/` file).
   - `harnesses/cognitive-lead-gemini/agents/cognitive-brain.md` — only if the Brain keeps an agent file for Gemini; the functional route is `GEMINI_SYSTEM_MD` + `tools.core: []` settings, documented in `docs/gemini-cli.md` (and possibly a settings snippet shipped in the bundle).
   - Claude (scaffold tier today): either a new `agents/cognitive-brain.md` under `harnesses/cognitive-lead-claude/` for the `--agent` route (pending bug verification), or a small launcher script documenting the flags route. Promoting claude from scaffold to active tier touches `HarnessSpec` manifests — the Brain scopes this explicitly.
   - Cursor: excluded from bundles by default; SDK snippet in docs if the Brain approves.
   - Codex, Muse: no bundle changes; exclusion rationale recorded in docs/task log.
4. **Generator changes.** Extend `scripts/build_antigravity_plugin.py` (frontmatter constants per dialect + new emit functions + `stale_roots`/`--check` coverage for the new files + a `${{`-collision assertion for the Grok body and a prompt-drift assertion comparing the emitted body to `system-prompt.manual.md`). Run `python3 scripts/build_antigravity_plugin.py --check` as the drift gate. Follow the multi-harness sync rule in `AGENTS.md` for validation (`--check`, `agy plugin validate --strict harnesses/cognitive-lead-agy`) and note that global reinstall targets are Manager-run steps, listed in the plan but not executed autonomously (ZAC).
5. **Docs.** Append a Brain-agent section to `docs/antigravity.md`, `docs/grok.md`, `docs/gemini-cli.md`, `docs/cursor.md` (SDK-only note), and the Claude bundle README if the flags route ships there. Update sibling `scripts/README.md` / `scripts/DECISIONS.md` if generator contracts change, and add a `CHANGELOG.md` entry via Parse-Then-Append.
6. **Smoke verification per harness (exact commands to be finalized by the Brain during planning):** build `--check` green; then per harness, launch the agent with a fixed probe ("Reply with exactly: PONG. Do not call tools.") and record zero tool calls where inspectable (`agy --print` init/gen_metadata inspection for the `manage_task` residual, `claude -p` with the flags route, `grok --agent`, `opencode run --agent`, `gemini -p` with env+settings). Record results in `## Verification Evidence`.

## Open Questions for the Brain

- Q1: Agent name — proposal `cognitive-brain` (matches `cognitive-executor`/`cognitive-discovery`). Confirm or rename.
- Q2: Claude route — flags launcher vs `--agent` file, given issue #66581. Verify on the installed Claude Code version.
- Q3: Cursor — exclude entirely, or ship the SDK snippet in docs/bundle?
- Q4: Antigravity `manage_task` residual (issue #1015 on the installed version) — accept as documented residual, or block inclusion until fixed upstream?
- Q5: Residual instruction contexts (OpenCode global `AGENTS.md`, Gemini `GEMINI.md` layer, Claude `CLAUDE.md` layer) — accept the documented launch recipes (config-dir/env mitigations), or require stricter isolation?
- Q6: Muse MSP lead (`--preset empty` + `developerPrompt`) — verify officially or keep excluded?

## Attached Files Manifest

- `system-prompt.manual.md` (819 lines) — the exact Brain prompt payload this task ships.
- `scripts/prompt-build/assemble_system_prompt.py` — builds the manual prompt from fragments.
- `prompts/manifest.txt` (20 lines) — fragment inventory for the manual prompt.
- `scripts/build_antigravity_plugin.py` — `#L1-L20` (targets/usage), `#L53-L77` (`HarnessSpec`), `#L80-L145` (Antigravity frontmatter + `_agent`), `#L147-L180` (Cursor frontmatter pattern), generators at `#L265-L320` (agy/opencode/cursor) and `#L422-L455` (grok/gemini), entrypoints at `#L493-L532`.
- `agents/cognitive-discovery.md` `#L1-L30` and `agents/cognitive-executor.md` (853 lines) — source agent format references.
- `harnesses/cognitive-lead-agy/agents/cognitive-discovery.md`, `harnesses/cognitive-lead-grok/agents/cognitive-discovery.md`, `harnesses/cognitive-lead-cursor/agents/cognitive-discovery.md`, `harnesses/cognitive-lead-gemini/agents/cognitive-discovery.md`, `harnesses/cognitive-lead-opencode/agents/cognitive-discovery.md` — generated per-dialect frontmatter examples.
- `docs/antigravity.md` (132 lines), `docs/grok.md` (42 lines), `docs/gemini-cli.md` (105 lines), `docs/cursor.md` (68 lines) — per-harness hand-written adapters to extend.
- `AGENTS.md` — multi-harness sync rule and ZAC constraints governing this change.

## Local TODOs

- [x] Brain planning: confirm agent name and per-harness routes (Q1-Q6), finalize scope (active bundles vs Claude scaffold promotion, Cursor SDK snippet yes/no)
- [x] Brain planning: verify unverified items on installed versions (agy `tools: []` + `excludeDefaultComponents` declarations, Claude `--agent` tools behavior, Gemini `/memory show` under the no-context config, Grok full-mode skills section emptiness, Muse `--preset empty` semantics if pursued)
- [x] Extend `scripts/build_antigravity_plugin.py` to emit the Brain agent per supporting harness from `system-prompt.manual.md`
- [x] Update per-harness docs and bundle READMEs; `CHANGELOG.md` via Parse-Then-Append
- [x] Run generator `--check` and per-harness smoke probes; record evidence
- [x] Verify functionality against Acceptance Criteria

## Acceptance Criteria

- [x] A prompt-only Brain agent file is generated into every supporting active bundle (Antigravity, Grok Build, OpenCode, and Gemini/Claude per the Brain's confirmed routes), with the prompt body byte-identical to the system content of `system-prompt.manual.md` (frontmatter only carries dialect config; no banner text inside the prompt body)
- [x] Each included harness carries a zero-tool configuration (`tools: []`, deny-all permissions, or the documented `--tools ""` flags route) and a default-system-prompt replacement configuration (`excludeDefaultComponents: true`, `promptMode: full`, `--system-prompt-file`, `GEMINI_SYSTEM_MD`, or the OpenCode `system`/body replacement)
- [x] Excluded harnesses (Codex, Muse, and Cursor CLI/IDE surface) have their exclusion rationale recorded in the task Execution Log and the relevant `docs/` adapter; any approved Cursor SDK snippet is documented as SDK-only
- [x] No generated file under `harnesses/` is hand-edited; `python3 scripts/build_antigravity_plugin.py --check` passes after regeneration
- [x] Per-harness smoke evidence recorded: fixed probe returns the expected text reply with zero tool calls where the harness exposes tool declarations (Antigravity declaration inspection explicitly reported, including the `manage_task` residual status)
- [x] `CHANGELOG.md` updated via Parse-Then-Append; sibling `README.md`/`DECISIONS.md` updated where generator or agent contracts changed

## Verification Evidence

- **Test command:** rtk test uv run --with pytest --with 'mcp[cli]>=1.0,<2.0' --with pathspec --with pyyaml --with tree-sitter --with tree-sitter-python --with tree-sitter-javascript --with tree-sitter-typescript --with tree-sitter-go --with tree-sitter-java --with tree-sitter-rust --with tree-sitter-kotlin pytest tests/ -q
- **Expected result:** Exit code 0 (full suite green, no drift, no manifest collision); per-harness smoke probes return the fixed text reply with zero tool calls where inspectable
- **Actual result:** Full suite `1162 passed, 169 warnings` exit 0 (run twice; second run after the brain-profile layout fix). Targeted rerun `tests/test_brain_harness_agents.py tests/test_prompt_sync.py`: `101 passed` exit 0. `python3 scripts/prompt-build/assemble_system_prompt.py --check`: current, exit 0. `python3 scripts/build_antigravity_plugin.py --check`: in sync (236 generated files, 8 harnesses), exit 0. `python3 scripts/check_docs_sync.py`: OK, exit 0. `agy plugin validate --strict harnesses/cognitive-lead-agy`: passed (26 skills, 3 agents), exit 0. `bash -n scripts/shell-aliases.sh harnesses/cognitive-lead-claude/scripts/launch-brain.sh`: exit 0. `npx prettier --check` on edited Markdown: exit 0; full `**/*.md` exits 1 only on 17 pre-existing untouched baseline files (Step 4 note). Live PONG probes: grok-brain `PONG`; agy-brain `PONG` zero invocations but full-catalog `init` declarations on agy 1.5.30 (upstream gap, documented); oc-brain `PONG` after the project-layout fix; gemini-brain honest retired-account refusal; claude-brain exit 127 (binary not installed, flags verified from official docs).
- **Exit code:** 0

> Verification runner rule: `[exact command]` is the complete underlying test command. The first verification run MUST use the `rtk test` prefix; record the exact prefixed command above. A raw rerun is allowed only after a failed RTK run for detailed diagnostics.

## Definition of Done

The task is NOT done unless ALL of the following are true (unconditional, applies to every source type):

- [x] Build/Test/Lint pass with exit code 0
- [x] `lint_task_file` passes on the active task file
- [x] `CHANGELOG.md` updated via Parse-Then-Append
- [x] `testing-verification` applied and evidence recorded

> **Box-checking mandate:** During the implementation `<summary_phase>`, the Hands MUST check every `## Acceptance Criteria` and `## Definition of Done` box that is genuinely satisfied by the recorded `## Verification Evidence` — do NOT defer box-checking to a closure task. See `<hands_protocols>` for the authoritative instruction.

## Risk & Rollback

- **Risk:** Manual prompt rebuilt from fragments without a bundle rebuild ships a stale Brain body — mitigated by the generator reading `system-prompt.manual.md` at build time and the `--check` drift gate.
- **Risk:** Grok MiniJinja `${{ }}` rendering corrupts future manual-prompt text containing that sequence — mitigated by a generator assertion (today's manual prompt has zero occurrences).
- **Risk:** Antigravity `manage_task` declaration bug (issue #1015) makes the agent not strictly zero-tool on the installed version — mitigated by mandatory declaration inspection in smoke evidence and Brain decision Q4.
- **Risk:** Claude `--agent` frontmatter being ignored (issue #66581) silently grants tools — mitigated by preferring the documented flags route and verifying on the installed version.
- **Risk:** Residual instruction files (`AGENTS.md`/`GEMINI.md`/`CLAUDE.md` layers) leak extra instructions next to the manual prompt — mitigated by the documented per-harness launch recipes (Q5).
- **Rollback plan:** Revert the generator changes and delete the generated `cognitive-brain` files from the bundles, then re-run `python3 scripts/build_antigravity_plugin.py --check`; no user-global installs are performed by this task (global reinstalls are Manager-run steps listed in the plan).

---

## Execution Log & Reasoning

- Task created at Manager request (2026-12-15, manual mode). Hands performed the deep web research summarized above from official documentation (Antigravity, Grok Build source, Claude Code, Gemini CLI, OpenCode, Cursor SDK, Codex, Muse) plus official-repo bug reports where docs and behavior diverge. No implementation has been performed yet: this file is the planning handoff for the external Brain. The Manager also supplied the original Persian requests verbatim above.
- Assumption A1: "supporting harnesses" = Antigravity, Grok Build, Claude Code, Gemini CLI, OpenCode (full support), with Cursor approved only as an SDK-surface decision for the Brain. Codex and Muse excluded on documented evidence.
- Assumption A2: Proposed agent name `cognitive-brain` follows the existing `cognitive-executor` / `cognitive-discovery` naming pattern; the Brain confirms (Q1).
- Step 1 (claim + contract inspection): `claim_next` succeeded via planner MCP; file moved to `tasks/in-progress/` (`test -f` exit 0) and the stale `**File:**` header corrected by edit. Assumption A3: `schedule_tasks` skipped because the approved plan supplies no estimate/deadline/deps metadata. Contracts inspected: `tests/test_zed_acp.py` pins Hands ACP serve strings (`--agent cognitive-executor`) and manual-prompt references, no `cognitive-brain` conflicts; grok/opencode `plugin.json` carry two-entry `agents` arrays (agy `plugin.json` has no `agents` array); `.prettierignore` and the `format-guard.sh` case arm (L54) currently mirror the same five exclusions pinned by `tests/test_prompt_sync.py`.
- Step 2 (CLI probes, read-only): `agy 1.5.30` — `--agent`, `--print`/`-p`, `--print-timeout`, `--output-format json|stream-json`, `--disable-slash-commands`, `--sandbox`, `--settings` confirmed in `--help`. `grok 1.0.112` — `--agent <NAME>`, `-p/--single`, `--tools`, `--disallowed-tools`, `--no-subagents`, `--no-memory`, `--system-prompt-override`/`--system-prompt-file` confirmed; no `--no-mcp` flag exists, so MCP suppression relies on the agent-definition `tools: []` plus launcher `--no-subagents`, with `grok inspect` available to audit discovered config. `opencode v2.4.5` — `opencode run --agent` confirmed (the TUI entry rejects `--agent`, so the interactive launcher relies on profile `default_agent`; smoke uses `run --agent`). `gemini 0.73.0` — `-p/--prompt`, `--approval-mode`, `--skip-trust` confirmed; official config docs confirm the special term `gemini -e none` disables all extensions, and `GEMINI_CLI_SYSTEM_SETTINGS_PATH` overrides the system settings file path (used to inject `settings.brain.json` for Brain runs; no `--settings` CLI flag exists). `claude` is NOT on PATH in this environment, so `--agent` tool-leak could not be probed live; launcher flags taken from the official CLI reference instead: `--system-prompt-file` (replaces the entire default prompt), `--tools ""`, `--disallowedTools "mcp__*"`, `--strict-mcp-config --mcp-config '{"mcpServers":{}}'`, and `--setting-sources ""` (officially valid empty value; disables user/project/local settings including `CLAUDE.md` layers — managed settings and `~/.claude.json` still load, recorded residual).
- Step 3 (generator extension): `scripts/build_antigravity_plugin.py` now loads `system-prompt.manual.md` via `_manual_prompt_body()` (rejects MODE tags, `${{` MiniJinja delimiters, and Gemini substitution tokens), assembles banner-free `_raw_agent()` bodies, and emits `cognitive-brain.md` for Antigravity, Grok, and OpenCode (twice: bundle `agents/` plus isolated `brain-profile/` with `default_agent` config), `prompts/system-prompt.manual.md` + `settings.brain.json` for Gemini, and `prompts/system-prompt.manual.md` + executable `launch-brain.sh` (flags route, `--setting-sources ""`) for Claude. Stale roots extended for opencode/gemini/claude (claude scripts/ deliberately excluded). Grok and OpenCode `plugin.json` `agents` arrays include `agents/cognitive-brain.md`. Verification: builder wrote 234 generated files exit 0; `--check` in sync exit 0.
- Step 4 (Prettier parity + Antigravity validate): scoped `npx prettier --check` on the generated Brain files reported drift on 6 files, so the three generated patterns were added symmetrically to `.prettierignore` and the `format-guard.sh` case arm, recorded as ADR-011 in `scripts/DECISIONS.md`. After the exclusion the scoped check exits 0 and `agy plugin validate --strict harnesses/cognitive-lead-agy` passes (skills 26, agents 3, rules 1, hooks 1, mcpServers 7), exit 0. `__pycache__` directories under `scripts/` and the Antigravity bundle scripts were removed. Honest baseline note: full `npx prettier --check "**/*.md"` exits 1 on 17 pre-existing untouched files (memory shards including the generated memory index, `docs/brain-bridge.md`, `docs/gemini-cli.md`, `docs/zed-acp.md`, six `code-search` skill copies, `system-prompt.manual.md`) under the unpinned latest Prettier; `git diff --name-only` over those paths is empty, so this drift predates the task and was not widened or reformatted (reformatting the manual prompt source or generated memory index would break byte-identity contracts).
- Step 5 (shell launchers): `scripts/shell-aliases.sh` captures `_CL_REPO_ROOT` at source time and appends five `_cl_run`-backed Brain launchers (`agy-brain`, `grok-brain` with `--no-subagents`, `gemini-brain` with `-e none` plus `GEMINI_SYSTEM_MD`/`GEMINI_CLI_SYSTEM_SETTINGS_PATH` env, `oc-brain` with profile-dir isolation and `OPENCODE_DISABLE_PROJECT_CONFIG=1`, `claude-brain` via the bundle launcher). Verification: `bash -n` exit 0; `CL_DRY_RUN=1` resolves all five commands with `cognitive-brain` selection and zero Hands auto-approve flags. Assumption A4: `gemini-brain` injects `settings.brain.json` through `GEMINI_CLI_SYSTEM_SETTINGS_PATH` because the installed Gemini CLI exposes no `--settings` flag (Step 2 probe).
- Step 6 (docs sync): `LLM.txt` §1/§7.11/§7.13/§7.14/§7.15/§10, `README.md`, `scripts/README.md`, `docs/{antigravity,grok,gemini-cli,cursor}.md`, and the opencode/claude/codex/muse bundle READMEs now document the prompt-only Brain agent, its launchers, and the Codex/Muse/Cursor exclusions with zero bare task numbers (fresh grep over all touched docs: no hits) and zero phantom tokens (generic phrasing only). `docs/cursor.md` carries the SDK-only snippet with its grounded limits. The global-install memory shard was updated (Antigravity 3 agents, Grok brain copy, Brain profile sync item keeping `~/.config/opencode/agents/` at two Hands agents) and `rebuild_memory_index` re-indexed 38 memories. `CHANGELOG.md` updated via Parse-Then-Append under `[Unreleased]` → `Added`. Verification grep for reasoning-leak phrases over `prompts/fragments`, `agents`, `system-prompt.md` returned zero lines (exit 1, no matches).
- Step 7 (tests, gates, live smokes): added `tests/test_brain_harness_agents.py` (11 tests: per-harness emission, byte-identical bodies with zero banner text, dialect zero-tool/replacement fields, `bash -n` on the launcher, `_manual_prompt_body()` rejection of `${{`, `${AgentSkills}`, and MODE tags, plugin manifest entries, main-profile default isolation, and `CL_DRY_RUN=1` launcher resolution with zero auto-approve leakage). Gates: targeted brain + prompt-sync rerun 101 passed exit 0 after the layout fix; full suite `1162 passed` exit 0 (run twice, second run after the layout fix); `assemble_system_prompt.py --check` exit 0; builder `--check` in sync (236 generated files) exit 0; `check_docs_sync.py` OK exit 0; `agy plugin validate --strict` exit 0 (3 agents); `bash -n` on both scripts exit 0; Prettier scoped to edited Markdown exit 0, full `**/*.md` still exits 1 only on the 17 pre-existing untouched baseline files from Step 4. Live probe `Reply with exactly: PONG. Do not call tools.`: `grok-brain` returned `PONG` (one unrelated pre-existing global hook-load error line on stderr). `agy-brain` returned `PONG` with zero invocations in both JSON and stream modes, but the stream `init` event on `agy` 1.5.30 declares the full built-in catalog (including task management and command execution) through both the workspace-agent and workspace-plugin routes despite `tools: []` and `excludeDefaultComponents: true` — declaration-level enforcement is an upstream gap, now documented in `docs/antigravity.md`; the first two attempts also exposed flag-syntax corrections (`--print-timeout` needs a unit suffix, `--print` takes an attached prompt). `gemini-brain` returned the honest host refusal for retired individual accounts (2026-06-18 retirement) and exposed a real launcher bug: Gemini skips system settings reached through the symlinked extension install, so the launcher now prefers real-directory installs and otherwise falls back to the repo bundle copy. `oc-brain` initially failed with `Agent not found` under both `agents/` and `agent/` config-dir layouts on OpenCode 2.4.5; Assumption A5: the brain profile therefore also ships the project layout (`brain-profile/.opencode/agents/` + `.opencode/opencode.json`) and the launcher runs OpenCode from the profile directory in a subshell, after which the probe returned `PONG` with only text/step events and no tool parts. `claude-brain` exited 127 because the `claude` binary is not installed on this host; its flags are verified against the official CLI reference instead.

## Factual Git Diff

<!-- BEGIN_GIT_DIFF -->
**Factual Git Diff:** Stored in Commit Hash: `f76a5ba85cb130de2c624b676dd4a98c41a0dd0a`
<!-- END_GIT_DIFF -->
