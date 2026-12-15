# Data Notes: Project 1 (NPCI UPI)

## Source
NPCI Ecosystem Statistics: UPI Top 50 member performance, monthly Excel downloads.

## File naming (renamed 2026-11-24)

### `data/raw/top50_beneficiary/`
Files were renamed from the NPCI original name to `YYYY_MM.xlsx`.

| Field | Original NPCI pattern | New pattern |
|-------|----------------------|-------------|
| Name | `Ecosystem-Statistics-UPI-Top-50-member-performance-<YYYY>-<Mon>-Beneficiary.xlsx` | `<YYYY>_<MM>.xlsx` |
| Example | `Ecosystem-Statistics-UPI-Top-50-member-performance-2025-Jan-Beneficiary.xlsx` | `2025_01.xlsx` |

- `<Mon>` is the 3-letter English month (Jan ... Dec), mapped to `01` ... `12`.
- The `Beneficiary` label is no longer in the filename. It is carried only by the folder name, so the loader must add a `side` column from the folder.
- Coverage: 24 files, `2024_11` to `2026_10`, no missing months.

### `data/raw/top50_remitter/`
Files were renamed the same way on 2026-11-24.

| Field | Original NPCI pattern | New pattern |
|-------|----------------------|-------------|
| Name | `Ecosystem-Statistics-UPI-Top-50-member-performance-<YYYY>-<Mon>-Remitter.xlsx` | `<YYYY>_<MM>.xlsx` |
| Example | `Ecosystem-Statistics-UPI-Top-50-member-performance-2025-Jan-Remitter.xlsx` | `2025_01.xlsx` |

- Coverage: 24 files, `2024_11` to `2026_10`, no missing months.
- `side` = remitter must come from the folder name.

### `data/raw/p2p_p2m/`
Files were renamed the same way on 2026-11-24.

| Field | Original NPCI pattern | New pattern |
|-------|----------------------|-------------|
| Name | `Ecosystem-Statistics-UPI-P2p-and-p2m-transactions-<YYYY>-<Mon>.xlsx` | `<YYYY>_<MM>.xlsx` |
| Example | `Ecosystem-Statistics-UPI-P2p-and-p2m-transactions-2025-Jan.xlsx` | `2025_01.xlsx` |

- Coverage: 24 files, `2024_11` to `2026_10`, no missing months. All 24 open in pandas.
- No duplicate files (MD5 checked). 2025_10 and 2025_11 are the same size (5,222 bytes) but different data.
- Layout (all 24 files): 4 rows x 7 cols. Row 0 title, rows 1-2 a **two-level header**
  (Total / P2P / P2M, each split into Volume (Mn) and Value (Cr)), row 3 = the single data row for that month.
- Numbers use **Indian digit grouping** stored as text (e.g. `27,27,790.68` Cr), so strip the commas before converting.
- The month in the `Month` cell matches the filename in all 24 files, but it is stored in **4 different formats**:
  - `Nov'24`, `May'25` (text with apostrophe)
  - `2024-12-01` (real date, day 1)
  - `2025-01-25`, `2025-02-25`, ... `2025-07-25` (Excel read "Jan-25" as **25 January**, so "25" became the day, not the year)
  - `Aug-25` ... `Oct-26` (text)
  - Decision: take the month from the **filename**, not this cell.
- File sizes vary (~5 KB to ~52 KB) even though every sheet is 4x7, so size reflects formatting, not data.

