"""Exact approved SS three-dragon source bindings; no generic missing-material waiver."""
import json
from pathlib import Path

IDS={'29201110','29201111','29201112'}
INVENTORY_SHA='333083738d326a0eb1b35e76c3a7c0de3eb14c14ee5ee17acccf8f956913a275'
APPROVED_SHA='b767ac4391db81861b5e6ccad5b85f46979b5c7c221c4fd8910b80cb8705054d'
SUBMISSION_SHA='863f18310edc5b9ca8b3f6699a1d67af42448ede0476e2f2dd0675e29590b86d'
R14B_APK='7617785d871aa358b1b981d55b5fc9bc2ffa090e3e65d10ad9521ad7d3fc1a9b'

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def identity(row,conf,cfg,snapshot,checked):
    assert row['id'] in IDS and set(cfg['ss_dragon_ids'])==IDS and set(cfg['ids'])==IDS
    assert row['source_manifest_origin']['sha256']==INVENTORY_SHA
    approval=checked(cfg['dragon_approved_manifest']);assert approval['sha256']==APPROVED_SHA
    frozen=snapshot(approval['path'],'ss_dragons_approved');approved=read(frozen['path'])
    assert set(approved['ids'])==IDS and approved['leader_approved_count']==3 and approved['ready_for_gallery']
    submitted=snapshot(approved['source_frozen_manifest'],'ss_dragons_original_submission')
    assert submitted['sha256']==approved['source_frozen_manifest_sha256']==SUBMISSION_SHA
    selected=next(v for v in approved['records'] if v['id']==row['id'])
    original=next(v for v in read(submitted['path'])['records'] if v['id']==row['id'])
    for field in ['key','source_world_key','source_native_input','source_original_object_closure','capture_request_sha256']:
        assert row[field]==selected[field]==original[field]
    for field in ['cover','detail','mp4','original_frames']:
        assert row[field]['sha256']==selected[field]['sha256']==original[field]['sha256']
    expected=conf['Image']+'_kingdom'
    assert row['source_world_key'].casefold()==expected.casefold() and conf['Type']=='personal_unlock'
    return {'schema':'ss_three_dragons_exact_source_identity_v1','inventory_manifest_sha256':INVENTORY_SHA,
            'approved_manifest':frozen,'original_submission':submitted,'original_config_world_key':expected,
            'selected_original_world_key':row['source_world_key'],'casefold_binding_only':True,
            'original_source_flags_preserved':True,'new_visual_version_inferred_from_ID':False,
            'derived_acquisition_note':'原配置Type=personal_unlock；是否在售未证',
            'listing_metadata_source':'Original configuration Type=personal_unlock; no source row rewritten.'}

