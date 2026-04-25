"""Test-data loaders for JSON / CSV / Excel.

Used to feed `pytest.parametrize` from external files so business analysts
or QA leads can edit the dataset without touching Python code.

Java analogues:
- TestNG @DataProvider returning Object[][]
- JUnit 5 @MethodSource / @CsvFileSource
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

# Resolve relative to project root regardless of cwd.
_DATA_DIR = Path(__file__).resolve().parents[3] / "resources" / "test_data"


def _resolve(path: str | Path) -> Path:
    p = Path(path)
    return p if p.is_absolute() else _DATA_DIR / p


def load_json(path: str | Path) -> Any:
    with _resolve(path).open(encoding="utf-8") as fh:
        return json.load(fh)


def load_csv(path: str | Path) -> list[dict[str, str]]:
    with _resolve(path).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def load_xlsx(path: str | Path, sheet: str | None = None) -> list[dict[str, Any]]:
    """Optional: requires openpyxl. Reads first sheet by default."""
    from openpyxl import load_workbook

    wb = load_workbook(_resolve(path), data_only=True)
    ws = wb[sheet] if sheet else wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(h) for h in rows[0]]
    return [dict(zip(headers, row, strict=False)) for row in rows[1:]]
