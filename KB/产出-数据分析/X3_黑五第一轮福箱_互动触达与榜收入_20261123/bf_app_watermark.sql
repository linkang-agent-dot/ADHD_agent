SELECT max(created_at) max_event_time,max(etl_time) max_etl_time
FROM iceberg.v1090.ods_pb_client_application_log
WHERE partition_date='2026-11-23'
