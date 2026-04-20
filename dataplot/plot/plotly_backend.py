"""
Plotly plotting backend.
"""

from __future__ import annotations
from typing import Optional

import pandas as pd

from ..config import PlotConfig
from ..transform.transforms import apply as apply_transform
from .styles import get_plotly_style


def render_plotly(df: pd.DataFrame, cfg: PlotConfig, save: Optional[str] = None) -> None:
    try:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
    except ImportError:
        raise ImportError("Install plotly: pip install plotly")

    style = get_plotly_style(cfg.style)
    colors = style["color_sequence"]
    template = style["template"]

    has_y2 = any(s.axis == "y2" for s in cfg.series)
    fig = make_subplots(specs=[[{"secondary_y": has_y2}]])

    x = df[cfg.x_column] if cfg.x_column else df.index

    TYPE_MAP = {
        "line": "scatter",
        "scatter": "scatter",
        "bar": "bar",
        "area": "scatter",
        "step": "scatter",
    }

    for i, sc in enumerate(cfg.series):
        color = sc.color or colors[i % len(colors)]
        series = df[sc.column].copy()

        if sc.transform:
            series = apply_transform(series, sc.transform, sc.transform_params)

        label = sc.label or sc.column
        is_y2 = sc.axis == "y2"

        if cfg.plot_type == "bar":
            trace = go.Bar(
                x=x, y=series, name=label,
                marker_color=color, opacity=sc.alpha,
            )
        elif cfg.plot_type == "area":
            trace = go.Scatter(
                x=x, y=series, name=label,
                fill="tozeroy", line=dict(color=color, width=sc.linewidth),
                opacity=sc.alpha,
            )
        elif cfg.plot_type == "scatter":
            trace = go.Scatter(
                x=x, y=series, name=label,
                mode="markers", marker=dict(color=color),
                opacity=sc.alpha,
            )
        elif cfg.plot_type == "step":
            trace = go.Scatter(
                x=x, y=series, name=label,
                line=dict(color=color, width=sc.linewidth, shape="hv"),
                opacity=sc.alpha,
            )
        else:  # line
            trace = go.Scatter(
                x=x, y=series, name=label,
                line=dict(color=color, width=sc.linewidth),
                opacity=sc.alpha,
            )

        fig.add_trace(trace, secondary_y=is_y2)

    # ── layout ───────────────────────────────────────────────────────────────
    fig.update_layout(
        title=cfg.title or "",
        template=template,
        showlegend=cfg.legend,
        width=cfg.figure_size[0] * 80,
        height=cfg.figure_size[1] * 80,
    )
    fig.update_xaxes(title_text=cfg.x_label or cfg.x_column, showgrid=cfg.grid)
    fig.update_yaxes(title_text=cfg.y_label or "", secondary_y=False, showgrid=cfg.grid)
    if has_y2:
        fig.update_yaxes(title_text=cfg.y2_label or "", secondary_y=True)

    if save:
        if save.endswith(".html"):
            fig.write_html(save)
        elif save.endswith(".png"):
            fig.write_image(save)
        elif save.endswith(".pdf"):
            fig.write_image(save)
        print(f"Saved → {save}")
    else:
        fig.show()
