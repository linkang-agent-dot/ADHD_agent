import json,subprocess,sys
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_device_presentation_20261117');helper=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\scripts\gamelab_ui_read.py')
d=json.loads((P/'gamelab_package_v108_apk_entries.json').read_text(encoding='utf-8'))
for name in ['manifest.json','README.md']:
 f=next(x for x in d['items'] if x['name']==name);out=P/'apk108'/name
 r=subprocess.run([sys.executable,'-X','utf8',str(helper),'download','--project','last_asylum','--url',f['url'],'--out',str(out),'--quiet'],capture_output=True,encoding='utf-8',errors='replace');print(name,r.returncode,r.stdout[:200]);assert r.returncode==0
 print(out.read_text(encoding='utf-8')[:4000])
