# 04 — Java → Python Cheatsheet for Automation Engineers

A side-by-side reference. Read this once cover-to-cover, then keep it open while you work.

---

## 1. Tooling

| Concept                    | Java                                          | Python                                                  |
| -------------------------- | --------------------------------------------- | ------------------------------------------------------- |
| Build/dependency manager   | Maven / Gradle                                | **uv** (or Poetry, pip-tools)                           |
| Manifest                   | `pom.xml` / `build.gradle`                    | `pyproject.toml`                                        |
| Lockfile                   | `dependency:tree` (no real lock)              | `uv.lock` / `poetry.lock`                               |
| Run a command in deps      | `mvn exec:java` / `gradle run`                | `uv run <cmd>`                                          |
| Test command               | `mvn test`                                    | `uv run pytest`                                         |
| Virtual env                | n/a (Maven repo per user)                     | `.venv/` per project (uv manages it)                    |
| Repository                 | Maven Central / Nexus                         | PyPI / index URLs                                       |

---

## 2. Test framework

| Concept              | TestNG / JUnit 5                          | pytest                                                          |
| -------------------- | ----------------------------------------- | --------------------------------------------------------------- |
| Test class required  | Yes                                       | No — top-level functions are tests                              |
| Test annotation      | `@Test`                                   | (none — function name `test_*` is enough)                       |
| Setup before each    | `@BeforeMethod` / `@BeforeEach`           | Function-scoped fixture (or `autouse=True`)                     |
| Setup before all     | `@BeforeClass` / `@BeforeAll`             | Class- or session-scoped fixture                                 |
| Teardown             | `@AfterMethod`                            | `yield` inside the fixture; code after `yield` is teardown      |
| Skip                 | `@Test(enabled=false)` / `@Disabled`      | `@pytest.mark.skip` / `pytest.skip("reason")`                   |
| Group / category     | `@Test(groups = "smoke")`                 | `@pytest.mark.smoke`                                            |
| Data provider        | `@DataProvider`                           | `@pytest.mark.parametrize`                                      |
| Assertions           | `assertEquals(a, b)` / AssertJ            | plain `assert a == b` — pytest rewrites the failure message    |
| Soft assertions      | `SoftAssert` (TestNG)                     | Project's `SoftAssert` util, OR Playwright's `expect()`         |
| Parallel             | `<suite parallel="methods">` / `@Execution(CONCURRENT)` | `pytest -n auto` (xdist plugin)                       |

### Hello-world side-by-side

```java
// JUnit 5
class LoginTests {
    private LoginPage loginPage;

    @BeforeEach
    void setup() { loginPage = new LoginPage(driver); loginPage.open(); }

    @Test
    void loginWithValidCredentials() {
        loginPage.login("standard_user", "secret_sauce");
        assertEquals("/inventory.html", driver.getCurrentUrl().getPath());
    }
}
```

```python
# pytest
def test_login_with_valid_credentials(login_page, standard_user):
    login_page.login(standard_user["username"], standard_user["password"])
    assert "/inventory.html" in login_page.page.url
```

`login_page` and `standard_user` are **fixtures** declared in `conftest.py`. pytest injects them by name.

---

## 3. OOP / language idioms

