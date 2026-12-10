import glob, os, hashlib
import pandas as pd

folders = ["top50_remitter", "top50_beneficiary", "p2p_p2m"]
expected = [str(m).replace("-", "_") for m in pd.period_range("2024-11", "2026-10", freq="M")]

from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent   # the project1-upi folder
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
DB = PROCESSED / "upi.db"

for folder in folders:
    files = sorted(glob.glob(f"{RAW}/{folder}/*.*"))
    found = [os.path.basename(f)[:7] for f in files]
    missing = [m for m in expected if m not in found]
    print(folder, "->", len(files), "files | missing:", missing)

    seen = {}
    for f in files:
        with open(f, "rb") as fh:
            h = hashlib.md5(fh.read()).hexdigest()
        if h in seen:
            print("  DUPLICATE:", os.path.basename(f), "same as", os.path.basename(seen[h]))
        seen[h] = f

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

for folder in folders:
    f = glob.glob(f"{RAW}/{folder}/2026_10.*")[0]
    print("=====", folder, f)
    xl = pd.ExcelFile(f)
    print(xl.sheet_names)
    for name in xl.sheet_names:
        print("--- sheet:", name)
        print(xl.parse(name, header=None, nrows=6))