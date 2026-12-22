from la_display_fetch import fetch
import json
base='unity_project_scenes_v1.0.108/ExportedProject/'
for p in ['Assets/artresources/rpg','Assets/resourcesdata/scenes/CityScene/prefabs','Assets/resourcesdata/scenes/WorldScene/WorldScene']:
 d=fetch('entries','directories/'+p.replace('/','__')+'.json',path=base+p);print(p,[(x['name'],x['dir']) for x in d['items']][:40])
