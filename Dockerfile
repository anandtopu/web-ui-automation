# syntax=docker/dockerfile:1.7
# Playwright ships an official image that already contains all browsers
# and all required system dependencies. This is the fastest, most reliable
# way to run the framework in CI.
#
# https://playwright.dev/python/docs/docker
FROM mcr.microsoft.com/playwright/python:v1.47.0-jammy

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Install uv (fast Rust-based pip replacement)
COPY --from=ghcr.io/astral-sh/uv:0.4.20 /uv /usr/local/bin/uv

# Copy dependency manifests first to maximise Docker layer caching.
COPY pyproject.toml ./
COPY uv.lock* ./

# Install runtime deps (no dev)
RUN uv sync --frozen --no-dev || uv sync --no-dev

# Copy the rest of the project
COPY . .

# Default entrypoint: run pytest. Override with `docker run ... pytest tests/smoke`
ENTRYPOINT ["uv", "run", "pytest"]
CMD ["-m", "smoke"]
