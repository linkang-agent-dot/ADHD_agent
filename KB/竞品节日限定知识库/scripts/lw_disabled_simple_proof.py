"""Bind explicitly approved stopped-Simple previews to original source/frame evidence."""
import hashlib,json
from pathlib import Path
from gallery_external_media import sha

def collect(row,evidence_dir,checked):
    validations=row['original_simple_clock_validation'];assert validations
    audit_paths={v['original_source_proof'] for v in validations};assert len(audit_paths)==1
    audit_path=Path(next(iter(audit_paths)));raw=audit_path.read_bytes();audit=json.loads(raw)
    assert audit['source_unchanged'] is True
    match=[v for v in audit['records'] if str(v['id'])==str(row['id'])];assert len(match)==1;record=match[0]
    assert record['source_sha256']==row['original_source']['sha256'] and record['source_state_gate_pass']
    components={str(v['path_id']):v for v in record['original_serialized_simple']}
    root=row['configured_root'].rsplit('/',1)[-1]
    for state in validations:
        assert state['original_enabled'] is False and state['playing'] is False and state['source_state_gate_pass']
        assert state['wrapMode']=='Default' and state['time']==state['sampled_min']==state['sampled_max']==0 and state['playing_frames']==0
        component=components[state['source_component_path_id']]
        assert component['serialized_fields']['m_Enabled']==0
        assert component['relative_path'].startswith(root+'/') and state['path'].endswith(component['relative_path'])
    assert row['source_counts'].get('directors',0)+row['source_counts'].get('particles',0)>0
    inputs=evidence_dir/'inputs';snapshot=inputs/('simple_source_audit_'+hashlib.sha256(raw).hexdigest()+'.json')
    if snapshot.exists():assert snapshot.read_bytes()==raw
    else:snapshot.write_bytes(raw)
    audit_file=checked({'path':str(snapshot),'sha256':hashlib.sha256(raw).hexdigest()})
    frames_file=checked({'path':record['evidence'],'sha256':record['frames_jsonl_sha256']})
    frames=Path(frames_file['path']);frames_snapshot=inputs/('simple_frames_'+str(row['id'])+'_'+frames_file['sha256']+'.jsonl')
    if frames_snapshot.exists():assert sha(frames_snapshot)==frames_file['sha256']
    else:frames_snapshot.write_bytes(frames.read_bytes())
    frame_archive=checked(row['original_frames'])
    return {'source_state_preserved':True,'original_enabled':False,'default_clock_seconds':0,'disabled_clip_playback_asserted':False,
            'accepted_dynamic_source':'original Timeline/PS; original Simple remains disabled and stopped',
            'root':row['configured_root'],'source_prefab_sha256':row['original_source']['sha256'],
            'original_serialized_simple':record['original_serialized_simple'],'validated_states':validations,
            'source_audit':audit_file,'original_frames_jsonl':frames_file,
            'original_frames_jsonl_snapshot':{'path':str(frames_snapshot),'sha256':sha(frames_snapshot)},'original_png_archive':frame_archive,
            'admission_scope':'This exact frozen manifest and explicit leader approval; not a general exemption for zero-clock roots.'}
