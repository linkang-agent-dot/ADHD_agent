"""Submit exactly one approved joint10 native job after fresh scope/device/capacity/disk gates."""
import json,re,subprocess,shutil,hashlib,sys
from pathlib import Path
from datetime import datetime
from competitor_awm_submission_counts_01a1f6a7 import collect_registry_jobs,window_counts,effective_awm_limits,SHANGHAI
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');I=D/'原生输入/ss_hard_first10_r14b_2355';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def call(*args):
 return subprocess.run([AWM,*args],capture_output=True,text=True,encoding='utf-8',errors='replace',check=True)
registry=D/'jobs.json';assert not registry.exists(),'Do not resubmit an existing batch'
identity=read(I/'input.json');batch=read(I/'batch.json');ids=[r['id'] for r in batch['runs']];assert len(ids)==len(set(ids))==10 and set(ids)==set(identity['ids'])
confirmation=read(D/'联合10_主城确认与元数据修正.json');assert set(confirmation['joint_ids'])==set(ids) and sha(I/'batch.json')==confirmation['new_batch_sha256']
assert sha(I/'SsOriginalCapture.apk')==identity['sha256'] and sha(Path(identity['derived_from_frozen_input'])/'input.json')==identity['derived_input_sha256']
for rel,digest in identity['runtime_source_files'].items():assert sha(I/rel)==digest
A=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119');online=set()
for p in A.parent.parent.glob('SS*线上交付*.json'):
 m=read(p)
 if m.get('result')=='PASS':online|={key.rsplit('-',1)[1] for key in m.get('keys',[]) if key.startswith('State_of_Survival-skin-')}
assert not online&set(ids),('Joint batch already online',sorted(online&set(ids)))
total=sum(p.stat().st_size for p in I.rglob('*') if p.is_file());assert shutil.disk_usage('D:/').free>=5*2**30+1024*2**20
workers=json.loads(call('workers','--json').stdout);devices=json.loads(call('devices','--json').stdout);jobs=json.loads(call('ls','--json','--limit','100').stdout)
worker=next(r for r in workers if r['name']=='mac13');serial='8URDU20430012610';device=next(d for d in devices if d.get('serial')==serial)
assert worker['state']=='online' and len(worker.get('running',[]))<worker['capacity'] and worker['freeDisk']>=3*2**30+2*total+256*2**20
assert device.get('status')=='ready' and device.get('connected') and not device.get('disabled') and device.get('worker')=='mac13'
now=datetime.now(SHANGHAI);limits=effective_awm_limits(now);known,_,errors=collect_registry_jobs();assert not errors;own_active=[j for j in jobs if j.get('id') in known and j.get('state') not in ['passed','failed','cancelled','error','lost']];all_active=[j for j in jobs if j.get('state') in ['running','assigned']]
assert len(own_active)<limits['concurrent_per_window'] and len(all_active)<limits['concurrent_same_account']
assert window_counts(now,now.replace(minute=0,second=0,microsecond=0),now,known)['count']<limits['jobs_per_window_per_hour']
prep=D/'AWM准备';prep.mkdir(exist_ok=True);gate={'at':now.isoformat(),'serial':serial,'worker':'mac13','worker_free_disk':worker['freeDisk'],'source_bytes':total,'joint_ids':ids,'latest_online_count':len(online),'own_active_count':len(own_active),'all_visible_running_assigned':len(all_active),'limits':limits,'no_new_device_mirror':True}
(prep/'first10_submit_preflight.json').write_text(json.dumps(gate,ensure_ascii=False,indent=2),encoding='utf-8')
cmd=['run','--dir',str(I),'--no-git','--no-project-config','--worker','mac13','--device','serial:'+serial,'--workspace','ss6a7-hard10-1120r1','--output','out/**','--timeout','90m','--detach','--json','--','python3','device_batch.py']
r=subprocess.run([AWM,*cmd],capture_output=True,text=True,encoding='utf-8',errors='replace');(prep/'first10_submit.stdout.txt').write_text(r.stdout,encoding='utf-8');(prep/'first10_submit.stderr.txt').write_text(r.stderr,encoding='utf-8');assert r.returncode==0,(r.returncode,r.stderr[-1000:]);found=set(re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',r.stdout));assert len(found)==1,('Read saved submission output, never retry',found);job=found.pop()
entry={'job':job,'serial':serial,'input':str(I),'skin_ids':ids,'submitted_at':datetime.now(SHANGHAI).isoformat(),'worker':'mac13','workspace':'ss6a7-hard10-1120r1','type':'native_device','own_business_ids':identity['own_ids'],'peer_business_ids':identity['joint_owner_ids'],'released':False,'native_captured':False,'source_input_json_sha256':sha(I/'input.json'),'batch_sha256':sha(I/'batch.json'),'queue_cancel_after_minutes':15,'encoding':'local_only'}
registry.write_text(json.dumps({'jobs':{'first10':entry}},ensure_ascii=False,indent=2),encoding='utf-8');p=D/'状态.json';state=read(p);state['new_AWM_jobs'].append(job);state['at']=entry['submitted_at']
for rec in state['records']:
 if rec['id'] in identity['own_ids']:rec.update(status='原生合批在途',native_job=job,native_input=str(I),source_investigation_finished_at=read(D/'首5原源兼容审计.json')['at'])
p.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(entry,ensure_ascii=False))
