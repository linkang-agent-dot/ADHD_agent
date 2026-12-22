"""Prepare two proven-static world prefabs with original TRS/Mesh/UV/material texture."""
import json,sys,hashlib,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
ART=ROOT/'美术资产/主城皮肤_批次_20261119/LastWar'
proof=json.loads((BASE/'root_download_17001_17002_17003_17004_dependencies.json').read_text(encoding='utf-8'))
loaded={};cabmap={}
for r in proof['receipts']:
    assert r['accepted'];p=Path(r['path']);e=UnityPy.load(p.read_bytes());loaded[p.name]=e
    for o in e.objects:cabmap[o.assets_file.name.lower()]=(p.name,o.assets_file)
def resolve(owner,p):
    if p['m_FileID']==0:return owner.assets_file.objects[p['m_PathID']]
    cab=owner.assets_file.externals[p['m_FileID']-1].path.rsplit('/',1)[-1].lower()
    return cabmap[cab][1].objects[p['m_PathID']]
batch=json.loads((ART/'DLC原根判定/batch_0_348.json').read_text(encoding='utf-8'))
material_proof=json.loads((ART/'四款静态候选_原材质.json').read_text(encoding='utf-8'))
for r in batch['records']:
    if r['id'] not in ['17001','17002']:continue
    mp=next(x for x in material_proof['records'] if x['id']==r['id'])
    assert all(m['programs']>0 and not m['time_lines'] and dict(m['properties']['m_Floats']).get('_GPUSkin')==0 for m in mp['materials'])
    folder=BASE/'static_cities'/r['id'];folder.mkdir(parents=True,exist_ok=True)
    e=loaded[Path(r['source']['path']).name];sf=next(o.assets_file for o in e.objects if o.path_id==int(r['root_path_id']))
    trs={o.path_id:o.read_typetree() for o in sf.objects.values() if o.type.name=='Transform'}
    todo=[next(pid for pid,t in trs.items() if t['m_GameObject']['m_PathID']==int(r['root_path_id']))];nodes=[];parts=[]
    while todo:
        pid=todo.pop();tr=trs[pid];go=sf.objects[tr['m_GameObject']['m_PathID']].read_typetree()
        nodes.append({'id':str(pid),'parent':str(tr['m_Father']['m_PathID']),'name':go['m_Name'],'position':tr['m_LocalPosition'],'rotation':tr['m_LocalRotation'],'scale':tr['m_LocalScale'],'active':go['m_IsActive']})
        components=[sf.objects[p.get('component',p)['m_PathID']] for p in go['m_Component']]
        renderer=next((o for o in components if o.type.name=='MeshRenderer'),None)
        if renderer:
            rd=renderer.read_typetree();mf=next(o for o in components if o.type.name=='MeshFilter');mesh=resolve(mf,mf.read_typetree()['m_Mesh']);mh=MeshHandler(mesh.read());mh.process()
            assert len(rd['m_Materials'])==len(mh.get_triangles())==1
            material=resolve(renderer,rd['m_Materials'][0]);mt=material.read_typetree();props=mt['m_SavedProperties'];texenvs=dict(props['m_TexEnvs']);slot=next(k for k in ['_MainTex','_BaseMap'] if k in texenvs and texenvs[k]['m_Texture']['m_PathID'])
            tex=resolve(material,texenvs[slot]['m_Texture']);texture=folder/'original_texture.png';tex.read().image.save(texture)
            parts.append({'node':str(pid),'vertices':mh.m_Vertices,'normals':mh.m_Normals,'uv':mh.m_UV0,'triangles':mh.get_triangles()[0],
                'texture':str(texture),'texture_sha256':hashlib.sha256(texture.read_bytes()).hexdigest(),'texture_path_id':str(tex.path_id),'mesh_path_id':str(mesh.path_id),
                'material_path_id':str(material.path_id),'material_name':mt['m_Name'],'properties':props,'texture_st':texenvs[slot]})
        todo.extend(p['m_PathID'] for p in tr['m_Children'])
    assert len(parts)==1 and sum(len(p['vertices']) for p in parts)>=3
    result={'record':r,'static_shader_proof':mp,'nodes':nodes,'parts':parts,'display_scope':'Original world geometry/TRS/UV/base texture in clean orthographic preview; original runtime lighting/shadow shader equivalence not claimed'}
    (folder/'source.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'id':r['id'],'vertices':parts[0]['vertices'][:8],'uv':parts[0]['uv'][:8],'triangles':len(parts[0]['triangles']),'source':str(folder/'source.json')},ensure_ascii=False))
