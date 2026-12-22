from la_display_fetch import fetch,ROOT
from concurrent.futures import ThreadPoolExecutor
import json
paths=['unity_project_scenes_v1.0.108/ExportedProject','unity_project_scenes_v1.0.108/AuxiliaryFiles','scene_export_v1.0.108/_meta','scene_export_v1.0.108/3d_scene','scene_export_v1.0.108/2d_scene','scene_export_v1.0.108/_contact']
def one(p):
 d=fetch('entries','directories/'+p.replace('/','__')+'.json',path=p);return {'path':p,'total':len(d['items']),'items':[(x['name'],x['dir']) for x in d['items'][:30]]}
with ThreadPoolExecutor(max_workers=4) as pool:
 for r in pool.map(one,paths):print(json.dumps(r,ensure_ascii=False),flush=True)
s=json.loads((ROOT/'directories/screenshots.json').read_text(encoding='utf-8'))
a=[x for x in s['items'] if any(w in x['name'] for w in ['皮肤','外观','城堡','主城','黑鸦','幻想','诡奇','惊魂'])];print('SCREEN_MATCHES',len(a),[(x['name']) for x in a[:60]])
for p in ['scene_export_v1.0.108','unity_project_scenes_v1.0.108']:
 d=json.loads((ROOT/'directories'/(p+'.json')).read_text(encoding='utf-8'));f=next(x for x in d['items'] if x['name']=='README.md');t=fetch('download',p+'/README.md',parse=False,url=f['url']);print(p,'README',t.read_text(encoding='utf-8')[:2500])
