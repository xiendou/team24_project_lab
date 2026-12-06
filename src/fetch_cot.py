"""
Step 6 — Who holds cocoa futures: CFTC Commitments of Traders, Disaggregated, futures only.
Weekly positions (as of each Tuesday) in ICE cocoa futures (contract code 073732), from June 2006.
Source: CFTC Public Reporting Environment (Socrata API, dataset 72hh-3qpy), no key.

Outputs
  data/raw/positions/cot_cocoa_disaggregated_weekly.csv   untouched download (all columns)
  data/pre_processed/cot_cocoa_monthly.csv                 monthly average of the weekly positions

Run from the repo root:  python src/fetch_cot.py
"""
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

URL = "https://publicreporting.cftc.gov/resource/72hh-3qpy.csv"
CONTRACT = "073732"  # Cocoa, ICE Futures U.S. (New York Board of Trade before Sep 2007)
RAW = Path("data/raw/positions/cot_cocoa_disaggregated_weekly.csv")
OUT = Path("data/pre_processed/cot_cocoa_monthly.csv")

# CFTC column -> short name (number of contracts, all crop years combined)
COLS = {
    "open_interest_all": "open_interest",
    "m_money_positions_long_all": "mm_long",       # managed money = hedge funds / CTAs
    "m_money_positions_short_all": "mm_short",
    "m_money_positions_spread": "mm_spread",
    "prod_merc_positions_long": "prod_long",       # producers, merchants, processors, users
    "prod_merc_positions_short": "prod_short",
    "swap_positions_long_all": "swap_long",        # swap dealers
    "swap__positions_short_all": "swap_short",
}


def main():
    params = {"$where": f"cftc_contract_market_code='{CONTRACT}'",
              "$order": "report_date_as_yyyy_mm_dd", "$limit": "50000"}
    r = requests.get(URL, params=params, timeout=180)
    r.raise_for_status()
    RAW.parent.mkdir(parents=True, exist_ok=True)
    RAW.write_text(r.text, encoding="utf-8")

    w = pd.read_csv(StringIO(r.text))
    w["date"] = pd.to_datetime(w["report_date_as_yyyy_mm_dd"])
    w = w[["date", *COLS]].rename(columns=COLS)
    w["month"] = w["date"].dt.to_period("M").dt.to_timestamp()

    m = w.groupby("month")[list(COLS.values())].mean().round(0)
    m["n_reports"] = w.groupby("month").size()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    m.reset_index().to_csv(OUT, index=False)
    print(f"done: {len(w)} weekly reports -> {len(m)} months "
          f"({m.index.min():%Y-%m} to {m.index.max():%Y-%m}) -> {OUT}")


if __name__ == "__main__":
    main()
