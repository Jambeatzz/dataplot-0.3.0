"""
Matplotlib plotting backend – supports all plot types.
"""

from __future__ import annotations
from typing import Optional
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from ..config import PlotConfig, SeriesConfig
from ..transform.transforms import apply as apply_transform
from .styles import apply_mpl_style


def render_matplotlib(df: pd.DataFrame, cfg: PlotConfig, save: Optional[str] = None) -> None:
    colors = apply_mpl_style(cfg.style)

    if cfg.plot_type == "heatmap":
        return _heatmap(df, cfg, colors, save)
    if cfg.plot_type in ("boxplot", "violin"):
        return _box_violin(df, cfg, colors, save)
    if cfg.plot_type == "histogram":
        return _histogram(df, cfg, colors, save)
    if cfg.plot_type == "polar":
        return _polar(df, cfg, colors, save)
    if cfg.plot_type == "fft":
        return _fft(df, cfg, colors, save)
    if cfg.plot_type == "subplot":
        return _subplot(df, cfg, colors, save)

    has_y2 = any(s.axis == "y2" for s in cfg.series)
    fig, ax1 = plt.subplots(figsize=cfg.figure_size, dpi=cfg.dpi)
    ax2 = ax1.twinx() if has_y2 else None
    from ..io.loader import INDEX_COL
    if cfg.x_column and cfg.x_column in df.columns:
        x = df[cfg.x_column]
    elif cfg.x_column == INDEX_COL:
        x = pd.Series(range(len(df)), index=df.index)
    else:
        x = df.index

    for i, sc in enumerate(cfg.series):
        color = sc.color or colors[i % len(colors)]
        series = _prepare(df, sc)
        label = sc.label or sc.column
        ax = ax2 if (sc.axis == "y2" and ax2) else ax1
        kw = dict(label=label, color=color, alpha=sc.alpha, linewidth=sc.linewidth)
        if sc.marker:
            kw["marker"] = sc.marker

        if cfg.plot_type == "line":
            ax.plot(x, series, **kw)
        elif cfg.plot_type == "scatter":
            ax.scatter(x, series, label=label, color=color, alpha=sc.alpha)
        elif cfg.plot_type == "bar":
            ax.bar(x, series, label=label, color=color, alpha=sc.alpha)
        elif cfg.plot_type == "area":
            ax.fill_between(x, series, label=label, color=color, alpha=0.35 * sc.alpha)
            ax.plot(x, series, color=color, linewidth=sc.linewidth, alpha=sc.alpha)
        elif cfg.plot_type == "step":
            ax.step(x, series, where="mid", **kw)

    _decorate(ax1, ax2, cfg)
    fig.tight_layout()
    _finish(fig, save)


def _heatmap(df, cfg, colors, save):
    cols = [s.column for s in cfg.series] or list(df.select_dtypes("number").columns)
    corr = df[cols].corr()
    fig, ax = plt.subplots(figsize=cfg.figure_size, dpi=cfg.dpi)
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    plt.colorbar(im, ax=ax, label="Correlation")
    ax.set_xticks(range(len(cols)))
    ax.set_yticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=45, ha="right")
    ax.set_yticklabels(cols)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, f"{corr.iloc[i,j]:.2f}", ha="center", va="center",
                    fontsize=8, color="white" if abs(corr.iloc[i,j]) > 0.6 else "black")
    if cfg.title:
        ax.set_title(cfg.title)
    fig.tight_layout()
    _finish(fig, save)


def _box_violin(df, cfg, colors, save):
    cols = [s.column for s in cfg.series] if cfg.series else list(df.select_dtypes("number").columns)
    data = [df[c].dropna().values for c in cols]
    fig, ax = plt.subplots(figsize=cfg.figure_size, dpi=cfg.dpi)
    if cfg.plot_type == "violin":
        parts = ax.violinplot(data, showmedians=True)
        for i, pc in enumerate(parts["bodies"]):
            pc.set_facecolor(colors[i % len(colors)])
            pc.set_alpha(0.7)
    else:
        bp = ax.boxplot(data, patch_artist=True)
        for i, patch in enumerate(bp["boxes"]):
            patch.set_facecolor(colors[i % len(colors)])
            patch.set_alpha(0.7)
    ax.set_xticks(range(1, len(cols) + 1))
    ax.set_xticklabels(cols, rotation=20, ha="right")
    ax.set_ylabel(cfg.y_label or "Value")
    if cfg.title:
        ax.set_title(cfg.title)
    ax.grid(cfg.grid, axis="y", alpha=0.4)
    fig.tight_layout()
    _finish(fig, save)


def _histogram(df, cfg, colors, save):
    cols = [s.column for s in cfg.series] if cfg.series else list(df.select_dtypes("number").columns)
    fig, ax = plt.subplots(figsize=cfg.figure_size, dpi=cfg.dpi)
    for i, col in enumerate(cols):
        vals = df[col].dropna()
        ax.hist(vals, bins="auto", color=colors[i % len(colors)],
                alpha=0.6, label=col, density=True)
        mu, sigma = vals.mean(), vals.std()
        if sigma > 0:
            xs = np.linspace(vals.min(), vals.max(), 200)
            from scipy.stats import norm
            ax.plot(xs, norm.pdf(xs, mu, sigma), color=colors[i % len(colors)], linewidth=2)
    ax.set_xlabel(cfg.x_label or "Value")
    ax.set_ylabel("Density")
    if cfg.legend:
        ax.legend()
    if cfg.title:
        ax.set_title(cfg.title)
    fig.tight_layout()
    _finish(fig, save)


