WITH x AS (
 SELECT json_extract_scalar(attribute1,'$.activityCfgID') cfg, activity_type, target_id uid,
        CASE WHEN partition_date<='2026-09-27' THEN 1 WHEN partition_date<='2026-10-04' THEN 2 WHEN partition_date<='2026-10-11' THEN 3 ELSE 4 END wk,
        cast(json_parse(reward) as map(varchar,bigint)) rw
 FROM v1090.ods_user_activity_result
 WHERE partition_date BETWEEN '2026-09-21' AND '2026-10-18' AND reward LIKE '%_23000%')
SELECT cfg, activity_type, wk, k item, count(distinct uid) u, count(*) n, sum(v) qty
FROM x CROSS JOIN UNNEST(rw) AS t(k,v)
WHERE k IN ('1_230000','1_230001','1_230002','1_230003','1_230004','1_230005','1_230006')
GROUP BY 1,2,3,4 ORDER BY qty DESC
