-- 游戏内真金付费（非 TOKEN 订单）按 人 × 北京 08:00 日切的日：DID / R 级 / 窗口聚合都在 compute.py 里按日归窗
-- ☠ 人×日 行数可能逼近 50,000 上限：按 mod(user_id, 2) 分两片（compute.py 合并），任一片 = 50000 即截断
SELECT user_id, CAST(date(created_at - interval '8' hour) AS varchar) d, count(*) n, sum(pay_price) rev
FROM v1090.ods_user_order
WHERE partition_date>='{PD0}' AND pay_status=1 AND actual_charge>0 AND currency_type<>'TOKEN'
  AND created_at>=TIMESTAMP '{P0}' AND created_at<TIMESTAMP '{E}' AND mod(CAST(user_id AS bigint), 2)={SHARD}
GROUP BY 1,2
