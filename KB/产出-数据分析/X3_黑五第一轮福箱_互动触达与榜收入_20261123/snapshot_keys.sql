SELECT user_id,created_at,
map_keys(cast(json_parse(snapshot_value) AS map(varchar,json))) top_keys,
json_extract(snapshot_value,'$.heroClub') hero_club,
json_extract(snapshot_value,'$.heroes') heroes,
json_extract(snapshot_value,'$.hero') hero
FROM iceberg.v1090.ods_user_daily
WHERE partition_date='2026-11-23' AND user_id='2234406'
ORDER BY created_at DESC LIMIT 1
