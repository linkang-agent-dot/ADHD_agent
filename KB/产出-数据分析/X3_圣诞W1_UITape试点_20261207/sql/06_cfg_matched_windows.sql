-- Same user + PB session, exactly one candidate cfg within +/-5s of the estimated open time.
-- Only final segments. No match may mean programmatic opening, periodic flush, delayed upload or no compatible click.
WITH targets(cfg,win) AS (VALUES
 ('10072142','UIActvCrafting'),('10072146','UIActvWishingPool'),('10072151','UIActvResignLogin'),
 ('10072152','UIActvVoyage'),('10072157','UIActvPuzzle'),('150901','UIActvSmallRandomPack'),
 ('10072301','UICardBookFestival'),('{{control_cfg}}','UIActvResignLogin')
), windows AS (
 SELECT user_id,session_id,timestamps-coalesce(try_cast(json_extract_scalar(json_attrs,'$.dwell') AS double),0)/1000.0 AS guessed_open,
  json_extract_scalar(json_attrs,'$.win') AS win,
  try_cast(json_extract_scalar(json_attrs,'$.clk') AS bigint) AS clk, try_cast(json_extract_scalar(json_attrs,'$.rej') AS bigint) AS rej,
  try_cast(json_extract_scalar(json_attrs,'$.dead') AS bigint) AS dead, try_cast(json_extract_scalar(json_attrs,'$.rage') AS bigint) AS rage,
  try_cast(json_extract_scalar(json_attrs,'$.hitch') AS bigint) AS hitch, try_cast(json_extract_scalar(json_attrs,'$.hitch_max') AS bigint) AS hitch_max,sid, event_id, timestamps AS event_ts
 FROM v1090.ods_pb_user_event
 WHERE partition_date='{{day}}' {{event_window}} AND event_name='ui_win' AND test_flag=0
 AND session_id IS NOT NULL AND session_id<>'' AND json_extract_scalar(json_attrs,'$.part')='0'
 AND json_extract_scalar(json_attrs,'$.win') IN (SELECT win FROM targets)
), tabs AS (
 SELECT user_id,session_id,timestamps AS ts,from_page_id AS cfg
 FROM v1090.ods_pb_user_click
 WHERE partition_date='{{day}}' {{event_window}} AND control_id='UIActvMain.ActivityTab' AND test_flag=0
 AND from_page_id IS NOT NULL
), matches AS (
 SELECT w.user_id,w.session_id,w.sid,w.event_id,w.event_ts,w.win,w.clk,w.rej,w.dead,w.rage,w.hitch,w.hitch_max,min(c.cfg) AS cfg
 FROM windows w JOIN tabs c ON w.user_id=c.user_id AND w.session_id=c.session_id AND abs(w.guessed_open-c.ts)<=5
 GROUP BY 1,2,3,4,5,6,7,8,9,10,11,12 HAVING count(DISTINCT c.cfg)=1
), l AS (
 SELECT user_id, array_agg(DISTINCT lower(platform)) FILTER (WHERE platform IS NOT NULL AND platform<>'') AS platforms,
 count_if(coalesce(is_simulator,0)=1) AS sim
 FROM v1090.ods_user_login
 WHERE partition_date BETWEEN cast(date('{{day}}')-interval '3' day AS varchar) AND '{{day}}' GROUP BY 1
), attributed AS (
 SELECT m.*,CASE WHEN sim>0 THEN 'simulator_seen' WHEN cardinality(platforms)>1 THEN 'mixed'
 WHEN cardinality(platforms)=1 AND element_at(platforms,1) IN ('android','ios') THEN element_at(platforms,1) ELSE 'unknown' END AS os
 FROM matches m JOIN targets t ON t.cfg=m.cfg AND t.win=m.win
 LEFT JOIN l ON m.user_id=l.user_id
 WHERE clk IS NOT NULL AND rej IS NOT NULL AND dead IS NOT NULL AND rage IS NOT NULL AND hitch IS NOT NULL
)
SELECT cfg,win,os,count(*) AS matched_final_rows,count(DISTINCT user_id) AS users,
 sum(clk+rej+dead) AS taps,sum(dead) AS dead_taps,sum(rej) AS rejects,
 count_if(rage>0) AS rage_rows,count_if(hitch>0) AS hitch_rows,
 round(100.0*sum(dead)/nullif(sum(clk+rej+dead),0),2) AS dead_tap_pct,
 round(100.0*count_if(rage>0)/count(*),2) AS rage_row_pct,
 round(100.0*count_if(hitch>0)/count(*),2) AS hitch_row_pct,
 approx_percentile(hitch_max,0.5) FILTER (WHERE hitch>0) AS hitch_max_p50_ms
FROM attributed GROUP BY 1,2,3 ORDER BY 1,2,3