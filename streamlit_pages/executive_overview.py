"""Page 1: Executive Overview."""

from __future__ import annotations

from typing import Any

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from streamlit_components.charts import (
    PRIMARY_COLOR,
    SECONDARY_COLOR,
    apply_chart_layout,
)
from streamlit_components.kpi_cards import render_kpi_row
from streamlit_components.tables import render_data_table
from streamlit_services.analytics import filter_by_column, filter_monthly_sales
from streamlit_services.data_loader import to_dataframe
from streamlit_services.formatting import format_brl, format_int, format_pct


def render(payload: dict[str, Any], filters: dict[str, Any]) -> None:
    """Render the Executive Overview page."""
    kpis = payload.get("kpis", {})

    st.caption("Global Dataset KPIs (full eligible dataset — not dynamically recalculated by sidebar filters)")
    render_kpi_row(
        [
            ("merchandise_revenue", format_brl(kpis.get("merchandise_revenue")), None),
            ("total_orders", format_int(kpis.get("total_orders")), None),
            ("unique_customers", format_int(kpis.get("unique_customers")), None),
            ("average_order_value", format_brl(kpis.get("average_order_value")), None),
            ("units_sold", format_int(kpis.get("units_sold")), None),
            ("on_time_rate", format_pct(kpis.get("on_time_rate")), None),
        ]
    )

    monthly_df = filter_monthly_sales(
        to_dataframe(payload.get("monthly_sales")),
        start_month=filters.get("start_month"),
        end_month=filters.get("end_month"),
    )
    categories_df = filter_by_column(
        to_dataframe(payload.get("categories")),
        column="category",
        selected=filters.get("categories"),
    )

    col1, col2 = st.columns(2)
    with col1:
        if monthly_df.empty:
            st.info("No monthly sales records match the selected month range.")
        else:
            fig_rev = px.line(
                monthly_df,
                x="month",
                y="revenue",
                markers=True,
                color_discrete_sequence=[PRIMARY_COLOR],
            )
            apply_chart_layout(fig_rev, "Monthly Merchandise Revenue (Filtered)", "Month", "Revenue (BRL)")
            st.plotly_chart(fig_rev, width="stretch")

    with col2:
        if monthly_df.empty:
            st.info("No monthly order records match the selected month range.")
        else:
            fig_ord = go.Figure(
                data=[
                    go.Bar(
                        x=monthly_df["month"],
                        y=monthly_df["orders"],
                        marker_color=SECONDARY_COLOR,
                        name="Eligible Orders",
                    )
                ]
            )
            apply_chart_layout(fig_ord, "Monthly Eligible Orders (Filtered)", "Month", "Orders")
            st.plotly_chart(fig_ord, width="stretch")

    if not categories_df.empty:
        top_cats = categories_df.sort_values("revenue", ascending=False).head(12)
        fig_cat = px.bar(
            top_cats.sort_values("revenue", ascending=True),
            x="revenue",
            y="category",
            orientation="h",
            color_discrete_sequence=[PRIMARY_COLOR],
        )
        apply_chart_layout(fig_cat, "Top Product Categories by Revenue (Filtered)", "Revenue (BRL)", "Category")
        st.plotly_chart(fig_cat, width="stretch")
    else:
        st.info("No product categories match the current filter.")

    if not monthly_df.empty:
        peak_row = monthly_df.loc[monthly_df["revenue"].idxmax()]
        st.markdown("### Executive Summary (Calculated)")
        st.markdown(
            f"- **Filtered Period**: `{monthly_df['month'].min()}` to `{monthly_df['month'].max()}` "
            f"({len(monthly_df)} months)\n"
            f"- **Filtered Revenue**: {format_brl(monthly_df['revenue'].sum())} across "
            f"{format_int(monthly_df['orders'].sum())} orders\n"
            f"- **Peak Month**: `{peak_row['month']}` with {format_brl(peak_row['revenue'])}"
        )

    render_data_table(monthly_df, "Monthly Sales Breakdown", "monthly_sales.csv")
