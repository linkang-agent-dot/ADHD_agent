from query_data import run
run('snapshot_keys',"SELECT map_keys(cast(json_parse(snapshot_value) AS map(varchar,json))) keys FROM iceberg.v1090.ods_user_daily WHERE partition_date='2026-11-18' LIMIT 1")
