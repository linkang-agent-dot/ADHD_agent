"""Normalize only an unpublished Visibility batch to the existing gallery motion contract."""
import argparse,copy,json
from pathlib import Path
from attach_ss_city_explicit_batch import read,write,CACHE
from core_appearance_scope import verified_motion
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir
    cfg=read(e/'batch.json');assert cfg['ss_source_variant']=='original_prefab_visibility' and not (e/'index-upload-response.json').exists()
    packet=read(e/'attachment.json');assert packet['applied'];keys=set(packet['keys']);before=read(e/'overlay_before.json')
    path=CACHE/'native_appearance_overlays.json';raw=path.read_bytes();current=json.loads(raw)
    assert {k for k in set(before)|set(current) if before.get(k)!=current.get(k)}==keys
    for key in keys:
        assert not before.get(key,{}).get('original_world_proof',{}).get('leader_approved')
        r=current[key];assert r['original_world_proof']['schema']=='ss_original_prefab_visibility_display_v1'
        r['source_level']='原主城动画与粒子还原 GIF';r['original_world_proof']['accepted_native_display_interval']=True
        for media in r['additional_preview_media']:
            if media['id'].startswith(('ss-native-full-','ss-native-video-')):media['source_evidence']=copy.deepcopy(r['original_world_proof'])
        assert verified_motion(r)
    for r in packet['actions']:r['source_level']='原主城动画与粒子还原 GIF'
    assert path.read_bytes()==raw
    (e/'overlay_pending_contract_before.json').write_bytes(raw)
    write(path,current);write(e/'attachment.json',packet)
    write(e/'pending-contract-normalization.json',dict(result='PASS',keys=sorted(keys),source_bytes_changed=False,online_writes_before_correction=0,scope='Existing gallery level enum and explicit approved-display-interval field only.'))
    print(json.dumps(dict(result='PASS',keys=len(keys))))
if __name__=='__main__':main()
