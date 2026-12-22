"""Collect this session's exact SS R2 source job to E; no device or APK operations."""
import os,json,subprocess,sys,shutil
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');job='20261119-222825-b1b626';J=E/'下载作业'/job
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');J.mkdir(parents=True,exist_ok=True)
env=os.environ.copy();temp=E/'_temp';temp.mkdir(exist_ok=True);env['TEMP']=env['TMP']=str(temp)
def command(args):return json.loads(subprocess.check_output([awm]+args,encoding='utf-8',env=env))
def write(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
status=command(['status',job,'--json']);write(J/'job_status.json',status)
if status['state'] not in ('passed','failed','error','cancelled','lost'):
 print(json.dumps({'job':job,'state':status['state'],'collected':False}));raise SystemExit(3)
verified=command(['verify',job,'--dir',str(E/'下载输入/ss_city_native10_0554_r2'),'--no-git','--json']);write(J/'source_verify.json',verified);assert verified['matches']
assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>4*2**30
if not (J/'out/download_manifest.json').is_file():
 print(json.dumps({'fetching':job,'to':str(J)},ensure_ascii=False),flush=True)
 with (J/'fetch.log').open('w',encoding='utf-8') as f:subprocess.run([awm,'fetch',job,'--to',str(J)],env=env,stdout=f,stderr=subprocess.STDOUT,encoding='utf-8',check=True)
result=json.loads((J/'out/download_manifest.json').read_text(encoding='utf-8-sig'))
missing=[]
for r in result['receipts']:
 p=J/r['path']
 if r['accepted'] and (not p.is_file() or p.stat().st_size!=r['actual_bytes']):missing.append(r['path'])
if missing:
 print(json.dumps({'job':job,'status':'LOCAL_FETCH_PARTIAL_NOT_COMPLETE','missing_or_partial_count':len(missing),'note':'A manifest may arrive before data files. Do not claim collection complete or start a duplicate live fetch.'}));raise SystemExit(4)
print(json.dumps({'job':job,'state':status['state'],'accepted':result['accepted'],'planned':result['physical_planned'],'complete':result['complete'],'bytes':result['bytes'],'path':str(J)},ensure_ascii=False))
