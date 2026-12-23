# Analysis Plan

## Question
Which banks have the most technical failures, and which large banks have the highest failure rate?

## Scope
- Remitter side
- FY2025-26 (Apr 2025 to Mar 2026)
- Banks only (`is_bank = 'Y'`)

## Metric
- **Failed technical attempts** = volume × TD% ÷ 100, summed first.
- **Rate** = summed failures ÷ summed volume.

## "Large" Bank
- Top 20 by FY volume.
- Rates for small banks are noisy.

## Rule
- Rates are never averaged.

## Q1 results (measured, FY2025-26, remitter side, banks only)
- 866.9 Mn technical failures; overall rate 0.344%.
- Top 10 banks by failures = 71.2% of failures, 52.9% of volume. SBI = 31.6% of failures, 25.8% of volume.
- Rate among 20 largest banks: 0.034% (Axis) to 1.00% (Bank of India).
- Bank of India: Jun-Aug 2025 = ~64% of its yearly failures; Sep-Mar rate ~0.35%.
- J&K Bank: July 2025 spike (5.79%); ~0.75% without it.
- UP Gramin Bank: 1.2-2.0% Apr-Jul, 3.5-10.2% from Aug (sustained). Hypothesis: merger integration (not testable here).
- By type: Private 0.127%, Public 0.365%, Payments 0.530%, Regional Rural 2.393%.
- Checks: view reconciles to base table (SBI 274.11 Mn); rates recomputed; 7 banks have <12 months.
- Limits: TD includes NPCI-side issues; top-50 members only; pooled yearly rates hide spikes.

**Half-year check (Apr-Sep vs Oct-Mar), measured.**
- Above the 0.344% average in both halves: Fino (0.785 -> 0.756), Central Bank (0.699 -> 0.705),
  India Post (0.578 -> 0.570), Indian Overseas (0.444 -> 0.556). Together 13.6% of failures on 7.6% of volume.
- Improved: Bank of India 1.707 -> 0.375, J&K 1.803 -> 0.622, Kerala 2.422 -> 0.648, Andhra 3.836 -> 1.202.
- Worsened: UP Gramin 4.330 -> 6.231, NSDL 1.047 -> 1.979, Punjab & Sind 0.889 -> 1.386.
- Limit: two halves only; Slice has no first-half data.

