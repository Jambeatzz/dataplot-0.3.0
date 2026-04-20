"""
dataplot.analysis – statistical analysis, trend fitting, peak detection,
FFT, correlation heatmaps, multi-file compare, and batch plotting.
"""

from __future__ import annotations
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Optional, Union
import glob


# ── statistics ───────────────────────────────────────────────────────────────

def statistics(
    source: Union[str, Path, pd.DataFrame],
    columns: Optional[list[str]] = None,
) -> pd.DataFrame:
    """
    Print and return a per-column statistics summary (min/max/mean/std/median/skew).
    """
    df = _load(source)
    cols = columns or list(df.select_dtypes(include="number").columns)
    stats = df[cols].agg(["min", "max", "mean", "std", "median",
                          lambda x: x.skew()]).T
    stats.columns = ["min", "max", "mean", "std", "median", "skew"]

    try:
        from rich.console import Console
        from rich.table import Table
        from rich import box
        console = Console()
        t = Table(box=box.SIMPLE_HEAD, header_style="bold cyan",
                  title="[bold]Descriptive Statistics[/bold]")
        t.add_column("Column", style="bold white")
        for c in stats.columns:
            t.add_column(c.capitalize(), justify="right")
        for col, row in stats.iterrows():
            t.add_row(str(col), *[f"{v:.4g}" for v in row])
        console.print(t)
    except ImportError:
        print(stats.to_string())

    return stats


# ── trend fitting ─────────────────────────────────────────────────────────────

def trend(
    source: Union[str, Path, pd.DataFrame],
    x_column: str,
    y_column: str,
    degree: int = 1,
    mode: str = "linear",
    save: Optional[str] = None,
) -> dict:
    """
    Fit a trend line to data and plot it.

    Parameters
    ----------
    degree : polynomial degree (mode='poly')
    mode   : 'linear' | 'poly' | 'exponential' | 'logarithmic'
    """
    df = _load(source)
    x = df[x_column].astype(float).values
    y = df[y_column].astype(float).values
    mask = np.isfinite(x) & np.isfinite(y)
    x, y = x[mask], y[mask]

    result = {}

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.scatter(x, y, color="#374151", s=15, alpha=0.5, label="Data", zorder=2)

    if mode in ("linear", "poly"):
        deg = 1 if mode == "linear" else degree
        coeffs = np.polyfit(x, y, deg)
        y_fit = np.polyval(coeffs, x)
        r2 = _r2(y, y_fit)
        label = f"Poly deg={deg}  R²={r2:.4f}"
        ax.plot(x, y_fit, color="#2563EB", linewidth=2, label=label)
        result = {"coeffs": coeffs.tolist(), "r2": r2, "mode": mode, "degree": deg}

    elif mode == "exponential":
        # fit ln(y) = a + b*x
        valid = y > 0
        ln_y = np.log(y[valid])
        coeffs = np.polyfit(x[valid], ln_y, 1)
        y_fit = np.exp(np.polyval(coeffs, x))
        r2 = _r2(y, y_fit)
        ax.plot(x, y_fit, color="#16A34A", linewidth=2,
                label=f"Exponential  R²={r2:.4f}")
        result = {"a": float(np.exp(coeffs[1])), "b": float(coeffs[0]),
                  "r2": r2, "mode": "exponential"}

    elif mode == "logarithmic":
        valid = x > 0
        coeffs = np.polyfit(np.log(x[valid]), y[valid], 1)
        y_fit = np.polyval(coeffs, np.log(np.clip(x, 1e-12, None)))
        r2 = _r2(y, y_fit)
        ax.plot(x, y_fit, color="#D97706", linewidth=2,
                label=f"Logarithmic  R²={r2:.4f}")
        result = {"coeffs": coeffs.tolist(), "r2": r2, "mode": "logarithmic"}

    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)
    ax.set_title(f"Trend fit: {y_column}")
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()

    _finish(fig, save)
    return result


# ── peak detection ────────────────────────────────────────────────────────────

def peaks(
    source: Union[str, Path, pd.DataFrame],
    x_column: str,
    y_column: str,
    prominence: float = 0.1,
    distance: int = 5,
    save: Optional[str] = None,
) -> pd.DataFrame:
    """
    Detect peaks (and valleys) using scipy.signal.find_peaks.

    Returns a DataFrame of detected peaks.
    """
    from scipy.signal import find_peaks as _find_peaks

    df = _load(source)
    x = df[x_column].values
    y = df[y_column].astype(float).values
    rng = y.max() - y.min()

    peak_idx, props = _find_peaks(y, prominence=prominence * rng, distance=distance)
    valley_idx, _ = _find_peaks(-y, prominence=prominence * rng, distance=distance)

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(x, y, color="#374151", linewidth=1, label=y_column)
    ax.scatter(x[peak_idx], y[peak_idx], color="#DC2626", s=60,
               zorder=4, label=f"Peaks ({len(peak_idx)})")
    ax.scatter(x[valley_idx], y[valley_idx], color="#2563EB", s=60,
               zorder=4, label=f"Valleys ({len(valley_idx)})")
    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)
    ax.set_title(f"Peak detection: {y_column}")
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    _finish(fig, save)

    peaks_df = pd.DataFrame({
        x_column: x[peak_idx],
        y_column: y[peak_idx],
        "type": "peak",
    })
    valleys_df = pd.DataFrame({
        x_column: x[valley_idx],
        y_column: y[valley_idx],
        "type": "valley",
    })
    return pd.concat([peaks_df, valleys_df]).sort_values(x_column).reset_index(drop=True)


