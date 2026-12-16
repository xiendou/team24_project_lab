# Finding 1 against a typical season, from the raw project data (FAO production, 65 country-seasons of Link 1).
# Each country-season: season before = 100. Benchmark bar = a typical season (the average of all 65) = 100;
# bar 2 = the average event season on that scale. p: is the group's mean change different from the all-season mean?
import pandas as pd, numpy as np, matplotlib
from scipy import stats
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]  # repo root (this file is in docs/presentation/charts/)
OUT = Path(__file__).with_suffix(".png")  # the chart is saved next to this script
a = pd.read_csv(ROOT / "data/analysis/cocoa_annual.csv")
d = a[~a.growth_unreliable].dropna(subset=["prod_growth_pct", "precip_anom_mm"]).copy()
d["idx"] = 100 * np.exp(d.prod_growth_pct / 100)
allm = pd.Series(True, index=d.index)
groups = [("Extreme heat", "20+ days at 35 °C", d.heat_days >= 20),
          ("Dry season", "150+ mm less rain", d.precip_anom_mm <= -150),
          ("El Niño", "ONI ≥ 0.5", d.oni >= 0.5)]
typical = d.idx.mean()
INK, MUTED, BEFORE, RED, GREY2 = "#1a1a1a", "#595959", "#d9d9d9", "#c8553d", "#8c8c8c"
plt.rcParams.update({"font.family": "Arial"})
fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=220)
w = 0.38
for i, (name, sub, m) in enumerate(groups):
    v = 100 * d[m].idx.mean() / typical; p = stats.ttest_1samp(d[m].prod_growth_pct, d.prod_growth_pct.mean()).pvalue
    print(name, len(d[m]), round(v, 1), round(p, 3))
    hit = name in ("Extreme heat", "Dry season")
    ax.bar(i - w / 2 - 0.01, 100, width=w, color=BEFORE, zorder=2)
    ax.bar(i + w / 2 + 0.01, v, width=w, color=RED if hit else GREY2, zorder=2)
    ax.text(i + w / 2 + 0.01, v + 2, f"{v - 100:+.0f}%".replace("-", "−"), ha="center", va="bottom",
            fontsize=17, fontweight="bold", color=INK)
ax.set_xticks(range(3))
ax.set_xticklabels([f"{g[0]}\n" for g in groups], fontsize=13.5, color=INK)
for i, g in enumerate(groups):
    ax.text(i, -0.115, g[1], transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=10.5, color=MUTED)
ax.tick_params(axis="x", length=0, pad=6)
ax.set_ylim(0, 122); ax.set_yticks([0, 50, 100]); ax.set_yticklabels(["0", "50", "100"], color=MUTED, fontsize=11)
ax.tick_params(axis="y", length=0)
ax.yaxis.grid(True, color="#e6e6e6", lw=0.8, zorder=0)
for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color(INK)
ax.legend(handles=[Patch(color=BEFORE, label="Typical season (= 100)"), Patch(color=GREY2, label="Seasons with the event")],
          loc="upper right", bbox_to_anchor=(1.0, 1.13), ncol=2, frameon=False, fontsize=11, handlelength=1.1)
fig.text(0.02, 0.955, "Cocoa production", fontsize=17, fontweight="bold", color=INK, ha="left", va="center")
fig.tight_layout(rect=(0, 0, 1, 0.88))
p = str(OUT)
fig.savefig(p, facecolor="white")
from PIL import Image; Image.open(p).convert("RGB").save(p)
