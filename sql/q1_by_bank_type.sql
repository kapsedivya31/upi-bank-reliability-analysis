WITH fy AS (
  SELECT successor_name, bank_type, SUM(volume_mn) AS volume_mn, SUM(failed_td_mn) AS failed_td_mn
  FROM bank_month WHERE side='remitter' AND fy='FY2025-26' AND is_bank='Y'
  GROUP BY successor_name, bank_type)
SELECT bank_type, COUNT(*) AS banks, ROUND(SUM(volume_mn),0) AS volume_mn,
       ROUND(SUM(failed_td_mn),1) AS failed_td_mn,
       ROUND(100.0*SUM(failed_td_mn)/SUM(volume_mn),3) AS td_rate_pct,
       ROUND(100.0*SUM(failed_td_mn)/(SELECT SUM(failed_td_mn) FROM fy),1) AS share_of_failures_pct,
       ROUND(100.0*SUM(volume_mn)/(SELECT SUM(volume_mn) FROM fy),1) AS share_of_volume_pct
FROM fy GROUP BY bank_type ORDER BY td_rate_pct DESC;