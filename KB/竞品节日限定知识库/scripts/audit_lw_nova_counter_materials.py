"""Trace each retained Nova counter's first original material and shader, read-only."""
import argparse,hashlib,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1'
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',required=True);args=ap.parse_args()
base=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
mapping=json.loads((base/'city_root_dlc_map.json').read_text(encoding='utf-8'));index=mapping['bundle_index']
for sid in args.ids:
    record=next(r for r in mapping['records'] if r['id']==sid)
    todo=[b['id'] for b in record['bundles']];seen=set()
    while todo:
        bid=todo.pop()
        if bid in seen:continue
        seen.add(bid);todo.extend(index[str(bid)]['dependencies'])
    files=[base/'original_cdn'/index[str(bid)]['name'] for bid in sorted(seen)]
    missing=[str(p) for p in files if not p.is_file()]
    env=UnityPy.load(*[str(p) for p in files if p.is_file()])
    assets={o.assets_file.name.casefold():o.assets_file for o in env.objects}
    def resolve(origin,ptr):
        if not ptr['m_PathID']:return None
        af=origin.assets_file
        if ptr['m_FileID']:
            name=af.externals[ptr['m_FileID']-1].path.replace('\\','/').split('/')[-1].casefold()
            af=assets[name]
        return af.objects[ptr['m_PathID']]
    roots=[]
    for obj in env.objects:
        if obj.type.name!='AssetBundle':continue
        for name,item in obj.read_typetree()['m_Container']:
            if name.lower()==record['manifest_paths'][0].lower():roots.append(resolve(obj,item['asset']))
    assert len(roots)==1,(sid,len(roots))
    root=roots[0];root_file=root.assets_file;gos=set();todo=[root]
    while todo:
        go=todo.pop();gos.add(go.path_id)
        for cp in go.read_typetree()['m_Component']:
            component=resolve(go,cp.get('component',cp))
            if component.type.name!='Transform':continue
            for ptr in component.read_typetree()['m_Children']:
                child=resolve(component,ptr);todo.append(resolve(child,child.read_typetree()['m_GameObject']))
    apply_shaders=[]
    for obj in env.objects:
        if obj.type.name!='Shader':continue
        tree=obj.read_typetree();name=tree.get('m_ParsedForm',{}).get('m_Name') or tree.get('m_Name')
        if name=='Hidden/Nova/Particles/ApplyDistortion':apply_shaders.append({'name':name,'path_id':str(obj.path_id),'asset_file':obj.assets_file.name})
    rows=[]
    for obj in env.objects:
        if obj.type.name!='MonoBehaviour' or obj.assets_file is not root_file:continue
        tree=obj.read_typetree()
        if tree['m_GameObject']['m_PathID'] not in gos:continue
        try:
            script=resolve(obj,tree['m_Script'])
            if script is None or script.read_typetree()['m_ClassName']!='NovaDistortionCounter':continue
            go=resolve(obj,tree['m_GameObject']);gt=go.read_typetree()
            renderers=[]
            for cp in gt['m_Component']:
                component=resolve(go,cp.get('component',cp))
                if component.type.name not in ['MeshRenderer','SkinnedMeshRenderer','ParticleSystemRenderer','TrailRenderer','LineRenderer']:continue
                rt=component.read_typetree();mats=rt.get('m_Materials',[])
                material=resolve(component,mats[0]) if mats else None
                mt=material.read_typetree() if material else None
                shader=resolve(material,mt['m_Shader']) if material else None
                st=shader.read_typetree() if shader else None
                name=(st.get('m_ParsedForm',{}).get('m_Name') or st.get('m_Name')) if st else None
                renderers.append({'type':component.type.name,'enabled':rt.get('m_Enabled'),'material':mt.get('m_Name') if mt else None,'shader':name,'uses_original_nova_distortion':name=='Nova/Particles/Distortion'})
            rows.append({'gameobject':gt['m_Name'],'gameobject_active_self':gt['m_IsActive'],'counter_enabled':tree.get('m_Enabled'),'source_asset_file':obj.assets_file.name,'counter_path_id':str(obj.path_id),'renderers':renderers})
        except (KeyError,IndexError,AttributeError) as exc:
            rows.append({'counter_path_id':str(obj.path_id),'unresolved':str(exc)})
    target=base/'night'/(sid+'_nova_counter_material_audit.json')
    value={'id':sid,'missing_dependencies':missing,'records':rows,'original_apply_shaders':apply_shaders,'scope':'Counters attached under the exact configured root only. Source activeSelf is not runtime activeInHierarchy. Distortion requires the original UV/apply passes; Counter alone is insufficient.'}
    target.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'id':sid,'output':str(target),'counter_objects':len(rows),'distortion_renderers':sum(r.get('uses_original_nova_distortion',False) for row in rows for r in row.get('renderers',[])),'unresolved':sum('unresolved' in r for r in rows),'missing_dependencies':len(missing)},ensure_ascii=False),flush=True)
