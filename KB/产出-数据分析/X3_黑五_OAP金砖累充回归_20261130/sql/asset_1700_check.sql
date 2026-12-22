-- 三方对账用：ods_user_asset web_charge 按北京 08:00 日切（应 ≈ token_money_charge 到账，差额 = ETL/打点差）
SELECT CAST(date(created_at - interval '8' hour) AS varchar) d, count(*) n, count(DISTINCT user_id) u, sum(CAST(change_count AS bigint)) g
FROM v1090.ods_user_asset
WHERE partition_date>='{PD0}' AND asset_id='Item_1700' AND reason_id='web_charge' AND change_type='1'
  AND created_at>=TIMESTAMP '{P0}' AND created_at<TIMESTAMP '{E}'
GROUP BY 1 ORDER BY 1
