"""Exact approved captures of original inactive Light/U2D branches; no active equivalence."""
import hashlib,json
from pathlib import Path

def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def validate(row,ni,cr,probe,probe_raw,root,cfg,snapshot,checked):
    tail_sources={'29201134':'c6e6ceef88cf2f96931fa9581e78d7c72b6f13bd9f799a9c7a553a20358e283e','29201386':'40832b2df74862d523aecedf33942628c7a78da77506ccc0a10215f759523041'}
    tail=row['id'] in tail_sources
    light=row['id'] in ['29201327','29201328','29201386']
    tight1160=row['id']=='29201160'
    joint=tight1160 or row['id'] in ['29200810','29200811','29201126','29201134']
    ids=['29201160'] if tight1160 else ['29200810','29200811','29201126'] if joint else ['29201327','29201328'] if light else ['29200977','29200978','29200979','29201062','29201127']
    if tail:ids=list(tail_sources)
    assert row['id'] in ids
    origin=row['source_manifest_origin']
    expected='46f0d3992a597b21983202d29014c71a51ff9feab75ab1e4c4842cecff7b8be2' if tight1160 else '5e90c8a38c4a1342513e7651bd4dcd47131c6b3206c83f7827c2fb971c3c679c' if joint else 'a866912b0a2de3bbca0ecbca51b031eae08c067f0e851e151bbc3188d1556dfa' if light else 'b518c529f4276c76288d8d07e1b2cd9f6aa842a66c3bfcae0656305100049cf9'
    if tail:expected=tail_sources[row['id']]
    assert origin['sha256']==expected
    allowed_batch=['29201053','29201292','29201160'] if tight1160 else ids if joint else ids+(['29200977','29200978','29200979','29201062','29201127'] if light else ['29201327','29201328'])
    if tail:allowed_batch=list(tail_sources)
    assert set(cfg['ids'])<=set(allowed_batch)
    assert ni['revision']==('ss_hard_first10_r14b_2355' if joint else 'ss_back_light3_r12' if light else 'ss_back_u2d5_r14b') and ni['no_game_APK'] and ni['source_scripts_removed'] is False
    assert ni['original_bundles_unchanged'] and ni['original_prefab_bytes_unchanged'] if light else ni['source_original_resources_changed'] is False
    scripts=snapshot(ni['original_script_closure'],'ss_inactive_original_scripts');assert scripts['sha256']==ni['original_script_closure_sha256']
    script=next(v for v in read(scripts['path'])['records'] if str(v['id'])==row['id'])
    assert script['all_reachable_source_scripts_accounted'] and script['serialized_component_count']==len(script['original_scripts'])
    assert {str(v['path_id']) for v in script['original_scripts']}=={str(v['path_id']) for v in cr['unsupported_MonoBehaviour']}
    assert Path(script['original_root_path']).stem==str(cr['root_bundle_id']) and script['original_root_sha256']==root['sha256']
    allowed={('UnityEngine.Rendering.Universal','UniversalAdditionalLightData','Unity.RenderPipelines.Universal.Runtime'),('NexgenDragon','ParticleVisualEffect','Kingsgroup.NexgenDragonFramework.Runtime')} if light else {('','U2DSpriteMesh','Assembly-CSharp-firstpass'),('','U2DTextMesh','Assembly-CSharp-firstpass'),('NexgenDragon','RendererSortingLayerModifier','Assembly-CSharp-firstpass'),('NexgenDragon','RendererSortingOrderModifier','Assembly-CSharp-firstpass')}
    joint_parent=None
    if joint:
        frozen=snapshot(Path(row['source_native_input'])/'input.json','ss_joint3_input');assert frozen['sha256']==row['joint_capture_input_sha256']=='a4c7851992cfe09de67db5c8f0ff1327b9f36b27ae60eeae9c5efdb4e803314a'
        joint_parent=snapshot(Path(ni['derived_from_frozen_input'])/'input.json','ss_joint3_parent');assert joint_parent['sha256']==ni['derived_input_sha256']
        parent=read(joint_parent['path']);assert parent['sha256']==ni['sha256'] and parent['runtime_source_files']==ni['runtime_source_files'] and ni['compiled_host_source_unchanged'] and ni['APK_unchanged']
        if row['id'] in ['29200810','29200811']:
            allowed.add(('','NightElement','Assembly-CSharp'));night=row['original_Night_runtime_evidence'];assert night['source_prefab_active_states_preserved'] and night['world_day_night_Show_Hide_invoked'] is False
            assert night['originalNightTypeStates']==probe['originalNightTypeStates'] and all('type=0' in s and 'active=False' in s for s in night['originalNightTypeStates'])
    assert all((v['namespace'],v['class'],v['assembly']) in allowed for v in script['original_scripts'])
    semantic=snapshot(ni['semantic_source'],'ss_inactive_semantic');assert semantic['sha256']==ni['semantic_source_sha256'];sem=read(semantic['path']);assert row['id'] in sem['ids']
    assert sem['variant']==('R12_original_inactive_additional_light_data' if light else 'R14b_original_inactive_U2D_with_exact_HUD_sorting')
    methods=[]
    for entry in sem['method_evidence']:
        checked(entry);info=snapshot(entry['path'],'ss_inactive_original_method');assert info['sha256']==entry['sha256'];methods.append(info)
    runtime=[]
    for relative,digest in ni['runtime_source_files'].items():
        path=Path(row['source_native_input'])/relative;assert path.resolve().is_relative_to(Path(row['source_native_input']).resolve());runtime.append(checked({'path':str(path),'sha256':digest}))
    for relative,digest in sem['source_files'].items():
        host_relative='runtime-source\\'+relative.removeprefix('Assets\\')
        assert ni['runtime_source_files'][host_relative]==digest
    ev=row['original_inactive_light_runtime_evidence' if light else 'original_inactive_U2D_runtime_evidence']
    if tail and light:
        # This frozen submission embeds counters but omits a standalone probe path.
        # Recover the exact existing ZIP member; never amend the source manifest.
        probe_path=Path(cfg['evidence_dir'])/'inputs'/('ss_inactive_original_probe_'+row['id']+'.json')
        if probe_path.exists():assert probe_path.read_bytes()==probe_raw
        else:probe_path.write_bytes(probe_raw)
        original_probe=checked({'path':str(probe_path),'sha256':row['original_native_probe_sha256']})
        assert original_probe['sha256']==hashlib.sha256(probe_raw).hexdigest()
    else:
        original_probe=snapshot(ev['probe'],'ss_inactive_probe');assert original_probe['sha256']==ev['probe_sha256']==row['original_native_probe_sha256']==hashlib.sha256(probe_raw).hexdigest()
    if light:
        if not tail:assert ev['source_active_states_changed'] is False and ev['active_additional_light_pipeline_asserted'] is False
        names=['lightScope','lightConstruct','lightDeserialize','lightSerialize','originalAdditionalLightCount','originalAdditionalLightStates']
        states=ev['originalAdditionalLightStates'];assert len(states)==ev['originalAdditionalLightCount'] and all('active=False' in s for s in states)
    else:
        assert ev['source_fields_checked_each_frame'] and ev['source_inactive_ancestry_preserved'] and ev['full_active_UI_lifecycle_equivalence_asserted'] is False
        names=['u2dScope','u2dWidgetConstruct','u2dSpriteConstruct','u2dTextConstruct','u2dRejectedCallbacks','u2dCount','originalU2DStates','originalInactiveSortingStates','originalSortingOrderStartCalls','originalSortingOrderUpdateCalls']
        assert ev['u2dRejectedCallbacks']==ev['originalSortingOrderStartCalls']==ev['originalSortingOrderUpdateCalls']==0
        assert len(ev['originalU2DStates'])==ev['u2dCount'] and all('active=False' in s for s in ev['originalU2DStates'])
    assert all(probe[k]==ev[k] for k in names)
    assert all(probe[k]==0 for k in ['nightCorrectTypeCalls','nightEnable','nightDisable','nightRefresh','nightUnload','nightAssetRequests','fxManualPlay'])
    return {'schema':'ss_exact_original_inactive_components_v1','kind':'inactive_additional_light' if light else 'inactive_U2D','original_scripts':script,'script_closure':scripts,'semantic_source':semantic,'original_method_evidence':methods,'runtime_sources':runtime,'original_probe':original_probe,'original_runtime_evidence':ev,'original_flags_preserved':True,'active_pipeline_or_UI_equivalence_asserted':False,'historical_host_qualification':ni['qualification'],'joint_input_parent':joint_parent,'current_approval_manifest_sha256':expected}
