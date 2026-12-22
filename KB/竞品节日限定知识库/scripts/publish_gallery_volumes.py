"""Publish same-origin media volumes first; keep every legacy file and main URL."""
import argparse,hashlib,io,json,re,subprocess,tarfile,urllib.request,uuid
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha,checked_media_path
from gallery_media_volumes import STATE,read,write,make_volume_index,mark_uploaded
C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');T=C/'demo/index.html';SERVER='http://172.20.90.123:9258/';MAIN='Demo-tap4fun/gamelab-skin-library_c201';SITE='https://demo.tap4fun.com/gamelab-skin-library_c201/'
def upload_parts(files,limit=384*2**20):
 parts=[];part=[];size=0
 for row in files:
  assert 0<=row['bytes']<=512*2**20,'Single file exceeds the unchanged 512MiB memory cap'
  if part and size+row['bytes']>limit:parts.append(part);part=[];size=0
  part.append(row);size+=row['bytes']
 if part:parts.append(part)
 assert [r for part in parts for r in part]==files
 assert all(sum(r['bytes'] for r in part)<=512*2**20 for part in parts)
 return parts

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');current=sha(T)
 proofs=[e/'local/verification.json',e/'performance-local/verification.json']
 if cfg.get('media_volume_rollover'):proofs += [e/'volume-local/verification.json',e/'full-native-local/verification.json',e/'full-abc-local/verification.json',e/'full-delta-local/verification.json']
 targets={path:sha(path) for path in read(e/'inspection.json')['targets']}
 for p in proofs:
  d=read(p);assert d['result']=='PASS' and all(all(v['tested_targets'].get(path)==digest for path,digest in targets.items()) for v in d['views']),p
 state=read(STATE);assert state['login'] is True and state['parent_url']==SITE
 manifest=read(T.parent/'media-manifest.json');pending=[r for r in manifest['files'] if not state['files'][r['sha256']]['uploaded']]
 assert all(r['volume']!='main' for r in pending)
 archive_root=Path(r'D:\gamelab_cache\skin_gallery_storage_20261120\uploaded_archives');assert archive_root.is_dir();receipts=[]
 journal=e/'media-upload-parts.json'
 if journal.exists():
  prior=read(journal);assert prior['source_sha256']==current;receipts=prior['parts']
 def upload(kind,field,file,target,label):
  cmd=['curl.exe','-sS','--fail-with-body','--connect-timeout','10','--max-time','180','-F',field+'=@'+str(file)+';filename='+('archive.tar.gz' if field=='archive' else 'index.html'),SERVER+kind+'/'+target]
  r=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace');path=e/(label+'-response.json');path.write_text(r.stdout,encoding='utf-8');assert r.returncode==0,(r.returncode,r.stderr,str(path))
  body=json.loads(r.stdout);assert body['status']=='success',body;return body
 def archive(path,files,index=None):
  assert path.resolve().is_relative_to(archive_root.resolve()) and not path.exists()
  with tarfile.open(path,'w:gz',dereference=True) as tar:
   for row in files:
    source=checked_media_path(T.parent,row['url']);assert sha(source)==row['sha256'];tar.add(source,arcname=row['url'],recursive=False)
   if index:tar.add(index,arcname='index.html',recursive=False)
  with tarfile.open(path) as tar:
   assert all(m.isfile() for m in tar.getmembers()) and {m.name for m in tar.getmembers()}=={r['url'] for r in files}|({'index.html'} if index else set())
 def memory_archive(files,index):
  assert sum(r['bytes'] for r in files)<=512*2**20,'Split larger approved batches; memory upload cap is 512MiB'
  buf=io.BytesIO()
  with tarfile.open(fileobj=buf,mode='w:gz',dereference=True) as tar:
   for row in files:
    source=checked_media_path(T.parent,row['url']);assert sha(source)==row['sha256'];tar.add(source,arcname=row['url'],recursive=False)
   tar.add(index,arcname='index.html',recursive=False)
  buf.seek(0)
  with tarfile.open(fileobj=buf,mode='r:gz') as tar:
   members=tar.getmembers();assert all(m.isfile() for m in members) and {m.name for m in members}=={r['url'] for r in files}|{'index.html'}
  return buf.getvalue()
 def upload_memory(raw,target,label):
  boundary='gallery-'+uuid.uuid4().hex
  header=('--'+boundary+'\r\nContent-Disposition: form-data; name="archive"; filename="archive.tar.gz"\r\nContent-Type: application/gzip\r\n\r\n').encode('ascii')
  body=header+raw+('\r\n--'+boundary+'--\r\n').encode('ascii')
  request=urllib.request.Request(SERVER+'upload-folder/'+target,data=body,headers={'Content-Type':'multipart/form-data; boundary='+boundary},method='POST')
  with urllib.request.urlopen(request,timeout=180) as response:text=response.read().decode('utf-8');assert response.status==200
  (e/(label+'-response.json')).write_text(text,encoding='utf-8');out=json.loads(text);assert out['status']=='success';return out
 for volume in state['volumes']:
  rows=[r for r in pending if r['volume']==volume['name']]
  if not rows:continue
  assert volume['assigned_bytes']<=2_400_000_000
  index=STATE.parent/'volume-sites'/volume['name']/'index.html'
  assert index.is_file(),'Prepare and validate the volume landing before publication; never regenerate an accepted page while publishing'
  text=index.read_text(encoding='utf-8');assert 'company-login-gate' in text and 'companyLoginReady' in text and 'location.replace' in text
  if cfg.get('media_volume_rollover'):assert str(index) in targets and sha(index)==targets[str(index)]
  parts=upload_parts(rows) if cfg.get('media_archive_mode')=='memory' else [rows]
  for number,part in enumerate(parts,1):
   label=volume['name']+'-part-'+str(number)+'-'+part[0]['sha256'][:10]
   if cfg.get('media_archive_mode')=='memory':
    raw=memory_archive(part,index);package=None;archive_sha=hashlib.sha256(raw).hexdigest();archive_bytes=len(raw)
    response=upload_memory(raw,'Demo-tap4fun/'+volume['name'],label);del raw
   else:
    package=archive_root/(label+'-'+datetime.now().strftime('%H%M%S')+'.tar.gz');archive(package,part,index)
    response=upload('upload-folder','archive',package,'Demo-tap4fun/'+volume['name'],label);archive_sha=sha(package);archive_bytes=package.stat().st_size
   for row in [part[i] for i in sorted({0,len(part)//2,len(part)-1})]:
    with urllib.request.urlopen('https://demo.tap4fun.com'+row['public_url'],timeout=30) as r:raw=r.read()
    assert hashlib.sha256(raw).hexdigest()==row['sha256']
   with urllib.request.urlopen('https://demo.tap4fun.com/'+volume['name']+'/',timeout=30) as r:assert b'company-login-gate' in r.read()
   mark_uploaded(part)
   receipts.append({'volume':volume['name'],'part':number,'files':len(part),'file_sha256':[r['sha256'] for r in part],'bytes':sum(r['bytes'] for r in part),'archive':str(package) if package else None,'archive_sha256':archive_sha,'archive_bytes':archive_bytes,'archive_file_written':package is not None,'source_files_retained':True,'response':response,'source':str(index.parent),'login':True})
   write(journal,{'source_sha256':current,'parts':receipts})
   print(json.dumps({'volume':volume['name'],'part':number,'result':'MEDIA_UPLOADED','files':len(part),'uncompressed_bytes':sum(r['bytes'] for r in part)},ensure_ascii=False),flush=True)
 root_archive=Path(cfg['upload_archive_path']);assert root_archive.resolve().is_relative_to(archive_root.resolve()) and not root_archive.exists()
 with tarfile.open(root_archive,'w:gz',dereference=True) as tar:tar.add(T.parent/'media-manifest.json',arcname='media-manifest.json',recursive=False)
 root_response=upload('upload-folder','archive',root_archive,MAIN,'root-manifest');write(e/'media-upload-response.json',root_response)
 with urllib.request.urlopen(SITE+'media-manifest.json',timeout=30) as r:assert hashlib.sha256(r.read()).hexdigest()==sha(T.parent/'media-manifest.json')
 assert sha(T)==current;index_response=upload('upload','file',T,MAIN,'index-upload');write(e/'index-upload-response.json',index_response)
 with urllib.request.urlopen(SITE,timeout=30) as r:body=r.read();assert r.status==200
 assert re.search(rb'id="resource-data">(.*?)</script>',body,re.S).group(1)==re.search(rb'id="resource-data">(.*?)</script>',T.read_bytes(),re.S).group(1)
 result={'result':'UPLOADED_ONLINE_CHECKS_PENDING','url':SITE,'login':True,'source_sha256':current,'source_bytes':T.stat().st_size,'remote_body_bytes':len(body),'media_uploaded_before_index':True,'root_media_growth_bytes':0,'root_files_uploaded':['media-manifest.json','index.html'],'volumes':receipts,'root_archive':str(root_archive),'root_archive_sha256':sha(root_archive),'legacy_media_deleted':0,'at':datetime.now().astimezone().isoformat()};write(e/'deployment.json',result)
 history_path=Path.home()/'.demo-tap4fun-history.json';history_raw=history_path.read_bytes();history=json.loads(history_raw)
 for v in {r['volume']:r for r in receipts}.values():
  history.append({'name':v['volume'],'source':v['source'],'url':'https://demo.tap4fun.com/'+v['volume']+'/','login':True,'time':result['at'],'kind':'media-only supporting volume','parent_url':SITE,'authority':'Same gallery deployment scope; inherits its existing explicit company-login preference.','deployment_receipt':str(e/'deployment.json')})
 assert history_path.read_bytes()==history_raw,'Concurrent deployment history change; do not overwrite it'
 write(history_path,history)
 print(json.dumps({k:v for k,v in result.items() if k!='volumes'},ensure_ascii=False))
if __name__=='__main__':main()
