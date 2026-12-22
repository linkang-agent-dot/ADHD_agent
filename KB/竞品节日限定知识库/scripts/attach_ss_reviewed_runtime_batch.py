"""Attach frozen mixed R10/R11 default-runtime media; separate cover takes stay separate.

Approval binds exact source/media, never promotes original qualification/ready flags.
"""
import argparse,copy,hashlib,json,zipfile
from pathlib import Path
from PIL import Image
from attach_ss_city_explicit_batch import read,write,refresh_stats,prior_indexed_reference,ROOT,ART,CACHE
from attach_lw_half_explicit_subset import web_safe_integers
from gallery_external_media import sha
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');scope=read(e/'approved_scope.json');part=read(e/'keys.json');assert part['scope_SHA']==sha(e/'approved_scope.json');mp=Path(scope['source_manifest_snapshot']);assert sha(mp)==scope['source_manifest_snapshot_SHA'];m=read(mp);rows=[r for r in m['records'] if r['key'] in part['keys']];assert len(rows)==part['expected_count'];op=CACHE/'native_appearance_overlays.json';apath=ART/'核心三类_has_dynamic_缓存扫描_20261119.json';obytes=op.read_bytes();abytes=apath.read_bytes();overlay=json.loads(obytes);audit=json.loads(abytes);audits={r['key']:r for r in audit['records']};index={r['key']:r for r in read(ART/'八款游戏皮肤索引.json')['records']};checks={str(mp):sha(mp)};actions=[]
 def checked(info):
  p=Path(info['path']);assert p.is_file(),p;h=sha(p);assert h==info['sha256'],p;checks[str(p)]=h
  if info.get('bytes') is not None:assert p.stat().st_size==info['bytes']
  return dict(path=str(p),sha256=h,bytes=p.stat().st_size)
 def snap(path,label):
  p=Path(path);h=sha(p);checked(dict(path=str(p),sha256=h));q=e/'inputs'/(label+'_'+h+'.json')
  if not q.exists():q.write_bytes(p.read_bytes())
  return checked(dict(path=str(q),sha256=h))
 def gif(info):
  x=checked(info)
  with Image.open(x['path']) as im:
   ms=0
   for n in range(im.n_frames):im.seek(n);ms+=im.info.get('duration',0)
   x.update(width=im.width,height=im.height,frames=im.n_frames,duration_ms=ms)
  assert ms==info['duration_ms'] and x['frames']>1;return x
 def capture(info,request_sha,sid,world,cr,count):
  f=checked(info)
  with zipfile.ZipFile(f['path']) as z:
   raw=z.read('capture_request.json');prraw=z.read('probe.json');done=json.loads(z.read('done.json'));q=json.loads(raw);pr=json.loads(prraw);names=[n for n in z.namelist() if n.startswith('frames/') and n.endswith('.png')]
  assert hashlib.sha256(raw).hexdigest()==request_sha and str(q['skinId'])==sid and world.lower() in q['rootPath'].lower();assert set(int(Path(b['file']).stem) for b in q['bundles'])==set(cr['logical_bundle_ids']);assert pr['rootName']==world and pr['missingScripts']==0 and not pr['loadErrors'] and pr['loaded']==cr['bundle_count'];assert len(names)==pr['frames']==count and done['done'] and not done['failed'] and not done['diagnosticOnly']
  qp=e/'inputs'/('ss_capture_request_'+sid+'_'+request_sha+'.json');qp.write_bytes(raw);pp=e/'inputs'/('ss_probe_'+sid+'_'+hashlib.sha256(prraw).hexdigest()+'.json');pp.write_bytes(prraw)
  return f,q,pr,checked(dict(path=str(qp),sha256=request_sha)),checked(dict(path=str(pp),sha256=sha(pp)))
 for row in rows:
  sid=row['id'];key=row['key'];base=index[key];world=row['source_world_key'];conf=row['configuration_evidence'];prior=copy.deepcopy(overlay.get(key,{}));revision=bool(prior.get('original_world_proof',{}).get('leader_approved'));assert revision==(sid in cfg.get('replacement_ids',[]));assert row['qualified'] and not row['default_appearance'];assert base['project']=='State_of_Survival' and base['kind']=='主城外观' and str(base['skin_id'])==str(conf['InternalId'])==sid and conf['Image'] in base['image_keys'] and world==conf['Image']+'_kingdom'
  closure=snap(row['source_original_object_closure'],'ss_original_closure');assert closure['sha256']==row['source_original_object_closure_sha256'];cr=next(v for v in read(closure['path'])['records'] if str(v['id'])==sid);assert cr['resource_key']==world and cr['all_original_PPtrs_resolved'] and cr['entire_selected_bundle_bytes_unchanged'];ni_file=snap(Path(row['source_native_input'])/'input.json','ss_native_input');ni=read(ni_file['path']);assert ni['original_bundles_unchanged'] and ni['source_scripts_removed'] is False and ni['original_prefab_bytes_unchanged'] and ni['build_result']['result']=='Succeeded' and ni['build_result']['errors']==0
  scripts=snap(ni['original_script_closure'],'ss_original_scripts');assert scripts['sha256']==ni['original_script_closure_sha256'];sem_file=snap(ni['semantic_source'],'ss_semantics');assert sem_file['sha256']==ni['semantic_source_sha256'];sem=read(sem_file['path']);methods=[]
  if isinstance(sem['method_evidence'],dict):
   for path,digest in sem['method_evidence'].items():checked(dict(path=path,sha256=digest));methods.append(snap(path,'ss_method'))
  else:
   f=snap(sem['method_evidence'],'ss_method');assert f['sha256']==sem['method_evidence_sha256'];methods.append(f)
  method=e/'inputs'/('ss_methods_'+sid+'.json');write(method,dict(methods=methods,source_semantics=sem_file,source_flags_modified=False));method_info=checked(dict(path=str(method),sha256=sha(method)))
  runtime=[]
  for path,digest in ni['runtime_source_files'].items():
   p=Path(row['source_native_input'])/path;assert p.resolve().is_relative_to(Path(row['source_native_input']).resolve());runtime.append(checked(dict(path=str(p),sha256=digest)))
  apks=list(Path(row['source_native_input']).glob('*.apk'));assert len(apks)==1;apk=checked(dict(path=str(apks[0]),sha256=ni['sha256']))
  cover=gif(row['cover']);detail=gif(row['detail']);video=checked(row['mp4']);assert cover['bytes']<=3*2**20 and cover['duration_ms']<=6000 and row['cover']['speed']==row['detail']['speed']==1;frames,q,pr,qfile,pfile=capture(row['original_frames'],row['capture_request_sha256'],sid,world,cr,row['frames']);assert pfile['sha256']==row['original_native_probe_sha256'];assert row['native_engine_time_max_error_s']<.001 and row['max_foreground_edge_pixels']==row['max_exact_magenta_pixels']==0
  for b in q['bundles']:checked(dict(path=str(Path(row['source_native_input'])/'original-bundles'/b['file']),sha256=b['sha256']))
  assert pr['fxManagerInitialized'] is False and pr['fxManualPlay']==0
  event=row.get('original_GameEvent_runtime_evidence')
  if event:
   assert not event['host_manual_Play_invoked'] and not event['external_GameSkill_supplied'] and event['eventRejected']==pr['eventRejected']==0
   for field in ['eventAwake','eventUpdate','eventLate','eventMecanimConstruct','eventMecanimLate','originalEventStates']:assert event[field]==pr[field]
   ev=snap(event['exact_original_clip_audit'],'ss_event_clips');assert ev['sha256']==event['exact_original_clip_audit_sha256'];checked(dict(path=event['probe'],sha256=event['probe_sha256']))
  if row.get('original_FX_runtime_evidence'):
   for field,value in row['original_FX_runtime_evidence'].items():assert pr[field]==value
  origin=row['source_manifest_origin'];checked(origin);original_row=next(v for v in read(origin['path'])['records'] if v['key']==key);assert original_row=={k:v for k,v in row.items() if k!='source_manifest_origin'}
  warning='主体偏小·待重取景' if sid in scope['quality_warning_ids'] else '';description=row['display_note']+'；'+row['acquisition_note']+'；原资源默认态，世界环境/游戏内品质与外部事件等价未证。';note=row.get('cover_note') or '';start=row['cover_start_native_frame']/row['source_fps'];separate=None
  if row.get('cover_capture_is_separate_take'):
   csr=row.get('cover_source_record') or row['cover_update_source_record'];assert csr['id']==sid and csr['source_world_key']==world and csr['cover']['sha256']==cover['sha256'];cf=dict(csr['original_frames'],path=str(Path(row['cover']['path']).parent/Path(csr['original_frames']['path']).name));cf,cq,cp,cqfile,cpfile=capture(cf,csr['capture_request_sha256'],sid,world,cr,csr['frames']);start=csr['cover_start_native_frame']/csr['source_fps'];assert row['full_details_source_unchanged']
   ci_path=Path(row.get('cover_source_input') or cfg['cover_input_by_id'][sid])/'input.json';ci=snap(ci_path,'ss_cover_input');cin=read(ci['path']);assert cin['original_bundles_unchanged'];assert ci['sha256']==row.get('cover_source_input_sha256',cfg.get('cover_input_sha_by_id',{}).get(sid,ci['sha256']))
   for b in cq['bundles']:checked(dict(path=str(ci_path.parent/'original-bundles'/b['file']),sha256=b['sha256']))
   separate=dict(same_take_as_details=False,display_note=note,cover_native_input=ci,cover_native_frames=cf,cover_capture_request=cqfile,cover_probe=cpfile,full_details_source_unchanged=True,scope='另次原速6秒近景封面；详情保原完整区间，非同次捕获。')
  proof=dict(schema='ss_original_world_native_display_v1',source_key=key,configured_root=world,source_game='SS',display_game='State of Survival',configuration_evidence=conf,configuration_source=dict(path=base['source'],sha256=sha(base['source'])),original_object_closure=cr,closure_source=closure,source_native_input=ni_file,original_input_qualification=ni.get('qualification'),capture_request=web_safe_integers(q),capture_request_source=qfile,original_frames=frames,native_interval_seconds=row['native_interval_seconds'],Animator_clocks=row['Animator_clocks'],camera_euler=row['preview_camera_euler'],source_manifest=dict(path=str(mp),sha256=sha(mp),original_path=cfg['source_manifest']),original_submission_manifest={**origin,'record_key':key,'original_row_unchanged':True},approval=dict(path=scope['authority']['leader_dispatch'],sha256=sha(scope['authority']['leader_dispatch'])),leader_approved=True,accepted_native_display_interval=True,game_client_recording=False,strict_random_pixel_phase_return_asserted=False,scope=description,frozen_capture_APK=apk,restored_original_scripts=dict(script_closure=scripts,semantic_source=sem_file,original_method_evidence=method_info,runtime_sources=runtime,source_flags_modified=False),source_default_runtime_evidence=dict(original_probe=pfile,original_GameEvent_evidence=event,source_FXManager_initialized=False,manual_play_invoked=False,world_runtime_equivalence_asserted=False))
  if separate:proof['separate_cover_take']=separate
  oldcover=prior.get('preview_image');full_id='ss-native-full-'+sid;history_id='ss-prior-cover-'+sid+'-'+oldcover['sha256'][:12] if revision else None;out=copy.deepcopy(prior)
  image={**cover,'label':row['cover_label'],'source_model':world,'binding':world,'binding_role':'original_world_native_animation','description':description,'quality_warning':warning,'display_note':note}
  if revision:
   media={v['id']:v for v in prior['additional_preview_media']};assert media[full_id]['sha256']==detail['sha256'] and media['ss-native-video-'+sid]['sha256']==video['sha256'] and prior['original_world_proof']['original_frames']['sha256']==frames['sha256']
   cp=dict(schema='approved_ss_separate_native_cover_v1',source_approval=proof,retained_full_sha256=detail['sha256'],retained_video_sha256=video['sha256'],excerpt_start_seconds=start,same_render_as_retained_full=False,prior_cover_sha256=oldcover['sha256'],new_cover_sha256=cover['sha256']);out.update(preview_image=image,cover_replacement_proof=web_safe_integers(cp));out['additional_preview_media']=copy.deepcopy(prior['additional_preview_media'])+[dict(id=history_id,path=oldcover['path'],sha256=oldcover['sha256'],mime='image/gif',label='此前已批封面·宽景留档',scope='仅换封面，已批完整详情和原始来源凭据不改。',source_kind='prior approved SS cover',source_evidence=prior['original_world_proof'])]
  else:
   evidence=[dict(component=name,count=cr['object_type_counts'].get(name,0),path=world,source=closure) for name in ['ParticleSystem','Animator','AnimationClip'] if cr['object_type_counts'].get(name,0)];assert evidence;out.update(source_level='原主城动画与粒子还原 GIF',native_resource_key=world,original_world_proof=web_safe_integers(proof),preview_image=image,dynamic_review=dict(has_dynamic='是',version=base['version'],asset_path=world,dynamic_evidence=evidence));out.setdefault('ss_prior_cover',copy.deepcopy(base.get('preview_image')));items=copy.deepcopy(out.get('additional_preview_media',[]));reference=prior_indexed_reference(out,sid)
   if reference:checked(reference);items.append(reference)
   for mid,info,mime,label in [(full_id,detail,'image/gif','完整原资源展示区间·原宽景详情'),('ss-native-video-'+sid,video,'video/mp4','完整原资源渲染帧MP4·非原客户端实拍')]:items.append(dict(id=mid,**info,mime=mime,label=label,scope=description+('；详情宽景主体偏小·待重取景' if separate else ''),source_kind='SS original native resource frames',source_evidence=web_safe_integers(proof)))
   out['additional_preview_media']=items;audits[key].update(has_dynamic='是',dynamic_evidence=evidence,negative_evidence=[],dynamic_audit=dict(source=closure,asset_path=world,scope=description,approval_scope=str(e/'approved_scope.json')))
  out['approved_cover_excerpt']=dict(approved=True,authority=scope['authority_label'],wholecycle=False,complete_original_cycle_approved=False,speed_multiplier=1.,duration_seconds=cover['duration_ms']/1000,source_kind='original_resource_excerpt',full_emitter_interval_detail_seconds=detail['duration_ms']/1000,full_interval_label='完整原资源展示区间',start_seconds=start)
  if not revision and cover['duration_ms']>=detail['duration_ms'] and not separate:out.pop('approved_cover_excerpt',None)
  overlay[key]=web_safe_integers(out);actions.append(dict(key=key,name=base['name'],root=world,cover=cover,detail=detail,video=video,cover_start_seconds=start,quality_warning=warning,source_level=out['source_level'],full_media_id=full_id,full_interval_label='完整原资源展示区间',is_revision=revision,action_kind='cover_replacement' if revision else 'new',same_render_as_retained_full=False if separate else True,history_media_id=history_id,prior_cover=oldcover,display_note=note))
 assert set(part['keys'])==set(a['key'] for a in actions) and op.read_bytes()==obytes and apath.read_bytes()==abytes
 if a.apply:
  assert not (e/'overlay_before.json').exists();(e/'overlay_before.json').write_bytes(obytes);(e/'dynamic_audit_before.json').write_bytes(abytes);write(op,overlay);write(apath,refresh_stats(audit))
 packet=dict(result='PASS',applied=a.apply,approved_dispatch_count=len(rows),attached_subset=len(rows),approved_remaining_after_batch=0,keys=[a['key'] for a in actions],actions=actions,source_SHA=checks,new_A_B_C=[sum(not a['is_revision'] for a in actions),0,0],new_A_B_C_D=[sum(not a['is_revision'] for a in actions),0,0,0],replacement_keys=[a['key'] for a in actions if a['is_revision']]);write(e/('attachment.json' if a.apply else 'attachment-plan.json'),packet);print(json.dumps(dict(result='PASS',applied=a.apply,keys=len(actions),source_files=len(checks))))
if __name__=='__main__':main()
