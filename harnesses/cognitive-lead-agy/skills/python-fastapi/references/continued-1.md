## Evidence to Record

Paste into the task's Verification Evidence block:

| Exact command                                                                                  | Expected result                                                                 | Exit code      |
| ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- | -------------- |
| `uv --version`                                                                                 | `uv 0.12.17` or newer                                                           | `0`            |
| `uv lock --check`                                                                              | no output / "lockfile is up-to-date"                                            | `0`            |
| `uv sync --locked`                                                                             | `Resolved …` + `Audited …`                                                      | `0`            |
| `uv run ruff format --check .`                                                                 | `N files already formatted`                                                     | `0`            |
| `uv run ruff check .`                                                                          | `All checks passed!`                                                            | `0`            |
| `uv run basedpyright`                                                                          | `0 errors, 0 warnings, 0 notes`                                                 | `0`            |
| `uv run mypy app core adapters -n auto`                                                        | `Success: no issues found in N source files`                                    | `0`            |
| `uv run lint-imports`                                                                          | `Contracts: N kept, 0 broken.`                                                  | `0`            |
| `uv run deptry .`                                                                              | `Success! No dependency issues found.`                                          | `0`            |
| `uv run vulture`                                                                               | no output (with `whitelist.py` scanned)                                         | `0`            |
| `uv run semgrep scan --config p/python --config semgrep.yaml --error .`                        | `Ran N rules … 0 findings`                                                      | `0`            |
| `uv audit`                                                                                     | `No known vulnerabilities found`                                                | `0`            |
| OpenAPI one-liner (gate step 12)                                                               | `openapi OK: N paths`                                                           | `0`            |
| `uv run python -c "from app.core.config import Settings; Settings()"`                          | `settings OK`                                                                   | `0`            |
| `uv run alembic check`                                                                         | `No new upgrade operations detected.`                                           | `0`            |
| `uv run pytest`                                                                                | `N passed` and `Required test coverage of 90% reached`                          | `0`            |
| Negative control: `uv run python -c "from datetime import datetime; print(datetime.utcnow())"` | ruff/pre-commit rejects the line; if run raw, Python emits `DeprecationWarning` | `1` under gate |

<!-- sources -->

