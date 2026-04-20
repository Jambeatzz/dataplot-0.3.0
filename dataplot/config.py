"""
PlotConfig – the single source of truth for a plot job.
Serialises to/from YAML and JSON so configs can be saved, versioned, and reused.
"""

from __future__ import annotations
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class SeriesConfig:
    """Configuration for one data series."""
    column: str                          # column name in the DataFrame
    label: Optional[str] = None         # legend label (None → use column name)
    axis: str = "y"                      # "y" or "y2" (secondary axis)
    transform: Optional[str] = None     # e.g. "normalize", "min_max", "log", …
    transform_params: Dict[str, Any] = field(default_factory=dict)
    color: Optional[str] = None
    marker: Optional[str] = None
    linewidth: float = 1.5
    alpha: float = 1.0


@dataclass
class PlotConfig:
    # ── axes ────────────────────────────────────────────────────────────────
    x_column: str = ""
    x_label: Optional[str] = None       # None → use column name
    y_label: Optional[str] = None
    y2_label: Optional[str] = None
    series: List[SeriesConfig] = field(default_factory=list)

    # ── metadata ────────────────────────────────────────────────────────────
    title: Optional[str] = None
    figure_size: tuple = (10, 5)
    dpi: int = 150

    # ── style ───────────────────────────────────────────────────────────────
    style: str = "clean"                # see plot/styles.py for options
    grid: bool = True
    legend: bool = True
    legend_position: str = "best"

    # ── backend ─────────────────────────────────────────────────────────────
    backend: Optional[str] = None       # "matplotlib" | "plotly"

    # ── convenience ─────────────────────────────────────────────────────────
    plot_type: str = "line"             # line | scatter | bar | area | step

    # ────────────────────────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        d = asdict(self)
        d["series"] = [asdict(s) for s in self.series]
        if isinstance(d.get("figure_size"), tuple):
            d["figure_size"] = list(d["figure_size"])
        return d

    def to_yaml(self) -> str:
        try:
            import yaml
            return yaml.dump(self.to_dict(), default_flow_style=False, sort_keys=False)
        except ImportError:
            raise ImportError("Install PyYAML: pip install pyyaml")

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)

    def save(self, path: Union[str, Path]) -> None:  # noqa: F821
        path = Path(path)
        if path.suffix in (".yaml", ".yml"):
            path.write_text(self.to_yaml())
        else:
            path.write_text(self.to_json())
        print(f"Config saved → {path}")

    # ── constructors ────────────────────────────────────────────────────────

    @classmethod
    def from_dict(cls, d: dict) -> "PlotConfig":
        series_raw = d.pop("series", [])
        cfg = cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})
        cfg.series = [SeriesConfig(**s) for s in series_raw]
        return cfg

    @classmethod
    def from_file(cls, path: Union[str, Path]) -> "PlotConfig":  # noqa: F821
        path = Path(path)
        text = path.read_text()
        if path.suffix in (".yaml", ".yml"):
            try:
                import yaml
                d = yaml.safe_load(text)
            except ImportError:
                raise ImportError("Install PyYAML: pip install pyyaml")
        else:
            d = json.loads(text)
        return cls.from_dict(d)
