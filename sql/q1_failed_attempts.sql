WITH fy AS (
  SELECT successor_name, bank_type,
         COUNT(DISTINCT month) AS months,
         SUM(volume_mn)    AS volume_mn,
         SUM(failed_td_mn) AS failed_td_mn
  FROM bank_month
  WHERE side = 'remitter' AND fy = 'FY2025-26' AND is_bank = 'Y'
  GROUP BY successor_name, bank_type
), r AS (
  SELECT *,
         100.0 * failed_td_mn / volume_mn AS td_rate_pct,
         RANK() OVER (ORDER BY volume_mn DESC)    AS volume_rank,
         RANK() OVER (ORDER BY failed_td_mn DESC) AS failed_rank
  FROM fy
)
SELECT successor_name, bank_type, months,
       ROUND(volume_mn, 0)    AS volume_mn,
       ROUND(failed_td_mn, 2) AS failed_td_mn,
       ROUND(td_rate_pct, 3)  AS td_rate_pct,
       failed_rank, volume_rank,
       CASE WHEN volume_rank <= 20
            THEN RANK() OVER (PARTITION BY (volume_rank <= 20) ORDER BY td_rate_pct DESC)
       END AS worst_rate_rank_among_top20,
       ROUND(100.0 * failed_td_mn / SUM(failed_td_mn) OVER (), 1) AS share_of_failed_pct
FROM r
ORDER BY failed_td_mn DESC;