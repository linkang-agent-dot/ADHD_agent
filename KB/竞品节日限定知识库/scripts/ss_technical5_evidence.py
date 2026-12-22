"""Five explicitly approved R14b day-default captures; no general pixel exception."""
import hashlib,json
from pathlib import Path

SOURCE_SHA='2cfc386b0aaf34f3f915184e2aff52a4305f3cff1c3021f3c4060c66cc62fca4'
INPUT_SHA='a4c7851992cfe09de67db5c8f0ff1327b9f36b27ae60eeae9c5efdb4e803314a'
PIXELS={'29200526':9,'29200597':24,'29201669':1,'29200647':0,'29200648':0}
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def validate(row,ni,probe,probe_raw,root,cfg,snapshot,checked):
    assert row['id'] in PIXELS and set(cfg['ids'])==set(PIXELS)
    original=checked(row['technical5_original_manifest']);assert original['sha256']==SOURCE_SHA
    raw=next(v for v in read(original['path'])['records'] if v['id']==row['id'])
    for k in ['cover','detail','mp4','original_frames']:assert raw[k]['sha256']==row[k]['sha256']
    assert row['max_exact_magenta_pixels']==raw['max_exact_magenta_pixels']==PIXELS[row['id']]
    frozen=snapshot(Path(row['source_native_input'])/'input.json','technical5_input');assert frozen['sha256']==INPUT_SHA
    assert ni['no_game_APK'] and ni['source_scripts_removed'] is False and ni['source_original_resources_changed'] is False
    assert ni['compiled_host_source_unchanged'] and ni['APK_unchanged'] and ni['qualification'] is False
    parent=snapshot(Path(ni['derived_from_frozen_input'])/'input.json','technical5_parent_input');assert parent['sha256']==ni['derived_input_sha256'];pn=read(parent['path'])
    assert pn['sha256']==ni['sha256'] and pn['runtime_source_files']==ni['runtime_source_files']
    extension=snapshot(ni['scope_extension_source_audit'],'technical5_frozen_extension_audit');assert extension['sha256']==ni['scope_extension_source_audit_sha256']
    semantic=snapshot(ni['semantic_source'],'technical5_semantic');assert semantic['sha256']==ni['semantic_source_sha256'];sem=read(semantic['path'])
    assert sem['variant']=='R14b_original_inactive_U2D_with_exact_HUD_sorting'
    runtime=[checked({'path':str(Path(row['source_native_input'])/p),'sha256':h}) for p,h in ni['runtime_source_files'].items()]
    for p,h in sem['source_files'].items():assert ni['runtime_source_files']['runtime-source\\'+p.removeprefix('Assets\\')]==h
    compatibility=snapshot(cfg['technical5_compatibility_audit'],'technical5_source_compatibility');audit=next(v for v in read(compatibility['path'])['records'] if v['id']==row['id'])
    assert audit['source_sha256']==root['sha256'] and audit['whole_PPtr_resolved'] and audit['no_runtime_or_original_changes']
    assert audit['clip_events']==audit['activation_risks']==audit['unresolved_GO_bindings']==0
    rootfile=checked({'path':str(Path(row['source_native_input'])/'original-bundles'/root['file']),'sha256':root['sha256']})
    assert hashlib.sha256(probe_raw).hexdigest()==row['original_native_probe_sha256'] and probe['missingScripts']==0
    for k in ['nightCorrectTypeCalls','nightEnable','nightDisable','nightRefresh','nightUnload','nightAssetRequests','u2dRejectedCallbacks']:assert probe[k]==0
    if audit['source_inactive_U2D']:
        assert probe['u2dCount']==audit['source_inactive_U2D']==2
        ev=row['original_inactive_U2D_runtime_evidence'];assert row['UI_active_lifecycle_equivalence_asserted'] is False
        assert ev['u2dScope']==probe['u2dScope'] and 'inactive ancestry and field values checked each frame' in ev['u2dScope']
        assert ev['u2dRejectedCallbacks']==ev['originalSortingOrderStartCalls']==ev['originalSortingOrderUpdateCalls']==0
        assert probe['originalInactiveSortingStates']==ev['originalInactiveSortingStates'] and all('active=False' in s for s in ev['originalInactiveSortingStates'])
        assert probe['originalU2DStates']==ev['originalU2DStates'] and all('active=False' in s for s in ev['originalU2DStates'])
    else:assert probe['u2dCount']==0
    return {'schema':'approved_SS_technical5_original_day_v1','original_manifest':original,'frozen_input':frozen,'parent_input':parent,'frozen_extension_compatibility':extension,'semantic_source':semantic,'runtime_sources':runtime,'source_compatibility':compatibility,'original_root':rootfile,'source_record_flags':{k:raw[k] for k in ['qualified','ready_for_gallery','leader_verdict']},'source_exact_magenta_pixel_max':PIXELS[row['id']],'original_pixels_kept':True,'source_flags_preserved':True,'world_Night_equivalence_asserted':False,'active_UI_lifecycle_equivalence_asserted':False,'historical_MonoBehaviour_descriptor_list_reclassified':False,'scope':'Exact five approved original day captures only; small original source-color points retained, no material/pixel repair or general missing-material admission.'}
