SELECT o.created_at, o.server_id, o.user_id, o.order_id, o.iap_id, o.pay_price, o.pay_status,
  (SELECT count(*) FROM iceberg.v1090.ods_user_asset a WHERE a.partition_date>='2026-11-25' AND a.user_id=o.user_id AND a.event_id=o.order_id AND a.change_type='1' AND a.reason_id<>'bi_usd_charge') deliv_rows,
  (SELECT array_join(array_agg(a.reason_id||':'||a.asset_id||'x'||cast(a.change_count as varchar)),' ') FROM iceberg.v1090.ods_user_asset a WHERE a.partition_date>='2026-11-25' AND a.user_id=o.user_id AND a.event_id=o.order_id AND a.change_type='1' AND a.reason_id<>'bi_usd_charge') deliv
FROM iceberg.v1090.ods_user_order o
WHERE o.partition_date>='2026-11-25' AND o.iap_id IN ('4903085','4903130','4903131')
ORDER BY o.user_id, o.created_at
