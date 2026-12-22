"""Freeze an explicit visually reviewed SS batch; never writes the gallery/upstream ledgers."""
import argparse,hashlib,json,subprocess,zipfile,shutil
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageSequence,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--review',type=Path,required=True);ap.add_argument('--name',required=True);a=ap.parse_args();assert '/' not in a.name and '\\' not in a.name;note=read(a.review);assert note['visual_review']=='passed' and len(note['accepted'])==10
D=A/a.name;assert not D.exists();jobs=read(A/'作业.json')['jobs'];scope=read(A/'范围与进度.json');assigned={r['id']:r for r in scope['records']};accepted=note['accepted'];assert len({r['id'] for r in accepted})==10 and all(r['id'] in assigned and not assigned[r['id']]['qualified'] for r in accepted)
assert all(not assigned[r['id']].get('delegated_to') for r in accepted),'Released IDs cannot be delivered by this window'
records=[];proofs=[];seen=set();verified_jobs=set();at=datetime.now().astimezone().isoformat();cover_contact=Image.new('RGB',(1000,10*220),'#f4f4f4');native_contact=Image.new('RGB',(1000,10*220),'#f4f4f4');contact_font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',14)
for row_index,selection in enumerate(accepted):
 sid=selection['id'];job=jobs[selection['batch']];native=job['native_job'];encoded=job['encode_job'];source=Path(job['native_input']);encode_input=Path(job['encode_input']);N=Path(job.get('native_output',str(E/'原生作业'/native/'out')));local_encoding=job.get('encoding_kind')=='local';O=Path(job['local_encode_output']) if local_encoding else E/'导出作业'/encoded/'out';candidate=read(O/'manifest.json');record=json.loads(json.dumps(next(r for r in candidate['records'] if r['id']==sid)))
 if local_encoding:
  lp=Path(job['local_encode_receipt']);assert sha(lp)==job['local_encode_receipt_sha256'];lr=read(lp)
  assert encoded is None and lr['kind']=='local_encoding' and lr['AWM_job_id'] is None and lr['exit_code']==0 and lr['source_native_job']==native and sid in lr['ids']
  assert Path(lr['input']).resolve()==encode_input.resolve() and Path(lr['output_manifest']).resolve()==(O/'manifest.json').resolve() and sha(O/'manifest.json')==lr['output_manifest_sha256']
  assert sha(N/'receipt.json')==lr['source_native_receipt_sha256'] and lr['source_native_status']['state']=='passed' and lr['source_native_input_verify']['matches']
  for filename,digest in lr['input_files_sha256'].items():assert sha(encode_input/filename)==digest
  record.update(encoding_location='local',local_encode_run_id=lr['run_id'],local_encode_receipt=str(lp),local_encode_receipt_sha256=sha(lp),local_encoding_environment=lr['environment'])
  if job.get('native_artifact_recovery_receipt'):
   recovery_receipt=Path(job['native_artifact_recovery_receipt']);assert sha(recovery_receipt)==job['native_artifact_recovery_receipt_sha256']
   recovery_evidence=lr['native_artifact_collection_recovery'];assert recovery_evidence['sha256']==sha(recovery_receipt) and recovery_evidence['record']==read(recovery_receipt)
   assert recovery_evidence['record']['producer_job']==native and not recovery_evidence['new_recording'] and recovery_evidence['collection_status']['state']=='passed'
   record['native_artifact_collection_recovery']=recovery_evidence
 raw_root=N/sid/'cycle'
 completed_recovery=record.get('source_completed_capture_recovery')
 if completed_recovery:
  cr=completed_recovery;assert native=='20261120-084912-888537' and sid==cr['id']=='29201455' and cr['native_job']==native and cr['original_raw_folder']=='failure-outputs'
  rr=next(r for r in read(N/'receipt.json')['runs'] if r['id']==sid);assert rr['captured'] is False and rr['error']==cr['original_driver_error'] and rr['cycle_done']==cr['original_cycle_done'] and not rr.get('failure_fetch_error')
  assert cr['original_driver_captured_flag'] is False and cr['original_receipt_modified'] is False and cr['source_pixels_or_timing_changed'] is False and cr['new_capture'] is False
  assert 'tar' in rr['error'] and 'timed out after 300 seconds' in rr['error'] and rr['cycle_done']['done'] and not rr['cycle_done']['failed'] and not rr['cycle_done']['diagnosticOnly']
  raw_root=N/sid/'failure-outputs'
  for filename,key in [('done.json','source_done_sha256'),('probe.json','source_probe_sha256'),('frames.jsonl','source_frames_jsonl_sha256')]:assert sha(raw_root/filename)==cr[key]
  assert sha(N/'receipt.json')==cr['source_receipt_sha256'];done=read(raw_root/'done.json');assert done['done'] and not done['failed'] and not done['diagnosticOnly']
  assert len(list((raw_root/'frames').glob('frame_*.png')))==record['frames']==read(raw_root/'probe.json')['frames']
 if selection.get('cover_override_batch'):
  cj=jobs[selection['cover_override_batch']];cs=Path(cj['native_input']);ce=Path(cj['encode_input']);co=E/'导出作业'/cj['encode_job']/'out';cn=E/'原生作业'/cj['native_job']/'out';cr=next(r for r in read(co/'manifest.json')['records'] if r['id']==sid);cc=read(cs/'requests'/(sid+'-cycle.json'));basecfg=read(source/'requests'/(sid+'-cycle.json'))
  assert cc.get('evidencePurpose')=='cover_only_6s_original_speed_not_full_cycle' and cc['seconds']==6 and cr['full_details_required_before_qualification'] and cr['source_world_key']==record['source_world_key'];assert cc['full_details_source']['native_job']==native and cc['full_details_source']['encode_job']==encoded and record['native_interval_seconds']==cc['full_interval_original_request_seconds']==121
  for k in ['rootBundle','rootPath','bundles','cameraEuler','expectedParticles','expectedAnimators','expectedSprites','expectedScripts']:assert cc[k]==basecfg[k],('Source content differs between full interval and separate cover',k)
  for jid,inp in [(cj['native_job'],cs),(cj['encode_job'],ce)]:
   if jid not in verified_jobs:
    st=json.loads(subprocess.check_output([awm,'status',jid,'--json'],encoding='utf-8'));vf=json.loads(subprocess.check_output([awm,'verify',jid,'--dir',str(inp),'--no-git','--json'],encoding='utf-8'));assert st['state']=='passed' and vf['matches'];proofs.append({'status':st,'verify':vf,'separate_6s_cover_source':True});verified_jobs.add(jid)
  rc=read(cn/'receipt.json');assert rc['uninstall']=='Success' and not rc['viewer_present_after'] and not rc['game_client_installed'];assert cr['max_foreground_edge_pixels']==0 and cr['max_exact_magenta_pixels']==0 and cr['max_motion_pixels']>0 and cr['native_engine_time_max_error_s']<.015 and cr['capture_request_sha256']==sha(cs/'requests'/(sid+'-cycle.json'))
  newcover=dict(cr['cover']);newcover['path']=str(co/newcover['path']);assert sha(Path(newcover['path']))==newcover['sha256'];oldcover=dict(record['cover']);oldcover['path']=str(O/oldcover['path']);record.update(cover=newcover,superseded_wide_cover=oldcover,cover_start_native_frame=cr['cover_start_native_frame'],cover_label='封面另次6秒原速近景节选；详情为原121秒全区间宽景',separate_cover_note='封面另次6秒原速近景节选；详情为原121秒全区间宽景',cover_capture_is_separate_take=True,full_details_source_unchanged=True,cover_source_native_job=cj['native_job'],cover_source_encode_job=cj['encode_job'],cover_source_input=str(cs),cover_source_input_sha256=sha(cs/'input.json'),cover_source_capture_request_sha256=sha(cs/'requests'/(sid+'-cycle.json')),cover_source_record=cr,cover_details_composition_scope='Same original root/bundles/scripts/camera direction, different fixed camera framing and take. Full121s media/frames unchanged. Never claim6s is the complete cycle.')
 recovery=None
 if job.get('native_recovery_proof'):
  recovery_path=Path(job['native_recovery_proof']);assert sha(recovery_path)==job['native_recovery_proof_sha256'];recovery=read(recovery_path);assert recovery['original_job']==native and recovery['original_job_state']=='timeout' and not recovery['original_native_job_passed'] and recovery['backend_tool_uninstalled'];root=next(r for r in recovery['complete_roots'] if r['id']==sid);folder=N/sid/'cycle'
  for name,key in [('done.json','done_sha256'),('probe.json','probe_sha256'),('frames.jsonl','frames_jsonl_sha256')]:assert sha(folder/name)==root[key]
  done=read(folder/'done.json');assert done['done'] and not done['failed'] and not done['diagnosticOnly'];assert sha(source/'requests'/(sid+'-cycle.json'))==root['request_sha256'];assert sha(Path(recovery['native_log']))==recovery['native_log_sha256'] and recovery['backend_tool_uninstall_line'] in Path(recovery['native_log']).read_text(encoding='utf-8');assert sha(encode_input/'native/out/receipt.json')==job['encode_source_derived_cleanup_receipt_sha256']
  record.update(source_whole_native_job_state='timeout',source_whole_native_job_passed=False,source_root_completed_before_timeout=True,source_partial_recovery=recovery,source_partial_recovery_sha256=sha(recovery_path),provenance_note='整任务超时，本根原录制完整完成后回收；原始任务状态保留，后端卸载回执与完整原帧留档，不宣称整任务通过。')
 if job.get('archived_job_recertifications'):record.update(archived_service_job_recertifications=job['archived_job_recertifications'],historical_job_query_note='旧服务索引当前404；保原passed状态与verify归档，并以相同指纹新只读快照核当前原输入；新快照不是原录制/原编码。')
 for job_id,inp in ([(native,source)] if local_encoding else [(native,source),(encoded,encode_input)]):
  if job_id not in verified_jobs:
   cert=job.get('archived_job_recertifications',{}).get(job_id)
   if cert:
    cp=Path(cert['receipt']);assert sha(cp)==cert['sha256'];c=read(cp);assert c['original_job']==job_id and c['original_service_query_current_state']=='not-found HTTP404' and not c['fresh_snapshot_is_original_capture_or_encode'];oldstatus=Path(c['archived_passed_status']);oldverify=Path(c['archived_source_verify']);assert sha(oldstatus)==c['archived_passed_status_sha256'] and sha(oldverify)==c['archived_source_verify_sha256'];archived=read(oldstatus);assert archived['state']=='passed' and read(oldverify)['matches'];fresh=c['fresh_recertify_job'];status=json.loads(subprocess.check_output([awm,'status',fresh,'--json'],encoding='utf-8'));verify=json.loads(subprocess.check_output([awm,'verify',fresh,'--dir',str(inp),'--no-git','--json'],encoding='utf-8'));assert status['state']=='passed' and verify['matches'] and status['fingerprint']==archived['fingerprint']==c['original_fingerprint'];proofs.append({'original_job_id':job_id,'original_service_query_current_state':'not-found HTTP404','archived_original_status':archived,'fresh_no_media_snapshot_status':status,'fresh_original_input_verify':verify,'recertification_receipt':str(cp),'recertification_receipt_sha256':sha(cp),'fresh_job_is_not_original_capture_or_encode':True})
   else:
    status=json.loads(subprocess.check_output([awm,'status',job_id,'--json'],encoding='utf-8'));verify=json.loads(subprocess.check_output([awm,'verify',job_id,'--dir',str(inp),'--no-git','--json'],encoding='utf-8'));assert verify['matches'] and (status['state']=='passed' or (job_id==native and recovery is not None and status['state']=='timeout'));proofs.append({'status':status,'verify':verify,'whole_native_job_timeout_root_completed_recovery':bool(job_id==native and recovery)})
   verified_jobs.add(job_id)
 if native not in seen:
  receipt=read(encode_input/'native/out/receipt.json') if recovery else read(N/'receipt.json');assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'] and not receipt['game_client_installed'];seen.add(native)
 identity=read(source/'input.json');graph_identity=identity
 if job.get('encoding_subset_input'):
  subset=Path(job['encoding_subset_input']);graph_identity=read(subset/'input.json');assert local_encoding and sid in job['ids']
  assert lr['encoding_subset_input']==str(subset) and sha(subset/'batch.json')==lr['encoding_subset_batch_sha256']
  assert sha(subset/'requests'/(sid+'-cycle.json'))==sha(source/'requests'/(sid+'-cycle.json')) and graph_identity['sha256']==identity['sha256']
  record.update(original_subset_source_input=str(subset),original_subset_source_identity_sha256=sha(subset/'input.json'),joint_capture_input=str(source),joint_capture_input_sha256=sha(source/'input.json'))
 graph=Path(graph_identity['original_PPtr_closure']);assert sha(graph)==graph_identity['original_PPtr_closure_sha256'];cfgpath=source/'requests'/(sid+'-cycle.json');cfg=read(cfgpath);assert cfg['cameraEuler']=={'x':45,'y':45,'z':0} and record['capture_request_sha256']==sha(cfgpath)
 closure_supplement=None
 if source.name in ('ss_back_material3_r4_full','ss_back_nullslot2_r7'):
  supplement_path=A/'原空槽复用5根_正确原PPtr闭包补证.json';assert sha(supplement_path)=='4e504fed828ea4f98f778310af25e78baf6c5599380aef13950c81a4fbd4d737';supplement=next(r for r in read(supplement_path)['records'] if r['id']==sid and r['native_job']==native);assert Path(supplement['native_input']).resolve()==source.resolve() and supplement['native_identity_sha256']==sha(source/'input.json') and supplement['native_cycle_request_sha256']==sha(cfgpath);graph=Path(supplement['correct_closure_path']);assert sha(graph)==supplement['correct_closure_sha256'] and supplement['original_request_resource_inventory_and_timing_identical'] and supplement['zero_original_scripts'];closure_supplement={'proof':str(supplement_path),'proof_sha256':sha(supplement_path),'record':supplement,'inherited_host_input_preserved':True}
 graph_root=next(r for r in read(graph)['records'] if r['id']==sid);assert graph_root['resource_key']==cfg['rootPath'] and graph_root['all_original_PPtrs_resolved'],'Closure must contain this exact source root, not merely have a matching file SHA'
 if cfg.get('expectedOriginalNullMeshSlots'):
  authority=Path(selection['source_empty_slot_authority']);assert sha(authority)==selection['source_empty_slot_authority_sha256'];policy=read(authority)
  assert '13:56' in policy['authority'] and '空材质' in policy['qualification']
  slot_audit=Path(selection['source_empty_slot_audit']);assert sha(slot_audit)==selection['source_empty_slot_audit_sha256'];slots=next(x for x in read(slot_audit)['records'] if x['id']==sid)
  assert slots['source_assets_changed'] is False and slots['source_sha256']==sha(Path(slots['source']))
  assert sorted(x['key'] for x in slots['original_null_mesh_material_slots'])==sorted(cfg['expectedOriginalNullMeshSlots'])
  assert all(x['original_PPtr']=={'m_FileID':0,'m_PathID':0} for x in slots['original_null_mesh_material_slots'])
  assert sorted(read(raw_root/'probe.json')['originalNullMeshMaterialSlots'])==sorted(cfg['expectedOriginalNullMeshSlots'])
  record['source_empty_material_slots_as_is']={'authority':str(authority),'authority_sha256':sha(authority),'source_audit':str(slot_audit),'source_audit_sha256':sha(slot_audit),'slots':slots['original_null_mesh_material_slots'],'source_assets_changed':False}
  record['display_note']+='；原资源存在空材质槽·按原样展示'
 magenta_limit=0
 if selection.get('source_sparse_color_audit'):
  color_audit=Path(selection['source_sparse_color_audit']);assert sha(color_audit)==selection['source_sparse_color_audit_sha256'];color=read(color_audit)
  assert record.get('source_empty_material_slots_as_is') and color['id']==sid and color['native_job']==native
  assert color['probe_sha256']==sha(raw_root/'probe.json') and color['capture_request_sha256']==sha(cfgpath)
  assert color['max_exact_magenta_pixels']==record['max_exact_magenta_pixels']==max(x['exact_magenta_pixels'] for x in color['frames'])<=7
  magenta_limit=color['max_exact_magenta_pixels'];record['source_sparse_original_color_evidence']={'audit':str(color_audit),'sha256':sha(color_audit),'max_exact_magenta_pixels':magenta_limit,'source_pixels_repainted':False}
  record['display_note']+='；原彩色表面孤立纯洋红像素最多7/帧·原帧保留未涂改'
 assert record['max_foreground_edge_pixels']==0 and record['max_exact_magenta_pixels']<=magenta_limit and record['max_motion_pixels']>0 and record['native_engine_time_max_error_s']<.015
 assert cfg.get('evidencePurpose') not in ('cover_only_6s_original_speed_not_full_cycle','shader_day_calibration_only_not_full_period_delivery'),'Cover/calibration-only capture cannot be qualified as full source interval; verified full details are required'
 for key in ['cover','detail','mp4','original_frames']:
  info=record[key];p=O/info['path'];assert p.is_file() and sha(p)==info['sha256'];info['path']=str(p)
 if selection.get('cover_postprocess_manifest'):
  cp=Path(selection['cover_postprocess_manifest']);assert sha(cp)==selection['cover_postprocess_manifest_sha256'];cr=next(r for r in read(cp)['records'] if r['id']==sid);ce=cr['cover_postprocess_evidence']
  for key in ['detail','mp4','original_frames']:assert cr[key]['sha256']==record[key]['sha256'] and sha(Path(cr[key]['path']))==record[key]['sha256']
  assert ce['source_original_zip_sha256']==record['original_frames']['sha256'] and ce['framing_background_tolerance']==0 and ce['no_original_foreground_removed'] and not ce['new_capture'] and ce['full_details_unchanged']
  newcover=cr['cover'];assert sha(Path(newcover['path']))==newcover['sha256'] and newcover['speed']==1 and newcover['source_fps']==record['source_fps'] and newcover['decoded10ms_timeline_matches_quantized_native_frames']
  record.update(superseded_wide_cover=record['cover'],cover=newcover,cover_postprocess_evidence=ce,cover_postprocess_manifest=str(cp),cover_postprocess_manifest_sha256=sha(cp),cover_start_native_frame=ce['source_native_frames'][0],cover_crop_union_all_window_frames=ce['crop_original_coordinates'])
 assert record['cover']['bytes']<=3*2**20 and record['cover']['duration_ms']<=6000
 with Image.open(record['cover']['path']) as gif:
  frames=[f.convert('RGB') for f in ImageSequence.Iterator(gif)];assert len(frames)>1
  duration=sum(f.info.get('duration',0) for f in ImageSequence.Iterator(gif));assert duration==record['cover']['duration_ms']
  for col,idx in enumerate([0,len(frames)//3,2*len(frames)//3,len(frames)-1]):
   im=frames[idx].copy();im.thumbnail((235,190));cover_contact.paste(im,(col*250+(250-im.width)//2,row_index*220+25))
 with zipfile.ZipFile(record['original_frames']['path']) as z:
  names=sorted(n for n in z.namelist() if n.startswith('frames/frame_') and n.endswith('.png'));assert len(names)==record['frames']
  for name in (names[0],names[len(names)//2],names[-1]):assert hashlib.sha256(z.read(name)).hexdigest()==sha(raw_root/name)
  for col,idx in enumerate([0,len(names)//4,len(names)//2,3*len(names)//4,len(names)-1]):
   with z.open(names[idx]) as f:im=Image.open(f).convert('RGB')
   im.thumbnail((190,190));native_contact.paste(im,(col*200+(200-im.width)//2,row_index*220+25))
 for contact in [cover_contact,native_contact]:ImageDraw.Draw(contact).text((5,row_index*220+5),sid+' '+record['name']+' | '+selection.get('contact_note',selection.get('visual_note','self reviewed')),fill='black',font=contact_font)
 record.update(qualified=True,self_visual_review='passed',self_review_at=note['reviewed_at'],self_review_note=selection['visual_note'],warnings=selection.get('warnings',[]),retake_pending=bool(selection.get('warnings')),leader_verdict='pending',ready_for_gallery=False,source_native_job=native,source_encode_job=encoded,source_native_input=str(source),source_original_object_closure=str(graph),source_original_object_closure_sha256=sha(graph),host_provenance=identity,source_capture_producer='01a1f316',postprocessing_reviewer='01a1f32a',original_ordinal=assigned[sid]['ordinal'],default_appearance=False,acquisition_note='原配置Type='+record['configuration_evidence']['Type']+'；是否在售未证',cover_note='节选，完整原生记录区间见详情；不宣称随机粒子严格回相')
 if selection['batch'].startswith('own_'):record['source_capture_producer']='01a1f32a'
 if job.get('capture_producer'):record['source_capture_producer']=job['capture_producer']
 if closure_supplement:record['source_closure_correction']=closure_supplement
 runtime_probe_path=raw_root/'probe.json';runtime_probe=read(runtime_probe_path)
 if any(s.endswith('::NightElement') for s in cfg.get('expectedScripts',[])):
  keys=['nightScope','nightEnable','nightDisable','nightRefresh','nightUnload','nightAssetRequests'];assert all(k in runtime_probe for k in keys) and runtime_probe['nightAssetRequests']==0
  record['original_Night_runtime_evidence']={k:runtime_probe[k] for k in keys};record['original_Night_runtime_evidence'].update(probe=str(runtime_probe_path),probe_sha256=sha(runtime_probe_path),source_prefab_active_states_preserved=True,world_day_night_Show_Hide_invoked=False)
  state_note='原prefab默认激活状态预览·未触发世界昼夜切换'
  record['original_component_runtime_note']=state_note+('；本区间Night未收到OnEnable调用' if runtime_probe['nightEnable']==0 else '');record['display_note']=record.get('display_note','')+'；'+state_note
  for k in ['originalNightTypeStates','nightCorrectTypeCalls','hostScreenSleepTimeout']:
   if k in runtime_probe:record['original_Night_runtime_evidence'][k]=runtime_probe[k]
  if identity.get('original_Night_unknown_enum_preserved'):assert runtime_probe['nightCorrectTypeCalls']==0 and runtime_probe['originalNightTypeStates'],'Source unknown enum preview must not invoke host type correction'
 if any(s.endswith('::GameEventReceiver') for s in cfg.get('expectedScripts',[])):
  event_keys=['eventScope','eventAwake','eventUpdate','eventLate','eventMecanimConstruct','eventMecanimLate','eventRejected','originalEventStates'];assert all(k in runtime_probe for k in event_keys)
  assert runtime_probe['eventRejected']==0 and runtime_probe['eventUpdate']>0 and runtime_probe['eventLate']>0 and runtime_probe['eventMecanimLate']>0
  receiver_count=sum(s=='Assembly-CSharp::GameEventReceiver' for s in cfg['expectedScripts']);assert len(runtime_probe['originalEventStates'])==receiver_count and runtime_probe['eventAwake']>=receiver_count and runtime_probe['eventMecanimConstruct']>=receiver_count
  assert all('skillNull=True' in s for s in runtime_probe['originalEventStates'])
  semantic=read(source/'semantic-source.json');assert semantic['variant']=='R11_original_event_free_Mecanim_default' and sid in semantic['ids']
  assert sha(source/'semantic-source.json')==identity['semantic_source_sha256']
  exact_path=E/'GameEvent4/精确引用片段事件与绑定审计.json';assert sha(exact_path)==semantic['method_evidence'][str(exact_path)]
  exact=next(r for r in read(exact_path)['records'] if r['id']==sid);assert all(not c['events'] and not c['mono_bindings'] for c in exact['clips'])
  record['original_GameEvent_runtime_evidence']={k:runtime_probe[k] for k in event_keys};record['original_GameEvent_runtime_evidence'].update(probe=str(runtime_probe_path),probe_sha256=sha(runtime_probe_path),exact_original_clip_audit=str(exact_path),exact_original_clip_audit_sha256=sha(exact_path),host_manual_Play_invoked=False,external_GameSkill_supplied=False)
  record['display_note']+='；原事件组件默认分支预览·未注入技能或外部触发·非完整游戏角色等价'
 if identity.get('neutral_main_light_preview'):
  sempath=source/'semantic-source.json';assert sha(sempath)==identity['semantic_source_sha256'];semantic=read(sempath);assert semantic['variant']=='R13_neutral_main_light_original_per_object_flags'
  for evidence in semantic['method_evidence']:assert sha(Path(evidence['path']))==evidence['sha256']
  assert runtime_probe['pipelinePerObjectFlags']==0x51b and runtime_probe['pipelineVisibleLights']>=1 and note['ordinary_regression_reviewed']=='29201145'
  assert not record.get('regression_only'),'A regression root is not new qualification'
  record['neutral_main_light_runtime_evidence']={k:runtime_probe[k] for k in ['pipelinePerObjectFlags','pipelineVisibleLights','originalPrerollFrames']};record['neutral_main_light_runtime_evidence'].update(probe=str(runtime_probe_path),probe_sha256=sha(runtime_probe_path),original_resources_changed=False,original_world_environment_asserted=False)
 if identity.get('u2d_original_inactive_scope'):
  sempath=source/'semantic-source.json';assert sha(sempath)==identity['semantic_source_sha256'];semantic=read(sempath);assert semantic['variant']=='R14b_original_inactive_U2D_with_exact_HUD_sorting' and sid in semantic['ids']
  for evidence in semantic['method_evidence']:assert sha(Path(evidence['path']))==evidence['sha256']
  assert identity['source_scripts_removed'] is False and identity['source_original_resources_changed'] is False
  assert len(cfg['sourceInactiveU2D'])==runtime_probe['u2dCount']==2 and len(cfg['sourceInactiveSorting'])==4
  assert runtime_probe['u2dWidgetConstruct']>=2 and runtime_probe['u2dSpriteConstruct']>=1 and runtime_probe['u2dTextConstruct']>=1 and runtime_probe['u2dRejectedCallbacks']==0
  assert len(runtime_probe['originalU2DStates'])==2 and all('active=False' in state for state in runtime_probe['originalU2DStates'])
  assert len(runtime_probe['originalInactiveSortingStates'])==4 and all('active=False' in state for state in runtime_probe['originalInactiveSortingStates'])
  assert runtime_probe['originalSortingOrderStartCalls']==runtime_probe['originalSortingOrderUpdateCalls']==0
  record['original_inactive_U2D_runtime_evidence']={k:runtime_probe[k] for k in ['u2dScope','u2dWidgetConstruct','u2dSpriteConstruct','u2dTextConstruct','u2dRejectedCallbacks','u2dCount','originalU2DStates','originalInactiveSortingStates','originalSortingOrderStartCalls','originalSortingOrderUpdateCalls']}
  record['original_inactive_U2D_runtime_evidence'].update(probe=str(runtime_probe_path),probe_sha256=sha(runtime_probe_path),source_fields_checked_each_frame=True,source_inactive_ancestry_preserved=True,full_active_UI_lifecycle_equivalence_asserted=False)
  record['display_note']='原资源默认激活形态·原禁用名称栏未展示，原UI主动功能未还原'
 if identity.get('hostScreenSleepTimeout'):assert runtime_probe['hostScreenSleepTimeout']==-1;record['host_environment']={'screen_sleep_timeout':-1,'scope':'Own tool active period only; no persistent Android setting'}
 if record.get('separate_cover_note'):record['cover_note']=record['separate_cover_note']
 original=assigned[sid];assert original.get('has_dynamic') is True and Path(original['original_source_path']).is_file() and sha(Path(original['original_source_path']))==original['original_source_sha256'];record.update(has_dynamic=True,dynamic_verdict='有动态',dynamic_evidence=original['dynamic_evidence'],source_path=original['original_source_path'],source_sha256=original['original_source_sha256'],qualification_gaps=record['warnings'])
 audit_path=A/'后半原prefab动态审计.json';original_audit=next(r for r in read(audit_path)['records'] if r['id']==sid);legacy=original_audit.get('original_legacy_animations',[])
 if legacy:
  assert original_audit['source_sha256']==original['original_source_sha256']
  autoplay=any(r['original_tree']['m_Enabled'] and r['original_tree']['m_PlayAutomatically'] for r in legacy)
  record['original_legacy_animation_evidence']={'original_components':legacy,'source_audit':str(audit_path),'source_audit_sha256':sha(audit_path),'original_source_sha256':original_audit['source_sha256'],'original_autoplay_configured':autoplay,'host_manual_Animation_Play_invoked':False,'runtime_legacy_state_clock_recorded':False,'map_default_loop_asserted':False}
  record['display_note']+='；原资源默认启播片段预览，地图默认循环未证' if autoplay else '；原Legacy组件状态保留，地图激活与循环未证'
 if selection.get('source_sprite_audit'):
  sprite_path=Path(selection['source_sprite_audit']);sprite=read(sprite_path);assert sprite['id']==sid and sprite['native_input']==str(source) and sprite['input_sha256']==sha(source/'input.json') and sprite['request_sha256']==sha(cfgpath) and sprite['original_assets_changed'] is False
  record['original_sprite_color_audit']={'proof':str(sprite_path),'sha256':sha(sprite_path),'original_images_and_tints_preserved':True,'reviewed_with_actual_GIF':True}
 record['combined_media_sha256']=hashlib.sha256(''.join(record[k]['sha256'] for k in ['cover','detail','mp4','original_frames']).encode()).hexdigest();records.append(record)
D.mkdir();cover_contact.save(D/'封面实际解码接触表.png');native_contact.save(D/'原区间接触表.png');write(D/'自验.json',{'at':at,'review':note,'job_proofs':proofs,'no_source_pixels_repainted':True,'original_client_world_camera_asserted':False})
for r in records:write(D/'逐款JSON'/(r['id']+'.json'),r)
m={'at':at,'game':'SS','ids':[r['id'] for r in records],'records':records,'configuration_count':10,'appearance_count':10,'qualified_count':10,'leader_accepted_count':0,'leader_pending_count':10,'ready_for_gallery':False,'new_A_B_C':[10,0,0],'contact_sheet':str(D/'封面实际解码接触表.png'),'contact_sheet_sha256':sha(D/'封面实际解码接触表.png'),'native_contact_sheet':str(D/'原区间接触表.png'),'native_contact_sheet_sha256':sha(D/'原区间接触表.png'),'self_review':str(D/'自验.json'),'shared_gallery_modified':False};write(D/'manifest.json',m)
(D/'README.md').write_text('# SS后半：10款自验通过，待leader\n\n精确ID：'+','.join(m['ids'])+'。\n\nSS已批v4同管线：原Shader/PS/Animator，Gamma/GLES3与原Sprite平面45/45正交预览；非已证原客户端机位/完整环境。封面原速6秒、每款≤3MiB，标节选；全长GIF/MP4/PNG ZIP在manifest所列E盘。原区间与实际GIF解码接触表同目录。原生录制来源以逐款source_capture_producer为准；本窗完成本批编码和自验，新增仅本次计一次。小主体逐款保标签。未获leader批准，ready=false；冻结manifest不改写，批准另出。\n',encoding='utf-8')
for r in records:
 item=assigned[r['id']];previous={k:item[k] for k in ['native_blocker','visual_blocker','qualification_gap'] if item.get(k)}
 if previous:item.setdefault('resolved_prior_gaps',[]).append({'resolved_by':str(D/'manifest.json'),'prior':previous})
 item.update(qualified=True,state='self_reviewed_leader_pending',media_record=str(D/'逐款JSON'/(r['id']+'.json')),manifest=str(D/'manifest.json'),warnings=r['warnings'],native_blocker=None,visual_blocker=None,qualification_gap=None)
readme=D/'README.md';readme.write_text(readme.read_text(encoding='utf-8').replace('SS已批v4同管线','SS原生管线（逐款宿主版本及原方法证据见JSON）').replace('原生录制由01a1f316完成，本窗复用其冻结原帧编码和自验','原生录制生产者依逐款JSON列明，本窗编码与自验'),encoding='utf-8')
scope.update(at=at,qualified_count=sum(bool(r['qualified']) for r in scope['records']),ready_count=sum(bool(r['ready_for_gallery']) for r in scope['records']));scope.setdefault('review_batches',[]).append({'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json'),'ids':m['ids']});write(A/'范围与进度.json',scope)
contacts=R/'美术资产/审查接触表/20261120/A主城_01a1f32a';contacts.mkdir(parents=True,exist_ok=True);shutil.copyfile(D/'封面实际解码接触表.png',contacts/(a.name+'_封面.png'))
print(json.dumps({'manifest':str(D/'manifest.json'),'sha256':sha(D/'manifest.json'),'ids':m['ids'],'max_cover_MiB':max(r['cover']['bytes'] for r in records)/2**20,'qualified_total':scope['qualified_count']},ensure_ascii=False))
