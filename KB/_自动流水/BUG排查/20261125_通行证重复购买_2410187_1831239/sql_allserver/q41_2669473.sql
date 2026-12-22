SELECT created_at, server_id, user_id, order_id, iap_id, pay_price, pay_channel FROM iceberg.v1090.ods_user_order
WHERE partition_date='2026-11-25' AND iap_id IN ('4903130','4903131') ORDER BY created_at
