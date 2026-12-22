"""Adapt frozen source revisions without changing their files, source IDs or action periods."""
import hashlib,json
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
BASE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion')
single_path=BASE/'batch_20261119_single_rig/four_transform/candidate_manifest.json'
multi_path=BASE/'batch_20261119_multirig/source_r2/candidate_batch_source_r2_frozen_20261119.json'
older_path=BASE/'batch_20261119_multirig/candidate_batch_3_review_20261119.json'
prepared_path=BASE/'batch_20261119_multirig/prepared.json'
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
prepared={r['model']:r for r in load(prepared_path)['records']}
rows=[]
for r in load(single_path)['records']:
    r=dict(r);r['source_avatar_id']='0';r['source_input_manifest']=str(single_path);rows.append(r)
for candidate in load(multi_path)['records']:
    r={**prepared[candidate['model']],**candidate}
    assert str(r['source_clip_id'])==str(candidate['original_clip_id'])
    assert abs(r['source_duration_seconds']-candidate['original_duration_seconds'])<1e-6
    r['source_avatar_id']=str(candidate.get('original_avatar_id') or '0')
    r['decoded_timeline_matches_original_quantized_frames']=candidate['decoded_10ms_timeline_matches_rendered_original_frames']
    r['frame_durations_ms']=candidate['gif_frame_durations_ms']
    r['duration_seconds']=candidate['demonstration_duration_seconds']
    r['contact_sheet']=candidate['all_frames_contact_sheet']
    visibility=candidate['source_visibility'];omissions=list(visibility['remaining_omissions'])
    for animator in visibility.get('extra_animators_unrestored',[]):
        if animator.get('active_in_original_hierarchy'):
            omissions.append({'name':animator.get('path','extra body Animator'),'reason':'original attached animation pending','source':animator})
    r['source_visibility_summary']={'initial_emitting_and_renderer_enabled_count':visibility['initial_emitting_and_renderer_enabled_PS_count'],'omitted_renderers':omissions,'source_visibility_scope':visibility['scope'],'original_extra_animations':visibility.get('extra_animators_unrestored',[]),'legacy_animations':visibility.get('legacy_animations_unrestored',[])}
    track=candidate.get('track')
    if track:
        assert track['shader_identical_to_verified_single_track_r2'] and track['shader_formula_eligible']
        for key in ['texture_source','shader_source']:
            source=track[key];assert hashlib.sha256(Path(source['location']).read_bytes()).hexdigest()==source['sha256']
        assert hashlib.sha256(Path(track['texture_path']).read_bytes()).hexdigest()==track['texture_png_sha256']
        assert track['texture_settings']['m_WrapU']==track['texture_settings']['m_WrapV']==0
        r['track_restoration']={'name':track['source_node']['name'],'uv_speed_original':track['original_uv_speed'],'source_evidence':track}
    r['source_input_manifest']=str(multi_path);rows.append(r)
mermaid=dict(next(r for r in load(older_path)['records'] if r['model']=='WorldTroopSkin_Mermaid'))
mermaid['source_avatar_id']='0';mermaid['source_input_manifest']=str(older_path);rows.append(mermaid)
assert len(rows)==10 and len({r['model'] for r in rows})==10
for r in rows:
    assert r['run_alias']['alias']=='run' and str(r['run_alias']['clip']['m_PathID'])==str(r['source_clip_id'])
    assert r['decoded_timeline_matches_original_quantized_frames']
    assert hashlib.sha256(Path(r['gif']).read_bytes()).hexdigest()==r['gif_sha256']
    for name,sha in r.get('frozen_files_sha256',{}).items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha,name
out=ART/'DW_行军批2_规范候选_20261119.json'
assert not out.exists(),'Preserve the normalized frozen candidate receipt'
out.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'records':rows,'source_batches':list(map(str,[single_path,multi_path,older_path])),'source_batch_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [single_path,multi_path,older_path,prepared_path]},'limits':'Normalized metadata only; original media and source IDs unchanged; attached particle/shader omissions remain pending.'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(out),'roots':len(rows),'frames':sum(r['gif_frames'] for r in rows)},ensure_ascii=False))
