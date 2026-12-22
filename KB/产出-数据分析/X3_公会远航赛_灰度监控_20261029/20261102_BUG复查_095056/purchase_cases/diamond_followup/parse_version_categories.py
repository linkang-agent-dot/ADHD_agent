import pathlib,json,sys,hashlib,datetime as dt,importlib.util
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8');r=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261102_BUG复查_095056\purchase_cases\diamond_followup');base=r.parents[2]
rec=[]
for p in sorted(r.glob('client_version_*.json')):
 if p.name=='client_version_summary.json':continue
 d=json.loads(p.read_text(encoding='utf8'));original=hashlib.sha256(p.read_bytes()).hexdigest()
 for x in d['rows']:
  if '->LoginReq:' not in x['line']:continue
  pre,b=x['line'].split('->LoginReq:',1);q=json.loads(b);ci=q.get('cInfo') or {}
  rec.append({'at_bjt':x['timestamp'],**{k:ci.get(k) for k in ['version','build','patchVer','scriptVer','tableDataVer','msgVer','platform','bundleID']}})
  for key in ['accountToken','jwt','characterJwt']:
   if key in q:q[key]='[REDACTED_AUTH_TOKEN]'
  for key in ['deviceToken','flagSecret']:
   if key in ci:ci[key]='[REDACTED]'
  x['line']=pre+'->LoginReq:'+json.dumps(q,ensure_ascii=False,separators=(',',':'))
 d['redaction']={'fields':['accountToken','jwt','characterJwt','cInfo.deviceToken','cInfo.flagSecret'],'original_file_sha256':original,'reason':'仅保留版本调查必需字段；登录授权材料不进入交付'}
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
rec.sort(key=lambda x:x['at_bjt']);(r/'client_version_summary.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf8')
for x in rec:print(json.dumps(x,ensure_ascii=False))
s=importlib.util.spec_from_file_location('adapter',base/'上线行为持续监控'/'bug_monitor.py');a=importlib.util.module_from_spec(s);s.loader.exec_module(a);old=a.existing_module()
path='/game_info/categories';data=old.ark(path)
(r/'igame_categories.json').write_text(json.dumps({'queried_at':dt.datetime.now().astimezone().isoformat(),'path':path,'data':data},ensure_ascii=False,indent=2),encoding='utf8');print('categories',json.dumps(data,ensure_ascii=False))
