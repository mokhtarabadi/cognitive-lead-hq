## Mandatory Gate Order

Fail-fast: cheapest/deterministic gates first, network/browser/build gates last. Run each line as one command; a non-zero exit stops the pipeline.

1. `corepack enable && pnpm install --frozen-lockfile`
2. `pnpm exec nuxt prepare`
3. `pnpm exec prettier --check .`
4. `pnpm exec eslint . --max-warnings 0 --report-unused-disable-directives`
5. `pnpm exec knip --strict`
6. `pnpm exec depcruise --config .dependency-cruiser.mjs app server shared`
7. `pnpm exec nuxt typecheck --checker vue-tsc`
8. `pnpm exec lockfile-lint --path pnpm-lock.yaml --type pnpm --allowed-hosts npm --validate-https`
9. `pnpm audit --audit-level=high`
10. `pnpm exec vitest run --coverage`
11. `pnpm exec playwright test`
12. `pnpm exec nuxt build`
13. `pnpm exec size-limit`
14. `pnpm exec nuxt analyze --no-serve`

Optional maintenance (not part of the blocking chain): `pnpm exec vitest doctor`, `pnpm exec ncu --format group` (`npm-check-updates@23.1.0`), `pnpm exec nuxt upgrade --channel stable`.

## Hallucination Traps to Block

