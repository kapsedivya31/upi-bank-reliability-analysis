import glob, os, re
import datetime as dt
import pandas as pd

FOLDERS = ["top50_remitter", "top50_beneficiary", "p2p_p2m"]

# Verified NPCI title typos: (folder, file) -> month the title wrongly shows.
# Raw files are kept exactly as downloaded. See docs/data_notes.md for how each was verified.
KNOWN_TITLE_TYPOS = {
    ("top50_beneficiary", "2025_02"): "2025_01",
    ("top50_beneficiary", "2025_05"): "2025_04",
    ("top50_beneficiary", "2025_06"): "2024_06",
    ("top50_beneficiary", "2025_07"): "2024_12",
    ("top50_beneficiary", "2026_08"): "2026_07",
    ("top50_remitter", "2026_08"): "2026_07",
}

from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent   # the project1-upi folder
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
DB = PROCESSED / "upi.db"

def parse_month(cell):
    # Excel sometimes turns text like "Jul-25" into a real date (25 July)
    if isinstance(cell, dt.datetime):
        if cell.day == 1 and 2022 <= cell.year <= 2027:
            return f"{cell.year}_{cell.month:02d}"      # a proper 1st-of-month date
        return f"{2000 + cell.day}_{cell.month:02d}"    # day was really the year

    text = str(cell)
    inside = re.search(r"\(([^)]*)\)", text)
    if inside:
        text = inside.group(1)

    m = re.fullmatch(r"\s*([A-Za-z]+)\s*['’\-\s]\s*(\d{2,4})\s*", text)
    if not m:
        return "UNREADABLE: " + text[:40]

    year = int(m.group(2))
    if year < 100:
        year += 2000
    try:
        month = pd.to_datetime(m.group(1)[:3], format="%b").month
    except ValueError:
        return "UNREADABLE: " + text[:40]
    return f"{year}_{month:02d}"


def month_inside(folder, df):
    if folder == "p2p_p2m":
        if len(df) < 4:
            return "UNREADABLE: too few rows"
        return parse_month(df.iloc[3, 0])
    return parse_month(df.iloc[0, 0])


rows = []
for folder in FOLDERS:
    for f in sorted(glob.glob(f"{RAW}/{folder}/*.*")):
        try:
            xl = pd.ExcelFile(f)
            df = xl.parse(xl.sheet_names[0], header=None)
        except Exception as e:
            print("COULD NOT OPEN:", f, "->", e)
            continue
        rows.append({
            "folder": folder,
            "file": os.path.basename(f)[:7],
            "month_inside": month_inside(folder, df),
            "n_rows": len(df),
            "n_cols": df.shape[1],
            "header": " | ".join(str(x) for x in df.iloc[1].tolist()),
        })

audit = pd.DataFrame(rows)
audit["known_typo"] = [
    KNOWN_TITLE_TYPOS.get((fo, fi)) == mi
    for fo, fi, mi in zip(audit["folder"], audit["file"], audit["month_inside"])
]
audit.to_csv(ROOT / "docs" / "file_audit.csv", index=False)

print("Files audited:", len(audit), "| per folder:", audit.groupby("folder").size().to_dict())

print(audit.groupby("folder")["n_rows"].agg(["min", "max"]))
print(audit.groupby(["folder", "n_cols"]).size())
print(audit.groupby(["folder", "header"]).size())

unreadable = audit[audit["month_inside"].str.startswith("UNREADABLE")]
print("\nParser failures:", len(unreadable))
print(unreadable[["folder", "file", "month_inside"]])

mismatch = audit[(audit["file"] != audit["month_inside"]) & ~audit["month_inside"].str.startswith("UNREADABLE")]

known = mismatch[mismatch["known_typo"]]
print("\nKnown NPCI title typos (verified, data is correct):", len(known))
print(known[["folder", "file", "month_inside"]])

unexpected = mismatch[~mismatch["known_typo"]]
print("\nUNEXPECTED month mismatches (investigate!):", len(unexpected))
print(unexpected[["folder", "file", "month_inside"]])

# A typo we listed that no longer shows up means the raw file changed, so flag it too.
seen = set(zip(known["folder"], known["file"]))
stale = [k for k in KNOWN_TITLE_TYPOS if k not in seen]
print("\nListed typos NOT found (raw file changed?):", stale)