---
name: react-vite
description: React 19 SPA architecture, hooks, and Vite configuration
---

# React (Vite SPA) — Best Practices

## AI Context & Token Optimization

1. **Feature-Sliced Design (FSD):** Strictly group code by feature (e.g., `features/auth/`). This is critical for AI agents, as it keeps all related components, hooks, and APIs in a single localized directory, preventing context exhaustion from scanning global folders.
2. **Strict TypeScript:** Always define `interface Props {}` for components. Pure JS causes prop-drilling hallucinations.
3. **Zustand for State:** Avoid Redux boilerplate. Use Zustand for minimal, easily readable global state.

## Project Structure

```
src/
├── assets/              # Static assets
├── components/          # Shared, reusable UI components
│   ├── common/          # Buttons, Inputs, Modals
│   └── layout/          # Header, Sidebar
├── features/            # Feature-based modules
│   └── auth/            # Co-locate auth components, hooks, api
├── hooks/               # Global custom React hooks
├── pages/               # Route-level components
├── services/            # API clients and network calls
├── store/               # Global state (Zustand/Redux)
├── utils/               # Pure helper functions
├── App.tsx              # Main entry and Router provider
└── main.tsx             # Vite mount point
```

## Naming Conventions

- **Components**: `PascalCase` (e.g., `UserProfile.tsx`)
- **Hooks**: `camelCase` starting with `use` (e.g., `useTheme.ts`)
- **Files/Utils**: `camelCase` or `kebab-case` (e.g., `formatDate.ts`)

## Architectural Patterns

- **Feature-sliced Design**: Group code by feature (`features/auth`, `features/dashboard`) rather than by type, scaling better for large SPAs.
- **State Management**: Use `Zustand` for global UI state. Use `TanStack React Query` for server state and data fetching.
- **Strict typing**: Use TypeScript interfaces for component props (`interface ButtonProps {}`).
- **Performance**: Use `React.memo`, `useMemo`, and `useCallback` only when profiling indicates a bottleneck, not preemptively.

## Universal DateTime Governance

- **API Boundary:** Receive datetimes as epoch ms (number) or ISO-8601 UTC strings from the backend. Never parse timezone-naive date strings.
- **Client Formatting:** Use `Intl.DateTimeFormat` with explicit `timeZone` option for user-facing display. Never rely on the browser's default timezone detection alone.
- **Utilities:** Use `dayjs` with `dayjs/plugin/utc` for UTC normalization. Store all internal state as epoch ms. Only convert to localized strings at render time.
- **State:** Timestamps in Zustand stores must be epoch ms (number). Never store `Date` objects in global state.

## Testing Strategies

- **Framework**: `Vitest` + `React Testing Library`.
- **Approach**: Render components, query by accessibility roles (`getByRole`), and simulate user events using `@testing-library/user-event`.

## Strict Tooling Gate (Machine-Enforced — Forced Strict Mode)

Strictest verified toolchain for this stack. Load this skill whenever the project matches the stack. Execute the gate in fail-fast order and stop on the first failure. Record the exact command, output, and exit code in the task's Verification Evidence.

Stack: React 19 SPA built with Vite, Feature-Sliced Design (FSD), strict TypeScript,
Zustand for global/UI state, TanStack Query for server state, Vitest + React Testing
Library for component tests. Every command below is designed to _fail the build_
instead of silently drifting. Versions verified against npm registry `dist-tags` and
GitHub releases on 2026-09-21.

Status of the stack at review time: React 19.3.0, Vite 8.3.0 (Rolldown engine),
TypeScript 7.0.2 (native Go `tsc`) with TypeScript 6.0.2 as the typescript-eslint-
compatible engine, ESLint 10.11.0.

## Required Toolchain