## Data quality issues
- **Corrupt file (resolved 2026-11-24):** the first Remitter 2024-Nov download was exactly 4,096 bytes and
  could not be opened ("File is not a zip file"), likely an interrupted download. It was replaced with a fresh NPCI
  download (`...-2024-Nov-Remitter.xlsx`, 13,148 bytes), verified to open (title row: "UPI Remitter Members - Top 50
  Members (Nov'24)"), and renamed to `2024_11.xlsx`.
- **File sizes jump across months** (e.g. ~9 KB in 2025-01, ~78 KB in 2025-10 to 2026-01, ~31 KB from 2026-02).
  The sheet layout or number of tables may have changed. Check before writing one loader for all months.

- **Wrong month in NPCI title row (open, documented 2026-11-25):** `audit_files.py` found 6 top50 files where the
  month in the title does not match the filename:

  | Folder | File | Title says |
  |--------|------|------------|
  | top50_beneficiary | 2025_02 | Jan'25 |
  | top50_beneficiary | 2025_05 | Apr'25 |
  | top50_beneficiary | 2025_06 | Jun'24 |
  | top50_beneficiary | 2025_07 | Dec'24 |
  | top50_beneficiary | 2026_08 | Jul'26 |
  | top50_remitter | 2026_08 | Jul'26 |

  How it was verified:
  1. Each file was compared with the file for the month its title claims. The data was different, so the file
     does not contain that month's data.
  2. All 6 were re-downloaded from NPCI. The fresh download has identical data (every row below the title) and the
     same wrong title, so the typo is NPCI's, not a download error.
  - **Caveat:** for `top50_beneficiary/2025_06` (title "Jun'24"), there is no 2024_06 file in our range to compare
    against, so the evidence is weaker: NPCI serves it as June 2025 and its data differs from our other months.

  Decision:
  - Raw files are kept **exactly as downloaded**. (The titles were briefly hand-edited in Excel; that was undone on
    2026-11-25 by restoring the NPCI originals.)
  - The 6 cases are listed in `KNOWN_TITLE_TYPOS` in `audit_files.py`, which reports them separately from
    unexpected mismatches.
  - The cleaning step takes the month from the **filename**, never from the title.

## Known differences between folders
- None in coverage: all 3 folders have 24 months, `2024_11` to `2026_10`.
- **Headers are not consistent across months** (from `docs/file_audit.csv`):
  - top50_remitter: 6 header versions. The bank column is `UPI Remitter Banks`, `UPI Remitter Members` or
    `upi_remitter_banks`, and the serial column is `Sr. No.`, `SrNo` or `Sr_No`. 2 files add `UDIR Auto Update SR%` and
    `UDIR Refund SR%` (10 cols instead of 8).
  - top50_beneficiary: 4 header versions (`Sr No.` vs `Sr.No.`, `banks` vs `Banks`). 1 file adds `UDIR Auto Update SR%`
    (8 cols), 1 file adds it plus 2 empty columns (10 cols).
  - p2p_p2m: 1 header version in all 24 files.
- Row counts are consistent: every top50 file is 52 rows (title + header + 50 banks), and every p2p file is 4 rows.

## Layout observed (Remitter 2024-11)
- One sheet (`Sheet126`; sheet names are not consistent, so read by position, not name).
- Row 0: title. Row 1: header. Data starts at row 2.
- Columns: Sr. No., upi_remitter_banks, Total Volume (In Mn), Approved %, BD %, TD%,
  Total Debit Reversal Count (In Mn), Debit Reversal Success %.
- Numbers are stored as text with commas and `%` signs (e.g. `4,182.13`, `93.11%`), so they must be cleaned before any math.

## Glossary (source: NPCI website, UPI Ecosystem Statistics glossary; copied 2026-11-27)
Definitions are quoted from NPCI, lightly formatted.

### Top 50 member performance (remitter / beneficiary files)
- **Remitter:** The account holder who is sending the money.
- **Beneficiary:** The account holder who is receiving money.
- **Remitter Bank:** The bank of the account holder who is sending the money.
- **Beneficiary Bank:** The bank of the account holder who is receiving money.
- **Business Decline (BD):** Transaction decline due to a customer entering an invalid PIN, incorrect beneficiary
  account etc., or due to other business reasons such as exceeding the per-transaction limit, exceeding the permitted
  count of transactions per day, exceeding the amount limit for the day etc. Any decline which is not because of a
  technical reason of the bank or NPCI is termed a Business Decline.
- **Technical Decline (TD):** Transaction decline due to technical reasons, such as unavailability of systems and
  network issues on the bank or NPCI side.
- **Debit Reversal Success %:** The % of total cases where a customer account may be debited and their bank is unable
  to confirm instantly the status of reversal of such a debit. When the reversal/credit is not processed instantly, it
  is processed manually by the bank as per the extant RBI guidelines.
- **Deemed Approved % (pending credit confirmation for UPI remittance transactions):** The percentage of total
  transactions where credit confirmations are not received online from the beneficiary bank. If the beneficiary
  account is not credited online, the transaction is processed manually by the beneficiary bank as per the extant RBI
  guidelines.
- **Remitter Bank - UDIR Auto Update SR%:** Success rate of failed transactions resolved online through UDIR APIs.
- **Remitter Bank - UDIR Refund SR%:** Success rate of refunds processed online through UDIR APIs.
- **Beneficiary Bank - UDIR Auto Update SR%:** Success rate of pending transactions resolved online through UDIR APIs.

### P2P and P2M file
- **P2P:** Payments made by a person to a person, i.e. peer-to-peer payments.
- **P2M:** Payments made by a person to a merchant, i.e. peer-to-merchant payments.

### Not defined by NPCI
- **"Total Volume"** is not defined in either glossary. NPCI does not say whether it counts all attempted
  transactions or only successful ones, in the top-50 files or in the national P2P/P2M file.

### What the files contain vs. what we keep (checked against `file_audit.csv`, 2026-11-27)
- All 24 remitter files have `Debit Reversal Count (In Mn)` and `Debit Reversal Success %`.
- All 24 beneficiary files have `Deemed Approved %`.
- `clean_upi.py` currently drops both (only bank, volume, Approved %, BD %, TD % are kept). Decision pending.

## Open question: top-50 remitter volume exceeds national volume (investigated 2026-11-27)
- Top-50 remitter `volume_mn` summed per month is **103.5%-109.6%** of national `total_vol_mn`, which is impossible
  if both count the same thing.
- `scripts/test.py`: weighting by approval (`volume_mn x approved_pct / 100`) gives **95.9%-97.3%** of national volume
  in every month, i.e. below 100%.
- **Working hypothesis (inference, not confirmed by NPCI):** top-50 volume counts *attempted* transactions (approved +
  declined), while the national figure counts *successful* transactions. The NPCI glossary does not state either
  definition.
- Cross-check: NPCI's Oct'26 volume chart shows total 25,466.7 Mn, P2P 37%, P2M 63%, which matches `national.csv`
  for 2026_10 (25,466.70 Mn; 36.8% / 63.2%). This confirms our cleaning, not the attempts-vs-successful definition.
- Unexplained: `approved_share` steps up from ~0.961 (2026_02) to ~0.973 (2026_03 onward), the same month the
  beneficiary/remitter ratio starts falling. Check whether the reporting or the bank list changed in 2026_03.
- **How to report it:** never present a top-50 bank's `volume_mn` as a share of national volume without this caveat.
  Use approved volume, or compare banks with each other within the top-50 data.

## Duplicate raw name in one side-month (Slice Small Finance Bank)
- "Slice Small Finance Bank Limited" appears twice in the remitter file for 2026_03
  (70.17 and 66.82 Mn) and 2026_06 (90.55 and 65.27 Mn).
- Checked in the raw files: each row's approved + BD + TD = 100%, all columns differ,
  and the rows sit at different ranks (34/36 and 32/38).
- Decision: treated as two member lines of one bank. Both kept; failed counts summed,
  rate recomputed from sums (March 0.402%, June 0.153%; averaging would give 0.405%
  and 0.175%). Those side-months have 49 distinct banks.
- Oddity: the first row of each month shares debit reversal 0.29 / 88.41%. Not used in
  Q1-Q4, left as is.

## Grain of `bank_perf_std` (checked 2026-12-10)
`bank_perf_std` (in `upi.db` and `data/processed/bank_perf_std.csv`) is **one row per raw NPCI row**, not one row
per bank per month. 2,400 rows; unique by (side, month, std_name): 2,398; unique by (side, month,
successor_name): 2,394.

| Case | Rows | Reason |
|---|---|---|
| Slice Small Finance Bank, remitter 2026_03 and 2026_06 | 2 rows, same `std_name` | NPCI lists the bank twice (see section above) |
| Andhra Pradesh Grameena Bank, 2024_11 and 2024_12, both sides | 2 rows, different `std_name` (AP Grameena Vikas, Andhra Pragathi), same `successor_name` | two separate banks before the 1 May 2025 RRB merger (see `bank_decisions.md`) |

**Rule for every query:**
- Before ranking or comparing, `GROUP BY side, month, <std_name or successor_name>`.
- `volume_mn`: `SUM`.
- `approved_pct`, `bd_pct`, `td_pct`: volume-weighted, i.e. `SUM(volume_mn * td_pct) / SUM(volume_mn)`.
  This equals "failed count summed, then divided by total volume". Never `AVG(td_pct)`, because that
  gives a small line the same weight as a large one.
- Check the result: the row count after grouping must equal the unique count above (2,398 or 2,394).
- Andhra 2024_11/12 grouped by `successor_name` is a pro-forma figure for two banks that were not yet
  merged. Label it as such and do not use it to claim growth across the merger.


## Coverage check against national volume (Step E)

**Method.** For each month, top-50 remitter volume (all members, and banks only with
is_bank = 'Y') divided by national volume. SQL: sql/step_e_coverage.sql.

**View test.** bank_month for Slice Small Finance Bank: 2026_03 = 136.99 Mn, 0.550 Mn
failed, 0.402%; 2026_06 = 155.82 Mn, 0.239 Mn failed, 0.153%. Matches the hand
calculation (sum counts, then divide; averaging the two rows would give 0.405% and 0.175%).

**Results (measured).**
- Coverage, all members: 103.5% to 109.6% (24 months).
- Coverage, banks only: 102.9% to 108.5%.
- Gap between the two (non-banks): 0.4 to 1.5 points, average about 0.8. Largest in
  2025_09, when three credit-card lines appeared in addition to Tri O Tech.

**Interpretation (inferred, not confirmed by NPCI).**
- Coverage is above 100% because top-50 volume counts attempts while national volume
  appears to count successful transactions.
- Coverage drifts up from about 103% to about 108%, consistent with a falling approved share.
- Non-banks explain under 1.5 points of the gap, so they are not the cause.

**Decision.** Bank rankings use is_bank = 'Y'. Non-bank members are kept in the
database and excluded from bank-level results.