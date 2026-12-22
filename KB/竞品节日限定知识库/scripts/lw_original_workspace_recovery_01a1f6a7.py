"""Recover exact16024 original PNGs from the retained old mac13 workspace; all new files on D."""
import argparse,json,hashlib,shutil,subprocess,re,os,zipfile
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['prepare','submit','collect']);a=ap.parse_args()
R=Path(__file__).resolve().parent;D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/原作业旧PNG恢复_16024');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def run(args,**kw):return subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',check=True,**kw)
if a.mode=='prepare':
    assert not D.exists() and shutil.disk_usage('D:/').free>5*2**30;D.mkdir(parents=True);inp=D/'input';inp.mkdir()
    old=Path('D:/CompetitorRender_fromE/LWFront_01a1f32a_20261119/原AWM作业/20261119-203919-57e21b/out')
    assert sha(old/'receipt.json')=='9f54cad3bf0d60ebb513e20ee92b04b7adc9ed7cee857e0c0bce8b009fc9eb6a'
    cfg={'id':'16024','source_job':'20261119-203919-57e21b','source_workspace':'/Users/tap4fun/awm/worker/workspaces/lwcity-front-X3-fitclock-0439',
         'source_receipt_SHA256':sha(old/'receipt.json'),'cycle_metadata_SHA256':{n:sha(old/'16024/cycle'/n) for n in ['done.json','probe.json','frames.jsonl']},
         'frame_count':194,'first_frame_SHA256':'20ccf3d094ef067b1bcd82cc7791293f0d6d9431b9963881e0b8120e8688a9b9',
         'deleted_legacy_archive_SHA256':'ddcbe0252ff86b39db2743b4f5b76e9c97e6bf4e784845984eff5a1fc475150d'}
    (inp/'recovery_input.json').write_text(json.dumps(cfg,indent=2),encoding='utf-8');shutil.copyfile(R/'lw_original_workspace_recover_worker_01a1f6a7.py',inp/'recover.py')
    print(json.dumps({'prepared':str(inp),'metadata':cfg},ensure_ascii=False));raise SystemExit()
if a.mode=='submit':
    assert not (D/'job.json').exists() and shutil.disk_usage('D:/').free>5*2**30
    temp=D/'awm_temp';temp.mkdir();workspace='lw-6a7-old16024-'+datetime.now().strftime('%Y%m%d%H%M%S')
    r=run([AWM,'run','--dir',str(D/'input'),'--no-git','--worker','mac13','--workspace',workspace,'--output','out/**','--timeout','5m','--detach','--','python3','recover.py'],env=dict(os.environ,TEMP=str(temp),TMP=str(temp)))
    (D/'submit.log').write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');jobs=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',r.stdout+'\n'+r.stderr);assert jobs
    record={'job':jobs[-1],'at':datetime.now().astimezone().isoformat(),'input':str(D/'input'),'workspace':workspace};(D/'job.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print(json.dumps(record));raise SystemExit()
job=read(D/'job.json')['job'];status=json.loads(run([AWM,'status',job,'--json']).stdout);assert status['state']=='passed'
verify=json.loads(run([AWM,'verify',job,'--json'],cwd=D/'input').stdout);assert verify['matches']
fetch=D/'result';fetch.mkdir(exist_ok=True);run([AWM,'fetch',job,'--to',str(fetch)]);m=read(fetch/'out/recovery_provenance.json');archive=fetch/'out'/m['archive'];assert sha(archive)==m['archive_SHA256'] and m['frame_count']==194 and m['source_files_unchanged']
old=Path('D:/CompetitorRender_fromE/LWFront_01a1f32a_20261119/原AWM作业/20261119-203919-57e21b/out/16024/cycle')
with zipfile.ZipFile(archive) as z:
    for name,digest in m['cycle_metadata_SHA256'].items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(old/name)==digest
    for r in m['frames']:assert hashlib.sha256(z.read('frames/'+r['file'])).hexdigest()==r['sha256']
proof={**m,'local_archive':str(archive),'recovery_job':job,'input_verify':verify,'new_archive_container_not_legacy_archive':True,'E_new_files':False}
(D/'回收验证.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'recovered_original_PNG':194,'archive':str(archive),'SHA256':sha(archive),'recovery_job':job,'not_new_render':True},ensure_ascii=False))
