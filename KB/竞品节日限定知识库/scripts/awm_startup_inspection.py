"""Bind a begun GUI startup ledger to inspected original APKs and prior native IDs."""
import argparse,json
from pathlib import Path
ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--case',type=Path,required=True)
ap.add_argument('--input',type=Path,required=True)
ap.add_argument('--apk-evidence',type=Path,required=True)
ap.add_argument('--apk-inspection',type=Path,action='append',required=True)
ap.add_argument('--native-reference',type=Path,required=True)
args=ap.parse_args()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
e=read(args.apk_evidence)
rows=[read(p) for p in args.apk_inspection]
assert {x['manifest']['package'] for x in rows}=={e['package']}
assert {str(x['manifest']['versionCode']) for x in rows}=={str(e['versionCode'])}
assert {Path(x['apk']).name for x in rows}=={x['file'] for x in e['files']}
assert {x['manifest'].get('versionName') for x in rows if x['manifest'].get('versionName')}=={e['version']}
native=read(args.native_reference)
allowed={'com.google.android.gms.optional_games:id/signin_cancel_button','com.android.permissioncontroller:id/permission_deny_button'}
nodes=[n for n in native['nodes'] if n['path'] in allowed]
assert {n['path'] for n in nodes}==allowed
for n in nodes:
    if n['path'].endswith('permission_deny_button'):
        n['binding_review']='Only refuse native notification prompt if current requester names this game as configured in the actual probe. Unique enabled node/current bounds only. No grants, account or age input.'
inspection=args.case/'inspection.json';assert not inspection.exists()
save(inspection,{'references':[str(args.apk_evidence),*[str(p) for p in args.apk_inspection],str(args.native_reference)],
    'targets':[str(args.input/n) for n in ['run.sh','guest_probe.py','apk-inputs.sha256']],
    'nodes':nodes,'scope':'Install original APKs, resolve launcher, observe game foreground. Native optional sign-in cancellation/notification refusal only; no internal game clicks.'})
m=read(args.case/'gui-evidence.json');assert not m['runtime']
m['inspection']=str(inspection);save(args.case/'gui-evidence.json',m)
print(json.dumps({'package':e['package'],'version':e['version'],'manifest_count':len(rows),'inspection':str(inspection)},ensure_ascii=False))
