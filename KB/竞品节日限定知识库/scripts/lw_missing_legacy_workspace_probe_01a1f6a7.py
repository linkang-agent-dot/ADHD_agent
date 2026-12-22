"""Submit/collect the bounded read-only remaining legacy-workspace probe; D outputs only."""
import argparse,json,re,subprocess,shutil,os
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['submit','collect']);a=ap.parse_args()
R=Path(__file__).resolve().parent;D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/余19原workspace续查');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
D=Path(os.environ.get('LW_LEGACY_PROBE_ROOT',str(D)))
def run(args,**kw):return subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',check=True,**kw)
if a.mode=='submit':
 assert not (D/'job.json').exists() and shutil.disk_usage('D:/').free>5*2**30
 inp=D/'input';inp.mkdir();shutil.copyfile(D/'plan.json',inp/'plan.json');shutil.copyfile(R/'lw_missing_legacy_workspace_probe_worker_01a1f6a7.py',inp/'probe.py');shutil.copyfile(R/'png_rgb_fingerprint_01a1f6a7.py',inp/'png_rgb_fingerprint.py');temp=D/'awm_temp';temp.mkdir()
 r=run([AWM,'run','--dir',str(inp),'--no-git','--worker','mac13','--workspace','lw-6a7-old19-probe-'+datetime.now().strftime('%Y%m%d%H%M%S'),'--output','out/**','--timeout','5m','--detach','--','python3','probe.py'],env=dict(os.environ,TEMP=str(temp),TMP=str(temp)))
 jobs=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',r.stdout+'\n'+r.stderr);assert jobs
 (D/'job.json').write_text(json.dumps({'job':jobs[-1],'at':datetime.now().astimezone().isoformat(),'input':str(inp)},indent=2),encoding='utf-8');print(jobs[-1]);raise SystemExit()
job=read(D/'job.json')['job'];status=json.loads(run([AWM,'status',job,'--json']).stdout);assert status['state']=='passed'
v=json.loads(run([AWM,'verify',job,'--json'],cwd=D/'input').stdout);assert v['matches'];result=D/'result';result.mkdir(exist_ok=True);run([AWM,'fetch',job,'--to',str(result)])
(D/'input_verify.json').write_text(json.dumps(v,indent=2),encoding='utf-8');m=read(result/'out/original_workspace_probe.json');print(json.dumps({'job':job,'result':str(result/'out/original_workspace_probe.json'),'complete_unique':[r['id'] for r in m['records'] if len(r['hits'])==1 and r['hits'][0]['all_original_frame_files_present']],'ambiguous':[r['id'] for r in m['records'] if len(r['hits'])>1],'no_hit':[r['id'] for r in m['records'] if not r['hits']]},ensure_ascii=False))
