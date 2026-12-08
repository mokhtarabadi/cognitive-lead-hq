## Strict Baseline Config

Create these files at the repo root. Exact strict settings:

**`.nvmrc` / `.node-version`** — both contain the single line `24.20.0`.

**`package.json`** — pinning + script surface (all scripts fail fast). Run `corepack prepare pnpm@12.5.1 --activate` to generate the `+sha512…` hash; do not hand-edit it:

```jsonc
{
  "packageManager": "pnpm@12.5.1",
  "engines": { "node": ">=24.20.0 <25", "pnpm": ">=12.5.1" },
  "devDependencies": {
    "typescript": "npm:@typescript/typescript6@6.0.2",
    "typescript-7": "npm:typescript@7.0.2",
  },
  "pnpm": {
    "onlyBuiltDependencies": [],
    "peerDependencyRules": {
      "allowedVersions": { "eslint-plugin-jsx-a11y>eslint": "10" },
    },
  },
  "scripts": {
    "format:check": "prettier --check .",
    "lint": "eslint . --max-warnings=0 --cache",
    "typecheck": "tsc --noEmit",
    "typecheck:native": "node ./node_modules/typescript-7/bin/tsc --noEmit",
    "arch": "steiger ./src --fail-on-warnings",
    "graph": "depcruise --config .dependency-cruiser.cjs src",
    "deadcode": "knip --treat-config-hints-as-errors",
    "audit": "audit-ci --config ./audit-ci.jsonc",
    "test": "vitest run --coverage",
    "build": "vite build",
    "size": "size-limit",
    "e2e": "playwright test",
  },
}
```

**`.npmrc`** — the actual strict install policy:

```ini
strict-peer-dependencies=true
auto-install-peers=false
save-exact=true
verify-deps-before-run=true
```

**`tsconfig.json`** — TS 6/7 defaults are already strict (`strict`, `module: esnext`,
`target: es2025`), but pin them explicitly and add the non-default strict flags; also
compensate for the new `types: []` and `rootDir: .` defaults:

```jsonc
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true,
    "noPropertyAccessFromIndexSignature": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "allowUnreachableCode": false,
    "allowUnusedLabels": false,
    "useUnknownInCatchVariables": true,
    "verbatimModuleSyntax": true,
    "isolatedModules": true,
    "moduleDetection": "force",
    "noUncheckedSideEffectImports": true,
    "forceConsistentCasingInFileNames": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "target": "es2025",
    "lib": ["ES2025", "DOM", "DOM.Iterable"],
    "types": ["vite/client"],
    "rootDir": "./src",
    "noEmit": true,
    "skipLibCheck": true,
    "jsx": "react-jsx",
  },
  "include": ["src"],
}
```

`tsconfig.node.json` covers `vite.config.ts`, `eslint.config.mjs`, `playwright.config.ts`
with `"types": ["node"]` and `"lib": ["ES2025"]`.

**`eslint.config.mjs`** — flat config, typed linting via `projectService` (NOT the removed
`parserOptions.project`), strict variants, compiler rules last-but-one, Prettier last:

```js
// @ts-check
import js from "@eslint/js";
import { defineConfig } from "eslint/config";
import tseslint from "typescript-eslint";
import reactHooks from "eslint-plugin-react-hooks";
import jsxA11y from "eslint-plugin-jsx-a11y";
import reactRefresh from "eslint-plugin-react-refresh";
import vitest from "@vitest/eslint-plugin";
import prettier from "eslint-config-prettier";

export default defineConfig([
  { ignores: ["dist", "coverage", "playwright-report", "test-results"] },
  {
    files: ["**/*.{ts,tsx}"],
    extends: [
      js.configs.recommended,
      tseslint.configs.strictTypeChecked,
      tseslint.configs.stylisticTypeChecked,
      reactHooks.configs.flat["recommended-latest"], // all React Compiler rules on
      jsxA11y.flatConfigs.strict,
    ],
    languageOptions: {
      parserOptions: {
        projectService: true,
        tsconfigRootDir: import.meta.dirname,
      },
    },
    plugins: { "react-refresh": reactRefresh },
    rules: {
      "react-refresh/only-export-components": [
        "error",
        { allowConstantExport: true },
      ],
      "@typescript-eslint/no-explicit-any": "error",
      "@typescript-eslint/no-unsafe-assignment": "error",
      "@typescript-eslint/explicit-module-boundary-types": "error",
    },
  },
  {
    files: ["src/**/*.{test,spec}.{ts,tsx}"],
    extends: [vitest.configs.recommended],
    rules: {
      "vitest/no-focused-tests": "error",
      "vitest/no-disabled-tests": "error",
    },
  },
  prettier, // MUST stay last
]);
```

