SELECT created_at, partition_date, server_id, user_id, order_id, iap_id, pay_price, currency_type, actual_charge, pay_status, pay_channel, attribute1
FROM iceberg.v1090.ods_user_order
WHERE partition_date BETWEEN '2026-09-01' AND '2026-11-25'
  AND user_id IN ('2410187','1831239')
ORDER BY user_id, created_at
