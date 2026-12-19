"""Shared Plotly chart styling helpers."""

from __future__ import annotations

import plotly.graph_objects as go

PRIMARY_COLOR = "#4F46E5"
SECONDARY_COLOR = "#0EA5E9"
MUTED_COLOR = "#64748B"


def apply_chart_layout(fig: go.Figure, title: str, xaxis_title: str = "", yaxis_title: str = "") -> go.Figure:
    """Apply consistent enterprise styling to a Plotly figure."""
    fig.update_layout(
        title={"text": title, "font": {"size": 15, "color": "#0F172A"}},
        xaxis_title=xaxis_title,
        yaxis_title=yaxis_title,
        template="plotly_white",
        margin={"l": 20, "r": 20, "t": 48, "b": 20},
        hovermode="x unified",
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
    )
    return fig
