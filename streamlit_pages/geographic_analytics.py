"""Page 3: Geographic Intelligence."""

from __future__ import annotations

from typing import Any

import plotly.express as px
import streamlit as st

from streamlit_components.charts import (
    PRIMARY_COLOR,
    SECONDARY_COLOR,
    apply_chart_layout,
)
from streamlit_components.kpi_cards import render_kpi_row
from streamlit_components.tables import render_data_table
from streamlit_services.analytics import filter_by_column
from streamlit_services.data_loader import to_dataframe
from streamlit_services.formatting import format_brl, format_int


def render(payload: dict[str, Any], filters: dict[str, Any]) -> None:
    """Render the Geographic Intelligence page."""
    states_df = filter_by_column(
        to_dataframe(payload.get("states")),
        column="state",
        selected=filters.get("states"),
    )
    cities_df = to_dataframe(payload.get("cities"))

    total_state_rev = states_df["revenue"].sum() if not states_df.empty else 0.0
    total_state_orders = states_df["orders"].sum() if not states_df.empty else 0

    render_kpi_row(
        [
            ("States Shown", format_int(len(states_df)), None),
            ("Top Cities Tracked", format_int(len(cities_df)), None),
            ("Filtered State Revenue", format_brl(total_state_rev), None),
            ("Filtered State Orders", format_int(total_state_orders), None),
        ]
    )

    col1, col2 = st.columns(2)
    with col1:
        if states_df.empty:
            st.info("No states match the current filter.")
        else:
            top_states = states_df.sort_values("revenue", ascending=False).head(15)
            fig_st = px.bar(
                top_states.sort_values("revenue", ascending=True),
                x="revenue",
                y="state",
                orientation="h",
                color_discrete_sequence=[PRIMARY_COLOR],
            )
            apply_chart_layout(fig_st, "Revenue by Customer State (Top 15)", "Revenue (BRL)", "State")
            st.plotly_chart(fig_st, width="stretch")

    with col2:
        if cities_df.empty:
            st.info("No city records available.")
        else:
            top_cities = cities_df.sort_values("revenue", ascending=False).head(15)
            fig_ct = px.bar(
                top_cities.sort_values("revenue", ascending=True),
                x="revenue",
                y="city",
                orientation="h",
                color_discrete_sequence=[SECONDARY_COLOR],
            )
            apply_chart_layout(fig_ct, "Top Customer Cities by Revenue", "Revenue (BRL)", "City")
            st.plotly_chart(fig_ct, width="stretch")

    render_data_table(states_df, "State Performance", "states_performance.csv", search_column="state")
    render_data_table(cities_df, "Top Customer Cities", "top_cities.csv", search_column="city")
