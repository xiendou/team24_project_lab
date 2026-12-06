"""
Step 1 — Weather.
Pull daily ERA5 weather for key commodity-producing / gas-demand regions from the
Open-Meteo archive API (free, no key, CC BY 4.0) and aggregate to monthly.

Outputs
  data/raw/weather/weather_daily_<region>.csv   raw daily, one file per region
  data/pre_processed/weather_monthly.csv            long format: month, region, features

Run from the repo root:  python src/fetch_weather.py
"""
import time
from pathlib import Path
from typing import Optional

import pandas as pd
import requests

from config import END, REGIONS, START

URL = "https://archive-api.open-meteo.com/v1/archive"
DAILY_VARS = ["temperature_2m_mean", "temperature_2m_max", "temperature_2m_min", "precipitation_sum"]
BASE_C = 18.3   # 65°F, standard base for heating/cooling degree days
HEAT_C = 35.0   # crop heat-stress threshold on daily max temperature
DRY_MM = 1.0    # a day with < 1 mm rain counts as dry

RAW_DIR = Path("data/raw/weather")
OUT = Path("data/pre_processed/weather_monthly.csv")


RATE_LIMIT_WAIT_S = 65   # Open-Meteo's minutely limit resets within a minute
MAX_RETRIES = 10
BETWEEN_REGIONS_S = 20   # one full 1990–today request is weighted as many API calls


def fetch_daily(lat: float, lon: float) -> pd.DataFrame:
    params = {
        "latitude": lat, "longitude": lon,
        "start_date": START, "end_date": END,
        "daily": ",".join(DAILY_VARS), "timezone": "UTC",
    }
    for attempt in range(1, MAX_RETRIES + 1):
        r = requests.get(URL, params=params, timeout=120)
        if r.status_code == 200:
            df = pd.DataFrame(r.json()["daily"])
            df["time"] = pd.to_datetime(df["time"])
            return df
        wait = RATE_LIMIT_WAIT_S if r.status_code == 429 else 30
        print(f"  HTTP {r.status_code} (attempt {attempt}/{MAX_RETRIES}), retrying in {wait}s: {r.text[:200]}")
        time.sleep(wait)
    raise RuntimeError(f"Open-Meteo failed for {lat},{lon} after {MAX_RETRIES} attempts")


def load_cached(path: Path) -> Optional[pd.DataFrame]:
    """Reuse a raw file from an earlier run if it already spans START..END."""
    if not path.exists():
        return None
    df = pd.read_csv(path, parse_dates=["time"])
    if df.empty or df["time"].min() > pd.Timestamp(START) or df["time"].max() < pd.Timestamp(END):
        return None
    return df


def to_monthly(daily: pd.DataFrame) -> pd.DataFrame:
    d = daily.copy()
    t = d["temperature_2m_mean"]
    d["hdd"] = (BASE_C - t).clip(lower=0)
    d["cdd"] = (t - BASE_C).clip(lower=0)
    d["heat_days"] = (d["temperature_2m_max"] >= HEAT_C).astype(int)
    d["dry_days"] = (d["precipitation_sum"] < DRY_MM).astype(int)

    m = d.set_index("time").resample("MS").agg({
        "temperature_2m_mean": "mean",
        "temperature_2m_max": "max",
        "temperature_2m_min": "min",
        "precipitation_sum": "sum",
        "hdd": "sum", "cdd": "sum", "heat_days": "sum", "dry_days": "sum",
    }).rename(columns={
        "temperature_2m_mean": "temp_mean_c", "temperature_2m_max": "temp_max_c",
        "temperature_2m_min": "temp_min_c", "precipitation_sum": "precip_mm",
    })

    # Anomaly vs the 1991–2020 mean for the same calendar month (WMO standard normal)
    base = m.loc["1991":"2020"]
    clim = base.groupby(base.index.month)[["temp_mean_c", "precip_mm"]].mean()
    m["temp_anom_c"] = m["temp_mean_c"] - clim["temp_mean_c"].reindex(m.index.month).to_numpy()
    m["precip_anom_mm"] = m["precip_mm"] - clim["precip_mm"].reindex(m.index.month).to_numpy()
    return m.reset_index().rename(columns={"time": "month"})


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    frames = []
    fetched_any = False
    for region, (lat, lon, commodity) in REGIONS.items():
        raw_path = RAW_DIR / f"weather_daily_{region}.csv"
        daily = load_cached(raw_path)
        if daily is not None:
            print(f"{region}: using cached {raw_path}")
        else:
            if fetched_any:
                time.sleep(BETWEEN_REGIONS_S)  # stay under the minutely limit
            print(f"fetching {region} ...")
            daily = fetch_daily(lat, lon)
            daily.to_csv(raw_path, index=False)
            fetched_any = True
        m = to_monthly(daily)
        m.insert(1, "region", region)
        m.insert(2, "commodity", commodity)
        m.insert(3, "lat", lat)
        m.insert(4, "lon", lon)
        frames.append(m)
    out = pd.concat(frames, ignore_index=True)
    out.to_csv(OUT, index=False)
    print(f"done: {len(out)} rows, {START} to {END} -> {OUT}")


if __name__ == "__main__":
    main()
