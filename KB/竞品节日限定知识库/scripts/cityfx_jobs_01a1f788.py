"""Own native device jobs, immutable-input checks and mandatory return receipts for D city FX."""
import argparse,hashlib,json,os,re,subprocess,sys
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120')
AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');OWNER='Codex01a1f788 / D主城特效';REQUEST='仅LW原资源独立播放器与默认城体组合取证，不装游戏，不登录，不抢job/镜像；用完卸载我方工具并归还'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['submit','status','collect']);ap.add_argument('--id',required=True);ap.add_argument('--serial');ap.add_argument('--retry',action='store_true');args=ap.parse_args();sid=args.id;assert re.fullmatch(r'R[0-9]+-[0-9]+',sid)
regpath=A/'native_jobs.json';reg=read(regpath) if regpath.exists() else {'jobs':{}}
def run(cmd,**kw):return subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace',**kw)
def save():regpath.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
def lease(extra):
    p=run([sys.executable,'-X','utf8',str(R/'scripts/la_device_original_lease.py'),'--owner',OWNER,'--request',REQUEST,'--serial',args.serial,*extra]);assert p.returncode==0,p.stdout+p.stderr;print(p.stdout.strip(),flush=True)
if args.mode=='submit':
    prior=reg['jobs'].get(sid)
    assert prior is None or (args.retry and prior.get('released') and not prior.get('captured') and prior['last_status']['state'] in ['failed','error','cancelled','lost']),'Only a terminal released attempt with zero captured cases may be retried'
    states=json.loads(run([AWM,'devices','--json'],check=True).stdout)
    reservations=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'))
    if not args.serial:
        # Exact current-workflow exclusions: installation settings/confirmation, full data volume, or unstarted R1 engine.
        excluded=['859cab5e','DXQBB21C01200250','31464965400001O','22X0219724008559','RFCW70RHYGA']
        available=[d for d in states if d.get('platform')=='android' and d['status'] in ['ready','asleep'] and not d.get('job') and not d.get('locked') and int(d['sdk'])<=35 and reservations['devices'].get(d['serial'],{}).get('state')=='released' and d['serial'] not in excluded]
        assert available,'No fresh compatible idle and released phone; do not queue or take another owner'
        proven={j['serial'] for j in reg['jobs'].values() if j.get('captured') and j.get('released')}
        available.sort(key=lambda d:(d['serial'] not in proven,int(d['sdk'])>32,d['serial']))
        args.serial=available[0]['serial']
    device=next(d for d in states if d['serial']==args.serial)
    assert device['status'] in ['ready','asleep'] and not device.get('job') and not device.get('locked'),device
    assert sum(d.get('current_owner')==OWNER for d in reservations['devices'].values())<3
    workers=json.loads(run([AWM,'workers','--json'],check=True).stdout);worker=next(w for w in workers if w['name']==device['worker']);assert worker['freeDisk']>3*2**30
    source=E/'native_inputs'/sid;identity=read(source/'input.json');assert identity['package']=='com.tap4fun.dcityfx01a1f788' and sha(source/'LwCityOriginal.apk')==identity['sha256']
    lease([])
    temp=E/'awm_temp';temp.mkdir(exist_ok=True);env=dict(os.environ,TEMP=str(temp),TMP=str(temp))
    attempt=prior.get('attempt',1)+1 if prior else 1
    cmd=[AWM,'run','--dir',str(source),'--no-git','--worker',device['worker'],'--device','serial:'+args.serial,'--workspace','d-cityfx-01a1f788-'+sid.lower()+'-a'+str(attempt),'--output','out/**','--timeout','15m','--detach','--','python3','device_batch.py']
    p=run(cmd,env=env);(A/(sid+('_attempt'+str(attempt) if prior else '')+'_submission.json')).write_text(json.dumps(dict(command=cmd,exit=p.returncode,stdout=p.stdout,stderr=p.stderr),ensure_ascii=False,indent=2),encoding='utf-8')
    ids=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',p.stdout+'\n'+p.stderr);assert p.returncode==0 and ids,('Unknown submission; inspect before retry',p.stdout,p.stderr)
    history=(prior.get('prior_attempts',[])+[{k:v for k,v in prior.items() if k!='prior_attempts'}]) if prior else []
    reg['jobs'][sid]=dict(job=ids[-1],input=str(source),serial=args.serial,submitted_at=datetime.now().astimezone().isoformat(),released=False,apk_sha256=identity['sha256'],attempt=attempt,prior_attempts=history);save();print(json.dumps({k:v for k,v in reg['jobs'][sid].items() if k!='prior_attempts'},ensure_ascii=False));sys.exit()
entry=reg['jobs'][sid];job=entry['job'];args.serial=entry['serial'];state=run([AWM,'status',job,'--json'],check=True);entry['last_status']=json.loads(state.stdout);save()
if args.mode=='status':print(json.dumps(dict(id=sid,job=job,state=entry['last_status']['state'])));sys.exit()
assert entry['last_status']['state'] in ['passed','failed','cancelled','error','lost'],'Not terminal; do not fetch or release'
dest=Path('D:/CompetitorRender/DCityFX_01a1f788_20261120/native_results')/job;dest.mkdir(parents=True,exist_ok=True);(dest/'status.json').write_text(state.stdout,encoding='utf-8')
v=run([AWM,'verify',job,'--json'],cwd=entry['input']);(dest/'verify.json').write_text(v.stdout,encoding='utf-8');assert v.returncode==0 and json.loads(v.stdout)['matches'] is True
f=run([AWM,'fetch',job,'--to',str(dest)],check=True);(dest/'fetch.log').write_text(f.stdout+'\n'+f.stderr,encoding='utf-8')
receipt=dest/'out/receipt.json';d=read(receipt);assert d['package']=='com.tap4fun.dcityfx01a1f788' and d.get('viewer_present_after') is False
assert d.get('uninstall')=='Success' or (not d.get('install') and d.get('preexisting_target') is False),'Inspect tool cleanup before release'
lease(['--release','--receipt',str(receipt),'--ended-job',job]);entry.update(result=str(dest),released=True,matches=True,captured=any(r.get('captured') for r in d.get('runs',[])));save();print(json.dumps(dict(id=sid,job=job,released=True,captured=entry['captured'],receipt=str(receipt)),ensure_ascii=False))
