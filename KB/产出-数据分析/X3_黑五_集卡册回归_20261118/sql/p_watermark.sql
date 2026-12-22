SELECT 'asset' t, max(created_at) latest FROM v1090.ods_user_asset WHERE partition_date='2026-11-19'
UNION ALL SELECT 'order', max(created_at) FROM v1090.ods_user_order WHERE partition_date='2026-11-19'
UNION ALL SELECT 'login', max(created_at) FROM v1090.ods_user_login WHERE partition_date='2026-11-19'
UNION ALL SELECT 'pb_event', max(created_at) FROM v1090.ods_pb_user_event WHERE partition_date='2026-11-19'
