"""Freeze the second five separately after native-source and atlas review."""
from datetime import datetime
from pathlib import Path
from dw_multirig_batch_20261119 import ROOT,OUT,read,write,sha
from dw_multirig_source_revision_20261119 import REV
from dw_multirig_r2_batch_20261119 import visibility,contact_sheet

target=REV/'candidate_batch_source_r2_next5_frozen_20261119.json';assert not target.exists(),'Already frozen; use another revision'
models=['WorldTroopSkin_KongLong','WorldTroopSkin_Vip','WorldTroopSkin_EasterRocket','WorldTroopSkin_HaiLiXingJunChe','WorldTroopSkin_ShuiShangMoTuoMao'];records=[]
for model in models:
    r=read(REV/model/'candidate_source_r2.json');assert r['decoded_10ms_timeline_matches_rendered_original_frames'];r['source_visibility']=visibility(model);r.update(source_clip_id=r['original_clip_id'],duration_seconds=r['demonstration_duration_seconds'],contact_sheet=r['all_frames_contact_sheet'],original_shader_restored=False,source_geometry_original_run_verified=True,complete_game_presentation_accepted=False,visual_review_status='Worker reviewed whole original-cycle atlas: full main subject and all source skins, fixed camera, no clipping; source object FX gaps remain explicitly separate.')
    e=read(r['evidence']);assert len(e['rendered_mesh_names'])==len(r['mesh_sources']) and len(e['source_coordinate_checks'])==3
    files=[r['gif'],r['glb'],r['evidence'],r['all_frames_contact_sheet'],str(Path(r['glb']).parent/'source_r2_manifest.json'),r['first_frame'],r['middle_frame']];r['frozen_files_sha256']={p:sha(p) for p in files};records.append(r)
original_checks=0
for manifest in [OUT/'candidate_batch_3_review_20261119.json',REV/'candidate_batch_source_r2_frozen_20261119.json']:
    data=read(manifest)
    for r in data['records']:
        for p,digest in r['frozen_files_sha256'].items():assert sha(p)==digest,p;original_checks+=1
    if data.get('contact_sheet_sha256'):assert sha(data['contact_sheet'])==data['contact_sheet_sha256']
sheet=contact_sheet(records,'next5');frozen_sheet=sheet.with_name('DW_多rig_source_r2_next5冻结_首中帧_20261119.png');assert not frozen_sheet.exists();frozen_sheet.write_bytes(sheet.read_bytes())
write(target,{'frozen_at':datetime.now().astimezone().isoformat(),'records':records,'count':5,'gaps':[],'contact_sheet':str(frozen_sheet),'contact_sheet_sha256':sha(frozen_sheet),'prior_frozen_files_reverified':original_checks,'source_mesh_skin_count':sum(len(r['mesh_sources']) for r in records),'source_geometry_and_run_scope':'All original raw source body Mesh, UV, exact bone indices/weights/bindposes, original full hierarchy and absolute run; materials/textures from original GLB approximation. Original Shader/PS/other FX Animator and default legacy/idle remain distinct unresolved object fields.','web_modified':False,'complete_game_presentation_accepted':False,'review_owner':'parent','GIF_quantization':'All native frames retained; source period separate from GIF centisecond duration. EasterRocket original 80/30=2.6666667s encodes 2.67s, +3.333ms; full quantized 10ms pixel timeline matches.'})
write(ROOT/'美术资产/DW_多rig_source_r2_第二批入口_20261119.json',{'frozen_manifest':str(target),'contact_sheet':str(frozen_sheet),'count':5,'mesh_skins':11,'prior_frozen_files_reverified':original_checks,'models':models,'web_modified':False})
for r in records:print(r['name'],r['original_duration_seconds'],r['demonstration_duration_seconds'],'PS',r['source_visibility']['initial_emitting_and_renderer_enabled_PS_count'],'FXAnimator',len(r['source_visibility']['extra_animators_unrestored']),'legacy',len(r['source_visibility']['legacy_animations_unrestored']),'remaining_renderers',len(r['source_visibility']['remaining_omissions']))
print('NEXT5_FROZEN',str(target))
