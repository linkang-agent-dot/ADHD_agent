-- 大富翁每期玩家「估算圈数」分布 × R 级（数仓没有圈数日志，按罗盘消耗折算）
-- 依据：ActivityMeta.Voyage.cs —— 每消耗 1 个航海罗盘 1057 随机走 1~6 步（ACTIVITY_VOYAGE_MAX_STEP=6，均值 3.5）；
--       海神罗盘 1058 玩家自选 1~6 步；过起点（landIndex > 棋盘格数）laps+1 并检查成就礼包解锁。棋盘每期 24 格（ActvVoyageIsland 每组 24 行）。
-- 估算圈数 = floor((3.5×n1057 + S×n1058) / 24)，S 中值取 3.5、上界取 6（选 6 步）。
-- 每人每期的窗口取他自己那期的 activity_start（活动起止，北京时间）；罗盘消耗 = ods_user_asset reason_id='activity_voyage' change_type='2'。
WITH s AS (
  SELECT regexp_extract(attribute1,'activityCfgID":(\d+)',1) cfg, CAST(user_id AS varchar) uid,
         max(activity_start_time) st, max(activity_end_time) et
  FROM v1090.ods_user_activity
  WHERE partition_date BETWEEN '2026-09-01' AND '2026-11-05' AND event_id='activity_start'
    AND regexp_like(attribute1,'activityCfgID":(102805|102806|102807|102809|102811|102812|102813|102814)[,}]')
  GROUP BY 1,2),
c AS (
  SELECT CAST(user_id AS varchar) uid, asset_id, created_at, TRY_CAST(change_count AS bigint) n
  FROM v1090.ods_user_asset
  WHERE partition_date BETWEEN '2026-09-06' AND '2026-11-05' AND reason_id='activity_voyage' AND change_type='2'
    AND asset_id IN ('Item_1057','Item_1058')),
u AS (
  SELECT s.cfg, s.uid, sum(IF(c.asset_id='Item_1057', c.n, 0)) n57, sum(IF(c.asset_id='Item_1058', c.n, 0)) n58
  FROM s JOIN c ON s.uid=c.uid AND c.created_at BETWEEN s.st AND s.et
  GROUP BY 1,2),
r AS (
  SELECT CAST(user_id AS varchar) uid, max(IF(partition_date='2026-09-06',rlevel)) r1, max(IF(partition_date='2026-10-15',rlevel)) r2
  FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date IN ('2026-09-06','2026-10-15') GROUP BY 1),
l AS (
  SELECT u.cfg, u.uid, COALESCE(IF(u.cfg >= '102811', r.r2, r.r1), 'none') lv,
         floor((3.5*n57 + 3.5*n58)/24) lap_c, floor((3.5*n57 + 6*n58)/24) lap_hi
  FROM u LEFT JOIN r ON u.uid=r.uid)
SELECT cfg, lv, count(*) players,
  count_if(lap_c>=3) c3, count_if(lap_c>=5) c5, count_if(lap_c>=10) c10, count_if(lap_c>=20) c20, count_if(lap_c>=30) c30, count_if(lap_c>=50) c50,
  count_if(lap_hi>=20) h20, count_if(lap_hi>=30) h30, count_if(lap_hi>=50) h50,
  approx_percentile(lap_c, 0.5) p50, approx_percentile(lap_c, 0.9) p90, max(lap_c) mx
FROM l GROUP BY 1,2 ORDER BY 1,2
