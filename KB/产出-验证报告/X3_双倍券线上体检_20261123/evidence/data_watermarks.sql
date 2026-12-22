SELECT 'orders' src,max(created_at) max_event,count(*) rows FROM iceberg.v1090.ods_user_order WHERE partition_date='2026-11-23'
UNION ALL SELECT 'assets',max(created_at),count(*) FROM iceberg.v1090.ods_user_asset WHERE partition_date='2026-11-23'
UNION ALL SELECT 'client_events',max(created_at),count(*) FROM iceberg.v1090.ods_pb_user_event WHERE partition_date='2026-11-23'