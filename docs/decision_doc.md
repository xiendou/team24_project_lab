# Decision log

The main choices Team 24 makes during the project, and why. Technical details of the data are in the [README](../README.md).

To add a decision, copy the template at the bottom and give it the next number. If a decision changes, don't delete it: mark it *Superseded by D-xx* and add the new one.

| # | Decision | Status | Date |
|---|---|---|---|
| D-01 | Research question and scope | Accepted | 2026-11-22 |
| D-02 | Which commodities to study | Accepted | 2026-11-22 |
| D-03 | Which data sources to use | Accepted | 2026-11-22 |
| D-04 | How to measure regional weather | Accepted | 2026-11-22 |
| D-05 | How to measure climate change | Accepted | 2026-11-22 |
| D-06 | Split the work into three stages | Accepted | 2026-11-22 |
| D-07 | Focus on cocoa, Côte d'Ivoire and Ghana | Accepted | 2026-11-23 |
| D-08 | Separate tables, kept close to the source | Accepted | 2026-11-23 |
| D-09 | Extra data for the cocoa chain | Accepted | 2026-11-24 |
| D-10 | Analysis design: explain and predict | Accepted | 2026-12-01 |
| D-11 | Analysis data choices | Accepted | 2026-12-01 |
| D-12 | Causal inference: weather as a natural experiment | Accepted | 2026-12-06 |
| D-13 | Exchange rates (dataset 9) and the dollar check | Accepted | 2026-12-11 |
| D-14 | Season-level price forecast | Accepted | 2026-12-12 |
| D-15 | Extreme-weather seasons in the raw data | Accepted | 2026-12-12 |
| D-16 | Update El Niño (ONI) to October 2026 | Accepted | 2026-12-12 |

---

## D-01. Research question and scope

- **Decision:** Study how weather and climate change affect commodity prices, using monthly data from January 1990 to October 2026.
- **Why:** Monthly is the finest frequency the free price data offers, and all the climate indices are monthly. 36+ years covers many El Niño / La Niña cycles and the recent warming.
- **Alternatives considered:** Daily or weekly data (would need paid price data). Annual data (too few observations; seasonal effects are lost).

## D-02. Which commodities to study

- **Decision:** Maize, US wheat, soybeans, arabica coffee, cocoa, sugar, and US and European natural gas. Brent crude oil is a control, not an outcome.
- **Why:**
  - The crops depend heavily on weather, and each comes from a few main producing regions.
  - Natural gas is driven by heating and cooling demand, which tests a different channel: demand rather than supply.
  - Brent captures general energy and economic moves that affect all commodities.
- **Alternatives considered:** Rice, palm oil, cotton, robusta coffee (possible extensions). Metals (little link to weather).

## D-03. Which data sources to use

- **Decision:**
  - prices from the World Bank Pink Sheet;
  - weather from ERA5 reanalysis (via Open-Meteo);
  - El Niño indices from NOAA;
  - global temperature from NASA GISTEMP.
- **Why:** All free, public and widely used in research, with long monthly histories and no gaps.
- **Alternatives considered:** Futures prices (paid, harder to work with). Weather station records (gaps, station changes).

## D-04. How to measure regional weather

- **Decision:** One representative point for each of 10 key regions:
  - the main producing areas for each crop (US Corn Belt, Kansas, Ukraine, Russia, Brazil, Ivory Coast, Ghana);
  - two big gas-demand cities (Chicago, New York).
- **Why:** Simple and transparent for a first version, and covers the regions that move world prices most.
- **Alternatives considered:** Country averages, or averages weighted by crop production (more accurate, much more work; can be a later improvement).

## D-05. How to measure climate change

- **Decision:** Two kinds of climate variable:
  - **ENSO** (El Niño / La Niña), the main year-to-year climate swing. We keep both of NOAA's indices: ONI and the newer RONI.
  - **The global temperature anomaly,** for the long-run warming trend.
- **Why:** ENSO shifts weather across the tropics and the Americas at the same time, so it can move several commodities at once. The global temperature captures slow change rather than short shocks. RONI has been NOAA's official ENSO index since 2026, and ONI is what most past studies used.
- **Alternatives considered:** Only local weather, with no global indices (misses the "climate change" part of the question).

