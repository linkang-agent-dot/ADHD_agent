"""Publish immutable shard files first, then the authorized existing c201 index."""
import argparse,hashlib,json,subprocess,sys,urllib.request
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
S=Path(__file__).resolve().parent;E=S.parent/'美术资产/网页元数据分片_20261120'
C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');T=C/'demo/index.html'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
 global E
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,default=E);args=ap.parse_args();E=args.evidence_dir
 from gallery_media_volumes import STATE
 if STATE.exists():
  subprocess.run([sys.executable,'-X','utf8',str(S/'publish_gallery_volumes.py'),'--evidence-dir',str(E)],check=True)
  return
 cfg=read(E/'batch.json') if (E/'batch.json').exists() else None
 if cfg:
  assert read(E/'build-steps.json')['result']=='PASS' and read(E/'local-steps.json')['result']=='PASS'
  assert read(E/'attachment.json')['applied'] and set(read(E/'attachment.json')['keys'])==set(read(E/'approved_scope.json')['approved_keys'])
  proofs=[E/'local/verification.json',E/'performance-local/verification.json']
  assert all(v['cold_first_screen_seconds']<2 and v['main_resource_body_bytes']<8_000_000 for v in read(proofs[1])['performance'])
 else:
  assert read(E/'sequential-local.json')['result']=='PASS'
  assert read(E/'shard-local/verification.json')['result']=='PASS'
  proofs=[E/'shard-local/verification.json',E/'full-native-local/verification.json',E/'full-abc-local/verification.json',E/'full-delta-local/verification.json',E/'full-performance-local/verification.json']
 current=sha(T)
 for p in proofs:
  d=read(p);assert d['result']=='PASS' and all(v['tested_targets'][str(T)]==current for v in d['views']),p
 history=read(Path.home()/'.demo-tap4fun-history.json');matches=[r for r in history if r.get('source')==str(T.parent)]
 assert matches and matches[-1]['login'] is True
 plan=read(E/'media-deployment-plan.json');assert plan['result']=='PASS'
 archive_root=Path(r'D:\gamelab_cache\skin_gallery_storage_20261120\uploaded_archives');assert archive_root.is_dir()
 tar=Path(cfg['upload_archive_path']) if cfg else archive_root/('metadata-shards-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.tar.gz')
 assert tar.resolve().is_relative_to(archive_root.resolve()) and not tar.exists()
 cmd=['tar','czf',str(tar),'-C',str(T.parent),'-T',plan['list']]
 subprocess.run(cmd,check=True,capture_output=True)
 listing=subprocess.run(['tar','tzf',str(tar)],check=True,capture_output=True,encoding='utf-8').stdout.splitlines()
 assert set(listing)=={r['url'] for r in plan['files']}|{'media-manifest.json'} and len(listing)==len(plan['files'])+1
 def upload(kind,field,file):
  cmd=['curl.exe','-sS','--connect-timeout','10','--max-time','180','--fail-with-body','-F',field+'=@'+str(file)+';filename='+('archive.tar.gz' if kind=='upload-folder' else 'index.html'),'http://172.20.90.123:9258/'+kind+'/Demo-tap4fun/gamelab-skin-library_c201']
  r=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace');(E/(kind+'-response.json')).write_text(r.stdout,encoding='utf-8');assert r.returncode==0,(r.returncode,r.stderr)
  body=json.loads(r.stdout);assert body['status']=='success'
  if cfg:(E/('media-upload-response.json' if kind=='upload-folder' else 'index-upload-response.json')).write_text(r.stdout,encoding='utf-8')
  return body
 media_response=upload('upload-folder','archive',tar)
 site='https://demo.tap4fun.com/gamelab-skin-library_c201/'
 with urllib.request.urlopen(site+'media-manifest.json',timeout=30) as r:remote=r.read()
 assert hashlib.sha256(remote).hexdigest()==sha(T.parent/'media-manifest.json')
 samples=[plan['files'][i] for i in sorted({0,len(plan['files'])//2,len(plan['files'])-1})]
 for row in samples:
  with urllib.request.urlopen(site+row['url'],timeout=30) as r:b=r.read()
  assert hashlib.sha256(b).hexdigest()==row['sha256']
 assert sha(T)==current;index_response=upload('upload','file',T)
 with urllib.request.urlopen(site,timeout=30) as r:body=r.read();status=r.status
 assert status==200
 # The server adds its own footer; compare the exact application payload.
 import re
 local_payload=re.search(rb'id="resource-data">(.*?)</script>',T.read_bytes(),re.S).group(1)
 assert re.search(rb'id="resource-data">(.*?)</script>',body,re.S).group(1)==local_payload
 receipt={'result':'UPLOADED_ONLINE_CHECKS_PENDING','url':site,'login':True,'source_sha256':current,'source_bytes':T.stat().st_size,'remote_body_bytes':len(body),'metadata_files_uploaded':len(plan['files']),'metadata_bytes_uploaded':plan['new_bytes'],'archive':str(tar),'archive_sha256':sha(tar),'archive_bytes':tar.stat().st_size,'remote_manifest_sha_verified':True,'remote_sample_shas_verified':len(samples),'media_uploaded_before_index':True,'deleted_files':0,'media_response':media_response,'index_response':index_response,'at':datetime.now().astimezone().isoformat()}
 (E/'deployment.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in receipt.items() if k not in ('media_response','index_response')},ensure_ascii=False))
if __name__=='__main__':main()
