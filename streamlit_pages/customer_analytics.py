"""Page 4: Customer Intelligence."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

from streamlit_components.charts import (
    PRIMARY_COLOR,
    SECONDARY_COLOR,
    apply_chart_layout,
)
from streamlit_components.kpi_cards import render_kpi_row
from streamlit_components.tables import render_data_table
from streamlit_services.data_loader import to_dataframe
from streamlit_services.formatting import format_brl, format_int, format_pct


def render(payload: dict[str, Any], filters: dict[str, Any]) -> None:
    """Render the Customer Intelligence page."""
    kpis = payload.get("kpis", {})
    unique_cust = kpis.get("unique_customers", 0) or 0
    repeat_cust = kpis.get("repeat_customers", 0) or 0
    one_time_cust = max(unique_cust - repeat_cust, 0)
    total_orders = kpis.get("total_orders", 0) or 0
    avg_orders_per_cust = round(total_orders / unique_cust, 2) if unique_cust else 0.0

    st.caption(
        "Customer metrics use `customer_unique_id` (distinct individuals), not order-level `customer_id`."
    )
    render_kpi_row(
        [
            ("unique_customers", format_int(unique_cust), None),
            ("repeat_customers", format_int(repeat_cust), None),
            ("repeat_purchase_rate", format_pct(kpis.get("repeat_purchase_rate")), None),
            ("Avg Orders / Customer", f"{avg_orders_per_cust:.2f}", None),
            ("merchandise_revenue", format_brl(kpis.get("merchandise_revenue")), None),
        ]
    )

    col1, col2 = st.columns(2)
    with col1:
        seg_df = pd.DataFrame(
            [
                {"Segment": "One-Time Customers", "Customers": one_time_cust},
                {"Segment": "Repeat Customers (2+ Orders)", "Customers": repeat_cust},
            ]
        )
        fig_seg = px.pie(
            seg_df,
            names="Segment",
            values="Customers",
            hole=0.45,
            color_discrete_sequence=[SECONDARY_COLOR, PRIMARY_COLOR],
        )
        apply_chart_layout(fig_seg, "One-Time vs. Repeat Customers")
        st.plotly_chart(fig_seg, width="stretch")

    with col2:
        reviews_df = to_dataframe(payload.get("review_scores"))
        if reviews_df.empty:
            st.info("No review score data available.")
        else:
            fig_rev = px.bar(
                reviews_df.sort_values("score"),
                x="score",
                y="reviews",
                color_discrete_sequence=[PRIMARY_COLOR],
            )
            apply_chart_layout(fig_rev, "Customer Review Score Distribution", "Review Score (1-5)", "Reviews")
            st.plotly_chart(fig_rev, width="stretch")

    render_data_table(to_dataframe(payload.get("review_scores")), "Review Score Summary", "review_scores.csv")
