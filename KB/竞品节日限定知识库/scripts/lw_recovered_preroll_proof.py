"""Validate genuine recovered PNGs and recorded clocks for full-preroll captures."""
import hashlib,json,zipfile
from pathlib import Path

def validate(row, stage_row, old_frames, frames, old_q, q, old_probe, probe, checked, snap, legacy=None, recovery_override=None):
    sid=row['id'];info=row['old_original_frames']
    assert info['new_container_not_original_deleted_ZIP'] and row['source_apk_sha256']=='371f515e5c34c69786626c7501cd92e9e662584137c9483e16ae1790ffa9df51'
    recovery_path=recovery_override['path'] if recovery_override else legacy['recovery_report']['path'] if legacy else info['provenance']
    if recovery_override:checked(recovery_override)
    if legacy:checked(legacy['recovery_report'])
    recovery=snap(recovery_path,'recovered_original_png')
    report=json.loads(Path(recovery['path']).read_text(encoding='utf-8-sig'))
    matches=[v for v in report['records'] if v['id']==sid];assert len(matches)==1
    rv=matches[0]
    assert rv['archive_SHA256']==old_frames['sha256'] and rv['source_job']==info['recovered_from_original_job']
    assert rv['source_unchanged'] and not rv['rendered_new_frames'] and not rv['decoded_from_video']
    assert rv['frame_count']==row['frames']==row['same_frame_timing_pairs']==len(rv['frames'])
    with zipfile.ZipFile(old_frames['path']) as z:
        for name,digest in rv['metadata_SHA256'].items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
        assert hashlib.sha256(z.read('source_receipt.json')).hexdigest()==rv['original_receipt_SHA256']
        for f in rv['frames']:
            raw=z.read('frames/'+f['file']);assert len(raw)==f['bytes'] and hashlib.sha256(raw).hexdigest()==f['sha256']
    for field in ['particles','animators','directors','simpleAnimations','missingScripts','requiredAnimatorsAdded']:
        if legacy and field not in old_probe:assert field in legacy['absent_old_probe_zero_fields'] and probe[field]==0,field
        else:assert old_probe[field]==probe[field],field
    if legacy:
        assert q['comparisonPreflightFrames']==old_probe['preflightFrames']==stage_row['original_preflight_frames']==0
        assert probe['preflightFrames']==legacy['actual_new_preflight_frames']
        assert all(q[k]==v for k,v in old_q.items() if k!='bundles')
        if legacy['old_timeline_mode_absent']:assert 'timelineMode' not in old_q and q['timelineMode'] is True
    else:assert q['comparisonPreflightFrames']==old_probe['preflightFrames']==probe['preflightFrames']==stage_row['original_preflight_frames']
    for field in ['originalScripts','restoreSimpleAnimations','expectedSimpleAnimations','expectedAnimators','expectedDirectors','restoreLookAtY','expectedLookAtY']:
        if legacy:assert q.get(field)==old_q.get(field),field
        else:assert q[field]==old_q[field],field
    manual=None
    if q.get('manualOriginalState') or old_q.get('manualOriginalState'):
        assert q['manualOriginalState'] is old_q['manualOriginalState'] is True and q['manualOriginalStateProof']==old_q['manualOriginalStateProof']
        spec=q['manualOriginalStateProof'];assert spec['selected_state']=='idle' and spec['display_label']=='原片段手动触发展示·非地图默认自动循环'
        checked(dict(path=spec['source_fields'],sha256=spec['source_fields_sha256']));checked(dict(path=spec['authority'],sha256=spec['authority_sha256']))
        manual=dict(source_fields=snap(spec['source_fields'],'original_manual_idle_fields'),original_authority=snap(spec['authority'],'original_manual_idle_authority'),source_clip_reference=spec['source_clip_reference'],selected_state=spec['selected_state'],display_label=spec['display_label'],map_default_auto_loop_asserted=False)
    arrays=[]
    for frame_archive in [old_frames,frames]:
        with zipfile.ZipFile(frame_archive['path']) as z:raw=z.read('frames.jsonl')
        arrays.append([json.loads(v) for v in raw.decode('utf-8-sig').splitlines() if v.strip()])
    assert len(arrays[0])==len(arrays[1])==row['frames']
    count=q.get('expectedSimpleAnimations',0);assert count==old_probe.get('simpleAnimations',0)
    for n,(left,right) in enumerate(zip(*arrays)):
        assert left['index']==right['index']==n
        for field in ['time_seconds','duration_seconds','actual_engine_time']:assert abs(left[field]-right[field])<.00001,(n,field)
        if legacy and 'originalAnimatorStates' not in left:assert right['originalAnimatorStates']==[]
        else:assert left['originalAnimatorStates']==right['originalAnimatorStates']
        ls=left.get('simpleStates',[]) if legacy else left['simpleStates'];rs=right['simpleStates']
        assert len(ls)==len(rs)==count
        for l,r in zip(ls,rs):
            for field in ['path','clip','wrapMode','playing','loop']:assert l[field]==r[field],(n,field)
            for field in ['time','length','speed']:assert abs(l[field]-r[field])<.00001,(n,field)
            if 'stateName' in l:assert l['stateName']==r['stateName']
            if manual:assert l['stateName']==r['stateName']==manual['selected_state']
            if 'sourceDefaultEmpty' in l:
                assert l['sourceDefaultEmpty']==r['sourceDefaultEmpty']
                if l['sourceDefaultEmpty']:assert not l['playing'] and not r['playing'] and l['time']==r['time']==l['length']==r['length']==l['speed']==r['speed']==0
            if legacy and legacy['source_disabled_Simple']:assert l['playing'] is False and r['playing'] is False and l['time']==r['time']==0
    bundles=[]
    assert {(b['name'],b['sha256'],b['originalSha256']) for b in q['bundles']}=={(b['name'],b['sha256'],b['originalSha256']) for b in old_q['bundles']}
    for b in q['bundles']:
        matches=[v for v in stage_row['native_bundles'] if v['native_sha256']==b['sha256']];assert len(matches)==1
        orig=matches[0];assert orig['old_native_bytes_matched']
        bundles.append({'prior_native_cache':checked({'path':orig['source'],'sha256':b['sha256']}),'unchanged_prior_native':checked({'path':str(Path(row['native_input'])/'original-bundles'/b['file']),'sha256':b['sha256']}),'original_source_sha256_from_unchanged_prior_request':b['originalSha256'],'original_unpatched_bundle_rehashed_this_batch':False})
    return dict(pairs=row['frames'],simple_states_per_frame=count,old_preflight_frames=old_probe['preflightFrames'],new_preflight_frames=probe['preflightFrames'],original_preflight_preserved=not bool(legacy),manual_original_clip=manual,source_record_simple_pairs_claim=row['original_simple_state_pairs_checked'],actual_simple_state_pairs_compared=row['frames']*count,recovered_original_png=recovery,source_manifest_recovery_reference=info['provenance'],recovery_reference_corrected=Path(recovery_path).resolve()!=Path(info['provenance']).resolve(),legacy_capture_variant=legacy,old_original_PNG_bytes_rehashed=True,legacy_archive_container_recreated=False,recorded_clocks_and_states_unchanged=True,source_bundles=bundles,scope='Original PNG/metadata/receipt rehashed; recorded clocks and available Simple states compared. Legacy missing Animator/Director states are not claimed compared; old/new actual preroll differences and source-disabled stopped/zero-clock Simple are explicitly retained.',shader_material_texture_changes=False)
