"""Rebuild derived source notes while preserving assets, approvals and construction rows."""
import json,subprocess,sys
from pathlib import Path
from verified_gallery_filter import R,A,S,C,T,read,write
from gallery_external_media import sha
from gallery_test_support import load_gallery_payload

def prepare(e):
    from appearance_source_status import attach_notes
    import appearance_source_status as notes
    before=read(e/'inputs/reviews-before.json');proposed=read(e/'inputs/reviews-proposed.json');keys=set(read(e/'interface-batch.json')['source_note_keys'])
    assert set(proposed['records'])-set(before['records'])==keys
    assert all(proposed['records'][key]==note for key,note in before['records'].items())
    for field in ['disabled_sources','WOS_city_fx_sources','report']:assert before[field]==proposed[field]
    data=load_gallery_payload(T);rows=[r for r in data['records'] if r['id'] in keys];assert len(rows)==2
    notes.REGISTRY=e/'inputs/reviews-proposed.json';notes.reviews.cache_clear();attach_notes(rows)
    assert all(r['has_dynamic']=='是' and not r['image'] and r['status'].startswith('施工中') for r in rows)
    assert __import__('shutil').disk_usage('D:/').free>5*2**30+128*2**20
    inspection=read(e/'inspection.json');inspection['targets']=list(dict.fromkeys(inspection['targets']+[str(S/'source_notes_metadata_batch.py'),str(S/'verify_verified_gallery_filter.py')]))
    write(e/'inspection.json',inspection)
    tool=Path('C:/ADHD_agent/KB/方法论/tools/gui_sop.py');r=__import__('subprocess').run([sys.executable,'-X','utf8',str(tool),'check','--manifest',str(e/'gui-evidence.json'),'--phase','inspect'],capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr
    write(C/'appearance_source_status_reviews.json',proposed)
    write(e/'source-note-preflight.json',{'result':'PASS','keys':sorted(keys),'new_media':0,'new_qualified':0,'old_notes_unchanged':True})

def protect(e):
    before=read(e/'before.json');manifest=C/'demo/media-manifest.json'
    assert all(sha(p)==h for p,h in before['immutable_files'].items() if Path(p).resolve()!=manifest.resolve())
    previous=read(e/'inputs/media-manifest-before.json');current=read(manifest)
    binary=lambda d:{v['sha256']:{k:v[k] for k in ['sha256','url','mime','bytes']} for v in d['files'] if v['mime']!='application/json'}
    old,new=binary(previous),binary(current);assert old==new,'Source notes must not add, replace or remove binary media'
    return {'result':'PASS','unchanged_binary_URLs':len(old),'new_binary_files':0,'original_index_overlay_classification_unchanged':True}

def build(e):
    cfg=read(e/'interface-batch.json');keys=set(cfg['source_note_keys']);assert keys
    for label,script in [('hub-build','build_resource_hub.py'),('demo-build','prepare_skin_demo.py')]:
        r=subprocess.run([sys.executable,'-B','-X','utf8',str(S/script)],capture_output=True,encoding='utf-8',errors='replace')
        (e/(label+'.log')).write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');assert r.returncode==0,r.stdout+r.stderr
    data=load_gallery_payload(T);assert data['core_progress']==read(e/'before.json')['progress']
    assert data['construction_records']==read(e/'old-construction-records.json')
    reviews=read(e/'inputs/reviews-proposed.json');rows={r['id']:r for r in data['records']}
    for key in keys:
        row=rows[key];note=reviews['records'][key]
        assert row['source_status_review']==note and not row['image'] and row['status']==note['display_status']
        assert row['has_dynamic']==row['dynamic_review']['has_dynamic']=='是' and row['dynamic_review']['asset_path']==note['original_root']
    result=protect(e);result.update(corrected_source_keys=sorted(keys),construction_records_unchanged=True,original_auto_scan_cache_unchanged=True,new_qualified=0)
    write(e/'metadata-only-integrity.json',result);write(e/'build.json',{'result':'PASS','media_and_catalog_unchanged':True,'source_note_keys':sorted(keys),'page_sha256':sha(T),'page_bytes':T.stat().st_size})

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--prepare',action='store_true');args=ap.parse_args()
    if args.prepare:prepare(args.evidence_dir)
    else:build(args.evidence_dir)
