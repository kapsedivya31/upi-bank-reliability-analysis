"""Q3: is the UPI technical-decline rate improving or worsening over time?
Remitter side, banks only, FIXED PANEL (banks present in every month).
Input : results/q3_panel_bank_month.csv  (from sql/q3_panel_bank_month.sql)
Output: results/q3_monthly_rate.csv, q3_bank_change.csv, q3_type_change.csv, q3_trend.png
Rates are always recomputed as sum(failures) / sum(volume), never averaged.
robustness checks: (1) is the fall just the biggest bank? (2) what drove the last-month jump?"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"

df = pd.read_csv(RES / "q3_panel_bank_month.csv")
months = sorted(df.month.unique())          # 'YYYY_MM' text sorts correctly
n = len(months)
banks = df.successor_name.nunique()
print(f"{banks} banks, {n} months: {months[0]} to {months[-1]}")
assert df.groupby("successor_name").month.nunique().eq(n).all(), "STOP: panel is not balanced"

# 1. Monthly pooled rate
m = df.groupby("month")[["volume_mn", "failed_td_mn"]].sum()
m["rate_pct"] = m.failed_td_mn / m.volume_mn * 100
m["t"] = range(n)
m.round(4).to_csv(RES / "q3_monthly_rate.csv")
print("\nMonthly pooled rate (%):")
print(m.rate_pct.round(3).to_string())

# 2. Early vs late: two equal blocks at the end of the series
h = n // 2
early, late = months[n - 2 * h:n - h], months[n - h:]
print(f"\nEarly block: {early[0]} to {early[-1]}   Late block: {late[0]} to {late[-1]}")


def pooled(d):
    return d.failed_td_mn.sum() / d.volume_mn.sum() * 100


r_early = pooled(df[df.month.isin(early)])
r_late = pooled(df[df.month.isin(late)])
print(f"Pooled rate early {r_early:.3f}%  ->  late {r_late:.3f}%  ({(r_late / r_early - 1) * 100:+.1f}%)")

# Check 1: is the fall just the biggest bank?
top = df.groupby("successor_name").volume_mn.sum().idxmax()
rest = df[df.successor_name != top]
print(f"Biggest bank by volume: {top}")
print(f"With it:    early {pooled(df[df.month.isin(early)]):.3f}% -> late {pooled(df[df.month.isin(late)]):.3f}%")
print(f"Without it: early {pooled(rest[rest.month.isin(early)]):.3f}% -> late {pooled(rest[rest.month.isin(late)]):.3f}%")

# Check 2: what drove the change in the last month?
prev, last = months[-2], months[-1]
a = df[df.month == prev].set_index("successor_name")
b = df[df.month == last].set_index("successor_name")
j = pd.DataFrame({
    "failed_prev": a.failed_td_mn, "failed_last": b.failed_td_mn,
    "rate_prev": a.failed_td_mn / a.volume_mn * 100,
    "rate_last": b.failed_td_mn / b.volume_mn * 100,
})
j["extra_failed_mn"] = j.failed_last - j.failed_prev
print(f"\nBiggest contributors to the change {prev} -> {last} (extra failed Mn):")
print(j.sort_values("extra_failed_mn", ascending=False).head(5).round(3).to_string())
print(f"Total change in failed: {j.extra_failed_mn.sum():.2f} Mn")

# 3. Trend strength
rho, p = stats.spearmanr(m.t, m.rate_pct)
slope = stats.theilslopes(m.rate_pct, m.t)[0]
print(f"Spearman rho={rho:.2f} (p={p:.2g}); Theil-Sen slope={slope:+.4f} points per month")
print("Note: monthly points are not independent, so treat this p-value as rough.")

# 4. Bank by bank: how many improved?
b = (df.assign(block=df.month.map(lambda x: "early" if x in early else ("late" if x in late else None)))
       .dropna(subset=["block"])
       .groupby(["successor_name", "bank_type", "block"])[["volume_mn", "failed_td_mn"]].sum())
b["rate_pct"] = b.failed_td_mn / b.volume_mn * 100
bw = b.rate_pct.unstack("block").reset_index()
bw["change_pts"] = bw.late - bw.early
bw["improved"] = bw.change_pts < 0
bw.sort_values("change_pts").round(4).to_csv(RES / "q3_bank_change.csv", index=False)
print(f"\nBanks that improved: {bw.improved.sum()} of {len(bw)}")
print("Biggest improvements:\n", bw.nsmallest(3, "change_pts")[["successor_name", "early", "late"]].round(3).to_string(index=False))
print("Biggest deteriorations:\n", bw.nlargest(3, "change_pts")[["successor_name", "early", "late"]].round(3).to_string(index=False))

# 5. By bank type
t = (df[df.month.isin(early + late)]
     .assign(block=lambda d: d.month.map(lambda x: "early" if x in early else "late"))
     .groupby(["bank_type", "block"])[["volume_mn", "failed_td_mn"]].sum())
t["rate_pct"] = t.failed_td_mn / t.volume_mn * 100
tw = t.rate_pct.unstack("block")[["early", "late"]]
tw["banks"] = bw.groupby("bank_type").size()
tw["change_pct"] = (tw.late / tw.early - 1) * 100
tw.round(3).to_csv(RES / "q3_type_change.csv")
print("\nBy bank type:\n", tw.round(3).to_string())

# 6. Chart
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(m.index, m.rate_pct, marker="o", color="#1f5f8b")
ax.axvline(late[0], linestyle="--", color="grey")
ax.set_ylabel("Technical decline rate (%)")
ax.set_title(f"UPI technical decline rate by month (fixed panel of {banks} banks, remitter side)")
ax.set_xticks(range(0, n, 2))
ax.set_xticklabels(m.index[::2], rotation=45, ha="right")
ax.set_ylim(bottom=0)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(RES / "q3_trend.png", dpi=150)
print("\nSaved q3_trend.png")