"""Source initial visibility / omitted-renderer audit, not a claim about runtime toggle state."""
import hashlib,json,shutil,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dw_single_rig_batch_20261119 import CACHE,ROOT,OUT,read_json,write_json,load_bundle
from collect_eight_game_assets import get
index=CACHE/'dark_war_survival/march_motion/original_index';cabmap=read_json(index/'cab_to_bundle.json');meta=read_json(index/'bundles_meta.json')
inventory=read_json(OUT/'inventory.json');rootbundle=read_json(CACHE/'march_prefab_original_components.json')['bundle'];rootcab=next(k for k,v in cabmap.items() if v==rootbundle)
listing=read_json(CACHE/'dark_war_survival/march_motion/raw_prefab_directory.json');urls={r['name']:r['url'] for r in listing['items'] if not r['dir']}
old={f['bundle']:f['path'] for f in read_json(ROOT/'美术资产/DarkWar_原资源播放链/原资源播放清单.json')['files']};loaded={}
def cab_load(cab):
    if cab not in loaded:
        bundle=cabmap[cab];candidates=[Path(old[bundle])] if bundle in old else []
        candidates += [CACHE/'dark_war_survival/march_motion/raw_source'/Path(bundle).name,OUT/'source'/Path(bundle).name]
        path=next((p for p in candidates if p.is_file()),None)
        if path is None:
            assert shutil.disk_usage('D:/').free>5*2**30 and meta[bundle]['size']<=4*2**20
            path=get('dark_war_survival','download','march_motion/batch_20261119_single_rig/source/'+Path(bundle).name,parse=False,url=urls[Path(bundle).name],max_bytes=4*2**20)
        env,objects=load_bundle(path);af=next(iter(objects.values())).assets_file
        loaded[cab]={'env':env,'objects':objects,'externals':[str(e.path).rsplit('/',1)[-1].lower() for e in af.externals],'path':str(path),'bundle':bundle,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    return loaded[cab]
def resolve(cab,ptr):
    src=cab_load(cab);target=cab if not ptr['m_FileID'] else src['externals'][ptr['m_FileID']-1]
    source=cab_load(target);return target,source,source['objects'][int(ptr['m_PathID'])]
root=cab_load(rootcab);objects=root['objects'];rows=[]
for record in read_json(OUT/'prepared.json')['records']:
    row=next(r for r in inventory['rows'] if r['model']==record['model']);queue=[(int(row['root_id']),'',True)];nodes=[];seen=set()
    while queue:
        gid,parent,parent_active=queue.pop(0)
        if gid in seen:continue
        seen.add(gid);go=objects[gid].read_typetree();path=(parent+'/'+go['m_Name']).lstrip('/');active=parent_active and bool(go['m_IsActive'])
        node={'path':path,'name':go['m_Name'],'activeSelf':go['m_IsActive'],'source_initial_active_hierarchy':active,'renderers':[],'particles':[],'legacy_animations':[]}
        for ref in go['m_Component']:
            ptr=ref.get('component',ref)
            if ptr['m_FileID'] or not ptr['m_PathID']:continue
            obj=objects[int(ptr['m_PathID'])];kind=obj.type.name
            if kind not in ['Transform','RectTransform','MeshRenderer','SkinnedMeshRenderer','ParticleSystem','ParticleSystemRenderer','Animation']:continue
            try:t=obj.read_typetree()
            except Exception as error:node.setdefault('source_parse_errors',[]).append({'id':str(obj.path_id),'type':kind,'error':str(error)});continue
            if kind in ['Transform','RectTransform']:
                node['localScale']=t['m_LocalScale']
                if all(abs(t['m_LocalScale'][k])<1e-8 for k in 'xyz'):node['source_initial_active_hierarchy']=active=False
                for child in t['m_Children']:
                    if child['m_FileID']==0 and child['m_PathID'] in objects:queue.append((objects[child['m_PathID']].read_typetree()['m_GameObject']['m_PathID'],path,active))
            if kind=='ParticleSystem':node['particles'].append({'id':str(obj.path_id),'playOnAwake':t.get('playOnAwake'),'looping':t.get('looping'),'lengthInSec':t.get('lengthInSec'),'emission_enabled':t.get('EmissionModule',{}).get('enabled')})
            if kind=='Animation':node['legacy_animations'].append({'id':str(obj.path_id),'playAutomatically':t.get('m_PlayAutomatically'),'clip':t.get('m_Animation'),'clips':t.get('m_Animations')})
            if kind in ['MeshRenderer','SkinnedMeshRenderer','ParticleSystemRenderer']:
                item={'id':str(obj.path_id),'type':kind,'enabled':t.get('m_Enabled'),'materials':t.get('m_Materials',[]),'mesh':t.get('m_Mesh')}
                if 'lvdai' in go['m_Name'].lower() or 'aixinche' in go['m_Name'].lower():
                    material_rows=[]
                    for m in t.get('m_Materials',[]):
                        if not m['m_PathID']:continue
                        try:
                            mcab,msource,mobj=resolve(rootcab,m);mat=mobj.read_typetree();saved=mat.get('m_SavedProperties',{})
                            material_rows.append({'id':str(mobj.path_id),'name':mat.get('m_Name'),'source':{k:msource[k] for k in ['path','bundle','sha256']},'shader':mat.get('m_Shader'),'keywords':mat.get('m_ShaderKeywords'),'floats':saved.get('m_Floats'),'colors':saved.get('m_Colors'),'textures':saved.get('m_TexEnvs')})
                        except Exception as error:material_rows.append({'pointer':m,'error':str(error)})
                    item['exact_materials']=material_rows
                node['renderers'].append(item)
        if node['particles'] or node['legacy_animations'] or node['renderers']:nodes.append(node)
    omissions=[]
    for omitted in record['source_report_omitted_renderers']:
        name=omitted.get('name','');low=name.lower();renderer_id=str(omitted.get('renderer','')).rsplit(':',1)[-1]
        exact=[n for n in nodes if any(r['id']==renderer_id for r in n['renderers'])]
        matched=exact or [n for n in nodes if n['name']==name]
        category='generic_shadow_or_selection' if low in ['shadow','dibiao','selectobj','icon'] else 'movement_host_track' if low.startswith(('cheyin','carimg')) else 'subject_or_effect_needs_review'
        omissions.append({**omitted,'category_hint_from_name_only':category,'source_nodes':matched})
    samples=read_json(OUT/'models'/record['model']/'original_walk_samples.json');translations=[]
    for path,rest in samples['rest'].items():
        points=[f['pose'][path]['t'] for f in samples['frames'] if path in f['pose'] and 't' in f['pose'][path]]
        if points:
            span=[max(v[k] for v in points)-min(v[k] for v in points) for k in range(3)]
            if max(span)>1e-6:translations.append({'path':path,'span_xyz':span})
    rows.append({'key':record['key'],'name':record['name'],'model':record['model'],'source_particle_total':sum(len(n['particles']) for n in nodes),'initial_active_particle_nodes':[n for n in nodes if n['particles'] and n['source_initial_active_hierarchy']],'source_nodes':nodes,'omissions':omissions,'animated_translation_ranges':sorted(translations,key=lambda r:max(r['span_xyz']),reverse=True),'scope':'Source prefab initial active hierarchy/playOnAwake; runtime toggles not inferred. Export report omission is not automatically absence of all subject geometry; inspect rendered mesh list and source material separately.'})
    write_json(OUT/'visible_parts_audit.json',{'rows':rows,'source_bundle':inventory['source_bundle'],'source_sha256':inventory['source_bundle_sha256']});print(record['name'],len(omissions),'omitted',flush=True)
print(OUT/'visible_parts_audit.json')
