"""Centralized Playwright browser/context creation.

Why a factory and not raw fixtures?
- One place to enforce viewport, locale, recording, and trace settings.
- Lets you swap Chromium ↔ Firefox ↔ WebKit by changing config only.
- Makes it trivial to add BrowserStack/Sauce Labs/Selenoid later — just
  branch on `config.browser.name == "remote"` and return a `connect_*`.

Java analogue: a WebDriverFactory that returns RemoteWebDriver/ChromeDriver/etc.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, BrowserContext, Page, Playwright

from framework.core.config import Config
from framework.core.logger import get_logger

log = get_logger(__name__)


def launch_browser(playwright: Playwright, config: Config) -> Browser:
    """Launch a browser instance per the config. Caller owns lifecycle."""
    name = config.browser.name.lower()
    launch_kwargs: dict[str, Any] = {
        "headless": config.browser.headless,
        "slow_mo": config.browser.slow_mo,
    }
    log.info("Launching %s (headless=%s)", name, config.browser.headless)

    match name:
        case "chromium" | "chrome":
            return playwright.chromium.launch(**launch_kwargs)
        case "firefox":
            return playwright.firefox.launch(**launch_kwargs)
        case "webkit" | "safari":
            return playwright.webkit.launch(**launch_kwargs)
        case _:
            raise ValueError(f"Unsupported browser: {name!r}")


def new_context(
    browser: Browser,
    config: Config,
    *,
    record_video_dir: Path | None = None,
    storage_state: str | Path | None = None,
) -> BrowserContext:
    """Create a fresh BrowserContext (analogous to a private window).

    Each test gets its own context — no cookie/localStorage bleed between
    tests, just like a fresh JVM per TestNG class.
    """
    context_kwargs: dict[str, Any] = {
        "viewport": config.browser.viewport,
        "locale": config.browser.locale,
        "timezone_id": config.browser.timezone,
        "ignore_https_errors": config.browser.ignore_https_errors,
        "base_url": str(config.app.base_url),
    }
    if record_video_dir:
        context_kwargs["record_video_dir"] = str(record_video_dir)
    if storage_state:
        context_kwargs["storage_state"] = str(storage_state)

    context = browser.new_context(**context_kwargs)
    context.set_default_timeout(config.timeouts.default_ms)
    context.set_default_navigation_timeout(config.timeouts.navigation_ms)
    return context


def new_page(context: BrowserContext) -> Page:
    page = context.new_page()
    return page
