# Convenience targets. POSIX `make` works on Linux/macOS; on Windows use Git Bash
# or run the commands manually (they're listed in README.md).

.PHONY: help install browsers fmt lint typecheck test smoke regression parallel allure clean

help:
	@echo "make install       - install deps with uv"
	@echo "make browsers      - install Playwright browsers"
	@echo "make fmt           - format with ruff"
	@echo "make lint          - lint with ruff"
	@echo "make typecheck     - run mypy"
	@echo "make test          - run all tests headless"
	@echo "make smoke         - run smoke tests only"
	@echo "make regression    - run regression suite"
	@echo "make parallel      - run with pytest-xdist (auto workers)"
	@echo "make allure        - serve the latest Allure report locally"
	@echo "make clean         - remove reports/, caches"

install:
	uv sync --extra dev

browsers:
	uv run playwright install --with-deps

fmt:
	uv run ruff format .

lint:
	uv run ruff check .

typecheck:
	uv run mypy

test:
	uv run pytest

smoke:
	uv run pytest -m smoke

regression:
	uv run pytest -m regression

parallel:
	uv run pytest -n auto

allure:
	@command -v allure >/dev/null || (echo "Install Allure CLI: brew install allure (or scoop install allure)" && exit 1)
	allure serve reports/allure-results

clean:
	rm -rf reports/ .pytest_cache .ruff_cache .mypy_cache test-results playwright-report
