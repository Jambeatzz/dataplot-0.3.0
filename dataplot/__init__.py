"""
dataplot – a flexible data analysis & plotting framework.
"""

from .core import plot, interactive_plot, load_data
from .config import PlotConfig, SeriesConfig
from .analysis.functions import statistics, trend, peaks, fft, correlate, compare, batch
from .anomaly import detect
from .report import generate_report
from .info.docs import show as info

__version__ = "0.2.0"
__all__ = [
    "plot", "interactive_plot", "load_data",
    "PlotConfig", "SeriesConfig",
    "statistics", "trend", "peaks", "fft", "correlate", "compare", "batch",
    "detect",
    "generate_report",
    "info",
]
