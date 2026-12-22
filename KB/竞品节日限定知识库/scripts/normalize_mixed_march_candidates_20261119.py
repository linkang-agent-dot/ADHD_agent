"""Read-only normalization of DW8 + LastZ15 for the root attachment consumer.

Only writes the requested NEW KB candidate JSON. Never changes source bytes,
frozen manifests, overlays, catalogs, HTML, or media. No network or renderer.
"""
import argparse,copy,hashlib,json,math,struct
from datetime import datetime
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
EXPERT=Path(r'C:\ADHD_agent\CodexMemory\handoffs\2026-11-18_上夜班_21016f27\sub-agent\explorer_01a46b18')
MAP=EXPERT/'attachment_schema_map_20261119.json'
DOC=EXPERT/'附件器字段对应_20261119.md'
DEFAULT_OUTPUT=ROOT/'美术资产/行军动作还原/混合行军候选_附件合同_20261119.json'
PREPARED=CACHE/'dark_war_survival/march_motion/batch_20261119_multirig/prepared.json'
LZ_CPU=CACHE/'lastz/march_motion/batch_20261119/cpu_delivery_manifest.json'
LZ_DELIVERY=CACHE/'lastz/march_motion/batch_20261119/delivery_manifest_frozen.json'
JSONS={};HASHES={};CHECKED={}

def read(path):
    path=str(Path(path))
    if path not in JSONS:JSONS[path]=json.loads(Path(path).read_text(encoding='utf-8'))
    return JSONS[path]

def sha(path):
    path=str(Path(path))
    if path not in HASHES:
        h=hashlib.sha256()
        with Path(path).open('rb') as stream:
            for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
        HASHES[path]=h.hexdigest()
    return HASHES[path]

def verify(path,expected,role):
    actual=sha(path);assert actual==expected,('SHA mismatch',str(path),role,expected,actual)
    CHECKED[str(Path(path))]={'path':str(Path(path)),'sha256':actual,'bytes':Path(path).stat().st_size,'roles':sorted(set(CHECKED.get(str(Path(path)),{}).get('roles',[])+[role]))}
    return actual

def equal(value,expected,field):assert value==expected,('Source/mapping mismatch',field,value,expected)

def canon(value):
    if isinstance(value,dict):return {k:canon(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)):return [canon(v) for v in value]
    if isinstance(value,int) and not isinstance(value,bool) and abs(value)>2**53:return str(value)
    if isinstance(value,float):assert math.isfinite(value)
    return value

def bundle(original,expected,logical=None):
    path=expected['path'];digest=expected['sha256'];verify(path,digest,'original_prefab_or_motion_bundle')
    if isinstance(original,dict):
        if original.get('path'):equal(Path(original['path']),Path(path),'bundle.path')
        if original.get('sha256'):equal(original['sha256'],digest,'bundle.sha256')
        logical=original.get('bundle',logical)
    elif original:
        equal(Path(original).name,Path(path).name,'bundle filename')
        if not Path(original).is_absolute():logical=original
    return {'local_path':path,'sha256':digest,'bytes':Path(path).stat().st_size,'logical_bundle_path':logical,'api_relative_path':None,'api_relative_path_status':'未取到可证API相对路径；原包本地路径/SHA与逻辑包路径分别保留，不将APK成员路径冒充API。','original_source_metadata':copy.deepcopy(original),'fresh_SHA_verified':True}

def sample_information(record,schema):
    if schema=='dw_native':
        return record['original_sample_count'],record['source_sample_rate'],{'field':'original_sample_count (frozen record)','path':None,'sha256':None}
    if schema=='dw_source_r2':
        path=Path(record['glb'])
        with path.open('rb') as stream:
            header=stream.read(20);size=struct.unpack_from('<I',header,12)[0];g=json.loads(stream.read(size))
        counts={g['accessors'][s['input']]['count'] for a in g['animations'] for s in a['samplers']};assert len(counts)==1
        return counts.pop(),record['source_fps'],{'field':'frozen source GLB animation time accessor count','path':str(path),'sha256':sha(path)}
    if schema=='lastz_native':path=Path(record['original_run_samples'])
    else:
        matches=[Path(p) for p in record['frozen_files_sha256'] if Path(p).name=='original_walk_samples.json'];assert len(matches)==1;path=matches[0]
    data=read(path);equal(data['duration'],record['source_duration_seconds'],'source samples duration')
    return len(data['frames']),data['fps'],{'field':'frames.length (actual original samples JSON)','path':str(path),'sha256':sha(path)}

