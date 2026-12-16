# Analysis plan

How Team 24 will answer the research question once the data is cleaned. The data itself is described in the [README](../README.md), and the choices behind it are in the [decision log](decision_doc.md).

**Status:** done (1 December 2026; sections 5–8 added by 12 December 2026). Results are in the notebooks in `analysis/` and summarised in the [README](../README.md#3-analysis). Changes made along the way are listed at the end.

**Research question:** How do weather and climate in Côte d'Ivoire and Ghana affect the price of cocoa, and how much of that reaches chocolate prices?

**The chain we follow:**

```
weather / climate ──▶ harvest ──▶ cocoa price ──▶ chocolate prices
       (link 1)          (link 2)          (link 3)
```

**Two views on the same data:**

| | Explain | Predict |
|---|---|---|
| Question | *How much* does weather move the price, and with what delay? | Does weather *help forecast* the price? |
| Method | Regression with time lags | Gradient boosting |
| Checked with | Confidence intervals, p-values, Granger test | Time-series cross-validation against a baseline |

If both views point the same way, the conclusion is much stronger.

---

## Before we start

- [x] **Fix the weather cleaning.** `drop_duplicates("month")` removes every Ghana row, because `weather_monthly` has one row per region per month. Check `duplicated(["month", "region"])` instead.
- [x] **Clean the three cocoa tables:** `price_indices_monthly.csv`, `cot_cocoa_monthly.csv`, `cocoa_production_annual.csv`.
- [x] **Save the cleaned tables** to `data/cleaned/`, so the analysis can load them without re-running the cleaning notebook.

## Structure

```
cleaned data
     │
     ▼
0. Prepare ──▶ 1. Describe
     │
     ├──▶ 2. Explain ──┐
     ├──▶ 3. Predict ──┴──▶ 4. Case study 2023–24 ──▶ Conclusions
     │
     └──▶ added later:  5. Causal inference      6. Dollar check
                        7. Season forecast       8. Extreme-weather seasons
```

One notebook per section; the conclusions are written up in the [README](../README.md#main-results) and the presentation:

```
analysis/
├── 00_prepare.ipynb
├── 01_describe.ipynb
├── 02_explain.ipynb
├── 03_predict.ipynb
├── 04_case_study.ipynb
├── 05_causal.ipynb
├── 06_fx_check.ipynb
├── 07_season_forecast.ipynb
└── 08_event_seasons.ipynb
```

Every section loads the tables written by `00_prepare`, so all results use exactly the same data. Section 6 also reads the exchange rates from `data/pre_processed/fx_monthly.csv`.

---

## 0. Prepare

**Goal:** one shared monthly table and one shared annual table.

- **Join by month:** real cocoa price, Daloa and Kumasi weather (side by side, e.g. `precip_anom_civ`, `precip_anom_gha`), ONI, RONI, GISTEMP, CPI and PPI, COT positions, and Brent as a control.
- **Adjust for inflation:** divide cocoa, PPI chocolate, CPI candy and Brent by `cpi_all`.
- **Target variable:** the monthly % change (log difference) of the real cocoa price.
- **Lagged features:** weather and climate variables shifted by 1 to 12 months (e.g. `oni_lag6`).
- **COT feature:** managed-money net position as a share of open interest, calculated here.
- **Annual table:** production and yield per country, plus weather averaged over the growing season before each harvest (e.g. the April–September rainy months before the October–March main crop). The exact months are agreed and written down here.
- **Gaps:** don't fill them. A model that needs `cpi_candy` starts in 1998; one that needs COT starts in mid-2006.

**Output:** `data/analysis/cocoa_monthly.csv` and `data/analysis/cocoa_annual.csv`, plus a short list of every column.

## 1. Describe

**Goal:** show what happened before any modelling.

| Chart | Question |
|---|---|
| Real cocoa price 1990–2026, El Niño months shaded | Do price spikes follow El Niño? |
| Production by country (bars) | When did harvests fall? |
| Rain and temperature anomalies, Daloa and Kumasi | When were the weather shocks? |
| Cocoa, PPI chocolate and CPI candy, all set to 100 in the same month | How far behind do chocolate prices move? |
| Correlation heatmap | Which variables move together? |

## 2. Explain: regression with time lags

**Goal:** the size, direction and delay of each effect. The same kind of model is used at all three links.

| Link | Y | X | Data |
|---|---|---|---|
| 1. Weather → harvest | yield per country | growing-season rain and temperature anomalies, ONI | annual, 1990–2024 |
| 2. Weather → price | real cocoa % change | weather and ENSO, lags 1–12; controls: Brent, fund net position | monthly |
| 3. Cocoa → chocolate | real PPI chocolate % change, real CPI candy % change | real cocoa % change, lags 0–12 | monthly |

- **Granger causality test** on link 2: do the weather lags explain the price better than past prices alone?
- **Robustness checks:** with and without the COT control (with it, the sample starts in 2006); ONI vs RONI.
- **Output:** a coefficient table and a chart of the effect at each lag for each link. Write results as plain sentences, e.g. "an El Niño month is followed by a +X% real cocoa price change after 6 months".

## 3. Predict: gradient boosting

**Goal:** check whether weather contains real information about future prices.

- **Target:** next month's real cocoa % change.
- **Models compared:**
  1. Baseline: always predict the average change.
  2. Gradient boosting **without** weather (past prices, Brent, COT).
  3. Gradient boosting **with** weather and ENSO.
- **Time-series cross-validation:** train on all months up to year N, test on year N+1, then move one year forward. Never shuffle.
- **Keep the model small:** shallow trees, few rounds, strong regularisation. We only have a few hundred months.
- **Output:** the forecast error (MAE) of each model, and the feature importance of model 3.
- **Read it as:** if model 3 beats model 2, weather helps forecast cocoa prices. If neither beats the baseline, say so; that is a valid result too.

## 4. Case study: 2023–24

**Goal:** follow one real shock through the whole chain, month by month.

```
2023 El Niño → dry / hot months in Côte d'Ivoire and Ghana → harvest falls
→ cocoa price roughly ×4 → fund positions → PPI chocolate ↑ → CPI candy ↑
```

Check how much of this sections 2 and 3 explain, and what they miss (e.g. crop disease, ageing trees, speculation).

## 5. Causal inference (added after sections 0–4)

**Goal:** say which associations from sections 2–4 are causal effects, and how strongly. Weather in the cocoa belt is not caused by prices or harvests, so it works as a natural experiment.

| Method | Question | Key assumption |
|---|---|---|
| Reduced form | Causal effect of season weather on the harvest and on the price | Weather is exogenous |
| Placebo tests | Future weather (season S+2; next 12 months) must not explain today's harvest or price | Same |
| Instrumental variables: 2SLS, LIML, Anderson–Rubin | Causal effect of the harvest on the price, using only weather-driven harvest changes (heat and rain as instruments) | Weather affects the price only through the harvest; first-stage F > 10 |
| Local projections | Month-by-month price response (0–24 months) to an El Niño or heat shock | ENSO and local heat are exogenous |

**Output:** `analysis/05_causal.ipynb`, figures `05_*.png`, tables `analysis/results/causal_*.csv`, and a table of what is causal, likely or only an association.

## 6. Dollar check (added later)

**Goal:** check that the harvest → price link from section 2 is not a currency effect. Cocoa is priced in US dollars, and Côte d'Ivoire's CFA franc is pegged to the euro.

- Add the season-average change in euros per dollar (dataset 9) to the harvest → price regression. Seasons 1999/00 to 2023/24, because the euro starts in 1999.

**Output:** `analysis/06_fx_check.ipynb`. Recorded as D-13.

## 7. Season forecast (added later)

**Goal:** section 3 at the horizon where weather should matter most: does weather help forecast the change in a **season's** average real cocoa price?

- Weather known on 1 October, and the whole season's weather as if known in advance.
- Baseline (average of past changes) vs a heat + rain + ONI regression, with "harvest known" as a reference. Walk-forward from 10 training seasons; Diebold–Mariano test.

**Output:** `analysis/07_season_forecast.ipynb`, figure `07_season_forecast.png`, table `analysis/results/predict_season.csv`. Recorded as D-14.

## 8. Extreme-weather seasons (added later)

**Goal:** Link 1 in the raw data, without a fitted line: how did the harvest change in seasons with extreme heat, a dry season or El Niño, compared with a typical season?

- Production with the season before = 100; t-tests against the average and against other seasons; a regression with controls (country, trend, last season's change).
- Whether El Niño brings the heat and dryness that follow it (correlations with a lag of a few months).
- The 2026/27 El Niño shown separately, with a harvest and price scenario (its harvest is not published yet).

**Output:** `analysis/08_event_seasons.ipynb`, figures `08_*.png`, tables `analysis/results/event_seasons*.csv`, `el_nino_weather.csv` and `el_nino_2026_scenario.csv`. Recorded as D-15.

## Conclusions

- The answer to the research question, with numbers from section 2.
- Whether section 3 supports it.
- Limitations:
  - One weather point stands in for each country.
  - Small samples: 35 years of harvests, and COT only from 2006.
  - Correlation is not causation.
  - Testing many lags produces some false positives.

Written up in the [README](../README.md#main-results) and the presentation.

---

## Order of work

1. Cleaning fixes (see *Before we start*)
2. 0. Prepare: everything else needs it
3. 1. Describe, 2. Explain, 3. Predict
4. 4. Case study: uses the results of 2 and 3
5. Conclusions (first version)
6. Added later: 5. Causal inference, 6. Dollar check and 8. Extreme-weather seasons build on 2; 7. Season forecast builds on 3
7. Conclusions updated with sections 5–8

## How we work

- Pull before you start, and push small and often.
- Any choice that changes the results (lags, growing-season months, model settings) goes into the decision log.

## Changes from the original plan

Made during the analysis, each for a reason that appeared in the data. All are recorded in the decision log (D-11 to D-16).

- **Lag blocks instead of single lags.** Weather and ENSO enter as four 3-month blocks covering the past year, not 12 single lags, to keep the number of features small.
- **ENSO lags start at 2 months,** because ONI is only known after the following month.
- **Seasons instead of FAO years.** FAO's "year" means a different season for Côte d'Ivoire and Ghana, so the annual table is keyed by season (`2023/24`).
- **Extra check in section 2: harvest → price.** The monthly weather → price regression found nothing, so the middle of the chain was also tested on the annual table. It gave the clearest result.
- **Extra check in section 3: a 6-month horizon,** because weather works through the season's harvest, which a one-month forecast might miss. Fund positions get their own shorter comparison (from 2006).
- **Added section 5: causal inference** (December 2026), to address "correlation is not causation" directly: reduced form, placebo tests, instrumental variables and local projections. Recorded as D-12.
- **Added section 6: dollar check,** with a ninth dataset (Federal Reserve exchange rates), because cocoa is priced in dollars. Recorded as D-13.
- **Added section 7: season forecast,** because weather works through the season's harvest, which monthly forecasts might miss. Recorded as D-14.
- **Added section 8: extreme-weather seasons,** because the straight-line regressions found little for rain while dry seasons were clearly worse. Recorded as D-15.
- **El Niño data updated to October 2026** (12 December 2026), adding the record 2.73. Recorded as D-16.
