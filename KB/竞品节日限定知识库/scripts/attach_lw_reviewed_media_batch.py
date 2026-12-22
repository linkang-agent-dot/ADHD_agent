"""Attach an explicit frozen V28 replacement batch and default-city FX previews."""
import argparse,copy,hashlib,json,subprocess,zipfile
from pathlib import Path
from PIL import Image
from gallery_external_media import sha
from attach_lw_half_explicit_subset import web_safe_integers
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');O=C/'native_appearance_overlays.json'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');args=ap.parse_args();e=args.evidence_dir
 cfg=read(e/'batch.json');scope=read(e/'approved_scope.json');part=read(e/'keys.json');assert part['scope_SHA']==sha(e/'approved_scope.json')
 expected_D=cfg.get('expected_new_D',10);expected_replacements=cfg.get('expected_replacements',10)
 assert set(part['keys'])==set(scope['approved_keys']) and scope['new_A_B_C_D']==[0,0,0,expected_D]
 assert len(part['keys'])==expected_D+expected_replacements
 original=O.read_bytes();overlay=json.loads(original);index={r['key']:r for r in read(A/'八款游戏皮肤索引.json')['records']};checks={};actions=[]
 def checked(info,gif=False):
  p=Path(info['path']);assert p.is_file(),p;digest=sha(p);assert digest==info['sha256'],p;checks[str(p)]=digest
  v={'path':str(p),'sha256':digest,'bytes':p.stat().st_size}
  if gif:
   with Image.open(p) as im:
    duration=0
    for n in range(im.n_frames):im.seek(n);duration+=im.info.get('duration',0)
    v.update(width=im.width,height=im.height,frames=im.n_frames,duration_ms=duration)
   assert v['frames']>1 and duration==info['duration_ms']
  return v
 def snap(path,label):
  p=Path(path);raw=p.read_bytes();digest=hashlib.sha256(raw).hexdigest();dest=e/'inputs'/(label+'_'+digest+'.json')
  if dest.exists():assert dest.read_bytes()==raw
  else:dest.write_bytes(raw)
  checked({'path':str(p),'sha256':digest});return checked({'path':str(dest),'sha256':digest})
 authority=snap(scope['authority']['leader_dispatch'],'approval')
 supplements={k:checked(v) for k,v in scope['supplements'].items()}
 supplement=read(supplements['夜班补充PNG映射.json']['path']) if '夜班补充PNG映射.json' in supplements else None;supp_receipt=read(supplements['16100_PNG补取回执.json']['path']) if '16100_PNG补取回执.json' in supplements else None
 for source in scope['sources']:
  checked(source);manifest=read(source['path']);rows=[r for r in manifest['records'] if r['id'] in source['ids']];assert len(rows)==len(source['ids'])>0
  for row in rows:
   sid=row['id'];key='last_war-skin-'+sid;base=index[key];is_fix=source['role']=='lighting_replacement';assert base['game']=='Last War' and base['kind']==('主城外观' if is_fix else '主城特效')
   root=overlay[key]['native_resource_key'] if is_fix else base['resource_keys']['model_world'];prior=copy.deepcopy(overlay.get(key,{}))
   cover=checked(row['cover'],True);assert cover['duration_ms']<=6000 and cover['bytes']<=3*2**20 and row['cover']['speed']==1
   full_id=('lw-light-v28-full-' if is_fix else 'lw-cityfx-video-')+sid
   source_proof={'manifest':source,'record_id':sid,'authority':authority,'source_flags_modified':False,'original_flags':{k:row[k] for k in ['qualified','ready_for_gallery','leader_verdict','self_visual_review'] if k in row}}
   if is_fix and cfg.get('lw_replacement_policy_2127'):
    from lw_approved_media_replacement import attach
    out,action=attach(row,prior,source,scope,cfg['lw_replacement_policy_2127'],e,root,cover,checked)
    action['name']=base['name'];overlay[key]=out;actions.append(action)
    continue
   if is_fix:
    assert key in scope['replacement_keys'] and prior['original_world_proof']['leader_approved']
    assert prior['preview_image']['sha256']==row['old_cover']['sha256'];checked(row['old_cover'],True)
    assert row['preserve_existing_labels_and_configuration'] and row['source_bundles_match_old_native_SHA'] and row['source_shader_material_texture_changes'] is False
    assert row['native_visible_lights']>=1 and row['max_foreground_edge_pixels']==row['max_error_magenta_pixels']==0
    added_warning=scope.get('preview_warning_additions',{}).get(sid)
    if added_warning:
     assert added_warning=='主体偏小·待重取景' and not prior['preview_image'].get('quality_warning')
     source_proof['approved_preview_warning_addition']={'value':added_warning,'previous':prior['preview_image'].get('quality_warning'),'authority':authority,'scope':'Explicit batch authority requires the small-subject label; missing old label added only for this key.'}
    detail=checked(row['detail'],True);video=checked(row['mp4']);checked(row['comparison']);checked(row['cover_decoded'])
    frame_info=row['original_frames']
    if not Path(frame_info['path']).is_file():
     assert sid==supplement['id']==supp_receipt['id']=='16100' and frame_info['sha256']==supplement['original_frames']['sha256']==supp_receipt['original_frames']['sha256']
     assert supp_receipt['matches_frozen_original_frames_sha256'] and supp_receipt['first10_frozen_manifest_modified'] is False
     frame_info=supplement['original_frames']
    frames=checked(frame_info);old_frames_info=row['old_original_frames'];old_archive_available=Path(old_frames_info['path']).is_file()
    if old_archive_available:old_frames=checked(old_frames_info)
    else:
     assert sid in cfg.get('missing_old_frames_ids',[]),'Missing old PNG archive requires explicit batch scope'
     old_frames={**old_frames_info,'available':False,'bytes_rehashed_this_batch':False,'scope':'Historical archive SHA from prior accepted manifest; file unavailable. Old retained MP4 and frozen request/diagnostic metadata used below, not a reread of this archive.'}
    with zipfile.ZipFile(frames['path']) as z:
     qraw=z.read('capture_request.json');probe_raw=z.read('probe.json');done_raw=z.read('done.json');q=json.loads(qraw);probe=json.loads(probe_raw);done=json.loads(done_raw)
    ni_file=snap(Path(row['native_input'])/'input.json','light_native_input');ni=read(ni_file['path'])
    standard_apk='97ef21d289cdeabc39241d9a0ae892f0cfb5f3bebadb4ec8c1f85102ce4c7b3e';component_apk='ac286755e9e5cb5099a4d26c2faafedd2573c4f04a7b93dac43d7ff4875567d8'
    expected_apk=cfg.get('lighting_APK_by_id',{}).get(sid,standard_apk);assert ni['sha256']==row['source_apk_sha256']==expected_apk
    recovered_component_apk='371f515e5c34c69786626c7501cd92e9e662584137c9483e16ae1790ffa9df51'
    recovered_component=(expected_apk==recovered_component_apk and sid in cfg.get('recovered_png_component_pair_ids',[]) and sid in cfg.get('original_component_state_pair_ids',[]))
    recovered_preroll=(expected_apk==recovered_component_apk and sid in cfg.get('recovered_png_full_preroll_ids',[]))
    assert expected_apk==standard_apk or (expected_apk==component_apk and sid in cfg.get('original_component_state_pair_ids',[])) or recovered_component or recovered_preroll, 'Nonstandard APK needs a separately bound original-component proof'
    apk=checked({'path':str(Path(row['native_input'])/'LwCityOriginal.apk'),'sha256':ni['sha256']})
    if 'source_stage' not in ni:assert sid in cfg.get('minimal_native_input_ids',[]) and ni['revision']==cfg.get('lighting_native_revision_by_id',{}).get(sid,'V28-light-same-camera-'+sid) and ni['package']=='com.tap4fun.lwlight01a1f6a7'
    stage=snap(ni.get('source_stage') or cfg['lighting_source_stage'],'light_native_stage');sr=[v for v in read(stage['path'])['records'] if v['id']==sid];assert len(sr)==1 and sr[0]['old_record']['configured_root']==root
    request=snap(sr[0]['old_capture_request'],'old_capture_request');assert request['sha256']==sr[0]['old_capture_request_sha256'];old_q=read(request['path'])
    if old_archive_available:
     with zipfile.ZipFile(old_frames['path']) as z:old_probe=json.loads(z.read('probe.json'));old_frame_count=json.loads(z.read('done.json'))['frames']
    else:
     accepted=snap(prior['original_world_proof']['source_manifest']['path'],'prior_accepted_manifest');assert accepted['sha256']==prior['original_world_proof']['source_manifest']['sha256']
     old_record=next(v for v in read(accepted['path'])['records'] if v['id']==sid);assert old_record['configured_root']==root and old_record['cover']['sha256']==row['old_cover']['sha256'] and old_record['original_frames']['sha256']==old_frames_info['sha256']
     old_video=checked(old_record['original_render_frames_mp4']);assert old_video['sha256']==sr[0]['old_record']['original_render_frames_mp4']['sha256']
     retained_old_cycle={}
     if sid in cfg.get('retained_old_evidence_ids',[]):
      # Some accepted front-transfer deliveries retained full probe/done files, not a diagnostic.
      old_base=Path(old_record['original_evidence_directory']);assert old_base.resolve()==Path(sr[0]['old_capture_request']).parent.resolve()
      cycle_probe=snap(old_base/'probe.json','prior_retained_cycle_probe');cycle_done=snap(old_base/'done.json','prior_retained_cycle_done');old_probe=read(cycle_probe['path']);old_done=read(cycle_done['path'])
      assert str(old_probe['skinId'])==sid and old_probe['diagnosticOnly'] is False and old_probe['sourceCountsMatch'] and not old_probe['loadErrors']
      assert str(old_done['skinId'])==sid and old_done['done'] and old_done['failed'] is False and old_done['diagnosticOnly'] is False and old_done['capture_complete']
      assert old_done['frames']==old_probe['framesWritten']==row['frames']
      assert abs(old_done['captured_duration_seconds']-old_done['source_duration_seconds'])<0.0001
      assert abs(old_done['source_duration_seconds']-old_record['timeline_source_duration_seconds'])<0.0001
      for field in ['animators','directors','particles']:assert old_probe[field]==old_record['source_counts'][field]
      retained_old_cycle={'old_retained_cycle_probe':cycle_probe,'old_retained_cycle_done':cycle_done,'retained_files_rehashed':True,'probe_read_from_original_zip':False}
     else:
      diagnostic=snap(Path(sr[0]['old_capture_request']).parent/'diagnostic_probe.json','prior_diagnostic_probe');old_probe=read(diagnostic['path']);assert old_probe['skinId']==sid and old_probe['diagnosticOnly'] and old_probe['sourceCountsMatch'] and not old_probe['loadErrors']
      retained_old_cycle={'old_diagnostic_probe':diagnostic}
     streams=[]
     for info in [old_video,video]:
      ff=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,r_frame_rate,duration','-of','json',info['path']],capture_output=True,encoding='utf-8',errors='replace');assert ff.returncode==0,ff.stderr
      stream=json.loads(ff.stdout)['streams'][0];assert stream['r_frame_rate']=='12/1';streams.append(stream)
     old_frame_count=int(streams[0]['nb_frames']);assert old_frame_count==int(streams[1]['nb_frames'])
     video_meta=e/'inputs'/('prior_current_video_timing_'+sid+'.json');write(video_meta,{'old_video':old_video,'new_video':video,'old_stream':streams[0],'new_stream':streams[1],'scope':'Actual retained videos read now; constant12fps and identical frame count. Prior PNG unavailable; diagnostic probe is not a cycle completion receipt.'})
     source_proof['unavailable_old_png_evidence']={'prior_accepted_manifest':accepted,'old_retained_video':old_video,**retained_old_cycle,'video_timing':checked({'path':str(video_meta),'sha256':sha(video_meta)}),'old_cycle_probe_rehashed':bool(retained_old_cycle.get('retained_files_rehashed')),'old_png_rehashed':False}
    assert q['rootPath']==old_q['rootPath'] and q['rootBundle']==old_q['rootBundle'] and str(q['skinId'])==sid
    binding=lambda req:{v['name']:v['sha256'] for v in req['bundles']}
    assert binding(q)==binding(old_q) and done['frames']==old_frame_count==row['frames']==row['same_frame_timing_pairs']
    if expected_apk==component_apk:
     assert old_archive_available and q['originalScripts']==old_q['originalScripts']==['WorldBuildingAniEffect','SimpleAnimation']
     assert q['restoreSimpleAnimations'] and old_q['restoreSimpleAnimations'] and q['expectedSimpleAnimations']==old_q['expectedSimpleAnimations']==1
     for field in ['particles','animators','directors','simpleAnimations','worldEffects','missingScripts','requiredAnimatorsAdded']:assert probe[field]==old_probe[field],field
     assert probe['restoredScripts']==2 and probe['legacyAnimations']==0 and probe['sourceCountsMatch'] and old_probe['sourceCountsMatch']
     archives=[]
     for info in [old_frames,frames]:
      with zipfile.ZipFile(info['path']) as z:raw=z.read('frames.jsonl')
      dest=e/'inputs'/('component_frames_'+sid+'_'+hashlib.sha256(raw).hexdigest()+'.jsonl');dest.write_bytes(raw);archives.append((checked({'path':str(dest),'sha256':hashlib.sha256(raw).hexdigest()}),[json.loads(v) for v in raw.decode('utf-8-sig').splitlines() if v.strip()]))
     old_lines,new_lines=archives[0][1],archives[1][1];assert len(old_lines)==len(new_lines)==row['original_simple_state_pairs_checked']==row['frames']
     for n,(old_line,new_line) in enumerate(zip(old_lines,new_lines)):
      assert old_line['index']==new_line['index']==n
      for field in ['time_seconds','duration_seconds','actual_engine_time']:assert abs(old_line[field]-new_line[field])<0.00001,(n,field)
      assert old_line.get('originalAnimatorStates',[])==new_line.get('originalAnimatorStates',[]) and new_line.get('originalLegacyStates',[])==[]
      assert len(old_line['simpleStates'])==len(new_line['simpleStates'])==1
      old_state,new_state=old_line['simpleStates'][0],new_line['simpleStates'][0]
      for field in ['path','clip','wrapMode','playing','loop']:assert old_state[field]==new_state[field],(n,field)
      for field in ['time','length','speed']:assert abs(old_state[field]-new_state[field])<0.00001,(n,field)
      assert new_state['stateName']=='Default'
     host=snap(cfg['component_host_method_evidence'][sid],'component_host_method');host_info=read(host['path']);assert host_info['APK_SHA256']==expected_apk and host_info['pipeline_SHA256']=='44e3570dbdbc86c41c0c49fda1d333be219e275d606bc40bfd79b36d7a77eaad' and host_info['original_component_files_unchanged']==44 and host_info['added_autoplay'] is False
     bundles=[]
     for item in q['bundles']:
      source_bundle=next(v for v in sr[0]['native_bundles'] if Path(v['source']).name==item['name']);assert source_bundle['native_sha256']==item['sha256'] and source_bundle['original_sha256']==item['originalSha256'] and source_bundle['old_native_bytes_matched']
      bundles.append({'original':checked({'path':source_bundle['source'],'sha256':source_bundle['original_sha256']}),'unchanged_prior_native':checked({'path':str(Path(row['native_input'])/'original-bundles'/item['file']),'sha256':item['sha256']})})
     source_proof['original_component_state_pairs']={'pairs':len(old_lines),'old_frame_metadata':archives[0][0],'new_frame_metadata':archives[1][0],'Simple_Default_state_and_clock_unchanged':True,'source_bundles':bundles,'host_method_evidence':host,'host_evidence_scope':'R2 APK/pipeline identity only; media approval and state-pair proof are independently bound to this exact ID.','shader_material_texture_changes':False}
    elif recovered_component:
     assert old_archive_available and old_frames_info['new_container_not_original_deleted_ZIP'] is True
     recovery=snap(old_frames_info['recovered_original_PNG_provenance'],'recovered_original_png');rv=read(recovery['path']);assert rv['id']==sid and rv['archive_SHA256']==old_frames['sha256'] and rv['source_files_unchanged'] and rv['frame_count']==row['frames'] and rv['source_job']==old_frames_info['recovered_from_original_job']
     with zipfile.ZipFile(old_frames['path']) as z:
      for name,digest in rv['cycle_metadata_SHA256'].items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
      assert hashlib.sha256(z.read('source_receipt.json')).hexdigest()==rv['original_receipt_SHA256']
      for f in rv['frames']:
       raw=z.read('frames/'+f['file']);assert len(raw)==f['bytes'] and hashlib.sha256(raw).hexdigest()==f['sha256']
     for field in ['particles','animators','directors','simpleAnimations','missingScripts','requiredAnimatorsAdded']:assert old_probe[field]==probe[field],field
     derived_stage=read(stage['path']);stage_origins=[checked(v) for v in derived_stage.get('original_stages',[])];headers=[read(v['path']) for v in stage_origins if sid in read(v['path']).get('ids',[])]
     if not stage_origins:headers=[derived_stage]
     assert len(headers)==1 and q['comparisonPreflightFrames']==old_probe['preflightFrames']==probe['preflightFrames']==headers[0]['comparison_original_preflight_frames']
     archives=[]
     for info in [old_frames,frames]:
      with zipfile.ZipFile(info['path']) as z:raw=z.read('frames.jsonl')
      p=e/'inputs'/('recovered_component_frames_'+sid+'_'+hashlib.sha256(raw).hexdigest()+'.jsonl');p.write_bytes(raw);archives.append((checked({'path':str(p),'sha256':sha(p)}),[json.loads(v) for v in raw.decode('utf-8-sig').splitlines() if v.strip()]))
     old_lines,new_lines=archives[0][1],archives[1][1];assert len(old_lines)==len(new_lines)==row['frames']==row['original_simple_state_pairs_checked']==rv['frame_count']
     for n,(left,right) in enumerate(zip(old_lines,new_lines)):
      assert left['index']==right['index']==n
      for field in ['time_seconds','duration_seconds','actual_engine_time']:assert abs(left[field]-right[field])<.00001,(n,field)
      assert left['originalAnimatorStates']==right['originalAnimatorStates'] and len(left['simpleStates'])==len(right['simpleStates'])==1
      for l,r in zip(left['simpleStates'],right['simpleStates']):
       for field in ['path','clip','wrapMode','playing','loop']:assert l[field]==r[field],(n,field)
       for field in ['time','length','speed']:assert abs(l[field]-r[field])<.00001,(n,field)
     bundles=[]
     for b in q['bundles']:
      orig=next(v for v in sr[0]['native_bundles'] if Path(v['source']).name==b['name']);assert orig['native_sha256']==b['sha256'] and orig['original_sha256']==b['originalSha256'] and orig['old_native_bytes_matched']
      bundles.append({'original':checked({'path':orig['source'],'sha256':orig['original_sha256']}),'unchanged_prior_native':checked({'path':str(Path(row['native_input'])/'original-bundles'/b['file']),'sha256':b['sha256']})})
     source_proof['original_component_state_pairs']={'pairs':len(old_lines),'old_frame_metadata':archives[0][0],'new_frame_metadata':archives[1][0],'source_Simple_clip_state_and_clock_unchanged':True,'original_preflight_frames':probe['preflightFrames'],'source_bundles':bundles,'recovered_original_png':recovery,'legacy_archive_container_recreated':False,'old_original_PNG_bytes_rehashed':True,'scope':'Recovered genuine PNG bytes and original metadata/receipt from the original job; new ZIP container SHA is distinct from the retired archive. Only recorded Simple/Animator states and clocks compared; additional new-only state metadata is not claimed present in old data.','shader_material_texture_changes':False}
    elif recovered_preroll:
     from lw_recovered_preroll_proof import validate
     assert old_archive_available
     source_proof['original_component_state_pairs']=validate(row,sr[0],old_frames,frames,old_q,q,old_probe,probe,checked,snap,cfg.get('legacy_recovered_capture_variants',{}).get(sid),cfg.get('recovered_png_report_by_id',{}).get(sid))
    if row.get('source_pixel_boundary'):
     boundary=row['source_pixel_boundary'];review=row['source_pixel_review'];assert boundary['old_archive_sha256']==old_frames['sha256'] and boundary['source_job']==review['source_job']==old_frames_info['recovered_from_original_job']
     assert len(boundary['per_frame_coordinates'])==row['frames'] and max(map(len,boundary['per_frame_coordinates']))==boundary['max_old_exact_magenta_pixels']==review['max_exact_magenta_pixels_preserved']
     assert row['max_unmatched_exact_magenta_pixels']==row['max_error_magenta_pixels']==0 and review['native_material_gate_completed_whole_interval'] and review['source_pixels_changed'] is False
     frozen_review_runtime=checked(review['frozen_runtime']);source_proof['source_neon_review_preserved']={'original_pixel_boundary':boundary,'original_review':review,'original_frozen_runtime':frozen_review_runtime,'new_unmatched_exact_magenta_pixels':0,'new_error_shader_gate_waived':False,'source_pixels_modified':False,'scope':'Original neon review remains bound to the actual old job/PNG and frozen runtime; current code is not retroactive proof of the old capture.'}
    assert probe['missingScripts']==old_probe['missingScripts'] and probe['fixedComparisonCameraUsed'] and probe['nativeVisibleLights']>=1
    assert probe['colorSpace']=='Linear' and probe['pipelineShaderTag']=='UniversalPipeline' and not probe['loadErrors']
    receipt=snap(row['native_receipt'],'light_native_receipt');rc=read(receipt['path'])
    if 'status' in rc:
     assert rc['status']['state']=='passed' and rc['verify']['matches'] and rc['status']['id']==row['source_job'];runs=rc['observed_runs'];returned=rc['observed_return'];receipt_variant='wrapped_status_verify'
    else:
     assert rc['job']==row['source_job'] and rc['game_client_installed'] is False;runs=rc['runs'];returned=rc;receipt_variant='verbatim_device_receipt'
    assert returned['uninstall']=='Success' and returned['viewer_present_after'] is False
    assert any(v['id']==sid and v['captured'] and v['cycle_done']['failed'] is False and v['cycle_done']['capture_complete'] for v in runs)
    if 'color_approval_status' in ni:
     assert ni['color_approval_status']=='approved';method=snap(ni['color_approval_evidence'],'light_method_approval')
    else:
     assert sid in cfg.get('minimal_native_input_ids',[]) and row['lighting_method_approved'];method=snap(cfg['lighting_method_approval'],'light_method_approval');assert read(method['path'])['verdict']=='approved'
    source_proof.update(original_frames=frames,old_original_frames=old_frames,native_receipt=receipt,native_receipt_variant=receipt_variant,native_input=ni_file,source_stage=stage,frozen_APK=apk,method_approval=method,old_capture_request=request,old_missing_scripts_preserved=probe['missingScripts'],source_bundles_identical_to_prior=True)
    out=copy.deepcopy(prior);prior_file=e/'inputs'/('prior_overlay_'+sid+'.json');prior_file.write_bytes(json.dumps(prior,ensure_ascii=False,indent=2).encode('utf-8'));prior_file=checked({'path':str(prior_file),'sha256':sha(prior_file)})
    proof=copy.deepcopy(prior['original_world_proof']);proof['previous_approval']=copy.deepcopy(proof.get('approval'));proof['approval']={'path':authority['path'],'sha256':authority['sha256'],'scope_file':str(e/'approved_scope.json')}
    proof['lighting_media_replacement']={**source_proof,'prior_overlay':prior_file,'new_cover':cover,'new_full':detail,'new_video':video,'same_ID_and_configuration':True,'source_shader_material_texture_changes':False,'old_media_deleted':False}
    image=copy.deepcopy(prior['preview_image']);image.update(path=cover['path'],sha256=cover['sha256'],width=cover['width'],height=cover['height'],frames=cover['frames'])
    if added_warning:image['quality_warning']=added_warning
    items=[]
    for media in prior.get('additional_preview_media',[]):
     item=copy.deepcopy(media);item['label']='历史留档 · 修复前 · '+item['label'];items.append(item)
    oldcover=prior['preview_image'];history_id='lw-light-history-cover-'+sid
    items.append({'id':history_id,'path':oldcover['path'],'sha256':oldcover['sha256'],'mime':'image/gif','label':'历史留档 · 修复前封面','scope':'保留原批准版本与URL，不删除文件。','source_kind':'prior approved cover','source_evidence':prior['original_world_proof']})
    items.append({'id':full_id,**detail,'mime':'image/gif','label':'V28受光修复 · 原动画与特效完整展示区间','scope':'原资源与时序保持；原URP完整环境未重建，非原客户端实拍。','source_kind':'original resource V28 lighting capture','source_evidence':web_safe_integers(proof)})
    items.append({'id':'lw-light-v28-video-'+sid,**video,'mime':'video/mp4','label':'V28受光修复 · 完整原资源渲染帧MP4','scope':'原源不改；旧媒体在历史留档。','source_kind':'original resource V28 lighting capture','source_evidence':web_safe_integers(proof)})
    out.update(preview_image=image,original_world_proof=web_safe_integers(proof),additional_preview_media=items)
    warning=image.get('quality_warning','');assert bool(warning)==(sid in scope['quality_warning_ids']);start=row['cover_excerpt_start_seconds']
    full_seconds=detail['duration_ms']/1000
   else:
    assert not prior.get('original_world_proof',{}).get('leader_approved') and row['qualified'] and row['visual_reviewed'] and row['all_native_foreground_preserved'] and row['native_edge_pixels']==0
    assert row['original_native_pixels_modified'] is False and row['original_speed']
    video=checked(row['files']['detail.mp4']);frames=checked(row['files']['original_frames.zip']);checked(row['files']['cover.png'])
    assert row['files']['cover.gif']['sha256']==cover['sha256']
    probe_file=snap(row['native_probe'],'cityfx_native_probe');probe=read(probe_file['path']);audit=snap(row['native_audit'],'cityfx_native_audit');ar=read(audit['path']);request=snap(row['source_request'],'cityfx_source_request');q=read(request['path'])
    assert probe['skinId']==sid and probe['rootName']==root and root.lower()+'.prefab'==q['rootPath'].rsplit('/',1)[-1]
    assert probe['sourceCountsMatch'] and probe['hostMissingScripts']==0 and not probe['loadErrors']
    if probe['missingScripts']:
     assert q['originalScripts']==['SceneLODEffect'] and probe['missingScripts']==q['expectedManualLODCount']==1
     assert probe['replayedLODObjects']==len(q['lods'])>0
    else:assert q['expectedManualLODCount']==0
    assert probe['hostRenderers']>0 and probe['hostParticles']==probe['hostAnimators']==0 and probe['hostSourceVisualPath']=='ModelGo/Normal'
    assert probe['hostSourceRoot']==q['hostRootPath']=='assets/main/prefabs/building/building_10100035_world.prefab'
    assert probe['nativeVisibleLights']>=1 and probe['pipelineShaderTag']=='UniversalPipeline' and probe['colorSpace']=='Linear'
    assert q['fixedComparisonCamera'] and q['comparisonCameraEuler']=={'x':45,'y':0,'z':0} and q['comparisonCameraFOV']==10
    assert ar['max_edge_pixels']==0 and ar['frames']==row['source_frames']==probe['framesWritten']
    with zipfile.ZipFile(frames['path']) as z:
     probe_raw=z.read('probe.json');done_raw=z.read('done.json');done=json.loads(done_raw)
    assert hashlib.sha256(probe_raw).hexdigest()==probe_file['sha256']
    input_root=Path(row['source_request']).parent.parent;ni_file=snap(input_root/'input.json','cityfx_native_input');ni=read(ni_file['path']);apk=checked({'path':str(input_root/'LwCityOriginal.apk'),'sha256':ni['sha256']})
    source_proof.update(original_frames=frames,native_input=ni_file,frozen_APK=apk,probe=probe_file,native_audit=audit,source_request=request,default_host_root=probe['hostSourceRoot'],default_host_visual_child=probe['hostSourceVisualPath'],client_equipment_logic_verified=False)
    if q.get('originalZeroCapacityParticles'):
     assert sid=='40005' and ni['native_runtime_revision']=='R3' and manifest['R3_native_regression_id']=='40003'
     zero_file=snap(manifest['original_zero_capacity_source_audit'],'original_zero_capacity');zero=read(zero_file['path'])
     assert zero['id']==sid and len(q['originalZeroCapacityParticles'])==1
     spec=q['originalZeroCapacityParticles'][0];zr=[v for v in zero['renderers'] if v['path']==spec['path']];assert len(zr)==1;zr=zr[0]
     pr=[v for v in zr['render_components'] if v['type']=='ParticleSystemRenderer' and str(v['path_id'])==spec['sourceRendererPathId']];assert len(pr)==1
     assert pr[0]['fields']['m_Materials']==[{'m_FileID':0,'m_PathID':0}]
     pf=zr['particle_fields'];assert len(pf)==1 and pf[0]['InitialModule']['maxNumParticles']==0 and pf[0]['TrailModule']['enabled'] is False
     root_spec=next(v for v in q['bundles'] if v['name']==q['rootBundle']);assert root_spec['originalSha256']==zero['source_sha256'];checked({'path':zero['source'],'sha256':zero['source_sha256']})
     runtime_file=snap(scope['zero_runtime_manifest'],'R3_frozen_runtime');runtime=read(runtime_file['path']);assert runtime['APK_sha256']==ni['sha256'] and runtime['source_assets_modified'] is False
     frozen_sources=[]
     for rel,digest in runtime['source_files'].items():frozen_sources.append(checked({'path':str(Path(runtime['frozen_source'])/rel),'sha256':digest}))
     player=Path(runtime['frozen_source'])/'Assets/OriginalPreview/LwCityPlayer.cs';code=player.read_text(encoding='utf-8-sig')
     for token in ['ps.main.maxParticles!=0','ps.particleCount!=0','ps.trails.enabled','renderer.sharedMaterial!=null','renderer.trailMaterial!=null','if(SourceParticleWasZeroCapacity(pr,ps))continue;','CheckSourceMaterials();double hold=']:assert token in code
     receipt_path=Path(row['native_probe']).parents[2]/'receipt.json';assert receipt_path.is_file();regression=snap(receipt_path,'R3_regression_receipt');reg=read(regression['path']);assert reg['job']==row['job']
     assert all(v['captured'] for v in reg['runs']) and {v['id'] for v in reg['runs']}=={'40005','40003'}
     producer=checked(scope['producer_approved']);approved=read(producer['path']);assert approved['source_submission_sha256']==source['sha256'] and approved['records'][0]['files']==row['files']
     source_proof['original_zero_capacity']={'source_audit':zero_file,'source_bundle_sha256':zero['source_sha256'],'source_path':spec['path'],'source_renderer_path_id':spec['sourceRendererPathId'],'maxParticles':0,'trails_enabled':False,'source_null_material_preserved':True,'frozen_runtime':runtime_file,'frozen_sources':frozen_sources,'regression_receipt':regression,'approved_copy':producer,'full_material_gate_per_frame':True,'gate_scope':'原active Renderer材质检查分支；inactive不冒称执行','nonzero_missing_material_allowed':False}
    evidence=[{'component':name,'count':probe[field],'path':root,'source':probe_file,'scope':'原资源组件运行计数与源request一致；默认世界城体组合，不是行军特效。'} for name,field in [('ParticleSystem','particles'),('Animator','animators'),('PlayableDirector','directors')] if probe[field]>0];assert evidence
    proof={'schema':'original_city_fx_default_host_display_v1','source_key':key,'configured_root':root,'leader_approved':True,'accepted_native_display_interval':True,'city_fx_default_host':source_proof,'scope':row['display_scope'],'dynamic_evidence':evidence,'strict_random_pixel_phase_return_asserted':False}
    description=row['display_scope']+'；封面为已批高光节选，完整源区间MP4与原帧留档，不宣称严格随机粒子回相。'
    image={'path':cover['path'],'sha256':cover['sha256'],'width':cover['width'],'height':cover['height'],'frames':cover['frames'],'label':'原资源组合预览 GIF'+(' · 节选' if row['cover_excerpt'] else ''),'source_model':root,'binding_role':'original_city_fx_with_default_city','binding':root,'description':description,'quality_warning':'','display_note':'原特效＋默认城体·非原客户端装备实拍'}
    items=[{'id':full_id,**video,'mime':'video/mp4','label':'原特效＋默认城体 · 完整源区间MP4','scope':description,'source_kind':'original city FX default-host composition','source_evidence':web_safe_integers(proof)}]
    out=copy.deepcopy(prior);out.update(source_level='原主城动画与粒子还原 GIF',native_resource_key=root,original_world_proof=web_safe_integers(proof),preview_image=image,additional_preview_media=items,dynamic_review={'has_dynamic':'是','version':base['version'],'asset_path':root,'dynamic_evidence':evidence,'scope':description})
    out['asset_status']='已批原特效＋默认城体组合GIF；非原客户端装备实拍，不由资源存在反推当前在售。'
    warning='';start=row['cover_window_seconds'][0];full_seconds=row['duration_seconds'];detail=None
   assert done['done'] and done['failed'] is False and done['diagnosticOnly'] is False and done['capture_complete'] and str(done['skinId'])==sid
   assert done['frames']==row.get('frames',row.get('source_frames')) and abs(done['captured_duration_seconds']-done['source_duration_seconds'])<0.0001
   assert probe['sourceCountsMatch'] and str(probe['skinId'])==sid
   for label,raw in [('capture_probe',probe_raw),('capture_done',done_raw)]:
    dest=e/'inputs'/(label+'_'+sid+'_'+hashlib.sha256(raw).hexdigest()+'.json');dest.write_bytes(raw);source_proof[label]=checked({'path':str(dest),'sha256':sha(dest)})
   branch='lighting_media_replacement' if is_fix else 'city_fx_default_host'
   out['original_world_proof'][branch].update(capture_probe=source_proof['capture_probe'],capture_done=source_proof['capture_done'])
   if cover['duration_ms']/1000<full_seconds-0.02:out['approved_cover_excerpt']={'approved':True,'authority':scope['authority_label'],'wholecycle':False,'complete_original_cycle_approved':False,'speed_multiplier':1.0,'duration_seconds':cover['duration_ms']/1000,'source_kind':'original_resource_excerpt','full_emitter_interval_detail_seconds':full_seconds,'full_interval_label':'完整原资源展示区间','start_seconds':start}
   else:out.pop('approved_cover_excerpt',None)
   overlay[key]=out;actions.append({'key':key,'name':base['name'],'root':root,'role':source['role'],'cover':cover,'detail':detail,'video':video,'full_media_id':full_id,'cover_start_seconds':start,'full_seconds':full_seconds,'quality_warning':warning,'source_level':out['source_level'],'source_proof':web_safe_integers(source_proof),'prior_cover':prior.get('preview_image'),'prior_media':copy.deepcopy(prior.get('additional_preview_media',[]))})
 assert set(part['keys'])=={v['key'] for v in actions} and O.read_bytes()==original
 # Preview data changes only after all exact source versions pass preflight.
 if args.apply:
  assert not (e/'overlay_before.json').exists();(e/'overlay_before.json').write_bytes(original);write(O,overlay)
 assert sum(v['role']=='lighting_replacement' for v in actions)==expected_replacements and sum(v['role']=='city_fx_new' for v in actions)==expected_D
 packet={'result':'PASS','applied':args.apply,'approved_dispatch_count':len(actions),'attached_subset':len(actions),'approved_remaining_after_batch':0,'keys':part['keys'],'actions':actions,'source_SHA':checks,'new_A_B_C':[0,0,0],'new_A_B_C_D':scope['new_A_B_C_D'],'replacement_keys':scope['replacement_keys'],'mode':'mixed_reviewed_media'}
 write(e/('attachment.json' if args.apply else 'attachment-plan.json'),packet);print(json.dumps({'result':'PASS','applied':args.apply,'replacements':expected_replacements,'new_D':expected_D,'source_files':len(checks)},ensure_ascii=False))
if __name__=='__main__':main()
