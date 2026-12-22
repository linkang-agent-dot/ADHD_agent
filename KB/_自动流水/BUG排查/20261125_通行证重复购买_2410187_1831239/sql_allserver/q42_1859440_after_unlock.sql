SELECT created_at, event_id, reason_id, asset_id, change_count,
 (SELECT max(created_at) FROM iceberg.v1090.ods_user_asset WHERE partition_date='2026-11-25') wm
FROM iceberg.v1090.ods_user_asset
WHERE partition_date='2026-11-25' AND user_id='1859440' AND change_type='1' AND reason_id='activity_battle_pass_score_reward'
  AND created_at >= TIMESTAMP '2026-11-25 12:32:00'
ORDER BY created_at