def _polar(df, cfg, colors, save):
    fig, ax = plt.subplots(figsize=cfg.figure_size, dpi=cfg.dpi,
                           subplot_kw={"projection": "polar"})
    x = df[cfg.x_column].astype(float).values if cfg.x_column else df.index.values
    theta = np.deg2rad(x)
    for i, sc in enumerate(cfg.series):
        r = _prepare(df, sc).values
        color = sc.color or colors[i % len(colors)]
        ax.plot(theta, r, label=sc.label or sc.column, color=color, linewidth=sc.linewidth)
    if cfg.legend:
        ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))
    if cfg.title:
        ax.set_title(cfg.title, pad=15)
    _finish(fig, save)


def _fft(df, cfg, colors, save):
    n = max(1, len(cfg.series))
    fig, axes = plt.subplots(n, 1,
                             figsize=(cfg.figure_size[0], cfg.figure_size[1] * n),
                             dpi=cfg.dpi, squeeze=False)
    for i, sc in enumerate(cfg.series):
        y = df[sc.column].astype(float).dropna().values
        N = len(y)
        if cfg.x_column and cfg.x_column in df.columns:
            dt = float(df[cfg.x_column].diff().median())
            sr = 1.0 / dt if dt and dt > 0 else 1.0
        else:
            sr = 1.0
        freq = np.fft.rfftfreq(N, d=1.0 / sr)
        amp = np.abs(np.fft.rfft(y)) / N
        color = sc.color or colors[i % len(colors)]
        axes[i][0].plot(freq, amp, color=color, linewidth=1)
        axes[i][0].set_ylabel("Amplitude")
        axes[i][0].set_title(f"FFT: {sc.label or sc.column}")
        axes[i][0].grid(cfg.grid, alpha=0.3)
        axes[i][0].spines["top"].set_visible(False)
        axes[i][0].spines["right"].set_visible(False)
    axes[-1][0].set_xlabel("Frequency (Hz)")
    fig.tight_layout()
    _finish(fig, save)


def _subplot(df, cfg, colors, save):
    n = len(cfg.series)
    if n == 0:
        return
    cols_n = min(2, n)
    rows_n = (n + cols_n - 1) // cols_n
    fig, axes = plt.subplots(rows_n, cols_n,
                             figsize=(cfg.figure_size[0], cfg.figure_size[1] * rows_n),
                             dpi=cfg.dpi, squeeze=False)
    from ..io.loader import INDEX_COL
    if cfg.x_column and cfg.x_column in df.columns:
        x = df[cfg.x_column]
    elif cfg.x_column == INDEX_COL:
        x = pd.Series(range(len(df)), index=df.index)
    else:
        x = df.index
    for i, sc in enumerate(cfg.series):
        ax = axes[i // cols_n][i % cols_n]
        series = _prepare(df, sc)
        color = sc.color or colors[i % len(colors)]
        ax.plot(x, series, color=color, linewidth=sc.linewidth, alpha=sc.alpha)
        ax.set_title(sc.label or sc.column, fontsize=10)
        ax.set_xlabel(cfg.x_label or cfg.x_column or "")
        ax.grid(cfg.grid, alpha=0.3)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    for j in range(n, rows_n * cols_n):
        axes[j // cols_n][j % cols_n].set_visible(False)
    if cfg.title:
        fig.suptitle(cfg.title, fontsize=12, y=1.01)
    fig.tight_layout()
    _finish(fig, save)


def _prepare(df, sc: SeriesConfig) -> pd.Series:
    from ..io.loader import INDEX_COL
    if sc.column == INDEX_COL and INDEX_COL not in df.columns:
        s = pd.Series(range(len(df)), index=df.index, name=INDEX_COL)
    else:
        s = df[sc.column].copy()
    if sc.transform:
        s = apply_transform(s, sc.transform, sc.transform_params)
    return s


def _decorate(ax1, ax2, cfg):
    from ..io.loader import INDEX_COL
    x_lbl = cfg.x_label or ("Index" if cfg.x_column == INDEX_COL else cfg.x_column or "")
    ax1.set_xlabel(x_lbl)
    ax1.set_ylabel(cfg.y_label or "")
    if ax2 and cfg.y2_label:
        ax2.set_ylabel(cfg.y2_label)
    if cfg.title:
        ax1.set_title(cfg.title)
    if cfg.legend:
        h1, l1 = ax1.get_legend_handles_labels()
        h2, l2 = (ax2.get_legend_handles_labels() if ax2 else ([], []))
        ax1.legend(h1 + h2, l1 + l2, loc=cfg.legend_position, framealpha=0.7)
    ax1.grid(cfg.grid, alpha=0.4)


def _finish(fig, save):
    if save:
        fig.savefig(save, bbox_inches="tight")
        print(f"Saved → {save}")
    else:
        _show_interactive(fig)


def _show_interactive(fig):
    """Try to show the figure interactively; fall back to saving a temp file."""
    import matplotlib
    backend = matplotlib.get_backend().lower()
    # already interactive (TkAgg, Qt5Agg, WXAgg, macosx, …)
    if any(b in backend for b in ("tk", "qt", "wx", "gtk", "macosx", "ipympl", "nbagg")):
        plt.show()
        return
    # try switching to a GUI backend
    for candidate in ("TkAgg", "Qt5Agg", "Qt4Agg", "WXAgg"):
        try:
            matplotlib.use(candidate)
            plt.show()
            return
        except Exception:
            continue
    # last resort: save to temp file and open with OS viewer
    import tempfile, os, subprocess, sys
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        path = tmp.name
    fig.savefig(path, bbox_inches="tight", dpi=150)
    print(f"Plot saved to: {path}")
    try:
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception:
        print("Open the file above to view your plot.")
