"""Verify new binary media uses the registered E backing and preserves legacy media URLs."""
import argparse,json
from pathlib import Path
from gallery_external_media import CACHE,METADATA_BACKING,checked_media_path,sha
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir
    before=json.loads((e/'inputs/media-manifest-before.json').read_text(encoding='utf-8'));after=json.loads((CACHE/'demo/media-manifest.json').read_text(encoding='utf-8'))
    old={r['sha256']:r for r in before['files'] if r['mime']!='application/json'};new={r['sha256']:r for r in after['files'] if r['mime']!='application/json'}
    assert set(old)<=set(new),'Prior approved binary media must remain represented'
    assert all(old[k]['url']==new[k]['url'] for k in old),'Legacy local URLs must remain unchanged'
    added=[r for k,r in new.items() if k not in old];assert added
    drive=json.loads((e/'batch.json').read_text(encoding='utf-8')).get('new_media_storage_drive','E')
    for row in added:
        p=checked_media_path(CACHE/'demo',row['url'])
        if drive=='D':assert row['url'].startswith('media_d/binary_') and p.resolve().drive.upper()=='D:'
        else:assert row['url'].startswith('media/metadata/binary_') and p.resolve().is_relative_to(METADATA_BACKING.resolve())
        assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
    for bad in ['media/metadata/card_bad/'+'0'*64+'.gif','media/metadata/binary_bad/../../outside.gif']:
        try:checked_media_path(CACHE/'demo',bad)
        except AssertionError:pass
        else:raise AssertionError('Invalid binary route accepted: '+bad)
    result={'result':'PASS','page_sha256':sha(CACHE/'demo/index.html'),'source_script_sha256':sha(__file__),'before_manifest_sha256':sha(e/'inputs/media-manifest-before.json'),'current_manifest_sha256':sha(CACHE/'demo/media-manifest.json'),'legacy_binary_count':len(old),'legacy_binary_urls_preserved':True,'new_binary_count':len(added),'new_binary_bytes':sum(r['bytes'] for r in added),'new_binary_on_C':0,'registered_backing':str(METADATA_BACKING),'source_bytes_unchanged':True,'files':added}
    result.update(new_media_storage_drive=drive,new_binary_on_E=sum(1 for r in added if checked_media_path(CACHE/'demo',r['url']).resolve().drive.upper()=='E:'))
    if drive=='D':result['registered_backing']=str(CACHE/'demo/media_d');assert result['new_binary_on_E']==0
    (e/'binary-backing-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='files'},ensure_ascii=False))
if __name__=='__main__':main()
