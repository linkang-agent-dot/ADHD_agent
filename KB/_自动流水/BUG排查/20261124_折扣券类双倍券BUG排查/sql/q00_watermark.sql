SELECT 'ods_user_asset' t, max(created_at) max_created FROM iceberg.v1090.ods_user_asset WHERE partition_date='2026-11-24'
UNION ALL SELECT 'ods_user_order', max(created_at) FROM iceberg.v1090.ods_user_order WHERE partition_date='2026-11-24'
