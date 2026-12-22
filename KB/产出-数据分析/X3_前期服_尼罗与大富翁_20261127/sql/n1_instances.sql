-- 尼罗之辉 / 尼罗航行大富翁 各 AO 在 2600 及以后新服的实例窗口：activity_type='0'(PlayerActivityStart) 的 activity_start_time/end_time，按服×cfg 取众数式 min/max 与人数
SELECT server_id, try(json_extract_scalar(attribute1,'$.activityCfgID')) cfg,
       min(activity_start_time) st, max(activity_end_time) et, count(DISTINCT activity_start_time) n_starts, count(DISTINCT user_id) users
FROM v1090.ods_user_activity
WHERE partition_date >= '2026-08-01' AND activity_type='0' AND try_cast(server_id AS integer) >= 2600 AND try_cast(server_id AS integer) < 9000
  AND try(json_extract_scalar(attribute1,'$.activityCfgID')) IN ('101023','102234','105602','101825','105010','10071801','101334','100594','102808','102810','101345','101832','102256')
GROUP BY 1,2
