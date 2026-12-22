import json
from pathlib import Path
p=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
for name in ['apk','runtime','package']:
 d=json.loads((p/('gamelab_'+name+'_entries.json')).read_text(encoding='utf-8'));print(name,d)
d=json.loads((p/'gamelab_screenshots_entries.json').read_text(encoding='utf-8'));a=d['items'];print('screenshot count',len(a),'first',[r['name'] for r in a[:20]]);print('appearance matches',[r['name'] for r in a if any(s in r['name'].lower() for s in ['skin','appearance','castle','haidao','guiyi','huanxiang','shuishang'])][:35])
