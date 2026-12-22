-- 旁证：皮肤档上线前（三期窗口早于 08-28 的老服），三期窗口里转满 ≥450 券的玩家有没有、有没有拿到皮
WITH srv AS (SELECT server_id, min(min_register_time) t_open FROM iceberg.v1090.dl_server_login_info
        WHERE min_register_time IS NOT NULL AND server_id <> '' GROUP BY 1),
w AS (SELECT server_id, date_add('hour', 8, CAST(date(date_add('hour', -8, t_open)) AS timestamp)) + INTERVAL '53' DAY ws FROM srv
      WHERE t_open >= TIMESTAMP '2026-04-01 00:00:00' AND t_open < TIMESTAMP '2026-08-20 00:00:00'),
u AS (SELECT w.server_id, w.ws, a.user_id, sum(TRY_CAST(a.change_count AS bigint)) tickets
      FROM w JOIN iceberg.v1090.ods_user_asset a ON CAST(a.server_id AS varchar)=CAST(w.server_id AS varchar)
       AND a.asset_id='Item_1067' AND a.change_type='2' AND a.reason_id='lucky_wheel'
       AND a.created_at >= w.ws AND a.created_at < w.ws + INTERVAL '4' DAY AND a.partition_date >= '2026-05-20'
      GROUP BY 1,2,3)
SELECT CASE WHEN ws < TIMESTAMP '2026-08-28 00:00:00' THEN 'A_三期窗口早于0828' ELSE 'B_三期窗口0828及以后' END grp,
       count(DISTINCT server_id) servers, count(*) spinners, sum(CASE WHEN tickets>=450 THEN 1 ELSE 0 END) ge450,
       min(ws) min_ws, max(ws) max_ws
FROM u GROUP BY 1 ORDER BY 1
