# Finding 3, both horizons, from the project's results:
# next month: analysis/results/predict_scores.csv (03_predict); next season: analysis/results/predict_season.csv (07_season_forecast)
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]  # repo root (this file is in docs/presentation/charts/)
OUT = Path(__file__).with_suffix(".png")  # the chart is saved next to this script
R = str(ROOT / "analysis/results") + "/"
m = pd.read_csv(R + "predict_scores.csv"); m = m[m["sample"] == "All test months 2005-2026"].set_index("model")["MAE"]
s = pd.read_csv(R + "predict_season.csv"); s = s[s["setup"] == "Whole-season weather, as if known in advance"].set_index("model")["MAE"]
panels = [("Next month", "2005–2026", [m["baseline"], m["GB with weather"]]),
          ("Next season", "2001/02–2023/24", [s["Baseline (predict the average)"], s["Weather: heat + rain + ONI"]])]
print(panels)
INK, MUTED, GREY, RED = "#1a1a1a", "#595959", "#8c8c8c", "#c8553d"
plt.rcParams.update({"font.family": "Arial"})
fig, axes = plt.subplots(1, 2, figsize=(6.4, 4.0), dpi=220)
for ax, (title, years, vals) in zip(axes, panels):
    ax.bar([0, 1], vals, width=0.62, color=[GREY, RED], zorder=2)
    for x, v in zip([0, 1], vals):
        ax.text(x, v * 1.03, f"{v:.1f}", ha="center", va="bottom", fontsize=22, fontweight="bold", color=INK)
    ax.set_ylim(0, max(vals) * 1.3); ax.set_yticks([])
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Average of\npast changes", "Model with\nweather"], fontsize=13, color=INK)
    ax.tick_params(axis="x", length=0, pad=6)
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(INK)
    ax.set_title(f"{title}\n", fontsize=17, fontweight="bold", color=INK, pad=2)
    ax.text(0.5, 1.02, f"tested on {years}", transform=ax.transAxes, ha="center", va="bottom", fontsize=11.5, color=MUTED)
fig.tight_layout(rect=(0, 0, 1, 0.86), w_pad=3)
fig.text(0.03, 0.955, "Average forecast error, real cocoa price change", fontsize=16, fontweight="bold", color=INK, ha="left", va="center")
fig.text(0.03, 0.895, "% points · lower is better", fontsize=12.5, color=MUTED, ha="left", va="center")
p = str(OUT)
fig.savefig(p, facecolor="white")
from PIL import Image; Image.open(p).convert("RGB").save(p)
