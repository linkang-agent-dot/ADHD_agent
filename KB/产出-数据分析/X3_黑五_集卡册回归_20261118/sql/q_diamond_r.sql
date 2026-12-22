WITH rl AS (SELECT user_id, CASE WHEN pay_price>=1000 THEN '1超R' WHEN pay_price>=200 THEN '2大R' WHEN pay_price>=50 THEN '3中R' WHEN pay_price>0 THEN '4小R' ELSE '5非R' END r FROM v1090.dl_user_pay_info WHERE partition_date='2026-11-15'),
a AS (SELECT user_id, cast(change_count AS bigint) g,
  CASE WHEN reason_id='shopitem_buy_item' AND (reason_sub_id LIKE '1602%' OR reason_sub_id LIKE '1603%') THEN 1 ELSE 0 END cb
  FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND created_at>=TIMESTAMP '2026-11-16 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00' AND asset_id='Item_1002' AND change_type='2')
SELECT COALESCE(rl.r,'5非R') r, count(DISTINCT a.user_id) u_all, sum(a.g) gems_all,
  count(DISTINCT CASE WHEN a.cb=1 THEN a.user_id END) u_cb, sum(CASE WHEN a.cb=1 THEN a.g ELSE 0 END) gems_cb
FROM a LEFT JOIN rl ON a.user_id=rl.user_id GROUP BY 1 ORDER BY 1