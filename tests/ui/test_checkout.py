"""End-to-end checkout, plus a CSV-driven validation suite."""
from __future__ import annotations

import allure
import pytest
from playwright.sync_api import Page

from framework.pages.cart_page import CartPage
from framework.pages.checkout_page import CheckoutPage
from framework.pages.inventory_page import InventoryPage
from framework.utils.data_provider import load_csv
from framework.utils.soft_assert import SoftAssert


@pytest.mark.smoke
@allure.epic("SauceDemo")
@allure.feature("Checkout")
@allure.story("End-to-end happy path")
def test_full_checkout_flow(logged_in_page: Page) -> None:
    inventory = InventoryPage(logged_in_page)
    inventory.add_to_cart("Sauce Labs Backpack")
    inventory.add_to_cart("Sauce Labs Bike Light")
    inventory.header.open_cart()

    CartPage(logged_in_page).checkout()

    checkout = CheckoutPage(logged_in_page)
    checkout.fill_information("John", "Doe", "90210")

    sa = SoftAssert()
    sa.contains(checkout.subtotal_text(), "$", "subtotal currency symbol")
    sa.contains(checkout.total_text(), "$", "total currency symbol")
    sa.assert_all()

    checkout.finish()
    assert checkout.is_complete()
    assert "Thank you" in checkout.completion_message()


# ---------------------------------------------------------------------------
# CSV-driven validation — `case_id` in the CSV becomes the pytest test id
# ---------------------------------------------------------------------------
_checkout_cases = load_csv("checkout_data.csv")


@pytest.mark.regression
@pytest.mark.data_driven
@pytest.mark.parametrize(
    "case",
    _checkout_cases,
    ids=[c["case_id"] for c in _checkout_cases],
)
@allure.epic("SauceDemo")
@allure.feature("Checkout")
@allure.story("Information form validation")
def test_checkout_form_validation(logged_in_page: Page, case: dict[str, str]) -> None:
    InventoryPage(logged_in_page).add_to_cart("Sauce Labs Backpack")
    InventoryPage(logged_in_page).header.open_cart()
    CartPage(logged_in_page).checkout()

    checkout = CheckoutPage(logged_in_page)
    checkout.fill_information(case["first_name"], case["last_name"], case["postal_code"])

    if case["expected_outcome"] == "success":
        # On success the URL flips to checkout-step-two.html
        assert "step-two" in logged_in_page.url, (
            f"Expected step-two for {case['case_id']}, still on {logged_in_page.url}"
        )
    else:
        assert checkout.has_error(), f"Expected error banner for {case['case_id']}"
