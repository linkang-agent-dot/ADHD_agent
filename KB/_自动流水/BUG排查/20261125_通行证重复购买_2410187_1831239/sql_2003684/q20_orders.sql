SELECT created_at, server_id, user_id, order_id, iap_id, pay_price, currency_type, actual_charge, pay_status, pay_channel, attribute1, etl_time
FROM iceberg.v1090.ods_user_order
WHERE partition_date>='2026-11-24' AND user_id='2003684'
ORDER BY created_at
