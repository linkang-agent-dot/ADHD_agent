"""Read first LW original root scripts and original player color-space; no rendering."""
import json,sys,zipfile,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');OUT=BASE/'night';OUT.mkdir(exist_ok=True)
mapping=json.loads((BASE/'city_root_dlc_map.json').read_text(encoding='utf-8'));r=next(r for r in mapping['records'] if r['id']=='10007')
env=UnityPy.load((BASE/'original_cdn'/r['bundles'][0]['name']).read_bytes());scripts=[]
for o in env.objects:
    if o.type.name!='MonoBehaviour':continue
    t=o.read_typetree();ptr=t['m_Script'];s=o.assets_file.objects[ptr['m_PathID']].read_typetree() if not ptr['m_FileID'] else {'external':o.assets_file.externals[ptr['m_FileID']-1].path}
    scripts.append({'path_id':str(o.path_id),'script':s,'fields':t})
apk=Path(r'D:\gamelab_cache\_awm\20261117\last_war_smoke\input_live\com.fun.lastwar.gp.apk')
with zipfile.ZipFile(apk) as z:raw=z.read('assets/bin/Data/globalgamemanagers')
env=UnityPy.load(raw);settings=[];types=[]
def find(v,path=''):
    if isinstance(v,dict):
        for k,x in v.items():
            if 'colorspace' in k.lower():settings.append({'path':path+'/'+k,'value':x})
            elif isinstance(x,(dict,list)):find(x,path+'/'+k)
    elif isinstance(v,list):
        for i,x in enumerate(v):find(x,path+'/'+str(i))
for o in env.objects:
    types.append(o.type.name)
    if o.type.name in ['PlayerSettings','BuildSettings']:find(o.read_typetree(),o.type.name)
report={'root':r['configured_root'],'scripts':scripts,'player_settings':settings,'global_types':types,'original_apk':str(apk)}
(OUT/'source_preflight.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
