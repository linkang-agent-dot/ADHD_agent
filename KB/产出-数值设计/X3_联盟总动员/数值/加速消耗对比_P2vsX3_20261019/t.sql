SELECT a.reason_sub_id, count(*) n, sum(TRY_CAST(a.change_count AS bigint)) cds FROM v1041.ods_user_asset a
WHERE a.partition_date BETWEEN '2026-10-06' AND '2026-10-18' AND a.change_type='1' AND a.asset_id='11151001' AND a.reason_sub_id LIKE '%basic_CDs'
GROUP BY 1 ORDER BY 1
