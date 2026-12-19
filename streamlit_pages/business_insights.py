"""Page 6: Business Insights."""

from __future__ import annotations

from typing import Any

import streamlit as st

from streamlit_services.data_loader import to_dataframe
from streamlit_services.formatting import (
    format_brl,
    format_days,
    format_int,
    format_pct,
)


def render(payload: dict[str, Any], filters: dict[str, Any]) -> None:
    """Render data-backed business insights derived strictly from dashboard-data.json."""
    kpis = payload.get("kpis", {})
    categories_df = to_dataframe(payload.get("categories"))
    states_df = to_dataframe(payload.get("states"))
    payments_df = to_dataframe(payload.get("payments"))
    sellers_df = to_dataframe(payload.get("sellers"))

    st.markdown("### Key Analytical Findings")
    st.caption("All observations below are computed directly from the validated Olist analytical output.")

    if not categories_df.empty:
        top_cat = categories_df.sort_values("revenue", ascending=False).iloc[0]
        total_cat_rev = categories_df["revenue"].sum()
        share = (top_cat["revenue"] / total_cat_rev * 100) if total_cat_rev else 0.0
        st.markdown(
            f"1. **Top Revenue Category**: `{top_cat['category']}` leads with "
            f"{format_brl(top_cat['revenue'])} ({format_pct(share)} of category revenue)."
        )

    if not states_df.empty:
        top_state = states_df.sort_values("revenue", ascending=False).iloc[0]
        total_state_rev = states_df["revenue"].sum()
        share = (top_state["revenue"] / total_state_rev * 100) if total_state_rev else 0.0
        st.markdown(
            f"2. **Geographic Concentration**: `{top_state['state']}` generates "
            f"{format_brl(top_state['revenue'])} ({format_pct(share)} of state revenue) "
            f"across {format_int(top_state['orders'])} orders."
        )

    if not sellers_df.empty:
        top_seller = sellers_df.sort_values("revenue", ascending=False).iloc[0]
        st.markdown(
            f"3. **Top Seller**: Seller `{top_seller['seller_id']}` ({top_seller['state']}) "
            f"generated {format_brl(top_seller['revenue'])} across {format_int(top_seller['orders'])} orders."
        )

    st.markdown(
        f"4. **Customer Retention**: Only {format_pct(kpis.get('repeat_purchase_rate'))} of "
        f"{format_int(kpis.get('unique_customers'))} unique customers placed 2+ eligible orders "
        f"({format_int(kpis.get('repeat_customers'))} repeat customers)."
    )

    st.markdown(
        f"5. **Delivery Reliability**: Average delivery time is "
        f"{format_days(kpis.get('average_delivery_days'))} with an on-time rate of "
        f"{format_pct(kpis.get('on_time_rate'))}."
    )

    if not payments_df.empty:
        top_pay = payments_df.sort_values("value", ascending=False).iloc[0]
        st.markdown(
            f"6. **Dominant Payment Method**: `{top_pay['method']}` accounts for "
            f"{format_brl(top_pay['value'])} across {format_int(top_pay['transactions'])} transactions."
        )
