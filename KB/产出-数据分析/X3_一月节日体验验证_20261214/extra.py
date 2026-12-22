from get import *
def extra(k):
 if k=='slotcheck':
  run(k,f"""select reason_id,count(distinct user_id) n,min(created_at) st,max(created_at) en from v1090.ods_user_asset where asset_id='Item_3791001' and change_type='2' and partition_date between '2026-11-29' and '2026-12-07' and try_cast(server_id as integer) in ({FESTS['黑五']['sv']}) group by 1""")
 else:
  run(k,f"""select user_id uid,max(if(change_type='1',created_at,null)) gain,max(if(reason_id='dig_keys',created_at,null)) dig,sum(if(change_type='1',cast(change_count as bigint),0)) got,sum(if(reason_id='dig_keys',cast(change_count as bigint),0)) used from v1090.ods_user_asset where {where('黑五','11-23',7)} and asset_id='Item_8501001' group by 1""")
with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(extra,['slotcheck','balance']))
