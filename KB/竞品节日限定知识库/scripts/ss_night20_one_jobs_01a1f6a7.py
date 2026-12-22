"""Own single-root probe/capture/cleanup with bounded measured transfer space."""
import argparse,hashlib,json,os,re,subprocess,sys
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['submit','status','collect']);ap.add_argument('--case',required=True);ap.add_argument('--serial');a=ap.parse_args();assert re.fullmatch(r'2920\d+_(probe|full)\d*',a.case)
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');OWNER='Codex01a1f6a7 / SS让渡Night20';REQUEST='SS单根原资源原生验证，保原PS/材质/Shader；先量实际tar并留双份spool余量；只装本窗工具用后卸载归还，不登录不抢job'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));p=E/'one_jobs.json';reg=read(p) if p.exists() else {'jobs':{}}
def run(argv,**kw):return subprocess.run(argv,capture_output=True,encoding='utf-8',errors='replace',check=True,**kw)
def save():p.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
def lease(extra):return run([sys.executable,'-X','utf8',str(R/'la_device_original_lease.py'),'--owner',OWNER,'--request',REQUEST,'--serial',a.serial,*extra])
if a.mode=='submit':
 assert a.case not in reg['jobs'] and a.serial;source=E/'原生输入'/('ss_one_'+a.case);identity=read(source/'input.json');assert identity['sha256']==hashlib.sha256((source/'SsOriginalCapture.apk').read_bytes()).hexdigest()
 devices=json.loads(run([AWM,'devices','--json']).stdout);dev=next(d for d in devices if d['serial']==a.serial);assert dev['status'] in ['ready','asleep'] and not dev.get('job') and not dev.get('locked') and int(dev['sdk'])<=32
 free=next(w['freeDisk'] for w in json.loads(run([AWM,'workers','--json']).stdout) if w['name']=='mac13');input_bytes=sum(f.stat().st_size for f in source.rglob('*') if f.is_file());assert free>1*2**30+2*input_bytes,('One-root source+reserve guard',free,input_bytes)
 print(lease([]).stdout.strip(),flush=True);env=dict(os.environ,TEMP=str(E/'awm_temp'),TMP=str(E/'awm_temp'));r=run([AWM,'run','--dir',str(source),'--no-git','--worker','mac13','--device','serial:'+a.serial,'--workspace','ss-night20-01a1f6a7-one-'+a.case,'--output','out/**','--timeout','15m','--detach','--','python3','device_batch.py'],env=env);ids=re.findall(r'\b\d{8}-\d{6}-[0-9a-f]{6}\b',r.stdout+'\n'+r.stderr);assert ids
 entry=reg['jobs'][a.case]={'job':ids[-1],'input':str(source),'serial':a.serial,'package':identity['package'],'released':False,'at':datetime.now().astimezone().isoformat()};save();print(json.dumps(entry,ensure_ascii=False));sys.exit()
entry=reg['jobs'][a.case];a.serial=entry['serial'];job=entry['job'];state=json.loads(run([AWM,'status',job,'--json']).stdout);entry['last_status']=state;save()
if a.mode=='status':print(json.dumps(state,ensure_ascii=False));sys.exit()
assert state['state'] in ['passed','failed','cancelled','error','lost'];assert state.get('hasOutputs'),state
dest=E/'单根原生作业'/job;dest.mkdir(parents=True,exist_ok=True);verify=json.loads(run([AWM,'verify',job,'--json'],cwd=entry['input']).stdout);assert verify['matches'];(dest/'verify.json').write_text(json.dumps(verify,ensure_ascii=False,indent=2),encoding='utf-8');(dest/'status.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');run([AWM,'fetch',job,'--to',str(dest)]);receipt=dest/'out/receipt.json';c=read(receipt);assert c['package']==entry['package'] and c.get('uninstall')=='Success' and c['viewer_present_after'] is False
print(lease(['--release','--receipt',str(receipt),'--ended-job',job]).stdout.strip(),flush=True);entry.update(released=True,receipt=str(receipt),result=str(dest),source_input_matches=True);save();print(json.dumps({'case':a.case,'job':job,'runs':c['runs'],'released':True},ensure_ascii=False))
