"""Page 2: Product & Seller Intelligence."""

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
    """Render the Product & Seller Intelligence page."""
    kpis = payload.get("kpis", {})
    categories_df = filter_by_column(
        to_dataframe(payload.get("categories")),
        column="category",
        selected=filters.get("categories"),
    )
    products_df = filter_by_column(
        to_dataframe(payload.get("products")),
        column="category",
        selected=filters.get("categories"),
    )
    sellers_df = filter_by_column(
        to_dataframe(payload.get("sellers")),
        column="state",
        selected=filters.get("states"),
    )

    st.caption("Global Dataset KPIs")
    render_kpi_row(
        [
            ("units_sold", format_int(kpis.get("units_sold")), None),
            ("Product Categories", format_int(len(payload.get("categories", []))), None),
            ("Top Sellers Tracked", format_int(len(payload.get("sellers", []))), None),
            ("merchandise_revenue", format_brl(kpis.get("merchandise_revenue")), None),
            ("freight_value", format_brl(kpis.get("freight_value")), None),
        ]
    )

    col1, col2 = st.columns(2)
    with col1:
        if categories_df.empty:
            st.info("No categories match the current filter.")
        else:
            top_cats = categories_df.sort_values("revenue", ascending=False).head(15)
            fig_cat = px.bar(
                top_cats.sort_values("revenue", ascending=True),
                x="revenue",
                y="category",
                orientation="h",
                color_discrete_sequence=[PRIMARY_COLOR],
            )
            apply_chart_layout(fig_cat, "Top 15 Categories by Revenue", "Revenue (BRL)", "Category")
            st.plotly_chart(fig_cat, width="stretch")

    with col2:
        if sellers_df.empty:
            st.info("No sellers match the current state filter.")
        else:
            top_sellers = sellers_df.sort_values("revenue", ascending=False).head(15)
            top_sellers = top_sellers.copy()
            top_sellers["seller_short"] = top_sellers["seller_id"].str[:10] + "..."
            fig_sel = px.bar(
                top_sellers.sort_values("revenue", ascending=True),
                x="revenue",
                y="seller_short",
                color="state",
                orientation="h",
                color_discrete_sequence=[SECONDARY_COLOR, PRIMARY_COLOR],
            )
            apply_chart_layout(fig_sel, "Top Sellers by Revenue", "Revenue (BRL)", "Seller ID")
            st.plotly_chart(fig_sel, width="stretch")

    render_data_table(products_df, "Top Products", "top_products.csv", search_column="category")
    render_data_table(sellers_df, "Top Sellers", "top_sellers.csv", search_column="state")
