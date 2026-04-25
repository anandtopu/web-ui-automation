# 14 — One-Week Roadmap

A day-by-day plan for an experienced Java automation engineer to go from "git clone" to "shipping confident PRs". Each day has reading, hands-on exercises, and a checkpoint.

> Daily time budget: ~3 focused hours. Stretch tasks are optional.

---

## Day 1 — Setup, run, read

### Reading
- [README.md](../README.md)
- [01-architecture.md](01-architecture.md)
- [02-tooling-decisions.md](02-tooling-decisions.md)
- [03-getting-started.md](03-getting-started.md)

### Hands-on
1. Install `uv`. Run `uv sync --extra dev`. Run `uv run playwright install --with-deps`.
2. `uv run pytest -m smoke` — green?
3. `uv run pytest -m smoke --headed --slowmo 250` — watch the browser run.
4. Open `reports/pytest-html/report.html`.
5. If you have Allure CLI: `uv run allure serve reports/allure-results`.
6. Open one Playwright trace: `uv run playwright show-trace test-results/.../trace.zip`.

### Checkpoint
You can run smoke tests, see passing results in two report formats, and open a trace.

### Stretch
Read `pyproject.toml` end-to-end. Identify which tools are configured and what each section does.

---

## Day 2 — Python idioms + Page Object Model

### Reading
- [04-java-to-python-cheatsheet.md](04-java-to-python-cheatsheet.md)
- [05-page-object-model.md](05-page-object-model.md)

### Hands-on
1. Open `src/framework/pages/login_page.py`. Walk through it line by line and write a comment in your notes mapping each line to its Selenium-Java equivalent.
2. Open `src/framework/pages/inventory_page.py`. Identify where it composes `HeaderComponent`.
3. **Exercise:** Add a method `inventory.products_with_price_below(threshold: float) -> list[str]` to `InventoryPage`. (Hint: use `page.locator(...).all()` to iterate.)
4. **Exercise:** Add a `ProductDetailPage` for the page you reach by clicking a product name. Include locators for product title, description, price, "Add to cart" button.

### Checkpoint
You can read and extend a Page Object without consulting Selenium docs.

### Stretch
Pick one Selenium pattern you know well (e.g. fluent waits) and write down its Playwright equivalent.

---

## Day 3 — Fixtures, parametrization, data

### Reading
- [06-fixtures-vs-junit-testng.md](06-fixtures-vs-junit-testng.md)
- [07-data-driven-testing.md](07-data-driven-testing.md)

### Hands-on
1. Open `tests/conftest.py`. Identify each fixture's scope and what it depends on.
2. **Exercise:** Add a session-scoped fixture `api_session` returning a `requests.Session` configured with the base URL. Use it in a hypothetical `test_health_check`.
3. **Exercise:** Convert `test_login_negative` from inline `parametrize` to read its data from `resources/test_data/login_users.json`.
4. **Exercise:** Add a CSV file `resources/test_data/inventory_search.csv` with `query, expected_count` rows; write a parametrized test using it.
5. **Exercise:** Parametrize a fixture (not a test) named `cart_user` returning each of `standard / problem / performance` users. Reuse it across two existing tests.

### Checkpoint
You understand fixture scopes and can write data-driven tests three ways (inline, JSON, CSV).

---

## Day 4 — Parallelism, cross-browser, reporting

### Reading
- [08-parallel-cross-browser.md](08-parallel-cross-browser.md)
- [09-reporting.md](09-reporting.md)

### Hands-on
1. `uv run pytest -n auto` — measure speedup.
2. `uv run pytest --browser firefox --browser webkit -m smoke` — does anything fail on WebKit?
3. **Exercise:** Add `@allure.severity` decorators to three tests with different severities. Re-run and view Allure.
4. **Exercise:** Add a custom Allure step `with allure.step("Apply discount"):` inside one of the checkout tests.
5. **Exercise:** Force a test failure (typo a locator). Confirm the screenshot appears in Allure.

