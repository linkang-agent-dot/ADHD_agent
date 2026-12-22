import sys,pathlib,subprocess,json,hashlib,datetime as dt,importlib.util,os,concurrent.futures
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
root=pathlib.Path(r'D:\CodexEvidence\X3_Regatta\20261102_BUG复查_095056\rose_case');src=root/'source';src.mkdir(exist_ok=True)
repo=r'C:\x3-project';ref=subprocess.check_output(['git','-C',repo,'rev-parse','origin/master'],text=True).strip()
paths=['server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs','server/GameServer.Hotfix/PlayerMeta/DateMemoryMeta.cs','server/GameServer.Hotfix/PlayerMeta/DateMemoryMeta.Msg.cs','client/Assets/Scripts/CSShared/Common/Task/CommonTaskType.cs','client/Assets/Scripts/CSShared/Common/Task/CommonTaskType.Ex.cs','gdconfig/tsv/ActvGuildRegatta__ActvGuildRegattaTask.tsv','gdconfig/tsv/TaskType__TaskType.tsv','gdconfig/tsv/Item__Item.tsv']
records=[]
for p in paths:
 b=subprocess.check_output(['git','-C',repo,'show',ref+':'+p]);dest=src/pathlib.Path(p).name;dest.write_bytes(b);records.append({'ref':ref,'path':p,'snapshot':str(dest),'sha256':hashlib.sha256(b).hexdigest()})
(root/'source_manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
base=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\上线行为持续监控')
import winreg
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
spec=importlib.util.spec_from_file_location('monitor',base/'monitor.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
queries={
'player_date_events':"SELECT * FROM v1090.ods_user_event WHERE partition_date BETWEEN '2026-11-01' AND '2026-11-02' AND user_id='2599280' AND lower(event_name) LIKE '%date%' ORDER BY created_at",
'watermarks':"SELECT 'event' source,max(created_at) latest FROM v1090.ods_user_event WHERE partition_date='2026-11-02' AND server_id='2660' UNION ALL SELECT 'asset',max(created_at) FROM v1090.ods_user_asset WHERE partition_date='2026-11-02' AND server_id='2660' UNION ALL SELECT 'activity',max(created_at) FROM v1090.ods_user_activity WHERE partition_date='2026-11-02' AND server_id='2660'"
}
def run(kv):
 n,s=kv;r=m.query(n,s,root);print(n,len(r),json.dumps(r,ensure_ascii=False),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:list(p.map(run,queries.items()))
spec=importlib.util.spec_from_file_location('v',base.parent/'20261030_正式池故障排查'/'post_hotfix_verify.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
q='{env="prod",type="app/v1",module="PlayService",serverid="2660"} |= "2599280" |~ "GuildRegatta|DateMemory|DateDrawCard"'
r=v.logs(q,dt.datetime.fromisoformat('2026-11-02T00:00:00+08:00'),dt.datetime.fromisoformat('2026-11-02T04:00:00+08:00'),root/'nov2_focused_requests.json');print('focused requests',len(r),flush=True)