## D-06. Split the work into three stages

- **Decision:** Data collection → cleaning → analysis, each with its own owners. Each stage hands over files and documents what it did.
- **Why:** Clear handovers and ownership. Each stage can start once the previous one is ready, and every change to the data is made in one known place.
- **Note:** The data collection stage gathers and reshapes the data but does not clean it (no adjusting, filling gaps or transforming), so that every cleaning choice is made, and recorded, by the cleaning stage.

## D-07. Focus on cocoa, Côte d'Ivoire and Ghana

- **Decision:** The main analysis is on cocoa. Its producing regions are Côte d'Ivoire and Ghana, using the existing single weather point in each (Daloa and Kumasi). The other commodities and regions stay in the data for comparison.
- **Why:** The two countries grow about 60% of the world's cocoa, so their weather moves the world price. Cocoa also had a clear recent weather-driven shock (2023–24), and a chain we can follow down to chocolate prices.
- **Alternatives considered:** Studying all commodities equally (too broad). Several weather points per country, weighted by production (more work, and it creates new derived data; see D-08).

## D-08. Separate tables, kept close to the source

- **Decision:** Each pre-processed file covers one thing and stays as close to the source as possible. There is no joined panel file, and no new calculated columns (e.g. net positions) are added in data collection.
- **Why:** Each row of a table means one distinct thing, and every derived number is made, and recorded, in a later stage. Tables can still be joined by `month` (or `year`) when needed.
- **Alternatives considered:** One wide panel with everything joined by month (`panel_monthly.csv`, removed).

## D-09. Extra data for the cocoa chain

- **Decision:** Add four datasets:
  - US CPI all items (BLS), to remove general inflation;
  - US CPI candy and chewing gum and US PPI chocolate products (BLS), to follow a cocoa shock to chocolate prices;
  - CFTC Commitments of Traders for cocoa futures, to see how investors position around weather events;
  - FAOSTAT cocoa production for Côte d'Ivoire and Ghana, the step between weather and price.
- **Why:** Together they cover the chain weather → harvest → cocoa price → chocolate prices, plus the market's reaction.
- **Alternatives considered:** ICCO supply/demand data and cocoa grindings (paid). Farmgate prices (set by governments, say little about weather).

## D-10. Analysis design: explain and predict

- **Decision:** Two views on the same data, following the chain weather → harvest → cocoa price → chocolate prices (see the [analysis plan](analysis_plan.md)):
  - **Explain:** regressions with time lags at each link, with robust (HC1) or Newey-West (HAC) standard errors and Granger-style joint tests.
  - **Predict:** gradient boosting with and without weather, checked by walk-forward time-series cross-validation (train on years before N, test on year N) against an "average change" baseline.
  - A case study of the 2023/24 crisis ties the two together.
- **Why:** Regression gives the size, direction and delay of each effect. Prediction on unseen data is a stricter test that the weather information is real. If the two agree, the conclusion is stronger.
- **Alternatives considered:** Machine learning only (hard to explain, overfits ~430 months). Reinforcement learning (for decision-making agents, not for this question).

## D-11. Analysis data choices

