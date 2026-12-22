"""21:27 ruling: approved replacement media do not depend on retired frame archives."""
import copy
import json
import subprocess
from pathlib import Path
from attach_lw_half_explicit_subset import web_safe_integers

POLICY_ID='LW-media-replacement-20261120-2127'

def attach(row,prior,source,scope,policy,e,root,cover,checked):
    assert policy['id']==POLICY_ID
    policy_authority=checked(policy['authority'])
    sid=row['id'];key='last_war-skin-'+sid
    assert key in scope['replacement_keys'] and prior['original_world_proof']['leader_approved']
    assert prior['native_resource_key']==root
    if row.get('configured_root'):assert row['configured_root']==root
    assert row['old_cover']['sha256']==prior['preview_image']['sha256'],'Old cover SHA mismatch'
    # Match the current accepted cover SHA; no retired cover source path is required.
    if 'source_shader_material_texture_changes' in row:assert row['source_shader_material_texture_changes'] is False
    mp4_only=row.get('sample_full_MP4_only',False)
    if mp4_only:
        sample=checked(row['sample_manifest'])
        assert sample['sha256']=='daf3715ce3cd0b465ad01a5a431b57ad1431980674e6315c092373cb68040b5d'
        original=next(v for v in json.loads(Path(sample['path']).read_text(encoding='utf-8-sig'))['records'] if v['id']==sid)
        assert sid in ['16166','16216','16054'] and original['new_cover']['sha256']==cover['sha256'] and original['new_mp4']['sha256']==row['mp4']['sha256'] and row['detail'] is None
    detail=checked(row['detail'],True) if not mp4_only else None;video=checked(row['mp4'])
    ff=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'stream=duration','-of','json',video['path']],capture_output=True,encoding='utf-8',errors='replace')
    assert ff.returncode==0,ff.stderr[:400]
    duration=float(json.loads(ff.stdout)['streams'][0]['duration'])
    if detail:assert abs(duration-detail['duration_ms']/1000)<0.2,'New MP4/full GIF timing mismatch'
    else:assert abs(duration-row['full_interval_seconds'])<0.2,'Approved sample MP4 duration mismatch'
    old_info=copy.deepcopy(row.get('old_original_frames',{}))
    available=bool(old_info.get('path') and Path(old_info['path']).is_file())
    old_info.update(available=available,bytes_rehashed_this_batch=False,
        status='保留但本次不要求读取' if available else '旧原帧已按授权清理')
    authority=scope['authority'];flags={k:row[k] for k in ['qualified','ready_for_gallery','leader_verdict','self_visual_review'] if k in row}
    evidence={'manifest':source,'record_id':sid,'authority':authority,
        'source_flags_modified':False,'original_flags':flags,
        'replacement_admission_policy':policy_authority,'replacement_admission_policy_id':POLICY_ID,
        'old_original_frames':old_info,'old_cover_sha256_matched':row['old_cover']['sha256'],
        'old_frame_archive_required':False,'old_frame_archive_rehashed':False,
        'old_new_component_timing_comparison_performed':False,
        'source_bundles_identical_to_prior_verified_this_batch':False,
        'scope':'按已批新manifest与新媒体SHA、旧封面SHA准入；旧帧不作为必要条件，不追找、不重渲。不冒称本轮核过旧新组件、时钟或依赖等价。'}
    if mp4_only:evidence.update(full_GIF_not_delivered=True,approved_sample_manifest=sample,full_interval_delivery='approved original full MP4; no new long GIF manufactured')
    if 'source_shader_material_texture_changes' in row:evidence['source_shader_material_texture_changes']=row['source_shader_material_texture_changes']
    # Keep prior component/neon/manual-clip evidence as HISTORY, not as new capture proof.
    oldproof=copy.deepcopy(prior['original_world_proof'])
    proof=copy.deepcopy(oldproof);proof['previous_approval']=copy.deepcopy(proof.get('approval'))
    proof['approval']={'path':scope['authority']['leader_dispatch'],'scope_file':str(e/'approved_scope.json')}
    prior_path=e/'inputs'/('prior_overlay_'+sid+'.json')
    prior_path.write_text(json.dumps(prior,ensure_ascii=False,indent=2),encoding='utf-8')
    from gallery_external_media import sha
    saved=checked({'path':str(prior_path),'sha256':sha(prior_path)})
    proof['lighting_media_replacement']={**evidence,'prior_overlay':saved,
        'new_cover':cover,'new_full':detail,'new_video':video,'same_ID_and_configuration':True,
        'old_media_deleted':False}
    image=copy.deepcopy(prior['preview_image']);image.update(path=cover['path'],sha256=cover['sha256'],
        width=cover['width'],height=cover['height'],frames=cover['frames'])
    added=scope.get('preview_warning_additions',{}).get(sid)
    if added:
        assert added=='主体偏小·待重取景' and not image.get('quality_warning')
        evidence['approved_preview_warning_addition']={'value':added,'previous':image.get('quality_warning'),
            'authority':authority,'scope':'本批精确ID明确要求补挂标签。'}
        proof['lighting_media_replacement']['approved_preview_warning_addition']=evidence['approved_preview_warning_addition']
        image['quality_warning']=added
    suffix='-'+cover['sha256'][:12]
    full_id='lw-light-v28-full-'+sid+suffix;video_id='lw-light-v28-video-'+sid+suffix
    items=copy.deepcopy(prior.get('additional_preview_media',[]))
    for item in items:
        if not item['label'].startswith('历史留档'):item['label']='历史留档 · 修复前 · '+item['label']
    history_id='lw-light-history-cover-'+sid+'-'+prior['preview_image']['sha256'][:12]
    if not any(v['id']==history_id for v in items):
        items.append({'id':history_id,'path':prior['preview_image']['path'],
            'sha256':prior['preview_image']['sha256'],'mime':'image/gif','label':'历史留档 · 修复前封面',
            'scope':'保留原批准版本与URL，不删除文件。','source_kind':'prior approved cover','source_evidence':oldproof})
    assert not {full_id,video_id}&{v['id'] for v in items},'Same media version already attached'
    for media_id,media,mime,label in ([(full_id,detail,'image/gif','已批受光修复 · 完整展示GIF')] if detail else [])+[(video_id,video,'video/mp4','已批受光修复 · 完整展示MP4')]:
        items.append({'id':media_id,**media,'mime':mime,'label':label,'scope':evidence['scope'],
            'source_kind':'leader-approved LW media replacement','source_evidence':web_safe_integers(proof)})
    out=copy.deepcopy(prior);out.update(preview_image=image,original_world_proof=web_safe_integers(proof),additional_preview_media=items)
    warning=image.get('quality_warning','');assert bool(warning)==(sid in scope['quality_warning_ids'])
    full_seconds=detail['duration_ms']/1000 if detail else duration;start=row.get('cover_excerpt_start_seconds',0)
    if cover['duration_ms']/1000<full_seconds-0.02:
        out['approved_cover_excerpt']={'approved':True,'authority':scope['authority_label'],
            'wholecycle':False,'complete_original_cycle_approved':False,'speed_multiplier':1.0,
            'duration_seconds':cover['duration_ms']/1000,'source_kind':'original_resource_excerpt',
            'full_emitter_interval_detail_seconds':full_seconds,'full_interval_label':'完整原资源展示区间','start_seconds':start}
    else:out.pop('approved_cover_excerpt',None)
    return out,{'key':key,'name':row.get('name',sid),'root':root,'role':'lighting_replacement',
        'cover':cover,'detail':detail,'video':video,'full_media_id':full_id if detail else video_id,'video_media_id':video_id,
        'history_cover_id':history_id,'cover_start_seconds':start,'full_seconds':full_seconds,
        'quality_warning':warning,'source_level':out['source_level'],
        'source_proof':web_safe_integers(evidence),'prior_cover':copy.deepcopy(prior['preview_image']),
        'prior_media':copy.deepcopy(prior.get('additional_preview_media',[]))}
