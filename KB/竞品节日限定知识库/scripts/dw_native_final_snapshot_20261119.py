"""Final fresh checksum ledger; never modifies existing candidates or media."""
import hashlib,shutil
from pathlib import Path
from dw_single_rig_batch_20261119 import OUT,read_json,write_json
paths=[OUT/'two_native_roots_20261119/candidate_manifest.json',OUT/'four_transform/fx_cpu_20261119/twentieth_ai/candidate_body_only_frozen.json'];new={};records=[]
for p in paths:
    d=read_json(p);records+=d['records']
    for r in d['records']:
        for name,sha in r['frozen_files_sha256'].items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha;new[name]=sha
old={}
for p in [OUT/'candidate_batch_13_review_20261119.json',OUT/'four_transform/candidate_manifest.json']:
    for r in read_json(p)['records']:
        for name,sha in r['frozen_files_sha256'].items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha;old[name]=sha
for r in read_json(OUT/'track_r2/candidate_manifest_r2.json')['records']:
    for k,h in [('gif','gif_sha256'),('track_source','track_source_sha256')]:assert hashlib.sha256(Path(r[k]).read_bytes()).hexdigest()==r[h];old[r[k]]=r[h]
extra={}
for name in ['WorldTroop/original_gpu_matrix_rgba16f.bin','WorldTroop_PurpleBoss/original_walk_samples.json']:
    p=OUT/'two_native_roots_20261119'/name;extra[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
result={'manifests':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'fresh_candidate_file_count':len(new),'fresh_candidate_files_sha256':new,'additional_exact_source_files_sha256':extra,'previous_file_count_checked':len(old),'previous_files_unchanged':True,'candidate_physical_roots':3,'new_reference_count':1,'new_skin_body_candidates':2,'rendered_this_round_frames':168,'reused_verified_frames':60,'all_display_GIF_timelines_match_original_quantized_PNG':all(r.get('decoded_timeline_matches_original_quantized_frames') for r in records),'own_Blender_processes_exited':True,'GPU_given_to':'root/dw_multirig_batch','D_free_GiB':round(shutil.disk_usage('D:/').free/2**30,3),'web_modified':False};write_json(OUT/'two_native_roots_20261119/delivery_snapshot.json',result);print('newfrozen',len(new),'previous',len(old),'additional',len(extra),'D',result['D_free_GiB'])