| AI failure mode (stack-specific)                                            | Check that catches it                                                                                                      |
| --------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Writes Options API (`export default { data() {} }`)                         | `vue/component-api-style: ['error',['script-setup']]` + `vue/no-deprecated-data-object-declaration`                        |
| Omits `lang="ts"` on `<script setup>`                                       | `vue/block-lang` with `{ script: { lang: 'ts' } }`                                                                         |
| Imports compiler macros (`import { defineProps } from 'vue'`)               | `vue/no-import-compiler-macros` (new in eslint-plugin-vue v10)                                                             |
| Uses `count + 1` instead of `count.value`                                   | `vue/no-ref-as-operand`                                                                                                    |
| Mutates props (`props.x = …`)                                               | `vue/no-mutating-props`                                                                                                    |
| Destructures props and loses reactivity                                     | `vue/no-setup-props-reactivity-loss`                                                                                       |
| `await` before registering `watch`/lifecycle hooks                          | `vue/no-watch-after-await` / `vue/no-lifecycle-after-await`                                                                |
| Uses `process.client` / `process.server`                                    | `nuxt/prefer-import-meta` (`import.meta.client`)                                                                           |
| Calls bare `fetch` or `axios` inside a component                            | `no-restricted-globals` (fetch) + `no-restricted-imports` (axios)                                                          |
| Any + unchecked promise drift                                               | `@typescript-eslint/no-explicit-any`, `no-floating-promises`, `no-unsafe-assignment` via `strictTypeChecked`               |
| Wall-clock / locale content rendered during SSR                             | Playwright hydration spec fails on `/mismatch/i` console output; use `NuxtTime`/`useState`/`useCookie`                     |
| Browser API (`localStorage`, `window`) read in `setup()`                    | Playwright hydration spec + `nuxt typecheck` (DOM lib absent on server context)                                            |
| Missing/wrong auto-import (typo'd composable)                               | `nuxt prepare` + `nuxt typecheck` against `.nuxt/imports.d.ts`                                                             |
| Imports `server/` code into `app/`, or deep-imports a page from a component | `depcruise` rules `no-app-to-server`, `components-not-pages`, `shared-is-leaf`                                             |
| Dead exports / unused deps / unused files accumulate                        | `knip --strict`                                                                                                            |
| Lockfile resolves to a non-HTTPS or unexpected registry                     | `lockfile-lint --validate-https --allowed-hosts npm`                                                                       |
| TypeScript 7 accidentally installed (e.g. `npm i -D typescript@latest`)     | `nuxt typecheck` fails (`Cannot find module 'typescript/lib/tsc'`); `.npmrc save-exact` + pinned `6.0.3` prevents it       |
| Writes old flag `eslint . --ext .ts,.vue`                                   | Flat config ignores `--ext`; the script uses `eslint .` — `--ext` must never appear                                        |
| Adds `.eslintrc.json` "for compatibility"                                   | ESLint 10 errors; only `eslint.config.mjs` is honoured                                                                     |
| Writes `nuxi upgrade --check` / `nuxt doctor`                               | Both flags/commands do not exist: `nuxt upgrade` has only `--channel`, and there is no `nuxt doctor` (use `vitest doctor`) |
| Uses Vitest 3-style `workspace` / `experimental.fsModuleCache`              | Vitest 5 requires `test.projects` and top-level `fsModuleCache`; old keys are ignored → silent no-op                       |
| Scatters `new Date()` / `Intl` without explicit timeZone                    | Playwright hydration spec + review against the SKILL's `useDateTimeFormatter` rule                                         |
| Over-budget client bundle sneaks in                                         | `size-limit` exits non-zero when a budget is exceeded                                                                      |

## Evidence to Record

Paste into the task's Verification Evidence block; include raw output and exit code (`echo $?`) for each.

| #   | Command                                                                                          | Expected result                                                                 | Exit |
| --- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------- | ---- |
| 1   | `node -v && pnpm -v`                                                                             | `v24.20.0`, `12.5.1`                                                            | `0`  |
| 2   | `pnpm install --frozen-lockfile`                                                                 | "Lockfile is up to date"; no `ERR_PNPM_OUTDATED_LOCKFILE`                       | `0`  |
| 3   | `pnpm exec lockfile-lint --path pnpm-lock.yaml --type pnpm --allowed-hosts npm --validate-https` | no violations printed                                                           | `0`  |
| 4   | `pnpm audit --audit-level=high`                                                                  | `No known vulnerabilities found`                                                | `0`  |
| 5   | `pnpm exec prettier --check .`                                                                   | `All matched files use Prettier code style!`                                    | `0`  |
| 6   | `pnpm exec eslint . --max-warnings 0 --report-unused-disable-directives`                         | no output (zero errors, zero warnings)                                          | `0`  |
| 7   | `pnpm exec knip --strict`                                                                        | no unused files/exports/deps                                                    | `0`  |
| 8   | `pnpm exec depcruise --config .dependency-cruiser.mjs app server shared`                         | `no dependency violations found (N modules, M dependencies cruised)`            | `0`  |
| 9   | `pnpm exec nuxt typecheck --checker vue-tsc`                                                     | `Process exited with code 0`; no TS errors                                      | `0`  |
| 10  | `pnpm exec vitest run --coverage`                                                                | tests pass; `Coverage for lines/functions/branches/statements` all ≥ thresholds | `0`  |
| 11  | `pnpm exec playwright test`                                                                      | all specs pass, including 0 axe violations and 0 hydration messages             | `0`  |
| 12  | `pnpm exec nuxt build`                                                                           | `✔ Client built` + `✔ Server built`; no type-check errors                       | `0`  |
| 13  | `pnpm exec size-limit`                                                                           | every budget `Size limit` line under its limit                                  | `0`  |
| 14  | `pnpm exec nuxt analyze --no-serve`                                                              | analysis JSON written; no build failure                                         | `0`  |
| 15  | `pnpm exec vue-tsc --version`                                                                    | `3.3.11` (proves TS 6 engine, not TS 7)                                         | `0`  |

<!-- sources -->

- https://nuxt.com/docs/4.x/guide/concepts/code-style
- https://nuxt.com/docs/4.x/api/commands/typecheck
- https://nuxt.com/docs/4.x/api/commands/upgrade
- https://nuxt.com/docs/4.x/api/commands/analyze
- https://nuxt.com/docs/4.x/getting-started/testing
- https://nuxt.com/docs/4.x/guide/best-practices/hydration
- https://nuxt.com/docs/4.x/guide/best-practices/accessibility
- https://nuxt.com/docs/guide/concepts/typescript (Nuxt TypeScript concepts; project references, `typescript.typeCheck`, strict default)
- https://eslint.nuxt.com/packages/module
- https://eslint.nuxt.com/packages/config
- https://eslint.nuxtjs.org.cn/packages/plugin (`nuxt/prefer-import-meta`)
- https://eslint.vuejs.org/user-guide/
- https://eslint.vuejs.org/rules/
- https://newreleases.io/project/npm/eslint-plugin-vue/release/10.0.0
- https://eslint.org/docs/latest/use/migrate-to-10.0.0
- https://eslint.org/blog/2026/02/eslint-v10.0.0-released/
- https://typescript-eslint.io/getting-started/typed-linting
- https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/
- https://github.com/vuejs/language-tools/issues/6156
- https://github.com/vuejs/language-tools/discussions/6121
- https://golar.dev/modes/typecheck/
- https://github.com/NikhilVerma/vue-tsgo
- https://vitest.dev/blog/vitest-5.html
- https://vitest.dev/guide/cli
- https://vitest.dev/config/coverage
- https://github.com/sverweij/dependency-cruiser
- https://github.com/sverweij/dependency-cruiser/blob/main/doc/options-reference.md
- https://knip.dev/
- https://github.com/vuejs/tsconfig
- https://github.com/nuxt/a11y
- https://github.com/chaance/vitest-axe
- https://github.com/snyk-labs/lockfile-lint
- https://vue-a11y.github.io/eslint-plugin-vuejs-accessibility/
- https://unpkg.com/eslint-plugin-vuejs-accessibility@2.6.0/dist/index.js (verified `configs['flat/recommended']`)
- https://nodejs.org/dist/index.json (Node LTS "Krypton" v24.20.0)
- registry.npmjs.org package metadata for: nuxt, vue, eslint, eslint-plugin-vue, typescript-eslint, vue-tsc, typescript, @nuxt/eslint, vitest, @nuxt/test-utils, @vue/test-utils, prettier, knip, dependency-cruiser, @vitest/coverage-v8, @playwright/test, @axe-core/playwright, vitest-axe, size-limit, nuxi, eslint-plugin-vuejs-accessibility, typescript-native-bridge, golar, ts-prune, depcheck, pnpm

## Currency Baseline

- **Nuxt 4 (current major):** Scaffold with the `app/` directory layout (`app/components`, `app/pages`) and shared types in `shared/`; Nuxt 3 is end-of-life, so do not pin new work to v3 conventions.
