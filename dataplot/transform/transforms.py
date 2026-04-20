"""
Transformations applied per series before plotting.

Each transform receives a pd.Series and optional params dict,
and returns a transformed pd.Series.

Registry pattern: add new transforms by decorating with @register.
"""

from __future__ import annotations
import numpy as np
import pandas as pd
from typing import Any, Callable, Dict

_REGISTRY: Dict[str, Callable] = {}


def register(name: str):
    """Decorator to register a transform under *name*."""
    def decorator(fn: Callable) -> Callable:
        _REGISTRY[name] = fn
        return fn
    return decorator


def apply(series: pd.Series, name: str, params: dict | None = None) -> pd.Series:
    """Apply the named transform to *series*."""
    params = params or {}
    if name not in _REGISTRY:
        raise ValueError(
            f"Unknown transform '{name}'. Available: {list(_REGISTRY)}"
        )
    return _REGISTRY[name](series, **params)


def available() -> list[str]:
    return sorted(_REGISTRY.keys())


# ── built-in transforms ──────────────────────────────────────────────────────

@register("normalize")
def normalize(s: pd.Series) -> pd.Series:
    """(x - min) / (max - min)  →  [0, 1]"""
    mn, mx = s.min(), s.max()
    return (s - mn) / (mx - mn) if mx != mn else s * 0.0


@register("standardize")
def standardize(s: pd.Series) -> pd.Series:
    """z-score: (x - mean) / std"""
    return (s - s.mean()) / s.std()


@register("log")
def log_transform(s: pd.Series, base: float = np.e) -> pd.Series:
    """Natural log (or log_base if base given)."""
    result = np.log(s.clip(lower=1e-12))
    if base != np.e:
        result = result / np.log(base)
    return pd.Series(result, index=s.index, name=s.name)


@register("log10")
def log10_transform(s: pd.Series) -> pd.Series:
    return log_transform(s, base=10)


@register("relative")
def relative(s: pd.Series) -> pd.Series:
    """x / max(x)  – qualitative 0-to-1 relative to peak."""
    mx = s.abs().max()
    return s / mx if mx != 0 else s


@register("percent_change")
def percent_change(s: pd.Series) -> pd.Series:
    """Percentage change from first valid value."""
    first = s.dropna().iloc[0]
    return (s / first - 1) * 100


@register("cumulative")
def cumulative(s: pd.Series) -> pd.Series:
    """Cumulative sum."""
    return s.cumsum()


@register("moving_average")
def moving_average(s: pd.Series, window: int = 5) -> pd.Series:
    """Rolling mean with *window* size."""
    return s.rolling(window, center=True).mean()


@register("seconds_to_min")
def seconds_to_min(s: pd.Series) -> pd.Series:
    """Convert seconds → minutes."""
    return s / 60.0


@register("min_to_seconds")
def min_to_seconds(s: pd.Series) -> pd.Series:
    """Convert minutes → seconds."""
    return s * 60.0


@register("invert")
def invert(s: pd.Series) -> pd.Series:
    """Flip sign: x → -x  (useful for depth/altitude conventions)."""
    return -s


@register("abs")
def absolute(s: pd.Series) -> pd.Series:
    """Absolute value."""
    return s.abs()


@register("diff")
def diff(s: pd.Series, periods: int = 1) -> pd.Series:
    """First-order difference."""
    return s.diff(periods)


DESCRIPTIONS: Dict[str, str] = {
    "normalize":      "(x - min) / (max - min)  →  [0, 1]",
    "standardize":    "z-score  (mean=0, std=1)",
    "log":            "natural logarithm  ln(x)",
    "log10":          "base-10 logarithm",
    "relative":       "x / max(x)  →  peak-relative",
    "percent_change": "% change from first value",
    "cumulative":     "cumulative sum",
    "moving_average": "rolling mean  (default window=5)",
    "seconds_to_min": "seconds → minutes",
    "min_to_seconds": "minutes → seconds",
    "invert":         "negate: x → -x",
    "abs":            "absolute value",
    "diff":           "first-order difference",
}
