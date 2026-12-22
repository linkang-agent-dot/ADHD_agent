"""Exact cached Fresnel program and source download metadata; no fetch/render."""
import hashlib,json,re
from pathlib import Path
from dw_single_rig_batch_20261119 import read_json,write_json,ROOT,CACHE,OUT
DEST=OUT/'four_transform/fx_cpu_20261119'
from UnityPy.helpers import CompressionHelper
routes=read_json(DEST/'source_routes.json');train=next(r for r in routes['rows'] if r['model']=='WorldTroopSkin_Huochetou');targets=[n for n in train['routes'] if n['name'].startswith('Eff_Mod_huochetou')];assert len(targets)==2
material=targets[0]['materials'][0];assert material['shader']['name']=='Effect_D/fresnel';shaderinfo=material['shader'];source=shaderinfo['source'];from dw_single_rig_batch_20261119 import load_bundle
env,objects=load_bundle(source['path']);shader=objects[int(shaderinfo['id'])].read();programs=[];blocks=[]
for platform,offs,lens,sizes in zip(shader.platforms,shader.offsets,shader.compressedLengths,shader.decompressedLengths):
    offs=offs if isinstance(offs,list) else [offs];lens=lens if isinstance(lens,list) else [lens];sizes=sizes if isinstance(sizes,list) else [sizes];data=b''.join(CompressionHelper.decompress_lz4(bytes(shader.compressedBlob)[o:o+n],s) for o,n,s in zip(offs,lens,sizes));blocks.append({'platform':platform,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
    if platform!=9:continue
    seen=set()
    for match in re.finditer(rb'#version[^\x00]+',data):
        raw=match.group(0)
        if b'void main' not in raw:continue
        try:text=raw.decode('utf-8')
        except UnicodeError:continue
        sha=hashlib.sha256(raw).hexdigest()
        if sha in seen:continue
        seen.add(sha);programs.append({'platform':platform,'sha256':sha,'text':text})
assert len(json.dumps(programs).encode())<512*1024
write_json(DEST/'shader_fresnel_programs.json',{'source':shaderinfo,'blocks':blocks,'programs':programs,'scope':'Original cached GLES programs verbatim; no renderer, texture download or timing invention.'})
meta=read_json(CACHE/'dark_war_survival/march_motion/original_index/bundles_meta.json');listing=read_json(CACHE/'dark_war_survival/march_motion/raw_prefab_directory.json');urls={r['name']:r['url'] for r in listing['items'] if not r['dir']};required=[]
for filename in ['gameres_art_dir_effect_texture_noise_3d81a86a5ccfd8983be5ead77966057e.bundle']:
    bundle=next(k for k in meta if Path(k).name==filename);required.append({'bundle':bundle,'metadata':{k:meta[bundle][k] for k in ['size','sha256','types'] if k in meta[bundle]},'observed_directory_url':urls.get(filename),'downloaded':False,'reason':'Original _Texture/_Mask for2Fresnel rigid effect meshes; no substitute allowed'})
plan={'chosen_model':'WorldTroopSkin_Huochetou','chosen_parts':[{'path':n['path'],'name':n['name'],'source_mesh_id':n['mesh']['id'],'source_mesh_sha256':n['mesh']['source']['sha256'],'vertex_count':len(n['mesh']['vertices']),'source_ancestor_chain':n['ancestor_chain']} for n in targets],'material_id':material['id'],'material_data':material['data'],'shader_source':shaderinfo,'program_evidence':str(DEST/'shader_fresnel_programs.json'),'required_missing_sources':required,'run_seconds':2,'source_texture_V_speed':0.20000000298023224,'source_mask_U_speed':0.15000000596046448,'uv_period_seconds_approx':20,'uv_cycle_limit':'Full UV+mask+2s skeletal joint cycle is20s (4/3/10 repeats), but exact shader formula/texture-wrap still to inspect before committing. Do not overwrite original2s clip metadata.','render_go_received':False,'other_unrestored_fx':'3 initially active bodyPS plus wind_01/02 remain; restoring2rigid meshes cannot be advertised as whole-game completeness.'};write_json(DEST/'recommended_plan.json',plan);print(json.dumps({'program_count':len(programs),'material_keywords':{k:v for k,v in material['data'].items() if 'Keyword' in k},'required':required,'plan':str(DEST/'recommended_plan.json')},ensure_ascii=False))
