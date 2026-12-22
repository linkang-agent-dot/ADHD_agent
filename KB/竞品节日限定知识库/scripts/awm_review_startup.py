"""Archive an already visually reviewed Android startup capture, without account data.

Does not certify game access. --observation must state the actual boundary seen.
"""
import argparse, hashlib, json, os, subprocess
from datetime import datetime
from pathlib import Path
from PIL import Image

ap=argparse.ArgumentParser(__doc__)
for name in ['job','input','outputs','case','package','observation']:
    ap.add_argument('--'+name,required=True,type=Path if name in ['input','outputs','case'] else str)
ap.add_argument('--reviewed',action='store_true',required=True)
ap.add_argument('--shot',default='after_cancel_60s.png',help='Actual reviewed PNG filename inside outputs/out')
ap.add_argument('--cleanup-evidence',type=Path,help='For same-session retained/lost-job recovery: verified ownership and scoped uninstall JSON')
ap.add_argument('--observed-cancel-reason',help='Explicit reason for ending an observed blocked screen early; preserves cancelled status')
ap.add_argument('--captured-image',type=Path,help='Already reviewed live game PNG in D cache')
ap.add_argument('--native-ui-evidence',type=Path,help='Fresh sanitized node dump or STAGE_READY geometry JSON')
args=ap.parse_args()
assert args.input.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
awm=str(Path(os.environ['LOCALAPPDATA'])/'awm/bin/awm.exe')
def call(*argv):
    return subprocess.run([awm,*argv],cwd=args.input,capture_output=True,encoding='utf-8',check=True).stdout
def save(name,value):
    (args.case/name).write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
status=json.loads(call('status',args.job,'--json'))
if status['state']=='passed':
    assert status['exitCode']==0
else:
    assert status['state']=='cancelled' and args.observed_cancel_reason and args.captured_image and args.native_ui_evidence
verify=json.loads(call('verify',args.job,'--json'))
assert verify['matches'] is True
logs=call('logs',args.job,'--tail','5')
if args.cleanup_evidence:
    cleanup=json.loads(args.cleanup_evidence.read_text(encoding='utf-8'))
    assert cleanup['package']==args.package and cleanup['ownership_verified'] is True
    assert cleanup['uninstall_exit']==0 and cleanup['uninstall_success'] is True and cleanup['package_paths_after']==[]
    save('owned-cleanup-reviewed.json',cleanup)
else:
    assert 'uninstalled '+args.package in logs
devices=json.loads(call('devices','--json'))
device=next(d for d in devices if d['serial']==status['device']['serial'])
assert device['status']=='ready' and not device.get('job'),'Device must be freshly checked free'
save('job.json',{k:status.get(k) for k in ['id','state','exitCode','timings','worker','device','fingerprint','started','finished']})
save('verify.json',verify)
save('device-after.json',{'checked_at':datetime.now().astimezone().isoformat(),'serial':device['serial'],'status':device['status'],'job':device.get('job'),'released':True})
(args.case/'cleanup.txt').write_bytes(logs.encode('utf-8'))
out=args.outputs/'out'
assert Path(args.shot).name==args.shot and args.shot.endswith('.png')
shot=args.captured_image or (out/args.shot)
assert shot.suffix.lower()=='.png' and (shot.resolve().is_relative_to(Path('D:/gamelab_cache').resolve()) or shot.resolve().is_relative_to(args.case.resolve()) and args.case.resolve().is_relative_to(Path('C:/ADHD_agent/KB/竞品节日限定知识库/真机验证').resolve()))
with Image.open(shot) as im:
    size=list(im.size)
    im.verify()
manifest_path=args.case/'gui-evidence.json'
m=json.loads(manifest_path.read_text(encoding='utf-8'))
inspection_path=Path(m['inspection'])
i=json.loads(inspection_path.read_text(encoding='utf-8'))
targets={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in i['targets']}
ui=json.loads((args.native_ui_evidence or (out/'after_ui_sanitized.json')).read_text(encoding='utf-8'))
if 'native_surface' in ui:
    assert ui['job']==args.job
    ui={'nodes':ui['native_surface']}
for n in ui['nodes']:
    if n.get('resource-id')==args.package+':id/unitySurfaceView':
        i['nodes'].append({'path':n['resource-id'],'parent_chain':['Android uiautomator hierarchy','package '+args.package],'layout_owner':'Unity surface; internal buttons not exposed by native UI dump','layout':{'bounds':n['bounds'],'screenshot_pixels':size},'binding_review':'Only the observed surface is recorded. No internal Unity button binding inferred from screenshot.'})
        break
save(inspection_path.name,i)
m.update(targets=targets,build={'status':'not_applicable','reason':'Original game package and startup observation; no game source or UI compiled.'},runtime=[{'view':m['views'][0],'screenshot':str(shot),'checks':{'bounds':True,'text':True,'resources':True,'interaction_states':True},'tested_targets':targets,'review_scope':'Startup evidence only; '+args.observation}])
save('gui-evidence.json',m)
save('observation.json',{'job':args.job,'task_state_actual':status['state'],'observed_cancel_reason':args.observed_cancel_reason,'reviewed_at':datetime.now().astimezone().isoformat(),'image':str(shot),'size':size,'observation':args.observation,'scope':'Startup transport evidence, not festival/gameplay validation.','credentials_entered':False})
print(json.dumps({'state':status['state'],'verify':verify['matches'],'device':device['status'],'observation':args.observation},ensure_ascii=False))
