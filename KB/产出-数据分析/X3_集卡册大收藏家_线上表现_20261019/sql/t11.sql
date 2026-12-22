SELECT partition_date, count(*) n FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-06-05' AND '2026-06-09' AND asset_id='Item_1002' GROUP BY 1 ORDER BY 1
