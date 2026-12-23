# UPI Bank Reliability Analysis

**Which banks cause the most UPI payment failures, which types of bank are worst, is it getting better, and what is fixing it worth?**

An analysis of two years of NPCI UPI bank-level statistics (50 banks, Nov 2024 to Oct 2026), written for a payments app's product or operations lead deciding where to focus retry logic, fallbacks and alerts. See [`docs/memo.md`](docs/memo.md). Built with SQL, Python and Excel.

Each finding is tagged **[measured]** (computed from the data), **[inferred]** (a reasoned explanation I did not test) or **[assumed]** (an input I chose and labelled).

## Key findings

1. **Failures are concentrated.** In FY2025-26 (Apr 2025 to Mar 2026), 10 banks account for 71% of technical failures on 53% of volume. SBI alone is 32% of failures on 26% of volume. **[measured]**
2. **Regional rural banks are clearly worse than other types.** Median failure rate: rural 1.82%, payments banks 0.77%, public sector 0.31%, small finance 0.29%, private 0.17%. The rural gap is statistically significant against private, public and small finance banks, and survives removing the worst outlier. **[measured]**
3. **Public vs private is not a proven difference** at bank level, even though pooled rates differ (0.365% vs 0.127%), because a few very large, reliable private banks dominate the pooled number. **[measured]**
4. **The failure rate fell over two years.** On a fixed panel of 40 banks, the rate went from 0.395% to 0.283% (-28%), or -23% without SBI. 27 of 40 banks improved. **[measured]** Part of this is recovery from a bad Jun-Aug 2025 patch. **[inferred]**
5. **One bank can move the national picture.** In October 2026 the panel rate rose from 0.254% to 0.458%. SBI (0.38% to 1.09%) explains about 88% of the extra failures. The cause is unknown. **[measured]**
6. **About 60% of failures would be avoidable** if every bank above the private-bank median (0.165%) matched it. At an average payment of about ₹1,301 that is ₹68,279 crore of payments hit, and ₹20,484 crore never completed if 70% of failed payments succeed on retry. The ₹ figure ranges from ₹3,443 to ₹41,629 crore across the assumptions tested. **[measured count, assumed target and retry rate]**

![Technical failure rate by bank type](results/q2_dot_plot.png)

![Monthly technical decline rate, fixed panel](results/q3_trend.png)

## Questions and answers

| # | Question | Answer in one line | Details |
|---|---|---|---|
| Q1 | Which banks have the most technical failures, and which large banks fail most often? | SBI has the most failures. Among the 20 largest banks, Fino, Central Bank, India Post Payments Bank and Indian Overseas Bank stay high (about 0.4% to 0.8%) in both halves of the year, against 0.03% for Axis and 0.04% for HDFC. | `sql/q1_*.sql`, `results/q1_bank_ranking.csv` |
| Q2 | Do bank types differ, or is it noise? | Yes. Rural is clearly worse. Public vs private is not significant. | `scripts/q2_bank_type_test.py` |
| Q3 | Is it improving? | Yes, down 28% on a fixed panel, with an SBI-driven spike in Oct 2026. | `scripts/q3_trend.py` |
| Q4 | What is fixing it worth? | About 60% of failures avoidable; value depends heavily on stated assumptions. | `models/upi_rupee_recovery_model.xlsx` |

The full rules written before each analysis, and the results, are in [`docs/analysis_plan.md`](docs/analysis_plan.md).

## Data

NPCI UPI Ecosystem Statistics (public): the **Top 50 Member Performance** tables (remitter and beneficiary banks, monthly) and the **P2P / P2M monthly totals**.

Metrics per bank per month: total volume (Mn), approved %, business decline % (BD) and technical decline % (TD).

