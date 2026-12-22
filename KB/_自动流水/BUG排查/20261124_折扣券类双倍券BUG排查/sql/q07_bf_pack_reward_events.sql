SELECT reason_sub_id pack, count(distinct concat(server_id,'|',user_id,'|',cast(date_trunc('second',created_at) as varchar))) delivery_moments, count(*) asset_rows, count(distinct asset_id) asset_kinds
FROM iceberg.v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-11-18' AND '2026-11-23' AND change_type='1' AND reason_id='buy_gift'
  AND reason_sub_id IN ('130196','130197','130198','130199')
GROUP BY 1 ORDER BY 1
