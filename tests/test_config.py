"""Tests for dataplot.config – serialisation round-trips."""

import json
import pytest
from dataplot.config import PlotConfig, SeriesConfig


def _make_cfg() -> PlotConfig:
    return PlotConfig(
        x_column="time",
        x_label="Time (s)",
        y_label="Speed",
        title="Test plot",
        style="science",
        plot_type="scatter",
        backend="plotly",
        series=[
            SeriesConfig(
                column="speed",
                label="Raw speed",
                transform="normalize",
                transform_params={},
            ),
            SeriesConfig(
                column="temp",
                label="Temperature",
                axis="y2",
                transform="moving_average",
                transform_params={"window": 5},
            ),
        ],
    )


def test_to_dict_round_trip():
    cfg = _make_cfg()
    d = cfg.to_dict()
    cfg2 = PlotConfig.from_dict(d)
    assert cfg2.x_column == "time"
    assert cfg2.plot_type == "scatter"
    assert len(cfg2.series) == 2
    assert cfg2.series[1].axis == "y2"
    assert cfg2.series[1].transform_params == {"window": 5}


def test_to_json_round_trip():
    cfg = _make_cfg()
    j = cfg.to_json()
    d = json.loads(j)
    cfg2 = PlotConfig.from_dict(d)
    assert cfg2.title == "Test plot"
    assert cfg2.series[0].transform == "normalize"


def test_to_yaml_round_trip(tmp_path):
    pytest.importorskip("yaml")
    cfg = _make_cfg()
    path = tmp_path / "cfg.yaml"
    cfg.save(str(path))
    cfg2 = PlotConfig.from_file(path)
    assert cfg2.style == "science"
    assert cfg2.backend == "plotly"
    assert cfg2.series[0].label == "Raw speed"


def test_save_json(tmp_path):
    cfg = _make_cfg()
    path = tmp_path / "cfg.json"
    cfg.save(str(path))
    cfg2 = PlotConfig.from_file(path)
    assert cfg2.y_label == "Speed"


def test_default_values():
    cfg = PlotConfig(x_column="x")
    assert cfg.plot_type == "line"
    assert cfg.style == "clean"
    assert cfg.grid is True
    assert cfg.legend is True
    assert cfg.series == []
