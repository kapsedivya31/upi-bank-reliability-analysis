WITH h AS (
  SELECT successor_name,
         CASE WHEN month <= '2025_09' THEN 'H1' ELSE 'H2' END AS half,
         SUM(volume_mn) AS vol, SUM(failed_td_mn) AS failed
  FROM bank_month
  WHERE side='remitter' AND fy='FY2025-26' AND is_bank='Y'
  GROUP BY successor_name, half
)
SELECT successor_name,
  ROUND(100.0*SUM(failed)/SUM(vol),3) AS fy_rate,
  ROUND(100.0*SUM(CASE WHEN half='H1' THEN failed END)/SUM(CASE WHEN half='H1' THEN vol END),3) AS h1_rate_apr_sep,
  ROUND(100.0*SUM(CASE WHEN half='H2' THEN failed END)/SUM(CASE WHEN half='H2' THEN vol END),3) AS h2_rate_oct_mar
FROM h GROUP BY successor_name ORDER BY fy_rate DESC;