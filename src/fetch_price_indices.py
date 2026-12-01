"""
Step 5 — US price indices from the Bureau of Labor Statistics (BLS) public API (no key).
  * CUUR0000SA0     CPI-U, all items (not seasonally adjusted)  -> deflator
  * CUUR0000SEFR02  CPI-U, candy and chewing gum                -> consumer side of chocolate
  * WPU02550301     PPI, chocolate and chocolate-type confectionery products -> producer side

The keyless v1 API returns at most 10 years per request, so we ask decade by decade.

Outputs
  data/raw/price_indices/bls_<start>_<end>.json   untouched API responses
  data/pre_processed/price_indices_monthly.csv    month, cpi_all, cpi_candy, ppi_chocolate

Run from the repo root:  python src/fetch_price_indices.py
"""
import json
from pathlib import Path

import pandas as pd
import requests

from config import END, START

URL = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
SERIES = {
    "CUUR0000SA0": "cpi_all",
    "CUUR0000SEFR02": "cpi_candy",
    "WPU02550301": "ppi_chocolate",
}
RAW = Path("data/raw/price_indices")
OUT = Path("data/pre_processed/price_indices_monthly.csv")


def fetch(start_year: int, end_year: int) -> dict:
    r = requests.post(URL, json={"seriesid": list(SERIES), "startyear": str(start_year),
                                 "endyear": str(end_year)}, timeout=60)
    r.raise_for_status()
    j = r.json()
    if j.get("status") != "REQUEST_SUCCEEDED":
        raise RuntimeError(f"BLS {start_year}-{end_year}: {j.get('message')}")
    return j


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    first, last = pd.Timestamp(START).year, pd.Timestamp(END).year
    rows = []
    for a in range(first, last + 1, 10):
        b = min(a + 9, last)
        print(f"fetching {a}-{b} ...")
        j = fetch(a, b)
        (RAW / f"bls_{a}_{b}.json").write_text(json.dumps(j, indent=1), encoding="utf-8")
        for s in j["Results"]["series"]:
            for d in s["data"]:
                if d["period"].startswith("M") and d["period"] != "M13":  # M13 = annual average
                    rows.append({"month": pd.Timestamp(int(d["year"]), int(d["period"][1:]), 1),
                                 "col": SERIES[s["seriesID"]],
                                 "value": pd.to_numeric(d["value"], errors="coerce")})  # "-" = not collected
    df = pd.DataFrame(rows).pivot(index="month", columns="col", values="value")
    df = df.reindex(pd.date_range(START, END, freq="MS"))[list(SERIES.values())]
    df.index.name = "month"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.reset_index().to_csv(OUT, index=False)
    print(f"done: {len(df)} months -> {OUT}")
    print("missing per column:\n", df.isna().sum().to_string())


if __name__ == "__main__":
    main()
