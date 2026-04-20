"""Tests for dataplot.anomaly"""
import numpy as np
import pandas as pd
import pytest
from dataplot.anomaly import detect


@pytest.fixture
def df():
    np.random.seed(42)
    t = np.linspace(0, 10, 100)
    d = pd.DataFrame({
        "time": t,
        "pressure": 5 + np.sin(2*np.pi*t) + 0.2*np.random.randn(100),
        "temp":     20 + t + 0.5*np.random.randn(100),
    })
    d.loc[20, "pressure"] = 20.0
    d.loc[70, "pressure"] = -10.0
    return d


def test_zscore(df):
    r = detect(df, ["pressure"], method="zscore", threshold=2.5)
    assert r.mask["pressure"].sum() >= 2


def test_iqr(df):
    r = detect(df, ["pressure"], method="iqr")
    assert r.mask["pressure"].sum() >= 1


def test_threshold(df):
    r = detect(df, ["pressure"], method="threshold", high=10.0, low=0.0)
    assert r.mask["pressure"].sum() >= 2


def test_rolling_std(df):
    r = detect(df, ["pressure"], method="rolling_std", threshold=2.0)
    assert isinstance(r.mask, pd.DataFrame)


def test_isolation_forest(df):
    r = detect(df, ["pressure", "temp"], method="isolation_forest", contamination=0.05)
    assert r.mask["pressure"].sum() >= 1


def test_lof(df):
    r = detect(df, ["pressure", "temp"], method="lof", contamination=0.05)
    assert r.mask["pressure"].sum() >= 1


def test_to_csv(df, tmp_path):
    r = detect(df, ["pressure"], method="zscore")
    out = str(tmp_path / "out.csv")
    r.to_csv(out)
    df2 = pd.read_csv(out)
    assert "pressure_anomaly" in df2.columns


def test_plot(df, tmp_path):
    r = detect(df, ["pressure"], method="zscore")
    r.plot(save=str(tmp_path / "anomaly.png"))
    assert (tmp_path / "anomaly.png").stat().st_size > 0


def test_unknown_method(df):
    with pytest.raises(ValueError, match="Unknown method"):
        detect(df, ["pressure"], method="magic")
