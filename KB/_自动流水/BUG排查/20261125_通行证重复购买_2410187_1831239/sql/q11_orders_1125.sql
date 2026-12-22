SELECT created_at, server_id, user_id, order_id, iap_id, pay_price, pay_status, pay_channel, attribute1
FROM iceberg.v1090.ods_user_order
WHERE partition_date='2026-11-25' AND user_id IN ('2410187','1831239')
ORDER BY user_id, created_at
