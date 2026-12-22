WITH rl AS (SELECT user_id, CASE WHEN pay_price>=1000 THEN '1超R' WHEN pay_price>=200 THEN '2大R' WHEN pay_price>=50 THEN '3中R' WHEN pay_price>0 THEN '4小R' ELSE '5非R' END r FROM v1090.dl_user_pay_info WHERE partition_date='2026-11-15')
SELECT COALESCE(rl.r,'5非R') r, split_part(a.reason_sub_id,'_',1) shop, count(DISTINCT a.user_id) u, sum(cast(a.change_count AS bigint)) gems
FROM v1090.ods_user_asset a LEFT JOIN rl ON a.user_id=rl.user_id
WHERE a.partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND a.created_at>=TIMESTAMP '2026-11-16 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00' AND a.asset_id='Item_1002' AND a.change_type='2' AND a.reason_id='shopitem_buy_item'
AND (a.reason_sub_id LIKE '1602%' OR a.reason_sub_id LIKE '1603%') GROUP BY 1,2 ORDER BY 2,1