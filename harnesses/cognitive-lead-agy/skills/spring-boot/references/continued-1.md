## Hallucination Traps to Block

| AI failure mode                                                                                                      | The check that catches it                                                                                                                                     |
| -------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Writes `javax.validation.*` / `javax.persistence.*` (pre-Boot-3 memory).                                             | Compile fails; add ArchUnit `noClasses().should().dependOnClassesThat().resideInAPackage("javax..")`.                                                         |
| Restores removed Boot mock annotations `@MockBean` / `@SpyBean`.                                                     | Compile fails in Boot 4; add `forbiddenapis`/ArchUnit ban on `org.springframework.boot.test.mock.mockito.*`. Replace with `@MockitoBean` / `@MockitoSpyBean`. |
| Uses `spring-boot-starter-web` (deprecated → `spring-boot-starter-webmvc`).                                          | `./gradlew dependencyInsight --dependency spring-boot-starter-web`; CI fails when the deprecated starter is a direct dependency.                              |
| Imports Jackson 2 types (`com.fasterxml.jackson.databind.*`) under Boot 4's Jackson 3.                               | Compile fails; ban `com.fasterxml.jackson` via `forbiddenapis`. Boot 4 uses `tools.jackson.*`.                                                                |
| Pins Flyway 13.7.0 / Liquibase 5.0.4 while Boot 4.1.1 manages 12.4.0 / 5.0.3.                                        | `./gradlew dependencyInsight --dependency flyway-core`; `resolutionStrategy.failOnVersionConflict()` + lockfile.                                              |
| Adds `junit-platform-runner` / JUnit 4 rules (Testcontainers 1.x style).                                             | Dependency resolution fails (module removed in JUnit 6, JUnit 4 dropped in Testcontainers 2.0); ban `org.junit.rules.*`.                                      |
| Field `@Autowired` injection, violating the SKILL's constructor-injection rule.                                      | ArchUnit `noFields().should().beAnnotatedWith(Autowired.class)`.                                                                                              |
| `domain/` importing Spring/JPA/adapters (hexagon inversion).                                                         | ArchUnit `onionArchitecture()` / `layeredArchitecture()` + `slices().matching("..domain.(*)..").should().beFreeOfCycles()`.                                   |
| Calls `Instant.now()` / `LocalDateTime.now()` in business logic instead of injected `Clock`.                         | ArchUnit `noClasses().that().resideInAPackage("..domain..").should().callMethod(Instant.class, "now")` and the same for `LocalDateTime`.                      |
| Puts `LocalDateTime`/`java.util.Date` in API DTOs.                                                                   | ArchUnit dependency rule scoped to `..adapter.inbound.dto..`; plus `@JsonFormat` only on `OffsetDateTime`.                                                    |
| Leaves a `@Mapper` field unmapped (manual mapping creep).                                                            | MapStruct `unmappedTargetPolicy = ReportingPolicy.ERROR` fails compilation.                                                                                   |
| Omits `-proc:full`; JDK 21+ emits an annotation-processing warning that `-Werror` turns into a failure.              | Step 3 exits non-zero until `-proc:full` is present (do not "fix" by removing `-Werror`).                                                                     |
| Invokes `google-java-format` directly; JDK 16+ throws `IllegalAccessError` without `--add-exports jdk.compiler/...`. | Always run through Spotless (`spotlessCheck`); ban raw GJF in scripts.                                                                                        |
| Uses gitleaks `detect` / `protect` (deprecated in 8.19).                                                             | CI script asserts `gitleaks git` / `gitleaks dir`; old subcommands are hidden and unsupported.                                                                |
| Uses PMD's pre-7 CLI (`pmd -d src -R ...`).                                                                          | Run `./gradlew pmdMain`; PMD 7 uses the unified `pmd check` subcommand.                                                                                       |
| Enables `--enable-preview` in the release build (bytecode/runtime mismatch).                                         | Compile the preview code in a separate source set only; `javap -verbose` minor version must be 69 (Java 25), not 65535.                                       |

## Evidence to Record

Paste each row into the task's Verification Evidence block verbatim.

