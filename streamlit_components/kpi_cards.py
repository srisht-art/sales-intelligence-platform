"""KPI card row component."""

from __future__ import annotations

from collections.abc import Iterable

import streamlit as st

from streamlit_services.kpi_definitions import KPI_DEFINITIONS


def render_kpi_row(items: Iterable[tuple[str, str, str | None]]) -> None:
    """Render a row of KPI metrics.

    Each item is (kpi_key_or_label, formatted_value, optional_delta).
    """
    item_list = list(items)
    if not item_list:
        return
    cols = st.columns(len(item_list))
    for col, (key_or_label, value, delta) in zip(cols, item_list):
        defn = KPI_DEFINITIONS.get(key_or_label)
        label = defn.label if defn else key_or_label
        help_text = f"{defn.description} Formula: {defn.formula}" if defn else None
        with col:
            st.metric(label=label, value=value, delta=delta, help=help_text)
