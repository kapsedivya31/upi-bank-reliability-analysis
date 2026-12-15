SELECT successor_name, month, ROUND(volume_mn,0) AS volume_mn, ROUND(td_rate_pct,3) AS td_rate_pct
FROM bank_month
WHERE side='remitter' AND fy='FY2025-26'
  AND successor_name IN ('Uttar Pradesh Gramin Bank','Bank of India','Jammu & Kashmir Bank')
ORDER BY successor_name, month;