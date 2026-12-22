SELECT user_id,max_by(server_id,created_at) server_id,min(created_at) first_claim_at,
       array_agg(DISTINCT asset_id) assets,count(*) reward_rows
       FROM iceberg.v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-16'
       AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND change_type='1'
       AND asset_id IN ('Item_151110','Item_82050') AND reason_id='card_gallary_book_reward'
       GROUP BY 1 ORDER BY first_claim_at