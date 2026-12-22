"""Submit an owned frozen native tail under leader00:37, never encode remotely."""
import argparse,hashlib,json,re,shutil,subprocess
from datetime import datetime,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from ss_scope_guard_01a1f316_20261120 import validate_input
from ss_awm_hourly_stats_01a1f316 import collect

R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
def query(*args):return json.loads(subprocess.check_output([AWM,*args],encoding='utf-8'))
ap=argparse.ArgumentParser();ap.add_argument('--input',required=True);ap.add_argument('--serial',required=True);ap.add_argument('--group',required=True);ap.add_argument('--workspace',required=True);ap.add_argument('--evidence',required=True);args=ap.parse_args()
source=Path(args.input);out=Path(args.evidence);assert source.drive.upper()==out.drive.upper()=='D:'
out.mkdir(parents=True,exist_ok=True);assert not (out/'submission.json').exists(),'Never double-submit'
authority=Path('C:/ADHD_agent/CodexDispatch/delivered/01a1f788-4657-7450-8dc6-717cf2bd67d4__1121-003711__queued1121-0037.md')
text=authority.read_text(encoding='utf-8-sig');assert '现行规则统一版' in text and '夜间凑不齐允许 ≥1 款尾单' in text
scope=validate_input(source);ids=scope['ids'];now=datetime.now(ZoneInfo('Asia/Shanghai'))
offhours=now.weekday()>=5 or now.hour>=21 or now.hour<9;tail=now.hour>=21 or now.hour<9
assert (1 if tail else 10)<=len(ids)<=20
disk={d:shutil.disk_usage(d+':/').free/2**30 for d in 'CDE'};assert all(v>=5 for v in disk.values()),disk
identity=read(source/'input.json');frozen=Path(identity['frozen_host_manifest']);proof=read(frozen)
assert sha(source/'SsOriginalCapture.apk')==identity['sha256']==proof['APK_SHA256']
for name,expected in identity['runtime_source_files'].items():assert sha(source/name)==expected
assert sha(source/'device_batch.py')==identity['worker_sha256']
graph=Path(identity['original_PPtr_closure']);assert sha(graph)==identity['original_PPtr_closure_sha256']
for sid in ids:
    cfg=read(source/'requests'/f'{sid}-cycle.json');assert cfg['pixelFit'] and cfg['width']==cfg['height']==1536
    for bundle in cfg['bundles']:assert sha(source/'original-bundles'/bundle['file'])==bundle['sha256']
compat=read(source.parent.parent/'设备兼容性.json');assert not compat.get(args.serial,{}).get('render_preflight_hold') and compat.get(args.serial,{}).get('supports_armeabi_v7a',True)
devices=query('devices','--json');device=next(x for x in devices if x['serial']==args.serial)
assert device['platform']=='android' and device['status']=='ready' and not device.get('job') and not device.get('locked')
workers=query('workers','--json');worker=next(x for x in workers if x['name']==device['worker'])
assert worker['state']=='online' and worker['freeDisk']>=3*2**30 and len(worker.get('running',[]))<worker['capacity']
active={}
for state in ['running','assigned','queued']:
    for job in query('jobs','--json','--user','林康','--state',state,'--limit','200'):active[job['id']]=job
limits={'jobs_per_hour':10 if offhours else 5,'window_concurrent':2 if offhours else 1,'account_concurrent':6 if offhours else 3}
assert len(active)<limits['account_concurrent']
registry_path=A/'批量原生作业.json';registry=read(registry_path);owned={x.get('native_job') for x in registry['jobs'].values()}
window_active=[x for x in active.values() if x['id'] in owned or '01a1f316' in x.get('workspace','')]
assert len(window_active)<limits['window_concurrent']
stats=collect(A,now.replace(minute=0,second=0,microsecond=0),now+timedelta(microseconds=1));assert stats['total_jobs']<limits['jobs_per_hour']
preflight={'at':now.isoformat(),'ids':ids,'authority':str(authority),'authority_sha256':sha(authority),'tail_allowed':tail,'disk_GiB':disk,'device':device,'worker':worker,'active_account_jobs':list(active),'window_inflight':len(window_active),'hourly':stats,'frozen_host':str(frozen),'frozen_host_sha256':sha(frozen),'APK_sha256':identity['sha256'],'source_input':str(source),'original_pixelFit1536_not_upscaled_old_images':True,'prior_install_captcha_job':'20261120-130213-f2e6dc','attempts_after_this_failure_stop':True}
write(out/'preflight.json',preflight)
result=subprocess.run([AWM,'run','--dir',str(source),'--no-git','--no-project-config','--worker',worker['name'],'--device','serial:'+args.serial,'--workspace',args.workspace,'--output','out/**','--timeout','25m','--detach','--','python3','device_batch.py'],capture_output=True,text=True,encoding='utf-8',errors='replace')
(out/'submit.stdout.txt').write_text(result.stdout,encoding='utf-8');(out/'submit.stderr.txt').write_text(result.stderr,encoding='utf-8');assert result.returncode==0,(result.stdout,result.stderr)
matches=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',result.stdout+'\n'+result.stderr);assert matches;job=matches[-1];submitted=datetime.now(ZoneInfo('Asia/Shanghai')).isoformat()
entry={'native_job':job,'native_input':source.name,'data_root':str(source.parent.parent),'serial':args.serial,'workspace':args.workspace,'submitted_at':submitted,'root_ids':ids,'fresh_idle_verified':True,'released':False,'authority':str(authority),'preflight':str(out/'preflight.json'),'same_root_retry_if_failed':False}
assert args.group not in registry['jobs'];registry['jobs'][args.group]=entry;write(registry_path,registry)
policy=read(A/'AWM_本窗规则_最新.json');journal=Path(policy['hourly_reporting']['new_job_journal']);journal.parent.mkdir(parents=True,exist_ok=True)
with journal.open('a',encoding='utf-8') as sink:sink.write(json.dumps({'job':job,'submitted_at':submitted,'kind':'device','group':args.group,'root_ids':ids,'planned_count':len(ids),'input':str(source),'workspace':args.workspace,'serial':args.serial,'offhours_tail':True},ensure_ascii=False)+'\n')
write(out/'submission.json',entry);print(json.dumps(entry,ensure_ascii=False))