def gif_information(record):
    verify(record['gif'],record['gif_sha256'],'actual_original_GIF');durations=[]
    with Image.open(record['gif']) as im:
        count=im.n_frames;size=list(im.size)
        for index in range(count):
            im.seek(index);ms=im.info.get('duration');assert isinstance(ms,int) and ms>0 and ms%10==0;durations.append(ms)
    equal(count,record['gif_frames'],'actual GIF frame count')
    stated=record.get('gif_frame_durations_ms',record.get('frame_durations_ms'))
    if stated is not None:equal(durations,stated,'actual GIF per-frame centisecond durations')
    expected_seconds=record.get('demonstration_duration_seconds',record.get('duration_seconds'))
    assert expected_seconds is not None and abs(sum(durations)/1000-expected_seconds)<1e-8
    return {'frame_count':count,'frame_durations_ms':durations,'duration_seconds':sum(durations)/1000,'dimensions':size,'original_bytes_preserved':True,'fresh_metadata_read':True}

def fresh_source_record(mapped):
    manifest=Path(mapped['source_manifest']);verify(manifest,mapped['source_manifest_sha256'],'frozen_manifest')
    matches=[r for r in read(manifest)['records'] if r['model']==mapped['model']];assert len(matches)==1
    raw=matches[0];equal(raw['key'],mapped['key'],'record.key')
    for path,digest in raw['frozen_files_sha256'].items():verify(path,digest,'frozen_media_or_input')
    return raw

