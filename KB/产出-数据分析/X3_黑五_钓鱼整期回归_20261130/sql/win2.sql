SELECT try(json_extract_scalar(attribute1,'$.activityCfgID')) cfg, activity_start_time, activity_end_time, count(DISTINCT server_id) servers
FROM v1090.ods_user_activity
WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND try(json_extract_scalar(attribute1,'$.activityCfgID')) IN ('10072106','10072107','10072108','10072109','10072111','10072113','10072121')
GROUP BY 1,2,3 ORDER BY 1,4 DESC
