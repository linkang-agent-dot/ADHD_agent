SELECT partition_date d, json_extract_scalar(json_attrs,'$.win') win, count(*) n, count(DISTINCT user_id) u
FROM v1090.ods_pb_user_event WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-19' AND event_name='ui_win' AND created_at<TIMESTAMP '2026-11-19 08:00:00'
AND json_extract_scalar(json_attrs,'$.win') IN ('UICardBookFestival','UICardBookHandbook','UICardBookDailyPack','UICardPackFestival','UICardOptional','UICardBookEntrance','UIActvMainPanel')
GROUP BY 1,2 ORDER BY 2,1