SELECT user_id,
 sum(case when asset_id='Item_230003' then TRY_CAST(change_count AS bigint) else 0 end) o3,
 sum(case when asset_id='Item_230004' then TRY_CAST(change_count AS bigint) else 0 end) o4,
 sum(case when asset_id='Item_230005' then TRY_CAST(change_count AS bigint) else 0 end) o5,
 sum(case when asset_id='Item_230000' then TRY_CAST(change_count AS bigint) else 0 end) p3,
 sum(case when asset_id='Item_230001' then TRY_CAST(change_count AS bigint) else 0 end) p4,
 sum(case when asset_id='Item_230002' then TRY_CAST(change_count AS bigint) else 0 end) p5,
 min(partition_date) first_d
FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-08-01' AND '2026-08-31' AND change_type='2' AND reason_id='use_item'
 AND asset_id IN ('Item_230000','Item_230001','Item_230002','Item_230003','Item_230004','Item_230005')
GROUP BY 1
