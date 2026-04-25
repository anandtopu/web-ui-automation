"""Soft assertions — accumulate failures, fail at end of test.

Java analogue: TestNG SoftAssert / AssertJ SoftAssertions.

Playwright's `expect()` already auto-retries, so prefer it for visibility/text
checks. Use SoftAssert for *batches* of independent business assertions where
you want to see everything that's wrong in one run.

Usage:
    def test_cart_summary(page):
        sa = SoftAssert()
        sa.equal(page.locator(".total").inner_text(), "$32.39", "Total")
        sa.equal(page.locator(".tax").inner_text(), "$2.47", "Tax")
        sa.assert_all()  # raises one AssertionError listing every failure
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Any


class SoftAssertionError(AssertionError):
    pass


class SoftAssert:
    def __init__(self) -> None:
        self._failures: list[str] = []

    def _record(self, ok: bool, msg: str) -> None:
        if not ok:
            self._failures.append(msg)

    def equal(self, actual: Any, expected: Any, label: str = "") -> None:
        self._record(
            actual == expected,
            f"[{label}] expected={expected!r}, actual={actual!r}",
        )

    def true(self, condition: bool, label: str = "") -> None:
        self._record(bool(condition), f"[{label}] expected True, got False")

    def contains(self, haystack: str, needle: str, label: str = "") -> None:
        self._record(
            needle in haystack,
            f"[{label}] {needle!r} not found in {haystack!r}",
        )

    def custom(self, predicate: Callable[[], bool], label: str) -> None:
        try:
            ok = predicate()
        except Exception as exc:  # noqa: BLE001
            self._record(False, f"[{label}] raised {type(exc).__name__}: {exc}")
            return
        self._record(ok, f"[{label}] predicate returned False")

    def assert_all(self) -> None:
        if not self._failures:
            return
        count = len(self._failures)
        joined = "\n  - ".join(self._failures)
        self._failures.clear()
        raise SoftAssertionError(f"{count} soft assertion failures:\n  - {joined}")
