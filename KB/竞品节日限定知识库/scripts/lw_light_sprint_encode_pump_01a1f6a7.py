import json,subprocess,sys,time
raise SystemExit('AWM_POLICY_1710_BLOCK: remote encoding pump disabled. Do not cancel in-flight jobs; collect them after completion. All new encoding uses local ffmpeg.')
from pathlib import Path
import os
from datetime import datetime
R=Path(__file__).resolve().parent;E=Path(os.environ.get('LW_LIGHT_BATCH_ROOT','E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第一10'));C=R.parent/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356';AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));begin=time.monotonic()
import msvcrt
_pump_lock=(E/'encode_pump.lock').open('a+b')
if _pump_lock.seek(0,2)==0:_pump_lock.write(b'1');_pump_lock.flush()
_pump_lock.seek(0)
try:msvcrt.locking(_pump_lock.fileno(),msvcrt.LK_NBLCK,1)
except OSError:raise SystemExit('Another encoder pump holds this batch lock; no second scheduler started')

def call(mode,sid):
 r=subprocess.run([sys.executable,'-X','utf8',str(R/'lw_light_sprint_encode_01a1f6a7.py'),mode,'--id',sid],capture_output=True,encoding='utf-8',errors='replace',timeout=180);print(mode,sid,r.returncode,r.stdout[-1000:],r.stderr[-800:],flush=True);assert r.returncode==0
while time.monotonic()-begin<30*60:
 reg=read(E/'encode_jobs.json') if (E/'encode_jobs.json').exists() else {};native=read(E/'jobs.json')['jobs'];active=[]
 for sid,r in reg.items():
  if r.get('verified'):continue
  s=json.loads(subprocess.check_output([AWM,'status',r['job'],'--json'],encoding='utf-8'))
  if s['state']=='passed':call('collect',sid)
  elif s['state'] in ['failed','cancelled','error','lost']:raise RuntimeError('Encoder failed '+sid+' '+r['job'])
  else:
   active.append(sid)
   if (s['state']=='queued' or s.get('phase')=='waiting-lock') and (datetime.now().astimezone()-datetime.fromisoformat(r['at'])).total_seconds()>900:
    subprocess.run([AWM,'cancel',r['job']],check=True);raise RuntimeError('Own encoding queue>15min cancelled')
 for sid,r in native.items():
  if r.get('released') and r.get('native_captured') and sid not in reg and len(active)<2:call('submit',sid);active.append(sid)
 reg=read(E/'encode_jobs.json') if (E/'encode_jobs.json').exists() else {};done=sum(bool(r.get('verified')) for r in reg.values());print('ENCODE_PROGRESS',done,'active',active,flush=True)
 if len(native)==len(read(E/'sample_stage.json')['ids']) and all(r.get('released') for r in native.values()) and done==sum(bool(r.get('native_captured')) for r in native.values()):print('ENCODE_DONE',done,flush=True);break
 time.sleep(12)
else:raise RuntimeError('Encoding pump bounded30min ended; inspect jobs')
