SELECT user_id, sum(case when event_name='SetWishCard' then 1 else 0 end) wish, sum(case when event_name='DonateCard' then 1 else 0 end) donate
FROM v1090.ods_user_event WHERE partition_date BETWEEN '2026-09-21' AND '2026-10-18' AND event_name IN ('SetWishCard','DonateCard') GROUP BY 1
