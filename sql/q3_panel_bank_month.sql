WITH base AS (
  SELECT month, successor_name, bank_type, volume_mn, failed_td_mn
  FROM bank_month
  WHERE side = 'remitter' AND is_bank = 'Y'
),
panel AS (
  SELECT successor_name
  FROM base
  GROUP BY successor_name
  HAVING COUNT(DISTINCT month) = (SELECT COUNT(DISTINCT month) FROM base)
)
SELECT month, successor_name, bank_type, volume_mn, failed_td_mn
FROM base
WHERE successor_name IN (SELECT successor_name FROM panel)
ORDER BY month, successor_name;