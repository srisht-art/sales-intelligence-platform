"""Formatting helpers for currency, counts, percentages, and durations."""

from __future__ import annotations


def format_brl(value: float | None, decimals: int = 2) -> str:
    """Format a numeric value as Brazilian Reais (R$)."""
    if value is None:
        return "—"
    return f"R$ {value:,.{decimals}f}"


def format_int(value: float | None) -> str:
    """Format an integer count with thousands separators."""
    if value is None:
        return "—"
    return f"{round(value):,}"


def format_pct(value: float | None, decimals: int = 2) -> str:
    """Format a percentage value."""
    if value is None:
        return "—"
    return f"{value:.{decimals}f}%"


def format_days(value: float | None, decimals: int = 1) -> str:
    """Format a duration in days."""
    if value is None:
        return "—"
    return f"{value:.{decimals}f} days"
