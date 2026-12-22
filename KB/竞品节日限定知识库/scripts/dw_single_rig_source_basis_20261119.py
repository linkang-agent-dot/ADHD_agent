import json,struct,sys
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
BASE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_single_rig')
d=json.loads((BASE/'inventory.json').read_text(encoding='utf-8'));raw=Path(d['source_bundle']).read_bytes();env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw);objects={o.path_id:o for o in env.objects}
def transform_of(gid):
    go=objects[int(gid)].read_typetree()
    for ref in go['m_Component']:
        ptr=ref.get('component',ref);o=objects.get(int(ptr['m_PathID']))
        if ptr['m_FileID']==0 and o and o.type.name=='Transform':return o.read_typetree()
    raise ValueError(gid)
rows=[]
for row in d['rows']:
    p=BASE/'models'/row['model']/(row['model']+'.glb')
    if not p.is_file():continue
    b=p.read_bytes();g=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]]);joints=g['skins'][0]['joints'];parents={c:i for i,n in enumerate(g['nodes']) for c in n.get('children',[])}
    top=[j for j in joints if parents.get(j) not in joints];samples=json.loads((p.parent/'original_walk_samples.json').read_text(encoding='utf-8'))
    animators=[m for m in row['motion_components'] if m['type']=='Animator'];chains=[]
    for actor in animators:
        t=transform_of(actor['data']['m_GameObject']['m_PathID']);chain=[]
        while True:
            go=objects[t['m_GameObject']['m_PathID']].read_typetree();chain.append({'name':go['m_Name'],'t':t['m_LocalPosition'],'q':t['m_LocalRotation'],'s':t['m_LocalScale']})
            father=t['m_Father']
            if not father['m_PathID']:break
            t=objects[father['m_PathID']].read_typetree()
        chains.append({'animator':actor['game_object'],'applyRootMotion':actor['data'].get('m_ApplyRootMotion'),'chain':list(reversed(chain))})
    tops=[]
    for j in top:
        name=g['nodes'][j]['name'];path=next((p for p in samples['rest'] if p.rsplit('/',1)[-1]==name),None)
        tops.append({'node':g['nodes'][j],'path':path,'rest':samples['rest'].get(path),'frame0':samples['frames'][0]['pose'].get(path)})
    rows.append({'model':row['model'],'actors':chains,'top_joints':tops,'gltf_scene_roots':[g['nodes'][j] for j in g['scenes'][0]['nodes']]})
(BASE/'basis_probe/source_basis.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([r for r in rows if r['model'] in ['WorldTroopSkin_Dva02','WorldTroopSkin_GanEnJie','WorldTroopSkin_huojianche01']],ensure_ascii=False)[:7000])
