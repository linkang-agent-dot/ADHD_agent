-- 7 套候选皮：每人首次获得 + 注册 + 最后登录 + 至今累计付费（剔测试号 2105947）
WITH g AS (
  SELECT asset_id, user_id, min(created_at) t_get, min_by(reason_id, created_at) reason
  FROM iceberg.v1090.ods_user_asset
  WHERE asset_id IN ('Item_5304002','Item_5304003','Item_5302802','Item_5302801','Item_530311','Item_5303201','Item_5303503')
    AND change_type='1' AND CAST(user_id AS varchar) <> '2105947'
  GROUP BY 1,2),
reg AS (SELECT user_id, min(created_at) t_reg FROM iceberg.v1090.ods_user_register WHERE user_id IN (SELECT user_id FROM g) GROUP BY 1),
lg AS (SELECT user_id, max(partition_date) last_login FROM iceberg.v1090.ods_user_login
       WHERE partition_date >= '2026-10-14' AND user_id IN (SELECT user_id FROM g) GROUP BY 1),
od AS (SELECT CAST(user_id AS varchar) uid, sum(pay_price) ltv FROM iceberg.v1090.ods_user_order
       WHERE pay_status=1 AND TRY_CAST(actual_charge AS double) > 0 AND CAST(user_id AS varchar) IN (SELECT CAST(user_id AS varchar) FROM g) GROUP BY 1)
SELECT g.asset_id, g.user_id, g.reason, g.t_get, reg.t_reg, date_diff('day', date(reg.t_reg), date(g.t_get)) life_day,
       lg.last_login, COALESCE(od.ltv,0) ltv
FROM g LEFT JOIN reg ON g.user_id=reg.user_id LEFT JOIN lg ON g.user_id=lg.user_id
LEFT JOIN od ON CAST(g.user_id AS varchar)=od.uid
