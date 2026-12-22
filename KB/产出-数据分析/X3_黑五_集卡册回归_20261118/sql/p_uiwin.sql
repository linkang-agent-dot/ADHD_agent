SELECT json_extract_scalar(json_attrs,'$.win') win, partition_date d, count(*) n, count(DISTINCT user_id) u
FROM v1090.ods_pb_user_event
WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-18' AND event_name='ui_win'
AND (json_attrs LIKE '%CardBook%' OR json_attrs LIKE '%CardOptional%' OR json_attrs LIKE '%CardPack%' OR json_attrs LIKE '%Card%Festival%')
GROUP BY 1,2 ORDER BY 1,2
