# 12 — Common Pitfalls (Especially for Java Devs)

The list of things people get wrong on day 1–14. Read this *before* you write code, not after the post-mortem.

---

## Python language gotchas

### 1. Mutable default arguments
```python
def get_users(roles=[]):    # BUG: this list is shared across every call
    roles.append("admin")
    return roles
```
Use `None` as the sentinel:
```python
def get_users(roles=None):
    roles = list(roles or [])
```

### 2. Indentation is syntax
Mixing tabs and spaces silently breaks parsing. Configure your editor for **4 spaces, no tabs**. Ruff format enforces this.

### 3. `is` vs `==`
`is` checks identity (same object), `==` checks equality. Use `is` only for `None`, `True`, `False`. Never `if x == None`.

### 4. Truthiness traps
```python
config = get_config()
if config.users:                # OK — empty dict is falsy
    ...
if config.users["admin"]:       # KeyError if missing
    ...
if (admin := config.users.get("admin")) is not None:
    ...
```

### 5. Late-binding closures
```python
funcs = [lambda: i for i in range(3)]
print([f() for f in funcs])     # [2, 2, 2], not [0, 1, 2]
```
Capture explicitly:
```python
funcs = [lambda i=i: i for i in range(3)]
```

---

## pytest gotchas

### 6. Forgetting `__init__.py`
Tests in a directory without `__init__.py` work fine *until* you have two test files with the same name in different directories. pytest's "rootdir" then fails to disambiguate. Always add empty `__init__.py` to test dirs.

### 7. Fixture name typos error in odd ways
```python
def test_login(loggedin_page):   # typo
    ...
```
Error: `fixture 'loggedin_page' not found`. Read carefully — pytest tells you what *did* exist.

### 8. Shadowing fixtures by accident
A function-level variable named `page` will shadow the fixture for that test. Rename one.

### 9. `parametrize` with mutable values
```python
ITEMS = []
@pytest.mark.parametrize("item", ITEMS)
def test(item): ITEMS.append(...)   # silently mutates the parametrize source
```
Treat parametrize values as immutable.

### 10. Importing `conftest`
Don't. pytest auto-discovers it; importing it breaks discovery.

---

## Playwright gotchas

### 11. `page.click()` after navigation
After `page.goto()`, the page object is fine, but **stored Locator references on the previous page are not** — though Playwright's lazy-resolve forgives most of this. Re-fetch via `page.locator(...)` if in doubt.

### 12. Auto-wait isn't omniscient
Playwright waits for *element actionability*, not for *your application's idea of ready*. If a button is visible but a JS handler hasn't bound yet, the click happens but does nothing. Fix: wait for an outcome condition, not the button:
```python
page.locator("button").click()
expect(page.locator(".result")).to_be_visible()
```

### 13. Multiple matches
`page.locator(".item").click()` errors if there are multiple matches. Use `.first` or a more specific selector.

### 14. CSS selectors with quotes
`page.locator('input[name="user"]')` — if you wrote `'input[name='user']'`, that's a syntax error. Use double quotes inside.

### 15. iFrames
Selectors don't traverse frames. Use:
```python
frame = page.frame_locator("#payment-frame")
frame.locator("#card-number").fill("4242...")
```

### 16. Headed vs headless surprises
Some sites detect headless and behave differently. If a test passes headed and fails headless, suspect bot detection or media autoplay.

### 17. `time.sleep` vs `page.wait_for_timeout`
Both are wrong. Use `expect()` with a specific condition.

---

## Configuration gotchas

### 18. `.env` not loaded in CI
`python-dotenv` reads `.env` files that *exist on disk*. CI doesn't have your local `.env`. Always test with env vars, not just files.

### 19. Path issues on Windows
Use `Path` objects, never string concatenation. `Path("reports") / "screenshots" / "foo.png"` works on every OS.

### 20. Pydantic strict mode
Our `Config` model is strict — extra YAML keys are silently ignored, but missing required keys fail at startup. That's intentional. If you add a config key, also add it to the Pydantic model.

---

## Java→Python mental-model gotchas

### 21. No need for explicit waits
Java/Selenium teams reflexively add `WebDriverWait` everywhere. **Stop.** Playwright's actions auto-wait. Adding an extra `wait_for_visible` before a `click` is redundant.

### 22. No need for `PageFactory.initElements`
There's no equivalent and you don't want one. Locators are strings, resolved on every action. No `StaleElementReferenceException`.

### 23. Don't subclass `unittest.TestCase`
You *can*, but you lose pytest's fixture power. Stick with plain functions / classes.

### 24. Don't write a custom assertion class
pytest rewrites `assert` to give rich diff output. `assert a == b` is plenty for 95% of cases. Use `Playwright.expect()` for retried assertions.

### 25. Don't write your own logger wrapper
Use `logging.getLogger(__name__)`. Don't reinvent SLF4J.

---

## CI gotchas

### 26. Forgetting `--with-deps`
On Linux runners, `playwright install firefox` works locally but the binary is missing system libs. Always `playwright install --with-deps`.

### 27. Cache key not on lockfile
If your CI cache key is on `pyproject.toml` instead of `uv.lock`, you'll keep getting cache misses on every commit. Always key on the lockfile.

### 28. Allure history disappearing
The `peaceiris/actions-gh-pages` action overwrites unless you preserve history. Our workflow does. Don't break it.

### 29. Artifacts collide between matrix jobs
Always include matrix variables in artifact names: `allure-results-${{ matrix.browser }}-shard${{ matrix.shard }}`.

---

## Data gotchas

### 30. CSV with commas in fields
Use Python's `csv.DictReader` (we do). Don't roll your own with `split(",")`.

### 31. JSON with trailing commas
Python's `json` module rejects them. Some editors auto-add — turn that off.

### 32. Excel formulas as values
`openpyxl` returns the formula string (`=A1+B1`) unless `data_only=True`. We pass `data_only=True` in `data_provider.load_xlsx`.
