import sqlite3
import pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent   # the project1-upi folder
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
DB = PROCESSED / "upi.db"

conn = sqlite3.connect(DB)
bank_perf = pd.read_sql("SELECT * FROM bank_perf", conn)
national = pd.read_sql("SELECT * FROM national", conn).set_index("month")

rem = bank_perf[bank_perf["side"] == "remitter"].copy()
rem["approved_vol"] = rem["volume_mn"] * rem["approved_pct"] / 100
by_month = rem.groupby("month")[["volume_mn", "approved_vol"]].sum()
by_month["attempt_share"] = by_month["volume_mn"] / national["total_vol_mn"]
by_month["approved_share"] = by_month["approved_vol"] / national["total_vol_mn"]
print(by_month.round(3))