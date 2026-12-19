"""Shared sidebar filter controls with session state and reset."""

from __future__ import annotations

from typing import Any

import streamlit as st


def render_global_filters(payload: dict[str, Any]) -> dict[str, Any]:
    """Render global filters in the sidebar and return selected values."""
    months = [row["month"] for row in payload.get("monthly_sales", []) if "month" in row]
    categories = sorted({row["category"] for row in payload.get("categories", []) if "category" in row})
    states = sorted({row["state"] for row in payload.get("states", []) if "state" in row})
    statuses = sorted({row["status"] for row in payload.get("order_statuses", []) if "status" in row})

    st.sidebar.markdown("### Global Filters")

    if st.sidebar.button("Reset Filters", width="stretch"):
        st.session_state["filter_start_month"] = months[0] if months else None
        st.session_state["filter_end_month"] = months[-1] if months else None
        st.session_state["filter_categories"] = []
        st.session_state["filter_states"] = []
        st.session_state["filter_statuses"] = []

    start_month = None
    end_month = None
    if months:
        start_month, end_month = st.sidebar.select_slider(
            "Month Range",
            options=months,
            value=(
                st.session_state.get("filter_start_month", months[0]),
                st.session_state.get("filter_end_month", months[-1]),
            ),
            key="filter_month_range",
        )

    selected_categories = st.sidebar.multiselect(
        "Product Categories",
        options=categories,
        default=st.session_state.get("filter_categories", []),
        key="filter_categories",
    )
    selected_states = st.sidebar.multiselect(
        "Customer States",
        options=states,
        default=st.session_state.get("filter_states", []),
        key="filter_states",
    )
    selected_statuses = st.sidebar.multiselect(
        "Order Status",
        options=statuses,
        default=st.session_state.get("filter_statuses", []),
        key="filter_statuses",
    )

    return {
        "start_month": start_month,
        "end_month": end_month,
        "categories": selected_categories,
        "states": selected_states,
        "statuses": selected_statuses,
    }
