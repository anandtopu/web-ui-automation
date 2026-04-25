"""Login page for saucedemo.com."""
from __future__ import annotations

import allure
from playwright.sync_api import expect

from framework.pages.base_page import BasePage


class LoginPage(BasePage):
    URL_PATH = "/"

    # Locators — keep them as constants. Prefer data-test attributes when available.
    USERNAME = '[data-test="username"]'
    PASSWORD = '[data-test="password"]'
    LOGIN_BUTTON = '[data-test="login-button"]'
    ERROR_MESSAGE = '[data-test="error"]'
    ERROR_CLOSE = '.error-button'

    def is_loaded(self) -> bool:
        return self.page.locator(self.LOGIN_BUTTON).is_visible()

    @allure.step("Login as user={username!r}")
    def login(self, username: str, password: str) -> None:
        self.fill(self.USERNAME, username)
        self.fill(self.PASSWORD, password)
        self.click(self.LOGIN_BUTTON)

    def error_text(self) -> str:
        return self.text_of(self.ERROR_MESSAGE)

    def expect_error(self, expected: str) -> None:
        expect(self.page.locator(self.ERROR_MESSAGE)).to_contain_text(
            expected, timeout=self.config.timeouts.expect_ms
        )

    def has_error(self) -> bool:
        return self.is_visible(self.ERROR_MESSAGE)
