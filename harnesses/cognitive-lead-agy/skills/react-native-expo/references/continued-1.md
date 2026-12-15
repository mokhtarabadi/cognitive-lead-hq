## Hallucination Traps to Block

| AI failure mode (very common)                                                                                                                    | Check that catches it                                                                                          |
| ------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------- |
| Pins `react-native@0.87.1` / `react-native@latest` (npm latest) instead of SDK 57's `0.86.3`                                                     | Step 3 `CI=1 npx expo install --check`                                                                         |
| Pins `react@19.3.0` / `@types/react@19.3.0` instead of `19.2.3` / `~19.2.2`                                                                      | Step 3 + Step 7                                                                                                |
| Pins `react-native-safe-area-context@5.10.0`, `reanimated@4.7.0`, `worklets@0.13.0` (npm latest) instead of SDK pins `~5.7.0`, `4.5.1`, `0.10.1` | Step 3                                                                                                         |
| Installs `typescript@7.0.2` as `typescript` → typescript-eslint peer `>=4.8.4 <6.1.0` breaks                                                     | `npm ls typescript`; Step 6 fails to load typed config                                                         |
| TS 7 `types` defaults to `[]` → `jest`/`node` globals undefined                                                                                  | Step 7 (`Cannot find name 'describe'`)                                                                         |
| Writes `target: "es5"` or `downlevelIteration` in tsconfig (removed in TS 7)                                                                     | Step 7 hard error                                                                                              |
| Writes legacy `.eslintrc.json` / `ESLINT_USE_FLAT_CONFIG` instead of `eslint.config.js`                                                          | Step 6; `npx eslint --print-config app/index.tsx`                                                              |
| Imports `eslint-config-expo` (legacy) instead of `eslint-config-expo/flat`                                                                       | Step 6 config resolution error                                                                                 |
| Adds `eslint-plugin-prettier` / `prettier/prettier` rule (deprecated pattern)                                                                    | Step 5 (Prettier is the single formatter) + Step 6                                                             |
| Pins `prettier-plugin-tailwindcss@0.8.1` with NativeWind 4 / Tailwind 3                                                                          | Step 5 plugin error; pin `0.5.14`                                                                              |
| Installs `nativewind@5.0.0-rc.0` (RC) or `react-native-css` v3                                                                                   | Step 3 / Step 14 build failure; pin `nativewind@4.2.7`                                                         |
| Uses `react-native-testing-library` (renamed/archived name) or `@testing-library/jest-native` (deprecated matchers)                              | `npm ls`; Step 10 import error                                                                                 |
| RNTL 14 without the `test-renderer@^1.0.0` peer (installs `react-test-renderer` instead)                                                         | Step 10 render failure                                                                                         |
| Recommends `ts-prune` / `depcheck` / `unimported` for dead code                                                                                  | Step 9 is `knip --strict`; `npm ls ts-prune depcheck` must be empty                                            |
| Runs `expo build` / `expo publish` / global `expo-cli` (all removed)                                                                             | `npx expo --help`; only `eas build` / `eas update` exist                                                       |
| Runs `npx expo prebuild` expecting an incremental native update — SDK 57 **cleans by default**                                                   | `EXPO_NO_GIT_STATUS=1`; use `npx expo prebuild --no-clean` intentionally                                       |
| `main` set to `index.js` instead of `expo-router/entry`                                                                                          | Step 4 expo-doctor + Step 14 export                                                                            |
| Missing `expo.scheme` (Expo Router deep links)                                                                                                   | Step 4 expo-doctor                                                                                             |
| `experiments.typedRoutes` on but `.expo/types/router.d.ts` never generated in CI → `tsc` include glob misses                                     | Step 7 must run AFTER a generation command (`npx expo start`/`npx expo export`); or the include resolves empty |
| `jest` preset `"react-native"` instead of `"jest-expo"`                                                                                          | Step 10 transform failures on Expo modules                                                                     |
| No `coverageThreshold` → gate passes with zero tests                                                                                             | Step 10 (threshold breach exits non-zero)                                                                      |
| `--passWithNoTests` added to silence empty suites                                                                                                | Step 10 flag audit; remove it                                                                                  |
| `eas.json` uses removed `releaseChannel` instead of `channel`                                                                                    | Step 13 `eas config` validation                                                                                |
| `newArchEnabled: false` / third-party module without New Architecture support (Legacy removed in SDK 55)                                         | Step 4 expo-doctor                                                                                             |
| Imports native code by editing `ios/`/`android/` or `Podfile` (banned by SKILL.md)                                                               | Step 8 (native dirs not in graph) + Step 4 CNG check                                                           |
| Recommends `vitest` for RN unit tests (no official Metro/RN preset)                                                                              | Step 10 uses `jest-expo`; `npm ls vitest` must be empty                                                        |
| Recommends Detox for E2E (no Expo-official support, heavy native config)                                                                         | Step 15 uses Maestro                                                                                           |