**One-line answer.**
- In FY2025-26, State Bank of India had the most technical failures (31.6% of all, on 25.8% of volume). Among the 20 largest banks, the consistently highest failure rates were at Fino Payments Bank, Central Bank of India, India Post Payments Bank and Indian Overseas Bank (about 0.5 to 0.8% in both halves of the year, more than 10 times HDFC's 0.04%), while Bank of India's 1.0% came mostly from a bad first half.

## Q2 Plan

### Question
Do bank types differ in technical failure rate, or is it noise?

### Unit
One bank (its yearly rate from Q1).

### Groups
- Private (17)
- Public Sector (12)
- Regional Rural (8)
- Payments Bank (5)
- Small Finance (5)
- Foreign (2) and Co-operative (1) are too small to test, so describe them only.

### Tests
- **Kruskal-Wallis** ("does type matter at all?")
- Then pairwise **Mann-Whitney** with **Holm correction**.
- Report medians, not means, plus effect sizes.

### Why not a t-test
The rates are skewed and the groups are small.

### Robustness
- Repeat without UP Gramin.
- Repeat using the Oct to Mar rate only.

### Size check
Do bigger banks fail less? This is correlation, not causation.

**Q2 result (measured, FY2025-26, remitter, 47 banks in 5 types).**
- Bank type matters: Kruskal-Wallis p=0.00006, effect size epsilon^2=0.54 (large).
- Regional Rural (median 1.82%) is higher than Private (0.17%), Public (0.31%) and
  Small Finance (0.29%); Holm-adjusted p<0.02 in all three runs (full year, without UP Gramin, Oct-Mar only).
- Not robust: Rural vs Payments Bank. Borderline: Payments vs Private (p_holm 0.054-0.07).
- Private vs Public is NOT significantly different at bank level (p_holm 0.49), although
  pooled rates differ (0.127% vs 0.365%); pooled rates are dominated by a few very large, reliable banks.
- Larger banks tend to fail less (Spearman rho=-0.52; within Private rho=-0.72). Correlation only.
- Limits: 1 year, small groups, TD includes NPCI-side issues.


## Q3: trend (rules written before running)
- Question: is the technical decline (TD) rate improving or worsening over time?
- Scope: remitter side, banks only, fixed panel = banks present in every month.
- Metric: monthly pooled rate = sum(failed TD) / sum(volume). Never average rates.
- Comparison: last 12 months vs the 12 months before (same calendar months, so seasonality cancels).
- Also: Spearman trend, how many panel banks improved, split by bank type.
- Limit: TD includes NPCI-side issues, so a trend can reflect NPCI changes, not only banks.

**Q3 result (measured; fixed panel of 40 banks present in all 24 months, Nov 2024 - Oct 2026, remitter side).**
- Pooled technical decline rate: 0.395% (Nov 2024-Oct 2025) -> 0.283% (Nov 2025-Oct 2026), -28%.
- Without SBI: 0.331% -> 0.255% (-23%). The fall is not just the biggest bank.
- 27 of 40 banks improved; every bank type with 2+ panel banks improved.
- Largest improvers: Kerala Gramin (2.51 -> 0.47), Karnataka Grameena (2.76 -> 1.04), J&K Bank (1.95 -> 0.26).
- Worsened: ESAF SFB (0.59 -> 1.01), Central Bank of India (0.65 -> 1.01), PNB (0.24 -> 0.43).
- Oct 2026 spike (0.254% -> 0.458%): SBI 0.38% -> 1.09% explains ~88% of the extra failures
  (52.5 of 59.4 Mn); India Post 0.21% -> 1.15%. Rates match a public NPCI-based report (SBI 1.09%, India Post 1.15%).
  Cause unknown (TD includes NPCI-side issues; one 45-min SBI maintenance window announced for 3 Oct).
- Inferred, not tested: part of the fall is recovery from the Jun-Aug 2025 spike seen in Q1.
- Limits: panel excludes banks that left the Top-50 (only 4 rural banks qualify); monthly p-values are rough.
- Scope note: Q1 and Q2 use FY2025-26 (Apr 2025 - Mar 2026), so the Oct 2026 spike does not affect them.


## Q4: rupee recovery model (scenario; measured data plus labelled assumptions)

Question: if banks with a high technical failure rate matched a target rate, how many failed
payments, and how much payment value, would that recover?

Method (models/upi_rupee_recovery_model.xlsx):
1. Per bank (FY2025-26, remitter, banks only): avoidable failures = max(0, failed technical attempts - volume x target rate).
2. Value hit = avoidable failures x average payment value (about Rs 1,301; national table, total value / total volume, FY2025-26).
3. Never completed = value hit x (1 - retry success rate).

Inputs: MEASURED = bank volumes and failures, average payment value.
ASSUMED = target rate 0.165% (median private bank, Q2) and retry success 70% (no data).

Results (target 0.165%, retry 70%):
- 37 of 50 banks are above target. 524.8 Mn of 866.9 Mn failed attempts (60.5%) would not have failed.
- Value of those payments: Rs 68,279 crore. Never completed after retries: Rs 20,484 crore (scenario, not revenue).
- Concentrated: top 5 (SBI, Bank of India, India Post Payments Bank, UP Gramin, Central Bank) = 60.8% of
  avoidable failures; SBI alone 31.8%.
- By type: Public Sector 61%, Regional Rural 17% (on only 1.6% of volume), Payments Banks 14%, Private 6%.
- Sensitivity: never-completed value ranges from Rs 3,443 crore (target 0.35%, retry 90%) to
  Rs 41,629 crore (target 0.10%, retry 50%). The Rs figure is assumption-driven. The avoidable share and
  who it sits with depend on the target, not on the retry assumption.

Limits: technical declines include NPCI-side issues; one average payment value for all banks; failures are
attempts and users retry; 7 banks have under 12 months of data (counts undercounted, rates valid);
this is the value of payments, not revenue.