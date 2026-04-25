"""Helpers for capturing screenshots/traces and attaching them to Allure."""
from __future__ import annotations

import time
from pathlib import Path

import allure
from playwright.sync_api import Page

from framework.core.logger import get_logger

log = get_logger(__name__)


def _ts() -> str:
    return time.strftime("%Y%m%d-%H%M%S")


def capture_screenshot(page: Page, name: str, out_dir: Path) -> Path:
    """Take a full-page screenshot, save to disk, attach to Allure. Return path."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}-{_ts()}.png"
    page.screenshot(path=str(path), full_page=True)
    log.info("Screenshot saved: %s", path)

    try:
        allure.attach.file(
            str(path),
            name=name,
            attachment_type=allure.attachment_type.PNG,
        )
    except Exception:  # noqa: BLE001  — Allure attach is best-effort
        log.debug("Allure not active; screenshot saved to disk only")
    return path


def attach_html(page: Page, name: str = "page-source") -> None:
    """Attach current page DOM to Allure for failure diagnosis."""
    try:
        allure.attach(
            page.content(),
            name=name,
            attachment_type=allure.attachment_type.HTML,
        )
    except Exception:  # noqa: BLE001
        pass
