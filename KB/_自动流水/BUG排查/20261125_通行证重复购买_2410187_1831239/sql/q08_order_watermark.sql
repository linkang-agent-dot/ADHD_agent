SELECT 'order' t, max(created_at) max_created FROM iceberg.v1090.ods_user_order WHERE partition_date>='2026-11-25'
UNION ALL SELECT 'asset', max(created_at) FROM iceberg.v1090.ods_user_asset WHERE partition_date>='2026-11-25'
