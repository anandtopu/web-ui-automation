# 13 — Troubleshooting

A symptom → diagnosis → fix table for the issues you'll actually hit.

---

## Setup / install

| Symptom                                                      | Likely cause                                | Fix                                                  |
| ------------------------------------------------------------ | ------------------------------------------- | ---------------------------------------------------- |
| `uv: command not found`                                      | `uv` not on PATH                            | Re-source shell or add `~/.local/bin` to PATH        |
| `uv sync` fails with SSL                                     | Corporate proxy / cert                      | `export UV_INSECURE=1` (last resort) or set CA bundle |
| `playwright install` hangs                                   | Behind a proxy that blocks `playwright.azureedge.net` | Set `HTTPS_PROXY` and `PLAYWRIGHT_DOWNLOAD_HOST`     |
| `Executable doesn't exist at .../chrome-linux/chrome`        | Browser binaries not installed              | `uv run playwright install --with-deps`              |
| `ModuleNotFoundError: framework`                             | Editable install missing                    | `uv sync` (re-installs the project as editable)      |
| Tests can't find `conftest.py` fixtures                      | Missing `__init__.py` in test dir           | Add empty `__init__.py`                               |

---

## Test execution

| Symptom                                                      | Likely cause                                | Fix                                                  |
| ------------------------------------------------------------ | ------------------------------------------- | ---------------------------------------------------- |
| `Locator timeout: element not found`                         | Wrong selector OR app didn't render in time | Use Playwright Inspector (`PWDEBUG=1`) and verify. Check screenshot artefact. |
| `Strict mode violation: locator resolved to N elements`      | Selector matches multiple                   | Add specificity, or `.first` if you really mean first |
| `expect(...).to_have_text(...)` fails by whitespace          | Hidden `\n` or non-breaking space           | Use `to_contain_text()` or normalise both sides      |
| Test passes locally, fails in CI                             | 1) Headed-only behaviour 2) Different timezone 3) Smaller viewport | Run `--headless --browser <ci-browser>` locally; check `viewport` in config |
| Test passes alone, fails in suite                            | Hidden ordering dependency                  | Run with `-p no:randomly` to confirm; isolate state  |
| `BrowserContext.close: Target page, context or browser has been closed` | Action after fixture teardown                  | A test action ran *after* `yield` in the fixture     |
| Random `TargetClosedError`                                   | OOM kill, test runner crash                 | Watch `dmesg` / job logs; reduce `-n` workers        |

---

## Flakiness

### Step 1 — reproduce
```bash
uv run pytest tests/path::test_name -p no:randomly --count=20    # pytest-repeat
```

### Step 2 — slow it down
```bash
uv run pytest tests/path::test_name --headed --slowmo 500
```

### Step 3 — look at the trace
On failure, `test-results/<nodeid>/trace.zip` exists. Open it:
```bash
uv run playwright show-trace test-results/.../trace.zip
```
The Trace Viewer shows the page state at every action. The flake is almost always one of:
1. An action fired before a JS handler attached.
2. A network request changed the DOM mid-action.
3. A selector matches a transient element that disappears.

### Step 4 — fix, don't retry
A `--reruns` flag is a band-aid. Diagnose the root cause.

---

## Performance

| Symptom                                                      | Diagnosis                                   | Fix                                                  |
| ------------------------------------------------------------ | ------------------------------------------- | ---------------------------------------------------- |
| Suite takes 5× longer than expected                          | Not parallel                                | Add `-n auto`                                        |
| One test takes 30s+                                          | Implicit wait swallowing real timeout       | Check `--durations=10` to find slowest tests; add explicit `expect` |
| First page load is always slow                               | Cold browser context                        | Reuse storage_state for auth                         |
| Allure report is huge                                        | Attaching giant HTML on every step          | Attach only on failure                               |

---

## Reporting

| Symptom                                                      | Cause / fix                                                              |
| ------------------------------------------------------------ | ------------------------------------------------------------------------ |
| Allure report empty                                          | `--alluredir` not passed; check `pyproject.toml`                         |
| `allure: command not found`                                  | Install Allure CLI (see `docs/03-getting-started.md`)                    |
| pytest-html report missing                                   | Did you delete `reports/`? Default path is `reports/pytest-html/report.html` |
| No history in Allure                                         | The `gh-pages` branch was reset, or first run                            |
| Trace doesn't open                                           | Old Playwright vs new trace; pin versions                                |

---

## CI-specific

| Symptom                                                      | Cause / fix                                                              |
| ------------------------------------------------------------ | ------------------------------------------------------------------------ |
| `Error: Cannot find module '@actions/...'`                   | Pin action to a specific tag, not `@main`                                |
| Tests fail only on `webkit`                                  | WebKit is stricter about same-site cookies and Service Workers           |
| Allure publish step skipped                                  | Workflow permissions; set `contents: write` and `pages: write`           |
| `no space left on device`                                    | Browsers + traces fill up runner disk; clean `test-results/` per shard   |
| Cache miss every run                                         | Cache key on `pyproject.toml` instead of `uv.lock`                       |

---

## Debugging recipes

### "Why doesn't this selector match?"
```bash
PWDEBUG=1 uv run pytest tests/ui/test_login.py::test_login_negative
```
Inspector lets you edit the selector and see live highlights.

### "Why does this test pass in isolation?"
```bash
uv run pytest tests/ -k "your_test or another_test_that_might_pollute" -p no:randomly
```
Toggle the second test on/off to find the culprit.

### "What did the page actually look like at failure time?"
- Screenshot: `reports/screenshots/<nodeid>...png`
- HTML: attached to Allure as `page-source.html`
- Full trace: `playwright show-trace test-results/.../trace.zip`

### "Why is `expect()` timing out?"
Increase the timeout to see if it's slow rendering vs wrong selector:
```python
expect(page.locator(...)).to_be_visible(timeout=30_000)
```
If it eventually passes — your default timeout is too low. If it never passes — your selector is wrong.

### "How do I run a single parametrized case?"
```bash
uv run pytest 'tests/ui/test_login.py::test_login_negative[wrong-password]'
```
Quote the brackets in shells that expand globs.
