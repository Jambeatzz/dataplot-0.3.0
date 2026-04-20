"""Tests for dataplot.analysis"""
import numpy as np
import pandas as pd
import pytest
from dataplot.analysis.functions import statistics, trend, peaks, fft, correlate


@pytest.fixture
def df():
    np.random.seed(0)
    t = np.linspace(0, 10, 200)
    return pd.DataFrame({
        "time": t,
        "signal": np.sin(2*np.pi*t) + 0.1*np.random.randn(200),
        "trend_col": 3*t + np.random.randn(200),
    })


def test_statistics(df):
    stats = statistics(df)
    assert "min" in stats.columns
    assert "mean" in stats.columns
    assert len(stats) == 3


def test_trend_linear(df, tmp_path):
    res = trend(df, "time", "trend_col", mode="linear",
                save=str(tmp_path/"t.png"))
    assert res["r2"] > 0.95


def test_peaks(df, tmp_path):
    result = peaks(df, "time", "signal", prominence=0.1,
                   save=str(tmp_path/"p.png"))
    assert len(result) > 0
    assert "type" in result.columns


def test_fft(df, tmp_path):
    result = fft(df, "signal", sample_rate=20.0,
                 save=str(tmp_path/"fft.png"))
    assert "frequency_hz" in result.columns
    assert len(result) > 0


def test_correlate(df, tmp_path):
    result = correlate(df, save=str(tmp_path/"corr.png"))
    assert result.shape[0] == result.shape[1]
    assert "signal" in result.columns
