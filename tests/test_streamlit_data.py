"""Tests for Streamlit data loading, validation, and filtering helpers."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from streamlit_services.analytics import filter_by_column, filter_monthly_sales
from streamlit_services.data_loader import (
    DataLoadError,
    load_dashboard_data,
    to_dataframe,
)
from streamlit_services.validation import validate_dashboard_payload


def test_load_dashboard_data_success() -> None:
    payload = load_dashboard_data()
    assert isinstance(payload, dict)
    assert validate_dashboard_payload(payload) == []


def test_load_dashboard_data_missing_file(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.json"
    with pytest.raises(DataLoadError):
        load_dashboard_data(missing)


def test_load_dashboard_data_empty_json(tmp_path: Path) -> None:
    empty_file = tmp_path / "empty.json"
    empty_file.write_text(json.dumps({}), encoding="utf-8")
    with pytest.raises(DataLoadError):
        load_dashboard_data(empty_file)


def test_validate_dashboard_payload_missing_keys() -> None:
    errors = validate_dashboard_payload({"meta": {}})
    assert any("kpis" in err for err in errors)


def test_filter_monthly_sales_range() -> None:
    df = to_dataframe(
        [
            {"month": "2017-01", "revenue": 100.0, "orders": 2, "units": 2},
            {"month": "2017-02", "revenue": 200.0, "orders": 4, "units": 4},
            {"month": "2017-03", "revenue": 300.0, "orders": 6, "units": 6},
        ]
    )
    filtered = filter_monthly_sales(df, start_month="2017-02", end_month="2017-03")
    assert list(filtered["month"]) == ["2017-02", "2017-03"]


def test_filter_by_column_handles_empty_and_selection() -> None:
    df = pd.DataFrame([{"state": "SP", "revenue": 10.0}, {"state": "RJ", "revenue": 5.0}])
    assert len(filter_by_column(df, "state", [])) == 2
    filtered = filter_by_column(df, "state", ["SP"])
    assert list(filtered["state"]) == ["SP"]
