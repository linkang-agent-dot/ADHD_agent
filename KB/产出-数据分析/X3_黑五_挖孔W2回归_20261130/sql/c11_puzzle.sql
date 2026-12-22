WITH x AS (SELECT user_id, count(*) n FROM v1090.ods_user_activity_result
  WHERE partition_date BETWEEN '2026-11-23' AND '2026-12-01' AND json_extract_scalar(attribute1,'$.activityCfgID')='101845' GROUP BY 1)
SELECT n, count(*) users FROM x GROUP BY 1 ORDER BY 1
