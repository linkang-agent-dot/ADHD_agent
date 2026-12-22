WITH s AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND activity_type='0' AND try(json_extract_scalar(attribute1,'$.activityCfgID'))='10072106' AND activity_start_time=TIMESTAMP '2026-11-25 08:00:00')
SELECT try(json_extract_scalar(o.attribute1,'$.activityCfgID')) cfg, o.activity_type, count(*) claims,count(DISTINCT o.server_id||'_'||o.user_id) users,sum(v) qty
FROM v1090.ods_user_activity_result o CROSS JOIN UNNEST(try(cast(json_parse(o.reward) as map(varchar,bigint)))) t(k,v)
WHERE o.partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND o.created_at>=TIMESTAMP '2026-11-25 08:00:00' AND o.created_at<TIMESTAMP '2026-11-30 08:00:00' AND o.server_id IN (SELECT server_id FROM s) AND k LIKE '%9201070'
GROUP BY 1,2 ORDER BY qty DESC
