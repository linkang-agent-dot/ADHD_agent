"""Exact frozen approvals: observed day-default PNGs and same-ID lighting media.

No source flags, source bundles, pixels, production counters or previous media are rewritten.
"""
import argparse,copy,hashlib,io,json,subprocess,zipfile
from pathlib import Path
from PIL import Image
from gallery_external_media import sha
from attach_lw_half_explicit_subset import web_safe_integers
from attach_ss_city_explicit_batch import refresh_stats
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');O=C/'native_appearance_overlays.json';D=A/'核心三类_has_dynamic_缓存扫描_20261119.json'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');args=ap.parse_args();e=args.evidence_dir;cfg=read(e/'batch.json');scope=read(e/'approved_scope.json');raw=O.read_bytes();audit_raw=D.read_bytes();overlay=json.loads(raw);audit=json.loads(audit_raw);audits={r['key']:r for r in audit['records']};index={r['key']:r for r in read(A/'八款游戏皮肤索引.json')['records']};checks={};actions=[]
 def checked(info):
  p=Path(info['path']);assert p.is_file(),p;h=sha(p);assert h==info['sha256'],p;checks[str(p)]=h
  if info.get('bytes') is not None:assert p.stat().st_size==info['bytes']
  return dict(path=str(p),sha256=h,bytes=p.stat().st_size)
 def snap(p,label):
  p=Path(p);h=sha(p);checked(dict(path=str(p),sha256=h));dest=e/'inputs'/(label+'_'+h+'.json')
  if not dest.exists():dest.write_bytes(p.read_bytes())
  return checked(dict(path=str(dest),sha256=h))
 def image(info):
  v=checked(info)
  with Image.open(v['path']) as im:
   n=getattr(im,'n_frames',1);duration=0
   for i in range(n):im.seek(i);duration+=im.info.get('duration',0)
   v.update(width=im.width,height=im.height,frames=n,duration_ms=duration)
  return v
 def stream(info):
  q=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,r_frame_rate,duration','-of','json',info['path']],capture_output=True,encoding='utf-8',errors='replace');assert q.returncode==0,q.stderr;return json.loads(q.stdout)['streams'][0]
 for src in scope['sources']:
  approved=checked(src);j=read(src['path']);assert j['ready_for_gallery'] and set(map(str,j['approved_ids']))==set(src['ids']);assert j.get('published') is False
  origin=j['leader_approval'];review=checked(dict(path=origin['source_review_manifest'],sha256=origin['source_review_manifest_sha256']));frozen=snap(src['path'],'approved_manifest');rows=[r for r in j['records'] if str(r['id']) in src['ids']];assert len(rows)==len(src['ids'])
  for row in rows:
   sid=str(row['id']);key=src['key_prefix']+sid;base=index[key];assert row['qualified'] and row['ready_for_gallery'] and row['leader_verdict']=='approved';cover=image(row['cover']);video=checked(row['mp4']);frames=checked(row['original_frames']);proof=dict(schema='frozen_native_approval_projection_v1',source_manifest={**frozen,'original_path':src['path']},original_submission_review=review,approval=origin,leader_approved=True,game_client_recording=False,source_flags_modified=False)
   if src['role']=='day_default_static':
    assert not overlay.get(key,{}).get('original_world_proof',{}).get('leader_approved');root=row['resource_key'];assert row['has_dynamic'] is True and row['media_format']=='PNG' and row['default_observation_static'] and not row['night_world_branch_restored'] and not row['color_material_animation_edits'];assert row['unique_native_RGB_frames']==cover['frames']==1 and row['native_frame_count']==72 and row['native_duration_seconds']==6
    source=checked(dict(path=row['source'],sha256=row['source_sha256']));full=image(row['original_native_full_png'])
    with zipfile.ZipFile(frames['path']) as z:
     probe_raw=z.read('probe.json');probe=json.loads(probe_raw);done=json.loads(z.read('done.json'));names=sorted(n for n in z.namelist() if n.startswith('frames/') and n.endswith('.png'));assert len(names)==72
     assert hashlib.sha256(probe_raw).hexdigest()==row['native_probe_sha256'];rgb=set()
     for name in names:
      with Image.open(io.BytesIO(z.read(name))) as im:rgb.add(hashlib.sha256(im.convert('RGB').tobytes()).hexdigest())
     assert len(rgb)==1
    assert probe['rootName']==root and probe['missingScripts']==0 and not probe['loadErrors'];assert len(probe['originalNightTypeStates'])==1 and 'active=False' in probe['originalNightTypeStates'][0];assert done['done'] and not done['failed'];assert row['foreground_edge_pixels']==row['exact_error_magenta_pixels']==0
    receipt_path=Path(cfg['ss_native_receipt']);rc=read(receipt_path);receipt=checked(dict(path=str(receipt_path),sha256=row['native_receipt_sha256']));assert rc['job']==row['job'] and rc['uninstall']=='Success' and rc['viewer_present_after'] is False
    st=stream(video);assert st['r_frame_rate']=='12/1' and int(st['nb_frames'])==72
    evidence=[dict(component='NightUV',path=probe['originalNightTypeStates'][0].split(' | ')[0],source=source,probe_sha256=row['native_probe_sha256'],scope='原NightUV夜间分支机制存在；当前原生默认态active=False，夜效未还原')]
    out=copy.deepcopy(overlay.get(key,{}));out.update(source_level='原资源原生日间默认态静图',native_resource_key=root,dynamic_review=dict(has_dynamic='是',dynamic_evidence=evidence,version=base['version']),static_preview_review=dict(schema='approved_native_day_default_v1',approved=True,default_observation_static=True,has_dynamic_preserved=True,night_world_branch_restored=False,approval_manifest_sha256=approved['sha256'],scope_label=row['label']))
    proof.update(source_key=key,configured_root=root,original_source=source,original_frames=frames,native_receipt=receipt,native_probe_sha256=row['native_probe_sha256'],observed_native_interval_seconds=6,unique_native_RGB_frames=1,accepted_native_display_interval=False,night_world_branch_restored=False,source_has_dynamic=True,scope=row['label'])
    out.update(original_world_proof=web_safe_integers(proof),preview_image={**cover,'label':'已批原生日间默认态静图','source_model':root,'binding':root,'binding_role':'original_world_native_day_default','description':row['label'],'display_note':row['label'],'quality_warning':''})
    out['additional_preview_media']=copy.deepcopy(out.get('additional_preview_media',[]))+[dict(id='ss-day-default-native-'+sid,**full,mime='image/png',label='完整原生帧·日间默认形态',scope=row['label'],source_kind='original native default state',source_evidence=web_safe_integers(proof)),dict(id='ss-day-default-observation-'+sid,**video,mime='video/mp4',label='原生默认态6秒观察·非完整夜效',scope=row['label'],source_kind='native observation only',source_evidence=web_safe_integers(proof))]
    audits[key].update(has_dynamic='是',dynamic_evidence=evidence,negative_evidence=[],dynamic_audit=dict(source=source,asset_path=root,scope=row['label'],approval_scope=str(e/'approved_scope.json')));detail=full;prior_cover=None
   else:
    prior=copy.deepcopy(overlay[key]);root=prior['native_resource_key'];assert prior['original_world_proof']['leader_approved'] and prior['preview_image']['sha256']==row['old_cover']['sha256'];checked(row['old_cover']);detail=image(row['detail']);assert cover['duration_ms']<=6000 and cover['bytes']<=3*2**20
    assert row['source_shader_material_texture_changes'] is False and row['source_bundles_match_old_native_SHA'] and row['same_ID_media_replacement_only'] and row['original_154_reopened'] is False and row['outside_original_closed154'];assert row['old_original_PNG_recovered'] is False and row['old_new_component_clock_equivalence_not_asserted'] and row['old_reference_kind']=='旧=有损MP4解码参照'
    oldvideo=checked(row['old_reference_MP4']);checked(row['comparison']);checked(row['cover_decoded']);stage=snap(cfg['lw_preparation'],'lw_preparation');prep=read(stage['path']);assert prep['source_assets_changed'] is False and prep['added_autoplay'] is False
    native=Path(prep['native_input']);ni=read(native/'input.json');apk=checked(dict(path=str(native/'LwCityOriginal.apk'),sha256=row['source_apk_sha256']));assert ni['sha256']==prep['APK_sha256']==apk['sha256']
    oldrequest=snap(prep['old_capture_request'],'lw_old_request');assert oldrequest['sha256']==prep['old_capture_request_sha256'];oldq=read(oldrequest['path'])
    with zipfile.ZipFile(frames['path']) as z:q=json.loads(z.read('capture_request.json'));probe=json.loads(z.read('probe.json'));done=json.loads(z.read('done.json'))
    assert q['rootPath']==oldq['rootPath'] and q['rootBundle']==oldq['rootBundle'];binding=lambda v:{b['name']:b['sha256'] for b in v['bundles']};assert binding(q)==binding(oldq)
    for b in q['bundles']:checked(dict(path=str(native/'original-bundles'/b['file']),sha256=b['sha256']))
    oldprobe=snap(Path(cfg['lw_preparation']).parent/'旧参照/probe.json','lw_old_probe');op=read(oldprobe['path'])
    for field in ['particles','animators','directors','missingScripts','preflightFrames','framesWritten','timelineDuration','cameraPosition']:assert probe[field]==op[field],field
    assert probe['sourceCountsMatch'] and not probe['loadErrors'] and probe['fixedComparisonCameraUsed'] and probe['nativeVisibleLights']>=1 and probe['colorSpace']=='Linear' and probe['pipelineShaderTag']=='UniversalPipeline';assert done['done'] and not done['failed'] and done['capture_complete'] and done['frames']==row['frames']==220
    sv,so=stream(video),stream(oldvideo);assert sv['r_frame_rate']==so['r_frame_rate']=='12/1' and int(sv['nb_frames'])==int(so['nb_frames'])==220
    receipt=snap(cfg['lw_native_receipt'],'lw_native_receipt');rc=read(receipt['path']);assert rc['job']==row['source_job'] and rc['uninstall']=='Success' and rc['viewer_present_after'] is False
    priorfile=e/'inputs'/('prior_overlay_'+sid+'.json');write(priorfile,prior);proof.update(original_frames=frames,old_reference_kind=row['old_reference_kind'],old_retained_video=oldvideo,old_png_rehashed=False,old_new_component_clock_equivalence_asserted=False,old_probe_component_counts_and_timeline_settings_match=True,old_native_probe=oldprobe,native_receipt=receipt,source_stage=stage,frozen_APK=apk,prior_overlay=checked(dict(path=str(priorfile),sha256=sha(priorfile))),new_cover=cover,new_full=detail,new_video=video,same_ID_and_configuration=True,source_shader_material_texture_changes=False,old_media_deleted=False)
    out=copy.deepcopy(prior);world=copy.deepcopy(prior['original_world_proof']);world['lighting_media_replacement']=web_safe_integers(proof);world['previous_approval']=world['approval'];world['approval']=origin
    out.update(original_world_proof=world,preview_image={**prior['preview_image'],**cover});items=copy.deepcopy(prior.get('additional_preview_media',[]))
    for m in items:m['label']='历史留档 · 修复前 · '+m['label']
    for mid,info,mime,label in [('lw-light-history-cover-'+sid,prior['preview_image'],'image/gif','历史留档 · 修复前封面'),('lw-light-v28-full-'+sid,detail,'image/gif','V28受光修复 · 完整原资源区间'),('lw-light-v28-video-'+sid,video,'video/mp4','V28受光修复 · 原资源渲染帧MP4'),('lw-lossy-reference-'+sid,oldvideo,'video/mp4','旧版有损MP4解码参照·非原PNG')]:items.append({**info,'id':mid,'mime':mime,'label':label,'scope':'同ID媒体替换；旧侧为有损MP4参照，不断言旧新逐组件时钟等价；原154不重开。','source_kind':'approved same-ID replacement','source_evidence':web_safe_integers(proof)})
    out['additional_preview_media']=items;prior_cover=prior['preview_image']
   overlay[key]=web_safe_integers(out);actions.append(dict(key=key,name=base['name'],root=root,role=src['role'],cover=cover,detail=detail,video=video,quality_warning=out['preview_image'].get('quality_warning') or '',prior_cover=prior_cover,source_proof=web_safe_integers(proof)))
 assert {a['key'] for a in actions}==set(scope['approved_keys']);assert O.read_bytes()==raw and D.read_bytes()==audit_raw
 if args.apply:
  assert not (e/'overlay_before.json').exists();(e/'overlay_before.json').write_bytes(raw);(e/'dynamic_audit_before.json').write_bytes(audit_raw);write(O,overlay);write(D,refresh_stats(audit))
 packet=dict(result='PASS',applied=args.apply,approved_dispatch_count=len(actions),attached_subset=len(actions),approved_remaining_after_batch=0,keys=[a['key'] for a in actions],actions=actions,source_SHA=checks,new_A_B_C=[0,0,0],new_A_B_C_D=[0,0,0,0],new_verified_static_appearances=2,production_new_assets=0,replacement_keys=[a['key'] for a in actions if a['role']=='lighting_replacement']);write(e/('attachment.json' if args.apply else 'attachment-plan.json'),packet);print(json.dumps(dict(result='PASS',applied=args.apply,keys=len(actions),source_files=len(checks))))
if __name__=='__main__':main()
