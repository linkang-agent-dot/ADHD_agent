-- 获得前一天的 R 级快照（dl_user_rlevel_all_info 按日快照）+ 当前快照
WITH g AS (
  SELECT asset_id, user_id, min(created_at) t_get FROM iceberg.v1090.ods_user_asset
  WHERE asset_id IN ('Item_530592','Item_530593','Item_530594') AND change_type='1' GROUP BY 1,2),
mx AS (SELECT max(partition_date) p FROM iceberg.v1090.dl_user_rlevel_all_info WHERE game_cd=1090)
SELECT g.asset_id, g.user_id, g.t_get,
  (SELECT max(r.rlevel) FROM iceberg.v1090.dl_user_rlevel_all_info r WHERE r.game_cd=1090 AND CAST(r.user_id AS varchar)=CAST(g.user_id AS varchar)
     AND r.partition_date = CAST(date(g.t_get) - INTERVAL '1' DAY AS varchar)) rlevel_before_get,
  (SELECT max(r.rlevel) FROM iceberg.v1090.dl_user_rlevel_all_info r, mx WHERE r.game_cd=1090 AND CAST(r.user_id AS varchar)=CAST(g.user_id AS varchar)
     AND r.partition_date = mx.p) rlevel_now,
  (SELECT p FROM mx) snap_now
FROM g ORDER BY 1,3
