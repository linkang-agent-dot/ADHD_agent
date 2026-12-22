import pathlib,json,urllib.request,hashlib,datetime as dt
R=pathlib.Path(__file__).resolve().parent
src=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261102_BUG复查_095056\remaining_aics\reply_readiness\6ae76dd1f46a0266109d5006.json')
d=json.loads(src.read_text(encoding='utf-8-sig'))
if isinstance(d,dict):rows=d.get('messages') or d.get('data') or d.get('rows')
else:rows=d
assert isinstance(rows,list)
manifest=[]
for x in rows:
 if x.get('sender')!='PLAYER':continue
 for a in x.get('files') or []:
  p=R/a['name']
  if not p.exists():p.write_bytes(urllib.request.urlopen(a['url'],timeout=45).read())
  manifest.append({'source_messages':str(src),'message_id':x['id'],'message_bjt':dt.datetime.fromtimestamp(x['createdAt']/1000,dt.timezone(dt.timedelta(hours=8))).isoformat(),'file':p.name,'url':a['url'],'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
(R/'attachment_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(manifest,ensure_ascii=False))
