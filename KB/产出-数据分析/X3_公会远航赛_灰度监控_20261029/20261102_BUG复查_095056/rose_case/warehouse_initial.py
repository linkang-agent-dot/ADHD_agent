import sys,os,json,datetime as dt,importlib.util,pathlib,concurrent.futures
sys.dont_write_bytecode=True
sys.stdout.reconfigure(encoding='utf-8')
root=pathlib.Path(r'D:\CodexEvidence\X3_Regatta\20261102_BUG复查_095056\rose_case')
base=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\上线行为持续监控')
import winreg
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as key: os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(key,'DATAIN_API_KEY')[0]
spec=importlib.util.spec_from_file_location('monitor',base/'monitor.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
msgs=json.loads((root.parent/'AICS-6ae76dd1f46a0266109d5006_messages.json').read_text(encoding='utf-8-sig'))
timeline=[{'at_utc':dt.datetime.fromtimestamp(x['createdAt']/1000,dt.timezone.utc).isoformat(),'at_bjt':dt.datetime.fromtimestamp(x['createdAt']/1000,m.TZ).isoformat(),'sender':x['sender'],'fakeSender':x.get('fakeSender'),'content':x.get('content'),'id':x['id']} for x in msgs]
m.save(root/'aics_timeline.json',timeline)
queries={
'player_regatta_activity':"SELECT * FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-10-29' AND '2026-11-02' AND user_id='2599280' AND (activity_type='20' OR json_extract_scalar(attribute1,'$.activityCfgID')='109401') ORDER BY created_at",
'player_target_assets':"SELECT * FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-10-29' AND '2026-11-02' AND user_id='2599280' AND asset_id IN ('Item_1022','Item_1020','Item_140033') ORDER BY created_at",
'event_columns':"SHOW COLUMNS FROM v1090.ods_user_event",
'player_task20':"SELECT * FROM v1090.ods_user_task WHERE partition_date BETWEEN '2026-10-29' AND '2026-11-02' AND user_id='2599280' ORDER BY created_at"
}
def run(kv):
 n,s=kv;r=m.query(n,s,root);print(n,len(r),json.dumps(r[:1],ensure_ascii=False,default=str),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:list(p.map(run,queries.items()))
print('PLAYER messages',json.dumps([x for x in timeline if x['sender']=='PLAYER'],ensure_ascii=False),flush=True)
