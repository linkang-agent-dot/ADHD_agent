from la_display_fetch import fetch
import json
from concurrent.futures import ThreadPoolExecutor
prefix='unity_project_scenes_v1.0.108/ExportedProject/'
paths=['Assets/resourcesdata/scenes/CityScene','Assets/resourcesdata/scenes/WorldScene','Assets/ResourcesLib/Resources/LoginScene']
def one(p):
 d=fetch('entries','directories/'+p.replace('/','__')+'.json',path=prefix+p);return {'path':p,'items':[(x['name'],x['dir']) for x in d['items']]}
with ThreadPoolExecutor(max_workers=3) as pool:
 for r in pool.map(one,paths):print(json.dumps(r,ensure_ascii=False)[:4000])
