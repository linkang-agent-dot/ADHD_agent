"""Proven SS cleanup-log route: no duplicate loose frame download; final PNG ZIP comes with encoded output."""
import argparse,json,subprocess,sys,hashlib
from datetime import datetime
from pathlib import Path
import os
R=Path(__file__).resolve().parent;E=Path(os.environ.get('LW_LIGHT_BATCH_ROOT','E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第一10'));AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);a=ap.parse_args();reg=read(E/'jobs.json');j=reg['jobs'][a.id];assert not j['released'];run=lambda args,**kw:subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace',check=True,**kw)
s=json.loads(run([AWM,'status',j['job'],'--json']).stdout)
if s['state']!='passed':
 p=run([sys.executable,'-X','utf8',str(R/'lw_light_sprint_jobs_01a1f6a7.py'),'collect','--id',a.id]);print(p.stdout);raise SystemExit()
v=json.loads(run([AWM,'verify',j['job'],'--json'],cwd=j['input']).stdout);assert v['matches'];logs=run([AWM,'logs',j['job'],'--tail','200']).stdout;ret=[];runs=[]
for line in logs.splitlines():
 if line.startswith('OWN_TOOL_RETURN '):ret.append(json.loads(line[len('OWN_TOOL_RETURN '):]))
 elif line.startswith('{'):
  x=json.loads(line)
  if 'id' in x and 'captured' in x:runs.append(x)
assert len(ret)==1 and len(runs)==1 and runs[0]['id']==a.id and runs[0]['captured'] and not runs[0].get('error');r=ret[0];assert r['serial']==j['serial'] and r['package']=='com.tap4fun.lwlight01a1f6a7' and r['uninstall']=='Success' and r['viewer_present_after'] is False and r['preexisting_target'] is False
d=E/'device_receipts';d.mkdir(exist_ok=True);log=d/(a.id+'.txt');log.write_text(logs,encoding='utf-8');receipt=d/(a.id+'.json');receipt.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'scope':'Verbatim original log cleanup evidence; original receipt/raw retained in native outputs and directly handed to encoder. Final PNG ZIP fetched with encoded outputs.','status':s,'verify':v,'observed_return':r,'observed_runs':runs,'verbatim_log':str(log),'verbatim_log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'local_bulk_frames_fetched':False},ensure_ascii=False,indent=2),encoding='utf-8')
res=run([sys.executable,'-X','utf8',str(R/'la_device_original_lease.py'),'--owner','Codex01a1f6a7 / LW角色V28已批批量','--request','LW V28录完，原日志卸载归还，原帧直交编码避免磁盘重复','--serial',j['serial'],'--release','--receipt',str(receipt),'--ended-job',j['job']]);j.update(released=True,matches=True,native_captured=True,receipt=str(receipt),last_status=s,local_duplicate_loose_frames_fetched=False);(E/'jobs.json').write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8');print(res.stdout);print('RETURNED_NATIVE',a.id,j['job'])
