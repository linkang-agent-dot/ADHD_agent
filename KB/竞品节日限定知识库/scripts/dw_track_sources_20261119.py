"""Extract two exact omitted original tread meshes/materials/UV programs for r2 candidates."""
import hashlib,json,shutil,sys
from pathlib import Path
from dw_single_rig_batch_20261119 import CACHE,ROOT,OUT,read_json,write_json,load_bundle
from collect_eight_game_assets import get
from UnityPy.helpers.MeshHelper import MeshHandler
from UnityPy.export.ShaderConverter import export_shader
TARGETS={'WorldTroopSkin_Fish':'A_Vehicle_diaoyuche_02_lvdai','WorldTroopSkin_PiJiuJie':'A_Vehicle_pijiuche_01_lvdai'}
index=CACHE/'dark_war_survival/march_motion/original_index';cabmap=read_json(index/'cab_to_bundle.json');meta=read_json(index/'bundles_meta.json')
inventory=read_json(OUT/'inventory.json');rootbundle=read_json(CACHE/'march_prefab_original_components.json')['bundle'];rootcab=next(k for k,v in cabmap.items() if v==rootbundle)
listing=read_json(CACHE/'dark_war_survival/march_motion/raw_prefab_directory.json');urls={r['name']:r['url'] for r in listing['items'] if not r['dir']}
old={f['bundle']:f['path'] for f in read_json(ROOT/'美术资产/DarkWar_原资源播放链/原资源播放清单.json')['files']};loaded={}
def cab_load(cab):
    if cab not in loaded:
        bundle=cabmap[cab];candidates=([Path(old[bundle])] if bundle in old else [])+[CACHE/'dark_war_survival/march_motion/raw_source'/Path(bundle).name,OUT/'source'/Path(bundle).name]
        path=next((p for p in candidates if p.is_file()),None)
        if path is None:
            assert shutil.disk_usage('D:/').free>5*2**30 and meta[bundle]['size']<=4*2**20
            path=get('dark_war_survival','download','march_motion/batch_20261119_single_rig/source/'+Path(bundle).name,parse=False,url=urls[Path(bundle).name],max_bytes=4*2**20)
        env,objects=load_bundle(path);af=next(iter(objects.values())).assets_file
        loaded[cab]={'env':env,'objects':objects,'externals':[str(e.path).rsplit('/',1)[-1].lower() for e in af.externals],'path':str(path),'bundle':bundle,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    return loaded[cab]
def resolve(cab,ptr):
    src=cab_load(cab);target=cab if not ptr['m_FileID'] else src['externals'][ptr['m_FileID']-1];source=cab_load(target)
    return target,source,source['objects'][int(ptr['m_PathID'])]
root=cab_load(rootcab);objects=root['objects'];audits={r['model']:r for r in read_json(OUT/'visible_parts_audit.json')['rows']}
for model,name in TARGETS.items():
    folder=OUT/'track_r2'/model;folder.mkdir(parents=True,exist_ok=True)
    record=next(r for r in read_json(OUT/'prepared.json')['records'] if r['model']==model)
    omitted=next(o for o in audits[model]['omissions'] if o['name']==name);assert len(omitted['source_nodes'])==1
    node=omitted['source_nodes'][0];renderer_id=omitted['renderer'].rsplit(':',1)[-1];renderer=objects[int(renderer_id)].read_typetree()
    mcab,msource,mobj=resolve(rootcab,renderer['m_Mesh']);mesh=mobj.read();handler=MeshHandler(mesh);handler.process()
    material_ptr=renderer['m_Materials'][0];matcab,matsource,matobj=resolve(rootcab,material_ptr);mat=matobj.read_typetree();props=mat['m_SavedProperties']
    texenv=dict(props['m_TexEnvs']);texprop=texenv.get('_Main_Tex') or texenv.get('_MainTex');assert texprop and texprop['m_Texture']['m_PathID']
    tcab,tsource,texobj=resolve(matcab,texprop['m_Texture']);image=texobj.read().image;png=folder/'original_track_texture.png';image.save(png)
    shader_meta={}
    try:
        scab,ssource,shader=resolve(matcab,mat['m_Shader']);tree=shader.read_typetree();shader_meta={'id':str(shader.path_id),'name':tree.get('m_ParsedForm',{}).get('m_Name'),'source':{k:ssource[k] for k in ['path','bundle','sha256']}}
        text=export_shader(shader.read());shader_file=folder/'original_shader_export.txt'
        assert len(text.encode('utf-8'))<4*2**20,'Shader export above4MiB, keep original bundle and metadata only'
        shader_file.write_text(text,encoding='utf-8');shader_meta.update(export=str(shader_file),export_sha256=hashlib.sha256(shader_file.read_bytes()).hexdigest())
    except Exception as error:shader_meta['export_error']=str(error)
    avatar_bundle=record['source_avatar_bundle'];ac=next(k for k,v in cabmap.items() if v==avatar_bundle);avatar=cab_load(ac)['objects'][int(record['source_avatar_id'])].read_typetree()
    bindposes=mobj.read_typetree()['m_BindPose']
    result={'model':model,'name':record['name'],'source_node':node,'renderer':renderer,'source_mesh_id':str(mobj.path_id),'mesh_name':mesh.m_Name,'mesh_source':{k:msource[k] for k in ['path','bundle','sha256']},'vertices':handler.m_Vertices,'normals':handler.m_Normals,'uv0':handler.m_UV0,'triangles':[tri for group in handler.get_triangles() for tri in group],'bone_indices':handler.m_BoneIndices,'bone_weights':handler.m_BoneWeights,'bone_name_hashes':mesh.m_BoneNameHashes,'bindposes':bindposes,'avatar_tos':avatar['m_TOS'],'material':mat,'material_source':{k:matsource[k] for k in ['path','bundle','sha256']},'shader':shader_meta,'texture':{'path':str(png),'sha256':hashlib.sha256(png.read_bytes()).hexdigest(),'original_id':str(texobj.path_id),'source':{k:tsource[k] for k in ['path','bundle','sha256']}}}
    result['vertex_colors']=handler.m_Colors
    tt=texobj.read_typetree();settings=tt.get('m_TextureSettings',{})
    result['texture']['wrap_u']=settings.get('m_WrapU');result['texture']['wrap_v']=settings.get('m_WrapV');result['texture']['original_texture_settings']=settings
    write_json(folder/'source.json',result)
    print(json.dumps({'model':model,'vertices':len(handler.m_Vertices),'uv':len(handler.m_UV0 or []),'bones':len(mesh.m_BoneNameHashes),'weights':bool(handler.m_BoneWeights),'shader':shader_meta,'source':str(folder/'source.json')},ensure_ascii=False),flush=True)
