"""Cached data loader for dashboard-data.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_PATH = PROJECT_ROOT / "dashboard-data.json"


class DataLoadError(RuntimeError):
    """Raised when the analytical data file cannot be loaded or parsed."""


@st.cache_data(show_spinner=False)
def load_dashboard_data(data_path: str | Path | None = None) -> dict[str, Any]:
    """Load and return the pre-aggregated dashboard JSON payload."""
    path = Path(data_path) if data_path else DEFAULT_DATA_PATH
    if not path.exists():
        raise DataLoadError(f"Analytical data file not found: {path.name}")

    try:
        raw_text = path.read_text(encoding="utf-8")
        payload = json.loads(raw_text)
    except (OSError, json.JSONDecodeError) as exc:
        raise DataLoadError(f"Failed to parse {path.name}: {exc}") from exc

    if not isinstance(payload, dict) or not payload:
        raise DataLoadError(f"Analytical data file {path.name} is empty or invalid.")

    return payload


def to_dataframe(records: list[dict[str, Any]] | None) -> pd.DataFrame:
    """Convert a list of JSON records to a DataFrame safely."""
    if not records:
        return pd.DataFrame()
    return pd.DataFrame(records)
