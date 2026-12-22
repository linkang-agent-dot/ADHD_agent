"""Probe only named old LW workspace candidates read-only; no copying/rendering, no old workspace sync."""
import json,hashlib
from pathlib import Path
from datetime import datetime
cfg=json.loads(Path('plan.json').read_text(encoding='utf-8'));base=Path.cwd().resolve().parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();records=[]
for row in cfg['rows']:
    hits=[];misses=[]
    for candidate in row['metadata_job_candidates']:
        for ws in candidate['workspace_candidates']:
            name=ws['name'];assert Path(name).name==name and name.lower().startswith('lw') and ws['home']=='mac13'
            root=base/name;receipt=root/'out/receipt.json'
            if not receipt.is_file():continue
            receipt_digest=sha(receipt)
            if candidate.get('receipt_sha256') and receipt_digest!=candidate['receipt_sha256']:continue
            if not candidate.get('receipt_sha256'):
                raw_receipt=json.loads(receipt.read_text(encoding='utf-8-sig'))
                if raw_receipt.get('job') not in [None,candidate['source_job']]:continue
            cycle=root/'out'/row['id']/'cycle'
            if not all((cycle/n).is_file() and sha(cycle/n)==digest for n,digest in candidate['cycle_metadata_SHA256'].items()):
                misses.append({'workspace':str(root),'job':candidate['source_job'],'reason':'receipt matches but cycle metadata missing/different'});continue
            frames=[json.loads(s) for s in (cycle/'frames.jsonl').read_text(encoding='utf-8-sig').splitlines() if s.strip()]
            paths=[cycle/'frames'/r['file'] for r in frames];present=[p for p in paths if p.is_file()]
            saved_checks=candidate.get('saved_PNG_samples',[])
            def sample_matches(r):
                if not (0<=r['index']<len(paths) and paths[r['index']].is_file()):return False
                p=paths[r['index']]
                if sha(p)==r['sha256']:return True
                if r.get('pixel_fingerprint'):
                    from png_rgb_fingerprint import fingerprint
                    return fingerprint(p.read_bytes(),r.get('native_crop'))==r['pixel_fingerprint']
                return False
            if saved_checks and not all(sample_matches(r) for r in saved_checks):
                misses.append({'workspace':str(root),'job':candidate['source_job'],'reason':'exact accepted saved first/middle/last PNG bytes differ'});continue
            any_digest=candidate.get('accepted_saved_PNG_SHA256');matches=[]
            if any_digest:
                matches=[p.name for p in present if sha(p)==any_digest]
                if not matches and candidate.get('accepted_saved_PNG_pixels'):
                    from png_rgb_fingerprint import fingerprint
                    for i in sorted({0,len(paths)//2,len(paths)-1}):
                        if paths[i].is_file() and fingerprint(paths[i].read_bytes(),candidate.get('accepted_saved_PNG_native_crop'))==candidate['accepted_saved_PNG_pixels']:matches.append(paths[i].name)
                if not matches:continue
            hits.append({'workspace':str(root),'source_job':candidate['source_job'],'receipt_sha256':receipt_digest,'metadata_SHA256':candidate['cycle_metadata_SHA256'],
                         'saved_PNG_sample_matches':len(saved_checks),'accepted_saved_PNG_match_files':matches,
                         'expected_frames':candidate['frame_count'],'present_frames':len(present),'all_original_frame_files_present':len(paths)==len(present)==candidate['frame_count'],
                         'source_job_explicitly_bound':candidate['source_job_explicitly_bound'],
                         'first_frame':{'bytes':paths[0].stat().st_size,'sha256':sha(paths[0])} if paths and paths[0].is_file() else None,
                         'last_frame':{'bytes':paths[-1].stat().st_size,'sha256':sha(paths[-1])} if paths and paths[-1].is_file() else None})
    records.append({'id':row['id'],'hits':hits,'metadata_misses':misses,'source_written':False,'copied_or_rendered':False})
out=Path('out');assert not out.exists();out.mkdir();(out/'original_workspace_probe.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'records':records,'source_workspaces_read_only':True,'new_PNG_created':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'matched':[{ 'id':r['id'],'complete_workspaces':sum(h['all_original_frame_files_present'] for h in r['hits'])} for r in records]}))
