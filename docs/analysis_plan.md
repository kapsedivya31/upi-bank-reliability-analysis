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


