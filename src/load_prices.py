"""
Step 3 — Commodity prices (World Bank Pink Sheet, monthly, nominal USD).

The download URL changes every month, so get the file by hand:
  1. Go to https://www.worldbank.org/commodities
  2. Click "Monthly prices (XLS)"
  3. Save it as data/raw/prices/CMO-Historical-Data-Monthly.xlsx  (don't edit it)

Output
  data/pre_processed/prices_monthly.csv   month + one column per commodity (see config.COMMODITIES)
  data/pre_processed/prices_units.csv     commodity -> unit, as given in the Pink Sheet

Run from the repo root:  python src/load_prices.py
"""
import re
from pathlib import Path

import pandas as pd

from config import COMMODITIES, START

SRC = Path("data/raw/prices/CMO-Historical-Data-Monthly.xlsx")
OUT = Path("data/pre_processed/prices_monthly.csv")
UNITS_OUT = Path("data/pre_processed/prices_units.csv")
DATE_RE = re.compile(r"^\d{4}M\d{2}$")  # e.g. 1990M01


def load_pink_sheet(path: Path) -> tuple[pd.DataFrame, pd.Series]:
    raw = pd.read_excel(path, sheet_name="Monthly Prices", header=None, dtype=object)
    first_col = raw.iloc[:, 0].astype(str).str.strip()
    data_rows = first_col.str.match(DATE_RE)
    first_data = data_rows.idxmax()
    # Header = the row containing "Maize" above the data; units = first non-empty row below it
    header_row = next(i for i in range(first_data - 1, -1, -1)
                      if raw.iloc[i].astype(str).str.strip().str.lower().eq("maize").any())
    names = raw.iloc[header_row].astype(str).str.strip()
    units = raw.iloc[header_row + 1] if header_row + 1 < first_data else pd.Series([None] * len(names))

    df = raw[data_rows].copy()
    df.columns = names
    df = df.rename(columns={names.iloc[0]: "date"})
    df["month"] = pd.to_datetime(df["date"].astype(str).str.replace("M", "-") + "-01")
    df = df.drop(columns="date").set_index("month")
    df = df.replace({"..": None, "…": None}).apply(pd.to_numeric, errors="coerce")
    unit_map = pd.Series(units.to_numpy(), index=names.to_numpy())
    return df, unit_map


def main():
    if not SRC.exists():
        raise SystemExit(f"Missing {SRC}. See the instructions at the top of this file.")
    df, unit_map = load_pink_sheet(SRC)

    lower = {c.lower(): c for c in df.columns}
    picked, units, missing = {}, {}, []
    for pink_name, short in COMMODITIES.items():
        col = lower.get(pink_name.lower())
        if col is None:
            missing.append(pink_name)
            continue
        picked[short] = df[col]
        units[short] = unit_map.get(col)
    if missing:
        print("!! not found in Pink Sheet header (check spelling in config.COMMODITIES):", missing)
        print("   available columns:", list(df.columns))

    out = pd.DataFrame(picked).loc[START:]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.reset_index().to_csv(OUT, index=False)
    pd.Series(units, name="unit").rename_axis("commodity").reset_index().to_csv(UNITS_OUT, index=False)
    print(f"done: {out.shape[0]} months x {out.shape[1]} commodities -> {OUT}")


if __name__ == "__main__":
    main()
