from la_display_fetch import fetch
import json
p='unity_project_scenes_v1.0.108/ExportedProject/Assets/artresources'
d=fetch('entries','directories/export_artresources.json',path=p);print(json.dumps([(x['name'],x['dir']) for x in d['items']],ensure_ascii=False))
