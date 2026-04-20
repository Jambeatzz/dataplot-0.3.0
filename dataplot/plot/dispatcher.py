"""
Dispatcher: routes to the correct backend based on cfg.backend.
"""

from __future__ import annotations
from typing import Optional
import pandas as pd

from ..config import PlotConfig


def dispatch_plot(df: pd.DataFrame, cfg: PlotConfig, save: Optional[str] = None) -> None:
    backend = (cfg.backend or "matplotlib").lower()

    if backend == "plotly":
        from .plotly_backend import render_plotly
        render_plotly(df, cfg, save=save)
    elif backend == "matplotlib":
        from .mpl_backend import render_matplotlib
        render_matplotlib(df, cfg, save=save)
    else:
        raise ValueError(f"Unknown backend '{backend}'. Use 'matplotlib' or 'plotly'.")
