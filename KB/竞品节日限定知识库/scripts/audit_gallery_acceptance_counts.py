"""Compare original-record and published-gallery acceptance counters by game/type."""
import json
from pathlib import Path
from core_appearance_scope import progress
from verified_gallery_filter import read,payload,A
def audit():
    canonical=progress(read(A/'八款游戏皮肤索引.json')['records']);live=payload()['core_progress'];diff=[]
    for a,b in zip(canonical,live):
        a['verified_ids']=sorted(a['verified_ids']);b['verified_ids']=sorted(b['verified_ids'])
        fields={k:{'original':a[k],'page':b[k]} for k in a if a[k]!=b[k]}
        if fields:diff.append({'game':a['game'],'category':a['category'],'fields':fields})
    return diff
if __name__=='__main__':print(json.dumps(audit(),ensure_ascii=False,indent=2))
