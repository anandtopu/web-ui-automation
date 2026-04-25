# 10 — CI/CD

## 1. Pipeline shape

```
┌─────────────────────┐
│  lint               │  ruff check + ruff format --check + mypy
└─────────┬───────────┘  fail fast — no point running browsers if static checks fail
          ▼
┌──────────────────────────────────────────────────────┐
│  test  (matrix: 3 browsers × 2 shards = 6 jobs)       │
│   - install uv → uv sync                             │
│   - playwright install --with-deps <browser>         │
│   - pytest -n auto --browser <b> --shard k/2         │
│   - upload allure-results / pytest-html / traces     │
└──────────────────────┬───────────────────────────────┘
                       ▼
┌─────────────────────────────────────────┐
│  publish-allure  (only on main)         │
│   - download all matrix artefacts       │
│   - merge results + history             │
│   - generate static report              │
│   - push to gh-pages                    │
└─────────────────────────────────────────┘
```

Total wall-clock for a typical run: 4–6 minutes. The matrix dominates; lint takes ~30s.

---

## 2. Why each piece is the way it is

### `astral-sh/setup-uv@v3`
Installs `uv` and sets up a **dependency cache keyed on `uv.lock`**. On a cache hit (most PRs), `uv sync` finishes in <2s. This is the closest equivalent to Maven's `~/.m2` cache hit.

### `playwright install --with-deps <browser>`
Per-job we install **only the browser the matrix asked for** (saves ~30s per job vs installing all three). `--with-deps` adds the OS libs Playwright needs — important on the Linux runners.

### `-n auto`
xdist auto-detects available CPUs (typically 2 on `ubuntu-latest`). Each job already has 2 cores, so this gives free 2× speedup on top of the matrix.

### `--shard k/N`
Splits the test list deterministically across matrix shards. With matrix_size=2 and `xdist auto=2`, six parallel jobs collectively run 4-way × 6 = 24 lanes.

### `--reruns 1 --reruns-delay 2`
One retry buys some flake tolerance for PRs without hiding chronic flakes (a one-rerun flake is loud enough to file a bug). On `main` we drop this.

### `if: always()` on artifact uploads
Capture artefacts whether the job passed or failed — passing runs are useful for comparing against future failures.

### Allure publish only on `main`
Avoids gh-pages history churn from feature branches.

---

## 3. Required GitHub repo settings

| Setting                                       | Value                              |
| --------------------------------------------- | ---------------------------------- |
| Settings → Pages → Source                     | Branch `gh-pages`                  |
| Settings → Actions → General → Workflow perms | Read and write permissions         |
| Branch protection on `main`                   | Require `lint` and `test` jobs     |

---

## 4. Running the same workflow locally with Docker

```bash
docker compose build
docker compose run tests              # smoke (default)
docker compose run tests -m regression
```

The Dockerfile uses the **official Playwright Python image** so browsers + system deps are pre-installed. Build time ≈ 30s (cached layers), runtime no different from native.

---

## 5. Secrets & credentials

The framework deliberately avoids embedding secrets:

- saucedemo creds are public demo creds.
- For real apps, inject via `${{ secrets.STAGING_USER }}` in the workflow → set as env vars → consumed by `config.py`'s env-var override layer.

```yaml
- name: Run tests
  env:
    BASE_URL: ${{ secrets.STAGING_URL }}
    SAUCE_USER: ${{ secrets.SAUCE_USER }}
    SAUCE_PASSWORD: ${{ secrets.SAUCE_PASSWORD }}
  run: uv run pytest -m smoke
```

Rule: **secrets only in the env vars block, never in `config/*.yaml`**.

---

## 6. Adding a new CI job — checklist

1. New `markers` entry in `pyproject.toml` if it's a new test category.
2. New step in `ci.yml` — copy an existing `test` job, change the `-m` filter.
3. Decide artefact retention (`retention-days`).
4. Update `README.md` and `docs/03-getting-started.md` if there's a new local command.

---

## 7. Self-hosted runners (when ubuntu-latest isn't enough)

For long-running suites, hosted runners get expensive. Self-hosted runners with the official Playwright Docker image baked in cut start-up time to <10s per job.

```yaml
runs-on: [self-hosted, linux, browser-tests]
container:
  image: mcr.microsoft.com/playwright/python:v1.47.0-jammy
```

---

## 8. Other CI targets

The framework is CI-agnostic. The only GH-specific bit is `.github/workflows/ci.yml`. Equivalents elsewhere:

| GitHub Actions step           | Jenkins                              | GitLab CI                  |
| ----------------------------- | ------------------------------------ | -------------------------- |
| `astral-sh/setup-uv`          | shell: `curl ... | sh`                | `image: astral-sh/uv`      |
| `actions/upload-artifact`     | `archiveArtifacts`                   | `artifacts:`               |
| Matrix                        | `axes` in `Matrix` plugin             | `parallel:matrix:`         |
| `gh-pages` publish            | `publishHTML`                        | `pages:` job               |
