SELECT server_id, activity_start_time, MAX(activity_end_time) AS activity_end_time,
       COUNT(*) AS row_count
FROM iceberg.v1090.ods_user_activity
WHERE partition_date BETWEEN '2026-08-01' AND '2026-08-24'
  AND activity_type = '0'
  AND json_extract_scalar(attribute1, '$.activityCfgID') = '101023'
  AND server_id IN ('2440','2450','2460','2470','2480','2490','2660','2670','2680')
GROUP BY 1,2
ORDER BY 1,2;
