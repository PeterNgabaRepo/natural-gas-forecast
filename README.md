# Natural gas price forecast

Forecasts monthly natural gas prices with a straight-line trend and one seasonal factor per quarter. By Peter Ngaba.

## Result

One-month-ahead forecasts, each using only earlier months (24 forecasts):

| Method | RMSE |
|---|---|
| **Trend with quarterly factor** | **0.335** |
| Same as last month | 0.386 |
| Same month last year | 0.622 |

About 13% less error than assuming nothing changes. Twenty-four forecasts is a small sample.

In a separate check that is not in this repo, a trend with a smooth yearly sine curve did better (0.220), so quarterly factors are not the best choice for this data.

## A bug in the first version

My first version overwrote the whole seasonal column on each pass through a loop, so one quarter's factor was applied to every month. It ran without errors. A test now checks that each quarter keeps its own factor.

## Run it

    pip install -r requirements.txt
    pytest
    python forecast.py --date 2024-12-31

The included prices are made up. The results above use 48 months of prices (October 2020 to September 2024) from JPMorgan Chase's Quantitative Research job simulation on Forage, which are not included here. It is a public practice exercise, not employment.

Cleaned up and tested with AI assistance.
