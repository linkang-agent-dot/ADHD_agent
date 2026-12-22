"""Submit/collect exact original Nova container, preserving native SHA. D-only; no game package downloads."""
import argparse,json,shutil,subprocess,re,hashlib,os
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['submit','collect']);a=ap.parse_args();R=Path(__file__).resolve().parent;D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');P=D/'原Nova容器回收_16014';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def run(args,**kw):return subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',check=True,**kw)
if a.mode=='submit':
 assert not P.exists() and shutil.disk_usage('D:/').free>5*2**30;inp=P/'input';inp.mkdir(parents=True);temp=P/'awm_temp';temp.mkdir()
 old=next(r for r in read(D/'余19原workspace续查/原PNG回收14/回收验证.json')['records'] if r['id']=='16014')
 cfg=read(R.parent/'美术资产/交付暂存/A主城_20261119/LastWar原Nova_第十一批KK_0638/原证据/16014/capture_request.json');bundles=[b for b in cfg['bundles'] if b['name']=='lw_original_nova_apply_host_container'];assert len(bundles)==1
 (inp/'input.json').write_text(json.dumps({'workspace':old['source_workspace'],'source_job':old['source_job'],'receipt_sha256':old['original_receipt_SHA256'],'bundles':bundles},indent=2),encoding='utf-8');shutil.copyfile(R/'lw_nova_original_container_worker_01a1f6a7.py',inp/'recover.py')
 r=run([AWM,'run','--dir',str(inp),'--no-git','--worker','mac13','--workspace','lw-6a7-nova-original-'+datetime.now().strftime('%Y%m%d%H%M%S'),'--output','out/**','--timeout','5m','--detach','--','python3','recover.py'],env=dict(os.environ,TEMP=str(temp),TMP=str(temp)));jobs=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',r.stdout+'\n'+r.stderr);assert jobs;(P/'job.json').write_text(json.dumps({'job':jobs[-1],'at':datetime.now().astimezone().isoformat()},indent=2),encoding='utf-8');print(jobs[-1]);raise SystemExit()
job=read(P/'job.json')['job'];s=json.loads(run([AWM,'status',job,'--json']).stdout);assert s['state']=='passed';v=json.loads(run([AWM,'verify',job,'--json'],cwd=P/'input').stdout);assert v['matches'];fetch=P/'result';fetch.mkdir(exist_ok=True);run([AWM,'fetch',job,'--to',str(fetch)],env=dict(os.environ,TEMP=str(P/'awm_temp'),TMP=str(P/'awm_temp')));m=read(fetch/'out/bundle_provenance.json');cache=D/'原生束缓存';cache.mkdir(exist_ok=True)
for b in m['records']:
 p=fetch/'out'/b['file'];assert sha(p)==b['sha256'];target=cache/b['sha256']
 if target.exists():assert sha(target)==b['sha256']
 else:os.link(p,target)
m.update(recovery_job=job,input_verify=v,E_new_files=False);(P/'回收验证.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'recovered':m['records'],'proof':str(P/'回收验证.json')},ensure_ascii=False))
