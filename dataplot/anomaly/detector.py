"""
dataplot.anomaly – high/low range detection & multi-dimensional anomaly detection.

Methods
-------
zscore          : flag values beyond N standard deviations
iqr             : interquartile range fence
threshold       : fixed high/low limits (manual or auto-derived)
rolling_std     : local volatility – flags sudden spikes
isolation_forest: ML-based outlier detection (multi-dim)
lof             : Local Outlier Factor (multi-dim)
dbscan          : cluster-based, unclustered = anomaly (multi-dim)
"""

from __future__ import annotations
import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import Optional, Union
from pathlib import Path


# ── result container ──────────────────────────────────────────────────────────

@dataclass
class AnomalyResult:
    df: pd.DataFrame                    # original data
    mask: pd.DataFrame                  # bool mask: True = anomaly
    method: str
    columns: list[str]
    params: dict = field(default_factory=dict)
    scores: Optional[pd.DataFrame] = None  # anomaly scores per row

    # ── summary ──────────────────────────────────────────────────────────────

    def summary(self) -> None:
        try:
            from rich.console import Console
            from rich.table import Table
            from rich import box
            console = Console()
        except ImportError:
            self._summary_plain()
            return

        total = len(self.df)
        console.print()
        from rich.panel import Panel
        console.print(Panel(
            f"[bold]Anomaly Detection Summary[/bold]\n"
            f"Method: [cyan]{self.method}[/cyan]   "
            f"Columns: [cyan]{', '.join(self.columns)}[/cyan]   "
            f"Total rows: [cyan]{total:,}[/cyan]",
            border_style="magenta"
        ))

        t = Table(box=box.SIMPLE_HEAD, header_style="bold cyan")
        t.add_column("Column")
        t.add_column("Anomalies", justify="right")
        t.add_column("% of data", justify="right")
        t.add_column("Min anomaly", justify="right")
        t.add_column("Max anomaly", justify="right")

        for col in self.columns:
            if col not in self.mask.columns:
                continue
            flagged = self.mask[col].sum()
            pct = flagged / total * 100
            vals = self.df.loc[self.mask[col], col]
            mn = f"{vals.min():.4g}" if len(vals) else "—"
            mx = f"{vals.max():.4g}" if len(vals) else "—"
            color = "red" if pct > 5 else "yellow" if pct > 1 else "green"
            t.add_row(col, f"[{color}]{flagged}[/{color}]",
                      f"[{color}]{pct:.2f}%[/{color}]", mn, mx)
        console.print(t)
        console.print()

    def _summary_plain(self):
        print(f"\nAnomaly Detection – method={self.method}")
        for col in self.columns:
            if col not in self.mask.columns:
                continue
            n = self.mask[col].sum()
            print(f"  {col}: {n} anomalies ({n/len(self.df)*100:.2f}%)")
        print()

    # ── plot ─────────────────────────────────────────────────────────────────

    def plot(self, save: Optional[str] = None, backend: str = "matplotlib") -> None:
        import matplotlib
        if not save:
            try:
                import matplotlib.pyplot as plt
            except Exception:
                pass
        else:
            matplotlib.use("Agg")

        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches

        n_cols = len(self.columns)
        fig, axes = plt.subplots(n_cols, 1, figsize=(12, 3.5 * n_cols), squeeze=False)
        fig.suptitle(f"Anomaly Detection  [{self.method}]", fontsize=13, y=1.01)

        x = self.df.index
        x_col = None
        # use first non-anomaly column as x if available
        for c in self.df.columns:
            if c not in self.columns:
                x_col = c
                break

        for i, col in enumerate(self.columns):
            ax = axes[i][0]
            x_vals = self.df[x_col] if x_col else self.df.index
            y_vals = self.df[col]
            mask_col = self.mask.get(col, pd.Series(False, index=self.df.index))

            ax.plot(x_vals, y_vals, color="#374151", linewidth=1.0, label=col, zorder=2)

            # highlight anomaly regions
            ax.scatter(x_vals[mask_col], y_vals[mask_col],
                       color="#DC2626", s=30, zorder=4, label="Anomaly")

            # draw threshold bands if available
            if "high" in self.params:
                ax.axhline(self.params["high"], color="#F59E0B",
                           linestyle="--", linewidth=1, label=f"High ({self.params['high']:.3g})")
            if "low" in self.params:
                ax.axhline(self.params["low"], color="#3B82F6",
                           linestyle="--", linewidth=1, label=f"Low ({self.params['low']:.3g})")

            ax.set_ylabel(col)
            ax.legend(fontsize=8, loc="upper right")
            ax.grid(True, alpha=0.3)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)

        if x_col:
            axes[-1][0].set_xlabel(x_col)

        fig.tight_layout()
        if save:
            fig.savefig(save, bbox_inches="tight")
            print(f"Saved → {save}")
        else:
            from ..plot.mpl_backend import _show_interactive
            _show_interactive(fig)

    # ── export ────────────────────────────────────────────────────────────────

    def to_csv(self, path: str) -> None:
        out = self.df.copy()
        for col in self.columns:
            if col in self.mask.columns:
                out[f"{col}_anomaly"] = self.mask[col]
        out.to_csv(path, index=False)
        print(f"Exported → {path}")

    def report(self, path: str = "anomaly_report.pdf") -> None:
        """Generate a PDF summary report."""
        from ..report.generator import generate_anomaly_report
        generate_anomaly_report(self, path)


# ── main detect function ──────────────────────────────────────────────────────

