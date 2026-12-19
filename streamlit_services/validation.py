"""Validation helpers for the Streamlit analytical payload."""

from __future__ import annotations

from typing import Any

REQUIRED_TOP_LEVEL_KEYS = (
    "meta",
    "kpis",
    "monthly_sales",
    "categories",
    "states",
    "cities",
    "products",
    "sellers",
    "payments",
    "order_statuses",
    "review_scores",
)


def validate_dashboard_payload(payload: dict[str, Any]) -> list[str]:
    """Return a list of validation error messages (empty when valid)."""
    errors: list[str] = []
    if not isinstance(payload, dict):
        return ["Payload must be a JSON object."]

    for key in REQUIRED_TOP_LEVEL_KEYS:
        if key not in payload:
            errors.append(f"Missing required section: '{key}'")

    kpis = payload.get("kpis")
    if isinstance(kpis, dict) and not kpis:
        errors.append("KPI section is empty.")

    return errors
