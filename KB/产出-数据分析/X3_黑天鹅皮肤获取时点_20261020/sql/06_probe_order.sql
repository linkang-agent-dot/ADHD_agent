SELECT o.created_at, o.iap_id, o.pay_price, o.actual_charge, o.currency_type, a.reason_sub_id, a.change_count
FROM iceberg.v1090.ods_user_order o
LEFT JOIN iceberg.v1090.ods_user_asset a ON a.user_id=o.user_id AND a.asset_id='Item_1067' AND a.change_type='1' AND a.reason_id='buy_gift'
  AND a.partition_date BETWEEN '2026-09-12' AND '2026-09-17' AND abs(date_diff('second', a.created_at, o.created_at)) < 60
WHERE o.user_id='2475733' AND o.pay_status=1 AND o.partition_date BETWEEN '2026-09-12' AND '2026-09-16'
ORDER BY 1
