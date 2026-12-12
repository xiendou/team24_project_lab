# 2026/27 El Niño vs the past strong El Niño seasons: monthly ONI, April to March (NOAA CPC, data/analysis/cocoa_monthly.csv).
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]  # repo root (this file is in docs/presentation/charts/)
OUT = Path(__file__).with_suffix(".png")  # the chart is saved next to this script
m = pd.read_csv(f"{ROOT}/data/analysis/cocoa_monthly.csv", parse_dates=["month"]).set_index("month")
raw = pd.read_csv(f"{ROOT}/data/raw/climate/oni.ascii.txt", sep=r"\s+")
before = raw[raw.YR < 2026]
prev = before.loc[before.ANOM.idxmax()]  # previous record: 2.59, NDJ 2015
INK, MUTED, RED = "#1a1a1a", "#595959", "#c8553d"
plt.rcParams.update({"font.family": "Arial"})
fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=220)
months = ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"]
for start, col, lab_dy in [(1997, "#b3b3b3", 0.0), (2015, "#8c8c8c", 0.0), (2023, "#4d4d4d", 0.0), (2026, RED, 0)]:
    y = m.loc[f"{start}-04":f"{start + 1}-03", "oni"].dropna()
    ax.plot(range(len(y)), y.values, color=col, lw=3.4 if start == 2026 else 2.0, zorder=3 if start == 2026 else 2,
            solid_capstyle="round")
    if start == 2026:
        ax.scatter([len(y) - 1], [y.iloc[-1]], s=55, color=RED, zorder=4)
        ax.text(len(y) - 1, y.iloc[-1] + 0.2, f"{y.index[-1]:%b %Y}: {y.iloc[-1]:.2f}", color=INK, fontsize=15, fontweight="bold", ha="center", va="bottom")
    else:
        ax.text(11.25, y.iloc[-1], f"{start}/{str(start + 1)[-2:]}", color=MUTED, fontsize=12, va="center")
ax.axhline(prev.ANOM, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=1)
ax.text(0, prev.ANOM + 0.07, f"Previous record: {prev.ANOM} ({prev.YR})", color=MUTED, fontsize=11, ha="left")
ax.set_xticks(range(12), months, fontsize=11, color=MUTED)
ax.set_xlim(-0.3, 12.6); ax.set_ylim(0, 3.25)
ax.set_yticks([0, 0.5, 1, 1.5, 2, 2.5]); ax.tick_params(axis="y", labelsize=11, colors=MUTED, length=0)
ax.tick_params(axis="x", length=0)
ax.set_ylabel("El Niño index (ONI)", fontsize=12, color=MUTED)
ax.yaxis.grid(True, color="#e6e6e6", lw=0.8, zorder=0)
for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color(INK)
fig.tight_layout()
out = str(OUT)
fig.savefig(out, facecolor="white"); Image.open(out).convert("RGB").save(out)
print(Image.open(out).size)
