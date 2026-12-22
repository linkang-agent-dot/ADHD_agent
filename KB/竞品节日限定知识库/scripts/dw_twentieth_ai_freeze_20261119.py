"""Revalidate/freeze existing native-run body GIF; no render or old output mutation."""
import hashlib,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from dw_single_rig_batch_20261119 import ROOT,OUT,read_json,write_json
B=OUT/'four_transform/fx_cpu_20261119/twentieth_ai';old=OUT/'models/WorldTroopSkin_VehicleAiXinChe';c=read_json(old/'candidate_source_basis.json');e=read_json(c['evidence']);assert c['source_clip_id']=='5834720485456291596' and e['frames']==60 and e['source_fps']==30 and e['duration']==2
assert hashlib.sha256(Path(c['gif']).read_bytes()).hexdigest()==c['gif_sha256']
for name,sha in e['source_files_sha256'].items():assert hashlib.sha256((old/name).read_bytes()).hexdigest()==sha
assert hashlib.sha256(Path(c['source_clip_bundle']['path']).read_bytes()).hexdigest()==c['source_clip_bundle']['sha256']
fit=next(r for r in read_json(OUT/'basis_probe/world_basis_fit.json') if r['model']==c['model']);assert fit['basis_verified'] and fit['relative_max_error']<1e-4;assert hashlib.sha256((OUT/'basis_probe/world_basis_fit.json').read_bytes()).hexdigest()==e['source_basis_file_sha256']
with Image.open(c['gif']) as decoded:
    palette=Image.new('P',(1,1));palette.putpalette(decoded.getpalette());actual=[]
    for i in range(decoded.n_frames):decoded.seek(i);actual.extend([hashlib.sha256(decoded.convert('RGB').tobytes()).hexdigest()]*(decoded.info['duration']//10))
expected=[]
for i,dt in enumerate(c['frame_durations_ms']):
    with Image.open(old/'frames_source_basis'/('%04d.png'%(i+1))) as source:im=source.convert('RGB').quantize(palette=palette,dither=Image.Dither.NONE);expected.extend([hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(dt//10))
assert expected==actual and len(actual)==200
brief=next(r for r in read_json(OUT/'visible_parts_brief.json')['rows'] if r['model']==c['model']);assert brief['initial_emitting_and_renderer_enabled_count']==10
routes=read_json(B/'source_routes.json')['rows'][0]['routes'];assert len(routes)==4 and all(not r.get('gap') and len(r['mesh']['vertices'])==46 for r in routes)
missing=[{'path':n['path'],'renderer_id':n['renderer_id'],'mesh_id':n['mesh']['id'],'vertices':46,'material_name':n['materials'][0]['data']['m_Name'],'material_keywords':n['materials'][0]['data'].get('m_ValidKeywords'),'source_textures_resolved':all(not t.get('gap') for t in n['materials'][0]['texture_sources']),'source_ancestor_PS':[a['name'] for a in n['ancestor_chain'] if any(x['type']=='ParticleSystem' for x in a['components'])],'restored_in_this_gif':False} for n in routes]
files=[Path(c[k]) for k in ['gif','evidence','contact_sheet','source_glb']]+[old/'original_walk_samples.json',B/'source_routes.json'];record={**c,'revision':'frozen_source_basis_body_only_20261119','initial_candidate_not_for_gallery':False,'source_level':'原行军动作还原 GIF','status':'body_original_run_candidate_effects_pending_parent_review','body_original_run_verified':True,'complete_game_presentation_accepted':False,'reused_existing_gif_without_rerender':True,'new_GPU_process_started':False,'source_basis_fit':{k:v for k,v in fit.items() if k!='pairs'},'source_visibility_summary':brief,'unrestored_original_rigid_mesh_parts':missing,'unrestored_original_body_PS_count':10,'unrestored_original_body_PS_nodes':brief['initial_active_emitting_particle_nodes'],'limits':'Original body mesh/albedo and exact native2s SimpleAnimation.run are verified.4initiallyactive46-vertex original attached mesh shader branches (MASK/REMAP and2withTURB) plus10initiallyactive/emitting/rendererenabled bodyPS remain absent. This is a body/native-motion candidate,never full effect/presentation acceptance. Original non-subject shadow/selection/tracks remain separately itemized.','frozen_files_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'fresh_gif_timeline_verification':'Every10ms decoded GIF pixel state equals original60 PNG frames quantized with original GIF palette;2s total.','old_media_and_json_modified':False}
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',20);sheet=Image.new('RGB',(1040,320),(238,241,235));d=ImageDraw.Draw(sheet);d.text((10,3),'童话速递 · 本体原run 60帧 / 2秒 · 随附效果待补',font=font,fill=(20,45,46))
for i,key in enumerate(['first_frame','middle_frame']):
    with Image.open(record[key]) as im:sheet.paste(im.convert('RGB').resize((256,256)),(20+i*280,36))
d.text((600,50),'原骨基准误差1.77e-7\n4块原特效Mesh待补\n10个原主体PS待补\n未新渲染/未替代粒子',font=font,fill=(20,45,46));contact=ROOT/'美术资产/审查接触表/20261119/DW_童话速递_本体原run_效果待补.png';sheet.save(contact);manifest={'records':[record],'contact_sheet':str(contact),'physical_roots':1,'body_original_run_candidates':1,'full_effects_accepted':0,'web_modified':False,'GPU_started':False};write_json(B/'candidate_body_only_frozen.json',manifest);print(json.dumps({'manifest':str(B/'candidate_body_only_frozen.json'),'contact':str(contact),'gif_sha':record['gif_sha256'],'frames':60,'duration':2,'mesh_pending':4,'PS_pending':10},ensure_ascii=False))
