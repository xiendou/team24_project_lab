"""
Step 7 — Cocoa bean production in Côte d'Ivoire and Ghana (FAOSTAT, crops and livestock, annual).
The FAOSTAT API now needs a login, so we use the free bulk download (~34 MB zip) and keep only
cocoa beans for the two countries. Values and FAO's flags are kept as published.

Outputs
  data/raw/production/faostat_cocoa_civ_ghana.csv   FAOSTAT rows for cocoa beans, both countries, all years
  data/pre_processed/cocoa_production_annual.csv    one row per year from START: production, area, yield (+ flags)

Run from the repo root:  python src/fetch_production.py
"""
import io
import zipfile
from pathlib import Path

import pandas as pd
import requests

from config import START

URL = "https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip"
MEMBER = "Production_Crops_Livestock_E_All_Data_(Normalized).csv"
AREAS = {107: "civ", 81: "ghana"}          # FAO area codes: Côte d'Ivoire, Ghana
ITEM = 661                                  # Cocoa beans
ELEMENTS = {5510: "production_t", 5312: "area_harvested_ha", 5412: "yield_kg_ha"}
RAW = Path("data/raw/production/faostat_cocoa_civ_ghana.csv")
OUT = Path("data/pre_processed/cocoa_production_annual.csv")


def main():
    print("downloading FAOSTAT bulk file ...")
    r = requests.get(URL, timeout=600)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z, z.open(MEMBER) as f:
        rows = []
        for chunk in pd.read_csv(f, encoding="latin-1", chunksize=500_000, dtype=str):
            keep = (chunk["Item Code"] == str(ITEM)) & chunk["Area Code"].isin([str(a) for a in AREAS])
            rows.append(chunk[keep])
    raw = pd.concat(rows)
    RAW.parent.mkdir(parents=True, exist_ok=True)
    raw.to_csv(RAW, index=False)

    d = raw[raw["Element Code"].isin([str(e) for e in ELEMENTS])].copy()
    d["year"] = d["Year"].astype(int)
    d["col"] = d["Area Code"].astype(int).map(AREAS) + "_" + d["Element Code"].astype(int).map(ELEMENTS)
    d["value"] = pd.to_numeric(d["Value"])
    values = d.pivot(index="year", columns="col", values="value")
    flags = d.pivot(index="year", columns="col", values="Flag").add_suffix("_flag")
    order = [f"{a}_{e}" for a in AREAS.values() for e in ELEMENTS.values()]
    out = values[order].join(flags[[c + "_flag" for c in order if c.endswith("production_t")]])
    out = out[out.index >= pd.Timestamp(START).year]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.reset_index().to_csv(OUT, index=False)
    print(f"done: {len(out)} years ({out.index.min()}-{out.index.max()}) -> {OUT}")


if __name__ == "__main__":
    main()
