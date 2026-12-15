CREATE VIEW IF NOT EXISTS bank_month AS
SELECT month, fy, side, successor_name, bank_type, is_bank,
       SUM(volume_mn) AS volume_mn,
       SUM(volume_mn * td_pct / 100.0) AS failed_td_mn,
       SUM(volume_mn * bd_pct / 100.0) AS failed_bd_mn,
       SUM(volume_mn * td_pct / 100.0) * 100.0 / SUM(volume_mn) AS td_rate_pct
FROM bank_perf_std
GROUP BY month, fy, side, successor_name, bank_type, is_bank;