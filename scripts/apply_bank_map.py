"""Validate the hand-edited bank map, apply it to bank_perf, save bank_perf_std."""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "data" / "bank_name_map.csv"
DB = ROOT / "data" / "processed" / "upi.db"
KEEP = ["raw_name", "std_name", "successor_name", "is_bank", "bank_type"]

def fail(msg):
    print("STOP:", msg)
    sys.exit(1)

if DB is None:
    fail("upi.db not found. Edit the DB path at the top of this script.")

# 1. Validate the map
m = pd.read_csv(MAP, encoding="utf-8-sig", dtype=str).fillna("")
missing_cols = [c for c in KEEP if c not in m.columns]
if missing_cols:
    fail(f"map is missing columns: {missing_cols}")
for c in KEEP:
    m[c] = m[c].str.strip()

dup_raw = m[m["raw_name"].duplicated(keep=False)]
if len(dup_raw):
    fail(f"raw_name must be unique:\n{dup_raw[['raw_name']]}")

for c in ["std_name", "successor_name", "is_bank", "bank_type"]:
    blank = m[m[c] == ""]
    if len(blank):
        fail(f"{len(blank)} blank value(s) in {c}:\n{blank[['raw_name']].head(10)}")

bad = m[m[KEEP].apply(lambda col: col.str.upper().str.contains("UNSURE")).any(axis=1)]
if len(bad):
    fail(f"UNSURE left in:\n{bad[['raw_name']]}")

bad = m[~m["is_bank"].isin(["Y", "N"])]
if len(bad):
    fail(f"is_bank must be Y or N:\n{bad[['raw_name', 'is_bank']]}")

for c in ["bank_type", "is_bank", "successor_name"]:
    n = m.groupby("std_name")[c].nunique()
    if (n > 1).any():
        fail(f"these std_names have more than one {c}: {list(n[n > 1].index)}")

# 2. Apply the map
con = sqlite3.connect(DB)
bp = pd.read_sql("SELECT * FROM bank_perf", con)
bp["raw_name"] = bp["bank"].str.strip()
out = bp.merge(m[KEEP], on="raw_name", how="left", validate="many_to_one")

# Check 1: no silent drops
if len(out) != len(bp):
    fail(f"row count changed: {len(bp)} -> {len(out)}")
unmapped = out[out["std_name"].isna()]
if len(unmapped):
    fail(f"names in bank_perf with no map row:\n{unmapped['bank'].unique()}")
unused = set(m["raw_name"]) - set(bp["raw_name"])
if unused:
    print("Warning: map rows never used in data:", sorted(unused))

# Check 2: no double-counting caused by the MAP
d = out[out.duplicated(["side", "month", "std_name"], keep=False)]
n_raw = d.groupby(["side", "month", "std_name"])["raw_name"].nunique()

bad = n_raw[n_raw > 1].reset_index()[["side", "month", "std_name"]]
if len(bad):
    fail("two DIFFERENT raw names merged into one std_name in the same month. "
         "Undo that merge:\n" + d.merge(bad).sort_values(["std_name", "month"])
         [["side", "month", "std_name", "bank", "volume_mn"]].to_string())

src = n_raw[n_raw == 1].reset_index()[["side", "month", "std_name"]]
if len(src):
    print("WARNING: the source lists the same name twice in one side-month "
          "(kept, summed later):")
    print(src.to_string(index=False))

# 3. Save
out = out.drop(columns="raw_name")
out.to_sql("bank_perf_std", con, if_exists="replace", index=False)
con.close()
out.to_csv(ROOT / "data" / "processed" / "bank_perf_std.csv", index=False)
print("Saved table bank_perf_std and data/processed/bank_perf_std.csv")
print("rows:", len(out), "| std_names:", out["std_name"].nunique(),
      "| successors:", out["successor_name"].nunique())
print(out.groupby("is_bank")["std_name"].nunique())