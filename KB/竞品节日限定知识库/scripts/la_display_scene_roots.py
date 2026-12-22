import json
from la_display_fetch import fetch,ROOT
prefix='unity_project_scenes_v1.0.108/ExportedProject/'
for path in ['Assets/resourcesdata','Assets/ResourcesLib','Assets/Resources']:
 d=fetch('entries','directories/'+path.replace('/','__')+'.json',path=prefix+path);print(json.dumps({'path':path,'items':[(x['name'],x['dir']) for x in d['items']]},ensure_ascii=False)[:3200])
s=json.loads((ROOT/'directories'/((prefix+'ProjectSettings').replace('/','__')+'.json')).read_text(encoding='utf-8'))
for name in ['TagManager.asset','GraphicsSettings.asset']:
 f=next(x for x in s['items'] if x['name']==name);p=fetch('download','export/ProjectSettings/'+name,parse=False,url=f['url']);print(name,p.stat().st_size)
