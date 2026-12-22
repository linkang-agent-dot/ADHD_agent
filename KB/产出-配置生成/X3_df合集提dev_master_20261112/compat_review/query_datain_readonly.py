import datetime,json,os,sys,winreg
from pathlib import Path
HERE=Path(__file__).resolve().parent
if not os.environ.get('DATAIN_API_KEY'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from query_trino import execute_sql
queries={
'order_rod_packs':"SELECT iap_id,pay_status,count(*) AS events,count(DISTINCT user_id||':'||server_id) AS players,min(partition_date) first_day,max(partition_date) last_day FROM iceberg.v1090.ods_user_order WHERE iap_id IN ('4903071','4903072','4903073','4903074','4903075') GROUP BY 1,2",
'asset_rod_items':"SELECT asset_id,change_type,reason_id,reason_sub_id,count(*) AS events,count(DISTINCT user_id||':'||server_id) AS players,min(partition_date) first_day,max(partition_date) last_day FROM iceberg.v1090.ods_user_asset WHERE asset_id IN ('Item_9201074','Item_9201076') GROUP BY 1,2,3,4",
'asset_rod_pack_sources':"SELECT reason_sub_id,change_type,count(*) AS events,count(DISTINCT user_id||':'||server_id) AS players,min(partition_date) first_day,max(partition_date) last_day FROM iceberg.v1090.ods_user_asset WHERE reason_id='buy_gift' AND reason_sub_id IN ('4903071','4903072','4903073','4903074','4903075') GROUP BY 1,2",
'fishing_activity':"SELECT activity_type,count(*) AS events,count(DISTINCT user_id||':'||server_id) AS players,min(partition_date) first_day,max(partition_date) last_day FROM iceberg.v1090.ods_user_activity WHERE activity_type='501' GROUP BY 1",
'coverage_orders':"SELECT min(partition_date) first_day,max(partition_date) last_day,count(*) AS events FROM iceberg.v1090.ods_user_order",
'coverage_assets':"SELECT min(partition_date) first_day,max(partition_date) last_day FROM iceberg.v1090.ods_user_asset",
}
out={'queried_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'datasource':'TRINO_HF','queries':{},'limitations':'ODS logs only, not current goldus3 Mongo inventory; no-hit is not never owned, not proof of no live activity.'}
for name,sql in queries.items():
    try:
        d=execute_sql(sql,1000,'TRINO_HF');out['queries'][name]={'sql':sql,'result':d};print(name,json.dumps(d,ensure_ascii=False),flush=True)
    except Exception as e:out['queries'][name]={'sql':sql,'error':str(e)};print(name,'ERROR',str(e),flush=True)
    (HERE/'datain_readonly_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
