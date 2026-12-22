import argparse,json,shutil,subprocess
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--run-id',required=True);ap.add_argument('--sha256',default='bba89824a5942775fe8aa7b0e5e20fe1850da1525433525e76508a28d5f2e2eb');args=ap.parse_args()
root=Path(r'D:\gamelab_cache\la_device_presentation_20261117');awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
version='v3' if args.sha256=='bba89824a5942775fe8aa7b0e5e20fe1850da1525433525e76508a28d5f2e2eb' else 'v6'
source=root/('cleanup_viewer_'+version+'_'+args.run_id);source.mkdir(exist_ok=True)
shutil.copyfile(Path(__file__).with_name('la_device_cleanup_retained_viewer.py'),source/'cleanup.py')
devices=json.loads(subprocess.check_output([awm,'devices','--json'],text=True,encoding='utf-8'));device=next(d for d in devices if d['serial']=='5a6cd7d3')
assert device['status']=='ready' and not device.get('job'),device
argv=[awm,'run','--json','--no-git','--dir',str(source),'--workspace','gamelab-viewer-v3-owned-cleanup','--device','serial:5a6cd7d3','--device-keep-apps','--detach','--timeout','5m','--output','out/**','--','python3','cleanup.py','--run-id',args.run_id,'--sha256',args.sha256]
r=subprocess.run(argv,capture_output=True,text=True,encoding='utf-8');(root/(args.run_id+'_cleanup_submit.jsonl')).write_text(r.stdout,encoding='utf-8');print(r.stdout);print(r.stderr);raise SystemExit(r.returncode)
