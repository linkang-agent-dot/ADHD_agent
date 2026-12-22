"""Submit exactly one reviewed DW source on the free OnePlus lease."""
import argparse,json,subprocess
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--sha256',required=True);ap.add_argument('--root',choices=['40001','40002'],required=True);args=ap.parse_args()
cache=Path(r'D:\gamelab_cache\la_device_presentation_20261117');awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
meta=json.loads((args.source/'submission_prepared_only.json').read_text(encoding='utf-8'));request=json.loads((args.source/'request.json').read_text(encoding='utf-8'))
assert meta['profile']=='dw' and meta['versionName']=='0.6.0' and int(meta['versionCode'])==6 and meta['apk_sha256']==args.sha256 and str(request['rootKey'])==args.root
devices=json.loads(subprocess.check_output([awm,'devices','--json'],text=True,encoding='utf-8'));device=next(d for d in devices if d['serial']=='5a6cd7d3')
assert device['status']=='ready' and not device.get('job') and not device.get('locked'),device
(cache/f'dw_v6_{args.root}_pre_device.json').write_text(json.dumps(device,ensure_ascii=False,indent=2),encoding='utf-8')
argv=meta['argv'];argv[0]=awm;r=subprocess.run(argv,capture_output=True,text=True,encoding='utf-8')
(cache/f'dw_v6_{args.root}_submit.jsonl').write_text(r.stdout,encoding='utf-8');print(r.stdout);print(r.stderr);raise SystemExit(r.returncode)
