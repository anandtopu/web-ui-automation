# 06 — Fixtures: pytest vs JUnit/TestNG

This is the single most "different" thing in pytest compared to JVM testing. Once it clicks, everything else falls into place.

---

## 1. The mental model

In TestNG / JUnit, setup is **imperative**: `@BeforeMethod` runs, mutates state, the test sees it.

```java
class CartTests {
    Page page;
    User user;

    @BeforeMethod
    void setup() {
        page = browser.newPage();
        user = login(page, "standard_user", "secret_sauce");
    }
}
```

In pytest, setup is **dependency injection**: a test *declares* what it needs as parameter names; pytest finds matching fixtures and constructs them in dependency order.

```python
def test_cart_has_two_items(logged_in_page, cart_page):  # declares deps
    ...
```

pytest looks at each parameter name → finds a fixture with that name in `conftest.py` (or imported via plugins) → resolves `cart_page` → which itself depends on `logged_in_page` → which depends on `page`, `config`, `standard_user` → all the way down. It's transitive, type-safe (with type hints), and lazy (fixtures only run if a test asks for them).

---

## 2. Anatomy of a fixture

```python
import pytest

@pytest.fixture                 # default scope = "function"
def login_page(page, config):
    """page and config are themselves fixtures — pytest resolves them first."""
    lp = LoginPage(page, config)
    lp.open()
    yield lp                    # everything before yield = setup; everything after = teardown
    # No teardown needed here, but if there were:
    # lp.cleanup()
```

The `yield` pattern replaces both `@BeforeEach` AND `@AfterEach` in one function. The teardown runs even if the test fails.

---

## 3. Scopes — when does a fixture run?

| pytest scope | TestNG analogue           | Lifetime                    | Use for                         |
| ------------ | ------------------------- | --------------------------- | ------------------------------- |
| `function`   | `@BeforeMethod`           | per test (default)          | DB row, page object, user       |
| `class`      | `@BeforeClass`            | per `class Test*:`          | shared expensive setup in class |
| `module`     | (no exact analogue)       | per `test_*.py` file        | rare; per-file caches           |
| `package`    | (no analogue)             | per directory               | very rare                       |
| `session`    | `@BeforeSuite`            | once per `pytest` invocation | config, browser instance       |

```python
@pytest.fixture(scope="session")
def config() -> Config: ...

@pytest.fixture(scope="function")  # default
def login_page(page) -> LoginPage: ...
```

**Rule of thumb:** start at `function` scope, widen only if you measure a perf problem. A function-scoped fixture is the safest default — no shared state.

---

## 4. `autouse=True` — the implicit fixture

Sometimes you want a fixture to run for every test *without* the test asking for it (e.g. apply default timeouts).

```python
@pytest.fixture(autouse=True)
def _set_default_timeouts(page, config):
    page.set_default_timeout(config.timeouts.default_ms)
```

This is the closest equivalent to TestNG's `@BeforeMethod` on a base class. Use sparingly — autouse fixtures are invisible to anyone reading a single test file.

---

## 5. Discovery: `conftest.py`

`conftest.py` is the magic filename pytest auto-loads. Fixtures defined there are visible to every test in the same directory and below — no imports needed.

```
tests/
├── conftest.py            # visible everywhere under tests/
├── smoke/
│   ├── conftest.py        # visible only under smoke/
│   └── test_smoke.py
└── ui/
    └── test_login.py      # sees tests/conftest.py fixtures only
```

**Java analogue:** like a base test class, but inheritance is by directory, not by `extends`.

---

## 6. Parametrization

```python
@pytest.mark.parametrize(
    "username,password,expected",
    [
        ("standard_user", "secret_sauce", "/inventory.html"),
        ("locked_out_user", "secret_sauce", "error"),
    ],
    ids=["valid", "locked-out"],
)
def test_login(login_page, username, password, expected):
    login_page.login(username, password)
    ...
```

Equivalent in TestNG:
```java
@DataProvider(name = "logins")
public Object[][] logins() { return new Object[][] { ... }; }
@Test(dataProvider = "logins")
void testLogin(String u, String p, String expected) { ... }
```

You can also parametrize *fixtures themselves*:

```python
@pytest.fixture(params=["chromium", "firefox", "webkit"])
def cross_browser(request):
    return request.param
```

That fires every test that uses `cross_browser` once per browser. (We use `pytest-playwright`'s `--browser` CLI for the same effect.)

---

## 7. Markers — TestNG groups, basically

```python
@pytest.mark.smoke
def test_login(): ...

@pytest.mark.regression
@pytest.mark.slow
def test_full_checkout(): ...
```

Run subsets:
```bash
uv run pytest -m smoke
uv run pytest -m "regression and not slow"
```

Markers must be declared in `pyproject.toml` (we set `strict-markers` so unknown ones fail fast):

```toml
markers = [
    "smoke: critical happy-path tests",
    "regression: full regression suite",
    "slow: tests >10s",
]
```

---

## 8. Hooks — programmatic test lifecycle

For things that aren't quite fixtures, pytest exposes hooks. The most useful for UI automation:

```python
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Fires after every test phase. Use it for screenshot-on-failure."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page:
            page.screenshot(path=f"reports/{item.name}.png")
```

We use this in `tests/conftest.py` to capture screenshots + page HTML on every failure.

---

## 9. Common pitfalls (Java devs trip on these)

1. **Fixture name typo silently passes** — pytest just treats the parameter as an unknown arg and *errors* (good), but the error message is unhelpful unless you read it carefully.
2. **Mutating a session-scoped fixture** — don't. Treat session/class fixtures as immutable. Mutate only function-scoped ones.
3. **Forgetting `yield` for teardown** — without `yield`, there's no teardown phase. Use it whenever you allocate.
4. **Circular fixture dependencies** — pytest detects them and errors out, but the message takes a moment to parse.

---

## 10. Equivalent table

| TestNG / JUnit                          | pytest                                            |
| --------------------------------------- | ------------------------------------------------- |
| `@BeforeSuite` / `@BeforeAll` (static)  | `@pytest.fixture(scope="session")`                |
| `@BeforeClass` / `@BeforeAll`           | `@pytest.fixture(scope="class")`                  |
| `@BeforeMethod` / `@BeforeEach`         | `@pytest.fixture` (function-scoped, default)      |
| `@AfterMethod`                          | code after `yield` in fixture                     |
| `@DataProvider`                         | `@pytest.mark.parametrize`                        |
| `@Test(groups = "smoke")`               | `@pytest.mark.smoke`                              |
| `@Listeners(MyListener.class)`          | `pytest_*` hooks in `conftest.py`                 |
| `@Test(dependsOnMethods = "...")`       | `pytest-dependency` plugin (avoid — couples tests)|
| testng.xml                              | `pyproject.toml` `[tool.pytest.ini_options]`      |
