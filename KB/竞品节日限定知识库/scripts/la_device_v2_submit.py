import json,subprocess
from pathlib import Path
root=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
source=root/'viewer_sources/b9d243aba635ec89_capture_460ee45710ee_8a7d91d81b3a'
devices=json.loads(subprocess.check_output([awm,'devices','--json'],text=True,encoding='utf-8'))
device=next(d for d in devices if d['serial']=='5a6cd7d3')
assert device['status']=='ready' and not device.get('job') and not device.get('locked'),device
(root/'viewer_v2_pre_device.json').write_text(json.dumps(device,ensure_ascii=False,indent=2),encoding='utf-8')
argv=json.loads((source/'submission_prepared_only.json').read_text(encoding='utf-8'))['argv'];argv[0]=awm
result=subprocess.run(argv,capture_output=True,text=True,encoding='utf-8')
(root/'viewer_v2_submit.jsonl').write_text(result.stdout,encoding='utf-8')
print(result.stdout);print(result.stderr);raise SystemExit(result.returncode)
