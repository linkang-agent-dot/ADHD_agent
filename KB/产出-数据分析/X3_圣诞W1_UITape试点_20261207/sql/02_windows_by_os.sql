-- Local calendar day = Asia/Shanghai. Replace {{day}} for each scan; 4-day login window captures only single-OS accounts.
WITH w AS (
 SELECT user_id, json_extract_scalar(json_attrs,'$.win') AS win,
   try_cast(json_extract_scalar(json_attrs,'$.clk') AS bigint) AS clk,
   try_cast(json_extract_scalar(json_attrs,'$.rej') AS bigint) AS rej,
   try_cast(json_extract_scalar(json_attrs,'$.dead') AS bigint) AS dead,
   try_cast(json_extract_scalar(json_attrs,'$.rage') AS bigint) AS rage,
   try_cast(json_extract_scalar(json_attrs,'$.hitch') AS bigint) AS hitch,
   try_cast(json_extract_scalar(json_attrs,'$.hitch_max') AS bigint) AS hitch_max,
   json_extract_scalar(json_attrs,'$.part')='1' AS partial,
   json_extract_scalar(json_attrs,'$.tape_on')='1' AS tape_on
 FROM v1090.ods_pb_user_event
 WHERE partition_date='{{day}}' {{event_window}} AND event_name='ui_win' AND test_flag=0
   AND json_extract_scalar(json_attrs,'$.win') IN
     ('UIActvMainPanel','UIActvCrafting','UIActvWishingPool','UIActvResignLogin',
      'UIActvPuzzle','UIActvSmallRandomPack','UICardBookFestival','UIActvVoyage')
), l AS (
 SELECT user_id, array_agg(DISTINCT lower(platform)) FILTER (WHERE platform IS NOT NULL AND platform<>'') AS platforms,
   count_if(coalesce(is_simulator,0)=1) AS sim
 FROM v1090.ods_user_login
 WHERE partition_date BETWEEN cast(date('{{day}}')-interval '3' day AS varchar) AND '{{day}}'
 GROUP BY 1
), attributed AS (
 SELECT w.*, CASE
   WHEN sim>0 THEN 'simulator_seen'
   WHEN cardinality(platforms)>1 THEN 'mixed'
   WHEN cardinality(platforms)=1 AND element_at(platforms,1) IN ('android','ios') THEN element_at(platforms,1)
   ELSE 'unknown'
 END AS os
 FROM w LEFT JOIN l ON w.user_id=l.user_id
 WHERE clk IS NOT NULL AND rej IS NOT NULL AND dead IS NOT NULL AND rage IS NOT NULL AND hitch IS NOT NULL
)
SELECT win, os, count(*) AS win_rows, count(DISTINCT user_id) AS users, count_if(partial) AS partial_rows,
 count_if(tape_on) AS tape_on_rows, sum(clk+rej+dead) AS taps, sum(dead) AS dead_taps, sum(rej) AS rejects,
 count_if(rage>0) AS rage_rows, count_if(hitch>0) AS hitch_rows,
 round(100.0*sum(dead)/nullif(sum(clk+rej+dead),0),2) AS dead_tap_pct,
 round(100.0*count_if(rage>0)/count(*),2) AS rage_row_pct,
 round(100.0*count_if(hitch>0)/count(*),2) AS hitch_row_pct,
 approx_percentile(hitch_max,0.50) FILTER (WHERE hitch>0) AS hitch_max_p50_ms
FROM attributed
GROUP BY 1,2 ORDER BY 1,2