## Evidence to Record

Paste into the task's Verification Evidence block: exact command, observed result, exit code.

| #   | Command                                                                                                                                       | Expected result                                                                  | Exit code |
| --- | --------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- | --------- |
| 1   | `node -v`                                                                                                                                     | `v24.21.0`                                                                       | `0`       |
| 2   | `npm ci`                                                                                                                                      | `added N packages` and no `ERESOLVE`/`EBADENGINE`                                | `0`       |
| 3   | `CI=1 npx expo install --check`                                                                                                               | `Dependencies are up to date` (no version list)                                  | `0`       |
| 4   | `npx expo-doctor@latest`                                                                                                                      | `No issues detected`                                                             | `0`       |
| 5   | `npx prettier --check .`                                                                                                                      | `All matched files use Prettier code style!`                                     | `0`       |
| 6   | `npx eslint . --max-warnings=0`                                                                                                               | no output                                                                        | `0`       |
| 7   | `npx tsc --noEmit`                                                                                                                            | no output; `npx tsc --version` → `Version 7.0.2`                                 | `0`       |
| 8   | `npx depcruise --config .dependency-cruiser.cjs --output-type err app components hooks services store`                                        | `no dependency violations found (N modules, M dependencies cruised)`             | `0`       |
| 9   | `npx knip --strict --reporter compact --no-progress`                                                                                          | `✂️ Excellent, Knip found no issues.`                                            | `0`       |
| 10  | `npx jest --ci --coverage --runInBand`                                                                                                        | `Tests: N passed` and `Jest: "global" coverage threshold for branches (80%) met` | `0`       |
| 11  | `npx lockfile-lint --path package-lock.json --type npm --validate-https --allowed-hosts npm`                                                  | `validating... no issues detected`                                               | `0`       |
| 12  | `npx audit-ci --high`                                                                                                                         | `Passed audit`; `npm audit signatures` → `verified N packages`                   | `0`       |
| 13  | `npx expo config --type public --json > /dev/null && npx eas-cli@24.7.0 config -p android -e production --json --non-interactive > /dev/null` | valid JSON, no schema errors                                                     | `0`       |
| 14  | `npx expo export --platform all --output-dir dist`                                                                                            | `Exported: dist`; record `du -sh dist` byte delta                                | `0`       |
| 15  | `maestro test .maestro/`                                                                                                                      | `Flow Passed` for every flow                                                     | `0`       |

<!-- sources -->

