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

