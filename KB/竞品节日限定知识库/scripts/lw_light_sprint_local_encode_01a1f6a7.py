"""17:10 policy: local-only encoding of completed native output; never submit/cancel an AWM job."""
import argparse,json,hashlib,os,shutil,subprocess,sys
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);a=ap.parse_args();sid=a.id;R=Path(__file__).resolve().parent;E=Path(os.environ['LW_LIGHT_BATCH_ROOT']);assert E.drive.lower()=='d:';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def run(args,**kw):
 assert not (len(args)>1 and str(args[0])==AWM and args[1] in ['run','cancel','rerun']),'Local encoding must never submit/cancel AWM jobs'
 return subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',check=True,**kw)
regp=E/'encode_jobs.json';reg=read(regp) if regp.is_file() else {};entry=reg.get(sid)
if entry:
 if entry.get('verified'):print('ALREADY_VERIFIED: existing media preserved; no new encoding or AWM calls');raise SystemExit()
 raise SystemExit('Existing unverified job/input preserved; let in-flight jobs finish and collect before local encoding. No automatic cancellation/retry.')
native_rows=read(E/'jobs.json')['jobs'];native=native_rows[sid];assert native['released'] and native['native_captured'] and native['matches'];target=E/'encode_inputs'/sid
if not target.exists():run([sys.executable,'-X','utf8',str(R/'lw_light_sprint_encode_01a1f6a7.py'),'prepare-local','--id',sid])
identity=read(target/'input.json');assert identity['id']==sid and identity['source_job']==native['job'] and sha(target/'encode.py')==identity['encoder_sha256'] and sha(E/'sample_stage.json')==identity['source_stage_sha256']
v=json.loads(run([AWM,'verify',native['job'],'--json'],cwd=native['input']).stdout);assert v['matches']
stage=read(E/'sample_stage.json');shared={key for key,row in native_rows.items() if row['job']==native['job']};estimate=sum(row['old_record']['original_frames']['bytes'] for row in stage['records'] if row['id'] in shared)
assert shutil.disk_usage(E).free-4*estimate-512*2**20>5*2**30,'D must retain5GiB after batched native fetch and encoding budget'
raw=E/'offline_native'/native['job'];binding=raw/'fetch_binding.json'
if not (raw/'out/receipt.json').is_file():
 assert not raw.exists(),'Partial native fetch retained; inspect rather than overwrite';raw.mkdir(parents=True);run([AWM,'fetch',native['job'],'--to',str(raw)]);binding.write_text(json.dumps({'source_job':native['job'],'input_verify':v},indent=2),encoding='utf-8')
assert read(binding)['source_job']==native['job'];receipt=read(raw/'out/receipt.json');assert receipt['uninstall']=='Success' and receipt['viewer_present_after'] is False and any(r['id']==sid and r.get('captured') for r in receipt['runs'])
work=E/'offline_encode'/sid;assert not work.exists();shutil.copytree(target,work,copy_function=os.link,ignore=shutil.ignore_patterns('wheels'));base=work/'native/out';base.mkdir(parents=True);os.link(raw/'out/receipt.json',base/'receipt.json');shutil.copytree(raw/'out'/sid,base/sid,copy_function=os.link)
source=(target/'encode.py').read_text(encoding='utf-8-sig');start=source.index("deps=Path('_deps');");end=source.index('import numpy as np');code=source[:start]+"sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')\n"+source[end:];compile(code,str(work/'encode_local.py'),'exec');(work/'encode_local.py').write_text(code,encoding='utf-8')
started=datetime.now().astimezone().isoformat();p=subprocess.run([sys.executable,'-X','utf8','encode_local.py'],cwd=work,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=20*60);process={'started':started,'ended':datetime.now().astimezone().isoformat(),'exit_code':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'source_encoder_sha256':sha(target/'encode.py'),'local_encoder_sha256':sha(work/'encode_local.py'),'adaptation':'Existing local numpy/Pillow instead of worker cp310 wheel unpack; native timing/RGB/material gates unchanged','AWM_jobs_submitted':0,'AWM_jobs_cancelled':0,'native_verify':v};(work/'process.json').write_text(json.dumps(process,ensure_ascii=False,indent=2),encoding='utf-8');assert p.returncode==0,p.stderr[-1800:]
m=read(work/'out/manifest.json')
for k in ['cover','detail','mp4','original_frames','comparison','cover_decoded']:
 f=work/'out'/m[k]['path'];assert f.stat().st_size==m[k]['bytes'] and sha(f)==m[k]['sha256'];m[k]['path']=str(f)
(work/'local_manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');reg[sid]={'job':'LOCAL_OFFLINE_'+sid,'execution_kind':'local_only_policy1710','input':str(target),'result':str(work),'source_job':native['job'],'verified':True,'native_input_matches':True,'local_exit_code':0,'process_receipt':str(work/'process.json'),'at':datetime.now().astimezone().isoformat(),'AWM_jobs_submitted':0};regp.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'id':sid,'local_encoded':True,'AWM_jobs_submitted':0,'result':str(work)},ensure_ascii=False))
