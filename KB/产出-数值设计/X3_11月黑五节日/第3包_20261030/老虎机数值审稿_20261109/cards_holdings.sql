WITH t AS (
  SELECT asset_id, user_id, sum(TRY_CAST(change_count AS bigint)) AS n
  FROM v1090.ods_user_asset
  WHERE asset_id IN ('Item_180079','Item_180080','Item_180083','Item_180084','Item_180088')
    AND change_type = '1' AND partition_date >= '2026-06-20'
  GROUP BY 1, 2)
SELECT asset_id, count(*) AS users,
  approx_percentile(n, 0.5) AS p50, approx_percentile(n, 0.9) AS p90, approx_percentile(n, 0.99) AS p99, max(n) AS mx,
  count_if(n > CASE asset_id WHEN 'Item_180079' THEN 300 WHEN 'Item_180080' THEN 300 WHEN 'Item_180083' THEN 77 WHEN 'Item_180084' THEN 21 ELSE 59 END) AS gap_lt_limit,
  count_if(n >= CASE asset_id WHEN 'Item_180079' THEN 399 WHEN 'Item_180080' THEN 399 WHEN 'Item_180083' THEN 82 WHEN 'Item_180084' THEN 22 ELSE 62 END) AS already_full,
  count_if(n > CASE asset_id WHEN 'Item_180079' THEN 300 WHEN 'Item_180080' THEN 300 WHEN 'Item_180083' THEN 300 WHEN 'Item_180084' THEN 300 ELSE 300 END) AS gt300
FROM t GROUP BY 1 ORDER BY 1
