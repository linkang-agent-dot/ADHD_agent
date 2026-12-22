SELECT asset_id, asset_name FROM iceberg.v1090.dim_asset WHERE substr(asset_id,1,10) IN ('Item_50040','Item_50028','Item_50031','Item_50032','Item_50035')
