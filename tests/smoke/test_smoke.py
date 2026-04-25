"""Smoke suite — runs in <30s, blocks every commit if it fails."""
from __future__ import annotations

import allure
import pytest
from playwright.sync_api import Page, expect

from framework.pages.inventory_page import InventoryPage
from framework.pages.login_page import LoginPage


@pytest.mark.smoke
@allure.epic("SauceDemo")
@allure.feature("Login")
@allure.story("Happy path")
def test_login_page_renders(login_page: LoginPage) -> None:
    """The login page loads and exposes the form controls."""
    assert login_page.is_loaded()


@pytest.mark.smoke
@allure.epic("SauceDemo")
@allure.feature("Inventory")
def test_standard_user_lands_on_inventory(logged_in_page: Page) -> None:
    inventory = InventoryPage(logged_in_page)
    inventory.wait_until_loaded()
    expect(logged_in_page).to_have_url("**/inventory.html")
    assert inventory.product_count() == 6
