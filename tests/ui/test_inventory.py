"""Inventory page tests — sorting, add-to-cart, header counter."""
from __future__ import annotations

import allure
import pytest
from playwright.sync_api import Page

from framework.pages.inventory_page import InventoryPage


@pytest.fixture
def inventory(logged_in_page: Page) -> InventoryPage:
    page_obj = InventoryPage(logged_in_page)
    page_obj.wait_until_loaded()
    return page_obj


@pytest.mark.regression
@allure.epic("SauceDemo")
@allure.feature("Inventory")
def test_six_products_visible(inventory: InventoryPage) -> None:
    assert inventory.product_count() == 6


@pytest.mark.regression
@allure.epic("SauceDemo")
@allure.feature("Inventory")
@allure.story("Sorting")
@pytest.mark.parametrize("sort,first_expected", [
    ("az", "Sauce Labs Backpack"),
    ("za", "Test.allTheThings() T-Shirt (Red)"),
])
def test_sort_alpha(inventory: InventoryPage, sort: str, first_expected: str) -> None:
    inventory.sort_by(sort)
    assert inventory.product_names()[0] == first_expected


@pytest.mark.regression
@allure.epic("SauceDemo")
@allure.feature("Inventory")
@allure.story("Add to cart updates badge")
def test_add_to_cart_updates_badge(inventory: InventoryPage) -> None:
    assert inventory.header.cart_count() == 0
    inventory.add_to_cart("Sauce Labs Backpack")
    assert inventory.header.cart_count() == 1
    inventory.add_to_cart("Sauce Labs Bike Light")
    assert inventory.header.cart_count() == 2
