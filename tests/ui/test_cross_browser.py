"""Cross-browser sanity test.

Run with the `--browser` flag from pytest-playwright:

    uv run pytest tests/ui/test_cross_browser.py --browser chromium --browser firefox --browser webkit

pytest-playwright auto-parametrizes every test using the `page` fixture
across the browsers passed on the CLI. We tag this test `slow` so it's
excluded from the default smoke run.
"""
from __future__ import annotations

import allure
import pytest
from playwright.sync_api import Page

from framework.pages.login_page import LoginPage


@pytest.mark.slow
@allure.epic("SauceDemo")
@allure.feature("Cross-browser")
def test_login_works_on_all_browsers(page: Page, standard_user: dict[str, str]) -> None:
    lp = LoginPage(page)
    lp.open()
    lp.login(standard_user["username"], standard_user["password"])
    assert "/inventory.html" in page.url
