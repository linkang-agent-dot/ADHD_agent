import argparse,json,subprocess
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--skin',choices=['1005','1013','1017'],required=True);args=ap.parse_args()
root=Path(r'D:\gamelab_cache\la_device_presentation_20261117');awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
meta=json.loads((args.source/'submission_prepared_only.json').read_text(encoding='utf-8'))
approved={'bba89824a5942775fe8aa7b0e5e20fe1850da1525433525e76508a28d5f2e2eb':('0.3.0',3),'4dd7073fc0f4d6f56a8c0ca1b3b26ef26c25dfa03d2c4ca35bec34a7cceb1fe2':('0.5.0',5)}
assert meta['apk_sha256'] in approved and (meta['versionName'],int(meta['versionCode']))==approved[meta['apk_sha256']]
version='v'+str(meta['versionCode'])
request=json.loads((args.source/'request.json').read_text(encoding='utf-8'));assert str(request['skinId'])==args.skin
devices=json.loads(subprocess.check_output([awm,'devices','--json'],text=True,encoding='utf-8'));device=next(d for d in devices if d['serial']=='5a6cd7d3')
assert device['status']=='ready' and not device.get('job') and not device.get('locked'),device
(root/f'viewer_{version}_{args.skin}_pre_device.json').write_text(json.dumps(device,ensure_ascii=False,indent=2),encoding='utf-8')
argv=meta['argv'];argv[0]=awm
result=subprocess.run(argv,capture_output=True,text=True,encoding='utf-8')
(root/f'viewer_{version}_{args.skin}_submit.jsonl').write_text(result.stdout,encoding='utf-8');print(result.stdout);print(result.stderr)
raise SystemExit(result.returncode)
