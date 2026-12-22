"""Latest00:37 unified: target10..20; night tail>=1; quota5/1/3 or10/2/6; any C/D/E<5GiB stops new builds."""
import os,subprocess,sys,json,shutil
from pathlib import Path
from datetime import datetime,timezone,timedelta

def effective_awm_limits(moment):
 assert moment.tzinfo is not None,'A timezone-aware timestamp is required'
 local=moment.astimezone(timezone(timedelta(hours=8)))
 offhours=local.weekday()>=5 or local.hour<9 or local.hour>=21
 return (10,2,6) if offhours else (5,1,3)

def effective_native_batch_min(moment):
 assert moment.tzinfo is not None,'A timezone-aware timestamp is required'
 local=moment.astimezone(timezone(timedelta(hours=8)))
 return 1 if local.hour<9 or local.hour>=21 else 10

def storage_shortfalls(free_bytes):
 return [drive for drive in ['C','D','E'] if free_bytes[drive]<5*2**30]

def assert_task_open(scope):
 assert not scope.get('task_closed'),'Leader02:12: this production line is closed; no new job without a new explicit assignment and updated scope ledger'

def check_new_build_storage():
 free_bytes={drive:shutil.disk_usage(drive+':/').free for drive in ['C','D','E']}
 short=storage_shortfalls(free_bytes)
 assert not short,'Leader00:37: stop new builds and report leader; below5GiB='+','.join(short)+'; freeGiB='+json.dumps({k:round(v/2**30,3) for k,v in free_bytes.items()})
 return free_bytes

argv=sys.argv[1:];assert '--dir' in argv and '--no-git' in argv
source=Path(argv[argv.index('--dir')+1]).resolve();assert source.is_relative_to(Path('D:/CompetitorRender/SSBack_01a1f32a_20261120').resolve()),'Leader14:25: new native input stays on D; E is read-only'
assert source.parent.name=='原生输入','Leader17:10: remote encoding/source jobs disabled; use local encoding and read-only fetch'
check_new_build_storage()
batch=json.loads((source/'batch.json').read_text(encoding='utf-8-sig'));ids=[r['id'] for r in batch['runs']]
batch_clock=datetime.now(timezone(timedelta(hours=8)));batch_minimum=effective_native_batch_min(batch_clock)
assert batch_minimum<=len(ids) and len(set(ids))==len(ids),'Leader00:37: target10..20 distinct skins; night tail>=1; this window still gathers10+ in daytime'
approved_path=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_01a1f316/leader已批_汇总/manifest.json');approved_ids={r['id'] for r in json.loads(approved_path.read_text(encoding='utf-8-sig'))['records']}
own_approval_scope_path=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a/范围与进度.json')
own_scope_snapshot=json.loads(own_approval_scope_path.read_text(encoding='utf-8-sig'))
assert_task_open(own_scope_snapshot)
own_scope_records=own_scope_snapshot['records']
own_completed_ids={r['id'] for r in own_scope_records if r.get('completed')}
own_held_ids={r['id'] for r in own_scope_records if r.get('production_hold')}
assert not set(ids)&own_held_ids,'Leader21:25: explicitly held skins cannot be retried; require explicit ID resume instruction'
approved_ids.update(own_completed_ids)
assert not set(ids)&approved_ids,'Leader09:21: approved IDs are complete; no repeated native capture or production'
assert not any(x in argv for x in ['--retry-lost','--wait','--queue-timeout']),'No automatic retry/fallback loop'
assert '--workspace' in argv and '--device' in argv and '--worker' in argv
workspace=argv[argv.index('--workspace')+1];assert workspace.startswith('ss-back-01a1f32a-')
assert '--' in argv and argv[argv.index('--')+1:]==['python3','device_batch.py'],'Only necessary original native capture belongs on AWM'
awm=str(Path(os.environ['LOCALAPPDATA'])/'awm/bin/awm.exe')
recent=json.loads(subprocess.check_output([awm,'ls','--user','林康','--limit','100','--json'],encoding='utf-8'))
now=datetime.now(timezone(timedelta(hours=8)))
hourly_limit,own_limit,account_limit=effective_awm_limits(now)
hour=now.replace(minute=0,second=0,microsecond=0)
assert len(recent)<100 or min(datetime.fromisoformat(r['submitted'].replace('Z','+00:00')) for r in recent)<hour,'Hourly listing truncated; inspect before submitting'
own_hour=[r for r in recent if '01a1f32a' in str(r.get('workspace','')) and datetime.fromisoformat(r['submitted'].replace('Z','+00:00'))>=hour]
assert len(own_hour)<hourly_limit,'Leader17:43 supplement: current-period hourly quota reached; wait until next hour, do not kill active jobs'
active=[]
for state in ['running','queued']:
 rows=json.loads(subprocess.check_output([awm,'ls','--state',state,'--user','林康','--limit','100','--json'],encoding='utf-8'));assert len(rows)<100
 active.extend(rows)
