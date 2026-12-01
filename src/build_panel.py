"""
Step 4 — Merge everything into one monthly table (one row per month).

Weather is pivoted wide: <feature>__<region>, e.g. temp_anom_c__us_cornbelt_iowa.
No cleaning or imputation here — that's the cleaning stage's job. Missing stays NaN.

Output
  data/pre_processed/panel_monthly.csv

Run from the repo root (after steps 1–3):  python src/build_panel.py
"""
from pathlib import Path

import pandas as pd

P = Path("data/pre_processed")
WEATHER_FEATURES = ["temp_mean_c", "temp_anom_c", "precip_mm", "precip_anom_mm",
                    "hdd", "cdd", "heat_days", "dry_days"]


def main():
    prices = pd.read_csv(P / "prices_monthly.csv", parse_dates=["month"]).set_index("month")
    climate = pd.read_csv(P / "climate_monthly.csv", parse_dates=["month"]).set_index("month")
    weather = pd.read_csv(P / "weather_monthly.csv", parse_dates=["month"])

    wide = weather.pivot(index="month", columns="region", values=WEATHER_FEATURES)
    wide.columns = [f"{feat}__{region}" for feat, region in wide.columns]

    panel = prices.join(climate, how="left").join(wide, how="left")
    panel = panel.loc[: weather["month"].max()]  # stop at last month with weather data
    panel.reset_index().to_csv(P / "panel_monthly.csv", index=False)

    print(f"panel: {panel.shape[0]} months x {panel.shape[1]} columns "
          f"({panel.index.min():%Y-%m} to {panel.index.max():%Y-%m})")
    na = panel.isna().mean().sort_values(ascending=False)
    print("columns with missing values:\n", na[na > 0].round(3).to_string() if (na > 0).any() else "  none")


if __name__ == "__main__":
    main()
