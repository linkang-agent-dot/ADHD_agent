SELECT user_id, max_by(server_id, created_at) sid,
 sum(case when change_type='1' and asset_id<>'Item_230007' and reason_id NOT IN ('shopitem_buy_item') then TRY_CAST(change_count AS bigint) else 0 end) got_free,
 sum(case when change_type='1' and asset_id<>'Item_230007' and reason_id='shopitem_buy_item' then TRY_CAST(change_count AS bigint) else 0 end) got_shop,
 sum(case when change_type='1' and asset_id<>'Item_230007' and reason_id='buy_gift' then TRY_CAST(change_count AS bigint) else 0 end) got_gift,
 sum(case when change_type='2' and asset_id<>'Item_230007' and reason_id='use_item' then TRY_CAST(change_count AS bigint) else 0 end) opened,
 sum(case when change_type='1' and asset_id='Item_230007' then TRY_CAST(change_count AS bigint) else 0 end) coin_in,
 sum(case when change_type='2' and asset_id='Item_230007' then TRY_CAST(change_count AS bigint) else 0 end) coin_out
FROM v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-10-05' AND '2026-10-11' AND asset_id IN ('Item_230000','Item_230001','Item_230002','Item_230003','Item_230004','Item_230005','Item_230006','Item_230007')
GROUP BY 1
