SELECT asset_id, reason_sub_id, count(*) n, count(DISTINCT user_id) u, sum(cast(change_count AS bigint)) c
FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-19' AND created_at<TIMESTAMP '2026-11-19 08:00:00' AND reason_id IN ('card_gallary_category_reward','card_gallary_book_reward') AND change_type='1'
GROUP BY 1,2 ORDER BY 2,1