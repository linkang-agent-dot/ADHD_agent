SELECT 'orders' source, max(partition_date) latest_partition,
          cast(max(created_at) AS varchar) latest_event FROM iceberg.v1090.ods_user_order
          WHERE partition_date BETWEEN '2026-10-01' AND '2026-10-30'
          UNION ALL SELECT 'rlevel', max(partition_date), cast(NULL AS varchar)
          FROM iceberg.v1090.dl_user_rlevel_all_info
          WHERE partition_date BETWEEN '2026-09-01' AND '2026-10-30'