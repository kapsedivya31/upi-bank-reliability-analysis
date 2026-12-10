import sqlite3, itertools
from difflib import SequenceMatcher
from pathlib import Path
import pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent   # the project1-upi folder
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
DB = PROCESSED / "upi.db"
d = pd.read_csv(ROOT / "data" / "bank_name_map_draft.csv", encoding="utf-8-sig")
conn = sqlite3.connect(DB)
bp = pd.read_sql("SELECT month, side, bank, volume_mn FROM bank_perf", conn)
conn.close()
bp = bp.merge(d[["raw_name", "std_name"]], left_on="bank", right_on="raw_name", how="left")

months = sorted(bp["month"].unique())
by = {k: set(g["month"]) for k, g in bp.groupby(["std_name", "side"])}
vol = bp.groupby(["std_name", "side"])["volume_mn"].mean()
names = sorted(bp["std_name"].unique())


def bar(n, side):
    have = by.get((n, side), set())
    return "".join("X" if m in have else "." for m in months)


print("=== PART A: every name, with its variants and flags ===")
for n, g in d.groupby("std_name"):
    flags = "; ".join(sorted({x for f in g["review_flag"].dropna() for x in f.split("; ")
                              if not x.startswith(("similar", "part of"))}))
    print(f"{n:45} variants {len(g)} | {flags}")

print("\n=== PART B: pairs that look similar ===")
print(" " * 36, months[0], "...", months[-1])
for a, b in itertools.combinations(names, 2):
    sim = SequenceMatcher(None, a.lower(), b.lower()).ratio()
    wa, wb = set(a.lower().split()), set(b.lower().split())
    if sim < 0.75 and not (len(wa) >= 2 and (wa < wb or wb < wa)):
        continue
    print(f"\n{a}  <->  {b}   (similarity {sim:.2f})")
    for side in ["remitter", "beneficiary"]:
        both = len(by.get((a, side), set()) & by.get((b, side), set()))
        for n in (a, b):
            print(f"  {side[:3]} {n[:30]:30} {bar(n, side)}  avg {vol.get((n, side), float('nan')):,.0f}")
        print(f"      months in BOTH names: {both}")