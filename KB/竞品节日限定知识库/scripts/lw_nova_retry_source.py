"""Project a frozen Nova retry manifest into the existing native gallery schema.

The source manifest is never rewritten. Component evidence comes from its original
counts and the byte-checked capture request; old host code is not substituted.
"""
import copy,json
from pathlib import Path
from gallery_external_media import sha

def normalize(row,e,file):
    r=copy.deepcopy(row);counts=r['source_counts'];host=r['host_provenance']
    has_nova=counts['novaCounters']>0
    if has_nova:
        assert counts['novaCounterAssembly']=='Nova'
        assert counts['novaCapturedFrames']==r['native_frames']
    else:assert counts['novaCounterAssembly']=='' and counts['novaCapturedFrames']==0
    request=Path(r['source_native_input'])/'requests'/(r['id']+'-cycle.json')
    info={'path':str(request),'sha256':r['source_capture_request_sha256']};file(info)
    raw=request.read_bytes();dest=e/'inputs'/('nova_request_'+info['sha256']+'.json')
    if dest.exists():assert dest.read_bytes()==raw
    else:dest.write_bytes(raw)
    file({'path':str(dest),'sha256':info['sha256']});q=json.loads(raw)
    assert q['skinId']==r['id'] and q['fps']==r['native_fps']
    assert q['rootPath'].lower().endswith(r['configured_root'].lower()+'.prefab')
    assert q['rootBundle']==Path(r['original_source']['path']).name
    if has_nova:assert q['restoreNovaDistortion'] and q['expectedNovaCounters']==counts['novaCounters']
    else:assert not q.get('restoreNovaDistortion') and q.get('expectedNovaCounters',0)==0
    assert q['expectedParticles']==counts['particles'] and q['expectedAnimators']==counts['animators']
    assert q['expectedDirectors']==counts['directors'] and not q['manualOriginalState']
    runtime=Path(host['source_archive'])/'manifest.json'
    r['frozen_runtime']={'path':str(runtime),'sha256':host['source_archive_manifest_sha256']}
    file(r['frozen_runtime']);file({'path':str(Path(r['source_native_input'])/'LwCityOriginal.apk'),'sha256':host['sha256']})
    r['source_world_root_path_id']=r['source_root_path_id'];r['has_dynamic']='是'
    r['has_dynamic_evidence']=[{'component':component,'path':r['configured_root'],'count':counts[field],'source':r['original_source']} for field,component in [('particles','ParticleSystem'),('animators','Animator'),('directors','PlayableDirector / Timeline')] if counts[field]>0]
    playback='native original Timeline/Animator/PS'+(' and original Nova UV/apply' if has_nova else ' with authored primary director')
    r['cycle_basis']={'source':playback,'source_duration_seconds':r['timeline_source_duration_seconds'],'native_frames':r['native_frames'],'native_fps':r['native_fps'],'strict_random_particle_phase_return':False}
    r['render_source']='original DLC world root '+playback+' in Android native neutral host; not original game client'
    r['nova_retry_source_proof']={'host_provenance':host,'source_counts':counts,'source_capture_request':{**info,'snapshot':str(dest)},'source_native_input':r['source_native_input'],'source_root_path_id':str(r['source_root_path_id']),'original_simple_clock_validation':r['original_simple_clock_validation'],'background_calibration':r['background_calibration'],'render_scope':r['render_scope'],'source_job':r['source_job'],'source_native_job':r['source_native_job'],'source_encode_job':r['source_encode_job'],'source_manifest_flags':{k:r.get(k) for k in ['qualified','leader_verdict','ready_for_gallery']},'source_pixels_changed':False}
    if not has_nova:
        clock=r['original_director_clock_validation'];topology=clock['source_topology_proof'];file(topology)
        assert counts['directors']==2 and clock['original_null_root_director_preserved']
        assert clock['max']>clock['min'] and q['sourcePrimaryDirectorAssetName']==clock['primary_asset']
        assert topology['source_root_sha256']==r['original_source']['sha256']
        raw=Path(topology['path']).read_bytes();snap=e/'inputs'/('director_topology_'+topology['sha256']+'.json')
        if snap.exists():assert snap.read_bytes()==raw
        else:snap.write_bytes(raw)
        facts=json.loads(raw);assert facts['id']==r['id'] and str(facts['root_path_id'])==str(r['source_root_path_id'])
        file({'path':str(snap),'sha256':topology['sha256']})
        r['nova_retry_source_proof'].update(original_director_clock_validation=clock,original_director_topology={**topology,'snapshot':str(snap)},nova_execution_asserted=False)
    return r