assert len(active)<account_limit,'Leader17:43 supplement: current-period account concurrency quota reached; let active jobs finish'
assert sum('01a1f32a' in str(r.get('workspace','')) for r in active)<own_limit,'Leader17:43 supplement: current-period own concurrency quota reached; let active jobs finish'
root=source.parent.parent;registry=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a/作业.json');jobs=json.loads(registry.read_text(encoding='utf-8-sig'))['jobs'];failures={sid:set() for sid in ids}
for item in jobs.values():
 for attempt in [item,*item.get('prior_native_attempts',[])]:
  jid=attempt.get('native_job') or attempt.get('job')
  if not jid:continue
  receipt_candidates=[]
  if attempt.get('native_output'):receipt_candidates.append(Path(attempt['native_output'])/'receipt.json')
  if attempt.get('native_input') or item.get('native_input'):receipt_candidates.append(Path(attempt.get('native_input') or item['native_input']).parent.parent/'原生作业'/jid/'out/receipt.json')
  receipt_candidates.extend(Path(base)/'原生作业'/jid/'out/receipt.json' for base in ['D:/CompetitorRender/SSBack_01a1f32a_20261120','E:/CompetitorRender/SSBack_01a1f32a_20261120','E:/CompetitorRender/SSBack_01a1f32a_20261121'])
  receipt=next((p for p in receipt_candidates if p.is_file()),None)
  if receipt is None:continue
  for run in json.loads(receipt.read_text(encoding='utf-8-sig')).get('runs',[]):
   if run.get('id') in failures and run.get('captured') is False:failures[run['id']].add(jid)
assert all(len(v)<2 for v in failures.values()),'Leader17:10: same skin already failed twice; stop and report'
print(json.dumps({'policy':'latest00:37 target10..20, night tail>=1; quota5/1/3 weekday day or10/2/6 offhours; any C/D/E<5GiB stops new builds; local encode; native holds stay blocked','Shanghai_time':now.isoformat(),'hourly_own_account_limits':[hourly_limit,own_limit,account_limit],'worker_queue_max_minutes':15,'native_batch_ids':ids,'device_skins_this_job':len(ids),'preferred_batch_target_met':10<=len(ids)<=20,'minimum_device_skins_current_period':batch_minimum,'account_active_jobs':len(active),'own_jobs_this_hour_before_submission':len(own_hour),'prior_failures':{k:len(v) for k,v in failures.items()},'new_mirror':False},ensure_ascii=False),flush=True)
task_temp=Path('D:/gamelab_cache/_awm/_temp');check_new_build_storage();task_temp.mkdir(parents=True,exist_ok=True)
final_clock=datetime.now(timezone(timedelta(hours=8)))
assert final_clock.replace(minute=0,second=0,microsecond=0)==hour and effective_awm_limits(final_clock)==(hourly_limit,own_limit,account_limit) and effective_native_batch_min(final_clock)==batch_minimum,'Submission period changed; rerun fresh guard before submitting, no job started'
raise SystemExit(subprocess.run([awm,'run',*argv],env=dict(os.environ,TEMP=str(task_temp),TMP=str(task_temp))).returncode)
