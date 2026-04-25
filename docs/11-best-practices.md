# 11 — Best Practices

A condensed list of patterns that survive contact with reality.

---

## Locators

1. **Prefer `data-testid` / `data-test`.** Negotiate with frontend devs to add them. They're stable, decoupled from UX redesigns, and self-documenting.
2. **Then prefer accessibility-first locators** (`get_by_role`, `get_by_label`). They double as accessibility checks.
3. **Avoid generated CSS classes** like `.css-1ab2c3d` from CSS-in-JS — they're hash strings that change at every build.
4. **Avoid XPath unless you absolutely need to traverse upwards.** Even then, prefer Playwright's chained locators: `page.locator('.row', has_text='John').get_by_role('button', name='Edit')`.
5. **Locator strings live as class constants on the Page Object.** Never inline in test methods.
6. **Don't reuse locators across pages** — even if two pages have a `.submit-button`, give each Page Object its own constant.

---

## Waits

1. **Never use `time.sleep`.** Ever.
2. **Trust Playwright's auto-wait** — every action (`click`, `fill`, `select_option`) waits for visibility/stability/enabled before acting.
3. **Use `expect()`** for assertions on dynamic content — it polls automatically.
   ```python
   expect(page.locator(".total")).to_have_text("$32.39")
   ```
4. **For your own conditions**, use `expect(locator).to_be_visible()` rather than `is_visible()` in a loop.
5. **Set timeouts explicitly** when you know an action is slow (e.g., a 30s file upload):
   ```python
   page.locator("#upload").click(timeout=60_000)
   ```

---

## Test design

1. **One concept per test.** "Login then add to cart then checkout then verify email" is four tests.
2. **Use the smallest fixture that works.** A test that only checks form validation doesn't need `logged_in_page`.
3. **Don't test the framework.** No `test_login_page_loads` that just asserts the URL — that's covered by every other test.
4. **Include the requirement in the test name.** `test_login_with_locked_user_shows_specific_error`, not `test_login_2`.
5. **Failure messages must be diagnostic.**
   ```python
   assert checkout.is_complete(), f"Checkout did not complete; URL={page.url}, error={checkout.error_text() if checkout.has_error() else 'none'}"
   ```

---

## Page Objects

1. **Locators are private; methods are public.**
2. **Method names express user intent**: `proceed_to_checkout()`, not `click_continue_button()`.
3. **No assertions in Page Objects.** Expose state.
4. **No `time.sleep`, no explicit waits inside actions.** `BasePage.click()` already auto-waits.
5. **Compose, don't inherit deeply.** A 5-level `BasePage → CheckoutBasePage → CheckoutStep1Page` chain is a smell.
6. **Components for shared widgets** (header, modal). One class per widget.

---

## Fixtures

1. **Default to function scope.** Widen only when measured.
2. **Yield-style for setup+teardown** in a single function.
3. **One fixture, one job.** Don't have `_setup_everything()`.
4. **Name fixtures after what they return**, not what they do: `logged_in_page`, not `do_login`.
5. **Autouse sparingly** — invisible setup confuses readers.

---

## Data

1. **Externalise data when business stakeholders edit it**, otherwise inline `parametrize` is fine.
2. **Stable ids in `parametrize`** — never let pytest generate `case0/case1`.
3. **Seed Faker for reproducibility** in CI.
4. **Don't rely on test order** — every test must own its data.

---

## Logging & artefacts

1. **One screenshot per failure.** More is noise.
2. **Attach page HTML** on failure — invaluable when the screenshot doesn't show the bug.
3. **Use `@allure.step` on every Page Object action** — the report becomes a readable transcript.
4. **Log INFO for navigations and major actions, DEBUG for clicks/fills**.

---

## Performance

1. **Parallel matters more than fast tests.** A 30s test in 10 parallel processes beats a 3s test in serial.
2. **Reuse session-scoped state for read-only fixtures** (config, browser).
3. **Don't share BrowserContexts across tests** — fresh context = fresh session, no cookie bleed.
4. **Avoid `page.wait_for_timeout(N)` and `time.sleep(N)`**. They're guaranteed flake amplifiers.
5. **Watch the Trace Viewer** for unexpectedly slow actions — usually network calls you weren't aware of.

---

## Stability

1. **Quarantine flakes, don't ignore them.** A `@pytest.mark.flaky` with a JIRA link is fine; a silent `--reruns` everywhere is not.
2. **Re-run failed tests in isolation** to find ordering bugs.
3. **Pin browser versions** — `mcr.microsoft.com/playwright/python:v1.47.0-jammy`, not `:latest`.
4. **Pin dependency versions** via `uv.lock`.

---

## Code quality

1. **Type-hint everything.** mypy in CI catches Java-style NPEs before runtime.
2. **Run `ruff format` on save.** Removes formatting bikeshedding from PRs.
3. **No commented-out code.** Git history is your archive.
4. **Reviewable PR sizes.** A 600-line Page Object refactor is unreviewable.

---

## Ownership

1. **Tests have owners.** Tag with `@pytest.mark.team_X` or use a `CODEOWNERS` file.
2. **Track flake budgets.** A team with >5% flake rate fixes flakes before adding tests.
3. **A failing main is a P0.** No `@skip` on main without an open ticket and an SLA.
