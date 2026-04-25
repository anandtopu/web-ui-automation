"""Reusable header/burger-menu component.

Components are small, page-agnostic objects. They are not instantiated alone;
each Page Object that needs the header exposes it as `self.header`.

Java analogue: a `@Component`-style fragment in a Selenium PageFactory project.
"""
from __future__ import annotations

import allure
from playwright.sync_api import Page

from framework.core.logger import get_logger


class HeaderComponent:
    BURGER_BUTTON = "#react-burger-menu-btn"
    LOGOUT_LINK = "#logout_sidebar_link"
    CART_BADGE = ".shopping_cart_badge"
    CART_LINK = ".shopping_cart_link"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.log = get_logger("HeaderComponent")

    @allure.step("Logout via header menu")
    def logout(self) -> None:
        self.page.locator(self.BURGER_BUTTON).click()
        self.page.locator(self.LOGOUT_LINK).click()

    def cart_count(self) -> int:
        badge = self.page.locator(self.CART_BADGE)
        if badge.count() == 0:
            return 0
        return int(badge.inner_text())

    @allure.step("Open cart from header")
    def open_cart(self) -> None:
        self.page.locator(self.CART_LINK).click()
