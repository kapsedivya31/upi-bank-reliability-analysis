WITH fy AS (
  SELECT successor_name,
         SUM(volume_mn) AS volume_mn, SUM(failed_td_mn) AS failed_td_mn
  FROM bank_month
  WHERE side = 'remitter' AND fy = 'FY2025-26' AND is_bank = 'Y'
  GROUP BY successor_name
), top10 AS (
  SELECT volume_mn, failed_td_mn FROM fy ORDER BY failed_td_mn DESC LIMIT 10
)
SELECT ROUND(100.0 * (SELECT SUM(failed_td_mn) FROM top10) / (SELECT SUM(failed_td_mn) FROM fy), 1) AS top10_share_of_failures_pct,
       ROUND(100.0 * (SELECT SUM(volume_mn)    FROM top10) / (SELECT SUM(volume_mn)    FROM fy), 1) AS top10_share_of_volume_pct,
       ROUND(100.0 * (SELECT SUM(failed_td_mn) FROM fy)    / (SELECT SUM(volume_mn)    FROM fy), 3) AS all_banks_td_rate_pct,
       ROUND((SELECT SUM(failed_td_mn) FROM fy), 1) AS total_failed_mn;