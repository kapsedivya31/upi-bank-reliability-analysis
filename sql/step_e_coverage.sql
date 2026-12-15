SELECT b.month,
       ROUND(SUM(b.volume_mn),0) AS top50_all,
       ROUND(SUM(CASE WHEN b.is_bank='Y' THEN b.volume_mn END),0) AS top50_banks,
       ROUND(n.total_vol_mn,0) AS national_mn,
       ROUND(100.0*SUM(b.volume_mn)/n.total_vol_mn,1) AS cov_all_pct,
       ROUND(100.0*SUM(CASE WHEN b.is_bank='Y' THEN b.volume_mn END)/n.total_vol_mn,1) AS cov_banks_pct
FROM bank_perf_std b JOIN national n ON n.month = b.month
WHERE b.side = 'remitter'
GROUP BY b.month ORDER BY b.month;