def normalize(mapped,prepared,lz_cpu,lz_delivery):
    raw=fresh_source_record(mapped);schema=mapped['schema'];model=raw['model'];support=[]
    if schema=='dw_source_r2':
        p=prepared[model];equal(p['source_clip_id'],raw['original_clip_id'],'prepared clip ID');equal(p['source_duration_seconds'],raw['original_duration_seconds'],'prepared clip duration');source={**p,**raw};support.append({'path':str(PREPARED),'sha256':sha(PREPARED),'selector':model})
    else:source=raw
    if schema=='lastz_native':
        delivered=next(r for r in lz_delivery['records'] if r['model']==model)
        for k,v in raw.items():equal(delivered[k],v,'LastZ final frozen delivery.'+k)
        resources=lz_cpu['source_resources'];clip_meta=resources[raw['source_clip_cab']];equal(clip_meta['path'],mapped['source']['bundle']['path'],'LastZ exact clip CAB bundle');equal(clip_meta['sha256'],mapped['source']['bundle']['sha256'],'LastZ exact clip CAB SHA');clip_original=clip_meta;support.extend([{'path':str(LZ_CPU),'sha256':sha(LZ_CPU),'selector':'source_resources['+raw['source_clip_cab']+']'},{'path':str(LZ_DELIVERY),'sha256':sha(LZ_DELIVERY),'selector':model}])
    elif schema=='dw_native':clip_original=source['source_bundle'];equal(source['source_bundle_sha256'],mapped['source']['bundle']['sha256'],'native source bundle SHA')
    else:clip_original=source['source_clip_bundle']
    prefab_original=source.get('source_prefab',source.get('source_prefab_bundle'));equal(source['source_prefab_sha256'],mapped['source_prefab']['sha256'],'prefab SHA')
    prefab=bundle(prefab_original,mapped['source_prefab']);motion_bundle=bundle(clip_original,mapped['source']['bundle'])
    asset_id=str(source.get('original_clip_id',source.get('source_clip_id')));equal(asset_id,mapped['source']['source_asset_id'],'motion asset ID');gpu=mapped['source']['asset_type']=='GPUSkinningAnimation';clip_id=None if gpu else asset_id;equal(clip_id,mapped['source']['source_animation_clip_id'],'true AnimationClip ID')
    state=source.get('source_run',source.get('run_alias',source.get('source_run_alias')));equal(state,mapped['source']['raw_state'],'raw run state');state_name=state if isinstance(state,str) else state.get('name',state.get('alias'));equal(state_name,'run','state_name')
    if not gpu:equal(str(state['clip']['m_PathID']),asset_id,'run PPtr AnimationClip ID')
    root_id=str(source['root_id']);equal(root_id,mapped['root_id'],'original world root ID')
    duration=source.get('original_duration_seconds',source.get('source_duration_seconds'));equal(duration,mapped['time']['original_seconds'],'original duration')
    count,fps,samples_evidence=sample_information(raw,schema);known_samples=mapped['time']['source_endpoint_samples']
    if known_samples is not None:equal(count,known_samples,'source endpoint sample count')
    display=source.get('demonstration_frames',source.get('display_frame_count',source.get('display_frames',source.get('rendered_frames'))));equal(display,mapped['time']['display_frames'],'display original frames');gif=gif_information(raw)
    equal(source.get('source_loop_time'),mapped['time']['source_loop_time'],'original loop flag (unknown retained)')
    raw_avatar=source.get('original_avatar_id',source.get('source_avatar_id'));mapped_avatar=mapped['skeleton']['avatar_id'];avatar=None if raw_avatar in [None,0,'0'] else raw_avatar;expected_avatar=None if mapped_avatar in [None,0,'0'] else mapped_avatar;equal(avatar,expected_avatar,'original Avatar asset ID (null PPtr is no asset)')
    avatar_bundle=copy.deepcopy(source.get('source_avatar_source'));avatar_cab=source.get('source_avatar_cab',mapped['skeleton']['avatar_cab'])
    if schema=='lastz_native' and avatar_cab in lz_cpu['source_resources']:avatar_bundle=copy.deepcopy(lz_cpu['source_resources'][avatar_cab])
    if avatar_bundle and avatar_bundle.get('path') and avatar_bundle.get('sha256'):verify(avatar_bundle['path'],avatar_bundle['sha256'],'original_avatar_bundle')
    skeleton={'source_type':'OriginalGPUPrecomputedMatrices' if gpu else 'OriginalRuntimeAnimatorAvatar' if avatar is not None else 'OriginalTransformHierarchy','avatar_asset_id':avatar,'original_source_avatar_id_value':raw_avatar,'original_mapping_avatar_id_value':mapped_avatar,'avatar_cab':avatar_cab,'avatar_bundle':avatar_bundle,'avatar_logical_bundle_path':source.get('source_avatar_bundle'),'runtime_avatar_pointer':copy.deepcopy(source.get('runtime_avatar_pointer')),'basis':source.get('source_avatar_basis',mapped['skeleton']['basis']),'actor_path':source.get('source_actor_path',source.get('actor_path',mapped['skeleton']['actor_path'])),'ancestor_world':copy.deepcopy(source.get('source_actor_ancestor_world',source.get('source_actor_world',mapped['skeleton']['ancestor_world']))),'source_basis_fit':copy.deepcopy(source.get('source_basis_fit')),'no_Avatar_asset_invented':True}
    visibility=copy.deepcopy(source.get('source_visibility',source.get('source_visibility_summary',{})));expected_v=mapped['visibility'];ps=visibility.get('initial_active_emitting_renderer_enabled_ps_count',visibility.get('initial_emitting_and_renderer_enabled_PS_count',visibility.get('initial_emitting_and_renderer_enabled_count',source.get('source_initial_active_PS_pending'))));equal(ps,expected_v['initial_visible_emitting_ps_pending'],'source initially emitting PS count')
    trail_count=source.get('source_initial_enabled_trail_pending',visibility.get('source_initial_enabled_trail_count'));mapped_trail=expected_v['initial_enabled_trails_pending']
    if isinstance(mapped_trail,int):equal(trail_count,mapped_trail,'source enabled trail count')
    else:assert trail_count is None,'Do not replace unknown DW trail count with zero'
    omissions=visibility.get('remaining_omissions',visibility.get('exporter_report_omissions',visibility.get('omitted_renderers')));body_missing=copy.deepcopy(source.get('unrestored_original_rigid_mesh_parts'));aliases=copy.deepcopy(mapped['aliases_preserving_index_fields']);default_ref=source.get('default_reference_only',mapped['default_reference_only']);equal(default_ref,mapped['default_reference_only'],'default reference')
    completion=source.get('counts_as_skin_completion');assert completion is None or isinstance(completion,bool)
    if default_ref:assert completion is False and model=='WorldTroop' and len(aliases)==2
    derived=[{'key':a['key'],'original_index_is_default':a['original_index_is_default'],'counts_toward_skin_category':not a['original_index_is_default'] and not default_ref} for a in aliases]
    GPU=None
    if gpu:
        GPU={k:copy.deepcopy(mapped['source'][k]) for k in ['embedded_state_index_zero_based','embedded_state_count','matrix_texture_id','matrix_pixels_start','original_wrap_field']};equal(GPU['embedded_state_index_zero_based'],4,'GPU original run index');equal(GPU['embedded_state_count'],6,'GPU state count');equal(source['original_matrix_texture_id'],GPU['matrix_texture_id'],'GPU texture ID');equal(source['original_matrix_texture_pixels_start'],GPU['matrix_pixels_start'],'GPU pixel start');equal(source['source_wrap_field'],GPU['original_wrap_field'],'GPU wrap raw field');GPU.update(source_uv_weight_channels=copy.deepcopy(source.get('source_uv_weight_channels')),original_matrix_row_order=source.get('original_matrix_texture_row_order'),original_matrix_bytes_path=source.get('original_matrix_bytes'),original_matrix_bytes_sha256=source.get('original_matrix_bytes_sha256'),original_uv_weights_max_error=source.get('original_skin_weight_sum_max_error'),index_provenance='Read-only expert original asset decode; frozen source ID/name/texture/pixel/wrap fields cross-checked. No AnimationClip or Avatar fabricated.')
    material_pending=copy.deepcopy(source.get('material_features_pending'));particles=visibility.get('pending_original_ps_nodes',visibility.get('initial_emitting_and_renderer_enabled_nodes',visibility.get('initial_active_emitting_particle_nodes',visibility.get('source_initial_emitting_renderer_enabled_PS'))))
    gaps=copy.deepcopy(mapped['field_gaps']);gaps.append('API相对路径未取到；不把本地路径/逻辑包路径/APK成员冒充API。')
    if completion is None:gaps.append('原冻结候选未声明 counts_as_skin_completion；保留null，分类计数与验收完成分离。')
    if trail_count is None:gaps.append('初始启用轮迹总数未声明；保留null，原CheYin/轮迹分支仍保留。')
    if body_missing is None:gaps.append('未声明独立 body_mesh_omissions 数字/列表；保留null，不能将其当作0，原omitted_renderers单列。')
    original_table=None
    if schema=='lastz_native':
        verify(source['source_table'],source['source_table_sha256'],'original_table');original_table={k:copy.deepcopy(source.get(k)) for k in ['source_row','source_table','source_table_sha256','type_raw','type_gain_raw','para_gain_raw','purchase_or_free_interpretation']}
    source_fields={k:copy.deepcopy(source.get(k)) for k in ['source_animation_type','source_clip_name','source_clip','source_run_alias','run_alias','source_run','source_sample_rate','source_loop_time','source_wrap_field','offline_endpoint_packaging','runtime_speed_multiplier','runtime_loop_endpoint_rule','source_renderer_path','source_uv_weight_channels','source_glb','source_glb_sha256','configuration_aliases'] if k in source}
    return {'project':mapped['project'],'key':raw['key'],'name':raw['name'],'model':model,'aliases':aliases,'original_is_default':next(a['original_index_is_default'] for a in aliases if a['key']==raw['key']),'kind':'行军外观' if mapped['project']=='lastz' else None,'kind_source':'parent confirmed original LastZ index kind; no purchase/limited inference' if mapped['project']=='lastz' else '未由此源合同重写原索引kind；root按既有key绑定','root_id':root_id,'source_schema':schema,'source_revision':raw.get('revision'),'source_level':raw.get('source_level'),'motion_source_type':'GPUSkinningAnimation' if gpu else 'AnimationClip','source_asset_id':asset_id,'source_animation_clip_id':clip_id,'state_name':state_name,'raw_state':copy.deepcopy(state),'original_animation_name':source.get('source_clip_name',source.get('source_clip',mapped['source']['original_name'])),'simple_animation_component_id':source.get('simple_animation_component_id',mapped['source']['simple_animation_component_id']),'GPU':GPU,'source_prefab_bundle':prefab,'source_motion_bundle':motion_bundle,'skeleton':skeleton,'original_fps':source.get('source_sample_rate'),'source_fps':fps,'source_clip_duration_seconds':duration,'source_endpoint_samples':count,'source_sample_evidence':samples_evidence,'source_display_frames':display,'source_render_duration_seconds':display/fps,'quantized_gif_duration_seconds':gif['duration_seconds'],'gif_quantization_vs_render_ms':gif['duration_seconds']*1000-display/fps*1000,'source_loop_time':source.get('source_loop_time'),'source_wrap_raw':source.get('source_wrap_field'),'offline_endpoint_packaging':source.get('offline_endpoint_packaging'),'runtime_speed_multiplier':source.get('runtime_speed_multiplier','未取到'),'runtime_endpoint_rule':source.get('runtime_loop_endpoint_rule','未取到'),'gif':raw['gif'],'gif_sha256':raw['gif_sha256'],'gif_frames':gif['frame_count'],'gif_frame_durations_ms':gif['frame_durations_ms'],'gif_actual_metadata':gif,'contact_sheet':raw.get('all_frames_contact_sheet',raw['contact_sheet']),'evidence':raw['evidence'],'first_frame':raw['first_frame'],'middle_frame':raw['middle_frame'],'source_timeline_verification_claim':{k:raw[k] for k in raw if k.startswith('decoded_') and 'timeline' in k},'body_mesh_omissions':body_missing,'omitted_renderers':copy.deepcopy(omissions),'generic_shadow_omissions':copy.deepcopy(source.get('generic_shadow_omissions')),'initial_visible_emitting_PS_pending':ps,'total_source_particle_count':visibility.get('original_particle_count',visibility.get('source_particle_total',source.get('source_particle_count'))),'particle_nodes_pending':copy.deepcopy(particles),'extra_animators_unrestored':copy.deepcopy(visibility.get('extra_animators_unrestored',expected_v['extra_animators_unrestored'])),'legacy_animations_unrestored':copy.deepcopy(visibility.get('legacy_animations_unrestored',expected_v['legacy_animations_unrestored'])),'other_animation_components':copy.deepcopy(visibility.get('source_other_animation_components',source.get('source_other_animations'))),'initial_enabled_trails_pending':trail_count,'source_trail_nodes':copy.deepcopy(visibility.get('source_trails')),'source_model2D_or_CheYin_omissions':[copy.deepcopy(o) for o in omissions or [] if o.get('name','').startswith('CheYin') or any('/Model2D/' in t.get('path','') for t in o.get('source_targets',o.get('source_nodes',[])))],'track_restored':expected_v['track_restored'],'track_source':copy.deepcopy(source.get('track')),'material_features_pending':material_pending,'original_shader_equivalence_claimed':raw.get('original_shader_restored',False),'source_visibility_scope':visibility.get('scope',visibility.get('source_visibility_scope',expected_v['scope'])),'default_reference_only':default_ref,'counts_toward_skin_category':any(a['counts_toward_skin_category'] for a in derived),'alias_category_counts':derived,'counts_as_skin_completion':completion,'counts_as_skin_completion_source':'explicit original frozen candidate field' if completion is not None else 'not explicitly declared; root audits body/run/FX separately','complete_game_presentation_accepted':raw['complete_game_presentation_accepted'],'original_table':original_table,'original_limits':raw.get('limits'),'preserved_original_source_fields':source_fields,'frozen_files_sha256':copy.deepcopy(raw['frozen_files_sha256']),'provenance':{'manifest_path':mapped['source_manifest'],'manifest_sha256':mapped['source_manifest_sha256'],'selector':{'model':model,'key':raw['key']},'support_inputs':support,'original_source_record_keys':list(raw),'expert_mapping_path':str(MAP),'expert_mapping_sha256':sha(MAP)},'field_gaps':gaps}

