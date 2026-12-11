# **Effect of weather and climate change on commodity prices.**

Team 24 data science project on **how weather and climate change affect commodity prices**. 

## Project stages

| Stage | Section | Status |
|---|---|---|
| 1. Data collection | [1. Data collection](#1-data-collection) | Done |
| 2. Cleaning | [2. Cleaning](#2-cleaning) | Done |
| 3. Analysis | [3. Analysis](#3-analysis) | Done |

Every choice that shapes the data or the results is recorded, with its reasons, in the **[decision log](docs/decision_doc.md)**. The analysis follows the **[analysis plan](docs/analysis_plan.md)**.

## Scope

- **Frequency:** monthly
- **Period:** January 1990 to October 2026 (442 months)
- **Commodities:** maize, US HRW wheat, soybeans, arabica coffee, cocoa, world sugar, US and European natural gas; Brent crude is a control variable
- **Weather:** one point per key producing region (crop commodities) or demand centre (natural gas)
- **Climate:** ENSO (ONI and RONI) and the global temperature anomaly (GISTEMP)
- **Focus:** cocoa, with Côte d'Ivoire and Ghana as the producing regions. The other commodities and regions are kept for comparison.

## 1. Data collection

Raw data from eight public datasets, plus pre-processed tables that the cleaning stage starts from. Each table covers one thing; there is no joined panel.

### Datasets

Eight public datasets, all free.

| # | Dataset | Publisher | What we take from it | Native frequency | Access | Licence | Raw file(s) |
|---|---|---|---|---|---|---|---|
| 1 | **Commodity Price Data ("Pink Sheet"), monthly historical** | World Bank, Prospects Group | Nominal USD monthly average prices for the 9 series in [Prices](#prices) | Monthly | Manual download of `CMO-Historical-Data-Monthly.xlsx`, sheet *Monthly Prices* ([page](https://www.worldbank.org/commodities)) | CC BY 4.0 | `data/raw/prices/CMO-Historical-Data-Monthly.xlsx` |
| 2 | **ERA5 / ERA5-Land reanalysis**, via the **Open-Meteo Historical Weather API** | ECMWF Copernicus Climate Change Service; served by Open-Meteo | Daily 2 m mean, max and min temperature and daily precipitation at 10 points ([Weather](#weather)), aggregated to monthly | Daily (from hourly) | `archive-api.open-meteo.com/v1/archive` | CC BY 4.0 | `data/raw/weather/weather_daily_<region>.csv` |
| 3 | **Oceanic Niño Index (ONI), ERSSTv5** | NOAA Climate Prediction Center | 3-month running Niño 3.4 SST anomaly (°C) | Monthly (overlapping 3-month seasons) | `cpc.ncep.noaa.gov/data/indices/oni.ascii.txt` | US public domain | `data/raw/climate/oni.ascii.txt` |
| 4 | **Relative Oceanic Niño Index (RONI)** | NOAA Climate Prediction Center | Niño 3.4 anomaly relative to the tropical-mean SST anomaly (°C). NOAA's official ENSO index since Feb 2026. | Monthly (overlapping 3-month seasons) | HTML table at the CPC RONI page | US public domain | `data/raw/climate/roni_table.html` |
| 5 | **GISS Surface Temperature Analysis v4 (GISTEMP)**, global land-ocean means | NASA Goddard Institute for Space Studies | Global mean surface temperature anomaly vs 1951–1980 (°C) | Monthly | `data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv` | US public domain | `data/raw/climate/GLB.Ts+dSST.csv` |
| 6 | **US price indices: CPI-U and PPI** | US Bureau of Labor Statistics (BLS) | CPI all items (`CUUR0000SA0`, the deflator), CPI candy and chewing gum (`CUUR0000SEFR02`), PPI chocolate and chocolate-type confectionery (`WPU02550301`) | Monthly | BLS public API v1 (`api.bls.gov/publicAPI/v1`) | US public domain | `data/raw/price_indices/bls_<start>_<end>.json` |
| 7 | **Commitments of Traders (COT), Disaggregated, futures only**: ICE cocoa | US Commodity Futures Trading Commission (CFTC) | Open interest and long/short positions of managed money (funds), producers/merchants and swap dealers in cocoa futures | Weekly (Tuesday positions) | CFTC Public Reporting API, dataset `72hh-3qpy`, contract code `073732` | US public domain | `data/raw/positions/cot_cocoa_disaggregated_weekly.csv` |
| 8 | **FAOSTAT Crops and livestock products (QCL)**: cocoa beans | UN Food and Agriculture Organization (FAO) | Production (t), area harvested (ha) and yield (kg/ha) of cocoa beans in Côte d'Ivoire and Ghana | Annual | FAOSTAT bulk download (the API needs a login) | CC BY 4.0 | `data/raw/production/faostat_cocoa_civ_ghana.csv` |
| 9 | **Foreign exchange rates, monthly** | US Federal Reserve, via FRED | BRL, EUR and INR per USD | Monthly | `raw.githubusercontent.com/datasets/exchange-rates/main/data/monthly.csv` | US public domain | `data/raw/fx/fed_exchange_rates_monthly.csv` |

**How each maps to the research question:**
- **(1)** gives the outcome variables: prices of weather-exposed crops and of natural gas, a heating/cooling-demand commodity. Brent crude is the control for general energy and macro moves.
- **(2)** gives local weather shocks in the main producing regions (crops) or demand centres (gas).
- **(3) and (4)** give the dominant mode of interannual climate variability. El Niño and La Niña shift rainfall and temperature across the tropics and the Americas.
- **(5)** gives the slow warming trend, the "climate change" signal.
- **(6)** follows a cocoa shock down the chain: cocoa beans → chocolate makers' prices (PPI) → what shoppers pay for candy (CPI). CPI all items removes general inflation from every price.
- **(7)** shows whether investors (managed money) bet on cocoa before or after weather events.
- **(8)** is the step between weather and price: bad weather → smaller harvest → higher price.

**Suggested citations:** World Bank (2026), *Commodity Markets Outlook*, Pink Sheet data. Hersbach et al. (2020), "The ERA5 global reanalysis", *QJRMS* 146:1999–2049, accessed via Open-Meteo (Zippenfeld, 2023). NOAA CPC ONI and RONI. GISTEMP Team (2026), GISS Surface Temperature Analysis v4, NASA GISS. US BLS CPI and PPI. CFTC Commitments of Traders. FAO (2025), FAOSTAT Crops and livestock products.

### Data folders

```
data/
├── raw/                  untouched downloads, exactly as the source published them
│   ├── prices/           World Bank Pink Sheet (1 file)
│   ├── weather/          daily weather, one file per region (10 files)
│   ├── climate/          ONI, RONI, GISTEMP (3 files)
│   ├── price_indices/    US CPI and PPI from BLS (4 files)
│   ├── positions/        CFTC cocoa futures positions (1 file)
│   └── production/       FAOSTAT cocoa production, Côte d'Ivoire and Ghana (1 file)
├── pre_processed/        reshaped to one common format, NOT cleaned (7 files)
├── cleaned/              cleaned tables, written by cleaning.ipynb (6 files)
└── analysis/             analysis-ready tables, written by analysis/00_prepare.ipynb (3 files)
```

#### Raw vs pre-processed

`raw/` is the evidence: each file is exactly what the source served, in its own layout (Excel with title rows, daily rows, a text table, an HTML page). These files are never edited.

`pre_processed/` holds the same information converted into one common shape. Every file is a CSV, keyed by `month` (the first day of the month, `YYYY-MM-01`), starting in January 1990, with short snake_case column names. The one exception is `cocoa_production_annual.csv`, keyed by `year` because FAO publishes yearly. Each file stays a separate table; nothing is joined. The table below lists everything that was done between raw and pre-processed. Anything not listed was **not** done.

| | Done in pre-processing | Left for cleaning |
|---|---|---|
| **Prices** | Kept 9 of the 71 Pink Sheet series and renamed them. Converted `1990M01` to `1990-01-01`. Dropped title rows and data before 1990. Turned the Pink Sheet's missing markers (`..`, `…`) into empty cells. Moved units into a separate file. | Prices are **nominal** USD, not deflated, logged or differenced. Units differ between series ($/mt, $/kg, $/mmbtu, $/bbl). |
| **Weather** | Aggregated daily values to monthly (rules below). Added degree days, heat-stress days, dry days and anomalies against 1991–2020. Stacked the 10 regions into one long table. | No outlier checks. One grid point stands in for each region. No crop-calendar or seasonal weighting. |
| **Climate** | Mapped each 3-month ENSO season to its centre month (DJF→Jan, JFM→Feb, …, NDJ→Dec). Turned GISTEMP's year × month grid into one row per month. Dropped GISTEMP's annual and seasonal columns and its `***` missing markers. | The latest ENSO values are provisional; NOAA revises them for about two months. |
| **Price indices** | Kept only the monthly values (dropped BLS's annual averages). Put the three series side by side, one row per month, 1990-01 to 2026-10. BLS's "not collected" marker (`-`) became an empty cell. | Indices, not prices in dollars, with different base periods. Not rebased or deflated. |
| **Positions** | Averaged the weekly reports within each calendar month. Kept 8 of the 194 CFTC columns (open interest; long, short and spread positions by trader type). No new columns calculated. | The first and last months are partial (fewer weekly reports; see `n_reports`). |
| **Production** | Kept cocoa beans for Côte d'Ivoire and Ghana from 1990. Put production, area harvested and yield side by side, one row per year, using FAO's values as published. Kept FAO's flag for each production value. | Annual only, so it does not line up with the monthly tables. Ghana 2022–2024 are flagged `X` (figures from an external organization, not official). |

**In every table, missing values are left as empty cells (NaN).** Nothing is imputed.

Weather aggregation rules (daily → monthly):

| Monthly column | From the daily data |
|---|---|
| `temp_mean_c` | mean of daily mean temperature |
| `temp_max_c` / `temp_min_c` | highest daily max / lowest daily min in the month |
| `precip_mm` | sum of daily precipitation |
| `hdd` / `cdd` | sum over days of max(0, 18.3 − daily mean) / max(0, daily mean − 18.3) |
| `heat_days` | count of days with daily max ≥ 35 °C |
| `dry_days` | count of days with precipitation < 1 mm |
| `temp_anom_c` / `precip_anom_mm` | monthly value minus the 1991–2020 average for the same calendar month at that region |

#### `data/raw/prices/`

| File | Contents |
|---|---|
| `CMO-Historical-Data-Monthly.xlsx` | World Bank Pink Sheet, update of 3 November 2026. We use the sheet **Monthly Prices**: rows are months from `1960M01` (format `YYYYMmm`), columns are 71 commodities. The first rows are a title block, then a row of series names and a row of units. The other sheets (*Monthly Indices*, *Description*, *Index Weights*, *Mismatch Details*) are not used. |

#### `data/raw/weather/`

Ten files named `weather_daily_<region>.csv`, one per region in the [region table](#weather). All ten have the same layout: one row per day from 1990-01-01 to 2026-10-31 (13,453 rows).

| Column | Meaning |
|---|---|
| `time` | date (UTC) |
| `temperature_2m_mean` / `_max` / `_min` | daily mean, maximum and minimum air temperature at 2 m (°C) |
| `precipitation_sum` | daily total precipitation (mm) |

#### `data/raw/climate/`

| File | Contents |
|---|---|
| `oni.ascii.txt` | NOAA CPC ONI, plain-text table from 1950. Columns: `SEAS` (3-month season, e.g. `DJF`), `YR`, `TOTAL` (absolute Niño 3.4 SST, °C), `ANOM` (anomaly, °C). Only `ANOM` is used. Ends at ASO 2026. |
| `roni_table.html` | Saved copy of the NOAA CPC RONI web page. The data is an HTML table with rows = years from 1950 and columns = the 12 seasons `DJF` … `NDJ`. Ends at AMJ 2026. |
| `GLB.Ts+dSST.csv` | NASA GISTEMP v4 global land-ocean anomaly, from 1880. The first line is a title. After that, rows = years; columns = `Jan` … `Dec`, then annual (`J-D`, `D-N`) and seasonal (`DJF`, `MAM`, `JJA`, `SON`) means. `***` means not yet available. Only the 12 monthly columns are used. |

#### `data/raw/price_indices/`

| File | Contents |
|---|---|
| `bls_1990_1999.json`, `bls_2000_2009.json`, `bls_2010_2019.json`, `bls_2020_2026.json` | Untouched BLS API responses, one per decade (the keyless API returns at most 10 years per request). Each holds the three series with one entry per month (`period` `M01`–`M12`) plus annual averages (`M13`), and footnotes such as "Preliminary". |

#### `data/raw/positions/`

| File | Contents |
|---|---|
| `cot_cocoa_disaggregated_weekly.csv` | CFTC Disaggregated Commitments of Traders, futures only, for cocoa on ICE Futures U.S. (called New York Board of Trade before Sep 2007). One row per weekly report, from 13 June 2006 to 17 November 2026 (1,067 rows), with all 194 CFTC columns. Positions are numbers of contracts (1 contract = 10 tonnes). |

#### `data/raw/production/`

| File | Contents |
|---|---|
| `faostat_cocoa_civ_ghana.csv` | FAOSTAT rows for cocoa beans (item 661) in Côte d'Ivoire (area 107) and Ghana (area 81), 1961–2024, all elements (384 rows). Columns as FAO publishes them: `Area`, `Item`, `Element` (Production, Area harvested, Yield), `Year`, `Unit`, `Value`, `Flag` (A = official, E = estimated, I = imputed, X = external organization), `Note`. |

#### `data/pre_processed/`

| File | Shape | Contents |
|---|---|---|
| `prices_monthly.csv` | 442 rows × 10 cols | `month` plus the 9 price columns (see [Prices](#prices)). No missing values. |
| `prices_units.csv` | 9 rows | `commodity`, `unit`: the unit of each price column, copied from the Pink Sheet. |
| `weather_monthly.csv` | 4,420 rows (442 months × 10 regions) | **Long format.** `month`, `region`, `commodity` (what the region proxies), `lat`, `lon`, then `temp_mean_c`, `temp_max_c`, `temp_min_c`, `precip_mm`, `hdd`, `cdd`, `heat_days`, `dry_days`, `temp_anom_c`, `precip_anom_mm`. No missing values. |
| `climate_monthly.csv` | 442 rows × 4 cols | `month`, `oni`, `roni`, `gistemp_anom_c`. `roni` is empty for 2026-06 to 2026-10 and `oni` for 2026-10 (not yet published). |
| `price_indices_monthly.csv` | 442 rows × 4 cols | `month`, `cpi_all` (CPI all items, 1982–84 = 100), `cpi_candy` (CPI candy and chewing gum, Dec 1997 = 100), `ppi_chocolate` (PPI chocolate products, Jun 1983 = 100). `cpi_candy` starts in Dec 1997, when BLS created it. Both CPIs are empty for Oct 2025 (not collected during the US government shutdown). The latest 4 PPI months are preliminary. |
| `cot_cocoa_monthly.csv` | 246 rows × 10 cols | `month` (2006-06 to 2026-11); `open_interest`; `mm_long`, `mm_short`, `mm_spread` (managed money, i.e. hedge funds); `prod_long`, `prod_short` (producers, merchants, processors); `swap_long`, `swap_short` (swap dealers); `n_reports` (weekly reports averaged). All positions in contracts. |
| `cocoa_production_annual.csv` | 35 rows × 9 cols | `year` (1990–2024); for each of `civ_` and `ghana_`: `production_t` (tonnes), `area_harvested_ha` (hectares), `yield_kg_ha` (kg per hectare); `civ_production_t_flag`, `ghana_production_t_flag` (FAO flag, see above). No missing values. |

### Data dictionary

#### Prices
Source: World Bank Commodity Price Data ("Pink Sheet"), monthly averages in nominal USD. See `prices_units.csv` for each series' unit.

| Column | Pink Sheet series | Unit |
|---|---|---|
| `maize` | Maize | $/mt |
| `wheat_us_hrw` | Wheat, US HRW | $/mt |
| `soybeans` | Soybeans | $/mt |
| `coffee_arabica` | Coffee, Arabica | $/kg |
| `cocoa` | Cocoa | $/kg |
| `sugar_world` | Sugar, world | $/kg |
| `natgas_us` | Natural gas, US (Henry Hub) | $/mmbtu |
| `natgas_europe` | Natural gas, Europe | $/mmbtu |
| `crude_brent` | Crude oil, Brent | $/bbl |

#### Climate

| Column | Meaning | Source |
|---|---|---|
| `oni` | Oceanic Niño Index: 3-month running mean of Niño 3.4 SST anomalies (°C), assigned to the centre month | NOAA CPC |
| `roni` | Relative ONI. NOAA's official ENSO index since February 2026. ≥ +0.5 means El Niño; ≤ −0.5 means La Niña. | NOAA CPC |
| `gistemp_anom_c` | Global land-ocean temperature anomaly vs the 1951–1980 mean (°C) | NASA GISTEMP v4 |

#### Weather
Source: ERA5 / ERA5-Land reanalysis via the Open-Meteo archive API (CC BY 4.0).

| Feature | Meaning |
|---|---|
| `temp_mean_c` | Monthly mean of daily mean 2 m temperature (°C) |
| `temp_anom_c` | `temp_mean_c` minus the 1991–2020 mean for that calendar month |
| `precip_mm` | Total monthly precipitation (mm) |
| `precip_anom_mm` | `precip_mm` minus the 1991–2020 mean for that calendar month |
| `hdd` / `cdd` | Heating / cooling degree days, base 18.3 °C (65 °F) |
| `heat_days` | Days with daily max ≥ 35 °C (crop heat stress) |
| `dry_days` | Days with < 1 mm precipitation |

| Region | Coordinates | Proxies |
|---|---|---|
| `us_cornbelt_iowa` | 41.59, −93.62 | maize, soybeans |
| `us_cornbelt_illinois` | 40.12, −88.24 | maize, soybeans |
| `us_kansas` | 37.69, −97.34 | wheat |
| `ukraine_poltava` | 49.59, 34.55 | wheat, maize |
| `russia_krasnodar` | 45.04, 38.98 | wheat |
| `brazil_minas_gerais` | −21.55, −45.43 | arabica coffee |
| `ivory_coast_daloa` | 6.88, −6.45 | cocoa |
| `ghana_kumasi` | 6.69, −1.62 | cocoa |
| `us_chicago` | 41.88, −87.63 | natural gas demand |
| `us_new_york` | 40.71, −74.01 | natural gas demand |

## 2. Cleaning

[`cleaning.ipynb`](cleaning.ipynb) checks every pre-processed table (types, empty entries, duplicates, value ranges), explains each decision, and saves the results to `data/cleaned/`. It can be opened in Colab from the badge at its top.

| Table | What cleaning did |
|---|---|
| `prices_monthly.csv` | Checked; no gaps or duplicates. `month` turned into a date. |
| `weather_monthly.csv` | Kept the two cocoa regions, Daloa (Côte d'Ivoire) and Kumasi (Ghana): 884 rows, one per region per month. |
| `climate_monthly.csv` | Kept the 5 RONI and 1 ONI months that NOAA hasn't published yet as empty. |
| `price_indices_monthly.csv` | Kept as empty: CPI candy before Dec 1997 (didn't exist yet) and both CPIs in Oct 2025 (not collected). |
| `cot_cocoa_monthly.csv` | Dropped November 2026 (an unfinished month). Checked that no position is negative or larger than open interest. |
| `cocoa_production_annual.csv` | Checked that yield = production / area. Found Ghana's 2014–2016 figures repeated to the tonne (copied forward by FAO); kept, but flagged for the analysis. |

## 3. Analysis

**Question:** how do weather and climate in Côte d'Ivoire and Ghana affect the price of cocoa, and how much of that reaches chocolate prices? The [analysis plan](docs/analysis_plan.md) explains the design; the notebooks in `analysis/` carry it out, each with its reasoning and results.

| Notebook | What it does |
|---|---|
| [`00_prepare`](analysis/00_prepare.ipynb) | Joins the cleaned tables, adjusts prices for inflation, builds lagged weather features and a season-by-season harvest table. Writes `data/analysis/`. |
| [`01_describe`](analysis/01_describe.ipynb) | Charts: the real cocoa price, production, weather, cocoa vs chocolate prices, correlations. |
| [`02_explain`](analysis/02_explain.ipynb) | Regressions with time lags at each link of the chain, Granger tests, pass-through to chocolate prices. |
| [`03_predict`](analysis/03_predict.ipynb) | Gradient boosting with and without weather, tested with time-series cross-validation against a baseline. |
| [`04_case_study`](analysis/04_case_study.ipynb) | The 2023/24 cocoa crisis month by month, and how much of it the models explain. Ends with the conclusions. |
| [`05_causal`](analysis/05_causal.ipynb) | Causal inference: reduced form, placebo tests, instrumental variables (2SLS, LIML, Anderson–Rubin) and local projections. |

Charts are saved in `analysis/figures/` and result tables in `analysis/results/`. To re-run, open the notebooks in order (00 → 05); they read the data from this repo, or from GitHub when opened in Colab.

### Methods and algorithms

Every method used in the project, by stage. "Where" names the script or notebook that runs it.

#### Data collection (`src/`)

| Method | What it does | Where |
|---|---|---|
| REST API download with retry and back-off | Waits 65 s after an HTTP 429 (rate limit), up to 10 retries, 20 s between regions | `fetch_weather.py` (Open-Meteo) |
| Chunked API requests | Asks for at most 10 years per call (the keyless API's limit) and joins the pieces | `fetch_price_indices.py` (BLS) |
| Filtered query (Socrata SoQL) | Downloads only the cocoa contract (`$where` on contract code 073732) | `fetch_cot.py` (CFTC) |
| Streaming filter of a bulk file | Reads a 545 MB zipped CSV in chunks and keeps only cocoa in two countries | `fetch_production.py` (FAOSTAT) |
| HTML table and Excel parsing | Reads RONI from a web page and prices from the Pink Sheet workbook | `fetch_climate.py`, `load_prices.py` |
| Temporal aggregation | Daily → monthly (mean, max, min, sum, day counts); weekly → monthly mean | weather, COT |
| Degree days | Heating / cooling degree days, base 18.3 °C | `fetch_weather.py` |
| Threshold day counts | Heat days (max ≥ 35 °C) and dry days (rain < 1 mm) per month | `fetch_weather.py` |
| Climatological anomalies | Monthly value minus its 1991–2020 average for the same calendar month | `fetch_weather.py` |
| ENSO season mapping | Each 3-month season (DJF, JFM, …) assigned to its centre month | `fetch_climate.py` |
| Reshaping | Wide ↔ long tables, one shared `month` key | all scripts |

#### Cleaning (`cleaning.ipynb`)

| Method | What it does |
|---|---|
| Type checks and date parsing | Text dates turned into real dates; column types checked |
| Missing-value audit | Counts and locates gaps; real gaps kept empty (no imputation) |
| Duplicate detection on keys | Exact duplicate rows, and duplicate keys (`month`, or `month` + `region`) |
| Range and consistency checks | No negative prices or positions; positions ≤ open interest; yield = production ÷ area |
| Copied-value detection | Year-on-year change of exactly 0 flags figures carried forward (Ghana 2015–2016) |
| Data-quality flags | FAO's official / imputed / external flags kept for the analysis |
| Incomplete-period removal | Drops a month whose data was not finished (November 2026 COT) |

#### Feature engineering (`analysis/00_prepare.ipynb`)

| Method | What it does |
|---|---|
| Deflation | Every price ÷ US CPI, in October 2026 dollars (real prices) |
| Log-linear interpolation | Fills the single missing CPI month (October 2025) halfway between its neighbours |
| Log returns | 100 × (ln Pₜ − ln Pₜ₋₁), about the % change; used instead of price levels |
| Regional averaging | West Africa series = mean of Daloa and Kumasi anomalies |
| Lag blocks | Weather in four 3-month blocks (1–3 … 10–12 months back): sums for rain, means for temperature |
| Look-ahead protection | ENSO blocks start 2 months back, because ONI is only known after the next month ends |
| Momentum features | Last 1–3 monthly returns and the 12-month return |
| Net positioning | Funds' (long − short) ÷ open interest, and its monthly change |
| Crop-season alignment | FAO years mapped to cocoa seasons per country (checked against ICCO); weather window April → March |
| Growth rates | Log change of production, yield and area harvested |

#### Description (`analysis/01_describe.ipynb`)

| Method | What it does |
|---|---|
| Summary statistics | Mean, range, peaks of the real price and production |
| Rolling windows | 12-month rolling totals and means to show the weather through the monthly noise |
| Index to a base period | All series = 100 in December 1997, on a log scale, to compare % moves |
| Pearson correlation matrix | Pairwise correlations across country-seasons |
| Event shading | El Niño months (ONI ≥ 0.5) shaded on time-series charts |

#### Explain: statistical inference (`analysis/02_explain.ipynb`)

| Method | What it does |
|---|---|
| Ordinary least squares (OLS) | Linear regression of a change on its drivers |
| Fixed effect (country dummy) | Lets the two countries grow at different average rates |
| Distributed-lag model | Drivers enter with delays: lag blocks over 12 months, or single lags 0–12 and 0–24 |
| Autoregressive terms | The price's own last 3 changes as controls |
| HC1 robust standard errors | Valid inference with uneven error variance (annual models) |
| Newey–West (HAC) standard errors | Valid inference with errors correlated over time (monthly models; 6 or 12 lags) |
| 95% confidence intervals, p-values | Size and certainty of each effect |
| Wald / F joint test → Granger causality | Do all weather lags together add information beyond past prices? |
| Linear combinations of coefficients | Cumulative effects and pass-through curves, each with its own confidence interval |
| Group comparison | El Niño vs other seasons |
| Robustness checks | Other samples (with fund positions from 2006; before 2023), RONI instead of ONI, other weather windows, without 2023/24 |

#### Predict: machine learning (`analysis/03_predict.ipynb`)

| Method | What it does |
|---|---|
| Gradient boosting (scikit-learn `GradientBoostingRegressor`) | Many small decision trees, each fitted to the previous ones' errors |
| Huber loss | Squared error for small errors, absolute for large ones, so extreme months pull less |
| Stochastic subsampling and regularisation | Each tree sees 70% of months; depth 2, learning rate 0.03, 200 trees, ≥ 15 months per leaf |
| Seed ensemble | Each forecast = average of 5 models with different random seeds |
| Fixed hyperparameters | Settings chosen before seeing results; no tuning on test years |
| Walk-forward (expanding-window) cross-validation | Train on years before N, test on year N, for N = 2005 … 2026; never shuffled |
| Purge gap | 5 months dropped before each test year for the 6-month target, so targets don't overlap |
| Baseline model | Always predict the training-period average change |
| Error metrics | MAE, RMSE, % improvement over baseline, direction accuracy |
| Diebold–Mariano test | Are two models' forecast errors significantly different? (absolute-error loss, HAC) |
| Grouped permutation importance | Shuffle one group of features and measure how much the error grows (20 repeats per year) |

#### Case study (`analysis/04_case_study.ipynb`)

| Method | What it does |
|---|---|
| Event timeline | One shock followed month by month across weather, ENSO, price, funds and chocolate |
| Model-implied attribution | Sum of coefficient × driver over the episode, compared with the actual change |
| Predicted vs actual | Harvest → price prediction, out-of-sample forecasts and pass-through-implied chocolate prices against what happened |

#### Causal inference (`analysis/05_causal.ipynb`)

| Method | What it does |
|---|---|
| Natural experiment (exogenous weather) | Weather is not caused by prices or harvests, so its effects can be read as causal |
| Reduced-form regression | Harvest and price regressed directly on season weather: the causal effect of the weather itself |
| Placebo (falsification) tests | Future weather must not "explain" today's harvest or price; joint F / Wald tests |
| Instrumental variables, two-stage least squares (2SLS) | Uses only the harvest changes caused by heat and rain to estimate the harvest → price effect |
| First-stage F statistic | Checks instrument strength (rule of thumb: F > 10) |
| LIML (limited-information maximum likelihood) | IV estimator less biased than 2SLS when instruments are weak |
| Anderson–Rubin test and confidence set | Test of the IV effect that stays valid however weak the instruments are |
| Local projections (Jordà) | Month-by-month price response (impulse response, 0–24 months) to an El Niño or heat shock, with Newey–West errors |

#### Tools

Python 3.9 · pandas · NumPy · statsmodels · linearmodels · scikit-learn · matplotlib · requests · openpyxl · lxml · Jupyter / nbconvert · Google Colab. The full package list is in `requirements.txt`.

### Main results

1. **Harvests drive the price.** When Côte d'Ivoire and Ghana together harvest 10% less, the real cocoa price that season is about **13% higher** (95% CI +4% to +21%, p = 0.004). This also holds without the 2023/24 crisis.
2. **Weather reaches the harvest through extremes, not averages.** Total rain and average temperature over the season don't explain production, but **extreme heat** does lower yields (about −3.7% per 10 extra days ≥ 35 °C, p = 0.008).
3. **El Niño is linked to prices more than to measured harvests.** ONI correlates with price changes (0.35) but not with production, and its effect in the regressions is not statistically clear.
4. **Weather does not predict monthly price moves.** Granger tests find no extra information (all p ≥ 0.19), and gradient boosting never beats a simple baseline, with or without weather, at 1- or 6-month horizons.
5. **Only a small part of a cocoa shock reaches chocolate, slowly.** A 10% real cocoa rise lifts real chocolate makers' prices (PPI) by about **0.9%** and shop candy prices (CPI) by about **0.7%** after two years, with nothing in the first ~9 months.
6. **2023/24 was a chain of extremes:** a very wet rainy season, a strong El Niño (ONI 2.0), then a dry, hot harvest season. The harvest fell ~25% and the real price nearly tripled. The harvest explains about half of that rise; our monthly weather measures explain very little of it. Funds were *cutting* their bets on higher prices during the steepest rise.
7. **What is causal.** Because weather is exogenous, **extreme heat causally lowers the harvest** (−3.3% of combined production per 10 extra hot days, p = 0.023), and placebo tests with future weather all pass. Instrumental variables put the **harvest → price** effect at about +15.5% per 10% smaller harvest, the same direction and size as the association, but the instruments are weak (first-stage F ≈ 7, Anderson–Rubin p = 0.22), so that effect is *likely but not proven*. El Niño and heat shocks show no statistically clear price response (local projections).
8. **The dollar matters too, but it does not explain the harvest effect.** Adding the dollar–euro exchange rate (Côte d'Ivoire's CFA franc is pegged to the euro) to the harvest → price regression keeps the harvest effect (**+15.6%** per 10% smaller harvest, p < 0.001; seasons 1999/00 to 2023/24, n = 22) and shows that a **10% stronger dollar** goes with a **~13% lower** real cocoa price (p = 0.02). R² rises from 0.42 to 0.58. See [`06_fx_check`](analysis/06_fx_check.ipynb).

![Smaller harvests, higher prices](analysis/figures/02_harvest_price.png)

![The 2023/24 crisis, month by month](analysis/figures/04_timeline.png)

## Known limitations

- **Single points stand in for whole regions.** A better version would average several points per region, or weight them by production.
- **Prices are nominal** in the data files. The analysis deflates them by US CPI (see `analysis/00_prepare.ipynb`).
- **Prices are monthly averages,** so short weather shocks within a month get smoothed out.
- **Recent ENSO values are provisional.** NOAA revises the latest values for up to two months. In the current build, the CPC RONI table stops at AMJ 2026 (May), so `roni` is NaN for June to October 2026. `oni` stops at ASO (September), so October 2026 is NaN.
- **Seasonality matters.** Weather in the growing season matters far more than in the off-season, so the analysis should account for crop calendars.
- **Natural gas depends on more than weather.** Prices also respond to storage levels, LNG exports and the 2022 Europe shock. Consider controls or a dummy for 2022.
- **Causality is shown only in part.** Weather effects are causal (weather is exogenous), but the harvest → price effect rests on weak instruments (30 seasons, first-stage F ≈ 7), and the cocoa → chocolate pass-through is an association. See `analysis/05_causal.ipynb`.
- **Chocolate prices are US only.** The pass-through results describe US makers' and shop prices; Europe, the largest cocoa-processing market, may differ.

## Sources

- World Bank Pink Sheet: https://www.worldbank.org/commodities
- Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api
- NOAA CPC ONI: https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v6/
- NOAA CPC RONI: https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/v5/
- NASA GISTEMP v4: https://data.giss.nasa.gov/gistemp/
- BLS CPI: https://www.bls.gov/cpi/ and PPI: https://www.bls.gov/ppi/
- CFTC Commitments of Traders: https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
- FAOSTAT Crops and livestock products: https://www.fao.org/faostat/en/#data/QCL
- ICCO Quarterly Bulletin of Cocoa Statistics (used only to check which season each FAO figure belongs to): https://www.icco.org/
