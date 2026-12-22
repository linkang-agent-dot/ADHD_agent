"""Validate the proposed duplicate-only cleanup scope; no deletion or media writing."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
FOLDER=ROOT/'美术资产/LA_真机展示/原客户端续取证'
def main():
    path=FOLDER/'重复回收缓存_保留删除清单.json';raw=path.read_bytes();data=json.loads(raw)
    scope=Path(data['scope']).resolve(strict=True);kept={Path(p).resolve(strict=True) for p in data['keep_dirs']}
    assert str(scope).lower()==r'd:\gamelab_cache\la_device_presentation_20261117\original_continue\results'
    files=0;total=0
    for row in data['delete_dirs']:
        p=Path(row['path']).resolve(strict=True);original=Path(row['verified_identical_to_kept']).resolve(strict=True)
        assert p.is_relative_to(scope) and original in kept and p!=original
        assert not any(k==p or k.is_relative_to(p) for k in kept)
        proof=row['file_sha_proof'];assert len(proof)==row['file_count']
        assert all(len(f['sha256'])==64 and f['sha256']==f['kept_original_sha256'] for f in proof)
        files+=row['file_count'];total+=row['bytes']
    result={'result':'PASS','mode':'read_only_no_deletion','manifest':str(path),'manifest_sha256':hashlib.sha256(raw).hexdigest(),
            'keep_original_dirs':len(kept),'duplicate_dirs':len(data['delete_dirs']),'duplicate_files':files,'reclaim_bytes':total,'reclaim_gib':total/2**30,
            'scope_checked':str(scope),'permission':'pending user or authorized leader approval; rehash bytes before actual removal'}
    (FOLDER/'重复清理清单_只读复核.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
