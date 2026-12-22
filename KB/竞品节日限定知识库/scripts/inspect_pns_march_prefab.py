"""Read line-segment/ArmySprite serialized components without Unity."""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
root=Path(__file__).resolve().parent.parent
p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\puzzles_and_survival\march_motion\source\e9c0796d171e5e240a5d75b86e0e545b.assetbundles')
raw=p.read_bytes();env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
objects={o.path_id:o for o in env.objects};rows=[]
for o in env.objects:
    if o.type.name not in ['GameObject','MonoBehaviour','MonoScript','Transform']:continue
    row={'path_id':str(o.path_id),'type':o.type.name}
    try:row['data']=o.read_typetree()
    except Exception as e:row['parse_error']=str(e)
    rows.append(row)
out=root/'美术资产/P&S_行军ArmySprite原组件_20261119.json'
out.write_text(json.dumps({'source':str(p),'sha256':hashlib.sha256(raw).hexdigest(),'scope':'Original linesegment prefab serialized data only; no runtime defaults assumed','rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')
gos={int(r['path_id']):r['data'].get('m_Name') for r in rows if r['type']=='GameObject' and 'data' in r}
trees={int(r['path_id']):r['data'] for r in rows if 'data' in r}
transforms={int(r['path_id']):r['data'] for r in rows if r['type']=='Transform' and 'data' in r}
bygo={t['m_GameObject']['m_PathID']:i for i,t in transforms.items()}
def go_path(gid):
    names=[];tid=bygo.get(gid)
    while tid in transforms:
        t=transforms[tid];names.append(gos[t['m_GameObject']['m_PathID']]);tid=t['m_Father']['m_PathID']
    return '/'.join(reversed(names))
for r in rows:
    if r['type']=='MonoBehaviour':
        d=r.get('data',{});name=gos.get(d.get('m_GameObject',{}).get('m_PathID'))
        if name=='ArmySprite':print(json.dumps({'id':r['path_id'],'path':go_path(d['m_GameObject']['m_PathID']),'script':trees.get(d['m_Script']['m_PathID']),'data':d,'error':r.get('parse_error')},ensure_ascii=False))
print(json.dumps({'output':str(out),'objects':len(objects),'rows':len(rows)}))
