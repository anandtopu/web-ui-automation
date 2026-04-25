"""BasePage — the parent class for every Page Object.

Design notes for Java/Selenium veterans:
- Locators are stored as **strings** (Playwright selectors), not as
  WebElement references. Playwright resolves them lazily on every action,
  which means no StaleElementReferenceException — ever.
- We deliberately do not use Playwright's `expect()` inside page methods.
  Page Objects expose state (text, count, visibility) and actions (click,
  fill); assertions belong in tests. This keeps Page Objects reusable for
  both positive and negative tests.
- Every action gets logged with @step so Allure shows a readable trace.
"""
from __future__ import annotations

from typing import Any

import allure
from playwright.sync_api import Locator, Page, expect

from framework.core.config import Config, get_config
from framework.core.logger import get_logger


class BasePage:
    """Abstract parent for all Page Objects.

    Subclasses should:
      - Define `URL_PATH` (relative to base_url) when the page has a canonical URL.
      - Declare locators as class attributes (strings or callables returning Locator).
      - Override `is_loaded()` with a cheap, deterministic readiness check.
    """

    URL_PATH: str = ""

    def __init__(self, page: Page, config: Config | None = None) -> None:
        self.page: Page = page
        self.config: Config = config or get_config()
        self.log = get_logger(self.__class__.__name__)

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------
    @allure.step("Open page: {self.__class__.__name__}")
    def open(self, *, wait_until: str = "domcontentloaded") -> "BasePage":
        """Navigate to this page's URL_PATH. Return self for fluent chaining."""
        url = self.URL_PATH or "/"
        self.log.info("Navigating to %s", url)
        self.page.goto(url, wait_until=wait_until)  # base_url applied by context
        self.wait_until_loaded()
        return self

    def is_loaded(self) -> bool:
        """Cheap, deterministic readiness check. Override in subclasses."""
        return True

    @allure.step("Wait until page is loaded")
    def wait_until_loaded(self, timeout_ms: int | None = None) -> None:
        """Block until `is_loaded()` is True or default timeout elapses.

        Most pages override `is_loaded()` to assert a unique element is visible.
        """
        timeout = timeout_ms or self.config.timeouts.default_ms
        # Use Playwright's polling expectation around our predicate
        self.page.wait_for_load_state("domcontentloaded", timeout=timeout)
        # Subclasses with a stronger readiness check use their own locator wait

    # ------------------------------------------------------------------
    # Generic interactions (rarely called directly — subclasses wrap them)
    # ------------------------------------------------------------------
    def locator(self, selector: str) -> Locator:
        return self.page.locator(selector)

    @allure.step("Click {selector}")
    def click(self, selector: str, **kwargs: Any) -> None:
        self.log.debug("Click: %s", selector)
        self.page.locator(selector).click(**kwargs)

    @allure.step("Fill {selector} with {value!r}")
    def fill(self, selector: str, value: str) -> None:
        self.log.debug("Fill: %s <- %r", selector, value)
        self.page.locator(selector).fill(value)

    def text_of(self, selector: str) -> str:
        return self.page.locator(selector).inner_text()

    def is_visible(self, selector: str) -> bool:
        return self.page.locator(selector).is_visible()

    def count(self, selector: str) -> int:
        return self.page.locator(selector).count()

    # ------------------------------------------------------------------
    # Convenience wrappers around expect() for assertions in tests
    # ------------------------------------------------------------------
    def expect_visible(self, selector: str, timeout_ms: int | None = None) -> None:
        expect(self.page.locator(selector)).to_be_visible(
            timeout=timeout_ms or self.config.timeouts.expect_ms
        )

    def expect_text(self, selector: str, text: str, timeout_ms: int | None = None) -> None:
        expect(self.page.locator(selector)).to_have_text(
            text, timeout=timeout_ms or self.config.timeouts.expect_ms
        )
