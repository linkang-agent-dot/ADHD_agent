"""Recover small accepted original requests, with exact old receipt binding, to D only."""
import argparse,json,hashlib,subprocess,shutil,os,re
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['submit','collect']);a=ap.parse_args()
R=Path(__file__).resolve().parent;D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');P=D/'原Nova请求回收2';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P=D/os.environ.get('LW_LEGACY_REQUEST_DIR','原Nova请求回收2');ids=os.environ.get('LW_LEGACY_REQUEST_IDS','16039,16193').split(',')
def run(args,**kw):return subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',check=True,**kw)
if a.mode=='submit':
 assert not P.exists() and shutil.disk_usage('D:/').free>5*2**30;inp=P/'input';inp.mkdir(parents=True);temp=P/'awm_temp';temp.mkdir()
 available=read(D/'余19原workspace续查/原PNG回收14/回收验证.json')['records']
 one=D/'16027已批旧来源绑定/原PNG回收1/回收验证.json'
 if one.is_file():available+=read(one)['records']
 tasks=[r for r in available if r['id'] in ids];assert len(tasks)==len(ids)
 (inp/'tasks.json').write_text(json.dumps([{k:r[k] for k in ['id','source_workspace','source_job','original_receipt_SHA256']} for r in tasks],indent=2),encoding='utf-8');shutil.copyfile(R/'lw_recover_original_requests_worker_01a1f6a7.py',inp/'recover.py')
 response=run([AWM,'run','--dir',str(inp),'--no-git','--worker','mac13','--workspace','lw-6a7-request2-'+datetime.now().strftime('%Y%m%d%H%M%S'),'--output','out/**','--timeout','5m','--detach','--','python3','recover.py'],env=dict(os.environ,TEMP=str(temp),TMP=str(temp)))
 jobs=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',response.stdout+'\n'+response.stderr);assert jobs;(P/'job.json').write_text(json.dumps({'job':jobs[-1],'at':datetime.now().astimezone().isoformat()},indent=2),encoding='utf-8');print(jobs[-1]);raise SystemExit()
job=read(P/'job.json')['job'];assert json.loads(run([AWM,'status',job,'--json']).stdout)['state']=='passed';verification=json.loads(run([AWM,'verify',job,'--json'],cwd=P/'input').stdout);assert verification['matches']
assert shutil.disk_usage('D:/').free>5.01*2**30
run([AWM,'fetch',job,'--to',str(P/'result')],env=dict(os.environ,TEMP=str(P/'awm_temp'),TMP=str(P/'awm_temp')))
m=read(P/'result/out/provenance.json');mapping={};cache=D/'原生束缓存'
for row in m['records']:
 p=P/'result/out'/row['id']/'capture_request.json';assert sha(p)==row['request_sha256'];cfg=read(p);assert cfg['skinId']==row['id'];mapping[row['id']]={'path':str(p),'sha256':sha(p),'source_job':row['source_job'],'provenance':str(P/'回收验证.json')}
 for b in row['bundles']:
  source=p.parent/b['file'];assert sha(source)==b['sha256'];dest=cache/b['sha256']
  if dest.exists():assert sha(dest)==b['sha256']
  else:os.link(source,dest)
m.update(recovery_job=job,input_verify=verification,E_new_files=False);(P/'回收验证.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');(P/'request_map.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'recovered':list(mapping),'proof':str(P/'回收验证.json')},ensure_ascii=False))
