"""
Step 8 — US dollar exchange rates (US Federal Reserve monthly averages, via FRED, as
mirrored by datasets/exchange-rates on GitHub). Used for the dollar check (analysis/06_fx_check).

Outputs
  data/raw/fx/fed_exchange_rates_monthly.csv   untouched download (all countries, long format)
  data/pre_processed/fx_monthly.csv            month, brl_per_usd, eur_per_usd, inr_per_usd

Units: foreign currency per US dollar, so a higher value means a stronger dollar.
The euro starts in January 1999 and the real in January 1995; earlier months stay empty.

Run from the repo root:  python src/fetch_fx.py
"""
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

from config import START

URL = "https://raw.githubusercontent.com/datasets/exchange-rates/main/data/monthly.csv"
RAW = Path("data/raw/fx/fed_exchange_rates_monthly.csv")
OUT = Path("data/pre_processed/fx_monthly.csv")
LAST_MONTH = "2026-10-01"  # same last month as the other pre-processed tables

# Country name in the source -> column name
CURRENCIES = {"Brazil": "brl_per_usd", "Euro": "eur_per_usd", "India": "inr_per_usd"}


def download() -> str:
    try:
        r = requests.get(URL, timeout=60)
        r.raise_for_status()
    except requests.RequestException as e:
        if RAW.exists():
            print(f"  download failed ({type(e).__name__}); using existing {RAW}")
            return RAW.read_text(encoding="utf-8")
        raise
    RAW.write_text(r.text, encoding="utf-8")
    return r.text


def main():
    RAW.parent.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    print("fetching exchange rates ...")
    df = pd.read_csv(StringIO(download()), parse_dates=["Date"])
    df = df[df["Country"].isin(CURRENCIES)]
    wide = df.pivot(index="Date", columns="Country", values="Exchange rate").rename(columns=CURRENCIES)
    months = pd.date_range(START, LAST_MONTH, freq="MS", name="month")
    out = wide.reindex(months)[list(CURRENCIES.values())]
    out.reset_index().to_csv(OUT, index=False)
    print(f"done: {len(out)} rows -> {OUT}")


if __name__ == "__main__":
    main()
