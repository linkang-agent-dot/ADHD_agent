SELECT created_at, server_id, user_id, order_id, iap_id, pay_price, pay_status, pay_channel,
  (SELECT max(created_at) FROM iceberg.v1090.ods_user_order WHERE partition_date>='2026-11-25') order_watermark
FROM iceberg.v1090.ods_user_order
WHERE partition_date>='2026-11-24' AND iap_id IN ('4903085','4903130','4903131')
ORDER BY user_id, created_at
