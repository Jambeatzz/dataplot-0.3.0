"""
Core entry points: plot() and interactive_plot().
"""

from __future__ import annotations
import pandas as pd
from pathlib import Path
from typing import Optional, Union

from .io.loader import load_data
from .config import PlotConfig
from .dialog.wizard import run_wizard
from .plot.dispatcher import dispatch_plot


def plot(
    source: Union[str, Path, pd.DataFrame],
    config: Optional[Union[PlotConfig, dict, str, Path]] = None,
    *,
    save: Optional[str] = None,
    backend: str = "matplotlib",
) -> None:
    """
    Create a plot from *source* using *config*.

    Parameters
    ----------
    source  : path to CSV / Excel / Numbers file, or a DataFrame
    config  : PlotConfig object, dict, or path to a YAML/JSON config file.
              If None, an interactive wizard is started.
    save    : optional output path (PNG / HTML / PDF)
    backend : "matplotlib" or "plotly"
    """
    df = _resolve_source(source)

    if config is None:
        cfg = run_wizard(df)
    elif isinstance(config, dict):
        cfg = PlotConfig.from_dict(config)
    elif isinstance(config, (str, Path)):
        cfg = PlotConfig.from_file(config)
    else:
        cfg = config

    cfg.backend = cfg.backend or backend
    dispatch_plot(df, cfg, save=save)


def interactive_plot(
    source: Union[str, Path, pd.DataFrame],
    config: Optional[Union[PlotConfig, dict, str, Path]] = None,
    *,
    save: Optional[str] = None,
) -> None:
    """Shorthand: always uses the Plotly backend."""
    plot(source, config, save=save, backend="plotly")


# ── helpers ──────────────────────────────────────────────────────────────────

def _resolve_source(source):
    if isinstance(source, pd.DataFrame):
        return source
    from .io.loader import load_data
    return load_data(source)
