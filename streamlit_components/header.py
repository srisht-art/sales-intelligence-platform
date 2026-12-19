"""Page header and metadata banner components."""

from __future__ import annotations

from typing import Any

import streamlit as st


def render_page_header(title: str, subtitle: str, meta: dict[str, Any] | None = None) -> None:
    """Render a clean enterprise page header with optional dataset scope."""
    st.title(title)
    st.caption(subtitle)
    if meta:
        date_start = meta.get("date_start", "—")
        date_end = meta.get("date_end", "—")
        eligibility = meta.get("eligibility", "")
        currency = meta.get("currency", "BRL")
        st.caption(
            f"Dataset: Olist Brazilian E-Commerce ({date_start} to {date_end}) | "
            f"Currency: {currency} | {eligibility}"
        )
    st.divider()