- https://pypi.org/pypi/ruff/json, https://pypi.org/pypi/basedpyright/json, https://pypi.org/pypi/mypy/json, https://pypi.org/pypi/ty/json, https://pypi.org/pypi/pyright/json, https://pypi.org/pypi/uv/json, https://pypi.org/pypi/semgrep/json, https://pypi.org/pypi/bandit/json, https://pypi.org/pypi/pip-audit/json, https://pypi.org/pypi/deptry/json, https://pypi.org/pypi/vulture/json, https://pypi.org/pypi/import-linter/json, https://pypi.org/pypi/pytest/json, https://pypi.org/pypi/pytest-cov/json, https://pypi.org/pypi/coverage/json, https://pypi.org/pypi/openapi-spec-validator/json, https://pypi.org/pypi/schemathesis/json, https://pypi.org/pypi/pre-commit/json, https://pypi.org/pypi/pydantic/json, https://pypi.org/pypi/pydantic-settings/json, https://pypi.org/pypi/fastapi/json, https://pypi.org/pypi/alembic/json
- https://api.github.com/repos/astral-sh/ruff, https://api.github.com/repos/astral-sh/ty, https://api.github.com/repos/python/mypy, https://api.github.com/repos/microsoft/pyright, https://api.github.com/repos/DetachHead/basedpyright, https://api.github.com/repos/PyCQA/bandit, https://api.github.com/repos/semgrep/semgrep, https://api.github.com/repos/pypa/pip-audit, https://api.github.com/repos/astral-sh/uv, https://api.github.com/repos/pytest-dev/pytest, https://api.github.com/repos/jendrikseipp/vulture, https://api.github.com/repos/seddonym/import-linter, https://api.github.com/repos/google/pytype, https://api.github.com/repos/facebook/pyre-check, https://api.github.com/repos/psf/black, https://api.github.com/repos/PyCQA/flake8
- https://docs.astral.sh/ruff/linter, https://docs.astral.sh/ruff/tutorial, https://docs.astral.sh/ruff/editors/setup, https://docs.astral.sh/ruff/settings
- https://docs.astral.sh/ty, https://docs.astral.sh/ty/type-checking, https://docs.astral.sh/ty/rules, https://docs.astral.sh/ty/reference/configuration/, https://docs.astral.sh/ty/reference/exit-codes/, https://astral.sh/blog/ty, https://github.com/astral-sh/ty/milestone/4
- https://docs.astral.sh/uv/concepts/projects/sync, https://docs.astral.sh/uv/reference/cli, https://astral.sh/blog/uv-audit, https://github.com/astral-sh/uv/issues/9189, https://pypi.org/project/uv-secure, https://github.com/owenlamont/uv-secure
- https://mypy-lang.org/, https://mypy.readthedocs.io/en/stable/changelog.html, https://github.com/python/mypy/issues/20726, https://github.com/python/mypy/blob/master/docs/source/command_line.rst, https://mypy-lang.blogspot.com/2026/05/mypy-20-relased.html, https://pydevtools.com/blog/mypy-2-0-parallel-type-checking
- https://docs.basedpyright.com/v1.27.0/usage/mypy-comparison, https://docs.basedpyright.com/v1.24.0/configuration/config-files, https://pypi.org/project/basedpyright/1.18.0, https://github.com/microsoft/pyright/blob/main/docs/configuration.md
- https://docs.pydantic.dev/latest/integrations/mypy/
- https://pytest.org/en/stable/changelog.html, https://docs.pytest.org/en/stable/reference/customize.html, https://github.com/pytest-dev/pytest/releases/tag/9.0.0, https://github.com/pytest-dev/pytest/issues/14442, https://docs.pytest.org/en/stable/how-to/mark.html
- https://coverage.readthedocs.io/en/latest/config.html
- https://deptry.com/usage/, https://github.com/osprey-oss/deptry
- https://raw.githubusercontent.com/jendrikseipp/vulture/main/README.md
- https://import-linter.readthedocs.io/en/stable/, https://import-linter.readthedocs.io/en/stable/contract_types/layers/
- https://bandit.readthedocs.io/en/latest/man/bandit.html, https://bandit.readthedocs.io/en/latest/config.html, https://bandit.readthedocs.io/en/latest/start.html
- https://raw.githubusercontent.com/pypa/pip-audit/main/README.md, https://pypi.org/project/pip-audit
- https://semgrep.dev/docs/cli-reference, https://docs.semgrep.dev/semgrep-ci/sample-ci-configs, https://semgrep.dev/docs/running-rules, https://docs.semgrep.dev/running-rules, https://github.com/semgrep/semgrep/blob/develop/.pre-commit-hooks.yaml
- https://alembic.sqlalchemy.org/en/latest/autogenerate.html
- https://fastapi.tiangolo.com/advanced/path-operation-advanced-configuration, https://github.com/fastapi/fastapi/blob/master/docs/en/docs/how-to/extending-openapi.md
- https://www.python.org/downloads/, https://docs.python.org/3.15/whatsnew/3.15.html, https://www.herodevs.com/blog-posts/python-end-of-life-dates-every-versions-support-timeline
- https://pydevtools.com/handbook/explanation/ruff-complete-guide/, https://pydevtools.com/handbook/how-to/how-to-use-a-uv-lockfile-for-reproducible-python-environments/, https://pydevtools.com/handbook/how-to/how-to-scan-python-dependencies-for-vulnerabilities
- https://libraries.io/pypi/pip-audit, https://github.com/tbrandenburg/flowrite/issues/23

## Currency Baseline

- **Settings + lifespan:** Import `BaseSettings` from `pydantic-settings` (not `pydantic`); manage startup/shutdown with the `lifespan` context manager (`@app.on_event` is deprecated).
