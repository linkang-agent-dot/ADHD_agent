"""Own bounded native submissions, verification, fetch and cleanup receipts for the three light samples."""
import argparse,json,os,re,subprocess,sys,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');OWNER='Codex01a1f6a7 / LW角色光照样本';REQUEST='仅原LW三款V28光照对照，私有工具包，不安装游戏、不登录、不抢job/镜像；用后卸工具归还'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));regp=E/'jobs.json';reg=read(regp) if regp.exists() else {'jobs':{}}
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['submit','collect','status']);ap.add_argument('--id',required=True,choices=['16166','16216','16054']);ap.add_argument('--serial');ap.add_argument('--retry',action='store_true');a=ap.parse_args();sid=a.id
if a.mode=='submit':
    raise SystemExit('AWM_POLICY_1710_BLOCK: legacy one-ID native job disabled. Latest17:43: batch10-20; Shanghai weekday09-21 limits5/hour/window1/account3, night/weekend10/hour/window2/account6; no new device mirror sessions or job stealing; isolate own workspaces; failures2 stop. Existing work finishes.')
def run(argv,**kwargs):return subprocess.run(argv,capture_output=True,text=True,encoding='utf-8',errors='replace',**kwargs)
def save():regp.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
def lease(extra):
    result=run([sys.executable,'-X','utf8',str(R/'scripts/la_device_original_lease.py'),'--owner',OWNER,'--request',REQUEST,'--serial',a.serial,*extra]);assert result.returncode==0,result.stdout+result.stderr;print(result.stdout.strip(),flush=True)
if a.mode=='submit':
    assert a.serial
    prior=reg['jobs'].get(sid)
    assert prior is None or (a.retry and prior.get('released') and prior['last_status']['state'] in ['failed','cancelled','error','lost'])
    devices=json.loads(run([AWM,'devices','--json'],check=True).stdout);dev=next(d for d in devices if d['serial']==a.serial);assert dev['status'] in ['ready','asleep'] and not dev.get('job') and not dev.get('locked') and int(dev['sdk'])<=32,('No idle unlocked compatible device',dev)
    worker=next(w for w in json.loads(run([AWM,'workers','--json'],check=True).stdout) if w['name']=='mac13');assert worker['freeDisk']>3*2**30
    source=E/'native_inputs'/sid;identity=read(source/'input.json');assert identity['sha256']==hashlib.sha256((source/'LwCityOriginal.apk').read_bytes()).hexdigest();lease([])
    env=dict(os.environ);temp=E/'awm_temp';temp.mkdir(exist_ok=True);env.update(TEMP=str(temp),TMP=str(temp))
    result=run([AWM,'run','--dir',str(source),'--no-git','--worker','mac13','--device','serial:'+a.serial,'--workspace','lw-light-01a1f6a7-'+sid,'--output','out/**','--timeout','20m','--detach','--','python3','device_batch.py'],env=env)
    (E/(sid+'_submit_stdout.txt')).write_text(result.stdout,encoding='utf-8');(E/(sid+'_submit_stderr.txt')).write_text(result.stderr,encoding='utf-8');ids=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',result.stdout+'\n'+result.stderr)
    assert result.returncode==0 and ids,('Submission requires inspection; do not duplicate or clear unknown backend ownership',result.returncode,result.stdout,result.stderr)
    reg['jobs'][sid]={'job':ids[-1],'serial':a.serial,'input':str(source),'submitted_at':datetime.now().astimezone().isoformat(),'fresh_ready':True,'released':False,'apk_sha256':identity['sha256'],'prior_attempts':([prior] if prior else [])};save();print(json.dumps(reg['jobs'][sid],ensure_ascii=False));sys.exit()
entry=reg['jobs'][sid];a.serial=entry['serial'];job=entry['job'];raw=run([AWM,'status',job,'--json'],check=True);state=json.loads(raw.stdout);entry['last_status']=state;entry['checked_at']=datetime.now().astimezone().isoformat();save()
if a.mode=='status':print(json.dumps({'id':sid,'job':job,'state':state.get('state'),'device':state.get('device')},ensure_ascii=False));sys.exit()
assert state['state'] in ['passed','failed','cancelled','error','lost'],state['state']
fetch=E/'native_results'/job;fetch.mkdir(parents=True,exist_ok=True);(fetch/'status.json').write_text(raw.stdout,encoding='utf-8');verify=run([AWM,'verify',job,'--json'],cwd=entry['input']);(fetch/'verify.json').write_text(verify.stdout,encoding='utf-8');(fetch/'verify_stderr.txt').write_text(verify.stderr,encoding='utf-8');assert verify.returncode==0,verify.stderr;v=json.loads(verify.stdout);assert v.get('matches') is True
result=run([AWM,'fetch',job,'--to',str(fetch)],check=True);(fetch/'fetch.log').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
receipt=fetch/'out/receipt.json';assert receipt.is_file();cleanup=read(receipt);assert cleanup['package']=='com.tap4fun.lwlight01a1f6a7' and cleanup.get('viewer_present_after') is False
assert cleanup.get('uninstall')=='Success' or ('install' not in cleanup and cleanup.get('preexisting_target') is False),'Require uninstall success or proven never-installed tool'
lease(['--release','--receipt',str(receipt),'--ended-job',job]);entry.update(released=True,result=str(fetch),matches=True,receipt=str(receipt),native_captured=any(r.get('captured') for r in cleanup.get('runs',[])));save();print(json.dumps({'id':sid,'job':job,'released':True,'captured':entry['native_captured'],'result':str(fetch)},ensure_ascii=False))