- **Decision:**
  - **Real prices:** every price is divided by US CPI (all items), in October 2026 dollars. CPI's single missing month (October 2025, US shutdown) is filled halfway between its neighbours on a log scale. No other gap is filled.
  - **Changes, not levels:** the analysis studies monthly (or seasonal) log changes × 100.
  - **One West Africa weather series:** the average of Daloa and Kumasi (their anomalies correlate 0.54 for rain and 0.76 for temperature).
  - **Lags in 3-month blocks** covering the past 12 months, instead of 12 single lags, to keep the number of features small.
  - **ENSO lags start 2 months back,** because each ONI value is a 3-month average only known after the following month ends.
  - **Seasons, not FAO years.** FAO's year Y is the season Y/Y+1 for Côte d'Ivoire but Y−1/Y for Ghana (checked against ICCO's season figures). The annual table is keyed by season, and the crop of season S/S+1 is matched with weather from April S to March S+1.
  - **Ghana 2014/15 to 2016/17 growth left out** of the harvest regressions (FAO copied the 2014 figure forward).
  - **Gradient boosting settings fixed before seeing any result** (depth 2, learning rate 0.03, 200 trees, ≥ 15 months per leaf, 70% subsampling, Huber loss, 5 seeds). No tuning, so the test years stay unseen.
- **Why:** Each choice avoids a specific error: inflation or long trends making unrelated series look linked, matching a harvest with the wrong year's weather, using information not yet available at forecast time, or overfitting a small sample.
- **Alternatives considered:** Production-weighted weather (more work, little gain with two correlated points). Tuning the model on the test years (would overstate accuracy).

## D-12. Causal inference: weather as a natural experiment

- **Decision:** Add a causal-inference stage (`analysis/05_causal.ipynb`) that treats weather in the cocoa belt as exogenous:
  - **reduced form:** harvest and price regressed directly on season weather;
  - **placebo tests:** future weather must show no effect;
  - **instrumental variables** for the harvest → price effect: heat days and rain as instruments (ONI only as a check, since El Niño also changes other producers' weather), estimated by 2SLS and LIML, with the first-stage F and the weak-instrument-robust Anderson–Rubin test reported;
  - **local projections** for the price response to El Niño and heat shocks.
- **Why:** The earlier regressions show associations. Weather is not caused by prices, harvests or anything in the economy, so it removes reverse causality and confounding through the weather. Reporting the first-stage F and Anderson–Rubin test keeps us honest when the instruments are weak.
- **Result:** Extreme heat causally lowers the harvest. The harvest → price effect is consistent with causality (2SLS ≈ +15.5% per 10% smaller harvest) but not statistically confirmed, because the instruments are weak (F ≈ 7, AR p = 0.22). No clear causal price response to El Niño or heat shocks.
- **Alternatives considered:** Difference-in-differences or synthetic control (no untreated comparison market). Vector autoregressions (more assumptions, same data limits). Claiming causality from OLS alone (would overstate the evidence).

## D-13. Exchange rates (dataset 9) and the dollar check

- **Decision:** Add the Federal Reserve's monthly exchange rates (dataset 9: Brazilian real, euro and Indian rupee per US dollar) and re-run the harvest → price regression with the dollar–euro rate added (`analysis/06_fx_check.ipynb`):
  - **FX variable:** % change in the season average of euros per dollar (October to September); positive means a stronger dollar.
  - **Sample:** seasons 1999/00 to 2023/24 (the euro starts in 1999), with Ghana 2014/15 to 2016/17 left out as in D-11; n = 22. Robust (HC1) standard errors.
- **Why:** Cocoa is priced in US dollars, and Côte d'Ivoire's CFA franc is pegged to the euro. A move in the dollar could change the cocoa price on its own, with no weather or harvest involved. If the harvest effect stays with the dollar in the model, it is not a currency effect.
- **Result:** The harvest effect stays: **+15.6%** per 10% smaller harvest (p < 0.001), against +14.4% without the dollar on the same seasons (+11.2% without 2023/24, p = 0.004). A 10% stronger dollar goes with a **~13% lower** real cocoa price (p = 0.02). R² rises from 0.42 to 0.58.
- **Alternatives considered:** Leaving the dollar out (the harvest → price link could then be a currency effect).

## D-14. Season-level price forecast

- **Decision:** Add a forecast of each season's price (`analysis/07_season_forecast.ipynb`):
  - **Target:** the change in the average real cocoa price of season *S* (October *S* to September *S+1*) on season *S−1*, log × 100, the same measure as Link 2.
  - **Weather, two versions:** only what is known on 1 October (April–September rain and days ≥ 35 °C, ONI for April–July), and the whole season's weather (April *S* to March *S+1*) as if known in advance, to give weather its best chance.
  - **Models, fixed before looking at results:** baseline (the average change of the training seasons); OLS on heat days, rain and ONI (with one-input versions as checks); and, as a reference only, OLS on the actual harvest change.
  - **Walk-forward:** each season is forecast from earlier seasons only, starting after 10 training seasons. Every model uses the same 30 seasons, so the test seasons are 2001/02 to 2023/24 (20). Errors are compared with the Diebold–Mariano test (Harvey–Leybourne–Newbold small-sample correction).
- **Why:** Section 3 tested monthly horizons (1 and 6 months). Weather works through the season's harvest, so the natural horizon for a weather forecast is the whole season. Three inputs only, because there are few seasons.
- **Result:** No weather model beats the baseline. The 3-input model misses by 19.0 percentage points on average against 16.3 for the baseline (p = 0.18), even with the whole season's weather. Knowing the actual harvest helps only about 4% (15.6, p = 0.73). With 20 test seasons a modest gain cannot be ruled out.
- **Alternatives considered:** More weather inputs (too many for about 30 seasons). Choosing the model after seeing the test seasons (would overstate accuracy; see D-11).

## D-15. Extreme-weather seasons in the raw data

- **Decision:** Add a view of Link 1 without a fitted line (`analysis/08_event_seasons.ipynb`):
  - **Seasons:** the same 65 country-seasons as Link 1; each season's production with the season before = 100.
  - **Events** (weather from April *S* to March *S+1*): extreme heat (20 or more days ≥ 35 °C, roughly the hottest quarter of seasons), dry season (rain 150 mm or more below the 1991–2020 normal), El Niño (mean ONI ≥ 0.5).
  - **Tests:** event seasons against the all-season average (one-sample t-test) and against all other seasons (Welch t-test); then one regression with all three events, a country effect, a linear trend and last season's change (rebounds after bad seasons).
  - **2026/27:** the season's harvest is not published yet (FAOSTAT ends in 2024), so it is shown separately, with a scenario that chains two estimates: past strong El Niño seasons had about 24 more hot days than an average season, which by D-12's heat effect means a harvest about 8% lower (95% CI −15% to −1%) and, by Link 2, a real cocoa price about 10% higher. A scenario, not a forecast.
- **Why:** The straight-line regressions average over all seasons. Sorting the seasons by their weather shows what happened in the seasons that matter, in plain numbers, and explains why a straight-line rain term finds nothing.
- **Result:** Against the season before, production falls 4% in extreme-heat seasons and 7% in dry seasons, and rises 4% in El Niño seasons; the average season grows 3%. Dry seasons end about 10% below a typical season (p = 0.007; about −12% with the controls). Extreme-heat seasons end about 7% below (p = 0.08; −6%, p = 0.17 with the controls), so the firm evidence for heat stays the hot-days regression in D-12. El Niño seasons look typical, but El Niño works through the weather that follows: a higher index in October–December goes with more hot days in January–March (r = 0.45, p = 0.006) and a drier December–February (r = −0.39, p = 0.02), so its effect on the harvest is indirect, through heat. Very wet seasons are poor too: extremes matter, averages don't.
- **Alternatives considered:** Only the straight-line regressions (they miss that both rain extremes lower the harvest).

## D-16. Update El Niño (ONI) to October 2026

- **Decision:** Re-download NOAA's ONI file only (12 December 2026), rebuild the climate tables with the same code, and re-run the notebooks. All other datasets keep their earlier downloads (RONI, used only as a robustness check, still ends in May 2026).
- **Why:** ONI ended in September 2026, one month before the other monthly data (D-01). The new file adds October 2026, **2.73**, the highest value since records began in 1950 (previous peak 2.59, December 2015), which matters for the 2026/27 season (D-15). No other source had data that would change a result: FAOSTAT harvests end in 2024.
- **Result:** NOAA revised September 2026 from 2.46 to 2.51. El Niño months rise from 115 to 116, and the local-projection price response to El Niño moves slightly (0–1 months: −1.47 → −1.52, p = 0.65). Every other result is unchanged. The last two ONI values are provisional: NOAA revises them for about two months.
- **Alternatives considered:** Keeping the November download (would miss the record value). Re-downloading every source (no new harvest data; the other monthly series already reached October 2026).

## Template

```markdown
## D-xx. <short title>

- **Status:** Proposed | Accepted | Superseded by D-yy (YYYY-MM-DD)
- **Decision:** What we decided.
- **Why:** The reasons.
- **Alternatives considered:** What else we looked at.
```
