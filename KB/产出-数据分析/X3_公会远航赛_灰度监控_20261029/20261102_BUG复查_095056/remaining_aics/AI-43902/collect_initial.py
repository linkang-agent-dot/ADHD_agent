import sys,os,pathlib,json,datetime as dt,importlib.util,concurrent.futures,hashlib,urllib.request
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8');R=pathlib.Path(__file__).resolve().parent;BASE=R.parents[2];TZ=dt.timezone(dt.timedelta(hours=8))
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=mod('monitor',BASE/'上线行为持续监控'/'monitor.py');adapter=mod('adapter',BASE/'上线行为持续监控'/'bug_monitor.py')
import winreg
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
old=BASE/'20261101_BUG复查_105335'/'aics_messages_6ae5b08cf46a02661098f337.json';(R/'previous_aics.json').write_bytes(old.read_bytes())
def aics():
 api=adapter.existing_module();path='/ticket-chat/ticket-message-all?ticketId=6ae5b08cf46a02661098f337';data=api.ark(path)
 m.save(R/'latest_aics.json',{'queried_at':dt.datetime.now(TZ).isoformat(),'path':path,'messages':data})
 manifest=[]
 for x in data:
  if x.get('sender')=='PLAYER':print('PLAYER',dt.datetime.fromtimestamp(x['createdAt']/1000,TZ).isoformat(),x.get('content'),flush=True)
  for f in x.get('files') or []:
   url=f['url'];content=urllib.request.urlopen(url,timeout=60).read();p=R/f['name'];p.write_bytes(content);manifest.append({'message_id':x['id'],'message_at_bjt':dt.datetime.fromtimestamp(x['createdAt']/1000,TZ).isoformat(),'url':url,'file':str(p),'sha256':hashlib.sha256(content).hexdigest(),'bytes':len(content)})
 m.save(R/'attachment_manifest.json',manifest);print('aics',len(data),'attachments',len(manifest),flush=True)
def warehouse():
 w="partition_date BETWEEN '2026-10-29' AND '2026-11-02' AND user_id='2863213'"
 qs={'activity':"SELECT created_at_str,server_id,user_id,activity_id,activity_type,attribute1 FROM v1090.ods_user_activity WHERE "+w+" AND json_extract_scalar(attribute1,'$.activityCfgID')='109401' ORDER BY created_at",'watermarks':"SELECT 'user_activity' source,max(created_at_str) latest FROM v1090.ods_user_activity WHERE "+w+" UNION ALL SELECT 'user_asset',max(created_at_str) FROM v1090.ods_user_asset WHERE "+w+" UNION ALL SELECT 'server_activity',max(created_at_str) FROM v1090.ods_user_activity WHERE partition_date='2026-11-02' AND server_id='2920'"}
 for n,s in qs.items():r=m.query(n,s,R);print(n,len(r),json.dumps(r[-3:],ensure_ascii=False),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:
 for f in concurrent.futures.as_completed([p.submit(aics),p.submit(warehouse)]):f.result()
