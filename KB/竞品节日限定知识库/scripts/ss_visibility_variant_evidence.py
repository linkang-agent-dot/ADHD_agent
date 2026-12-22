"""Readers for frozen source-native variants; no runtime rebuilding or source mutation."""
import hashlib,json
from pathlib import Path
from gallery_external_media import sha

def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def visibility_v9(row,ni,probe,probe_raw,snapshot,checked):
    sem_ref=snapshot(ni['semantic_source'],'ss_visibility_v9_semantic');assert sem_ref['sha256']==ni['semantic_source_sha256']
    sem=read(sem_ref['path']);assert row['id'] in ni['ids'] and row['id'] in sem['scope_ids']
    assert sem['peer_NightElement_bytes_unchanged'] and not sem['original_assets_modified'] and sem['full_world_equivalence'] is False
    night_sha='a040ded0b9b8da1b8a85c82498c09dca2969f93c3be2d93af3dac85eb7cdfa50'
    assert sem['NightElement_source_SHA256']==night_sha
    peer=checked({'path':sem['peer_semantic_source'],'sha256':sem['peer_semantic_SHA256']})
    norm=lambda name:str(name).replace('\\','/').removeprefix('runtime-source/')
    sources={norm(k):v for k,v in sem['source_files'].items()};assert len(sources)==len(sem['source_files'])
    runtime=[]
    for relative,digest in ni['runtime_source_files'].items():
        assert sources[norm(relative)]==digest
        path=Path(row['source_native_input'])/relative;runtime.append(checked({'path':str(path),'sha256':digest}))
    assert next(d for name,d in ni['runtime_source_files'].items() if norm(name)=='Assets/NightElement.cs')==night_sha
    ne=row['Night_original_branch_evidence'];p=snapshot(ne['probe'],'ss_visibility_v9_probe')
    assert p['sha256']==ne['probe_sha256']==row['original_native_probe_sha256']==hashlib.sha256(probe_raw).hexdigest()
    assert ne['source_scripts_not_removed'] and ne['unsupported_asset_request_fails'] and ne['full_original_world_Night_equivalence'] is False
    assert ne['nightCount']==probe['nightCount'] and ne['nightActive']==probe['nightActive']
    assert ne['nightAssetRequestCalls']==probe['nightAssetRequestCalls']==0
    return {'semantic_source':sem_ref,'peer_semantic_source':peer,'runtime_sources':runtime,'original_probe':p,
        'source_flags_preserved':True,'host_original_ready':ni['ready'],'world_daynight_equivalence_asserted':False,
        'scope':'Exact frozen V9 input/APK/media; peer source bytes match, original prefab activation retained; not full world equivalence.'}

def original_effects(row,ni,profile,components,root_sha,snapshot):
    effect_components=[v for v in components if v['class'] in ['ParticleVisualEffect','SimpleVisualEffect']]
    if not effect_components:return None
    assert all(v['namespace']=='NexgenDragon' and v['assembly']=='Kingsgroup.NexgenDragonFramework.Runtime' for v in effect_components)
    audit=snapshot(ni['original_effect_binding_audit'],'ss_original_effect_fields')
    assert audit['sha256']==ni['original_effect_binding_audit_sha256']
    data=read(audit['path']);assert data['source_modified'] is False
    record=next(v for v in data['records'] if v['id']==row['id'])
    assert record['source_profile_sha256']==profile['sha256'] and record['root_sha256']==root_sha
    assert record['original_fields_unchanged'] and record['added_Unity_lifecycle_or_forced_Play'] is False
    evidence=row['original_VisualEffect_source_evidence'];assert record['original_effects']==evidence['source_fields']
    assert len(effect_components)==evidence['expected_source_count']==len(record['original_effects'])
    candidates=list(effect_components)
    for expected in record['original_effects']:
        matches=[v for v in candidates if 'NexgenDragon.'+v['class']==expected['className'] and
                 all(v['source_fields'][k]==value for k,value in expected.items() if k not in ['path','className'])]
        assert matches; candidates.remove(matches[0])
    return {'source_audit':audit,'source_profile':profile,'original_fields':record['original_effects'],
        'native_bindings':evidence['native_bindings'],'added_lifecycle_or_forced_Play':False}