def detect(
    source: Union[str, Path, pd.DataFrame],
    columns: list[str],
    method: str = "zscore",
    *,
    threshold: float = 3.0,
    high: Optional[float] = None,
    low: Optional[float] = None,
    window: int = 20,
    contamination: float = 0.05,
    n_neighbors: int = 20,
    eps: float = 0.5,
    min_samples: int = 5,
    x_column: Optional[str] = None,
) -> AnomalyResult:
    """
    Detect anomalies in a dataset.

    Parameters
    ----------
    source      : file path or DataFrame
    columns     : list of column names to analyse
    method      : 'zscore' | 'iqr' | 'threshold' | 'rolling_std' |
                  'isolation_forest' | 'lof' | 'dbscan'
    threshold   : z-score or std multiplier (zscore / rolling_std)
    high / low  : manual bounds (threshold method)
    window      : rolling window size (rolling_std)
    contamination: expected anomaly fraction (isolation_forest / lof)
    n_neighbors : number of neighbours (lof)
    eps         : neighbourhood radius (dbscan)
    min_samples : minimum cluster size (dbscan)
    x_column    : column to use as x axis in plots (auto-detected if None)
    """
    if isinstance(source, (str, Path)):
        from ..io.loader import load_data
        df = load_data(source)
    else:
        df = source.copy()

    for col in columns:
        if col not in df.columns:
            raise ValueError(f"Column '{col}' not found. Available: {list(df.columns)}")

    params: dict = {}
    method = method.lower()

    if method == "zscore":
        mask = _zscore(df, columns, threshold)
        params = {"threshold": threshold}

    elif method == "iqr":
        mask = _iqr(df, columns)

    elif method == "threshold":
        mask, params = _threshold(df, columns, high=high, low=low)

    elif method == "rolling_std":
        mask = _rolling_std(df, columns, window=window, threshold=threshold)
        params = {"window": window, "threshold": threshold}

    elif method == "isolation_forest":
        mask = _isolation_forest(df, columns, contamination=contamination)
        params = {"contamination": contamination}

    elif method == "lof":
        mask = _lof(df, columns, n_neighbors=n_neighbors, contamination=contamination)
        params = {"n_neighbors": n_neighbors, "contamination": contamination}

    elif method == "dbscan":
        mask = _dbscan(df, columns, eps=eps, min_samples=min_samples)
        params = {"eps": eps, "min_samples": min_samples}

    else:
        raise ValueError(
            f"Unknown method '{method}'. "
            "Choose: zscore, iqr, threshold, rolling_std, isolation_forest, lof, dbscan"
        )

    return AnomalyResult(df=df, mask=mask, method=method, columns=columns, params=params)


# ── detection algorithms ──────────────────────────────────────────────────────

def _zscore(df, columns, threshold):
    mask = pd.DataFrame(False, index=df.index, columns=columns)
    for col in columns:
        s = df[col].astype(float)
        z = (s - s.mean()) / s.std()
        mask[col] = z.abs() > threshold
    return mask


def _iqr(df, columns):
    mask = pd.DataFrame(False, index=df.index, columns=columns)
    for col in columns:
        s = df[col].astype(float)
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        mask[col] = (s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)
    return mask


def _threshold(df, columns, high, low):
    mask = pd.DataFrame(False, index=df.index, columns=columns)
    params = {}
    for col in columns:
        s = df[col].astype(float)
        h = high if high is not None else s.mean() + 3 * s.std()
        l = low  if low  is not None else s.mean() - 3 * s.std()
        mask[col] = (s > h) | (s < l)
        params["high"] = h
        params["low"]  = l
    return mask, params


def _rolling_std(df, columns, window, threshold):
    mask = pd.DataFrame(False, index=df.index, columns=columns)
    for col in columns:
        s = df[col].astype(float)
        roll_mean = s.rolling(window, center=True).mean()
        roll_std  = s.rolling(window, center=True).std()
        mask[col] = (s - roll_mean).abs() > threshold * roll_std
    return mask


def _isolation_forest(df, columns, contamination):
    from sklearn.ensemble import IsolationForest
    X = df[columns].astype(float).dropna()
    clf = IsolationForest(contamination=contamination, random_state=42)
    preds = clf.fit_predict(X)          # -1 = anomaly, 1 = normal
    anomaly_idx = X.index[preds == -1]
    mask = pd.DataFrame(False, index=df.index, columns=columns)
    for col in columns:
        mask.loc[anomaly_idx, col] = True
    return mask


def _lof(df, columns, n_neighbors, contamination):
    from sklearn.neighbors import LocalOutlierFactor
    X = df[columns].astype(float).dropna()
    clf = LocalOutlierFactor(n_neighbors=n_neighbors, contamination=contamination)
    preds = clf.fit_predict(X)
    anomaly_idx = X.index[preds == -1]
    mask = pd.DataFrame(False, index=df.index, columns=columns)
    for col in columns:
        mask.loc[anomaly_idx, col] = True
    return mask


def _dbscan(df, columns, eps, min_samples):
    from sklearn.cluster import DBSCAN
    from sklearn.preprocessing import StandardScaler
    X = df[columns].astype(float).dropna()
    X_scaled = StandardScaler().fit_transform(X)
    labels = DBSCAN(eps=eps, min_samples=min_samples).fit_predict(X_scaled)
    anomaly_idx = X.index[labels == -1]
    mask = pd.DataFrame(False, index=df.index, columns=columns)
    for col in columns:
        mask.loc[anomaly_idx, col] = True
    return mask
