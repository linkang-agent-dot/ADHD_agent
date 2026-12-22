"""One bounded native batch, max3 free registered phones; no background approval decisions."""
raise SystemExit('AWM_POLICY_1710_BLOCK: legacy single-skin native pump disabled; no new jobs/leases. Latest17:43: batch10-20; Shanghai weekday09-21 limits5/hour/window1/account3, night/weekend10/hour/window2/account6. No new device mirror sessions/job stealing; own workspaces isolated; existing work finishes.')
import json,subprocess,sys,time
from pathlib import Path
import os
from datetime import datetime
R=Path(__file__).resolve().parent;E=Path(os.environ.get('LW_LIGHT_BATCH_ROOT','E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第一10'));C=R.parent/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));driver=R/'lw_light_sprint_jobs_01a1f6a7.py';ids=read(E/'sample_stage.json')['ids'];started=time.monotonic()
def run(args):return subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace',timeout=180)
def call(mode,sid,*args):
 argv=[sys.executable,'-X','utf8',str(R/'lw_light_sprint_collect_logs_01a1f6a7.py'),'--id',sid] if mode=='collect' else [sys.executable,'-X','utf8',str(driver),mode,'--id',sid,*args]
 r=run(argv);print(mode,sid,r.returncode,r.stdout[-900:],r.stderr[-600:],flush=True);return r
while time.monotonic()-started<45*60:
 reg=read(E/'jobs.json')['jobs'] if (E/'jobs.json').exists() else {};active=[]
 for sid,row in reg.items():
  if row.get('released'):continue
  s=json.loads(run([AWM,'status',row['job'],'--json']).stdout)
  if s['state'] in ['passed','failed','error','lost','cancelled']:
   if call('collect',sid).returncode:raise RuntimeError('Collect/cleanup needs inspection; stop rather than drop lease '+sid)
  else:
   age=(datetime.now().astimezone()-datetime.fromisoformat(row['submitted_at'])).total_seconds()
   if s['state']=='queued' and age>900:
    r=run([AWM,'cancel',row['job']]);print('CANCEL_OWN_QUEUE_TIMEOUT',sid,r.returncode,flush=True)
   active.append(sid)
 reg=read(E/'jobs.json')['jobs'];pending=[sid for sid in ids if sid not in reg]
 state=read(C/'状态.json');progress={'at':datetime.now().astimezone().isoformat(),'batch':E.name,'native_captured':sum(bool(x.get('native_captured')) for x in reg.values()),'configuration_count':len(ids),'active_ids':active,'pending_ids':pending};(E/'native_progress.json').write_text(json.dumps(progress,ensure_ascii=False,indent=2),encoding='utf-8')
 if not pending and all(x.get('released') for x in reg.values()):print('ALL_NATIVE_RETURNED',flush=True);break
 if pending and len(active)<3:
  devices=json.loads(run([AWM,'devices','--json']).stdout);leases=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'))['devices']
  failed_serials={r['serial'] for r in reg.values() if r.get('released') and not r.get('native_captured')}|set(state.get('tool_install_blocked_serials',[]))
  free=[x for x in devices if x.get('platform')=='android' and x.get('worker')=='mac13' and x['status'] in ['ready','asleep'] and not x.get('job') and x.get('locked') is False and int(x['sdk'])<=32 and x['serial'] not in failed_serials and leases.get(x['serial'],{}).get('state')=='released']
  if free:
   serial=free[0]['serial'];r=call('submit',pending[0],'--serial',serial)
   if r.returncode and 'Submission requires inspection' in r.stderr:raise RuntimeError('Unknown submit outcome, must inspect')
 print('PUMP',len(reg),len(active),'pending',len(pending),flush=True);time.sleep(12)
else:raise RuntimeError('45min batch pump limit; inspect existing own jobs before resuming')
