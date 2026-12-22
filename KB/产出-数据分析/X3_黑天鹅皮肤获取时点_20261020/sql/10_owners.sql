-- 每个获得者×皮肤：首次获得时点 / 渠道 / 注册时点 / 获得服开服时点 / 最后登录 / R级 / 付费
WITH g AS (
  SELECT asset_id, user_id, min_by(server_id, created_at) sid, min(created_at) t_get,
         min_by(reason_id, created_at) reason, min_by(reason_sub_id, created_at) sub, min_by(player_level, created_at) lvl
  FROM iceberg.v1090.ods_user_asset
  WHERE asset_id IN ('Item_530592','Item_530593','Item_530594') AND change_type='1'
  GROUP BY 1,2),
reg AS (SELECT user_id, min(created_at) t_reg, min_by(server_id, created_at) reg_sid FROM iceberg.v1090.ods_user_register
        WHERE user_id IN (SELECT user_id FROM g) GROUP BY 1),
srv AS (SELECT server_id, min(min_register_time) t_open FROM iceberg.v1090.dl_server_login_info
        WHERE min_register_time IS NOT NULL AND server_id <> '' GROUP BY 1),
lg AS (SELECT user_id, max(partition_date) last_login FROM iceberg.v1090.ods_user_login
       WHERE partition_date >= '2026-08-01' AND user_id IN (SELECT user_id FROM g) GROUP BY 1),
od AS (SELECT o.user_id,
         sum(o.pay_price) ltv, count(*) n_ord,
         sum(CASE WHEN o.created_at < g2.t_get THEN o.pay_price ELSE 0 END) pay_before
       FROM iceberg.v1090.ods_user_order o JOIN (SELECT user_id, min(t_get) t_get FROM g GROUP BY 1) g2 ON o.user_id=g2.user_id
       WHERE o.pay_status=1 AND TRY_CAST(o.actual_charge AS double) > 0 GROUP BY 1),
rl AS (SELECT CAST(user_id AS varchar) uid, rlevel FROM iceberg.v1090.dl_user_rlevel_all_info
       WHERE game_cd=1090 AND partition_date=(SELECT max(partition_date) FROM iceberg.v1090.dl_user_rlevel_all_info WHERE game_cd=1090))
SELECT g.asset_id, g.user_id, g.sid, g.reason, g.sub, g.lvl, g.t_get, reg.t_reg, reg.reg_sid, srv.t_open,
  date_diff('day', date(reg.t_reg), date(g.t_get)) life_day,
  date_diff('day', date(srv.t_open), date(g.t_get)) + 1 srv_day,
  lg.last_login, rl.rlevel, od.ltv, od.pay_before, od.n_ord
FROM g LEFT JOIN reg ON g.user_id=reg.user_id
LEFT JOIN srv ON CAST(g.sid AS varchar)=CAST(srv.server_id AS varchar)
LEFT JOIN lg ON g.user_id=lg.user_id
LEFT JOIN od ON g.user_id=od.user_id
LEFT JOIN rl ON CAST(g.user_id AS varchar)=rl.uid
ORDER BY g.asset_id, g.t_get
