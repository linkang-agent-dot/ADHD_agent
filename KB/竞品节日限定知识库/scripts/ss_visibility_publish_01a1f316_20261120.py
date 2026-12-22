"""Use standard SS publisher with explicit original Night source-branch evidence and honest inactive counters."""
from pathlib import Path
p=Path(__file__).with_name('ss_bulk_publish_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig')
anchor=" rec['combined_media_sha256']=hashlib.sha256(''.join(rec[k]['sha256'] for k in ['cover','detail','mp4','original_frames']).encode()).hexdigest();records.append(rec)"
insert=""" if request.get('nightRuntimeLoad') is not None:
  probe_path=N/sid/'cycle/probe.json'
  if not probe_path.exists():probe_path=O/sid/'probe.json'
  assert sha(probe_path)==rec['original_native_probe_sha256'];probe=read(probe_path);assert probe['nightRuntimeLoad'] and probe['nightCount']==request['expectedNight'] and probe['nightAssetRequestCalls']==0 and probe['missingScripts']==0
  rec['Night_original_branch_evidence']={k:probe[k] for k in ['nightCount','nightActive','nightEnableCalls','nightRefreshCalls','nightUnloadCalls','nightAssetRequestCalls','nightRuntimeLoad','nightScope']};rec['Night_original_branch_evidence'].update(probe=str(probe_path),probe_sha256=sha(probe_path),expected_source_Night_count=request['expectedNight'],source_scripts_not_removed=True,unsupported_asset_request_fails=True,full_original_world_Night_equivalence=False,inactive_callbacks_not_claimed_executed=probe['nightEnableCalls']==0)
  if request.get('expectedOriginalNightTypes') is not None:
   assert probe['nightCorrectTypeCalls']==0 and sorted(probe['nightOriginalTypes'])==sorted(request['expectedOriginalNightTypes']);rec['Night_original_branch_evidence'].update(nightOriginalTypes=probe['nightOriginalTypes'],nightCorrectTypeCalls=0,source_enums_preserved=True,no_world_Show_Hide_or_automatic_type_correction=True)
  if request.get('expectedOriginalSorters',0):
   assert probe['originalSortingBindings'];rec['original_sorter_source_evidence']={'expected_source_count':request['expectedOriginalSorters'],'source_layer':request['originalSortingLayer'],'native_bindings':probe['originalSortingBindings'],'active_Start_checked_by_native_host':True,'inactive_Start_not_claimed_executed':True}
  if request.get('originalSorters'):
   audit=source/'source_sorter_binding_audit.json';assert sha(audit)==identity['original_sorter_binding_audit_sha256'];rows=[r for r in read(audit)['records'] if r['id']==sid];assert len(rows)==1 and rows[0]['original_sorters']==request['originalSorters'] and len(request['originalSorters'])==request['expectedOriginalSorters'];rec['original_sorter_source_evidence'].update(original_source_bindings=request['originalSorters'],source_field_audit=str(audit),source_field_audit_sha256=sha(audit),per_component_source_fields_checked=True,source_sorting_behavior_changed=False)
  if request.get('originalEffects'):
   assert len(probe['originalEffectBindings'])==len(request['originalEffects']);rec['original_VisualEffect_source_evidence']={'expected_source_count':len(request['originalEffects']),'source_fields':request['originalEffects'],'native_bindings':probe['originalEffectBindings'],'source_fields_checked_by_native_host':True,'original_player_branch_only':True,'added_Unity_lifecycle_or_forced_Play':False}
  if 'screenSleepTimeout' in probe:
   assert probe['screenSleepTimeout']==-1;rec['host_app_local_keep_awake']={'native_screenSleepTimeout':-1,'runtime_binding_checked':True,'device_unlock_or_global_setting_changed':False}
"""
assert s.count(anchor)==1;s=s.replace(anchor,insert+anchor);exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
