"""Sidebar navigation and branding component."""

from __future__ import annotations

import streamlit as st

PAGES = [
    "Executive Overview",
    "Product & Seller Intelligence",
    "Geographic Intelligence",
    "Customer Intelligence",
    "Operations & Payments",
    "Business Insights",
]


def render_sidebar_nav() -> str:
    """Render the dark navy sidebar branding and page selector."""
    st.sidebar.markdown("## Sales Intelligence")
    st.sidebar.caption("Olist E-Commerce Analytics")
    st.sidebar.divider()
    selected = st.sidebar.radio("Navigation", options=PAGES, label_visibility="collapsed")
    st.sidebar.divider()
    return selected
