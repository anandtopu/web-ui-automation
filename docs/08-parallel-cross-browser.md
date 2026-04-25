# 08 — Parallel & Cross-Browser Execution

## 1. Three parallelism axes

Test runs scale along three axes; understand which one you're using.

| Axis           | Tool                       | Granularity            | When to use                         |
| -------------- | -------------------------- | ---------------------- | ----------------------------------- |
| **Processes**  | `pytest-xdist`             | one OS process per worker | Local dev box, CI shards            |
| **Browsers**   | `pytest-playwright --browser` | one variant per test  | Cross-browser coverage              |
| **CI shards**  | `--shard 1/N`              | one node per partition | Spread tests across CI runners      |

You can combine all three. Our GitHub Actions matrix runs `3 browsers × 2 shards × xdist auto` — about 12-way parallelism.

---

## 2. Worker-level parallelism with `pytest-xdist`

```bash
uv run pytest -n auto              # one worker per CPU
uv run pytest -n 4                 # 4 workers
uv run pytest -n 4 --dist loadfile # group by file (good for shared fixtures)
```

### Why it works for browser tests
Each xdist worker is a separate Python process with its own `Playwright` instance. Browser contexts are already isolated — no extra work needed. The only thing you must avoid is shared mutable state on disk.

### What can go wrong
- **Shared file paths**: two workers writing `reports/screenshots/login.png` will overwrite. Always include the test nodeid in artifact filenames (we do — see `tests/conftest.py`).
- **Shared accounts**: the demo site allows concurrent logins, but your real app might not. Use a pool of accounts indexed by `os.getpid()`.
- **Allure result collisions**: each test writes a unique JSON, so this is fine.

---

## 3. Cross-browser via `pytest-playwright`

```bash
uv run pytest --browser chromium --browser firefox --browser webkit
```

Every test that uses the `page` fixture is auto-parametrized across the listed browsers. The Allure report tags each result with the browser name.

### Skipping a browser for a specific test

```python
import pytest
from playwright.sync_api import Browser

@pytest.mark.skip_browser("webkit")   # provided by pytest-playwright
def test_safari_unsupported(page): ...
```

---

## 4. Sharding for CI

When you have, say, 200 tests and 4 runners, split them:

```bash
# Runner 1 of 4
uv run pytest --shard 1/4
# Runner 2 of 4
uv run pytest --shard 2/4
# ...
```

Sharding splits the *collected test list* deterministically (alphabetical by nodeid). Combined with xdist, each runner uses all its CPUs on its slice.

> Sharding requires `pytest-shard` or recent `pytest-playwright` — we include it via the `pytest-xdist` ecosystem.

---

## 5. Retries (don't abuse them)

Flaky-test retries hide real bugs. Use them sparingly, and always *file* the underlying flake.

```bash
uv run pytest --reruns 1 --reruns-delay 2
```

In our CI we allow 1 retry on PRs (developer ergonomics) but *not* on `main` builds (so flakes get noticed).

To mark a known-flaky test:

```python
@pytest.mark.flaky
def test_unstable(): ...
```

…and have a process for tracking those markers down.

---

## 6. Test isolation rules

For parallelism to be safe, every test must be **idempotent and self-contained**:

1. **Own its data** — create the user, item, or row it needs, or use disposable test data.
2. **Own its session** — start from a clean BrowserContext (we do, by default).
3. **Not rely on order** — never use module-level `_state` that other tests read.
4. **Clean up** — teardown in fixtures, not at the end of the test body.

If a test fails when you run it alone but passes in a suite, you have a hidden ordering dependency. Find and break it.

---

## 7. Local debugging tip

When debugging a flake under parallelism, reproduce serially first:

```bash
uv run pytest tests/ui/test_checkout.py -n0 -x   # single process, stop on first fail
```

Then re-introduce `-n auto` to confirm it's actually a parallelism issue and not a logic bug.

---

## 8. CI matrix recipe (reference)

Our `.github/workflows/ci.yml`:

```yaml
strategy:
  fail-fast: false
  matrix:
    browser: [chromium, firefox, webkit]
    shard:   [1, 2]
```

That gives **6 jobs**, each running:
```bash
uv run pytest --browser ${browser} -n auto --shard ${shard}/2 --reruns 1
```

Each job uploads its own Allure results; a final aggregation job merges them and publishes to `gh-pages`.
