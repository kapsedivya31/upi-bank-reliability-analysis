# UPI bank reliability: memo for a payments app

Dec 23, 2026 · @Divya Kapse

UPI technical failures are concentrated in a few places: regional rural banks, four large banks, and SBI’s month-to-month swings. Treat those as a watch list, and never judge a bank on a single month. This memo is for the product or operations lead of a payments app, and uses NPCI bank statistics for FY2025-26 (Apr 2025 to Mar 2026).

## What to do

1. **Give a watch list stronger retry and fallback handling.** Regional rural banks (median failure rate 1.82%, against 0.17% for private banks) and four large banks that stayed high in both halves of the year: Fino Payments Bank, Central Bank of India, India Post Payments Bank and Indian Overseas Bank (about 0.4% to 0.8%). For these users, retry automatically and offer another linked account or payment method.
2. **Track every bank monthly, not yearly.** SBI went from 0.38% to 1.09% in October 2026 and explains about 88% of that month’s extra failures. Bank of India’s high yearly rate came mostly from Jun to Aug 2025, and it ran near 0.35% from Sep 2025 to Mar 2026. Suggested rule (my proposal, not tested): flag a bank when its monthly rate is more than double its previous three months.
3. **Size the prize with a range, not one number.** If every bank above 0.165% (the private-bank median) matched it, about 60% of failures would not have happened. In rupees that is ₹3,443 to ₹41,629 crore of payments that never complete, depending on the retry rate and target you assume.

## Evidence

FY2025-26, remitter side, banks only. Rates are pooled (total failures divided by total volume).

| Group | Failure rate | Share of all failures | Share of volume |
| --- | --- | --- | --- |
| All 50 banks | 0.344% | 100% | 100% |
| SBI | 0.421% | 31.6% | 25.8% |
| Fino, Central Bank, India Post Payments Bank, Indian Overseas Bank | 0.613% | 13.6% | 7.6% |
| Regional rural banks (8) | 2.393% | 10.9% | 1.6% |
| Private banks (17) | 0.127% | 10.3% | 28.1% |

The 10 banks with the most failures hold 71% of all failures on 53% of volume. The rural gap is statistically significant against private, public and small finance banks, and holds with the worst outlier (UP Gramin Bank) removed.

## What this cannot tell you

- **Who is at fault.** Technical declines include problems at NPCI as well as at the bank, and the statistics do not separate them. The ranking shows where failures happen, not who caused them.
- **Your own failure rate.** These are national bank-level figures, so your app’s own logs may differ.
- **The cause of any spike.** The October 2026 SBI jump and the UP Gramin rise (about 1% to 2% early in the year, 3.5% to 10% later) have no confirmed cause. Merger integration is a guess for UP Gramin.
- **Revenue.** The rupee figures are the value of payments that hit a failure, using one average payment of about ₹1,301 and an assumed 70% retry success. They are not lost revenue.

## Next step

Compare this ranking with your own payment logs by bank for the last 12 months. If the same banks stand out, set the retry and alert rules above. If they do not, the gap is worth understanding before acting.
