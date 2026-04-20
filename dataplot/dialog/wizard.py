"""
Interactive wizard: guides the user through building a PlotConfig step-by-step.
Works in plain terminal and Jupyter (uses input() throughout).
At the end the config is optionally saved to YAML/JSON.
"""

from __future__ import annotations
import sys
from typing import Optional
import pandas as pd

from ..config import PlotConfig, SeriesConfig
from ..transform.transforms import available as available_transforms, DESCRIPTIONS


# ── helpers ──────────────────────────────────────────────────────────────────

def _ask(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    try:
        answer = input(f"{prompt}{suffix}: ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return default
    return answer if answer else default


def _choose(prompt: str, options: list[str], default: str = "") -> str:
    print(f"\n{prompt}")
    for i, opt in enumerate(options, 1):
        marker = " ← default" if opt == default else ""
        print(f"  {i}) {opt}{marker}")
    while True:
        raw = _ask("Your choice (number or name)", default)
        if raw.isdigit():
            idx = int(raw) - 1
            if 0 <= idx < len(options):
                return options[idx]
        elif raw in options:
            return raw
        elif raw == default and default:
            return default
        print(f"  Please enter a number 1-{len(options)} or the name.")


def _choose_columns(prompt: str, columns: list[str], multi: bool = False) -> list[str]:
    print(f"\n{prompt}")
    for i, col in enumerate(columns, 1):
        print(f"  {i}) {col}")
    while True:
        raw = _ask("Enter number(s), comma-separated" if multi else "Enter number or name")
        parts = [p.strip() for p in raw.split(",")]
        chosen = []
        valid = True
        for p in parts:
            if p.isdigit() and 1 <= int(p) <= len(columns):
                chosen.append(columns[int(p) - 1])
            elif p in columns:
                chosen.append(p)
            else:
                print(f"  Unknown column '{p}'. Try again.")
                valid = False
                break
        if valid and chosen:
            return chosen if multi else chosen[:1]


def _yn(prompt: str, default: bool = True) -> bool:
    default_str = "Y/n" if default else "y/N"
    raw = _ask(f"{prompt} ({default_str})")
    if not raw:
        return default
    return raw.lower().startswith("y")


# ── wizard ───────────────────────────────────────────────────────────────────

def run_wizard(df: pd.DataFrame) -> PlotConfig:
    """Run the interactive wizard and return a fully-populated PlotConfig."""

    _banner("dataplot – interactive setup wizard")
    print(f"  Dataset: {len(df):,} rows × {len(df.columns)} columns")
    print(f"  Columns: {list(df.columns)}\n")

    cfg = PlotConfig()
    cols = list(df.columns)

    # ── 1. X axis ────────────────────────────────────────────────────────────
    _section("1 · X axis")
    x_col = _choose_columns("Which column should be the X axis?", cols)[0]
    cfg.x_column = x_col
    x_lbl = _ask(f"X axis label", x_col)
    cfg.x_label = x_lbl if x_lbl != x_col else None

    # ── 2. Y series ──────────────────────────────────────────────────────────
    _section("2 · Y series")
    remaining = [c for c in cols if c != x_col]
    y_cols = _choose_columns(
        "Which columns should be plotted on Y? (comma-separated for multiple)",
        remaining,
        multi=True,
    )

    cfg.series = []
    for col in y_cols:
        print(f"\n  → Series: '{col}'")
        lbl = _ask(f"    Label for legend", col)
        axis = "y"
        if len(y_cols) > 1 and _yn("    Plot on secondary Y axis (y2)?", False):
            axis = "y2"

        # transform
        transform = None
        transform_params: dict = {}
        if _yn("    Apply a transformation?", False):
            t_list = available_transforms()
            print("\n  Available transforms:")
            for t in t_list:
                print(f"    • {t:20s}  {DESCRIPTIONS.get(t, '')}")
            transform = _choose("    Choose transform:", t_list)
            if transform == "moving_average":
                w = _ask("      Window size", "5")
                transform_params = {"window": int(w) if w.isdigit() else 5}
            elif transform == "log":
                b = _ask("      Base (e / 10 / 2 …)", "e")
                import numpy as np
                transform_params = {"base": np.e if b in ("e", "") else float(b)}

        cfg.series.append(SeriesConfig(
            column=col,
            label=lbl if lbl != col else None,
            axis=axis,
            transform=transform,
            transform_params=transform_params,
        ))

    # ── 3. Axis labels ────────────────────────────────────────────────────────
    _section("3 · Axis labels")
    cfg.y_label = _ask("Y axis label", "Value") or None
    if any(s.axis == "y2" for s in cfg.series):
        cfg.y2_label = _ask("Secondary Y axis label", "Value 2") or None

    # ── 4. Plot type ──────────────────────────────────────────────────────────
    _section("4 · Plot type")
    cfg.plot_type = _choose(
        "Select plot type:",
        ["line", "scatter", "bar", "area", "step"],
        default="line",
    )

    # ── 5. Style ─────────────────────────────────────────────────────────────
    _section("5 · Style")
    _print_styles()
    cfg.style = _choose(
        "Select a style:",
        ["clean", "dark", "science", "pastel", "high_contrast", "minimal"],
        default="clean",
    )

    # ── 6. Options ────────────────────────────────────────────────────────────
    _section("6 · Options")
    cfg.title = _ask("Plot title (optional)") or None
    cfg.grid = _yn("Show grid?", True)
    cfg.legend = _yn("Show legend?", True)

    # ── 7. Backend ────────────────────────────────────────────────────────────
    _section("7 · Backend")
    cfg.backend = _choose("Backend:", ["matplotlib", "plotly"], default="matplotlib")

    # ── 8. Save config ────────────────────────────────────────────────────────
    _section("8 · Save config")
    if _yn("Save this config to a file for later reuse?", True):
        fmt = _choose("Format:", ["yaml", "json"], default="yaml")
        path = _ask("File path", f"plot_config.{fmt}")
        cfg.save(path)

    _banner("Config complete – starting plot …")
    return cfg


# ── cosmetics ────────────────────────────────────────────────────────────────

def _banner(text: str) -> None:
    w = 60
    print("\n" + "=" * w)
    print(f"  {text}")
    print("=" * w)


def _section(text: str) -> None:
    print(f"\n── {text} " + "─" * (56 - len(text)))


def _print_styles() -> None:
    styles = {
        "clean":         "white background, thin grid lines (default)",
        "dark":          "dark background, bright lines",
        "science":       "minimal, publication-ready, serif fonts",
        "pastel":        "soft muted palette, rounded aesthetics",
        "high_contrast": "bold colors, thick lines – great for presentations",
        "minimal":       "no grid, no box, very sparse",
    }
    for name, desc in styles.items():
        print(f"  • {name:16s}  {desc}")
