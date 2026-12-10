import os, re, sqlite3
from difflib import get_close_matches
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # the project1-upi folder
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
DB = PROCESSED / "upi.db"

OUT = ROOT / "data" / "bank_name_worksheet.csv"
if os.path.exists(OUT):
    raise SystemExit(f"{OUT} already exists. Rename or move it first so your hand-filled work is not overwritten.")

conn = sqlite3.connect(DB)
bp = pd.read_sql("SELECT * FROM bank_perf", conn)
conn.close()


def norm_key(name):
    s = re.sub(r"[^a-z0-9 ]", " ", str(name).lower())
    s = re.sub(r"\b(ltd|limited)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


# ---- 1. one row per raw name, each side measured separately ----
rem = bp[bp["side"] == "remitter"].groupby("bank")
ben = bp[bp["side"] == "beneficiary"].groupby("bank")
allb = bp.groupby("bank")

sheet = pd.DataFrame({
    "months_remitter": rem["month"].nunique(),
    "months_beneficiary": ben["month"].nunique(),
    "first_month": allb["month"].min(),
    "last_month": allb["month"].max(),
    "avg_vol_remitter": rem["volume_mn"].mean().round(1),
    "avg_vol_beneficiary": ben["volume_mn"].mean().round(1),
})
sheet.index.name = "raw_name"
sheet = sheet.reset_index()
for c in ["months_remitter", "months_beneficiary"]:
    sheet[c] = sheet[c].fillna(0).astype(int)
sheet["months_total"] = sheet["months_remitter"] + sheet["months_beneficiary"]

# ---- 2. rule-based proposal for formatting-only variants ----
sheet["key"] = sheet["raw_name"].map(norm_key)
sheet["case_ok"] = ~(sheet["raw_name"].str.isupper() | sheet["raw_name"].str.islower())
best = (sheet.sort_values(["case_ok", "months_total"], ascending=False)
             .groupby("key")["raw_name"].first())
sheet["std_name"] = sheet["key"].map(best)
sheet["group_size"] = sheet.groupby("key")["raw_name"].transform("count")

# ---- 3. safety check: spellings of one "bank" must never share a month on one side ----
months_by = bp.groupby(["bank", "side"])["month"].apply(set).to_dict()


def has_clash(names):
    for side in ("remitter", "beneficiary"):
        seen = set()
        for n in names:
            ms = months_by.get((n, side), set())
            if seen & ms:
                return True
            seen |= ms
    return False


clash_keys = {k for k, names in sheet.groupby("key")["raw_name"].apply(list).items()
              if len(names) > 1 and has_clash(names)}

# ---- 4. flags that tell you where to look by hand ----
keys = sorted(sheet["key"].unique())
tokens = {k: set(k.split()) for k in keys}


def flags_for(row):
    f = []
    name, key = row["raw_name"], row["key"]
    if key in clash_keys:
        f.append("CLASH: spellings share a month, do not merge blindly")
    if re.search(r"credit card|\bcards\b", name, re.I):
        f.append("credit-card line: separate entity")
    if re.search(r"solutions|systems|technolog|\btech\b|mobikwik", name, re.I):
        f.append("non-bank?")
    if re.search(r"gramin|grameena|grameen|gramya|kshetriya|aryavart|prathama|erstwhile|\bu\.? ?p\.? bank", name, re.I):
        f.append("RRB: check May-2025 merger")
    if row["months_total"] <= 2:
        f.append("appears in <=2 months")
    if row["months_remitter"] == 0 or row["months_beneficiary"] == 0:
        f.append("one side only")
    near = [k for k in get_close_matches(key, keys, n=4, cutoff=0.8) if k != key]
    if near:
        f.append("similar to: " + ", ".join(near))
    longer = [k for k in keys if k != key and len(tokens[key]) >= 2
              and tokens[key] < tokens[k] and "card" not in k]
    if longer:
        f.append("part of longer: " + ", ".join(longer[:2]))
    return "; ".join(f)


sheet["review_flag"] = sheet.apply(flags_for, axis=1)

# ---- 5. columns you fill in by hand ----
sheet["successor_name"] = sheet["std_name"]          # edit only for merged rural banks
sheet["bank_type"] = ""
sheet["is_bank"] = sheet["review_flag"].str.contains("credit-card|non-bank").map({True: "?", False: "Y"})
sheet["notes"] = ""

cols = ["raw_name", "std_name", "successor_name", "bank_type", "is_bank", "review_flag", "group_size",
        "months_remitter", "months_beneficiary", "first_month", "last_month",
        "avg_vol_remitter", "avg_vol_beneficiary", "notes"]
n_groups = sheet["key"].nunique()
sheet = sheet.sort_values(["key", "raw_name"], key=lambda s: s.str.lower())[cols]
sheet.to_csv(OUT, index=False)

print(len(sheet), "raw names ->", n_groups, "groups by the rule")
for label in ["CLASH", "credit-card", "non-bank", "RRB", "<=2 months", "one side", "similar to", "part of"]:
    print(f"  flagged '{label}':", sheet["review_flag"].str.contains(label, regex=False).sum())