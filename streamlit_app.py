"""Streamlit entrypoint for the Sales Intelligence Platform."""

from __future__ import annotations

import streamlit as st

from streamlit_components.filters import render_global_filters
from streamlit_components.header import render_page_header
from streamlit_components.sidebar import render_sidebar_nav
from streamlit_pages import (
    business_insights,
    customer_analytics,
    executive_overview,
    geographic_analytics,
    operations_payments,
    product_seller,
)
from streamlit_services.data_loader import DataLoadError, load_dashboard_data
from streamlit_services.validation import validate_dashboard_payload

st.set_page_config(
    page_title="Sales Intelligence Platform",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGE_RENDERERS = {
    "Executive Overview": executive_overview.render,
    "Product & Seller Intelligence": product_seller.render,
    "Geographic Intelligence": geographic_analytics.render,
    "Customer Intelligence": customer_analytics.render,
    "Operations & Payments": operations_payments.render,
    "Business Insights": business_insights.render,
}


def main() -> None:
    """Run the Streamlit Sales Intelligence Platform."""
    with st.spinner("Loading analytical dataset..."):
        try:
            payload = load_dashboard_data()
        except DataLoadError as exc:
            st.error(f"Unable to load dashboard data: {exc}")
            st.stop()

    validation_errors = validate_dashboard_payload(payload)
    if validation_errors:
        st.error("Dashboard data validation failed:\n- " + "\n- ".join(validation_errors))
        st.stop()

    selected_page = render_sidebar_nav()
    filters = render_global_filters(payload)
    meta = payload.get("meta", {})

    render_page_header(
        title=selected_page,
        subtitle="Olist Brazilian E-Commerce Analytics — Streamlit Edition",
        meta=meta,
    )

    renderer = PAGE_RENDERERS.get(selected_page)
    if renderer:
        renderer(payload, filters)


if __name__ == "__main__":
    main()
