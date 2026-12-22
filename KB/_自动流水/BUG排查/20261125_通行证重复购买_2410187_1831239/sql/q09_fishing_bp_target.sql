SELECT 'order' src, created_at, server_id, user_id, order_id ev, iap_id pack, cast(pay_price as varchar) v, cast(pay_status as varchar) st, '' asset
FROM iceberg.v1090.ods_user_order
WHERE partition_date >= '2026-11-24' AND user_id IN ('2410187','1831239') AND iap_id BETWEEN '4903063' AND '4903135'
UNION ALL
SELECT 'asset', created_at, server_id, user_id, event_id, reason_sub_id, cast(change_count as varchar), reason_id, asset_id
FROM iceberg.v1090.ods_user_asset
WHERE partition_date >= '2026-11-24' AND user_id IN ('2410187','1831239') AND change_type='1'
  AND (reason_sub_id BETWEEN '4903063' AND '4903135' OR reason_id LIKE '%battle_pass%' OR reason_id LIKE '%fish%')
ORDER BY 4,2