| Command                                                                 | Expected result                                  | Exit code |
| ----------------------------------------------------------------------- | ------------------------------------------------ | --------- |
| `./gradlew --version`                                                   | `Gradle 9.7.1`, `Launcher JVM: 25`               | 0         |
| `./gradlew spotlessCheck`                                               | `BUILD SUCCESSFUL`, 0 reformatted files          | 0         |
| `./gradlew compileJava compileTestJava`                                 | `BUILD SUCCESSFUL`, no `error:`/`warning:` lines | 0         |
| `./gradlew test --tests '*ArchitectureTest'`                            | all ArchUnit rules pass; count of rules > 0      | 0         |
| `./gradlew checkstyleMain pmdMain spotbugsMain`                         | `BUILD SUCCESSFUL`, 0 violations                 | 0         |
| `./gradlew jacocoTestCoverageVerification`                              | `BUILD SUCCESSFUL` (line ≥ 0.80, branch ≥ 0.70)  | 0         |
| `./gradlew pitest`                                                      | mutation score ≥ 70%, no "no mutations found"    | 0         |
| `./gradlew flywayValidate`                                              | `Successfully validated N migrations`            | 0         |
| `gitleaks git --redact --exit-code 1`                                   | `no leaks found`                                 | 0         |
| `osv-scanner scan source --licenses -r .`                               | `No issues found`                                | 0         |
| `curl --fail .../actuator/health/readiness`                             | `{"status":"UP"}`                                | 0         |
| `git diff --exit-code gradle/verification-metadata.xml gradle.lockfile` | no diff after `--write-locks`                    | 0         |

## Archived / Deprecated / Superseded in 2026 — never recommend

- **gitleaks** — author declares the project _feature complete_; future releases are
  **security patches only**, and focus has shifted to **Betterleaks**. Keep 8.30.1 pinned for now,
  but track Betterleaks as the successor.
- **OWASP Dependency-Check** — not archived, but rejected as the primary SCA gate: since 9.0.0 it
  uses the NVD API and is **extremely slow without an NVD API key**; Sonatype OSS Index now
  requires **Sonatype Guide tokens** (enforced from Sept 2025, migration through 2026) or the
  analyzer silently disables itself. Use osv-scanner instead.
- **Maven 4.0.0** — still `4.0.0-rc-6` (not GA) in Sept 2026; do not pin. Stable Maven is 3.9.16.
- **Maven 3.8.x and older** — below Boot 4's 3.6.3 floor and unsupported; pin 3.9.16 if Maven is forced.
- **Spring Boot 3.5.x** — final 3.x line; OSS support ends and only commercial support remains. Migrate to 4.1.x.
- **JUnit 4 / Vintage-based harnesses** — JUnit 6 is the baseline; `junit-platform-runner` and
  `junit-platform-jfr` are removed, `org.junit.jupiter.migrationsupport` is deprecated for removal,
  and Testcontainers 2.0 dropped JUnit 4 entirely.
- **Undertow support** — removed from Spring Boot 4 (Servlet 6.1 baseline not met).
- **Spock integration** — removed from Spring Boot 4 (no Groovy 5 support).
- **Spring Session Hazelcast / MongoDB** — no longer managed by Boot 4 (moved to vendor projects).
- **Spring Retry dependency management** — removed from Boot 4; use Spring Framework's core retry.
- **maven-compiler-plugin 4.0.0-beta-5** — prerelease; pin the Boot-managed 3.15.0 (or 3.16.0 stable).
- **AssertJ 4.0.0-M1** — milestone; pin 3.27.7.
- **MapStruct 1.7.0-Beta2** — prerelease; pin 1.6.3.

## Breaking changes that silently fail if written from memory

- **Boot 4 starter renames:** `spring-boot-starter-web` → `spring-boot-starter-webmvc`;
  `spring-boot-starter-aop` → `spring-boot-starter-aspectj`; `spring-boot-starter-oauth2-*` →
  `spring-boot-starter-security-oauth2-*`; `spring-boot-starter-web-services` →
  `spring-boot-starter-webservices`. Flyway/Liquibase now need `spring-boot-starter-flyway` /
  `spring-boot-starter-liquibase`; health needs `spring-boot-health`.
- **Jackson 3:** package `com.fasterxml.jackson` → `tools.jackson` (annotations stay under
  `com.fasterxml.jackson.annotation`); `@JsonComponent` → `@JacksonComponent`;
  `Jackson2ObjectMapperBuilderCustomizer` → `JsonMapperBuilderCustomizer`;
  `spring.jackson.read/write.*` → `spring.jackson.json.read/write.*`.
- **JSpecify:** `org.springframework.lang.Nullable` is removed; use `org.jspecify.annotations.Nullable`.
- **`@EntityScan`** moved to `org.springframework.boot.persistence.autoconfigure.EntityScan`;
  `spring.dao.exceptiontranslation.enabled` → `spring.persistence.exceptiontranslation.enabled`.
- **Hibernate:** `hibernate-jpamodelgen` → `hibernate-processor`.
- **Optional deps** are excluded from Boot 4 uber jars; set `<includeOptional>true</includeOptional>`.
- **Classic uber-jar loader** removed; delete `<loaderImplementation>CLASSIC</loaderImplementation>`.
- **Liveness/readiness probes** are enabled by default in Boot 4; disable via
  `management.endpoint.health.probes.enabled=false`.
- **Error Prone flags:** must run on **JDK 21+** (2.42.0 is the last JDK-17 line); needs
  `-XDcompilePolicy=simple`, `--should-stop=ifError=FLOW`, and on JDK 21+
  `-XDaddTypeAnnotationsToSymbol=true`; forked/toolchain compiles additionally need the
  `--add-exports jdk.compiler/...` set.
