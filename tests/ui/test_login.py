"""Login feature tests — happy path, negative paths, and a parametrized suite.

Three approaches to data-driven tests are demonstrated:
  1. Inline @pytest.mark.parametrize for small, static cases
  2. JSON-fed parametrize for medium fixture-style data
  3. CSV-fed parametrize (in test_checkout.py)

In Java, this is the @DataProvider / @ParameterizedTest split.
"""
from __future__ import annotations

import allure
import pytest
from playwright.sync_api import expect

from framework.pages.login_page import LoginPage
from framework.utils.data_provider import load_json


# ---------------------------------------------------------------------------
# 1) Static, inline parametrization — best for a handful of cases
# ---------------------------------------------------------------------------
@pytest.mark.regression
@pytest.mark.parametrize(
    "username,password,expected_error",
    [
        ("", "secret_sauce", "Username is required"),
        ("standard_user", "", "Password is required"),
        ("standard_user", "WRONG", "do not match any user"),
        ("locked_out_user", "secret_sauce", "locked out"),
    ],
    ids=["empty-username", "empty-password", "wrong-password", "locked-out"],
)
@allure.epic("SauceDemo")
@allure.feature("Login")
@allure.story("Negative paths")
def test_login_negative(login_page: LoginPage, username: str, password: str, expected_error: str) -> None:
    login_page.login(username, password)
    assert login_page.has_error(), "Expected login error banner"
    assert expected_error in login_page.error_text(), (
        f"Expected error containing {expected_error!r}, got {login_page.error_text()!r}"
    )


# ---------------------------------------------------------------------------
# 2) External JSON dataset — best when QA leads edit data files
# ---------------------------------------------------------------------------
_login_data = load_json("login_users.json")


@pytest.mark.regression
@pytest.mark.data_driven
@pytest.mark.parametrize(
    "case",
    _login_data["valid"],
    ids=[c["id"] for c in _login_data["valid"]],
)
@allure.epic("SauceDemo")
@allure.feature("Login")
@allure.story("Data-driven happy paths")
def test_login_valid_users(login_page: LoginPage, case: dict[str, str]) -> None:
    login_page.login(case["username"], case["password"])
    expect(login_page.page).to_have_url("**/inventory.html")


@pytest.mark.regression
@pytest.mark.data_driven
@pytest.mark.parametrize(
    "case",
    _login_data["invalid"],
    ids=[c["id"] for c in _login_data["invalid"]],
)
@allure.epic("SauceDemo")
@allure.feature("Login")
@allure.story("Data-driven negative paths")
def test_login_invalid_users(login_page: LoginPage, case: dict[str, str]) -> None:
    login_page.login(case["username"], case["password"])
    login_page.expect_error(case["expected_error"])
