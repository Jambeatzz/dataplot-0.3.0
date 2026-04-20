"""
Style definitions.
Each style is a dict with keys for matplotlib and plotly.
"""

from __future__ import annotations
import matplotlib.pyplot as plt


STYLES: dict[str, dict] = {
    "clean": {
        "mpl_style": "seaborn-v0_8-whitegrid",
        "mpl_overrides": {
            "axes.spines.top": False,
            "axes.spines.right": False,
            "font.family": "sans-serif",
        },
        "plotly_template": "plotly_white",
        "color_sequence": [
            "#2563EB", "#DC2626", "#16A34A", "#D97706",
            "#7C3AED", "#0891B2", "#DB2777", "#65A30D",
        ],
    },
    "dark": {
        "mpl_style": "dark_background",
        "mpl_overrides": {
            "axes.spines.top": False,
            "axes.spines.right": False,
        },
        "plotly_template": "plotly_dark",
        "color_sequence": [
            "#60A5FA", "#F87171", "#4ADE80", "#FBBF24",
            "#A78BFA", "#22D3EE", "#F472B6", "#A3E635",
        ],
    },
    "science": {
        "mpl_style": "seaborn-v0_8-paper",
        "mpl_overrides": {
            "font.family": "serif",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "grid.linestyle": "--",
            "grid.alpha": 0.4,
        },
        "plotly_template": "simple_white",
        "color_sequence": [
            "#1B1B1B", "#C0392B", "#2980B9", "#27AE60",
            "#8E44AD", "#F39C12", "#16A085", "#E74C3C",
        ],
    },
    "pastel": {
        "mpl_style": "seaborn-v0_8-pastel",
        "mpl_overrides": {
            "axes.spines.top": False,
            "axes.spines.right": False,
        },
        "plotly_template": "ggplot2",
        "color_sequence": [
            "#AEC6CF", "#FFD1DC", "#B5EAD7", "#FFDAC1",
            "#C7CEEA", "#E2F0CB", "#FF9AA2", "#F8E8A2",
        ],
    },
    "high_contrast": {
        "mpl_style": "seaborn-v0_8-colorblind",
        "mpl_overrides": {
            "lines.linewidth": 2.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
        },
        "plotly_template": "plotly",
        "color_sequence": [
            "#0072B2", "#D55E00", "#009E73", "#F0E442",
            "#CC79A7", "#56B4E9", "#E69F00", "#000000",
        ],
    },
    "minimal": {
        "mpl_style": "seaborn-v0_8-ticks",
        "mpl_overrides": {
            "axes.grid": False,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
        },
        "plotly_template": "none",
        "color_sequence": [
            "#374151", "#6B7280", "#111827", "#9CA3AF",
            "#4B5563", "#D1D5DB", "#1F2937", "#E5E7EB",
        ],
    },
}

DEFAULT_STYLE = "clean"


def apply_mpl_style(style_name: str) -> list[str]:
    """Apply matplotlib style, return the color sequence."""
    s = STYLES.get(style_name, STYLES[DEFAULT_STYLE])
    try:
        plt.style.use(s["mpl_style"])
    except OSError:
        plt.style.use("default")
    plt.rcParams.update(s.get("mpl_overrides", {}))
    return s["color_sequence"]


def get_plotly_style(style_name: str) -> dict:
    s = STYLES.get(style_name, STYLES[DEFAULT_STYLE])
    return {
        "template": s["plotly_template"],
        "color_sequence": s["color_sequence"],
    }
