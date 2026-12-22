from query_data import run
run('sales_window_payers',"SELECT count(distinct user_id) paying_players FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-10-01' AND '2026-10-31' AND try_cast(server_id AS bigint) BETWEEN 1000 AND 9997 AND pay_status=1 AND pay_price>0")
run('card_window_payers',"SELECT count(distinct user_id) paying_players FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND created_at<TIMESTAMP '2026-11-19 16:00:00' AND try_cast(server_id AS bigint) BETWEEN 1000 AND 9997 AND pay_status=1 AND pay_price>0")
