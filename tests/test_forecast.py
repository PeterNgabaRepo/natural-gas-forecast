import numpy as np
import pandas as pd
import pytest

from forecast import SeasonalTrend, load, walk_forward

DATES = pd.date_range("2020-01-31", periods=48, freq="ME")


def test_each_quarter_gets_its_own_factor():
    prices = pd.Series(10 * DATES.quarter.map({1: 1.2, 2: 0.9, 3: 0.8, 4: 1.1}).to_numpy(), index=DATES)
    f = SeasonalTrend().fit(prices).factors
    assert f.nunique() == 4 and f.idxmax() == 1 and f.idxmin() == 3


def test_recovers_a_plain_trend():
    prices = pd.Series(10 + np.asarray((DATES - DATES[0]).days) / 365.25, index=DATES)
    assert SeasonalTrend().fit(prices).predict(DATES) .to_numpy() == pytest.approx(prices.to_numpy())


def test_forecasts_ignore_future_prices():
    prices = load("data/sample.csv")
    changed = prices.copy()
    changed.iloc[30:] *= 5
    a, b = walk_forward(prices), walk_forward(changed)
    pd.testing.assert_series_equal(a["seasonal_trend"].iloc[:7], b["seasonal_trend"].iloc[:7])
