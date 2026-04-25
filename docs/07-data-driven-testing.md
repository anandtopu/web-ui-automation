# 07 — Data-Driven Testing

Three idiomatic patterns, in order of complexity. **Pick the simplest one that fits your dataset size.**

---

## 1. Inline parametrization (best for ≤10 cases)

```python
@pytest.mark.parametrize(
    "username,password,expected_error",
    [
        ("",              "secret_sauce", "Username is required"),
        ("standard_user", "",             "Password is required"),
        ("standard_user", "WRONG",        "do not match any user"),
    ],
    ids=["empty-username", "empty-password", "wrong-password"],
)
def test_login_negative(login_page, username, password, expected_error):
    login_page.login(username, password)
    login_page.expect_error(expected_error)
```

- `ids=` makes the test report readable (`test_login_negative[empty-username]`).
- Visible in source, so reviewers see exactly what's tested.

**Java analogue:** `@ParameterizedTest @CsvSource(...)`.

---

## 2. External JSON / CSV (best for shared datasets)

When the dataset is curated outside engineering — by QA leads, product, ops — externalise it.

### JSON

```python
# resources/test_data/login_users.json
{
  "valid":   [{"id": "standard", "username": "standard_user", ...}],
  "invalid": [{"id": "wrong_password", ..., "expected_error": "..."}]
}
```

```python
from framework.utils.data_provider import load_json

_data = load_json("login_users.json")

@pytest.mark.parametrize(
    "case", _data["valid"], ids=[c["id"] for c in _data["valid"]]
)
def test_login_valid(login_page, case):
    login_page.login(case["username"], case["password"])
```

### CSV

```csv
case_id,first_name,last_name,postal_code,expected_outcome
CHK-001,John,Doe,90210,success
CHK-004,,Smith,90210,error_first_name
```

```python
from framework.utils.data_provider import load_csv

_cases = load_csv("checkout_data.csv")

@pytest.mark.parametrize("case", _cases, ids=[c["case_id"] for c in _cases])
def test_checkout(case): ...
```

### Excel
For stakeholders who insist on `.xlsx`:
```python
from framework.utils.data_provider import load_xlsx
_cases = load_xlsx("test_matrix.xlsx", sheet="Login")
```

> **Tip:** never `git diff` an Excel file. Prefer CSV/JSON unless a non-engineer absolutely needs Excel.

---

## 3. Generated / fake data (best for fuzz-style + load tests)

Use [`Faker`](https://faker.readthedocs.io/) for realistic randomized data:

```python
from faker import Faker
fake = Faker()

def test_checkout_with_random_address(logged_in_page):
    add_one_item_and_go_to_checkout(logged_in_page)
    CheckoutPage(logged_in_page).fill_information(
        first_name=fake.first_name(),
        last_name=fake.last_name(),
        postal_code=fake.postcode(),
    )
```

For deterministic randomness in CI, seed Faker:

```python
@pytest.fixture(autouse=True)
def _seed_faker():
    Faker.seed(42)
```

---

## 4. Composing fixtures with parametrize

You can parametrize a fixture and have multiple tests share that variation set without each repeating it:

```python
@pytest.fixture(params=["standard", "problem", "performance"])
def some_user(request, config):
    creds = config.users[request.param]
    return {"id": request.param, **creds.model_dump()}

def test_login(login_page, some_user):       # runs 3 times
    login_page.login(some_user["username"], some_user["password"])

def test_logout(logged_in_page, some_user):  # runs 3 times too
    ...
```

This is **far more powerful** than TestNG's `@DataProvider` — you're parametrizing the *dependency*, not the test.

---

## 5. Tips & traps

- **Stable ids = readable reports.** Always pass `ids=`. Don't rely on auto-generated `case0`, `case1`.
- **Don't pass live objects** as parametrize values — they're collected at import time and may be stale.
- **One assertion per loop iteration is fine.** Don't over-engineer with `subTest`-equivalents — pytest reports each parametrized run as its own result.
- **Be careful with mutable shared data.** Lists/dicts in parametrize are not deep-copied between runs.
- **Filter at the CLI:**
  ```bash
  uv run pytest -k "CHK-001 or CHK-002"   # by id substring
  ```
