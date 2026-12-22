import pathlib,subprocess,json,csv,hashlib,datetime as dt,importlib.util,os,sys,concurrent.futures
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent;S=R/'source';S.mkdir(exist_ok=True);BASE=R.parents[3]
refs={'new_master':'4cdbb11f1114365b904bd557a05d15209e4e597b','previous_master':'b5630381ff322b0de5f61095bae9b30e3ef39206','oct30_base':'8fdb7e6b6b3ed6065afb288acf86308e2379e3d3'}
paths=['gdconfig/tsv/ActvGuildRegatta__ActvGuildRegattaTask.tsv','gdconfig/tsv/TaskType__TaskType.tsv','gdconfig/tsv/Item__Item.tsv','server/GameServer.Hotfix/PlayerMeta/DateMemoryMeta.cs','server/GameServer.Hotfix/PlayerMeta/DateMemoryMeta.Msg.cs','server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs','server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs','client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityGuildRegattaCondition.cs','server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs']
manifest=[]
for key,ref in refs.items():
 d=S/key;d.mkdir(exist_ok=True)
 for p in paths:
  b=subprocess.check_output(['git','-C',r'C:\x3-project','show',ref+':'+p]);out=d/pathlib.Path(p).name;out.write_bytes(b)
  manifest.append({'label':key,'ref':ref,'path':p,'file':str(out.relative_to(R)),'sha256':hashlib.sha256(b).hexdigest()})
def save(n,v):(R/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
save('source_manifest.json',manifest)
def table(name):
 with (S/'new_master'/name).open(encoding='utf-8-sig',newline='') as f:rs=list(csv.reader(f,delimiter='\t'))
 h=rs[5];return [dict(zip(h,r)) for r in rs[6:] if r and r[0].isdigit()]
tasks=table('ActvGuildRegatta__ActvGuildRegattaTask.tsv');types=table('TaskType__TaskType.tsv');items=table('Item__Item.tsv')
roses=[r for r in items if any('玫瑰' in str(v) for v in r.values())];rose_ids={r['ID'] for r in roses}|{'1022','140033'}
candidates=[r for r in tasks if r['TaskType']=='800' or any('玫瑰' in str(v) or '约会' in str(v) for v in r.values()) or (r['TaskType'] in ['440','70'] and r['Parameter1'] in rose_ids)]
compact=lambda r:{k:v for k,v in r.items() if v and k in ['ID','Name','NameCN','备注','TaskType','Parameter1','Parameter2','Count','PreTrace','Pool','Jump','EnumName','EventTxt','EventTxt2','Module','模块','RefreshCount','DisplayKey']}
save('task_candidates.json',{'task_count':len(tasks),'rose_item_ids':sorted(rose_ids),'rose_items':[compact(r) for r in roses],'candidates':[compact(r) for r in candidates],'all_item1022_tasks':[compact(r) for r in tasks if '1022' in [r.get('Parameter1'),r.get('Parameter2')]],'type440_rose_matches':[compact(r) for r in tasks if r['TaskType']=='440' and r['Parameter1'] in rose_ids],'task_types':[compact(r) for r in types if r['ID'] in {x['TaskType'] for x in candidates}|{'440','70','800'}]})
print('candidate_tasks',json.dumps([compact(r) for r in candidates],ensure_ascii=False),flush=True)
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=mod('monitor',BASE/'上线行为持续监控'/'monitor.py');a=mod('adapter',BASE/'上线行为持续监控'/'bug_monitor.py')
import winreg
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
def aics():
 path='/ticket-chat/ticket-message-all?ticketId=6ae76dd1f46a0266109d5006';data=a.existing_module().ark(path);save('aics_latest.json',{'queried_at':dt.datetime.now().astimezone().isoformat(),'messages':data});print('AICS',len(data),[(x['createdAt'],x.get('content')) for x in data if x.get('sender')=='PLAYER'][-2:],flush=True)
def samples():
 ids=','.join("'"+r['ID']+"'" for r in candidates if r['TaskType']=='800')
 sql="SELECT created_at_str,server_id,user_id,activity_id,attribute1 FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-10-30' AND '2026-11-02' AND server_id='2660' AND activity_type='20' AND json_extract_scalar(attribute1,'$.activityCfgID')='109401' AND json_extract_scalar(attribute1,'$.taskCfgId') IN ("+ids+") ORDER BY created_at DESC LIMIT 8"
 (R/'positive_samples.sql').write_text(sql,encoding='utf-8');rows=m.query('positive_samples',sql,R);print('positive_samples',len(rows),json.dumps(rows,ensure_ascii=False),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:
 for f in concurrent.futures.as_completed([p.submit(aics),p.submit(samples)]):f.result()
