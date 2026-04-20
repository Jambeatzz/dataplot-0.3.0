"""Tests for dataplot.transform.transforms"""

import numpy as np
import pandas as pd
import pytest

from dataplot.transform.transforms import apply, available, register


s = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0], name="val")


def test_normalize():
    out = apply(s, "normalize")
    assert float(out.min()) == pytest.approx(0.0)
    assert float(out.max()) == pytest.approx(1.0)


def test_standardize():
    out = apply(s, "standardize")
    assert float(out.mean()) == pytest.approx(0.0, abs=1e-10)
    assert float(out.std()) == pytest.approx(1.0, abs=1e-6)


def test_log():
    out = apply(s, "log")
    assert float(out.iloc[0]) == pytest.approx(np.log(1.0))
    assert float(out.iloc[-1]) == pytest.approx(np.log(5.0))


def test_log10():
    out = apply(s, "log10")
    assert float(out.iloc[-1]) == pytest.approx(np.log10(5.0))


def test_relative():
    out = apply(s, "relative")
    assert float(out.max()) == pytest.approx(1.0)
    assert float(out.min()) == pytest.approx(0.2)


def test_percent_change():
    out = apply(s, "percent_change")
    assert float(out.iloc[0]) == pytest.approx(0.0)
    assert float(out.iloc[-1]) == pytest.approx(400.0)


def test_cumulative():
    out = apply(s, "cumulative")
    assert float(out.iloc[-1]) == pytest.approx(15.0)


def test_moving_average():
    out = apply(s, "moving_average", {"window": 3})
    assert float(out.iloc[2]) == pytest.approx(3.0)


def test_seconds_to_min():
    out = apply(pd.Series([60.0, 120.0]), "seconds_to_min")
    assert float(out.iloc[0]) == pytest.approx(1.0)


def test_min_to_seconds():
    out = apply(pd.Series([1.0, 2.0]), "min_to_seconds")
    assert float(out.iloc[0]) == pytest.approx(60.0)


def test_invert():
    out = apply(s, "invert")
    assert float(out.iloc[0]) == pytest.approx(-1.0)


def test_abs():
    out = apply(pd.Series([-1.0, 2.0, -3.0]), "abs")
    assert list(out) == [1.0, 2.0, 3.0]


def test_diff():
    out = apply(s, "diff")
    assert float(out.iloc[1]) == pytest.approx(1.0)


def test_unknown_transform():
    with pytest.raises(ValueError, match="Unknown transform"):
        apply(s, "does_not_exist")


def test_available_returns_list():
    avail = available()
    assert isinstance(avail, list)
    assert "normalize" in avail
    assert "log" in avail


def test_custom_register():
    @register("double")
    def double(s: pd.Series) -> pd.Series:
        return s * 2

    out = apply(s, "double")
    assert float(out.iloc[0]) == pytest.approx(2.0)
    assert "double" in available()
