"""Reviewable three-root mixed-device input only. No submission/implicit quota exception."""
raise SystemExit('Retired: 940 renderMode4 is Mesh, not None; job280ff4 failed original-null material. See940 failure correction. No restage or resubmit.')

import json,hashlib,os,shutil
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');Q=D/'待裁定/混合原生3_227_940_16122';assert not Q.exists()
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert shutil.disk_usage('D:/').free>5*2**30+180*2**20
S227=D/'待合批/29200227_R15';S940=D/'待合批/29200940_R14b';L=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/LW新增待核16122_2348/native_input')
ss=Q/'ss';(ss/'requests').mkdir(parents=True);(ss/'original-bundles').mkdir()
for n in ['SsOriginalCapture.apk','input.json','device_batch.py','png_probe.py']:os.link(S227/n,ss/n)
shutil.copytree(S227/'runtime-source',ss/'runtime-source');runs=[]
for source,sid in [(S227,'29200227'),(S940,'29200940')]:
 cfg=rd(source/'requests'/(sid+'-cycle.json'));runs.append(dict(id=sid,seconds=cfg['seconds'],strict_all_emitters_loop_claim=False,owner='01a1f6a7'))
 for n in ['cycle','diagnostic']:os.link(source/'requests'/(sid+'-'+n+'.json'),ss/'requests'/(sid+'-'+n+'.json'))
 for p in (source/'original-bundles').iterdir():
  q=ss/'original-bundles'/p.name
  if q.exists():assert sha(p)==sha(q)
  else:os.link(p,q)
(ss/'batch.json').write_text(json.dumps(dict(runs=runs,new_visual_qualification=False),ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copytree(L,Q/'lw',copy_function=os.link)
driver='''"""One device allocation, two isolated own-tool installs; no encoding/retries."""
from pathlib import Path
import json,subprocess,sys,hashlib
out=Path('out');out.mkdir(exist_ok=True);parts=[];ids=[]
for name in ['ss','lw']:
 p=Path(name);plan=json.loads((p/'batch.json').read_text(encoding='utf-8-sig'));ids.extend(r['id'] for r in plan['runs'])
assert len(set(ids))==len(ids)==3 and set(ids)=={'29200227','29200940','16122'}
for name in ['ss','lw']:
 p=Path(name);print('START_PART '+name,flush=True)
 r=subprocess.run([sys.executable,'device_batch.py'],cwd=p)
 receipt=p/'out/receipt.json';data=json.loads(receipt.read_text(encoding='utf-8-sig')) if receipt.exists() else {}
 parts.append(dict(part=name,exit_code=r.returncode,receipt_sha256=hashlib.sha256(receipt.read_bytes()).hexdigest() if receipt.exists() else None,runs=data.get('runs',[]),uninstall=data.get('uninstall'),viewer_present_after=data.get('viewer_present_after'),game_client_installed=data.get('game_client_installed')))
 (out/'mixed_receipt.json').write_text(json.dumps(dict(parts=parts,encoding=False,no_retry=True),ensure_ascii=False,indent=2),encoding='utf-8')
 if data.get('viewer_present_after') or data.get('uninstall')!='Success':raise SystemExit('Own tool cleanup not verified; no next install')
assert all(p['exit_code']==0 and all(r.get('captured') for r in p['runs']) for p in parts),'Some native roots failed; receipts retain exact partial boundary'
'''
(Q/'device_mixed.py').write_text(driver,encoding='utf-8')
plan=dict(at=datetime.now().astimezone().isoformat(),ids=['29200227','29200940','16122'],configuration_count=3,kind='pending quota ruling; no AWM submission',parts=[dict(path='ss',ids=['29200227','29200940'],APK_sha256=sha(ss/'SsOriginalCapture.apk'),revision='R15 original material-saver untouched default + recursive sorting candidate, native not yet verified'),dict(path='lw',ids=['16122'],APK_sha256=sha(Q/'lw/LwCityOriginal.apk'),revision='approved V28, original clock/camera')],command=['python3','device_mixed.py'],output_patterns=['ss/out/**','lw/out/**','out/**'],encoding_location='local only',new_AWM_jobs=0,quota_exception_authorized=False,source_input=str(Q),inputs_sha256={str(p.relative_to(Q)):sha(p) for p in Q.rglob('*') if p.is_file()},private_signing_key_uploaded=False)
(Q.parent/'混合3待裁定方案.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in plan.items() if k!='inputs_sha256'},ensure_ascii=False))
