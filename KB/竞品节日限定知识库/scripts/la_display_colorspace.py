from la_display_fetch import fetch,ROOT
import json
p='unity_project_scenes_v1.0.108/ExportedProject/ProjectSettings';d=json.loads((ROOT/'directories'/(p.replace('/','__')+'.json')).read_text(encoding='utf-8'));f=next(x for x in d['items'] if x['name']=='ProjectSettings.asset');file=fetch('download','export/ProjectSettings/ProjectSettings.asset',parse=False,url=f['url']);print(file)