| tool                          | purpose                                             | minimum version to pin                         | install/availability note                                                                                                                                                                                                                   |
| ----------------------------- | --------------------------------------------------- | ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Node.js                       | runtime for the whole gate                          | `24.20.0` (LTS "Krypton")                      | Node 20 EOL 2026-04-30; Node 26 is Current, not LTS until Oct 2026. Do NOT pin 26 yet.                                                                                                                                                      |
| pnpm                          | install + strict peer/lockfile policy               | `12.5.1`                                       | `corepack enable && corepack prepare pnpm@12.5.1 --activate`. The `+sha512…` hash is auto-generated; do not hand-edit.                                                                                                                      |
| Prettier                      | formatting (only formatter)                         | `3.9.8`                                        | `pnpm add -D -E prettier@3.9.8`. Prettier 4 is still `4.0.0-alpha.13` — do NOT use.                                                                                                                                                         |
| ESLint                        | lint engine, flat config                            | `10.11.0`                                      | ESLint 9.x EOL 2026-08-06. ESLint 10 removed `.eslintrc*` entirely.                                                                                                                                                                         |
| typescript-eslint             | typed strict rules                                  | `8.70.1`                                       | Peer is `typescript >=4.8.4 <6.1.0` — it does NOT accept TypeScript 7.                                                                                                                                                                      |
| eslint-plugin-react-hooks     | Rules of React + React Compiler rules               | `7.1.1`                                        | Flat presets only: `configs.flat.recommended` / `configs.flat['recommended-latest']`. Peer `eslint ^10` OK.                                                                                                                                 |
| eslint-plugin-jsx-a11y        | static JSX a11y rules                               | `6.10.2`                                       | Peer range stops at `eslint ^9`; works on 10 but requires the peer override below (or use `eslint-plugin-jsx-a11y-x@0.2.0`). Override owner: stack skill maintainer; expiry: drop the override when upstream ships an eslint-10 peer range. |
| eslint-config-prettier        | disable rules that fight Prettier                   | `10.1.8`                                       | Must be the LAST entry in the flat-config array.                                                                                                                                                                                            |
| eslint-plugin-react-refresh   | Vite HMR boundary safety                            | `0.5.7`                                        | Peer `eslint ^9                                                                                                                                                                                                                             |     | ^10`. |
| @vitest/eslint-plugin         | no stray `.only`/`.skip`, valid `expect`            | `1.6.27`                                       | Vitest 5's official lint plugin.                                                                                                                                                                                                            |
| TypeScript (compat alias)     | typescript-eslint engine (explicit TS7 path)        | `@typescript/typescript6@6.0.2`                | Installed as the `typescript` package via `npm:` alias so the parser's peer is satisfied; TS7 runs via `node ./node_modules/typescript-7/bin/tsc` (pnpm exposes no `tsc6` bin).                                                             |
| TypeScript (native, fast)     | production typecheck, `tsc`                         | `typescript@7.0.2`                             | Installed under the `typescript-7` alias; ships the native Go `tsc` (8–12x faster).                                                                                                                                                         |
| Steiger                       | FSD architecture linter (public API, cross-imports) | `steiger@0.6.0`                                | Plus plugin `@feature-sliced/steiger-plugin@0.7.0`; still beta — keep `--fail-on-warnings`.                                                                                                                                                 |
| dependency-cruiser            | circular / orphan / unresolvable / layer graph      | `18.4.0`                                       | Bin is `depcruise`. Engines `^22                                                                                                                                                                                                            |     | ^24   |     | >=26`. |
| Knip                          | dead code + unused deps + unused exports            | `6.37.0`                                       | Requires Node `>=20.19`. Peer deps `typescript` + `@types/node`.                                                                                                                                                                            |
| audit-ci                      | vulnerability gate for pnpm                         | `7.1.0`                                        | Reads `pnpm audit`; config `audit-ci.jsonc`.                                                                                                                                                                                                |
| npm-check-updates             | dependency currency check                           | `23.1.0`                                       | `ncu` for deliberate upgrades; not a silent auto-bump.                                                                                                                                                                                      |
| Vitest                        | unit/component test runner                          | `5.0.1`                                        | `pnpm add -D -E vitest@5.0.1`.                                                                                                                                                                                                              |
| @vitest/coverage-v8           | coverage + thresholds                               | `5.0.1`                                        | Must match Vitest exactly (`peer vitest@5.0.1`).                                                                                                                                                                                            |
| @testing-library/react        | component tests                                     | `16.3.3`                                       | RTL for React 19.                                                                                                                                                                                                                           |
| @testing-library/user-event   | realistic event simulation                          | `14.6.7`                                       | Use instead of `fireEvent`.                                                                                                                                                                                                                 |
| @testing-library/jest-dom     | DOM matchers                                        | `7.0.1`                                        | Import in `vitest.setup.ts`.                                                                                                                                                                                                                |
| jsdom                         | DOM environment                                     | `30.1.0`                                       | Required for axe; do NOT use happy-dom (see traps).                                                                                                                                                                                         |
| axe-core                      | a11y engine                                         | `4.13.0`                                       | Direct, or via jest-axe.                                                                                                                                                                                                                    |
| jest-axe                      | axe matchers for Vitest `expect`                    | `11.0.0`                                       | Framework-agnostic matchers; `vitest-axe` on npm is stale (see traps).                                                                                                                                                                      |
| @playwright/test              | end-to-end tests                                    | `1.63.0`                                       | `pnpm exec playwright install --with-deps chromium`.                                                                                                                                                                                        |
| @axe-core/playwright          | a11y assertions in E2E (incl. color contrast)       | `4.13.0`                                       | Peer `playwright-core >= 1.0.0`.                                                                                                                                                                                                            |
| Vite                          | build + dev server                                  | `8.3.0`                                        | Rolldown is the only bundler; Rollup/esbuild options are renamed/deprecated.                                                                                                                                                                |
| @vitejs/plugin-react          | React fast-refresh (Oxc)                            | `6.1.1`                                        | Peer `vite ^8`. Babel removed; React Compiler is opt-in via `reactCompilerPreset`.                                                                                                                                                          |
| size-limit + @size-limit/file | hard bundle budgets                                 | `size-limit@14.0.0`, `@size-limit/file@14.0.0` | Engines include `^24.5.0`.                                                                                                                                                                                                                  |
| rollup-plugin-visualizer      | chunk/module analysis                               | `7.1.1`                                        | Peer includes `rolldown ^1` (Vite 8 compatible).                                                                                                                                                                                            |
| globals                       | browser globals for ESLint flat config              | `17.12.0`                                      | `languageOptions.globals: globals.browser`.                                                                                                                                                                                                 |
| @eslint/js                    | core recommended preset                             | `10.0.1`                                       | Pairs with ESLint 10.                                                                                                                                                                                                                       |

**Archived / deprecated / superseded in 2026 — never recommend:** `eslint-plugin-import@2.32.0`
(stale, peer stops at ESLint 9 → use `eslint-plugin-import-x`), `ts-prune@0.10.3` and
`depcheck@1.4.7` (superseded by Knip), `vitest-axe@0.1.0` (npm build 4 years old, no Vitest 5),
`better-npm-audit@3.11.0` (npm-only; use `audit-ci`), `.eslintrc*` (removed in ESLint 10),
Prettier 4 (alpha only). Biome is rejected: it cannot run type-aware `typescript-eslint` rules
or the React Compiler rules this stack depends on.

## Continued in references

This skill is split to fit Antigravity's skill size limit. Read these files in order before acting on the sections they hold:

- `references/continued-1.md`
