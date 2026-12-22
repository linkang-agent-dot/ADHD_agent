"""Cache-only source Mesh/UV/Animation route probe; never downloads or renders."""
import hashlib,json,sys,zipfile
from pathlib import Path
from dw_single_rig_batch_20261119 import CACHE,ROOT,OUT,read_json,write_json,load_bundle
from UnityPy.helpers.MeshHelper import MeshHandler
MAIN=OUT/'four_transform/fx_cpu_20261119';EXTRA='--extra-ai' in sys.argv;DEST=MAIN/'twentieth_ai' if EXTRA else MAIN;inventory=read_json(OUT/'inventory.json');cabmap=read_json(CACHE/'dark_war_survival/march_motion/original_index/cab_to_bundle.json');old={f['bundle']:f['path'] for f in read_json(ROOT/'美术资产/DarkWar_原资源播放链/原资源播放清单.json')['files']};loaded={};apk_path=Path(r'D:\gamelab_cache\_awm\20261117\darkwar_smoke\input\install_time_pack.apk')
def cached(cab):
    if cab not in loaded:
        bundle=cabmap[cab];name=Path(bundle).name;candidates=([Path(old[bundle])] if bundle in old else [])+[MAIN/'source'/name,OUT/'source'/name,CACHE/'dark_war_survival/march_motion/raw_source'/name,Path(r'D:\gamelab_cache\dw_native_20261117\bundles')/name];path=next((p for p in candidates if p.is_file()),None)
        if path is None:
            if not EXTRA:raise FileNotFoundError('Not cached; no fetch: '+bundle)
            assert read_json(MAIN/'necessary_source_receipt.json')['apk_world_matches_exact_source_payload']
            with zipfile.ZipFile(apk_path) as z:
                matches=[n for n in z.infolist() if Path(n.filename).name==name];assert len(matches)==1 and matches[0].file_size<=4*2**20,'Original exact APK bundle absent or exceeds4MiB';raw=z.read(matches[0])
            import UnityPy
            env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw);objects={o.path_id:o for o in env.objects};source={'path':str(apk_path),'apk_member':matches[0].filename,'bytes':len(raw),'bundle':bundle,'sha256':hashlib.sha256(raw).hexdigest(),'materialized_to_disk':False}
        else:env,objects=load_bundle(path);source={'path':str(path),'bundle':bundle,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
        af=next(iter(objects.values())).assets_file;loaded[cab]={'env':env,'objects':objects,'externals':[str(e.path).rsplit('/',1)[-1].lower() for e in af.externals],'source':source}
    return loaded[cab]
def resolve(cab,ptr):
    src=cached(cab);target=cab if not ptr['m_FileID'] else src['externals'][ptr['m_FileID']-1];s=cached(target);return target,s,s['objects'][int(ptr['m_PathID'])]
rootcab=read_json(CACHE/'march_prefab_original_components.json')['cab'];root=cached(rootcab);objects=root['objects'];audit={'rows':[r for r in read_json(OUT/'visible_parts_audit.json')['rows'] if r['model']=='WorldTroopSkin_VehicleAiXinChe']} if EXTRA else read_json(OUT/'four_transform/visible_parts_audit.json');rows=[]
for row in audit['rows']:
    selected=[n for o in row['omissions'] if o['category_hint_from_name_only']=='subject_or_effect_needs_review' for n in o['source_nodes']];result={'model':row['model'],'name':row['name'],'routes':[]}
    for node in selected:
        item={'path':node['path'],'name':node['name'],'active':node['source_initial_active_hierarchy'],'renderer_id':node['renderers'][0]['id']}
        try:
            renderer=objects[int(item['renderer_id'])].read_typetree();goid=renderer['m_GameObject']['m_PathID'];go=objects[goid].read_typetree();comps=[];transform=None;filter_=None
            for ref in go['m_Component']:
                ptr=ref.get('component',ref);o=objects[int(ptr['m_PathID'])];comps.append({'id':str(o.path_id),'type':o.type.name})
                if o.type.name=='Transform':transform=o.read_typetree()
                if o.type.name=='MeshFilter':filter_=o.read_typetree()
            item['source_components']=comps;item['renderer']=renderer;item['transform']=transform
            item['ancestor_chain']=[];t=transform
            while t:
                g=objects[t['m_GameObject']['m_PathID']].read_typetree();cs=[]
                for ref in g['m_Component']:
                    p=ref.get('component',ref);o=objects[int(p['m_PathID'])];r={'id':str(o.path_id),'type':o.type.name}
                    if o.type.name in ['Animation','ParticleSystem']:
                        tree=o.read_typetree()
                        if o.type.name=='Animation':r['data']=tree
                        else:r['flags']={k:tree.get(k) for k in ['playOnAwake','looping','lengthInSec','simulationSpeed','useUnscaledTime']}
                    cs.append(r)
                item['ancestor_chain'].append({'name':g['m_Name'],'activeSelf':g['m_IsActive'],'t':t['m_LocalPosition'],'q':t['m_LocalRotation'],'s':t['m_LocalScale'],'components':cs});father=t['m_Father'];t=objects[int(father['m_PathID'])].read_typetree() if father['m_PathID'] else None
            if filter_ and filter_['m_Mesh']['m_PathID']:
                mc,ms,mo=resolve(rootcab,filter_['m_Mesh']);mesh=mo.read();h=MeshHandler(mesh);h.process();item['mesh']={'id':str(mo.path_id),'name':mesh.m_Name,'source':ms['source'],'vertices':h.m_Vertices,'uv0':h.m_UV0,'triangles':[tri for group in h.get_triangles() for tri in group],'normals':h.m_Normals,'colors':h.m_Colors}
            item['materials']=[]
            for p in renderer['m_Materials']:
                c,s,o=resolve(rootcab,p);mat=o.read_typetree();r={'id':str(o.path_id),'source':s['source'],'data':mat,'texture_sources':[]}
                for key,value in mat['m_SavedProperties']['m_TexEnvs']:
                    if not value['m_Texture']['m_PathID']:continue
                    try:
                        tc,ts,to=resolve(c,value['m_Texture']);tt=to.read_typetree();r['texture_sources'].append({'property':key,'id':str(to.path_id),'name':tt.get('m_Name'),'source':ts['source'],'width':tt.get('m_Width'),'height':tt.get('m_Height'),'color_space':tt.get('m_ColorSpace'),'texture_settings':tt.get('m_TextureSettings')})
                    except Exception as error:r['texture_sources'].append({'property':key,'gap':str(error)})
                try:
                    sc,ss,so=resolve(c,mat['m_Shader']);st=so.read_typetree();r['shader']={'id':str(so.path_id),'name':st.get('m_ParsedForm',{}).get('m_Name'),'source':ss['source']}
                except Exception as error:r['shader']={'gap':str(error)}
                item['materials'].append(r)
        except Exception as error:item['gap']=str(error)
        result['routes'].append(item)
    rows.append(result)
write_json(DEST/'source_routes.json',{'rows':rows,'scope':'Read-only original cached source; no downloads, no textures decoded, no rendering; existing frozen files untouched.'})
brief=[]
for r in rows:
    rr=[]
    for n in r['routes']:
        rr.append({'name':n['name'],'gap':n.get('gap'),'mesh_vertices':len(n.get('mesh',{}).get('vertices',[])),'ancestor_animations':[x for a in n.get('ancestor_chain',[]) for x in a['components'] if x['type']=='Animation'],'ancestor_PS':[a['name'] for a in n.get('ancestor_chain',[]) if any(x['type']=='ParticleSystem' for x in a['components'])],'materials':[{'name':m['data'].get('m_Name'),'floats':m['data']['m_SavedProperties']['m_Floats'],'colors':m['data']['m_SavedProperties']['m_Colors'],'shader':m.get('shader'),'textures':m['texture_sources']} for m in n.get('materials',[])]})
    brief.append({'name':r['name'],'routes':rr})
write_json(DEST/'brief.json',{'rows':brief});print(json.dumps([{'name':r['name'],'parts':[{'name':n['name'],'gap':n.get('gap'),'vertices':n.get('mesh_vertices'),'missing_textures':sum(bool(t.get('gap')) for m in n.get('materials',[]) for t in m['textures'])} for n in r['routes']]} for r in brief],ensure_ascii=False))
