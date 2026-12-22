SELECT * FROM (
 SELECT json_extract_scalar(attribute1,'$.activityCfgID') cfg, activity_type, row_number() over (partition by json_extract_scalar(attribute1,'$.activityCfgID'), activity_type order by created_at desc) rn, *
 FROM v1090.ods_user_activity
 WHERE partition_date BETWEEN '2026-11-29' AND '2026-11-30'
  AND json_extract_scalar(attribute1,'$.activityCfgID') IN ('108502','102278','106031') AND activity_type IN ('3','9','5','19')
) WHERE rn<=2
