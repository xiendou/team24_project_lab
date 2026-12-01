"""
Step 2 — Large-scale climate indices.
  * ENSO: NOAA CPC Oceanic Niño Index (ONI) and Relative ONI (RONI).
    RONI replaced ONI as NOAA's official ENSO index in Feb 2026; we keep both.
  * Global warming trend: NASA GISTEMP v4 global land-ocean temperature anomaly
    (vs 1951–1980).

Outputs
  data/raw/climate/oni.ascii.txt, roni_table.html, GLB.Ts+dSST.csv   untouched downloads
  data/pre_processed/climate_monthly.csv                                   month, oni, roni, gistemp_anom_c

Run from the repo root:  python src/fetch_climate.py
"""
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

from config import START

RAW = Path("data/raw/climate")
OUT = Path("data/pre_processed/climate_monthly.csv")

ONI_URL = "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"
RONI_URL = "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/v5/"
GISTEMP_URL = "https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv"

SEASONS = ["DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"]
# A 3-month season is assigned to its centre month (DJF -> Jan, JFM -> Feb, ...)
SEASON_TO_MONTH = {s: i + 1 for i, s in enumerate(SEASONS)}


def download(url: str, dest: Path) -> str:
    try:
        r = requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0 (student research project)"})
        r.raise_for_status()
    except requests.RequestException as e:
        # e.g. TLS errors on old Python/LibreSSL builds: fall back to a copy downloaded by hand
        if dest.exists():
            print(f"  download failed ({type(e).__name__}); using existing {dest}")
            return dest.read_text(encoding="utf-8")
        raise
    dest.write_text(r.text, encoding="utf-8")
    return r.text


def parse_oni_ascii(text: str) -> pd.DataFrame:
    """Columns: SEAS YR TOTAL ANOM  ->  month, oni"""
    df = pd.read_csv(StringIO(text), sep=r"\s+")
    df["month"] = pd.to_datetime(dict(year=df["YR"], month=df["SEAS"].map(SEASON_TO_MONTH), day=1))
    return df[["month", "ANOM"]].rename(columns={"ANOM": "oni"})


def parse_roni_html(html: str) -> pd.DataFrame:
    """Year x 12-season table on the CPC web page  ->  month, roni"""
    tables = pd.read_html(StringIO(html))
    for t in tables:
        # Header cells carry a description, e.g. "Year The year", "DJF Dec Jan Feb" -> keep first word
        t.columns = [str(c).split()[0] if str(c).split() else str(c) for c in t.columns]
    t = next(t for t in tables if {"Year", "DJF", "NDJ"} <= set(map(str, t.columns)))
    t = t[pd.to_numeric(t["Year"], errors="coerce").notna()]  # drop repeated header rows
    long = t.melt(id_vars="Year", value_vars=SEASONS, var_name="season", value_name="roni")
    long["roni"] = pd.to_numeric(long["roni"], errors="coerce")
    long["month"] = pd.to_datetime(dict(year=long["Year"].astype(int),
                                        month=long["season"].map(SEASON_TO_MONTH), day=1))
    return long.dropna(subset=["roni"])[["month", "roni"]].sort_values("month")


def parse_gistemp(text: str) -> pd.DataFrame:
    """First line is a title; months Jan..Dec as columns; '***' = missing  ->  month, gistemp_anom_c"""
    df = pd.read_csv(StringIO(text), skiprows=1, na_values=["***", "****"])
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    long = df.melt(id_vars="Year", value_vars=months, var_name="mon", value_name="gistemp_anom_c")
    long["month"] = pd.to_datetime(dict(year=long["Year"], month=long["mon"].map(
        {m: i + 1 for i, m in enumerate(months)}), day=1))
    return long.dropna(subset=["gistemp_anom_c"])[["month", "gistemp_anom_c"]].sort_values("month")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    parts = []
    for name, url, fname, parser in [
        ("ONI", ONI_URL, "oni.ascii.txt", parse_oni_ascii),
        ("RONI", RONI_URL, "roni_table.html", parse_roni_html),
        ("GISTEMP", GISTEMP_URL, "GLB.Ts+dSST.csv", parse_gistemp),
    ]:
        try:
            print(f"fetching {name} ...")
            parts.append(parser(download(url, RAW / fname)).set_index("month"))
        except Exception as e:  # keep going; report what failed
            print(f"  !! {name} failed: {e}\n     download it by hand from {url} into {RAW / fname}")
    if not parts:
        raise SystemExit("nothing downloaded")
    out = pd.concat(parts, axis=1, sort=True).loc[START:]
    out.index.name = "month"
    out.reset_index().to_csv(OUT, index=False)
    print(f"done: {len(out)} rows -> {OUT}")


if __name__ == "__main__":
    main()
