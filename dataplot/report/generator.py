"""
dataplot.report – generate PDF reports combining plots, statistics, and anomaly results.
Uses matplotlib's PDF backend (no extra deps needed).
"""

from __future__ import annotations
import io
import datetime
from pathlib import Path
from typing import Optional, Union

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.backends.backend_pdf import PdfPages


# ── public API ────────────────────────────────────────────────────────────────

def generate_report(
    source: Union[str, Path, pd.DataFrame],
    config=None,
    save: str = "report.pdf",
    title: str = "dataplot Report",
) -> None:
    """
    Generate a PDF report with statistics + plots.
    """
    from ..io.loader import load_data
    df = source if isinstance(source, pd.DataFrame) else load_data(source)

    with PdfPages(save) as pdf:
        _cover_page(pdf, title, str(source) if not isinstance(source, pd.DataFrame) else "DataFrame")
        _stats_page(pdf, df)
        if config is not None:
            _plot_page(pdf, df, config, title)
        _set_pdf_metadata(pdf, title)

    print(f"Report saved → {save}")


def generate_anomaly_report(anomaly_result, save: str = "anomaly_report.pdf") -> None:
    """
    Generate a PDF report for an AnomalyResult.
    """
    with PdfPages(save) as pdf:
        _cover_page(pdf, "Anomaly Detection Report",
                    f"Method: {anomaly_result.method}  |  "
                    f"Columns: {', '.join(anomaly_result.columns)}")
        _anomaly_stats_page(pdf, anomaly_result)
        _anomaly_plots_page(pdf, anomaly_result)
        _set_pdf_metadata(pdf, "Anomaly Detection Report")

    print(f"Anomaly report saved → {save}")


# ── page builders ─────────────────────────────────────────────────────────────

def _cover_page(pdf, title, subtitle):
    fig = plt.figure(figsize=(11, 8.5))
    fig.patch.set_facecolor("#F9FAFB")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")

    ax.text(0.5, 0.65, title, transform=ax.transAxes,
            fontsize=28, fontweight="bold", ha="center", va="center", color="#111827")
    ax.text(0.5, 0.52, subtitle, transform=ax.transAxes,
            fontsize=12, ha="center", va="center", color="#6B7280")
    ax.text(0.5, 0.40,
            f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d  %H:%M')}",
            transform=ax.transAxes, fontsize=10, ha="center", color="#9CA3AF")

    ax.plot([0.1, 0.9], [0.72, 0.72], transform=ax.transAxes,
            color="#2563EB", linewidth=3)

    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def _stats_page(pdf, df):
    num_cols = list(df.select_dtypes(include="number").columns)
    if not num_cols:
        return

    stats = df[num_cols].agg(["count", "min", "max", "mean", "std", "median"]).T
    stats.columns = ["Count", "Min", "Max", "Mean", "Std", "Median"]

    n_rows = len(stats)
    fig_h = max(4, 1 + n_rows * 0.45)
    fig, ax = plt.subplots(figsize=(11, fig_h))
    ax.axis("off")
    ax.set_title("Descriptive Statistics", fontsize=14, fontweight="bold",
                 pad=12, loc="left")

    col_labels = ["Column"] + list(stats.columns)
    cell_data = [[str(idx)] + [f"{v:.4g}" for v in row]
                 for idx, row in stats.iterrows()]

    tbl = ax.table(
        cellText=cell_data,
        colLabels=col_labels,
        loc="center",
        cellLoc="right",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9)
    tbl.auto_set_column_width(list(range(len(col_labels))))

    for (r, c), cell in tbl.get_celld().items():
        if r == 0:
            cell.set_facecolor("#2563EB")
            cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor("#F3F4F6")
        cell.set_edgecolor("#E5E7EB")

    fig.tight_layout()
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def _plot_page(pdf, df, config, title):
    from ..plot.mpl_backend import render_matplotlib
    import tempfile, os

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        render_matplotlib(df, config, save=tmp_path)
        img = plt.imread(tmp_path)
        fig, ax = plt.subplots(figsize=(11, 6))
        ax.imshow(img)
        ax.axis("off")
        ax.set_title(config.title or title, fontsize=12, fontweight="bold")
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)
    finally:
        os.unlink(tmp_path)


def _anomaly_stats_page(pdf, result):
    df = result.df
    cols = result.columns
    total = len(df)

    rows = []
    for col in cols:
        if col not in result.mask.columns:
            continue
        flagged = result.mask[col].sum()
        vals = df.loc[result.mask[col], col]
        rows.append([
            col,
            str(flagged),
            f"{flagged/total*100:.2f}%",
            f"{vals.min():.4g}" if len(vals) else "—",
            f"{vals.max():.4g}" if len(vals) else "—",
            f"{df[col].mean():.4g}",
            f"{df[col].std():.4g}",
        ])

    if not rows:
        return

    headers = ["Column", "Anomalies", "% Data", "Min anom.", "Max anom.", "Mean", "Std"]
    fig, ax = plt.subplots(figsize=(11, max(3, 1.5 + len(rows) * 0.5)))
    ax.axis("off")
    ax.set_title(
        f"Anomaly Statistics  –  method: {result.method}  |  total rows: {total:,}",
        fontsize=13, fontweight="bold", pad=12, loc="left"
    )

    tbl = ax.table(cellText=rows, colLabels=headers, loc="center", cellLoc="center")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9)
    tbl.auto_set_column_width(list(range(len(headers))))

    for (r, c), cell in tbl.get_celld().items():
        if r == 0:
            cell.set_facecolor("#7C3AED")
            cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor("#F5F3FF")
        cell.set_edgecolor("#E5E7EB")

    fig.tight_layout()
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def _anomaly_plots_page(pdf, result):
    cols = result.columns
    n = len(cols)
    fig, axes = plt.subplots(n, 1, figsize=(11, 3.5 * n), squeeze=False)
    fig.suptitle("Anomaly Visualisation", fontsize=13, fontweight="bold")

    x_col = next((c for c in result.df.columns if c not in cols), None)

    for i, col in enumerate(cols):
        ax = axes[i][0]
        x_vals = result.df[x_col] if x_col else result.df.index
        y_vals = result.df[col]
        mask_col = result.mask.get(col, pd.Series(False, index=result.df.index))

        ax.plot(x_vals, y_vals, color="#374151", linewidth=0.8, label=col)
        ax.scatter(x_vals[mask_col], y_vals[mask_col],
                   color="#DC2626", s=25, zorder=4, label="Anomaly")

        if "high" in result.params:
            ax.axhline(result.params["high"], color="#F59E0B",
                       linestyle="--", linewidth=1, label=f"High limit")
        if "low" in result.params:
            ax.axhline(result.params["low"], color="#3B82F6",
                       linestyle="--", linewidth=1, label=f"Low limit")

        ax.set_ylabel(col, fontsize=9)
        ax.legend(fontsize=7, loc="upper right")
        ax.grid(True, alpha=0.2)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    if x_col:
        axes[-1][0].set_xlabel(x_col, fontsize=9)

    fig.tight_layout()
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def _set_pdf_metadata(pdf, title):
    d = pdf.infodict()
    d["Title"] = title
    d["Author"] = "dataplot"
    d["CreationDate"] = datetime.datetime.now()
