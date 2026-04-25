"""Root conftest.py — pytest auto-discovers this and applies it to every test.

What lives here:
- Custom CLI flags (--env, --browser, --base-url-override).
- Fixtures used across tests (config, logged_in_page, etc.).
- Hooks for screenshot-on-failure, Allure attachments, run metadata.

We rely on `pytest-playwright` for the heavy lifting (browser/context/page
fixtures, auto-screenshot/video/trace based on pyproject.toml addopts).
This file only adds a thin layer of project-specific fixtures on top.
"""
from __future__ import annotations

import os
from collections.abc import Generator
from pathlib import Path
from typing import Any

import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright

from framework.core.config import Config, get_config
from framework.core.logger import configure_logging, get_logger
from framework.pages.login_page import LoginPage
from framework.utils.artifacts import attach_html, capture_screenshot

log = get_logger("conftest")


# ---------------------------------------------------------------------------
# CLI options (extend pytest-playwright defaults)
# ---------------------------------------------------------------------------
def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--env",
        action="store",
        default=None,
        help="Config profile to use (e.g. dev, ci). Defaults to $ENV or 'default'.",
    )


# ---------------------------------------------------------------------------
# Session-wide fixtures
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session", autouse=True)
def _logging_setup() -> None:
    """Configure the root logger once per test session."""
    configure_logging()


@pytest.fixture(scope="session")
def config(request: pytest.FixtureRequest) -> Config:
    """Validated framework config singleton (see src/framework/core/config.py)."""
    env = request.config.getoption("--env")
    if env:
        os.environ["ENV"] = env
        get_config.cache_clear()
    cfg = get_config()
    log.info("Loaded config: env=%s base_url=%s browser=%s",
             env or os.getenv("ENV", "default"), cfg.app.base_url, cfg.browser.name)
    return cfg


# ---------------------------------------------------------------------------
# Override pytest-playwright fixtures so they obey our config
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session")
def browser_type_launch_args(config: Config) -> dict[str, Any]:
    return {
        "headless": config.browser.headless,
        "slow_mo": config.browser.slow_mo,
    }


@pytest.fixture(scope="session")
def browser_context_args(config: Config) -> dict[str, Any]:
    """Applied to every BrowserContext (i.e. every test, since contexts are
    function-scoped in pytest-playwright)."""
    return {
        "viewport": config.browser.viewport,
        "locale": config.browser.locale,
        "timezone_id": config.browser.timezone,
        "ignore_https_errors": config.browser.ignore_https_errors,
        "base_url": str(config.app.base_url),
    }


@pytest.fixture(autouse=True)
def _set_default_timeouts(page: Page, config: Config) -> None:
    """Apply our timeout config to every test's page."""
    page.set_default_timeout(config.timeouts.default_ms)
    page.set_default_navigation_timeout(config.timeouts.navigation_ms)


# ---------------------------------------------------------------------------
# Domain-specific fixtures
# ---------------------------------------------------------------------------
@pytest.fixture
def login_page(page: Page, config: Config) -> LoginPage:
    """Open the login page, ready for use."""
    lp = LoginPage(page, config)
    lp.open()
    return lp


@pytest.fixture
def standard_user(config: Config) -> dict[str, str]:
    creds = config.users["standard"]
    return {"username": creds.username, "password": creds.password}


@pytest.fixture
def logged_in_page(page: Page, config: Config, standard_user: dict[str, str]) -> Page:
    """Standard authenticated session — fast path for tests that don't care about login."""
    lp = LoginPage(page, config)
    lp.open()
    lp.login(standard_user["username"], standard_user["password"])
    return page


# ---------------------------------------------------------------------------
# Screenshot / artifact hooks
# ---------------------------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]) -> Generator:
    """On test failure, capture screenshot + page HTML and attach to Allure."""
    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or report.passed:
        return

    page: Page | None = item.funcargs.get("page")  # type: ignore[assignment]
    if page is None:
        return

    cfg = get_config()
    out_dir = Path(cfg.artifacts.screenshots_dir)
    safe_name = item.nodeid.replace("::", "__").replace("/", "_")
    try:
        capture_screenshot(page, safe_name, out_dir)
        attach_html(page)
    except Exception as exc:  # noqa: BLE001
        log.warning("Failed to capture artifacts on failure: %s", exc)


# ---------------------------------------------------------------------------
# Allure environment.properties — shows up in the Allure dashboard
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session", autouse=True)
def _allure_environment(config: Config) -> None:
    results_dir = Path("reports/allure-results")
    results_dir.mkdir(parents=True, exist_ok=True)
    env_file = results_dir / "environment.properties"
    env_file.write_text(
        "\n".join([
            f"Base.URL={config.app.base_url}",
            f"Browser={config.browser.name}",
            f"Headless={config.browser.headless}",
            f"Viewport={config.browser.viewport['width']}x{config.browser.viewport['height']}",
            f"Locale={config.browser.locale}",
            f"Python.Env={os.getenv('ENV', 'default')}",
        ]),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Convenience: tag every test with the suite name
# ---------------------------------------------------------------------------
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        # First path component under tests/  →  Allure suite label
        parts = Path(str(item.fspath)).parts
        if "tests" in parts:
            idx = parts.index("tests")
            if len(parts) > idx + 1:
                suite = parts[idx + 1]
                item.add_marker(allure.suite(suite))
