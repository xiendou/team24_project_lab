"""Shared settings. Change scope here, not inside the scripts."""
import pandas as pd

START = "1990-01-01"
# Last day of the previous full month
END = (pd.Timestamp.today().normalize().replace(day=1) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")

# One representative point per region (lat, lon, what it proxies).
# Crude first pass — upgrade by averaging several points per region.
REGIONS = {
    "us_cornbelt_iowa":     (41.59,  -93.62, "maize/soybeans"),
    "us_cornbelt_illinois": (40.12,  -88.24, "maize/soybeans"),
    "us_kansas":            (37.69,  -97.34, "wheat"),
    "ukraine_poltava":      (49.59,   34.55, "wheat/maize"),
    "russia_krasnodar":     (45.04,   38.98, "wheat"),
    "brazil_minas_gerais":  (-21.55, -45.43, "coffee arabica"),
    "ivory_coast_daloa":    (6.88,   -6.45,  "cocoa"),
    "ghana_kumasi":         (6.69,   -1.62,  "cocoa"),
    "us_chicago":           (41.88,  -87.63, "natural gas demand"),
    "us_new_york":          (40.71,  -74.01, "natural gas demand"),
}

# Pink Sheet column name -> short name used in the panel.
# Names must match the header row of the "Monthly Prices" sheet; the loader
# matches case-insensitively and reports any that are missing.
COMMODITIES = {
    "Maize": "maize",
    "Wheat, US HRW": "wheat_us_hrw",
    "Soybeans": "soybeans",
    "Coffee, Arabica": "coffee_arabica",
    "Cocoa": "cocoa",
    "Sugar, world": "sugar_world",
    "Natural gas, US": "natgas_us",
    "Natural gas, Europe": "natgas_europe",
    "Crude oil, Brent": "crude_brent",   # control variable
}
