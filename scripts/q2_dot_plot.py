"""Dot plot for the README: FY2025-26 technical failure rate of every bank, grouped by bank type.
Input : results/q1_bank_ranking.csv      Output: results/q2_dot_plot.png
One dot = one bank (pooled yearly rate, remitter side). Black bar = median of the type."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"

GROUPS = ["Regional Rural", "Payments Bank", "Public Sector", "Small Finance", "Private"]  # top to bottom
LABEL = {"Regional Rural": "Regional rural", "Payments Bank": "Payments banks",
         "Public Sector": "Public sector", "Small Finance": "Small finance", "Private": "Private"}
HIGHLIGHT = {"State Bank of India": "SBI", "Bank of India": "Bank of India",
             "Uttar Pradesh Gramin Bank": "UP Gramin", "HDFC Bank": "HDFC", "Axis Bank": "Axis",
             "Fino Payments Bank": "Fino"}          # names must match successor_name in your file

LABEL_OFFSET = {"SBI": (0, -17, "center"), "Bank of India": (9, -3, "left"), "Axis": (9, -3, "left")}   # (dx, dy, align); default = above the dot
INK, MUTED, GRID, DOT = "#191919", "#666666", "#e6e6e6", "#257de0"

df = pd.read_csv(RES / "q1_bank_ranking.csv")
df = df[df.bank_type.isin(GROUPS)].copy()
print("banks per type:", df.bank_type.value_counts().to_dict(), "| total", len(df))
missing = [k for k in HIGHLIGHT if k not in set(df.successor_name)]
if missing:
    print("NOTE: these highlight names were not found, fix the spelling:", missing)

fig, ax = plt.subplots(figsize=(10, 5.6))
offsets = [-0.2, 0.0, 0.2]
for row, g in enumerate(reversed(GROUPS)):               # row 0 = bottom
    d = df[df.bank_type == g].sort_values("td_rate_pct")
    ys = [row + offsets[i % 3] for i in range(len(d))]    # fixed zig-zag so dots do not overlap
    ax.scatter(d.td_rate_pct, ys, s=70, color=DOT, edgecolor="white", linewidth=1.2, zorder=3)
    med = d.td_rate_pct.median()
    ax.plot([med, med], [row - 0.3, row + 0.3], color=INK, linewidth=2.5, zorder=4, solid_capstyle="butt")
    ax.text(1.02, row, f"median {med:.2f}%", transform=ax.get_yaxis_transform(), va="center", ha="left", fontsize=9, color=INK)
    for (_, r), y in zip(d.iterrows(), ys):
        if r.successor_name in HIGHLIGHT:
            dx, dy, ha = LABEL_OFFSET.get(HIGHLIGHT[r.successor_name], (0, 9, "center"))
            ax.annotate(HIGHLIGHT[r.successor_name], (r.td_rate_pct, y), xytext=(dx, dy),
                        textcoords="offset points", ha=ha, fontsize=9, color=INK)

ax.set_xscale("log")
ax.set_xlim(0.025, 6.5)
ticks = [0.03, 0.1, 0.3, 1, 3]
ax.xaxis.set_major_locator(FixedLocator(ticks))
ax.xaxis.set_minor_locator(FixedLocator([]))
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}%"))
ax.set_yticks(range(len(GROUPS)))
ax.set_yticklabels([f"{LABEL[g]} ({int((df.bank_type == g).sum())})" for g in reversed(GROUPS)], fontsize=10, color=INK)
ax.set_ylim(-0.6, len(GROUPS) - 0.4)
ax.grid(axis="x", color=GRID, linewidth=1, zorder=0)
ax.set_axisbelow(True)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#bfbfbf")
ax.tick_params(axis="y", length=0)
ax.tick_params(axis="x", colors=MUTED, labelsize=9)
ax.set_xlabel("Technical failure rate, FY2025-26 (log scale: each gridline is about 3x the one before)", color=MUTED, fontsize=9)

fig.suptitle("Regional rural banks fail far more often than any other bank type", x=0.01, ha="left",
             fontsize=14, fontweight="bold", color=INK)
fig.text(0.01, 0.915, "One dot = one bank. Black bar = median of the type. Public vs private overlap heavily.",
         ha="left", fontsize=10, color=MUTED)
fig.text(0.01, 0.01, "Source: NPCI UPI Top-50 remitter statistics, Apr 2025 - Mar 2026. Technical declines include NPCI-side issues. "
         "Foreign (2) and co-operative (1) banks not shown.", fontsize=8, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 0.93, 0.93))
fig.savefig(RES / "q2_dot_plot.png", dpi=170, facecolor="white")
print("saved", RES / "q2_dot_plot.png")