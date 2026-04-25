# Python Web UI Test Automation Framework

A production-shaped, end-to-end web UI automation framework built with **Playwright + pytest**, designed to take an experienced **Java automation engineer** to productive contributor in **one week**.

> Target reader: you've used Selenium WebDriver, TestNG/JUnit, Cucumber-JVM, Maven/Gradle, Allure on the JVM. You're now picking up Python automation and want to learn idioms, patterns, and the *why* behind them — not just commands.

---

## What's inside

| Capability             | Tooling                                                     |
| ---------------------- | ----------------------------------------------------------- |
| Browser automation     | **Playwright** (Chromium / Firefox / WebKit)                |
| Test runner            | **pytest** + `pytest-playwright`                            |
| Page Object Model      | Classic POM with `BasePage` + reusable `Component` objects  |
| Config                 | YAML profiles + `.env` + Pydantic validation                |
| Test data              | JSON / CSV / Excel via `data_provider`                      |
| Parallel execution     | `pytest-xdist` (`-n auto`) + Playwright contexts            |
| Cross-browser          | `--browser chromium --browser firefox --browser webkit`     |
| Retries                | `pytest-rerunfailures` for known-flaky tests                |
| Reporting              | **Allure** (rich, history) + **pytest-html** (single file)  |
| Logging                | stdlib `logging` + `rich` for pretty console output         |
| CI/CD                  | GitHub Actions (lint → matrix tests → publish Allure)       |
| Containerisation       | Official `mcr.microsoft.com/playwright/python` Docker image |
| Lint / format / types  | `ruff` + `mypy`                                             |
| Dependency management  | **`uv`** (fast Rust-based, Maven/Gradle equivalent)         |

---

## Quick start (5 minutes)

```bash
# 1. Install uv (one-time, host machine)
curl -LsSf https://astral.sh/uv/install.sh | sh        # macOS/Linux
# Windows PowerShell:
#   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 2. Install dependencies (creates .venv automatically)
uv sync --extra dev

# 3. Install Playwright browsers (one-time per machine)
uv run playwright install --with-deps

# 4. Run the smoke suite (~30s)
uv run pytest -m smoke

# 5. Open the HTML report
#   - pytest-html: open reports/pytest-html/report.html in a browser
#   - Allure (needs Allure CLI):
uv run allure serve reports/allure-results
```

If you've never used `uv`: think of it as `mvn`/`gradle` for Python. It reads `pyproject.toml`, locks versions in `uv.lock`, and runs commands inside a project-local `.venv`.

---

## Project layout

```
Web_UI_Automation/
├── pyproject.toml               # deps, pytest, ruff, mypy config (think pom.xml)
├── uv.lock                      # exact resolved versions (think pom.xml + dependency:tree)
├── Makefile                     # convenience targets
├── Dockerfile                   # CI/CD container based on Playwright official image
├── docker-compose.yml
├── .env.example                 # copy to .env for local overrides
├── .github/workflows/ci.yml     # lint → matrix tests → publish Allure
├── config/
│   ├── default.yaml             # base config; always loaded
│   ├── dev.yaml                 # ENV=dev overrides
│   └── ci.yaml                  # ENV=ci overrides
├── resources/test_data/         # JSON / CSV test data
├── src/framework/               # the framework itself (importable package)
│   ├── core/                    # config, logger, browser_factory
│   ├── pages/                   # BasePage + saucedemo Page Objects
│   │   └── components/          # reusable widgets (header, etc.)
│   └── utils/                   # data_provider, soft_assert, artifacts
└── tests/
    ├── conftest.py              # fixtures + hooks (the heart of pytest)
    ├── smoke/                   # fast critical-path checks
    └── ui/                      # full feature tests
```

---

## Documentation map

The `docs/` folder is structured as a **one-week curriculum**. Read it top to bottom in order.

| Day   | Doc                                                          | Focus                                                           |
| ----- | ------------------------------------------------------------ | --------------------------------------------------------------- |
| Day 1 | [01-architecture.md](docs/01-architecture.md)                | Big picture, layers, request flow                               |
| Day 1 | [02-tooling-decisions.md](docs/02-tooling-decisions.md)      | Why Playwright vs Selenium, pytest vs unittest, uv vs Poetry    |
| Day 1 | [03-getting-started.md](docs/03-getting-started.md)          | Install, run, debug                                             |
| Day 2 | [04-java-to-python-cheatsheet.md](docs/04-java-to-python-cheatsheet.md) | Side-by-side syntax — annotations, fixtures, OOP, packaging |
| Day 2 | [05-page-object-model.md](docs/05-page-object-model.md)      | POM in Playwright vs Selenium PageFactory                       |
| Day 3 | [06-fixtures-vs-junit-testng.md](docs/06-fixtures-vs-junit-testng.md) | Fixtures, scopes, autouse — the TestNG/JUnit equivalents |
| Day 3 | [07-data-driven-testing.md](docs/07-data-driven-testing.md)  | parametrize, JSON/CSV/Excel, factories                          |
| Day 4 | [08-parallel-cross-browser.md](docs/08-parallel-cross-browser.md) | xdist, browser matrix, sharding, isolation                  |
| Day 4 | [09-reporting.md](docs/09-reporting.md)                      | Allure, pytest-html, attachments, history                       |
| Day 5 | [10-ci-cd.md](docs/10-ci-cd.md)                              | GitHub Actions, Docker, gh-pages publish                        |
| Day 6 | [11-best-practices.md](docs/11-best-practices.md)            | Locator strategy, waits, flakiness, ownership                   |
| Day 6 | [12-common-pitfalls.md](docs/12-common-pitfalls.md)          | Things that bite Java devs specifically                         |
| Day 7 | [13-troubleshooting.md](docs/13-troubleshooting.md)          | Debugging, Playwright Inspector, traces                         |
| Day 7 | [14-week-roadmap.md](docs/14-week-roadmap.md)                | Day-by-day learning plan + exercises                            |

---

## Common commands

```bash
# Run a single test file
uv run pytest tests/smoke/test_smoke.py

# Run a single test by id substring
uv run pytest -k login_negative

# Run only smoke / regression
uv run pytest -m smoke
uv run pytest -m regression

# In parallel (auto = #CPUs)
uv run pytest -n auto

# Cross-browser
uv run pytest --browser chromium --browser firefox --browser webkit

# Headed + slow-mo for debugging
uv run pytest --headed --slowmo 250

# With Playwright Inspector (step debugger)
PWDEBUG=1 uv run pytest tests/smoke/test_smoke.py

# Generate code from a recording
uv run playwright codegen https://www.saucedemo.com

# Serve Allure
uv run allure serve reports/allure-results
```

See [docs/03-getting-started.md](docs/03-getting-started.md) for more.

---

## Status

This repo is a learning + reference framework, not a product. PRs that strengthen examples or improve docs are welcome.
