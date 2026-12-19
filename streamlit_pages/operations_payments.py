"""Page 5: Operations & Payments."""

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
from streamlit_services.formatting import (
    format_brl,
    format_days,
    format_int,
    format_pct,
)


def render(payload: dict[str, Any], filters: dict[str, Any]) -> None:
    """Render the Operations & Payments page."""
    kpis = payload.get("kpis", {})
    payments_df = to_dataframe(payload.get("payments"))
    statuses_df = filter_by_column(
        to_dataframe(payload.get("order_statuses")),
        column="status",
        selected=filters.get("statuses"),
    )

    st.caption(
        "Delivery metrics are computed on delivered orders with valid purchase, customer-delivery, "
        "and estimated-delivery timestamps."
    )
    render_kpi_row(
        [
            ("payment_value", format_brl(kpis.get("payment_value")), None),
            ("average_delivery_days", format_days(kpis.get("average_delivery_days")), None),
            ("on_time_rate", format_pct(kpis.get("on_time_rate")), None),
            ("Order Statuses", format_int(len(statuses_df)), None),
        ]
    )

    col1, col2 = st.columns(2)
    with col1:
        if payments_df.empty:
            st.info("No payment method data available.")
        else:
            fig_pay = px.bar(
                payments_df.sort_values("value", ascending=True),
                x="value",
                y="method",
                orientation="h",
                color_discrete_sequence=[PRIMARY_COLOR],
            )
            apply_chart_layout(fig_pay, "Payment Value by Method", "Payment Value (BRL)", "Payment Method")
            st.plotly_chart(fig_pay, width="stretch")

    with col2:
        if statuses_df.empty:
            st.info("No order statuses match the current filter.")
        else:
            fig_st = px.bar(
                statuses_df.sort_values("orders", ascending=True),
                x="orders",
                y="status",
                orientation="h",
                color_discrete_sequence=[SECONDARY_COLOR],
            )
            apply_chart_layout(fig_st, "Order Status Distribution (Filtered)", "Orders", "Status")
            st.plotly_chart(fig_st, width="stretch")

    render_data_table(payments_df, "Payment Methods", "payment_methods.csv", search_column="method")
    render_data_table(statuses_df, "Order Statuses", "order_statuses.csv", search_column="status")
