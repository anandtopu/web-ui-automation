# 05 — The Page Object Model in Playwright

## 1. The five rules of a good Page Object

1. **One Page Object per logical screen / dialog / fragment.** Not per URL — sometimes one URL has multiple modes.
2. **Locators are private data; methods are the public API.** External code (tests) should never see CSS strings.
3. **Methods describe user intent, not mechanics.** `login(user, pwd)`, not `clickAndType`.
4. **No assertions inside Page Objects.** Page Objects expose state, tests assert on it.
5. **Composition over inheritance.** Reusable widgets (header, modal, table) are *components* — small classes the page composes.

---

## 2. Anatomy of our `BasePage`

```python
class BasePage:
    URL_PATH: str = ""

    def __init__(self, page: Page, config: Config | None = None) -> None:
        self.page = page
        self.config = config or get_config()
        self.log = get_logger(self.__class__.__name__)

    def open(self, *, wait_until: str = "domcontentloaded") -> "BasePage":
        self.page.goto(self.URL_PATH or "/", wait_until=wait_until)
        self.wait_until_loaded()
        return self

    def is_loaded(self) -> bool: return True
    def click(self, selector: str, **kw): self.page.locator(selector).click(**kw)
    def fill(self, selector: str, value: str): self.page.locator(selector).fill(value)
    def expect_visible(self, selector: str): expect(self.page.locator(selector)).to_be_visible()
```

### Why `is_loaded()` instead of `wait_for_login_button()` everywhere?
- Subclass overrides this with a single deterministic check (e.g. *"the products title is visible"*).
- Every page automatically waits the same way after `.open()` — no scattered `wait_for_*` calls.
- A failure here is a clear "page didn't load", not "selector wrong".

### Why `open()` returns `self`?
Fluent chaining: `LoginPage(page).open().login(u, p)`. Mirrors Selenium's PageFactory return-value pattern.

---

## 3. Locator strategy — which selector should I use?

In order of preference:

| Priority | Strategy                                 | Example                                  | Why                                   |
| -------- | ---------------------------------------- | ---------------------------------------- | ------------------------------------- |
| 1        | `data-testid` / `data-test`              | `'[data-test="username"]'`               | Stable, decoupled from look & feel    |
| 2        | Role + accessible name                   | `page.get_by_role("button", name="Log in")` | Mirrors how users + a11y tools find it |
| 3        | Label / placeholder text                 | `page.get_by_label("Username")`          | Stable for forms                      |
| 4        | Visible text                             | `page.get_by_text("Add to cart")`        | Decent fallback                       |
| 5        | CSS class                                | `'.login_credentials'`                   | Brittle — classes change with redesigns |
| 6        | XPath                                    | `'//input[@id="user-name"]'`             | Last resort; verbose, slow            |

In our framework we use **`data-test` attributes** wherever the app provides them, and Playwright role-based locators otherwise.

### Don't do this

```python
# BRITTLE
self.page.locator('div.row > div:nth-child(2) > button').click()
# What if marketing reorders the columns? Test breaks.

# OVER-SPECIFIC
self.page.locator('//*[@id="root"]/div/div[1]/div/header/nav/ul/li[3]/a')
# Generated XPath. Tied to current DOM structure.
```

### Do this

```python
self.page.get_by_role("button", name="Log in").click()
# OR
self.page.locator('[data-test="login-button"]').click()
```

---

## 4. Component objects — the antidote to god-page

When a widget is reused across multiple pages (header, modal, breadcrumb, table), extract it.

```python
# src/framework/pages/components/header_component.py
class HeaderComponent:
    BURGER = "#react-burger-menu-btn"
    LOGOUT = "#logout_sidebar_link"
    CART_BADGE = ".shopping_cart_badge"

    def __init__(self, page: Page) -> None:
        self.page = page

    def logout(self) -> None:
        self.page.locator(self.BURGER).click()
        self.page.locator(self.LOGOUT).click()

    def cart_count(self) -> int:
        badge = self.page.locator(self.CART_BADGE)
        return int(badge.inner_text()) if badge.count() else 0
```

Pages compose components:

```python
class InventoryPage(BasePage):
    def __init__(self, page, config=None):
        super().__init__(page, config)
        self.header = HeaderComponent(page)   # composition

# usage
inventory.header.logout()
assert inventory.header.cart_count() == 2
```

This is the single biggest refactor that scales POMs past ~10 pages.

---

## 5. Mapping common Selenium patterns to Playwright

| Selenium (Java)                              | Playwright (Python)                                  |
| -------------------------------------------- | ---------------------------------------------------- |
| `driver.findElement(By.cssSelector(s))`      | `page.locator(s)` (lazy)                             |
| `WebDriverWait(driver, 10).until(...)`       | Built-in: every action auto-waits up to default timeout |
| `element.click()`                            | `page.locator(s).click()`                            |
| `element.sendKeys("foo")`                    | `page.locator(s).fill("foo")`                        |
| `Select(el).selectByValue("v")`              | `page.locator(s).select_option("v")`                 |
| `Actions(driver).moveToElement(el).perform()`| `page.locator(s).hover()`                            |
| `JavascriptExecutor.executeScript(js, el)`   | `page.evaluate(js, locator)`                         |
| `driver.switchTo().frame(name)`              | `page.frame_locator(s)`                              |
| `driver.switchTo().alert().accept()`         | `page.on("dialog", lambda d: d.accept())`            |
| `driver.getCurrentUrl()`                     | `page.url`                                           |
| `driver.getTitle()`                          | `page.title()`                                       |

---

## 6. The "expose state, not assertion" rule (critical)

```python
# BAD — assertion buried in the page
class CartPage(BasePage):
    def assert_two_items(self) -> None:
        assert self.count(self.CART_ITEM) == 2

# GOOD — expose the state
class CartPage(BasePage):
    def item_count(self) -> int:
        return self.count(self.CART_ITEM)

# test:
def test_two_items_in_cart(cart_page):
    assert cart_page.item_count() == 2
```

The good version is reusable in *both* positive (`== 2`) and negative (`== 0` after removal) tests.

---

## 7. When NOT to use a Page Object

- **One-off API setup** that happens to need a UI step — keep it inline in the test or fixture.
- **Shared utilities** (date pickers, file uploads) — those are framework helpers, not Page Objects.
- **Login** — usually wrapped in a fixture (`logged_in_page`) instead of forcing every test to drive the LoginPage.
