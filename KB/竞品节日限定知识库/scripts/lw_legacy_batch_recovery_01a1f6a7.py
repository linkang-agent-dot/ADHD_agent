"""Recover uniquely located original PNGs, with pre-fetch D-space budget and actual-byte validation."""
import argparse,json,hashlib,shutil,re,os,subprocess,zipfile
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['submit','collect']);a=ap.parse_args();R=Path(__file__).resolve().parent;D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/余19原workspace续查');OUT=D/'原PNG回收14';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def run(args,**kw):return subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',check=True,**kw)
D=Path(os.environ.get('LW_LEGACY_BATCH_PROBE_ROOT',str(D)));OUT=D/os.environ.get('LW_LEGACY_BATCH_RECOVERY_NAME','原PNG回收14');expected=int(os.environ.get('LW_LEGACY_BATCH_EXPECTED','14'))
if a.mode=='submit':
 assert not OUT.exists() and shutil.disk_usage('D:/').free>5*2**30;OUT.mkdir();inp=OUT/'input';inp.mkdir();tasks=[];plan={r['id']:r for r in read(D/'plan.json')['rows']}
 for r in read(Path(os.environ.get('LW_LEGACY_PROBE_RESULT',str(D/'result/out/original_workspace_probe.json'))))['records']:
  if len(r['hits'])==1 and r['hits'][0]['all_original_frame_files_present']:tasks.append({'id':r['id'],**r['hits'][0],'legacy_deleted_archive':plan[r['id']]['legacy_deleted_ZIP']})
 assert len(tasks)==expected;(inp/'tasks.json').write_text(json.dumps({'tasks':tasks},ensure_ascii=False,indent=2),encoding='utf-8');shutil.copyfile(R/'lw_legacy_batch_recover_worker_01a1f6a7.py',inp/'recover.py')
 temp=OUT/'awm_temp';temp.mkdir();r=run([AWM,'run','--dir',str(inp),'--no-git','--worker','mac13','--workspace','lw-6a7-legacy14-'+datetime.now().strftime('%Y%m%d%H%M%S'),'--output','out/**','--timeout','5m','--detach','--','python3','recover.py'],env=dict(os.environ,TEMP=str(temp),TMP=str(temp)))
 jobs=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',r.stdout+'\n'+r.stderr);assert jobs;(OUT/'job.json').write_text(json.dumps({'job':jobs[-1],'at':datetime.now().astimezone().isoformat()},indent=2),encoding='utf-8');print(jobs[-1]);raise SystemExit()
job=read(OUT/'job.json')['job'];s=json.loads(run([AWM,'status',job,'--json']).stdout);assert s['state']=='passed';logs=run([AWM,'logs',job,'--tail','10']).stdout;lines=[x.split('RECOVERY_READY ',1)[1] for x in logs.splitlines() if 'RECOVERY_READY ' in x];assert len(lines)==1;ready=json.loads(lines[0]);budget=ready['archive_bytes']*2+256*2**20
assert shutil.disk_usage('D:/').free-budget>5*2**30,'D budget must retain5GiB; retain remote outputs until leader frees space'
v=json.loads(run([AWM,'verify',job,'--json'],cwd=OUT/'input').stdout);assert v['matches'];fetch=OUT/'result';fetch.mkdir(exist_ok=True);run([AWM,'fetch',job,'--to',str(fetch)],env=dict(os.environ,TEMP=str(OUT/'awm_temp'),TMP=str(OUT/'awm_temp')))
m=read(fetch/'out/recovery_provenance.json')
for r in m['records']:
 p=fetch/'out'/r['archive'];assert sha(p)==r['archive_SHA256'] and p.stat().st_size==r['archive_bytes']
 with zipfile.ZipFile(p) as z:
  for name,digest in r['metadata_SHA256'].items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
  for f in r['frames']:assert hashlib.sha256(z.read('frames/'+f['file'])).hexdigest()==f['sha256']
 r['local_archive']=str(p)
m.update(recovery_job=job,input_verify=v,E_new_files=False,D_free_GiB=round(shutil.disk_usage('D:/').free/2**30,3));(OUT/'回收验证.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'verified_original_archives':len(m['records']),'ids':[r['id'] for r in m['records']],'archive_GiB':round(ready['archive_bytes']/2**30,3),'D_free_GiB':m['D_free_GiB'],'proof':str(OUT/'回收验证.json')},ensure_ascii=False))
