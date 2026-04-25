# 03 — Getting Started

## Prerequisites

| Tool         | Version  | Why                                                |
| ------------ | -------- | -------------------------------------------------- |
| Python       | 3.11+    | Match modern type hints, PEP 695 generics if used  |
| `uv`         | 0.4+     | Project + dependency manager                       |
| Git          | any      | Source control                                     |
| Allure CLI   | optional | Only needed if you want `allure serve` locally     |
| Docker       | optional | Only for the containerised CI workflow             |

### Install `uv`

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

`uv` will manage your Python interpreter for you; you don't need pyenv.

### Install Allure CLI (optional but recommended)

```bash
# macOS
brew install allure

# Windows (Scoop)
scoop install allure

# Linux — see https://docs.qameta.io/allure/#_installing_a_commandline
```

---

## First-time setup

```bash
git clone <this repo>
cd Web_UI_Automation

# Create venv + install everything (≈10s with uv)
uv sync --extra dev

# Download browser binaries (~200 MB, one-time per machine)
uv run playwright install --with-deps
```

> `--with-deps` installs the OS libs Playwright needs on Linux. Harmless on macOS/Windows.

Optionally copy `.env.example` → `.env` and tweak values for local debugging.

---

## Running tests

### The five commands you'll use 90% of the time

```bash
# 1. Smoke (fast, run on every commit)
uv run pytest -m smoke

# 2. Full regression
uv run pytest -m regression

# 3. Single test by id substring
uv run pytest -k login_negative

# 4. Headed mode for visual debugging
uv run pytest -m smoke --headed --slowmo 250

# 5. Parallel
uv run pytest -n auto
```

### Switching browsers

```bash
uv run pytest --browser chromium                # default
uv run pytest --browser firefox
uv run pytest --browser webkit
uv run pytest --browser chromium --browser firefox --browser webkit   # all three
```

### Switching environments

```bash
ENV=dev uv run pytest -m smoke         # uses config/dev.yaml overrides
ENV=ci  uv run pytest -m smoke         # uses config/ci.yaml overrides

# Or via the project flag:
uv run pytest --env dev -m smoke
```

### Overriding base URL on the fly

```bash
BASE_URL=https://staging.saucedemo.com uv run pytest -m smoke
```

---

## Reading the reports

After any run:

| Where                                   | What                                                    |
| --------------------------------------- | ------------------------------------------------------- |
| `reports/pytest-html/report.html`       | Single-file HTML, open in a browser                     |
| `reports/allure-results/`               | Raw JSON; needs `allure serve` to render                |
| `reports/screenshots/`                  | PNGs captured on failure                                |
| `reports/videos/`                       | WebM video of the failed test (Playwright)              |
| `reports/traces/` + `test-results/`     | Playwright traces — open with `playwright show-trace`   |

```bash
# Render Allure interactively
uv run allure serve reports/allure-results

# Open a Playwright trace
uv run playwright show-trace reports/traces/<file>.zip
```

---

## Debugging a failing test

There are four progressively heavier tools — try them in order.

### 1. Read the traceback
pytest shows the line that failed. With `--tb=short` (our default) it's usually enough.

### 2. Re-run with `--headed --slowmo 250`
Watch what's happening on screen.

```bash
uv run pytest tests/ui/test_login.py::test_login_negative --headed --slowmo 250
```

### 3. Playwright Inspector — the Java equivalent of an IDE step debugger
```bash
PWDEBUG=1 uv run pytest tests/ui/test_login.py::test_login_negative
```
This pauses on every Playwright action and opens an interactive GUI. You can step, edit selectors, and re-run.

### 4. Open the auto-captured Trace
On failure pytest-playwright saves a `trace.zip`. Drop it into <https://trace.playwright.dev> or run:
```bash
uv run playwright show-trace test-results/<...>/trace.zip
```
The Trace Viewer is *the* killer feature: it gives you a screenshot of the page **at every action**, the DOM at that instant, network calls, console logs — everything you need to understand a flake.

---

## Useful one-liners

```bash
# List all tests without running
uv run pytest --collect-only -q

# Stop on first failure
uv run pytest -x

# Re-run only the last failures
uv run pytest --lf

# Show the slowest 10 tests
uv run pytest --durations=10

# Generate Page Object code interactively
uv run playwright codegen https://www.saucedemo.com
```

---

## Pre-commit (optional, recommended)

```bash
uv run pre-commit install
```

This wires `ruff` (lint + format) and `mypy` to run before every git commit so CI doesn't catch what your editor should.
