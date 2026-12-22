"""Recover one precise needed bundle from an existing APK before any network read."""
import hashlib,json,shutil,zipfile
from pathlib import Path
from dw_single_rig_batch_20261119 import ROOT,CACHE,OUT,read_json,write_json
DEST=OUT/'four_transform/fx_cpu_20261119';plan=read_json(DEST/'recommended_plan.json');needed=plan['required_missing_sources'][0];filename=Path(needed['bundle']).name;expected=needed['metadata']['size'];assert expected<=4*2**20 and shutil.disk_usage('D:/').free>=5*2**30
apk_candidates=[Path(r'D:\gamelab_cache\_awm\20261117\darkwar_smoke\input\install_time_pack.apk'),Path(r'D:\gamelab_cache\_awm\20261117\darkwar_smoke\apks\install_time_pack.apk'),Path(r'D:\gamelab_cache\_awm\20261119\darkwar_dynamic\darkwar_a276c8c706d0\install_time_pack.apk')];evidence={'required':needed,'apk_probes':[]};target=DEST/'source'/filename;target.parent.mkdir(exist_ok=True);raw=None
for p in apk_candidates:
    if not p.is_file():continue
    with zipfile.ZipFile(p) as z:
        matches=[n for n in z.infolist() if Path(n.filename).name==filename];evidence['apk_probes'].append({'path':str(p),'matched_members':len(matches)})
        if matches:
            assert len(matches)==1 and matches[0].file_size<=4*2**20;candidate=z.read(matches[0]);payload=candidate[8:] if candidate.startswith(b'UnityRawUnityFS\0') else candidate;assert len(payload)==expected
            inv=read_json(OUT/'inventory.json');world=Path(inv['source_bundle']).read_bytes();world_payload=world[8:] if world.startswith(b'UnityRawUnityFS\0') else world;wm=next(n for n in z.infolist() if Path(n.filename).name==Path(inv['source_bundle']).name);world_apk=z.read(wm);world_apk_payload=world_apk[8:] if world_apk.startswith(b'UnityRawUnityFS\0') else world_apk;assert world_payload==world_apk_payload,'APK source revision differs from native world prefab'
            raw=candidate;evidence['source_type']='existing_APK_member';evidence['apk_path']=str(p);evidence['apk_member']=matches[0].filename;evidence['apk_member_CRC']=matches[0].CRC;evidence['native_world_bundle_payload_sha256']=hashlib.sha256(world_payload).hexdigest();evidence['apk_world_matches_exact_source_payload']=True;break
if raw is None:
    from collect_eight_game_assets import get
    target=get('dark_war_survival','download','march_motion/batch_20261119_single_rig/four_transform/fx_cpu_20261119/source/'+filename,parse=False,url=needed['observed_directory_url'],max_bytes=4*2**20);raw=target.read_bytes();evidence['source_type']='precise_observed_small_gamelab_bundle'
else:target.write_bytes(raw)
payload=raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw;assert len(payload)==expected and len(raw)<=4*2**20;evidence.update(path=str(target),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),payload_bytes=len(payload),payload_sha256=hashlib.sha256(payload).hexdigest(),unityraw_prefix_preserved=payload is not raw,network_downloaded=evidence['source_type']!='existing_APK_member');write_json(DEST/'necessary_source_receipt.json',evidence);print(json.dumps(evidence,ensure_ascii=False))
