SELECT ROUND(SUM(volume_mn * td_pct / 100.0), 2) AS failed_td_mn, ROUND(SUM(volume_mn), 0) AS volume_mn
FROM bank_perf_std
WHERE side='remitter' AND fy='FY2025-26' AND successor_name='State Bank of India';