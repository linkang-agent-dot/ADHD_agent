"""Submit exactly940 under explicit leader00:24 single-tail exception, once only."""
import json,hashlib,shutil,os,subprocess,re
from pathlib import Path
from datetime import datetime
from competitor_awm_submission_counts_01a1f6a7 import collect_registry_jobs,window_counts,effective_awm_limits,SHANGHAI
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');H=D/'原生输入/ss_hard_first10_r14b_2355';S=D/'待合批/29200940_R14b';I=D/'原生输入/ss_hard_tail940_r14b_0024';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();reg=D/'jobs.json';registry=rd(reg);assert 'tail940' not in registry['jobs'],'Existing native job: never resubmit'
assert not I.exists();assert shutil.disk_usage('D:/').free>=5*2**30+700*2**20
authority=dict(at=datetime.now(SHANGHAI).isoformat(),dispatch_at='2026-11-21T00:24:00+08:00',allowed_ids=['29200940'],single_tail_exception=True,quote='允许 29200940 单款尾单提交（夜间，不受每 job 10–20 款限制；这是最后的零散款，凑不齐不等）',other_ids_not_authorized=['29200227','16122'],remaining9_semantic_blockers='单款>30分钟施工中·原因挂起，不再耗')
(D/'leader0024_940单款例外.json').write_text(json.dumps(authority,ensure_ascii=False,indent=2),encoding='utf-8')
I.mkdir();(I/'requests').mkdir();(I/'original-bundles').mkdir()
for n in ['SsOriginalCapture.apk','device_batch.py','png_probe.py']:os.link(H/n,I/n)
shutil.copytree(H/'runtime-source',I/'runtime-source');shutil.copyfile(H/'semantic-source.json',I/'semantic-source.json')
cfg=rd(S/'requests/29200940-cycle.json');assert cfg['skinId']=='29200940' and cfg['seconds']==20 and not cfg['expectedScripts'];assert sha(I/'SsOriginalCapture.apk')=='7617785d871aa358b1b981d55b5fc9bc2ffa090e3e65d10ad9521ad7d3fc1a9b'
for label in ['diagnostic','cycle']:os.link(S/'requests'/('29200940-'+label+'.json'),I/'requests'/('29200940-'+label+'.json'))
for b in cfg['bundles']:
 p=S/'original-bundles'/b['file'];assert sha(p)==b['sha256'];os.link(p,I/'original-bundles'/b['file'])
parent=rd(H/'input.json');identity=dict(parent,ids=['29200940'],own_ids=['29200940'],joint_owner_ids=[],revision='frozen R14b original null-renderModeNone tail940',derived_from_frozen_input=str(H),derived_input_sha256=sha(H/'input.json'),authority=str(D/'leader0024_940单款例外.json'),authority_sha256=sha(D/'leader0024_940单款例外.json'));(I/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');(I/'batch.json').write_text(json.dumps(dict(runs=[dict(id='29200940',seconds=20,owner='01a1f6a7',strict_all_emitters_loop_claim=False)],single_tail_authority='leader00:24',new_visual_qualification=False),ensure_ascii=False,indent=2),encoding='utf-8')
for rel,digest in parent['runtime_source_files'].items():assert sha(I/rel)==digest
tmp=D/'AWM临时';tmp.mkdir(exist_ok=True);env=dict(os.environ,TEMP=str(tmp),TMP=str(tmp))
def call(*args):return subprocess.run([AWM,*args],capture_output=True,encoding='utf-8',errors='replace',check=True,env=env)
devices=json.loads(call('devices','--json').stdout);workers=json.loads(call('workers','--json').stdout);jobs=json.loads(call('ls','--json','--limit','100').stdout);device=next(r for r in devices if r['serial']=='8URDU20430012610');worker=next(r for r in workers if r['name']=='mac13')
assert device['status']=='ready' and device['connected'] and not device.get('disabled') and device['worker']=='mac13';assert worker['state']=='online' and worker['freeDisk']>3*2**30+700*2**20
now=datetime.now(SHANGHAI);limits=effective_awm_limits(now);known,_,errors=collect_registry_jobs();assert not errors;active=[j for j in jobs if j.get('state') in ['running','assigned']];own=[j for j in active if j['id'] in known];account=[j for j in active if j.get('user')=='林康'];hour=window_counts(now,now.replace(minute=0,second=0,microsecond=0),now,known)
assert len(own)<limits['concurrent_per_window'] and len(account)<limits['concurrent_same_account'] and hour['count']<limits['jobs_per_window_per_hour']
# Device jobs use the free phone's allocation; they do not consume worker build slots.
# Do not infer no device capacity from len(worker.running)==worker.capacity.
gate=dict(at=now.isoformat(),authority=authority,serial=device['serial'],worker='mac13',worker_freeDisk=worker['freeDisk'],own_active=len(own),account_active=len(account),hour_jobs=hour['count'],limits=limits,output_patterns=['out/**'],new_device_mirror=False,APK_sha256=sha(I/'SsOriginalCapture.apk'),input_json_sha256=sha(I/'input.json'),source_bundle_count=len(cfg['bundles']))
(D/'tail940_submit_preflight.json').write_text(json.dumps(gate,ensure_ascii=False,indent=2),encoding='utf-8')
args=['run','--dir',str(I),'--no-git','--no-project-config','--worker','mac13','--device','serial:'+device['serial'],'--workspace','ss6a7-tail940-r14b-1121','--output','out/**','--timeout','30m','--detach','--json','--','python3','device_batch.py'];r=subprocess.run([AWM,*args],capture_output=True,encoding='utf-8',errors='replace',env=env);(D/'tail940_submit.stdout.txt').write_text(r.stdout,encoding='utf-8');(D/'tail940_submit.stderr.txt').write_text(r.stderr,encoding='utf-8');assert r.returncode==0,(r.returncode,r.stderr[-1500:]);ids=set(re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',r.stdout));assert len(ids)==1,'Inspect saved submission log; never auto retry';job=ids.pop()
entry=dict(job=job,serial=device['serial'],input=str(I),skin_ids=['29200940'],submitted_at=datetime.now(SHANGHAI).isoformat(),worker='mac13',workspace='ss6a7-tail940-r14b-1121',type='native_device',single_tail_exception_authority=str(D/'leader0024_940单款例外.json'),released=False,native_captured=False,encoding='local_only',queue_cancel_after_minutes=15,source_input_json_sha256=sha(I/'input.json'))
registry=rd(reg);assert 'tail940' not in registry['jobs'];registry['jobs']['tail940']=entry;reg.write_text(json.dumps(registry,ensure_ascii=False,indent=2),encoding='utf-8');state=rd(D/'状态.json');state['new_AWM_jobs'].append(job);state['at']=entry['submitted_at'];state['current_AWM_active_jobs']=[job];state['tail940_exception']=authority
for x in state['records']:
 if x['id']=='29200940':x.update(status='单款例外原生在途',native_job=job,native_input=str(I))
state['waiting_batch_ids']=[sid for sid in state['waiting_batch_ids'] if sid!='29200940'];state['pending_quota_ruling'].update(status='00:24只批准940尾单；混合3提案不执行',authorized=False,submitted=False);(D/'状态.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(entry,ensure_ascii=False))
