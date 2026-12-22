"""Return own ended device using verbatim cleanup logs; retain bulk raw frames remotely for encoding."""
import argparse,json,subprocess,sys,hashlib
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--batch',choices=['033','034'],required=True);a=ap.parse_args();R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));p=E/'remaining_jobs.json';reg=read(p);j=reg['jobs'][a.batch];assert not j['released']
def run(args,**kw):return subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace',check=True,**kw)
state=json.loads(run([AWM,'status',j['job'],'--json']).stdout);assert state['state']=='passed' and state.get('hasOutputs');verify=json.loads(run([AWM,'verify',j['job'],'--json'],cwd=j['input']).stdout);assert verify['matches'];logs=run([AWM,'logs',j['job'],'--tail','200']).stdout;returns=[];runs=[]
for line in logs.splitlines():
 if line.startswith('OWN_TOOL_RETURN '):returns.append(json.loads(line[len('OWN_TOOL_RETURN '):]))
 elif line.startswith('{'):
  row=json.loads(line)
  if 'id' in row and 'captured' in row:runs.append(row)
assert len(returns)==1;ret=returns[0];assert ret['serial']==j['serial'] and ret['package']==j['package'] and ret['uninstall']=='Success' and ret['viewer_present_after'] is False and ret['preexisting_target'] is False
ids=read(Path(j['input'])/'input.json')['ids'];assert {r['id'] for r in runs}==set(ids) and all(r['captured'] and not r.get('error') for r in runs)
dest=E/'设备回执';logfile=dest/('remaining'+a.batch+'_原作业日志.txt');logfile.write_text(logs,encoding='utf-8');receipt=dest/('remaining'+a.batch+'_日志取证归还.json');evidence={'at':datetime.now().astimezone().isoformat(),'scope':'Log-derived cleanup evidence, not a fabricated copy of full original receipt. Original receipt/raw remains in source job artifact and downstream encoding input.','job':j['job'],'job_status':state,'input_verify':verify,'verbatim_log':str(logfile),'verbatim_log_sha256':hashlib.sha256(logfile.read_bytes()).hexdigest(),'observed_return':ret,'observed_runs':runs,'local_bulk_frames_fetched':False};receipt.write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
res=run([sys.executable,'-X','utf8',str(R/'la_device_original_lease.py'),'--owner','Codex01a1f6a7 / SS剩余Night20','--request','SS已完成原生，按原作业卸载回执归还；原帧直接交编码避免本机重复存储','--serial',j['serial'],'--release','--receipt',str(receipt),'--ended-job',j['job']]);j.update(released=True,source_input_matches=True,last_status=state,receipt=str(receipt),raw_storage='Original AWM job output retained remotely; directly consumed by encode job; no duplicate local native-frame fetch');p.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8');print(res.stdout.strip());print(json.dumps({'batch':a.batch,'job':j['job'],'ids':ids,'captured':len(runs),'released':True,'local_duplicate_raw_fetch':False},ensure_ascii=False))
