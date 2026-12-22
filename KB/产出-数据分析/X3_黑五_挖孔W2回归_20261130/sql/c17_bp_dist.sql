WITH b AS (SELECT user_id, max(activity_step) lv, max(activity_score) sc, max(activity_total_step) tot FROM v1090.ods_user_activity
 WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-30' AND activity_type='5' AND json_extract_scalar(attribute1,'$.activityCfgID')='102278' GROUP BY 1)
SELECT lv, tot, count(*) users, approx_percentile(sc,0.5) med_sc, min(sc) min_sc FROM b GROUP BY 1,2 ORDER BY 1
