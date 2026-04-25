"""Cart page."""
from __future__ import annotations

import allure

from framework.pages.base_page import BasePage


class CartPage(BasePage):
    URL_PATH = "/cart.html"

    TITLE = '[data-test="title"]'
    CART_ITEM = '[data-test="inventory-item"]'
    ITEM_NAME = '[data-test="inventory-item-name"]'
    REMOVE_BUTTON = "button:has-text('Remove')"
    CHECKOUT_BUTTON = '[data-test="checkout"]'
    CONTINUE_SHOPPING = '[data-test="continue-shopping"]'

    def is_loaded(self) -> bool:
        return self.text_of(self.TITLE) == "Your Cart"

    def item_count(self) -> int:
        return self.count(self.CART_ITEM)

    def item_names(self) -> list[str]:
        return self.page.locator(self.ITEM_NAME).all_inner_texts()

    @allure.step("Proceed to checkout")
    def checkout(self) -> None:
        self.click(self.CHECKOUT_BUTTON)

    @allure.step("Remove first item from cart")
    def remove_first(self) -> None:
        self.page.locator(self.REMOVE_BUTTON).first.click()
