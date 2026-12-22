SELECT event_name, CASE WHEN partition_date<='2026-09-27' THEN 1 WHEN partition_date<='2026-10-04' THEN 2 WHEN partition_date<='2026-10-11' THEN 3 ELSE 4 END wk, count(*) n, count(distinct user_id) u
FROM v1090.ods_user_event WHERE partition_date BETWEEN '2026-09-21' AND '2026-10-18' AND event_name IN ('SetWishCard','DonateCard') GROUP BY 1,2 ORDER BY 1,2
