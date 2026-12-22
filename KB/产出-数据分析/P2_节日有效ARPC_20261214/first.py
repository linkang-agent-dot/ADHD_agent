from study import *
a=load(next(P('..').glob('X3_黑五_挖孔*/data/s01*')))['rows']
print([r['attribute1'][:330] for r in a if r['activity_type']=='19'][:1],flush=True)
s=P('studyxd.sql').read_text()
prefix=s.split(' act as (')[0]
w=s.split('from v1090.ods_user_asset where ')[1].split(' and reason_id=')[0]
def run(k):
 if k=='steps':
  sql=prefix+f""" events as (select user_id,created_at ts,reason_id,change_count,change_type,balance from v1090.ods_user_asset where {w} and asset_id='Item_8501001')
 select user_id,array_join(array_agg(concat(cast(date_diff('millisecond',fp,ts) as varchar),':',reason_id,':',cast(change_count as varchar),':',change_type,':',coalesce(cast(balance as varchar),'?')) order by ts), '|') ev from events join u using(user_id) where sku='208501' and ts between fp-interval '5' second and fp+interval '30' minute group by 1"""
 elif k=='orders':
  sql=prefix.rstrip(', \n')+""" select user_id,array_join(array_agg(concat(cast(date_diff('millisecond',fp,ts) as varchar),':',iap_id,':',cast(v as varchar)) order by ts),'|') ev from orders join u using(user_id) where sku='208501' and live and target group by 1"""
 else:
  sql=prefix+f""" events as (select user_id,created_at ts,json_extract_scalar(attribute1,'$.levelId') lv from v1090.ods_user_activity where {w} and activity_type='19' and json_extract_scalar(attribute1,'$.activityCfgID')='108502')
 select user_id,array_join(array_agg(concat(cast(date_diff('millisecond',fp,ts) as varchar),':',lv) order by ts),'|') ev from events join u using(user_id) where sku='208501' and ts between fp-interval '5' minute and fp+interval '30' minute group by 1"""
 a=get('first_'+k,sql,True);print(k,str(a[0]['ev'])[:180],flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(run,['steps','orders','levels']))
