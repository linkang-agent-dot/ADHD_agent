-- 参照：钓鱼82服 11-25 当天有快照玩家的等级分布（≥5 级占比），用于把参与率换算到前期服
WITH s AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND activity_type='0' AND try(json_extract_scalar(attribute1,'$.activityCfgID'))='10072106' AND activity_start_time=TIMESTAMP '2026-11-25 08:00:00'),
u AS (SELECT server_id, user_id, max(try_cast(json_extract_scalar(snapshot_value,'$.basic.level') AS integer)) lv FROM v1090.ods_user_daily
      WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-26 08:00:00' AND server_id IN (SELECT server_id FROM s) GROUP BY 1,2)
SELECT count(*) n, count_if(lv>=5) ge5, count_if(lv>=8) ge8, count_if(lv>=14) ge14, approx_percentile(lv,0.5) p50 FROM u
