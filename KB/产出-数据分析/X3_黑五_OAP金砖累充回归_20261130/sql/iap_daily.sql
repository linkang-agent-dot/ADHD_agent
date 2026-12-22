-- 游戏内真金付费（非 TOKEN 订单）按北京 08:00 日切的日序列：收入 / 付费人数 / 单数（全服）
SELECT CAST(date(created_at - interval '8' hour) AS varchar) d, count(DISTINCT user_id) u, count(*) n, sum(pay_price) rev
FROM v1090.ods_user_order
WHERE partition_date>='{PD0}' AND pay_status=1 AND actual_charge>0 AND currency_type<>'TOKEN'
  AND created_at>=TIMESTAMP '{P0}' AND created_at<TIMESTAMP '{E}'
GROUP BY 1 ORDER BY 1
