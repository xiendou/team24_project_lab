# Presentation: *Freddo in a Tornado*

Our 5-minute talk for the DSS Project Labs 2026/27 showcase. It asks why chocolate (a Freddo bar) has become so expensive, and answers with the results of this project.

| File | What it is |
|---|---|
| [`Freddo_in_a_Tornado.pdf`](Freddo_in_a_Tornado.pdf) | The slides: 27 in the talk, then an appendix (slides 28–31: data, model, checks, limitations) |
| [`Freddo_in_a_Tornado.pptx`](Freddo_in_a_Tornado.pptx) | The same deck, editable, with our speaker notes |
| [`charts/`](charts/) | The scripts for the charts we made for the slides, and their output |

## Where each chart comes from

Every number on the slides comes from the notebooks in [`analysis/`](../../analysis/). The main [README](../../README.md#where-the-presentations-numbers-come-from) maps each result to its notebook.

| Slide | Chart | Made by |
|---|---|---|
| 11 · 2023/24 cocoa season | Cocoa production by season | [`01_describe`](../../analysis/01_describe.ipynb) → `analysis/figures/01_production.png` |
| 14 · Effects of heat, drought and El Niño | Production against the season before | [`charts/finding1_pairs.py`](charts/finding1_pairs.py), from `data/analysis/cocoa_annual.csv` (same groups as [`08_event_seasons`](../../analysis/08_event_seasons.ipynb)) |
| 20 · 13% | Harvest change against real price change, one dot per season | [`02_explain`](../../analysis/02_explain.ipynb) → `analysis/figures/02_harvest_price.png` |
| 21 · Lagged predictive power of weather | Forecast error, next month and next season | [`charts/finding3_both.py`](charts/finding3_both.py), from the results of [`03_predict`](../../analysis/03_predict.ipynb) and [`07_season_forecast`](../../analysis/07_season_forecast.ipynb) |
| 23 · Chocolate prices | Chocolate prices after a 10% rise in the cocoa price | [`02_explain`](../../analysis/02_explain.ipynb) → `analysis/figures/02_link3_passthrough.png` |
| 26 · 2026: the strongest El Niño since 1950 | El Niño index, April to March, 2026/27 and past strong El Niños | [`charts/el_nino_2026.py`](charts/el_nino_2026.py), from NOAA's ONI in `data/` |

The other slides use pictures rather than our data: our own photos from a shop (slides 3–4), the Freddo Index website (slide 5), a Google search (slide 6), pictures whose sources are named on slides 8–10, and news headlines about the 2026 El Niño (slide 25).

To redraw a chart, run its script with the project's Python environment from any folder, for example `python docs/presentation/charts/el_nino_2026.py`. The PNG is saved next to the script.