`reactHooks.configs.flat['recommended-latest']` enables the compiler rules
`react-hooks/purity`, `/immutability`, `/refs`, `/set-state-in-effect`,
`/set-state-in-render`, `/preserve-manual-memoization`, `/static-components`,
`/incompatible-library` — use `configs.flat.recommended` instead if the compiler is off.

**`.prettierrc`** — `{ "singleQuote": true, "trailingComma": "all", "printWidth": 100 }`
plus `.prettierignore` (`dist`, `coverage`, lockfile, `playwright-report`).
Run it as `prettier --check .` — never `prettier --write` inside a gate.

**`steiger.config.ts`** — FSD-native rules; keep warnings fatal:

```ts
import { defineConfig } from "steiger";
import fsd from "@feature-sliced/steiger-plugin";
export default defineConfig([...fsd.configs.recommended]);
```

Run `steiger ./src --fail-on-warnings`. This enforces `fsd/public-api` (every slice must
export through `index.ts`), `fsd/forbidden-imports` (no imports from higher layers, no
cross-imports between same-layer slices), `fsd/no-public-api-sidestep` (no deep imports
into a slice's internals), `fsd/no-reserved-folder-names`, `fsd/insignificant-slice`.

**`.dependency-cruiser.cjs`** — graph hygiene that Steiger does not cover:

```js
module.exports = {
  forbidden: [
    {
      name: "no-circular",
      severity: "error",
      from: {},
      to: { circular: true },
    },
    { name: "no-orphans", severity: "error", from: { orphan: true }, to: {} },
    {
      name: "not-to-unresolvable",
      severity: "error",
      from: {},
      to: { couldNotResolve: true },
    },
  ],
  options: {
    tsConfig: { fileName: "tsconfig.json" },
    doNotFollow: { path: "node_modules" },
    tsPreCompilationDeps: true,
  },
};
```

Run `depcruise --config .dependency-cruiser.cjs src`.

**`knip.json`** — dead code + unused deps; make the FSD public API the entry points:

```jsonc
{
  "entry": ["src/main.tsx", "src/app/**/index.ts"],
  "project": ["src/**/*.{ts,tsx}"],
  "ignoreDependencies": [],
  "rules": {
    "files": "error",
    "dependencies": "error",
    "unlisted": "error",
    "exports": "error",
    "types": "error",
  },
}
```

Run `knip --treat-config-hints-as-errors`. Do NOT use `--strict` on a single-package SPA —
it flips production mode and stops reporting unused `devDependencies`.

**`vitest.config.ts`** — Vitest 5, jsdom (axe-safe), thresholds are the gate:

```ts
import { defineConfig } from "vitest/config";
export default defineConfig({
  test: {
    environment: "jsdom",
    setupFiles: ["./vitest.setup.ts"],
    globals: true,
    restoreMocks: true,
    clearMocks: true,
    unstubGlobals: true,
    coverage: {
      provider: "v8",
      include: ["src/**/*.{ts,tsx}"],
      exclude: ["src/**/*.d.ts", "src/main.tsx", "src/**/index.ts"],
      reporter: ["text", "lcov"],
      thresholds: {
        lines: 85,
        functions: 85,
        branches: 80,
        statements: 85,
        perFile: { lines: 70, functions: 70, branches: 60, statements: 70 },
      },
    },
  },
});
```

**`vitest.setup.ts`** — `import '@testing-library/jest-dom/vitest';` then
`import { toHaveNoViolations } from 'jest-axe'; expect.extend(toHaveNoViolations);`
Component tests use `@testing-library/react` + `@testing-library/user-event` and query by
role (`getByRole`, `findByRole`); a11y assertions call `axe(container)` from `jest-axe`.

**`playwright.config.ts`** — `forbidOnly: !!process.env.CI`, `retries: process.env.CI ? 2 : 0`,
`workers: process.env.CI ? 1 : undefined`, `use: { trace: 'on-first-retry' }`,
`webServer: { command: 'vite preview --port 4173', url: 'http://localhost:4173' }`.
E2E a11y uses `AxeBuilder` from `@axe-core/playwright`.

**`size-limit.config.mjs`** — hard budgets, checked after `vite build`:

```js
export default [
  { path: "dist/assets/index-*.js", limit: "180 kB", gzip: true },
  { path: "dist/assets/*.css", limit: "40 kB", gzip: true },
];
```

**`audit-ci.jsonc`**:

```jsonc
{
  "package-manager": "pnpm",
  "audit-level": "high",
  "allowlist": [],
  "report-type": "important",
}
```

**`vite.config.ts`** — Vite 8 names (see traps), analyzer, no sourcemaps in prod:

```ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { visualizer } from "rollup-plugin-visualizer";
export default defineConfig({
  plugins: [
    react(),
    visualizer({
      filename: "dist/stats.html",
      gzipSize: true,
      brotliSize: true,
    }),
  ],
  build: {
    sourcemap: false,
    chunkSizeWarningLimit: 500,
    rolldownOptions: {
      output: {
        manualChunks: (id) =>
          id.includes("node_modules") ? "vendor" : undefined,
      },
    },
  },
});
```

## Mandatory Gate Order

Fail-fast, cheapest first. Run each as its own CI step so the first failure stops the chain.

1. `corepack enable && node --version && pnpm --version` — preflight; expect `v24.20.0` / `12.5.1`.
2. `pnpm install --frozen-lockfile --strict-peer-dependencies` — immutable install; fails on drift or phantom peers.
3. `pnpm exec lockfile-lint --path pnpm-lock.yaml --type pnpm --allowed-hosts npm --validate-https` — lockfile provenance and HTTPS check; fails on non-HTTPS or unexpected registry.
4. `pnpm exec prettier --check .`
5. `pnpm exec eslint . --max-warnings=0 --cache`
6. `pnpm exec tsc --noEmit` — TypeScript 6.0.2 parity check (same engine typescript-eslint uses; the `typescript` package is the v6 alias so the parser peer `>=4.8.4 <6.1.0` resolves).
7. `node ./node_modules/typescript-7/bin/tsc --noEmit` — TypeScript 7 native typecheck (fast; explicit path into the aliased `typescript-7` package because pnpm exposes no `tsc6` bin).
8. `pnpm exec steiger ./src --fail-on-warnings`
9. `pnpm exec depcruise --config .dependency-cruiser.cjs src`
10. `pnpm exec knip --treat-config-hints-as-errors`
11. `pnpm exec audit-ci --config ./audit-ci.jsonc`
12. `pnpm exec vitest run --coverage`
13. `pnpm exec vite build`
14. `pnpm exec size-limit`
15. `pnpm exec playwright test`
16. `pnpm dlx npm-check-updates@23.1.0 --errorLevel 1` — optional currency report (non-blocking owner).

## Hallucination Traps to Block

Concrete failure modes an AI generates on this exact stack, and the gate step that catches each:

| Trap (what an AI writes from stale memory)                                    | Why it is wrong in 2026                                                                                                                                                    | Caught by                                                 |
| ----------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| `"typescript": "^5.x"` or `"^7.0.2"` in devDependencies                       | typescript-eslint 8.70.1 peer is `>=4.8.4 <6.1.0`; TS 7 support issue #12518 was closed _not planned_. TS 7 breaks the typed-lint program (`getWatchProgramsForProjects`). | Step 2 (peer resolution) and Step 4 (parser crash)        |
| Running only `tsc --noEmit` and assuming lint covers types                    | Vite 8 does not typecheck on `vite build`; type errors ship silently.                                                                                                      | Steps 5 + 6 before build                                  |
| `.eslintrc.json` / `"eslintConfig"` in package.json / `--ext .ts`             | Legacy config was removed in ESLint 10; `--ext` was removed with flat config.                                                                                              | Step 4 fails immediately                                  |
| `parserOptions: { project: true }`                                            | Deprecated for typed linting; current form is `parserOptions.projectService: true`.                                                                                        | Step 4 (type-aware rules silently stop firing if mis-set) |
| `setupFilesAfterEach`, `eslint-env mocks`, `--rulesdir`                       | Removed/erroring in ESLint 10.                                                                                                                                             | Step 4                                                    |
| `build.rollupOptions` / `transformWithEsbuild` / `esbuild: {}` in Vite config | Renamed in Vite 8: `build.rolldownOptions`, `transformWithOxc`, `oxc: {}`. Old names warn (and will be removed); `worker.rollupOptions` → `worker.rolldownOptions`.        | Step 12 (deprecation warning + build)                     |
| Object-form `manualChunks: { vendor: [...] }`                                 | Rolldown does not support the object form — only the function form.                                                                                                        | Step 12 (build error)                                     |
| `import { x } from '@/features/auth/ui/LoginForm'` (deep slice import)        | Violates FSD public API and `no-public-api-sidestep`.                                                                                                                      | Step 7                                                    |
| `features/cart` importing `features/product`                                  | Same-layer cross-import violates the FSD import rule.                                                                                                                      | Step 7 (`fsd/forbidden-imports`)                          |
| Component test env set to `happy-dom`                                         | axe-core's `Node.prototype.isConnected` check breaks under happy-dom, so a11y assertions pass vacuously.                                                                   | Step 11 with `environment: 'jsdom'`                       |
| Importing `vitest-axe` and calling `.toHaveNoViolations()`                    | npm `vitest-axe` is `0.1.0` (4 years old); matchers may be undefined → tests pass without asserting.                                                                       | Step 11 (`jest-axe` + explicit `expect.extend`)           |
| Fake timers left on around `axe()`                                            | axe times out when `setTimeout` is mocked; results become empty and pass.                                                                                                  | Step 11 (axe assertions)                                  |
| `@testing-library/react` queried by `container.querySelector`                 | Bypasses a11y roles and hides broken markup.                                                                                                                               | Step 4 (`jsx-a11y`) + Step 11 (role queries).             |
| `expect(true).toBe(true)` / snapshot-only tests to raise coverage             | Coverage thresholds measure lines executed, not assertions; per-file thresholds limit the damage.                                                                          | Step 11 (`coverage.thresholds.perFile`)                   |
| `tsconfig` relying on `types` auto-loading all `@types/*`                     | TypeScript 6.0 changed `types` default to `[]`; globals vanish (`process`, `describe`) without an explicit list.                                                           | Steps 5 + 6                                               |
| `"outDir": "dist"` without `"rootDir": "./src"`                               | TS 6.0 defaults `rootDir` to the tsconfig dir → emit lands in `dist/src/`.                                                                                                 | Step 5/6 emit paths, build smoke                          |
| `moduleResolution: "node"`, `target: "es5"`, `assert { type: 'json' }`        | ES5 deprecated; `assert` replaced by `with` in TS 6/7; `node` resolution deprecated.                                                                                       | Steps 5 + 6                                               |
| Adding a dep to `package.json` without installing, or leaving `let x` unused  | Drift between manifest and code.                                                                                                                                           | Step 9 (`knip` `unlisted`, `dependencies`, `exports`)     |
| Committing `pnpm-lock.yaml` changes while `strict-peer-dependencies=false`    | Phantom/duplicated packages, non-reproducible CI.                                                                                                                          | Step 2                                                    |
| `size-limit` config pointing at `dist/index.js` after a Vite rename           | Budgets silently check a non-existent file.                                                                                                                                | Step 13 (size-limit errors on missing path)               |
| `playwright test` without `forbidOnly`                                        | A committed `.only` skips the rest of the suite and CI stays green.                                                                                                        | Step 14 (`forbidOnly: !!process.env.CI`)                  |

## Evidence to Record

Paste the raw command output into the task's Verification Evidence block. Every row is a
separate gate; `$?` must be `0` for PASS.

| Gate            | Exact command                                               | Expected result                                           | Exit code |
| --------------- | ----------------------------------------------------------- | --------------------------------------------------------- | --------- |
| Install         | `pnpm install --frozen-lockfile --strict-peer-dependencies` | `Lockfile is up to date` / `Done`; no peer errors         | 0         |
| Format          | `pnpm exec prettier --check .`                              | `All matched files use Prettier code style!`              | 0         |
| Lint            | `pnpm exec eslint . --max-warnings=0 --cache`               | no output; zero warnings                                  | 0         |
| Typecheck (TS6) | `pnpm exec tsc --noEmit`                                    | no diagnostics                                            | 0         |
| Typecheck (TS7) | `node ./node_modules/typescript-7/bin/tsc --noEmit`         | no diagnostics                                            | 0         |
| FSD             | `pnpm exec steiger ./src --fail-on-warnings`                | `✔ No problems found` (0 errors, 0 warnings)              | 0         |
| Graph           | `pnpm exec depcruise --config .dependency-cruiser.cjs src`  | `no dependency violations found`                          | 0         |
| Dead code       | `pnpm exec knip --treat-config-hints-as-errors`             | `No issues found`                                         | 0         |
| Vulns           | `pnpm exec audit-ci --config ./audit-ci.jsonc`              | no advisories at/above `high`                             | 0         |
| Unit + coverage | `pnpm exec vitest run --coverage`                           | all suites pass; coverage table ≥ thresholds              | 0         |
| Build           | `pnpm exec vite build`                                      | `built in <n>ms`; `dist/index.html` + hashed assets exist | 0         |
| Budgets         | `pnpm exec size-limit`                                      | each entry `Size limit: Passed`                           | 0         |
| E2E             | `pnpm exec playwright test`                                 | `N passed` (no skipped-only run)                          | 0         |

Record also: `node --version` (`v24.20.0`), `pnpm --version` (`12.5.1`), and
`pnpm exec tsc --version` (`Version 6.0.2`). If any gate is intentionally waived, record
the waiver, the owner, and an expiry date in the task file.

<!-- sources -->

- npm registry dist-tags (`https://registry.npmjs.org/-/package/<pkg>/dist-tags`) and `https://registry.npmjs.org/<pkg>/latest` for every pinned package
- GitHub Releases API (`https://api.github.com/repos/<owner>/<repo>/releases/latest`) for TypeScript, ESLint, typescript-eslint, Vite, Vitest, Playwright, Knip, eslint-plugin-boundaries, Prettier, Node
- TypeScript 7: https://devblogs.microsoft.com/typescript/announcing-typescript-7-0 , https://devblogs.microsoft.com/typescript/announcing-typescript-7-0-rc , https://www.infoq.com/news/2026/08/typescript-7-released
- TypeScript 6.0 breaking changes: https://devblogs.microsoft.com/typescript/announcing-typescript-6-0 , https://www.typescriptlang.org/docs/handbook/release-notes/typescript-6-0.html
- typescript-eslint TS7 gap: https://github.com/typescript-eslint/typescript-eslint/issues/12518 , https://github.com/typescript-eslint/typescript-eslint/releases , https://typescript-eslint.io/users/configs , https://typescript-eslint.io/linting/typed-linting/
- ESLint 10: https://eslint.org/blog/2026/02/eslint-v10.0.0-released , https://eslint.org/docs/latest/use/migrate-to-10.0.0 , https://eslint.org/blog/2026/06/eslint-v10.6.0-released , https://eslint.org/docs/latest/versions/
- react-hooks v7 flat/compiler configs: https://github.com/react/react/tree/main/packages/eslint-plugin-react-hooks , https://github.com/facebook/react/blob/main/packages/eslint-plugin-react-hooks/CHANGELOG.md
- jsx-a11y ESLint 10: https://github.com/jsx-eslint/eslint-plugin-jsx-a11y , https://github.com/jsx-eslint/eslint-plugin-jsx-a11y/issues/1075 , https://dev.to/booyaka101/eslint-plugin-jsx-a11y-says-it-doesnt-support-eslint-10-it-does-380f
- eslint-plugin-import replacement: https://github.com/un-ts/eslint-plugin-import-x , https://github.com/e18e/module-replacements/blob/main/docs/modules/eslint-plugin-import.md
- FSD import rules: https://feature-sliced.design/docs/guides/issues/cross-imports , https://github.com/feature-sliced/steiger , https://github.com/feature-sliced/steiger/blob/master/packages/steiger-plugin-fsd/src/forbidden-imports/README.md
- dependency-cruiser rules: https://github.com/sverweij/dependency-cruiser/blob/main/doc/rules-reference.md
- Knip: https://knip.dev/overview/getting-started , https://knip.dev/reference/cli
- Supply chain: https://github.com/IBM/audit-ci , https://github.com/lirantal/lockfile-lint (pnpm FAQ) , https://github.com/jeemok/better-npm-audit , https://pnpm.io/npmrc
- Vitest 5 + coverage: https://vitest.dev/config/coverage , https://vitest.dev/guide/migration , https://traceary.com/vitest
- Accessibility in tests: https://github.com/chaance/vitest-axe , https://github.com/nickcolley/jest-axe , https://www.javascript-testing.com/component-integration-testing-frameworks/accessibility-testing-for-components/automating-axe-accessibility-checks-in-vitest
- Playwright 1.63.0: https://github.com/microsoft/playwright/releases
- Vite 8: https://vite.dev/blog/announcing-vite8 , https://vite.dev/blog/announcing-vite8-1 , https://vite.dev/config/build-options , https://github.com/vitejs/vite/blob/main/packages/vite/CHANGELOG.md
- Node LTS: https://nodejs.org/en/blog/release , https://endoflife.date/nodejs
- Bundle budgets: https://github.com/ai/size-limit , https://github.com/btd/rollup-plugin-visualizer

## Currency Baseline

- **React 19:** Baseline React 19 (`useActionState`, `useOptimistic`, ref-as-prop); with React Compiler v1.0 available, keep manual `memo`/`useMemo`/`useCallback` to profiled bottlenecks only.
