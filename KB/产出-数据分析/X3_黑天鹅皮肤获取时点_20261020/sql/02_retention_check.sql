SELECT min(partition_date) min_pd, max(partition_date) max_pd, count(*) n
FROM iceberg.v1090.ods_user_asset WHERE asset_id='Item_1067' AND change_type='1'