- **Technical decline** means the payment failed for a technical reason at the bank or at NPCI. The statistics do not separate the two, so a high rate ranks banks but does not prove the bank is at fault.
- The raw files are **not** in this repository. Download them from the [NPCI UPI Ecosystem Statistics page](https://www.npci.org.in/product/ecosystem-statistics/upi) and put them in `data/raw/`. See `docs/data_notes.md` for the expected files.

## Method (the parts that matter)

- **Failures are counted, then rates are recomputed.** Failed technical attempts = volume x TD% / 100. I sum failures and volumes and divide. I never average percentages, because that gives the wrong answer when banks differ in size.
- **Bank names are standardised.** NPCI's labels change between months. I mapped 132 raw labels to 66 entities (60 banks, 6 non-bank issuers) and grouped them into 61 successor groups, following the RBI "One State One RRB" merger of regional rural banks (effective 1 May 2025). Every decision is recorded in [`docs/bank_decisions.md`](docs/bank_decisions.md).
- **The remitter side only.** Remitter and beneficiary sides are never added together.
- **Banks missing from a month are treated as missing, not zero.** The Top-50 is a rank list, so a bank can drop below the cutoff.
- **Statistics:** Kruskal-Wallis and Mann-Whitney tests (rates are skewed and groups small), Holm correction for 10 comparisons, rank-biserial effect sizes, and robustness reruns (without UP Gramin, and second half of the year only).
- **Trend:** a fixed panel of banks present in all 24 months, so banks entering or leaving the Top-50 do not distort the trend. Two equal 12-month blocks that cover the same calendar months, so seasonality cancels.

## How to reproduce

```text
pip install pandas scipy matplotlib openpyxl
```

1. Put the downloaded NPCI files in `data/raw/`.
2. `python scripts/clean_upi.py` builds the cleaned tables and `data/processed/upi.db`.
3. `python scripts/apply_bank_map.py` applies `data/bank_name_map.csv` and writes the `bank_perf_std` table.
4. Run `sql/00_views.sql` in SQLite (DB Browser for SQLite works) to create the `bank_month` view.
5. Run the `sql/q1_*.sql` queries and export results to `results/`.
6. `python scripts/q2_bank_type_test.py`, then `python scripts/q2_dot_plot.py`.
7. Run `sql/q3_panel_bank_month.sql`, export to `results/q3_panel_bank_month.csv`, then `python scripts/q3_trend.py` and `python scripts/q3_checks.py`.
8. Open `models/upi_rupee_recovery_model.xlsx` to explore the Q4 scenario.

## Repository layout

```text
data/bank_name_map.csv      the bank-name decisions (66 entities, 61 successor groups)
docs/                       analysis plan and results, bank decisions, data notes, data issues log
scripts/                    cleaning, name mapping, statistical tests, trend, charts
sql/                        views and the Q1 and Q3 queries
results/                    output tables and charts
models/                     the rupee recovery Excel model
```

## Limitations

- Technical declines include NPCI-side issues, so findings rank banks and do not assign blame.
- Top-50 volume counts attempts, while national volume appears to count successful transactions **[inferred]**, so the two are not directly comparable.
- Seven banks have fewer than 12 months in FY2025-26, so their failure totals are undercounted (their rates are valid). Only 4 rural banks are present in all 24 months, so the Q3 panel is thin for rural.
- Q2 uses one year and small groups (5 to 17 banks per type). The monthly p-values in Q3 are rough because months are not independent.
- The rupee model values payments, not revenue. It uses one average payment value for all banks, and the retry rate is assumed because no retry data exists.
- The cause of the UP Gramin rise (about 1-2% in early FY2025-26 to 3.5-10% later) is a hypothesis only (merger integration).

## About

Divya Kapse. B.Tech in Computer Science, Pandit Deendayal Energy University (GPA 9.02). Six months at Jio Platforms working on speech data pipelines. Looking for Data/Business Analyst roles in fintech in Pune and Hyderabad.

[GitHub](https://github.com/kapsedivya31) · [LinkedIn](https://www.linkedin.com/in/divya-31-kapse/) · divyakapse31@gmail.com