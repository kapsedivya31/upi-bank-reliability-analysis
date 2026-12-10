import re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TEMPLATE = DATA / "bank_name_worksheet.csv"
DRAFT = DATA / "bank_name_map_draft.csv"

BRAND = {"hdfc": "HDFC", "icici": "ICICI", "idfc": "IDFC", "idbi": "IDBI", "rbl": "RBL",
         "au": "AU", "esaf": "ESAF", "dbs": "DBS", "uco": "UCO", "nsdl": "NSDL",
         "csb": "CSB", "dcb": "DCB", "sbi": "SBI", "hcb": "HCB", "up": "UP",
         "indusind": "IndusInd"}
SMALL = {"of", "and", "the"}


def match_key(name):
    """For GROUPING only: lowercase, no punctuation, no Ltd/Limited."""
    s = re.sub(r"[^a-z0-9 ]", " ", str(name).lower())
    s = re.sub(r"\b(ltd|limited)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def split_note(raw):
    """Move any '(...)' text out of the name and into a note."""
    s = re.sub(r"\s+", " ", str(raw)).strip()
    m = re.search(r"\(([^)]*)\)", s)
    note = m.group(1).strip() if m else ""
    s = re.sub(r"\s*\([^)]*\)", "", s).strip()
    return s, note


def display_name(raw):
    """For DISPLAY only: keeps & . - and fixes suffixes and capitalisation."""
    s, _ = split_note(raw)
    s = re.sub(r"\b(ltd|limited)\b\.?\s*$", "", s, flags=re.I).strip()
    s = re.sub(r"\b(private|pvt)\b\.?\s*$", "", s, flags=re.I).strip()
    s = re.sub(r"^the\s+", "", s, flags=re.I)

    def fix(m):
        w = m.group(0).lower()
        if w in BRAND:
            return BRAND[w]
        if w in SMALL and m.start() > 0:
            return w
        return w.capitalize()          # "co-operative" -> "Co-operative"

    # PATCH 1: a hyphenated word is ONE token, so "Co-operative" keeps its small "o"
    return re.sub(r"[A-Za-z]+(?:-[A-Za-z]+)*", fix, s)


w = pd.read_csv(TEMPLATE)

if (w["bank_type"].notna().any() or w["notes"].notna().any()
        or (w["successor_name"] != w["std_name"]).any()):
    raise SystemExit("The template has hand-entered values. Hand work belongs in the draft, never the template.")
if DRAFT.exists():
    raise SystemExit("Draft exists. Move or rename it first so your hand work is not overwritten.")

w["key"] = w["raw_name"].map(match_key)
w["months_total"] = w["months_remitter"] + w["months_beneficiary"]

# PATCH 3: ties on months_total are broken alphabetically, so every rerun picks the same spelling
best_raw = (w.sort_values(["months_total", "raw_name"], ascending=[False, True])
             .groupby("key")["raw_name"].first())

w["std_name"] = w["key"].map(best_raw).map(display_name)
w["successor_name"] = w["std_name"]
w["notes"] = w["raw_name"].map(lambda r: split_note(r)[1])

w.drop(columns=["key", "months_total"]).to_csv(DRAFT, index=False, encoding="utf-8-sig")

names = sorted(w["std_name"].unique())
print(len(names), "display names:")
for n in names:
    print("  ", n)