- **osv-scanner V2:** command is `osv-scanner scan source -r <dir>` (V1 was `osv-scanner -r <dir>`);
  `fix` is experimental.
- **gitleaks:** `detect` → `git`, and `--no-git`/`--source` mapping → `dir`; both changed in v8.19.
- **PMD 7:** unified CLI `pmd check` (also `pmd cpd`, `pmd ast-dump`); ruleset paths changed.
- **Spotless 4.x lib / 3.10.2 plugin:** requires Java 17; `RemoveWildcardImportsStep` renamed to
  `ForbidWildcardImportsStep`; `googleJavaFormat` default is 1.28.0 on JVM 17, 1.30.0 on 21+, and
  at least 1.30.0 on 25+.
- **Testcontainers 2.0:** classes relocated and JUnit 4 removed; when using the Boot parent, remove
  any explicit Testcontainers 1.x BOM/version override.
- **Gradle 9:** runs on JVM 17–26 only (JVM 27 unsupported); toolchain 25 requires Gradle ≥ 9.1.0.
- **maven-pmd-plugin 3.28.0** defaults to PMD 7.17.0 — override `<pmdVersion>7.27.0</pmdVersion>`.

<!-- sources -->

- https://repo1.maven.org/maven2/org/springframework/boot/spring-boot-starter-parent/maven-metadata.xml
- https://central.sonatype.com/api/internal/browse/component/versions?filter=namespace%3Aorg.springframework.boot%2Cname%3Aspring-boot-starter-parent
- https://search.maven.org/solrsearch/select?q=g:org.springframework.boot+AND+a:spring-boot-starter-parent
- https://docs.spring.io/spring-boot/system-requirements.html
- https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide
- https://repo1.maven.org/maven2/org/springframework/boot/spring-boot-dependencies/4.1.1/spring-boot-dependencies-4.1.1.pom
- https://repo1.maven.org/maven2/org/springframework/boot/spring-boot-starter-parent/4.1.1/spring-boot-starter-parent-4.1.1.pom
- https://docs.gradle.org/current/userguide/compatibility.html
- https://api.github.com/repos/gradle/gradle/releases/latest
- https://services.gradle.org/distributions/gradle-9.7.1-bin.zip.sha256
- https://errorprone.info/docs/installation
- https://raw.githubusercontent.com/diffplug/spotless/main/CHANGES.md
- https://raw.githubusercontent.com/diffplug/spotless/main/plugin-maven/CHANGES.md
- https://raw.githubusercontent.com/diffplug/spotless/main/plugin-gradle/CHANGES.md
- https://raw.githubusercontent.com/gitleaks/gitleaks/master/README.md
- https://raw.githubusercontent.com/google/osv-scanner/main/README.md
- https://raw.githubusercontent.com/dependency-check/DependencyCheck/main/README.md
- https://docs.junit.org/current/release-notes/index.html
- https://docs.pmd-code.org/pmd-doc-7.7.0/pmd_release_notes_pmd7.html
- https://checkstyle.org/
- https://checkstyle.org/release-notes.html
- https://github.com/find-sec-bugs/find-sec-bugs
- https://api.adoptium.net/v3/info/available_releases
- https://docs.github.com/en/rest/rate-limit/rate-limit (GitHub rate limit documentation; replaces raw rate_limit endpoint)
- Maven Central metadata (`https://repo1.maven.org/maven2/<group-path>/<artifact>/maven-metadata.xml`) for: spotless-maven-plugin, google-java-format, palantir-java-format, checkstyle, pmd-core, spotbugs, spotbugs-maven-plugin, findsecbugs-plugin, error_prone_core, archunit-junit5, spring-modulith-api, spring-modulith-bom, jspecify, nullaway, dependency-check-maven, dependency-check-gradle, junit-jupiter, testcontainers, assertj-core, jqwik, pitest-maven, pitest-junit5-plugin, flyway-core, flyway-maven-plugin, liquibase-core, liquibase-maven-plugin, jacoco-maven-plugin, mockito-core, mapstruct, lombok, lombok-mapstruct-binding, sonar-maven-plugin, maven-pmd-plugin, maven-checkstyle-plugin, apache-maven, maven-core, maven-wrapper, maven-enforcer-plugin, maven-toolchains-plugin, maven-dependency-plugin, maven-surefire-plugin, maven-failsafe-plugin, maven-compiler-plugin, flatten-maven-plugin, gradle-pitest-plugin

## Currency Baseline

- **Spring Boot 3.x:** Baseline Java 17+ with the `jakarta.*` namespace (never `javax.*`); enable virtual threads via `spring.threads.virtual.enabled=true` for IO-bound services.