def runtime(row,ni,cr,probe,root,cfg,snapshot,checked):
    sid=row['id'];assert sid in IDS and probe['missingScripts']==0
    assert probe['colorSpace']=='Gamma' and 'OpenGLES3' in probe['graphics']
    if sid=='29201112':
        assert ni['original_bundles_unchanged'] and not cr['unsupported_MonoBehaviour']
        reuse=checked({'path':row['reuse_proof'],'sha256':row['reuse_proof_sha256']})
        return {'schema':'ss_three_dragons_exact_runtime_v1','kind':'existing_v4_capture_reuse',
                'reuse_proof':snapshot(reuse['path'],'ss_dragon1112_reuse'),'new_recording':False,
                'game_client_equivalence_asserted':False,'source_fields_modified':False}
    assert ni['revision']=='ss788_'+sid[-4:]+'_r14b' and ni['sha256']==R14B_APK
    assert ni['source_original_resources_changed'] is False and ni['source_scripts_removed'] is False
    parent=snapshot(ni['parent_input'],'ss_dragons_r14b_parent');assert parent['sha256']==ni['parent_input_sha256']
    par=read(parent['path']);assert par['sha256']==R14B_APK and par['runtime_source_files']==ni['runtime_source_files']
    semantic=snapshot(ni['semantic_source'],'ss_dragons_r14b_semantic')
    assert semantic['sha256']==ni['semantic_source_sha256']==par['semantic_source_sha256']
    sem=read(semantic['path']);methods=[];sources=[]
    for entry in sem['method_evidence']:
        checked(entry);methods.append(snapshot(entry['path'],'ss_dragons_original_method'))
    for relative,digest in ni['runtime_source_files'].items():
        path=Path(row['source_native_input'])/relative
        assert path.resolve().is_relative_to(Path(row['source_native_input']).resolve())
        sources.append(checked({'path':str(path),'sha256':digest}))
    for relative,digest in sem['source_files'].items():
        assert ni['runtime_source_files']['runtime-source\\'+relative.removeprefix('Assets\\')]==digest
    supplied=Path(root['file']);base=Path(row['source_native_input'])
    candidates=[supplied] if supplied.is_absolute() else [base/supplied,base/'original-bundles'/supplied]
    candidates=list(dict.fromkeys(p.resolve() for p in candidates if p.is_file()))
    assert len(candidates)==1
    original_root=checked({'path':str(candidates[0]),'sha256':root['sha256']})
    zero=row['original_zero_particle_material_evidence']
    assert zero and zero==probe['zeroParticleOriginalMaterialSlots']
    assert all(v.casefold().startswith(row['source_world_key'].casefold()+'(clone)/') and 'zero live particles at each accepted frame check' in v for v in zero)
    assert probe['fxManualPlay']==0 and probe['fxManagerInitialized'] is False
    assert all(probe[k]==0 for k in ['nightCorrectTypeCalls','nightEnable','nightDisable','nightRefresh','nightUnload','nightAssetRequests'])
    fx=None;null=None
    if sid=='29201110':
        profile=snapshot(ni['original_script_closure'],'ss_dragon1110_original_components')
        assert profile['sha256']==ni['original_script_closure_sha256'];pr=read(profile['path'])
        assert pr['id']==sid and pr['resource_key']==row['source_world_key']
        assert pr['original_config_key']==row['configuration_evidence']['Image']+'_kingdom'
        assert str(pr['source_bundle']['id'])==str(cr['root_bundle_id'])
        assert pr['source_sha256']==original_root['sha256']
        assert len(pr['scripts'])==2 and {str(v['component_path_id']) for v in pr['scripts']}=={str(v['path_id']) for v in cr['unsupported_MonoBehaviour']}
        assert all((v['namespace'],v['class'],v['assembly'])==('NexgenDragon','FXQualityPlayer','Assembly-CSharp') and v['source_fields']['autoPlay']==1 and v['source_fields']['m_Enabled']==1 for v in pr['scripts'])
        ev=row['FXQuality_runtime_evidence'];assert all(probe[k]==v for k,v in ev.items())
        assert len(ev['originalFxQualityStates'])==2 and ev['fxAutoPlay']>0 and not ev['fxManagerInitialized'] and ev['fxManualPlay']==0
        fx={'original_profile':profile,'runtime_evidence':ev,'original_component_count':2,
            'runtime_callback_count_is_not_component_count':True,'game_quality_environment_equivalence_asserted':False}
    else:
        assert not cr['unsupported_MonoBehaviour']
        audit=checked(cfg['dragon1111_null_source']);source=read(audit['path'])
        assert source['id']==sid and source['source_modified'] is False and source['source_root_sha256']==original_root['sha256']
        slots=source['original_null_particle_source'];assert slots and all(v['emission'] is False and v['bursts']==0 and v['source_null_main_material_retained'] for v in slots)
        null={'original_source_audit':snapshot(audit['path'],'ss_dragon1111_null_source'),
              'original_emission_disabled_no_bursts':True,'original_capacity_preserved':True,
              'material_filled_or_particle_removed':False,'recorded_material_gate_scope':zero,
              'independent_per_frame_particle_count_log_available':False}
    return {'schema':'ss_three_dragons_exact_runtime_v1','kind':'frozen_r14b_original_capture',
            'frozen_parent_input':parent,'semantic_source':semantic,'original_method_evidence':methods,
            'runtime_sources':sources,'original_root':original_root,'original_FXQuality':fx,
            'original_zero_emission_null_material':null,'recorded_zero_particle_material_scope':zero,
            'original_input_qualification':ni['qualification'],'source_fields_modified':False,
            'game_client_equivalence_asserted':False,'new_recording':False}
