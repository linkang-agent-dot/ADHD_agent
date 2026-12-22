"""Fresh SHA and per-source missing-renderer snapshot; no media mutation."""
import hashlib,json,shutil,subprocess
from pathlib import Path
from dw_four_transform_batch_20261119 import OUT,PARENT,read_json,write_json
manifest=read_json(OUT/'candidate_manifest.json');assert len(manifest['records'])==4 and not manifest.get('gaps');checks={};old={};rows=[]
for row in manifest['records']:
    for p,sha in row['frozen_files_sha256'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==sha;checks[p]=sha
    visible=row['source_visibility_summary'];omitted=[]
    for o in visible['omitted_renderers']:
        if o['category_hint_from_name_only']!='subject_or_effect_needs_review':continue
        active=[n for n in o['source_nodes'] if n.get('source_initial_active_hierarchy') and any(r.get('enabled') for r in n['renderers'])]
        omitted.append({'name':o['name'],'active_enabled_source_paths':[n['path'] for n in active],'reason':o.get('reason')})
    e=read_json(row['evidence']);rows.append({'name':row['name'],'key':row['key'],'fps':row['source_sample_rate'],'original_duration':row['source_duration_seconds'],'gif_duration':row['duration_seconds'],'rendered_frames':row['rendered_frames'],'basis_relative_error':e['source_basis_fit']['relative_max_error'],'vertex_motion_delta':e['mesh_vertex_delta_midframe'],'unrestored_initial_emitting_ps':visible['initial_emitting_and_renderer_enabled_count'],'subject_omitted_renderers':omitted,'candidate':row['gif'],'all_frames':row['contact_sheet'],'source_avatar_created':row['source_avatar_created']})
for row in read_json(PARENT/'candidate_batch_13_review_20261119.json')['records']:
    for p,sha in row['frozen_files_sha256'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==sha;old[p]=sha
for row in read_json(PARENT/'track_r2/candidate_manifest_r2.json')['records']:
    for key,sha_key in [('gif','gif_sha256'),('track_source','track_source_sha256')]:
        p=row[key];sha=row[sha_key];assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==sha;old[p]=sha
idle='blender.exe' not in subprocess.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV','/NH'],text=True).lower();assert idle
snapshot={'manifest':str(OUT/'candidate_manifest.json'),'manifest_sha256':hashlib.sha256((OUT/'candidate_manifest.json').read_bytes()).hexdigest(),'rows':rows,'new_frozen_files':checks,'prior_fifteen_checked_file_count':len(old),'prior_fifteen_unchanged':True,'all_gif_quantized_timelines_match':all(r['decoded_timeline_matches_original_quantized_frames'] for r in manifest['records']),'rendered_frames':sum(r['rendered_frames'] for r in manifest['records']),'blender_idle':idle,'D_free_GiB':round(shutil.disk_usage('D:/').free/2**30,3),'web_modified':False,'next':'Parent visual review and sole webpage writer; all4 are body/original-motion candidates with active dependent FX explicitly pending.'};write_json(OUT/'delivery_snapshot.json',snapshot);print(json.dumps(snapshot,ensure_ascii=False)[:5500])
