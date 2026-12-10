import glob, os, re, sqlite3
import datetime as dt
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # the project1-upi folder
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
DB = OUT / "upi.db"
os.makedirs(OUT, exist_ok=True)

# Verified in the audit: NPCI printed the wrong month in the title.
# The data was checked against a fresh download and is identical.
KNOWN_TITLE_TYPOS = {
    ("top50_beneficiary", "2025_02"): "2025_01",
    ("top50_beneficiary", "2025_05"): "2025_04",
    ("top50_beneficiary", "2025_06"): "2024_06",
    ("top50_beneficiary", "2025_07"): "2024_12",
    ("top50_beneficiary", "2026_08"): "2026_07",
    ("top50_remitter", "2026_08"): "2026_07",
}


def month_from_filename(path):
    name = os.path.basename(path)[:7]
    if not re.fullmatch(r"\d{4}_\d{2}", name):
        raise ValueError("File name must start with YYYY_MM: " + path)
    return name


def parse_month(cell):
    if isinstance(cell, dt.datetime):
        if cell.day == 1 and 2022 <= cell.year <= 2027:
            return f"{cell.year}_{cell.month:02d}"
        return f"{2000 + cell.day}_{cell.month:02d}"
    text = str(cell)
    inside = re.search(r"\(([^)]*)\)", text)
    if inside:
        text = inside.group(1)
    m = re.fullmatch(r"\s*([A-Za-z]+)\s*['’\-\s]\s*(\d{2,4})\s*", text)
    if not m:
        raise ValueError("Cannot read month from: " + text[:40])
    year = int(m.group(2))
    if year < 100:
        year += 2000
    month = pd.to_datetime(m.group(1)[:3], format="%b").month
    return f"{year}_{month:02d}"


def check_title(folder, ym, title_ym, path):
    allowed = KNOWN_TITLE_TYPOS.get((folder, ym), ym)
    if title_ym != allowed:
        raise ValueError(f"UNEXPECTED title month in {path}: title {title_ym}, expected {allowed}")


def fy_label(ym):
    year, month = int(ym[:4]), int(ym[5:])
    start = year if month >= 4 else year - 1
    return f"FY{start}-{str(start + 1)[2:]}"


def std_name(header):
    key = re.sub(r"[^a-z0-9]", "", str(header).lower())
    if key.startswith("sr"):
        return "sr_no"
    if "bank" in key or "member" in key:
        return "bank"
    if "volume" in key:
        return "volume_mn"
    if key.startswith("approved"):
        return "approved_pct"
    if key in ("bd", "bdpct"):
        return "bd_pct"
    if key in ("td", "tdpct"):
        return "td_pct"
    return None


def to_num(series):
    text = series.astype(str).str.replace("%", "", regex=False)
    text = text.str.replace(",", "", regex=False).str.strip()
    return pd.to_numeric(text, errors="coerce")


def clean_top50(folder, side):
    need = ["bank", "volume_mn", "approved_pct", "bd_pct", "td_pct"]
    pct = ["approved_pct", "bd_pct", "td_pct"]
    parts = []
    for f in sorted(glob.glob(f"{RAW}/{folder}/*.*")):
        ym = month_from_filename(f)
        xl = pd.ExcelFile(f)
        sheet = xl.sheet_names[0]
        title_ym = parse_month(xl.parse(sheet, header=None, nrows=1).iloc[0, 0])
        check_title(folder, ym, title_ym, f)

        df = xl.parse(sheet, header=1)
        df = df.rename(columns={c: std_name(c) for c in df.columns if std_name(c)})
        missing = [c for c in need if c not in df.columns]
        if missing:
            raise ValueError(f"{f}: missing columns {missing}")

        df = df[need].dropna(subset=["bank"]).copy()
        df["bank"] = df["bank"].astype(str).str.strip()
        for c in need[1:]:
            df[c] = to_num(df[c])
        if df[pct].sum(axis=1).median() < 2:
            df[pct] = df[pct] * 100
        total = df[pct].sum(axis=1).median()
        if not 97 <= total <= 101 or len(df) != 50:
            print("CHECK:", folder, ym, "rows:", len(df), "pct sum:", round(total, 2))

        df.insert(0, "side", side)
        df.insert(0, "fy", fy_label(ym))
        df.insert(0, "month", ym)
        parts.append(df)
    return pd.concat(parts, ignore_index=True)


def clean_national():
    rows = []
    for f in sorted(glob.glob(f"{RAW}/p2p_p2m/*.*")):
        ym = month_from_filename(f)
        xl = pd.ExcelFile(f)
        df = xl.parse(xl.sheet_names[0], header=None)
        check_title("p2p_p2m", ym, parse_month(df.iloc[3, 0]), f)
        v = to_num(df.iloc[3, 1:7]).tolist()
        rows.append({
            "month": ym, "fy": fy_label(ym),
            "total_vol_mn": v[0], "total_value_cr": v[1],
            "p2p_vol_mn": v[2], "p2p_value_cr": v[3],
            "p2m_vol_mn": v[4], "p2m_value_cr": v[5],
        })
    return pd.DataFrame(rows)


remit = clean_top50("top50_remitter", "remitter")
benef = clean_top50("top50_beneficiary", "beneficiary")
bank_perf = pd.concat([remit, benef], ignore_index=True)
national = clean_national()

bank_perf.to_csv(f"{OUT}/bank_perf.csv", index=False)
national.to_csv(f"{OUT}/national.csv", index=False)
conn = sqlite3.connect(DB)
bank_perf.to_sql("bank_perf", conn, if_exists="replace", index=False)
national.to_sql("national", conn, if_exists="replace", index=False)
conn.close()

print("\nbank_perf rows:", len(bank_perf), "| national rows:", len(national))
print(bank_perf.groupby(["side", "month"]).size().value_counts())
print(bank_perf[["volume_mn", "approved_pct", "bd_pct", "td_pct"]].describe().round(2))
print("Null counts:\n", bank_perf.isna().sum())

side_vol = bank_perf.pivot_table(index="month", columns="side", values="volume_mn", aggfunc="sum")
side_vol["ratio"] = side_vol["beneficiary"] / side_vol["remitter"]
print("\nBeneficiary / remitter volume ratio by month:")
print(side_vol["ratio"].round(3).to_string())

cov = side_vol["remitter"] / national.set_index("month")["total_vol_mn"]
print("\nTop-50 remitter share of national volume:")
print(cov.describe().round(3))

names = bank_perf.groupby("bank")["month"].nunique().sort_values()
names.to_csv(ROOT / "docs" / "bank_names_to_review.csv")
print("\nDistinct bank names:", len(names))