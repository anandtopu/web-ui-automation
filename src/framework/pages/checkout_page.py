"""Three-step checkout flow.

We model all three steps in one Page Object because they share locators
and the user experiences them as a single flow. Splitting them is fine too;
this is a judgement call based on how often steps are tested in isolation.
"""
from __future__ import annotations

import allure

from framework.pages.base_page import BasePage


class CheckoutPage(BasePage):
    # Step 1 — information
    FIRST_NAME = '[data-test="firstName"]'
    LAST_NAME = '[data-test="lastName"]'
    POSTAL_CODE = '[data-test="postalCode"]'
    CONTINUE_BUTTON = '[data-test="continue"]'

    # Step 2 — overview
    FINISH_BUTTON = '[data-test="finish"]'
    SUBTOTAL = '[data-test="subtotal-label"]'
    TAX = '[data-test="tax-label"]'
    TOTAL = '[data-test="total-label"]'

    # Step 3 — confirmation
    COMPLETE_HEADER = '[data-test="complete-header"]'
    BACK_HOME = '[data-test="back-to-products"]'

    # Errors
    ERROR_MESSAGE = '[data-test="error"]'

    @allure.step("Fill checkout info: {first_name} {last_name} / {postal_code}")
    def fill_information(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.fill(self.FIRST_NAME, first_name)
        self.fill(self.LAST_NAME, last_name)
        self.fill(self.POSTAL_CODE, postal_code)
        self.click(self.CONTINUE_BUTTON)

    def total_text(self) -> str:
        return self.text_of(self.TOTAL)

    def subtotal_text(self) -> str:
        return self.text_of(self.SUBTOTAL)

    @allure.step("Finish checkout")
    def finish(self) -> None:
        self.click(self.FINISH_BUTTON)

    def is_complete(self) -> bool:
        return self.is_visible(self.COMPLETE_HEADER)

    def completion_message(self) -> str:
        return self.text_of(self.COMPLETE_HEADER)

    def error_text(self) -> str:
        return self.text_of(self.ERROR_MESSAGE)

    def has_error(self) -> bool:
        return self.is_visible(self.ERROR_MESSAGE)