# ── FFT ──────────────────────────────────────────────────────────────────────

def fft(
    source: Union[str, Path, pd.DataFrame],
    y_column: str,
    sample_rate: float = 1.0,
    save: Optional[str] = None,
) -> pd.DataFrame:
    """
    Compute and plot the Fast Fourier Transform (frequency spectrum).

    Parameters
    ----------
    sample_rate : samples per second (Hz). Set to match your data.
    """
    df = _load(source)
    y = df[y_column].astype(float).dropna().values
    N = len(y)
    freq = np.fft.rfftfreq(N, d=1.0 / sample_rate)
    amplitude = np.abs(np.fft.rfft(y)) / N

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(freq, amplitude, color="#7C3AED", linewidth=1)
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Amplitude")
    ax.set_title(f"FFT spectrum: {y_column}")
    ax.grid(True, alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    _finish(fig, save)

    return pd.DataFrame({"frequency_hz": freq, "amplitude": amplitude})


# ── correlation heatmap ───────────────────────────────────────────────────────

def correlate(
    source: Union[str, Path, pd.DataFrame],
    columns: Optional[list[str]] = None,
    method: str = "pearson",
    save: Optional[str] = None,
) -> pd.DataFrame:
    """
    Compute and plot a correlation matrix heatmap.

    Parameters
    ----------
    method : 'pearson' | 'spearman' | 'kendall'
    """
    df = _load(source)
    cols = columns or list(df.select_dtypes(include="number").columns)
    corr = df[cols].corr(method=method)

    fig, ax = plt.subplots(figsize=(max(6, len(cols)), max(5, len(cols) - 1)))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    plt.colorbar(im, ax=ax, label="Correlation")

    ax.set_xticks(range(len(cols)))
    ax.set_yticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=45, ha="right", fontsize=9)
    ax.set_yticklabels(cols, fontsize=9)

    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center",
                    fontsize=8, color="white" if abs(corr.iloc[i, j]) > 0.6 else "black")

    ax.set_title(f"Correlation matrix  ({method})")
    fig.tight_layout()
    _finish(fig, save)
    return corr


# ── compare multiple files ────────────────────────────────────────────────────

def compare(
    sources: list[Union[str, Path]],
    x: str,
    y: Union[str, list[str]],
    labels: Optional[list[str]] = None,
    style: str = "clean",
    save: Optional[str] = None,
    backend: str = "matplotlib",
) -> None:
    """
    Overlay data from multiple files in one plot.

    Parameters
    ----------
    sources : list of file paths
    x       : x-axis column name (must exist in all files)
    y       : y-axis column or list of columns
    labels  : custom legend labels per file
    """
    from ..plot.styles import apply_mpl_style

    y_cols = [y] if isinstance(y, str) else y
    colors = apply_mpl_style(style)
    fig, ax = plt.subplots(figsize=(12, 5))

    for i, src in enumerate(sources):
        df = _load(src)
        lbl_base = labels[i] if labels and i < len(labels) else Path(str(src)).stem
        for j, col in enumerate(y_cols):
            if col not in df.columns:
                continue
            color = colors[(i * len(y_cols) + j) % len(colors)]
            lbl = f"{lbl_base} – {col}" if len(y_cols) > 1 else lbl_base
            ax.plot(df[x], df[col], label=lbl, color=color, linewidth=1.5)

    ax.set_xlabel(x)
    ax.set_ylabel(", ".join(y_cols))
    ax.set_title("Comparison")
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    _finish(fig, save)


# ── batch plotting ────────────────────────────────────────────────────────────

def batch(
    pattern: str,
    config: Union[str, Path, "PlotConfig"],  # noqa: F821
    save_dir: str = "plots",
    format: str = "png",
) -> None:
    """
    Apply one PlotConfig to every matching file.

    Parameters
    ----------
    pattern  : glob pattern, e.g. 'data/*.csv'
    config   : PlotConfig object or path to YAML/JSON config
    save_dir : output directory
    format   : 'png' | 'pdf' | 'html'
    """
    from ..config import PlotConfig
    from ..plot.dispatcher import dispatch_plot
    from ..io.loader import load_data

    save_path = Path(save_dir)
    save_path.mkdir(parents=True, exist_ok=True)

    if isinstance(config, (str, Path)):
        cfg = PlotConfig.from_file(config)
    else:
        cfg = config

    files = sorted(glob.glob(pattern))
    if not files:
        print(f"No files matched pattern: {pattern}")
        return

    print(f"Batch: {len(files)} files → {save_path}/")
    for f in files:
        df = load_data(f)
        out = save_path / f"{Path(f).stem}.{format}"
        dispatch_plot(df, cfg, save=str(out))
        print(f"  ✓ {Path(f).name} → {out.name}")

    print(f"Done. {len(files)} plots saved to '{save_path}/'")


# ── helpers ───────────────────────────────────────────────────────────────────

def _load(source):
    if isinstance(source, pd.DataFrame):
        return source
    from ..io.loader import load_data
    return load_data(source)


def _r2(y_actual, y_predicted):
    ss_res = np.sum((y_actual - y_predicted) ** 2)
    ss_tot = np.sum((y_actual - np.mean(y_actual)) ** 2)
    return 1 - ss_res / ss_tot if ss_tot != 0 else 0.0


def _finish(fig, save):
    if save:
        fig.savefig(save, bbox_inches="tight")
        print(f"Saved → {save}")
    else:
        from ..plot.mpl_backend import _show_interactive
        _show_interactive(fig)
