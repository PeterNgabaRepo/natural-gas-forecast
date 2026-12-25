"""Monthly natural gas price forecast: linear trend times a quarterly factor."""
import argparse

import numpy as np
import pandas as pd

QUARTER_NAMES = {1: "Jan-Mar", 2: "Apr-Jun", 3: "Jul-Sep", 4: "Oct-Dec"}


def load(path):
    frame = pd.read_csv(path)
    frame["Dates"] = pd.to_datetime(frame["Dates"], format="mixed")
    return frame.set_index("Dates")["Prices"].astype(float).sort_index()


class SeasonalTrend:
    def fit(self, prices):
        self.start = prices.index[0]
        self.slope, self.intercept = np.polyfit(self._years(prices.index), prices, 1)
        ratio = prices / self._trend(prices.index)
        # One factor per quarter. The first version overwrote the whole column
        # on every loop, so the last month's factor was applied to every row.
        self.factors = ratio.groupby(prices.index.quarter).mean()
        return self

    def _years(self, dates):
        return np.asarray((dates - self.start).days) / 365.25

    def _trend(self, dates):
        return self.intercept + self.slope * self._years(dates)

    def predict(self, dates):
        dates = pd.DatetimeIndex(dates)
        return pd.Series(self._trend(dates) * self.factors.loc[dates.quarter].to_numpy(), index=dates)


def walk_forward(prices, first=24):
    """Forecast each month using only earlier months, next to two simple guesses."""
    rows = []
    for i in range(first, len(prices)):
        past = prices.iloc[:i]
        rows.append({
            "actual": prices.iloc[i],
            "seasonal_trend": SeasonalTrend().fit(past).predict(prices.index[[i]]).iloc[0],
            "same_as_last_month": past.iloc[-1],
            "same_month_last_year": past.iloc[-12],
        })
    return pd.DataFrame(rows, index=prices.index[first:])


def rmse(table):
    errors = table.drop(columns="actual").sub(table["actual"], axis=0)
    return np.sqrt((errors ** 2).mean())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data/sample.csv")
    parser.add_argument("--date", help="forecast date, for example 2025-01-31")
    args = parser.parse_args()
    prices = load(args.data)
    table = walk_forward(prices)
    print(f"RMSE over {len(table)} one-month-ahead forecasts")
    print(rmse(table).round(3).to_string())
    if args.date:
        value = SeasonalTrend().fit(prices).predict([args.date]).iloc[0]
        print(f"Forecast for {args.date}: {value:.2f}")
