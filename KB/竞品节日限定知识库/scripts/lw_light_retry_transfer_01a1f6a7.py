"""Retry only this window's terminal AWM input-transfer errors; retain original job and immutable input proof."""
import argparse,json,subprocess,sys,os
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--adopt-job');a=ap.parse_args();E=Path(os.environ['LW_LIGHT_BATCH_ROOT']);AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));p=E/'encode_jobs.json';reg=read(p);prior=reg[a.id];assert not prior.get('verified')
def run(args,**kw):return subprocess.run([AWM,*args],capture_output=True,encoding='utf-8',errors='replace',check=True,timeout=90,**kw)
old=json.loads(run(['status',prior['job'],'--json']).stdout);assert old['state']=='error' and old['error'].startswith('inputs:') and 'mac13' in old['error'];proof=json.loads(run(['verify',prior['job'],'--json'],cwd=prior['input']).stdout);assert proof['matches']
if a.adopt_job:new=a.adopt_job
else:
 reply=json.loads(run(['rerun',prior['job'],'--json'],cwd=prior['input']).stdout);assert isinstance(reply,list) and len(reply)==1;new=reply[0]['id']
status=json.loads(run(['status',new,'--json']).stdout);assert status['command']==['python','encode.py'] and status['inputs']==old['inputs']
assert all(status[k]==old[k] and old[k] for k in ['manifest','fingerprint','workspace']), 'Manual rerun must retain the exact immutable snapshot; retriedAs is not filled for manual reruns'
reg[a.id]={'job':new,'input':prior['input'],'source_job':prior['source_job'],'at':datetime.fromisoformat(status['submitted']).astimezone().isoformat(),'worker':prior['worker'],'prior_input_transfer_error':prior,'retry_binding':{'old_job':old['id'],'old_error':old['error'],'old_input_matches':proof['matches'],'same_manifest_fingerprint_workspace':True,'original_inputs_preserved':True}}
p.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'id':a.id,'old':old['id'],'new':new,'state':status['state']},ensure_ascii=False))
