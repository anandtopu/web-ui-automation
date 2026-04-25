"""Cart-page interactions."""
from __future__ import annotations

import allure
import pytest
from playwright.sync_api import Page

from framework.pages.cart_page import CartPage
from framework.pages.inventory_page import InventoryPage


@pytest.mark.regression
@allure.epic("SauceDemo")
@allure.feature("Cart")
def test_add_then_remove_item(logged_in_page: Page) -> None:
    inventory = InventoryPage(logged_in_page)
    inventory.add_to_cart("Sauce Labs Backpack")
    inventory.header.open_cart()

    cart = CartPage(logged_in_page)
    cart.wait_until_loaded()
    assert cart.item_count() == 1
    assert "Sauce Labs Backpack" in cart.item_names()

    cart.remove_first()
    assert cart.item_count() == 0
