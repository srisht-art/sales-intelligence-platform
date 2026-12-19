"""Tests for Streamlit KPI definitions and formatting helpers."""

from __future__ import annotations

from streamlit_services.data_loader import load_dashboard_data
from streamlit_services.formatting import (
    format_brl,
    format_days,
    format_int,
    format_pct,
)
from streamlit_services.kpi_definitions import KPI_DEFINITIONS


def test_kpi_definitions_cover_dashboard_kpis() -> None:
    payload = load_dashboard_data()
    kpis = payload["kpis"]
    for key in kpis:
        assert key in KPI_DEFINITIONS, f"Missing KPI definition for '{key}'"


def test_formatting_helpers() -> None:
    assert format_brl(1234.5) == "R$ 1,234.50"
    assert format_int(98199) == "98,199"
    assert format_pct(91.89) == "91.89%"
    assert format_days(12.6) == "12.6 days"
    assert format_brl(None) == "—"
    assert format_int(None) == "—"
