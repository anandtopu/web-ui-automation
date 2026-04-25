"""Layered configuration loader.

Precedence (highest first):
  1. CLI flags / pytest --base-url etc.   (handled by conftest, not here)
  2. Environment variables (.env or shell)
  3. config/<ENV>.yaml                    (e.g. dev.yaml, ci.yaml)
  4. config/default.yaml                  (always loaded as the base)

A typed Pydantic model validates the merged result so misconfiguration is
caught at process start, not three minutes into a flaky test.

Java analogue: think Spring's @ConfigurationProperties + application-{profile}.yml.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field, HttpUrl

# Load .env once at import time. Silent if the file doesn't exist.
load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CONFIG_DIR = PROJECT_ROOT / "config"


class BrowserConfig(BaseModel):
    name: str = "chromium"
    headless: bool = True
    slow_mo: int = 0
    viewport: dict[str, int] = Field(default_factory=lambda: {"width": 1440, "height": 900})
    locale: str = "en-US"
    timezone: str = "UTC"
    ignore_https_errors: bool = False


class TimeoutConfig(BaseModel):
    default_ms: int = 10_000
    navigation_ms: int = 30_000
    expect_ms: int = 5_000


class AppConfig(BaseModel):
    base_url: HttpUrl
    name: str = "App"


class ArtifactsConfig(BaseModel):
    screenshots_dir: str = "reports/screenshots"
    videos_dir: str = "reports/videos"
    traces_dir: str = "reports/traces"


class UserCredentials(BaseModel):
    username: str
    password: str


class Config(BaseModel):
    """Top-level typed config. Access via `get_config()`."""
    app: AppConfig
    browser: BrowserConfig = Field(default_factory=BrowserConfig)
    timeouts: TimeoutConfig = Field(default_factory=TimeoutConfig)
    artifacts: ArtifactsConfig = Field(default_factory=ArtifactsConfig)
    users: dict[str, UserCredentials] = Field(default_factory=dict)


# ---------------------------------------------------------------------------
# Loader
# ---------------------------------------------------------------------------
def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge `override` into `base`. Lists/scalars are replaced."""
    merged = dict(base)
    for key, value in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _apply_env_overrides(data: dict[str, Any]) -> dict[str, Any]:
    """Translate well-known env vars into config keys."""
    if base_url := os.getenv("BASE_URL"):
        data.setdefault("app", {})["base_url"] = base_url
    if browser := os.getenv("BROWSER"):
        data.setdefault("browser", {})["name"] = browser
    if (headless := os.getenv("HEADLESS")) is not None:
        data.setdefault("browser", {})["headless"] = headless.lower() in {"1", "true", "yes"}
    if slow_mo := os.getenv("SLOW_MO"):
        data.setdefault("browser", {})["slow_mo"] = int(slow_mo)
    return data


@lru_cache(maxsize=1)
def get_config(env: str | None = None) -> Config:
    """Return the merged, validated config singleton.

    `env` defaults to `$ENV` or `default`. Pass an explicit value in tests
    that need to swap profiles without touching the environment.
    """
    env_name = (env or os.getenv("ENV") or "default").lower()

    base = _read_yaml(CONFIG_DIR / "default.yaml")
    if env_name != "default":
        overlay = _read_yaml(CONFIG_DIR / f"{env_name}.yaml")
        base = _deep_merge(base, overlay)

    base = _apply_env_overrides(base)
    return Config(**base)
