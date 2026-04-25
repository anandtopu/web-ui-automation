# 02 — Tooling Decisions

This is a record of *why* each tool was chosen, with the trade-offs spelled out. If you change the framework later, this document should be updated.

---

## 1. Browser library: **Playwright** (vs Selenium)

| Dimension              | Playwright                                   | Selenium 4                                  |
| ---------------------- | -------------------------------------------- | ------------------------------------------- |
| Auto-wait              | ✅ Built into every action                    | ❌ Manual `WebDriverWait` everywhere         |
| Multi-browser          | Chromium · Firefox · WebKit (Safari engine)  | Chrome · Firefox · Edge · Safari · IE       |
| Parallel isolation     | BrowserContext = free isolated session       | Driver per test; heavier, easier to bleed   |
| Network interception   | First-class (`page.route`)                   | DevTools Protocol, awkward in Python         |
| Tracing / time travel  | `page.tracing.start/stop` + viewer           | None equivalent                              |
| Codegen / Inspector    | `playwright codegen`, `PWDEBUG=1`            | Selenium IDE (separate)                     |
| Maturity               | Released 2020, stable, MS-backed             | Industry standard since 2004                |
| Mobile / native        | Web only                                     | Mobile via Appium                           |
| Org familiarity        | Lower                                        | Higher in QA teams                          |

**Why we picked Playwright:**
- Auto-wait alone removes ~80% of flakiness Selenium teams spend their time fighting.
- Tracing + the Trace Viewer makes failure diagnosis 10× faster than reading stack traces.
- BrowserContext gives free per-test isolation without driver overhead.

**Trade-offs we accept:**
- Less Stack Overflow / book material than Selenium (closing fast).
- No native Safari testing — `webkit` is the engine, not the actual macOS Safari.
- Less Java muscle-memory — but the gap is small; see [05-page-object-model.md](05-page-object-model.md).

**When to pick Selenium instead:** the team already has a deep Selenium codebase and bug-fixing culture, OR you need Edge/IE/native Safari, OR you need Appium-based mobile in the same suite.

---

## 2. Test runner: **pytest** (vs unittest, nose2, behave)

| Dimension          | pytest                                | unittest (stdlib)             | behave (BDD)              |
| ------------------ | ------------------------------------- | ----------------------------- | ------------------------- |
| Boilerplate        | Zero — just functions                 | Class + `setUp/tearDown`      | Feature files + steps     |
| Fixtures           | Powerful DI-style, scoped             | Per-class only                | Hooks + tagged scenarios  |
| Parametrize        | First-class `@pytest.mark.parametrize`| `subTest` (limited)           | `Examples:` table         |
| Plugin ecosystem   | Massive — xdist, html, allure, …      | Sparse                        | Smaller                   |
| Java analogue      | TestNG (closer than JUnit)            | JUnit 4                       | Cucumber-JVM              |

**Why pytest:** the fixture model is genuinely better than anything on the JVM. `setUp/tearDown` collapses into a single composable function with explicit dependencies. See [06-fixtures-vs-junit-testng.md](06-fixtures-vs-junit-testng.md).

**Trade-off:** Java devs miss class-level grouping. You can still use classes (see `python_classes = ["Test*"]` in `pyproject.toml`), but it's idiomatic to prefer functions + fixtures.

**Why no BDD:** Cucumber-style Gherkin adds a layer of indirection that's only worth it when *non-engineers actually write the .feature files*. In most teams they don't, so you pay the maintenance cost without the benefit. If your team genuinely uses Gherkin for stakeholder communication, swap in `pytest-bdd` — it plugs into the same fixtures.

---

## 3. Page Object style: **Classic POM + Components** (vs Screenplay, Functional)

```python
# Classic — familiar, mostly what Java teams already do
class LoginPage(BasePage):
    USERNAME = '[data-test="username"]'
    def login(self, user, pwd): ...
```

vs Screenplay:

```python
# Screenplay — powerful but the cognitive jump is huge for Java/Selenium devs
john.attempts_to(Login.with_credentials(user, pwd))
expect(john).to_see(That(Inventory.is_displayed()))
```

vs Functional:

```python
# Functional — Pythonic but loses muscle memory entirely
def login(page, user, pwd):
    page.fill('[data-test="username"]', user)
    ...
```

We chose **Classic POM with Components** because:
- Direct mental mapping to Selenium's `PageFactory` pattern.
- Components (e.g. `HeaderComponent`) prevent BasePage from becoming a god-object.
- Easy to refactor toward Screenplay later if the team wants it.

---

## 4. Dependency manager: **uv** (vs Poetry, pip, pip-tools)

| Tool        | Speed              | Lockfile     | Manages Python | Mental model                |
| ----------- | ------------------ | ------------ | -------------- | --------------------------- |
| `uv`        | 10–100× faster     | `uv.lock`    | ✅ yes          | Cargo for Python            |
| `Poetry`    | Slow installs      | `poetry.lock`| Partial        | npm for Python              |
| `pip-tools` | Medium             | `requirements.txt` (compiled) | ❌ | Lightweight                 |
| `pip`       | Slow + no locks   | None by default | ❌           | Stdlib baseline             |

**Why uv:** astral.sh built a Rust replacement that's faster than `pip install` even on warm caches, has a reliable lockfile, and manages Python versions itself. It's becoming the new default in 2025.

**Trade-off:** newer (started 2024), so older blogs/CI templates still use Poetry or plain pip. Migration is trivial — `uv` reads `pyproject.toml` directly.

**Migration note for Java devs:** `uv sync` ≈ `mvn install`. `uv run pytest` ≈ `mvn test` (uses a project-local venv automatically).

---

## 5. Reporting: **Allure + pytest-html**

| Tool          | Pros                                                 | Cons                                       |
| ------------- | ---------------------------------------------------- | ------------------------------------------ |
| Allure        | History, trends, attachments, search, pretty UI     | Needs Allure CLI; two-step generate→serve  |
| pytest-html   | Single self-contained `.html` file, zero setup      | No history, basic styling                  |
| ReportPortal  | Real-time, multi-project, queries                    | Heavyweight; needs server + DB             |
| JUnit XML     | Universal CI integration                             | Ugly, no detail                            |

**Strategy:** generate both. Allure goes to `gh-pages` for trends; pytest-html is the local fallback with no Allure CLI dependency.

---

## 6. Linting/typing: **ruff + mypy**

`ruff` replaces `flake8`, `isort`, `pylint`, and `black` with one ~10× faster Rust binary. `mypy` is the de-facto static type checker. These are the closest equivalents to Checkstyle + SpotBugs + ErrorProne in the JVM world.

---

## 7. CI: **GitHub Actions** (vs Jenkins, CircleCI, GitLab)

We use Actions because the repo lives on GitHub, the official `astral-sh/setup-uv` and Playwright actions are first-party, and matrix builds are trivial. Nothing in the framework is GH-specific — porting to Jenkins/GitLab is a workflow-file rewrite, not a framework change.

---

## Summary of trade-offs in one paragraph

We bet on **Playwright + pytest + uv + Allure** because together they minimise the two costs that dominate test-automation TCO: **flake-debugging time** (Playwright's auto-wait + Trace Viewer) and **environment drift** (uv's reproducible lockfile + Docker base image). The opportunity cost is institutional knowledge — Java teams know Selenium and Maven. We accept that cost because the productivity delta on greenfield projects is large enough to repay the learning curve in two sprints.