def main(output):
    mapped=read(MAP);assert mapped['read_only'] and len(mapped['records'])==23
    for path,digest in mapped['fresh_source_files'].items():verify(path,digest,'exact_16_original_prefab_clip_files')
    assert len(mapped['fresh_source_files'])==16
    prepared={r['model']:r for r in read(PREPARED)['records']};lz_cpu=read(LZ_CPU);lz_delivery=read(LZ_DELIVERY);assert len(lz_delivery['records'])==15
    for path,digest in lz_delivery['frozen_batch_manifests_sha256'].items():verify(path,digest,'LastZ final-delivery batch consistency')
    records=[normalize(r,prepared,lz_cpu,lz_delivery) for r in mapped['records']];assert len({(r['project'],r['root_id']) for r in records})==23
    for record,mapping in zip(records,mapped['records']):
        original=fresh_source_record(mapping);evidence=read(record['evidence']);equal(record['original_animation_name'],mapping['source']['original_name'],'original animation/state name')
        record['geometry_source_type']={'dw_native':'original_mesh_CPU_native_skinning','lastz_native':'original_mesh_CPU_native_skinning','dw_source_r2':'original_mesh_bindpose_absolute_run_rebuilt_GLTF','dw_body_only':'original_world_GLTF_body_only'}[record['source_schema']]
        record['material_scope_from_frozen_evidence']=copy.deepcopy(evidence.get('material_scope',evidence.get('shader_scope')))
        record['source_rest_diagnostic_pending_visual']=copy.deepcopy(original.get('rest_diagnostic_pending_visual'))
        record['source_status']=original.get('status')
        record['source_derived_geometry_files']={k:copy.deepcopy(original[k]) for k in ['arrays','arrays_sha256','glb','glb_sha256','original_run_samples'] if k in original}
        if record['skeleton']['ancestor_world'] is None:record['field_gaps'].append('此冻结候选未声明原Animator祖先矩阵；保留null，已有source_basis_fit单列，不拿拟合矩阵冒充原祖先。')
    motions={r['motion_source_type'] for r in records};assert motions=={'AnimationClip','GPUSkinningAnimation'}
    for r,m in zip(records,mapped['records']):equal(r['aliases'],m['aliases_preserving_index_fields'],'original aliases/default values unchanged')
    refs=[r for r in records if r['default_reference_only']];assert len(refs)==1 and refs[0]['counts_as_skin_completion'] is False and refs[0]['counts_toward_skin_category'] is False
    bundles={b['local_path'] for r in records for b in [r['source_prefab_bundle'],r['source_motion_bundle']]};equal(bundles,set(mapped['fresh_source_files']),'exact16 bundle graph')
    result={'schema':'mixed_original_march_attachment_candidates_v1','generated_at':datetime.now().astimezone().isoformat(),'candidate_only':True,'formal_attachment_or_web_written':False,'scope':'DW remaining8 + LastZ15 source contracts only; not whole-library visual/online acceptance. Original media bytes preserved.','counts':{'physical_records':23,'DW':sum(r['project']=='dark_war_survival' for r in records),'LastZ':sum(r['project']=='lastz' for r in records),'default_reference_only':len(refs),'category_candidates':sum(r['counts_toward_skin_category'] for r in records),'explicit_skin_completion_true':sum(r['counts_as_skin_completion'] is True for r in records),'skin_completion_unknown':sum(r['counts_as_skin_completion'] is None for r in records),'source_display_frames':sum(r['source_display_frames'] for r in records),'actual_GIF_frames':sum(r['gif_frames'] for r in records),'original_endpoint_samples':sum(r['source_endpoint_samples'] for r in records)},'classification_policy':{'default_same_root':'WorldTroop aliases40000(true)/49900(false) retained verbatim; one default reference, not skin completion','LastZ':'Original kind行军外观 retained by explicit parent decision; original is_default retained. counts_toward_skin_category is independent from visual/FX acceptance and purchase/limited acquisition.','counts_as_skin_completion':'Only explicit original boolean retained; missing stays null. Root decides acceptance separately.','unknown_counts':'Unknown source counts remain null; no PS0/trail0/body0 inference.'},'checks':{'exact_original_bundle_count':16,'exact_original_bundle_SHA_all_match':True,'frozen_media_and_input_SHA_checks':list(CHECKED.values()),'frozen_and_source_unique_files_checked':len(CHECKED),'actual_GIF_metadata_reads':23,'LastZ_total_delivery_consistent':True,'source_IDs_opaque_strings':True,'source_inputs_or_media_modified':False,'new_network_bytes':0,'new_renderers_started':0},'input_provenance':{'expert_mapping':{'path':str(MAP),'sha256':sha(MAP)},'field_mapping_document':{'path':str(DOC),'sha256':sha(DOC)},'LastZ_final_frozen_delivery':{'path':str(LZ_DELIVERY),'sha256':sha(LZ_DELIVERY)}},'records':records}
    output=Path(output);allowed=ROOT/'美术资产/行军动作还原';assert output.parent==allowed and output.suffix=='.json';output.parent.mkdir(exist_ok=True,parents=True);output.write_text(json.dumps(canon(result),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');print(json.dumps({'output':str(output),'counts':result['counts'],'files_checked':len(CHECKED),'bytes':output.stat().st_size},ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',default=str(DEFAULT_OUTPUT));args=parser.parse_args();main(args.output)
