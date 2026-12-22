SELECT created_at, event_id, reason_id, reason_sub_id, change_type, asset_id, change_count, balance, activity_id, attribute1
FROM iceberg.v1090.ods_user_asset
WHERE partition_date='2026-11-25' AND user_id='2003684'
  AND created_at BETWEEN TIMESTAMP '2026-11-25 08:00:00' AND TIMESTAMP '2026-11-25 12:00:00'
  AND reason_id NOT IN ('fishing_hangup_reward')
ORDER BY created_at
