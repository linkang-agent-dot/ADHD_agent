-- 英雄本体拥有（本体+晋升形态按前10字符合并去重）× 近7天登录(WAU, >=2026-10-14)；剔测试号
WITH h AS (SELECT DISTINCT substr(asset_id,1,10) base, user_id FROM iceberg.v1090.ods_user_asset
           WHERE change_type='1' AND asset_id IN ('Item_50028','Item_50031','Item_500311','Item_50032','Item_500321','Item_50035','Item_50040')
             AND CAST(user_id AS varchar) <> '2105947'),
w AS (SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_login WHERE partition_date >= '2026-10-14')
SELECT h.base, count(*) owners_all, count(w.user_id) owners_in_wau, (SELECT count(*) FROM w) wau
FROM h LEFT JOIN w ON h.user_id=w.user_id GROUP BY 1 ORDER BY 1
