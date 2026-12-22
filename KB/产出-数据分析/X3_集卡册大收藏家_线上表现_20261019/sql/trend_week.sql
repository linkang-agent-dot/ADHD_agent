SELECT date_format(date_trunc('week', date(partition_date)),'%Y-%m-%d') wk, count(distinct user_id) openers, sum(TRY_CAST(change_count AS bigint)) opened
FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-06-01' AND '2026-10-18' AND asset_id IN ('Item_230003','Item_230004','Item_230005') AND change_type='2' AND reason_id='use_item'
GROUP BY 1 ORDER BY 1
