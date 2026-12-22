SELECT reason_id, asset_id, TRY_CAST(change_count AS bigint) amt, count(*) n, count(distinct user_id) u, min(partition_date) d0
FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-06-01' AND '2026-10-18' AND asset_id IN ('Item_230008','Item_1022') AND change_type='1'
 AND reason_id IN ('card_gallary_category_reward','card_gallary_book_reward','item_op_card_gallary_category_reward','item_op_card_gallary_book_reward')
GROUP BY 1,2,3 ORDER BY 1,2,3
