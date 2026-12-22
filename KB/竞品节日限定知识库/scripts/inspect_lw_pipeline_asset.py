"""Read original URP asset and renderer data from the already cached official base APK."""
import json,sys,zipfile
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
APK=Path(r'D:\gamelab_cache\_awm\20261117\last_war_smoke\input_live\com.fun.lastwar.gp.apk')
OUT=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night\original_pipeline_asset.json')
matches=[]
for apk in [APK]:
    with zipfile.ZipFile(apk) as z:
        for member in z.namelist():
            if not member.startswith('assets/bin/Data/') or '/' in member[len('assets/bin/Data/'):]:continue
            raw=z.read(member)
            try:probe=UnityPy.load(raw)
            except Exception:continue
            for obj in probe.objects:
                if obj.path_id!=5917 or obj.type.name!='MonoBehaviour':continue
                tree=obj.read_typetree()
                if 'm_RendererDataList' in tree or 'm_RendererType' in tree:
                    matches.append((apk,member,raw))
assert len(matches)==1,[(str(a),m) for a,m,_ in matches]
env=UnityPy.load(matches[0][2])
objs={o.path_id:o for o in env.objects}
root=objs[5917]
t=root.read_typetree()
report={'asset':t,'externals':[x.path for x in root.assets_file.externals]}
for key in ['m_Script','m_RendererData','m_RendererDataList']:
    values=t.get(key,[])
    if isinstance(values,dict):values=[values]
    for ptr in values:
        if ptr.get('m_FileID')==0 and ptr.get('m_PathID') in objs:
            report[key+'_'+str(ptr['m_PathID'])]=objs[ptr['m_PathID']].read_typetree()
OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(OUT),'keys':list(report),'asset':t},ensure_ascii=False))
