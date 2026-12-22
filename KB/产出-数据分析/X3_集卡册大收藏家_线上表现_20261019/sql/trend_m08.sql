SELECT substr(partition_date,1,7) m, count(distinct partition_date) days,
 count(distinct case when change_type='2' and reason_id='use_item' then user_id end) openers,
 sum(case when change_type='2' and reason_id='use_item' then TRY_CAST(change_count AS bigint) else 0 end) opened,
 count(distinct case when change_type='1' then user_id end) receivers,
 sum(case when change_type='1' then TRY_CAST(change_count AS bigint) else 0 end) got
FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-08-01' AND '2026-08-31' AND asset_id IN ('Item_230000','Item_230001','Item_230002','Item_230003','Item_230004','Item_230005','Item_230006')
GROUP BY 1
