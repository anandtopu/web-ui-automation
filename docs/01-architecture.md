# 01 — Architecture

## Goals

1. **Reliable** — no `time.sleep`, no flaky locator strategies, deterministic readiness checks.
2. **Readable** — a Java engineer should be able to skim a Page Object and recognise the pattern.
3. **Layered** — tests don't know about Playwright, page objects don't know about pytest.
4. **CI-ready** — the same command runs locally and in GitHub Actions, no environment drift.

---

## Layered view

```
┌────────────────────────────────────────────────────────────┐
│  tests/                                                    │
│    smoke/   ui/                                            │
│  - Business intent: "user can checkout with two items"     │
│  - Uses Page Objects + fixtures, no Playwright primitives  │
└────────────────────────────────────────────────────────────┘
                          ↓ depends on
┌────────────────────────────────────────────────────────────┐
│  tests/conftest.py                                         │
│  - pytest fixtures: page, logged_in_page, config           │
│  - hooks: failure screenshots, Allure environment          │
└────────────────────────────────────────────────────────────┘
                          ↓ depends on
┌────────────────────────────────────────────────────────────┐
│  src/framework/pages/                                      │
│    BasePage → LoginPage / InventoryPage / ...              │
│    components/ (HeaderComponent, ...)                      │
│  - Encapsulate locators + actions for one page/widget      │
└────────────────────────────────────────────────────────────┘
                          ↓ depends on
┌────────────────────────────────────────────────────────────┐
│  src/framework/core/                                       │
│    config.py · logger.py · browser_factory.py              │
│  src/framework/utils/                                      │
│    artifacts.py · data_provider.py · soft_assert.py        │
└────────────────────────────────────────────────────────────┘
                          ↓ depends on
┌────────────────────────────────────────────────────────────┐
│  Third-party: Playwright · pytest · Allure · Pydantic      │
└────────────────────────────────────────────────────────────┘
```

**Dependency rule:** arrows point downward only. A Page Object never imports from `tests/`. The `core` layer never imports from `pages/`. Breaking that rule is the #1 way frameworks become un-refactorable.

---

## Request flow — what happens when you run a test

```
1. `uv run pytest -m smoke`
   └─ pytest discovers tests, loads pytest-playwright + our conftest
2. Session-scoped fixtures fire once
   ├─ `_logging_setup`  → root logger configured
   ├─ `config`          → reads YAML + env, validates with Pydantic
   ├─ `browser_type_launch_args` / `browser_context_args` (override Playwright defaults)
   └─ `_allure_environment` → writes environment.properties for Allure
3. For each test:
   ├─ Function-scoped fixtures fire
   │   ├─ `browser`   (session)  ← provided by pytest-playwright
   │   ├─ `context`   (function) ← fresh BrowserContext = fresh cookies
   │   ├─ `page`      (function) ← fresh Page in that context
   │   ├─ `_set_default_timeouts` (autouse) applies our timeout config
   │   └─ Domain fixtures: `login_page`, `logged_in_page`, etc.
   ├─ Test body runs against Page Objects
   ├─ On failure:
   │   ├─ pytest-playwright auto-saves screenshot + video + trace
   │   └─ our `pytest_runtest_makereport` hook attaches them to Allure
   └─ Fixtures tear down in reverse order (Page → Context → ...)
4. After session:
   └─ Allure results in `reports/allure-results/`, HTML in `reports/pytest-html/`
```

---

## Why these boundaries matter

### Test ↔ Page Object
Tests assert. Page Objects act. If a Page Object method is named `assert_*` or `verify_*`, it's wrong — test code should own the expectation. This makes Page Objects reusable for both positive and negative scenarios.

### Page Object ↔ Locator
Locators are **strings** stored on the class, not pre-resolved `Locator`/`WebElement` references. Playwright re-resolves on every action, eliminating Selenium's `StaleElementReferenceException` problem entirely.

### Config ↔ Environment
The `Config` object is **immutable** during a test session and validated by Pydantic. If `BASE_URL` is malformed, the run fails in the first second, not five minutes in.

### Framework ↔ App
`src/framework/` is the *generic* framework — anything specific to saucedemo lives in `src/framework/pages/` and `tests/`. If you point this at a new app, you replace pages and tests; everything else stays.

---

## Key trade-offs (debated and decided)

| Decision                     | Choice                            | Why                                                                                |
| ---------------------------- | --------------------------------- | ---------------------------------------------------------------------------------- |
| UI library                   | Playwright                        | Auto-waits, parallel-safe contexts, built-in tracing — fewer flakes than Selenium  |
| Test runner                  | pytest                            | De-facto Python standard; rich fixture model >> JUnit/TestNG for setup/teardown    |
| BDD layer                    | None                              | Pure pytest is faster to learn and edit; Cucumber-style indirection rarely worth it |
| POM style                    | BasePage + Components             | Familiar to Java devs, scales without ceremony of Screenplay                       |
| Locator references           | strings, not pre-resolved         | No stale-element bugs, lazy resolution                                             |
| Default scope of `page`      | function                          | One context per test = no cookie bleed; <100ms cost vs sharing                     |
| Reporting                    | Allure + pytest-html              | Allure for CI dashboards, pytest-html as zero-setup local fallback                 |
| Dependency manager           | uv                                | 10–100× faster than pip; replaces venv+pip+pip-tools+pyenv with one binary         |

See [02-tooling-decisions.md](02-tooling-decisions.md) for the longer pros/cons rationale.
