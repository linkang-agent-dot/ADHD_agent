"""Freeze source-r2 review batch separately; no GIF or old frozen output changes."""
from datetime import datetime
from pathlib import Path
from dw_multirig_batch_20261119 import ROOT,OUT,read,write,sha
from dw_multirig_source_revision_20261119 import REV
from dw_multirig_r2_batch_20261119 import visibility

assert not (REV/'candidate_batch_source_r2_frozen_20261119.json').exists(),'Already frozen: use a new freeze filename for the next batch'
staging=read(REV/'candidate_batch_source_r2_20261119.json');assert len(staging['records'])==5 and not staging['gaps'];records=[]
for r in staging['records']:
    assert r['decoded_10ms_timeline_matches_rendered_original_frames'];r['source_visibility']=visibility(r['model']);r.update(source_clip_id=r['original_clip_id'],duration_seconds=r['demonstration_duration_seconds'],contact_sheet=r['all_frames_contact_sheet'],original_shader_restored=False,source_geometry_original_run_verified=True,complete_game_presentation_accepted=False)
    files=[r['gif'],r['glb'],r['evidence'],r['all_frames_contact_sheet'],str(Path(r['glb']).parent/'source_r2_manifest.json'),r['first_frame'],r['middle_frame']]
    if r['track']:files.append(r['track']['texture_path'])
    r['frozen_files_sha256']={p:sha(p) for p in files};records.append(r)
old=read(OUT/'candidate_batch_3_review_20261119.json');old_verified=0
for r in old['records']:
    for p,digest in r['frozen_files_sha256'].items():assert sha(p)==digest;old_verified+=1
source_sheet=Path(staging['contact_sheet']);frozen_sheet=source_sheet.with_name('DW_多rig_source_r2_5款冻结_首中帧_20261119.png');frozen_sheet.write_bytes(source_sheet.read_bytes())
result={'frozen_at':datetime.now().astimezone().isoformat(),'records':records,'gaps':[],'contact_sheet':str(frozen_sheet),'contact_sheet_sha256':sha(frozen_sheet),'original_frozen_3_files_checked':old_verified,'source_mesh_skin_count':sum(len(r['mesh_sources']) for r in records),'source_geometry_and_run_scope':'All original body Mesh/weights/bindposes, original full hierarchy and run. NanGua original missing tread+verified original UV terms restored. Source particle/other Shader/extra Animator/legacy effects are separate unresolved fields, not complete native-game equivalence.','web_modified':False,'complete_game_presentation_accepted':False,'review_owner':'parent'}
target=REV/'candidate_batch_source_r2_frozen_20261119.json';write(target,result)
write(ROOT/'美术资产/DW_多rig_source_r2_批次入口_20261119.json',{'frozen_manifest':str(target),'contact_sheet':str(frozen_sheet),'count':5,'mesh_skins':result['source_mesh_skin_count'],'original_frozen_files_checked':old_verified,'models':[r['model'] for r in records],'web_modified':False})
for r in records:print(r['name'],r['original_duration_seconds'],r['demonstration_duration_seconds'],'PS',r['source_visibility']['initial_emitting_and_renderer_enabled_PS_count'],'FXAnimator',len(r['source_visibility']['extra_animators_unrestored']),'legacy',len(r['source_visibility']['legacy_animations_unrestored']),'remaining_renderers',len(r['source_visibility']['remaining_omissions']))
print('SOURCE_R2_FROZEN',str(target))
