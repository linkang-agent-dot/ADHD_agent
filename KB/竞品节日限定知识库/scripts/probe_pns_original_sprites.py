import csv,json,sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
base=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\puzzles_and_survival')
p=base/'march_motion/source/06334a6549b757b488b651838c2c5d0e.assetbundles'
raw=p.read_bytes();env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
sprites={}
for o in env.objects:
    if o.type.name=='Sprite':
        d=o.read_typetree();sprites[d['m_Name']]=(o,d)
print(json.dumps({'sprites':len(sprites),'walk_prefixes':dict(Counter(n.split('_walk')[0] for n in sprites if '_walk_' in n))},ensure_ascii=False))
images=json.loads((base/'art_index/images.json').read_text(encoding='utf-8'))
print(json.dumps({'shadow_sprites':[r for r in images if r.get('name') in ['shadow','shadow.png']]},ensure_ascii=False))
for name in ['bubing_walk_3_0','bubing1_walk_3_0']:
    if name in sprites:
        o,d=sprites[name];print(json.dumps({'name':name,'id':str(o.path_id),'sprite':{k:d.get(k) for k in ['m_Rect','m_Offset','m_Border','m_PixelsToUnits','m_Pivot','m_Extrude','m_IsPolygon']},'rd_keys':list(d['m_RD'])},ensure_ascii=False))
with (base/'tables/marchmodel.csv').open(encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
        if r['id']=='1':print(json.dumps({'MarchModel_1':r},ensure_ascii=False))
prefab=base/'march_motion/source/e9c0796d171e5e240a5d75b86e0e545b.assetbundles'
b=prefab.read_bytes();e=UnityPy.load(b[8:] if b.startswith(b'UnityRawUnityFS\0') else b)
objects={o.path_id:o for o in e.objects}
for o in e.objects:
    if o.type.name=='GameObject':
        d=o.read_typetree()
        if 'shadow' not in d['m_Name'].lower():continue
        details=[]
        for c in d['m_Component']:
            ptr=c.get('component',c)
            if ptr['m_FileID']==0 and ptr['m_PathID'] in objects:
                obj=objects[ptr['m_PathID']]
                if obj.type.name=='SpriteRenderer':
                    t=obj.read_typetree();details.append({k:t.get(k) for k in ['m_Sprite','m_Color','m_Materials','m_FlipX','m_FlipY']})
        print(json.dumps({'shadow_go':d['m_Name'],'components':details},ensure_ascii=False))
