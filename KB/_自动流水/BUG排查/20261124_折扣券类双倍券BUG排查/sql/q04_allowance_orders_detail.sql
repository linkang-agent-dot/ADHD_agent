SELECT created_at, server_id, user_id, order_id, iap_id, pay_price, currency_type, actual_charge, pay_status, pay_channel, attribute1
FROM iceberg.v1090.ods_user_order
WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-24'
  AND iap_id IN ('130195','130196','130197','130198','130199','30001')
ORDER BY created_at
