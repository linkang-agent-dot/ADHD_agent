import sys
sys.dont_write_bytecode=True
import os,json,pathlib,datetime as dt,importlib.util,subprocess,hashlib,concurrent.futures,winreg
ROOT=pathlib.Path(__file__).parent
BASE=ROOT.parents[3]
TZ=dt.timezone(dt.timedelta(hours=8))
REF='4cdbb11f1114365b904bd557a05d15209e4e597b'
def save(n,x): (ROOT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def source():
 paths=['server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs','server/GameServer.Hotfix/PlayerMeta/ResMeta.cs','server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs','server/GameServer.Hotfix/PlayerMeta/Storage/StorageMeta.cs','client/Assets/Scripts/CSShared/Game/Task/TaskManager.cs','client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityGuildRegattaCondition.cs','gdconfig/tsv/ActvGuildRegatta__ActvGuildRegattaTask.tsv','gdconfig/tsv/Item__Item.tsv','client/Assets/Scripts/CSSharedHotfix/Common/Task/TaskType.cs','client/Assets/Scripts/CSSharedHotfix/Common/Utils/GuildRegattaAlgorithm.cs']
 manifest=[]
 for p in paths:
  r=subprocess.run(['git','show',REF+':'+p],cwd=r'C:\x3-project',capture_output=True,check=True)
  out=ROOT/'source'/pathlib.Path(p).name;out.parent.mkdir(exist_ok=True);out.write_bytes(r.stdout)
  manifest.append({'ref':REF,'path':p,'snapshot':str(out.relative_to(ROOT)),'sha256':hashlib.sha256(r.stdout).hexdigest()})
 save('source_manifest.json',manifest);print('source',len(paths),flush=True)
def warehouse():
 with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
 m=mod('monitor',BASE/'上线行为持续监控'/'monitor.py')
 w="partition_date BETWEEN '2026-10-29' AND '2026-11-02' AND user_id='2086290'"
 qs={'all_diamond_assets':"SELECT created_at_str,server_id,user_id,asset_id,change_type,change_count,reason_id FROM v1090.ods_user_asset WHERE "+w+" AND asset_id='Item_1002' ORDER BY created_at",'latest_task20':"SELECT created_at_str,server_id,user_id,activity_id,activity_type,attribute1 FROM v1090.ods_user_activity WHERE "+w+" AND activity_type='20' ORDER BY created_at",'watermarks':"SELECT 'asset' source,max(created_at_str) latest FROM v1090.ods_user_asset WHERE "+w+" UNION ALL SELECT 'activity',max(created_at_str) FROM v1090.ods_user_activity WHERE "+w}
 for n,q in qs.items():
  rows=m.query(n,q,ROOT);print(n,len(rows),flush=True)
def aics():
 adapter=mod('adapter',BASE/'上线行为持续监控'/'bug_monitor.py');old=adapter.existing_module()
 path='/ticket-chat/ticket-message-all?ticketId=6ae748e8f46a0266109d208e'
 rows=old.ark(path);save('latest_aics_messages.json',{'queried_at':dt.datetime.now(TZ).isoformat(),'path':path,'messages':rows});print('aics',len(rows),flush=True)
if len(sys.argv)>1 and sys.argv[1]=='source':
 source();sys.exit(0)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:
 for x in concurrent.futures.as_completed([p.submit(source),p.submit(warehouse),p.submit(aics)]):x.result()

