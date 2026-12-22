"""Exact transferred legacy SS media: first admission and cover-only revisions."""
import argparse,copy,hashlib,json,zipfile
from pathlib import Path
from PIL import Image
from attach_ss_city_explicit_batch import read,write,refresh_stats,prior_indexed_reference,ART,CACHE
from attach_lw_half_explicit_subset import web_safe_integers
from gallery_external_media import sha

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');scope=read(e/'approved_scope.json');part=read(e/'keys.json');assert part['scope_SHA']==sha(e/'approved_scope.json');mp=Path(scope['source_manifest_snapshot']);assert sha(mp)==scope['source_manifest_snapshot_SHA'];master=read(mp);rows=[r for r in master['records'] if r['key'] in part['keys']];assert len(rows)==part['expected_count']
 op=CACHE/'native_appearance_overlays.json';au=ART/'核心三类_has_dynamic_缓存扫描_20261119.json';ob=op.read_bytes();ab=au.read_bytes();overlay=json.loads(ob);audit=json.loads(ab);audits={r['key']:r for r in audit['records']};index={r['key']:r for r in read(ART/'八款游戏皮肤索引.json')['records']};checks={str(mp):sha(mp)};actions=[]
 def checked(info):
  p=Path(info['path']);assert p.is_file(),p;h=sha(p);assert h==info['sha256'],p;checks[str(p)]=h
  if 'bytes' in info:assert p.stat().st_size==info['bytes']
  return dict(path=str(p),sha256=h,bytes=p.stat().st_size)
 def snap(path,label):
  p=Path(path);v=checked(dict(path=str(p),sha256=sha(p)));dest=e/'inputs'/(label+'_'+v['sha256']+'.json');dest.write_bytes(p.read_bytes());return checked(dict(path=str(dest),sha256=v['sha256']))
 def gif(info):
  v=checked(info)
  with Image.open(v['path']) as im:
   duration=0
   for n in range(im.n_frames):im.seek(n);duration+=im.info.get('duration',0)
   v.update(width=im.width,height=im.height,frames=im.n_frames,duration_ms=duration)
  assert duration==info['duration_ms'] and v['frames']>1;return v
 def capture(info,request_sha,sid,world,cr,input_path):
  f=checked(info)
  with zipfile.ZipFile(f['path']) as z:
   raw=z.read('capture_request.json');q=json.loads(raw);prraw=z.read('probe.json');pr=json.loads(prraw);done=json.loads(z.read('done.json'));count=sum(n.startswith('frames/') and n.endswith('.png') for n in z.namelist())
  assert hashlib.sha256(raw).hexdigest()==request_sha and str(q['skinId'])==sid and world.lower() in q['rootPath'].lower()
  assert pr['rootName']==world and pr['loaded']==cr['bundle_count'] and pr['missingScripts']==0 and not pr['loadErrors']
  assert count==pr['frames'] and done['done'] and not done['failed'] and not done['diagnosticOnly']
  assert {int(Path(b['file']).stem) for b in q['bundles']}==set(cr['logical_bundle_ids'])
  for b in q['bundles']:checked(dict(path=str(Path(input_path)/'original-bundles'/b['file']),sha256=b['sha256']))
  qp=e/'inputs'/('legacy_request_'+sid+'_'+request_sha+'.json');qp.write_bytes(raw);pp=e/'inputs'/('legacy_probe_'+sid+'_'+hashlib.sha256(prraw).hexdigest()+'.json');pp.write_bytes(prraw)
  return f,q,pr,checked(dict(path=str(qp),sha256=request_sha)),checked(dict(path=str(pp),sha256=sha(pp)))
 for row in rows:
  sid=row['id'];key=row['key'];base=index[key];prior=copy.deepcopy(overlay.get(key,{}));revision=bool(prior.get('original_world_proof',{}).get('leader_approved'));assert revision==(sid in cfg['replacement_ids']);world=row['source_world_key'];conf=row['configuration_evidence'];assert row['qualified'] and not row.get('default_appearance',conf['Type']!='personal_unlock') and str(base['skin_id'])==str(conf['InternalId'])==sid and conf['Image'] in base['image_keys'] and world==conf['Image']+'_kingdom'
  origin=row['source_manifest_origin'];checked(origin);original=next(v for v in read(origin['path'])['records'] if v['key']==key);assert original=={k:v for k,v in row.items() if k!='source_manifest_origin'}
  cover=gif(row['cover']);detail=gif(row['detail']);video=checked(row['mp4']);assert cover['bytes']<=3*2**20 and cover['duration_ms']<=6000 and row['cover']['speed']==row['detail']['speed']==1
  warning='主体偏小·待重取景' if sid in scope['quality_warning_ids'] else '';note=cfg.get('display_note_by_id',{}).get(sid,'');start=row['cover_start_native_frame']/row['source_fps'];source=dict(manifest=origin,authority=scope['authority'],source_flags_modified=False,original_submission_record_unchanged=True)
  oldcover=prior.get('preview_image');full_id='ss-native-full-'+sid;history_id=None;out=copy.deepcopy(prior)
  if revision:
   media={v['id']:v for v in prior['additional_preview_media']};assert media[full_id]['sha256']==detail['sha256'] and media['ss-native-video-'+sid]['sha256']==video['sha256'];assert prior['original_world_proof']['original_frames']['sha256']==row['original_frames']['sha256']
   available=Path(row['original_frames']['path']).is_file()
   if available:source['original_frames']=checked(row['original_frames'])
   else:assert sid in cfg['allowed_missing_prior_frame_ids']
   pp=row['cover_postprocess_evidence'];assert pp['source_original_zip_sha256']==row['original_frames']['sha256'] and pp['source_original_zip_sha_matches_prior'] and pp['full_details_unchanged'] and not pp['new_capture'] and pp['no_original_foreground_removed'] and pp['no_pixel_erasure_or_recoloring']
   source.update(cover_postprocess_evidence=pp,original_frame_zip_available=available,old_original_frame_zip_rehashed=available,missing_original_ZIP_not_recreated=not available,retained_full_and_proof_unchanged=True)
   out['cover_replacement_proof']=web_safe_integers(dict(schema='approved_ss_same_capture_cover_v1',source_approval=source,retained_full_sha256=detail['sha256'],retained_video_sha256=video['sha256'],excerpt_start_seconds=start,same_render_as_retained_full=True,prior_cover_sha256=oldcover['sha256'],new_cover_sha256=cover['sha256']))
   history_id='ss-prior-cover-'+sid+'-'+oldcover['sha256'][:12];out['additional_preview_media']=copy.deepcopy(prior['additional_preview_media'])+[dict(id=history_id,path=oldcover['path'],sha256=oldcover['sha256'],mime='image/gif',label='此前已批封面·历史留档',scope='仅换封面；原详情、MP4和原始来源证明不改。',source_kind='prior approved SS cover',source_evidence=prior['original_world_proof'])]
  else:
   input_path=Path(row['source_native_input']);ni_file=snap(input_path/'input.json','legacy_native_input');ni=read(ni_file['path']);assert ni['original_bundles_unchanged'] and ni['no_game_APK'];closure=snap(row.get('source_original_object_closure') or ni['original_PPtr_closure'],'legacy_original_closure');cr=next(v for v in read(closure['path'])['records'] if str(v['id'])==sid);assert cr['resource_key']==world and cr['all_original_PPtrs_resolved'] and cr['entire_selected_bundle_bytes_unchanged'] and cr['unsupported_MonoBehaviour']==[]
   apks=list(input_path.glob('*.apk'));assert len(apks)==1;apk=checked(dict(path=str(apks[0]),sha256=ni['sha256']));runtime=[checked(dict(path=str(input_path/v['copy']),sha256=v['sha256'])) for v in ni['source_snapshot']]
   frames,q,pr,qfile,pfile=capture(row['original_frames'],row['capture_request_sha256'],sid,world,cr,input_path);assert pr['frames']==row['frames'] and row['native_engine_time_max_error_s']<.001 and row['max_foreground_edge_pixels']==row['max_exact_magenta_pixels']==0
   proof=dict(schema='ss_original_world_native_display_v1',source_key=key,configured_root=world,source_game='SS',display_game='State of Survival',configuration_evidence=conf,configuration_source=dict(path=base['source'],sha256=sha(base['source'])),original_object_closure=cr,closure_source=closure,source_native_input=ni_file,original_input_qualification=ni.get('qualification'),capture_request=web_safe_integers(q),capture_request_source=qfile,original_frames=frames,native_interval_seconds=row['native_interval_seconds'],Animator_clocks=row['Animator_clocks'],camera_euler=row['preview_camera_euler'],source_manifest=dict(path=str(mp),sha256=sha(mp),original_path=cfg['source_manifest']),original_submission_manifest={**origin,'record_key':key,'original_row_unchanged':True},approval=dict(path=scope['authority']['leader_dispatch'],sha256=sha(scope['authority']['leader_dispatch'])),leader_approved=True,accepted_native_display_interval=True,game_client_recording=False,strict_random_pixel_phase_return_asserted=False,scope=row['display_note']+'；'+note,frozen_capture_APK=apk,legacy_host_source_snapshots=runtime,world_runtime_equivalence_asserted=False)
   if sid in cfg.get('zero_live_original_PS_ids',[]):
    slots=ni['source_empty_PS_slot_proof'];assert any(v['id']==sid for v in slots);ledger=pr['originalEmptyParticleSlotChecks'];assert ledger and all(v['maxActualParticles']==0 and v['zeroParticleChecks']>=row['frames'] for v in ledger);proof['original_zero_live_PS_slots']=dict(source_slots=[v for v in slots if v['id']==sid],measured_active_slot_checks=ledger,probe=pfile,source_null_material_not_filled=True,nonzero_live_missing_material_allowed=False)
   separate=cfg.get('separate_cover_by_id',{}).get(sid)
   if separate:
    ci=snap(Path(separate['native_input'])/'input.json','legacy_cover_input');cin=read(ci['path']);assert cin['original_bundles_unchanged'];cf,cq,cp,cqf,cpf=capture(separate['frames'],separate['request_sha256'],sid,world,cr,separate['native_input']);assert cp['frames']==72;start=separate['excerpt_start_seconds'];caps=list(Path(separate['native_input']).glob('*.apk'));assert len(caps)==1;capk=checked(dict(path=str(caps[0]),sha256=cin['sha256']));code=[checked(dict(path=str(Path(separate['native_input'])/k),sha256=v)) for k,v in cin.get('runtime_source_files',{}).items()];proof['separate_cover_take']=dict(same_take_as_details=False,display_note=note,cover_native_input=ci,cover_native_frames=cf,cover_capture_request=cqf,cover_probe=cpf,frozen_APK=capk,runtime_sources=code,original_host_flags_preserved=True,full_details_source_unchanged=True,scope='另次原速近景封面，完整详情保原宽景；不宣称原客户端机位或世界昼夜等价。')
   evidence=[dict(component=n,count=cr['object_type_counts'].get(n,0),path=world,source=closure) for n in ['ParticleSystem','Animator','AnimationClip'] if cr['object_type_counts'].get(n,0)];assert evidence
   out.update(source_level='原主城动画与粒子还原 GIF',native_resource_key=world,original_world_proof=web_safe_integers(proof),dynamic_review=dict(has_dynamic='是',version=base['version'],asset_path=world,dynamic_evidence=evidence));out.setdefault('ss_prior_cover',copy.deepcopy(base.get('preview_image')));items=copy.deepcopy(out.get('additional_preview_media',[]));ref=prior_indexed_reference(out,sid)
   if ref:checked(ref);items.append(ref)
   for mid,info,mime,label in [(full_id,detail,'image/gif','完整原资源展示区间·原宽景详情'),('ss-native-video-'+sid,video,'video/mp4','完整原资源渲染帧MP4·非原客户端实拍')]:items.append(dict(id=mid,**info,mime=mime,label=label,scope=proof['scope']+('；详情宽景主体偏小·待重取景' if separate else ''),source_kind='SS original native resource frames',source_evidence=web_safe_integers(proof)))
   out['additional_preview_media']=items;audits[key].update(has_dynamic='是',dynamic_evidence=evidence,negative_evidence=[],dynamic_audit=dict(source=closure,asset_path=world,approval_scope=str(e/'approved_scope.json')))
  out['preview_image']={**cover,'label':row['cover_label']+(' · '+warning if warning else ''),'source_model':world,'binding':world,'binding_role':'original_world_native_animation','description':row['display_note']+'；'+note,'quality_warning':warning,'display_note':note}
  out['approved_cover_excerpt']=dict(approved=True,authority=scope['authority_label'],wholecycle=False,complete_original_cycle_approved=False,speed_multiplier=1.,duration_seconds=cover['duration_ms']/1000,source_kind='original_resource_excerpt',full_emitter_interval_detail_seconds=detail['duration_ms']/1000,full_interval_label='完整原资源展示区间',start_seconds=start)
  overlay[key]=web_safe_integers(out);actions.append(dict(key=key,name=base['name'],root=world,cover=cover,detail=detail,video=video,cover_start_seconds=start,quality_warning=warning,source_level=out['source_level'],full_media_id=full_id,full_interval_label='完整原资源展示区间',is_revision=revision,action_kind='cover_replacement' if revision else 'new',same_render_as_retained_full=revision or not bool(cfg.get('separate_cover_by_id',{}).get(sid)),history_media_id=history_id,prior_cover=oldcover,display_note=note))
 assert op.read_bytes()==ob and au.read_bytes()==ab
 if a.apply:
  assert not (e/'overlay_before.json').exists();(e/'overlay_before.json').write_bytes(ob);(e/'dynamic_audit_before.json').write_bytes(ab);write(op,overlay);write(au,refresh_stats(audit))
 packet=dict(result='PASS',applied=a.apply,approved_dispatch_count=len(rows),attached_subset=len(rows),approved_remaining_after_batch=0,keys=[v['key'] for v in actions],actions=actions,source_SHA=checks,new_A_B_C=[sum(not v['is_revision'] for v in actions),0,0],new_A_B_C_D=[sum(not v['is_revision'] for v in actions),0,0,0],replacement_keys=[v['key'] for v in actions if v['is_revision']]);write(e/('attachment.json' if a.apply else 'attachment-plan.json'),packet);print(json.dumps(dict(result='PASS',applied=a.apply,keys=len(rows),source_files=len(checks))))
if __name__=='__main__':main()
