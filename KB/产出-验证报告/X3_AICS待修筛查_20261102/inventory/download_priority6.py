import sys
sys.dont_write_bytecode=True
import json,pathlib,urllib.request,urllib.parse,concurrent.futures,hashlib,datetime as dt
R=pathlib.Path(__file__).parent;d=json.loads((R/'priority6.json').read_text(encoding='utf-8'));jobs=[]
for rec in d['candidates']:
 for i,a in enumerate(rec['attachments'],1):jobs.append((rec['ticketId'],i,a))
def one(job):
 tid,i,a=job;url=a['file']['url'];u=urllib.parse.urlparse(url)
 assert u.scheme=='https' and u.hostname=='tgsus3-assets.cdn.a3games.com','Only exact observed official attachment host'
 req=urllib.request.Request(url,headers={'User-Agent':'X3-AICS-readonly-evidence/1.0'})
 try:
  with urllib.request.urlopen(req,timeout=60) as response:
   content=response.read(20*1024*1024+1);ct=response.headers.get('Content-Type','')
  if len(content)>20*1024*1024:raise ValueError('Attachment exceeds20MiB, retain sourceURL')
  suffix='.png' if content.startswith(b'\x89PNG') else '.jpg' if content.startswith(b'\xff\xd8') else '.mp4' if content[4:8]==b'ftyp' else '.bin'
  folder=R/'attachments'/tid;folder.mkdir(parents=True,exist_ok=True);out=folder/(str(i).zfill(2)+suffix)
  if out.exists():raise ValueError('Refuse overwrite')
  out.write_bytes(content)
  return {'ticketId':tid,'messageId':a['messageId'],'source_url':url,'local_file':str(out.relative_to(R)),'bytes':len(content),'content_type':ct,'sha256':hashlib.sha256(content).hexdigest(),'downloaded':True,'visual_reviewed':False}
 except Exception as e:return {'ticketId':tid,'messageId':a['messageId'],'source_url':url,'downloaded':False,'error':type(e).__name__+':'+str(e),'visual_reviewed':False}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(one,jobs))
(R/'priority6_attachments.json').write_text(json.dumps({'checked_at':dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(),'read_only_downloads':results,'downloaded':sum(x['downloaded'] for x in results)},ensure_ascii=False,indent=2),encoding='utf-8')
print('ATTACHMENTS',sum(x['downloaded'] for x in results),'/',len(results),flush=True)
