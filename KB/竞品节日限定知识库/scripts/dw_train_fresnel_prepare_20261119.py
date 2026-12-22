"""CPU-only original2mesh/2texture material input, no generated animation or rendering."""
import hashlib,json
from pathlib import Path
from dw_single_rig_batch_20261119 import OUT,read_json,write_json,load_bundle
BASE=OUT/'four_transform/fx_cpu_20261119';data=read_json(BASE/'source_routes.json');train=next(r for r in data['rows'] if r['model']=='WorldTroopSkin_Huochetou');nodes=[n for n in train['routes'] if n['name'].startswith('Eff_Mod_huochetou')];assert len(nodes)==2 and all(not n.get('gap') for n in nodes)
textures={}
for n in nodes:
    assert not any(c['type'] in ['ParticleSystem','Animation'] for a in n['ancestor_chain'] for c in a['components'])
    for tex in n['materials'][0]['texture_sources']:
        assert not tex.get('gap') and tex['width']==tex['height']==256 and tex['texture_settings']['m_WrapU']==tex['texture_settings']['m_WrapV']==0
        if tex['id'] not in textures:
            env,objs=load_bundle(tex['source']['path']);obj=objs[int(tex['id'])];png=BASE/'source'/(tex['name']+'.png');obj.read().image.save(png);textures[tex['id']]={**tex,'decoded_png':str(png),'decoded_png_sha256':hashlib.sha256(png.read_bytes()).hexdigest()}
    n['resolved_textures']={tex['property']:textures[tex['id']] for tex in n['materials'][0]['texture_sources']}
raw_programs=read_json(BASE/'shader_fresnel_programs.json');program=next(p for p in raw_programs['programs'] if 'Horizontal_plane_value_Y);' not in p['text'] and 'unity_Builtins0Array' not in p['text']);text=program['text'];assert '_Time.yy * vec2(_U_Speed_Mask, _V_Speed_mask)' in text and '_Time.yy * vec2(_U_Speed, _V_Speed)' in text and 'SV_Target0.w = u_xlat16_1 * _Alpha0' in text
result={'model':'WorldTroopSkin_Huochetou','nodes':nodes,'selected_gles_program_sha256':program['sha256'],'selected_gles_program_evidence':str(BASE/'shader_fresnel_programs.json'),'original_source_receipt':read_json(BASE/'necessary_source_receipt.json'),'original_body_duration_seconds':2,'source_fps':30,'combined_display_seconds':20,'combined_display_frames':600,'limits':'Only2original rigid subordinate meshes+exact original materialUV/fresnel/color equations;3bodyPS and2wind meshes/ancestorPS still pending. Does not claim full Unity shader equivalence. Source missing vertex COLOR0 default-white handling remains explicitly recorded, not an original vertex-color stream.'};write_json(BASE/'render_inputs.json',result);print(json.dumps({'parts':[(n['name'],len(n['mesh']['vertices'])) for n in nodes],'textures':[(x['name'],x['width'],x['height']) for x in textures.values()],'shader_sha':program['sha256'],'frames':600,'rendered':False},ensure_ascii=False))