### Checkpoint
You can run tests across browsers in parallel, and you've inspected an Allure report's history view.

### Stretch
Run `uv run pytest --shard 1/3` and `--shard 2/3` and `--shard 3/3` in three terminals and confirm they cover all tests exactly once.

---

## Day 5 — CI/CD + Docker

### Reading
- [10-ci-cd.md](10-ci-cd.md)

### Hands-on
1. Read `.github/workflows/ci.yml`. Identify each job's responsibility.
2. `docker compose build && docker compose run tests` — see the suite run inside Docker.
3. **Exercise:** Push a branch and open a PR. Confirm the lint job fails fast on a deliberate `ruff` violation.
4. **Exercise:** Modify the matrix in `ci.yml` to add a fourth shard. Verify all 12 jobs still complete.
5. **Exercise:** Add a third browser configuration to `config/` (e.g., `mobile.yaml` with `viewport: { width: 375, height: 667 }`) and run smoke against it.

### Checkpoint
You can read the CI pipeline and explain each step's purpose.

---

## Day 6 — Best practices + pitfalls

### Reading
- [11-best-practices.md](11-best-practices.md)
- [12-common-pitfalls.md](12-common-pitfalls.md)

### Hands-on
1. **Audit exercise:** find any `time.sleep` or `wait_for_timeout` in your team's existing code (or in the framework — there should be none) and replace with `expect()` or an outcome assertion.
2. **Exercise:** Pick three tests and rewrite their failure messages to be diagnostic.
3. **Exercise:** Convert one Page Object that violates a "rule" (assertion inside, locator inline in method, etc.) and clean it up.
4. **Code review your own PR.** Open the PR you'd write to add `ProductDetailPage` (Day 2) and review it as if a senior teammate.

### Checkpoint
You catch your own bad patterns before pushing.

---

## Day 7 — Troubleshooting + ownership

### Reading
- [13-troubleshooting.md](13-troubleshooting.md)

### Hands-on
1. **Break-and-fix exercise:** deliberately introduce three different failure modes and resolve each:
   - Wrong selector — diagnose with Inspector
   - Race condition (action before render) — diagnose with Trace Viewer
   - Test-order dependency — diagnose by isolating
2. **Exercise:** simulate a flaky test (e.g., random `time.sleep(0)` and a probabilistic assertion). Add `@pytest.mark.flaky`, file a fake JIRA, then properly fix it.
3. **Build something real:** add a complete test for the saucedemo "About" link in the burger menu, including:
   - Locator using `data-test` if available
   - One smoke + one regression scenario
   - An entry in `MEMORY.md` of what you learned

### Checkpoint
You can debug a UI test using Inspector and Trace Viewer in <5 minutes.

---

## Final exercise (Day 7 capstone)

Pick a feature from saucedemo that has *no* test in this repo (e.g., the product image gallery, the footer links, social icons). Implement it end-to-end:

- New Page Object (or extension of an existing one)
- One smoke test + 2–3 regression tests + 1 data-driven test
- Allure annotations
- Markers
- Run locally, headed and headless
- Run in parallel
- Open a PR

If you can do that in one sitting, you're production-ready.

---

## Beyond Week 1

| Topic                                  | Where to learn                                                            |
| -------------------------------------- | ------------------------------------------------------------------------- |
| API automation in same project         | Add `tests/api/` using `requests` + `pytest`. Reuse the `config` fixture. |
| Visual regression                      | `playwright-pytest` has `expect(page).to_have_screenshot()`. Or Percy.    |
| Accessibility                          | `axe-playwright-python`                                                   |
| Mobile emulation                       | Playwright's `device` argument: `playwright.devices["iPhone 13"]`         |
| Network mocking                        | `page.route("**/api/**", lambda r: r.fulfill(...))`                       |
| Authentication storage state           | Save once with `context.storage_state()`, reuse across tests              |
| BDD layer (if needed later)            | `pytest-bdd` plugs into the same fixtures                                 |
| Performance / load                     | Locust (Python) or k6 alongside this UI suite                             |