| Concept                  | Java                                       | Python                                              |
| ------------------------ | ------------------------------------------ | --------------------------------------------------- |
| Class                    | `public class Foo { ... }`                 | `class Foo:`                                        |
| Constructor              | `public Foo(int x) { this.x = x; }`        | `def __init__(self, x: int): self.x = x`            |
| `this`                   | `this`                                     | `self` (explicit first arg)                         |
| Static method            | `public static void bar()`                 | `@staticmethod` or just a module-level function     |
| Final field              | `private final int X = 10;`                | `X: Final[int] = 10`  (or just `X = 10` by convention) |
| Interface                | `interface Foo { ... }`                    | `class Foo(Protocol):` or `abc.ABC`                 |
| Inheritance              | `class B extends A`                        | `class B(A):`                                       |
| Multiple inheritance     | No (interfaces only)                       | Yes (use sparingly)                                 |
| `null`                   | `null`                                     | `None`                                              |
| Optional/nullable        | `Optional<T>`                              | `T \| None` (or `Optional[T]`)                       |
| Generics                 | `List<String>`                             | `list[str]` (3.9+) / `List[str]` (older)            |
| Streams                  | `list.stream().filter(...).collect(...)`   | List/dict/generator comprehensions, `map`, `filter` |
| Exception                | `try { } catch (Foo e) { }`                | `try: ... except Foo as e: ...`                     |
| Resource cleanup         | `try (var f = ...) { }`                    | `with open(...) as f:` (context manager)            |
| Lambda                   | `(x) -> x + 1`                             | `lambda x: x + 1`                                   |
| String format            | `String.format("%d", n)` / `"%s".formatted(s)` | `f"{n}"` (f-strings, prefer always)             |

### Type hints
Python is dynamically typed but supports optional static hints. **Use them.** They're checked by `mypy` in CI.

```python
def login(self, username: str, password: str) -> None: ...
def product_names(self) -> list[str]: ...
def find_user(uid: int) -> User | None: ...
```

---

## 4. Project layout

| Java/Maven                              | Python                                          |
| --------------------------------------- | ----------------------------------------------- |
| `src/main/java/...`                     | `src/<package>/...`                             |
| `src/test/java/...`                     | `tests/...`                                     |
| `src/main/resources/application.yml`    | `config/default.yaml`                           |
| `src/test/resources/testdata.csv`       | `resources/test_data/*.csv`                     |
| `target/`                               | `reports/`, `.pytest_cache/`, `dist/`           |
| `package com.foo.bar;` matches dirs     | Same: `framework/pages/login_page.py` ↔ `from framework.pages.login_page import LoginPage` |

Every directory that's an importable package needs an `__init__.py` (can be empty).

---

## 5. Page Object — same idea, fewer ceremonies

```java
// Selenium + Java
public class LoginPage extends BasePage {
    @FindBy(css = "[data-test='username']") WebElement username;
    @FindBy(css = "[data-test='password']") WebElement password;
    @FindBy(css = "[data-test='login-button']") WebElement loginButton;

    public LoginPage(WebDriver driver) { super(driver); PageFactory.initElements(driver, this); }

    public void login(String u, String p) {
        username.sendKeys(u);
        password.sendKeys(p);
        loginButton.click();
    }
}
```

```python
# Playwright + Python
class LoginPage(BasePage):
    USERNAME = '[data-test="username"]'
    PASSWORD = '[data-test="password"]'
    LOGIN_BUTTON = '[data-test="login-button"]'

    def login(self, username: str, password: str) -> None:
        self.fill(self.USERNAME, username)
        self.fill(self.PASSWORD, password)
        self.click(self.LOGIN_BUTTON)
```

Notice: **no `@FindBy`, no `PageFactory.initElements`, no stale-element risk.** Playwright resolves locators every time.

---

## 6. Logging

```java
private static final Logger log = LoggerFactory.getLogger(LoginPage.class);
log.info("Logging in user={}", username);
```

```python
log = get_logger(__name__)
log.info("Logging in user=%s", username)
```

---

## 7. Reading config

```java
// Spring
@Value("${app.base-url}") String baseUrl;
```

```python
# Pydantic
config = get_config()
base_url = config.app.base_url
```

---

## 8. Common runtime gotchas

- **Truthiness** — `if foo:` is True for non-empty strings/lists/dicts and non-zero numbers. `null`-check with `if foo is None:`.
- **Mutable default args** — `def fn(items=[])` shares the list across calls. Use `def fn(items=None): items = items or []`.
- **Indentation is syntax**, not style. Mixing tabs/spaces breaks parsing.
- **No `private`/`protected`** — leading underscore (`_field`) is convention for "internal", but it's not enforced.
- **Imports are statements** — circular imports fail at import time, not lazily. Keep dependency arrows clean.
