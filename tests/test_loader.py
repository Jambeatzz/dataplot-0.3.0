"""Tests for dataplot.io.loader"""

import io
import textwrap
import pandas as pd
import pytest
from pathlib import Path
from unittest.mock import patch

from dataplot.io.loader import load_data, _load_csv


# ── CSV loading ───────────────────────────────────────────────────────────────

def test_load_csv_comma(tmp_path):
    f = tmp_path / "data.csv"
    f.write_text("time,speed,temp\n0,10,20\n1,12,21\n2,15,19\n")
    df = load_data(f)
    assert list(df.columns) == ["time", "speed", "temp"]
    assert len(df) == 3


def test_load_csv_semicolon(tmp_path):
    f = tmp_path / "data.csv"
    f.write_text("time;speed;temp\n0;10;20\n1;12;21\n")
    df = load_data(f)
    assert "time" in df.columns
    assert len(df) == 2


def test_load_unsupported_format(tmp_path):
    f = tmp_path / "data.parquet"
    f.write_bytes(b"fake")
    with pytest.raises(ValueError, match="Unsupported file type"):
        load_data(f)


# ── Excel loading ─────────────────────────────────────────────────────────────

def test_load_excel(tmp_path):
    f = tmp_path / "data.xlsx"
    df_orig = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    df_orig.to_excel(f, index=False)
    df = load_data(f)
    assert list(df.columns) == ["a", "b"]
    assert len(df) == 3


# ── dataframe passthrough ─────────────────────────────────────────────────────

def test_core_accepts_dataframe():
    """plot() should accept a DataFrame directly (no file needed)."""
    from dataplot.core import _resolve_source
    df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    result = _resolve_source(df)
    assert result is df
