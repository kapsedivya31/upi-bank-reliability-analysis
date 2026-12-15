WITH m AS (
  SELECT successor_name, month, volume_mn, failed_td_mn FROM bank_month
  WHERE side='remitter' AND fy='FY2025-26' AND is_bank='Y'
), t AS (
  SELECT successor_name, SUM(volume_mn) AS vol_fy, SUM(failed_td_mn) AS fail_fy FROM m GROUP BY successor_name
)
SELECT m.successor_name,
       ROUND(100.0 * t.fail_fy / t.vol_fy, 3) AS fy_rate_pct,
       ROUND(MIN(100.0 * m.failed_td_mn / m.volume_mn), 3) AS lowest_month_pct,
       ROUND(MAX(100.0 * m.failed_td_mn / m.volume_mn), 3) AS highest_month_pct,
       ROUND(100.0 * MAX(m.failed_td_mn) / t.fail_fy, 1) AS worst_month_share_pct
FROM m JOIN t ON t.successor_name = m.successor_name
GROUP BY m.successor_name, t.vol_fy, t.fail_fy
ORDER BY worst_month_share_pct DESC;