- https://registry.npmjs.org/-/package/expo/dist-tags
- https://registry.npmjs.org/-/package/react-native/dist-tags
- https://registry.npmjs.org/-/package/react/dist-tags
- https://registry.npmjs.org/-/package/@types/react/dist-tags
- https://registry.npmjs.org/-/package/typescript/dist-tags
- https://registry.npmjs.org/-/package/@typescript/typescript6/dist-tags
- https://registry.npmjs.org/-/package/eslint/dist-tags
- https://registry.npmjs.org/-/package/eslint-config-expo/dist-tags
- https://registry.npmjs.org/-/package/typescript-eslint/dist-tags
- https://registry.npmjs.org/-/package/prettier/dist-tags
- https://registry.npmjs.org/-/package/prettier-plugin-tailwindcss/dist-tags
- https://registry.npmjs.org/-/package/jest/dist-tags
- https://registry.npmjs.org/-/package/jest-expo/dist-tags
- https://registry.npmjs.org/-/package/@testing-library/react-native/dist-tags
- https://registry.npmjs.org/-/package/test-renderer/dist-tags
- https://registry.npmjs.org/-/package/@testing-library/jest-native/dist-tags
- https://registry.npmjs.org/-/package/eslint-plugin-react-hooks/dist-tags
- https://registry.npmjs.org/-/package/eslint-plugin-react-native/dist-tags
- https://registry.npmjs.org/-/package/eslint-plugin-react-native-a11y/dist-tags
- https://registry.npmjs.org/-/package/eslint-plugin-jsx-a11y/dist-tags
- https://registry.npmjs.org/-/package/eslint-plugin-import/dist-tags
- https://registry.npmjs.org/-/package/eslint-plugin-import-x/dist-tags
- https://registry.npmjs.org/-/package/eslint-plugin-boundaries/dist-tags
- https://registry.npmjs.org/-/package/eslint-plugin-testing-library/dist-tags
- https://registry.npmjs.org/-/package/eslint-plugin-jest/dist-tags
- https://registry.npmjs.org/-/package/eslint-config-prettier/dist-tags
- https://registry.npmjs.org/-/package/dependency-cruiser/dist-tags
- https://registry.npmjs.org/-/package/knip/dist-tags
- https://registry.npmjs.org/-/package/depcheck/dist-tags
- https://registry.npmjs.org/-/package/ts-prune/dist-tags
- https://registry.npmjs.org/-/package/expo-doctor/dist-tags
- https://registry.npmjs.org/-/package/eas-cli/dist-tags
- https://registry.npmjs.org/-/package/expo-atlas/dist-tags
- https://registry.npmjs.org/-/package/lockfile-lint/dist-tags
- https://registry.npmjs.org/-/package/audit-ci/dist-tags
- https://registry.npmjs.org/-/package/@lavamoat/allow-scripts/dist-tags
- https://registry.npmjs.org/-/package/sherif/dist-tags
- https://registry.npmjs.org/-/package/syncpack/dist-tags
- https://registry.npmjs.org/-/package/nativewind/dist-tags
- https://registry.npmjs.org/-/package/tailwindcss/dist-tags
- https://registry.npmjs.org/-/package/react-native-css-interop/dist-tags
- https://registry.npmjs.org/-/package/babel-preset-expo/dist-tags
- https://registry.npmjs.org/-/package/vitest/dist-tags
- https://registry.npmjs.org/-/package/oxlint/dist-tags
- https://registry.npmjs.org/-/package/@biomejs/biome/dist-tags
- https://registry.npmjs.org/-/package/pnpm/dist-tags
- https://registry.npmjs.org/-/package/npm/dist-tags
- https://registry.npmjs.org/-/package/bun/dist-tags
- https://registry.npmjs.org/-/package/detox/dist-tags
- https://registry.npmjs.org/-/package/eslint-plugin-expo/dist-tags
- https://registry.npmjs.org/-/package/babel-plugin-react-compiler/dist-tags
- https://registry.npmjs.org/-/package/react-compiler-healthcheck/dist-tags
- https://registry.npmjs.org/expo/latest
- https://registry.npmjs.org/eslint-config-expo/57.0.2
- https://registry.npmjs.org/typescript-eslint/latest
- https://registry.npmjs.org/@typescript-eslint%2Feslint-plugin/8.70.1
- https://registry.npmjs.org/eslint-plugin-import/2.32.0
- https://registry.npmjs.org/eslint-plugin-react/latest
- https://registry.npmjs.org/@testing-library/react-native/14.0.1
- https://registry.npmjs.org/jest-expo/57.0.5
- https://registry.npmjs.org/expo-template-default/latest
- https://registry.npmjs.org/expo-template-default/57.0.26
- https://raw.githubusercontent.com/expo/expo/sdk-57/packages/expo/bundledNativeModules.json
- https://raw.githubusercontent.com/expo/expo/sdk-57/packages/eslint-config-expo/package.json
- https://docs.expo.dev/more/expo-cli.md
- https://docs.expo.dev/guides/using-eslint.md
- https://docs.expo.dev/guides/typescript.md
- https://docs.expo.dev/develop/unit-testing.md
- https://docs.expo.dev/develop/tools.md
- https://docs.expo.dev/build/eas-json.md
- https://docs.expo.dev/eas/cli.md
- https://docs.expo.dev/guides/react-compiler.md
- https://docs.expo.dev/guides/analyzing-bundles.md
- https://docs.expo.dev/router/reference/typed-routes.md
- https://docs.expo.dev/tutorial/cicd/e2e-tests.md
- https://expo.dev/changelog/sdk-57
- https://eslint.org/docs/latest/use/migrate-to-10.0.0
- https://devblogs.microsoft.com/typescript/announcing-typescript-7-0-rc/
- https://www.nativewind.dev/docs/getting-started/installation
- https://knip.dev/features/production-mode
- https://raw.githubusercontent.com/sverweij/dependency-cruiser/main/doc/cli.md
- https://raw.githubusercontent.com/lirantal/lockfile-lint/master/packages/lockfile-lint/README.md
- https://github.com/mobile-dev-inc/maestro/releases.atom
- https://nodejs.org/dist/index.json

## Currency Baseline

- **New Architecture default:** Target the React Native New Architecture (Fabric/TurboModules), default in current Expo SDKs; verify third-party native modules support it (or ship a config plugin) before adopting.
