"""Analytical filtering helpers for pre-aggregated Olist tables."""

from __future__ import annotations

import pandas as pd


def filter_monthly_sales(
    df: pd.DataFrame,
    start_month: str | None = None,
    end_month: str | None = None,
) -> pd.DataFrame:
    """Filter monthly_sales DataFrame by inclusive YYYY-MM bounds."""
    if df.empty or "month" not in df.columns:
        return df
    out = df.copy()
    if start_month:
        out = out[out["month"] >= start_month]
    if end_month:
        out = out[out["month"] <= end_month]
    return out.sort_values("month").reset_index(drop=True)


def filter_by_column(
    df: pd.DataFrame,
    column: str,
    selected: list[str] | None,
) -> pd.DataFrame:
    """Filter a DataFrame by a list of selected values when provided."""
    if df.empty or not selected or column not in df.columns:
        return df
    return df[df[column].isin(selected)].reset_index(drop=True)
