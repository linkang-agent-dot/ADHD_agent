-- P2 节日宴会 21129531 数仓口径（TRINO_AWS, v1041）2026-11-03；窗口 2026-08-26~09-02（周年庆）
-- reason_id: festival_feast_cook/_donate/_exchange_food/_use_food_bag/_cook_lv_up_reward + event_cooking_cook/_exam
-- 1) 逐日参与
SELECT partition_date d, reason_id, count(*) n, count(distinct user_id) u, count(distinct server_id) s
FROM v1041.ods_user_asset WHERE partition_date >= '2026-08-01'
 AND (reason_id LIKE 'festival_feast%' OR reason_id LIKE 'event_cooking%') GROUP BY 1,2 ORDER BY 1,2;
-- 2) 厨师最高等级分布（reason_sub_id = 升到的等级配置 ID 2186000x）
SELECT mx, count(*) u FROM (SELECT user_id, max(reason_sub_id) mx FROM v1041.ods_user_asset
 WHERE partition_date BETWEEN '2026-08-26' AND '2026-09-02' AND reason_id='festival_feast_cook_lv_up_reward' GROUP BY 1) GROUP BY 1 ORDER BY 1;
-- 3) 食材袋111130154 / 兑换币111130159 / 神秘食材111130152 流向
SELECT asset_id, change_type, reason_id, sum(change_count) c, count(distinct user_id) u FROM v1041.ods_user_asset
WHERE partition_date BETWEEN '2026-08-26' AND '2026-09-02' AND asset_id IN ('111130154','111130159','111130152') GROUP BY 1,2,3;
-- 4) 付费：礼包 2013900001~016 + 做菜BP 2013450107
SELECT split_part(iap_id,'_',1) t, min(pay_price) p, count(*) n, count(distinct user_id) u, sum(pay_price) rev
FROM v1041.ods_user_order WHERE pay_status=1 AND partition_date BETWEEN '2026-08-20' AND '2026-09-05'
 AND (split_part(iap_id,'_',1) BETWEEN '2013900001' AND '2013900016' OR split_part(iap_id,'_',1)='2013450107') GROUP BY 1 ORDER BY 1;
-- 5) 部署服同窗口大盘（节日 = dim_iap.iap_type='混合-节日活动'）
WITH s AS (SELECT DISTINCT server_id FROM v1041.ods_user_asset WHERE partition_date BETWEEN '2026-08-26' AND '2026-09-02' AND reason_id='festival_feast_cook')
SELECT count(distinct o.user_id) payers, sum(o.pay_price) rev, sum(CASE WHEN d.iap_type='混合-节日活动' THEN o.pay_price END) fest_rev
FROM v1041.ods_user_order o JOIN s ON o.server_id=s.server_id LEFT JOIN v1041.dim_iap d ON d.iap_id=o.iap_id
WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-08-26' AND '2026-09-02';
