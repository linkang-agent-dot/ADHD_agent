-- 转盘渠道获得者：所在期窗口（开服第N天起4天）内的转盘消耗券数、折算次数、转盘券礼包花费、窗口总付费
WITH g AS (
  SELECT asset_id, user_id, min_by(server_id, created_at) sid, min(created_at) t_get
  FROM iceberg.v1090.ods_user_asset
  WHERE asset_id IN ('Item_530592','Item_530593','Item_530594') AND change_type='1' AND reason_id='activity_reward'
  GROUP BY 1,2),
srv AS (SELECT server_id, min(min_register_time) t_open FROM iceberg.v1090.dl_server_login_info
        WHERE min_register_time IS NOT NULL AND server_id <> '' GROUP BY 1),
w AS (SELECT g.*, 
        date_add('hour', 8, CAST(date(date_add('hour', -8, srv.t_open)) AS timestamp)) + 
          (CASE g.asset_id WHEN 'Item_530592' THEN INTERVAL '11' DAY WHEN 'Item_530593' THEN INTERVAL '32' DAY ELSE INTERVAL '53' DAY END) ws
      FROM g JOIN srv ON CAST(g.sid AS varchar)=CAST(srv.server_id AS varchar)),
w2 AS (SELECT w.*, w.ws + INTERVAL '4' DAY we FROM w),
packs AS (SELECT DISTINCT reason_sub_id iap FROM iceberg.v1090.ods_user_asset
          WHERE asset_id='Item_1067' AND change_type='1' AND reason_id='buy_gift' AND partition_date>='2026-08-01'),
tk AS (SELECT w2.asset_id, w2.user_id,
         sum(TRY_CAST(a.change_count AS bigint)) tickets,
         sum(CASE TRY_CAST(a.change_count AS bigint) WHEN 9 THEN 10 WHEN 90 THEN 100 ELSE TRY_CAST(a.change_count AS bigint) END) spins_paid,
         sum(CASE WHEN a.created_at <= w2.t_get THEN TRY_CAST(a.change_count AS bigint) ELSE 0 END) tickets_to_get,
         array_join(array_agg(DISTINCT a.reason_sub_id), ',') subs
       FROM w2 JOIN iceberg.v1090.ods_user_asset a ON a.user_id=w2.user_id AND a.asset_id='Item_1067' AND a.change_type='2' AND a.reason_id='lucky_wheel'
         AND a.created_at >= w2.ws AND a.created_at < w2.we AND a.partition_date >= '2026-08-01'
       GROUP BY 1,2),
od AS (SELECT w2.asset_id, w2.user_id,
         sum(o.pay_price) pay_window,
         sum(CASE WHEN o.iap_id IN (SELECT iap FROM packs) THEN o.pay_price ELSE 0 END) pay_ticketpack_window,
         sum(CASE WHEN o.iap_id IN (SELECT iap FROM packs) AND o.created_at <= w2.t_get THEN o.pay_price ELSE 0 END) pay_ticketpack_to_get
       FROM w2 JOIN iceberg.v1090.ods_user_order o ON CAST(o.user_id AS varchar)=CAST(w2.user_id AS varchar)
         AND o.created_at >= w2.ws AND o.created_at < w2.we AND o.partition_date >= '2026-08-01'
       WHERE o.pay_status=1 AND TRY_CAST(o.actual_charge AS double) > 0
       GROUP BY 1,2)
SELECT w2.asset_id, w2.user_id, w2.sid, w2.ws, w2.t_get, tk.tickets, tk.spins_paid, tk.tickets_to_get, tk.subs,
       od.pay_window, od.pay_ticketpack_window, od.pay_ticketpack_to_get
FROM w2 LEFT JOIN tk ON w2.asset_id=tk.asset_id AND w2.user_id=tk.user_id
LEFT JOIN od ON w2.asset_id=od.asset_id AND w2.user_id=od.user_id
ORDER BY 1, 5
