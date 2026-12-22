"""Incremental verification of an explicitly scoped LW Timeline partition."""
import argparse,json,re,time,traceback
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright,expect
from gallery_external_media import sha
from gallery_test_support import gallery_url,navigation_body_bytes,load_gallery_payload,wait_gallery_ready
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');E=A/'网页验收_LW后半明确8_20261120';T=C/'demo/index.html'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
 global E
 ap=argparse.ArgumentParser();ap.add_argument('--online',action='store_true');ap.add_argument('--evidence-dir',type=Path,default=E);ap.add_argument('--expected-A',type=int,default=25);ap.add_argument('--contact-name',default='LW后半明确8_首中帧');a=ap.parse_args();E=a.evidence_dir;out=E/('online' if a.online else 'local');out.mkdir(exist_ok=True)
 result={'result':'FAIL','online':a.online,'views':[],'approved_total':48,'limits':'Only the explicitly enumerated partition of the frozen scope; auth/clipboard isolated stubs.'}
 try:
  packet=load(E/'attachment.json');data=load_gallery_payload(T);rows={r['id']:r for r in data['records']};keys=packet['keys'];assert len(keys)==packet['attached_subset'];result.update(approved_total=packet['approved_dispatch_count'],subset_count=len(keys),remaining=packet.get('approved_remaining_after_batch',40))
  targets={p:sha(p) for p in load(E/'inspection.json')['targets']};refs=set()
  for action in packet['actions']:
   r=rows[action['key']];assert r['image']['ref']==action['cover']['sha256'] and r['resource_key']==action['root']
   assert r['source_level']==action.get('source_level','原主城Timeline还原 GIF') and r['has_dynamic']=='是' and r['original_world_proof']['accepted_native_display_interval']
   if action.get('action_kind')=='cover_replacement' or action['cover']['duration_ms']<action['detail']['duration_ms']:assert r['approved_cover_excerpt']['start_seconds']==action['cover_start_seconds']
   else:assert not r.get('approved_cover_excerpt')
   assert r['image']['quality_warning']==action['quality_warning']
   assert action['cover']['bytes']<=3*2**20 and action['cover']['duration_ms']<=6000
   if packet.get('mode')=='cover_replacement' or action.get('action_kind')=='cover_replacement':
    proof=r['cover_replacement_proof'];assert proof['retained_full_sha256']==action['detail']['sha256'] and proof['retained_video_sha256']==action['video']['sha256']
    assert proof['excerpt_start_seconds']==action['cover_start_seconds'] and proof['same_render_as_retained_full']==action['same_render_as_retained_full']
    assert next(v for v in r['additional_preview_media'] if v['id']==action['full_media_id'])['sha256']==action['detail']['sha256']
    assert next(v for v in r['additional_preview_media'] if v['id']==action['history_media_id'])['sha256']==action['prior_cover']['sha256']
   refs.add(r['image']['ref']);refs.update(v['ref'] for v in r['additional_preview_media'])
  for ref in refs:assert sha(T.parent/data['image_pool'][ref]['url'])==ref
  totalA=sum(v['resource_gif_appearances'] for v in data['core_progress'] if v['category']=='city');assert totalA==a.expected_A,totalA
  font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15);sheet=Image.new('RGB',(1440,280*((len(keys)+3)//4)),(239,242,235));draw=ImageDraw.Draw(sheet)
  for n,r in enumerate(packet['actions']):
   x=n%4*360;y=n//4*280
   with Image.open(r['cover']['path']) as im:
    for j,f in enumerate([0,im.n_frames//2]):
     im.seek(f);pic=ImageOps.contain(im.convert('RGBA'),(170,210));sheet.paste(pic,(x+j*180+(170-pic.width)//2,y+10),pic)
   label_font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',15) if any('\uac00'<=ch<='\ud7af' for ch in r['name']) else ImageFont.truetype('C:/Windows/Fonts/NotoSansArabic-Regular.ttf',15) if any('\u0600'<=ch<='\u06ff' for ch in r['name']) else ImageFont.truetype('C:/Windows/Fonts/LeelawUI.ttf',15) if any('\u0e00'<=ch<='\u0e7f' for ch in r['name']) else font
   draw.text((x+5,y+225),r['key'].rsplit('-',1)[-1]+' '+r['name'][:18],font=label_font,fill=(20,40,35))
   if r['quality_warning']:draw.text((x+5,y+251),r['quality_warning'],font=font,fill=(145,75,15))
  contact=A/'审查接触表/20261120'/(a.contact_name+'.png');contact.parent.mkdir(exist_ok=True);sheet.save(contact)
  result.update(tested_targets=targets,keys=keys,media_refs=len(refs),contact_sheet=str(contact),copy_checked_keys=[])
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
   context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>window.__copiedResource=v}});')
   page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));url=gallery_url(T,a.online,verified=False)
   started=time.perf_counter();response=page.goto(url,wait_until='load');page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"');result['first_screen_seconds']=round(time.perf_counter()-started,3);result['main_resource_body_bytes']=navigation_body_bytes(page);result['body_size_source']='PerformanceNavigationTiming.decodedBodySize';assert result['first_screen_seconds']<10 and result['main_resource_body_bytes']<20_000_000
   page.evaluate('keys=>ensureRecords(keys,true)',keys)
   metadata=page.evaluate('keys=>Object.fromEntries(data.records.filter(r=>keys.includes(r.id)).map(r=>[r.id,{ref:r.image.ref,warning:r.image.quality_warning,key:r.resource_key}]))',keys)
   assert metadata=={k:{'ref':rows[k]['image']['ref'],'warning':rows[k]['image']['quality_warning'],'key':rows[k]['resource_key']} for k in keys}
   cover_keys=[v['key'] for v in packet['actions'] if packet.get('mode')=='cover_replacement' or v.get('action_kind')=='cover_replacement']
   if cover_keys:
    live_proofs=page.evaluate('keys=>Object.fromEntries(data.records.filter(r=>keys.includes(r.id)).map(r=>[r.id,r.cover_replacement_proof]))',cover_keys)
    assert live_proofs=={k:rows[k]['cover_replacement_proof'] for k in cover_keys};result['cover_provenance_live_checked']=True
   hashes=page.evaluate('''async refs=>{const out={};for(const ref of refs){const r=await fetch(embeddedImage(ref));if(!r.ok)throw new Error(r.status);const b=await r.arrayBuffer();out[ref]=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');}return out;}''',list(refs));assert all(k==v for k,v in hashes.items())
   def open_key(key):
    if page.locator('#detail[open]').count():page.keyboard.press('Escape')
    # Names such as "D" match more than one page; the UI supports exact resource keys.
    r=rows[key];page.locator('#game').select_option(r['game']);page.locator('#kind').select_option('主城外观');page.locator('#query').fill(r['resource_key'])
    card=page.locator('.card[data-resource="'+key+'"]');expect(card).to_be_visible()
    if r['image'].get('quality_warning'):expect(card.locator('[data-preview-warning]')).to_have_text('主体偏小·待重取景')
    card.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');page.locator('#copy-resource').click();page.wait_for_function('key=>window.__copiedResource===key',arg=r['resource_key']);page.wait_for_function('document.querySelector("#detail .large-preview").naturalWidth>0');page.locator('#detail').evaluate('d=>d.scrollTop=0')
   def shot(name):
    assert not errors,errors;assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p=out/(name+'.png');page.screenshot(path=str(p));result['views'].append({'view':name,'screenshot':str(p),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
   for key in keys:
    open_key(key);result['copy_checked_keys'].append(key)
    ss=rows[key]['original_world_proof']
    if ss.get('schema') in ['ss_original_world_native_display_v1','ss_original_prefab_visibility_display_v1']:
     assert rows[key]['game']=='State of Survival' and str(ss['configuration_evidence']['InternalId'])==key.rsplit('-',1)[-1]
     closure=ss['original_object_closure'];assert closure['resource_key']==rows[key]['resource_key'] and closure.get('all_original_PPtrs_resolved',closure.get('all_static_PPtrs_resolved'))
     if ss.get('original_prefab_visibility'):
      pv=ss['original_prefab_visibility'];assert pv['source_flags_preserved'] and pv['full_Night_runtime_restored'] is False and pv['world_daynight_equivalence_asserted'] is False and pv['asset_requests']==0
      for field in ['source_root','semantic_source','original_fields','frozen_host','original_probe']:assert sha(pv[field]['path'])==pv[field]['sha256']
      for info in pv['native_inputs']+pv['frozen_files']:assert sha(info['path'])==info['sha256']
      if pv['null_slot_audit']:assert sha(pv['null_slot_audit']['path'])==pv['null_slot_audit']['sha256']
      note=rows[key]['image']['display_note']
      if packet.get('annotation_only'):
       assert '日间默认形态·夜间灯效未还原' in note and note==load(E/'batch.json')['display_note_by_id'][key.rsplit('-',1)[-1]]
      expect(page.locator('.card[data-resource="'+key+'"] [data-display-note]')).to_have_text(note)
      detail_note='日间默认形态·夜间灯效未还原' if packet.get('annotation_only') else note
      expect(page.locator('#detail-body')).to_contain_text(detail_note);result.setdefault('ss_prefab_state_checked_keys',[]).append(key)
     for info in [ss['closure_source'],ss['capture_request_source']]:assert sha(info['path'])==info['sha256']
     if ss.get('original_submission_manifest'):
      origin=ss['original_submission_manifest'];assert sha(origin['path'])==origin['sha256'] and origin['original_row_unchanged'] and origin['record_key']==key
     if ss.get('original_dragon_capture'):
      dragon=ss['original_dragon_capture'];identity=dragon['source_identity'];assert dragon['source_fields_modified'] is False and dragon['game_client_equivalence_asserted'] is False
      assert key.rsplit('-',1)[-1] in ['29201110','29201111','29201112'] and identity['inventory_manifest_sha256']=='333083738d326a0eb1b35e76c3a7c0de3eb14c14ee5ee17acccf8f956913a275'
      assert identity['approved_manifest']['sha256']=='b767ac4391db81861b5e6ccad5b85f46979b5c7c221c4fd8910b80cb8705054d' and identity['original_submission']['sha256']=='863f18310edc5b9ca8b3f6699a1d67af42448ede0476e2f2dd0675e29590b86d'
      for info in [identity['approved_manifest'],identity['original_submission']]:assert sha(info['path'])==info['sha256']
      if dragon['kind']=='existing_v4_capture_reuse':assert sha(dragon['reuse_proof']['path'])==dragon['reuse_proof']['sha256'] and dragon['new_recording'] is False
      else:
       for info in [dragon['frozen_parent_input'],dragon['semantic_source'],dragon['original_root']]+dragon['runtime_sources']+dragon['original_method_evidence']:assert sha(info['path'])==info['sha256']
       if dragon['original_FXQuality']:
        fx=dragon['original_FXQuality'];assert sha(fx['original_profile']['path'])==fx['original_profile']['sha256'] and fx['original_component_count']==2 and fx['runtime_evidence']['fxManualPlay']==0 and fx['runtime_evidence']['fxManagerInitialized'] is False
       if dragon['original_zero_emission_null_material']:
        null=dragon['original_zero_emission_null_material'];assert sha(null['original_source_audit']['path'])==null['original_source_audit']['sha256'] and null['original_emission_disabled_no_bursts'] and null['material_filled_or_particle_removed'] is False
      expect(page.locator('.card[data-resource="'+key+'"] [data-display-note]')).to_have_text(rows[key]['image']['display_note']);result.setdefault('ss_dragon_capture_checked_keys',[]).append(key)
     if ss.get('original_null_material_as_is'):
      null=ss['original_null_material_as_is'];null_tag='原资源存在空材质槽·按原样展示'
      assert null_tag in null['label'].split('；') and null['integration_modified_source_flags'] is False and null['original_bundle_bytes_unchanged']
      if null['label']!=null_tag:assert null['label']==load(E/'batch.json')['display_note_by_id'][key.rsplit('-',1)[-1]]
      assert sha(null['original_probe']['path'])==null['original_probe']['sha256'];expect(page.locator('.card[data-resource="'+key+'"] [data-display-note]')).to_have_text(null['label']);expect(page.locator('#detail-body')).to_contain_text(null['label']);result.setdefault('ss_null_material_keys',[]).append(key)
     if ss.get('separate_cover_take'):
      separate=ss['separate_cover_take'];assert separate['same_take_as_details'] is False and separate['full_details_source_unchanged']
      for field in ['cover_native_input','cover_native_frames','cover_capture_request']:assert sha(separate[field]['path'])==separate[field]['sha256']
      expect(page.locator('.card[data-resource="'+key+'"] [data-display-note]')).to_have_text(separate['display_note']);result.setdefault('ss_separate_cover_keys',[]).append(key)
     if ss.get('restored_original_scripts'):
      restoration=ss['restored_original_scripts']
      for field in ['script_closure','semantic_source','original_method_evidence']:assert sha(restoration[field]['path'])==restoration[field]['sha256']
      for source in restoration['runtime_sources']:assert sha(source['path'])==source['sha256']
     if ss.get('original_inactive_components'):
      inactive=ss['original_inactive_components'];assert inactive['original_flags_preserved'] and inactive['active_pipeline_or_UI_equivalence_asserted'] is False
      for field in ['script_closure','semantic_source','original_probe']:assert sha(inactive[field]['path'])==inactive[field]['sha256']
      for source in inactive['runtime_sources']+inactive['original_method_evidence']:assert sha(source['path'])==source['sha256']
      tail_sources={'29201134':'c6e6ceef88cf2f96931fa9581e78d7c72b6f13bd9f799a9c7a553a20358e283e','29201386':'40832b2df74862d523aecedf33942628c7a78da77506ccc0a10215f759523041'}
      sid=key.rsplit('-',1)[-1]
      if sid in tail_sources:assert inactive['current_approval_manifest_sha256']==ss['original_submission_manifest']['sha256']==tail_sources[sid]
      else:assert inactive['current_approval_manifest_sha256'] in ['a866912b0a2de3bbca0ecbca51b031eae08c067f0e851e151bbc3188d1556dfa','b518c529f4276c76288d8d07e1b2cd9f6aa842a66c3bfcae0656305100049cf9','5e90c8a38c4a1342513e7651bd4dcd47131c6b3206c83f7827c2fb971c3c679c','46f0d3992a597b21983202d29014c71a51ff9feab75ab1e4c4842cecff7b8be2']
      if inactive.get('joint_input_parent'):assert sha(inactive['joint_input_parent']['path'])==inactive['joint_input_parent']['sha256']
      expect(page.locator('#detail-body')).to_contain_text('活跃附加光照/完整UI生命周期等价未证')
      result.setdefault('ss_inactive_component_checked_keys',[]).append(key)
     if ss.get('original_technical5_day_capture'):
      tech=ss['original_technical5_day_capture'];assert tech['original_manifest']['sha256']=='2cfc386b0aaf34f3f915184e2aff52a4305f3cff1c3021f3c4060c66cc62fca4'
      assert tech['original_pixels_kept'] and tech['source_flags_preserved'] and tech['world_Night_equivalence_asserted'] is False and tech['active_UI_lifecycle_equivalence_asserted'] is False
      for field in ['original_manifest','frozen_input','parent_input','frozen_extension_compatibility','semantic_source','source_compatibility','original_root']:assert sha(tech[field]['path'])==tech[field]['sha256']
      for source in tech['runtime_sources']:assert sha(source['path'])==source['sha256']
      expect(page.locator('.card[data-resource="'+key+'"] [data-display-note]')).to_have_text('日间默认形态·夜间灯效未还原')
      expect(page.locator('#detail-body')).to_contain_text('日间默认形态·夜间灯效未还原')
      result.setdefault('ss_technical5_checked_keys',[]).append(key)
     if ss.get('frozen_capture_APK'):
      apk=ss['frozen_capture_APK'];assert sha(apk['path'])==apk['sha256']
      assert load(Path(ss['source_native_input']['path'])).get('qualification')==ss['original_input_qualification']
     if ss.get('original_fxquality'):
      fx=ss['original_fxquality'];assert fx['setting_module_quality_equivalence_asserted'] is False and fx['original_source_flags_modified'] is False
      assert fx['runtime_evidence']['fxManagerInitialized'] is False and fx['runtime_evidence']['fxManualPlay']==0
      for source in fx['original_evidence']:assert sha(source['path'])==source['sha256']
      expect(page.locator('#detail-body')).to_contain_text('游戏内品质设置等价未证');result.setdefault('ss_fxquality_checked_keys',[]).append(key)
     if ss.get('original_legacy_animation'):
      le=ss['original_legacy_animation'];assert le['source_fields_modified'] is False and le['manual_Animation_Play_invoked'] is False and le['map_default_loop_asserted'] is False
      assert le['original_evidence']['original_autoplay_configured'] and le['runtime_legacy_state_clock_recorded'] is False
      for field in ['source_audit','original_source']:assert sha(le[field]['path'])==le[field]['sha256']
      expect(page.locator('#detail-body')).to_contain_text('地图默认循环未证');result.setdefault('ss_legacy_autoplay_checked_keys',[]).append(key)
     if ss.get('original_visibility_native'):
      vn=ss['original_visibility_native'];assert vn['source_flags_preserved'] and vn['source_original_bytes_unchanged'] and vn['world_daynight_equivalence_asserted'] is False
      for field in ['frozen_host','semantic_source','frozen_APK','original_probe']:assert sha(vn[field]['path'])==vn[field]['sha256']
      for source in vn['runtime_sources']:assert sha(source['path'])==source['sha256']
      assert vn['original_Night_evidence']['nightAssetRequestCalls']==0
      assert not rows[key]['image'].get('display_note')
      if vn.get('original_animation_events_audit'):
       audit=vn['original_animation_events_audit'];assert sha(audit['path'])==audit['sha256']
       events=load(Path(audit['path']));assert events['all_empty']
       if key.rsplit('-',1)[-1] not in {str(v['id']) for v in events['records']}:
        assert vn['semantic_variant'] in ['visibility_v12','visibility_v13','visibility_v14','visibility_v15','visibility_v16','visibility_v17','visibility_v18','visibility_v19','visibility_v20','visibility_v21','visibility_v23']
        closure=load(Path(ss['closure_source']['path']));cr=[v for v in closure['records'] if str(v['id'])==key.rsplit('-',1)[-1]]
        assert len(cr)==1 and cr[0]['original_clips']==[] and load(Path(vn['original_probe']['path']))['animators']==0
       assert all(v['event_count']==0 and v['events']==[] for v in events['records'])
      if vn.get('original_sorting_and_enum_evidence'):
       sort=vn['original_sorting_and_enum_evidence'];assert sort['source_fields_modified'] is False and sort['world_type_correction_calls']==0 and sort['inactive_Start_not_claimed_executed']
       for name in ['source_profile','original_root']:assert sha(sort[name]['path'])==sort[name]['sha256']
       if sort.get('peer_source'):assert sha(sort['peer_source']['path'])==sort['peer_source']['sha256']
       probe=load(Path(vn['original_probe']['path']));assert sort['native_bindings']==probe['originalSortingBindings'] and sorted(sort['original_Night_types'])==sorted(probe['nightOriginalTypes']) and probe['nightCorrectTypeCalls']==0
       result.setdefault('ss_original_sorting_enum_checked_keys',[]).append(key)
      result.setdefault('ss_visibility_native_checked_keys',[]).append(key)
     if ss.get('bounded_night_visibility'):
      bn=ss['bounded_night_visibility'];assert bn['source_flags_preserved'] and not bn['world_daynight_equivalence_asserted'] and not bn['full_Night_runtime_restored']
      assert sha(bn['original_probe']['path'])==bn['original_probe']['sha256']
      assert bn['display_note']==rows[key]['image'].get('display_note','')
      if bn['display_note']:
       expect(page.locator('.card[data-resource="'+key+'"] [data-display-note]')).to_have_text(bn['display_note']);expect(page.locator('#detail-body')).to_contain_text(bn['display_note'])
      else:
       assert not rows[key]['image'].get('display_note');expect(page.locator('#detail-body')).to_contain_text('未触发世界昼夜切换')
      result.setdefault('ss_bounded_night_checked_keys',[]).append(key)
     if ss.get('historical_host_closure_mismatch'):
      hc=ss['historical_host_closure_mismatch'];assert sha(hc['historical_closure']['path'])==hc['historical_closure']['sha256'] and hc['historical_input_unchanged'] and hc['actual_capture_root_and_all_bundle_ids_match_row_closure']
     if ss.get('prior_approved_revision'):
      old=ss['prior_approved_revision'];assert sha(old['path'])==old['sha256'] and old['revision_counted_as_new_appearance'] is False
     with page.expect_download() as ss_event:page.locator('#download-source-proof').click()
     assert load(Path(ss_event.value.path()))['original_world_proof']==ss
     result.setdefault('ss_source_checked_keys',[]).append(key)
    manual=rows[key]['original_world_proof'].get('manual_original_state_proof')
    rgb=rows[key]['original_world_proof'].get('rgb_flag_admission_proof')
    if rgb:
     assert rgb['original_source_flags']['qualified'] is False and rgb['original_source_flags']['pixel_diagnostic_only'] is True
     assert rgb['original_magenta_count_preserved']==1 and rgb['source_pixels_changed'] is False and rgb['source_manifest_flags_modified'] is False
     for field in ['original_rgb_evidence','original_host_input','original_local_encoder']:
      info=rgb[field];assert sha(info['snapshot'])==info['sha256']
     with page.expect_download() as rgb_event:page.locator('#download-source-proof').click()
     assert load(Path(rgb_event.value.path()))['original_world_proof']['rgb_flag_admission_proof']==rgb
     result.setdefault('rgb_admission_checked_keys',[]).append(key)
    nova=rows[key]['original_world_proof'].get('nova_retry_source_proof')
    if nova:
     request=nova['source_capture_request'];assert sha(request['snapshot'])==request['sha256']
     runtime=rows[key]['original_world_proof']['frozen_runtime'];assert sha(runtime['snapshot'])==runtime['sha256']
     assert nova['source_pixels_changed'] is False
     if nova['source_counts']['novaCounters']>0:assert nova['source_counts']['novaCounterAssembly']=='Nova'
     else:
      topology=nova['original_director_topology'];assert sha(topology['snapshot'])==topology['sha256']
      assert nova['original_director_clock_validation']['original_null_root_director_preserved'] and nova['nova_execution_asserted'] is False
     with page.expect_download() as nova_event:page.locator('#download-source-proof').click()
     assert load(Path(nova_event.value.path()))['original_world_proof']['nova_retry_source_proof']==nova
     result.setdefault('nova_source_checked_keys',[]).append(key)
    pixel_review=rows[key]['original_world_proof'].get('pixel_flag_review')
    if pixel_review:
     assert pixel_review['native_material_gate_completed_whole_interval'] and pixel_review['source_pixels_changed'] is False
     runtime=rows[key]['original_world_proof']['frozen_runtime'];assert sha(runtime['snapshot'])==runtime['sha256']
     with page.expect_download() as pixel_event:page.locator('#download-source-proof').click()
     assert load(Path(pixel_event.value.path()))['original_world_proof']['pixel_flag_review']==pixel_review
     result.setdefault('pixel_source_review_checked_keys',[]).append(key)
    audits=rows[key]['original_world_proof'].get('original_source_audits')
    if audits:
     for audit in audits.values():assert sha(audit['snapshot'])==audit['source']['sha256']
     if audits.get('null_material_as_is'):
      null=audits['null_material_as_is'];assert null['as_is_approved'] and null['original_slots_preserved'] and not null['replacement_materials_added']
      expect(page.locator('.card[data-resource="'+key+'"] [data-display-note]')).to_have_text('原资源存在空材质槽·按原样展示')
      expect(page.locator('#detail-body')).to_contain_text('原资源存在空材质槽·按原样展示')
      result.setdefault('as_is_checked_keys',[]).append(key)
     with page.expect_download() as audit_event:page.locator('#download-source-proof').click()
     assert load(Path(audit_event.value.path()))['original_world_proof']['original_source_audits']==audits
     result.setdefault('special_source_checked_keys',[]).append(key)
    if manual:
     label='原片段手动触发展示·非地图默认自动循环'
     assert manual['display_label']==label and manual['source_flags_modified'] is False and manual['default_map_autoplay_asserted'] is False
     assert isinstance(manual['source_clip_reference']['m_PathID'],str)
     assert sha(manual['source_fields_snapshot'])==manual['source_fields']['sha256']
     expect(page.locator('.card[data-resource="'+key+'"] [data-display-note]')).to_have_text(label)
     expect(page.locator('#detail-body')).to_contain_text(label)
     with page.expect_download() as manual_event:page.locator('#download-source-proof').click()
     assert load(Path(manual_event.value.path()))['original_world_proof']['manual_original_state_proof']==manual
     result.setdefault('manual_state_checked_keys',[]).append(key)
    stopped=rows[key]['original_world_proof'].get('original_simple_disabled_proof')
    if stopped:
     assert stopped['original_enabled'] is False and stopped['default_clock_seconds']==0 and stopped['disabled_clip_playback_asserted'] is False
     for source in [stopped['source_audit'],stopped['original_frames_jsonl_snapshot']]:assert sha(source['path'])==source['sha256']
     expect(page.locator('#detail-body')).to_contain_text('原Simple保持源禁用状态')
     with page.expect_download() as state_event:page.locator('#download-source-proof').click()
     assert load(Path(state_event.value.path()))['original_world_proof']['original_simple_disabled_proof']==stopped
     result.setdefault('disabled_simple_checked_keys',[]).append(key)
    if key in cover_keys:
     with page.expect_download() as cover_event:page.locator('#download-source-proof').click()
     downloaded=load(Path(cover_event.value.path()));assert downloaded['cover_replacement_proof']==rows[key]['cover_replacement_proof']
    if key.rsplit('-',1)[-1] in load(E/'batch.json').get('cleared_warning_ids',[]):
     assert page.locator('.card[data-resource="'+key+'"] [data-preview-warning]').count()==0
     assert '主体偏小·待重取景' not in page.locator('#detail .large-preview + .caption').inner_text()
     result.setdefault('cleared_warning_keys_verified',[]).append(key)
   for key in result.get('ss_null_material_keys',[]):
    open_key(key);page.keyboard.press('Escape');shot('ss_null_material_card');page.set_viewport_size({'width':390,'height':844});open_key(key);shot('ss_null_material_mobile');page.keyboard.press('Escape');page.set_viewport_size({'width':1440,'height':1080})
   for key in result.get('ss_separate_cover_keys',[]):
    open_key(key);section=page.locator('[data-additional-media="ss-native-full-'+key.rsplit('-',1)[-1]+'"]');section.locator(':scope > summary').click();page.wait_for_function('document.querySelector("#detail .additional-preview")?.naturalWidth>0');expect(page.locator('#detail-body')).to_contain_text('详情宽景主体偏小·待重取景');section.scroll_into_view_if_needed();shot('ss_separate_cover_detail')
   for key in result.get('manual_state_checked_keys',[]):
    open_key(key);page.keyboard.press('Escape');shot('manual_state_card')
    page.set_viewport_size({'width':390,'height':844});open_key(key);shot('manual_state_mobile');page.keyboard.press('Escape');page.set_viewport_size({'width':1440,'height':1080})
   for key in result.get('as_is_checked_keys',[]):
    suffix=key.rsplit('-',1)[-1];open_key(key);page.keyboard.press('Escape');shot('as_is_card_'+suffix)
    page.set_viewport_size({'width':390,'height':844});open_key(key);shot('as_is_mobile_'+suffix);page.keyboard.press('Escape');page.set_viewport_size({'width':1440,'height':1080})
   primary=keys[0];skin=primary.rsplit('-',1)[-1];open_key(primary)
   primary_action=next(v for v in packet['actions'] if v['key']==primary)
   if rows[primary]['original_world_proof'].get('native_component_audits'):
    native_proof=rows[primary]['original_world_proof'];contract=native_proof['original_native_empty_signal_receiver'];assert contract['original_component_preserved'] and contract['registered_signals_empty'] and contract['bound_count']==contract['expected_count']==1
    for item in native_proof['native_component_audits'].values():assert sha(item['snapshot'])==item['sha256']
    expect(page.locator('#detail-body')).to_contain_text('主体相对偏小')
    with page.expect_download() as proof_event:page.locator('#download-source-proof').click()
    downloaded=load(Path(proof_event.value.path()));assert downloaded['original_world_proof']==native_proof
    result['native_signal_binding_and_guard_proof_downloaded']=True
   if rows[primary].get('approved_cover_excerpt'):expect(page.locator('[data-cover-excerpt]')).to_contain_text(primary_action.get('full_interval_label','原Timeline完整区间'))
   shot('half_covers')
   with page.expect_download() as event:page.locator('dialog a',has_text='下载当前原图').click()
   assert sha(event.value.path())==rows[primary]['image']['ref']
   full_id=primary_action.get('full_media_id','lw-half-full-'+skin);section=page.locator('[data-additional-media="'+full_id+'"]');section.locator(':scope > summary').click();page.wait_for_function('id=>document.querySelector(`[data-additional-media="${id}"] img`)?.naturalWidth>0',arg=full_id);section.scroll_into_view_if_needed();shot('half_details')
   warning_key=next((v['key'] for v in packet['actions'] if v['quality_warning']),'last_war-skin-16184');open_key(warning_key);expect(page.locator('#detail-body')).to_contain_text('主体偏小·待重取景');shot('half_warnings')
   page.keyboard.press('Escape');page.set_viewport_size({'width':390,'height':844});open_key(keys[-1]);shot('half_mobile')
   context.unroute('https://demo.tap4fun.com/demo-auth/verify');context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':False}));context.route('https://demo.tap4fun.com/demo-auth/login?**',lambda r:r.fulfill(body='Company sign in required',content_type='text/html'));page.goto(url);page.wait_for_url('**/demo-auth/login?**');assert page.locator('.card').count()==0;shot('half_login');browser.close()
  assert all(sha(p)==v for p,v in targets.items());result.update(result='PASS',page_errors=errors,online_check_copy=True)
 except Exception as ex:result.update(error=str(ex),traceback=traceback.format_exc())
 (out/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k in ['result','online','error','subset_count','media_refs','first_screen_seconds']},ensure_ascii=False));return 0 if result['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
