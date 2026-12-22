"""List original null material slots under the exact configured root; no acceptance inference."""
import argparse,hashlib,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',required=True);args=ap.parse_args();root=Path(__file__).resolve().parent.parent;base=Path('D:/gamelab_cache/last_war/city_dlc_20261119');read=lambda p:json.loads(p.read_text(encoding='utf-8'))
mapping=read(base/'city_root_dlc_map.json');index=mapping['bundle_index']
for sid in args.ids:
    audit=read(root/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定'/(sid+'.json'));record=next(r for r in mapping['records'] if r['id']==sid);todo=[b['id'] for b in record['bundles']];seen=set()
    while todo:
        bid=todo.pop()
        if bid in seen:continue
        seen.add(bid);todo.extend(index[str(bid)]['dependencies'])
    files=[base/'original_cdn'/index[str(bid)]['name'] for bid in seen];assert all(p.is_file() for p in files)
    env=UnityPy.load(*[str(p) for p in files]);assets={o.assets_file.name.casefold():o.assets_file for o in env.objects}
    def resolve(origin,ptr):
        if not ptr['m_PathID']:return None
        af=origin.assets_file
        if ptr['m_FileID']:af=assets[af.externals[ptr['m_FileID']-1].path.replace('\\','/').split('/')[-1].casefold()]
        return af.objects[ptr['m_PathID']]
    configured=next(o for o in env.objects if str(o.path_id)==audit['root_path_id'] and o.type.name=='GameObject');todo=[(configured,[])];rows=[]
    while todo:
        go,path=todo.pop();gt=go.read_typetree();components=[resolve(go,c.get('component',c)) for c in gt['m_Component']]
        for component in components:
            tree=component.read_typetree()
            if component.type.name=='Transform':
                for i,ptr in enumerate(tree['m_Children']):child=resolve(component,ptr);todo.append((resolve(child,child.read_typetree()['m_GameObject']),path+[i]))
            if not component.type.name.endswith('Renderer') or not any(not p['m_PathID'] for p in tree.get('m_Materials',[])):continue
            row={'path':path,'name':gt['m_Name'],'source_enabled':tree['m_Enabled'],'source_active_self':gt['m_IsActive'],'rendererType':component.type.name,'sourceRendererPathId':str(component.path_id),'slots':len(tree['m_Materials']),'nullSlots':[i for i,p in enumerate(tree['m_Materials']) if not p['m_PathID']],'source_materials':tree['m_Materials']}
            for other in components:
                data=other.read_typetree()
                if other.type.name=='MeshFilter':
                    mesh=resolve(other,data['m_Mesh']);mt=mesh.read_typetree();row['source_mesh']={'name':mt['m_Name'],'path_id':str(mesh.path_id),'submeshes':mt['m_SubMeshes']}
                if other.type.name=='ParticleSystem':row['source_particles']={k:data[k] for k in ['lengthInSec','looping','playOnAwake','InitialModule','EmissionModule','TrailModule']}
            rows.append(row)
    out=base/'night'/(sid+'_original_unassigned_materials.json');assert not out.exists();value={'id':sid,'source':audit['source'],'root_path_id':audit['root_path_id'],'records':rows,'qualified':False,'scope':'Exact original null slots. Diagnostic capture must retain them; no replacement, disabling, or automatic G5 exception.'};out.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'id':sid,'proof':str(out),'records':[{k:v for k,v in r.items() if k not in ['source_particles','source_mesh']} for r in rows]},ensure_ascii=False))
