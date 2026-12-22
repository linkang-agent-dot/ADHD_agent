WITH targets(cfg,win,opens_bjt,closes_bjt) AS (VALUES ('101047','UIActvCrafting', TIMESTAMP '2026-11-13 08:00:00.000', TIMESTAMP '2026-11-23 07:59:59.000'),('105017','UIActvWishingPool', TIMESTAMP '2026-11-13 08:00:00.000', TIMESTAMP '2026-11-23 07:59:59.000'),('108502','UIDigKeys', TIMESTAMP '2026-11-23 08:00:00.000', TIMESTAMP '2026-11-30 07:59:59.000'),('10072106','UIActivityFishGame', TIMESTAMP '2026-11-25 08:00:00.000', TIMESTAMP '2026-12-02 07:59:59.000'),('103791','UISlotMachine', TIMESTAMP '2026-11-30 08:00:00.000', TIMESTAMP '2026-12-07 07:59:59.000'),('106113','UICardBookFestival', TIMESTAMP '2026-11-16 08:00:00.000', TIMESTAMP '2026-12-07 07:59:59.000'),('102815','UIActvVoyage', TIMESTAMP '2026-11-16 08:00:00.000', TIMESTAMP '2026-11-21 07:59:59.000'),('102816','UIActvVoyage', TIMESTAMP '2026-11-21 08:00:00.000', TIMESTAMP '2026-11-25 07:59:59.000'),('102817','UIActvVoyage', TIMESTAMP '2026-11-25 08:00:00.000', TIMESTAMP '2026-11-30 07:59:59.000'),('102818','UIActvVoyage', TIMESTAMP '2026-11-30 08:00:00.000', TIMESTAMP '2026-12-07 07:59:59.000'),('101841','UIActvPuzzle', TIMESTAMP '2026-11-16 08:00:00.000', TIMESTAMP '2026-11-21 07:59:59.000'),('101842','UIActvPuzzle', TIMESTAMP '2026-11-21 08:00:00.000', TIMESTAMP '2026-11-25 07:59:59.000'),('101843','UIActvPuzzle', TIMESTAMP '2026-11-25 08:00:00.000', TIMESTAMP '2026-11-30 07:59:59.000'),('101844','UIActvPuzzle', TIMESTAMP '2026-11-30 08:00:00.000', TIMESTAMP '2026-12-07 07:59:59.000'),('101845','UIActvPuzzle', TIMESTAMP '2026-11-23 08:00:00.000', TIMESTAMP '2026-11-30 07:59:59.000'),('10072111','UIActvPuzzle', TIMESTAMP '2026-11-25 08:00:00.000', TIMESTAMP '2026-12-13 07:59:59.000'),('101049','UIActvFlashSale', TIMESTAMP '2026-11-21 08:00:00.000', TIMESTAMP '2026-11-23 07:59:59.000'),('101412','UIActvResignLogin', TIMESTAMP '2026-11-30 08:00:00.000', TIMESTAMP '2026-12-07 07:59:59.000'),('100691','UIActvSavingCard', TIMESTAMP '2026-11-18 08:00:00.000', TIMESTAMP '2026-11-23 07:59:59.000'),('150501','UIActvUnionRechargeBargainMain', TIMESTAMP '2026-11-23 08:00:00.000', TIMESTAMP '2026-12-07 07:59:59.000'),('106911','UIActvPreorderPack', TIMESTAMP '2026-11-13 08:00:00.000', TIMESTAMP '2026-12-07 07:59:59.000')), w AS (
 SELECT user_id,session_id,sid,event_id,timestamps AS t_event,timestamps-coalesce(try_cast(json_extract_scalar(json_attrs,'$.dwell') AS double),0)/1000.0 AS guessed_open,
 json_extract_scalar(json_attrs,'$.win') AS win,try_cast(json_extract_scalar(json_attrs,'$.clk') AS bigint) AS clk,
 try_cast(json_extract_scalar(json_attrs,'$.rej') AS bigint) AS rej,
 try_cast(json_extract_scalar(json_attrs,'$.dead') AS bigint) AS dead,
 try_cast(json_extract_scalar(json_attrs,'$.rage') AS bigint) AS rage,
 try_cast(json_extract_scalar(json_attrs,'$.hitch') AS bigint) AS hitch,
 try_cast(json_extract_scalar(json_attrs,'$.hitch_max') AS bigint) AS hitch_max,
 json_extract_scalar(json_attrs,'$.part')='1' AS partial,
 json_extract_scalar(json_attrs,'$.tape_on')='1' AS tape_on
 FROM v1090.ods_pb_user_event WHERE partition_date BETWEEN '{{start}}' AND '{{end}}'
 AND created_at>=TIMESTAMP '{{start}} 08:00:00' AND created_at<TIMESTAMP '{{end}} 08:00:00'
 AND test_flag=0 AND event_name='ui_win' AND json_extract_scalar(json_attrs,'$.part')='0'
 AND session_id IS NOT NULL AND session_id<>'' AND json_extract_scalar(json_attrs,'$.win') IN (SELECT win FROM targets)
), tabs AS (
 SELECT user_id,session_id,timestamps AS t_tab,created_at AS tab_bjt,from_page_id AS cfg,cast(floor(timestamps/5) AS bigint) AS bucket
 FROM v1090.ods_pb_user_click WHERE partition_date BETWEEN '{{start}}' AND '{{end}}'
 AND created_at>=TIMESTAMP '{{start}} 08:00:00' AND created_at<TIMESTAMP '{{end}} 08:00:00'
 AND control_id='UIActvMain.ActivityTab' AND test_flag=0 AND from_page_id IS NOT NULL
), matched AS (
 SELECT w.user_id,w.sid,w.session_id,w.event_id,w.t_event,w.win,w.clk,w.rej,w.dead,w.rage,w.hitch,w.hitch_max,w.partial,w.tape_on,min(c.cfg) AS cfg,min(c.tab_bjt) AS tab_bjt
 FROM w CROSS JOIN UNNEST(sequence(cast(floor((w.guessed_open-5)/5) AS bigint),cast(floor((w.guessed_open+5)/5) AS bigint))) AS u(bucket)
 JOIN tabs c ON w.user_id=c.user_id AND w.session_id=c.session_id AND u.bucket=c.bucket AND abs(w.guessed_open-c.t_tab)<=5
 GROUP BY 1,2,3,4,5,6,7,8,9,10,11,12,13,14 HAVING count(DISTINCT c.cfg)=1
), l AS (
 SELECT user_id, array_agg(DISTINCT lower(platform)) FILTER (WHERE platform IS NOT NULL AND platform<>'') AS platforms,
 count_if(coalesce(is_simulator,0)=1) AS sim
 FROM v1090.ods_user_login
 WHERE partition_date BETWEEN '{{login_start}}' AND '{{end}}'
 AND created_at<TIMESTAMP '{{end}} 08:00:00'
 GROUP BY 1
), attributed AS (
 SELECT m.*,CASE WHEN sim>0 THEN 'simulator_seen'
 WHEN cardinality(platforms)>1 THEN 'mixed'
 WHEN cardinality(platforms)=1 AND element_at(platforms,1) IN ('android','ios') THEN element_at(platforms,1) ELSE 'unknown' END AS os
 FROM matched m JOIN targets k ON k.cfg=m.cfg AND k.win=m.win AND m.tab_bjt>=k.opens_bjt AND m.tab_bjt<k.closes_bjt + interval '1' second
 LEFT JOIN l ON l.user_id=m.user_id
 WHERE clk IS NOT NULL AND rej IS NOT NULL AND dead IS NOT NULL AND rage IS NOT NULL AND hitch IS NOT NULL
)
SELECT cfg,win,os,count(*) AS win_rows,count(DISTINCT user_id) AS users,
 count_if(partial) AS partial_rows,count_if(tape_on) AS tape_on_rows,
 count_if(dead>0) AS dead_rows,count_if(rage>0) AS rage_rows,count_if(hitch>0) AS hitch_rows,
 count(DISTINCT user_id) FILTER (WHERE dead>0) AS dead_users,
 count(DISTINCT user_id) FILTER (WHERE rage>0) AS rage_users,
 count(DISTINCT user_id) FILTER (WHERE hitch>0) AS hitch_users,
 sum(clk+rej+dead) AS taps,sum(rej) AS rejects,sum(dead) AS dead_taps,
 round(100.0*sum(dead)/nullif(sum(clk+rej+dead),0),2) AS dead_tap_pct,
 round(100.0*count_if(rage>0)/count(*),2) AS rage_row_pct,
 round(100.0*count_if(hitch>0)/count(*),2) AS hitch_row_pct,
 approx_percentile(hitch_max,0.50) FILTER (WHERE hitch>0) AS hitch_max_p50_ms
FROM attributed GROUP BY 1,2,3 ORDER BY 1,2,3