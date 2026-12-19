"""Data table and CSV export component."""

from __future__ import annotations

import pandas as pd
import streamlit as st


def render_data_table(
    df: pd.DataFrame,
    title: str,
    filename: str,
    search_column: str | None = None,
) -> None:
    """Render a searchable DataFrame with CSV download and empty-state handling."""
    st.subheader(title)
    if df.empty:
        st.info("No records match the current filter selection.")
        return

    display_df = df
    if search_column and search_column in df.columns:
        query = st.text_input(f"Search {title}", key=f"search_{filename}")
        if query:
            display_df = df[df[search_column].astype(str).str.contains(query, case=False, na=False)]

    if display_df.empty:
        st.info("No matching records found.")
        return

    st.dataframe(display_df, width="stretch", hide_index=True)
    csv_bytes = display_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download CSV",
        data=csv_bytes,
        file_name=filename,
        mime="text/csv",
        key=f"download_{filename}",
    )
