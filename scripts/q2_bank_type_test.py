"""Q2: do bank types differ in technical failure rate? FY2025-26, remitter side, banks only.
Unit of analysis = one bank (its pooled yearly rate from Q1)."""
import itertools
from pathlib import Path

import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"

# Rules fixed BEFORE looking at results
GROUPS = ["Private", "Public Sector", "Regional Rural", "Payments Bank", "Small Finance"]

q1 = pd.read_csv(RES / "q1_bank_ranking.csv")
half = pd.read_csv(RES / "q1_half_year_rates.csv")


def run(df, col, label):
    d = df[df.bank_type.isin(GROUPS)]
    groups = {g: d.loc[d.bank_type == g, col].dropna().values for g in GROUPS}
    n = sum(len(v) for v in groups.values())
    H, p = stats.kruskal(*groups.values())
    print(f"\n=== {label}: Kruskal-Wallis H={H:.2f}, p={p:.2g}, epsilon^2={H/(n-1):.2f}, n={n}")
    rows = []
    for a, b in itertools.combinations(GROUPS, 2):
        U, pv = stats.mannwhitneyu(groups[a], groups[b], alternative="two-sided")
        r = 2 * U / (len(groups[a]) * len(groups[b])) - 1   # rank-biserial; + means a tends higher
        rows.append([a, b, len(groups[a]), len(groups[b]), pv, r])
    out = pd.DataFrame(rows, columns=["group_a", "group_b", "n_a", "n_b", "p_raw", "rank_biserial"])
    out = out.sort_values("p_raw").reset_index(drop=True)
    m = len(out)                                             # Holm correction
    out["p_holm"] = pd.Series([(m - i) * p_ for i, p_ in enumerate(out.p_raw)]).cummax().clip(upper=1).values
    out.insert(0, "analysis", label)
    return out


d = q1[q1.bank_type.isin(GROUPS)]
print(d.groupby("bank_type").td_rate_pct.agg(
    banks="count", median="median",
    q1=lambda x: x.quantile(0.25), q3=lambda x: x.quantile(0.75)).round(3).loc[GROUPS])

results = [
    run(q1, "td_rate_pct", "main: FY2025-26 pooled rate"),
    run(q1[q1.successor_name != "Uttar Pradesh Gramin Bank"], "td_rate_pct", "robustness: without UP Gramin"),
    run(q1.merge(half, on="successor_name"), "h2_rate_oct_mar", "robustness: Oct-Mar rate only"),
]

rho, p = stats.spearmanr(d.volume_mn, d.td_rate_pct)
print(f"\nSpearman (volume vs rate, all tested banks): rho={rho:.2f}, p={p:.2g}")
for g in GROUPS:                       # only groups big enough for a meaningful correlation
    s = d[d.bank_type == g]
    if len(s) >= 8:
        r_, p_ = stats.spearmanr(s.volume_mn, s.td_rate_pct)
        print(f"  within {g}: rho={r_:.2f}, p={p_:.2g}, n={len(s)}")

allres = pd.concat(results)
print("\n", allres.round(4).to_string(index=False))
allres.to_csv(RES / "q2_bank_type_tests.csv", index=False)