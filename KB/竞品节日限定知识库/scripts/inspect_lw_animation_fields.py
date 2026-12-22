"""Record original serialized native animation/adjuster script fields, without running them."""
import json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');d=json.loads((BASE/'city_root_dlc_map.json').read_text(encoding='utf-8'));rows=[]
for r in d['records'][:10]:
    env=UnityPy.load((BASE/'original_cdn'/r['bundles'][0]['name']).read_bytes())
    for o in env.objects:
        if o.type.name!='MonoBehaviour':continue
        t=o.read_typetree();ptr=t['m_Script']
        if ptr['m_FileID']:continue
        script=o.assets_file.objects[ptr['m_PathID']].read_typetree();name=script['m_ClassName']
        if name=='SceneLODEffect':continue
        rows.append({'id':r['id'],'name':r['name'],'class':name,'namespace':script['m_Namespace'],'path_id':str(o.path_id),'fields':t})
(BASE/'night/first10_original_script_fields.json').write_text(json.dumps({'records':rows},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(rows,ensure_ascii=False))
