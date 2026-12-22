"""Freeze only successfully recovered exact native roots; no false ten-root assumption."""
import hashlib,json,shutil,subprocess
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');D=E/'导出输入/ss_recovered_native9';assert not D.exists();D.mkdir(parents=True);read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');reg=read(E/'recovered_parts.json');jobs=read(E/'jobs.json')['jobs'];parts=[]
for sid,p in reg['parts'].items():
 state=json.loads(subprocess.check_output([AWM,'status',p['job'],'--json'],encoding='utf-8'));assert state['state'] not in ['running','queued']
 if state['state']!='passed' or not state.get('hasOutputs'):continue
 verify=json.loads(subprocess.check_output([AWM,'verify',p['job'],'--json'],cwd=p['input'],encoding='utf-8'));assert verify['matches'];parts.append(dict(p,id=sid,native_job=jobs[p['batch']]['job'],verify=verify))
assert len(parts)>=1
parent=E/'导出输入/ss_night20_encode_001'
for name in ['tools','wheels']:shutil.copytree(parent/name,D/name)
for name in ['encode.py','original_gif_codec.py']:shutil.copyfile(parent/name,D/name)
shutil.copyfile(E/'recovery_encoder_bootstrap.py',D/'bootstrap.py');(D/'requests').mkdir();runs=[];metadata={}
for part in parts:
 sid=part['id'];source=E/'导出输入'/('ss_night20_encode_'+part['batch']);batch=read(source/'batch.json');run=next(r for r in batch['runs'] if r['id']==sid);runs.append(run);metadata[sid]=read(source/'metadata.json')[sid]
 for label in ['diagnostic','cycle']:shutil.copyfile(source/'requests'/f'{sid}-{label}.json',D/'requests'/f'{sid}-{label}.json')
code=(D/'encode.py').read_text(encoding='utf-8');assert code.count("assert len(batch['runs'])==10")==1;code=code.replace("assert len(batch['runs'])==10","assert 1<=len(batch['runs'])<=20").replace('10*225',"len(batch['runs'])*225").replace('10*270',"len(batch['runs'])*270")
old="assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'] and not receipt['game_client_installed']";assert code.count(old)==1;code=code.replace(old,"assert (receipt['uninstall']=='Success' or receipt.get('independent_package_absence_verified') is True) and not receipt['viewer_present_after'] and not receipt['game_client_installed']")
anchor="  (dest/'record.json').write_text";assert code.count(anchor)==1;code=code.replace(anchor,"  recovered_part=next(p for p in read(Path('part_index.json')) if p['id']==sid)\n  record.update(original_capture_job=recovered_part['native_job'],recovery_artifact_job=recovered_part['job'],original_job_whole_batch_success_not_assumed=True,cleanup_after_disk_failure=receipt['cleanup_evidence'])\n"+anchor);compile(code,str(D/'encode.py'),'exec');(D/'encode.py').write_text(code,encoding='utf-8')
for name,value in [('batch.json',{'runs':runs}),('metadata.json',metadata),('part_index.json',parts),('independent_cleanup.json',{'all_tools_absent':True,'serials':['22X0219724008559','8URDU20430012610'],'query_job':'20261120-045003-e90506','local_receipts':[str(E/'设备回执/001_远端磁盘后独立核包.json'),str(E/'设备回执/002_远端磁盘后独立核包.json')]}),('input.json',{'ids':[p['id'] for p in parts],'parts':parts,'ready':False,'whole_batch_passed_not_assumed':True})]:
 (D/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'input':str(D),'ids':[p['id'] for p in parts],'parts':[(p['job'],p['id']) for p in parts]},ensure_ascii=False))
