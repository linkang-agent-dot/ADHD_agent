"""Fresh-device gate and owned job registration in one bounded native submission."""
import argparse,json,re,subprocess,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
policy=read(A/'AWM_本窗规则_最新.json')
ap=argparse.ArgumentParser();ap.add_argument('--group',required=True);ap.add_argument('--input',required=True);ap.add_argument('--serial',required=True);ap.add_argument('--workspace',required=True);ap.add_argument('--data-root',default=policy['unchanged_rules']['new_heavy_data_root']);a=ap.parse_args()
E=Path(a.data_root);awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
from ss_scope_guard_01a1f316_20261120 import validate_input
scope_check=validate_input(E/'原生输入'/a.input)
assert 10<=len(scope_check['ids'])<=20,'Verified leader17:40/17:42: device job10-20 owned roots; accumulate smaller batches without rerecording completed roots'
assert E.drive.upper()=='D:','Latest received leader14:19: new heavy native outputs on D; retain E as existing source'
disk_free={drive:shutil.disk_usage(drive+':/').free/2**30 for drive in 'CDE'}
if any(free<5 for free in disk_free.values()):
 subprocess.run(['C:/Python314/python.exe','-X','utf8','C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1f316-d2da-7420-be35-e7b1cfa90582','--status','阻塞','--msg','[磁盘低于5GiB] '+json.dumps(disk_free)+'；未自动删除，D低于5时停止新构建/渲染。'],check=True)
assert disk_free['D']>=5,'D below5GiB: stop new build/render, report; never auto-delete'
compatibility=read(E/'设备兼容性.json') if (E/'设备兼容性.json').exists() else {};assert compatibility.get(a.serial,{}).get('supports_armeabi_v7a',True),('Known original32bit viewer ABI mismatch',a.serial)
assert not compatibility.get(a.serial,{}).get('render_preflight_hold'),('Device held for this renderer session pending responsiveness proof',a.serial)
devices=json.loads(subprocess.check_output([awm,'devices','--json'],encoding='utf-8'));device=next(d for d in devices if d['serial']==a.serial)
if not (device['worker']=='mac13' and device['status']=='ready' and not device.get('job') and not device.get('locked')):
 print(json.dumps({'submitted':False,'reason':'device no longer fresh idle; do not queue against others','serial':a.serial,'status':device.get('status'),'job':device.get('job')},ensure_ascii=False));raise SystemExit(3)
workers=json.loads(subprocess.check_output([awm,'workers','--json'],encoding='utf-8'));worker=next(w for w in workers if w['name']=='mac13');assert worker['state']=='online' and worker['freeDisk']>3*2**30
source=E/'原生输入'/a.input;assert source.is_dir();identity=read(source/'input.json');assert identity['sha256']=='cbe070a9fffe3656899748fe2fb5441e7a6b3ff1485ff02cfaeed5dd5100572a'
result=subprocess.run([awm,'run','--dir',str(source),'--no-git','--worker','mac13','--device','serial:'+a.serial,'--workspace',a.workspace,'--output','out/**','--timeout','1h','--detach','--','python3','device_batch.py'],capture_output=True,encoding='utf-8',check=True);ids=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',result.stdout+'\n'+result.stderr);assert ids;job=ids[-1]
f=A/'批量原生作业.json';reg=read(f);entry=reg['jobs'].get(a.group,{})
if entry.get('native_job'):entry.setdefault('prior_attempts',[]).append({'job':entry['native_job'],'input':entry['native_input'],'serial':entry['serial']})
entry.update(native_job=job,native_input=a.input,data_root=str(E),serial=a.serial,submitted_at=datetime.now().astimezone().isoformat(),fresh_idle_verified=True,fresh_model=device['model'],worker_free_disk=worker['freeDisk'],worker_capacity=worker['capacity'],worker_running_count=len(worker.get('running',[])),released=False);reg['jobs'][a.group]=entry;f.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8');print(result.stdout.strip());print(result.stderr.strip());print(json.dumps({'group':a.group,'job':job,'fresh_idle_device':a.serial,'worker_phone_jobs_use_independent_slots':True},ensure_ascii=False))

# AWM_SUBMISSION_JOURNAL_1743
policy_path=A/'AWM_本窗规则_最新.json'
if policy_path.is_file():
 policy=read(policy_path);journal_name=policy.get('hourly_reporting',{}).get('new_job_journal')
 if journal_name:
  journal=Path(journal_name);journal.parent.mkdir(parents=True,exist_ok=True)
  with journal.open('a',encoding='utf-8') as sink:sink.write(json.dumps({'job':job,'submitted_at':entry['submitted_at'],'kind':'device','group':a.group,'root_ids':scope_check['ids'],'planned_count':len(set(scope_check['ids'])),'input':str(source),'workspace':a.workspace,'serial':a.serial},ensure_ascii=False)+'\n')
