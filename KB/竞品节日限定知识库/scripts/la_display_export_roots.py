import json
from la_display_fetch import fetch,ROOT
paths=['unity_project_scenes_v1.0.108/ExportedProject/Assets','unity_project_scenes_v1.0.108/ExportedProject/ProjectSettings']
for path in paths:
 d=fetch('entries','directories/'+path.replace('/','__')+'.json',path=path);print(json.dumps({'path':path,'items':[(x['name'],x['dir']) for x in d['items']]},ensure_ascii=False))
