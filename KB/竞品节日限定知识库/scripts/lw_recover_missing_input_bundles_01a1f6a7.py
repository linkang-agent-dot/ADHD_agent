"""Recover original missing dependency inputs from immutable old workspaces; never rebuild a bundle."""
import argparse,json,hashlib,subprocess,shutil,os,re
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['submit','collect']);a=ap.parse_args();R=Path(__file__).resolve().parent;D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');P=D/'原缺失依赖回收4';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
P=D/os.environ.get('LW_LEGACY_DEPENDENCY_DIR','原缺失依赖回收4');ids=os.environ.get('LW_LEGACY_DEPENDENCY_IDS','10019,16013,16039,16193').split(',')
def run(args,**kw):return subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',check=True,**kw)
if a.mode=='submit':
 assert not P.exists();inp=P/'input';inp.mkdir(parents=True);temp=P/'awm_temp';temp.mkdir();scope={r['id']:r for r in read(Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120/approved_scope.json'))['records']};oldrefs={r['id']:r for r in read(D/'余19原workspace续查/原PNG回收14/回收验证.json')['records']};overrides=read(D/'原Nova请求回收2/request_map.json');tasks=[];seen=set()
 one=D/'16027已批旧来源绑定/原PNG回收1/回收验证.json'
 if one.is_file():oldrefs.update({r['id']:r for r in read(one)['records']})
 override_file=os.environ.get('LW_LIGHT_ORIGINAL_REQUEST_MAP')
 if override_file:overrides.update(read(Path(override_file)))
 for sid in ids:
  row=scope[sid];old=row['approved_record'];p=(Path(old['original_evidence_directory']) if old.get('original_evidence_directory') else Path(row['manifest']).parent/'原证据'/sid)/'capture_request.json'
  if sid in overrides:p=Path(overrides[sid]['path'])
  cfg=read(p);missing=[]
  for b in cfg['bundles']:
   if b['sha256'] in seen:continue
   seen.add(b['sha256']);local=D/'原生束缓存'/b['sha256']
   if not local.is_file():missing.append(b)
  if missing:tasks.append({'id':sid,'source_workspace':oldrefs[sid]['source_workspace'],'source_job':oldrefs[sid]['source_job'],'original_receipt_SHA256':oldrefs[sid]['original_receipt_SHA256'],'bundles':missing})
 assert tasks;(inp/'tasks.json').write_text(json.dumps(tasks,indent=2),encoding='utf-8');shutil.copyfile(R/'lw_recover_missing_input_bundles_worker_01a1f6a7.py',inp/'recover.py')
 result=run([AWM,'run','--dir',str(inp),'--no-git','--worker','mac13','--workspace','lw-6a7-deps4-'+datetime.now().strftime('%Y%m%d%H%M%S'),'--output','out/**','--timeout','5m','--detach','--','python3','recover.py'],env=dict(os.environ,TEMP=str(temp),TMP=str(temp)))
 jobs=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',result.stdout+'\n'+result.stderr);assert jobs;(P/'job.json').write_text(json.dumps({'job':jobs[-1]},indent=2),encoding='utf-8');print(json.dumps({'job':jobs[-1],'missing_dependency_count':sum(len(x['bundles']) for x in tasks)}));raise SystemExit()
job=read(P/'job.json')['job'];assert json.loads(run([AWM,'status',job,'--json']).stdout)['state']=='passed';lines=run([AWM,'logs',job,'--tail','8']).stdout.splitlines();ready=[json.loads(s.split('BUNDLES_READY ',1)[1]) for s in lines if 'BUNDLES_READY ' in s];assert len(ready)==1
assert shutil.disk_usage('D:/').free-ready[0]['bytes']*2-16*2**20>5*2**30,'Retain remote files until D budget recovers'
verification=json.loads(run([AWM,'verify',job,'--json'],cwd=P/'input').stdout);assert verification['matches'];run([AWM,'fetch',job,'--to',str(P/'result')],env=dict(os.environ,TEMP=str(P/'awm_temp'),TMP=str(P/'awm_temp')));m=read(P/'result/out/provenance.json')
for b in m['records']:
 p=P/'result/out'/b['output'];assert sha(p)==b['sha256'];dest=D/'原生束缓存'/b['sha256']
 if dest.exists():assert sha(dest)==b['sha256']
 else:os.link(p,dest)
m.update(recovery_job=job,input_verify=verification,E_new_files=False);(P/'回收验证.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'recovered':len(m['records']),'bytes':ready[0]['bytes']},ensure_ascii=False))
