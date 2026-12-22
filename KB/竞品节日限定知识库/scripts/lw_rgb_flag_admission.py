"""Retain raw RGB diagnostic facts under an exact later admission decision."""
import copy,json
from pathlib import Path
from gallery_external_media import sha

def project(row,e,checked,cfg,scope):
    r=copy.deepcopy(row)
    assert r['id'] in cfg['source_pending_admission_ids'] and r['key'] in scope['approved_keys']
    assert r['qualified'] is False and r['pixel_diagnostic_only'] is True
    def frozen(info,label):
        checked(info);raw=Path(info['path']).read_bytes();dest=e/'inputs'/(label+'_'+info['sha256']+'.json')
        if dest.exists():assert dest.read_bytes()==raw
        else:dest.write_bytes(raw)
        checked({'path':str(dest),'sha256':info['sha256']})
        return {**info,'snapshot':str(dest)},json.loads(raw)
    rgb,raw_rgb=frozen({'path':r['original_RGB_evidence'],'sha256':r['original_RGB_evidence_sha256']},'original_rgb_flag')
    assert raw_rgb['id']==r['id'] and raw_rgb['qualified'] is False
    assert max(v['count'] for v in raw_rgb['hits'])==r['max_exact_magenta_pixels']==1
    hostpath=Path(r['source_native_input'])/'input.json'
    hostsource,host=frozen({'path':str(hostpath),'sha256':sha(hostpath)},'original_native_input')
    encoderpath=Path(r['local_encoder_provenance'])
    encoder,_=frozen({'path':str(encoderpath),'sha256':sha(encoderpath)},'original_local_encoder')
    checked(r['original_frames'])
    for info in r['actual_review_contacts'].values():checked(info)
    request=Path(r['source_native_input'])/'requests'/(r['id']+'-cycle.json')
    r['host_provenance']=host;r['source_capture_request_sha256']=sha(request)
    r['source_encode_job']='local conversion; see frozen original_local_encoder provenance'
    flags={k:r.get(k) for k in ['qualified','leader_verdict','ready_for_gallery','pixel_diagnostic_only','gap']}
    r['rgb_flag_admission_proof']={'original_rgb_evidence':rgb,'original_rgb_facts':raw_rgb,'original_host_input':hostsource,'original_local_encoder':encoder,'original_source_flags':flags,'admission_authority':scope['authority_label'],'source_manifest_flags_modified':False,'source_pixels_changed':False,'material_replacement_added':False,'original_magenta_count_preserved':1,'approval_overrides_source_pending_status':True}
    r['qualified']=True  # Web admission projection only; raw snapshot/flags above remain false.
    return r
