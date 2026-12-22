"""Recertify byte-identical input snapshots for archived404 review jobs; never recapture or reencode."""
import argparse,json,hashlib,os,shutil,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['stage','finalize']);ap.add_argument('--review',type=Path,required=True);ap.add_argument('--clone-root',type=Path);ap.add_argument('--worker',default='pc-2010092');a=ap.parse_args();plan_path=D/(a.review.stem+'_历史404认证计划.json')
def run(args):
 scratch=Path('D:/gamelab_cache/_awm/_temp')
 assert shutil.disk_usage('D:/').free>=5*2**30,'Leader14:25: D below5GiB; stop and report, never fall back to E'
 scratch.mkdir(parents=True,exist_ok=True)
 return subprocess.run([AWM,*args],capture_output=True,encoding='utf-8',errors='replace',env=dict(os.environ,TEMP=str(scratch),TMP=str(scratch)))
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
if a.mode=='stage':
 assert not plan_path.exists();jobs=read(D/'作业.json')['jobs'];items={}
 for r in read(a.review)['accepted']:
  j=jobs[r['batch']]
  for kind in ('native','encode'):
   jid=j[kind+'_job'];inp=j[kind+'_input']
   if jid in items:assert items[jid]['original_input']==inp;items[jid]['batches'].append(r['batch']);continue
   items[jid]=dict(original_job=jid,original_input=inp,kind=kind,batches=[r['batch']])
 def query(item):
  result=run(['status',item['original_job'],'--json']);return item,result
 records=[]
 with ThreadPoolExecutor(max_workers=4) as pool:
  for item,result in pool.map(query,items.values()):
   if result.returncode==0:assert json.loads(result.stdout)['state']=='passed';continue
   assert '404' in result.stderr and 'not-found' in result.stderr,(item['original_job'],result.stderr)
   archive=E/('原生作业' if item['kind']=='native' else '导出作业')/item['original_job'];st=read(archive/'job_status.json');vf=read(archive/'source_verify.json');assert st['state']=='passed' and vf['matches'] and st['fingerprint']==vf['jobFingerprint']==vf['localFingerprint']
   source=Path(item['original_input']);clone_root=a.clone_root or Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');clone=clone_root/'认证输入'/('ss_back_recert_'+item['original_job']+'_'+item['kind']);assert not clone.exists()
   same_drive=source.drive.lower()==clone.drive.lower();required=0 if same_drive else sum(p.stat().st_size for p in source.rglob('*') if p.is_file())
   assert clone.drive.upper()=='D:','Leader14:25: snapshot clones must stay on D; E source is read-only'
   assert shutil.disk_usage('D:/').free>=5*2**30+2*required,'Insufficient snapshot budget; stop and report, do not delete originals'
   shutil.copytree(source,clone,copy_function=os.link if same_drive else shutil.copyfile)
   item.update(clone=str(clone),original_fingerprint=st['fingerprint'],archived_passed_status=str(archive/'job_status.json'),archived_passed_status_sha256=sha(archive/'job_status.json'),archived_source_verify=str(archive/'source_verify.json'),archived_source_verify_sha256=sha(archive/'source_verify.json'),current_service_error=result.stderr.strip(),fresh_recertify_job=None)
   records.append(item)
 plan=dict(at=datetime.now().astimezone().isoformat(),review=str(a.review),records=records,scope='Source input snapshot only; original archived passed/verify and original raw media remain authoritative. No new capture/encoding and no qualification count increase.')
 write(plan_path,plan)
 for index,item in enumerate(records):
  result=run(['run','--dir',item['clone'],'--no-git','--workspace','ss-back-01a1f32a-recert-'+item['original_job'],'--worker',a.worker,'--timeout','5m','--detach','--json','--','python','-c','pass']);assert result.returncode==0,result.stderr
  events=[json.loads(s) for s in result.stdout.splitlines() if s.startswith('{')];start=next(s for s in events if s.get('event')=='start');assert start['fingerprint']==item['original_fingerprint'];item['fresh_recertify_job']=start['job'];write(plan_path,plan)
  print(json.dumps(dict(original_job=item['original_job'],fresh_no_media_job=start['job'],fingerprint=start['fingerprint']),ensure_ascii=False),flush=True)
else:
 plan=read(plan_path);jobs=read(D/'作业.json')
 for item in plan['records']:
  jid=item['fresh_recertify_job'];assert jid
  result=run(['status',jid,'--json']);assert result.returncode==0,result.stderr;st=json.loads(result.stdout);assert st['state']=='passed',(jid,st['state'])
  result=run(['verify',jid,'--dir',item['original_input'],'--no-git','--json']);assert result.returncode==0,result.stderr;vf=json.loads(result.stdout);assert vf['matches'] and st['fingerprint']==item['original_fingerprint']
  p=D/'历史索引认证回执'/(item['original_job']+'.json');assert not p.exists()
  receipt={**item,'original_service_query_current_state':'not-found HTTP404','fresh_snapshot_is_original_capture_or_encode':False,'fresh_status':st,'fresh_input_verify':vf,'recorded_at':datetime.now().astimezone().isoformat()};write(p,receipt)
  for batch in set(item['batches']):jobs['jobs'][batch].setdefault('archived_job_recertifications',{})[item['original_job']]={'receipt':str(p),'sha256':sha(p)}
 write(D/'作业.json',jobs);plan['finalized']=datetime.now().astimezone().isoformat();write(plan_path,plan);print(json.dumps(dict(recertified=len(plan['records']),media_generated=0,new_qualification_count=0),ensure_ascii=False))
