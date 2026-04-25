# 09 — Reporting

We generate two reports on every run:

1. **pytest-html** — single self-contained `report.html` file. No CLI to install. Read it locally, attach it to a Slack message.
2. **Allure** — rich dashboard with history, trends, attachments. Needs the Allure CLI to render, but the *results* (JSON in `reports/allure-results/`) are produced by `allure-pytest` automatically.

Plus, on failure, Playwright captures **screenshots, videos, and traces** which we attach to Allure.

---

## 1. pytest-html

Configured in `pyproject.toml`:

```toml
addopts = [
    "--html=reports/pytest-html/report.html",
    "--self-contained-html",
]
```

Open the file in any browser. Includes:
- Pass/fail status, duration
- Captured stdout/stderr/log
- Inline tracebacks
- Run metadata (Python version, plugins, env vars via `pytest-metadata`)

**Use it when:** you don't have an Allure server, or you want to attach a single artefact to a ticket.

---

## 2. Allure

### Generating

`allure-pytest` is a plugin. We pass `--alluredir=reports/allure-results` in `addopts`, so every run produces fresh results.

### Viewing

```bash
# Quickest — start a local server, render, open browser
uv run allure serve reports/allure-results

# Or generate a static site for hosting
uv run allure generate reports/allure-results --clean -o reports/allure-report
```

### What's in the report

- **Suites view** — tests grouped by their `tests/<suite>/` folder (we tag them automatically).
- **Behaviors view** — driven by `@allure.epic / @feature / @story` decorators.
- **Steps timeline** — every `@allure.step` decorated method becomes a step in the report. Our `BasePage.click()`, `fill()`, etc. are all decorated, so you see a clean play-by-play.
- **Attachments** — screenshots, page HTML on failure (added by our hook), Playwright trace.
- **Environment** — captured from `reports/allure-results/environment.properties` (written by the `_allure_environment` fixture in `tests/conftest.py`).
- **History** — Allure carries forward results from previous runs if `allure-history/` exists alongside `allure-results/` (our CI does this via the `peaceiris/actions-gh-pages` action).

### Attaching custom data

```python
import allure

allure.attach(
    json.dumps(payload, indent=2),
    name="API request",
    attachment_type=allure.attachment_type.JSON,
)

with allure.step("Apply discount code"):
    cart_page.apply_discount("SAVE10")
```

### Issue / TMS links

```python
@allure.issue("https://jira.example.com/browse/PROJ-123", "PROJ-123")
@allure.testcase("https://tms.example.com/case/45", "TC-45")
def test_paying_with_discount(): ...
```

These render as clickable badges next to the test in Allure.

---

## 3. Playwright artefacts (screenshots, videos, traces)

Configured via `pyproject.toml`:

```toml
addopts = [
    "--screenshot=only-on-failure",
    "--video=retain-on-failure",
    "--tracing=retain-on-failure",
]
```

| Artefact     | When                  | Where                                | Open with                                |
| ------------ | --------------------- | ------------------------------------ | ---------------------------------------- |
| Screenshot   | Test fails            | `test-results/<nodeid>/test-failed-1.png` | Any image viewer; auto-attached to Allure by our hook |
| Video        | Test fails            | `test-results/<nodeid>/video.webm`   | VLC / browser                            |
| Trace        | Test fails            | `test-results/<nodeid>/trace.zip`    | `playwright show-trace <file>` or trace.playwright.dev |

**The Trace Viewer is the killer feature.** It gives you:
- Action-by-action screenshot of the page at each step
- Live DOM snapshot at each instant (you can hover-inspect)
- Network log
- Console log
- Source code with the executing line highlighted

Open it once and you'll never want to debug a UI test any other way.

---

## 4. CI: publishing Allure to GitHub Pages

Our workflow:

1. Each matrix job uploads `reports/allure-results` as an artefact.
2. The `publish-allure` job downloads all of them, merges, runs `allure-report-action`, then pushes the static site to `gh-pages`.
3. The `gh-pages` branch is served by GitHub Pages — anyone with repo access sees the latest report at `https://<org>.github.io/<repo>/`.

To enable: in your repo settings, set **Pages → Source → Branch: gh-pages**.

---

## 5. JUnit XML for CI integrations

Some CI systems (and Jenkins-era tooling) want JUnit XML. Add to `addopts`:

```toml
"--junit-xml=reports/junit/results.xml",
```

This is required for Azure Pipelines, GitLab CI test summaries, TeamCity, etc.

---

## 6. Tips

- **One screenshot per failure, named for the test.** Multiple per failure = noise.
- **Don't attach huge HTML dumps for passing tests.** Allure caps individual attachments around 64 MB but the index gets slow.
- **Always include `environment.properties`** so future you remembers what config produced this report.
- **Tag tests with `@allure.severity`** for triage (`BLOCKER`, `CRITICAL`, `NORMAL`, `MINOR`, `TRIVIAL`).
