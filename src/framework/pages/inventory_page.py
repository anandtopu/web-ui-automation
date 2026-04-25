"""Inventory (product list) page."""
from __future__ import annotations

import allure
from playwright.sync_api import Page

from framework.core.config import Config
from framework.pages.base_page import BasePage
from framework.pages.components.header_component import HeaderComponent


class InventoryPage(BasePage):
    URL_PATH = "/inventory.html"

    TITLE = '[data-test="title"]'
    INVENTORY_ITEM = '[data-test="inventory-item"]'
    INVENTORY_ITEM_NAME = '[data-test="inventory-item-name"]'
    SORT_DROPDOWN = '[data-test="product-sort-container"]'

    def __init__(self, page: Page, config: Config | None = None) -> None:
        super().__init__(page, config)
        self.header = HeaderComponent(page)

    def is_loaded(self) -> bool:
        return self.text_of(self.TITLE) == "Products"

    def product_count(self) -> int:
        return self.count(self.INVENTORY_ITEM)

    def product_names(self) -> list[str]:
        return self.page.locator(self.INVENTORY_ITEM_NAME).all_inner_texts()

    def _add_button_for(self, product_name: str) -> str:
        # data-test on each button looks like add-to-cart-sauce-labs-backpack
        slug = product_name.lower().replace(" ", "-").replace(".", "")
        return f'[data-test="add-to-cart-{slug}"]'

    @allure.step("Add product to cart: {product_name}")
    def add_to_cart(self, product_name: str) -> None:
        self.click(self._add_button_for(product_name))

    @allure.step("Sort products by {option}")
    def sort_by(self, option: str) -> None:
        """option: 'az' | 'za' | 'lohi' | 'hilo'"""
        mapping = {"az": "az", "za": "za", "lohi": "lohi", "hilo": "hilo"}
        value = mapping[option]
        self.page.locator(self.SORT_DROPDOWN).select_option(value)
