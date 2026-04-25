"""Web UI test automation framework — Playwright + pytest.

Public API surface (what test code should import) lives here so tests can do:

    from framework import BasePage, Config, get_logger
"""
from framework.core.config import Config, get_config
from framework.core.logger import get_logger
from framework.pages.base_page import BasePage

__all__ = ["BasePage", "Config", "get_config", "get_logger"]
